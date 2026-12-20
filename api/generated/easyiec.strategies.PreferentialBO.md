> Preferential Bayesian optimization with duels against the incumbent. Duels per query (batch PBO: the incumbent against the n_pairs best, mutually distant acquisition maximizers).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html

# easyiec.strategies.PreferentialBO

classeasyiec.strategies.PreferentialBO(*n_pairs=1*, *acquisition='thompson'*, *model=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/bayesian.html#PreferentialBO)

Bases: `_GPPrefStrategy`

Preferential Bayesian optimization with duels against the incumbent.

Parameters:

**n_pairs**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Duels per query (batch PBO: the incumbent against the `n_pairs` best, mutually distant acquisition maximizers).

**acquisition**{“thompson”, “ei”, “ucb”}

`"thompson"` draws one independent sample of the posterior marginal at each candidate (a cheap approximation of Thompson sampling); `"ei"` maximizes expected improvement over the incumbent’s posterior mean; `"ucb"` the upper confidence bound.

**model**`PreferenceModel`, `optional`

Default [`GPPreference`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.GPPreference.html#easyiec.preference.GPPreference).

## Examples using `easyiec.strategies.PreferentialBO`

!

[Preferential Bayesian optimization, line search and gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html)

Preferential Bayesian optimization, line search and gallery

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session
