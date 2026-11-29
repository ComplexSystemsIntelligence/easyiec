"""Fractal imagery: Julia sets, strange attractors, iterated function systems, fractal flames.

Fractals are the classic playground of evolutionary art: a handful of
parameters generate an enormous variety of images, the genotype–phenotype map
is strongly nonlinear, and "beauty" has no formula. All renderers are
vectorized NumPy code (no external dependencies) and produce an image in a few
tens of milliseconds at gallery resolution.
"""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.space import Box
from ..imaging import hsv_to_rgb

__all__ = ["JuliaSet", "StrangeAttractor", "IFSFractal", "FractalFlame"]


def _density_image(px, py, size, colour_val=None, hue=0.6, spread=0.4, gamma=0.6, sat=0.8, dark=True, extent=None):
    """Log-density rendering of a point cloud (optionally coloured by a per-point value in [0, 1])."""
    if extent is None:
        lo_x, hi_x = np.percentile(px, [0.5, 99.5])
        lo_y, hi_y = np.percentile(py, [0.5, 99.5])
        span = max(hi_x - lo_x, hi_y - lo_y, 1e-9) * 1.08
        cx, cy = (lo_x + hi_x) / 2, (lo_y + hi_y) / 2
        extent = (cx - span / 2, cx + span / 2, cy - span / 2, cy + span / 2)
    x0, x1, y0, y1 = extent
    ix = ((px - x0) / (x1 - x0) * size).astype(int)
    iy = ((y1 - py) / (y1 - y0) * size).astype(int)
    ok = (ix >= 0) & (ix < size) & (iy >= 0) & (iy < size)
    flat = iy[ok] * size + ix[ok]
    cnt = np.bincount(flat, minlength=size * size).astype(float)
    if colour_val is not None:
        csum = np.bincount(flat, weights=colour_val[ok], minlength=size * size)
        cavg = np.where(cnt > 0, csum / np.maximum(cnt, 1), 0.0)
    else:
        cavg = None
    a = np.log1p(cnt) / np.log1p(cnt.max() if cnt.max() > 0 else 1.0)
    a = a ** gamma
    h = hue + spread * (cavg if cavg is not None else a)
    rgb = hsv_to_rgb(h, sat * np.ones_like(a), np.minimum(1.0, a * 1.15))
    if not dark:
        rgb = 1 - (1 - rgb) * a[:, None]
        rgb = np.where(cnt[:, None] > 0, rgb, 1.0)
    return (rgb.reshape(size, size, 3) * 255).astype(np.uint8)


class JuliaSet(Problem):
    """Filled Julia sets :math:`z\\mapsto z^2+c` with smooth escape-time colouring.

    The constant :math:`c=r e^{i\\theta}` is parameterized in polar form; radii
    between 0.62 and 0.82 lie near the boundary of the Mandelbrot set, where
    the connected, intricate Julia sets live.
    """

    name = "julia"
    title = "Julia set"
    domain = "generative art"
    goal = "Choose the most beautiful, intricate and harmoniously coloured fractals."
    description = "Each candidate is a coloured Julia set fractal image."
    semantic_axes = {
        "zoom": np.r_[0, 0, 1, 0, 0, 0, 0, 0, 0, 0], "closer": np.r_[0, 0, 1, 0, 0, 0, 0, 0, 0, 0],
        "colorful": np.r_[0, 0, 0, 0, 0, 0, 1, 1, 0, 0], "colourful": np.r_[0, 0, 0, 0, 0, 0, 1, 1, 0, 0],
        "brighter": np.r_[0, 0, 0, 0, 0, 0, 0, 0, -1, 0.5], "darker": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 1, -0.5],
        "more detail": np.r_[0.6, 0, 0.3, 0, 0, 0, 0, 0, 0, 0], "smoother": np.r_[-0.6, 0, 0, 0, 0, 0, 0, -0.5, 0, 0],
        "more saturated": np.r_[0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
    }

    def __init__(self, max_iter: int = 150):
        self.max_iter = max_iter
        self.space = Box([0.62, 0.0, 0.7, -0.6, -0.6, 0.0, 0.3, 0.3, 0.3, 0.0],
                         [0.82, 2 * np.pi, 2.5, 0.6, 0.6, 1.0, 3.0, 1.0, 1.6, 1.0],
                         names=["radius", "angle", "zoom", "center_x", "center_y", "hue", "hue_cycles",
                                "saturation", "gamma", "interior"],
                         log=[False, False, True, False, False, False, True, False, True, False])
        self.descriptors = ((6, (0.2, 0.9)), (2, (0.0, 0.8)))

    def presets(self):
        return {"dendrite": np.array([0.7885, np.pi / 2 + 0.02, 1.0, 0, 0, 0.6, 1.2, 0.8, 0.6, 0.1]),
                "rabbit": np.array([0.7449, 2.0 + 0.1, 1.1, 0, 0, 0.05, 1.5, 0.9, 0.7, 0.0]),
                "spiral": np.array([0.7885, 2.6, 1.3, 0.1, 0.0, 0.35, 2.0, 0.7, 0.5, 0.3])}

    def _image(self, x, size):
        p = self.space.decode(x)
        c = p["radius"] * np.exp(1j * p["angle"])
        s = 1.6 / p["zoom"]
        xs = np.linspace(-s, s, size) + p["center_x"]
        ys = np.linspace(s, -s, size) + p["center_y"]
        Z = xs[None, :] + 1j * ys[:, None]
        nu = np.zeros(Z.shape)
        alive = np.ones(Z.shape, bool)
        z = Z.copy()
        for n in range(self.max_iter):
            z[alive] = z[alive] ** 2 + c
            esc = alive & (np.abs(z) > 4.0)
            if esc.any():
                nu[esc] = n + 1 - np.log(np.log(np.abs(z[esc]))) / np.log(2)
                alive &= ~esc
            if not alive.any():
                break
        t = np.clip(nu / self.max_iter, 0, 1) ** p["gamma"]
        h = p["hue"] + p["hue_cycles"] * t
        v = np.clip(t * 1.6, 0, 1)
        rgb = hsv_to_rgb(h, p["saturation"], v)
        inside = hsv_to_rgb(p["hue"] + 0.5, p["saturation"] * 0.6, p["interior"] * 0.55)
        rgb[alive] = inside
        return (rgb * 255).astype(np.uint8)


class StrangeAttractor(Problem):
    """Clifford and Peter de Jong attractors rendered as log-density images.

    Clifford: :math:`x'=\\sin(ay)+c\\cos(ax)`, :math:`y'=\\sin(bx)+d\\cos(by)`;
    de Jong: :math:`x'=\\sin(ay)-\\cos(bx)`, :math:`y'=\\sin(cx)-\\cos(dy)`.
    """

    name = "attractor"
    title = "Strange attractor"
    domain = "generative art"
    goal = "Choose the most elegant, flowing and balanced attractor images."
    description = "Each candidate is a density image of a two-dimensional chaotic attractor."
    semantic_axes = {
        "brighter": np.r_[0, 0, 0, 0, 0, 0, 0, -1, 0, 0], "softer": np.r_[0, 0, 0, 0, 0, 0, 0, -1, 0, 0],
        "more colorful": np.r_[0, 0, 0, 0, 0, 0, 1, 0, 0, 1], "more colourful": np.r_[0, 0, 0, 0, 0, 0, 1, 0, 0, 1],
        "more contrast": np.r_[0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
    }

    def __init__(self, n_points: int = 4000, n_iter: int = 70):
        self.n_points = n_points
        self.n_iter = n_iter
        self.space = Box([-2.5, -2.5, -2.5, -2.5, 0, 0, 0.0, 0.3, 0, 0.3], [2.5, 2.5, 2.5, 2.5, 2, 1, 0.8, 1.2, 2, 1.0],
                         names=["a", "b", "c", "d", "family", "hue", "hue_spread", "gamma", "background", "saturation"],
                         kinds=["real"] * 4 + ["cat", "real", "real", "real", "cat", "real"],
                         categories={4: ["clifford", "dejong"], 8: ["dark", "light"]})
        self.descriptors = ((10, (0.1, 0.9)), (2, (0.0, 0.8)))

    def presets(self):
        return {"clifford": np.array([-1.4, 1.6, 1.0, 0.7, 0.5, 0.55, 0.35, 0.6, 0.5, 0.8]),
                "dejong": np.array([1.4, -2.3, 2.4, -2.1, 1.5, 0.08, 0.3, 0.6, 0.5, 0.8])}

    def points(self, x, seed: int = 0):
        p = self.space.decode(x)
        rng = np.random.default_rng(seed)
        X = rng.uniform(-0.1, 0.1, self.n_points)
        Y = rng.uniform(-0.1, 0.1, self.n_points)
        a, b, c, d = p["a"], p["b"], p["c"], p["d"]
        xs, ys, vs = [], [], []
        for k in range(self.n_iter):
            if p["family"] == 0:
                Xn = np.sin(a * Y) + c * np.cos(a * X)
                Yn = np.sin(b * X) + d * np.cos(b * Y)
            else:
                Xn = np.sin(a * Y) - np.cos(b * X)
                Yn = np.sin(c * X) - np.cos(d * Y)
            if k >= 10:
                xs.append(Xn)
                ys.append(Yn)
                vs.append(np.hypot(Xn - X, Yn - Y))
            X, Y = Xn, Yn
        v = np.concatenate(vs)
        return np.concatenate(xs), np.concatenate(ys), v / (v.max() + 1e-12)

    def _image(self, x, size):
        p = self.space.decode(x)
        px, py, v = self.points(x)
        return _density_image(px, py, size, v, hue=p["hue"], spread=p["hue_spread"], gamma=p["gamma"],
                              sat=p["saturation"], dark=p["background"] == 0)


class IFSFractal(Problem):
    """Iterated function systems (Hutchinson, 1981; Barnsley, 1988) drawn by the chaos game.

    Four affine maps :math:`w_i(\\mathbf v)=A_i\\mathbf v+\\mathbf t_i`; linear
    parts are rescaled to a spectral norm of at most 0.92 to keep the system
    contractive, and maps are chosen with probability proportional to
    :math:`|\\det A_i|`. Points are coloured by the map that produced them.
    """

    name = "ifs"
    title = "Iterated function system"
    domain = "generative art"
    goal = "Choose the fractals that look most like natural, organic forms (leaves, ferns, trees)."
    description = "Each candidate is a point fractal of an iterated function system, coloured by map."
    n_maps = 4

    def __init__(self, n_points: int = 3000, n_iter: int = 45):
        self.n_points = n_points
        self.n_iter = n_iter
        lo, hi, names = [], [], []
        for i in range(self.n_maps):
            lo += [-1, -1, -1, -1, -2, -2]
            hi += [1, 1, 1, 1, 2, 2]
            names += [f"m{i + 1}_{c}" for c in "abcdef"]
        lo += [0, 0.0, 0.3]
        hi += [1, 1.0, 1.2]
        names += ["hue", "hue_spread", "gamma"]
        self.space = Box(lo, hi, names=names)
        self.descriptors = ((10, (0.0, 0.6)), (8, (0.3, 1.0)))

    def presets(self):
        fern = [0, 0, 0, 0.16, 0, 0, 0.85, 0.04, -0.04, 0.85, 0, 1.6, 0.2, -0.26, 0.23, 0.22, 0, 1.6,
                -0.15, 0.28, 0.26, 0.24, 0, 0.44, 0.3, 0.15, 0.6]
        return {"fern": np.array(fern, float)}

    def _maps(self, x):
        x = np.asarray(x, float)
        A, T, P = [], [], []
        for i in range(self.n_maps):
            a, b, c, d, e, f = x[6 * i: 6 * i + 6]
            M = np.array([[a, b], [c, d]])
            s = np.linalg.norm(M, 2)
            if s > 0.92:
                M = M * 0.92 / s
            A.append(M)
            T.append([e, f])
            P.append(max(abs(np.linalg.det(M)), 0.01))
        P = np.array(P) / np.sum(P)
        return np.array(A), np.array(T), P

    def _image(self, x, size):
        A, T, P = self._maps(x)
        rng = np.random.default_rng(0)
        V = rng.uniform(-0.5, 0.5, (self.n_points, 2))
        xs, ys, cs = [], [], []
        for k in range(self.n_iter):
            m = rng.choice(self.n_maps, size=self.n_points, p=P)
            V = np.einsum("nij,nj->ni", A[m], V) + T[m]
            if k >= 8:
                xs.append(V[:, 0])
                ys.append(V[:, 1])
                cs.append(m / (self.n_maps - 1))
        x = np.asarray(x, float)
        return _density_image(np.concatenate(xs), np.concatenate(ys), size, np.concatenate(cs), hue=x[-3],
                              spread=x[-2], gamma=x[-1], sat=0.75, dark=False)


_VARIATIONS = ["linear", "sinusoidal", "spherical", "swirl", "horseshoe", "polar"]


def _variation(k, X, Y):
    r2 = X * X + Y * Y + 1e-9
    r = np.sqrt(r2)
    if k == 0:
        return X, Y
    if k == 1:
        return np.sin(X), np.sin(Y)
    if k == 2:
        return X / r2, Y / r2
    if k == 3:
        s, c = np.sin(r2), np.cos(r2)
        return X * s - Y * c, X * c + Y * s
    if k == 4:
        return (X - Y) * (X + Y) / r, 2 * X * Y / r
    th = np.arctan2(X, Y)
    return th / np.pi, r - 1


class FractalFlame(Problem):
    """Fractal flames (Draves and Reckase, 2008): nonlinear IFS with log-density colouring.

    Three transforms, each an affine map followed by a weighted blend of six
    variations (linear, sinusoidal, spherical, swirl, horseshoe, polar) and a
    colour coordinate; optional rotational symmetry. The point histogram is
    shown in log scale with gamma correction, which gives flames their
    characteristic luminous look.
    """

    name = "flame"
    title = "Fractal flame"
    domain = "generative art"
    goal = "Choose the most luminous, graceful and striking flame images."
    description = "Each candidate is a fractal flame: glowing filaments on a dark background."
    n_transforms = 3

    def __init__(self, n_points: int = 2500, n_iter: int = 60):
        self.n_points = n_points
        self.n_iter = n_iter
        lo, hi, names = [], [], []
        for i in range(self.n_transforms):
            lo += [-1.2] * 6 + [0.0] * len(_VARIATIONS) + [0.0]
            hi += [1.2] * 6 + [1.0] * len(_VARIATIONS) + [1.0]
            names += [f"t{i + 1}_{c}" for c in "abcdef"] + [f"t{i + 1}_{v}" for v in _VARIATIONS] + [f"t{i + 1}_colour"]
        lo += [0, 0.1, 0.25, 0.6, 1]
        hi += [1, 1.0, 1.0, 1.6, 5]
        names += ["hue", "hue_spread", "gamma", "brightness", "symmetry"]
        kinds = ["real"] * (len(names) - 1) + ["cat"]
        self.space = Box(lo, hi, names=names, kinds=kinds, categories={len(names) - 1: ["1", "2", "3", "4"]})
        self.semantic_axes = {}
        g = len(names)
        e = np.zeros(g)
        e[g - 3] = -1
        e[g - 2] = 1
        self.semantic_axes["brighter"] = e
        e2 = np.zeros(g)
        e2[g - 1] = 1
        self.semantic_axes["more symmetric"] = e2
        e3 = np.zeros(g)
        e3[g - 4] = 1
        self.semantic_axes["more colorful"] = e3
        self.semantic_axes["more colourful"] = e3

    def _image(self, x, size):
        x = np.asarray(x, float)
        p = self.space.decode(x)
        nt, nv = self.n_transforms, len(_VARIATIONS)
        stride = 6 + nv + 1
        rng = np.random.default_rng(1)
        X = rng.uniform(-1, 1, self.n_points)
        Y = rng.uniform(-1, 1, self.n_points)
        C = rng.random(self.n_points)
        sym = int(p["symmetry"]) + 1
        xs, ys, cs = [], [], []
        for k in range(self.n_iter):
            t = rng.integers(0, nt, self.n_points)
            Xn = np.zeros_like(X)
            Yn = np.zeros_like(Y)
            Cn = np.zeros_like(C)
            for i in range(nt):
                m = t == i
                if not m.any():
                    continue
                g = x[i * stride:(i + 1) * stride]
                a, b, c, d, e, f = g[:6]
                w = g[6:6 + nv]
                w = w / w.sum() if w.sum() > 1e-6 else np.eye(nv)[0]
                u = a * X[m] + b * Y[m] + c
                v = d * X[m] + e * Y[m] + f
                ox = np.zeros_like(u)
                oy = np.zeros_like(v)
                for j in range(nv):
                    if w[j] > 1e-3:
                        vx, vy = _variation(j, u, v)
                        ox += w[j] * vx
                        oy += w[j] * vy
                Xn[m], Yn[m] = ox, oy
                Cn[m] = 0.5 * (C[m] + g[-1])
            if sym > 1:
                ang = 2 * np.pi * rng.integers(0, sym, self.n_points) / sym
                ca, sa = np.cos(ang), np.sin(ang)
                Xn, Yn = ca * Xn - sa * Yn, sa * Xn + ca * Yn
            bad = ~np.isfinite(Xn) | ~np.isfinite(Yn) | (np.abs(Xn) > 1e3) | (np.abs(Yn) > 1e3)
            Xn[bad] = rng.uniform(-1, 1, bad.sum())
            Yn[bad] = rng.uniform(-1, 1, bad.sum())
            X, Y, C = Xn, Yn, Cn
            if k >= 12:
                xs.append(X)
                ys.append(Y)
                cs.append(C)
        img = _density_image(np.concatenate(xs), np.concatenate(ys), size, np.concatenate(cs), hue=p["hue"],
                             spread=p["hue_spread"], gamma=p["gamma"], sat=0.85, dark=True)
        return np.clip(img.astype(float) * p["brightness"], 0, 255).astype(np.uint8)
