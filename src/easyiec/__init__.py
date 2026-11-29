"""easyiec — interactive evolutionary computation with human, simulated and AI evaluators.

The successor of the EASY-IEC MATLAB toolbox (Madár, Abonyi and Szeifert,
2005), extended with modern interactive search algorithms, preference
learning, LLM/VLM judges, panels and risk-controlled human escalation, and with
tools to validate, benchmark and visualize interactive optimization processes.
"""

from . import core, evaluators, imaging, preference, strategies
from .core import Box, Budget, Feedback, Individual, NeedsHuman, Problem, Query, Result, Session, run
from .evaluators import SimulatedUser

__version__ = "1.0"

__all__ = ["Box", "Individual", "Query", "Feedback", "NeedsHuman", "Problem", "Session", "Budget", "Result", "run",
           "SimulatedUser", "core", "strategies", "evaluators", "preference", "imaging", "__version__"]


def __getattr__(name):  # lazy subpackages with heavier imports
    import importlib
    if name in ("problems", "validation", "viz", "ui", "llm", "compat", "benchmark"):
        mod = importlib.import_module(f".{name}" if name != "llm" else ".evaluators.llm", __name__)
        globals()[name] = mod
        return mod
    raise AttributeError(f"module 'easyiec' has no attribute {name!r}")
