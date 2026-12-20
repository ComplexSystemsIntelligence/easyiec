> Interactive answer under construction. select marks cycle none → chosen (parent) → kept (survives unchanged) → none, as the EASY-IEC v2 buttons did. rank records the click order.

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.ui.GalleryController.html

# easyiec.ui.GalleryController

classeasyiec.ui.GalleryController(*query*, *evaluator='human'*, *suggestion=None*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/controller.html#GalleryController)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Interactive answer under construction.

`select` marks cycle *none → chosen (parent) → kept (survives unchanged) → none*, as the EASY-IEC v2 buttons did. `rank` records the click order. `best_worst`: the first click marks the best, the second the worst.

choose_pair(*k*, *outcome*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/controller.html#GalleryController.choose_pair)

Outcome 1: left (A) wins, 0: right (B) wins, 0.5: tie.

label(*k*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/controller.html#GalleryController.label)

Short status text of candidate `k` for the views.

ready()[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/controller.html#GalleryController.ready)

Is the answer complete? (message explains what is missing).

toggle(*k*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/ui/controller.html#GalleryController.toggle)

Click on candidate `k`; returns its new mark.
