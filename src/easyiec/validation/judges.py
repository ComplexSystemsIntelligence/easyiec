"""Diagnostics and audits of evaluators, especially LLM/VLM judges.

* :func:`position_consistency` — the swap test: does the verdict survive
  exchanging A and B? (Zheng et al., 2023; Wang et al., 2024)
* :func:`position_bias` — choice rate by display position in a session log,
  with a χ² test of uniformity.
* :func:`self_consistency` — agreement of repeated answers to identical queries.
* :func:`transitivity` — cyclic triads in a round-robin tournament and the
  Kendall–Babington Smith consistency coefficient.
* :func:`psychometric_audit` — *psychophysics for AI judges*: the probability
  of a correct 2AFC judgment as a function of the physical difference of a
  controlled attribute, fitted with a logistic psychometric function with a
  lapse rate (Wichmann and Hill, 2001). It yields the judge's discrimination
  threshold (the difference judged correctly 75 % of the time), its slope
  and its lapse rate — interpretable quantities for comparing people,
  simulated users and models on equal terms.
* :func:`calibration` — expected calibration error of self-reported confidence.
* :func:`audit_judge` — a battery of the above in one report.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np
from scipy import stats
from scipy.optimize import minimize

from ..core.feedback import Query
from ..core.individual import IdFactory, Individual
from ..preference.aggregation import cyclic_triads

__all__ = ["make_individuals", "position_consistency", "position_bias", "self_consistency", "transitivity",
           "psychometric_audit", "PsychometricResult", "calibration", "scale_usage", "audit_judge", "JudgeAudit"]

_ids = IdFactory(10_000_000)


def make_individuals(genomes, generation: int = 0) -> list[Individual]:
    """Wrap genomes as individuals with fresh identifiers (for audits outside sessions)."""
    return [Individual(genome=g, id=_ids(), generation=generation, origin="audit") for g in genomes]


def _attach(evaluator, problem):
    if getattr(evaluator, "problem", "missing") is None:
        evaluator.problem = problem


def position_consistency(evaluator, problem, n_pairs: int = 20, seed: int = 0, goal: str | None = None,
                         genomes=None) -> dict:
    """Swap test on random pairs.

    Each pair is asked twice, as (A, B) and as (B, A), in separate ``pairs``
    queries (use a judge with ``debias="none"`` to measure its raw behaviour).

    Returns
    -------
    dict
        ``consistency`` (share of pairs with the same winner in both orders,
        ties counted as consistent only if both are ties), ``first_win_rate``
        (share of decisive answers won by the first-shown candidate; 0.5 =
        unbiased), ``tie_rate`` and a per-pair table.
    """
    import pandas as pd
    _attach(evaluator, problem)
    rng = np.random.default_rng(seed)
    G = genomes if genomes is not None else [problem.random(rng) for _ in range(2 * n_pairs)]
    inds = make_individuals(G)
    rows = []
    first_wins = decisive = ties = 0
    for k in range(n_pairs):
        a, b = inds[2 * k], inds[2 * k + 1]
        q1 = Query("pairs", [a, b], pairs=[(0, 1)], goal=goal)
        q2 = Query("pairs", [b, a], pairs=[(0, 1)], goal=goal)
        o1 = evaluator.evaluate(q1).pair_results[0][2]
        o2 = evaluator.evaluate(q2).pair_results[0][2]
        win1 = "A" if o1 > 0.5 else ("B" if o1 < 0.5 else "tie")
        win2 = "B" if o2 > 0.5 else ("A" if o2 < 0.5 else "tie")  # mapped back to the original labels
        for o in (o1, o2):
            if o == 0.5:
                ties += 1
            else:
                decisive += 1
                first_wins += int(o > 0.5)
        rows.append({"pair": k, "order_AB": win1, "order_BA": win2, "consistent": win1 == win2})
    df = pd.DataFrame(rows)
    return {"consistency": float(df["consistent"].mean()), "first_win_rate": first_wins / decisive if decisive else np.nan,
            "tie_rate": ties / (2 * n_pairs), "table": df}


def position_bias(log, kinds=("select", "best_worst", "line")) -> dict:
    """Choice rate by display position in a session log, with a χ² test of uniformity.

    For every answered query of the given kinds the display position of each
    chosen candidate is counted; under no position bias the expected rate of
    a position is proportional to how often it was shown.
    """
    chosen = {}
    shown = {}
    for r in log.records:
        q, fb = r.query, r.feedback
        if q.kind not in kinds:
            continue
        pos = fb.positions or q.ids
        ch = set(fb.chosen(q))
        for p, i in enumerate(pos):
            shown[p] = shown.get(p, 0) + 1
            chosen[p] = chosen.get(p, 0) + int(i in ch)
    if not shown:
        return {"rate": {}, "chi2": np.nan, "p_value": np.nan}
    P = sorted(shown)
    obs = np.array([chosen.get(p, 0) for p in P], float)
    n_sh = np.array([shown[p] for p in P], float)
    exp = obs.sum() * n_sh / n_sh.sum()
    ok = exp > 0
    chi2, pv = stats.chisquare(obs[ok], exp[ok]) if ok.sum() > 1 and obs.sum() > 0 else (np.nan, np.nan)
    return {"rate": {p: chosen.get(p, 0) / shown[p] for p in P}, "chi2": float(chi2), "p_value": float(pv)}


def self_consistency(evaluator, queries, repeats: int = 3) -> dict:
    """Mean pairwise agreement of repeated answers to the same queries."""
    from ..evaluators.hybrid import disagreement
    agree = []
    for q in queries:
        answers = [evaluator.evaluate(q) for _ in range(repeats)]
        for a, b in itertools.combinations(answers, 2):
            agree.append(1 - disagreement(q, a, b))
    return {"self_consistency": float(np.mean(agree)) if agree else np.nan, "n": len(agree)}


def transitivity(evaluator, problem, n_items: int = 7, seed: int = 0, goal: str | None = None, genomes=None,
                 batch: int = 6) -> dict:
    """Round-robin duels among ``n_items`` candidates; cyclic triads and consistency ζ."""
    _attach(evaluator, problem)
    rng = np.random.default_rng(seed)
    G = genomes if genomes is not None else [problem.random(rng) for _ in range(n_items)]
    inds = make_individuals(G)
    allpairs = list(itertools.combinations(range(len(inds)), 2))
    rng.shuffle(allpairs)
    results = []
    for s in range(0, len(allpairs), batch):
        chunk = allpairs[s:s + batch]
        used = sorted({i for p in chunk for i in p})
        remap = {o: k for k, o in enumerate(used)}
        q = Query("pairs", [inds[i] for i in used], pairs=[(remap[a], remap[b]) for a, b in chunk], goal=goal)
        fb = evaluator.evaluate(q)
        results += fb.to_pairs(q)
    d, zeta = cyclic_triads(results, [i.id for i in inds])
    return {"cyclic_triads": d, "consistency_zeta": zeta, "n_items": len(inds), "n_duels": len(allpairs)}


@dataclass
class PsychometricResult:
    """Fitted 2AFC psychometric function (Weibull with lapse rate; Wichmann and Hill, 2001).

    :math:`P(\\Delta)=\\tfrac12+(\\tfrac12-\\lambda)\\bigl(1-\\exp(-(\\Delta/\\alpha)^{\\beta})\\bigr)` with
    scale :math:`\\alpha`, shape :math:`\\beta` and lapse rate :math:`\\lambda`; :math:`P(0)=\\tfrac12`
    (guessing) and :math:`P(\\infty)=1-\\lambda`.
    """

    deltas: np.ndarray
    p_correct: np.ndarray
    n: np.ndarray
    alpha: float
    beta: float
    lapse: float
    threshold75: float
    accuracy: float
    attribute: str = ""
    raw: list = field(default_factory=list)

    def predict(self, d):
        d = np.clip(np.asarray(d, float), 0, None)
        return 0.5 + (0.5 - self.lapse) * (1 - np.exp(-(d / self.alpha) ** self.beta))

    def summary(self) -> dict:
        return {"attribute": self.attribute, "accuracy": self.accuracy, "threshold75": self.threshold75,
                "slope_beta": self.beta, "lapse": self.lapse, "n": int(self.n.sum())}


def _fit_psychometric(delta, correct, max_lapse: float = 0.1):
    """Maximum-likelihood Weibull 2AFC fit; returns ``(alpha, beta, lapse)``."""
    delta = np.clip(np.asarray(delta, float), 0, None)
    correct = np.asarray(correct, float)
    scale = np.median(delta[delta > 0]) if np.any(delta > 0) else 1.0

    def unpack(th):
        return scale * np.exp(th[0]), np.exp(th[1]), max_lapse / (1 + np.exp(-th[2]))

    def nll(th):
        a, b, lam = unpack(th)
        p = 0.5 + (0.5 - lam) * (1 - np.exp(-(delta / a) ** b))
        p = np.clip(p, 1e-6, 1 - 1e-6)
        # weak priors keep the shape and lapse in plausible ranges with few trials
        return -np.sum(correct * np.log(p) + (1 - correct) * np.log(1 - p)) + 0.05 * (th[1] - np.log(2)) ** 2 \
            + 0.05 * (th[2] + 2) ** 2

    best = None
    for a0 in (-1.0, 0.0, 1.0):
        for b0 in (np.log(1.2), np.log(3.0)):
            r = minimize(nll, [a0, b0, -2.0], method="Nelder-Mead", options={"maxiter": 4000, "xatol": 1e-7})
            if best is None or r.fun < best.fun:
                best = r
    a, b, lam = unpack(best.x)
    return float(a), float(b), float(lam)


def psychometric_audit(evaluator, problem, attribute, *, goal: str, n_levels: int = 6, per_level: int = 10,
                       pool: int = 300, seed: int = 0, batch: int = 5, name: str | None = None) -> PsychometricResult:
    """Measure how well an evaluator discriminates a controlled attribute.

    Parameters
    ----------
    evaluator : Evaluator
        Asked ``pairs`` queries with the given ``goal``.
    problem : Problem
    attribute : callable or str
        ``genome -> value`` (larger = more of the attribute) or the name of a
        phenotype feature (``problem.feature_names``).
    goal : str
        Instruction naming the attribute ("Choose the brighter image").
    n_levels, per_level : int
        Difference levels (quantile bins of |Δattribute|) and duels per level.
    pool : int
        Random genomes from which the duels are drawn.

    Returns
    -------
    PsychometricResult
    """
    _attach(evaluator, problem)
    rng = np.random.default_rng(seed)
    if isinstance(attribute, str):
        fi = problem.feature_names.index(attribute)
        name = name or attribute

        def attr(g):
            return float(problem.features(g)[fi])
    else:
        attr = attribute
    G = [problem.random(rng) for _ in range(pool)]
    vals = np.array([attr(g) for g in G])
    I, J = np.triu_indices(len(G), 1)
    D = np.abs(vals[I] - vals[J])
    # geometrically spaced quantiles: most levels near the (unknown) threshold, i.e. at small differences
    probs = np.r_[0.0, np.geomspace(0.01, 1.0, n_levels)]
    edges = np.quantile(D[D > 0], probs)
    duels = []
    for lv in range(n_levels):
        idx = np.flatnonzero((D >= edges[lv]) & (D <= edges[lv + 1]))
        pick = rng.choice(idx, size=min(per_level, idx.size), replace=False)
        duels += [(I[k], J[k], D[k], lv) for k in pick]
    rng.shuffle(duels)
    inds = make_individuals(G)
    deltas, correct, raw = [], [], []
    for s in range(0, len(duels), batch):
        chunk = duels[s:s + batch]
        used = sorted({i for c in chunk for i in c[:2]})
        remap = {o: k for k, o in enumerate(used)}
        pairs = []
        for i, j, _, _ in chunk:
            pairs.append((remap[i], remap[j]) if rng.random() < 0.5 else (remap[j], remap[i]))
        q = Query("pairs", [inds[u] for u in used], pairs=pairs, goal=goal)
        fb = evaluator.evaluate(q)
        res = {(a, b): o for a, b, o in fb.pair_results}
        for (pa, pb), (_i, _j, d, lv) in zip(pairs, chunk):
            ia, ib = q.items[pa], q.items[pb]
            o = res.get((ia.id, ib.id), 0.5)
            va, vb = vals[used[pa]], vals[used[pb]]
            if o == 0.5:
                c = 0.5
            else:
                c = float((o > 0.5) == (va > vb))
            deltas.append(d)
            correct.append(c)
            raw.append({"delta": d, "level": lv, "outcome": o, "a": va, "b": vb})
    deltas, correct = np.array(deltas), np.array(correct)
    a, b, lam = _fit_psychometric(deltas, correct)
    centers = [(edges[k] + edges[k + 1]) / 2 for k in range(n_levels)]
    levels = np.array([r["level"] for r in raw])
    pc = np.array([correct[levels == k].mean() if (levels == k).any() else np.nan for k in range(n_levels)])
    nn = np.array([(levels == k).sum() for k in range(n_levels)])
    # threshold where P = 0.75: 0.75 = 0.5 + (0.5-lam) F  ->  F = 0.25/(0.5-lam), Weibull inverse
    s = 0.25 / max(0.5 - lam, 1e-6)
    thr = a * (-np.log(1 - s)) ** (1 / b) if 0 < s < 1 else np.inf
    if not np.isfinite(thr) or thr > 3 * float(np.max(deltas)):
        thr = np.inf  # the 75 % level is not reached within (a reasonable extrapolation of) the tested range
    return PsychometricResult(np.array(centers), pc, nn, a, b, lam, float(thr), float(correct.mean()),
                              name or getattr(attribute, "__name__", "attribute"), raw)


def calibration(confidence, correct, n_bins: int = 10) -> dict:
    """Expected calibration error and the reliability table of self-reported confidence."""
    import pandas as pd
    c = np.clip(np.asarray(confidence, float), 0, 1)
    y = np.asarray(correct, float)
    edges = np.linspace(0, 1, n_bins + 1)
    rows = []
    ece = 0.0
    for k in range(n_bins):
        m = (c >= edges[k]) & ((c < edges[k + 1]) if k < n_bins - 1 else (c <= 1))
        if m.any():
            rows.append({"bin": k, "confidence": c[m].mean(), "accuracy": y[m].mean(), "n": int(m.sum())})
            ece += m.mean() * abs(c[m].mean() - y[m].mean())
    return {"ece": float(ece), "table": pd.DataFrame(rows)}


def scale_usage(ratings, scale=(1, 10)) -> dict:
    """How an evaluator uses a rating scale: entropy (bits, normalized), range used, mean and spread."""
    r = np.asarray(list(ratings), float)
    lo, hi = scale
    levels = np.arange(lo, hi + 1)
    counts = np.array([(np.round(r) == v).sum() for v in levels], float)
    p = counts / max(counts.sum(), 1)
    nz = p[p > 0]
    ent = float(-(nz * np.log2(nz)).sum() / np.log2(len(levels)))
    return {"entropy": ent, "range_used": float((r.max() - r.min()) / (hi - lo)) if r.size else 0.0,
            "mean": float(r.mean()) if r.size else np.nan, "std": float(r.std()) if r.size else np.nan}


@dataclass
class JudgeAudit:
    """Results of :func:`audit_judge`."""

    name: str
    position: dict
    transitivity: dict
    self_consistency: dict
    psychometric: PsychometricResult | None = None
    cost: dict = field(default_factory=dict)

    def summary(self) -> dict:
        out = {"judge": self.name, "position_consistency": self.position["consistency"],
               "first_win_rate": self.position["first_win_rate"], "tie_rate": self.position["tie_rate"],
               "cyclic_triads": self.transitivity["cyclic_triads"],
               "consistency_zeta": self.transitivity["consistency_zeta"],
               "self_consistency": self.self_consistency["self_consistency"]}
        if self.psychometric is not None:
            out.update({f"psy_{k}": v for k, v in self.psychometric.summary().items() if k != "attribute"})
        out.update(self.cost)
        return out


def audit_judge(evaluator, problem, *, goal: str | None = None, n_pairs: int = 20, n_items: int = 7,
                repeats: int = 2, attribute=None, attribute_goal: str | None = None, seed: int = 0) -> JudgeAudit:
    """Swap test, transitivity, self-consistency and (optionally) a psychometric audit in one call."""
    usage0 = dict(getattr(getattr(evaluator, "client", None), "usage", {}) or {})
    pos = position_consistency(evaluator, problem, n_pairs=n_pairs, seed=seed, goal=goal)
    tr = transitivity(evaluator, problem, n_items=n_items, seed=seed + 1, goal=goal)
    rng = np.random.default_rng(seed + 2)
    inds = make_individuals([problem.random(rng) for _ in range(6)])
    qs = [Query("select", inds, n_select=2, goal=goal)]
    sc = self_consistency(evaluator, qs, repeats=repeats + 1)
    psy = None
    if attribute is not None:
        psy = psychometric_audit(evaluator, problem, attribute, goal=attribute_goal or goal or "", seed=seed + 3)
    usage1 = dict(getattr(getattr(evaluator, "client", None), "usage", {}) or {})
    cost = {k: usage1.get(k, 0) - usage0.get(k, 0) for k in ("calls", "input_tokens", "output_tokens", "usd")} if usage1 else {}
    return JudgeAudit(getattr(evaluator, "name", type(evaluator).__name__), pos, tr, sc, psy, cost)
