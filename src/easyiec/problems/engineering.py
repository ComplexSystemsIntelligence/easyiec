"""Engineering design with editable curves: fuzzy partitions and robot paths."""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.space import Box

__all__ = ["FuzzyPartitionDesign", "PathPlanning"]

_TERMS = ["very low", "low", "medium", "high", "very high"]


class FuzzyPartitionDesign(Problem):
    """Interpretable fuzzy partitions of a variable (five linguistic terms on ``[0, 1]``).

    Triangular membership functions (shoulders at both ends) with evolvable
    peaks and half-widths. Interpretability of fuzzy partitions — coverage
    (ε-completeness), distinguishability of neighbouring terms and the Ruspini
    condition :math:`\\sum_i\\mu_i(x)=1` (Ruspini, 1969) — is a classical
    concern of fuzzy modelling; the overlap of terms is measured by the
    similarity :math:`|A\\cap B|/|A\\cup B|` used in rule-base simplification
    (Setnes et al., 1998). Peaks and feet are draggable handles.
    """

    name = "fuzzy"
    title = "Fuzzy partition design"
    domain = "fuzzy modelling"
    goal = ("Choose the partitions that a domain expert would find most interpretable: evenly ordered terms that cover "
            "the whole range, overlap moderately and do not crowd each other.")
    description = "Each candidate shows five triangular membership functions (very low ... very high) on a [0, 1] universe."
    editable = True
    objective_senses = {"coverage": 1, "max_similarity": -1, "ruspini_error": -1}

    def __init__(self, n_terms: int = 5):
        self.n = n_terms
        self.terms = _TERMS if n_terms == 5 else [f"A{i + 1}" for i in range(n_terms)]
        self.space = Box(np.r_[np.zeros(n_terms), np.full(n_terms, 0.05)], np.r_[np.ones(n_terms), np.full(n_terms, 0.5)],
                         names=[f"peak{i + 1}" for i in range(n_terms)] + [f"width{i + 1}" for i in range(n_terms)])
        self.grid = np.linspace(0, 1, 401)
        self.objective_senses = dict(self.objective_senses)
        self.feature_names = ["coverage", "max_similarity", "ruspini_error", "evenness"]
        self.descriptors = ((1, (0.0, 1.0)), (3, (0.0, 1.0)))
        w = np.r_[np.zeros(n_terms), np.ones(n_terms)]
        self.semantic_axes = {"wider": w, "narrower": -w, "more overlap": w, "less overlap": -w}

    def presets(self):
        n = self.n
        return {"uniform Ruspini": np.r_[np.linspace(0, 1, n), np.full(n, 1 / (n - 1))]}

    def repair(self, x):
        """Clip and order the terms by their peaks (widths travel with their peaks)."""
        x = self.space.clip(x)
        order = np.argsort(x[: self.n], kind="stable")
        return np.r_[x[: self.n][order], x[self.n:][order]]

    def mfs(self, x):
        x = self.repair(x)
        c = x[: self.n]
        w = x[self.n:]
        u = self.grid
        M = np.maximum(0, 1 - np.abs(u[None, :] - c[:, None]) / w[:, None])
        M[0, u <= c[0]] = 1.0
        M[-1, u >= c[-1]] = 1.0
        return M, c, w

    def objectives(self, x):
        M, c, w = self.mfs(x)
        cov = float(M.max(0).min())
        sims = [np.minimum(M[i], M[i + 1]).sum() / max(np.maximum(M[i], M[i + 1]).sum(), 1e-12) for i in range(self.n - 1)]
        rus = float(np.abs(M.sum(0) - 1).mean())
        return {"coverage": cov, "max_similarity": float(max(sims)), "ruspini_error": rus}

    def objectives_names(self):
        return list(self.objective_senses)

    def features(self, x):
        o = self.objectives(x)
        _, c, _ = self.mfs(x)
        gaps = np.diff(np.r_[0, c, 1])
        even = float(1 - gaps.std() / (gaps.mean() + 1e-12) / 2)
        return np.clip(np.array([o["coverage"], o["max_similarity"], min(o["ruspini_error"], 1), even]), 0, 1)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        f = self.features(x)
        s = min(o["coverage"] / 0.5, 1.0) * np.exp(-max(o["max_similarity"] - 0.35, 0) / 0.15)
        s *= np.exp(-o["ruspini_error"] / 0.25) * (0.4 + 0.6 * f[3])
        return float(s)

    def edit_handles(self, x):
        M, c, w = self.mfs(x)
        return np.r_[np.c_[c, np.ones(self.n)], np.c_[c + w, np.zeros(self.n)]]

    def apply_edit(self, x, handles):
        h = np.asarray(handles, float)
        c = np.clip(h[: self.n, 0], 0, 1)
        w = h[self.n:, 0] - h[: self.n, 0]
        return self.repair(np.r_[c, w])

    def render_plot(self, x, ax):
        M, c, w = self.mfs(x)
        cols = ["#0072B2", "#56B4E9", "#009E73", "#E69F00", "#D55E00", "#CC79A7", "#F0E442"]
        for i in range(self.n):
            ax.fill_between(self.grid, M[i], color=cols[i % 7], alpha=0.18)
            ax.plot(self.grid, M[i], color=cols[i % 7], lw=2.2)
            ax.text(c[i], 1.04, self.terms[i], ha="center", fontsize=6.5, color=cols[i % 7])
        ax.plot(self.grid, M.sum(0), color="#8A96A3", lw=1, ls="--")
        ax.set_ylim(0, 1.25)
        ax.set_xlim(0, 1)
        ax.tick_params(labelsize=6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)

    def describe(self, x):
        M, c, w = self.mfs(x)
        o = self.objectives(x)
        terms = "; ".join(f"{t}: peak {ci:.2f}, half-width {wi:.2f}" for t, ci, wi in zip(self.terms, c, w))
        return (f"{terms}. Coverage {o['coverage']:.2f}, largest neighbour similarity {o['max_similarity']:.2f}, "
                f"Ruspini error {o['ruspini_error']:.3f}.")


class PathPlanning(Problem):
    """A robot path through a field of circular obstacles.

    The genome holds via-points of a centripetal Catmull–Rom spline from the
    start (lower left) to the goal (upper right). :meth:`objectives` reports
    the length, the minimum clearance (negative inside obstacles), the
    collision length and the curvature; via-points are draggable handles.
    """

    name = "path"
    title = "Robot path planning"
    domain = "robotics"
    goal = "Choose the paths that reach the goal safely (well clear of obstacles), short and smooth."
    description = "Each candidate shows a path (blue) from the green start to the red goal among grey obstacles."
    editable = True
    objective_senses = {"length": -1, "clearance": 1, "collision": -1, "curvature": -1}

    def __init__(self, n_via: int = 5, n_obstacles: int = 8, seed: int = 0, robot_radius: float = 0.02):
        rng = np.random.default_rng(seed)
        self.n_via = n_via
        self.start = np.array([0.05, 0.05])
        self.target_point = np.array([0.95, 0.95])
        obs = []
        while len(obs) < n_obstacles:
            c = rng.uniform(0.15, 0.85, 2)
            r = rng.uniform(0.05, 0.11)
            if all(np.linalg.norm(c - o[:2]) > r + o[2] + 0.03 for o in obs):
                obs.append(np.r_[c, r])
        self.obstacles = np.array(obs)
        self.robot_radius = robot_radius
        self.space = Box(np.zeros(2 * n_via), np.ones(2 * n_via),
                         names=[f"{a}{i + 1}" for i in range(n_via) for a in ("x", "y")])
        self.objective_senses = dict(self.objective_senses)
        self.feature_names = ["length", "clearance", "collision", "curvature"]
        self.descriptors = ((0, (0.0, 1.0)), (1, (0.0, 1.0)))

    def presets(self):
        t = np.linspace(0, 1, self.n_via + 2)[1:-1]
        return {"straight": np.c_[0.05 + 0.9 * t, 0.05 + 0.9 * t].ravel()}

    def path(self, x, n: int = 300):
        V = np.asarray(x, float).reshape(-1, 2)
        P = np.vstack([self.start, V, self.target_point])
        P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
        out = []
        for k in range(1, len(P) - 2):
            p0, p1, p2, p3 = P[k - 1], P[k], P[k + 1], P[k + 2]
            t = np.linspace(0, 1, n // (len(P) - 3), endpoint=False)[:, None]
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                              + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
        out.append(self.target_point[None, :])
        return np.vstack(out)

    def objectives(self, x):
        Q = self.path(x)
        seg = np.diff(Q, axis=0)
        L = float(np.linalg.norm(seg, axis=1).sum())
        d = np.linalg.norm(Q[:, None, :] - self.obstacles[None, :, :2], axis=2) - self.obstacles[None, :, 2]
        clear = d.min(1) - self.robot_radius
        coll = float((np.linalg.norm(seg, axis=1) * (clear[1:] < 0)).sum())
        ang = np.arctan2(seg[:, 1], seg[:, 0])
        turn = np.abs(np.angle(np.exp(1j * np.diff(ang))))
        return {"length": L, "clearance": float(clear.min()), "collision": coll, "curvature": float((turn ** 2).sum())}

    def objectives_names(self):
        return list(self.objective_senses)

    def features(self, x):
        o = self.objectives(x)
        return np.clip(np.array([(o["length"] - 1.27) / 1.5, (o["clearance"] + 0.1) / 0.2, o["collision"] / 0.5,
                                 o["curvature"] / 2]), 0, 1)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        pen = 2.0 * o["collision"] + 0.6 * max(o["length"] - 1.3, 0) + 0.1 * o["curvature"]
        return float(np.exp(-pen) * (0.5 + 0.5 / (1 + np.exp(-o["clearance"] / 0.03))))

    def random(self, rng, n=None):
        """Via-points scattered around the straight line (random detours, not random zigzags)."""
        def one():
            t = np.sort(rng.uniform(0.1, 0.9, self.n_via))
            base = np.c_[0.05 + 0.9 * t, 0.05 + 0.9 * t]
            return self.space.clip((base + rng.normal(0, 0.18, base.shape)).ravel())
        return one() if n is None else np.array([one() for _ in range(n)])

    def edit_handles(self, x):
        return np.asarray(x, float).reshape(-1, 2)

    def apply_edit(self, x, handles):
        return self.space.clip(np.asarray(handles, float).ravel())

    def render_plot(self, x, ax):
        from matplotlib.patches import Circle
        for cx, cy, r in self.obstacles:
            ax.add_patch(Circle((cx, cy), r, fc="#BFC7D0", ec="#8A96A3"))
        Q = self.path(x)
        ax.plot(Q[:, 0], Q[:, 1], color="#285780", lw=2.4)
        V = np.asarray(x, float).reshape(-1, 2)
        ax.plot(V[:, 0], V[:, 1], "o", color="#285780", ms=3, alpha=0.6)
        ax.plot(*self.start, "o", color="#009E73", ms=8)
        ax.plot(*self.target_point, "o", color="#D55E00", ms=8)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
