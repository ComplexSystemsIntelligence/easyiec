> Sequential gallery (Koyama, Sato and Goto, 2020). A grid × grid gallery on the plane through the incumbent spanned by two expected-improvement maximizers;

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.strategies.SequentialGallery.html

# easyiec.strategies.SequentialGallery

classeasyiec.strategies.SequentialGallery(*grid=3*, *span=1.0*, *model=None*, ***kw*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/strategies/bayesian.html#SequentialGallery)

Bases: `_GPPrefStrategy`

Sequential gallery (Koyama, Sato and Goto, 2020).

A `grid×grid` gallery on the plane through the incumbent spanned by two expected-improvement maximizers; the evaluator picks one candidate (`select` with `n_select=1`), which is recorded as preferred to every other tile.

## Examples using `easyiec.strategies.SequentialGallery`

!

[Preferential Bayesian optimization, line search and gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/02_algorithms/plot_03_bayesian.html)

Preferential Bayesian optimization, line search and gallery

!

[Reports, animations and the burden of a session](https://complexsystemsintelligence.github.io/easyiec/auto_examples/04_validation/plot_06_reports.html)

Reports, animations and the burden of a session

!

[Photo enhancement: grading an image by eye](https://complexsystemsintelligence.github.io/easyiec/auto_examples/06_visual/plot_05_photo_enhancement.html)

Photo enhancement: grading an image by eye
