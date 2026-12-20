> Blocking desktop gallery. If it defines draw_column(genome, axes) the candidate is drawn into subplot_rows axes (MATLAB-style user function); otherwise its image.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.MatplotlibGallery.html

# easyiec.ui.MatplotlibGallery

classeasyiec.ui.MatplotlibGallery(*problem=None*, *ncols=None*, *subplot_rows=None*, *figsize=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/mpl.html#MatplotlibGallery)

Bases: [`Evaluator`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.Evaluator.html#easyiec.evaluators.Evaluator)

Blocking desktop gallery.

Parameters:

**problem**`Problem`

If it defines `draw_column(genome,axes)` the candidate is drawn into `subplot_rows` axes (MATLAB-style user function); otherwise its image.

**ncols**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**subplot_rows**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Rows of axes per candidate for `draw_column`.

build(*query*, *suggestion=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/mpl.html#MatplotlibGallery.build)

Create the figure and controller (no event loop; used by `evaluate()` and tests).

human=True

True for evaluators that stand for a person (counted as human effort)
