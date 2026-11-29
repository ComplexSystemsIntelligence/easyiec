"""Generative forms: biomorphs, L-system plants, CPPN images, superformula shapes,
harmonographs and cellular automata."""

from __future__ import annotations

import numpy as np

from ..core.problem import Problem
from ..core.space import Box
from ..imaging import hsv_to_rgb

__all__ = ["Biomorph", "LSystemPlant", "CPPNArt", "SuperShape", "Harmonograph", "CellularAutomaton"]


def _canvas(size, bg=(255, 255, 255), ss=2):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (size * ss, size * ss), bg)
    return im, ImageDraw.Draw(im), ss


def _finish(im, size):
    from PIL import Image
    return np.asarray(im.resize((size, size), Image.LANCZOS))


def _fit(segs, size, ss, margin=0.08):
    """Scale and offsets so that ``(off[0] + s*x, off[1] - s*y)`` fits the canvas (y up)."""
    P = np.array(segs, float).reshape(-1, 2)
    lo, hi = P.min(0), P.max(0)
    span = max(hi[0] - lo[0], hi[1] - lo[1], 1e-9)
    s = size * ss * (1 - 2 * margin) / span
    c = size * ss / 2
    off = np.array([c - s * (lo[0] + hi[0]) / 2, c + s * (lo[1] + hi[1]) / 2])
    return s, off


def _rgb(h, s, v):
    c = hsv_to_rgb(h, s, v)
    return tuple(int(255 * t) for t in c)


class Biomorph(Problem):
    """Dawkins's biomorphs (*The Blind Watchmaker*, 1986).

    Eight genes set the horizontal and vertical extents of the eight branch
    directions, the ninth the recursion depth; the drawing is a recursive,
    bilaterally symmetric binary tree. The implementation follows the widely
    used reconstruction of Dawkins's program (``dx = [-g2, -g1, 0, g1, g2, g3,
    0, -g3]``, ``dy = [g6, g5, g4, g5, g6, g7, g8, g7]``) and adds two colour
    genes.
    """

    name = "biomorph"
    title = "Biomorph"
    domain = "artificial life"
    goal = "Breed biomorphs that look like insects or other living creatures."
    description = "Each candidate is a symmetric branching line drawing (a Dawkins biomorph)."

    def __init__(self):
        self.space = Box([-9] * 8 + [2, 0, 0.5], [9] * 8 + [8, 1, 4],
                         names=[f"g{i}" for i in range(1, 9)] + ["depth", "hue", "line_width"],
                         kinds=["int"] * 9 + ["real", "real"])
        self.descriptors = ((10, (0.0, 0.6)), (7, (0.0, 0.5)))
        self.semantic_axes = {"bigger": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
                              "simpler": np.r_[0, 0, 0, 0, 0, 0, 0, 0, -1, 0, 0],
                              "bolder": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                              "wider": np.r_[1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                              "taller": np.r_[0, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0]}

    def segments(self, x):
        p = self.space.decode(x)
        g = [p[f"g{i}"] for i in range(1, 9)]
        dx = [-g[1], -g[0], 0, g[0], g[1], g[2], 0, -g[2]]
        dy = [g[5], g[4], g[3], g[4], g[5], g[6], g[7], g[6]]
        segs = []

        def tree(x0, y0, length, d):
            d %= 8
            x1, y1 = x0 + length * dx[d], y0 + length * dy[d]
            segs.append((x0, y0, x1, y1, length))
            if length > 1:
                tree(x1, y1, length - 1, d - 1)
                tree(x1, y1, length - 1, d + 1)

        tree(0, 0, p["depth"], 2)
        return segs, p

    def _image(self, x, size):
        segs, p = self.segments(x)
        im, dr, ss = _canvas(size)
        pts = [(s[0], s[1], s[2], s[3]) for s in segs]
        sc, off = _fit(pts + [(0, 0, 0, 0)], size, ss)
        depth = p["depth"]
        for x0, y0, x1, y1, L in segs:
            col = _rgb(p["hue"] + 0.15 * (1 - L / depth), 0.7, 0.35 + 0.4 * (1 - L / depth))
            a = (off[0] + sc * x0, off[1] - sc * y0)
            b = (off[0] + sc * x1, off[1] - sc * y1)
            dr.line([a, b], fill=col, width=max(1, int(p["line_width"] * ss * (0.6 + 0.4 * L / depth))))
        return _finish(im, size)


_LSYSTEMS = [
    ("F", {"F": "F[+F]F[-F]F"}, 25.7, 5),
    ("F", {"F": "F[+F]F[-F][F]"}, 20.0, 5),
    ("F", {"F": "FF-[-F+F+F]+[+F-F-F]"}, 22.5, 4),
    ("X", {"X": "F[+X]F[-X]+X", "F": "FF"}, 20.0, 7),
    ("X", {"X": "F[+X][-X]FX", "F": "FF"}, 25.7, 7),
    ("X", {"X": "F-[[X]+X]+F[+FX]-X", "F": "FF"}, 22.5, 5),
]


class LSystemPlant(Problem):
    """Bracketed L-system plants (Prusinkiewicz and Lindenmayer, 1990, Fig. 1.24).

    Six classic grammars; the genes choose the grammar and modulate the
    branching angle (separately to the left and to the right), the number of
    rewriting steps, the shortening of segments with branch depth, the initial
    tilt, colours, thickness and leaves.
    """

    name = "lsystem"
    title = "L-system plant"
    domain = "artificial life"
    goal = "Choose the most natural-looking, graceful plants."
    description = "Each candidate is a plant drawn by a bracketed L-system turtle."

    def __init__(self, max_chars: int = 60000):
        self.max_chars = max_chars
        self.space = Box([0, 0, 0.6, 0.7, 0.6, -20, 0.0, 0.15, 0.6, 0.0],
                         [6, 1, 1.5, 1.3, 1.0, 20, 0.2, 0.45, 3.0, 1.0],
                         names=["grammar", "depth", "angle_scale", "asymmetry", "length_decay", "tilt",
                                "trunk_hue", "leaf_hue", "thickness", "leaves"],
                         kinds=["cat", "real", "real", "real", "real", "real", "real", "real", "real", "real"],
                         categories={0: [f"fig1.24{c}" for c in "abcdef"]})
        self.semantic_axes = {"denser": np.r_[0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
                              "bushier": np.r_[0, 0.6, 0.5, 0, 0, 0, 0, 0, 0, 0.3],
                              "more upright": np.r_[0, 0, -1, 0, 0, 0, 0, 0, 0, 0],
                              "greener": np.r_[0, 0, 0, 0, 0, 0, 0, 1, 0, 0],
                              "more leaves": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
                              "thicker": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 1, 0]}

    def string(self, x):
        p = self.space.decode(x)
        axiom, rules, delta, n = _LSYSTEMS[p["grammar"]]
        iters = max(2, int(round(n - 2 + p["depth"] * 2)))
        s = axiom
        for _ in range(iters):
            s2 = "".join(rules.get(c, c) for c in s)
            if len(s2) > self.max_chars:
                break
            s = s2
        return s, delta, p

    def segments(self, x):
        s, delta, p = self.string(x)
        a_l = np.deg2rad(delta * p["angle_scale"] * p["asymmetry"])
        a_r = np.deg2rad(delta * p["angle_scale"] / p["asymmetry"])
        pos = np.array([0.0, 0.0])
        ang = np.pi / 2 + np.deg2rad(p["tilt"])
        stack, segs, leaves = [], [], []
        depth = 0
        L = 1.0
        for c in s:
            if c == "F":
                step = L * p["length_decay"] ** depth
                new = pos + step * np.array([np.cos(ang), np.sin(ang)])
                segs.append((pos[0], pos[1], new[0], new[1], depth))
                pos = new
            elif c == "+":
                ang += a_l
            elif c == "-":
                ang -= a_r
            elif c == "[":
                stack.append((pos.copy(), ang, depth))
                depth += 1
            elif c == "]":
                leaves.append((pos[0], pos[1], depth))
                pos, ang, depth = stack.pop()
        return segs, leaves, p

    def _image(self, x, size):
        segs, leaves, p = self.segments(x)
        im, dr, ss = _canvas(size, (250, 248, 240))
        if not segs:
            return _finish(im, size)
        sc, off = _fit([s[:4] for s in segs], size, ss)
        maxd = max(s[4] for s in segs) + 1
        for x0, y0, x1, y1, dd in segs:
            t = dd / maxd
            col = _rgb(p["trunk_hue"] + (p["leaf_hue"] - p["trunk_hue"]) * t, 0.55 + 0.3 * t, 0.35 + 0.35 * t)
            w = max(1, int(ss * p["thickness"] * (1 - 0.8 * t)))
            dr.line([(off[0] + sc * x0, off[1] - sc * y0), (off[0] + sc * x1, off[1] - sc * y1)], fill=col, width=w)
        if p["leaves"] > 0.05:
            r = ss * (1 + 3 * p["leaves"])
            col = _rgb(p["leaf_hue"], 0.7, 0.75)
            for lx, ly, _d in leaves[:: max(1, len(leaves) // 400)]:
                cx, cy = off[0] + sc * lx, off[1] - sc * ly
                dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
        return _finish(im, size)


_ACTS = [np.sin, np.cos, lambda v: np.exp(-v * v), np.tanh, lambda v: 1 / (1 + np.exp(-v)), np.abs,
         lambda v: np.clip(v * v, 0, 4) - 1, lambda v: np.tanh(4 * v)]
_ACT_NAMES = ["sin", "cos", "gauss", "tanh", "sigmoid", "abs", "square", "step"]


class CPPNArt(Problem):
    """Images from compositional pattern-producing networks (Stanley, 2007), as in Picbreeder.

    A fixed-topology CPPN maps pixel coordinates (``x``, ``y``, radius, bias and
    an optional angular input :math:`\\sin k\\theta` for ``k``-fold symmetry)
    through two hidden layers of six nodes with evolvable activation functions
    (sine, cosine, Gaussian, tanh, sigmoid, abs, square, step) to HSV colour.
    Picbreeder (Secretan et al., 2011) evolved the topology with NEAT; the
    fixed topology here keeps the genome real-valued, so every strategy of the
    toolbox (including CMA-ES on ~100 genes) applies.
    """

    name = "cppn"
    title = "CPPN image"
    domain = "generative art"
    goal = "Choose the images you find most interesting and visually appealing."
    description = "Each candidate is an abstract image generated by a compositional pattern-producing network."
    n_in, n_h1, n_h2, n_out = 5, 6, 6, 3

    def __init__(self):
        n1 = self.n_in * self.n_h1
        n2 = self.n_h1 * self.n_h2
        n3 = self.n_h2 * self.n_out
        nact = self.n_h1 + self.n_h2
        lo = [-3.0] * (n1 + n2 + n3) + [0] * nact + [0, 0.5, 0.0]
        hi = [3.0] * (n1 + n2 + n3) + [len(_ACTS)] * nact + [6, 3.0, 1.0]
        names = [f"w1_{i}" for i in range(n1)] + [f"w2_{i}" for i in range(n2)] + [f"w3_{i}" for i in range(n3)] + \
                [f"act_{i}" for i in range(nact)] + ["symmetry", "zoom", "hue_shift"]
        kinds = ["real"] * (n1 + n2 + n3) + ["cat"] * nact + ["cat", "real", "real"]
        cats = {n1 + n2 + n3 + k: _ACT_NAMES for k in range(nact)}
        cats[len(names) - 3] = ["none", "2", "3", "4", "5", "6"]
        log = [False] * (len(names) - 2) + [True, False]
        self.space = Box(lo, hi, names=names, kinds=kinds, categories=cats, log=log)
        self._n = (n1, n2, n3, nact)
        self.descriptors = ((8, (0.3, 1.0)), (2, (0.0, 0.8)))
        g = len(names)
        z = np.zeros(g)
        z[g - 2] = 1
        e = np.zeros(g)
        e[g - 3] = 1
        self.semantic_axes = {"zoom out": z, "more pattern": z, "more symmetric": e, "less symmetric": -e}

    def _image(self, x, size):
        x = np.asarray(x, float)
        p = self.space.decode(x)
        n1, n2, n3, nact = self._n
        W1 = x[:n1].reshape(self.n_in, self.n_h1)
        W2 = x[n1:n1 + n2].reshape(self.n_h1, self.n_h2)
        W3 = x[n1 + n2:n1 + n2 + n3].reshape(self.n_h2, self.n_out)
        acts = [p[f"act_{k}"] for k in range(nact)]
        k = [0, 2, 3, 4, 5, 6][p["symmetry"]]
        s = p["zoom"]
        g = np.linspace(-s, s, size)
        X, Y = np.meshgrid(g, -g)
        R = np.sqrt(X ** 2 + Y ** 2)
        A = np.sin(k * np.arctan2(Y, X)) if k else np.zeros_like(X)
        inp = np.stack([X, Y, R, np.ones_like(X), A], -1).reshape(-1, self.n_in)
        h = inp @ W1
        h = np.stack([_ACTS[acts[j]](h[:, j]) for j in range(self.n_h1)], -1)
        h2 = h @ W2
        h2 = np.stack([_ACTS[acts[self.n_h1 + j]](h2[:, j]) for j in range(self.n_h2)], -1)
        o = 1 / (1 + np.exp(-(h2 @ W3)))
        rgb = hsv_to_rgb(o[:, 0] + p["hue_shift"], 0.25 + 0.75 * o[:, 1], 0.15 + 0.85 * o[:, 2])
        return (rgb.reshape(size, size, 3) * 255).astype(np.uint8)


class SuperShape(Problem):
    """Nested superformula shapes (Gielis, 2003).

    :math:`r(\\varphi)=\\big(|\\cos(m\\varphi/4)/a|^{n_2}+|\\sin(m\\varphi/4)/b|^{n_3}\\big)^{-1/n_1}`;
    stars, flowers, polygons and rounded forms from one formula. Layers of
    shrinking, rotating, hue-shifting copies give logo-like designs.
    """

    name = "supershape"
    title = "Superformula design"
    domain = "graphic design"
    goal = "Choose the shapes that would make the best logo: simple, balanced and memorable."
    description = "Each candidate is a layered superformula shape (a possible logo mark)."

    def __init__(self):
        self.space = Box([1, 0.2, 0.2, 0.2, 0.6, 0.6, 0, 1, 0.5, 0, -0.3, 0.3, 0.0],
                         [16, 10, 10, 10, 1.4, 1.4, 2 * np.pi, 6, 0.95, 1, 0.3, 1.0, 1.0],
                         names=["m", "n1", "n2", "n3", "a", "b", "rotation", "layers", "layer_scale", "hue", "hue_step",
                                "fill", "twist"],
                         kinds=["int", "real", "real", "real", "real", "real", "real", "int", "real", "real", "real",
                                "real", "real"],
                         log=[False, True, True, True] + [False] * 9)
        self.semantic_axes = {"simpler": np.r_[-1, 0, 0, 0, 0, 0, 0, -1, 0, 0, 0, 0, 0],
                              "more layers": np.r_[0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0],
                              "rounder": np.r_[0, 1, -0.5, -0.5, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                              "spikier": np.r_[0, -1, 0.5, 0.5, 0, 0, 0, 0, 0, 0, 0, 0, 0],
                              "more colorful": np.r_[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0]}
        self.descriptors = ((10, (0.0, 0.7)), (8, (0.3, 1.0)))

    def radius(self, x, phi):
        p = self.space.decode(x)
        m = p["m"]
        t1 = np.abs(np.cos(m * phi / 4) / p["a"]) ** p["n2"]
        t2 = np.abs(np.sin(m * phi / 4) / p["b"]) ** p["n3"]
        r = (t1 + t2 + 1e-12) ** (-1 / p["n1"])
        return r / np.max(r)

    def _image(self, x, size):
        p = self.space.decode(x)
        im, dr, ss = _canvas(size)
        phi = np.linspace(0, 2 * np.pi, 720)
        r = self.radius(x, phi)
        c = size * ss / 2
        R = size * ss * 0.44
        for k in range(p["layers"]):
            sc = p["layer_scale"] ** k
            rot = p["rotation"] + k * p["twist"]
            xs = c + R * sc * r * np.cos(phi + rot)
            ys = c - R * sc * r * np.sin(phi + rot)
            col = _rgb(p["hue"] + k * p["hue_step"], 0.65, 0.35 + 0.55 * p["fill"] * (k + 1) / p["layers"])
            dr.polygon(list(zip(xs, ys)), fill=col, outline=_rgb(p["hue"] + k * p["hue_step"], 0.8, 0.25))
        return _finish(im, size)


class Harmonograph(Problem):
    """Harmonograph drawings: two damped pendulums per axis.

    :math:`x(t)=\\big[(1-m_x)\\sin(f_1t+p_1)+m_x\\sin(f_2t+p_2)\\big]e^{-dt}`, and the
    same for :math:`y` with the third and fourth pendulum. Frequencies are small
    integers plus a common detuning, which produces the classical slowly
    precessing rosettes. Harmonograph-like generators are a current test bed for
    VLM aesthetic judges (Krol and McCormack, 2026).
    """

    name = "harmonograph"
    title = "Harmonograph"
    domain = "generative art"
    goal = "Choose the most graceful and harmonious line drawings."
    description = "Each candidate is a harmonograph line drawing traced by damped pendulums."

    def __init__(self, n_points: int = 5000):
        self.n_points = n_points
        self.space = Box([1, 1, 1, 1, -0.03, 0, 0, 0, 0, 0.003, 0.0, 0.0, 0, 0.0, 0.5, 0],
                         [4, 4, 4, 4, 0.03, 2 * np.pi, 2 * np.pi, 2 * np.pi, 2 * np.pi, 0.03, 1, 1, 1, 0.8, 3, 2],
                         names=["n1", "n2", "n3", "n4", "detune", "p1", "p2", "p3", "p4", "damping", "mix_x", "mix_y",
                                "hue", "hue_span", "line_width", "background"],
                         kinds=["int"] * 4 + ["real"] * 11 + ["cat"], log=[False] * 9 + [True] + [False] * 6,
                         categories={15: ["light", "dark"]})
        e = lambda i, v=1.0: np.eye(16)[i] * v  # noqa: E731
        self.semantic_axes = {"denser": e(9, -1), "simpler": e(9) - 0.5 * e(10) - 0.5 * e(11), "bolder": e(14),
                              "more colorful": e(13), "more colourful": e(13)}

    def curve(self, x):
        p = self.space.decode(x)
        t = np.linspace(0, 120, self.n_points)
        e = np.exp(-p["damping"] * t)
        f1, f2, f3, f4 = p["n1"], p["n2"] + p["detune"], p["n3"], p["n4"] - p["detune"]
        X = ((1 - p["mix_x"]) * np.sin(f1 * t + p["p1"]) + p["mix_x"] * np.sin(f2 * t + p["p2"])) * e
        Y = ((1 - p["mix_y"]) * np.sin(f3 * t + p["p3"]) + p["mix_y"] * np.sin(f4 * t + p["p4"])) * e
        return X, Y, p

    def _image(self, x, size):
        X, Y, p = self.curve(x)
        dark = p["background"] == 1
        im, dr, ss = _canvas(size, (12, 18, 28) if dark else (250, 250, 247))
        sc, off = _fit(np.c_[X, Y], size, ss)
        P = np.c_[off[0] + sc * X, off[1] - sc * Y]
        n = len(P)
        w = max(1, int(p["line_width"] * ss))
        step = 25
        for k in range(0, n - 1, step):
            col = _rgb(p["hue"] + p["hue_span"] * k / n, 0.75, 0.9 if dark else 0.55)
            dr.line([tuple(q) for q in P[k:k + step + 1]], fill=col, width=w)
        return _finish(im, size)


class CellularAutomaton(Problem):
    """One-dimensional, three-state totalistic cellular automata (Wolfram, 1984) as space–time images.

    The rule assigns the next state (0, 1, 2) to each neighbourhood sum 0..6
    of a radius-1 neighbourhood; seven categorical genes encode the 2187
    possible rules, plus the initial density and the three state colours.
    Rules range from frozen and periodic to chaotic and complex (class 4)
    behaviour, which people recognize instantly as "interesting".
    """

    name = "automaton"
    title = "Cellular automaton"
    domain = "complex systems"
    goal = "Choose the automata with the most complex, interesting structures (neither frozen nor pure noise)."
    description = "Each candidate is the space-time diagram of a one-dimensional cellular automaton (time runs down)."

    def __init__(self, width: int = 160, steps: int = 160):
        self.width = width
        self.steps = steps
        self.space = Box([0] * 7 + [0.0, 0, 0, 0], [3] * 7 + [1.0, 1, 1, 1],
                         names=[f"sum{i}" for i in range(7)] + ["density", "hue0", "hue1", "hue2"],
                         kinds=["cat"] * 7 + ["real"] * 4, categories={i: ["0", "1", "2"] for i in range(7)})
        self.descriptors = ((11, (0.0, 0.8)), (6, (0.0, 1.0)))

    def run_ca(self, x, seed: int = 0):
        p = self.space.decode(x)
        rule = np.array([p[f"sum{i}"] for i in range(7)])
        rng = np.random.default_rng(seed)
        s = np.zeros(self.width, int)
        if p["density"] < 0.05:
            s[self.width // 2] = 1
        else:
            s = (rng.random(self.width) < p["density"]).astype(int) * rng.integers(1, 3, self.width)
        rows = [s]
        for _ in range(self.steps - 1):
            tot = np.roll(s, 1) + s + np.roll(s, -1)
            s = rule[tot]
            rows.append(s)
        return np.array(rows), p

    def _image(self, x, size):
        M, p = self.run_ca(x)
        cols = np.array([hsv_to_rgb(p["hue0"], 0.25, 0.97), hsv_to_rgb(p["hue1"], 0.75, 0.75),
                         hsv_to_rgb(p["hue2"], 0.8, 0.35)])
        img = (cols[M] * 255).astype(np.uint8)
        from PIL import Image
        return np.asarray(Image.fromarray(img).resize((size, size), Image.NEAREST))
