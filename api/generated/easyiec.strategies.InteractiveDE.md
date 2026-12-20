> Interactive differential evolution with pairwise trial-versus-target duels. Each generation builds one trial vector per target (DE/rand/1/bin or DE/current-to-best/1/bin; Storn and Price, 1997).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html

# easyiec.strategies.InteractiveDE

classeasyiec.strategies.InteractiveDE(*pop_size=8*, *F=0.6*, *CR=0.9*, *variant='rand/1'*, *pairs_per_query=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/continuous.html#InteractiveDE)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive differential evolution with pairwise trial-versus-target duels.

Each generation builds one trial vector per target (DE/rand/1/bin or DE/current-to-best/1/bin; Storn and Price, 1997). Classical DE replaces a target if its trial is not worse, i.e. it only needs *pairwise* judgments, which people and LLM judges give most reliably. The duels of a generation are asked in one `pairs` query (or in chunks of `pairs_per_query`).

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of targets.

**F, CR**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Differential weight and crossover rate.

**variant**{“rand/1”, “current-to-best/1”}

**pairs_per_query**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Split the duels of a generation over several queries.

## Examples using `easyiec.strategies.InteractiveDE`

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users
