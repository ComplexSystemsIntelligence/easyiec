import numpy as np
import pytest

import easyiec as ei
from easyiec.evaluators import LLMJudge, MockJudgeClient, SimulatedUser
from easyiec.problems import JuliaSet, SyntheticPreference
from easyiec.strategies import InteractiveCMAES, InteractiveGA
from easyiec.validation import (
    a12,
    alt_test,
    audit_judge,
    benjamini_yekutieli,
    bootstrap_ci,
    burden,
    calibration,
    cohen_kappa,
    compare_evaluators,
    compare_groups,
    diversity,
    evaluations_to_threshold,
    fleiss_kappa,
    friedman,
    holm,
    icc,
    kendall_tau,
    kendall_w,
    krippendorff_alpha,
    nemenyi_cd,
    position_bias,
    position_consistency,
    ppi_mean,
    psychometric_audit,
    rbo,
    run_benchmark,
    scale_usage,
    topk_overlap,
    transitivity,
)


def test_agreement_statistics():
    assert cohen_kappa([1, 2, 3, 1], [1, 2, 3, 1]) == pytest.approx(1)
    assert cohen_kappa([1, 2, 3], [1, 2, 3], weights="quadratic") == pytest.approx(1)
    assert fleiss_kappa([[3, 0], [0, 3], [3, 0]]) == pytest.approx(1)
    D = np.array([[1, 2, 3, np.nan], [1, 2, 3, 4]])
    assert krippendorff_alpha(D, "interval") == pytest.approx(1)
    assert krippendorff_alpha(np.array([[1, 2, 1, 2], [2, 1, 2, 1]]), "nominal") < 0
    assert kendall_w(np.array([[1, 2, 3], [3, 2, 1]])) == pytest.approx(0)
    assert kendall_tau([1, 2, 3], [1, 2, 3]) == pytest.approx(1)
    assert rbo([1, 2, 3], [1, 2, 3]) == pytest.approx(1)
    assert topk_overlap([1, 2, 3], [3, 4, 5], 3) == pytest.approx(0.2)
    Y = np.array([[1, 1], [2, 2], [3, 3], [4, 4.0]])
    assert icc(Y, "ICC(2,1)") == pytest.approx(1)


def test_alt_test_and_by():
    rng = np.random.default_rng(0)
    truth = rng.integers(0, 2, 80)
    hum = {f"h{k}": {i: (truth[i] if rng.random() < 0.75 else 1 - truth[i]) for i in range(80)} for k in range(4)}
    good = {i: int(truth[i]) for i in range(80)}
    bad = {i: int(rng.integers(0, 2)) for i in range(80)}
    assert alt_test(hum, good, epsilon=0.15).passed
    assert not alt_test(hum, bad, epsilon=0.1).passed
    assert benjamini_yekutieli([0.001, 0.5, 0.9]).tolist() == [True, False, False]


def test_ppi_has_valid_shape():
    rng = np.random.default_rng(1)
    y = rng.normal(0.5, 0.1, 50)
    r = ppi_mean(y, y + 0.2, rng.normal(0.7, 0.1, 2000))
    assert r["ci"][0] < 0.5 < r["ci"][1] and abs(r["naive_ai"] - 0.7) < 0.02


def test_judge_diagnostics():
    p = JuliaSet()
    biased = LLMJudge(MockJudgeClient(noise=0.0, position_bias=5.0), p, debias="none", image_size=48)
    pc = position_consistency(biased, p, n_pairs=6)
    assert pc["first_win_rate"] == 1.0 and pc["consistency"] < 0.2
    fair = LLMJudge(MockJudgeClient(noise=0.0), p, debias="none", image_size=48)
    assert position_consistency(fair, p, n_pairs=6)["consistency"] == 1.0
    assert transitivity(fair, p, n_items=5)["cyclic_triads"] == 0
    audit = audit_judge(fair, p, n_pairs=4, n_items=4, repeats=1)
    assert audit.summary()["self_consistency"] == 1.0


def test_psychometric_audit_orders_evaluators():
    p = JuliaSet()
    attr = lambda g: float(p.features(g)[0])  # noqa: E731
    sharp = SimulatedUser(p, attr, noise=0.005, seed=0)
    blunt = SimulatedUser(p, attr, noise=0.08, seed=0)
    r1 = psychometric_audit(sharp, p, attr, goal="brighter", n_levels=4, per_level=8, pool=120)
    r2 = psychometric_audit(blunt, p, attr, goal="brighter", n_levels=4, per_level=8, pool=120)
    assert r1.accuracy >= r2.accuracy and r1.threshold75 < r2.threshold75


def test_runs_and_stats(synthetic):
    user = SimulatedUser(synthetic, None, noise=0.02, seed=0, position_bias=0.2)
    res = ei.run(synthetic, InteractiveGA(), user, generations=8, seed=0)
    b = burden(res.log)
    assert b["queries"] == 8 and b["bits"] > 0
    assert len(diversity(res.log, synthetic)) == 8
    assert evaluations_to_threshold(res, 0.0) == 9
    pb = position_bias(res.log)
    assert set(pb["rate"]) == set(range(9))
    assert a12([3, 4], [1, 2]) == 1.0
    assert bootstrap_ci([1, 1, 1])[0] == 1
    assert holm([0.01, 0.04])[1] == pytest.approx(0.04)
    assert nemenyi_cd(3, 10) == pytest.approx(2.343 * np.sqrt(12 / 60))
    assert calibration([0.9, 0.1], [1, 0])["ece"] == pytest.approx(0.1)
    assert scale_usage([1, 10], (1, 10))["range_used"] == 1.0


def test_benchmark_and_comparison():
    q = SyntheticPreference(dim=3, seed=0)
    bm = run_benchmark({"s": q}, {"ga": InteractiveGA, "cma": InteractiveCMAES},
                       {"u": lambda pr, s: SimulatedUser(pr, None, noise=0.05, seed=s)}, seeds=range(3), generations=6)
    assert len(bm.results) == 6 and set(bm.summary["strategy"]) == {"ga", "cma"}
    piv = bm.summary.pivot_table(index="seed", columns="strategy", values="best_true")
    assert len(friedman(piv.to_numpy())["avg_ranks"]) == 2
    assert len(compare_groups(bm.summary, "best_true", "strategy", block="seed")) == 2
    cmp = compare_evaluators(q, {"a": SimulatedUser(q, None, noise=0.0, seed=1),
                                 "b": SimulatedUser(q, None, noise=0.3, seed=2)}, n_queries=8, oracle=q.utility,
                             reference="a")
    assert cmp.accuracy["a"] == pytest.approx(1.0) and cmp.accuracy["b"] < 1.0
    assert "agreement_with_a" in cmp.table().columns
