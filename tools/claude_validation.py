"""Validation study of Claude models as IEC evaluators (data of the book's case-study chapter).

Usage (offline dry run with the mock judge):
    python tools/claude_validation.py --dry-run --out validation_results
Real run (needs ANTHROPIC_API_KEY in the environment or in Colab secrets):
    python tools/claude_validation.py --models claude-haiku-5-5,claude-sonnet-5-5 --out validation_results

V1  psychometric audits on three controlled attributes with known ground truth
    (fractal brightness, facial happiness, segmentation accuracy = Dice)
V2  swap test (position consistency) and transitivity of raw judgments on an aesthetic goal
V3  judge substitution: Claude vs. simulated users vs. oracle on two problems with ground truth,
    split into clear duels and near ties, and repeated on plausible PID controllers
V4  closed-loop IEC on image segmentation driven by Claude (true Dice tracked)
V5  calibrated hybrid for each model: a calibration session, then the risk-control policy

All API calls go through a disk cache (``<out>/cache``), so the study can be
re-analysed without new costs; every raw answer is stored in ``results.json``.
"""

from __future__ import annotations

import argparse
import json
import pathlib
import time
import warnings

import numpy as np

import easyiec as ei
from easyiec.evaluators import CachedClient, EscalationEvaluator, LLMJudge, MockJudgeClient, SimulatedUser
from easyiec.evaluators.llm import AnthropicClient
from easyiec.problems import ChernoffFace, ImageSegmentation, JuliaSet, PIDTuning
from easyiec.strategies import InteractiveDE, InteractiveGA, RandomSearch
from easyiec.validation import compare_evaluators, position_consistency, psychometric_audit, transitivity

warnings.filterwarnings("ignore")


def _jsonable(v):
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    if hasattr(v, "to_dict") and hasattr(v, "columns"):
        return v.to_dict(orient="records")
    return v


def make_judge(client, problem, **kw):
    kw.setdefault("image_size", 224)
    return LLMJudge(client, problem, **kw)


def split_by_difference(cmp, prob, names, clear: float = 0.05) -> dict:
    """Accuracy and tie rate of each evaluator on clear duels and on near ties of the oracle."""
    rows = []
    for q, fbs in cmp.records:
        U = {it.id: float(prob.utility(it.genome)) for it in q.items}
        for x, y, o in fbs["_oracle"].pair_results:
            r = {"du": abs(U[x] - U[y]), "o": o}
            for n in names:
                d = {(a, b): v for a, b, v in fbs[n].pair_results}
                r[n] = d[(x, y)] if (x, y) in d else 1 - d[(y, x)]
            rows.append(r)
    out = {"n_pairs": len(rows), "acc_all": cmp.accuracy}
    for lab, sel in [("clear", [r for r in rows if r["du"] >= clear]), ("near_tie", [r for r in rows if r["du"] < clear])]:
        out[lab] = {"n": len(sel)}
        for n in names:
            if sel:
                out[lab][n] = {"acc": float(np.mean([1 - abs(r[n] - r["o"]) for r in sel])),
                               "tie_rate": float(np.mean([r[n] == 0.5 for r in sel]))}
    return out


def run_study(clients: dict, out: pathlib.Path, scale: float = 1.0, seed: int = 0) -> dict:
    out = pathlib.Path(out)
    res = {"meta": {"easyiec": ei.__version__, "models": list(clients), "started": time.time(), "scale": scale}}
    per_level = max(4, int(8 * scale))
    julia, face, seg, pid = JuliaSet(), ChernoffFace(), ImageSegmentation(), PIDTuning()

    # ------------------------------------------------------------------ V1 psychometric audits
    audits = {
        "brightness": (julia, lambda g: float(julia.features(g)[0]),
                       "Choose the brighter image (the one with more light overall)."),
        "happiness": (face, lambda g: float(face.features(g)[0]), "Choose the face that looks happier."),
        "segmentation": (seg, lambda g: seg.objectives(g)["dice"],
                         "Choose the segmentation whose red outlines match the bright cells more accurately "
                         "(cells found, outlines tight, no noise, no merged or missed cells)."),
    }
    res["V1"] = {}
    for mname, client in clients.items():
        res["V1"][mname] = {}
        for aname, (prob, attr, goal) in audits.items():
            j = make_judge(client, prob, debias="reverse", seed=seed)
            r = psychometric_audit(j, prob, attr, goal=goal, n_levels=5, per_level=per_level, pool=160, seed=seed,
                                   name=aname)
            res["V1"][mname][aname] = {**r.summary(), "deltas": r.deltas, "p_correct": r.p_correct, "n": r.n,
                                       "alpha": r.alpha, "beta": r.beta, "raw": r.raw}
            print(f"V1 {mname} {aname}: acc={r.accuracy:.3f} thr={r.threshold75:.3g}")
    # simulated reference observers for the same audits
    res["V1"]["simulated (noise 0.02)"] = {}
    for aname, (prob, attr, goal) in audits.items():
        u = SimulatedUser(prob, attr, noise=0.02, seed=seed)
        r = psychometric_audit(u, prob, attr, goal=goal, n_levels=5, per_level=per_level, pool=160, seed=seed, name=aname)
        res["V1"]["simulated (noise 0.02)"][aname] = {**r.summary(), "deltas": r.deltas, "p_correct": r.p_correct,
                                                      "n": r.n, "alpha": r.alpha, "beta": r.beta}

    # ------------------------------------------------------------------ V2 swap test and transitivity (raw judge)
    res["V2"] = {}
    goal = "Choose the more beautiful, intricate and harmoniously coloured fractal."
    for mname, client in clients.items():
        j = make_judge(client, julia, debias="none", seed=seed)
        pc = position_consistency(j, julia, n_pairs=max(6, int(15 * scale)), seed=seed, goal=goal)
        tr = transitivity(j, julia, n_items=7, seed=seed + 1, goal=goal)
        res["V2"][mname] = {"position": {k: v for k, v in pc.items() if k != "table"}, "table": pc["table"],
                            "transitivity": tr}
        print(f"V2 {mname}: consistency={pc['consistency']:.2f} first-win={pc['first_win_rate']:.2f} "
              f"triads={tr['cyclic_triads']}")

    # ------------------------------------------------------------------ V3 judge substitution
    # Duels are also split by the oracle utility difference (clear: |du| >= 0.05; near ties), and the PID
    # comparison is repeated on plausible controllers (utility above 0.05), because most random PID genomes
    # give an unusable controller and the duels between them are near ties.
    res["V3"], res["V3x"] = {}, {}
    rng = np.random.default_rng(7)
    plausible = []
    while len(plausible) < 60:
        g = pid.random(rng)
        if pid.utility(g) > 0.05:
            plausible.append(g)
    plausible = [plausible[i * 6:(i + 1) * 6] for i in range(10)]
    pid_goal = ("Choose the controller with fast, well-damped setpoint tracking, good disturbance rejection and "
                "smooth control action.")
    for pname, prob, goal, G in [("segmentation", seg, audits["segmentation"][2], None), ("pid", pid, pid_goal, None),
                                 ("pid_plausible", pid, pid_goal, plausible)]:
        evs = {m: make_judge(c, prob, debias="reverse", seed=seed, goal=goal) for m, c in clients.items()}
        evs["simulated careful (0.02)"] = SimulatedUser(prob, "default", noise=0.02, seed=seed + 5)
        evs["simulated noisy (0.15)"] = SimulatedUser(prob, "default", noise=0.15, seed=seed + 6)
        cmp = compare_evaluators(prob, evs, n_queries=max(4, int(10 * scale)), kind="pairs", n_items=6,
                                 oracle=lambda g, prob=prob: prob.utility(g), seed=seed, goal=goal, genomes=G)
        if G is None:
            res["V3"][pname] = {"agreement": cmp.agreement.round(4).to_dict(), "table": cmp.table(),
                                "accuracy": cmp.accuracy, "uncertainty_auroc": cmp.uncertainty_auroc}
            print(f"V3 {pname}: accuracy {cmp.accuracy}")
        res["V3x"][pname] = split_by_difference(cmp, prob, list(evs))

    # ------------------------------------------------------------------ V4 closed-loop IEC on segmentation
    res["V4"] = {}
    gens = max(3, int(8 * scale))
    oracle = lambda g: seg.utility(g)  # noqa: E731
    for seed_k in range(2 if scale >= 1 else 1):
        runs = {}
        for mname, client in clients.items():
            j = make_judge(client, seg, debias="reverse", seed=seed_k, goal=audits["segmentation"][2])
            r = ei.run(seg, InteractiveGA(pop_size=9, n_select=3), j, generations=gens, seed=seed_k, oracle=oracle)
            runs[mname] = r
        runs["simulated user (0.05)"] = ei.run(seg, InteractiveGA(pop_size=9, n_select=3),
                                               SimulatedUser(seg, "default", noise=0.05, seed=seed_k),
                                               generations=gens, seed=seed_k)
        runs["random search"] = ei.run(seg, RandomSearch(pop_size=9, n_select=3),
                                       SimulatedUser(seg, "default", noise=0.05, seed=seed_k), generations=gens,
                                       seed=seed_k)
        for name, r in runs.items():
            xs, ys = r.curve("n_items")
            best = r.best
            res["V4"].setdefault(name, []).append({
                "seed": seed_k, "n_items": xs, "best_true": ys,
                "chosen_true": [[r.log.true_utility(i) for i in rec.feedback.chosen(rec.query)] for rec in r.log.records],
                "best_objectives": seg.objectives(best.genome) if best is not None else None,
                "rationales": [rec.feedback.rationale[:300] for rec in r.log.records][:4],
                "usd": r.log.records[-1].usd_cum})
        print(f"V4 seed {seed_k}: " + ", ".join(f"{n}={r.best_true:.3f}" for n, r in runs.items()))

    # ------------------------------------------------------------------ V5 calibrated hybrid escalation
    # For each model: a calibration session (the person answers every duel, the model answers too), then a
    # risk-controlled session on the same problem: eight duels per query (differential evolution), tolerance
    # 0.3 on the model-person disagreement, one label per duel.
    res["V5models"] = {}
    goal = audits["segmentation"][2]
    for mname, client in clients.items():
        j = make_judge(client, seg, debias="reverse", seed=seed, goal=goal)
        person = SimulatedUser(seg, "default", noise=0.02, seed=seed + 9)
        calib = EscalationEvaluator(j, person, threshold=-1.0)
        ei.run(seg, InteractiveDE(pop_size=8), calib, generations=max(4, int(8 * scale)), seed=seed + 100,
               oracle=oracle)
        j = make_judge(client, seg, debias="reverse", seed=seed, goal=goal)
        person = SimulatedUser(seg, "default", noise=0.02, seed=seed + 9)
        esc = EscalationEvaluator(j, person, policy="risk", epsilon=0.3, delta=0.1, audit=0.15,
                                  calibration=calib.labels, granularity="decision", min_labels=4, seed=seed)
        r = ei.run(seg, InteractiveDE(pop_size=8), esc, generations=max(4, int(10 * scale)), seed=seed, oracle=oracle)
        L = calib.labels
        res["V5models"][mname] = {
            "calibration_labels": L, "calib_n": len(L),
            "calib_mean_d": float(np.average([x[1] for x in L], weights=[x[3] for x in L])) if L else None,
            "summary": esc.summary(), "trace": esc.trace, "n_items": r.curve("n_items")[0],
            "best_true": r.curve("n_items")[1]}
        print("V5", mname, esc.summary())

    res["usage"] = {m: dict(getattr(c, "usage", {})) for m, c in clients.items()}
    res["meta"]["seconds"] = time.time() - res["meta"]["started"]
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(_jsonable(res), indent=1))
    (out / "results_compact.json").write_text(json.dumps(compact(res)))
    return res


def smoke(models=("claude-haiku-5-5", "claude-sonnet-5-5"), effort="low"):
    """One judged duel per model: checks the key, the model names and the API version before the study."""
    import numpy as np

    from easyiec.core.feedback import Query
    from easyiec.validation import make_individuals
    julia = JuliaSet()
    a, b = make_individuals(julia.random(np.random.default_rng(1), 2))
    for m in models:
        client = AnthropicClient(m, effort=effort or None)
        judge = make_judge(client, julia, debias="none", image_size=160)
        fb = judge.evaluate(Query("pairs", [a, b], goal="Choose the brighter image."))
        print(m, "->", fb.pair_results, "|", fb.rationale[:120], "|", client.usage)


def compact(res: dict) -> dict:
    """The parts of the results that the book needs (small enough to inspect in a notebook)."""
    out = {"meta": res["meta"], "usage": res.get("usage", {})}
    out["V1"] = {ev: {a: {k: v for k, v in s.items() if k != "raw"} for a, s in d.items()} for ev, d in res["V1"].items()}
    out["V2"] = {m: {"position": v["position"], "transitivity": v["transitivity"]} for m, v in res["V2"].items()}
    out["V3"] = {p: {"accuracy": v["accuracy"], "uncertainty_auroc": v["uncertainty_auroc"]} for p, v in res["V3"].items()}
    out["V4"] = {n: [{"seed": r["seed"], "n_items": r["n_items"], "best_true": r["best_true"], "usd": r["usd"],
                      "best_objectives": r["best_objectives"], "rationales": r["rationales"][:2]} for r in runs]
                 for n, runs in res["V4"].items()}
    out["V3x"] = res.get("V3x", {})
    out["V5models"] = {m: {k: v for k, v in d.items() if k not in ("calibration_labels", "trace")}
                       for m, d in res.get("V5models", {}).items()}
    return _jsonable(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="claude-haiku-5-5,claude-sonnet-5-5")
    ap.add_argument("--out", default="validation_results")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--scale", type=float, default=1.0)
    ap.add_argument("--effort", default="low")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    clients = {}
    for m in a.models.split(","):
        inner = MockJudgeClient(model=f"mock-{m}", noise=0.05, position_bias=0.03) if a.dry_run else \
            AnthropicClient(m, effort=a.effort or None, min_interval=0.2)
        clients[m] = CachedClient(inner, str(out / "cache"))
    res = run_study(clients, out, scale=a.scale)
    print(json.dumps(res["usage"], indent=1))


if __name__ == "__main__":
    main()
