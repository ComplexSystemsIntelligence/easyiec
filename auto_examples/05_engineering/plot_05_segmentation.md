> Segmentation pipelines (smoothing, background removal, thresholding, morphology, size filtering) have many interacting parameters, and their quality is usually judged by looking at the outlines.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_05_segmentation.html

# Tuning an image-segmentation pipeline with a ground truth

Segmentation pipelines (smoothing, background removal, thresholding, morphology, size filtering) have many interacting parameters, and their quality is usually judged by looking at the outlines. The synthetic microscopy scene of [`ImageSegmentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation) comes with the true mask, so the Dice coefficient tells how good each judgment-driven tuning really is — the setting used in the Claude case study of the book.

## The scene and three random pipelines

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.problems import [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)
from easyiec.strategies import [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES), [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA), [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)
from easyiec.validation import [curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)

problem = [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 4, figsize=(11, 3))
axes[0].imshow(problem.img, cmap="gray")
axes[0].set_title("synthetic cells (true outlines in the oracle)", fontsize=8)
for ax in axes[1:]:
    x = problem.random(rng)
    problem.render(x, ax=ax)
    ax.set_title(f"Dice {problem.objectives(x)['dice']:.2f}", fontsize=8)
for ax in axes:
    ax.axis("off")

```

![synthetic cells (true outlines in the oracle), Dice 0.18, Dice 0.28, Dice 0.50](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_05_segmentation_001.png)

## Three strategies, a careful simulated observer

The observer prefers outlines that match the cells (its utility is a smooth function of the Dice coefficient and of the error in the number of cells).

```Python
results, labels = , 
for name, factory in {"GA": lambda: [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(pop_size=9), "CMA-ES": lambda: [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES)(pop_size=9),
                      "random": lambda: [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)(pop_size=9)}.items():
    for seed in range(5):
        user = ei.SimulatedUser(problem, target=None, noise=0.03, seed=seed)
        results.append(ei.run(problem, factory(), user, generations=12, seed=seed))
        labels.append(name)
[ei.viz.plot_convergence](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_convergence.html#easyiec.viz.plot_convergence)([curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)(results, labels=labels), title="segmentation tuning, five seeds")

```

![segmentation tuning, five seeds](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_05_segmentation_002.png)

```
<Axes: title={'center': 'segmentation tuning, five seeds'}, xlabel='n items', ylabel='best ground-truth utility'>

```

## The best segmentation of the GA

```Python
best = max((r for r, lab in zip(results, labels) if lab == "GA"), key=lambda r: r.best_true)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4, 4))
problem.render(best.best.genome, ax=ax)
ax.set_title(f"Dice {problem.objectives(best.best.genome)['dice']:.2f}", fontsize=9)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![Dice 0.86](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_05_segmentation_003.png)

**Total running time of the script:** (0 minutes 11.056 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
