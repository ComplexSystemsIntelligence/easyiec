Example gallery
===============

Every example builds its own problem, runs an interactive evolutionary process
with a simulated, metric or AI evaluator, explains what happens and ends with a
picture of the process. The examples run without a network connection: the AI
judges are replaced by the offline ``MockJudgeClient``, and the last section shows
the same code with Claude. Replace the evaluator by ``easyiec.ui.JupyterGallery``
and you become the evaluator yourself. The same scripts produce the figures of
the book.
