import numpy as np
import pytest

import easyiec as ei
from easyiec.core import Feedback, Individual, Query
from easyiec.evaluators import (
    EscalationEvaluator,
    LLMJudge,
    MetricEvaluator,
    MockJudgeClient,
    Panel,
    RecordingEvaluator,
    ReplayEvaluator,
    SimulatedUser,
    VerbalSteering,
    disagreement,
    kendall_w,
    make_crowd,
)
from easyiec.evaluators.steering import parse_hedged_phrases
from easyiec.problems import ImageEnhancement, SyntheticPreference
from easyiec.strategies import InteractiveGA


def _query(p, n=6, kind="select", seed=0, **kw):
    rng = np.random.default_rng(seed)
    items = [Individual(genome=p.random(rng), id=1000 + k) for k in range(n)]
    if kind == "pairs":
        kw.setdefault("pairs", [(0, 1), (2, 3), (4, 5)])
    return Query(kind, items, **kw)


def test_simulated_user_noise_free_is_correct(synthetic):
    u = SimulatedUser(synthetic, None, noise=0.0, seed=0)
    q = _query(synthetic, kind="rank")
    fb = u.evaluate(q)
    true = [u.true_utility(it.genome) for it in q.items]
    assert fb.ranking[0] == q.ids[int(np.argmax(true))]
    for kind in ("select", "rate", "pairs", "best_worst", "line"):
        fb = u.evaluate(_query(synthetic, kind=kind, n_select=2 if kind == "select" else None,
                               line_t=np.linspace(0, 1, 6) if kind == "line" else None))
        assert fb.kind == kind and fb.meta["true_utility"]


def test_simulated_user_biases(synthetic):
    u = SimulatedUser(synthetic, None, noise=0.0, position_bias=10.0, seed=0)
    assert u.evaluate(_query(synthetic, n_select=1)).selected[0] == 1000
    f = SimulatedUser(synthetic, None, noise=0.1, fatigue=1.0, fatigue_scale=10, seed=0)
    s0 = f.sigma
    for _ in range(10):
        f.evaluate(_query(synthetic))
    assert f.sigma == pytest.approx(2 * s0)
    d = SimulatedUser(synthetic, synthetic.optimum.copy(), drift=0.1, seed=0)
    t0 = d.target.copy()
    d.evaluate(_query(synthetic))
    assert not np.allclose(t0, d.target)
    s = SimulatedUser(synthetic, None, satisfice=0.0, seed=0)
    assert s.evaluate(_query(synthetic)).stop
    e = SimulatedUser(synthetic, synthetic.optimum.copy(), edit_prob=1.0, seed=0)
    assert e.evaluate(_query(synthetic)).edits


def test_crowd_and_panel(synthetic):
    crowd = make_crowd(synthetic, 4, spread=0.05, seed=0, noise=0.02)
    panel = Panel(crowd)
    for kind in ("select", "rank", "rate", "pairs", "best_worst"):
        fb = panel.evaluate(_query(synthetic, kind=kind))
        assert fb.uncertainty is not None and 0 <= fb.uncertainty <= 1 and len(fb.meta["members"]) == 4
    assert kendall_w(np.array([[1, 2, 3], [1, 2, 3]])) == pytest.approx(1.0)


def test_metric_and_recording(synthetic):
    m = MetricEvaluator(synthetic, synthetic.utility)
    rec = RecordingEvaluator(m)
    q = _query(synthetic, kind="rank")
    fb = rec.evaluate(q)
    assert fb.ranking[0] == q.ids[int(np.argmax([synthetic.utility(i.genome) for i in q.items]))]
    rp = ReplayEvaluator([fb])
    assert rp.evaluate(q).ranking == fb.ranking and rp.evaluate(q).stop


def test_disagreement_measures(synthetic):
    q = _query(synthetic, kind="pairs")
    a = Feedback(q.id, "pairs", pair_results=[(1000, 1001, 1.0), (1002, 1003, 1.0), (1004, 1005, 0.0)])
    b = Feedback(q.id, "pairs", pair_results=[(1000, 1001, 1.0), (1002, 1003, 0.0), (1004, 1005, 0.0)])
    assert disagreement(q, a, b) == pytest.approx(1 / 3)
    assert disagreement(q, a, a) == 0


@pytest.mark.parametrize("policy", ["threshold", "rate", "risk"])
def test_escalation_policies(policy):
    p = SyntheticPreference(dim=3, seed=0)
    ai = LLMJudge(MockJudgeClient(scorer=p.utility, score_on="genome", noise=0.2, seed=1), p)
    human = SimulatedUser(p, None, noise=0.0, seed=2)
    esc = EscalationEvaluator(ai, human, policy=policy, threshold=0.3, target_rate=0.3, epsilon=0.3, audit=0.3,
                              min_labels=4, seed=0)
    res = ei.run(p, InteractiveGA(), esc, generations=40, seed=0)
    s = esc.summary()
    assert s["queries"] == 40 and 0 < s["escalated"] <= 40
    assert res.log.records[-1].human_cum == s["escalated"]
    if policy == "rate":
        late = [t["escalated"] for t in esc.trace[15:]]
        assert abs(np.mean(late) - 0.3) < 0.2


def test_risk_policy_escalates_all_without_admissible_threshold():
    """Calibration labels that all exceed the tolerance leave no admissible tau:
    even a query on which the AI's views agree (uncertainty 0) goes to the person."""
    p = SyntheticPreference(dim=3, seed=0)
    ai = LLMJudge(MockJudgeClient(scorer=p.utility, score_on="genome", noise=0.0, seed=1), p, debias="none")
    calib = [(0.0, 0.6, 1.0, 4)] * 6 + [(0.5, 0.5, 1.0, 4)] * 6
    esc = EscalationEvaluator(ai, SimulatedUser(p, None, seed=0), policy="risk", epsilon=0.3, calibration=calib,
                              granularity="decision", min_labels=4, audit=0.0, seed=0)
    assert esc.tau < 0
    ei.run(p, InteractiveGA(), esc, generations=5, seed=0)
    assert esc.summary()["human_rate"] == 1.0


def test_escalation_budget():
    p = SyntheticPreference(dim=3, seed=0)
    ai = LLMJudge(MockJudgeClient(scorer=p.utility, score_on="genome", noise=0.5, seed=1), p)
    esc = EscalationEvaluator(ai, SimulatedUser(p, None, seed=0), threshold=0.0, max_human=3)
    ei.run(p, InteractiveGA(), esc, generations=10, seed=0)
    assert esc.n_human == 3


def test_verbal_steering():
    assert parse_hedged_phrases("much brighter, but slightly less contrast", ["brighter", "contrast"]) == \
        [("brighter", 2.0), ("contrast", -0.4)]
    p = ImageEnhancement(size=48)
    vs = VerbalSteering(p)
    d = vs.direction("a bit warmer and much sharper")
    assert d[3] > 0 and d[9] > d[3]
    assert vs.direction("nothing I recognise") is None
    vs2 = VerbalSteering(p, client=MockJudgeClient(), prefer_llm=True)
    assert np.abs(vs2.direction("make it pop")).sum() > 0
