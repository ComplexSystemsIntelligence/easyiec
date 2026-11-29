import numpy as np
import pytest

import easyiec as ei
from easyiec.problems import PIDTuning, SyntheticPreference, TextDesign
from easyiec.strategies import (
    STRATEGIES,
    EasyIEC,
    InteractiveCMAES,
    InteractiveDE,
    InteractiveGA,
    InteractiveMAPElites,
    InteractiveNSGA2,
    InteractivePSO,
    PreferentialBO,
    RandomSearch,
    SequentialGallery,
    SequentialLineSearch,
    SurrogateAssisted,
    Watchmaker,
)


def _score(strategy_factory, gens=20, seeds=(0, 1, 2), noise=0.02, dim=4):
    p = SyntheticPreference(dim=dim, seed=3)
    out = []
    for s in seeds:
        user = ei.SimulatedUser(p, None, noise=noise, seed=s)
        out.append(ei.run(p, strategy_factory(), user, generations=gens, seed=s).best_true)
    return float(np.mean(out))


@pytest.mark.parametrize("factory", [InteractiveGA, EasyIEC, InteractiveCMAES, InteractivePSO, InteractiveDE,
                                     lambda: Watchmaker(), PreferentialBO, SequentialLineSearch, SequentialGallery,
                                     lambda: SurrogateAssisted(InteractiveGA(pop_size=20), n_show=6)])
def test_strategies_beat_random(factory):
    base = _score(RandomSearch, gens=4)
    assert _score(factory) > max(base, 0.6)


def test_registry_complete():
    for name, cls in STRATEGIES.items():
        assert isinstance(name, str) and hasattr(cls, "ask")


@pytest.mark.parametrize("protocol", ["select", "rank", "rate", "best_worst"])
def test_ga_protocols(protocol):
    p = SyntheticPreference(dim=3, seed=1)
    res = ei.run(p, InteractiveGA(protocol=protocol), ei.SimulatedUser(p, None, noise=0.01, seed=0), generations=12, seed=0)
    assert res.best_true > 0.6
    assert res.log.records[-1].query.kind == protocol


def test_cmaes_ranking_uses_weights():
    p = SyntheticPreference(dim=5, seed=2)
    r1 = ei.run(p, InteractiveCMAES(protocol="rank"), ei.SimulatedUser(p, None, noise=0.0, seed=0), generations=25, seed=0)
    assert r1.best_true > 0.9


def test_easyiec_parents_and_kept():
    p = SyntheticPreference(dim=3, seed=0)
    s = ei.Session(p, EasyIEC(pop_size=6), seed=0)
    q = s.ask()
    s.tell(ei.Feedback(q.id, "select", selected=[q.ids[0], q.ids[1]], keep=[q.ids[2]]))
    pop = s.strategy.population()
    assert pop[0].id == q.ids[2] and all("sigma" in i.params for i in pop)


def test_mapelites_fills_archive():
    p = SyntheticPreference(dim=3, seed=0)
    st = InteractiveMAPElites(bins=5)
    ei.run(p, st, ei.SimulatedUser(p, None, noise=0.01, seed=0), generations=10, seed=0)
    assert st.coverage() > 0.3 and st.best() is not None


def test_nsga2_on_pid():
    p = PIDTuning(horizon=60)
    user = ei.SimulatedUser(p, "default", noise=0.02, seed=0)
    res = ei.run(p, InteractiveNSGA2(pop_size=6, inner_size=20, inner_generations=2), user, generations=3, seed=0)
    assert res.best is not None and res.best_true > 0.3


def test_text_ga_runs():
    p = TextDesign()
    res = ei.run(p, InteractiveGA(pop_size=6), ei.SimulatedUser(p, "default", noise=0.02, seed=0), generations=8, seed=0)
    assert isinstance(res.best.genome, str) and res.best_true > 0.3


def test_de_chunks_pairs():
    p = SyntheticPreference(dim=3, seed=0)
    st = InteractiveDE(pop_size=6, pairs_per_query=2)
    s = ei.Session(p, st, ei.SimulatedUser(p, None, seed=0), seed=0)
    s.step()
    assert len(s.log.records[-1].query.pairs) == 2 and st.generation == 0
    s.step()
    s.step()
    assert st.generation == 1


def test_steer_bias_decays():
    p = SyntheticPreference(dim=3, seed=0)
    st = InteractiveGA()
    ei.Session(p, st, seed=0)
    st.steer(np.array([0.2, 0, 0]))
    st._decay_bias()
    assert np.allclose(st._bias, [0.1, 0, 0])


def test_surrogate_preselect_mode():
    import easyiec as ei
    from easyiec.problems import SyntheticPreference
    from easyiec.strategies import InteractiveGA, SurrogateAssisted
    p = SyntheticPreference(dim=4, seed=0)
    s = SurrogateAssisted(InteractiveGA(pop_size=6), mode="preselect", n_candidates=3, min_pairs=5)
    res = ei.run(p, s, ei.SimulatedUser(p, seed=0), generations=8, seed=0)
    assert len(res.log.records) == 8
    assert all(len(r.query.items) == 6 for r in res.log.records)
    assert any(r.query.meta.get("preselected", 0) > 0 for r in res.log.records)
