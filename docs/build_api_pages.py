"""Generate docs/api/*.rst (autosummary stubs) from the public API of every module."""

from __future__ import annotations

import importlib
import inspect
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent / "api"
ROOT.mkdir(exist_ok=True)

SECTIONS = [
    ("easyiec.core", "Core: spaces, queries, feedback, sessions",
     "Search spaces, individuals, the seven feedback protocols, the Problem interface, sessions, budgets and logs."),
    ("easyiec.strategies", "Interactive strategies",
     "GA, ES, EASY-IEC, Watchmaker, CMA-ES, PSO, DE, MAP-Elites, NoveltyIEC, NSGA-II, preferential BO, sequential "
     "line search and gallery, surrogate assistance."),
    ("easyiec.preference", "Preference learning",
     "Bradley-Terry models, Gaussian-process preference learning and rank aggregation."),
    ("easyiec.evaluators", "Evaluators",
     "Simulated users, metric evaluators, LLM and VLM judges and their API clients, panels, hybrid escalation, "
     "verbal steering, people."),
    ("easyiec.problems", "Problems", "The 25 problems of the package and the registry."),
    ("easyiec.validation", "Evaluation and validation",
     "Agreement statistics, judge diagnostics, psychometric audits, alt-test, PPI, run measures, statistics and "
     "experiment drivers."),
    ("easyiec.viz", "Visualization", "Galleries, process plots, evaluator diagnostics, animations and HTML reports."),
    ("easyiec.ui", "User interfaces", "Jupyter/Colab gallery, matplotlib gallery and the shared controller."),
    ("easyiec.compat", "MATLAB compatibility", "The popu workflow of the EASY-IEC MATLAB toolbox."),
    ("easyiec.imaging", "Imaging helpers", "Image conversion, grids, colour spaces and image features."),
]


def kind(obj):
    if inspect.isclass(obj):
        return "class"
    if callable(obj):
        return "function"
    return "data"


def main():
    index = ["API reference", "=" * 13, "",
             "The public API of ``easyiec`` by module. Strategies work in the unit cube and see the problem "
             "only through its search space; evaluators answer queries with feedback; the notation is the "
             "one of the :doc:`book <../book>`.", "",
             ".. toctree::", "   :maxdepth: 1", ""]
    for modname, title, blurb in SECTIONS:
        mod = importlib.import_module(modname)
        names = list(getattr(mod, "__all__", []))
        classes = [n for n in names if kind(getattr(mod, n)) == "class"]
        funcs = [n for n in names if kind(getattr(mod, n)) == "function"]
        data = [n for n in names if kind(getattr(mod, n)) == "data"]
        slug = modname.split(".")[-1]
        lines = [f"{title}", "=" * len(title), "", f".. currentmodule:: {modname}", "",
                 f".. automodule:: {modname}", "   :no-members:", "", blurb, ""]
        for heading, items, tmpl in [("Classes", classes, "autosummary/class.rst"),
                                     ("Functions", funcs, "autosummary/function.rst"), ("Constants", data, None)]:
            if not items:
                continue
            lines += [heading, "-" * len(heading), "", ".. autosummary::", "   :toctree: generated/"]
            if tmpl:
                lines.append(f"   :template: {tmpl}")
            lines.append("")
            lines += [f"   {n}" for n in items]
            lines.append("")
        (ROOT / f"{slug}.rst").write_text("\n".join(lines))
        index.append(f"   {slug}")
    (ROOT / "index.rst").write_text("\n".join(index) + "\n")
    print("api pages written")


if __name__ == "__main__":
    main()
