"""Simulated users: reproducible stand-ins for people with known ground truth.

A simulated user holds a hidden utility :math:`u(\\mathbf x)\\in[0,1]` (the
*psychological target*) and answers every protocol through a perceptual noise
model. Thurstone's law of comparative judgment (Thurstone, 1927; case V) adds
independent Gaussian noise to the utilities; the Bradley–Terry–Luce variant
(Bradley and Terry, 1952) uses Gumbel noise, which turns choices into logits.
On top of this the user can be tired (noise growing with the number of
answered queries), inattentive (lapses and a limited attention span),
position-biased, inconsistent in rating-scale use, or drifting (the target
moves). Because the ground truth is known, IEC algorithms, interfaces and AI
judges can be benchmarked before they meet real people, as advocated by
Breukelaar, Emmerich and Bäck (2006) and by the IEC user-model literature
(Pei and Takagi, 2018).
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..core.operators import reflect
from .base import Evaluator, feedback_from_scores

__all__ = ["SimulatedUser", "make_crowd"]


class SimulatedUser(Evaluator):
    """A user model with a hidden target.

    Parameters
    ----------
    problem : Problem
    target : genome, dict, callable, "random", "default" or None
        * genome — the user wants a phenotype similar to this one
          (``problem.utility(x, target)``);
        * dict — target values of named phenotype features;
        * callable — ``genome -> utility in [0, 1]``;
        * ``"random"`` — a random genome drawn at construction;
        * the name of one of ``problem.presets()`` — that preset genome;
        * ``"default"`` / ``None`` — the problem's own utility (engineering
          problems with explicit performance criteria).
    noise : float
        Standard deviation of the perceptual noise on the utility scale.
    model : {"thurstone", "btl"}
        Gaussian (Thurstone case V) or Gumbel (Bradley–Terry–Luce) noise.
    fatigue : float
        Relative noise increase per ``fatigue_scale`` answered queries:
        :math:`\\sigma_t=\\sigma_0(1+\\text{fatigue}\\cdot t/\\text{fatigue\\_scale})`.
    lapse : float
        Probability of answering at random.
    position_bias : float
        Utility bonus of the first displayed candidate, decreasing linearly to 0
        for the last one.
    attention : int, optional
        Only the first ``attention`` displayed candidates are inspected
        carefully; the others get three times the noise.
    shuffle : bool
        Display candidates in random order (positions are recorded).
    tie_threshold : float
        Pairs closer than this (perceived) are declared ties.
    rating_compression : float
        Rating-scale compression towards the middle (0: none, 1: always middle).
    drift : float
        Random-walk step of the target genome per query (preference drift).
    satisfice : float, optional
        Stop the session when a shown candidate reaches this true utility.
    edit_prob : float
        Probability of editing the top candidate towards the target
        (requires a genome target; produces Lamarckian edits).
    free_k : float
        Fraction chosen in free ``select`` queries.
    comments : float
        Probability of adding a verbal comment ("much brighter") that names
        the semantic axis of the problem best aligned with the direction from
        the top choice to the target genome (requires ``problem.semantic_axes``
        and a genome target); a model of verbal feedback for testing steering.
    seed : int, optional
    name : str
    """

    def __init__(self, problem, target="random", *, noise: float = 0.05, model: str = "thurstone",
                 fatigue: float = 0.0, fatigue_scale: float = 50.0, lapse: float = 0.0, position_bias: float = 0.0,
                 attention: int | None = None, shuffle: bool = False, tie_threshold: float = 0.0,
                 rating_compression: float = 0.0, drift: float = 0.0, satisfice: float | None = None,
                 edit_prob: float = 0.0, edit_step: float = 0.3, free_k: float = 1 / 3, comments: float = 0.0,
                 seed: int | None = None, name: str = "simulated-user"):
        self.problem = problem
        self.rng = np.random.default_rng(seed)
        if isinstance(target, str) and target == "random":
            # an independent stream, so that the target never coincides with a session's random individuals
            target = problem.random(np.random.default_rng(None if seed is None else [int(seed), 104729]))
        elif isinstance(target, str) and target != "default":
            presets = problem.presets() if hasattr(problem, "presets") else {}
            if target not in presets:
                raise ValueError(f"unknown target {target!r}; use 'random', 'default', a genome or one of {list(presets)}")
            target = np.asarray(presets[target], float)
        self.target = target
        self.noise = noise
        self.model = model
        self.fatigue = fatigue
        self.fatigue_scale = fatigue_scale
        self.lapse = lapse
        self.position_bias = position_bias
        self.attention = attention
        self.shuffle = shuffle
        self.tie_threshold = tie_threshold
        self.rating_compression = rating_compression
        self.drift = drift
        self.satisfice = satisfice
        self.edit_prob = edit_prob
        self.edit_step = edit_step
        self.free_k = free_k
        self.comments = comments
        self.name = name
        self.t = 0
        self._cache: dict = {}

    # ------------------------------------------------------------------ ground truth
    def _key(self, genome):
        if isinstance(genome, np.ndarray):
            return genome.tobytes()
        return repr(genome)

    def true_utility(self, genome) -> float:
        """Noise-free utility of a genome (the oracle of benchmarks)."""
        if self.drift == 0:
            k = self._key(genome)
            if k in self._cache:
                return self._cache[k]
        tg = self.target
        if tg is None or (isinstance(tg, str) and tg == "default"):
            u = self.problem.utility(genome)
        elif callable(tg):
            u = tg(genome)
        else:
            u = self.problem.utility(genome, tg)
        u = float(np.clip(u, 0.0, 1.0))
        if self.drift == 0:
            self._cache[self._key(genome)] = u
        return u

    @property
    def sigma(self) -> float:
        return self.noise * (1 + self.fatigue * self.t / max(self.fatigue_scale, 1e-9))

    def _perceive(self, query: Query, display: list[int]) -> dict:
        n = len(display)
        true = {it.id: self.true_utility(it.genome) for it in query.items}
        perceived = {}
        for pos, i in enumerate(display):
            s = self.sigma * (3.0 if (self.attention is not None and pos >= self.attention) else 1.0)
            if self.model == "btl":
                eps = s * (np.sqrt(6) / np.pi) * (-np.log(-np.log(self.rng.random())) - 0.5772)
            else:
                eps = s * self.rng.standard_normal()
            bias = self.position_bias * (1 - pos / max(n - 1, 1)) if n > 1 else 0.0
            perceived[i] = true[i] + eps + bias
        if self.rng.random() < self.lapse:
            perceived = {i: self.rng.random() for i in perceived}
        return perceived, true

    def evaluate(self, query: Query) -> Feedback:
        display = list(query.ids)
        if self.shuffle:
            self.rng.shuffle(display)
        perceived, true = self._perceive(query, display)
        fb = feedback_from_scores(query, perceived, self.name, free_k=self.free_k, tie_threshold=self.tie_threshold,
                                  rating_compression=self.rating_compression, positions=display)
        fb.meta["true_utility"] = true
        fb.meta["sigma"] = self.sigma
        fb.cost["decisions"] = query.n_decisions()
        if self.edit_prob > 0 and query.kind in ("select", "edit") and fb.selected and self.rng.random() < self.edit_prob:
            tg = self.target
            if isinstance(tg, np.ndarray) and self.problem.space is not None:
                top = query.item(fb.selected[0])
                sp = self.problem.space
                z, zt = sp.normalize(top.genome), sp.normalize(tg)
                mask = self.rng.random(z.size) < 0.3
                z2 = np.where(mask, z + self.edit_step * (zt - z), z)
                fb.edits[top.id] = sp.denormalize(z2)
        if self.comments > 0 and self.rng.random() < self.comments:
            fb.comment = self._comment(query, fb) or ""
        if self.satisfice is not None and max(true.values()) >= self.satisfice:
            fb.stop = True
        self.t += 1
        if self.drift > 0 and isinstance(self.target, np.ndarray) and self.problem.space is not None:
            sp = self.problem.space
            self.target = sp.denormalize(reflect(sp.normalize(self.target) + self.drift * self.rng.standard_normal(sp.dim)))
        return fb

    def _comment(self, query, fb):
        axes = getattr(self.problem, "semantic_axes", None)
        tg = self.target
        ch = fb.chosen(query)
        if not axes or not isinstance(tg, np.ndarray) or self.problem.space is None or not ch:
            return None
        sp = self.problem.space
        d = sp.normalize(tg) - sp.normalize(query.item(ch[0]).genome)
        best, score = None, 0.0
        for phrase, v in axes.items():
            v = np.asarray(v, float)
            n = np.linalg.norm(v)
            if n == 0:
                continue
            sc = float(d @ v / n)
            if sc > score:
                best, score = phrase, sc
        if best is None or score < 0.03:
            return None
        strong, weak = score > 0.25, score < 0.08
        if best.split()[0] in ("lift", "recover", "add", "remove", "reduce", "increase", "use", "make"):
            return best + (" a lot" if strong else (" a little" if weak else ""))
        return ("much " if strong else ("slightly " if weak else "")) + best

    def __repr__(self) -> str:
        return f"SimulatedUser(noise={self.noise}, fatigue={self.fatigue}, lapse={self.lapse}, bias={self.position_bias})"


def make_crowd(problem, n: int = 5, *, spread: float = 0.15, base_target="random", seed: int | None = None, **kw):
    """Heterogeneous simulated users whose targets scatter around a common one.

    Useful to emulate a panel of people who broadly agree (small ``spread``)
    or have diverse tastes (large ``spread``).
    """
    rng = np.random.default_rng(seed)
    sp = problem.space
    base = problem.random(rng) if isinstance(base_target, str) and base_target == "random" else base_target
    users = []
    for k in range(n):
        if isinstance(base, np.ndarray) and sp is not None:
            t = sp.denormalize(reflect(sp.normalize(base) + spread * rng.standard_normal(sp.dim)))
        else:
            t = base
        users.append(SimulatedUser(problem, t, seed=int(rng.integers(1 << 30)), name=f"user-{k}", **kw))
    return users
