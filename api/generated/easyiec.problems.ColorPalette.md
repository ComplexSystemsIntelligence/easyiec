> Five-colour palettes previewed on a dashboard card. Colour 1 is the background, 2 the header band, 3 the text and one series, 4 and 5 the other series and an accent. The card makes legibility and harmony visible at once;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ColorPalette.html

# easyiec.problems.ColorPalette

classeasyiec.problems.ColorPalette[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ColorPalette)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Five-colour palettes previewed on a dashboard card.

Colour 1 is the background, 2 the header band, 3 the text and one series, 4 and 5 the other series and an accent. The card makes legibility and harmony visible at once; [`objectives()`] reports WCAG 2.1 contrast ratios (W3C, 2018), the colour spread and the colourfulness.

features(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ColorPalette.features)

Phenotype features in psychological space (default: image features).

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ColorPalette.objectives)

Key performance indicators (engineering problems); empty by default.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ColorPalette.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.ColorPalette`

!

[Panels: several evaluators, one decision](https://complexsystemsintelligence.github.io/easyiec/auto_examples/03_evaluators/plot_03_panels.html)

Panels: several evaluators, one decision

!

[Design: palettes, chart styles, faces and network drawings](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_04_design.html)

Design: palettes, chart styles, faces and network drawings
