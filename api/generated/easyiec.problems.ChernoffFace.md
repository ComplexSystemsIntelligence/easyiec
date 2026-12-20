> Chernoff faces (Chernoff, 1973): facial features as design variables. Thirteen genes control face shape, eyes, pupils, brows, nose and mouth.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChernoffFace.html

# easyiec.problems.ChernoffFace

classeasyiec.problems.ChernoffFace[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChernoffFace)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Chernoff faces (Chernoff, 1973): facial features as design variables.

Thirteen genes control face shape, eyes, pupils, brows, nose and mouth. The phenotype features are interpretable expression scores (happiness, surprise, anger) plus geometry, so goals such as “a friendly, happy face” can be stated for simulated users and LLM judges alike. A tribute to facial-composite IEC systems (Caldwell and Johnston, 1991).

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChernoffFace.features)

Phenotype features in psychological space (default: image features).

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChernoffFace.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChernoffFace.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.ChernoffFace`

!

[May the AI replace the annotators? The alt-test and prediction-powered inference](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_03_alt_test_ppi.html)

May the AI replace the annotators? The alt-test and prediction-powered inference

!

[Design: palettes, chart styles, faces and network drawings](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_04_design.html)

Design: palettes, chart styles, faces and network drawings
