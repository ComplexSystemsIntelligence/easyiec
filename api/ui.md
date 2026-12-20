> Front ends for people: Jupyter/Colab gallery, desktop matplotlib gallery, and their shared controller. Jupyter/Colab gallery, matplotlib gallery and the shared controller.

Source: https://complexsystemsintelligence.github.io/easyiec/api/ui.html

# User interfaces

Front ends for people: Jupyter/Colab gallery, desktop matplotlib gallery, and their shared controller.

Jupyter/Colab gallery, matplotlib gallery and the shared controller.

## Classes

| [`GalleryController`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.GalleryController.html#easyiec.ui.GalleryController)(query[, evaluator, suggestion]) | Interactive answer under construction. |
|---|---|
| [`MatplotlibGallery`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.MatplotlibGallery.html#easyiec.ui.MatplotlibGallery)([problem, ncols, ...]) | Blocking desktop gallery. |
| [`JupyterGallery`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.JupyterGallery.html#easyiec.ui.JupyterGallery)(problem[, strategy, session, ...]) | An event-driven IEC application in a notebook cell. |

## Functions

| [`edit_handles_dialog`](https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.edit_handles_dialog.html#easyiec.ui.edit_handles_dialog)(problem, genome[, block]) | Drag the problem's handles; returns the edited genome (`None`if cancelled). |
|---|---|
