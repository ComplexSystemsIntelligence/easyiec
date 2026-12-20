> Base class of interactive optimization problems. Subclasses set space and implement render() and/or _image(); everything else has a sensible default. Registry key (easyiec.problems.make(name)).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html

# easyiec.core.Problem

classeasyiec.core.Problem[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Base class of interactive optimization problems.

Subclasses set `space` and implement [`render()`] and/or `_image()`; everything else has a sensible default.

Attributes:

**name**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Registry key (`easyiec.problems.make(name)`).

**title**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Display name.

**domain**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Application area (`"processengineering"`, `"imageprocessing"`, `"generativeart"`, …).

**goal**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

Default goal in natural language (shown to people and LLM judges).

**description**[`str`](https://docs.python.org/3/builtins/stdtypes.html#str)

What a candidate looks like; prepended to LLM prompts.

**space**[`Box`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Box.html#easyiec.core.Box)

Real-coded search space (`None` for structured genomes).

**image_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Default side of rendered images.

apply_edit(*x*, *handles*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.apply_edit)

Genome after the knots were moved to `handles`.

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.describe)

Text description of a candidate (for text-only judges).

descriptor(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.descriptor)

2-D behaviour descriptor in `[0,1]^2` for quality-diversity archives.

descriptors=((0,(0.0,1.0)),(2,(0.0,1.0)))

indices of two features spanning a quality-diversity map, with ranges

edit_handles(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.edit_handles)

Knot points `(k,2)` a person can drag (problems with editable curves).

feature_names=['brightness','contrast','colorfulness','saturation','hue_x','hue_y','entropy','edge_density','symmetry_lr','symmetry_ud','coverage','complexity']

phenotype descriptor names (default: generic image features)

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.features)

Phenotype features in psychological space (default: image features).

modality='image'

modality presented to judges: “image” or “text”

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.objectives)

Key performance indicators (engineering problems); empty by default.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

random(*rng*, *n=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.random)

Random genome(s) from the search space.

render(*x*, *ax=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.render)

Draw the phenotype on a matplotlib `Axes` and return it.

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

repair(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.repair)

Make a genome feasible (default: clip to the box).

semantic_axes={}

`{phrase:directionvectorintheunitcube}` for verbal steering

to_image(*x*, *size=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.to_image)

uint8 RGB image of the phenotype (`size×size`).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/problem.html#Problem.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

utility_width=0.15

width of the default target-similarity utility (root-mean-square feature distance)
