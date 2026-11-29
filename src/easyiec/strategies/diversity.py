"""Quality-diversity and novelty-driven interactive strategies.

* :class:`InteractiveMAPElites` — a MAP-Elites archive (Mouret and Clune, 2015)
  whose cells are filled for free and contested by pairwise duels between a
  challenger and the cell's elite, in the spirit of Interactive Constrained
  MAP-Elites (Alvarez et al., 2019).
* :class:`NoveltyIEC` — offspring of the chosen candidates filtered for
  novelty before they are shown, combining user selection with novelty search
  (Lehman and Stanley, 2011; Woolley and Stanley, 2012).
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..core.operators import CROSSOVERS
from ..preference.aggregation import bt_scores
from .base import Strategy

__all__ = ["InteractiveMAPElites", "NoveltyIEC"]


class InteractiveMAPElites(Strategy):
    """Interactive MAP-Elites.

    The behaviour space is the problem's 2-D :meth:`~easyiec.core.problem.Problem.descriptor`
    discretized into ``bins × bins`` cells. Offspring that land in empty cells
    enter the archive without any evaluation (a large saving of human effort);
    offspring that land in occupied cells are asked as duels against the
    resident elite. When a generation produces no duel, the evaluator is shown
    a sample of elites to mark favourites, which are then preferred as parents.

    Parameters
    ----------
    bins : int
        Cells per descriptor axis.
    batch : int
        Offspring per generation.
    n_init : int
        Random individuals that seed the archive.
    sigma : float
        Mutation step in the unit cube.
    max_pairs : int
        Upper bound of duels per query.
    """

    protocol = "pairs"
    protocols = ("pairs",)
    real_only = False

    def __init__(self, bins: int = 6, batch: int = 12, n_init: int = 24, sigma: float = 0.1,
                 crossover_rate: float = 0.3, max_pairs: int = 6, gallery: int = 9, **kw):
        super().__init__(gallery, "pairs", None, **kw)
        self.bins, self.batch, self.n_init = bins, batch, n_init
        self.sigma, self.crossover_rate, self.max_pairs = sigma, crossover_rate, max_pairs

    def _setup(self):
        self.archive: dict[tuple, object] = {}
        self.curiosity: dict[int, float] = {}
        self._history: list = []
        self._queue: list = []
        self._place(self.random_individuals(self.n_init))

    def cell(self, ind) -> tuple:
        if "_cell" not in ind.meta:
            desc = self.problem.descriptor(ind.genome)
            ind.meta["descriptor"] = desc
            ind.meta["_cell"] = tuple(np.minimum((np.asarray(desc) * self.bins).astype(int), self.bins - 1))
        return ind.meta["_cell"]

    def _place(self, inds):
        for ind in inds:
            c = self.cell(ind)
            if c not in self.archive:
                self.archive[c] = ind
                self._created.append(ind)
            else:
                self._queue.append(ind)

    def _offspring(self):
        elites = list(self.archive.values())
        w = np.array([1.0 + self.curiosity.get(e.id, 0.0) for e in elites])
        p = w / w.sum()
        out = []
        for _ in range(self.batch):
            a = elites[self.rng.choice(len(elites), p=p)]
            if self.real:
                za = self.z(a)
                if len(elites) > 1 and self.rng.random() < self.crossover_rate:
                    b = elites[self.rng.choice(len(elites), p=p)]
                    za = CROSSOVERS["blx"](za, self.z(b), self.rng)
                    par = (a.id, b.id)
                else:
                    par = (a.id,)
                out.append(self.new(z=self._biased(za + self.sigma * self.rng.standard_normal(za.size)),
                                    parents=par, origin="map-elites"))
            else:
                out.append(self.new(genome=self.rep.mutate(a.genome, self.rng), parents=(a.id,), origin="map-elites"))
        return out

    def ask(self) -> Query:
        tries = 0
        while not self._queue and tries < 4:
            self._place(self._offspring())
            tries += 1
        if self._queue:
            chal = self._queue[: self.max_pairs]
            items, pairs = [], []
            for c in chal:
                e = self.archive[self.cell(c)]
                for x in (e, c):
                    if x not in items:
                        items.append(x)
                pairs.append((items.index(e), items.index(c)))
            q = self.make_query(items, "pairs", pairs=pairs)
            q.meta["challengers"] = [c.id for c in chal]
            self._population = items
            return q
        elites = list(self.archive.values())
        k = min(self.pop_size, len(elites))
        pick = [elites[i] for i in self.rng.choice(len(elites), size=k, replace=False)]
        self._population = pick
        q = self.make_query(pick, "select", n_select=None)
        q.meta["favourites"] = True
        return q

    def tell(self, feedback: Feedback, query: Query) -> None:
        if query.meta.get("favourites"):
            for i in feedback.chosen(query):
                self.curiosity[i] = self.curiosity.get(i, 0.0) + 2.0
        else:
            res = {}
            for a, b, o in feedback.pair_results:
                res[(a, b)] = o
                res[(b, a)] = 1 - o
            self._history += feedback.to_pairs(query)
            chal_ids = set(query.meta.get("challengers", []))
            for c in [x for x in self._queue if x.id in chal_ids]:
                cell = self.cell(c)
                e = self.archive[cell]
                o = res.get((c.id, e.id))
                if o is not None and (o > 0.5 or (o == 0.5 and self.rng.random() < 0.5)):
                    self.archive[cell] = c
                    self.curiosity[c.id] = self.curiosity.get(e.id, 0.0) + 1.0
                else:
                    self.curiosity[e.id] = self.curiosity.get(e.id, 0.0) + 0.5
            self._queue = [x for x in self._queue if x.id not in chal_ids]
        ids = [e.id for e in self.archive.values()]
        if self._history:
            s = bt_scores(self._history, ids)
            best = max(ids, key=lambda i: s[i] + 0.01 * self.curiosity.get(i, 0))
            self._best = next(e for e in self.archive.values() if e.id == best)
        self.generation += 1
        self._decay_bias()

    def population(self):
        return list(self.archive.values())

    def coverage(self) -> float:
        """Fraction of filled cells."""
        return len(self.archive) / self.bins ** 2


class NoveltyIEC(Strategy):
    """Interactive evolution with a novelty filter.

    From the chosen candidates a pool of ``pool_factor × pop_size`` offspring is
    generated; the shown gallery is the greedy max–min selection of the pool by
    novelty (mean distance to the ``k`` nearest neighbours among everything shown
    so far) mixed with closeness to the parents (weight ``1 - novelty_weight``).
    This keeps the gallery varied, a known remedy for premature convergence
    of IEC under small populations.
    """

    protocols = ("select", "rank", "rate", "best_worst")
    real_only = False

    def __init__(self, pop_size: int = 9, protocol: str | None = None, n_select: int | None = None,
                 pool_factor: int = 4, novelty_weight: float = 0.5, k: int = 5, sigma: float = 0.12, **kw):
        super().__init__(pop_size, protocol, n_select, **kw)
        self.pool_factor, self.novelty_weight, self.k, self.sigma = pool_factor, novelty_weight, k, sigma

    def _vec(self, ind):
        if "_nv" not in ind.meta:
            try:
                ind.meta["_nv"] = np.asarray(self.problem.features(ind.genome), float)
            except Exception:  # noqa: BLE001
                ind.meta["_nv"] = self.z(ind) if self.real else np.asarray(self.rep.vector(ind.genome), float)
        return ind.meta["_nv"]

    def _setup(self):
        self._population = self.random_individuals(self.pop_size)
        self.archive = []

    def ask(self) -> Query:
        return self.make_query(self._population)

    def tell(self, feedback: Feedback, query: Query) -> None:
        inds = self.resolved(feedback, query)
        self.archive += [self._vec(i) for i in query.items]
        chosen = feedback.chosen(query) or feedback.order(query)[:2]
        edited = feedback.meta.get("edited_individuals", {})
        parents = [edited.get(c, inds.get(c)) for c in chosen]
        parents = [p for p in parents if p is not None]
        if not parents or (feedback.stop and not chosen):
            return
        self._best = parents[0]
        self.generation += 1
        pool = []
        for _ in range(self.pool_factor * self.pop_size):
            p = parents[self.rng.integers(len(parents))]
            if self.real:
                pool.append(self.new(z=self.mutate_genome(p, self.sigma), parents=(p.id,), origin="novelty"))
            else:
                pool.append(self.new(genome=self.rep.mutate(p.genome, self.rng), parents=(p.id,), origin="novelty"))
        A = np.array(self.archive)
        V = np.array([self._vec(c) for c in pool])
        P = np.array([self._vec(p) for p in parents])
        scale = np.std(A, axis=0) + 1e-6
        dA = np.linalg.norm((V[:, None, :] - A[None, :, :]) / scale, axis=2)
        kk = min(self.k, A.shape[0])
        nov = np.sort(dA, axis=1)[:, :kk].mean(1)
        dP = np.linalg.norm((V[:, None, :] - P[None, :, :]) / scale, axis=2).min(1)
        nov = (nov - nov.min()) / (np.ptp(nov) + 1e-12)
        close = 1 - (dP - dP.min()) / (np.ptp(dP) + 1e-12)
        score = self.novelty_weight * nov + (1 - self.novelty_weight) * close
        keep = [p for p in parents[:1]]
        sel = []
        cand = list(np.argsort(-score))
        while len(sel) < self.pop_size - len(keep) and cand:
            if not sel:
                sel.append(cand.pop(0))
                continue
            dmin = np.array([np.min(np.linalg.norm((V[c] - V[sel]) / scale, axis=1)) for c in cand])
            mix = score[cand] + 0.5 * dmin / (dmin.max() + 1e-12)
            sel.append(cand.pop(int(np.argmax(mix))))
        self._population = keep + [pool[i] for i in sel]
        self._decay_bias()
