"""Visualizations of evaluators and validation results.

Agreement heatmaps, psychometric curves of judges, position-bias profiles,
escalation timelines of hybrid evaluators, calibration diagrams, judge-audit
dashboards, burden comparisons and critical-difference diagrams.
"""

from __future__ import annotations

import numpy as np
from matplotlib import pyplot as plt

from ._style import BRAND, BRAND_HEAT, CHOSEN, GRAY, INK, KEPT, LIGHT, ax_or_new, color_for, despine

__all__ = ["plot_agreement", "plot_psychometric", "plot_position_bias", "plot_escalation", "plot_calibration",
           "plot_judge_audit", "plot_burden", "plot_critical_difference", "plot_member_votes"]


def plot_agreement(matrix, ax=None, title: str = "answer agreement", fmt: str = "{:.2f}"):
    """Heatmap of a pairwise agreement matrix (pandas DataFrame)."""
    ax = ax_or_new(ax, (1.1 * len(matrix) + 2, 1.0 * len(matrix) + 1))
    M = matrix.to_numpy(float)
    im = ax.imshow(M, cmap=BRAND_HEAT, vmin=0, vmax=1)
    ax.set_xticks(range(len(matrix)))
    ax.set_yticks(range(len(matrix)))
    ax.set_xticklabels(matrix.columns, rotation=35, ha="right", fontsize=8)
    ax.set_yticklabels(matrix.index, fontsize=8)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if np.isfinite(M[i, j]):
                ax.text(j, i, fmt.format(M[i, j]), ha="center", va="center", fontsize=8,
                        color="white" if M[i, j] > 0.6 else INK)
    plt.colorbar(im, ax=ax, shrink=0.8)
    ax.set_title(title, fontsize=9)
    return ax


def plot_psychometric(results, ax=None, labels=None, log: bool = True):
    """Psychometric curves (proportion correct vs. attribute difference) with fitted functions and 75 % thresholds."""
    ax = ax_or_new(ax, (5.4, 4))
    if not isinstance(results, (list, tuple)):
        results = [results]
    lo = min(float(np.nanmin(r.deltas[r.deltas > 0])) for r in results) if log else 0.0
    hi = max(float(np.nanmax(r.deltas)) for r in results)
    for k, r in enumerate(results):
        col = color_for(k)
        lab = labels[k] if labels else r.attribute
        se = np.sqrt(np.clip(r.p_correct * (1 - r.p_correct), 1e-6, None) / np.maximum(r.n, 1))
        ax.errorbar(r.deltas, r.p_correct, yerr=1.96 * se, fmt="o", color=col, ms=5, capsize=2)
        xs = np.geomspace(lo / 2, hi * 1.2, 200) if log else np.linspace(0, max(hi * 1.1, 1e-6), 200)
        ax.plot(xs, r.predict(xs), color=col, lw=2, label=f"{lab}: threshold {r.threshold75:.3g}, lapse {r.lapse:.2f}")
        if np.isfinite(r.threshold75):
            ax.axvline(r.threshold75, color=col, lw=0.8, ls=":")
    ax.axhline(0.5, color=GRAY, lw=0.8, ls="--")
    ax.axhline(0.75, color=LIGHT, lw=0.8)
    ax.set_ylim(0.3, 1.02)
    if log:
        ax.set_xscale("log")
    ax.set_xlabel("attribute difference |Δ|" + (" (log scale)" if log else ""), fontsize=8)
    ax.set_ylabel("proportion correct", fontsize=8)
    ax.legend(fontsize=7, frameon=False, loc="lower right")
    despine(ax)
    return ax


def plot_position_bias(result, ax=None, title: str | None = None):
    """Choice rate by display position (from :func:`easyiec.validation.position_bias`)."""
    ax = ax_or_new(ax, (5, 3))
    rate = result["rate"]
    P = sorted(rate)
    ax.bar([p + 1 for p in P], [rate[p] for p in P], color=BRAND)
    if P:
        ax.axhline(np.mean([rate[p] for p in P]), color=CHOSEN, lw=1, ls="--")
    ax.set_xlabel("display position", fontsize=8)
    ax.set_ylabel("choice rate", fontsize=8)
    pv = result.get("p_value")
    ax.set_title(title or (f"position bias (χ² p = {pv:.3g})" if pv == pv else "position bias"), fontsize=9)
    despine(ax)
    return ax


def plot_escalation(escalation, ax=None):
    """Uncertainty of the AI answers, the escalation threshold τ and the escalated queries over time."""
    ax = ax_or_new(ax, (7, 3.6))
    tr = escalation.trace
    if not tr:
        return ax
    s = np.array([t["step"] for t in tr])
    u = np.array([t["uncertainty"] for t in tr])
    tau = np.array([t["tau"] for t in tr])
    esc = np.array([t["escalated"] for t in tr])
    aud = np.array([t["audit"] for t in tr])
    ax.step(s, tau, where="post", color=INK, lw=1.5, label="threshold τ")
    ax.scatter(s[~esc], u[~esc], s=14, color=BRAND, label="answered by AI")
    ax.scatter(s[esc & ~aud], u[esc & ~aud], s=26, color=CHOSEN, label="escalated")
    if aud.any():
        ax.scatter(s[aud], u[aud], s=26, marker="s", color=KEPT, label="audit")
    ax2 = ax.twinx()
    ax2.plot(s, np.cumsum(esc) / (np.arange(len(esc)) + 1), color=GRAY, lw=1, ls="--", label="human share")
    ax2.set_ylabel("cumulative human share", fontsize=8, color=GRAY)
    ax2.set_ylim(0, 1)
    ax2.tick_params(labelsize=7, colors=GRAY)
    ax.set_xlabel("query", fontsize=8)
    ax.set_ylabel("AI uncertainty", fontsize=8)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=7, frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=5)
    despine(ax)
    return ax


def plot_calibration(cal, ax=None):
    """Reliability diagram of self-reported confidence (from :func:`easyiec.validation.calibration`)."""
    ax = ax_or_new(ax, (4.2, 4))
    t = cal["table"]
    ax.plot([0, 1], [0, 1], color=GRAY, lw=1, ls="--")
    ax.scatter(t["confidence"], t["accuracy"], s=20 + 3 * t["n"], color=BRAND)
    ax.plot(t["confidence"], t["accuracy"], color=BRAND, lw=1.2)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xlabel("reported confidence", fontsize=8)
    ax.set_ylabel("observed accuracy", fontsize=8)
    ax.set_title(f"calibration (ECE = {cal['ece']:.3f})", fontsize=9)
    despine(ax)
    return ax


def plot_judge_audit(audits, fig=None):
    """Dashboard comparing judges: position consistency, first-position win rate, transitivity, self-consistency."""
    if not isinstance(audits, (list, tuple)):
        audits = [audits]
    fig = fig or plt.figure(figsize=(9, 3))
    rows = [a.summary() for a in audits]
    names = [r["judge"] for r in rows]
    metrics = [("position_consistency", "position consistency", 1.0), ("first_win_rate", "first-position wins", 0.5),
               ("consistency_zeta", "transitivity ζ", 1.0), ("self_consistency", "self-consistency", 1.0)]
    for k, (key, lab, ideal) in enumerate(metrics):
        ax = fig.add_subplot(1, len(metrics), k + 1)
        vals = [r.get(key, np.nan) for r in rows]
        ax.barh(range(len(names)), vals, color=[color_for(i) for i in range(len(names))])
        ax.axvline(ideal, color=CHOSEN, lw=1, ls="--")
        ax.set_xlim(0, 1)
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names if k == 0 else [], fontsize=7)
        ax.set_title(lab, fontsize=8)
        despine(ax)
    fig.tight_layout()
    return fig


def plot_burden(summary, value: str = "burden_items", by: str = "strategy", ax=None):
    """Bar chart of evaluator effort (from a run-summary table)."""
    ax = ax_or_new(ax, (5.5, 3.2))
    g = summary.groupby(by)[value].agg(["mean", "std"])
    ax.bar(range(len(g)), g["mean"], yerr=g["std"].fillna(0), color=BRAND, capsize=3)
    ax.set_xticks(range(len(g)))
    ax.set_xticklabels(g.index, rotation=30, ha="right", fontsize=8)
    ax.set_ylabel(value.replace("burden_", "").replace("_", " "), fontsize=8)
    despine(ax)
    return ax


def plot_critical_difference(avg_ranks, names, cd: float, ax=None, title: str | None = None):
    """Critical-difference diagram (Demšar, 2006): average ranks with bars joining groups not significantly different."""
    ax = ax_or_new(ax, (7, 2.2 + 0.18 * len(names)))
    r = np.asarray(avg_ranks, float)
    k = len(r)
    order = np.argsort(r)
    ax.set_xlim(0.8, k + 0.2)
    ax.set_ylim(0, 1)
    ax.hlines(0.85, 1, k, color=INK, lw=1)
    for t in range(1, k + 1):
        ax.vlines(t, 0.83, 0.87, color=INK, lw=1)
        ax.text(t, 0.9, str(t), ha="center", fontsize=8)
    for n_i, idx in enumerate(order):
        y = 0.7 - n_i * (0.6 / max(k - 1, 1))
        side = "left" if n_i < (k + 1) // 2 else "right"
        x_text = 0.85 if side == "left" else k + 0.15
        ax.plot([r[idx], r[idx], x_text], [0.85, y, y], color=color_for(n_i), lw=1.2)
        ax.text(x_text, y, f"{names[idx]} ({r[idx]:.2f})", ha="right" if side == "left" else "left", va="center",
                fontsize=8)
    groups = []
    for i in range(k):
        j = i
        while j + 1 < k and r[order[j + 1]] - r[order[i]] <= cd:
            j += 1
        if j > i and not any(g[0] <= i and g[1] >= j for g in groups):
            groups.append((i, j))
    for gi, (i, j) in enumerate(groups):
        y = 0.78 - 0.03 * gi
        ax.hlines(y, r[order[i]] - 0.03, r[order[j]] + 0.03, color=INK, lw=3)
    ax.hlines(0.97, 1, 1 + cd, color=CHOSEN, lw=2)
    ax.text(1 + cd / 2, 0.99, f"CD = {cd:.2f}", ha="center", va="bottom", fontsize=7, color=CHOSEN)
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=9)
    return ax


def plot_member_votes(feedback, query, ax=None):
    """Vote shares of panel members per candidate for a ``select`` answer of a :class:`~easyiec.evaluators.Panel`."""
    ax = ax_or_new(ax, (5.5, 3))
    share = feedback.meta.get("vote_share", {})
    ids = query.ids
    ax.bar(range(len(ids)), [share.get(i, 0) for i in ids],
           color=[CHOSEN if i in feedback.selected else BRAND for i in ids])
    ax.axhline(0.5, color=GRAY, lw=1, ls="--")
    ax.set_xticks(range(len(ids)))
    ax.set_xticklabels([f"#{i}" for i in ids], fontsize=7)
    ax.set_ylabel("vote share", fontsize=8)
    ax.set_title(f"panel votes (uncertainty {feedback.uncertainty:.2f})" if feedback.uncertainty is not None else "panel votes",
                 fontsize=9)
    despine(ax)
    return ax
