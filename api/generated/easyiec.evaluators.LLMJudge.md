> An LLM/VLM acting as the evaluator of an IEC session. Any client of easyiec.evaluators.llm.clients (or the mock). Renders candidates; taken from the session when omitted.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.LLMJudge.html

# easyiec.evaluators.LLMJudge

classeasyiec.evaluators.LLMJudge(*client*, *problem=None*, ***, *goal=None*, *criteria=None*, *persona=None*, *modality='auto'*, *layout='grid'*, *image_size=224*, *debias='reverse'*, *n_views=2*, *critique=False*, *auto_steer=False*, *max_retries=2*, *language='English'*, *context=''*, *max_tokens=700*, *seed=None*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/llm/judge.html#LLMJudge)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

An LLM/VLM acting as the evaluator of an IEC session.

Parameters:

**client**`LLMClient`

Any client of `easyiec.evaluators.llm.clients` (or the mock).

**problem**`Problem`, `optional`

Renders candidates; taken from the session when omitted.

**goal**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Goal text (default: the query goal, i.e. the session goal).

**criteria**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str) or [`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Rubric items in order of importance.

**persona**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

“an experienced brewmaster”, “a process control engineer”, …

**modality**{“auto”, “image”, “text”, “both”}

What the model sees; `auto` uses `problem.modality`.

**layout**{“grid”, “separate”}

One labelled gallery image, or one image per candidate.

**image_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Tile size in pixels.

**debias**{“reverse”, “permute”, “none”}

Presentation-order strategy (see the module docstring).

**n_views**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Number of presentation orders (`"permute"`; `"reverse"` uses 2).

**critique**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Ask for an improvement suggestion; with `auto_steer` it becomes the feedback `comment` and drives verbal steering.

**max_retries**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Re-asks after unparseable answers.

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Seeds the presentation orders.

## Examples using `easyiec.evaluators.LLMJudge`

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

!

[Claude as the evaluator of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_01_judge_session.html)

Claude as the evaluator of a session

!

[Validating Claude as a judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_02_validation_study.html)

Validating Claude as a judge

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
