"""Interactive search strategies (ask–tell)."""

from .base import Strategy
from .bayesian import PreferentialBO, SequentialGallery, SequentialLineSearch
from .continuous import InteractiveCMAES, InteractiveDE, InteractivePSO
from .diversity import InteractiveMAPElites, NoveltyIEC
from .evolutionary import EasyIEC, InteractiveES, InteractiveGA, RandomSearch, Watchmaker
from .multiobjective import InteractiveNSGA2
from .surrogate import SurrogateAssisted

__all__ = ["Strategy", "InteractiveGA", "InteractiveES", "EasyIEC", "Watchmaker", "RandomSearch",
           "InteractiveCMAES", "InteractivePSO", "InteractiveDE", "InteractiveMAPElites", "NoveltyIEC",
           "InteractiveNSGA2", "PreferentialBO", "SequentialLineSearch", "SequentialGallery", "SurrogateAssisted",
           "STRATEGIES"]

#: name → class, used by benchmarks and the command line
STRATEGIES = {
    "ga": InteractiveGA, "es": InteractiveES, "easyiec": EasyIEC, "watchmaker": Watchmaker, "random": RandomSearch,
    "cmaes": InteractiveCMAES, "pso": InteractivePSO, "de": InteractiveDE, "map-elites": InteractiveMAPElites,
    "novelty": NoveltyIEC, "nsga2": InteractiveNSGA2, "pbo": PreferentialBO, "sls": SequentialLineSearch,
    "gallery": SequentialGallery,
}
