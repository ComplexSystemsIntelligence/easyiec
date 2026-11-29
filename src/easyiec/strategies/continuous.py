"""Continuous interactive strategies: CMA-ES, particle swarm (IPSO) and differential evolution."""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..core.operators import reflect
from ..preference.aggregation import bt_scores
from .base import Strategy

__all__ = ["InteractiveCMAES", "InteractivePSO", "InteractiveDE"]


class InteractiveCMAES(Strategy):
    """Interactive covariance matrix adaptation evolution strategy.

    CMA-ES (Hansen and Ostermeier, 2001; the update equations follow Hansen,
    2016) is invariant to order-preserving transformations of the fitness: it
    only needs the ranking of the sampled points. This makes it a natural IEC
    engine: a full or partial ranking (``rank``, ``rate``) gives the
    recombination weights; a plain selection gives equal weights to the chosen
    points. The sampling is done in the unit cube with reflection at the bounds.

    Parameters
    ----------
    pop_size : int
        λ (samples per query).
    sigma0 : float
        Initial step size in the unit cube.
    mean0 : array, optional
        Initial mean in natural units (default: centre of the box).
    """

    protocols = ("select", "rank", "rate", "best_worst")

    def __init__(self, pop_size: int = 9, protocol: str | None = None, n_select: int | None = None,
                 sigma0: float = 0.25, mean0=None, **kw):
        super().__init__(pop_size, protocol, n_select, **kw)
        self.sigma0 = sigma0
        self.mean0 = mean0

    def _setup(self):
        n = self.space.dim
        self.n = n
        if self._initial:
            self.mean = self.space.normalize(np.mean(np.asarray(self._initial, float), axis=0))
        elif self.mean0 is not None:
            self.mean = self.space.normalize(self.mean0)
        else:
            self.mean = np.full(n, 0.5)
        self.sigma = self.sigma0
        self.C = np.eye(n)
        self.pc = np.zeros(n)
        self.ps = np.zeros(n)
        self.B = np.eye(n)
        self.D = np.ones(n)
        self.chiN = np.sqrt(n) * (1 - 1 / (4 * n) + 1 / (21 * n * n))
        self.eigen_eval = 0
        self.counteval = 0
        self._sample()

    def _params(self, mu: int, weights=None):
        n = self.n
        if weights is None:
            w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1))
        else:
            w = np.asarray(weights, float)
        w = w / w.sum()
        mueff = 1.0 / np.sum(w ** 2)
        cc = (4 + mueff / n) / (n + 4 + 2 * mueff / n)
        cs = (mueff + 2) / (n + mueff + 5)
        c1 = 2 / ((n + 1.3) ** 2 + mueff)
        cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((n + 2) ** 2 + mueff))
        damps = 1 + 2 * max(0.0, np.sqrt((mueff - 1) / (n + 1)) - 1) + cs
        return w, mueff, cc, cs, c1, cmu, damps

    def _sample(self):
        lam = self.pop_size
        self._arz = self.rng.standard_normal((lam, self.n))
        Y = self._arz @ np.diag(self.D) @ self.B.T
        X = self.mean + self.sigma * Y
        if self._bias is not None:
            X = X + self._bias
        X = reflect(X)
        self._population = [self.new(z=x, origin="cma", params={"sigma": self.sigma}) for x in X]

    def ask(self) -> Query:
        return self.make_query(self._population)

    def tell(self, feedback: Feedback, query: Query) -> None:
        inds = self.resolved(feedback, query)
        if feedback.stop and not feedback.chosen(query):
            return
        if feedback.kind in ("select", "edit"):
            sel = feedback.chosen(query)
            if not sel:
                sel = feedback.order(query)[:1]
            ordered = sel
            weights = np.ones(len(sel))
        else:
            order = feedback.order(query)
            mu = max(1, len(order) // 2)
            if feedback.kind == "rank" and feedback.ranking:
                mu = max(1, min(mu, len(feedback.ranking)))
            ordered = order[:mu]
            weights = None
        mu = len(ordered)
        w, mueff, cc, cs, c1, cmu, damps = self._params(mu, weights)
        Z = np.array([self.z(inds[i]) for i in ordered])
        old = self.mean.copy()
        self.mean = (w[:, None] * Z).sum(0)
        y_w = (self.mean - old) / self.sigma
        invsqrtC = self.B @ np.diag(1 / self.D) @ self.B.T
        self.ps = (1 - cs) * self.ps + np.sqrt(cs * (2 - cs) * mueff) * (invsqrtC @ y_w)
        self.counteval += self.pop_size
        hsig = np.linalg.norm(self.ps) / np.sqrt(1 - (1 - cs) ** (2 * self.counteval / self.pop_size)) / self.chiN \
            < 1.4 + 2 / (self.n + 1)
        self.pc = (1 - cc) * self.pc + hsig * np.sqrt(cc * (2 - cc) * mueff) * y_w
        Y = (Z - old) / self.sigma
        self.C = ((1 - c1 - cmu) * self.C + c1 * (np.outer(self.pc, self.pc) + (1 - hsig) * cc * (2 - cc) * self.C)
                  + cmu * (w[:, None, None] * np.einsum("ki,kj->kij", Y, Y)).sum(0))
        self.sigma *= np.exp((cs / damps) * (np.linalg.norm(self.ps) / self.chiN - 1))
        self.sigma = float(np.clip(self.sigma, 1e-4, 0.6))
        self.C = np.triu(self.C) + np.triu(self.C, 1).T
        Dsq, self.B = np.linalg.eigh(self.C)
        self.D = np.sqrt(np.clip(Dsq, 1e-12, None))
        self._best = inds[ordered[0]]
        self.generation += 1
        self._sample()
        self._decay_bias()

    def mean_genome(self) -> np.ndarray:
        """Current mean of the search distribution in natural units."""
        return self.space.denormalize(self.mean)


class InteractivePSO(Strategy):
    """Interactive particle swarm optimization (IPSO; Madár, Abonyi and Szeifert, 2005).

    The evaluator looks at the current positions of the particles and chooses
    the best one(s). The top choice becomes the global guide (*gbest*); every
    chosen particle stores its position as its personal best (*pbest*). The
    velocity update is the canonical one with the constriction-equivalent
    coefficients ``w=0.7298``, ``c1=c2=1.49618`` (Eberhart and Shi, 2000).

    Parameters
    ----------
    pop_size : int
        Swarm size.
    w, c1, c2 : float
        Inertia and acceleration coefficients.
    vmax : float
        Velocity clamp in the unit cube.
    """

    protocols = ("select", "rank", "rate", "best_worst")

    def __init__(self, pop_size: int = 9, protocol: str | None = None, n_select: int | None = 1,
                 w: float = 0.7298, c1: float = 1.49618, c2: float = 1.49618, vmax: float = 0.2, **kw):
        super().__init__(pop_size, protocol, n_select, **kw)
        self.w, self.c1, self.c2, self.vmax = w, c1, c2, vmax

    def _setup(self):
        n = self.space.dim
        self._population = self.random_individuals(self.pop_size)
        self.X = np.array([self.z(p) for p in self._population])
        self.V = (self.rng.random((self.pop_size, n)) - 0.5) * 0.2
        self.P = self.X.copy()
        self.g = None

    def ask(self) -> Query:
        return self.make_query(self._population)

    def tell(self, feedback: Feedback, query: Query) -> None:
        inds = self.resolved(feedback, query)
        if feedback.stop and not feedback.chosen(query):
            return
        order = feedback.order(query)
        chosen = feedback.chosen(query) or order[:1]
        pos = {p.id: k for k, p in enumerate(self._population)}
        for c in chosen:
            if c in pos:
                self.P[pos[c]] = self.z(inds[c])
        lead = chosen[0]
        self.g = self.z(inds[lead]).copy()
        self._best = inds[lead]
        r1 = self.rng.random(self.X.shape)
        r2 = self.rng.random(self.X.shape)
        self.V = self.w * self.V + self.c1 * r1 * (self.P - self.X) + self.c2 * r2 * (self.g - self.X)
        if self._bias is not None:
            self.V += self._bias
        self.V = np.clip(self.V, -self.vmax, self.vmax)
        Xn = self.X + self.V
        hit = (Xn < 0) | (Xn > 1)
        self.V[hit] *= -0.5
        self.X = reflect(Xn)
        self.generation += 1
        old = self._population
        self._population = [self.new(z=self.X[k], parents=(old[k].id,), origin="pso") for k in range(self.pop_size)]
        self._decay_bias()


class InteractiveDE(Strategy):
    """Interactive differential evolution with pairwise trial-versus-target duels.

    Each generation builds one trial vector per target (DE/rand/1/bin or
    DE/current-to-best/1/bin; Storn and Price, 1997). Classical DE replaces a
    target if its trial is not worse, i.e. it only needs *pairwise* judgments,
    which people and LLM judges give most reliably. The duels of a generation
    are asked in one ``pairs`` query (or in chunks of ``pairs_per_query``).

    Parameters
    ----------
    pop_size : int
        Number of targets.
    F, CR : float
        Differential weight and crossover rate.
    variant : {"rand/1", "current-to-best/1"}
    pairs_per_query : int, optional
        Split the duels of a generation over several queries.
    """

    protocol = "pairs"
    protocols = ("pairs",)

    def __init__(self, pop_size: int = 8, F: float = 0.6, CR: float = 0.9, variant: str = "rand/1",
                 pairs_per_query: int | None = None, **kw):
        super().__init__(pop_size, "pairs", None, **kw)
        self.F, self.CR, self.variant = F, CR, variant
        self.pairs_per_query = pairs_per_query

    def _setup(self):
        self._population = self.random_individuals(self.pop_size)
        self._pending = []
        self._history = []
        self._make_trials()

    def _make_trials(self):
        pop = self._population
        Z = np.array([self.z(p) for p in pop])
        n, d = Z.shape
        best_i = self._best_index()
        trials = []
        for i in range(n):
            idx = [j for j in range(n) if j != i]
            a, b, c = self.rng.choice(idx, size=3, replace=len(idx) < 3)
            if self.variant == "current-to-best/1":
                v = Z[i] + self.F * (Z[best_i] - Z[i]) + self.F * (Z[a] - Z[b])
            else:
                v = Z[a] + self.F * (Z[b] - Z[c])
            jr = self.rng.integers(d)
            mask = (self.rng.random(d) < self.CR)
            mask[jr] = True
            u = np.where(mask, v, Z[i])
            trials.append(self.new(z=self._biased(u), parents=(pop[i].id, pop[a].id, pop[b].id), origin="de"))
        self._trials = trials
        duels = list(range(n))
        k = self.pairs_per_query or n
        self._pending = [duels[s:s + k] for s in range(0, n, k)]

    def _best_index(self) -> int:
        if not self._history:
            return 0
        ids = [p.id for p in self._population]
        s = bt_scores(self._history, ids)
        return int(np.argmax([s[i] for i in ids]))

    def ask(self) -> Query:
        chunk = self._pending[0]
        items, pairs = [], []
        for i in chunk:
            items += [self._population[i], self._trials[i]]
            pairs.append((len(items) - 2, len(items) - 1))
        q = self.make_query(items, "pairs", pairs=pairs)
        q.meta["duels"] = list(chunk)
        return q

    def tell(self, feedback: Feedback, query: Query) -> None:
        chunk = query.meta.get("duels", self._pending[0])
        res = {(a, b): o for a, b, o in feedback.pair_results}
        self._history += feedback.to_pairs(query)
        for i in chunk:
            tgt, tri = self._population[i], self._trials[i]
            o = res.get((tgt.id, tri.id))
            if o is None and (tri.id, tgt.id) in res:
                o = 1 - res[(tri.id, tgt.id)]
            if o is None:
                continue
            if o < 0.5 or (o == 0.5 and self.rng.random() < 0.5):
                self._population[i] = tri
        self._pending.pop(0)
        if feedback.stop:
            return
        ids = [p.id for p in self._population]
        if self._history:
            s = bt_scores(self._history, ids)
            self._best = self._population[int(np.argmax([s[i] for i in ids]))]
        if not self._pending:
            self.generation += 1
            self._make_trials()
            self._decay_bias()
