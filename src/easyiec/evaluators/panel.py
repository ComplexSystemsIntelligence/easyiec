"""Panels of evaluators: consensus answers with a measured disagreement.

A panel asks every member (people, simulated users, LLM judges with different
models or personas) and aggregates the answers protocol by protocol: vote
shares for selections, Borda or Bradley–Terry consensus for rankings, means for
ratings, majority with ties for duels. The disagreement between members is the
answer's ``uncertainty``, which a :class:`~easyiec.evaluators.hybrid.EscalationEvaluator`
can use to decide when a person must look. Persona panels condition LLM judges
on stakeholder descriptions, a way of eliciting diverse viewpoints from one
model (cf. Argyle et al., 2023, on conditioning language models on personas,
and its limits).
"""

from __future__ import annotations

import itertools

import numpy as np

from ..core.feedback import Feedback, Query
from ..preference.aggregation import aggregate_rankings
from .base import Evaluator

__all__ = ["Panel", "PersonaPanel", "kendall_w"]


def kendall_w(rank_matrix: np.ndarray) -> float:
    """Kendall's coefficient of concordance of ``m`` rankers × ``n`` items (ranks 1..n)."""
    R = np.asarray(rank_matrix, float)
    m, n = R.shape
    if m < 2 or n < 2:
        return 1.0
    S = ((R.sum(0) - m * (n + 1) / 2) ** 2).sum()
    return float(12 * S / (m ** 2 * (n ** 3 - n)))


class Panel(Evaluator):
    """Ask several evaluators and aggregate.

    Parameters
    ----------
    members : list of Evaluator
    weights : list of float, optional
        Member weights (e.g. estimated reliabilities).
    method : {"borda", "bt", "copeland", "kemeny"}
        Consensus of orders (used for ``select``/``rank``).
    name : str
    """

    def __init__(self, members, weights=None, method: str = "borda", name: str = "panel"):
        self.members = list(members)
        self.weights = np.ones(len(self.members)) if weights is None else np.asarray(weights, float)
        self.method = method
        self.name = name
        self.human = any(getattr(m, "human", False) for m in self.members)

    def attach(self, session):
        self.session = session
        for m in self.members:
            if hasattr(m, "attach"):
                m.attach(session)

    def evaluate(self, query: Query) -> Feedback:
        answers = [m.evaluate(query) for m in self.members]
        fb = self.aggregate(query, answers)
        fb.meta["members"] = answers
        fb.meta["member_names"] = [getattr(m, "name", str(m)) for m in self.members]
        cost = {}
        for a in answers:
            for k, v in a.cost.items():
                if isinstance(v, (int, float)) and k != "decisions":
                    cost[k] = cost.get(k, 0) + v
        fb.cost.update(cost)
        fb.cost["decisions"] = query.n_decisions()
        tu = [a.meta.get("true_utility") for a in answers if a.meta.get("true_utility")]
        if tu:
            fb.meta["true_utility"] = tu[0]
        return fb

    def aggregate(self, query: Query, answers: list) -> Feedback:
        ids = query.ids
        w = self.weights / self.weights.sum()
        kind = query.kind if query.kind != "edit" else "select"
        fb = Feedback(query.id, kind, self.name)
        utils = np.array([[a.utilities(query)[i] for i in ids] for a in answers])
        order = sorted(range(len(ids)), key=lambda j: -float(w @ utils[:, j]))
        if kind == "select":
            share = w @ np.array([[1.0 if i in a.chosen(query) else 0.0 for i in ids] for a in answers])
            ranked = sorted(range(len(ids)), key=lambda j: (-share[j], order.index(j)))
            if query.n_select:
                fb.selected = [ids[j] for j in ranked[: query.n_select]]
            else:
                fb.selected = [ids[j] for j in ranked if share[j] >= 0.5] or [ids[ranked[0]]]
            sets = [set(a.chosen(query)) for a in answers]
            jac = [len(s & t) / max(len(s | t), 1) for s, t in itertools.combinations(sets, 2)]
            fb.uncertainty = float(1 - np.mean(jac)) if jac else 0.0
            fb.meta["vote_share"] = dict(zip(ids, share.tolist()))
            keeps = [i for i in ids if sum(wk for wk, a in zip(w, answers) if i in a.keep) >= 0.5]
            fb.keep = keeps
        elif kind == "rank":
            fb.ranking = aggregate_rankings([a.order(query) for a in answers], ids, self.method, list(w))
            ranks = np.array([[a.order(query).index(i) + 1 for i in ids] for a in answers])
            fb.uncertainty = float(1 - kendall_w(ranks))
        elif kind == "rate":
            lo, hi = query.scale
            R = np.array([[a.ratings.get(i, (lo + hi) / 2) for i in ids] for a in answers])
            fb.ratings = dict(zip(ids, (w @ R).tolist()))
            fb.uncertainty = float(min(1.0, 2 * R.std(0).mean() / (hi - lo)))
        elif kind == "pairs":
            res = []
            ent = []
            for a_idx, b_idx in query.pairs:
                ia, ib = ids[a_idx], ids[b_idx]
                vals = []
                for ans in answers:
                    d = {(x, y): o for x, y, o in ans.pair_results}
                    o = d.get((ia, ib), (1 - d[(ib, ia)]) if (ib, ia) in d else 0.5)
                    vals.append(o)
                o = float(w @ np.array(vals))
                res.append((ia, ib, 0.5 if 0.4 < o < 0.6 else (1.0 if o >= 0.6 else 0.0)))
                p = np.clip(o, 1e-9, 1 - 1e-9)
                ent.append(-(p * np.log2(p) + (1 - p) * np.log2(1 - p)))
            fb.pair_results = res
            fb.uncertainty = float(np.mean(ent)) if ent else 0.0
        elif kind == "best_worst":
            bv = {}
            wv = {}
            for wk, a in zip(w, answers):
                if a.best is not None:
                    bv[a.best] = bv.get(a.best, 0) + wk
                if a.worst is not None:
                    wv[a.worst] = wv.get(a.worst, 0) + wk
            fb.best = max(bv, key=bv.get) if bv else ids[order[0]]
            fb.worst = max(wv, key=wv.get) if wv else ids[order[-1]]
            fb.uncertainty = float(1 - max(bv.values())) if bv else 1.0
        elif kind == "line":
            idx = np.array([a.line_index if a.line_index is not None else 0 for a in answers], float)
            fb.line_index = int(round(float(np.median(idx))))
            fb.uncertainty = float(np.ptp(idx) / max(len(ids) - 1, 1))
        conf = [a.confidence for a in answers if a.confidence is not None]
        fb.confidence = float(np.mean(conf)) if conf else None
        fb.rationale = " || ".join(f"{getattr(m, 'name', '')}: {a.rationale}" for m, a in zip(self.members, answers)
                                   if a.rationale)
        comments = [a.comment for a in answers if a.comment]
        if comments:
            fb.comment = comments[0]
        return fb


class PersonaPanel(Panel):
    """A panel of LLM judges sharing one client but differing in persona.

    >>> # PersonaPanel(client, ["a brewmaster", "a process engineer", "a consumer"], goal="...")
    """

    def __init__(self, client, personas, *, problem=None, method: str = "borda", name: str = "persona-panel",
                 **judge_kw):
        from .llm.judge import LLMJudge
        members = [LLMJudge(client, problem, persona=p, seed=k, **judge_kw) for k, p in enumerate(personas)]
        super().__init__(members, method=method, name=name)
        self.personas = list(personas)
