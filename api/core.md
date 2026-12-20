> Core data structures of easyiec: spaces, individuals, queries, feedback, problems, sessions. Search spaces, individuals, the seven feedback protocols, the Problem interface, sessions, budgets and logs.

Source: https://complexsystemsintelligence.github.io/easyiec/api/core.html

# Core: spaces, queries, feedback, sessions

Core data structures of easyiec: spaces, individuals, queries, feedback, problems, sessions.

Search spaces, individuals, the seven feedback protocols, the Problem interface, sessions, budgets and logs.

## Classes

| [`Box`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Box.html#easyiec.core.Box)(lower, upper[, names, kinds, log, ...]) | Axis-aligned box $[\mathbf l,\mathbf u]$with typed, named genes. |
|---|---|
| [`Individual`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Individual.html#easyiec.core.Individual)(genome[, id, generation, ...]) | A candidate solution shown to an evaluator. |
| [`IdFactory`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.IdFactory.html#easyiec.core.IdFactory)([start]) | Monotone integer identifiers shared by a strategy and its session. |
| [`Query`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Query.html#easyiec.core.Query)(kind, items[, pairs, n_select, scale, ...]) | A request for evaluation. |
| [`Feedback`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Feedback.html#easyiec.core.Feedback)(query_id, kind[, evaluator, ...]) | An evaluator's answer to a [`Query`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Query.html#easyiec.core.Query). |
| [`NeedsHuman`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.NeedsHuman.html#easyiec.core.NeedsHuman)(query[, suggestion, reason]) | Raised by an evaluator that must hand the query over to a person. |
| [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)() | Base class of interactive optimization problems. |
| [`Session`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Session.html#easyiec.core.Session)(problem, strategy[, evaluator, ...]) | An interactive evolutionary computation session. |
| [`Budget`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Budget.html#easyiec.core.Budget)([max_generations, max_queries, ...]) | Stopping rules of a session (any satisfied rule stops it). |
| [`Result`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Result.html#easyiec.core.Result)(problem, log, best[, population, ...]) | Outcome of [`Session.run()`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Session.html#easyiec.core.Session.run). |
| [`SessionLog`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.SessionLog.html#easyiec.core.SessionLog)([individuals, records, events, meta]) | Complete, serializable history of a session. |
| [`Record`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Record.html#easyiec.core.Record)(query, feedback, step, n_items_cum, ...) | One query–answer exchange. |

## Functions

| [`information_bits`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.information_bits.html#easyiec.core.information_bits)(query) | Upper bound of the information (bits) one answer to `query`can carry. |
|---|---|
| [`run`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.run.html#easyiec.core.run)(problem, strategy, evaluator[, ...]) | One-line interactive run: `easyiec.run(problem,strategy,evaluator,generations=20)`. |

## Constants

| [`KINDS`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.KINDS.html#easyiec.core.KINDS) | Built-in immutable sequence. |
|---|---|
