"""Interactive multi-objective search: NSGA-II steered by chosen Pareto representatives."""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..core.operators import polynomial_mutation, sbx
from .base import Strategy

__all__ = ["InteractiveNSGA2", "non_dominated_sort", "crowding_distance"]


def non_dominated_sort(F: np.ndarray) -> list[list[int]]:
    """Fast non-dominated sorting (Deb et al., 2002) for minimization."""
    n = len(F)
    S = [[] for _ in range(n)]
    cnt = np.zeros(n, int)
    fronts = [[]]
    for p in range(n):
        for q in range(n):
            if p == q:
                continue
            if np.all(F[p] <= F[q]) and np.any(F[p] < F[q]):
                S[p].append(q)
            elif np.all(F[q] <= F[p]) and np.any(F[q] < F[p]):
                cnt[p] += 1
        if cnt[p] == 0:
            fronts[0].append(p)
    i = 0
    while fronts[i]:
        nxt = []
        for p in fronts[i]:
            for q in S[p]:
                cnt[q] -= 1
                if cnt[q] == 0:
                    nxt.append(q)
        i += 1
        fronts.append(nxt)
    return fronts[:-1]


def crowding_distance(F: np.ndarray) -> np.ndarray:
    n, m = F.shape
    d = np.zeros(n)
    for j in range(m):
        o = np.argsort(F[:, j])
        d[o[0]] = d[o[-1]] = np.inf
        span = F[o[-1], j] - F[o[0], j]
        if span <= 0:
            continue
        d[o[1:-1]] += (F[o[2:], j] - F[o[:-2], j]) / span
    return d


class InteractiveNSGA2(Strategy):
    """NSGA-II whose diversity preservation is steered by the evaluator's choices.

    For problems with explicit objectives (``problem.objectives`` and
    ``problem.objective_senses``) an inner NSGA-II (Deb et al., 2002) runs
    ``inner_generations`` generations between two interactions. The query
    shows ``pop_size`` representatives of the first front; the normalized
    objective vectors of the chosen ones define a reference point and, as in
    R-NSGA-II (Deb and Sundar, 2006), the distance to it replaces the crowding
    distance as the secondary sorting criterion. Objective trade-offs are thus
    computed numerically while the subjective part of the decision (how the
    responses look, which compromise is acceptable) stays with the person.
    """

    protocols = ("select", "rank", "rate", "best_worst")

    def __init__(self, pop_size: int = 8, protocol: str | None = None, n_select: int | None = None,
                 inner_size: int = 40, inner_generations: int = 5, **kw):
        super().__init__(pop_size, protocol, n_select, **kw)
        self.inner_size = inner_size
        self.inner_generations = inner_generations

    def _F(self, inds):
        senses = getattr(self.problem, "objective_senses", None)
        rows = []
        for ind in inds:
            if "_F" not in ind.meta:
                obj = self.problem.objectives(ind.genome)
                names = list(senses) if senses else list(obj)
                ind.meta["_F"] = np.array([-obj[k] * senses[k] if senses else obj[k] for k in names], float)
                ind.meta["objectives"] = obj
            rows.append(ind.meta["_F"])
        return np.array(rows)

    def _setup(self):
        if not self.problem.objectives_names():
            raise TypeError("InteractiveNSGA2 needs a problem with explicit objectives")
        self.ref = None
        self.inner = self.random_individuals(self.inner_size, origin="nsga2")
        self._evolve()

    def _secondary(self, F, front):
        if self.ref is None:
            return crowding_distance(F[front])
        lo, hi = F.min(0), F.max(0)
        Fn = (F[front] - lo) / np.maximum(hi - lo, 1e-12)
        return -np.linalg.norm(Fn - self.ref, axis=1)

    def _survive(self, inds):
        F = self._F(inds)
        out = []
        for front in non_dominated_sort(F):
            if len(out) + len(front) <= self.inner_size:
                out += front
            else:
                sec = self._secondary(F, front)
                order = np.argsort(-sec)
                out += [front[k] for k in order[: self.inner_size - len(out)]]
                break
        return [inds[k] for k in out]

    def _evolve(self):
        for _ in range(self.inner_generations):
            kids = []
            for _ in range(self.inner_size):
                a, b = self.rng.choice(len(self.inner), 2, replace=False)
                z = sbx(self.z(self.inner[a]), self.z(self.inner[b]), self.rng)
                z = polynomial_mutation(z, self.rng)
                kids.append(self.new(z=self._biased(z), parents=(self.inner[a].id, self.inner[b].id), origin="nsga2"))
            self.inner = self._survive(self.inner + kids)
        F = self._F(self.inner)
        front = non_dominated_sort(F)[0]
        k = min(self.pop_size, len(front))
        lo, hi = F.min(0), F.max(0)
        Fn = (F[front] - lo) / np.maximum(hi - lo, 1e-12)
        sel = [int(np.argmin(Fn.sum(1)))]
        while len(sel) < k:
            d = np.min(np.linalg.norm(Fn[:, None, :] - Fn[None, sel, :], axis=2), axis=1)
            d[sel] = -1
            sel.append(int(np.argmax(d)))
        reps = [self.inner[front[i]] for i in sel]
        rest = [ind for ind in self.inner if ind not in reps]
        while len(reps) < self.pop_size and rest:
            reps.append(rest.pop(0))
        self._population = reps

    def ask(self) -> Query:
        return self.make_query(self._population)

    def tell(self, feedback: Feedback, query: Query) -> None:
        chosen = feedback.chosen(query) or feedback.order(query)[:1]
        if feedback.stop and not feedback.chosen(query):
            return
        inds = self.resolved(feedback, query)
        F = self._F(self.inner + [inds[c] for c in chosen])
        lo, hi = F.min(0), F.max(0)
        Fc = self._F([inds[c] for c in chosen])
        self.ref = ((Fc - lo) / np.maximum(hi - lo, 1e-12)).mean(0)
        self._best = inds[chosen[0]]
        self.inner = self._survive(self.inner + [inds[c] for c in chosen if inds[c] not in self.inner])
        self.generation += 1
        self._evolve()
        self._decay_bias()
