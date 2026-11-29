"""Search spaces: bounded boxes of real, integer and categorical genes.

Every real-coded strategy of easyiec works in the unit cube
:math:`\\mathbf z\\in[0,1]^d`; the problem sees the genome in natural units
:math:`\\mathbf x=\\mathcal T(\\mathbf z)`. The map :math:`\\mathcal T` is affine for
ordinary genes and logarithmic for genes declared with ``log=True`` (gains,
penalty weights, time constants). Integer and categorical genes are stored as
reals and decoded by rounding/flooring, so every strategy can handle them.
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

__all__ = ["Box"]


class Box:
    """Axis-aligned box :math:`[\\mathbf l,\\mathbf u]` with typed, named genes.

    Parameters
    ----------
    lower, upper : array-like of shape (d,)
        Bounds in natural units; ``upper > lower`` elementwise.
    names : sequence of str, optional
        Gene names (default ``x0, x1, ...``). Used in plots, prompts and exports.
    kinds : sequence of {"real", "int", "cat"}, optional
        Gene types; ``"cat"`` genes take values ``0, ..., n_cat-1`` decoded by
        flooring a real in ``[0, n_cat)``.
    log : sequence of bool, optional
        Logarithmic scaling between the bounds (requires positive bounds).
    categories : dict, optional
        ``{gene index: list of labels}`` for categorical genes.
    units : sequence of str, optional
        Physical units shown in descriptions.

    Examples
    --------
    >>> b = Box([0, 1e-2], [1, 10], names=["mix", "gain"], log=[False, True])
    >>> z = b.normalize([0.5, 0.1]); [round(float(v), 4) for v in z]
    [0.5, 0.3333]
    >>> [round(float(v), 4) for v in b.denormalize(z)]
    [0.5, 0.1]
    """

    def __init__(self, lower, upper, names: Sequence[str] | None = None, kinds: Sequence[str] | None = None,
                 log: Sequence[bool] | None = None, categories: dict | None = None, units: Sequence[str] | None = None):
        self.lower = np.asarray(lower, dtype=float).ravel()
        self.upper = np.asarray(upper, dtype=float).ravel()
        if self.lower.shape != self.upper.shape:
            raise ValueError("lower and upper must have the same length")
        if np.any(self.upper <= self.lower):
            raise ValueError("upper must be greater than lower for every gene")
        d = self.lower.size
        self.names = list(names) if names is not None else [f"x{i}" for i in range(d)]
        self.kinds = list(kinds) if kinds is not None else ["real"] * d
        self.log = np.asarray(log if log is not None else [False] * d, dtype=bool)
        self.categories = dict(categories or {})
        self.units = list(units) if units is not None else [""] * d
        if not (len(self.names) == len(self.kinds) == self.log.size == len(self.units) == d):
            raise ValueError("names, kinds, log and units must have one entry per gene")
        if np.any(self.log & (self.lower <= 0)):
            raise ValueError("log-scaled genes need positive bounds")
        for i, k in enumerate(self.kinds):
            if k not in ("real", "int", "cat"):
                raise ValueError(f"unknown gene kind {k!r}")
            if k == "cat" and i not in self.categories:
                n = int(round(self.upper[i] - self.lower[i]))
                self.categories[i] = [str(c) for c in range(n)]

    # ------------------------------------------------------------------ basics
    @property
    def dim(self) -> int:
        """Number of genes :math:`d`."""
        return self.lower.size

    def __len__(self) -> int:
        return self.dim

    def __repr__(self) -> str:
        return f"Box(dim={self.dim}, names={self.names[:6]}{'...' if self.dim > 6 else ''})"

    def _lo_hi(self):
        lo = np.where(self.log, np.log(np.where(self.log, self.lower, 1.0)), self.lower)
        hi = np.where(self.log, np.log(np.where(self.log, self.upper, 1.0)), self.upper)
        return lo, hi

    def normalize(self, x) -> np.ndarray:
        """Map natural-unit genomes to the unit cube (works row-wise on 2-D input)."""
        x = np.asarray(x, dtype=float)
        lo, hi = self._lo_hi()
        if np.any(self.log):
            v = np.array(x, dtype=float, copy=True)
            idx = np.flatnonzero(self.log)
            v[..., idx] = np.log(np.clip(v[..., idx], self.lower[idx], None))
        else:
            v = x
        return (v - lo) / (hi - lo)

    def denormalize(self, z) -> np.ndarray:
        """Map unit-cube points to natural units (clipped to the box)."""
        z = np.clip(np.asarray(z, dtype=float), 0.0, 1.0)
        lo, hi = self._lo_hi()
        v = lo + z * (hi - lo)
        if np.any(self.log):
            idx = np.flatnonzero(self.log)
            v[..., idx] = np.exp(v[..., idx])
        return v

    def clip(self, x) -> np.ndarray:
        """Clip to the bounds."""
        return np.clip(np.asarray(x, dtype=float), self.lower, self.upper)

    def contains(self, x, tol: float = 1e-12) -> bool:
        x = np.asarray(x, dtype=float)
        return bool(np.all(x >= self.lower - tol) and np.all(x <= self.upper + tol))

    def sample(self, rng: np.random.Generator, n: int | None = None) -> np.ndarray:
        """Uniform samples in the unit cube mapped to natural units."""
        shape = (self.dim,) if n is None else (n, self.dim)
        return self.denormalize(rng.random(shape))

    def center(self) -> np.ndarray:
        return self.denormalize(np.full(self.dim, 0.5))

    # ------------------------------------------------------------------ decoding
    def decode(self, x) -> dict:
        """Genome → ``{name: value}`` with integer/categorical genes resolved."""
        x = np.asarray(x, dtype=float).ravel()
        out = {}
        for i, name in enumerate(self.names):
            k = self.kinds[i]
            if k == "real":
                out[name] = float(x[i])
            elif k == "int":
                out[name] = int(np.clip(np.rint(x[i]), self.lower[i], self.upper[i]))
            else:
                n = len(self.categories[i])
                j = int(np.clip(np.floor((x[i] - self.lower[i]) / (self.upper[i] - self.lower[i]) * n), 0, n - 1))
                out[name] = j
        return out

    def label(self, i: int, value) -> str:
        """Human-readable value of gene ``i`` (category label, rounded number + unit)."""
        if self.kinds[i] == "cat":
            v = self.decode(self._one_hot_like(i, value))[self.names[i]]
            return str(self.categories[i][v])
        if self.kinds[i] == "int":
            return f"{int(round(value))}{(' ' + self.units[i]) if self.units[i] else ''}"
        return f"{value:.4g}{(' ' + self.units[i]) if self.units[i] else ''}"

    def _one_hot_like(self, i, value):
        x = self.center().copy()
        x[i] = value
        return x

    def describe(self, x) -> str:
        """One line per gene with name, value and range (used in LLM prompts)."""
        x = np.asarray(x, dtype=float).ravel()
        lines = []
        for i, name in enumerate(self.names):
            lines.append(f"- {name} = {self.label(i, x[i])} (range {self.lower[i]:.4g} .. {self.upper[i]:.4g})")
        return "\n".join(lines)

    def to_dict(self) -> dict:
        return {"lower": self.lower.tolist(), "upper": self.upper.tolist(), "names": self.names, "kinds": self.kinds,
                "log": self.log.tolist(), "units": self.units,
                "categories": {str(k): list(v) for k, v in self.categories.items()}}

    @classmethod
    def from_dict(cls, d: dict) -> Box:
        cats = {int(k): v for k, v in d.get("categories", {}).items()}
        return cls(d["lower"], d["upper"], d.get("names"), d.get("kinds"), d.get("log"), cats, d.get("units"))
