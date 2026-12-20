> Short texts (slogans, taglines) for a given topic. Words the default (simulated-user) utility rewards. Use LLMText variation; otherwise TemplateText. Text description of a candidate (for text-only judges).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.TextDesign.html

# easyiec.problems.TextDesign

classeasyiec.problems.TextDesign(*topic='theopendayofauniversityoftechnology'*, *keywords=('future','together','discover')*, *client=None*, *max_words=8*, *language='English'*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Short texts (slogans, taglines) for a given topic.

Parameters:

**topic**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

**keywords**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Words the default (simulated-user) utility rewards.

**client**`LLMClient`, `optional`

Use [`LLMText`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.LLMText.html#easyiec.problems.LLMText) variation; otherwise [`TemplateText`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.TemplateText.html#easyiec.problems.TemplateText).

**max_words**[`int`](https://docs.python.org/3/builtins/functions.html#int)

**language**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign.describe)

Text description of a candidate (for text-only judges).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign.features)

Phenotype features in psychological space (default: image features).

modality='text'

modality presented to judges: “image” or “text”

random(*rng*, *n=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign.random)

Random genome(s) from the search space.

repair(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign.repair)

Make a genome feasible (default: clip to the box).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/text.html#TextDesign.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.TextDesign`

!

[Beyond images: melodies and slogans](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_06_music_and_text.html)

Beyond images: melodies and slogans
