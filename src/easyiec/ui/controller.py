"""Front-end-independent state of a gallery answer (clicks → Feedback).

Both the Jupyter gallery and the matplotlib gallery are thin views over
:class:`GalleryController`, which keeps the marks, ranks, ratings, duel choices,
slider position, edits and comment of one query and builds the
:class:`~easyiec.core.feedback.Feedback`. It can be prefilled with an AI
suggestion (hybrid evaluation), so that a person only corrects what the AI got
wrong.
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query

__all__ = ["GalleryController"]


class GalleryController:
    """Interactive answer under construction.

    ``select`` marks cycle *none → chosen (parent) → kept (survives unchanged) →
    none*, as the EASY-IEC v2 buttons did. ``rank`` records the click order.
    ``best_worst``: the first click marks the best, the second the worst.
    """

    def __init__(self, query: Query, evaluator: str = "human", suggestion: Feedback | None = None):
        self.query = query
        self.evaluator = evaluator
        n = len(query.items)
        self.marks = [0] * n
        self.order: list[int] = []
        lo, hi = query.scale
        self.ratings = [None] * n
        self.pairs = {k: None for k in range(len(query.pairs or []))}
        self.line_index = None
        self.best = None
        self.worst = None
        self.edits: dict[int, np.ndarray] = {}
        self.comment = ""
        self.stop = False
        self.suggestion = suggestion
        self._default_rating = (lo + hi) / 2
        if suggestion is not None:
            self.apply_suggestion(suggestion)

    # ------------------------------------------------------------------ prefill
    def apply_suggestion(self, fb: Feedback):
        ids = self.query.ids
        pos = {i: k for k, i in enumerate(ids)}
        for i in fb.selected:
            if i in pos:
                self.marks[pos[i]] = 1
        for i in fb.keep:
            if i in pos:
                self.marks[pos[i]] = 2
        self.order = [pos[i] for i in fb.ranking if i in pos]
        for i, v in fb.ratings.items():
            if i in pos:
                self.ratings[pos[i]] = v
        res = {(a, b): o for a, b, o in fb.pair_results}
        for k, (a, b) in enumerate(self.query.pairs or []):
            ia, ib = ids[a], ids[b]
            if (ia, ib) in res:
                self.pairs[k] = res[(ia, ib)]
        self.best = pos.get(fb.best) if fb.best is not None else None
        self.worst = pos.get(fb.worst) if fb.worst is not None else None
        self.line_index = fb.line_index
        if fb.comment:
            self.comment = fb.comment

    # ------------------------------------------------------------------ actions
    def toggle(self, k: int) -> int:
        """Click on candidate ``k``; returns its new mark."""
        kind = self.query.kind
        if kind in ("select", "edit"):
            nxt = (self.marks[k] + 1) % 3
            if self.query.n_select and nxt == 1 and sum(m > 0 for m in self.marks) >= self.query.n_select:
                nxt = 0
            self.marks[k] = nxt
            return nxt
        if kind == "rank":
            if k in self.order:
                self.order.remove(k)
            else:
                self.order.append(k)
            return self.order.index(k) + 1 if k in self.order else 0
        if kind == "best_worst":
            if self.best is None or self.best == k:
                self.best = None if self.best == k else k
            elif self.worst is None or self.worst == k:
                self.worst = None if self.worst == k else k
            else:
                self.best, self.worst = k, None
            return 1 if self.best == k else (2 if self.worst == k else 0)
        if kind == "line":
            self.line_index = k
            return 1
        if kind == "rate":
            return 0
        return 0

    def rate(self, k: int, value: float):
        lo, hi = self.query.scale
        self.ratings[k] = float(np.clip(value, lo, hi))

    def choose_pair(self, k: int, outcome: float):
        """Outcome 1: left (A) wins, 0: right (B) wins, 0.5: tie."""
        self.pairs[k] = float(outcome)

    def set_line(self, k: int):
        self.line_index = int(k)

    def edit(self, k: int, genome):
        self.edits[k] = np.asarray(genome, float)
        if self.query.kind in ("select", "edit") and self.marks[k] == 0:
            self.marks[k] = 1

    def label(self, k: int) -> str:
        """Short status text of candidate ``k`` for the views."""
        kind = self.query.kind
        if kind in ("select", "edit"):
            return ["", "chosen", "keep"][self.marks[k]] + (" (edited)" if k in self.edits else "")
        if kind == "rank":
            return f"rank {self.order.index(k) + 1}" if k in self.order else ""
        if kind == "best_worst":
            return "best" if self.best == k else ("worst" if self.worst == k else "")
        if kind == "line":
            return "chosen" if self.line_index == k else ""
        if kind == "rate":
            return f"{self.ratings[k]:.1f}" if self.ratings[k] is not None else ""
        return ""

    def ready(self) -> tuple[bool, str]:
        """Is the answer complete? (message explains what is missing)."""
        kind = self.query.kind
        if self.stop:
            return True, ""
        if kind in ("select", "edit") and not any(self.marks):
            return False, "choose at least one candidate"
        if kind == "select" and self.query.n_select and sum(m > 0 for m in self.marks) < self.query.n_select:
            return False, f"choose {self.query.n_select} candidates"
        if kind == "pairs" and any(v is None for v in self.pairs.values()):
            return False, "decide every pair"
        if kind == "best_worst" and self.best is None:
            return False, "mark the best candidate"
        if kind == "line" and self.line_index is None:
            return False, "pick a sample on the slider"
        if kind == "rank" and not self.order:
            return False, "click candidates in order of preference"
        return True, ""

    def feedback(self) -> Feedback:
        q = self.query
        ids = q.ids
        fb = Feedback(q.id, q.kind if q.kind != "edit" else "select", self.evaluator, comment=self.comment, stop=self.stop)
        fb.cost["human"] = 1
        if q.kind in ("select", "edit"):
            fb.selected = [ids[k] for k, m in enumerate(self.marks) if m == 1]
            fb.keep = [ids[k] for k, m in enumerate(self.marks) if m == 2]
        elif q.kind == "rank":
            fb.ranking = [ids[k] for k in self.order]
        elif q.kind == "rate":
            fb.ratings = {ids[k]: (v if v is not None else self._default_rating) for k, v in enumerate(self.ratings)}
        elif q.kind == "pairs":
            fb.pair_results = [(ids[a], ids[b], 0.5 if self.pairs[k] is None else self.pairs[k])
                               for k, (a, b) in enumerate(q.pairs)]
        elif q.kind == "best_worst":
            fb.best = ids[self.best] if self.best is not None else None
            fb.worst = ids[self.worst] if self.worst is not None else None
        elif q.kind == "line":
            fb.line_index = self.line_index
        fb.edits = {ids[k]: g for k, g in self.edits.items()}
        if self.suggestion is not None:
            from ..evaluators.hybrid import disagreement
            fb.meta["agreement_with_suggestion"] = 1 - disagreement(q, self.suggestion, fb) if not self.stop else None
        return fb
