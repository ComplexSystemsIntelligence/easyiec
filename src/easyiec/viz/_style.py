"""House style of the static figures (shared with the sister toolboxes of ComplexSystemsIntelligence)."""

from __future__ import annotations

import matplotlib.colors as mcolors
from matplotlib import pyplot as plt

#: Okabe–Ito colour-blind-safe palette (without black), fixed assignment order
OKABE_ITO = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#F0E442"]
EXTRA = ["#1B9E9E", "#8C6BB1", "#B2742F", "#5A8F29", "#C2185B", "#3B6FB6", "#E07B91", "#6E7F80"]
CATEGORICAL = OKABE_ITO + EXTRA

BRAND = "#285780"
NAVY = "#14304A"
INK = "#1F2A36"
GRAY = "#8A96A3"
LIGHT = "#D9DEE4"
PAPER = "#F4F6F8"
CHOSEN = "#D55E00"
KEPT = "#009E73"
EDITED = "#CC79A7"

BRAND_SEQ = mcolors.LinearSegmentedColormap.from_list("easyiec_seq", ["#CFE3F3", "#7FB2DA", BRAND, NAVY])
BRAND_HEAT = mcolors.LinearSegmentedColormap.from_list("easyiec_heat", ["#FFFFFF", "#CFE3F3", "#7FB2DA", BRAND, NAVY])
DIVERGING = mcolors.LinearSegmentedColormap.from_list("easyiec_div", ["#D55E00", "#F3E6DC", "#FFFFFF", "#DCE7F2", "#0072B2"])

ORIGIN_COLORS = {"init": GRAY, "seed": "#56B4E9", "immigrant": "#B0BEC5", "crossover": "#0072B2", "mutation": "#56B4E9",
                 "recombination": "#0072B2", "edit": EDITED, "cma": "#0072B2", "pso": "#E69F00", "de": "#009E73",
                 "map-elites": "#8C6BB1", "novelty": "#CC79A7", "pbo": "#1B9E9E", "line": "#1B9E9E",
                 "gallery": "#1B9E9E", "nsga2": "#5A8F29", "llm": "#C2185B"}


def ax_or_new(ax=None, figsize=(6.4, 4.2)):
    if ax is None:
        _, ax = plt.subplots(figsize=figsize)
    return ax


def despine(ax, keep=("left", "bottom")):
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in keep)
    ax.tick_params(colors=INK, labelsize=8)
    return ax


def clean(ax):
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    return ax


def color_for(k: int) -> str:
    return CATEGORICAL[k % len(CATEGORICAL)]
