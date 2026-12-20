> Deterministic evaluator from a numeric criterion (computational aesthetics, KPIs). genome -> score or {feature_name: weight} over problem.features (a weighted-feature aesthetic measure).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MetricEvaluator.html

# easyiec.evaluators.MetricEvaluator

classeasyiec.evaluators.MetricEvaluator(*problem*, *metric*, *name='metric'*, *noise=0.0*, *seed=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/base.html#MetricEvaluator)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Deterministic evaluator from a numeric criterion (computational aesthetics, KPIs).

Parameters:

**problem**`Problem`

**metric**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable) or [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`genome->score` or `{feature_name:weight}` over `problem.features` (a weighted-feature aesthetic measure).

## Examples using `easyiec.evaluators.MetricEvaluator`

!

[From the MATLAB toolbox: the popu workflow](https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_05_matlab_workflow.html)

From the MATLAB toolbox: the popu workflow
