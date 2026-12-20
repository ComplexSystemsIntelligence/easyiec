> A user model with a hidden target. genome — the user wants a phenotype similar to this one (problem.utility(x, target)); dict — target values of named phenotype features;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.SimulatedUser.html

# easyiec.evaluators.SimulatedUser

classeasyiec.evaluators.SimulatedUser(*problem*, *target='random'*, ***, *noise=0.05*, *model='thurstone'*, *fatigue=0.0*, *fatigue_scale=50.0*, *lapse=0.0*, *position_bias=0.0*, *attention=None*, *shuffle=False*, *tie_threshold=0.0*, *rating_compression=0.0*, *drift=0.0*, *satisfice=None*, *edit_prob=0.0*, *edit_step=0.3*, *free_k=0.3333333333333333*, *comments=0.0*, *seed=None*, *name='simulated-user'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/simulated.html#SimulatedUser)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

A user model with a hidden target.

Parameters:

**problem**`Problem`

**target**`genome`, [`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), [`callable()`](https://docs.python.org/3/builtins/functions.html#callable), “random”, “default” or [`None`](https://docs.python.org/3/builtins/constants.html#None)

- genome — the user wants a phenotype similar to this one (`problem.utility(x,target)`);

- dict — target values of named phenotype features;

- callable — `genome->utilityin[0,1]`;

- `"random"` — a random genome drawn at construction;

- the name of one of `problem.presets()` — that preset genome;

- `"default"` / `None` — the problem’s own utility (engineering problems with explicit performance criteria).

**noise**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Standard deviation of the perceptual noise on the utility scale.

**model**{“thurstone”, “btl”}

Gaussian (Thurstone case V) or Gumbel (Bradley–Terry–Luce) noise.

**fatigue**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Relative noise increase per `fatigue_scale` answered queries: $\sigma_t=\sigma_0(1+\text{fatigue}\cdot t/\text{fatigue\_scale})$.

**lapse**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability of answering at random.

**position_bias**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Utility bonus of the first displayed candidate, decreasing linearly to 0 for the last one.

**attention**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Only the first `attention` displayed candidates are inspected carefully; the others get three times the noise.

**shuffle**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

Display candidates in random order (positions are recorded).

**tie_threshold**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Pairs closer than this (perceived) are declared ties.

**rating_compression**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Rating-scale compression towards the middle (0: none, 1: always middle).

**drift**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Random-walk step of the target genome per query (preference drift).

**satisfice**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Stop the session when a shown candidate reaches this true utility.

**edit_prob**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability of editing the top candidate towards the target (requires a genome target; produces Lamarckian edits).

**free_k**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Fraction chosen in free `select` queries.

**comments**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Probability of adding a verbal comment (“much brighter”) that names the semantic axis of the problem best aligned with the direction from the top choice to the target genome (requires `problem.semantic_axes` and a genome target); a model of verbal feedback for testing steering.

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**name**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

true_utility(*genome*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/evaluators/simulated.html#SimulatedUser.true_utility)

Noise-free utility of a genome (the oracle of benchmarks).
