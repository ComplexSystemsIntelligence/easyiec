> Interactive covariance matrix adaptation evolution strategy. CMA-ES (Hansen and Ostermeier, 2001;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html

# easyiec.strategies.InteractiveCMAES

classeasyiec.strategies.InteractiveCMAES(*pop_size=9*, *protocol=None*, *n_select=None*, *sigma0=0.25*, *mean0=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/continuous.html#InteractiveCMAES)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive covariance matrix adaptation evolution strategy.

CMA-ES (Hansen and Ostermeier, 2001; the update equations follow Hansen, 2016) is invariant to order-preserving transformations of the fitness: it only needs the ranking of the sampled points. This makes it a natural IEC engine: a full or partial ranking (`rank`, `rate`) gives the recombination weights; a plain selection gives equal weights to the chosen points. The sampling is done in the unit cube with reflection at the bounds.

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

λ (samples per query).

**sigma0**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Initial step size in the unit cube.

**mean0**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `optional`

Initial mean in natural units (default: centre of the box).

mean_genome()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/continuous.html#InteractiveCMAES.mean_genome)

Current mean of the search distribution in natural units.

## Examples using `easyiec.strategies.InteractiveCMAES`

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

!

[Controlling an exothermic reactor at its unstable steady state](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_02_cstr_control.html)

Controlling an exothermic reactor at its unstable steady state

!

[Tuning an image-segmentation pipeline with a ground truth](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_05_segmentation.html)

Tuning an image-segmentation pipeline with a ground truth

!

[Design: palettes, chart styles, faces and network drawings](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_04_design.html)

Design: palettes, chart styles, faces and network drawings
