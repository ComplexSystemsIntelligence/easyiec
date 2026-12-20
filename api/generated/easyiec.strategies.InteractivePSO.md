> Interactive particle swarm optimization (IPSO; Madár, Abonyi and Szeifert, 2005). The evaluator looks at the current positions of the particles and chooses the best one(s). The top choice becomes the global guide (gbest);

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractivePSO.html

# easyiec.strategies.InteractivePSO

classeasyiec.strategies.InteractivePSO(*pop_size=9*, *protocol=None*, *n_select=1*, *w=0.7298*, *c1=1.49618*, *c2=1.49618*, *vmax=0.2*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/continuous.html#InteractivePSO)

Bases: [`Strategy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.Strategy.html#easyiec.strategies.Strategy)

Interactive particle swarm optimization (IPSO; Madár, Abonyi and Szeifert, 2005).

The evaluator looks at the current positions of the particles and chooses the best one(s). The top choice becomes the global guide (*gbest*); every chosen particle stores its position as its personal best (*pbest*). The velocity update is the canonical one with the constriction-equivalent coefficients `w=0.7298`, `c1=c2=1.49618` (Eberhart and Shi, 2000).

Parameters:

**pop_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Swarm size.

**w, c1, c2**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Inertia and acceleration coefficients.

**vmax**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Velocity clamp in the unit cube.

## Examples using `easyiec.strategies.InteractivePSO`

!

[CMA-ES, interactive PSO and pairwise differential evolution](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html)

CMA-ES, interactive PSO and pairwise differential evolution

!

[A factorial benchmark with simulated users](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_04_benchmark.html)

A factorial benchmark with simulated users
