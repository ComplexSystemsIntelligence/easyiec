> An evaluator’s answer to a Query. Only the fields of the query’s protocol need to be filled in; the remaining ones stay empty. Identifiers refer to Individual.id.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Feedback.html

# easyiec.core.Feedback

classeasyiec.core.Feedback(*query_id*, *kind*, *evaluator='unknown'*, *selected=<factory>*, *keep=<factory>*, *ranking=<factory>*, *ratings=<factory>*, *pair_results=<factory>*, *best=None*, *worst=None*, *line_index=None*, *edits=<factory>*, *comment=''*, *confidence=None*, *uncertainty=None*, *rationale=''*, *stop=False*, *escalated=False*, *positions=<factory>*, *cost=<factory>*, *meta=<factory>*, *timestamp=<factory>*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

An evaluator’s answer to a [`Query`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Query.html#easyiec.core.Query).

Only the fields of the query’s protocol need to be filled in; the remaining ones stay empty. Identifiers refer to `Individual.id`.

Attributes:

**selected**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Chosen candidates (`select`; parents in EASY-IEC terms).

**keep**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Candidates to be carried over unchanged (user-driven elitism).

**ranking**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Best-to-worst order; a partial ranking lists the top only.

**ratings**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{id:score}` on the query scale.

**pair_results**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of` ([`int`](https://docs.python.org/3/builtins/functions.html#int), [`int`](https://docs.python.org/3/builtins/functions.html#int), [`float`](https://docs.python.org/3/builtins/functions.html#float))

`(id_a,id_b,outcome)` with outcome 1 (a wins), 0 (b wins), 0.5 (tie).

**best, worst**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

`best_worst` answers.

**line_index**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

Index of the chosen sample of a `line` query.

**edits**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

`{id:new_genome}` direct modifications.

**comment**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Free text (“brighter, less cluttered”); used for verbal steering.

**confidence**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Self-reported confidence in `[0,1]`.

**uncertainty**[`float`](https://docs.python.org/3/builtins/functions.html#float), `optional`

Evaluator-estimated uncertainty in `[0,1]` (disagreement of panel members, inconsistency over permutations, …).

**rationale**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Explanation (LLM judges, people who type one).

**stop**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

The evaluator is satisfied and ends the session.

**escalated**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)

The answer was produced by a person after an AI escalation.

**positions**[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of`[`int`](https://docs.python.org/3/builtins/functions.html#int)

Identifiers in the order in which they were displayed.

**cost**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Effort spent (`queries`, `decisions`, `tokens_in`, `tokens_out`, `usd`, `seconds`, `human`).

**meta**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict)

Anything else (`true_utility` of simulated users, raw LLM output, member answers of a panel).

chosen(*query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback.chosen)

The ‘winners’: selected/kept, the ranked top, the best, the line choice, pair winners.

order(*query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback.order)

Candidates from best to worst (ties broken by display order).

to_pairs(*query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback.to_pairs)

Weighted pairwise preferences `(winner,loser,weight)`.

Ties appear in both directions with weight 0.5. `select` yields every chosen ≻ every unchosen; `rank` all ordered pairs of the ranked prefix and ranked ≻ unranked; `rate` every pair with different scores (weight proportional to the score difference); `best_worst` best ≻ others ≻ worst; `line` the chosen sample ≻ the other samples; edits add edited ≻ original (the edited individual carries `meta['edited_from']`).

utilities(*query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback.utilities)

A utility in `[0,1]` for every candidate of `query`.

`select`: 1 for chosen and kept, 0 otherwise; `rank`: normalized Borda score (unranked candidates share the lowest score); `rate`: normalized score; `pairs`: Copeland score (wins + ties/2 over comparisons); `best_worst`: 1, 0.5, 0; `line`: closeness in `t` to the chosen sample.

validate(*query*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#Feedback.validate)

Check consistency with `query` and return `self`.
