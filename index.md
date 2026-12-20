> Interactive evolutionary computation with human, simulated and AI evaluators: interactive GA/ES/CMA-ES/PSO/DE, quality-diversity, preferential Bayesian optimization, LLM/VLM judges, panels, risk-controlled human escalation, and tools to validate, benchmark and visualize interactive optimization — the successor of the EASY-IEC MATLAB toolbox.

Source: https://complexsystemsintelligence.github.io/easyiec/

# easyiec: interactive evolutionary computation with human, simulated and AI evaluators

![easyiec](https://complexsystemsintelligence.github.io/easyiec/_images/banner.png)

**easyiec** optimizes things whose quality is judged rather than computed — a controller response, a fermentation profile, a photo grading, a fractal, a colour palette, a melody, a slogan. An evolutionary algorithm proposes candidates, an evaluator chooses among them. The package is the Python successor of the EASY-IEC MATLAB toolbox (Madár, Abonyi and Szeifert, 2005) and extends it with a broad set of interactive algorithms, with evaluators that range from people to simulated users and vision–language models, and with the statistics needed to decide whether an AI judge may stand in for people.

Seven ways to answer

Select, rank, rate, pairs, best–worst, slider and direct edits; every answer becomes weighted pairwise preferences.

[Seven ways to answer: feedback protocols](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_02_protocols.html)

Interactive algorithms

GA, the EASY-IEC evolution strategy, CMA-ES, PSO, pairwise DE, MAP-Elites, NSGA-II, preferential BO, sequential line search and gallery, surrogates.

[Interactive algorithms](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/index.html)

AI judges

Claude, OpenAI-compatible, Gemini and Ollama models judge images and texts with order debiasing, JSON answers, rationales and a disk cache.

[An AI judge in the loop: prompts, images and debiasing](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_02_llm_judge.html)

Hybrid evaluation

The AI answers, a person decides when the AI is unsure — under a fixed, a rate-controlled or a calibrated risk-control threshold.

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Validating evaluators

Psychometric audits, swap and transitivity tests, the alternative annotator test, prediction-powered inference, judge-substitution studies.

[Validation and benchmarking](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/index.html)

Simulated users

Thurstonian and BTL choice models with fatigue, lapses, position bias, drift, comments and edits: benchmarks with a known ground truth.

[Simulated users: benchmarking with a known ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_01_simulated_users.html)

25 problems

PID and CSTR control, beer fermentation, fuzzy partitions, paths, photo enhancement, segmentation, fractals, CPPNs, design, music, text.

[Search spaces and the problem zoo](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_03_problem_zoo.html)

Notebook galleries

Click through galleries in Jupyter or Colab, with AI suggestions, a gene editor and comments such as “much brighter, slightly less contrast”.

[AI judges, people and notebooks](https://complexsystemsintelligence.github.io/easyiec/llm.html)

The book

*Interactive Evolutionary Computation in Python*: methods, algorithms, validation and case studies in one notation (CC BY 4.0).

[The book](https://complexsystemsintelligence.github.io/easyiec/book.html)

## A first session

```python
import easyiec as ei
from easyiec.problems import JuliaSet
from easyiec.strategies import InteractiveGA

ei.ui.JupyterGallery(JuliaSet(), InteractiveGA(pop_size=9))      # you choose

user = ei.SimulatedUser(JuliaSet(), target="random", seed=1)     # or a simulated user
result = ei.run(JuliaSet(), InteractiveGA(), user, generations=12, seed=1)
ei.viz.plot_anytime(result)

```
