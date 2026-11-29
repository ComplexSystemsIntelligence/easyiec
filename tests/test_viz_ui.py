import numpy as np
import pytest

import easyiec as ei
from easyiec import viz
from easyiec.evaluators import EscalationEvaluator, HumanProxy, LLMJudge, MockJudgeClient, SimulatedUser
from easyiec.preference import GPPreference
from easyiec.problems import BeerFermentation, JuliaSet, PIDTuning, SyntheticPreference
from easyiec.strategies import InteractiveCMAES, InteractiveDE, InteractiveGA, InteractiveMAPElites, InteractivePSO
from easyiec.ui import GalleryController, MatplotlibGallery
from easyiec.validation import psychometric_audit


@pytest.fixture(scope="module")
def run():
    p = SyntheticPreference(dim=4, seed=0)
    return p, ei.run(p, InteractiveGA(), SimulatedUser(p, None, noise=0.02, seed=0), generations=6, seed=0)


def test_process_plots(run, tmp_path):
    p, res = run
    assert viz.plot_gallery(p, res.log.records[-1].query, chosen=res.log.records[-1].feedback.chosen(res.log.records[-1].query))
    assert viz.plot_history(res.log, p)
    assert viz.plot_genealogy(res.log)
    assert viz.plot_lineage(res.log, p)
    assert viz.plot_embedding(res.log, p, target=p.optimum, color="true_utility")
    assert viz.plot_embedding(res.log, p, method="mds")
    assert viz.plot_anytime(res)
    assert viz.plot_convergence([res, res])
    assert viz.plot_gene_trajectories(res.log, p)
    assert viz.plot_utility_by_step(res.log)
    assert viz.plot_diversity(res.log, p)
    ids, X, P = ei.preference.dataset_from_log(res.log, lambda i: p.space.normalize(i.genome))
    assert viz.plot_preference_landscape(GPPreference().fit(X, P), p, log=res.log)
    assert viz.animate_session(res.log, p, str(tmp_path / "a.gif")).endswith(".gif")
    assert (tmp_path / "a.gif").exists()
    path = viz.session_report(res, str(tmp_path / "r.html"))
    assert "<html>" in open(path).read()


@pytest.mark.parametrize("strategy", [InteractiveCMAES, InteractivePSO, lambda: InteractiveMAPElites(bins=4), InteractiveGA])
def test_strategy_state(strategy):
    p = SyntheticPreference(dim=3, seed=0)
    st = strategy()
    ei.run(p, st, SimulatedUser(p, None, seed=0), generations=3, seed=0)
    assert viz.plot_strategy_state(st)


def test_evaluation_plots():
    p = JuliaSet()
    attr = lambda g: float(p.features(g)[0])  # noqa: E731
    r = psychometric_audit(SimulatedUser(p, attr, noise=0.02, seed=0), p, attr, goal="b", n_levels=3, per_level=4, pool=60)
    assert viz.plot_psychometric([r, r], labels=["a", "b"])
    import pandas as pd
    assert viz.plot_agreement(pd.DataFrame([[1, 0.5], [0.5, 1]], index=["a", "b"], columns=["a", "b"]))
    assert viz.plot_position_bias({"rate": {0: 0.5, 1: 0.2}, "p_value": 0.1})
    assert viz.plot_critical_difference([1.2, 2.0, 2.8], ["x", "y", "z"], 1.0)
    from easyiec.validation import calibration
    assert viz.plot_calibration(calibration([0.2, 0.8, 0.9], [0, 1, 1]))
    q = SyntheticPreference(dim=3, seed=0)
    esc = EscalationEvaluator(LLMJudge(MockJudgeClient(scorer=q.utility, score_on="genome", noise=0.2), q),
                              SimulatedUser(q, None, seed=0), policy="rate")
    ei.run(q, InteractiveGA(), esc, generations=6, seed=0)
    assert viz.plot_escalation(esc)


def test_pareto():
    p = PIDTuning(horizon=50)
    rng = np.random.default_rng(0)
    inds = ei.validation.make_individuals([p.random(rng) for _ in range(10)])
    assert viz.plot_pareto(p, inds, ["iae", "input_tv"], chosen=[inds[0].id])


def test_controller_cycles_and_prefill():
    p = SyntheticPreference(dim=3, seed=0)
    q = ei.Session(p, InteractiveGA(pop_size=4), seed=0).ask()
    c = GalleryController(q)
    assert c.toggle(0) == 1 and c.toggle(0) == 2 and c.toggle(0) == 0
    assert not c.ready()[0]
    c.toggle(1)
    fb = c.feedback()
    assert fb.selected == [q.ids[1]] and fb.cost["human"] == 1
    c2 = GalleryController(q, suggestion=fb)
    assert c2.marks[1] == 1


def test_jupyter_gallery_flow():
    pytest.importorskip("ipywidgets")
    from easyiec.ui import JupyterGallery
    app = JupyterGallery(JuliaSet(), InteractiveGA(pop_size=4), seed=0, image_size=48)
    app.controller.toggle(0)
    app.comment.value = "more colorful"
    app._on_next()
    assert len(app.session.log.records) == 1 and app.session.log.events
    app3 = JupyterGallery(JuliaSet(), InteractiveDE(pop_size=4), seed=0, image_size=48)
    for k in app3.controller.pairs:
        app3.controller.choose_pair(k, 0.0)
    app3._on_next()
    p = JuliaSet()
    mj = LLMJudge(MockJudgeClient(noise=0.5), p, image_size=32)
    app2 = JupyterGallery(p, InteractiveGA(pop_size=4), evaluator=EscalationEvaluator(mj, HumanProxy(), threshold=0.0),
                          assistant=mj, seed=0, image_size=48)
    assert app2.controller.suggestion is not None
    app2._on_next()
    app2._on_stop()
    assert app2.result.stopped


def test_matplotlib_gallery_build_and_compat():
    b = BeerFermentation()
    mg = MatplotlibGallery(b)
    q = ei.Session(b, InteractiveGA(pop_size=3), seed=0).ask()
    st = mg.build(q)

    class Ev:
        inaxes = st["tiles"][1][0]
        ydata = 0

    st["click"](Ev())
    st["finish"](False)
    assert st["done"] and st["ctrl"].feedback().selected == [q.ids[1]]
    from easyiec.compat import ies_main, popu_init
    popu = popu_init([0, 0], [1, 1], nind=4, seed=0)
    cb = ei.evaluators.CallbackEvaluator(lambda qq: ei.Feedback(qq.id, qq.kind, selected=[qq.ids[0]]))
    out = ies_main(popu, 1, lambda ch, axes: axes[0].plot(ch), evaluator=cb, generations=2, seed=0)
    assert out["chrom"].shape == (4, 2) and out["generation"] == 3
