> A hidden utility over [0,1]^d for fast algorithm benchmarks. Width of the utility peak: root-mean-square distance (per gene) at which the utility falls to e^-1/2.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html

# easyiec.problems.SyntheticPreference

classeasyiec.problems.SyntheticPreference(*dim=5*, *kind='sphere'*, *width=0.15*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#SyntheticPreference)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

A hidden utility over $[0,1]^d$ for fast algorithm benchmarks.

Parameters:

**dim**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**kind**{“sphere”, “ellipsoid”, “multimodal”, “plateau”, “rosenbrock”}

**width**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Width of the utility peak: root-mean-square distance (per gene) at which the utility falls to $e^{-1/2}$.

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Draws the hidden optimum (and the decoys).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#SyntheticPreference.features)

Phenotype features in psychological space (default: image features).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#SyntheticPreference.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.SyntheticPreference`

!

[The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html)

The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[Preferential Bayesian optimization, line search and gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html)

Preferential Bayesian optimization, line search and gallery

!

[Fighting fatigue with a surrogate of the evaluator](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_06_surrogate.html)

Fighting fatigue with a surrogate of the evaluator

!

[Simulated users: benchmarking with a known ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_01_simulated_users.html)

Simulated users: benchmarking with a known ground truth

!

[Learning a utility from comparisons](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_06_preference_models.html)

Learning a utility from comparisons

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session
