"""The :class:`Problem` interface: genotype space, phenotype rendering and descriptors.

A problem connects the parameter space searched by the strategy with the
*psychological space* in which the evaluator judges (Takagi, 2001). It provides

* the search space (:attr:`space`, a :class:`~easyiec.core.space.Box`) or a
  representation for structured genomes;
* the phenotype: :meth:`render` (matplotlib), :meth:`to_image` (RGB array for
  galleries and vision LLMs) and :meth:`describe` (text for language models);
* numeric descriptors: :meth:`features` (phenotype features, used by simulated
  users, surrogates and quality-diversity archives) and, for engineering
  problems, :meth:`objectives` (key performance indicators);
* a default hidden utility (:meth:`utility`) used as ground truth in
  benchmarks with simulated users;
* optional direct manipulation (:meth:`edit_handles`, :meth:`apply_edit`) and
  verbal steering (:attr:`semantic_axes`).
"""

from __future__ import annotations

import functools
from typing import Any

import numpy as np

from ..imaging import IMAGE_FEATURES, fig_to_array, image_features, resize
from .space import Box

__all__ = ["Problem"]

_CACHE_SIZE = 4096


def _memo_features(fn):
    """Memoize ``features(x)`` per problem instance for numeric genomes.

    Features of image problems require rendering, and simulated users, panels,
    surrogates and archives ask for the same genome many times.
    """
    tag = fn.__qualname__

    @functools.wraps(fn)
    def wrapper(self, x):
        try:
            key = (tag, np.asarray(x, dtype=float).tobytes())
        except (TypeError, ValueError):
            return fn(self, x)
        cache = self.__dict__.setdefault("_feature_cache", {})
        v = cache.get(key)
        if v is None:
            if len(cache) >= _CACHE_SIZE:
                cache.clear()
            v = np.asarray(fn(self, x), float)
            cache[key] = v
        return v.copy()

    wrapper._memoized = True
    return wrapper


class Problem:
    """Base class of interactive optimization problems.

    Subclasses set :attr:`space` and implement :meth:`render` and/or
    :meth:`_image`; everything else has a sensible default.

    Attributes
    ----------
    name : str
        Registry key (``easyiec.problems.make(name)``).
    title : str
        Display name.
    domain : str
        Application area (``"process engineering"``, ``"image processing"``,
        ``"generative art"``, ...).
    goal : str
        Default goal in natural language (shown to people and LLM judges).
    description : str
        What a candidate looks like; prepended to LLM prompts.
    space : Box
        Real-coded search space (``None`` for structured genomes).
    image_size : int
        Default side of rendered images.
    """

    name = "problem"
    title = "Interactive problem"
    domain = "general"
    goal = "Choose the candidates you like best."
    description = ""
    space: Box | None = None
    image_size = 192
    #: phenotype descriptor names (default: generic image features)
    feature_names: list[str] = IMAGE_FEATURES
    #: indices of two features spanning a quality-diversity map, with ranges
    descriptors: tuple = ((0, (0.0, 1.0)), (2, (0.0, 1.0)))
    #: ``{phrase: direction vector in the unit cube}`` for verbal steering
    semantic_axes: dict = {}
    #: modality presented to judges: "image" or "text"
    modality = "image"
    #: width of the default target-similarity utility (root-mean-square feature distance)
    utility_width = 0.15

    # ------------------------------------------------------------------ genomes
    @property
    def dim(self) -> int:
        return self.space.dim if self.space is not None else 0

    def random(self, rng: np.random.Generator, n: int | None = None):
        """Random genome(s) from the search space."""
        if self.space is None:
            raise NotImplementedError("structured problems must implement random()")
        return self.space.sample(rng, n)

    def repair(self, x):
        """Make a genome feasible (default: clip to the box)."""
        return self.space.clip(x) if self.space is not None else x

    def decode(self, x) -> dict:
        return self.space.decode(x) if self.space is not None else {"genome": x}

    def presets(self) -> dict:
        """Named, hand-picked genomes (``{name: genome}``) for seeding and demos."""
        return {}

    # ------------------------------------------------------------------ phenotypes
    def render(self, x, ax=None, **kw):
        """Draw the phenotype on a matplotlib ``Axes`` and return it."""
        import matplotlib.pyplot as plt
        if ax is None:
            _, ax = plt.subplots(figsize=(3, 3))
        img = self.to_image(x, size=kw.get("size", self.image_size))
        ax.imshow(img, interpolation="lanczos")
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        return ax

    def _image(self, x, size: int) -> np.ndarray:
        """Render directly to an array (override for fast renderers)."""
        import matplotlib.pyplot as plt
        dpi = 100
        fig = plt.figure(figsize=(size / dpi, size / dpi), dpi=dpi)
        ax = fig.add_axes([0, 0, 1, 1])
        self.render_plot(x, ax)
        return fig_to_array(fig)

    def render_plot(self, x, ax):
        """Plot-type phenotypes (curves, layouts) draw here; used by :meth:`_image`."""
        raise NotImplementedError

    def to_image(self, x, size: int | None = None) -> np.ndarray:
        """uint8 RGB image of the phenotype (``size × size``)."""
        size = int(size or self.image_size)
        try:
            key = (size, np.asarray(x, dtype=float).tobytes())
        except (TypeError, ValueError):
            key = None
        cache = self.__dict__.setdefault("_image_cache", {})
        if key is not None and key in cache:
            return cache[key].copy()
        img = self._image(x, size)
        if img.shape[0] != size or img.shape[1] != size:
            img = resize(img, size)
        if key is not None:
            if len(cache) >= 256:
                cache.pop(next(iter(cache)))
            cache[key] = img
        return img.copy() if key is not None else img

    def describe(self, x) -> str:
        """Text description of a candidate (for text-only judges)."""
        lines = []
        obj = self.objectives(x)
        if obj:
            lines.append("Performance indicators:")
            lines += [f"- {k}: {v:.4g}" for k, v in obj.items()]
        if self.space is not None:
            lines.append("Parameters:")
            lines.append(self.space.describe(x))
        return "\n".join(lines)

    def __init_subclass__(cls, **kw):
        super().__init_subclass__(**kw)
        f = cls.__dict__.get("features")
        if f is not None and not getattr(f, "_memoized", False):
            cls.features = _memo_features(f)

    # ------------------------------------------------------------------ descriptors
    @_memo_features
    def features(self, x) -> np.ndarray:
        """Phenotype features in psychological space (default: image features)."""
        return image_features(self.to_image(x, size=96), size=96)

    def objectives(self, x) -> dict[str, float]:
        """Key performance indicators (engineering problems); empty by default."""
        return {}

    def utility(self, x, target: Any = None) -> float:
        """Default hidden utility in ``[0, 1]`` (ground truth of benchmarks).

        With a target genome it is a Gaussian similarity of standardized
        phenotype features; subclasses with explicit objectives override it.
        """
        if target is None:
            raise NotImplementedError(f"{type(self).__name__} has no target-free utility; pass a target")
        f = self.features(x)
        g = self.features(target) if not isinstance(target, dict) else None
        if g is None:
            idx = [self.feature_names.index(k) for k in target]
            d = np.array([f[i] - target[k] for i, k in zip(idx, target)])
        else:
            d = f - g
        return float(np.exp(-0.5 * np.mean(d ** 2) / self.utility_width ** 2))

    def descriptor(self, x) -> np.ndarray:
        """2-D behaviour descriptor in ``[0, 1]^2`` for quality-diversity archives."""
        f = self.features(x)
        out = []
        for idx, (lo, hi) in self.descriptors:
            out.append(np.clip((f[idx] - lo) / (hi - lo), 0, 1))
        return np.array(out)

    # ------------------------------------------------------------------ direct manipulation
    editable = False

    def edit_handles(self, x) -> np.ndarray:
        """Knot points ``(k, 2)`` a person can drag (problems with editable curves)."""
        raise NotImplementedError

    def apply_edit(self, x, handles) -> np.ndarray:
        """Genome after the knots were moved to ``handles``."""
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{type(self).__name__}(dim={self.dim})"

    def info(self) -> dict:
        return {"name": self.name, "title": self.title, "domain": self.domain, "dim": self.dim,
                "modality": self.modality, "editable": self.editable, "objectives": bool(self.objectives_names()),
                "goal": self.goal}

    def objectives_names(self) -> list[str]:
        return []
