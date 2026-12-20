> An event-driven IEC application in a notebook cell. Ignored when session is given. Default: HumanProxy (the person answers everything). A hybrid evaluator answers automatically and escalates.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.JupyterGallery.html

# easyiec.ui.JupyterGallery

classeasyiec.ui.JupyterGallery(*problem*, *strategy=None*, ***, *session=None*, *evaluator=None*, *assistant=None*, *image_size=160*, *ncols=None*, *seed=None*, *goal=None*, *max_auto=50*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/jupyter.html#JupyterGallery)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

An event-driven IEC application in a notebook cell.

Parameters:

**problem**`Problem`

**strategy**`Strategy`, `optional`

Ignored when `session` is given.

**session**`Session`, `optional`

**evaluator**`Evaluator`, `optional`

Default: [`HumanProxy`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.evaluators.HumanProxy.html#easyiec.evaluators.HumanProxy) (the person answers everything). A hybrid evaluator answers automatically and escalates.

**assistant**`Evaluator`, `optional`

AI evaluator behind the “Ask AI” button.

**image_size**[`int`](https://docs.python.org/3/builtins/functions.html#int)

Tile size in pixels.

**ncols**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

**seed**[`int`](https://docs.python.org/3/builtins/functions.html#int), `optional`

## Examples using `easyiec.ui.JupyterGallery`

!

[You and Claude together in a notebook gallery](https://complexsystemsintelligence.github.io/easyiec/auto_examples/07_claude/claude_03_hybrid_gallery.html)

You and Claude together in a notebook gallery
