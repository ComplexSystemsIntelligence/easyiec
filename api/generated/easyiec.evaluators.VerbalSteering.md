> Convert comments into unit-cube directions. Supplies semantic_axes and the search space. Use a language model when no lexical axis matches (or always, with prefer_llm=True).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.VerbalSteering.html

# easyiec.evaluators.VerbalSteering

classeasyiec.evaluators.VerbalSteering(*problem*, *client=None*, *step=0.12*, *prefer_llm=False*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/steering.html#VerbalSteering)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Convert comments into unit-cube directions.

Parameters:

**problem**`Problem`

Supplies `semantic_axes` and the search space.

**client**`LLMClient`, `optional`

Use a language model when no lexical axis matches (or always, with `prefer_llm=True`).

**step**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Length of a unit (unhedged) move in the unit cube.

direction(*comment*, *query=None*, *feedback=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/steering.html#VerbalSteering.direction)

Direction for `comment` (`None` when nothing could be understood).

## Examples using `easyiec.evaluators.VerbalSteering`

!

[Verbal steering: “much brighter, slightly less saturated”](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_05_verbal_steering.html)

Verbal steering: "much brighter, slightly less saturated"
