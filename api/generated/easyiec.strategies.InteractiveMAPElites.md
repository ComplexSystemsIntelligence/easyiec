> The behaviour space is the problem’s 2-D descriptor() discretized into bins × bins cells. Offspring that land in empty cells enter the archive without any evaluation (a large saving of human effort);

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveMAPElites.html

# easyiec.strategies.InteractiveMAPElites

classeasyiec.strategies.InteractiveMAPElites(*bins=6*, *batch=12*, *n_init=24*, *sigma=0.1*, *crossover_rate=0.3*, *max_pairs=6*, *gallery=9*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/diversity.html#InteractiveMAPElites)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive MAP-Elites.

The behaviour space is the problem’s 2-D `descriptor()` discretized into `bins×bins` cells. Offspring that land in empty cells enter the archive without any evaluation (a large saving of human effort); offspring that land in occupied cells are asked as duels against the resident elite. When a generation produces no duel, the evaluator is shown a sample of elites to mark favourites, which are then preferred as parents.

Parameters:

**bins**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Cells per descriptor axis.

**batch**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Offspring per generation.

**n_init**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Random individuals that seed the archive.

**sigma**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Mutation step in the unit cube.

**max_pairs**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Upper bound of duels per query.

coverage()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/diversity.html#InteractiveMAPElites.coverage)

Fraction of filled cells.

## Examples using `easyiec.strategies.InteractiveMAPElites`

!

[Interactive MAP-Elites: a diverse archive instead of one winner](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_04_map_elites.html)

Interactive MAP-Elites: a diverse archive instead of one winner

!

[Generative art: CPPNs, harmonographs, superformula and cellular automata](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_02_generative_art.html)

Generative art: CPPNs, harmonographs, superformula and cellular automata
