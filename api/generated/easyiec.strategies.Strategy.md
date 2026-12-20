> Base class of interactive strategies. A strategy proposes candidates with ask() (a Query) and learns from the answer with tell(). Real-coded strategies work in the unit cube of problem.space;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html

# easyiec.strategies.Strategy

classeasyiec.strategies.Strategy(*pop_size=9*, *protocol=None*, *n_select=None*, *scale=(1.0,10.0)*, *steer_decay=0.5*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Base class of interactive strategies.

A strategy proposes candidates with `ask()` (a `Query`) and learns from the answer with `tell()`. Real-coded strategies work in the unit cube of `problem.space`; strategies that only use variation operators ([`InteractiveGA`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA), [`Watchmaker`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Watchmaker.html#easyiec.strategies.Watchmaker), [`InteractiveMAPElites`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveMAPElites.html#easyiec.strategies.InteractiveMAPElites), [`NoveltyIEC`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.NoveltyIEC.html#easyiec.strategies.NoveltyIEC), [`RandomSearch`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)) also accept structured genomes through `problem.representation`.

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Candidates per query (the gallery size).

**protocol**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Feedback protocol requested from the evaluator (default: the strategy’s `protocol`).

**n_select**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Number of candidates to choose in `select` queries (`None`: free).

**scale**([`float`](https://docs.python.org/3/builtins/functions.html#float), [`float`](https://docs.python.org/3/builtins/functions.html#float))

Rating scale of `rate` queries.

**steer_decay**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Multiplicative decay per generation of a verbal-steering bias.

new(*z=None*, *genome=None*, *parents=()*, *origin='init'*, *params=None*, *generation=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy.new)

Create an individual from a unit-cube point `z` or a genome.

resolved(*feedback*, *query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy.resolved)

`{id:individual}` for the query items with edits substituted (Lamarckian).

setup(*problem*, *rng=None*, *ids=None*, *initial=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy.setup)

Bind to a problem; called by `Session`.

steer(*direction*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy.steer)

Add a verbal-steering bias (unit-cube displacement) to new offspring.

z(*ind*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/base.html#Strategy.z)

Normalized genome of a real-coded individual (cached).
