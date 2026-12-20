> Complete, serializable history of a session. {id: Individual} of everything ever created (shown or not). Query–answer pairs in order. Free events (escalations, steering, checkpoints).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.SessionLog.html

# easyiec.core.SessionLog

classeasyiec.core.SessionLog(*individuals=<factory>*, *records=<factory>*, *events=<factory>*, *meta=<factory>*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Complete, serializable history of a session.

Attributes:

**individuals**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{id:Individual}` of everything ever created (shown or not).

**records**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`Record`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Record.html#easyiec.core.Record)

Query–answer pairs in order.

**events**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Free events (escalations, steering, checkpoints).

curve(*x='n_items'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog.curve)

Best-so-far ground-truth utility of *shown* individuals vs. effort.

`x` is `"n_items"` (individuals shown), `"n_queries"`, `"n_decisions"` or `"step"`. Requires an oracle (simulated user or `Session(oracle=...)`); returns empty arrays otherwise.

generations()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog.generations)

`{generation:[ids]}` of every individual by creation generation.

individuals_frame()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog.individuals_frame)

One row per individual with genome columns (real-coded genomes).

pairs()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog.pairs)

All pairwise preferences implied by all answers.

to_frame()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/log.html#SessionLog.to_frame)

One row per query–answer record (pandas).
