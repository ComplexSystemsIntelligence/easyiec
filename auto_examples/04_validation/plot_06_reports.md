> A finished session can be written to a self-contained HTML report (settings, summary, galleries, curves, genealogy, map, evaluator diagnostics) and to an animated GIF of its galleries.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html

# Reports, animations and the burden of a session

A finished session can be written to a self-contained HTML report (settings, summary, galleries, curves, genealogy, map, evaluator diagnostics) and to an animated GIF of its galleries. Burden measures — images shown, elementary decisions, the information-theoretic upper bound of what the answers could convey, human answers, API cost — make sessions with different protocols comparable.

## A report and an animation

```Python
import matplotlib.pyplot as plt

import easyiec as ei
from easyiec.problems import [CPPNArt](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CPPNArt.html#easyiec.problems.CPPNArt)
from easyiec.strategies import [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES), [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA), [PreferentialBO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html#easyiec.strategies.PreferentialBO), [SequentialGallery](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html#easyiec.strategies.SequentialGallery)
from easyiec.validation import [burden](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.burden.html#easyiec.validation.burden)

problem = [CPPNArt](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CPPNArt.html#easyiec.problems.CPPNArt)()
user = ei.SimulatedUser(problem, target="random", noise=0.04, seed=2)
result = ei.run(problem, [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(pop_size=9), user, generations=10, seed=2)
[ei.viz.session_report](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.session_report.html#easyiec.viz.session_report)(result, "cppn_report.html", evaluator=user, title="CPPN art with a simulated user")
[ei.viz.animate_session](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.animate_session.html#easyiec.viz.animate_session)(result.log, problem, "cppn_session.gif", max_items=9, tile=96)
print([burden](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.burden.html#easyiec.validation.burden)(result.log))
[ei.viz.plot_history](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_history.html#easyiec.viz.plot_history)(result.log, problem, steps=[0, 3, 6, 9], size=0.9)

```

![plot 06 reports](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_06_reports_001.png)

```
{'queries': 10, 'items': 90, 'decisions': 90, 'bits': 90.0, 'human_answers': 0, 'tokens_in': 0, 'tokens_out': 0, 'usd': 0.0}

<Figure size 810x380 with 36 Axes>

```

## Burden of four protocols

The same 150-image budget spent through galleries (GA, CMA-ES), single duels (PBO) and 3×3 grids (sequential gallery) on the same problem.

```Python
from easyiec.problems import [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)  # noqa: E402

p = [SyntheticPreference](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.SyntheticPreference.html#easyiec.problems.SyntheticPreference)(dim=4, seed=1)
rows = 
for name, strat in {"GA (select)": [InteractiveGA](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveGA.html#easyiec.strategies.InteractiveGA)(), "CMA-ES (rank)": [InteractiveCMAES](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveCMAES.html#easyiec.strategies.InteractiveCMAES)(protocol="rank"),
                    "PBO (pairs)": [PreferentialBO](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.PreferentialBO.html#easyiec.strategies.PreferentialBO)(), "gallery (grid)": [SequentialGallery](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html#easyiec.strategies.SequentialGallery)()}.items():
    res = ei.run(p, strat, ei.SimulatedUser(p, seed=3), budget=ei.Budget(max_items=150), seed=3)
    b = [burden](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.burden.html#easyiec.validation.burden)(res.log)
    rows.append((name, b["queries"], b["decisions"], b["bits"], res.best_true))
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 3, figsize=(12, 3))
for ax, k, lab in zip(axes, [1, 2, 3], ["questions asked", "elementary decisions", "information bound (bits)"]):
    ax.bar([r[0] for r in rows], [r[k] for r in rows], color="#285780")
    ax.set_title(lab, fontsize=9)
    ax.tick_params(axis="x", labelsize=7, rotation=20)
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![questions asked, elementary decisions, information bound (bits)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_06_reports_002.png)

**Total running time of the script:** (0 minutes 5.245 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
