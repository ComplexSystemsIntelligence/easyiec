> Ask several evaluators and aggregate. Member weights (e.g. estimated reliabilities). Consensus of orders (used for select / rank). Panels: several evaluators, one decision

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html

# easyiec.evaluators.Panel

classeasyiec.evaluators.Panel(*members*, *weights=None*, *method='borda'*, *name='panel'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/panel.html#Panel)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Ask several evaluators and aggregate.

Parameters:

**members**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

**weights**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Member weights (e.g. estimated reliabilities).

**method**{“borda”, “bt”, “copeland”, “kemeny”}

Consensus of orders (used for `select`/`rank`).

**name**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

## Examples using `easyiec.evaluators.Panel`

!

[Panels: several evaluators, one decision](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_03_panels.html)

Panels: several evaluators, one decision

!

[A judge-substitution study](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html)

A judge-substitution study
