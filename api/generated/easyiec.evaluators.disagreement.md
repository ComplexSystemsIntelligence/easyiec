> Protocol-aware disagreement in [0, 1] between two answers to query. select: 1 − Jaccard of the chosen sets; rank: (1 − Kendall τ)/2; rate: mean absolute difference over the scale;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.disagreement.html

# easyiec.evaluators.disagreement

easyiec.evaluators.disagreement(*query*, *a*, *b*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/hybrid.html#disagreement)

Protocol-aware disagreement in `[0,1]` between two answers to `query`.

`select`: 1 − Jaccard of the chosen sets; `rank`: (1 − Kendall τ)/2; `rate`: mean absolute difference over the scale; `pairs`: share of duels decided differently (ties count half); `best_worst`: 0.5·[best differs] + 0.5·[worst differs]; `line`: index distance over the slider length.

## Examples using `easyiec.evaluators.disagreement`

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases
