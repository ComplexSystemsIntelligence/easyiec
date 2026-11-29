"""Experiment drivers: algorithm benchmarks with simulated users and evaluator-comparison studies.

* :func:`run_benchmark` — every combination of problems × strategies ×
  simulated-user models × seeds, with ground-truth curves and summaries.
* :func:`compare_evaluators` — the same queries answered by several
  evaluators (e.g. a simulated or real person, several LLM judges, a panel):
  agreement matrix, accuracy against an oracle, whether the reported
  uncertainty predicts errors (AUROC), cost — the core of a judge-substitution
  study before an AI judge is allowed to replace people in a session.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from ..core.feedback import Query
from ..core.session import Budget, Session
from .agreement import feedback_agreement, pairwise_agreement_matrix
from .judges import make_individuals
from .runs import aggregate_curves, curve_frame, run_summary

__all__ = ["run_benchmark", "BenchmarkResult", "compare_evaluators", "EvaluatorComparison", "auroc"]


@dataclass
class BenchmarkResult:
    results: list
    curves: object
    summary: object
    seconds: float

    def aggregate(self, x: str = "n_items", by: str = "label", grid=None):
        return aggregate_curves(self.curves, x=x, by=by, grid=grid)


def _one(args):
    pname, pf, sname, sf, uname, uf, seed, budget = args
    prob = pf() if callable(pf) else pf
    strat = sf()
    user = uf(prob, seed)
    s = Session(prob, strat, user, budget=Budget(**budget), seed=seed)
    res = s.run()
    res.strategy = sname
    res.evaluator = uname
    return pname, res


def run_benchmark(problems: dict, strategies: dict, users: dict, seeds=range(5), *, generations: int | None = 20,
                  max_items: int | None = None, n_jobs: int = 1, x: str = "n_items", verbose: bool = False) -> BenchmarkResult:
    """Run a factorial benchmark.

    Parameters
    ----------
    problems : dict
        ``{name: Problem or factory}``.
    strategies : dict
        ``{name: factory}`` returning a fresh strategy.
    users : dict
        ``{name: factory(problem, seed) -> evaluator}`` (simulated users or
        any evaluator with a ``true_utility``).
    seeds : iterable of int
    generations, max_items : int, optional
        Budget per run.
    n_jobs : int
        Worker processes (``concurrent.futures``); 1 runs sequentially.

    Returns
    -------
    BenchmarkResult
        ``results`` (list of :class:`~easyiec.Result`), ``curves`` (long
        table), ``summary`` (one row per run).
    """
    budget = {"max_generations": generations, "max_items": max_items}
    jobs = [(pn, pf, sn, sf, un, uf, seed, budget) for pn, pf in problems.items() for sn, sf in strategies.items()
            for un, uf in users.items() for seed in seeds]
    t0 = time.time()
    out = []
    if n_jobs == 1:
        for j in jobs:
            out.append(_one(j))
            if verbose:
                print(f"{j[0]} | {j[2]} | {j[4]} | seed {j[6]}: best {out[-1][1].best_true:.3f}")
    else:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(n_jobs) as ex:
            out = list(ex.map(_one, jobs))
    results = []
    labels = []
    for pname, r in out:
        r.summary_problem = pname
        results.append(r)
        labels.append(f"{r.strategy} | {r.evaluator}")
    cf = curve_frame(results, x=x, labels=labels)
    cf["problem"] = [results[k].summary_problem for k in cf["run"]]
    cf["strategy"] = [results[k].strategy for k in cf["run"]]
    cf["user"] = [results[k].evaluator for k in cf["run"]]
    sm = run_summary(results)
    sm["problem"] = [r.summary_problem for r in results]
    return BenchmarkResult(results, cf, sm, time.time() - t0)


def auroc(scores, labels) -> float:
    """Area under the ROC curve of ``scores`` for binary ``labels`` (Mann–Whitney formulation)."""
    s = np.asarray(scores, float)
    y = np.asarray(labels, bool)
    if y.all() or (~y).all():
        return float("nan")
    pos, neg = s[y], s[~y]
    gt = (pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()
    return float(gt / (pos.size * neg.size))


@dataclass
class EvaluatorComparison:
    """Outcome of :func:`compare_evaluators`."""

    records: list
    names: list
    agreement: object
    accuracy: dict = field(default_factory=dict)
    uncertainty_auroc: dict = field(default_factory=dict)
    cost: dict = field(default_factory=dict)
    reference: str | None = None

    def table(self):
        import pandas as pd
        rows = []
        for n in self.names:
            row = {"evaluator": n}
            if self.reference and n != self.reference:
                row[f"agreement_with_{self.reference}"] = float(self.agreement.loc[n, self.reference])
            if n in self.accuracy:
                row["oracle_accuracy"] = self.accuracy[n]
            if n in self.uncertainty_auroc:
                row["uncertainty_auroc"] = self.uncertainty_auroc[n]
            row.update({f"cost_{k}": v for k, v in self.cost.get(n, {}).items()})
            rows.append(row)
        return pd.DataFrame(rows)


def compare_evaluators(problem, evaluators: dict, *, n_queries: int = 20, kind: str = "pairs", n_items: int = 6,
                       reference: str | None = None, oracle=None, seed: int = 0, genomes=None,
                       goal: str | None = None) -> EvaluatorComparison:
    """Ask the same random queries to several evaluators and compare their answers.

    Parameters
    ----------
    problem : Problem
    evaluators : dict
        ``{name: Evaluator}``.
    n_queries, kind, n_items : int, str, int
        Query design (``kind="pairs"`` asks ``n_items // 2`` duels per query).
    reference : str, optional
        Evaluator taken as the gold standard (e.g. ``"human"``).
    oracle : callable, optional
        Ground-truth utility; adds each evaluator's accuracy (agreement with a
        noise-free answer) and the AUROC of its uncertainty for predicting
        its errors.
    """
    from ..evaluators.base import feedback_from_scores
    rng = np.random.default_rng(seed)
    for ev in evaluators.values():
        if getattr(ev, "problem", "missing") is None:
            ev.problem = problem
    records = []
    t_used = {n: 0.0 for n in evaluators}
    for qi in range(n_queries):
        G = genomes[qi] if genomes is not None else [problem.random(rng) for _ in range(n_items)]
        inds = make_individuals(G)
        if kind == "pairs":
            idx = list(range(len(inds)))
            rng.shuffle(idx)
            q = Query("pairs", inds, pairs=[(idx[k], idx[k + 1]) for k in range(0, len(idx) - 1, 2)], goal=goal)
        elif kind == "select":
            q = Query("select", inds, n_select=max(1, len(inds) // 3), goal=goal)
        else:
            q = Query(kind, inds, goal=goal)
        fbs = {}
        for n, ev in evaluators.items():
            t0 = time.time()
            fbs[n] = ev.evaluate(q)
            t_used[n] += time.time() - t0
        if oracle is not None:
            fbs["_oracle"] = feedback_from_scores(q, {it.id: float(oracle(it.genome)) for it in q.items}, "oracle")
        records.append((q, fbs))
    names = list(evaluators)
    agree = pairwise_agreement_matrix(records, names)
    acc, aur = {}, {}
    if oracle is not None:
        for n in names:
            a = [feedback_agreement(q, f[n], f["_oracle"]) for q, f in records]
            acc[n] = float(np.mean(a))
            u = [f[n].uncertainty for q, f in records]
            if all(v is not None for v in u):
                err = [x < 0.999 for x in a]
                aur[n] = auroc(u, err)
    cost = {}
    for n in evaluators:
        c = {"seconds": t_used[n]}
        tot = {}
        for _q, f in records:
            for k, v in f[n].cost.items():
                if isinstance(v, (int, float)) and k in ("tokens_in", "tokens_out", "usd", "calls"):
                    tot[k] = tot.get(k, 0) + v
        c.update(tot)
        cost[n] = c
    return EvaluatorComparison(records, names, agree, acc, aur, cost, reference)
