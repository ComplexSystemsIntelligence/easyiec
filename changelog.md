> Release history of easyiec: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/easyiec/changelog.html

# Changelog

## Changelog

### 1.0 (2026-11-29) — first release

- The Python successor of the EASY-IEC MATLAB toolbox (Madár, Abonyi and Szeifert, 2005): the self-adaptive interactive evolution strategy with parents and kept offspring (`EasyIEC`), direct manipulation of candidates (Lamarckian edits, draggable knots), the `popu` workflow with user functions and `ies_main` (`easyiec.compat`), and interactive particle swarm optimization (`InteractivePSO`, Madár et al., ISDA 2005).

- Seven evaluation protocols with a common feedback model (select, rank, rate, pairs, best–worst, line, edit); every answer converts to weighted pairwise preferences and utilities, so any strategy accepts any evaluator.

- Fifteen strategies: interactive GA, ES, CMA-ES, PSO, DE (pairwise duels), Blind Watchmaker, MAP-Elites, novelty-filtered IEC, reference-point NSGA-II, preferential Bayesian optimization, sequential line search, sequential gallery, surrogate-assisted screening, random search; surrogate assistance in two modes (screening a larger pool, or pre-selecting each offspring among its mutants).

- Preference learning: linear and random-feature Bradley–Terry models, GP preference learning with Laplace’s method and evidence-based length-scale selection; Borda, Copeland, Kemeny, Elo and Bradley–Terry aggregation; cyclic-triad consistency.

- Evaluators: simulated users with known ground truth (Thurstone/BTL noise, fatigue, lapses, attention, position bias, rating compression, preference drift, satisficing, simulated edits); metric evaluators; LLM/VLM judges with presentation-order debiasing, structured JSON outputs, rationales and critiques; persona panels with measured disagreement; hybrid evaluation with uncertainty-based escalation under threshold, rate-control and risk-control policies with inverse-probability-weighted audits; the risk policy starts from calibration labels of an earlier session or study, can count elementary decisions (duels) as its sample size, and escalates every query when no threshold satisfies the risk bound.

- New: verbal steering — free-text comments (“much brighter, slightly less contrast”) become search directions through problem-specific semantic axes and fuzzy linguistic hedges, or through an LLM that maps comments to parameter changes; LLM critiques can steer the search automatically.

- New: psychometric audits of AI judges (Weibull 2AFC psychometric functions with lapse rate and 75 % discrimination threshold, difference levels concentrated near threshold), together with the swap test, transitivity, self-consistency, calibration, the alternative annotator test and prediction-powered inference.

- API clients for Anthropic Claude (Messages API, structured outputs, effort), OpenAI-compatible endpoints, Google Gemini and Ollama, with retries, cost accounting and a reproducible disk cache; an offline mock judge with controllable noise and biases.

- 25 problems from process control and engineering, image processing, generative art, artificial life, complex systems, graphic design, data visualization, network science, music and communication.

- Front ends: Jupyter/Colab gallery (AI prefill, gene editor, comments), desktop matplotlib gallery (EASY-IEC-style columns, Next/Stop/Edit, draggable handles), console.

- Validation and benchmarking: agreement statistics, run measures (anytime curves, effort, information bits, diversity), bootstrap, A12, Holm, Friedman–Nemenyi; factorial benchmarks with simulated users (seeded, so every run repeats exactly) and evaluator-comparison studies.

- About twenty visualizations, GIF animations and self-contained HTML session reports.

- Rendered images and phenotype features are cached per problem instance (simulated users, panels and archives ask for the same genome many times).

- Example gallery (38 scripts), Sphinx documentation, a Colab notebook for the Claude validation study, a factorial benchmark script and the companion book.

- Validation study with Claude Haiku 5.5 and Sonnet 5.5 (psychometric audits, swap test, judge substitution split into clear duels and near ties, closed-loop segmentation tuning, calibrated hybrid per model); measured results, tables and interpretation are in the book’s last chapter, and the cached responses make the study repeatable (about US$1.1 at list prices).
