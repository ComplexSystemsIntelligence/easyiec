import numpy as np
import pytest

import easyiec as ei
from easyiec.core import Box, Budget, Feedback, Individual, NeedsHuman, Query, Session, information_bits
from easyiec.core.log import SessionLog
from easyiec.strategies import InteractiveGA


def test_box_normalize_roundtrip_with_log_and_categories():
    b = Box([0, 1e-3, 0], [1, 10, 3], names=["a", "b", "c"], kinds=["real", "real", "cat"], log=[False, True, False],
            categories={2: ["x", "y", "z"]})
    x = np.array([0.25, 0.1, 2.4])
    assert np.allclose(b.denormalize(b.normalize(x)), x)
    assert b.decode(x)["c"] == 2
    assert b.label(2, 0.5) == "x"
    assert b.contains(x)
    X = b.sample(np.random.default_rng(0), 50)
    assert X.shape == (50, 3) and np.all(X >= b.lower) and np.all(X <= b.upper)
    assert Box.from_dict(b.to_dict()).names == b.names


def test_box_rejects_bad_bounds():
    with pytest.raises(ValueError):
        Box([0, 1], [1, 1])
    with pytest.raises(ValueError):
        Box([0], [1], log=[True])


def _q(kind="select", n=4, **kw):
    items = [Individual(genome=np.array([i / 10]), id=i) for i in range(n)]
    if kind == "pairs":
        kw.setdefault("pairs", [(0, 1), (2, 3)])
    return Query(kind, items, **kw)


def test_feedback_conversions_every_protocol():
    q = _q("select")
    fb = Feedback(q.id, "select", selected=[1], keep=[2])
    assert set(fb.chosen(q)) == {1, 2}
    assert (1, 0, 1.0) in fb.to_pairs(q) and (2, 3, 1.0) in fb.to_pairs(q)
    u = fb.utilities(q)
    assert u[1] == 1 and u[0] == 0
    q = _q("rank")
    fb = Feedback(q.id, "rank", ranking=[3, 1])
    assert fb.order(q)[:2] == [3, 1]
    assert (3, 1, 1.0) in fb.to_pairs(q) and (1, 0, 1.0) in fb.to_pairs(q)
    q = _q("rate", scale=(1, 5))
    fb = Feedback(q.id, "rate", ratings={0: 1, 1: 5, 2: 3, 3: 3})
    assert fb.order(q)[0] == 1 and fb.utilities(q)[1] == 1.0
    assert not any(a == 2 and b == 3 for a, b, _ in fb.to_pairs(q))
    q = _q("pairs")
    fb = Feedback(q.id, "pairs", pair_results=[(0, 1, 0.0), (2, 3, 0.5)])
    p = fb.to_pairs(q)
    assert (1, 0, 1.0) in p and (2, 3, 0.5) in p and (3, 2, 0.5) in p
    q = _q("best_worst")
    fb = Feedback(q.id, "best_worst", best=2, worst=0)
    assert fb.utilities(q)[2] == 1 and fb.utilities(q)[0] == 0
    q = _q("line", line_t=np.linspace(0, 1, 4))
    fb = Feedback(q.id, "line", line_index=2)
    assert fb.chosen(q) == [2] and fb.utilities(q)[2] == 1.0


def test_feedback_validation_and_roundtrip():
    q = _q("select", n_select=1)
    with pytest.raises(ValueError):
        Feedback(q.id, "select").validate(q)
    with pytest.raises(ValueError):
        Feedback(q.id, "select", selected=[99]).validate(q)
    fb = Feedback(q.id, "select", selected=[0], ratings={}, comment="brighter")
    assert Feedback.from_dict(fb.to_dict()).comment == "brighter"
    assert information_bits(_q("select", n_select=2)) == pytest.approx(np.log2(6))


def test_session_edits_create_individuals_and_log_roundtrip(synthetic, tmp_path):
    s = Session(synthetic, InteractiveGA(pop_size=4), seed=0)
    q = s.ask()
    assert s.ask() is q
    target = q.items[0]
    new = target.genome + 0.05
    rec = s.tell(Feedback(q.id, "select", selected=[target.id], edits={target.id: new}))
    edited = rec.feedback.meta["edited_individuals"][target.id]
    assert edited.origin == "edit" and edited.parents == (target.id,)
    assert any(ind.origin == "edit" for ind in s.strategy.population())
    s.save(tmp_path / "log.json")
    log = SessionLog.load(tmp_path / "log.json")
    assert len(log) == 1 and edited.id in log.individuals


def test_budget_and_oracle(synthetic):
    user = ei.SimulatedUser(synthetic, None, noise=0.0, seed=0)
    res = ei.run(synthetic, InteractiveGA(pop_size=5), user, budget=Budget(max_items=20), seed=0)
    assert res.summary()["items"] >= 20 and res.stopped == "max_items"
    xs, ys = res.curve()
    assert np.all(np.diff(ys) >= 0)
    res = ei.run(synthetic, InteractiveGA(), ei.SimulatedUser(synthetic, None, seed=0),
                 budget=Budget(target_utility=0.2, max_generations=50), seed=0)
    assert res.stopped == "target_utility"


def test_needs_human_propagates(synthetic):
    from easyiec.evaluators import HumanProxy
    s = Session(synthetic, InteractiveGA(), HumanProxy(), seed=0)
    with pytest.raises(NeedsHuman):
        s.run(2)
    q = s.ask()
    s.tell(Feedback(q.id, "select", selected=[q.ids[0]]))
    assert s.strategy.generation == 1


def test_steering_comment_moves_offspring():
    from easyiec.problems import ImageEnhancement
    p = ImageEnhancement(size=64)
    s = Session(p, InteractiveGA(pop_size=6, sigma=0.02, crossover_rate=0.0), seed=0)
    q = s.ask()
    chosen = q.items[0]
    s.tell(Feedback(q.id, "select", selected=[chosen.id], comment="much brighter"))
    kids = [i for i in s.strategy.population() if i.parents == (chosen.id,)]
    gain = np.mean([k.genome[0] - chosen.genome[0] for k in kids])
    assert gain > 0.2 and s.log.events[0]["kind"] == "steer"
