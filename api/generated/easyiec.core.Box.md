> Axis-aligned box [mathbf l,mathbf u] with typed, named genes. Bounds in natural units; upper > lower elementwise. Gene names (default x0, x1,...). Used in plots, prompts and exports.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Box.html

# easyiec.core.Box

classeasyiec.core.Box(*lower*, *upper*, *names=None*, *kinds=None*, *log=None*, *categories=None*, *units=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Axis-aligned box $[\mathbf l,\mathbf u]$ with typed, named genes.

Parameters:

**lower, upper**[array_like](https://numpy.org/doc/stable/glossary.html#term-array_like)`of``shape` (d,)

Bounds in natural units; `upper>lower` elementwise.

**names**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Gene names (default `x0,x1,...`). Used in plots, prompts and exports.

**kinds**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of` {“real”, “int”, “cat”}, `optional`

Gene types; `"cat"` genes take values `0,...,n_cat-1` decoded by flooring a real in `[0,n_cat)`.

**log**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values), `optional`

Logarithmic scaling between the bounds (requires positive bounds).

**categories**[`dict`](https://docs.python.org/3/builtins/stdtypes.html#dict), `optional`

`{geneindex:listoflabels}` for categorical genes.

**units**[sequence](https://docs.python.org/3/glossary.html#term-sequence)`of`[`str`](https://docs.python.org/3/builtins/stdtypes.html#str), `optional`

Physical units shown in descriptions.

Examples

```
>>> b = Box([0, 1e-2], [1, 10], names=["mix", "gain"], log=[False, True])
>>> z = b.normalize([0.5, 0.1]); [round(float(v), 4) for v in z]
[0.5, 0.3333]
>>> [round(float(v), 4) for v in b.denormalize(z)]
[0.5, 0.1]

```

clip(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.clip)

Clip to the bounds.

decode(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.decode)

Genome → `{name:value}` with integer/categorical genes resolved.

denormalize(*z*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.denormalize)

Map unit-cube points to natural units (clipped to the box).

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.describe)

One line per gene with name, value and range (used in LLM prompts).

propertydim

Number of genes $d$.

label(*i*, *value*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.label)

Human-readable value of gene `i` (category label, rounded number + unit).

normalize(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.normalize)

Map natural-unit genomes to the unit cube (works row-wise on 2-D input).

sample(*rng*, *n=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/space.html#Box.sample)

Uniform samples in the unit cube mapped to natural units.
