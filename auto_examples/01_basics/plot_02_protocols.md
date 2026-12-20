> IEC systems ask very different questions. EASY-IEC asks the user to select the good candidates; Picbreeder-like systems ask for one favourite; Bayesian methods ask for pairwise comparisons or for the best point on a line;

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/01_basics/plot_02_protocols.html

# Seven ways to answer: feedback protocols

IEC systems ask very different questions. EASY-IEC asks the user to *select* the good candidates; Picbreeder-like systems ask for one favourite; Bayesian methods ask for *pairwise* comparisons or for the best point on a *line*; questionnaires ask for *ratings*. easyiec supports seven protocols and converts every answer into weighted pairwise preferences, so that every strategy and every preference model can learn from every kind of answer.

## One gallery, seven questions

Six harmonograph drawings are evaluated by the same simulated user under each protocol. `Feedback.to_pairs` turns each answer into (winner, loser, weight) triples; `information_bits()` bounds the information one answer can carry.

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.core.feedback import [information_bits](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.information_bits.html#easyiec.core.information_bits)
from easyiec.problems import [Harmonograph](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Harmonograph.html#easyiec.problems.Harmonograph)
from easyiec.validation import [make_individuals](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.make_individuals.html#easyiec.validation.make_individuals)

problem = [Harmonograph](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.Harmonograph.html#easyiec.problems.Harmonograph)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(0)
items = [make_individuals](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.make_individuals.html#easyiec.validation.make_individuals)(problem.random(rng, 6))
user = ei.SimulatedUser(problem, target="random", noise=0.03, seed=5)
queries = {
    "select": ei.Query("select", items),
    "select k=2": ei.Query("select", items, n_select=2),
    "rank": ei.Query("rank", items),
    "rate 1-10": ei.Query("rate", items, scale=(1, 10)),
    "pairs": ei.Query("pairs", items, pairs=[(0, 1), (2, 3), (4, 5), (0, 5)]),
    "best-worst": ei.Query("best_worst", items),
}
rows = 
for name, q in queries.items():
    fb = user.evaluate(q)
    pairs = fb.to_pairs(q)
    rows.append((name, [information_bits](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.information_bits.html#easyiec.core.information_bits)(q), q.n_decisions(), len(pairs)))
    print(f"{name:11s} {fb.summary():45s} -> {len(pairs):2d} pairs")

```

```
select      select by simulated-user, selected=[10000004, 10000000] ->  8 pairs
select k=2  select by simulated-user, selected=[10000004, 10000000] ->  8 pairs
rank        rank by simulated-user, ranking=[10000004, 10000000, 10000002, 10000001, 10000003, 10000005] -> 15 pairs
rate 1-10   rate by simulated-user, ratings={10000000: 5, 10000001: 3, 10000002: 4, 10000003: 3, 10000004: 7, 10000005: 2} -> 14 pairs
pairs       pairs by simulated-user, 4 pairs              ->  4 pairs
best-worst  best_worst by simulated-user, best=10000004 worst=10000003 ->  9 pairs

```

## The gallery and the true utilities

The numbers under the drawings are the user’s hidden utilities; the ranking answer should follow them up to noise.

```Python
u = [problem.utility(it.genome, user.target) for it in items]
[ei.viz.plot_gallery](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_gallery.html#easyiec.viz.plot_gallery)(problem, items, labels=[f"{x:.2f}" for x in u], ncols=6, size=1.3)

```

![0.41, 0.27, 0.32, 0.17, 0.66, 0.15](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_02_protocols_001.png)

```
<Figure size 780x130 with 6 Axes>

```

## Information and effort per answer

A ranking carries the most information but costs the most elementary decisions; best–worst scaling is cheap and still yields nine pairs — one reason it is popular in sensory science (Louviere et al., 2015).

```Python
names, bits, dec, npairs = zip(*rows)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.4, 3.0))
x = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(names))
ax.bar(x - 0.27, bits, 0.27, label="information bound (bits)", color="#285780")
ax.bar(x, dec, 0.27, label="elementary decisions", color="#D55E00")
ax.bar(x + 0.27, npairs, 0.27, label="implied pairs", color="#009E73")
ax.set_xticks(x, names, fontsize=8)
ax.legend(frameon=False, fontsize=8)
ax.set_title("what one answer is worth")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![what one answer is worth](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_02_protocols_002.png)

**Total running time of the script:** (0 minutes 0.409 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
