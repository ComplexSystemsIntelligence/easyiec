"""The session log: every individual, query and answer of an IEC session."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

import numpy as np

from .feedback import Feedback, Query
from .individual import Individual

__all__ = ["SessionLog", "Record"]


@dataclass
class Record:
    """One query–answer exchange."""

    query: Query
    feedback: Feedback
    step: int
    n_items_cum: int
    n_queries_cum: int
    n_decisions_cum: int
    human_cum: int
    usd_cum: float
    best_id: int | None = None
    best_true: float | None = None


@dataclass
class SessionLog:
    """Complete, serializable history of a session.

    Attributes
    ----------
    individuals : dict
        ``{id: Individual}`` of everything ever created (shown or not).
    records : list of Record
        Query–answer pairs in order.
    events : list of dict
        Free events (escalations, steering, checkpoints).
    """

    individuals: dict = field(default_factory=dict)
    records: list = field(default_factory=list)
    events: list = field(default_factory=list)
    meta: dict = field(default_factory=dict)

    # ------------------------------------------------------------------ building
    def add_individuals(self, inds):
        for ind in inds:
            self.individuals[ind.id] = ind

    def add(self, query: Query, feedback: Feedback, best_id=None, best_true=None) -> Record:
        prev = self.records[-1] if self.records else None
        human = 1 if (feedback.escalated or feedback.cost.get("human", 0)) else 0
        rec = Record(
            query=query, feedback=feedback, step=len(self.records),
            n_items_cum=(prev.n_items_cum if prev else 0) + len(query.items),
            n_queries_cum=(prev.n_queries_cum if prev else 0) + 1,
            n_decisions_cum=(prev.n_decisions_cum if prev else 0) + int(feedback.cost.get("decisions", query.n_decisions())),
            human_cum=(prev.human_cum if prev else 0) + human,
            usd_cum=(prev.usd_cum if prev else 0.0) + float(feedback.cost.get("usd", 0.0) or 0.0),
            best_id=best_id, best_true=best_true)
        self.records.append(rec)
        return rec

    def event(self, kind: str, **data):
        self.events.append({"kind": kind, "step": len(self.records), **data})

    # ------------------------------------------------------------------ access
    @property
    def queries(self) -> list[Query]:
        return [r.query for r in self.records]

    @property
    def feedbacks(self) -> list[Feedback]:
        return [r.feedback for r in self.records]

    def __len__(self) -> int:
        return len(self.records)

    def generations(self) -> dict[int, list[int]]:
        """``{generation: [ids]}`` of every individual by creation generation."""
        out: dict[int, list[int]] = {}
        for i, ind in self.individuals.items():
            out.setdefault(ind.generation, []).append(i)
        return dict(sorted(out.items()))

    def shown_ids(self) -> list[int]:
        seen = []
        for q in self.queries:
            for i in q.ids:
                if i not in seen:
                    seen.append(i)
        return seen

    def chosen_ids(self) -> list[int]:
        out = []
        for r in self.records:
            out += r.feedback.chosen(r.query)
        return out

    def pairs(self) -> list[tuple[int, int, float]]:
        """All pairwise preferences implied by all answers."""
        out = []
        for r in self.records:
            out += r.feedback.to_pairs(r.query)
        return out

    def true_utility(self, ident: int) -> float | None:
        v = self.individuals[ident].meta.get("true_utility")
        return None if v is None else float(v)

    def curve(self, x: str = "n_items") -> tuple[np.ndarray, np.ndarray]:
        """Best-so-far ground-truth utility of *shown* individuals vs. effort.

        ``x`` is ``"n_items"`` (individuals shown), ``"n_queries"``,
        ``"n_decisions"`` or ``"step"``. Requires an oracle (simulated user or
        ``Session(oracle=...)``); returns empty arrays otherwise.
        """
        xs, ys = [], []
        best = -np.inf
        for r in self.records:
            vals = [self.true_utility(i) for i in r.query.ids]
            vals = [v for v in vals if v is not None]
            if not vals:
                continue
            best = max(best, max(vals))
            xs.append({"n_items": r.n_items_cum, "n_queries": r.n_queries_cum,
                       "n_decisions": r.n_decisions_cum, "step": r.step + 1}[x])
            ys.append(best)
        return np.asarray(xs, float), np.asarray(ys, float)

    def to_frame(self):
        """One row per query–answer record (pandas)."""
        import pandas as pd
        rows = []
        for r in self.records:
            fb = r.feedback
            rows.append({
                "step": r.step, "generation": r.query.generation, "kind": r.query.kind, "n_items": len(r.query.items),
                "evaluator": fb.evaluator, "chosen": fb.chosen(r.query), "uncertainty": fb.uncertainty,
                "ai_uncertainty": (fb.meta.get("escalation") or {}).get("uncertainty"),
                "confidence": fb.confidence, "escalated": fb.escalated, "comment": fb.comment,
                "n_items_cum": r.n_items_cum, "n_queries_cum": r.n_queries_cum, "n_decisions_cum": r.n_decisions_cum,
                "human_cum": r.human_cum,
                "usd_cum": r.usd_cum, "best_id": r.best_id, "best_true": r.best_true,
                "tokens_in": fb.cost.get("tokens_in"), "tokens_out": fb.cost.get("tokens_out"),
            })
        return pd.DataFrame(rows)

    def individuals_frame(self):
        """One row per individual with genome columns (real-coded genomes)."""
        import pandas as pd
        rows = []
        for i, ind in self.individuals.items():
            row = {"id": i, "generation": ind.generation, "origin": ind.origin,
                   "parents": list(ind.parents), "true_utility": ind.meta.get("true_utility")}
            if isinstance(ind.genome, np.ndarray):
                for j, v in enumerate(ind.genome):
                    row[f"g{j}"] = float(v)
            else:
                row["genome"] = ind.genome
            rows.append(row)
        return pd.DataFrame(rows)

    # ------------------------------------------------------------------ persistence
    def to_dict(self) -> dict:
        return {
            "individuals": [ind.to_dict() for ind in self.individuals.values()],
            "records": [{"query": _query_to_dict(r.query), "feedback": r.feedback.to_dict(), "step": r.step,
                         "best_id": r.best_id, "best_true": r.best_true} for r in self.records],
            "events": _jsonable(self.events), "meta": _jsonable(self.meta),
        }

    def save(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(self.to_dict(), fh, ensure_ascii=False, indent=1)

    @classmethod
    def from_dict(cls, d: dict) -> SessionLog:
        log = cls()
        for di in d["individuals"]:
            ind = Individual.from_dict(di)
            log.individuals[ind.id] = ind
        for r in d["records"]:
            q = r["query"]
            items = [log.individuals[i] for i in q["ids"]]
            query = Query(kind=q["kind"], items=items, pairs=[tuple(p) for p in q["pairs"]] if q.get("pairs") else None,
                          n_select=q.get("n_select"), scale=tuple(q.get("scale", (1, 10))),
                          line_t=np.asarray(q["line_t"]) if q.get("line_t") is not None else None,
                          goal=q.get("goal"), generation=q.get("generation", 0), meta=q.get("meta", {}), id=q["id"])
            fb = Feedback.from_dict(r["feedback"])
            log.add(query, fb, r.get("best_id"), r.get("best_true"))
        log.events = d.get("events", [])
        log.meta = d.get("meta", {})
        return log

    @classmethod
    def load(cls, path) -> SessionLog:
        with open(path, encoding="utf-8") as fh:
            return cls.from_dict(json.load(fh))


def _query_to_dict(q: Query) -> dict:
    return {"id": q.id, "kind": q.kind, "ids": q.ids, "pairs": [list(p) for p in q.pairs] if q.pairs else None,
            "n_select": q.n_select, "scale": list(q.scale),
            "line_t": q.line_t.tolist() if q.line_t is not None else None, "goal": q.goal,
            "generation": q.generation, "meta": _jsonable(q.meta)}


def _jsonable(v):
    if isinstance(v, dict):
        return {str(k): _jsonable(x) for k, x in v.items() if not str(k).startswith("_")}
    if isinstance(v, (list, tuple)):
        return [_jsonable(x) for x in v]
    if isinstance(v, np.ndarray):
        return v.tolist()
    if isinstance(v, (np.floating, np.integer)):
        return v.item()
    if isinstance(v, Individual):
        return v.id
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    return repr(v)
