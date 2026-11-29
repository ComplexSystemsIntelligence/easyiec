"""Statistical inference with AI labels: the alternative annotator test and prediction-powered inference.

* :func:`alt_test` — may an LLM replace the human annotators? (Calderon,
  Reichart and Dror, 2025): leave-one-annotator-out comparison of the LLM with
  each held-out annotator, one-sided paired tests with a cost–benefit margin
  :math:`\\varepsilon`, Benjamini–Yekutieli false-discovery control, winning
  rate :math:`\\omega` (pass if :math:`\\omega\\ge0.5`) and average advantage
  probability :math:`\\rho`.
* :func:`ppi_mean` — prediction-powered inference (Angelopoulos et al., 2023):
  a valid confidence interval for a mean (e.g. the win rate of one design over
  another, or the mean rating of a final design) from many cheap AI labels and
  a few gold-standard human labels.
* :func:`labels_from_records` — item-level labels from IEC answers (duel
  outcomes, ratings, choices) for these tests.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats

__all__ = ["alt_test", "AltTestResult", "benjamini_yekutieli", "ppi_mean", "labels_from_records"]


def benjamini_yekutieli(pvals, q: float = 0.05) -> np.ndarray:
    """Rejections of the Benjamini–Yekutieli step-up procedure (valid under arbitrary dependence)."""
    p = np.asarray(pvals, float)
    m = p.size
    if m == 0:
        return np.zeros(0, bool)
    c_m = np.sum(1.0 / np.arange(1, m + 1))
    order = np.argsort(p)
    thresh = q * np.arange(1, m + 1) / (m * c_m)
    passed = p[order] <= thresh
    k = np.max(np.flatnonzero(passed)) + 1 if passed.any() else 0
    rej = np.zeros(m, bool)
    rej[order[:k]] = True
    return rej


@dataclass
class AltTestResult:
    omega: float
    rho: float
    passed: bool
    epsilon: float
    table: object

    def summary(self) -> dict:
        return {"winning_rate_omega": self.omega, "advantage_rho": self.rho, "passed": self.passed,
                "epsilon": self.epsilon}


def alt_test(humans: dict, llm: dict, *, epsilon: float = 0.15, q: float = 0.05, metric="accuracy",
             test: str = "auto", omega_threshold: float = 0.5) -> AltTestResult:
    """The alternative annotator test.

    Parameters
    ----------
    humans : dict
        ``{annotator: {item: label}}`` with at least three annotators recommended.
    llm : dict
        ``{item: label}``.
    epsilon : float
        Cost–benefit margin (0.2 experts, 0.15 skilled, 0.1 crowd workers, as
        suggested by Calderon et al., 2025).
    q : float
        False-discovery rate of the Benjamini–Yekutieli correction.
    metric : {"accuracy", "rmse"} or callable
        Alignment of one label with the labels of the remaining annotators:
        share of exact matches, negative RMSE, or ``f(label, other_labels) ->
        score`` (larger is better).
    test : {"auto", "t", "wilcoxon"}
        One-sided paired t-test, or Wilcoxon signed-rank (``auto``: Wilcoxon
        for fewer than 30 items).
    """
    import pandas as pd
    ann = list(humans)
    if len(ann) < 2:
        raise ValueError("the alt-test needs at least two human annotators")

    def score(label, others):
        if callable(metric):
            return metric(label, others)
        if metric == "rmse":
            return -float(np.sqrt(np.mean((np.asarray(others, float) - float(label)) ** 2)))
        return float(np.mean([label == o for o in others]))

    rows, pvals, rhos = [], [], []
    for j in ann:
        items = [i for i in humans[j] if i in llm]
        Wf, Wh = [], []
        for i in items:
            others = [humans[k][i] for k in ann if k != j and i in humans[k]]
            if not others:
                continue
            sf, sh = score(llm[i], others), score(humans[j][i], others)
            Wf.append(float(sf >= sh))
            Wh.append(float(sf <= sh))
        Wf, Wh = np.array(Wf), np.array(Wh)
        n = len(Wf)
        if n < 2:
            pvals.append(1.0)
            rhos.append(np.nan)
            rows.append({"annotator": j, "n": n, "rho_llm": np.nan, "rho_human": np.nan, "p_value": 1.0})
            continue
        d = Wh - Wf
        use_w = test == "wilcoxon" or (test == "auto" and n < 30)
        if use_w:
            diff = d - epsilon
            if np.allclose(diff, 0):
                p = 0.5
            else:
                p = float(stats.wilcoxon(diff, alternative="less", zero_method="zsplit").pvalue)
        else:
            s = d.std(ddof=1)
            t = (d.mean() - epsilon) / (s / np.sqrt(n)) if s > 0 else (-np.inf if d.mean() < epsilon else np.inf)
            p = float(stats.t.cdf(t, df=n - 1))
        pvals.append(p)
        rhos.append(Wf.mean())
        rows.append({"annotator": j, "n": n, "rho_llm": Wf.mean(), "rho_human": Wh.mean(), "p_value": p})
    rej = benjamini_yekutieli(pvals, q)
    for r, rj in zip(rows, rej):
        r["llm_wins"] = bool(rj)
    omega = float(np.mean(rej))
    rho = float(np.nanmean(rhos))
    return AltTestResult(omega, rho, omega >= omega_threshold, epsilon, pd.DataFrame(rows))


def ppi_mean(y_labeled, yhat_labeled, yhat_unlabeled, alpha: float = 0.05) -> dict:
    """Prediction-powered estimate and confidence interval of a population mean.

    :math:`\\hat\\theta=\\bar f_{\\text{unlabeled}}-\\overline{(f-y)}_{\\text{labeled}}`
    with variance :math:`\\hat\\sigma_f^2/N+\\hat\\sigma_{f-y}^2/n`
    (Angelopoulos et al., 2023). Also returns the classical estimate from the
    labeled data alone and the naive AI-only estimate for comparison.
    """
    y = np.asarray(y_labeled, float)
    fl = np.asarray(yhat_labeled, float)
    fu = np.asarray(yhat_unlabeled, float)
    n, N = y.size, fu.size
    rect = fl - y
    theta = fu.mean() - rect.mean()
    se = np.sqrt(fu.var(ddof=1) / N + rect.var(ddof=1) / n)
    z = stats.norm.ppf(1 - alpha / 2)
    se_cl = y.std(ddof=1) / np.sqrt(n)
    return {"estimate": float(theta), "ci": (float(theta - z * se), float(theta + z * se)), "se": float(se),
            "classical": float(y.mean()), "classical_ci": (float(y.mean() - z * se_cl), float(y.mean() + z * se_cl)),
            "naive_ai": float(fu.mean()), "n_labeled": n, "n_unlabeled": N}


def labels_from_records(records, name: str):
    """Item-level labels of evaluator ``name`` from ``[(query, {name: Feedback})]``.

    Duels give ``{(query_id, a, b): outcome}``; ratings give
    ``{(query_id, id): rating}``; selections give ``{(query_id, id): 0/1}``.
    """
    out = {}
    for q, fbs in records:
        fb = fbs.get(name)
        if fb is None:
            continue
        if q.kind == "pairs":
            for a, b, o in fb.pair_results:
                out[(q.id, a, b)] = o
        elif q.kind == "rate":
            for i, v in fb.ratings.items():
                out[(q.id, i)] = v
        else:
            ch = set(fb.chosen(q))
            for i in q.ids:
                out[(q.id, i)] = int(i in ch)
    return out
