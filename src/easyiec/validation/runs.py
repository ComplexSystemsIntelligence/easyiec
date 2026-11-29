"""Measures of interactive search runs: anytime curves, effort, burden, diversity, convergence."""

from __future__ import annotations

import warnings

import numpy as np

from ..core.feedback import information_bits

__all__ = ["curve_frame", "aggregate_curves", "evaluations_to_threshold", "area_under_curve", "burden", "diversity",
           "convergence_speed", "run_summary"]


def curve_frame(results, x: str = "n_items", labels=None):
    """Long table of best-so-far oracle utility vs. effort for many results.

    Each result contributes rows ``(run, x, best_true)`` plus the metadata of
    its summary (strategy, evaluator, problem, seed).
    """
    import pandas as pd
    rows = []
    for k, r in enumerate(results):
        xs, ys = r.curve(x)
        meta = r.summary()
        lab = labels[k] if labels is not None else f"{meta['strategy']} | {meta['evaluator']}"
        for a, b in zip(xs, ys):
            rows.append({"run": k, "label": lab, x: a, "best_true": b, **{m: meta[m] for m in ("problem", "strategy",
                                                                                              "evaluator", "seed")}})
    return pd.DataFrame(rows)


def aggregate_curves(df, x: str = "n_items", grid=None, by: str = "label", ci: float = 0.95):
    """Mean and bootstrap confidence band of step-interpolated curves on a common effort grid."""
    import pandas as pd
    out = []
    grid = np.unique(df[x]) if grid is None else np.asarray(grid)
    for lab, g in df.groupby(by):
        runs = []
        for _, rg in g.groupby("run"):
            xs, ys = rg[x].to_numpy(), rg["best_true"].to_numpy()
            idx = np.searchsorted(xs, grid, side="right") - 1
            v = np.where(idx >= 0, ys[np.clip(idx, 0, None)], np.nan)
            runs.append(v)
        R = np.array(runs)
        rng = np.random.default_rng(0)
        with warnings.catch_warnings():  # grid points before the first answer of every run are NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            mean = np.nanmean(R, 0)
            boots = [np.nanmean(R[rng.integers(0, len(R), len(R))], 0) for _ in range(300)]
            lo, hi = np.nanpercentile(boots, [(1 - ci) / 2 * 100, (1 + ci) / 2 * 100], axis=0)
        for k, gx in enumerate(grid):
            out.append({by: lab, x: gx, "mean": mean[k], "lo": lo[k], "hi": hi[k], "n_runs": len(R)})
    return pd.DataFrame(out)


def evaluations_to_threshold(result, threshold: float, x: str = "n_items") -> float:
    """Effort needed to show a candidate with oracle utility ≥ ``threshold`` (``inf`` if never)."""
    xs, ys = result.curve(x)
    hit = np.flatnonzero(ys >= threshold)
    return float(xs[hit[0]]) if hit.size else float("inf")


def area_under_curve(result, budget: float, x: str = "n_items") -> float:
    """Normalized area under the best-so-far curve on ``[0, budget]`` (1 = optimum from the start)."""
    xs, ys = result.curve(x)
    if xs.size == 0:
        return 0.0
    grid = np.linspace(0, budget, 200)
    idx = np.searchsorted(xs, grid, side="right") - 1
    v = np.where(idx >= 0, ys[np.clip(idx, 0, None)], 0.0)
    trap = getattr(np, "trapezoid", None) or getattr(np, "trapz")  # noqa: B009 - NumPy < 2 fallback
    return float(trap(v, grid) / budget)


def burden(log) -> dict:
    """Effort of the evaluator: queries, items viewed, elementary decisions, information bits, human answers, cost."""
    q = len(log.records)
    items = sum(len(r.query.items) for r in log.records)
    dec = sum(int(r.feedback.cost.get("decisions", r.query.n_decisions())) for r in log.records)
    bits = sum(information_bits(r.query) for r in log.records)
    human = sum(1 for r in log.records if r.feedback.escalated or r.feedback.cost.get("human"))
    tin = sum(r.feedback.cost.get("tokens_in", 0) or 0 for r in log.records)
    tout = sum(r.feedback.cost.get("tokens_out", 0) or 0 for r in log.records)
    usd = sum(r.feedback.cost.get("usd", 0) or 0 for r in log.records)
    return {"queries": q, "items": items, "decisions": dec, "bits": float(bits), "human_answers": human,
            "tokens_in": tin, "tokens_out": tout, "usd": float(usd)}


def diversity(log, problem=None, space: str = "genome") -> np.ndarray:
    """Mean pairwise normalized distance of the candidates of each query (genome or phenotype features)."""
    out = []
    for r in log.records:
        inds = r.query.items
        if len(inds) < 2:
            out.append(np.nan)
            continue
        if space == "phenotype" and problem is not None:
            V = np.array([problem.features(i.genome) for i in inds])
        elif problem is not None and problem.space is not None:
            V = np.array([problem.space.normalize(i.genome) for i in inds])
        else:
            V = np.array([np.asarray(i.genome, float) for i in inds])
        d = np.linalg.norm(V[:, None] - V[None, :], axis=2)
        out.append(float(d[np.triu_indices(len(V), 1)].mean() / np.sqrt(V.shape[1])))
    return np.array(out)


def convergence_speed(log, problem) -> np.ndarray:
    """Distance (unit cube) between the centroids of consecutive queries."""
    C = [np.mean([problem.space.normalize(i.genome) for i in r.query.items], 0) for r in log.records]
    return np.array([np.linalg.norm(C[k] - C[k - 1]) for k in range(1, len(C))])


def run_summary(results, threshold: float | None = None, budget: float | None = None):
    """One row per result: final best utility, effort, AUC and effort-to-threshold."""
    import pandas as pd
    rows = []
    for r in results:
        s = r.summary()
        b = burden(r.log)
        row = {**s, **{f"burden_{k}": v for k, v in b.items()}}
        if threshold is not None:
            row["items_to_threshold"] = evaluations_to_threshold(r, threshold)
        if budget is not None:
            row["auc"] = area_under_curve(r, budget)
        rows.append(row)
    return pd.DataFrame(rows)
