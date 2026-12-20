> When every answer is expensive, a statistical model of the evaluator’s preferences pays off. A Gaussian process is fitted to pairwise answers with the probit likelihood of Chu and Ghahramani (2005);

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html

# Preferential Bayesian optimization, line search and gallery

When every answer is expensive, a statistical model of the evaluator’s preferences pays off. A Gaussian process is fitted to pairwise answers with the probit likelihood of Chu and Ghahramani (2005); the next comparison is chosen by an acquisition function (González et al., 2017). Sequential line search (Koyama et al., 2017) asks for the best point on a slider through the incumbent, and the sequential gallery (Koyama et al., 2020) for the best cell of a 2-D grid — far more information per question than a single pair.

## Three model-based strategies on a two-dimensional landscape

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.problems import [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)
from easyiec.strategies import [PreferentialBO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html#easyiec.strategies.PreferentialBO), [SequentialGallery](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html#easyiec.strategies.SequentialGallery), [SequentialLineSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialLineSearch.html#easyiec.strategies.SequentialLineSearch)

problem = [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=2, kind="ellipsoid", seed=4)
runs = {}
for name, strategy in {"PBO (pairs)": [PreferentialBO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html#easyiec.strategies.PreferentialBO)(), "line search (slider)": [SequentialLineSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialLineSearch.html#easyiec.strategies.SequentialLineSearch)(n_samples=7),
                       "gallery (3×3 grid)": [SequentialGallery](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html#easyiec.strategies.SequentialGallery)(grid=3)}.items():
    user = ei.SimulatedUser(problem, target="random", noise=0.03, seed=8)
    runs[name] = (strategy, user, ei.run(problem, strategy, user, generations=15, seed=8))
    print(f"{name:22s} best utility {runs[name][2].best_true:.3f} after {runs[name][2].summary()['queries']} questions")

```

```
PBO (pairs)            best utility 0.900 after 15 questions
line search (slider)   best utility 0.710 after 15 questions
gallery (3×3 grid)     best utility 0.990 after 15 questions

```

## Learned utility versus the hidden one

Top left: the hidden utility of the simulated user. The other panels show the GP posterior mean of each strategy with the shown points (white) and the chosen ones (circles).

```Python
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 2, figsize=(9.4, 8))
g = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0, 1, 70)
A, B = [np.meshgrid](https://numpy.org/doc/stable/reference/generated/numpy.meshgrid.html#numpy.meshgrid)(g, g)
user = runs["PBO (pairs)"][1]
U = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([problem.utility(problem.space.denormalize([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([a, b])), user.target)
              for a, b in zip(A.ravel(), B.ravel())]).reshape(A.shape)
cs = axes[0, 0].contourf(A, B, U, levels=20, cmap="viridis")
[plt.colorbar](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.colorbar.html#matplotlib.pyplot.colorbar)(cs, ax=axes[0, 0], shrink=0.85, label="hidden utility")
axes[0, 0].set_title("hidden utility of the simulated user", fontsize=9)
for ax, (name, (strategy, _, res)) in zip(axes.flat[1:], runs.items()):
    [ei.viz.plot_preference_landscape](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_preference_landscape.html#easyiec.viz.plot_preference_landscape)(strategy.model, problem, log=res.log, ax=ax)
    ax.set_title(name, fontsize=9)
fig.tight_layout()

```

![hidden utility of the simulated user, PBO (pairs), line search (slider), gallery (3×3 grid)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_03_bayesian_001.png)

## Utility per question

A line or gallery answer carries several pairwise preferences at once.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.4, 3.4))
for k, (name, (_, _, res)) in enumerate(runs.items()):
    [ei.viz.plot_anytime](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_anytime.html#easyiec.viz.plot_anytime)(res, ax=ax, x="n_queries", label=name, color=["#285780", "#D55E00", "#009E73"][k],
                        show_shown=False)
ax.legend(frameon=False, fontsize=8)
ax.set_title("best utility vs. number of questions", fontsize=9)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![best utility vs. number of questions](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_03_bayesian_002.png)

**Total running time of the script:** (0 minutes 0.700 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
