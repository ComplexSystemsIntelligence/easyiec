"""Interactive gallery for Jupyter, JupyterLab, VS Code and Google Colab (ipywidgets).

>>> import easyiec as ei
>>> from easyiec.problems import JuliaSet
>>> from easyiec.strategies import InteractiveGA
>>> app = ei.ui.JupyterGallery(JuliaSet(), InteractiveGA())   # doctest: +SKIP
>>> app                                                        # doctest: +SKIP

With ``evaluator=EscalationEvaluator(ai_judge, HumanProxy())`` the AI answers
confident queries by itself and hands the uncertain ones to the person, with
its suggestion preselected; ``assistant=ai_judge`` adds an "Ask AI" button
that prefills the current answer.
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import NeedsHuman
from ..core.session import Session
from ..evaluators.human import HumanProxy
from ..imaging import png_bytes
from .controller import GalleryController

__all__ = ["JupyterGallery"]

_COLORS = {0: "#D9DEE4", 1: "#D55E00", 2: "#009E73"}


class JupyterGallery:
    """An event-driven IEC application in a notebook cell.

    Parameters
    ----------
    problem : Problem
    strategy : Strategy, optional
        Ignored when ``session`` is given.
    session : Session, optional
    evaluator : Evaluator, optional
        Default: :class:`~easyiec.evaluators.human.HumanProxy` (the person
        answers everything). A hybrid evaluator answers automatically and
        escalates.
    assistant : Evaluator, optional
        AI evaluator behind the "Ask AI" button.
    image_size : int
        Tile size in pixels.
    ncols : int, optional
    seed : int, optional
    """

    def __init__(self, problem, strategy=None, *, session: Session | None = None, evaluator=None, assistant=None,
                 image_size: int = 160, ncols: int | None = None, seed: int | None = None, goal: str | None = None,
                 max_auto: int = 50):
        import ipywidgets as w
        self.w = w
        self.problem = problem
        self.session = session or Session(problem, strategy, evaluator or HumanProxy(), seed=seed, goal=goal)
        self.assistant = assistant
        if assistant is not None and hasattr(assistant, "attach"):
            assistant.attach(self.session)
        self.image_size = image_size
        self.ncols = ncols
        self.max_auto = max_auto
        self.controller: GalleryController | None = None
        self.header = w.HTML()
        self.grid = w.VBox()
        self.comment = w.Text(placeholder="optional comment, e.g. 'brighter, less cluttered' (verbal steering)",
                              layout=w.Layout(width="70%"))
        self.next_btn = w.Button(description="Next generation", button_style="primary", icon="forward")
        self.stop_btn = w.Button(description="Finish", icon="stop")
        self.ai_btn = w.Button(description="Ask AI", icon="magic", disabled=assistant is None)
        self.status = w.HTML()
        self.editor = w.VBox()
        self.next_btn.on_click(lambda _: self._on_next())
        self.stop_btn.on_click(lambda _: self._on_stop())
        self.ai_btn.on_click(lambda _: self._on_ai())
        self.root = w.VBox([self.header, self.grid, self.editor,
                            w.HBox([self.next_btn, self.stop_btn, self.ai_btn]), self.comment, self.status])
        self._advance()

    # ------------------------------------------------------------------ display
    def _ipython_display_(self):
        from IPython.display import display
        display(self.root)

    def show(self):
        return self.root

    def _header(self, extra=""):
        s = self.session
        last = s.log.records[-1] if s.log.records else None
        stats = (f"queries {last.n_queries_cum} · shown {last.n_items_cum} · human {last.human_cum}" if last else "start")
        q = self.controller.query if self.controller else None
        kind = {"select": "Click candidates: once = chosen (parent), twice = keep unchanged.",
                "rank": "Click candidates in order of preference.", "rate": "Rate every candidate.",
                "pairs": "Decide every pair.", "best_worst": "Click the best, then the worst.",
                "line": "Choose the best sample along the slider."}.get(q.kind if q else "", "")
        self.header.value = (f"<h3 style='color:#285780;margin:0'>{self.problem.title} — generation "
                             f"{s.strategy.generation}</h3><div><b>Goal:</b> {s.goal}</div>"
                             f"<div style='color:#6B7785'>{kind} {stats} {extra}</div>")

    def _tile(self, k, ind):
        w = self.w
        img = w.Image(value=png_bytes(self.problem.to_image(ind.genome, self.image_size)), format="png",
                      layout=w.Layout(width=f"{self.image_size}px", height=f"{self.image_size}px",
                                      border=f"4px solid {_COLORS[0]}"))
        btn = w.Button(description=f"{k + 1}", layout=w.Layout(width=f"{self.image_size}px"))
        parts = [img, btn]
        q = self.controller.query
        if q.kind == "rate":
            lo, hi = q.scale
            sl = w.FloatSlider(min=lo, max=hi, step=0.5, value=self.controller.ratings[k] or (lo + hi) / 2,
                               layout=w.Layout(width=f"{self.image_size}px"), readout_format=".1f")
            sl.observe(lambda ch, k=k: self.controller.rate(k, ch["new"]), names="value")
            self.controller.rate(k, sl.value)
            parts.append(sl)
        if self.problem.space is not None:
            ed = w.Button(description="edit genes", icon="sliders", layout=w.Layout(width=f"{self.image_size}px"))
            ed.on_click(lambda _, k=k: self._open_editor(k))
            parts.append(ed)

        def click(_, k=k):
            self.controller.toggle(k)
            self._refresh()

        btn.on_click(click)
        box = w.VBox(parts, layout=w.Layout(margin="3px"))
        box._img, box._btn = img, btn
        return box

    def _render(self):
        w = self.w
        q = self.controller.query
        if q.kind == "pairs":
            rows = []
            for k, (a, b) in enumerate(q.pairs):
                ia, ib = q.items[a], q.items[b]
                ima = w.Image(value=png_bytes(self.problem.to_image(ia.genome, self.image_size)), format="png")
                imb = w.Image(value=png_bytes(self.problem.to_image(ib.genome, self.image_size)), format="png")
                tb = w.ToggleButtons(options=[("A (left)", 1.0), ("tie", 0.5), ("B (right)", 0.0)],
                                     value=self.controller.pairs[k])
                tb.observe(lambda ch, k=k: self.controller.choose_pair(k, ch["new"]), names="value")
                rows.append(w.HBox([ima, w.VBox([w.HTML(f"<b>pair {k + 1}</b>"), tb]), imb]))
            self.tiles = []
            self.grid.children = rows
            return
        self.tiles = [self._tile(k, ind) for k, ind in enumerate(q.items)]
        if q.kind == "line":
            sl = w.IntSlider(min=1, max=len(q.items), value=(self.controller.line_index or 0) + 1,
                             description="choice", layout=w.Layout(width="60%"))

            def mv(ch):
                self.controller.set_line(ch["new"] - 1)
                self._refresh()

            sl.observe(mv, names="value")
            self.grid.children = [w.HBox(self.tiles, layout=w.Layout(flex_flow="row wrap")), sl]
        else:
            n = len(self.tiles)
            ncols = self.ncols or int(np.ceil(np.sqrt(n)))
            rows = [w.HBox(self.tiles[i:i + ncols]) for i in range(0, n, ncols)]
            self.grid.children = rows
        self._refresh()

    def _refresh(self):
        for k, t in enumerate(getattr(self, "tiles", [])):
            lab = self.controller.label(k)
            mark = 0
            if lab.startswith(("chosen", "rank", "best")):
                mark = 1
            elif lab.startswith(("keep", "worst")):
                mark = 2
            t._img.layout.border = f"4px solid {_COLORS[mark]}"
            t._btn.description = f"{k + 1} {lab}".strip()

    # ------------------------------------------------------------------ editor
    def _open_editor(self, k):
        w = self.w
        ind = self.controller.query.items[k]
        sp = self.problem.space
        g = self.controller.edits.get(k, np.asarray(ind.genome, float)).copy()
        preview = w.Image(value=png_bytes(self.problem.to_image(g, self.image_size)), format="png")
        sliders = []
        for i, name in enumerate(sp.names):
            s = w.FloatSlider(min=float(sp.lower[i]), max=float(sp.upper[i]), value=float(g[i]),
                              step=float((sp.upper[i] - sp.lower[i]) / 200), description=name[:14],
                              continuous_update=False, layout=w.Layout(width="420px"))

            def ch(change, i=i):
                g[i] = change["new"]
                preview.value = png_bytes(self.problem.to_image(g, self.image_size))

            s.observe(ch, names="value")
            sliders.append(s)
        ok = w.Button(description="apply edit", button_style="success")
        cancel = w.Button(description="cancel")

        def apply(_):
            self.controller.edit(k, g.copy())
            self.tiles[k]._img.value = png_bytes(self.problem.to_image(g, self.image_size))
            self.editor.children = []
            self._refresh()

        ok.on_click(apply)
        cancel.on_click(lambda _: setattr(self.editor, "children", []))
        self.editor.children = [w.HTML(f"<b>Edit candidate {k + 1}</b> (direct manipulation, EASY-IEC v2 style)"),
                                w.HBox([w.VBox(sliders[:30]), preview]), w.HBox([ok, cancel])]

    # ------------------------------------------------------------------ loop
    def _advance(self):
        """Answer automatically while the evaluator can; show the first query that needs the person."""
        s = self.session
        suggestion = None
        for _ in range(self.max_auto):
            reason = s.budget.exhausted(s)
            if reason or s.stopped:
                self._finish(reason or s.stopped)
                return
            q = s.ask()
            if s.evaluator is None or isinstance(s.evaluator, HumanProxy):
                break
            try:
                fb = s.evaluator.evaluate(q)
            except NeedsHuman as nh:
                suggestion = nh.suggestion
                break
            s.tell(fb)
        else:
            q = s.ask()
        self.controller = GalleryController(s.ask(), "human", suggestion)
        self._header("· AI suggestion preselected" if suggestion is not None else "")
        self._render()

    def _on_next(self):
        self.controller.comment = self.comment.value
        ok, msg = self.controller.ready()
        if not ok:
            self.status.value = f"<span style='color:#D55E00'>{msg}</span>"
            return
        self.status.value = ""
        self.session.tell(self.controller.feedback())
        self.comment.value = ""
        self._advance()

    def _on_stop(self):
        if self.controller is not None:
            self.controller.stop = True
            fb = self.controller.feedback()
            ok, _ = self.controller.ready()
            self.session.tell(fb)
        self._finish("person")

    def _on_ai(self):
        if self.assistant is None or self.controller is None:
            return
        fb = self.assistant.evaluate(self.controller.query)
        self.controller = GalleryController(self.controller.query, "human", fb)
        self.status.value = f"AI suggestion: {fb.summary()}" + (f"<br><i>{fb.rationale[:300]}</i>" if fb.rationale else "")
        self._render()

    def _finish(self, reason):
        w = self.w
        best = self.session.best
        self.next_btn.disabled = True
        self.stop_btn.disabled = True
        img = []
        if best is not None:
            img = [w.Image(value=png_bytes(self.problem.to_image(best.genome, 2 * self.image_size)), format="png")]
        self.grid.children = [w.HTML(f"<h4>Session finished ({reason}). Best candidate:</h4>"), *img,
                              w.HTML(f"<pre>{self.problem.describe(best.genome) if best is not None else ''}</pre>")]
        self.header.value = f"<h3 style='color:#285780'>{self.problem.title} — finished</h3>"

    @property
    def result(self):
        return self.session.result()
