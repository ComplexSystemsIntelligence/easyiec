> A robot path through a field of circular obstacles. The genome holds via-points of a centripetal Catmull–Rom spline from the start (lower left) to the goal (upper right).

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.PathPlanning.html

# easyiec.problems.PathPlanning

classeasyiec.problems.PathPlanning(*n_via=5*, *n_obstacles=8*, *seed=0*, *robot_radius=0.02*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

A robot path through a field of circular obstacles.

The genome holds via-points of a centripetal Catmull–Rom spline from the start (lower left) to the goal (upper right). [`objectives()`] reports the length, the minimum clearance (negative inside obstacles), the collision length and the curvature; via-points are draggable handles.

apply_edit(*x*, *handles*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.apply_edit)

Genome after the knots were moved to `handles`.

edit_handles(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.edit_handles)

Knot points `(k,2)` a person can drag (problems with editable curves).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.features)

Phenotype features in psychological space (default: image features).

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.objectives)

Key performance indicators (engineering problems); empty by default.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

random(*rng*, *n=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.random)

Via-points scattered around the straight line (random detours, not random zigzags).

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#PathPlanning.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.PathPlanning`

!

[Fuzzy partitions and robot paths: geometry an expert can judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_04_fuzzy_and_paths.html)

Fuzzy partitions and robot paths: geometry an expert can judge
