"""Agreement statistics between evaluators (people, simulated users, AI judges).

Ranking agreement (Kendall's τ-b, Spearman's ρ, rank-biased overlap, top-k
overlap), categorical agreement (Cohen's κ with optional weights, Fleiss' κ),
reliability for any number of raters and missing data (Krippendorff's α),
concordance of many rankers (Kendall's W) and intraclass correlation
(Shrout and Fleiss, 1979), plus answer-level agreement of two
:class:`~easyiec.core.feedback.Feedback` objects to the same query.
"""

from __future__ import annotations

import itertools

import numpy as np
from scipy import stats

from ..evaluators.panel import kendall_w

__all__ = ["kendall_tau", "spearman_rho", "rbo", "topk_overlap", "cohen_kappa", "fleiss_kappa", "krippendorff_alpha",
           "kendall_w", "icc", "feedback_agreement", "pairwise_agreement_matrix"]


def kendall_tau(a, b) -> float:
    """Kendall's τ-b between two score vectors (ties handled)."""
    t = stats.kendalltau(a, b).statistic
    return float(t) if np.isfinite(t) else 0.0


def spearman_rho(a, b) -> float:
    r = stats.spearmanr(a, b).statistic
    return float(r) if np.isfinite(r) else 0.0


def rbo(r1, r2, p: float = 0.9) -> float:
    """Rank-biased overlap of two (possibly partial) rankings (Webber, Moffat and Zobel, 2010), extrapolated."""
    r1, r2 = list(r1), list(r2)
    k = max(len(r1), len(r2))
    if k == 0:
        return 1.0
    s1, s2 = set(), set()
    acc = 0.0
    x_d = 0
    for d in range(1, k + 1):
        if d <= len(r1):
            s1.add(r1[d - 1])
        if d <= len(r2):
            s2.add(r2[d - 1])
        x_d = len(s1 & s2)
        acc += x_d / d * p ** d
    return float((1 - p) / p * acc + x_d / k * p ** k)


def topk_overlap(r1, r2, k: int) -> float:
    """Jaccard overlap of the top-``k`` items of two rankings."""
    a, b = set(list(r1)[:k]), set(list(r2)[:k])
    return len(a & b) / max(len(a | b), 1)


def cohen_kappa(y1, y2, weights: str | None = None, labels=None) -> float:
    """Cohen's κ; ``weights="linear"`` or ``"quadratic"`` for ordinal labels."""
    y1, y2 = np.asarray(y1), np.asarray(y2)
    labels = np.unique(np.r_[y1, y2]) if labels is None else np.asarray(labels)
    k = len(labels)
    idx = {v: i for i, v in enumerate(labels)}
    O = np.zeros((k, k))
    for a, b in zip(y1, y2):
        O[idx[a], idx[b]] += 1
    n = O.sum()
    if n == 0:
        return float("nan")
    E = np.outer(O.sum(1), O.sum(0)) / n
    if weights is None:
        W = 1 - np.eye(k)
    else:
        d = np.abs(np.arange(k)[:, None] - np.arange(k)[None, :]) / max(k - 1, 1)
        W = d if weights == "linear" else d ** 2
    den = (W * E).sum()
    return float(1 - (W * O).sum() / den) if den > 0 else 1.0


def fleiss_kappa(table) -> float:
    """Fleiss' κ from an ``items × categories`` count table (equal raters per item)."""
    T = np.asarray(table, float)
    n = T.sum(1)[0]
    N = T.shape[0]
    p = T.sum(0) / (N * n)
    P = (np.sum(T * T, 1) - n) / (n * (n - 1))
    Pbar, Pe = P.mean(), np.sum(p * p)
    return float((Pbar - Pe) / (1 - Pe)) if Pe < 1 else 1.0


def krippendorff_alpha(data, level: str = "interval") -> float:
    """Krippendorff's α for a ``raters × units`` array with ``NaN`` for missing values.

    ``level``: ``"nominal"``, ``"ordinal"``, ``"interval"`` or ``"ratio"``
    (Krippendorff, 2018). Uses the coincidence-matrix formulation.
    """
    D = np.asarray(data, float)
    values = np.unique(D[~np.isnan(D)])
    if values.size < 2:
        return 1.0
    vi = {v: i for i, v in enumerate(values)}
    k = len(values)
    C = np.zeros((k, k))
    for u in range(D.shape[1]):
        col = D[:, u]
        col = col[~np.isnan(col)]
        m = len(col)
        if m < 2:
            continue
        for a, b in itertools.permutations(range(m), 2):
            C[vi[col[a]], vi[col[b]]] += 1 / (m - 1)
    nc = C.sum(1)
    n = nc.sum()
    if level == "nominal":
        delta = 1 - np.eye(k)
    elif level == "ordinal":
        delta = np.zeros((k, k))
        for c in range(k):
            for e in range(k):
                lo, hi = min(c, e), max(c, e)
                s = nc[lo:hi + 1].sum() - (nc[lo] + nc[hi]) / 2
                delta[c, e] = s ** 2
    elif level == "ratio":
        v = values
        delta = ((v[:, None] - v[None, :]) / (v[:, None] + v[None, :] + 1e-12)) ** 2
    else:
        delta = (values[:, None] - values[None, :]) ** 2
    Do = (C * delta).sum() / n
    De = (np.outer(nc, nc) * delta).sum() / (n * (n - 1))
    return float(1 - Do / De) if De > 0 else 1.0


def icc(ratings, form: str = "ICC(2,1)") -> float:
    """Intraclass correlation of a ``units × raters`` matrix (Shrout and Fleiss, 1979).

    Forms: ``ICC(1,1)``, ``ICC(2,1)``, ``ICC(3,1)`` and the average-measure
    versions ``ICC(1,k)``, ``ICC(2,k)``, ``ICC(3,k)``.
    """
    Y = np.asarray(ratings, float)
    n, k = Y.shape
    gm = Y.mean()
    ssr = k * ((Y.mean(1) - gm) ** 2).sum()
    ssc = n * ((Y.mean(0) - gm) ** 2).sum()
    sst = ((Y - gm) ** 2).sum()
    sse = sst - ssr - ssc
    msr = ssr / (n - 1)
    msc = ssc / (k - 1)
    mse = sse / ((n - 1) * (k - 1))
    msw = (ssc + sse) / (n * (k - 1))
    if form == "ICC(1,1)":
        return float((msr - msw) / (msr + (k - 1) * msw))
    if form == "ICC(2,1)":
        return float((msr - mse) / (msr + (k - 1) * mse + k * (msc - mse) / n))
    if form == "ICC(3,1)":
        return float((msr - mse) / (msr + (k - 1) * mse))
    if form == "ICC(1,k)":
        return float((msr - msw) / msr)
    if form == "ICC(2,k)":
        return float((msr - mse) / (msr + (msc - mse) / n))
    if form == "ICC(3,k)":
        return float((msr - mse) / msr)
    raise ValueError(f"unknown ICC form {form!r}")


def feedback_agreement(query, a, b) -> float:
    """Agreement in ``[0, 1]`` of two answers to the same query (1 − protocol-aware disagreement)."""
    from ..evaluators.hybrid import disagreement
    return 1.0 - disagreement(query, a, b)


def pairwise_agreement_matrix(records, names=None):
    """Mean answer agreement between evaluators.

    Parameters
    ----------
    records : list of (query, {name: Feedback})
        The same queries answered by several evaluators.

    Returns
    -------
    pandas.DataFrame
        Symmetric matrix of mean agreements (1 on the diagonal).
    """
    import pandas as pd
    names = names or list(records[0][1])
    M = np.ones((len(names), len(names)))
    for i, j in itertools.combinations(range(len(names)), 2):
        vals = [feedback_agreement(q, fb[names[i]], fb[names[j]]) for q, fb in records
                if names[i] in fb and names[j] in fb]
        M[i, j] = M[j, i] = float(np.mean(vals)) if vals else np.nan
    return pd.DataFrame(M, index=names, columns=names)
