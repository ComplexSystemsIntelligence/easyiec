"""Surrogate-assisted interactive evolution (fatigue reduction).

The wrapped strategy proposes a large pool; a preference model trained on all
answers so far pre-screens it and only the most promising (or most uncertain)
candidates are shown. The answers for the hidden candidates are filled in by
the model (synthetic fitness; Llorà et al., 2005), and confident pairwise duels
are decided by the model without asking (comparison-based surrogate;
Loshchilov, Schoenauer and Sebag, 2010).
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..preference.models import KernelBT, LinearBT
from .base import Strategy

__all__ = ["SurrogateAssisted"]


class SurrogateAssisted(Strategy):
    """Wrap a strategy with a preference-model pre-screen.

    Parameters
    ----------
    inner : Strategy
        The search engine; its ``pop_size`` is the pool size.
    n_show : int
        Candidates shown to the evaluator per query.
    model : PreferenceModel, optional
        Default :class:`~easyiec.preference.KernelBT` (or :class:`LinearBT` for
        fewer than 15 comparisons).
    explore : float
        Weight of the predictive standard deviation in the screening score
        (upper confidence bound).
    features : {"genome", "phenotype"}
        Model inputs: normalized genomes or problem phenotype features.
    min_pairs : int
        Comparisons needed before the model is trusted.
    confidence : float
        Pair duels whose model probability exceeds this value are decided
        without asking.
    mode : {"screen", "preselect"}
        ``"screen"``: the inner population is a pool from which the
        ``n_show`` best-predicted candidates are shown, the others receive
        synthetic feedback (Llorà et al., 2005). ``"preselect"``: the inner
        strategy keeps its own population size; every new offspring competes
        with ``n_candidates - 1`` mutants of itself and only the best-predicted
        one is shown (pre-selection; Emmerich et al., 2002; Loshchilov et
        al., 2010).
    n_candidates : int
        Candidates per shown offspring in ``"preselect"`` mode.
    """

    def __init__(self, inner: Strategy, n_show: int = 6, model=None, explore: float = 0.5,
                 features: str = "genome", min_pairs: int = 10, confidence: float = 0.9, mode: str = "screen",
                 n_candidates: int = 4):
        if mode not in ("screen", "preselect"):
            raise ValueError("mode must be 'screen' or 'preselect'")
        if mode == "preselect":
            n_show = inner.pop_size
        super().__init__(n_show, inner.protocol, inner.n_select)
        self.mode = mode
        self.n_candidates = n_candidates
        self.inner = inner
        self.protocols = inner.protocols
        self.real_only = inner.real_only
        self.n_show = n_show
        self.model = model
        self.explore = explore
        self.features = features
        self.min_pairs = min_pairs
        self.confidence = confidence

    def setup(self, problem, rng=None, ids=None, initial=None):
        super().setup(problem, rng, ids, initial)
        self.inner.setup(problem, self.rng, self.ids, initial=initial)
        self._items = {}
        self._pairs = []
        self._trained = False
        return self

    def _vec(self, ind):
        if self.features == "phenotype":
            if "_sv" not in ind.meta:
                ind.meta["_sv"] = np.asarray(self.problem.features(ind.genome), float)
            return ind.meta["_sv"]
        return self.z(ind) if self.real else np.asarray(self.rep.vector(ind.genome), float)

    def _fit(self):
        if len(self._pairs) < self.min_pairs:
            self._trained = False
            return
        ids = sorted(self._items)
        pos = {i: k for k, i in enumerate(ids)}
        X = np.array([self._vec(self._items[i]) for i in ids])
        P = [(pos[a], pos[b], w) for a, b, w in self._pairs if a in pos and b in pos]
        m = self.model or (KernelBT() if len(P) >= 15 else LinearBT())
        self._model = m.fit(X, P)
        self._trained = True

    def _predict(self, inds):
        X = np.array([self._vec(i) for i in inds])
        return self._model.predict(X)

    @property
    def generation(self):
        return getattr(self.inner, "generation", 0) if hasattr(self, "inner") else 0

    @generation.setter
    def generation(self, v):
        pass

    def ask(self) -> Query:
        q = self.inner.ask()
        self._inner_q = q
        self._created += list(getattr(self.inner, "_created", []))
        self.inner._created = []
        if q.kind == "pairs":
            if not self._trained:
                self._auto = []
                return q
            auto, keep = [], []
            for a, b in q.pairs:
                p = self._model.prob(self._vec(q.items[a]), self._vec(q.items[b]))
                if p >= self.confidence:
                    auto.append((q.items[a].id, q.items[b].id, 1.0))
                elif p <= 1 - self.confidence:
                    auto.append((q.items[a].id, q.items[b].id, 0.0))
                else:
                    keep.append((a, b))
            self._auto = auto
            if not keep:
                keep = [q.pairs[0]]
                self._auto = [r for r in auto if r[:2] != (q.items[keep[0][0]].id, q.items[keep[0][1]].id)]
            used = sorted({i for p in keep for i in p})
            remap = {o: k for k, o in enumerate(used)}
            return Query("pairs", [q.items[i] for i in used], pairs=[(remap[a], remap[b]) for a, b in keep],
                         goal=q.goal, generation=q.generation, meta={**q.meta, "screened": True})
        items = q.items
        if self.mode == "preselect":
            return self._preselect(q)
        if len(items) <= self.n_show:
            self._shown = items
            return q
        if self._trained:
            mu, sd = self._predict(items)
            score = mu + self.explore * sd
            idx = np.argsort(-score)[: self.n_show]
        else:
            idx = self.rng.choice(len(items), self.n_show, replace=False)
        shown = [items[i] for i in sorted(idx)]
        self._shown = shown
        self._created += [it for it in items if it not in shown]
        n_sel = q.n_select if q.n_select is None else min(q.n_select, self.n_show)
        return Query(q.kind, shown, n_select=n_sel, scale=q.scale, goal=q.goal, generation=q.generation,
                     meta={**q.meta, "screened": True, "pool": len(items)})

    def _preselect(self, q: Query) -> Query:
        """Replace each new offspring by the best-predicted of itself and ``n_candidates - 1`` mutants."""
        if not self._trained or not self.real or self.n_candidates < 2:
            return q
        sigma = float(np.mean(getattr(self.inner, "sigma", 0.08)))
        new_items, n_rep = [], 0
        for it in q.items:
            if it.id in self._items:              # a survivor the evaluator has already seen
                new_items.append(it)
                continue
            z0 = self.z(it)
            cands = [it] + [self.new(z=np.clip(z0 + sigma * self.rng.standard_normal(z0.size), 0, 1),
                                     parents=it.parents, origin=it.origin, params=dict(it.params))
                            for _ in range(self.n_candidates - 1)]
            mu, sd = self._predict(cands)
            k = int(np.argmax(mu + self.explore * sd))
            new_items.append(cands[k])
            n_rep += k > 0
            self._created += [c for j, c in enumerate(cands) if j != k and c is not it]
            if k > 0:
                self._created.append(it)
        if hasattr(self.inner, "_population") and len(self.inner._population) == len(q.items):
            self.inner._population = list(new_items)
        q2 = Query(q.kind, new_items, pairs=q.pairs, n_select=q.n_select, scale=q.scale, line_t=q.line_t, goal=q.goal,
                   generation=q.generation, meta={**q.meta, "preselected": n_rep})
        self._inner_q = q2
        return q2

    def tell(self, feedback: Feedback, query: Query) -> None:
        for it in query.items:
            self._items[it.id] = it
        for new in feedback.meta.get("edited_individuals", {}).values():
            self._items[new.id] = new
        self._pairs += feedback.to_pairs(query)
        self._fit()
        q = self._inner_q
        if q.kind == "pairs":
            fb = Feedback(q.id, "pairs", feedback.evaluator,
                          pair_results=list(feedback.pair_results) + list(getattr(self, "_auto", [])),
                          stop=feedback.stop, meta=feedback.meta, comment=feedback.comment)
            self.inner.tell(fb, q)
            self._best = self.inner.best()
            return
        if query is q:
            self.inner.tell(feedback, q)
            self._best = self.inner.best()
            return
        shown_u = feedback.utilities(query)
        ids = q.ids
        if self._trained:
            mu, _ = self._predict(q.items)
            lo, hi = mu.min(), mu.max()
            pred = {it.id: 0.85 * (m - lo) / (hi - lo + 1e-12) for it, m in zip(q.items, mu)}
        else:
            pred = {i: 0.0 for i in ids}
        util = {i: (shown_u[i] if i in shown_u else pred[i]) for i in ids}
        if q.kind == "rate":
            lo, hi = q.scale
            fb = Feedback(q.id, "rate", feedback.evaluator, ratings={i: lo + u * (hi - lo) for i, u in util.items()},
                          stop=feedback.stop, meta=feedback.meta, comment=feedback.comment)
        elif q.kind == "rank":
            fb = Feedback(q.id, "rank", feedback.evaluator, ranking=sorted(ids, key=lambda i: -util[i]),
                          stop=feedback.stop, meta=feedback.meta, comment=feedback.comment)
        else:
            chosen = feedback.chosen(query)
            thr = min([pred.get(c, 1.0) for c in chosen], default=1.0)
            extra = [i for i in ids if i not in shown_u and pred[i] >= thr and self._trained]
            if q.n_select:
                extra = sorted(extra, key=lambda i: -pred[i])[: max(q.n_select - len(chosen), 0)]
            fb = Feedback(q.id, q.kind if q.kind != "best_worst" else "select", feedback.evaluator,
                          selected=list(feedback.selected) + extra + ([feedback.best] if feedback.best is not None else []),
                          keep=list(feedback.keep), stop=feedback.stop, meta=feedback.meta, comment=feedback.comment)
            if q.kind == "best_worst":
                fb.kind = "best_worst"
                fb.best = feedback.best
                fb.worst = feedback.worst
        self.inner.tell(fb, q)
        self._best = self.inner.best()

    def steer(self, direction):
        self.inner.steer(direction)

    def population(self):
        return self.inner.population()
