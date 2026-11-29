"""Temperature-profile design of batch beer fermentation (EASY-IEC v2 case study).

The kinetic model of de Andrés-Toro et al. (1998) — latent, active and dead
biomass, sugar, ethanol, diacetyl and ethyl acetate with Arrhenius-type
temperature dependence — is used in the corrected form of Rodman and
Gerogiorgis (2016) as implemented in the open SMPL benchmark environment
(Quartic.ai, MIT licence): ethyl-acetate production proportional to growth and
diacetyl rate constants :math:`\\mu_{DY}=1.27672\\cdot10^{-4}`,
:math:`k_{DY}=1.13864\\cdot10^{-3}`. The temperature profile (9–16 °C,
the optimization domain of Rodman and Gerogiorgis) is piecewise linear
between knots that a person can drag in the interactive figure — the direct
manipulation of EASY-IEC v2 (Madár et al., 2005).

In this model warmer fermentation is faster and produces more ethyl acetate
up to about 14 °C; held above about 15 °C, the death of active cells stalls
the fermentation with residual sugar (a stuck fermentation), which makes the
temperature schedule a genuine trade-off.
"""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.space import Box

__all__ = ["BeerFermentation"]


class BeerFermentation(Problem):
    """Design of a fermentation temperature profile.

    Parameters
    ----------
    n_knots : int
        Knots of the piecewise-linear profile (equally spaced in time).
    horizon : float
        Batch horizon in hours.
    dt : float
        Integration step (h) of the fourth-order Runge–Kutta scheme.
    diacetyl_limit, ethyl_acetate_band : float, tuple
        Flavour specifications used by the default utility (illustrative values
        in the model's concentration units; set them for a given beer).
    """

    name = "beer"
    title = "Beer fermentation temperature profile"
    domain = "process engineering"
    goal = ("Choose the temperature profiles that finish the fermentation quickly with high ethanol, while keeping "
            "diacetyl low and ethyl acetate moderate, with a smooth, practical temperature schedule.")
    description = ("Each candidate shows a fermentation temperature profile (top) and the simulated sugar and ethanol "
                   "(middle) and diacetyl and ethyl acetate (bottom) concentrations.")
    editable = True
    objective_senses = {"ethanol": 1, "batch_time": -1, "diacetyl": -1, "ethyl_acetate": -1, "profile_variation": -1}

    def __init__(self, n_knots: int = 6, horizon: float = 150.0, dt: float = 0.25, S0: float = 130.0,
                 diacetyl_limit: float = 0.5, ethyl_acetate_band=(0.5, 1.5)):
        self.n_knots = n_knots
        self.horizon = horizon
        self.dt = dt
        self.S0 = S0
        self.diacetyl_limit = diacetyl_limit
        self.ethyl_acetate_band = tuple(ethyl_acetate_band)
        self.knot_times = np.linspace(0, horizon, n_knots)
        self.space = Box(np.full(n_knots, 9.0), np.full(n_knots, 16.0),
                         names=[f"T{k + 1}" for k in range(n_knots)], units=["°C"] * n_knots)
        self.objective_senses = dict(self.objective_senses)
        self.feature_names = ["ethanol", "batch_time", "diacetyl", "ethyl_acetate", "profile_variation"]
        self.descriptors = ((1, (0.0, 1.0)), (2, (0.0, 1.0)))
        ones = np.ones(n_knots)
        early = np.r_[np.ones(n_knots // 2), np.zeros(n_knots - n_knots // 2)]
        self.semantic_axes = {"warmer": ones, "cooler": -ones, "faster": ones * 0.7 + early * 0.3,
                              "warmer start": early, "cooler start": -early, "warmer finish": ones - early,
                              "smoother": np.zeros(n_knots)}
        self._ref = self.objectives(np.full(n_knots, 13.0))

    def presets(self):
        n = self.n_knots
        return {"isothermal 13 °C": np.full(n, 13.0), "warm start": np.linspace(15, 11, n),
                "free rise": np.linspace(10, 15, n), "industrial-like": np.r_[np.full(n - 2, 13.0), 11.0, 9.5]}

    def profile(self, x, t):
        return np.interp(t, self.knot_times, np.asarray(x, float))

    @staticmethod
    def _rhs(s, T_K, S0):
        XA, XL, XD, S, E, DY, EA = s
        kx = 0.5 * S0
        u_x0 = np.exp(108.31 - 31934.09 / T_K)
        Y_EA = np.exp(89.92 - 26589.0 / T_K)
        u_s0 = np.exp(-41.92 + 11654.64 / T_K)
        u_L = np.exp(30.72 - 9501.54 / T_K)
        u_DY, u_AB = 0.000127672, 0.00113864
        u_DT = np.exp(130.16 - 38313.0 / T_K)
        u_SD0 = np.exp(33.82 - 10033.28 / T_K)
        u_e0 = np.exp(3.27 - 1267.24 / T_K)
        k_s = np.exp(-119.63 + 34203.95 / T_K)
        u_x = u_x0 * S / (kx + E)
        u_SD = u_SD0 * 0.5 * S0 / (0.5 * S0 + E)
        u_s = u_s0 * S / (k_s + S)
        u_e = u_e0 * S / (k_s + S)
        f = 1 - E / (0.5 * S0)
        return np.array([u_x * XA - u_DT * XA + u_L * XL, -u_L * XL, -u_SD * XD + u_DT * XA, -u_s * XA,
                         f * u_e * XA, u_DY * S * XA - u_AB * DY * E, Y_EA * u_x * XA])

    def simulate(self, x):
        """Time grid and states ``[X_A, X_L, X_D, S, E, DY, EA]`` (RK4)."""
        dt = self.dt
        n = int(round(self.horizon / dt)) + 1
        t = np.linspace(0, self.horizon, n)
        T = self.profile(x, t) + 273.15
        s = np.array([0.0, 2.0, 2.0, self.S0, 0.0, 0.0, 0.0])
        out = np.zeros((n, 7))
        out[0] = s
        for k in range(n - 1):
            Tm = 0.5 * (T[k] + T[k + 1])
            k1 = self._rhs(s, T[k], self.S0)
            k2 = self._rhs(s + dt / 2 * k1, Tm, self.S0)
            k3 = self._rhs(s + dt / 2 * k2, Tm, self.S0)
            k4 = self._rhs(s + dt * k3, T[k + 1], self.S0)
            s = np.maximum(s + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4), 0.0)
            out[k + 1] = s
        return t, out, T - 273.15

    def objectives(self, x):
        t, Y, T = self.simulate(x)
        S, E, DY, EA = Y[:, 3], Y[:, 4], Y[:, 5], Y[:, 6]
        done = np.flatnonzero(S <= 0.05 * self.S0)
        batch = float(t[done[0]]) if done.size else float(self.horizon * 1.2)
        k = done[0] if done.size else -1
        return {"ethanol": float(E[k]), "batch_time": batch, "diacetyl": float(DY[k]), "ethyl_acetate": float(EA[k]),
                "profile_variation": float(np.sum(np.abs(np.diff(np.asarray(x, float)))))}

    def objectives_names(self):
        return list(self.objective_senses)

    def features(self, x):
        o = self.objectives(x)
        r = self._ref
        return np.array([np.clip(o["ethanol"] / (1.2 * r["ethanol"]), 0, 1), np.clip(o["batch_time"] / 180, 0, 1),
                         np.clip(o["diacetyl"] / (3 * self.diacetyl_limit), 0, 1),
                         np.clip(o["ethyl_acetate"] / (3 * self.ethyl_acetate_band[1]), 0, 1),
                         np.clip(o["profile_variation"] / 20, 0, 1)])

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        r = self._ref
        s = np.exp(-max(o["batch_time"] / r["batch_time"] - 0.8, 0) / 0.35)
        s *= np.clip(o["ethanol"] / r["ethanol"], 0, 1.0)
        s *= np.exp(-max(o["diacetyl"] - self.diacetyl_limit, 0) / (0.5 * self.diacetyl_limit))
        lo, hi = self.ethyl_acetate_band
        s *= np.exp(-max(o["ethyl_acetate"] - hi, lo - o["ethyl_acetate"], 0) / (0.5 * hi))
        s *= np.exp(-o["profile_variation"] / 25)
        return float(np.clip(s, 0, 1))

    # ------------------------------------------------------------------ direct manipulation
    def edit_handles(self, x):
        return np.c_[self.knot_times, np.asarray(x, float)]

    def apply_edit(self, x, handles):
        h = np.asarray(handles, float)
        return self.space.clip(h[:, 1])

    def render_plot(self, x, ax):
        t, Y, T = self.simulate(x)
        fig = ax.figure
        ax.remove()
        a1 = fig.add_axes([0.14, 0.66, 0.83, 0.3])
        a2 = fig.add_axes([0.14, 0.36, 0.83, 0.26], sharex=a1)
        a3 = fig.add_axes([0.14, 0.07, 0.83, 0.25], sharex=a1)
        a1.plot(t, T, color="#285780", lw=2.2)
        a1.plot(self.knot_times, x, "o", color="#285780", ms=3.5)
        a1.set_ylim(8.5, 16.5)
        a2.plot(t, Y[:, 3], color="#E69F00", lw=1.8, label="sugar")
        a2.plot(t, Y[:, 4], color="#009E73", lw=1.8, label="ethanol")
        a2.set_ylim(0, self.S0 * 1.05)
        a3.plot(t, Y[:, 5], color="#D55E00", lw=1.8, label="diacetyl")
        a3.plot(t, Y[:, 6], color="#CC79A7", lw=1.8, label="ethyl acetate")
        a3.axhline(self.diacetyl_limit, color="#D55E00", lw=0.7, ls=":")
        a3.set_ylim(0, max(3 * self.diacetyl_limit, 1.1 * Y[:, 5:].max()))
        for a, lab in ((a1, "T [°C]"), (a2, "sugar, ethanol"), (a3, "diacetyl, ethyl acetate")):
            a.tick_params(labelsize=6)
            for s in ("top", "right"):
                a.spines[s].set_visible(False)
            a.text(0.01, 0.85, lab, transform=a.transAxes, fontsize=6.5)
        a1.tick_params(labelbottom=False)
        a2.tick_params(labelbottom=False)

    def describe(self, x):
        o = self.objectives(x)
        prof = ", ".join(f"{v:.1f}" for v in np.asarray(x, float))
        return (f"Temperature knots every {self.knot_times[1]:.0f} h: [{prof}] °C. Batch time {o['batch_time']:.0f} h, "
                f"final ethanol {o['ethanol']:.1f} g/L, diacetyl {o['diacetyl']:.2f} (limit {self.diacetyl_limit}), "
                f"ethyl acetate {o['ethyl_acetate']:.2f} (band {self.ethyl_acetate_band[0]}–{self.ethyl_acetate_band[1]}), "
                f"profile variation {o['profile_variation']:.1f} °C.")
