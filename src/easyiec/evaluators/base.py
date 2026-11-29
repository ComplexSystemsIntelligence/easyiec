"""Evaluator interface and simple evaluators.

Every evaluator answers a :class:`~easyiec.core.feedback.Query` with a
:class:`~easyiec.core.feedback.Feedback`. A utility-based evaluator only has to
provide scores; :func:`feedback_from_scores` turns scores into the answer of any
protocol, so simulated users, metric evaluators and model surrogates share one
consistent behaviour.
"""

from __future__ import annotations

import json
import time
from collections.abc import Callable

import numpy as np

from ..core.feedback import KINDS, Feedback, Query

__all__ = ["Evaluator", "CallbackEvaluator", "MetricEvaluator", "RecordingEvaluator", "ReplayEvaluator",
           "feedback_from_scores"]


class Evaluator:
    """Base class: ``evaluate(query) -> Feedback``."""

    name = "evaluator"
    kinds = KINDS
    #: True for evaluators that stand for a person (counted as human effort)
    human = False

    def evaluate(self, query: Query) -> Feedback:
        raise NotImplementedError

    def __call__(self, query: Query) -> Feedback:
        return self.evaluate(query)

    def attach(self, session) -> None:
        self.session = session

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"


def feedback_from_scores(query: Query, scores: dict, evaluator: str, *, free_k: float = 1 / 3,
                         tie_threshold: float = 0.0, rating_compression: float = 0.0,
                         positions=None) -> Feedback:
    """Answer ``query`` from perceived scores ``{id: score in [0, 1]}``.

    ``select`` with a free choice picks the top ``ceil(free_k * n)``;
    ``rate`` maps scores to the scale (optionally compressed towards the
    middle, a common rating bias); ``pairs`` declares a tie when the score
    difference is below ``tie_threshold``.
    """
    ids = query.ids
    order = sorted(ids, key=lambda i: -scores[i])
    fb = Feedback(query.id, query.kind, evaluator, positions=list(positions or ids))
    k = query.kind
    if k in ("select", "edit"):
        n_sel = query.n_select or max(1, int(np.ceil(free_k * len(ids))))
        fb.selected = order[:n_sel]
    elif k == "rank":
        fb.ranking = order
    elif k == "rate":
        lo, hi = query.scale
        for i in ids:
            s = float(np.clip(scores[i], 0, 1))
            s = 0.5 + (s - 0.5) * (1 - rating_compression)
            r = lo + s * (hi - lo)
            fb.ratings[i] = float(np.round(r)) if float(lo).is_integer() and float(hi).is_integer() else r
    elif k == "pairs":
        for a, b in query.pairs:
            ia, ib = ids[a], ids[b]
            d = scores[ia] - scores[ib]
            fb.pair_results.append((ia, ib, 0.5 if abs(d) <= tie_threshold else (1.0 if d > 0 else 0.0)))
    elif k == "best_worst":
        fb.best, fb.worst = order[0], order[-1]
    elif k == "line":
        fb.line_index = ids.index(order[0])
    return fb


class CallbackEvaluator(Evaluator):
    """Wrap a function ``query -> Feedback`` (custom GUIs, web services, experiments)."""

    def __init__(self, fn: Callable[[Query], Feedback], name: str = "callback", human: bool = False):
        self.fn = fn
        self.name = name
        self.human = human

    def evaluate(self, query: Query) -> Feedback:
        fb = self.fn(query)
        fb.evaluator = fb.evaluator if fb.evaluator != "unknown" else self.name
        return fb


class MetricEvaluator(Evaluator):
    """Deterministic evaluator from a numeric criterion (computational aesthetics, KPIs).

    Parameters
    ----------
    problem : Problem
    metric : callable or dict
        ``genome -> score`` or ``{feature_name: weight}`` over
        ``problem.features`` (a weighted-feature aesthetic measure).
    """

    def __init__(self, problem, metric, name: str = "metric", noise: float = 0.0, seed: int | None = None):
        self.problem = problem
        self.metric = metric
        self.name = name
        self.noise = noise
        self.rng = np.random.default_rng(seed)

    def score(self, genome) -> float:
        if callable(self.metric):
            return float(self.metric(genome))
        f = self.problem.features(genome)
        names = self.problem.feature_names
        return float(sum(w * f[names.index(k)] for k, w in self.metric.items()))

    def evaluate(self, query: Query) -> Feedback:
        raw = {it.id: self.score(it.genome) for it in query.items}
        v = np.array(list(raw.values()))
        lo, hi = v.min(), v.max()
        s = {i: (x - lo) / (hi - lo + 1e-12) + self.noise * self.rng.standard_normal() for i, x in raw.items()}
        fb = feedback_from_scores(query, s, self.name)
        fb.meta["scores"] = raw
        return fb


class RecordingEvaluator(Evaluator):
    """Pass-through that records every query–answer pair (for replays and audits)."""

    def __init__(self, inner: Evaluator):
        self.inner = inner
        self.name = getattr(inner, "name", "recorded")
        self.human = getattr(inner, "human", False)
        self.records: list[tuple[Query, Feedback]] = []

    def evaluate(self, query: Query) -> Feedback:
        fb = self.inner.evaluate(query)
        self.records.append((query, fb))
        return fb

    def save(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump([{"query_ids": q.ids, "kind": q.kind, "feedback": f.to_dict()} for q, f in self.records], fh)


class ReplayEvaluator(Evaluator):
    """Answer queries from a recorded list (deterministic re-runs and tests)."""

    def __init__(self, feedbacks, name: str = "replay"):
        self.feedbacks = list(feedbacks)
        self.name = name
        self._k = 0

    def evaluate(self, query: Query) -> Feedback:
        if self._k >= len(self.feedbacks):
            return Feedback(query.id, query.kind, self.name, stop=True)
        fb = self.feedbacks[self._k]
        self._k += 1
        fb.query_id = query.id
        fb.timestamp = time.time()
        return fb
