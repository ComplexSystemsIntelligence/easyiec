> A request for evaluation. The candidates (for pairs the distinct individuals involved). Index pairs into items for kind="pairs". Number of candidates to choose for select (None: free choice, at least one).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Query.html

# easyiec.core.Query

classeasyiec.core.Query(*kind*, *items*, *pairs=None*, *n_select=None*, *scale=(1.0*, *10.0)*, *line_t=None*, *goal=None*, *generation=0*, *meta=<factory>*, *id=<factory>*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Query)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A request for evaluation.

Attributes:

**kind**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

One of [`KINDS`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.KINDS.html#easyiec.core.KINDS).

**items**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`Individual`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Individual.html#easyiec.core.Individual)

The candidates (for `pairs` the distinct individuals involved).

**pairs**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` ([`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int)), `optional`

Index pairs into `items` for `kind="pairs"`.

**n_select**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Number of candidates to choose for `select` (`None`: free choice, at least one).

**scale**([`float`](https://docs.python.org/3/builtins/functions.html#float), [`float`](https://docs.python.org/3/builtins/functions.html#float))

Rating scale for `rate`.

**line_t**[`array`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.html#numpy.ndarray), `optional`

Positions in `[0,1]` of the samples (`items`) along the line of a `line` query.

**goal**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Natural-language goal shown to people and to LLM judges.

**generation**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Strategy iteration that issued the query.

**meta**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Strategy-specific annotations (e.g. `{"role":"challenger"}`).

n_decisions()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Query.n_decisions)

Elementary judgments a careful evaluator makes (a burden proxy).
