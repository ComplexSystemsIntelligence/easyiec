> Design decisions are often taken by groups, and a single LLM can be asked to speak with several personas.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_03_panels.html

# Panels: several evaluators, one decision

Design decisions are often taken by groups, and a single LLM can be asked to speak with several *personas*. A [`Panel`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel) asks every member and aggregates: vote shares for selections, Borda, Copeland, Kemeny or Bradley–Terry consensus for rankings. The disagreement of the members — one minus Kendall’s coefficient of concordance *W* for rankings, one minus the mean Jaccard overlap for selections — is reported as the panel’s uncertainty.

## A crowd of seven simulated users with related tastes

[`make_crowd()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd) scatters the members’ targets around a common one; `spread` controls how much they disagree.

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.evaluators import [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel), [make_crowd](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd)
from easyiec.problems import [ColorPalette](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ColorPalette.html#easyiec.problems.ColorPalette)
from easyiec.strategies import [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)
from easyiec.validation import [make_individuals](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.make_individuals.html#easyiec.validation.make_individuals)

problem = [ColorPalette](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ColorPalette.html#easyiec.problems.ColorPalette)()
items = [make_individuals](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.make_individuals.html#easyiec.validation.make_individuals)(problem.random([np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3), 8))
spreads = [0.02, 0.05, 0.1, 0.2, 0.35]
W = 
for spread in spreads:
    w = 
    for s in range(10):
        crowd = [make_crowd](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd)(problem, n=7, spread=spread, seed=s, noise=0.03)
        w.append(1 - [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)(crowd).evaluate(ei.Query("rank", items)).uncertainty)
    W.append([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(w))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(4.8, 3))
ax.plot(spreads, W, "o-", color="#285780", lw=2)
ax.set_xlabel("spread of the members' targets", fontsize=8)
ax.set_ylabel("Kendall's W", fontsize=8)
ax.set_title("concordance of a seven-member panel (mean of 10 crowds)", fontsize=9)

```

![concordance of a seven-member panel (mean of 10 crowds)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_03_panels_001.png)

```
Text(0.5, 1.0, 'concordance of a seven-member panel (mean of 10 crowds)')

```

## Vote shares on one gallery

```Python
crowd = [make_crowd](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd)(problem, n=7, spread=0.15, seed=4, noise=0.03)
panel = [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)(crowd)
q = ei.Query("select", items)
fb = panel.evaluate(q)
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(8, 4.4), gridspec_kw={"height_ratios": [1, 1.2]})
for k, it in enumerate(items):
    axes[0].imshow(problem.to_image(it.genome, 120), extent=(k - 0.45, k + 0.45, 0, 1))
axes[0].set_xlim(-0.5, len(items) - 0.5)
axes[0].axis("off")
[ei.viz.plot_member_votes](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_member_votes.html#easyiec.viz.plot_member_votes)(fb, q, ax=axes[1])

```

![panel votes (uncertainty 0.74)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_03_panels_002.png)

```
<Axes: title={'center': 'panel votes (uncertainty 0.74)'}, ylabel='vote share'>

```

## Evolving for the group

The panel steers the GA towards palettes the whole group likes. The curves show the mean utility over the members (the group’s ground truth), averaged over six crowds, for the panel and for a single member deciding alone. The gain is modest but consistent: a lone member optimizes their own taste.

```Python
from easyiec.validation import [curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)  # noqa: E402
results, labels = , 
for s in range(6):
    crowd = [make_crowd](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.make_crowd.html#easyiec.evaluators.make_crowd)(problem, n=7, spread=0.15, seed=10 + s, noise=0.03)
    group = lambda g, crowd=crowd: float([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([u.true_utility(g) for u in crowd]))  # noqa: E731
    results.append(ei.run(problem, [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(pop_size=9), [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)(crowd), generations=15, seed=s, oracle=group))
    results.append(ei.run(problem, [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(pop_size=9), crowd[0], generations=15, seed=s, oracle=group))
    labels += ["panel of 7 (Borda)", "one member alone"]
ax = [ei.viz.plot_convergence](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_convergence.html#easyiec.viz.plot_convergence)([curve_frame](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.curve_frame.html#easyiec.validation.curve_frame)(results, labels=labels), title="six crowds, spread 0.15")
ax.set_ylabel("best mean utility over the group", fontsize=8)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![six crowds, spread 0.15](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_03_panels_003.png)

**Total running time of the script:** (0 minutes 18.822 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
