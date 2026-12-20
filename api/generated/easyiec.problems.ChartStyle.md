> Styles of a small line/bar chart (colours, widths, grid, fonts, chart type). The data are fixed; only the visual encoding evolves.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.problems.ChartStyle.html

# easyiec.problems.ChartStyle

classeasyiec.problems.ChartStyle[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChartStyle)

Bases: [`Problem`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.Problem.html#easyiec.core.Problem)

Styles of a small line/bar chart (colours, widths, grid, fonts, chart type).

The data are fixed; only the visual encoding evolves. Useful to study how people and vision models judge readability and aesthetics of data visualizations; [`objectives()`] reports contrast of the series against the background and the minimum distinctness of series colours.

objectives(*x*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChartStyle.objectives)

Key performance indicators (engineering problems); empty by default.

render_plot(*x*, *ax*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChartStyle.render_plot)

Plot-type phenotypes (curves, layouts) draw here; used by `_image()`.

utility(*x*, *target=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/problems/design.html#ChartStyle.utility)

Default hidden utility in `[0,1]` (ground truth of benchmarks).

With a target genome it is a Gaussian similarity of standardized phenotype features; subclasses with explicit objectives override it.

## Examples using `easyiec.problems.ChartStyle`

!

[Design: palettes, chart styles, faces and network drawings](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_04_design.html)

Design: palettes, chart styles, faces and network drawings
