> Interpretable fuzzy partitions of a variable (five linguistic terms on [0, 1]). Triangular membership functions (shoulders at both ends) with evolvable peaks and half-widths.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.FuzzyPartitionDesign.html

# easyiec.problems.FuzzyPartitionDesign

classeasyiec.problems.FuzzyPartitionDesign(*n_terms=5*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Interpretable fuzzy partitions of a variable (five linguistic terms on `[0,1]`).

Triangular membership functions (shoulders at both ends) with evolvable peaks and half-widths. Interpretability of fuzzy partitions — coverage (ε-completeness), distinguishability of neighbouring terms and the Ruspini condition $\sum_i\mu_i(x)=1$ (Ruspini, 1969) — is a classical concern of fuzzy modelling; the overlap of terms is measured by the similarity $|A\cap B|/|A\cup B|$ used in rule-base simplification (Setnes et al., 1998). Peaks and feet are draggable handles.

apply_edit(*x*, *handles*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.apply_edit)

Genome after the knots were moved to `handles`.

describe(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.describe)

Text description of a candidate (for text-only judges).

edit_handles(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.edit_handles)

Knot points `(k,2)` a person can drag (problems with editable curves).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.features)

Phenotype features in psychological space (default: image features).

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.objectives)

Key performance indicators (engineering problems); empty by default.

presets()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.presets)

Named, hand-picked genomes (`{name:genome}`) for seeding and demos.

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

repair(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.repair)

Clip and order the terms by their peaks (widths travel with their peaks).

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/engineering.html#FuzzyPartitionDesign.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.FuzzyPartitionDesign`

!

[Fuzzy partitions and robot paths: geometry an expert can judge](https://complexsystemsintelligence.github.io/easyiec/auto_examples/05_engineering/plot_04_fuzzy_and_paths.html)

Fuzzy partitions and robot paths: geometry an expert can judge
