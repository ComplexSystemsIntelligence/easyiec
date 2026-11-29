"""Individuals (candidate solutions) and their identity bookkeeping."""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any

import numpy as np

__all__ = ["Individual", "IdFactory"]


class IdFactory:
    """Monotone integer identifiers shared by a strategy and its session."""

    def __init__(self, start: int = 0):
        self._it = itertools.count(start)
        self.last = start - 1

    def __call__(self) -> int:
        self.last = next(self._it)
        return self.last

    def reset(self, start: int):
        self._it = itertools.count(start)
        self.last = start - 1


@dataclass(eq=False)
class Individual:
    """A candidate solution shown to an evaluator.

    Attributes
    ----------
    genome : Any
        Natural-unit genome (``numpy.ndarray`` for real-coded problems, a string
        or a list for text problems).
    id : int
        Identifier unique within a session.
    generation : int
        Iteration of the strategy that created the individual.
    parents : tuple of int
        Identifiers of the parents (empty for the initial population).
    origin : str
        Variation operator that produced it (``"init"``, ``"crossover"``,
        ``"mutation"``, ``"edit"``, ``"llm"``, ``"pso"``, ...).
    params : dict
        Strategy parameters carried by the individual (e.g. ES step sizes).
    meta : dict
        Free annotations: oracle utility, phenotype features, cached images.
    """

    genome: Any
    id: int = -1
    generation: int = 0
    parents: tuple = ()
    origin: str = "init"
    params: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)

    def __repr__(self) -> str:
        g = self.genome
        if isinstance(g, np.ndarray):
            gs = np.array2string(g[:4], precision=3, separator=", ") + ("…" if g.size > 4 else "")
        else:
            gs = repr(g)[:40]
        return f"Individual(id={self.id}, gen={self.generation}, origin={self.origin!r}, genome={gs})"

    def copy(self, **changes) -> Individual:
        g = self.genome.copy() if isinstance(self.genome, np.ndarray) else self.genome
        out = Individual(genome=g, id=self.id, generation=self.generation, parents=tuple(self.parents),
                         origin=self.origin, params={k: (v.copy() if isinstance(v, np.ndarray) else v)
                                                    for k, v in self.params.items()},
                         meta=dict(self.meta))
        for k, v in changes.items():
            setattr(out, k, v)
        return out

    def to_dict(self) -> dict:
        def conv(v):
            if isinstance(v, np.ndarray):
                return v.tolist()
            if isinstance(v, (np.floating, np.integer)):
                return v.item()
            return v
        meta = {k: conv(v) for k, v in self.meta.items() if not k.startswith("_")}
        return {"id": self.id, "genome": conv(self.genome), "generation": self.generation,
                "parents": list(self.parents), "origin": self.origin,
                "params": {k: conv(v) for k, v in self.params.items()}, "meta": meta}

    @classmethod
    def from_dict(cls, d: dict, array: bool = True) -> Individual:
        g = d["genome"]
        if array and isinstance(g, list) and all(isinstance(v, (int, float)) for v in g):
            g = np.asarray(g, dtype=float)
        params = {k: (np.asarray(v) if isinstance(v, list) else v) for k, v in d.get("params", {}).items()}
        return cls(genome=g, id=d["id"], generation=d.get("generation", 0), parents=tuple(d.get("parents", ())),
                   origin=d.get("origin", "init"), params=params, meta=dict(d.get("meta", {})))
