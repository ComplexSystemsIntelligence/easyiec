> Sequential line search (Koyama, Sato, Sakamoto and Igarashi, 2017). Each query shows n_samples candidates evenly spaced on the segment from the incumbent to the expected-improvement maximizer;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialLineSearch.html

# easyiec.strategies.SequentialLineSearch

classeasyiec.strategies.SequentialLineSearch(*n_samples=7*, *model=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/bayesian.html#SequentialLineSearch)

Bases: `_GPPrefStrategy`

Sequential line search (Koyama, Sato, Sakamoto and Igarashi, 2017).

Each query shows `n_samples` candidates evenly spaced on the segment from the incumbent to the expected-improvement maximizer; the evaluator chooses one (a one-dimensional slider). The choice is recorded as preferred to the other samples of the line, the GP preference model is updated and the chosen point becomes the next incumbent.

## Examples using `easyiec.strategies.SequentialLineSearch`

!

[Preferential Bayesian optimization, line search and gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html)

Preferential Bayesian optimization, line search and gallery
