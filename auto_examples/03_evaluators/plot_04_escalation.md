> An AI judge is cheap but sometimes wrong; a person is reliable but tires. The EscalationEvaluator lets the AI answer and passes a query to the person when the AI’s uncertainty (disagreement of its views, low stated confidence)…

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html

# Hybrid evaluation: the AI answers, people decide the hard cases

An AI judge is cheap but sometimes wrong; a person is reliable but tires. The [`EscalationEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator) lets the AI answer and passes a query to the person when the AI’s uncertainty (disagreement of its views, low stated confidence) exceeds a threshold τ. Three policies set τ: a fixed value; a Robbins–Monro rule that holds a target share of human answers; and a *risk-control* rule. The last one is calibrated, like split conformal methods (Angelopoulos et al., 2024), on labels from a short calibration session in which the person answered every query, keeps auditing a random fraction of the AI’s answers, and chooses the largest τ for which a Hoeffding upper bound on the AI–person disagreement among non-escalated queries stays below a tolerance ε.

## Three AI judges of different quality

The person is a careful simulated user; the mock AI judges share its taste but add judgment noise of 0.05, 0.1 or 0.2 on the utility scale. The strategy asks for eight pairwise duels per query (differential evolution).

```Python
import matplotlib.pyplot as plt
import numpy as np

import easyiec as ei
from easyiec.evaluators import [EscalationEvaluator](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator), [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge), [MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient), [disagreement](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.disagreement.html#easyiec.evaluators.disagreement)
from easyiec.problems import [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)
from easyiec.strategies import [InteractiveDE](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE)

problem = [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)()

def make(noise, seed):
    person = ei.SimulatedUser(problem, target="default", noise=0.03, seed=seed)
    ai = [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(scorer=person.true_utility, score_on="genome", noise=noise, seed=seed + 1),
                  problem, image_size=32)
    return person, ai

rows, traces = , {}
for noise in [0.05, 0.1, 0.2]:
    # calibration: the person answers every query of a short session
    person, ai = make(noise, 1)
    calib = [EscalationEvaluator](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator)(ai, person, threshold=-1.0)
    ei.run(problem, [InteractiveDE](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE)(pop_size=8), calib, generations=20, seed=11, oracle=person.true_utility)
    for policy in ["threshold", "rate", "risk"]:
        person, ai = make(noise, 5)
        hybrid = [EscalationEvaluator](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator)(ai, person, policy=policy, threshold=0.3, target_rate=0.25,
                                     epsilon=0.3, delta=0.1, audit=0.1, calibration=calib.labels,
                                     granularity="decision", seed=3)
        res = ei.run(problem, [InteractiveDE](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.InteractiveDE.html#easyiec.strategies.InteractiveDE)(pop_size=8), hybrid, generations=30, seed=4, oracle=person.true_utility)
        # realized error: an independent careful answer to every query the AI answered alone
        check = ei.SimulatedUser(problem, target="default", noise=0.03, seed=99)
        errs = [[disagreement](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.disagreement.html#easyiec.evaluators.disagreement)(r.query, r.feedback, check.evaluate(r.query)) for r in res.log.records
                if not r.feedback.escalated]
        rows.append((noise, policy, hybrid.summary()["human_rate"], [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(errs) if errs else [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)))
        traces[(noise, policy)] = hybrid
for r in rows:
    print(f"AI noise {r[0]:.2f}  {r[1]:9s}  human share {r[2]:.2f}  AI-only disagreement {r[3]:.2f}")

```

```
AI noise 0.05  threshold  human share 0.23  AI-only disagreement 0.16
AI noise 0.05  rate       human share 0.30  AI-only disagreement 0.16
AI noise 0.05  risk       human share 0.13  AI-only disagreement 0.15
AI noise 0.10  threshold  human share 0.50  AI-only disagreement 0.16
AI noise 0.10  rate       human share 0.30  AI-only disagreement 0.27
AI noise 0.10  risk       human share 0.37  AI-only disagreement 0.19
AI noise 0.20  threshold  human share 0.67  AI-only disagreement 0.29
AI noise 0.20  rate       human share 0.37  AI-only disagreement 0.34
AI noise 0.20  risk       human share 1.00  AI-only disagreement nan

```

## Human share and realized error

A fixed threshold escalates according to the AI’s *uncertainty*, whatever its real reliability; the rate rule holds its share regardless of quality. The risk-controlled policy asks the person rarely when the AI is good and almost always when it is not, keeping the disagreement of the AI-only answers near ε.

```Python
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3.4))
policies = ["threshold", "rate", "risk"]
for k, pol in enumerate(policies):
    sub = [r for r in rows if r[1] == pol]
    x = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(3) + (k - 1) * 0.26
    axes[0].bar(x, [r[2] for r in sub], 0.26, label=pol, color=["#285780", "#009E73", "#D55E00"][k])
    axes[1].bar(x, [r[3] for r in sub], 0.26, label=pol, color=["#285780", "#009E73", "#D55E00"][k])
for ax, title in zip(axes, ["share of queries answered by the person", "disagreement of AI-only answers"]):
    ax.set_xticks(range(3), ["AI noise 0.05", "AI noise 0.1", "AI noise 0.2"], fontsize=8)
    ax.set_title(title, fontsize=9)
    ax.legend(frameon=False, fontsize=7)
axes[1].axhline(0.3, color="0.5", ls="--", lw=0.8)

```

![share of queries answered by the person, disagreement of AI-only answers](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_04_escalation_001.png)

```
<matplotlib.lines.Line2D object at 0x7f734e5b7aa0>

```

## The risk-control policy at work (medium AI)

Dots: the AI’s uncertainty per query; line: the threshold τ; vermilion: escalated; squares: random audits; dashed: cumulative share of human answers.

```Python
[ei.viz.plot_escalation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_escalation.html#easyiec.viz.plot_escalation)(traces[(0.1, "risk")])
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 04 escalation](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_04_escalation_002.png)

**Total running time of the script:** (1 minutes 2.746 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
