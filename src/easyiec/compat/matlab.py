"""The EASY-IEC MATLAB workflow (``popu`` structure, user function, ``ies_main``) in Python."""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.session import Budget, Session
from ..core.space import Box
from ..strategies.evolutionary import EasyIEC

__all__ = ["popu_init", "ies_main", "UserFunctionProblem", "popu_from_strategy"]


def popu_init(LB, UB, nind: int = 9, init_chrom=None, seed: int | None = None) -> dict:
    """Initialize a population structure as in the EASY-IEC help.

    ``devi = (UB-LB)/sqrt(nvar)/2`` for every individual and
    ``chrom = init_chrom + randn .* devi`` (clipped to the bounds; infinite
    bounds are replaced by ±10 standard deviations around ``init_chrom``).
    """
    LB = np.asarray(LB, float)
    UB = np.asarray(UB, float)
    nvar = LB.size
    c = np.asarray(init_chrom, float) if init_chrom is not None else np.where(np.isfinite(LB + UB), (LB + UB) / 2, 0.0)
    span = np.where(np.isfinite(UB - LB), UB - LB, 20.0)
    devi = np.tile(span / np.sqrt(nvar) / 2, (nind, 1))
    rng = np.random.default_rng(seed)
    chrom = np.clip(c + rng.standard_normal((nind, nvar)) * devi, np.where(np.isfinite(LB), LB, -np.inf),
                    np.where(np.isfinite(UB), UB, np.inf))
    return {"nvar": nvar, "nind": nind, "LB": LB, "UB": UB, "devi": devi, "chrom": chrom, "generation": 1}


class UserFunctionProblem(Problem):
    """Wrap a MATLAB-style user function ``userfun(chrom, axes)`` as a problem.

    ``userfun`` receives one chromosome and a list of ``subfigrows`` axes (the
    column of subplots of that individual) and draws on them, exactly like the
    user functions of EASY-IEC.
    """

    name = "userfun"
    title = "User-defined problem"
    domain = "user"

    def __init__(self, LB, UB, userfun, subfigrows: int = 1, names=None, goal: str | None = None):
        LB = np.asarray(LB, float)
        UB = np.asarray(UB, float)
        LB = np.where(np.isfinite(LB), LB, -1e6)
        UB = np.where(np.isfinite(UB), UB, 1e6)
        self.space = Box(LB, UB, names=names)
        self.userfun = userfun
        self.subplot_rows = subfigrows
        if goal:
            self.goal = goal

    def draw_column(self, x, axes):
        self.userfun(np.asarray(x, float), axes)

    def _image(self, x, size):
        import matplotlib.pyplot as plt

        from ..imaging import fig_to_array
        fig, axes = plt.subplots(self.subplot_rows, 1, figsize=(size / 100, size / 100), dpi=100, squeeze=False)
        self.draw_column(x, list(axes[:, 0]))
        fig.tight_layout(pad=0.2)
        return fig_to_array(fig)


def popu_from_strategy(strategy: EasyIEC, generation: int) -> dict:
    pop = strategy.population()
    chrom = np.array([p.genome for p in pop])
    devi = np.array([strategy.space.denormalize(np.clip(strategy.z(p) + p.params["sigma"], 0, 1)) - p.genome
                     for p in pop])
    return {"nvar": chrom.shape[1], "nind": chrom.shape[0], "LB": strategy.space.lower, "UB": strategy.space.upper,
            "devi": np.abs(devi), "chrom": chrom, "generation": generation}


def ies_main(popu: dict, subfigrows: int, userfun, *, evaluator=None, generations: int | None = None,
             goal: str | None = None, seed: int | None = None) -> dict:
    """Run the interactive loop on a ``popu`` structure; returns the resulting population.

    Without ``evaluator`` the blocking :class:`~easyiec.ui.MatplotlibGallery`
    is used (click once = parent, twice = offspring kept unchanged; *Stop*
    ends the loop, like the Exit button of EASY-IEC). Any evaluator (a
    simulated user, an LLM judge) can be passed instead.
    """
    from ..ui.mpl import MatplotlibGallery
    prob = UserFunctionProblem(popu["LB"], popu["UB"], userfun, subfigrows, goal=goal)
    strat = EasyIEC(pop_size=int(popu["nind"]))
    ev = evaluator or MatplotlibGallery(prob, ncols=int(popu["nind"]), subplot_rows=subfigrows)
    sess = Session(prob, strat, ev, budget=Budget(max_generations=generations or 10_000), seed=seed,
                   initial=[np.asarray(c, float) for c in popu["chrom"]])
    sess.run()
    return popu_from_strategy(strat, int(popu.get("generation", 1)) + strat.generation)
