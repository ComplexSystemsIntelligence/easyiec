"""Aggregation of judgments: item scores from pairs, rankings, ratings and votes.

Used by panels of evaluators (consensus), by strategies that need a best
individual from pairwise duels, and by the validation tools.
"""

from __future__ import annotations

import itertools
from collections import defaultdict

import numpy as np

__all__ = ["bt_scores", "copeland", "borda", "kemeny", "elo", "aggregate_rankings", "win_matrix", "cyclic_triads"]


def win_matrix(pairs, items) -> np.ndarray:
    """``W[i, j]`` = total weight of ``items[i]`` beating ``items[j]``."""
    idx = {it: k for k, it in enumerate(items)}
    W = np.zeros((len(items), len(items)))
    for a, b, w in pairs:
        if a in idx and b in idx and a != b:
            W[idx[a], idx[b]] += w
    return W


def bt_scores(pairs, items, prior: float = 0.5, iters: int = 200, tol: float = 1e-9) -> dict:
    """Bradley–Terry strengths by the MM algorithm (Hunter, 2004).

    :math:`P(i\\succ j)=\\pi_i/(\\pi_i+\\pi_j)`. A symmetric prior of ``prior``
    virtual ties against every other item keeps the estimate finite for items
    that never lost (or never won). Returns ``{item: log-strength}`` centred at 0.
    """
    items = list(items)
    m = len(items)
    if m == 0:
        return {}
    W = win_matrix(pairs, items) + prior / max(m - 1, 1) * (1 - np.eye(m))
    N = W + W.T
    wins = W.sum(1)
    p = np.ones(m)
    for _ in range(iters):
        denom = (N / (p[:, None] + p[None, :] + 1e-300)).sum(1)
        pn = wins / np.maximum(denom, 1e-300)
        pn /= np.exp(np.mean(np.log(np.maximum(pn, 1e-300))))
        if np.max(np.abs(pn - p)) < tol:
            p = pn
            break
        p = pn
    s = np.log(np.maximum(p, 1e-300))
    s -= s.mean()
    return dict(zip(items, s))


def copeland(pairs, items) -> dict:
    """Copeland score: wins minus losses of pairwise majority contests."""
    W = win_matrix(pairs, items)
    return dict(zip(items, (np.sign(W - W.T)).sum(1)))


def borda(rankings, items) -> dict:
    """Borda count of (possibly partial) rankings; unranked items share the remaining points."""
    items = list(items)
    n = len(items)
    score = defaultdict(float)
    for r in rankings:
        r = [i for i in r if i in items]
        for pos, i in enumerate(r):
            score[i] += n - 1 - pos
        rest = [i for i in items if i not in r]
        if rest:
            avg = np.mean([n - 1 - p for p in range(len(r), n)])
            for i in rest:
                score[i] += avg
    return {i: score[i] for i in items}


def kemeny(rankings, items, exact_max: int = 8) -> list:
    """Kemeny–Young consensus ranking (exact up to ``exact_max`` items, else Borda + local search)."""
    items = list(items)
    pairs = []
    for r in rankings:
        r = [i for i in r if i in items] + [i for i in items if i not in r]
        pairs += [(r[a], r[b], 1.0) for a in range(len(r)) for b in range(a + 1, len(r))]
    W = win_matrix(pairs, items)

    def score(perm):
        return sum(W[perm[a], perm[b]] for a in range(len(perm)) for b in range(a + 1, len(perm)))

    n = len(items)
    if n <= exact_max:
        best = max(itertools.permutations(range(n)), key=score)
        return [items[k] for k in best]
    b = borda(rankings, items)
    perm = sorted(range(n), key=lambda k: -b[items[k]])
    improved = True
    cur = score(perm)
    while improved:
        improved = False
        for k in range(n - 1):
            cand = perm[:k] + [perm[k + 1], perm[k]] + perm[k + 2:]
            s = score(cand)
            if s > cur:
                perm, cur, improved = cand, s, True
    return [items[k] for k in perm]


def elo(pairs, items, k: float = 24.0, base: float = 1500.0) -> dict:
    """Sequential Elo ratings (Elo, 1978) in the order the comparisons were made."""
    r = {i: base for i in items}
    for a, b, w in pairs:
        if a not in r or b not in r:
            continue
        ea = 1 / (1 + 10 ** ((r[b] - r[a]) / 400))
        sa = 1.0 if w >= 1 else 0.5
        r[a] += k * (sa - ea)
        r[b] -= k * (sa - ea)
    return r


def aggregate_rankings(rankings, items, method: str = "borda", weights=None) -> list:
    """Consensus order of several rankings (``borda``, ``kemeny``, ``bt``, ``copeland``)."""
    items = list(items)
    weights = weights if weights is not None else [1.0] * len(rankings)
    if method == "kemeny":
        return kemeny(rankings, items)
    pairs = []
    for r, w in zip(rankings, weights):
        r = [i for i in r if i in items] + [i for i in items if i not in r]
        pairs += [(r[a], r[b], w) for a in range(len(r)) for b in range(a + 1, len(r))]
    if method == "bt":
        s = bt_scores(pairs, items)
    elif method == "copeland":
        s = copeland(pairs, items)
    else:
        s = defaultdict(float)
        for r, w in zip(rankings, weights):
            for i, v in borda([r], items).items():
                s[i] += w * v
    return sorted(items, key=lambda i: (-s[i], items.index(i)))


def cyclic_triads(pairs, items) -> tuple[int, float]:
    """Number of intransitive (cyclic) triads and Kendall–Babington Smith consistency ζ.

    For a complete tournament on :math:`n` items with :math:`d` cyclic triads,
    :math:`\\zeta = 1 - d/d_{\\max}`, :math:`d_{\\max}=(n^3-n)/24` for odd and
    :math:`(n^3-4n)/24` for even :math:`n` (Kendall and Babington Smith, 1940).
    Only majority relations are used; tied or missing pairs are ignored.
    """
    items = list(items)
    W = win_matrix(pairs, items)
    D = (W > W.T).astype(int)
    n = len(items)
    d = 0
    for a, b, c in itertools.combinations(range(n), 3):
        if (D[a, b] and D[b, c] and D[c, a]) or (D[b, a] and D[c, b] and D[a, c]):
            d += 1
    if n < 3:
        return 0, 1.0
    dmax = (n ** 3 - n) / 24 if n % 2 else (n ** 3 - 4 * n) / 24
    return d, float(1 - d / dmax) if dmax > 0 else 1.0
