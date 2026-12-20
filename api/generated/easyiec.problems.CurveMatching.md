> Match a hidden target curve; the phenotype is a plotted Fourier series. Genes are the amplitudes and phases of n_harmonics harmonics.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.CurveMatching.html

# easyiec.problems.CurveMatching

classeasyiec.problems.CurveMatching(*n_harmonics=4*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#CurveMatching)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Match a hidden target curve; the phenotype is a plotted Fourier series.

Genes are the amplitudes and phases of `n_harmonics` harmonics. A classic visual IEC benchmark: people (and vision models) judge the shape of curves easily, while the genotype–phenotype map is nonlinear.

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#CurveMatching.features)

Phenotype features in psychological space (default: image features).

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#CurveMatching.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/benchmark.html#CurveMatching.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.
