> EASY-IEC (Madár, Abonyi and Szeifert, 2005) is a (μ+λ) evolution strategy in which the user’s clicks define the parents: a candidate clicked once becomes a parent, clicked twice it is also copied unchanged into the next gallery.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_01_easyiec_es.html

# The EASY-IEC algorithm: a self-adaptive evolution strategy driven by clicks

EASY-IEC (Madár, Abonyi and Szeifert, 2005) is a (μ+λ) evolution strategy in which the user’s clicks define the parents: a candidate clicked once becomes a parent, clicked twice it is also copied unchanged into the next gallery. Every individual carries its own step sizes, mutated log-normally before the genes (Schwefel’s self-adaptation), so the search contracts automatically once the user keeps choosing similar images.

## Three classical strategies on a synthetic landscape

A synthetic preference landscape in six dimensions gives the ground truth; the simulated user answers with Thurstonian noise. Ten seeds per strategy.

```Python
import matplotlib.pyplot as plt

import easyiec as ei
from easyiec.problems import [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)
from easyiec.strategies import [EasyIEC](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.EasyIEC.html#easyiec.strategies.EasyIEC), [InteractiveES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveES.html#easyiec.strategies.InteractiveES), [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)
from easyiec.validation import [run_benchmark](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.run_benchmark.html#easyiec.validation.run_benchmark)
bench = [run_benchmark](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.run_benchmark.html#easyiec.validation.run_benchmark)(
    problems={"ellipsoid-6": lambda: [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=6, kind="ellipsoid", seed=2)},
    strategies={"EASY-IEC": lambda: [EasyIEC](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.EasyIEC.html#easyiec.strategies.EasyIEC)(pop_size=9), "(μ+λ)-ES": lambda: [InteractiveES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveES.html#easyiec.strategies.InteractiveES)(pop_size=9),
                "GA": lambda: [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(pop_size=9)},
    users={"user": lambda p, s: ei.SimulatedUser(p, target="random", noise=0.05, seed=s)},
    seeds=range(10), generations=20)
print(bench.summary.groupby("strategy")["best_true"].agg(["mean", "std"]).round(3))
ax = [ei.viz.plot_convergence](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_convergence.html#easyiec.viz.plot_convergence)(bench.curves, by="strategy", title="ellipsoid landscape, d = 6, 10 seeds")

```

![ellipsoid landscape, d = 6, 10 seeds](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_01_easyiec_es_001.png)

```
           mean    std
strategy
(μ+λ)-ES  0.904  0.078
EASY-IEC  0.943  0.047
GA        0.970  0.019

```

## Gene trajectories of one run

The chosen individuals of each generation in the unit cube: the spread of the genes shrinks as the self-adapted step sizes decrease.

```Python
problem = [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=6, kind="ellipsoid", seed=2)
user = ei.SimulatedUser(problem, target="random", noise=0.05, seed=4)
strategy = [EasyIEC](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.EasyIEC.html#easyiec.strategies.EasyIEC)(pop_size=9)
result = ei.run(problem, strategy, user, generations=20, seed=4)
[ei.viz.plot_gene_trajectories](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_gene_trajectories.html#easyiec.viz.plot_gene_trajectories)(result.log, problem)

```

![plot 01 easyiec es](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_01_easyiec_es_002.png)

```
<Axes: xlabel='query', ylabel='gene value (unit cube)'>

```

## Self-adapted step sizes

The distribution of the mean step size of the final population (initially $1/(2\sqrt d) \approx 0.20$).

```Python
[ei.viz.plot_strategy_state](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_strategy_state.html#easyiec.viz.plot_strategy_state)(strategy)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![EasyIEC: mean step sizes of the population](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_01_easyiec_es_003.png)

**Total running time of the script:** (0 minutes 0.683 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
