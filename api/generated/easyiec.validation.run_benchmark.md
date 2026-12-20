> Run a factorial benchmark. {name: Problem or factory}. {name: factory} returning a fresh strategy. {name: factory(problem, seed) -> evaluator} (simulated users or any evaluator with a true_utility).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.run_benchmark.html

# easyiec.validation.run_benchmark

easyiec.validation.run_benchmark(*problems*, *strategies*, *users*, *seeds=range(0,5)*, ***, *generations=20*, *max_items=None*, *n_jobs=1*, *x='n_items'*, *verbose=False*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/validation/experiments.html#run_benchmark)

Run a factorial benchmark.

Parameters:

**problems**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{name:Problemorfactory}`.

**strategies**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{name:factory}` returning a fresh strategy.

**users**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{name:factory(problem,seed)->evaluator}` (simulated users or any evaluator with a `true_utility`).

**seeds**[iterable](https://docs.python.org/3/glossary.html#term-iterable)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

**generations, max_items**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Budget per run.

**n_jobs**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Worker processes (`concurrent.futures`); 1 runs sequentially.

Returns:

[`BenchmarkResult`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.BenchmarkResult.html#easyiec.validation.BenchmarkResult)

`results` (list of `Result`), `curves` (long table), `summary` (one row per run).

## Examples using `easyiec.validation.run_benchmark`

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[Fighting fatigue with a surrogate of the evaluator](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_06_surrogate.html)

Fighting fatigue with a surrogate of the evaluator

!

[Simulated users: benchmarking with a known ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_01_simulated_users.html)

Simulated users: benchmarking with a known ground truth

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users
