import numpy as np
import pytest

from easyiec.problems import PROBLEMS, BeerFermentation, Melody, TemplateText, list_problems, make


@pytest.mark.parametrize("name", sorted(PROBLEMS))
def test_problem_contract(name):
    p = make(name)
    rng = np.random.default_rng(1)
    g = p.random(rng)
    img = p.to_image(g, 64)
    assert img.shape == (64, 64, 3) and img.dtype == np.uint8
    f = p.features(g)
    assert np.all(np.isfinite(f)) and len(f) == len(p.feature_names)
    assert isinstance(p.describe(g), str) and p.describe(g)
    try:
        u = p.utility(g)
    except NotImplementedError:
        u = p.utility(g, p.random(rng))
    assert 0.0 <= u <= 1.0
    for k, v in p.objectives(g).items():
        assert np.isfinite(v), k
    if p.space is not None:
        assert p.space.contains(p.repair(g))
        d = p.descriptor(g)
        assert d.shape == (2,) and np.all((d >= 0) & (d <= 1))
        for phrase, vec in (p.semantic_axes or {}).items():
            assert len(vec) == p.dim, phrase
    for name_, preset in p.presets().items():
        assert p.space.contains(preset), name_


@pytest.mark.parametrize("name", ["beer", "fuzzy", "path"])
def test_editable_handles_roundtrip(name):
    p = make(name)
    g = p.random(np.random.default_rng(0))
    h = p.edit_handles(g)
    assert np.allclose(p.apply_edit(g, h), p.repair(g), atol=1e-9)


def test_registry_table():
    df = list_problems()
    assert len(df) == len(PROBLEMS) and set(df["name"]) == set(PROBLEMS)


def test_beer_tradeoffs():
    p = BeerFermentation()
    warm, cold, hot = (p.objectives(np.full(6, T)) for T in (14.0, 9.5, 16.0))
    assert warm["batch_time"] < cold["batch_time"]
    assert warm["ethyl_acetate"] > cold["ethyl_acetate"]
    assert hot["batch_time"] > warm["batch_time"]  # the model predicts a stuck fermentation when too warm


def test_melody_audio():
    m = Melody()
    g = m.random(np.random.default_rng(0))
    wav = m.wav_bytes(g)
    assert wav[:4] == b"RIFF" and len(wav) > 1000


def test_text_representation_ops():
    t = TemplateText()
    rng = np.random.default_rng(0)
    a, b = t.random(rng), t.random(rng)
    assert isinstance(t.mutate(a, rng), str) and isinstance(t.crossover(a, b, rng), str)


def test_cstr_unstable_operating_point_and_controllers():
    from easyiec.problems import CSTRControl
    p = CSTRControl()
    good = p.objectives(np.array([16.0, 1.0, 0.001, 1.0]))
    assert good["safety_violation"] == 0 and good["iae"] < 2
    d = CSTRControl("dmc")
    assert d.objectives(np.array([20, 3, 0.1, 0.3]))["safety_violation"] == 0
