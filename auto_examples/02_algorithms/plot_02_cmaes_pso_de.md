> Three continuous optimizers adapted to judged fitness. The interactive CMA-ES needs only the order of the candidates, so a ranking or a selection suffices (Hansen, 2016).

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_02_cmaes_pso_de.html

# CMA-ES, interactive PSO and pairwise differential evolution

Three continuous optimizers adapted to judged fitness. The interactive CMA-ES needs only the *order* of the candidates, so a ranking or a selection suffices (Hansen, 2016). The interactive PSO of Madár, Abonyi and Szeifert (2005) moves the swarm towards the candidates the user picks as personal and global bests. Differential evolution asks a single question per trial vector — *is the offspring better than its parent?* — which makes it a natural pairwise method.

## Convergence on a rotated multimodal landscape

```Python
import matplotlib.pyplot as plt

import easyiec as ei
from easyiec.problems import [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)
from easyiec.strategies import [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES), [InteractiveDE](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE), [InteractivePSO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractivePSO.html#easyiec.strategies.InteractivePSO), [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)
from easyiec.validation import [run_benchmark](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.run_benchmark.html#easyiec.validation.run_benchmark)
bench = [run_benchmark](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.run_benchmark.html#easyiec.validation.run_benchmark)(
    problems={"multimodal-5": lambda: [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=5, kind="multimodal", seed=1)},
    strategies={"CMA-ES (rank)": lambda: [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES)(pop_size=8, protocol="rank"),
                "IPSO (select 1)": lambda: [InteractivePSO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractivePSO.html#easyiec.strategies.InteractivePSO)(pop_size=8),
                "DE (pairs)": lambda: [InteractiveDE](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE)(pop_size=8),
                "random": lambda: [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)(pop_size=8)},
    users={"user": lambda p, s: ei.SimulatedUser(p, target="random", noise=0.05, seed=s)},
    seeds=range(10), max_items=200, generations=None)
print(bench.summary.groupby("strategy")[["best_true", "items", "queries"]].mean().round(3))

```

```
                 best_true  items  queries
strategy
CMA-ES (rank)        0.973  200.0     25.0
DE (pairs)           0.865  208.0     13.0
IPSO (select 1)      0.869  200.0     25.0
random               0.692  200.0     25.0

```

## Items shown versus elementary decisions

Counting shown items favours methods that show many candidates at once; counting elementary decisions (one per pair, one per item looked at in a gallery) gives a fairer picture of the evaluator’s effort.

```Python
from easyiec.validation import [curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)  # noqa: E402

labels = [r.strategy for r in bench.results]
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3.6))
[ei.viz.plot_convergence](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_convergence.html#easyiec.viz.plot_convergence)([curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)(bench.results, "n_items", labels), ax=axes[0], title="vs. items shown")
[ei.viz.plot_convergence](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_convergence.html#easyiec.viz.plot_convergence)([curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)(bench.results, "n_decisions", labels), x="n_decisions", ax=axes[1],
                        title="vs. elementary decisions")

```

![vs. items shown, vs. elementary decisions](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_02_cmaes_pso_de_001.png)

```
<Axes: title={'center': 'vs. elementary decisions'}, xlabel='n decisions', ylabel='best ground-truth utility'>

```

## Inside the strategies

After 20 generations the CMA-ES covariance has elongated along the valley of the landscape, and the swarm of the PSO has gathered around the global best.

```Python
problem = [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=5, kind="ellipsoid", seed=1)
cma, pso = [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES)(pop_size=8), [InteractivePSO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractivePSO.html#easyiec.strategies.InteractivePSO)(pop_size=8)
for s in (cma, pso):
    ei.run(problem, s, ei.SimulatedUser(problem, target="random", noise=0.05, seed=3), generations=20, seed=3)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(9, 3.4))
[ei.viz.plot_strategy_state](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_strategy_state.html#easyiec.viz.plot_strategy_state)(cma, ax=axes[0])
[ei.viz.plot_strategy_state](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_strategy_state.html#easyiec.viz.plot_strategy_state)(pso, ax=axes[1])
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![InteractiveCMAES: axis lengths σ·√λ_i (σ=0.064), InteractivePSO: swarm (first two genes)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_02_cmaes_pso_de_002.png)

**Total running time of the script:** (0 minutes 0.868 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
