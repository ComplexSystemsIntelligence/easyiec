> Ask the same random queries to several evaluators and compare their answers. Query design (kind="pairs" asks n_items // 2 duels per query). Evaluator taken as the gold standard (e.g. "human").

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.compare_evaluators.html

# easyiec.validation.compare_evaluators

easyiec.validation.compare_evaluators(*problem*, *evaluators*, ***, *n_queries=20*, *kind='pairs'*, *n_items=6*, *reference=None*, *oracle=None*, *seed=0*, *genomes=None*, *goal=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/experiments.html#compare_evaluators)

Ask the same random queries to several evaluators and compare their answers.

Parameters:

**problem**`Problem`

**evaluators**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{name:Evaluator}`.

**n_queries, kind, n_items**[`int`](https://docs.python.org/3/builtins/functions.html#int), [`str`](https://docs.python.org/3/builtins/stdtypes.html#str), [`int`](https://docs.python.org/3/builtins/functions.html#int)

Query design (`kind="pairs"` asks `n_items//2` duels per query).

**reference**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Evaluator taken as the gold standard (e.g. `"human"`).

**oracle**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

Ground-truth utility; adds each evaluator’s accuracy (agreement with a noise-free answer) and the AUROC of its uncertainty for predicting its errors.

## Examples using `easyiec.validation.compare_evaluators`

!

[A judge-substitution study](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html)

A judge-substitution study
