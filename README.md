<p align="center"><img src="https://raw.githubusercontent.com/ComplexSystemsIntelligence/easyiec/main/docs/_static/banner.png" alt="easyiec: interactive evolutionary computation with human, simulated and AI evaluators"></p>

# easyiec: interactive evolutionary computation with human, simulated and AI evaluators

[![docs](https://img.shields.io/badge/docs-gallery%20%2B%20API-285780)](https://complexsystemsintelligence.github.io/easyiec)
[![book](https://img.shields.io/badge/book-PDF%20%C2%B7%20web-D55E00)](https://complexsystemsintelligence.github.io/easyiec/book.html)
[![PyPI](https://img.shields.io/pypi/v/easyiec?color=285780)](https://pypi.org/project/easyiec/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24648438.svg)](https://doi.org/10.5281/zenodo.24648438)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/ComplexSystemsIntelligence/easyiec/blob/main/LICENSE)

**easyiec** optimizes things whose quality is judged rather than computed — a
controller response, a fermentation profile, a photo grading, a fractal, a
colour palette, a melody, a slogan. In *interactive evolutionary computation*
(IEC) the fitness function of an evolutionary algorithm is replaced by an
evaluator who looks at the candidates and chooses (Takagi, 2001). The package is
the Python successor of the EASY-IEC MATLAB toolbox (Madár, Abonyi and Szeifert,
[Comput. Chem. Eng. 29(7), 2005](https://doi.org/10.1016/j.compchemeng.2004.12.009)),
extended in three directions:

How does easyiec compare with other packages for interactive evolutionary computation? See [choosing a package](https://complexsystemsintelligence.github.io/easyiec/choosing.html).

1. **Algorithms** — interactive GA, self-adaptive ES (the EASY-IEC algorithm),
   CMA-ES, interactive PSO (Madár et al., 2005), pairwise differential evolution,
   the Blind Watchmaker, interactive MAP-Elites, novelty-filtered IEC,
   reference-point NSGA-II, preferential Bayesian optimization, sequential line
   search and sequential gallery, surrogate-assisted fatigue reduction, verbal
   steering with fuzzy linguistic hedges and Lamarckian direct manipulation.
2. **Evaluators** — people (Jupyter/Colab gallery, desktop matplotlib gallery,
   console), simulated users with known ground truth (Thurstone/BTL noise,
   fatigue, lapses, position bias, drift), metric evaluators, **LLM and VLM
   judges** (Claude, OpenAI-compatible, Gemini, Ollama; offline mock),
   persona panels and **hybrid evaluation that escalates uncertain queries to a
   person under a calibrated risk-control policy**.
3. **Evaluation science** — agreement statistics, judge diagnostics (swap test,
   transitivity, self-consistency, calibration), **psychometric audits of AI
   judges**, the alternative annotator test, prediction-powered inference,
   factorial benchmarks with simulated users, statistical comparison and some
   twenty visualizations of IEC processes, plus HTML session reports.

| Module | Contents |
|---|---|
| `easyiec.core` | `Box` search spaces, `Individual`, `Query`/`Feedback` with seven protocols (select, rank, rate, pairs, best–worst, line, edit), `Problem`, `Session` with budgets, oracles and complete logs |
| `easyiec.strategies` | `InteractiveGA`, `InteractiveES`, `EasyIEC`, `Watchmaker`, `InteractiveCMAES`, `InteractivePSO`, `InteractiveDE`, `InteractiveMAPElites`, `NoveltyIEC`, `InteractiveNSGA2`, `PreferentialBO`, `SequentialLineSearch`, `SequentialGallery`, `SurrogateAssisted`, `RandomSearch` |
| `easyiec.preference` | Bradley–Terry (linear, random-feature), GP preference learning (Laplace), Borda, Copeland, Kemeny, Elo, cyclic triads |
| `easyiec.evaluators` | `SimulatedUser`, `MetricEvaluator`, `LLMJudge`, `Panel`, `PersonaPanel`, `EscalationEvaluator`, `HumanProxy`, `ConsoleEvaluator`, `VerbalSteering`, API clients with disk cache |
| `easyiec.problems` | 25 problems: PID and CSTR (PID/DMC) tuning, beer fermentation, fuzzy partitions, path planning, photo enhancement, segmentation with ground truth, Julia sets, attractors, IFS, fractal flames, CPPN images, harmonographs, biomorphs, L-systems, cellular automata, superformula logos, palettes, chart styles, Chernoff faces, network drawings, melodies, slogans, synthetic landscapes |
| `easyiec.validation` | Kendall, Spearman, RBO, Cohen/Fleiss κ, Krippendorff α, Kendall W, ICC; position consistency and bias, self-consistency, transitivity, psychometric audit, calibration; alt-test, PPI; curves, burden, diversity; bootstrap, A12, Holm, Friedman–Nemenyi; `run_benchmark`, `compare_evaluators` |
| `easyiec.viz` | galleries, film strips, genealogies, lineages, PCA/MDS/t-SNE maps, anytime curves, gene trajectories, preference landscapes, Pareto fronts, strategy states, agreement heatmaps, psychometric curves, position bias, escalation timelines, calibration, critical-difference diagrams, GIF animations, HTML reports |
| `easyiec.ui` | `JupyterGallery` (ipywidgets, AI prefill, gene editor), `MatplotlibGallery` (EASY-IEC-style figure, draggable knots) |
| `easyiec.compat` | the MATLAB workflow: `popu_init`, user functions, `ies_main` |

## Installation

```bash
pip install easyiec
pip install "easyiec[all]"     # + ipywidgets, scikit-learn, scikit-image
```

Python ≥ 3.10; depends on numpy, scipy, matplotlib, pandas, networkx and Pillow.
The LLM clients use only the standard library.

## Quick start

```python
import easyiec as ei
from easyiec.problems import JuliaSet, BeerFermentation
from easyiec.strategies import InteractiveGA, InteractiveCMAES

# 1) you are the evaluator (Jupyter, JupyterLab, VS Code, Colab)
ei.ui.JupyterGallery(JuliaSet(), InteractiveGA(pop_size=9))

# 2) a simulated user with a hidden target: reproducible benchmarks with ground truth
p = BeerFermentation()
user = ei.SimulatedUser(p, target="default", noise=0.05, fatigue=0.5, seed=1)
res = ei.run(p, InteractiveCMAES(), user, generations=20, seed=1)
print(res.best_true, p.describe(res.best.genome))

# 3) an LLM/VLM judge (Claude), debiased by presentation-order swaps
from easyiec.evaluators import AnthropicClient, LLMJudge
judge = LLMJudge(AnthropicClient("claude-sonnet-5-5"), JuliaSet(),
                 goal="an intricate, glowing spiral in cool colours")
res = ei.run(JuliaSet(), InteractiveGA(), judge, generations=10)

# 4) the AI answers, people are asked only when the AI is unsure
from easyiec.evaluators import EscalationEvaluator, HumanProxy
hybrid = EscalationEvaluator(judge, HumanProxy(), policy="rate", target_rate=0.25)
# policy="risk" with calibration labels keeps the AI-only disagreement below a tolerance
ei.ui.JupyterGallery(JuliaSet(), InteractiveGA(), evaluator=hybrid)
```

Validate a judge before trusting it:

```python
from easyiec.validation import audit_judge, psychometric_audit
audit = audit_judge(judge, JuliaSet(), goal="Choose the more beautiful fractal.")
psy = psychometric_audit(judge, JuliaSet(), "brightness", goal="Choose the brighter image.")
ei.viz.plot_psychometric(psy)
```

## Documentation and book

* Documentation, example gallery and API reference: <https://complexsystemsintelligence.github.io/easyiec>
* The companion book, *Interactive Evolutionary Computation in Python: Human,
  Simulated and AI Evaluators — The easyiec toolbox* (CC BY 4.0):
  [PDF](https://complexsystemsintelligence.github.io/easyiec/easyiec-book.pdf),
  [web edition](https://complexsystemsintelligence.github.io/easyiec/book/index.html)

## Citing

If you use easyiec, please cite the software, archived on Zenodo
([doi:10.5281/zenodo.24648438](https://doi.org/10.5281/zenodo.24648438) for version 1.0,
[doi:10.5281/zenodo.24648438](https://doi.org/10.5281/zenodo.24648438) for all versions; see `CITATION.cff`), and the
original publications of the methods you use; the EASY-IEC method itself:

> Madár, J., Abonyi, J., Szeifert, F. (2005). Interactive evolutionary
> computation in process engineering. *Computers & Chemical Engineering*,
> 29(7), 1591–1597. https://doi.org/10.1016/j.compchemeng.2004.12.009

## Acknowledgement

The development was supported by the National Research, Development and
Innovation Office of Hungary (NKFIH, OTKA 143482).

## License

MIT (software); the book is CC BY 4.0.
