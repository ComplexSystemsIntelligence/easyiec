"""The interactive loop: ask → present → evaluate → tell.

:class:`Session` binds a problem, a strategy and an evaluator, keeps the
complete log and enforces the budget. Synchronous evaluators (simulated users,
LLM judges, panels, console input, blocking matplotlib galleries) are driven by
:meth:`Session.run`; event-driven front ends (the Jupyter gallery) call
:meth:`Session.ask` and :meth:`Session.tell` themselves.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import numpy as np

from .feedback import Feedback, NeedsHuman, Query
from .individual import IdFactory, Individual
from .log import SessionLog

__all__ = ["Budget", "Session", "Result", "run"]


@dataclass
class Budget:
    """Stopping rules of a session (any satisfied rule stops it).

    Attributes
    ----------
    max_generations : int, optional
        Strategy iterations (one query each for most strategies).
    max_queries : int, optional
        Answered queries.
    max_items : int, optional
        Individuals shown (the classical IEC effort measure).
    max_human : int, optional
        Queries answered by people (hybrid evaluators).
    max_usd : float, optional
        Estimated LLM cost.
    max_seconds : float, optional
        Wall-clock time.
    target_utility : float, optional
        Stop when the oracle utility of a shown individual reaches it.
    """

    max_generations: int | None = None
    max_queries: int | None = None
    max_items: int | None = None
    max_human: int | None = None
    max_usd: float | None = None
    max_seconds: float | None = None
    target_utility: float | None = None

    def exhausted(self, session: Session) -> str | None:
        log = session.log
        last = log.records[-1] if log.records else None
        if self.max_generations is not None and session.strategy.generation >= self.max_generations:
            return "max_generations"
        if self.max_queries is not None and last and last.n_queries_cum >= self.max_queries:
            return "max_queries"
        if self.max_items is not None and last and last.n_items_cum >= self.max_items:
            return "max_items"
        if self.max_human is not None and last and last.human_cum >= self.max_human:
            return "max_human"
        if self.max_usd is not None and last and last.usd_cum >= self.max_usd:
            return "max_usd"
        if self.max_seconds is not None and time.time() - session.started >= self.max_seconds:
            return "max_seconds"
        if self.target_utility is not None and last and last.best_true is not None and last.best_true >= self.target_utility:
            return "target_utility"
        return None


class Session:
    """An interactive evolutionary computation session.

    Parameters
    ----------
    problem : Problem
    strategy : Strategy
    evaluator : Evaluator, optional
        Needed by :meth:`step` and :meth:`run`; front ends may answer instead.
    budget : Budget, optional
    oracle : callable or "auto" or None
        Ground-truth utility ``genome → float`` recorded for every new individual
        (never shown to the strategy). ``"auto"`` uses ``evaluator.true_utility``
        when the evaluator has one (simulated users do).
    goal : str, optional
        Goal text; defaults to ``problem.goal``.
    seed : int, optional
    steering : object, optional
        Converts free-text comments into search directions
        (:class:`easyiec.evaluators.steering.VerbalSteering`); default: keyword
        steering with ``problem.semantic_axes`` when the problem has any;
        ``False`` disables steering.
    callbacks : sequence of callables
        ``callback(session, record)`` after every answered query.
    initial : sequence of genomes, optional
        Seed genomes for the first population (presets, a previous session).
    """

    def __init__(self, problem, strategy, evaluator=None, *, budget: Budget | None = None, oracle="auto",
                 goal: str | None = None, seed: int | None = None, steering=None,
                 callbacks: Sequence[Callable] = (), initial=None, name: str | None = None):
        self.problem = problem
        self.strategy = strategy
        self.evaluator = evaluator
        self.budget = budget or Budget()
        self.goal = goal or getattr(evaluator, "goal", None) or problem.goal
        self.rng = np.random.default_rng(seed)
        self.seed = seed
        self.ids = IdFactory()
        self.log = SessionLog(meta={"problem": problem.name, "strategy": type(strategy).__name__,
                                    "evaluator": getattr(evaluator, "name", type(evaluator).__name__ if evaluator else None),
                                    "seed": seed, "goal": self.goal, "name": name})
        if oracle == "auto":
            oracle = getattr(evaluator, "true_utility", None)
        self.oracle = oracle
        self.callbacks = list(callbacks)
        self.started = time.time()
        self.pending: Query | None = None
        self.stopped: str | None = None
        if steering is None and getattr(problem, "semantic_axes", None):
            from ..evaluators.steering import VerbalSteering
            steering = VerbalSteering(problem)
        self.steering = steering or None  # steering=False disables verbal steering
        strategy.setup(problem, self.rng, self.ids, initial=initial)
        if hasattr(evaluator, "attach"):
            evaluator.attach(self)

    # ------------------------------------------------------------------ protocol
    def ask(self) -> Query:
        """The next query (the same one until it is answered)."""
        if self.pending is not None:
            return self.pending
        q = self.strategy.ask()
        if q.goal is None:
            q.goal = self.goal
        new = [it for it in q.items if it.id not in self.log.individuals]
        extra = list(getattr(self.strategy, "_created", []))
        self.strategy._created = []
        for ind in extra + new:
            self._register(ind)
        self.pending = q
        return q

    def _register(self, ind: Individual):
        if ind.id < 0:
            ind.id = self.ids()
        if self.oracle is not None and "true_utility" not in ind.meta:
            try:
                ind.meta["true_utility"] = float(self.oracle(ind.genome))
            except Exception:  # noqa: BLE001 - an oracle must never break a session
                ind.meta["true_utility"] = None
        self.log.individuals[ind.id] = ind

    def tell(self, feedback: Feedback):
        """Answer the pending query; returns the log record."""
        q = self.pending
        if q is None:
            raise RuntimeError("no pending query; call ask() first")
        if feedback.query_id != q.id:
            feedback.query_id = q.id
        feedback.validate(q)
        if not feedback.positions:
            feedback.positions = q.ids
        feedback.cost.setdefault("queries", 1)
        feedback.cost.setdefault("decisions", q.n_decisions())
        # direct manipulation: edited genomes become new individuals (Lamarckian)
        if feedback.edits:
            edited = {}
            for old, genome in feedback.edits.items():
                parent = self.log.individuals[old]
                g = self.problem.repair(np.asarray(genome, float)) if isinstance(genome, (list, np.ndarray)) else genome
                new = Individual(genome=g, id=self.ids(), generation=self.strategy.generation, parents=(old,),
                                 origin="edit", params=dict(parent.params), meta={"edited_from": old})
                self._register(new)
                edited[old] = new
            feedback.meta["edited_individuals"] = edited
        if feedback.comment and self.steering is not None and hasattr(self.strategy, "steer"):
            direction = self.steering.direction(feedback.comment, q, feedback)
            if direction is not None:
                self.strategy.steer(direction)
                self.log.event("steer", comment=feedback.comment, norm=float(np.linalg.norm(direction)))
        self.strategy.tell(feedback, q)
        best = self.best
        shown_true = [self.log.true_utility(i) for i in q.ids]
        shown_true = [v for v in shown_true if v is not None]
        prev = self.log.records[-1].best_true if self.log.records else None
        best_true = max([v for v in [prev, *shown_true] if v is not None], default=None)
        rec = self.log.add(q, feedback, best.id if best is not None else None, best_true)
        self.pending = None
        for cb in self.callbacks:
            cb(self, rec)
        if feedback.stop:
            self.stopped = "evaluator"
        return rec

    def step(self) -> Feedback:
        """Ask, let the evaluator answer, tell. Raises :class:`NeedsHuman` if a person must answer."""
        if self.evaluator is None:
            raise RuntimeError("Session.step needs an evaluator")
        q = self.ask()
        fb = self.evaluator.evaluate(q)
        self.tell(fb)
        return fb

    def run(self, generations: int | None = None, *, max_queries: int | None = None, verbose: bool = False) -> Result:
        """Run until the budget is exhausted or the evaluator stops; returns a :class:`Result`."""
        if generations is not None:
            self.budget.max_generations = self.strategy.generation + generations
        if max_queries is not None:
            self.budget.max_queries = max_queries
        if self.budget.max_generations is None and self.budget.max_queries is None and \
                self.budget.max_items is None and self.budget.max_seconds is None and self.budget.max_human is None:
            self.budget.max_generations = 20
        while True:
            reason = self.budget.exhausted(self)
            if reason:
                self.stopped = reason
                break
            if self.stopped:
                break
            try:
                fb = self.step()
            except NeedsHuman:
                self.stopped = "needs_human"
                raise
            if verbose:
                rec = self.log.records[-1]
                bt = f" best_true={rec.best_true:.3f}" if rec.best_true is not None else ""
                print(f"[{rec.step:3d}] gen {self.strategy.generation:3d} {fb.summary()}{bt}")
        return self.result()

    # ------------------------------------------------------------------ results
    @property
    def best(self) -> Individual | None:
        return self.strategy.best()

    def result(self) -> Result:
        return Result(problem=self.problem, log=self.log, best=self.best,
                      population=list(self.strategy.population()), stopped=self.stopped,
                      strategy=type(self.strategy).__name__,
                      evaluator=getattr(self.evaluator, "name", type(self.evaluator).__name__ if self.evaluator else None),
                      seed=self.seed)

    def save(self, path):
        """Save the log (JSON); individuals, queries and answers are restorable."""
        self.log.meta["stopped"] = self.stopped
        self.log.save(path)


@dataclass
class Result:
    """Outcome of :meth:`Session.run`."""

    problem: object
    log: SessionLog
    best: Individual | None
    population: list = field(default_factory=list)
    stopped: str | None = None
    strategy: str = ""
    evaluator: str | None = None
    seed: int | None = None

    def curve(self, x: str = "n_items"):
        return self.log.curve(x)

    @property
    def best_true(self) -> float | None:
        if not self.log.records:
            return None
        return self.log.records[-1].best_true

    def to_frame(self):
        return self.log.to_frame()

    def summary(self) -> dict:
        last = self.log.records[-1] if self.log.records else None
        return {"problem": getattr(self.problem, "name", None), "strategy": self.strategy, "evaluator": self.evaluator,
                "queries": last.n_queries_cum if last else 0, "items": last.n_items_cum if last else 0,
                "human": last.human_cum if last else 0, "usd": round(last.usd_cum, 4) if last else 0.0,
                "best_true": self.best_true, "stopped": self.stopped, "seed": self.seed}

    def __repr__(self) -> str:
        s = self.summary()
        return "Result(" + ", ".join(f"{k}={v}" for k, v in s.items()) + ")"


def run(problem, strategy, evaluator, generations: int = 20, *, seed: int | None = None, budget: Budget | None = None,
        oracle="auto", goal: str | None = None, verbose: bool = False, **kw) -> Result:
    """One-line interactive run: ``easyiec.run(problem, strategy, evaluator, generations=20)``."""
    s = Session(problem, strategy, evaluator, budget=budget, oracle=oracle, goal=goal, seed=seed, **kw)
    return s.run(generations if budget is None or budget.max_generations is None else None, verbose=verbose)
