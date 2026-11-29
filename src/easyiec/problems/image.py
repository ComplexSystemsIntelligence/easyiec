"""Image processing: photo enhancement and segmentation pipelines tuned interactively.

Parameter tweaking of image pipelines is a typical task where the quality
criterion is visual and subjective (photo enhancement; Koyama et al., 2017) or
where ground truth is unavailable in practice although the result is easy to
judge by eye (segmentation). The segmentation problem uses synthetic scenes
with known masks, so the accuracy of human and AI judgments can be measured.
"""

from __future__ import annotations

import numpy as np
from scipy import ndimage as ndi

from ..core.problem import Problem
from ..core.space import Box
from ..imaging import luminance, resize

__all__ = ["ImageEnhancement", "ImageSegmentation", "synthetic_photo", "synthetic_cells"]


def synthetic_photo(size: int = 256, seed: int = 0) -> np.ndarray:
    """A procedurally generated landscape (sky, sun, hills, lake, trees) in ``[0, 1]``."""
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size] / size
    img = np.zeros((size, size, 3))
    sky = np.stack([0.45 + 0.3 * y, 0.6 + 0.25 * y, 0.85 - 0.1 * y], -1)
    img[:] = sky
    sun = np.exp(-((x - 0.72) ** 2 + (y - 0.25) ** 2) / 0.004)
    img += sun[..., None] * np.array([0.5, 0.42, 0.2])
    for k, (h, col) in enumerate([(0.55, (0.32, 0.45, 0.30)), (0.62, (0.25, 0.38, 0.22))]):
        ridge = h + 0.06 * np.sin(6 * x + k * 2) + 0.03 * np.sin(17 * x + k)
        m = y > ridge
        img[m] = np.array(col) * (0.85 + 0.25 * rng.random((m.sum(), 1)))
    lake = (y > 0.78) & (np.abs(x - 0.45) < 0.35 - (y - 0.78))
    img[lake] = np.array([0.25, 0.42, 0.6]) + 0.05 * np.sin(60 * y[lake])[:, None]
    for tx in rng.uniform(0.05, 0.95, 9):
        ty = 0.66 + 0.06 * rng.random()
        tr = (np.abs(x - tx) < (y - ty + 0.12) * 0.25) & (y < ty + 0.02) & (y > ty - 0.12)
        img[tr] = np.array([0.12, 0.28, 0.14])
    img += rng.normal(0, 0.015, img.shape)
    return np.clip(img * 0.85, 0, 1)


def _base_photo(size):
    try:
        from skimage import data
        return resize(data.coffee(), size).astype(float) / 255.0
    except Exception:  # noqa: BLE001
        return synthetic_photo(size)


class ImageEnhancement(Problem):
    """Photo colour grading with an eleven-parameter pipeline.

    Exposure, contrast, saturation, white balance (temperature and tint),
    gamma, highlights and shadows, vignette, sharpening and hue shift applied
    to a fixed photograph (scikit-image's ``coffee`` sample when available,
    otherwise a synthetic landscape). The default hidden utility measures
    closeness to a reference grading (for benchmarks); real sessions state a
    goal ("warm, inviting, magazine-like").
    """

    name = "photo"
    title = "Photo enhancement"
    domain = "image processing"
    goal = "Choose the versions of the photo that look the most natural, vivid and professionally edited."
    description = "Each candidate is the same photograph processed with different enhancement settings."

    def __init__(self, image=None, size: int = 256):
        self.base = (np.asarray(image, float) / (255.0 if np.asarray(image).max() > 1 else 1.0)) if image is not None \
            else _base_photo(size)
        if self.base.shape[0] != size:
            self.base = resize((self.base * 255).astype(np.uint8), size).astype(float) / 255.0
        self.space = Box([-1.5, 0.5, 0.0, -1, -1, 0.5, -1, -1, 0.0, 0.0, -0.1],
                         [1.5, 1.8, 2.0, 1, 1, 2.0, 1, 1, 0.8, 2.0, 0.1],
                         names=["exposure", "contrast", "saturation", "temperature", "tint", "gamma", "highlights",
                                "shadows", "vignette", "sharpen", "hue_shift"],
                         log=[False] * 5 + [True] + [False] * 5, units=["EV", "", "", "", "", "", "", "", "", "", ""])
        self.ideal = self.space.normalize([0.25, 1.15, 1.2, 0.25, 0.0, 0.95, -0.2, 0.25, 0.25, 0.6, 0.0])
        e = lambda i, v=1.0: np.eye(11)[i] * v  # noqa: E731
        self.semantic_axes = {"brighter": e(0), "darker": e(0, -1), "more contrast": e(1), "flatter": e(1, -1),
                              "more vivid": e(2), "more saturated": e(2), "more muted": e(2, -1), "warmer": e(3),
                              "cooler": e(3, -1), "sharper": e(9), "softer": e(9, -1), "more vignette": e(8),
                              "lift the shadows": e(7), "recover highlights": e(6, -1)}

    def process(self, x, img=None):
        p = self.space.decode(x)
        a = (self.base if img is None else img).copy()
        a = a * 2 ** p["exposure"]
        a[..., 0] *= 1 + 0.12 * p["temperature"]
        a[..., 2] *= 1 - 0.12 * p["temperature"]
        a[..., 1] *= 1 + 0.08 * p["tint"]
        a = np.clip(a, 0, 1) ** (1 / p["gamma"])
        L = luminance(a)[..., None]
        a = L + (a - L) * p["saturation"]
        if abs(p["hue_shift"]) > 1e-3:
            from ..imaging import hsv_to_rgb, rgb_to_hsv
            hsv = rgb_to_hsv(np.clip(a, 0, 1))
            a = hsv_to_rgb(hsv[..., 0] + p["hue_shift"], hsv[..., 1], hsv[..., 2])
        a = 0.5 + (a - 0.5) * p["contrast"]
        a = np.clip(a, 0, 1)
        a = a + p["shadows"] * 0.25 * a * (1 - a) ** 2 + p["highlights"] * 0.25 * a ** 2 * (1 - a)
        if p["sharpen"] > 0.01:
            blur = ndi.uniform_filter(a, size=(3, 3, 1))
            a = a + p["sharpen"] * 0.6 * (a - blur)
        if p["vignette"] > 0.01:
            n = a.shape[0]
            yy, xx = np.mgrid[0:n, 0:n] / (n - 1) - 0.5
            v = 1 - p["vignette"] * (np.sqrt(xx ** 2 + yy ** 2) / 0.707) ** 2
            a = a * v[..., None]
        return np.clip(a, 0, 1)

    def _image(self, x, size):
        img = self.process(x)
        return resize((img * 255).astype(np.uint8), size)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        d = self.space.normalize(x) - self.ideal
        return float(np.exp(-0.5 * np.mean(d ** 2) / 0.15 ** 2))


def synthetic_cells(size: int = 192, n: int = 20, seed: int = 0, noise: float = 0.1, gradient: float = 0.45,
                    contrast=(0.12, 0.4)):
    """A microscopy-like scene with its true mask.

    Elliptical cells of varying brightness (some faint, some touching) on a
    strongly uneven, noisy background: a global threshold fails, so background
    correction, smoothing and morphology must be tuned together.
    """
    rng = np.random.default_rng(seed)
    y, x = np.mgrid[0:size, 0:size].astype(float)
    mask = np.zeros((size, size), bool)
    img = 0.15 + gradient * (x / size) * (0.6 + 0.4 * y / size) + 0.08 * np.sin(y / size * 4)
    for _ in range(n):
        cx, cy = rng.uniform(12, size - 12, 2)
        a, b = rng.uniform(5, 13, 2)
        th = rng.uniform(0, np.pi)
        xr = (x - cx) * np.cos(th) + (y - cy) * np.sin(th)
        yr = -(x - cx) * np.sin(th) + (y - cy) * np.cos(th)
        m = (xr / a) ** 2 + (yr / b) ** 2 <= 1
        mask |= m
        img[m] += rng.uniform(*contrast)
    img = ndi.gaussian_filter(img, 1.0) + rng.normal(0, noise, img.shape)
    return np.clip(img, 0, 1), mask


class ImageSegmentation(Problem):
    """Threshold-and-morphology segmentation of a synthetic microscopy scene with known ground truth.

    Genes: Gaussian smoothing, background correction (subtraction of a large
    blur), relative threshold, opening and closing radii, minimum object area
    and polarity. The phenotype shows the found object outlines over the image;
    :meth:`objectives` reports the Dice and Jaccard (IoU) coefficients against
    the hidden true mask and the error in the number of objects, so the visual
    judgments of people and vision models can be scored exactly.
    """

    name = "segmentation"
    title = "Image segmentation"
    domain = "image processing"
    goal = "Choose the segmentations whose outlines match the bright cells most accurately (no missed or merged cells, no noise)."
    description = "Each candidate shows a microscopy-like image with the outlines found by a segmentation pipeline in red."
    objective_senses = {"dice": 1, "iou": 1, "count_error": -1}

    def __init__(self, size: int = 192, n_cells: int = 20, seed: int = 0, image=None, mask=None):
        if image is None:
            self.img, self.mask = synthetic_cells(size, n_cells, seed)
        else:
            self.img, self.mask = np.asarray(image, float), mask
        self.n_true = int(ndi.label(self.mask)[1]) if self.mask is not None else None
        self.space = Box([0.0, 0.0, 0.2, 0, 0, 0, 0], [3.0, 1.0, 0.8, 4, 4, 200, 2],
                         names=["smoothing", "background", "threshold", "opening", "closing", "min_area", "polarity"],
                         kinds=["real", "real", "real", "int", "int", "real", "cat"],
                         categories={6: ["bright objects", "dark objects"]})
        self.objective_senses = dict(self.objective_senses)
        e = lambda i, v=1.0: np.eye(7)[i] * v  # noqa: E731
        self.semantic_axes = {"smoother": e(0) + e(4, 0.5), "less noise": e(3) + e(5), "bigger objects": e(2, -1),
                              "smaller objects": e(2), "fill holes": e(4), "separate the cells": e(3) + e(2, 0.3)}

    def segment(self, x):
        p = self.space.decode(x)
        a = self.img
        if p["smoothing"] > 0.05:
            a = ndi.gaussian_filter(a, p["smoothing"])
        if p["background"] > 0.01:
            a = a - p["background"] * ndi.gaussian_filter(a, 20)
        lo, hi = np.percentile(a, [1, 99])
        a = (a - lo) / (hi - lo + 1e-12)
        m = a > p["threshold"] if p["polarity"] == 0 else a < 1 - p["threshold"]
        if p["opening"] > 0:
            m = ndi.binary_opening(m, structure=_disk(p["opening"]))
        if p["closing"] > 0:
            m = ndi.binary_closing(m, structure=_disk(p["closing"]))
        lab, n = ndi.label(m)
        if p["min_area"] > 1 and n:
            areas = ndi.sum(m, lab, range(1, n + 1))
            keep = np.isin(lab, 1 + np.flatnonzero(areas >= p["min_area"]))
            m = keep
            lab, n = ndi.label(m)
        return m, n

    def _image(self, x, size):
        m, _ = self.segment(x)
        g = np.stack([self.img] * 3, -1)
        edge = m & ~ndi.binary_erosion(m)
        edge = ndi.binary_dilation(edge)
        g[edge] = [0.9, 0.1, 0.1]
        return resize((g * 255).astype(np.uint8), size)

    def objectives(self, x):
        m, n = self.segment(x)
        inter = (m & self.mask).sum()
        dice = 2 * inter / (m.sum() + self.mask.sum() + 1e-12)
        iou = inter / ((m | self.mask).sum() + 1e-12)
        return {"dice": float(dice), "iou": float(iou), "count_error": float(abs(n - self.n_true))}

    def objectives_names(self):
        return list(self.objective_senses)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        o = self.objectives(x)
        return float(o["dice"] * np.exp(-o["count_error"] / 8))


def _disk(r: int):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x ** 2 + y ** 2 <= r * r
