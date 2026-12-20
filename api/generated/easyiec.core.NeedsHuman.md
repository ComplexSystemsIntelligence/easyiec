> Raised by an evaluator that must hand the query over to a person. Front ends (the Jupyter gallery, the matplotlib gallery) catch it, show the query, optionally prefilled with the AI suggestion, and answer with…

Source: https://complexsystemsintelligence.github.io/easyiec/api/generated/easyiec.core.NeedsHuman.html

# easyiec.core.NeedsHuman

classeasyiec.core.NeedsHuman(*query*, *suggestion=None*, *reason=''*)[[source]](https://complexsystemsintelligence.github.io/easyiec/_modules/easyiec/core/feedback.html#NeedsHuman)

Bases: [`Exception`](https://docs.python.org/3/builtins/exceptions.html#Exception)

Raised by an evaluator that must hand the query over to a person.

Front ends (the Jupyter gallery, the matplotlib gallery) catch it, show the query, optionally prefilled with the AI suggestion, and answer with `easyiec.Session.tell()`.
