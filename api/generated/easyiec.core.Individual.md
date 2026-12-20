> A candidate solution shown to an evaluator. Natural-unit genome (numpy.ndarray for real-coded problems, a string or a list for text problems). Identifier unique within a session.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Individual.html

# easyiec.core.Individual

classeasyiec.core.Individual(*genome*, *id=-1*, *generation=0*, *parents=()*, *origin='init'*, *params=<factory>*, *meta=<factory>*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/individual.html#Individual)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

A candidate solution shown to an evaluator.

Attributes:

**genome**`Any`

Natural-unit genome (`numpy.ndarray` for real-coded problems, a string or a list for text problems).

**id**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Identifier unique within a session.

**generation**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Iteration of the strategy that created the individual.

**parents**[`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Identifiers of the parents (empty for the initial population).

**origin**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Variation operator that produced it (`"init"`, `"crossover"`, `"mutation"`, `"edit"`, `"llm"`, `"pso"`, …).

**params**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Strategy parameters carried by the individual (e.g. ES step sizes).

**meta**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Free annotations: oracle utility, phenotype features, cached images.
