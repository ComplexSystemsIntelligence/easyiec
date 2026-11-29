"""Benchmark experiments with simulated users (data of the book's benchmark chapter).

Usage: python tools/benchmark.py [--quick] [--out book/data/benchmark]

B1  strategies × landscapes (sphere, ellipsoid, multimodal, plateau), noisy user
B2  robustness of three strategies to imperfect evaluators (noise, fatigue, lapses, position bias)
B3  feedback protocols of the interactive GA at equal numbers of queries
B4  engineering problems with explicit performance criteria
B5  hybrid evaluation: share of human answers vs. final quality for escalation policies
B6  verbal steering with simulated comments
B7  surrogate-assisted screening: items needed to reach a target utility
"""

from __future__ import annotations

import argparse
import json
import pathlib
import time
import warnings

import numpy as np
import pandas as pd

import easyiec as ei
from easyiec.evaluators import EscalationEvaluator, LLMJudge, MockJudgeClient, SimulatedUser
from easyiec.problems import (
    BeerFermentation,
    CSTRControl,
    ImageEnhancement,
    ImageSegmentation,
    PathPlanning,
    PIDTuning,
    SyntheticPreference,
)
from easyiec.strategies import (
    EasyIEC,
    InteractiveCMAES,
    InteractiveDE,
    InteractiveGA,
    InteractiveNSGA2,
    InteractivePSO,
    PreferentialBO,
    RandomSearch,
    SequentialGallery,
    SequentialLineSearch,
    SurrogateAssisted,
    Watchmaker,
)
from easyiec.validation import evaluations_to_threshold

warnings.filterwarnings("ignore")

STRATS = {
    "GA": lambda: InteractiveGA(), "EASY-IEC ES": lambda: EasyIEC(), "CMA-ES": lambda: InteractiveCMAES(),
    "IPSO": lambda: InteractivePSO(), "DE (pairs)": lambda: InteractiveDE(), "Watchmaker": lambda: Watchmaker(),
    "PBO": lambda: PreferentialBO(n_pairs=2), "SLS": lambda: SequentialLineSearch(), "Gallery": lambda: SequentialGallery(),
    "GA + surrogate": lambda: SurrogateAssisted(InteractiveGA(pop_size=27), n_show=9), "Random": lambda: RandomSearch(),
}


def _run(problem, strat, user, max_items, seed):
    s = ei.Session(problem, strat, user, budget=ei.Budget(max_items=max_items, max_generations=500), seed=seed)
    return s.run()


def _row(res, budget_points, **meta):
    xs, ys = res.curve("n_items")
    row = dict(meta)
    for b in budget_points:
        idx = np.searchsorted(xs, b, side="right") - 1
        row[f"u@{b}"] = float(ys[idx]) if idx >= 0 else 0.0
    row["final"] = float(ys[-1]) if len(ys) else 0.0
    row["items_to_0.9"] = evaluations_to_threshold(res, 0.9)
    row["items"] = int(xs[-1]) if len(xs) else 0
    return row


def b1(seeds, max_items, out):
    rows, curves = [], []
    for kind in ["sphere", "ellipsoid", "multimodal", "plateau"]:
        p = SyntheticPreference(dim=5, kind=kind, seed=11)
        for name, f in STRATS.items():
            for seed in seeds:
                res = _run(p, f(), SimulatedUser(p, None, noise=0.05, seed=seed), max_items, seed)
                rows.append(_row(res, [45, 90, max_items], landscape=kind, strategy=name, seed=seed))
                xs, ys = res.curve("n_items")
                curves += [{"landscape": kind, "strategy": name, "seed": seed, "n_items": a, "best": b} for a, b in zip(xs, ys)]
        print("B1", kind, "done")
    pd.DataFrame(rows).to_csv(out / "b1_strategies.csv", index=False)
    pd.DataFrame(curves).to_csv(out / "b1_curves.csv", index=False)


USERS = {
    "ideal": dict(noise=0.0), "noise 0.05": dict(noise=0.05), "noise 0.15": dict(noise=0.15),
    "fatigue (3x at 20 q.)": dict(noise=0.05, fatigue=2.0, fatigue_scale=20), "lapses 20 %": dict(noise=0.05, lapse=0.2),
    "position bias 0.1": dict(noise=0.05, position_bias=0.1, shuffle=False), "attention 4": dict(noise=0.05, attention=4),
}


def b2(seeds, max_items, out):
    rows = []
    p = SyntheticPreference(dim=5, kind="sphere", seed=11)
    for uname, kw in USERS.items():
        for name in ["GA", "CMA-ES", "DE (pairs)", "SLS"]:
            for seed in seeds:
                res = _run(p, STRATS[name](), SimulatedUser(p, None, seed=seed, **kw), max_items, seed)
                rows.append(_row(res, [90, max_items], user=uname, strategy=name, seed=seed))
    pd.DataFrame(rows).to_csv(out / "b2_users.csv", index=False)
    print("B2 done")


def b3(seeds, queries, out):
    rows = []
    p = SyntheticPreference(dim=5, kind="sphere", seed=11)
    for proto in ["select", "rank", "rate", "best_worst", "pairs"]:
        for seed in seeds:
            st = InteractiveGA(protocol=proto)
            s = ei.Session(p, st, SimulatedUser(p, None, noise=0.05, seed=seed), budget=ei.Budget(max_queries=queries),
                           seed=seed)
            res = s.run()
            b = ei.validation.burden(res.log)
            rows.append({"protocol": proto, "seed": seed, "final": res.best_true, "decisions": b["decisions"],
                         "bits": b["bits"]})
    pd.DataFrame(rows).to_csv(out / "b3_protocols.csv", index=False)
    print("B3 done")


def b4(seeds, gens, out):
    rows = []
    probs = {"PID": PIDTuning(), "CSTR (PID)": CSTRControl(), "CSTR (DMC)": CSTRControl("dmc"), "beer": BeerFermentation(),
             "segmentation": ImageSegmentation(), "path": PathPlanning()}
    strats = {"GA": STRATS["GA"], "EASY-IEC ES": STRATS["EASY-IEC ES"], "CMA-ES": STRATS["CMA-ES"], "IPSO": STRATS["IPSO"],
              "NSGA-II (ref. point)": lambda: InteractiveNSGA2(pop_size=9, inner_size=30, inner_generations=3),
              "Random": STRATS["Random"]}
    for pname, p in probs.items():
        for sname, f in strats.items():
            for seed in seeds:
                user = SimulatedUser(p, "default", noise=0.05, seed=seed)
                res = ei.run(p, f(), user, generations=gens, seed=seed)
                rows.append({"problem": pname, "strategy": sname, "seed": seed, "final": res.best_true,
                             "first": res.log.records[0].best_true})
        print("B4", pname, "done")
    pd.DataFrame(rows).to_csv(out / "b4_engineering.csv", index=False)


def b5(seeds, gens, out):
    """Escalation: three AI qualities × five configurations; human share, realized AI-only error, result."""
    from easyiec.evaluators import disagreement
    rows = []
    p = SyntheticPreference(dim=5, kind="sphere", seed=11)

    def make(noise, seed):
        person = SimulatedUser(p, "default", noise=0.03, seed=seed)
        # the mock scores genomes, so the judge can work in text mode (no rendering)
        ai = LLMJudge(MockJudgeClient(scorer=person.true_utility, score_on="genome", noise=noise, seed=seed + 1), p,
                      modality="text", seed=seed + 2)
        return person, ai

    for ai_noise in (0.05, 0.1, 0.2):
        for seed in seeds:
            person, ai = make(ai_noise, 1000 + seed)
            calib = EscalationEvaluator(ai, person, threshold=-1.0)
            ei.run(p, InteractiveDE(pop_size=8), calib, generations=20, seed=500 + seed, oracle=person.true_utility)
            for name in ("AI only", "person only", "threshold τ=0.3", "rate r*=0.25", "risk ε=0.3"):
                person, ai = make(ai_noise, seed)
                if name == "AI only":
                    ev = ai
                elif name == "person only":
                    ev = person
                else:
                    pol = name.split()[0]
                    ev = EscalationEvaluator(ai, person, policy=pol, threshold=0.3, target_rate=0.25, epsilon=0.3,
                                             delta=0.1, audit=0.1, calibration=calib.labels, granularity="decision",
                                             seed=seed)
                res = ei.run(p, InteractiveDE(pop_size=8), ev, generations=gens, seed=seed, oracle=person.true_utility)
                check = SimulatedUser(p, "default", noise=0.03, seed=7000 + seed)
                ai_recs = [r for r in res.log.records if not r.feedback.escalated] if name != "person only" else []
                err = float(np.mean([disagreement(r.query, r.feedback, check.evaluate(r.query)) for r in ai_recs])) \
                    if ai_recs else np.nan
                share = 1.0 if name == "person only" else (len(res.log.records) - len(ai_recs)) / len(res.log.records)
                rows.append({"ai_noise": ai_noise, "config": name, "seed": seed, "final": res.best_true,
                             "human_share": share, "ai_only_disagreement": err})
        print("B5 ai_noise", ai_noise, "done", flush=True)
    pd.DataFrame(rows).to_csv(out / "b5_escalation.csv", index=False)


def b6(seeds, out):
    """Verbal steering: comment probability × budget, galleries of four."""
    rows = []
    p = ImageEnhancement(size=64)
    for gens in (5, 10):
        for c in (0.0, 0.5, 1.0):
            for seed in seeds:
                u = SimulatedUser(p, "random", noise=0.04, comments=c, seed=seed)
                res = ei.run(p, InteractiveGA(pop_size=4), u, generations=gens, seed=seed,
                             steering=None if c else False)
                rows.append({"generations": gens, "comment_prob": c, "seed": seed, "final": res.best_true})
    pd.DataFrame(rows).to_csv(out / "b6_steering.csv", index=False)
    print("B6 done", flush=True)


def b7(seeds, max_items, out):
    """Surrogate assistance: screening and pre-selection on three landscapes (d = 8)."""
    rows = []
    for kind in ("sphere", "ellipsoid", "multimodal"):
        p = SyntheticPreference(dim=8, kind=kind, seed=5)
        strategies = {
            "GA": lambda: InteractiveGA(pop_size=9),
            "GA + screening (6 of 27)": lambda: SurrogateAssisted(InteractiveGA(pop_size=27), n_show=6),
            "GA + pre-selection (best of 4)": lambda: SurrogateAssisted(InteractiveGA(pop_size=9), mode="preselect",
                                                                        n_candidates=4, explore=0.2),
            "CMA-ES": lambda: InteractiveCMAES(pop_size=9),
            "CMA-ES + pre-selection (best of 4)": lambda: SurrogateAssisted(InteractiveCMAES(pop_size=9),
                                                                            mode="preselect", n_candidates=4,
                                                                            explore=0.2),
        }
        for name, f in strategies.items():
            for seed in seeds:
                res = _run(p, f(), SimulatedUser(p, None, noise=0.05, seed=seed), max_items, seed)
                rows.append(_row(res, [90, 180, max_items], landscape=kind, strategy=name, seed=seed))
        print("B7", kind, "done", flush=True)
    pd.DataFrame(rows).to_csv(out / "b7_surrogate.csv", index=False)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--out", default="book/data/benchmark")
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    seeds = range(3) if a.quick else range(10)
    t0 = time.time()
    todo = a.only.split(",") if a.only else ["b1", "b2", "b3", "b4", "b5", "b6", "b7"]
    if "b1" in todo:
        b1(seeds, 180, out)
    if "b2" in todo:
        b2(seeds, 180, out)
    if "b3" in todo:
        b3(seeds, 20, out)
    if "b4" in todo:
        b4(range(3) if a.quick else range(6), 12, out)
    if "b5" in todo:
        b5(seeds, 30, out)
    if "b6" in todo:
        b6(seeds, out)
    if "b7" in todo:
        b7(seeds, 270, out)
    mpath = out / "meta.json"
    meta = json.loads(mpath.read_text()) if mpath.exists() else {}
    meta.update({"easyiec": ei.__version__, "seeds": len(list(seeds))})
    meta.setdefault("runs", []).append({"experiments": todo, "seconds": round(time.time() - t0, 1),
                                        "date": time.strftime("%Y-%m-%d")})
    mpath.write_text(json.dumps(meta, indent=1))
    print(meta)


if __name__ == "__main__":
    main()
