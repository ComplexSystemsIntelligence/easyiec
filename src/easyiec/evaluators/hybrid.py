"""Hybrid human–AI evaluation with uncertainty-based, risk-controlled escalation.

An AI evaluator (an LLM judge, a persona panel, a surrogate) answers every
query and reports how uncertain it is (disagreement between presentation
orders or panel members, low self-reported confidence). Uncertain queries are
*escalated* to a person; the rest are answered by the AI. Three policies set
the escalation threshold :math:`\\tau`:

``threshold``  fixed :math:`\\tau`;
``rate``       stochastic approximation (Robbins and Monro, 1951) towards a
               target share of human answers,
               :math:`\\tau\\leftarrow\\tau+\\eta(e_t-r^*)`;
``risk``       the largest :math:`\\tau` whose upper confidence bound of the
               AI–human disagreement among the queries the AI would answer
               alone stays below :math:`\\varepsilon` — risk control in the spirit
               of Bates et al. (2021) and Angelopoulos et al. (2024).

For the ``risk`` policy a small random share of confident queries is audited
by the person (``audit``); audited and escalated answers are weighted by the
inverse of their escalation probability, so the disagreement estimate is not
biased by the escalation rule itself. The statistical guarantee of risk
control assumes exchangeable queries; interactive search is non-stationary,
so the bound is an operational safeguard, monitored online, not a theorem.
"""

from __future__ import annotations

import itertools
import math

import numpy as np

from ..core.feedback import Feedback, NeedsHuman, Query
from .base import Evaluator

__all__ = ["EscalationEvaluator", "disagreement"]


def disagreement(query: Query, a: Feedback, b: Feedback) -> float:
    """Protocol-aware disagreement in ``[0, 1]`` between two answers to ``query``.

    ``select``: 1 − Jaccard of the chosen sets; ``rank``: (1 − Kendall τ)/2;
    ``rate``: mean absolute difference over the scale; ``pairs``: share of duels
    decided differently (ties count half); ``best_worst``: 0.5·[best differs] +
    0.5·[worst differs]; ``line``: index distance over the slider length.
    """
    ids = query.ids
    k = query.kind if query.kind != "edit" else "select"
    if k == "select":
        s, t = set(a.chosen(query)), set(b.chosen(query))
        return 1 - len(s & t) / max(len(s | t), 1)
    if k == "rank":
        from scipy.stats import kendalltau
        oa, ob = a.order(query), b.order(query)
        if len(ids) < 2:
            return 0.0
        tau = kendalltau([oa.index(i) for i in ids], [ob.index(i) for i in ids]).statistic
        return float((1 - (tau if not np.isnan(tau) else 0)) / 2)
    if k == "rate":
        lo, hi = query.scale
        d = [abs(a.ratings.get(i, 0) - b.ratings.get(i, 0)) for i in ids]
        return float(np.mean(d) / (hi - lo))
    if k == "pairs":
        da = {(x, y): o for x, y, o in a.pair_results}
        db = {(x, y): o for x, y, o in b.pair_results}
        diffs = [abs(da[p] - db[p]) for p in da if p in db]
        return float(np.mean(diffs)) if diffs else 0.0
    if k == "best_worst":
        return 0.5 * (a.best != b.best) + 0.5 * (a.worst != b.worst)
    if k == "line":
        return abs((a.line_index or 0) - (b.line_index or 0)) / max(len(ids) - 1, 1)
    return 0.0


class EscalationEvaluator(Evaluator):
    """Answer with an AI evaluator; escalate uncertain queries to a person.

    Parameters
    ----------
    ai : Evaluator
        The automatic evaluator (must report ``feedback.uncertainty``; if it
        does not, ``1 - confidence`` or 0 is used).
    human : Evaluator
        The person (a GUI front end, :class:`ConsoleEvaluator`, a
        :class:`HumanProxy` that raises :class:`~easyiec.NeedsHuman`, or a
        simulated user standing in for one in experiments).
    policy : {"threshold", "rate", "risk"}
    threshold : float
        Initial (or fixed) :math:`\\tau`.
    target_rate : float
        Desired share of human answers (``rate`` policy).
    eta : float
        Step size of the ``rate`` policy.
    epsilon, delta : float
        Tolerated disagreement and confidence level (``risk`` policy).
    audit : float
        Probability of auditing a confident query (``risk`` policy).
    min_labels : int
        Human answers needed before the ``risk`` policy moves :math:`\\tau`.
    max_human : int, optional
        Hard budget of escalations.
    calibration : iterable, optional
        Labels from an earlier calibration session or study: tuples
        ``(uncertainty, disagreement)`` or the ``labels`` attribute of another
        escalation evaluator. The ``risk`` policy starts from them, as split
        conformal methods start from a calibration set (Angelopoulos et al.,
        2024), instead of escalating everything until enough audits arrive.
    granularity : {"query", "decision"}
        Sample size used in the risk bound: one per query (conservative) or
        one per elementary decision (e.g. the eight duels of a pairwise
        query), which is appropriate when the decisions within a query are
        close to independent.
    """

    def __init__(self, ai: Evaluator, human: Evaluator, *, policy: str = "threshold", threshold: float = 0.3,
                 target_rate: float = 0.2, eta: float = 0.1, epsilon: float = 0.25, delta: float = 0.1,
                 audit: float = 0.1, min_labels: int = 8, max_human: int | None = None, seed: int | None = None,
                 name: str = "escalation", calibration=None, granularity: str = "query"):
        if policy not in ("threshold", "rate", "risk"):
            raise ValueError("policy must be 'threshold', 'rate' or 'risk'")
        if granularity not in ("query", "decision"):
            raise ValueError("granularity must be 'query' or 'decision'")
        self.ai = ai
        self.human_eval = human
        self.policy = policy
        self.tau = threshold
        self.target_rate = target_rate
        self.eta = eta
        self.epsilon = epsilon
        self.delta = delta
        self.audit = audit if policy == "risk" else 0.0
        self.min_labels = min_labels
        self.max_human = max_human
        self.rng = np.random.default_rng(seed)
        self.name = name
        self.trace: list[dict] = []
        self.granularity = granularity
        # (uncertainty, disagreement, inverse-probability weight, elementary decisions)
        self.labels: list[tuple[float, float, float, int]] = []
        for lab in calibration or ():
            lab = tuple(lab)
            self.labels.append((float(lab[0]), float(lab[1]), float(lab[2]) if len(lab) > 2 else 1.0,
                                int(lab[3]) if len(lab) > 3 else 1))
        self.n_calibration = len(self.labels)
        self.n_human = 0
        self._pending = None
        if policy == "risk" and len(self.labels) >= min_labels:
            self._update_tau(False)

    def attach(self, session):
        self.session = session
        for m in (self.ai, self.human_eval):
            if hasattr(m, "attach"):
                m.attach(session)
        session.callbacks.append(self._on_record)

    @property
    def goal(self):
        return getattr(self.ai, "goal", None)

    def true_utility(self, genome):
        for m in (self.human_eval, self.ai):
            f = getattr(m, "true_utility", None)
            if f is not None:
                return f(genome)
        raise AttributeError("no true utility")

    # ------------------------------------------------------------------ policy
    def _ucb(self, u_max: float) -> tuple[float, float]:
        sel = [(d, w, k) for u, d, w, k in self.labels if u <= u_max]
        if not sel:
            return 1.0, 0.0
        d = np.array([s[0] for s in sel])
        w = np.array([s[1] for s in sel])
        k = np.array([s[2] for s in sel], float) if self.granularity == "decision" else np.ones(len(sel))
        mean = float((w * k * d).sum() / (w * k).sum())
        # Kish effective sample size of the weighted mean of (blocks of) bounded losses
        n_eff = float((w * k).sum() ** 2 / (w ** 2 * k).sum())
        return mean + math.sqrt(math.log(1 / self.delta) / (2 * n_eff)), n_eff

    def _update_tau(self, escalated: bool):
        if self.policy == "rate":
            self.tau = float(np.clip(self.tau + self.eta * ((1.0 if escalated else 0.0) - self.target_rate), 0, 1))
        elif self.policy == "risk" and len(self.labels) >= self.min_labels:
            grid = sorted({lab[0] for lab in self.labels} | {0.0})
            ok = [t for t in grid if self._ucb(t)[0] <= self.epsilon]
            # no admissible threshold: every query goes to the person, even one
            # on which the AI's views agree perfectly (uncertainty 0)
            self.tau = float(max(ok)) if ok else -1.0

    def _record_label(self, query, ai_fb, human_fb, u, prob):
        d = disagreement(query, ai_fb, human_fb)
        k = len(query.pairs or []) if query.kind == "pairs" else 1
        self.labels.append((u, d, 1.0 / max(prob, 1e-6), max(k, 1)))
        return d

    # ------------------------------------------------------------------ evaluate
    def evaluate(self, query: Query) -> Feedback:
        ai_fb = self.ai.evaluate(query)
        u = ai_fb.uncertainty
        if u is None:
            u = (1 - ai_fb.confidence) if ai_fb.confidence is not None else 0.0
        budget_left = self.max_human is None or self.n_human < self.max_human
        uncertain = u > self.tau
        audit = (not uncertain) and self.audit > 0 and self.rng.random() < self.audit
        escalate = budget_left and (uncertain or audit)
        prob = 1.0 if uncertain else self.audit
        entry = {"step": len(self.trace), "uncertainty": float(u), "tau": float(self.tau), "escalated": bool(escalate),
                 "audit": bool(audit and escalate), "disagreement": None}
        self.trace.append(entry)
        if not escalate:
            self._update_tau(False)
            ai_fb.meta["escalation"] = {"tau": entry["tau"], "uncertainty": float(u)}
            return ai_fb
        self.n_human += 1
        try:
            human_fb = self.human_eval.evaluate(query)
        except NeedsHuman as nh:
            self._pending = (query, ai_fb, float(u), prob, entry)
            raise NeedsHuman(query, suggestion=ai_fb, reason=f"uncertainty {u:.2f} > tau {self.tau:.2f}") from nh
        return self._finish(query, ai_fb, human_fb, float(u), prob, entry)

    def _finish(self, query, ai_fb, human_fb, u, prob, entry):
        d = self._record_label(query, ai_fb, human_fb, u, prob)
        entry["disagreement"] = d
        human_fb.escalated = True
        human_fb.meta["ai_suggestion"] = ai_fb.summary()
        human_fb.meta["ai_feedback"] = ai_fb
        human_fb.meta["agreement"] = 1 - d
        human_fb.meta["escalation"] = {"tau": entry["tau"], "uncertainty": u, "audit": entry["audit"]}
        for k, v in ai_fb.cost.items():
            if isinstance(v, (int, float)) and k not in ("decisions", "queries"):
                human_fb.cost[k] = human_fb.cost.get(k, 0) + v
        human_fb.cost["human"] = 1
        self._update_tau(True)
        return human_fb

    def _on_record(self, session, record):
        if self._pending is None or record.query.id != self._pending[0].id:
            return
        query, ai_fb, u, prob, entry = self._pending
        self._pending = None
        fb = record.feedback
        d = self._record_label(query, ai_fb, fb, u, prob)
        entry["disagreement"] = d
        fb.escalated = True
        fb.meta["agreement"] = 1 - d
        self._update_tau(True)

    # ------------------------------------------------------------------ reporting
    def summary(self) -> dict:
        n = len(self.trace)
        esc = sum(t["escalated"] for t in self.trace)
        ds = [t["disagreement"] for t in self.trace if t["disagreement"] is not None]
        ucb, n_eff = self._ucb(self.tau) if self.labels else (None, 0)
        return {"queries": n, "escalated": esc, "human_rate": esc / n if n else 0.0, "tau": self.tau,
                "mean_disagreement_escalated": float(np.mean(ds)) if ds else None,
                "risk_ucb": ucb, "n_eff": n_eff, "policy": self.policy}


def _unused():  # pragma: no cover
    return itertools
