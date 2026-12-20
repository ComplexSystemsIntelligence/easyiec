> Interactive evolution strategy with self-adaptive step sizes. (μ/ρ, λ) (comma) or (μ/ρ + λ) (plus) selection where the evaluator determines the μ parents;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveES.html

# easyiec.strategies.InteractiveES

classeasyiec.strategies.InteractiveES(*pop_size=9*, *protocol=None*, *n_select=None*, *plus=True*, *recombination='intermediate'*, *rho=2*, *sigma0=0.15*, *init='uniform'*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/evolutionary.html#InteractiveES)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive evolution strategy with self-adaptive step sizes.

`(μ/ρ,λ)` (comma) or `(μ/ρ+λ)` (plus) selection where the evaluator determines the μ parents; every individual carries its own step-size vector adapted by log-normal self-adaptation (Beyer and Schwefel, 2002). Breukelaar, Emmerich and Bäck (2006) analysed this family of interactive ES with simulated users.

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

λ, the number of candidates shown.

**plus**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Plus selection (the chosen parents reappear unchanged).

**recombination**{“intermediate”, “discrete”, [`None`](https://docs.python.org/3/builtins/constants.html#None)}

**rho**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Parents per recombination.

**sigma0**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Initial step size in the unit cube.

## Examples using `easyiec.strategies.InteractiveES`

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[Fuzzy partitions and robot paths: geometry an expert can judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_04_fuzzy_and_paths.html)

Fuzzy partitions and robot paths: geometry an expert can judge
