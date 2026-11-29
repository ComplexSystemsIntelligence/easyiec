"""Queries and feedback: the evaluation protocols of interactive evolution.

A strategy asks a :class:`Query`; an evaluator (a person, a simulated user, an
LLM judge, a panel or a hybrid of these) answers with a :class:`Feedback`.
Seven protocols cover the IEC literature (Takagi, 2001; Pei and Takagi, 2018):

``select``      choose the best ``k`` of ``n`` (EASY-IEC v1, Picbreeder)
``rank``        order the candidates (possibly partially)
``rate``        give a score on a numeric scale (Likert style)
``pairs``       compare pairs (2AFC with optional ties)
``best_worst``  pick the best and the worst (MaxDiff)
``line``        choose a point on a one-dimensional slider (sequential line search)
``edit``        modify a candidate directly (EASY-IEC v2, Lamarckian edits)

Every feedback can be turned into weighted pairwise preferences
(:meth:`Feedback.to_pairs`) and into a utility score per candidate
(:meth:`Feedback.utilities`), so any strategy can consume any protocol and any
two evaluators can be compared on the same footing.
"""

from __future__ import annotations

import itertools
import math
import time
from dataclasses import dataclass, field
from typing import Any

import numpy as np

from .individual import Individual

__all__ = ["KINDS", "Query", "Feedback", "information_bits", "NeedsHuman"]

KINDS = ("select", "rank", "rate", "pairs", "best_worst", "line", "edit")

_query_ids = itertools.count()


class NeedsHuman(Exception):  # noqa: N818 - control-flow signal, not an error
    """Raised by an evaluator that must hand the query over to a person.

    Front ends (the Jupyter gallery, the matplotlib gallery) catch it, show the
    query, optionally prefilled with the AI suggestion, and answer with
    :meth:`easyiec.Session.tell`.
    """

    def __init__(self, query: Query, suggestion: Feedback | None = None, reason: str = ""):
        super().__init__(reason or "human evaluation required")
        self.query = query
        self.suggestion = suggestion
        self.reason = reason


@dataclass
class Query:
    """A request for evaluation.

    Attributes
    ----------
    kind : str
        One of :data:`KINDS`.
    items : list of Individual
        The candidates (for ``pairs`` the distinct individuals involved).
    pairs : list of (int, int), optional
        Index pairs into ``items`` for ``kind="pairs"``.
    n_select : int, optional
        Number of candidates to choose for ``select`` (``None``: free choice,
        at least one).
    scale : (float, float)
        Rating scale for ``rate``.
    line_t : array, optional
        Positions in ``[0, 1]`` of the samples (``items``) along the line of a
        ``line`` query.
    goal : str, optional
        Natural-language goal shown to people and to LLM judges.
    generation : int
        Strategy iteration that issued the query.
    meta : dict
        Strategy-specific annotations (e.g. ``{"role": "challenger"}``).
    """

    kind: str
    items: list[Individual]
    pairs: list[tuple[int, int]] | None = None
    n_select: int | None = None
    scale: tuple[float, float] = (1.0, 10.0)
    line_t: np.ndarray | None = None
    goal: str | None = None
    generation: int = 0
    meta: dict = field(default_factory=dict)
    id: int = field(default_factory=lambda: next(_query_ids))

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"unknown query kind {self.kind!r}; expected one of {KINDS}")
        if self.kind == "pairs" and not self.pairs:
            if len(self.items) == 2:
                self.pairs = [(0, 1)]
            else:
                raise ValueError("a 'pairs' query needs explicit index pairs")

    @property
    def ids(self) -> list[int]:
        return [it.id for it in self.items]

    def __len__(self) -> int:
        return len(self.items)

    def item(self, ident: int) -> Individual:
        for it in self.items:
            if it.id == ident:
                return it
        raise KeyError(ident)

    def n_decisions(self) -> int:
        """Elementary judgments a careful evaluator makes (a burden proxy)."""
        n = len(self.items)
        if self.kind == "select":
            return n
        if self.kind == "rank":
            return max(n - 1, 0) + (n * (n - 1) // 4)
        if self.kind == "rate":
            return n
        if self.kind == "pairs":
            return len(self.pairs or [])
        if self.kind == "best_worst":
            return 2
        if self.kind == "line":
            return 1
        return 1

    def __repr__(self) -> str:
        return f"Query(id={self.id}, kind={self.kind!r}, n={len(self.items)}, generation={self.generation})"


def information_bits(query: Query) -> float:
    """Upper bound of the information (bits) one answer to ``query`` can carry.

    ``select`` with fixed ``k``: :math:`\\log_2\\binom nk`; free selection:
    :math:`n` bits; ``rank``: :math:`\\log_2 n!`; ``rate`` with :math:`m` levels:
    :math:`n\\log_2 m`; ``pairs`` with ties: :math:`\\log_2 3` per pair;
    ``best_worst``: :math:`\\log_2 n(n-1)`; ``line`` with :math:`K` samples:
    :math:`\\log_2 K`.
    """
    n = len(query.items)
    if query.kind == "select":
        if query.n_select:
            return math.log2(math.comb(n, query.n_select))
        return float(n)
    if query.kind == "rank":
        return math.log2(math.factorial(n)) if n > 0 else 0.0
    if query.kind == "rate":
        m = int(round(query.scale[1] - query.scale[0])) + 1
        return n * math.log2(max(m, 2))
    if query.kind == "pairs":
        return len(query.pairs or []) * math.log2(3)
    if query.kind == "best_worst":
        return math.log2(n * (n - 1)) if n > 1 else 0.0
    if query.kind == "line":
        return math.log2(max(n, 2))
    return 1.0


@dataclass
class Feedback:
    """An evaluator's answer to a :class:`Query`.

    Only the fields of the query's protocol need to be filled in; the remaining
    ones stay empty. Identifiers refer to :attr:`Individual.id`.

    Attributes
    ----------
    selected : list of int
        Chosen candidates (``select``; parents in EASY-IEC terms).
    keep : list of int
        Candidates to be carried over unchanged (user-driven elitism).
    ranking : list of int
        Best-to-worst order; a partial ranking lists the top only.
    ratings : dict
        ``{id: score}`` on the query scale.
    pair_results : list of (int, int, float)
        ``(id_a, id_b, outcome)`` with outcome 1 (a wins), 0 (b wins), 0.5 (tie).
    best, worst : int, optional
        ``best_worst`` answers.
    line_index : int, optional
        Index of the chosen sample of a ``line`` query.
    edits : dict
        ``{id: new_genome}`` direct modifications.
    comment : str
        Free text ("brighter, less cluttered"); used for verbal steering.
    confidence : float, optional
        Self-reported confidence in ``[0, 1]``.
    uncertainty : float, optional
        Evaluator-estimated uncertainty in ``[0, 1]`` (disagreement of panel
        members, inconsistency over permutations, ...).
    rationale : str
        Explanation (LLM judges, people who type one).
    stop : bool
        The evaluator is satisfied and ends the session.
    escalated : bool
        The answer was produced by a person after an AI escalation.
    positions : list of int
        Identifiers in the order in which they were displayed.
    cost : dict
        Effort spent (``queries``, ``decisions``, ``tokens_in``, ``tokens_out``,
        ``usd``, ``seconds``, ``human``).
    meta : dict
        Anything else (``true_utility`` of simulated users, raw LLM output,
        member answers of a panel).
    """

    query_id: int
    kind: str
    evaluator: str = "unknown"
    selected: list[int] = field(default_factory=list)
    keep: list[int] = field(default_factory=list)
    ranking: list[int] = field(default_factory=list)
    ratings: dict[int, float] = field(default_factory=dict)
    pair_results: list[tuple[int, int, float]] = field(default_factory=list)
    best: int | None = None
    worst: int | None = None
    line_index: int | None = None
    edits: dict[int, Any] = field(default_factory=dict)
    comment: str = ""
    confidence: float | None = None
    uncertainty: float | None = None
    rationale: str = ""
    stop: bool = False
    escalated: bool = False
    positions: list[int] = field(default_factory=list)
    cost: dict = field(default_factory=dict)
    meta: dict = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)

    # ------------------------------------------------------------------ validation
    def validate(self, query: Query) -> Feedback:
        """Check consistency with ``query`` and return ``self``."""
        if self.kind != query.kind and not (self.kind == "edit" or query.kind == "edit"):
            raise ValueError(f"feedback of kind {self.kind!r} does not answer a {query.kind!r} query")
        ids = set(query.ids)
        for name in ("selected", "keep", "ranking"):
            bad = [i for i in getattr(self, name) if i not in ids]
            if bad:
                raise ValueError(f"{name} refers to unknown individuals {bad}")
        for i in self.ratings:
            if i not in ids:
                raise ValueError(f"rating for unknown individual {i}")
        if self.kind == "select" and query.n_select and not self.stop:
            if len(self.selected) + len(self.keep) == 0:
                raise ValueError("select feedback must choose at least one candidate")
        if self.kind == "line" and self.line_index is not None and not 0 <= self.line_index < len(query.items):
            raise ValueError("line_index out of range")
        return self

    # ------------------------------------------------------------------ conversions
    def to_pairs(self, query: Query) -> list[tuple[int, int, float]]:
        """Weighted pairwise preferences ``(winner, loser, weight)``.

        Ties appear in both directions with weight 0.5. ``select`` yields every
        chosen ≻ every unchosen; ``rank`` all ordered pairs of the ranked prefix
        and ranked ≻ unranked; ``rate`` every pair with different scores
        (weight proportional to the score difference); ``best_worst`` best ≻
        others ≻ worst; ``line`` the chosen sample ≻ the other samples; edits add
        edited ≻ original (the edited individual carries ``meta['edited_from']``).
        """
        ids = query.ids
        out: list[tuple[int, int, float]] = []
        k = self.kind
        if k in ("select", "edit"):
            chosen = list(dict.fromkeys(list(self.keep) + list(self.selected)))
            rest = [i for i in ids if i not in chosen]
            out += [(a, b, 1.0) for a in chosen for b in rest]
        elif k == "rank":
            r = [i for i in self.ranking if i in ids]
            rest = [i for i in ids if i not in r]
            out += [(r[a], r[b], 1.0) for a in range(len(r)) for b in range(a + 1, len(r))]
            out += [(a, b, 1.0) for a in r for b in rest]
        elif k == "rate":
            lo, hi = query.scale
            span = max(hi - lo, 1e-12)
            items = [(i, self.ratings[i]) for i in ids if i in self.ratings]
            for (a, ra), (b, rb) in itertools.combinations(items, 2):
                if ra > rb:
                    out.append((a, b, (ra - rb) / span))
                elif rb > ra:
                    out.append((b, a, (rb - ra) / span))
        elif k == "pairs":
            for a, b, o in self.pair_results:
                if o >= 0.75:
                    out.append((a, b, 1.0))
                elif o <= 0.25:
                    out.append((b, a, 1.0))
                else:
                    out += [(a, b, 0.5), (b, a, 0.5)]
        elif k == "best_worst":
            if self.best is not None:
                out += [(self.best, i, 1.0) for i in ids if i != self.best]
            if self.worst is not None:
                out += [(i, self.worst, 1.0) for i in ids if i not in (self.worst, self.best)]
        elif k == "line":
            if self.line_index is not None:
                w = ids[self.line_index]
                out += [(w, i, 1.0) for i in ids if i != w]
        edited = self.meta.get("edited_individuals", {})
        for old, new in edited.items():
            nid = new.id if isinstance(new, Individual) else int(new)
            out.append((nid, int(old), 1.0))
        return out

    def utilities(self, query: Query) -> dict[int, float]:
        """A utility in ``[0, 1]`` for every candidate of ``query``.

        ``select``: 1 for chosen and kept, 0 otherwise; ``rank``: normalized
        Borda score (unranked candidates share the lowest score); ``rate``:
        normalized score; ``pairs``: Copeland score (wins + ties/2 over
        comparisons); ``best_worst``: 1, 0.5, 0; ``line``: closeness in ``t``
        to the chosen sample.
        """
        ids = query.ids
        n = len(ids)
        u = {i: 0.0 for i in ids}
        k = self.kind
        if k in ("select", "edit"):
            for i in list(self.selected) + list(self.keep):
                if i in u:
                    u[i] = 1.0
        elif k == "rank":
            r = [i for i in self.ranking if i in u]
            m = len(r)
            for pos, i in enumerate(r):
                u[i] = 1.0 - pos / max(n - 1, 1)
            low = 1.0 - m / max(n - 1, 1) if m < n else 0.0
            for i in ids:
                if i not in r:
                    u[i] = max(low, 0.0) * 0.5
        elif k == "rate":
            lo, hi = query.scale
            vals = {i: self.ratings.get(i, np.nan) for i in ids}
            fill = np.nanmean(list(vals.values())) if any(not np.isnan(v) for v in vals.values()) else (lo + hi) / 2
            for i in ids:
                v = vals[i] if not np.isnan(vals[i]) else fill
                u[i] = float(np.clip((v - lo) / max(hi - lo, 1e-12), 0, 1))
        elif k == "pairs":
            wins = {i: 0.0 for i in ids}
            cnt = {i: 0 for i in ids}
            for a, b, o in self.pair_results:
                wins[a] = wins.get(a, 0.0) + o
                wins[b] = wins.get(b, 0.0) + (1.0 - o)
                cnt[a] = cnt.get(a, 0) + 1
                cnt[b] = cnt.get(b, 0) + 1
            for i in ids:
                u[i] = wins[i] / cnt[i] if cnt[i] else 0.5
        elif k == "best_worst":
            for i in ids:
                u[i] = 0.5
            if self.best is not None:
                u[self.best] = 1.0
            if self.worst is not None:
                u[self.worst] = 0.0
        elif k == "line":
            t = query.line_t if query.line_t is not None else np.linspace(0, 1, n)
            if self.line_index is not None:
                t0 = t[self.line_index]
                for j, i in enumerate(ids):
                    u[i] = float(1.0 - abs(t[j] - t0))
        return u

    def order(self, query: Query) -> list[int]:
        """Candidates from best to worst (ties broken by display order)."""
        u = self.utilities(query)
        ids = query.ids
        if self.kind == "rank" and self.ranking:
            r = [i for i in self.ranking if i in u]
            return r + [i for i in ids if i not in r]
        return sorted(ids, key=lambda i: (-u[i], ids.index(i)))

    def chosen(self, query: Query) -> list[int]:
        """The 'winners': selected/kept, the ranked top, the best, the line choice, pair winners."""
        if self.kind in ("select", "edit"):
            return list(dict.fromkeys(list(self.keep) + list(self.selected)))
        if self.kind == "rank":
            return self.ranking[: max(1, len(self.ranking) // 2)] if self.ranking else []
        if self.kind == "best_worst":
            return [self.best] if self.best is not None else []
        if self.kind == "line":
            return [query.ids[self.line_index]] if self.line_index is not None else []
        u = self.utilities(query)
        m = max(u.values()) if u else 0
        return [i for i in query.ids if u[i] >= m - 1e-12]

    def summary(self) -> str:
        parts = [f"{self.kind} by {self.evaluator}"]
        if self.selected:
            parts.append(f"selected={self.selected}")
        if self.keep:
            parts.append(f"keep={self.keep}")
        if self.ranking:
            parts.append(f"ranking={self.ranking[:6]}")
        if self.ratings:
            parts.append(f"ratings={{{', '.join(f'{k}: {v:.3g}' for k, v in list(self.ratings.items())[:6])}}}")
        if self.pair_results:
            parts.append(f"{len(self.pair_results)} pairs")
        if self.best is not None:
            parts.append(f"best={self.best} worst={self.worst}")
        if self.line_index is not None:
            parts.append(f"line_index={self.line_index}")
        if self.uncertainty is not None:
            parts.append(f"uncertainty={self.uncertainty:.2f}")
        if self.escalated:
            parts.append("escalated")
        return ", ".join(parts)

    def to_dict(self) -> dict:
        def conv(v):
            if isinstance(v, np.ndarray):
                return v.tolist()
            if isinstance(v, (np.floating, np.integer)):
                return v.item()
            if isinstance(v, Individual):
                return v.id
            if isinstance(v, dict):
                return {str(k): conv(x) for k, x in v.items()}
            if isinstance(v, (list, tuple)):
                return [conv(x) for x in v]
            return v
        d = {k: conv(getattr(self, k)) for k in self.__dataclass_fields__}
        d["meta"] = {k: conv(v) for k, v in self.meta.items() if not k.startswith("_") and k != "members"}
        return d

    @classmethod
    def from_dict(cls, d: dict) -> Feedback:
        d = dict(d)
        d["ratings"] = {int(k): float(v) for k, v in d.get("ratings", {}).items()}
        d["edits"] = {int(k): (np.asarray(v) if isinstance(v, list) else v) for k, v in d.get("edits", {}).items()}
        d["pair_results"] = [tuple(p) for p in d.get("pair_results", [])]
        return cls(**{k: v for k, v in d.items() if k in cls.__dataclass_fields__})
