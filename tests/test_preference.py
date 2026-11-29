import numpy as np

from easyiec.preference import GPPreference, KernelBT, LinearBT, aggregate_rankings, borda, bt_scores, copeland, cyclic_triads, elo, kemeny


def _data(n=40, d=3, seed=0):
    rng = np.random.default_rng(seed)
    X = rng.random((n, d))
    w = np.array([2.0, -1.0, 0.5])
    u = X @ w
    pairs = []
    for _ in range(150):
        a, b = rng.choice(n, 2, replace=False)
        pairs.append((a, b, 1.0) if u[a] > u[b] else (b, a, 1.0))
    return X, u, pairs


def test_models_recover_order():
    from scipy.stats import spearmanr
    X, u, pairs = _data()
    for m in (LinearBT(), KernelBT(lengthscale=0.6), GPPreference()):
        mu, sd = m.fit(X, pairs).predict(X)
        assert spearmanr(mu, u).statistic > 0.85
        assert np.all(sd >= 0)
    gp = GPPreference().fit(X, pairs)
    assert gp.prob(X[np.argmax(u)], X[np.argmin(u)]) > 0.8


def test_aggregation():
    items = ["a", "b", "c", "d"]
    rankings = [["a", "b", "c", "d"], ["a", "c", "b", "d"], ["b", "a", "c", "d"]]
    assert aggregate_rankings(rankings, items, "borda")[0] == "a"
    assert kemeny(rankings, items)[0] == "a"
    assert borda(rankings, items)["d"] == 0
    pairs = [("a", "b", 1.0), ("b", "c", 1.0), ("a", "c", 1.0)]
    s = bt_scores(pairs, ["a", "b", "c"])
    assert s["a"] > s["b"] > s["c"]
    assert copeland(pairs, ["a", "b", "c"])["a"] == 2
    assert elo(pairs, ["a", "b", "c"])["a"] > 1500


def test_cyclic_triads():
    cyc = [("a", "b", 1), ("b", "c", 1), ("c", "a", 1)]
    d, zeta = cyclic_triads(cyc, ["a", "b", "c"])
    assert d == 1 and zeta == 0.0
    d, zeta = cyclic_triads([("a", "b", 1), ("b", "c", 1), ("a", "c", 1)], ["a", "b", "c"])
    assert d == 0 and zeta == 1.0
