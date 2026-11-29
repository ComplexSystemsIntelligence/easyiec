"""Design problems: colour palettes, chart styles, Chernoff faces and graph drawings."""

from __future__ import annotations

import itertools

import numpy as np

from ..core.problem import Problem
from ..core.space import Box
from ..imaging import IMAGE_FEATURES, hsv_to_rgb, image_features

__all__ = ["ColorPalette", "ChartStyle", "ChernoffFace", "GraphLayout", "contrast_ratio", "relative_luminance"]


def relative_luminance(rgb) -> float:
    """WCAG 2.1 relative luminance of an sRGB colour in ``[0, 1]``."""
    c = np.asarray(rgb, float)
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return float(0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2])


def contrast_ratio(a, b) -> float:
    """WCAG 2.1 contrast ratio :math:`(L_1+0.05)/(L_2+0.05)` (1 to 21)."""
    la, lb = relative_luminance(a), relative_luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def _font(size):
    from ..imaging import _font as f
    return f(size)


class ColorPalette(Problem):
    """Five-colour palettes previewed on a dashboard card.

    Colour 1 is the background, 2 the header band, 3 the text and one series,
    4 and 5 the other series and an accent. The card makes legibility and
    harmony visible at once; :meth:`objectives` reports WCAG 2.1 contrast
    ratios (W3C, 2018), the colour spread and the colourfulness.
    """

    name = "palette"
    title = "Colour palette"
    domain = "graphic design"
    goal = "Choose the palettes that look harmonious, professional and legible."
    description = "Each candidate shows five swatches and a small dashboard card painted with them."
    objective_senses = {"text_contrast": 1, "series_contrast": 1, "hue_spread": 1}

    def __init__(self):
        names = []
        for k in range(1, 6):
            names += [f"c{k}_hue", f"c{k}_sat", f"c{k}_val"]
        self.space = Box([0, 0, 0.1] * 5, [1, 1, 1] * 5, names=names)
        self.feature_names = IMAGE_FEATURES + ["text_contrast", "series_contrast", "hue_spread"]
        self.descriptors = ((0, (0.1, 0.9)), (2, (0.0, 0.7)))
        e = np.zeros(15)
        e[[1, 4, 7, 10, 13]] = 1
        d = np.zeros(15)
        d[[2]] = -1
        d[[8]] = 1
        self.semantic_axes = {"more colorful": e, "more colourful": e, "more muted": -e, "more saturated": e,
                              "more contrast": d, "darker background": np.eye(15)[2] * -1,
                              "lighter background": np.eye(15)[2]}

    def colors(self, x):
        x = np.asarray(x, float).reshape(5, 3)
        return [hsv_to_rgb(h, s, v) for h, s, v in x]

    def _image(self, x, size):
        from PIL import Image, ImageDraw
        c = [tuple(int(255 * t) for t in col) for col in self.colors(x)]
        S = size * 2
        im = Image.new("RGB", (S, S), c[0])
        dr = ImageDraw.Draw(im)
        sw = S // 5
        for k in range(5):
            dr.rectangle([k * sw, 0, (k + 1) * sw, int(S * 0.16)], fill=c[k])
        top = int(S * 0.22)
        dr.rectangle([int(S * 0.06), top, int(S * 0.94), top + int(S * 0.13)], fill=c[1])
        f = _font(int(S * 0.075))
        dr.text((int(S * 0.1), top + int(S * 0.025)), "Quarterly view", fill=c[2], font=f)
        base = int(S * 0.9)
        heights = [0.35, 0.5, 0.25, 0.42, 0.3]
        bw = int(S * 0.12)
        for k, h in enumerate(heights):
            col = [c[2], c[3], c[4], c[3], c[2]][k]
            x0 = int(S * 0.1) + k * int(S * 0.165)
            dr.rectangle([x0, base - int(S * h), x0 + bw, base], fill=col)
        r = int(S * 0.06)
        dr.ellipse([int(S * 0.8) - r, int(S * 0.45) - r, int(S * 0.8) + r, int(S * 0.45) + r], fill=c[4])
        return np.asarray(im.resize((size, size), Image.LANCZOS))

    def objectives(self, x) -> dict:
        c = self.colors(x)
        hues = np.asarray(x, float).reshape(5, 3)[:, 0] * 2 * np.pi
        R = np.abs(np.mean(np.exp(1j * hues)))
        return {"text_contrast": contrast_ratio(c[2], c[1]),
                "series_contrast": min(contrast_ratio(c[k], c[0]) for k in (2, 3, 4)),
                "hue_spread": float(1 - R)}

    def objectives_names(self):
        return list(self.objective_senses)

    def features(self, x):
        o = self.objectives(x)
        f = image_features(self.to_image(x, 96), 96)
        return np.r_[f, min(o["text_contrast"] / 21 * 3, 1), min(o["series_contrast"] / 21 * 3, 1), o["hue_spread"]]

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        legible = min(o["text_contrast"] / 4.5, 1.0) * min(o["series_contrast"] / 3.0, 1.0)
        return float(legible * (0.5 + 0.5 * np.exp(-((o["hue_spread"] - 0.45) / 0.3) ** 2)))


class ChartStyle(Problem):
    """Styles of a small line/bar chart (colours, widths, grid, fonts, chart type).

    The data are fixed; only the visual encoding evolves. Useful to study how
    people and vision models judge readability and aesthetics of data
    visualizations; :meth:`objectives` reports contrast of the series against
    the background and the minimum distinctness of series colours.
    """

    name = "chart"
    title = "Chart style"
    domain = "data visualization"
    goal = "Choose the charts that communicate the three trends most clearly and look professional."
    description = "Each candidate is the same small three-series chart drawn in a different visual style."
    objective_senses = {"series_contrast": 1, "series_distinctness": 1}

    def __init__(self):
        self.space = Box([0, 0.05, 0.2, 0.3, 0.5, 0, 0, 0.6, 0, 0, 0],
                         [1, 0.5, 1.0, 0.9, 4.0, 8, 0.6, 1.6, 1, 3, 3],
                         names=["hue", "spread", "saturation", "value", "line_width", "marker", "grid", "font_scale",
                                "background", "spines", "kind"],
                         kinds=["real"] * 9 + ["cat", "cat"],
                         categories={9: ["none", "left-bottom", "box"], 10: ["line", "bar", "area"]})
        t = np.arange(8)
        self.data = np.array([3 + 0.6 * t, 6 - 0.3 * t + 0.4 * np.sin(t), 2 + 2 * np.sin(t / 2.0)])
        e = lambda i, v=1.0: np.eye(11)[i] * v  # noqa: E731
        self.semantic_axes = {"cleaner": e(6, -1) + e(5, -0.5), "bolder": e(4), "larger text": e(7),
                              "darker": e(8, -1), "lighter": e(8), "more colorful": e(2) + e(1)}
        self.objective_senses = dict(self.objective_senses)

    def colors(self, x):
        p = self.space.decode(x)
        return [hsv_to_rgb(p["hue"] + k * p["spread"], p["saturation"], p["value"]) for k in range(3)]

    def render_plot(self, x, ax):
        p = self.space.decode(x)
        bg = np.full(3, p["background"])
        fg = np.zeros(3) if p["background"] > 0.5 else np.ones(3) * 0.95
        ax.set_facecolor(bg)
        ax.figure.set_facecolor(bg)
        cols = self.colors(x)
        t = np.arange(self.data.shape[1])
        for k, (y, c) in enumerate(zip(self.data, cols)):
            if p["kind"] == 1:
                ax.bar(t + (k - 1) * 0.27, y, width=0.27, color=c)
            elif p["kind"] == 2:
                ax.fill_between(t, y, alpha=0.35, color=c)
                ax.plot(t, y, color=c, lw=p["line_width"])
            else:
                ax.plot(t, y, color=c, lw=p["line_width"], marker="o" if p["marker"] > 1 else None,
                        ms=p["marker"])
        if p["grid"] > 0.05:
            ax.grid(True, alpha=p["grid"], color=fg)
        for side, sp in ax.spines.items():
            vis = p["spines"] == 2 or (p["spines"] == 1 and side in ("left", "bottom"))
            sp.set_visible(vis)
            sp.set_color(fg)
        fs = 7 * p["font_scale"]
        ax.tick_params(colors=fg, labelsize=fs)
        ax.set_title("Sales by region", color=fg, fontsize=fs * 1.3)
        ax.set_position([0.14, 0.12, 0.82, 0.76])

    def objectives(self, x):
        p = self.space.decode(x)
        bg = np.full(3, p["background"])
        cols = self.colors(x)
        dist = min(np.linalg.norm(a - b) for a, b in itertools.combinations(cols, 2))
        return {"series_contrast": min(contrast_ratio(c, bg) for c in cols), "series_distinctness": float(dist)}

    def objectives_names(self):
        return list(self.objective_senses)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        p = self.space.decode(x)
        clean = 1 - 0.5 * p["grid"]
        return float(min(o["series_contrast"] / 3, 1) * min(o["series_distinctness"] / 0.5, 1) * clean)


class ChernoffFace(Problem):
    """Chernoff faces (Chernoff, 1973): facial features as design variables.

    Thirteen genes control face shape, eyes, pupils, brows, nose and mouth.
    The phenotype features are interpretable expression scores (happiness,
    surprise, anger) plus geometry, so goals such as "a friendly, happy face"
    can be stated for simulated users and LLM judges alike. A tribute to
    facial-composite IEC systems (Caldwell and Johnston, 1991).
    """

    name = "face"
    title = "Chernoff face"
    domain = "human perception"
    goal = "Choose the faces that look the most friendly and happy."
    description = "Each candidate is a cartoon face drawn from thirteen facial parameters."

    def __init__(self):
        self.space = Box([0.6, 0.7, 0.03, 0.12, 0.05, -1, -1, 0.05, -1, 0.15, 0, 0.05, 0.0],
                         [1.0, 1.1, 0.12, 0.28, 0.3, 1, 1, 0.25, 1, 0.45, 0.25, 0.25, 0.15],
                         names=["face_width", "face_height", "eye_size", "eye_spacing", "eye_height", "pupil_x",
                                "brow_slant", "brow_height", "mouth_curve", "mouth_width", "mouth_open", "nose_length",
                                "skin_hue"])
        self.feature_names = ["happiness", "surprise", "anger", "face_ratio", "eye_size", "mouth_width"]
        self.descriptors = ((0, (0.0, 1.0)), (1, (0.0, 1.0)))
        e = lambda i, v=1.0: np.eye(13)[i] * v  # noqa: E731
        self.semantic_axes = {"happier": e(8) + e(9, 0.3), "friendlier": e(8) + e(6, -0.4), "sadder": e(8, -1),
                              "more surprised": e(2) + e(10) + e(7), "angrier": e(6) + e(8, -0.5),
                              "calmer": e(6, -0.5) + e(10, -0.5), "bigger eyes": e(2), "rounder": e(0) - e(1)}

    def features(self, x):
        p = self.space.decode(x)
        happiness = 0.5 + 0.4 * p["mouth_curve"] - 0.1 * p["brow_slant"]
        surprise = (p["eye_size"] - 0.03) / 0.09 * 0.4 + p["mouth_open"] / 0.25 * 0.4 + (p["brow_height"] - 0.05) / 0.2 * 0.2
        anger = 0.5 + 0.35 * p["brow_slant"] - 0.15 * p["mouth_curve"]
        return np.clip(np.array([happiness, surprise, anger, p["face_width"] / p["face_height"] / 1.4,
                                 (p["eye_size"] - 0.03) / 0.09, (p["mouth_width"] - 0.15) / 0.3]), 0, 1)

    def render_plot(self, x, ax):
        from matplotlib.patches import Arc, Ellipse, Polygon
        p = self.space.decode(x)
        skin = hsv_to_rgb(0.05 + p["skin_hue"], 0.35, 0.95)
        ax.add_patch(Ellipse((0, 0), 2 * p["face_width"], 2 * p["face_height"], fc=skin, ec="#3a2a20", lw=2))
        ey = p["eye_height"]
        for s in (-1, 1):
            ex = s * p["eye_spacing"] * 1.6
            r = p["eye_size"] * 1.6
            ax.add_patch(Ellipse((ex, ey), 2 * r, 1.6 * r, fc="white", ec="#3a2a20", lw=1.5))
            ax.add_patch(Ellipse((ex + p["pupil_x"] * r * 0.5, ey), r * 0.8, r * 0.8, fc="#2b2b2b"))
            by = ey + r + p["brow_height"]
            sl = p["brow_slant"] * 0.08
            ax.plot([ex - r * 1.2, ex + r * 1.2], [by + s * sl, by - s * sl], color="#3a2a20", lw=3,
                    solid_capstyle="round")
        nl = p["nose_length"]
        ax.add_patch(Polygon([[0, ey - 0.05], [-0.06, ey - 0.05 - nl], [0.06, ey - 0.05 - nl]], closed=True,
                             fc=hsv_to_rgb(0.05 + p["skin_hue"], 0.45, 0.85), ec="#3a2a20", lw=1))
        my = -0.45 * p["face_height"]
        w = p["mouth_width"] * 2
        c = p["mouth_curve"]
        h = max(abs(c) * 0.5, 0.02) + p["mouth_open"]
        if c >= 0:
            ax.add_patch(Arc((0, my + h / 2), w, h, theta1=180, theta2=360, color="#7a1f1f", lw=3))
        else:
            ax.add_patch(Arc((0, my - h / 2), w, h, theta1=0, theta2=180, color="#7a1f1f", lw=3))
        if p["mouth_open"] > 0.05:
            ax.add_patch(Ellipse((0, my), w * 0.5, p["mouth_open"] * 0.8, fc="#5a1010"))
        ax.set_xlim(-1.15, 1.15)
        ax.set_ylim(-1.2, 1.2)
        ax.set_aspect("equal")
        ax.axis("off")

    def utility(self, x, target=None):
        if target is None:
            return float(self.features(x)[0])
        return super().utility(x, target)


class GraphLayout(Problem):
    """Aesthetic drawing of a network (Zachary's karate club, Zachary 1977, via networkx).

    The genome blends four base layouts (spring, Kamada–Kawai, spectral,
    circular), separates the two factions, rotates the drawing and sets node
    size, edge transparency and colours. :meth:`objectives` reports classical
    graph-drawing aesthetics — edge crossings, edge-length uniformity, node
    overlap (cf. Purchase, 1997).
    """

    name = "graph"
    title = "Network drawing"
    domain = "network science"
    goal = "Choose the network drawings that show the structure and the two communities most clearly."
    description = "Each candidate is a drawing of the same social network (Zachary's karate club)."
    objective_senses = {"crossings": -1, "edge_length_cv": -1, "overlap": -1}

    def __init__(self, graph=None):
        import networkx as nx
        G = graph if graph is not None else nx.karate_club_graph()
        self.G = G
        self.nodes = list(G.nodes())
        self.edges = [(self.nodes.index(a), self.nodes.index(b)) for a, b in G.edges()]
        clubs = [G.nodes[n].get("club", "") for n in self.nodes]
        self.faction = np.array([1.0 if c == clubs[0] else -1.0 for c in clubs])

        def norm(pos):
            P = np.array([pos[n] for n in self.nodes], float)
            P -= P.mean(0)
            return P / (np.abs(P).max() + 1e-12)

        self.base = [norm(nx.spring_layout(G, seed=1)), norm(nx.kamada_kawai_layout(G)),
                     norm(nx.spectral_layout(G)), norm(nx.circular_layout(G))]
        self.space = Box([0, 0, 0, 0, 0, 0, 0.3, 0.05, 0, 0], [1, 1, 1, 1, 0.8, 2 * np.pi, 2.0, 0.8, 1, 1],
                         names=["w_spring", "w_kk", "w_spectral", "w_circular", "separation", "rotation", "node_size",
                                "edge_alpha", "hue", "contrast"])
        self.objective_senses = dict(self.objective_senses)
        self._c0 = None
        self._c0 = min(self.objectives(np.r_[np.eye(4)[k], 0.0, 0.0, 1.0, 0.3, 0.5, 0.5])["crossings"] for k in range(4))
        e = lambda i, v=1.0: np.eye(10)[i] * v  # noqa: E731
        self.semantic_axes = {"more separated": e(4), "rounder": e(3), "less cluttered": e(7, -1) + e(6, -0.5),
                              "bigger nodes": e(6), "more organic": e(0) + e(1)}

    def positions(self, x):
        p = self.space.decode(x)
        w = np.array([p["w_spring"], p["w_kk"], p["w_spectral"], p["w_circular"]]) + 1e-6
        w /= w.sum()
        P = sum(wk * B for wk, B in zip(w, self.base))
        P = P + p["separation"] * np.c_[self.faction, np.zeros_like(self.faction)]
        c, s = np.cos(p["rotation"]), np.sin(p["rotation"])
        P = P @ np.array([[c, -s], [s, c]])
        return P / (np.abs(P).max() + 1e-12), p

    def _image(self, x, size):
        from PIL import Image, ImageDraw
        P, p = self.positions(x)
        S = size * 2
        im = Image.new("RGB", (S, S), (250, 250, 250))
        dr = ImageDraw.Draw(im, "RGBA")
        Q = (P * 0.42 + 0.5) * S
        a = int(255 * p["edge_alpha"])
        for i, j in self.edges:
            dr.line([tuple(Q[i]), tuple(Q[j])], fill=(60, 70, 85, a), width=max(1, S // 200))
        r = S * 0.012 * p["node_size"]
        c1 = tuple(int(255 * v) for v in hsv_to_rgb(p["hue"], 0.7, 0.75))
        c2 = tuple(int(255 * v) for v in hsv_to_rgb(p["hue"] + 0.15 + 0.35 * p["contrast"], 0.7, 0.75))
        for k, q in enumerate(Q):
            col = c1 if self.faction[k] > 0 else c2
            dr.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=col, outline=(30, 30, 30))
        return np.asarray(im.resize((size, size), Image.LANCZOS))

    def objectives(self, x):
        P, p = self.positions(x)
        E = self.edges
        cross = 0
        for (a, b), (c, d) in itertools.combinations(E, 2):
            if len({a, b, c, d}) < 4:
                continue
            if _segments_cross(P[a], P[b], P[c], P[d]):
                cross += 1
        L = np.array([np.linalg.norm(P[a] - P[b]) for a, b in E])
        D = np.linalg.norm(P[:, None] - P[None, :], axis=2) + np.eye(len(P)) * 9
        r = 0.024 * p["node_size"]
        return {"crossings": float(cross), "edge_length_cv": float(L.std() / (L.mean() + 1e-12)),
                "overlap": float((D < 2 * r).sum() / 2)}

    def objectives_names(self):
        return list(self.objective_senses)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        P, p = self.positions(x)
        sep = abs(P[self.faction > 0, 0].mean() - P[self.faction < 0, 0].mean()) / 2
        c0 = self._c0 or 0.0
        return float(np.exp(-max(o["crossings"] - c0, 0) / 40) * np.exp(-o["overlap"] / 15) * (0.5 + 0.5 * min(sep * 1.5, 1)))


def _segments_cross(p1, p2, p3, p4) -> bool:
    def orient(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2 = orient(p3, p4, p1), orient(p3, p4, p2)
    d3, d4 = orient(p1, p2, p3), orient(p1, p2, p4)
    return (d1 * d2 < 0) and (d3 * d4 < 0)
