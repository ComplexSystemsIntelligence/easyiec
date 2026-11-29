# easyiec — design contract

This document is the single source of truth for notation, API conventions and
code organisation. Every module, docstring, example and book chapter follows it.
The visual identity and the book conventions are shared with the sister projects
`fuzzyclust`, `graphclust`, `nocad`, `hatvis` and `spmviz` (ComplexSystemsIntelligence).

## 1. Unified notation

| Symbol | Meaning | Code name |
|---|---|---|
| $\mathcal X=[\mathbf l,\mathbf u]$ | search space (box of real, integer, categorical genes) | `Box` |
| $d$ | number of genes | `space.dim` |
| $\mathbf x\in\mathcal X$ | genome in natural units | `Individual.genome` |
| $\mathbf z=\mathcal T^{-1}(\mathbf x)\in[0,1]^d$ | normalized genome (affine or logarithmic map) | `space.normalize(x)` |
| $\phi(\mathbf x)$ | phenotype (image, curves, text, sound) | `problem.to_image`, `render`, `describe` |
| $\mathbf f(\mathbf x)\in[0,1]^p$ | phenotype features ("psychological space") | `problem.features(x)` |
| $u(\mathbf x)\in[0,1]$ | hidden utility of an evaluator (ground truth of benchmarks) | `SimulatedUser.true_utility` |
| $\tilde u=u+\varepsilon$ | perceived utility, $\varepsilon\sim\mathcal N(0,\sigma_t^2)$ (Thurstone) or Gumbel (BTL) | `SimulatedUser._perceive` |
| $\sigma_t=\sigma_0(1+\gamma t/T_f)$ | fatigue model | `noise`, `fatigue`, `fatigue_scale` |
| $Q=(\text{kind},\{\mathbf x_i\}_{i=1}^n)$ | query | `Query` |
| $F$ | feedback (answer) | `Feedback` |
| $\mathbf x_a\succ\mathbf x_b$ | preference (winner, loser, weight) | `feedback.to_pairs(query)` |
| $\lambda$ | candidates per query (gallery size) | `pop_size` |
| $\mu$ | chosen candidates (parents) | `feedback.chosen(query)` |
| $\boldsymbol\sigma$ | ES step sizes / CMA-ES global step | `params["sigma"]`, `strategy.sigma` |
| $\pi_i,\ s_i=\log\pi_i$ | Bradley–Terry strengths | `bt_scores` |
| $f\sim\mathcal{GP}(0,k)$ | latent utility of preference learning | `GPPreference` |
| $\upsilon\in[0,1]$ | uncertainty of an answer | `feedback.uncertainty` |
| $\tau$ | escalation threshold | `EscalationEvaluator.tau` |
| $\varepsilon,\delta$ | tolerated AI–human disagreement, confidence level | `epsilon`, `delta` |
| $\Delta$ | attribute difference in psychometric audits | `psychometric_audit` |
| $\alpha,\beta,\lambda_\ell$ | psychometric location, slope, lapse | `PsychometricResult` |

Conventions:
* Genomes are stored in natural units; strategies work in the unit cube.
* Identifiers are unique within a session; edits create new individuals with
  `origin="edit"` and `meta["edited_from"]`.
* Utilities, uncertainties, agreements and image features are in $[0,1]$.

## 2. API contract

* `Problem` — `space` (or `representation`), `render`/`to_image`/`describe`,
  `features`, optional `objectives`/`objective_senses`, `utility`,
  `edit_handles`/`apply_edit`, `semantic_axes`, `presets`.
* `Strategy` — `setup(problem, rng, ids, initial)`, `ask() -> Query`,
  `tell(feedback, query)`, `best()`, `population()`, `steer(direction)`.
* `Evaluator` — `evaluate(query) -> Feedback`; optional `attach(session)`,
  `true_utility(genome)`; people raise `NeedsHuman` in event-driven front ends.
* `Session` — owns the log; `ask`, `tell`, `step`, `run`, `result`, `save`;
  `easyiec.run(problem, strategy, evaluator, generations)` is the one-liner.
* Every `plot_*` returns the matplotlib `Axes` (or `Figure`) and accepts `ax=`.
* LLM clients take an `LLMRequest` and return an `LLMResponse`; they never log
  keys and add no dependency beyond the standard library.

## 3. Code organisation

| Module | Contents |
|---|---|
| `easyiec.core` | spaces, individuals, queries/feedback, problems, sessions, logs, operators |
| `easyiec.strategies` | interactive search algorithms |
| `easyiec.preference` | preference models and aggregation |
| `easyiec.evaluators` | simulated users, metric, LLM judges and clients, panels, hybrid escalation, people, verbal steering |
| `easyiec.problems` | problem library |
| `easyiec.validation` | agreement, judge diagnostics and audits, inference, run measures, statistics, experiment drivers |
| `easyiec.viz` | process and evaluation figures, animations, HTML reports |
| `easyiec.ui` | Jupyter and matplotlib front ends, shared controller |
| `easyiec.compat` | EASY-IEC MATLAB workflow |
