> Score of a candidate; receives what score_on selects. Default: a generic “visual appeal” score (colourfulness + contrast + entropy). Gaussian noise on the scores (judgment inconsistency).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.MockJudgeClient.html

# easyiec.evaluators.MockJudgeClient

classeasyiec.evaluators.MockJudgeClient(*scorer=None*, ***, *score_on='image'*, *noise=0.05*, *position_bias=0.0*, *tie_threshold=0.0*, *fail_rate=0.0*, *seed=0*, *model='mock-judge'*, *tokens_per_image=1000*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/llm/mock.html#MockJudgeClient)

Bases: `LLMClient`

Scorer-driven fake LLM.

Parameters:

**scorer**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable), `optional`

Score of a candidate; receives what `score_on` selects. Default: a generic “visual appeal” score (colourfulness + contrast + entropy).

**score_on**{“image”, “genome”, “text”}

**noise**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Gaussian noise on the scores (judgment inconsistency).

**position_bias**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Score bonus of the first displayed candidate (and of A in duels), decreasing to zero for the last.

**tie_threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Duels closer than this are reported as ties.

**fail_rate**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability of an unparseable answer.

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int)

## Examples using `easyiec.evaluators.MockJudgeClient`

!

[An AI judge in the loop: prompts, images and debiasing](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_02_llm_judge.html)

An AI judge in the loop: prompts, images and debiasing

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases

!

[Auditing a judge before trusting it](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_01_judge_audit.html)

Auditing a judge before trusting it

!

[Psychometric audit: how small a difference can the judge see?](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_02_psychometric.html)

Psychometric audit: how small a difference can the judge see?

!

[May the AI replace the annotators? The alt-test and prediction-powered inference](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_03_alt_test_ppi.html)

May the AI replace the annotators? The alt-test and prediction-powered inference

!

[A judge-substitution study](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_05_compare_evaluators.html)

A judge-substitution study
