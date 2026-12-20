> Stopping rules of a session (any satisfied rule stops it). Strategy iterations (one query each for most strategies). Individuals shown (the classical IEC effort measure).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Budget.html

# easyiec.core.Budget

classeasyiec.core.Budget(*max_generations=None*, *max_queries=None*, *max_items=None*, *max_human=None*, *max_usd=None*, *max_seconds=None*, *target_utility=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/session.html#Budget)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Stopping rules of a session (any satisfied rule stops it).

Attributes:

**max_generations**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Strategy iterations (one query each for most strategies).

**max_queries**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Answered queries.

**max_items**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Individuals shown (the classical IEC effort measure).

**max_human**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Queries answered by people (hybrid evaluators).

**max_usd**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Estimated LLM cost.

**max_seconds**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Wall-clock time.

**target_utility**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Stop when the oracle utility of a shown individual reaches it.
