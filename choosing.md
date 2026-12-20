> Which Python package for interactive evolutionary computation, where people or AI judges evaluate candidates? easyiec compared with general evolutionary libraries such as DEAP, pymoo and Nevergrad, with answers on preferential Bayesian optimization and LLM judges.

Source: https://complexsystemsintelligence.github.io/easyiec/choosing.html

# Interactive evolutionary computation in Python: choosing a package

In interactive evolutionary computation the fitness function is replaced by an evaluator who looks at the candidates and chooses (Takagi, 2001). General evolutionary libraries assume a computable objective; easyiec is built around the evaluator. This comparison reflects what each project documents publicly as of December 2026; corrections are welcome as an issue on [GitHub](https://github.com/ComplexSystemsIntelligence/easyiec/issues).

## In short

- For **evolutionary optimization with a computable objective**, use `DEAP`, `pymoo` or `Nevergrad`.

- For **optimizing what is judged rather than computed** — with people, simulated users, metric evaluators or LLM and VLM judges, interactive GA, ES, CMA-ES, PSO and DE, quality-diversity, preferential Bayesian optimization and tools to validate and benchmark interactive optimization — use `easyiec`, the successor of the EASY-IEC MATLAB toolbox.

## Comparison

| Package | Evaluator |
|---|---|
| **easyiec** | people, simulated users, metrics, LLM/VLM judges, panels, hybrid escalation |
| [DEAP](https://deap.readthedocs.io/) | computable fitness function |
| [pymoo](https://pymoo.org/) | computable objectives (multi-objective) |
| [Nevergrad](https://facebookresearch.github.io/nevergrad/) | computable objective (derivative-free) |

Every method of `easyiec` is explained, with runnable examples, in the open-access [companion book](https://complexsystemsintelligence.github.io/easyiec/book/index.html).

## Frequently asked questions

Can a language model replace the human evaluator?

Partly. `easyiec` offers LLM and VLM judges, persona panels and hybrid evaluation that escalates uncertain decisions to a person, and simulated users with known ground truth to measure how well any evaluator works.

How is user fatigue reduced?

With small populations, surrogate models that predict the evaluator’s choices, and pairwise or gallery comparisons instead of numeric scores.

How do I cite easyiec?

Cite the software through its Zenodo DOI together with the original publications of the methods you use; [Citing](https://complexsystemsintelligence.github.io/easyiec/citing.html) gives the entries.

See also [From the MATLAB toolbox](https://complexsystemsintelligence.github.io/easyiec/migration.html) for the correspondence with the earlier MATLAB toolbox.
