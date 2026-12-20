> Stands for a person in an event-driven front end: raises NeedsHuman. The Jupyter gallery catches the signal, shows the query (prefilled with the AI suggestion when the proxy sits inside an EscalationEvaluator) and answers through…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.HumanProxy.html

# easyiec.evaluators.HumanProxy

classeasyiec.evaluators.HumanProxy[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/human.html#HumanProxy)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Stands for a person in an event-driven front end: raises `NeedsHuman`.

The Jupyter gallery catches the signal, shows the query (prefilled with the AI suggestion when the proxy sits inside an [`EscalationEvaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.EscalationEvaluator.html#easyiec.evaluators.EscalationEvaluator)) and answers through `easyiec.Session.tell()`.

human=True

True for evaluators that stand for a person (counted as human effort)

## Examples using `easyiec.evaluators.HumanProxy`

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
