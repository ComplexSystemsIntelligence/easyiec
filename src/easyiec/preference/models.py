"""Preference (utility) models learned from pairwise comparisons.

All models share one interface: ``fit(X, pairs)`` with item vectors ``X`` of
shape ``(m, d)`` and pairs ``(winner_index, loser_index, weight)``, then
``predict(X_new) -> (mean, std)`` of the latent utility. They serve as
surrogates for fatigue reduction (Llorà et al., 2005), as comparison-based
surrogates (Loshchilov, Schoenauer and Sebag, 2010) and as the model of
preferential Bayesian optimization (Chu and Ghahramani, 2005; Brochu, de Freitas
and Ghosh, 2007; González et al., 2017).
"""

from __future__ import annotations

import numpy as np
from scipy.special import log_ndtr
from scipy.stats import norm

__all__ = ["PreferenceModel", "LinearBT", "KernelBT", "GPPreference", "pairs_to_arrays", "dataset_from_log"]


def pairs_to_arrays(pairs, m: int):
    """Pairs → ``(winner idx, loser idx, weights)`` arrays, dropping self-pairs."""
    if not pairs:
        return np.zeros(0, int), np.zeros(0, int), np.zeros(0)
    a = np.array([p[0] for p in pairs], int)
    b = np.array([p[1] for p in pairs], int)
    w = np.array([p[2] if len(p) > 2 else 1.0 for p in pairs], float)
    keep = (a != b) & (a < m) & (b < m)
    return a[keep], b[keep], w[keep]


def dataset_from_log(log, vectorize):
    """Item matrix and index pairs from a :class:`~easyiec.core.log.SessionLog`.

    Parameters
    ----------
    log : SessionLog
    vectorize : callable
        ``Individual → 1-D array`` (e.g. normalized genome or phenotype features).

    Returns
    -------
    ids : list of int, X : ndarray, pairs : list of (int, int, float)
    """
    raw = log.pairs()
    ids = sorted({p[0] for p in raw} | {p[1] for p in raw})
    pos = {i: k for k, i in enumerate(ids)}
    X = np.array([vectorize(log.individuals[i]) for i in ids]) if ids else np.zeros((0, 0))
    pairs = [(pos[a], pos[b], w) for a, b, w in raw]
    return ids, X, pairs


class PreferenceModel:
    """Interface of preference models."""

    def fit(self, X, pairs):
        raise NotImplementedError

    def predict(self, X):
        raise NotImplementedError

    def utility(self, X):
        return self.predict(X)[0]

    def prob(self, xa, xb) -> float:
        """Model probability that ``xa`` is preferred to ``xb``."""
        m, s = self.predict(np.vstack([xa, xb]))
        return float(norm.cdf((m[0] - m[1]) / np.sqrt(2 * self.noise ** 2 + s[0] ** 2 + s[1] ** 2)))

    noise = 1.0


class LinearBT(PreferenceModel):
    """Bradley–Terry model with a linear utility :math:`u(\\mathbf x)=\\mathbf w^\\top\\mathbf x`.

    Logistic regression on feature differences with an L2 prior (precision
    ``alpha``); the Laplace approximation of the posterior gives the predictive
    standard deviation :math:`\\sqrt{\\mathbf x^\\top\\Sigma\\mathbf x}`.
    """

    def __init__(self, alpha: float = 1.0, iters: int = 50):
        self.alpha = alpha
        self.iters = iters
        self.w = None
        self.S = None

    def fit(self, X, pairs):
        X = np.asarray(X, float)
        d = X.shape[1]
        a, b, wt = pairs_to_arrays(pairs, len(X))
        self.mu_x = X.mean(0) if len(X) else np.zeros(d)
        w = np.zeros(d)
        if len(a) == 0:
            self.w, self.S = w, np.eye(d) / self.alpha
            return self
        D = X[a] - X[b]
        for _ in range(self.iters):
            z = D @ w
            p = 1 / (1 + np.exp(-z))
            g = D.T @ (wt * (1 - p)) - self.alpha * w
            H = (D * (wt * p * (1 - p))[:, None]).T @ D + self.alpha * np.eye(d)
            step = np.linalg.solve(H, g)
            w = w + step
            if np.max(np.abs(step)) < 1e-8:
                break
        self.w = w
        z = D @ w
        p = 1 / (1 + np.exp(-z))
        H = (D * (wt * p * (1 - p))[:, None]).T @ D + self.alpha * np.eye(d)
        self.S = np.linalg.inv(H)
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        Xc = X - self.mu_x
        m = Xc @ self.w
        s = np.sqrt(np.clip(np.einsum("ij,jk,ik->i", Xc, self.S, Xc), 0, None))
        return m, s


class KernelBT(LinearBT):
    """Nonlinear Bradley–Terry model on random Fourier features (Rahimi and Recht, 2007).

    Approximates an RBF kernel with length-scale ``lengthscale``; cheap enough to
    refit after every query in long sessions.
    """

    def __init__(self, n_features: int = 200, lengthscale: float = 0.3, alpha: float = 1.0, seed: int = 0):
        super().__init__(alpha)
        self.n_features = n_features
        self.lengthscale = lengthscale
        self.seed = seed
        self.Om = None

    def _phi(self, X):
        return np.sqrt(2.0 / self.n_features) * np.cos(X @ self.Om + self.ph)

    def fit(self, X, pairs):
        X = np.asarray(X, float)
        rng = np.random.default_rng(self.seed)
        self.Om = rng.standard_normal((X.shape[1], self.n_features)) / self.lengthscale
        self.ph = rng.uniform(0, 2 * np.pi, self.n_features)
        return super().fit(self._phi(X), pairs)

    def predict(self, X):
        return super().predict(self._phi(np.asarray(X, float)))


class GPPreference(PreferenceModel):
    """Gaussian-process preference learning with a probit likelihood (Chu and Ghahramani, 2005).

    Latent utilities :math:`f\\sim\\mathcal{GP}(0,k)` with an RBF kernel;
    :math:`P(\\mathbf x_v\\succ\\mathbf x_u)=\\Phi\\big((f_v-f_u)/(\\sqrt2\\sigma)\\big)`.
    The posterior is approximated by Laplace's method (Newton iterations for the
    MAP utilities); the length-scale can be chosen by the Laplace evidence.

    Parameters
    ----------
    lengthscale : float, optional
        RBF length-scale (default: ``0.3 * sqrt(d)`` in the unit cube, or
        chosen from a grid when ``optimize=True``).
    signal : float
        Prior standard deviation of the utility.
    noise : float
        Probit noise :math:`\\sigma`.
    optimize : bool
        Select the length-scale by the Laplace approximation of the evidence.
    """

    def __init__(self, lengthscale: float | None = None, signal: float = 1.0, noise: float = 0.5,
                 optimize: bool = True, jitter: float = 1e-6, reoptimize_every: int = 5):
        self.lengthscale = lengthscale
        self.signal = signal
        self.noise = noise
        self.optimize = optimize
        self.jitter = jitter
        self.reoptimize_every = reoptimize_every
        self._nfit = 0
        self._prev = None

    def _k(self, A, B, ell):
        d2 = (A ** 2).sum(1)[:, None] + (B ** 2).sum(1)[None, :] - 2 * A @ B.T
        return self.signal ** 2 * np.exp(-0.5 * np.clip(d2, 0, None) / ell ** 2)

    def _laplace(self, X, a, b, wt, ell, f0=None):
        m = len(X)
        K = self._k(X, X, ell) + self.jitter * np.eye(m)
        s = np.sqrt(2) * self.noise
        A = np.zeros((len(a), m))
        A[np.arange(len(a)), a] += 1 / s
        A[np.arange(len(a)), b] -= 1 / s
        f = np.zeros(m) if f0 is None else f0.copy()
        for _ in range(30):
            z = A @ f
            r = np.exp(norm.logpdf(z) - log_ndtr(z))
            g = A.T @ (wt * r)
            W = A.T @ ((wt * (r ** 2 + z * r))[:, None] * A)
            fn = K @ np.linalg.solve(np.eye(m) + W @ K, W @ f + g)
            if np.max(np.abs(fn - f)) < 1e-5:
                f = fn
                break
            f = fn
        z = A @ f
        r = np.exp(norm.logpdf(z) - log_ndtr(z))
        g = A.T @ (wt * r)
        W = A.T @ ((wt * (r ** 2 + z * r))[:, None] * A)
        loglik = float((wt * log_ndtr(z)).sum())
        alpha = np.linalg.solve(K, f)
        sign, logdet = np.linalg.slogdet(np.eye(m) + K @ W)
        evidence = loglik - 0.5 * f @ alpha - 0.5 * logdet
        return f, g, W, K, evidence

    def fit(self, X, pairs):
        X = np.asarray(X, float)
        self.X = X
        a, b, wt = pairs_to_arrays(pairs, len(X))
        d = X.shape[1]
        f0 = None
        if self._prev is not None:
            Xp, fp = self._prev
            if len(Xp) <= len(X) and np.array_equal(Xp, X[: len(Xp)]):
                f0 = np.r_[fp, np.zeros(len(X) - len(Xp))]
        if self.lengthscale is not None and not self.optimize:
            grid = [self.lengthscale]
        elif self.optimize and len(a) >= 3 and (self._nfit % self.reoptimize_every == 0 or not hasattr(self, "ell_")):
            base = self.lengthscale or 0.3 * np.sqrt(d)
            grid = [base * f for f in (0.35, 0.6, 1.0, 1.6)]
        else:
            grid = [getattr(self, "ell_", None) or self.lengthscale or 0.3 * np.sqrt(d)]
        self._nfit += 1
        best = None
        for ell in grid:
            res = self._laplace(X, a, b, wt, ell, f0 if len(grid) == 1 else None)
            if best is None or res[-1] > best[1][-1]:
                best = (ell, res)
        self.ell_ = best[0]
        self.f_, self.g_, self.W_, self.K_, self.evidence_ = best[1]
        self._prev = (X.copy(), self.f_.copy())
        m = len(X)
        # (K + W^-1)^-1 = W (I + K W)^-1, precomputed once per fit
        self._M = self.W_ @ np.linalg.inv(np.eye(m) + self.K_ @ self.W_) if m else np.zeros((0, 0))
        return self

    def predict(self, Xn):
        Xn = np.asarray(Xn, float)
        if len(self.X) == 0:
            return np.zeros(len(Xn)), np.full(len(Xn), self.signal)
        ks = self._k(self.X, Xn, self.ell_)
        mean = ks.T @ self.g_
        v = self._M @ ks
        var = self.signal ** 2 - np.einsum("ij,ij->j", ks, v)
        return mean, np.sqrt(np.clip(var, 1e-12, None))
