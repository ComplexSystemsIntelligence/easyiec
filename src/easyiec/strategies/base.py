"""Common machinery of interactive search strategies (ask–tell interface)."""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..core.individual import IdFactory, Individual
from ..core.operators import reflect

__all__ = ["Strategy"]


class Strategy:
    """Base class of interactive strategies.

    A strategy proposes candidates with :meth:`ask` (a :class:`Query`) and learns
    from the answer with :meth:`tell`. Real-coded strategies work in the unit
    cube of ``problem.space``; strategies that only use variation operators
    (:class:`InteractiveGA`, :class:`Watchmaker`, :class:`InteractiveMAPElites`,
    :class:`NoveltyIEC`, :class:`RandomSearch`) also accept structured genomes
    through ``problem.representation``.

    Parameters
    ----------
    pop_size : int
        Candidates per query (the gallery size).
    protocol : str, optional
        Feedback protocol requested from the evaluator (default: the
        strategy's :attr:`protocol`).
    n_select : int, optional
        Number of candidates to choose in ``select`` queries (``None``: free).
    scale : (float, float)
        Rating scale of ``rate`` queries.
    steer_decay : float
        Multiplicative decay per generation of a verbal-steering bias.
    """

    protocol = "select"
    protocols: tuple = ("select", "rank", "rate", "best_worst")
    real_only = True

    def __init__(self, pop_size: int = 9, protocol: str | None = None, n_select: int | None = None,
                 scale=(1.0, 10.0), steer_decay: float = 0.5):
        self.pop_size = int(pop_size)
        if protocol is not None:
            if protocol not in self.protocols:
                raise ValueError(f"{type(self).__name__} supports protocols {self.protocols}, not {protocol!r}")
            self.protocol = protocol
        self.n_select = n_select
        self.scale = tuple(scale)
        self.steer_decay = steer_decay
        self.generation = 0
        self._best: Individual | None = None
        self._population: list[Individual] = []
        self._created: list[Individual] = []
        self._bias = None

    # ------------------------------------------------------------------ setup
    def setup(self, problem, rng: np.random.Generator | None = None, ids: IdFactory | None = None, initial=None):
        """Bind to a problem; called by :class:`~easyiec.Session`."""
        self.problem = problem
        self.space = problem.space
        self.rep = getattr(problem, "representation", None)
        if self.real_only and self.space is None:
            raise TypeError(f"{type(self).__name__} needs a real-coded problem (problem.space)")
        self.rng = rng if rng is not None else np.random.default_rng()
        self.ids = ids if ids is not None else IdFactory()
        self.generation = 0
        self._best = None
        self._population = []
        self._created = []
        self._bias = None
        self._initial = list(initial) if initial is not None else []
        self._setup()
        return self

    def _setup(self):
        pass

    # ------------------------------------------------------------------ genomes
    @property
    def real(self) -> bool:
        return self.space is not None

    def z(self, ind: Individual) -> np.ndarray:
        """Normalized genome of a real-coded individual (cached)."""
        zz = ind.meta.get("_z")
        if zz is None:
            zz = self.space.normalize(ind.genome)
            ind.meta["_z"] = zz
        return zz

    def new(self, z=None, genome=None, parents=(), origin: str = "init", params: dict | None = None,
            generation: int | None = None) -> Individual:
        """Create an individual from a unit-cube point ``z`` or a genome."""
        if genome is None:
            if z is None:
                raise ValueError("give z or genome")
            z = reflect(np.asarray(z, float))
            genome = self.problem.repair(self.space.denormalize(z))
        elif self.real:
            genome = self.problem.repair(np.asarray(genome, float))
        ind = Individual(genome=genome, id=self.ids(), generation=self.generation if generation is None else generation,
                         parents=tuple(parents), origin=origin, params=dict(params or {}))
        if self.real:
            ind.meta["_z"] = self.space.normalize(genome)
        return ind

    def random_individuals(self, n: int, origin: str = "init") -> list[Individual]:
        out = []
        seeds = self._initial[:n]
        self._initial = self._initial[n:]
        for g in seeds:
            out.append(self.new(genome=g, origin="seed"))
        for _ in range(n - len(out)):
            if self.real:
                out.append(self.new(genome=self.problem.random(self.rng), origin=origin))
            else:
                out.append(self.new(genome=self.rep.random(self.rng), origin=origin))
        return out

    def mutate_genome(self, ind: Individual, sigma: float = 0.1):
        if self.real:
            return self._biased(self.z(ind) + sigma * self.rng.standard_normal(self.space.dim))
        return self.rep.mutate(ind.genome, self.rng)

    def _biased(self, z):
        if self._bias is not None:
            z = z + self._bias
        return reflect(z)

    # ------------------------------------------------------------------ steering
    def steer(self, direction):
        """Add a verbal-steering bias (unit-cube displacement) to new offspring."""
        direction = np.asarray(direction, float)
        self._bias = direction if self._bias is None else self._bias + direction

    def _decay_bias(self):
        if self._bias is not None:
            self._bias = self._bias * self.steer_decay
            if np.linalg.norm(self._bias) < 1e-3:
                self._bias = None

    # ------------------------------------------------------------------ queries
    def make_query(self, items, kind: str | None = None, **kw) -> Query:
        kind = kind or self.protocol
        if kind == "select" and "n_select" not in kw:
            kw["n_select"] = self.n_select
        if kind == "rate":
            kw.setdefault("scale", self.scale)
        return Query(kind=kind, items=list(items), generation=self.generation, **kw)

    def resolved(self, feedback: Feedback, query: Query) -> dict[int, Individual]:
        """``{id: individual}`` for the query items with edits substituted (Lamarckian)."""
        out = {it.id: it for it in query.items}
        for old, new in feedback.meta.get("edited_individuals", {}).items():
            out[int(old)] = new
        return out

    # ------------------------------------------------------------------ interface
    def ask(self) -> Query:
        raise NotImplementedError

    def tell(self, feedback: Feedback, query: Query) -> None:
        raise NotImplementedError

    def best(self) -> Individual | None:
        return self._best

    def population(self) -> list[Individual]:
        return list(self._population)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(pop_size={self.pop_size}, protocol={self.protocol!r})"
