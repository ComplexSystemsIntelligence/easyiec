"""Variation operators in the unit cube.

All operators act on normalized genomes :math:`\\mathbf z\\in[0,1]^d` and keep
them inside the cube (reflection at the bounds, which preserves the step
distribution better than clipping).
"""

from __future__ import annotations

import numpy as np

__all__ = [
    "reflect", "gaussian_mutation", "polynomial_mutation", "uniform_reset", "blx_alpha", "sbx",
    "arithmetic", "uniform_crossover", "intermediate", "self_adaptive_mutation", "CROSSOVERS", "MUTATIONS",
]


def reflect(z: np.ndarray) -> np.ndarray:
    """Reflect values into ``[0, 1]`` (periodic mirror)."""
    z = np.mod(np.asarray(z, dtype=float), 2.0)
    return np.where(z > 1.0, 2.0 - z, z)


def gaussian_mutation(z, rng, sigma=0.1, rate: float | None = None) -> np.ndarray:
    """:math:`z_i \\leftarrow z_i + \\sigma\\,\\mathcal N(0,1)` for each gene with probability ``rate`` (default 1)."""
    z = np.asarray(z, dtype=float)
    step = rng.standard_normal(z.shape) * sigma
    if rate is not None and rate < 1:
        step *= rng.random(z.shape) < rate
    return reflect(z + step)


def polynomial_mutation(z, rng, eta: float = 20.0, rate: float | None = None) -> np.ndarray:
    """Polynomial mutation of Deb and Goyal (1996) on the unit interval."""
    z = np.asarray(z, dtype=float).copy()
    d = z.size
    rate = 1.0 / d if rate is None else rate
    mask = rng.random(d) < rate
    u = rng.random(d)
    d1, d2 = z, 1 - z
    mpow = 1.0 / (eta + 1.0)
    lo = u < 0.5
    xy = np.where(lo, 1 - d1, 1 - d2)
    val = np.where(lo, 2 * u + (1 - 2 * u) * xy ** (eta + 1), 2 * (1 - u) + 2 * (u - 0.5) * xy ** (eta + 1))
    dq = np.where(lo, val ** mpow - 1, 1 - val ** mpow)
    z[mask] = z[mask] + dq[mask]
    return np.clip(z, 0, 1)


def uniform_reset(z, rng, rate: float = 0.05) -> np.ndarray:
    """Re-draw each gene uniformly with probability ``rate`` (large jumps)."""
    z = np.asarray(z, dtype=float).copy()
    m = rng.random(z.size) < rate
    z[m] = rng.random(m.sum())
    return z


def blx_alpha(a, b, rng, alpha: float = 0.5) -> np.ndarray:
    """BLX-α blend crossover (Eshelman and Schaffer, 1993)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    lo, hi = np.minimum(a, b), np.maximum(a, b)
    span = hi - lo
    return reflect(rng.uniform(lo - alpha * span, hi + alpha * span))


def sbx(a, b, rng, eta: float = 15.0) -> np.ndarray:
    """Simulated binary crossover (Deb and Agrawal, 1995); returns one child."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    u = rng.random(a.size)
    beta = np.where(u <= 0.5, (2 * u) ** (1 / (eta + 1)), (1 / (2 * (1 - u) + 1e-12)) ** (1 / (eta + 1)))
    c = 0.5 * ((1 + beta) * a + (1 - beta) * b)
    if rng.random() < 0.5:
        c = 0.5 * ((1 - beta) * a + (1 + beta) * b)
    return reflect(c)


def arithmetic(a, b, rng) -> np.ndarray:
    """Whole arithmetic crossover with a random weight."""
    w = rng.random()
    return w * np.asarray(a, float) + (1 - w) * np.asarray(b, float)


def uniform_crossover(a, b, rng) -> np.ndarray:
    a, b = np.asarray(a, float), np.asarray(b, float)
    m = rng.random(a.size) < 0.5
    return np.where(m, a, b)


def intermediate(parents: np.ndarray, rng=None) -> np.ndarray:
    """Intermediate recombination (centroid of the parents)."""
    return np.asarray(parents, float).mean(axis=0)


def self_adaptive_mutation(z, sigma, rng, tau: float | None = None, tau_prime: float | None = None,
                           sigma_min: float = 1e-4, sigma_max: float = 0.5):
    """Log-normal self-adaptation of per-gene step sizes (Schwefel; Beyer and Schwefel, 2002).

    :math:`\\sigma_i' = \\sigma_i\\exp(\\tau'\\,\\mathcal N(0,1)+\\tau\\,\\mathcal N_i(0,1))`,
    :math:`z_i' = z_i + \\sigma_i'\\,\\mathcal N_i(0,1)` with
    :math:`\\tau = 1/\\sqrt{2\\sqrt d}` and :math:`\\tau' = 1/\\sqrt{2d}`.
    Returns ``(z_new, sigma_new)``.
    """
    z = np.asarray(z, float)
    sigma = np.broadcast_to(np.asarray(sigma, float), z.shape).copy()
    d = z.size
    tau = tau if tau is not None else 1.0 / np.sqrt(2 * np.sqrt(d))
    tau_prime = tau_prime if tau_prime is not None else 1.0 / np.sqrt(2 * d)
    s = sigma * np.exp(tau_prime * rng.standard_normal() + tau * rng.standard_normal(d))
    s = np.clip(s, sigma_min, sigma_max)
    return reflect(z + s * rng.standard_normal(d)), s


CROSSOVERS = {"blx": blx_alpha, "sbx": sbx, "arithmetic": arithmetic, "uniform": uniform_crossover}
MUTATIONS = {"gaussian": gaussian_mutation, "polynomial": polynomial_mutation}
