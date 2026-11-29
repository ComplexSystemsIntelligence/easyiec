"""Human-in-the-loop Bayesian optimization from preferences.

* :class:`PreferentialBO` — duels between the incumbent and the point of
  maximal expected improvement under a GP preference model (Brochu, de Freitas
  and Ghosh, 2007; González et al., 2017).
* :class:`SequentialLineSearch` — one slider per query along the line between
  the incumbent and the expected-improvement maximizer (Koyama et al., 2017).
* :class:`SequentialGallery` — a 2-D grid gallery on a plane through the
  incumbent (Koyama, Sato and Goto, 2020).
"""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

from ..core.feedback import Feedback, Query
from ..core.operators import reflect
from ..preference.models import GPPreference
from .base import Strategy

__all__ = ["PreferentialBO", "SequentialLineSearch", "SequentialGallery"]


class _GPPrefStrategy(Strategy):
    def __init__(self, pop_size=2, protocol=None, n_select=None, model=None, acquisition: str = "thompson",
                 n_candidates: int = 2000, xi: float = 0.01, kappa: float = 2.0, **kw):
        super().__init__(pop_size, protocol, n_select, **kw)
        self.model = model or GPPreference()
        self.acquisition = acquisition
        self.n_candidates = n_candidates
        self.xi = xi
        self.kappa = kappa

    def _setup(self):
        self._items: list = []
        self._pairs: list = []
        self.incumbent = None

    def _index(self, ind):
        for k, it in enumerate(self._items):
            if it.id == ind.id:
                return k
        self._items.append(ind)
        return len(self._items) - 1

    def _fit(self):
        if not self._items:
            return
        X = np.array([self.z(i) for i in self._items])
        self.model.fit(X, self._pairs)
        mu, _ = self.model.predict(X)
        self.incumbent = self._items[int(np.argmax(mu))]
        self._best = self.incumbent

    def _acq(self, Z):
        mu, sd = self.model.predict(Z)
        if self.acquisition == "ucb":
            return mu + self.kappa * sd
        if self.acquisition == "thompson":
            return mu + sd * self.rng.standard_normal(len(mu))
        X = np.array([self.z(i) for i in self._items])
        best = self.model.predict(X)[0].max()
        imp = mu - best - self.xi
        zz = imp / np.maximum(sd, 1e-12)
        return imp * norm.cdf(zz) + sd * norm.pdf(zz)

    def _argmax_acq(self, exclude=None, k: int = 1):
        d = self.space.dim
        Z = self.rng.random((self.n_candidates, d))
        if self.incumbent is not None:
            zi = self.z(self.incumbent)
            Z[: self.n_candidates // 4] = reflect(zi + 0.1 * self.rng.standard_normal((self.n_candidates // 4, d)))
        a = self._acq(Z)
        order = np.argsort(-a)
        out = []
        for j in order[: max(10, 3 * k)]:
            def f(z):
                return -float(self._acq(np.clip(z, 0, 1)[None, :])[0])
            if self.acquisition != "thompson":
                res = minimize(f, Z[j], method="L-BFGS-B", bounds=[(0, 1)] * d, options={"maxiter": 40})
                zc = np.clip(res.x, 0, 1)
            else:
                zc = Z[j]
            if exclude is not None and np.min(np.linalg.norm(exclude - zc, axis=1)) < 1e-3:
                continue
            if out and np.min(np.linalg.norm(np.array(out) - zc, axis=1)) < 0.05:
                continue
            out.append(zc)
            if len(out) >= k:
                break
        while len(out) < k:
            out.append(self.rng.random(d))
        return out


class PreferentialBO(_GPPrefStrategy):
    """Preferential Bayesian optimization with duels against the incumbent.

    Parameters
    ----------
    n_pairs : int
        Duels per query (batch PBO: the incumbent against the ``n_pairs`` best,
        mutually distant acquisition maximizers).
    acquisition : {"thompson", "ei", "ucb"}
        ``"thompson"`` draws one independent sample of the posterior marginal at
        each candidate (a cheap approximation of Thompson sampling); ``"ei"``
        maximizes expected improvement over the incumbent's posterior mean;
        ``"ucb"`` the upper confidence bound.
    model : PreferenceModel, optional
        Default :class:`~easyiec.preference.GPPreference`.
    """

    protocol = "pairs"
    protocols = ("pairs",)

    def __init__(self, n_pairs: int = 1, acquisition: str = "thompson", model=None, **kw):
        super().__init__(2, "pairs", None, model=model, acquisition=acquisition, **kw)
        self.n_pairs = n_pairs

    def _setup(self):
        super()._setup()
        first = self.random_individuals(1 + self.n_pairs)
        self.incumbent = first[0]
        self._next = first[1:]

    def ask(self) -> Query:
        items = [self.incumbent] + list(self._next)
        pairs = [(0, k) for k in range(1, len(items))]
        self._population = items
        return self.make_query(items, "pairs", pairs=pairs)

    def tell(self, feedback: Feedback, query: Query) -> None:
        for a, b, o in feedback.pair_results:
            ia, ib = self._index(query.item(a)), self._index(query.item(b))
            if o > 0.75:
                self._pairs.append((ia, ib, 1.0))
            elif o < 0.25:
                self._pairs.append((ib, ia, 1.0))
            else:
                self._pairs += [(ia, ib, 0.5), (ib, ia, 0.5)]
        for it in query.items:
            self._index(it)
        self._fit()
        self.generation += 1
        X = np.array([self.z(i) for i in self._items])
        zs = self._argmax_acq(exclude=X, k=self.n_pairs)
        self._next = [self.new(z=self._biased(z), origin="pbo") for z in zs]
        self._decay_bias()


class SequentialLineSearch(_GPPrefStrategy):
    """Sequential line search (Koyama, Sato, Sakamoto and Igarashi, 2017).

    Each query shows ``n_samples`` candidates evenly spaced on the segment from
    the incumbent to the expected-improvement maximizer; the evaluator chooses
    one (a one-dimensional slider). The choice is recorded as preferred to the
    other samples of the line, the GP preference model is updated and the
    chosen point becomes the next incumbent.
    """

    protocol = "line"
    protocols = ("line",)

    def __init__(self, n_samples: int = 7, model=None, **kw):
        super().__init__(n_samples, "line", None, model=model, **kw)
        self.n_samples = n_samples

    def _setup(self):
        super()._setup()
        a, b = self.random_individuals(2)
        self.incumbent = a
        self._end = self.z(b)

    def ask(self) -> Query:
        z0 = self.z(self.incumbent)
        t = np.linspace(0, 1, self.n_samples)
        items = [self.incumbent] + [self.new(z=z0 + tt * (self._end - z0), origin="line") for tt in t[1:]]
        self._population = items
        return self.make_query(items, "line", line_t=t)

    def tell(self, feedback: Feedback, query: Query) -> None:
        j = feedback.line_index if feedback.line_index is not None else 0
        idx = [self._index(it) for it in query.items]
        w = idx[j]
        for k, i in enumerate(idx):
            if k != j:
                self._pairs.append((w, i, 1.0 if k in (0, len(idx) - 1) else 0.5))
        self._fit()
        self.incumbent = query.items[j]
        self._best = self.incumbent
        self.generation += 1
        X = np.array([self.z(i) for i in self._items])
        self._end = self._biased(self._argmax_acq(exclude=X, k=1)[0])
        self._decay_bias()


class SequentialGallery(_GPPrefStrategy):
    """Sequential gallery (Koyama, Sato and Goto, 2020).

    A ``grid × grid`` gallery on the plane through the incumbent spanned by
    two expected-improvement maximizers; the evaluator picks one candidate
    (``select`` with ``n_select=1``), which is recorded as preferred to every
    other tile.
    """

    protocol = "select"
    protocols = ("select",)

    def __init__(self, grid: int = 3, span: float = 1.0, model=None, **kw):
        super().__init__(grid * grid, "select", 1, model=model, **kw)
        self.grid = grid
        self.span = span

    def _setup(self):
        super()._setup()
        a, b, c = self.random_individuals(3)
        self.incumbent = a
        self._dirs = [self.z(b) - self.z(a), self.z(c) - self.z(a)]

    def ask(self) -> Query:
        z0 = self.z(self.incumbent)
        g = np.linspace(-0.5, 0.5, self.grid) * self.span
        items = []
        for s in g:
            for t in g:
                if abs(s) < 1e-12 and abs(t) < 1e-12:
                    items.append(self.incumbent)
                else:
                    items.append(self.new(z=z0 + s * self._dirs[0] + t * self._dirs[1], origin="gallery"))
        self._population = items
        return self.make_query(items, "select", n_select=1)

    def tell(self, feedback: Feedback, query: Query) -> None:
        chosen = feedback.chosen(query) or feedback.order(query)[:1]
        winner = query.item(chosen[0])
        wi = self._index(winner)
        for it in query.items:
            if it.id != winner.id:
                self._pairs.append((wi, self._index(it), 1.0))
        self._fit()
        self.incumbent = winner
        self._best = winner
        self.generation += 1
        X = np.array([self.z(i) for i in self._items])
        z0 = self.z(winner)
        e = self._argmax_acq(exclude=X, k=2)
        d0 = 2 * (e[0] - z0) + (self._bias if self._bias is not None else 0.0)
        self._dirs = [d0, 2 * (e[1] - z0)]
        self._decay_bias()
