> Before an AI judge replaces people in a session, the same queries should be answered by both, and four questions answered: How often do they agree? How often is each right (where a ground truth exists)? Does the AI’s reported…

Source: https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html

# A judge-substitution study

Before an AI judge replaces people in a session, the same queries should be answered by both, and four questions answered: How often do they agree? How often is each right (where a ground truth exists)? Does the AI’s reported uncertainty predict its errors — the property hybrid escalation relies on? What does each answer cost? [`compare_evaluators()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.compare_evaluators.html#easyiec.validation.compare_evaluators) runs such a study.

## Segmentation quality with a ground truth

[`ImageSegmentation`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation) knows the true cell mask, so the Dice coefficient is an objective oracle. The panel asks a careful and a hurried simulated person, two mock AI judges and a three-persona panel.

```Python
import matplotlib.pyplot as plt

import easyiec as ei
from easyiec.evaluators import [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge), [MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient), [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)
from easyiec.problems import [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)
from easyiec.validation import [compare_evaluators](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.compare_evaluators.html#easyiec.validation.compare_evaluators)

problem = [ImageSegmentation](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ImageSegmentation.html#easyiec.problems.ImageSegmentation)()
dice = problem.utility
evaluators = {
    "careful person": ei.SimulatedUser(problem, target="default", noise=0.03, seed=1),
    "hurried person": ei.SimulatedUser(problem, target="default", noise=0.12, lapse=0.1, seed=2),
    "good AI": [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(dice, score_on="genome", noise=0.05, seed=3), problem, image_size=48),
    "weak AI": [LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(dice, score_on="genome", noise=0.2, seed=4), problem, image_size=48),
    "AI panel (3)": [Panel](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Panel.html#easyiec.evaluators.Panel)([[LLMJudge](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html#easyiec.evaluators.LLMJudge)([MockJudgeClient](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html#easyiec.evaluators.MockJudgeClient)(dice, score_on="genome", noise=0.2, seed=10 + k), problem,
                                    image_size=48) for k in range(3)]),
}
study = [compare_evaluators](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.validation.compare_evaluators.html#easyiec.validation.compare_evaluators)(problem, evaluators, n_queries=40, kind="pairs", n_items=4, reference="careful person",
                           oracle=dice, seed=0)
print(study.table().round(3).to_string(index=False))

```

```
     evaluator  oracle_accuracy  cost_seconds  agreement_with_careful person  uncertainty_auroc  cost_tokens_in  cost_tokens_out  cost_usd  cost_calls
careful person            0.862         1.112                            NaN                NaN             NaN              NaN       NaN         NaN
hurried person            0.775         1.107                          0.762                NaN             NaN              NaN       NaN         NaN
       good AI            0.825         4.063                          0.750              0.912        184400.0           2720.0       0.0        80.0
       weak AI            0.669         2.705                          0.706              0.850        184400.0           2720.0       0.0        80.0
  AI panel (3)            0.750         8.106                          0.712              0.720        553200.0           8160.0       0.0       240.0

```

## Agreement between evaluators

```Python
[ei.viz.plot_agreement](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.viz.plot_agreement.html#easyiec.viz.plot_agreement)(study.agreement, title="share of duels decided alike")

```

![share of duels decided alike](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_05_compare_evaluators_001.png)

```
<Axes: title={'center': 'share of duels decided alike'}>

```

## Accuracy and the value of uncertainty

AUROC of 0.5 means the reported uncertainty says nothing about errors; the debiased AI judges flag their own uncertain duels, which is what makes escalation to a person efficient.

```Python
tab = study.table().set_index("evaluator")
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(10, 3))
axes[0].barh(tab.index, tab["oracle_accuracy"], color="#285780")
axes[0].set_xlim(0.5, 1)
axes[0].set_title("agreement with the Dice oracle", fontsize=9)
if "uncertainty_auroc" in tab:
    au = tab["uncertainty_auroc"].dropna()
    axes[1].barh(au.index, au, color="#D55E00")
    axes[1].axvline(0.5, color="0.5", ls="--", lw=0.8)
    axes[1].set_xlim(0, 1)
    axes[1].set_title("AUROC of uncertainty for predicting errors", fontsize=9)
fig.tight_layout()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![agreement with the Dice oracle, AUROC of uncertainty for predicting errors](https://complexsystemsintelligence.github.io/easyiec/_images/sphx_glr_plot_05_compare_evaluators_002.png)

**Total running time of the script:** (0 minutes 18.399 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
