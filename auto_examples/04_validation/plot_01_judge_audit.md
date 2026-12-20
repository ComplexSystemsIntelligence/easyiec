> Before an AI judge replaces people, its answers should pass basic checks of measurement quality.

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_01_judge_audit.html

# Auditing a judge before trusting it

Before an AI judge replaces people, its answers should pass basic checks of measurement quality. [`audit_judge()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.audit_judge.html#easyiec.validation.audit_judge) runs four of them: the *swap test* (does the verdict survive reversing the presentation order?), the share of wins of the first-shown option, *transitivity* of a full round robin (Kendall and Babington Smith’s coefficient of consistency ζ, computed from the number of cyclic triads) and *self-consistency* of repeated answers.

## Four judges with known defects

A careful mock judge, one with strong position bias, one with noisy judgment and, for reference, a simulated person.

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.evaluators import [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge), [MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)
from easyiec.problems import [JuliaSet](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.JuliaSet.html#easyiec.problems.JuliaSet)
from easyiec.validation import [audit_judge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.audit_judge.html#easyiec.validation.audit_judge)

problem = [JuliaSet](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.JuliaSet.html#easyiec.problems.JuliaSet)()
target = problem.random([np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(5))
taste = lambda g: problem.utility(g, target)  # noqa: E731
judges = {
    "careful AI": [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(taste, score_on="genome", noise=0.03, seed=1), problem, debias="none",
                           image_size=48, name="careful AI"),
    "position-biased AI": [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(taste, score_on="genome", noise=0.03, [position_bias](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.position_bias.html#easyiec.validation.position_bias)=0.2, seed=2),
                                   problem, debias="none", image_size=48, name="position-biased AI"),
    "noisy AI": [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(taste, score_on="genome", noise=0.25, seed=3), problem, debias="none",
                         image_size=48, name="noisy AI"),
    "simulated person": ei.SimulatedUser(problem, target=target, noise=0.05, seed=4, name="simulated person"),
}
audits = [[audit_judge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.audit_judge.html#easyiec.validation.audit_judge)(j, problem, goal="Choose the image you find more beautiful.", n_pairs=20, n_items=7)
          for j in judges.values()]
for a in audits:
    print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in a.summary().items()})
[ei.viz.plot_judge_audit](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_judge_audit.html#easyiec.viz.plot_judge_audit)(audits, fig=[plt.figure](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.figure.html#matplotlib.pyplot.figure)(figsize=(10, 2.8)))

```

![position consistency, first-position wins, transitivity ζ, self-consistency](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_01_judge_audit_001.png)

```
{'judge': 'careful AI', 'position_consistency': 0.9, 'first_win_rate': 0.5, 'tie_rate': 0.0, 'cyclic_triads': 0, 'consistency_zeta': 1.0, 'self_consistency': 1.0, 'calls': 47, 'input_tokens': 76335, 'output_tokens': 1376, 'usd': 0.0}
{'judge': 'position-biased AI', 'position_consistency': 0.45, 'first_win_rate': 0.78, 'tie_rate': 0.0, 'cyclic_triads': 0, 'consistency_zeta': 1.0, 'self_consistency': 1.0, 'calls': 47, 'input_tokens': 76335, 'output_tokens': 1376, 'usd': 0.0}
{'judge': 'noisy AI', 'position_consistency': 0.65, 'first_win_rate': 0.53, 'tie_rate': 0.0, 'cyclic_triads': 7, 'consistency_zeta': 0.5, 'self_consistency': 0.56, 'calls': 47, 'input_tokens': 76335, 'output_tokens': 1376, 'usd': 0.0}
{'judge': 'simulated person', 'position_consistency': 0.9, 'first_win_rate': 0.5, 'tie_rate': 0.0, 'cyclic_triads': 0, 'consistency_zeta': 1.0, 'self_consistency': 1.0}

<Figure size 1000x280 with 4 Axes>

```

## Position bias seen in a session log

[`position_bias()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.position_bias.html#easyiec.validation.position_bias) needs no extra queries: it counts, over a logged session, how often each display position was chosen and tests the counts against uniformity (χ² test). The galleries must not be ordered by the strategy (most strategies show the survivors first), so random galleries are used here. The biased judge favours the first tiles.

```Python
from easyiec.strategies import [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)  # noqa: E402
from easyiec.validation import [position_bias](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.position_bias.html#easyiec.validation.position_bias)  # noqa: E402

fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(8, 3))
for ax, name in zip(axes, ["careful AI", "position-biased AI"]):
    res = ei.run(problem, [RandomSearch](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.RandomSearch.html#easyiec.strategies.RandomSearch)(pop_size=9), judges[name], generations=20, seed=1, oracle=taste)
    pb = [position_bias](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.position_bias.html#easyiec.validation.position_bias)(res.log)
    [ei.viz.plot_position_bias](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_position_bias.html#easyiec.viz.plot_position_bias)(pb, ax=ax, title=f"{name} (χ² p = {pb['p_value']:.2g})")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![careful AI (χ² p = 0.00017), position-biased AI (χ² p = 3.3e-05)](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_01_judge_audit_002.png)

**Total running time of the script:** (0 minutes 5.104 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
