> An interactive evolutionary computation session. Needed by step() and run(); front ends may answer instead. Ground-truth utility genome → float recorded for every new individual (never shown to the strategy).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Session.html

# easyiec.core.Session

classeasyiec.core.Session(*problem*, *strategy*, *evaluator=None*, ***, *budget=None*, *oracle='auto'*, *goal=None*, *seed=None*, *steering=None*, *callbacks=()*, *initial=None*, *name=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

An interactive evolutionary computation session.

Parameters:

**problem**[`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

**strategy**`Strategy`

**evaluator**`Evaluator`, `optional`

Needed by [`step()`] and [`run()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.run.html#easyiec.core.run); front ends may answer instead.

**budget**[`Budget`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Budget.html#easyiec.core.Budget), `optional`

**oracle**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable) or “auto” or [`None`](https://docs.python.org/3/builtins/constants.html#None)

Ground-truth utility `genome→float` recorded for every new individual (never shown to the strategy). `"auto"` uses `evaluator.true_utility` when the evaluator has one (simulated users do).

**goal**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Goal text; defaults to `problem.goal`.

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**steering**[`object`](https://docs.python.org/3/builtins/functions.html#object), `optional`

Converts free-text comments into search directions ([`easyiec.evaluators.steering.VerbalSteering`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.VerbalSteering.html#easyiec.evaluators.VerbalSteering)); default: keyword steering with `problem.semantic_axes` when the problem has any; `False` disables steering.

**callbacks**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of``callables`

`callback(session,record)` after every answered query.

**initial**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of``genomes`, `optional`

Seed genomes for the first population (presets, a previous session).

ask()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session.ask)

The next query (the same one until it is answered).

run(*generations=None*, ***, *max_queries=None*, *verbose=False*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session.run)

Run until the budget is exhausted or the evaluator stops; returns a [`Result`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Result.html#easyiec.core.Result).

save(*path*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session.save)

Save the log (JSON); individuals, queries and answers are restorable.

step()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session.step)

Ask, let the evaluator answer, tell. Raises [`NeedsHuman`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.NeedsHuman.html#easyiec.core.NeedsHuman) if a person must answer.

tell(*feedback*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Session.tell)

Answer the pending query; returns the log record.
