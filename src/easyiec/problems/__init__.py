"""Library of interactive optimization problems from many application areas.

==================  ===================================  =====================
name                class                                 domain
==================  ===================================  =====================
``synthetic``       :class:`SyntheticPreference`          benchmark
``curve``           :class:`CurveMatching`                benchmark
``pid``             :class:`PIDTuning`                    process control
``cstr``            :class:`CSTRControl`                  process control
``beer``            :class:`BeerFermentation`             process engineering
``fuzzy``           :class:`FuzzyPartitionDesign`         fuzzy modelling
``path``            :class:`PathPlanning`                 robotics
``photo``           :class:`ImageEnhancement`             image processing
``segmentation``    :class:`ImageSegmentation`            image processing
``julia``           :class:`JuliaSet`                     generative art
``attractor``       :class:`StrangeAttractor`             generative art
``ifs``             :class:`IFSFractal`                   generative art
``flame``           :class:`FractalFlame`                 generative art
``cppn``            :class:`CPPNArt`                      generative art
``harmonograph``    :class:`Harmonograph`                 generative art
``biomorph``        :class:`Biomorph`                     artificial life
``lsystem``         :class:`LSystemPlant`                 artificial life
``automaton``       :class:`CellularAutomaton`            complex systems
``supershape``      :class:`SuperShape`                   graphic design
``palette``         :class:`ColorPalette`                 graphic design
``chart``           :class:`ChartStyle`                   data visualization
``face``            :class:`ChernoffFace`                 human perception
``graph``           :class:`GraphLayout`                  network science
``melody``          :class:`Melody`                       music
``slogan``          :class:`TextDesign`                   communication
==================  ===================================  =====================
"""

from __future__ import annotations

from .benchmark import CurveMatching, SyntheticPreference
from .control import CSTRControl, PIDTuning, response_metrics
from .design import ChartStyle, ChernoffFace, ColorPalette, GraphLayout, contrast_ratio, relative_luminance
from .engineering import FuzzyPartitionDesign, PathPlanning
from .fermentation import BeerFermentation
from .fractals import FractalFlame, IFSFractal, JuliaSet, StrangeAttractor
from .generative import Biomorph, CellularAutomaton, CPPNArt, Harmonograph, LSystemPlant, SuperShape
from .image import ImageEnhancement, ImageSegmentation, synthetic_cells, synthetic_photo
from .music import Melody
from .text import LLMText, TemplateText, TextDesign

PROBLEMS = {cls.name: cls for cls in [
    SyntheticPreference, CurveMatching, PIDTuning, CSTRControl, BeerFermentation, FuzzyPartitionDesign, PathPlanning,
    ImageEnhancement, ImageSegmentation, JuliaSet, StrangeAttractor, IFSFractal, FractalFlame, CPPNArt, Harmonograph,
    Biomorph, LSystemPlant, CellularAutomaton, SuperShape, ColorPalette, ChartStyle, ChernoffFace, GraphLayout, Melody,
    TextDesign]}

__all__ = ["PROBLEMS", "make", "list_problems", *[c.__name__ for c in PROBLEMS.values()], "response_metrics",
           "contrast_ratio", "relative_luminance", "synthetic_cells", "synthetic_photo", "TemplateText", "LLMText"]


def make(name: str, **kw):
    """Instantiate a problem by registry name: ``make("julia")``."""
    if name not in PROBLEMS:
        raise KeyError(f"unknown problem {name!r}; available: {sorted(PROBLEMS)}")
    return PROBLEMS[name](**kw)


def list_problems():
    """Overview table (pandas) of the problem library."""
    import pandas as pd
    rows = []
    for name, cls in PROBLEMS.items():
        p = cls()
        rows.append({"name": name, "class": cls.__name__, "domain": p.domain, "genes": p.dim if p.space else "text",
                     "modality": p.modality, "editable": p.editable, "objectives": len(p.objectives_names()),
                     "steering phrases": len(getattr(p, "semantic_axes", {}) or {}), "title": p.title})
    return pd.DataFrame(rows)
