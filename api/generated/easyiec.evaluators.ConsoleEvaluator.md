> Terminal front end: saves the gallery as a PNG and reads the answer from input(). Accepted input: labels separated by spaces (select / rank), label=score pairs (rate), A / B / = per duel (pairs), two labels (best_worst), one…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.ConsoleEvaluator.html

# easyiec.evaluators.ConsoleEvaluator

classeasyiec.evaluators.ConsoleEvaluator(*problem=None*, *image_size=160*, *input_fn=<built-infunctioninput>*, *show=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/human.html#ConsoleEvaluator)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Terminal front end: saves the gallery as a PNG and reads the answer from `input()`.

Accepted input: labels separated by spaces (`select`/`rank`), `label=score` pairs (`rate`), `A`/`B`/`=` per duel (`pairs`), two labels (`best_worst`), one label (`line`); `q` stops the session, `#text` adds a steering comment.

human=True

True for evaluators that stand for a person (counted as human effort)
