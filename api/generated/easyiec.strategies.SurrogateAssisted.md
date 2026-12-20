> Wrap a strategy with a preference-model pre-screen. The search engine; its pop_size is the pool size. Candidates shown to the evaluator per query. Default KernelBT (or LinearBT for fewer than 15 comparisons).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SurrogateAssisted.html

# easyiec.strategies.SurrogateAssisted

classeasyiec.strategies.SurrogateAssisted(*inner*, *n_show=6*, *model=None*, *explore=0.5*, *features='genome'*, *min_pairs=10*, *confidence=0.9*, *mode='screen'*, *n_candidates=4*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/surrogate.html#SurrogateAssisted)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Wrap a strategy with a preference-model pre-screen.

Parameters:

**inner**[`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

The search engine; its `pop_size` is the pool size.

**n_show**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Candidates shown to the evaluator per query.

**model**`PreferenceModel`, `optional`

Default [`KernelBT`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.preference.KernelBT.html#easyiec.preference.KernelBT) (or `LinearBT` for fewer than 15 comparisons).

**explore**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Weight of the predictive standard deviation in the screening score (upper confidence bound).

**features**{“genome”, “phenotype”}

Model inputs: normalized genomes or problem phenotype features.

**min_pairs**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Comparisons needed before the model is trusted.

**confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Pair duels whose model probability exceeds this value are decided without asking.

**mode**{“screen”, “preselect”}

`"screen"`: the inner population is a pool from which the `n_show` best-predicted candidates are shown, the others receive synthetic feedback (Llorà et al., 2005). `"preselect"`: the inner strategy keeps its own population size; every new offspring competes with `n_candidates-1` mutants of itself and only the best-predicted one is shown (pre-selection; Emmerich et al., 2002; Loshchilov et al., 2010).

**n_candidates**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Candidates per shown offspring in `"preselect"` mode.

setup(*problem*, *rng=None*, *ids=None*, *initial=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/surrogate.html#SurrogateAssisted.setup)

Bind to a problem; called by `Session`.

steer(*direction*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/surrogate.html#SurrogateAssisted.steer)

Add a verbal-steering bias (unit-cube displacement) to new offspring.

## Examples using `easyiec.strategies.SurrogateAssisted`

!

[Fighting fatigue with a surrogate of the evaluator](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_06_surrogate.html)

Fighting fatigue with a surrogate of the evaluator
