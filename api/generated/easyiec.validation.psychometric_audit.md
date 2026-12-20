> Measure how well an evaluator discriminates a controlled attribute. Asked pairs queries with the given goal. genome -> value (larger = more of the attribute) or the name of a phenotype feature (problem.feature_names).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.psychometric_audit.html

# easyiec.validation.psychometric_audit

easyiec.validation.psychometric_audit(*evaluator*, *problem*, *attribute*, ***, *goal*, *n_levels=6*, *per_level=10*, *pool=300*, *seed=0*, *batch=5*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/judges.html#psychometric_audit)

Measure how well an evaluator discriminates a controlled attribute.

Parameters:

**evaluator**`Evaluator`

Asked `pairs` queries with the given `goal`.

**problem**`Problem`

**attribute**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable) or [`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

`genome->value` (larger = more of the attribute) or the name of a phenotype feature (`problem.feature_names`).

**goal**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Instruction naming the attribute (“Choose the brighter image”).

**n_levels, per_level**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Difference levels (quantile bins of [|Δattribute|]) and duels per level.

**pool**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Random genomes from which the duels are drawn.

Returns:

[`PsychometricResult`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.PsychometricResult.html#easyiec.validation.PsychometricResult)

## Examples using `easyiec.validation.psychometric_audit`

!

[Psychometric audit: how small a difference can the judge see?](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_02_psychometric.html)

Psychometric audit: how small a difference can the judge see?

!

[Validating Claude as a judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_02_validation_study.html)

Validating Claude as a judge
