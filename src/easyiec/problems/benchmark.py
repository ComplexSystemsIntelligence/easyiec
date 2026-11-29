"""Synthetic preference landscapes for benchmarking IEC algorithms.

The phenotype is the genome itself, so utilities are cheap and the geometry of
the landscape is controlled exactly: unimodal (``sphere``), ill-conditioned
(``ellipsoid``), deceptive multimodal (``multimodal``: a global peak and
decoys), coarse-grained (``plateau``: perceived utility quantized as human
judgments are) and curved valleys (``rosenbrock``).
"""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.space import Box
from ..imaging import hsv_to_rgb

__all__ = ["SyntheticPreference", "CurveMatching"]


class SyntheticPreference(Problem):
    """A hidden utility over :math:`[0,1]^d` for fast algorithm benchmarks.

    Parameters
    ----------
    dim : int
    kind : {"sphere", "ellipsoid", "multimodal", "plateau", "rosenbrock"}
    width : float
        Width of the utility peak: root-mean-square distance (per gene) at
        which the utility falls to :math:`e^{-1/2}`.
    seed : int
        Draws the hidden optimum (and the decoys).
    """

    name = "synthetic"
    title = "Synthetic preference landscape"
    domain = "benchmark"
    goal = "Choose the candidates that look closest to the hidden ideal."
    description = "Each candidate is a vector of parameters shown as coloured bars."

    def __init__(self, dim: int = 5, kind: str = "sphere", width: float = 0.15, seed: int = 0):
        self.space = Box(np.zeros(dim), np.ones(dim), names=[f"p{i + 1}" for i in range(dim)])
        self.kind = kind
        self.width = width
        rng = np.random.default_rng([seed, 7919])
        self.optimum = rng.uniform(0.15, 0.85, dim)
        self.decoys = rng.uniform(0.1, 0.9, (4, dim))
        self.scales = np.geomspace(1, 10, dim) if kind == "ellipsoid" else np.ones(dim)
        self.feature_names = list(self.space.names)
        self.descriptors = ((0, (0.0, 1.0)), (1, (0.0, 1.0)))

    def features(self, x) -> np.ndarray:
        return np.asarray(x, float)

    def utility(self, x, target=None) -> float:
        z = np.asarray(x, float)
        opt = self.optimum if target is None else np.asarray(target, float)
        w = self.width
        if self.kind == "rosenbrock":
            y = (z - opt) * 4
            r = np.sum(100 * (y[1:] - y[:-1] ** 2) ** 2 + (1 - y[:-1] - 1) ** 2) if z.size > 1 else y[0] ** 2
            return float(np.exp(-r / 50))
        d2 = np.sum(self.scales * (z - opt) ** 2) / np.sum(self.scales)
        u = np.exp(-0.5 * d2 / w ** 2)
        if self.kind == "multimodal":
            for dc in self.decoys:
                u = max(u, 0.8 * np.exp(-0.5 * np.mean((z - dc) ** 2) / (0.6 * w) ** 2))
        if self.kind == "plateau":
            u = np.floor(u * 6) / 6
        return float(u)

    def _image(self, x, size):
        z = np.asarray(x, float)
        d = z.size
        img = np.ones((size, size, 3))
        bw = size / d
        cols = hsv_to_rgb(np.linspace(0, 0.85, d), 0.65, 0.85)
        for i in range(d):
            h = int(z[i] * (size - 8))
            img[size - 4 - h: size - 4, int(i * bw + 2): int((i + 1) * bw - 2)] = cols[i]
        return (img * 255).astype(np.uint8)


class CurveMatching(Problem):
    """Match a hidden target curve; the phenotype is a plotted Fourier series.

    Genes are the amplitudes and phases of ``n_harmonics`` harmonics. A
    classic visual IEC benchmark: people (and vision models) judge the shape of
    curves easily, while the genotype–phenotype map is nonlinear.
    """

    name = "curve"
    title = "Curve matching"
    domain = "benchmark"
    goal = "Choose the curves whose shape is closest to a smooth double hump."
    description = "Each candidate is a periodic curve plotted over one period."

    def __init__(self, n_harmonics: int = 4, seed: int = 0):
        k = n_harmonics
        names = [f"a{i + 1}" for i in range(k)] + [f"phi{i + 1}" for i in range(k)]
        self.space = Box(np.r_[np.full(k, -1.0), np.zeros(k)], np.r_[np.ones(k), np.full(k, 2 * np.pi)], names=names)
        self.k = k
        self.t = np.linspace(0, 2 * np.pi, 200)
        rng = np.random.default_rng([seed, 7919])
        self.target_genome = self.space.sample(rng)
        self.feature_names = [f"y{i}" for i in range(16)]

    def curve(self, x):
        x = np.asarray(x, float)
        a, p = x[: self.k], x[self.k:]
        y = sum(a[i] / (i + 1) * np.sin((i + 1) * self.t + p[i]) for i in range(self.k))
        return y

    def features(self, x):
        y = self.curve(x)
        return y[:: len(y) // 16][:16] / 2 + 0.5

    def utility(self, x, target=None):
        tg = self.target_genome if target is None else target
        d = np.mean((self.curve(x) - self.curve(tg)) ** 2)
        return float(np.exp(-d / 0.08))

    def render_plot(self, x, ax):
        ax.plot(self.t, self.curve(x), color="#285780", lw=3)
        ax.set_ylim(-2.2, 2.2)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.axhline(0, color="#BFC7D0", lw=0.8)
