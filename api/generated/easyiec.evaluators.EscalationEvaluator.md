> Answer with an AI evaluator; escalate uncertain queries to a person. The automatic evaluator (must report feedback.uncertainty; if it does not, 1 - confidence or 0 is used).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html

# easyiec.evaluators.EscalationEvaluator

classeasyiec.evaluators.EscalationEvaluator(*ai*, *human*, ***, *policy='threshold'*, *threshold=0.3*, *target_rate=0.2*, *eta=0.1*, *epsilon=0.25*, *delta=0.1*, *audit=0.1*, *min_labels=8*, *max_human=None*, *seed=None*, *name='escalation'*, *calibration=None*, *granularity='query'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/hybrid.html#EscalationEvaluator)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Answer with an AI evaluator; escalate uncertain queries to a person.

Parameters:

**ai**[`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

The automatic evaluator (must report `feedback.uncertainty`; if it does not, `1-confidence` or 0 is used).

**human**[`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

The person (a GUI front end, [`ConsoleEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.ConsoleEvaluator.html#easyiec.evaluators.ConsoleEvaluator), a [`HumanProxy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.HumanProxy.html#easyiec.evaluators.HumanProxy) that raises `NeedsHuman`, or a simulated user standing in for one in experiments).

**policy**{“threshold”, “rate”, “risk”}

**threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Initial (or fixed) $\tau$.

**target_rate**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Desired share of human answers (`rate` policy).

**eta**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Step size of the `rate` policy.

**epsilon, delta**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Tolerated disagreement and confidence level (`risk` policy).

**audit**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability of auditing a confident query (`risk` policy).

**min_labels**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Human answers needed before the `risk` policy moves $\tau$.

**max_human**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Hard budget of escalations.

**calibration**[iterable](https://docs.python.org/3/glossary.html#term-iterable), `optional`

Labels from an earlier calibration session or study: tuples `(uncertainty,disagreement)` or the `labels` attribute of another escalation evaluator. The `risk` policy starts from them, as split conformal methods start from a calibration set (Angelopoulos et al., 2024), instead of escalating everything until enough audits arrive.

**granularity**{“query”, “decision”}

Sample size used in the risk bound: one per query (conservative) or one per elementary decision (e.g. the eight duels of a pairwise query), which is appropriate when the decisions within a query are close to independent.

## Examples using `easyiec.evaluators.EscalationEvaluator`

!

[Hybrid evaluation: the AI answers, people decide the hard cases](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_04_escalation.html)

Hybrid evaluation: the AI answers, people decide the hard cases

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
