> Design of a fermentation temperature profile. Knots of the piecewise-linear profile (equally spaced in time). Integration step (h) of the fourth-order Runge–Kutta scheme.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.BeerFermentation.html

# easyiec.problems.BeerFermentation

classeasyiec.problems.BeerFermentation(*n_knots=6*, *horizon=150.0*, *dt=0.25*, *S0=130.0*, *diacetyl_limit=0.5*, *ethyl_acetate_band=(0.5,1.5)*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Design of a fermentation temperature profile.

Parameters:

**n_knots**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Knots of the piecewise-linear profile (equally spaced in time).

**horizon**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Batch horizon in hours.

**dt**[`float`](https://docs.python.org/3/builtins/functions.html#float)

Integration step (h) of the fourth-order Runge–Kutta scheme.

**diacetyl_limit, ethyl_acetate_band**[`float`](https://docs.python.org/3/builtins/functions.html#float), [`tuple`](https://docs.python.org/3/builtins/stdtypes.html#tuple)

Flavour specifications used by the default utility (illustrative values in the model’s concentration units; set them for a given beer).

apply_edit(*x*, *handles*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.apply_edit)

Genome after the knots were moved to `handles`.

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.describe)

Text description of a candidate (for text-only judges).

edit_handles(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.edit_handles)

Knot points `(k,2)` a person can drag (problems with editable curves).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.features)

Phenotype features in psychological space (default: image features).

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.objectives)

Key performance indicators (engineering problems); empty by default.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

simulate(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.simulate)

Time grid and states `[X_A,X_L,X_D,S,E,DY,EA]` (RK4).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/fermentation.html#BeerFermentation.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.BeerFermentation`

!

[Designing a beer fermentation temperature profile](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_03_beer_fermentation.html)

Designing a beer fermentation temperature profile
