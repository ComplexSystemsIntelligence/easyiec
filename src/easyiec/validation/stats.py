"""Statistical comparison of IEC algorithms and evaluators over repeated runs.

Bootstrap confidence intervals, paired and unpaired rank tests, the
Vargha–Delaney :math:`A_{12}` effect size (Vargha and Delaney, 2000), Holm's
step-down correction, and the Friedman test with the Nemenyi critical
difference for comparing several algorithms over several problems or seeds
(Demšar, 2006).
"""

from __future__ import annotations

import numpy as np
from scipy import stats

__all__ = ["bootstrap_ci", "a12", "wilcoxon_paired", "mann_whitney", "holm", "friedman", "nemenyi_cd", "compare_groups"]

#: two-tailed Nemenyi q_alpha (alpha = 0.05) for k = 2..10 algorithms (Demšar, 2006, Table 5a)
_Q05 = {2: 1.960, 3: 2.343, 4: 2.569, 5: 2.728, 6: 2.850, 7: 2.949, 8: 3.031, 9: 3.102, 10: 3.164}


def bootstrap_ci(x, fn=np.mean, n_boot: int = 2000, ci: float = 0.95, seed: int = 0) -> tuple[float, float, float]:
    """Point estimate and percentile bootstrap interval of ``fn(x)``."""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    if x.size == 0:
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    b = [fn(x[rng.integers(0, x.size, x.size)]) for _ in range(n_boot)]
    lo, hi = np.percentile(b, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100])
    return float(fn(x)), float(lo), float(hi)


def a12(x, y) -> float:
    """Vargha–Delaney :math:`A_{12}=P(X>Y)+\\tfrac12P(X=Y)` (0.5 = no effect; 0.56/0.64/0.71 small/medium/large)."""
    x, y = np.asarray(x, float), np.asarray(y, float)
    gt = (x[:, None] > y[None, :]).sum()
    eq = (x[:, None] == y[None, :]).sum()
    return float((gt + 0.5 * eq) / (x.size * y.size))


def wilcoxon_paired(x, y) -> float:
    """Two-sided Wilcoxon signed-rank p-value of paired samples (1.0 if all differences vanish)."""
    d = np.asarray(x, float) - np.asarray(y, float)
    if np.allclose(d, 0):
        return 1.0
    return float(stats.wilcoxon(x, y, zero_method="zsplit").pvalue)


def mann_whitney(x, y) -> float:
    return float(stats.mannwhitneyu(x, y, alternative="two-sided").pvalue)


def holm(pvals) -> np.ndarray:
    """Holm step-down adjusted p-values."""
    p = np.asarray(pvals, float)
    m = p.size
    order = np.argsort(p)
    adj = np.empty(m)
    run = 0.0
    for k, i in enumerate(order):
        run = max(run, (m - k) * p[i])
        adj[i] = min(run, 1.0)
    return adj


def friedman(M) -> dict:
    """Friedman test on an ``N blocks × k algorithms`` matrix (larger = better); average ranks included."""
    M = np.asarray(M, float)
    ranks = np.apply_along_axis(lambda r: stats.rankdata(-r), 1, M)
    if M.shape[1] < 3:
        return {"statistic": np.nan, "p_value": wilcoxon_paired(M[:, 0], M[:, 1]), "avg_ranks": ranks.mean(0)}
    st = stats.friedmanchisquare(*M.T)
    return {"statistic": float(st.statistic), "p_value": float(st.pvalue), "avg_ranks": ranks.mean(0)}


def nemenyi_cd(k: int, N: int, alpha: float = 0.05) -> float:
    """Nemenyi critical difference of average ranks, :math:`q_\\alpha\\sqrt{k(k+1)/(6N)}` (alpha = 0.05)."""
    if alpha != 0.05:
        raise ValueError("tabulated for alpha = 0.05 only")
    return float(_Q05[k] * np.sqrt(k * (k + 1) / (6 * N)))


def compare_groups(df, value: str, group: str, block: str | None = None, reference: str | None = None):
    """Pairwise comparison table of groups (mean, CI, A12 and Holm-adjusted p-values vs. a reference)."""
    import pandas as pd
    groups = list(dict.fromkeys(df[group]))
    reference = reference or groups[0]
    rows, pv = [], []
    ref = df[df[group] == reference]
    for g in groups:
        sub = df[df[group] == g]
        m, lo, hi = bootstrap_ci(sub[value].to_numpy())
        if g == reference:
            p = np.nan
        elif block is not None:
            mg = sub.set_index(block)[value]
            mr = ref.set_index(block)[value]
            common = mg.index.intersection(mr.index)
            p = wilcoxon_paired(mg[common], mr[common]) if len(common) > 1 else np.nan
        else:
            p = mann_whitney(sub[value], ref[value])
        rows.append({group: g, "mean": m, "ci_lo": lo, "ci_hi": hi, "A12_vs_ref": a12(sub[value], ref[value]),
                     "p_vs_ref": p})
        pv.append(p)
    out = pd.DataFrame(rows)
    mask = out["p_vs_ref"].notna()
    out.loc[mask, "p_holm"] = holm(out.loc[mask, "p_vs_ref"].to_numpy())
    return out
