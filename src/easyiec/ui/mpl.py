"""Interactive matplotlib gallery: the desktop front end in the spirit of the EASY-IEC figures.

:class:`MatplotlibGallery` is a *blocking* evaluator: ``evaluate(query)`` opens
a figure (one column per candidate, optionally several subplot rows per
candidate drawn by a user function, as in the MATLAB toolbox), lets the person
click candidates (once = chosen, twice = keep) and returns when *Next* is
pressed. *Edit* opens a direct-manipulation editor of the problem's handles
(temperature knots, membership-function peaks, path via-points) with a live
preview — the EASY-IEC v2 interaction. Requires an interactive backend
(TkAgg, QtAgg, macosx).
"""

from __future__ import annotations

import numpy as np

from ..core.feedback import Feedback, Query
from ..evaluators.base import Evaluator
from .controller import GalleryController

__all__ = ["MatplotlibGallery", "edit_handles_dialog"]

_EDGE = {0: "#D9DEE4", 1: "#D55E00", 2: "#009E73"}


class MatplotlibGallery(Evaluator):
    """Blocking desktop gallery.

    Parameters
    ----------
    problem : Problem
        If it defines ``draw_column(genome, axes)`` the candidate is drawn into
        ``subplot_rows`` axes (MATLAB-style user function); otherwise its image.
    ncols : int, optional
    subplot_rows : int
        Rows of axes per candidate for ``draw_column``.
    """

    name = "human-mpl"
    human = True

    def __init__(self, problem=None, ncols: int | None = None, subplot_rows: int | None = None, figsize=None):
        self.problem = problem
        self.ncols = ncols
        self.subplot_rows = subplot_rows or getattr(problem, "subplot_rows", 1)
        self.figsize = figsize

    def attach(self, session):
        self.session = session
        self.problem = self.problem or session.problem

    def build(self, query: Query, suggestion: Feedback | None = None):
        """Create the figure and controller (no event loop; used by :meth:`evaluate` and tests)."""
        import matplotlib.pyplot as plt
        from matplotlib.widgets import Button
        ctrl = GalleryController(query, self.name, suggestion)
        n = len(query.items)
        column = hasattr(self.problem, "draw_column")
        rows_per = self.subplot_rows if column else 1
        ncols = self.ncols or (n if column else int(np.ceil(np.sqrt(n))))
        nrows = int(np.ceil(n / ncols)) * rows_per
        fig = plt.figure(figsize=self.figsize or (2.0 * ncols, 2.0 * nrows / rows_per * (1 + 0.3 * (rows_per - 1)) + 0.9))
        gs = fig.add_gridspec(nrows, ncols, left=0.03, right=0.97, top=0.9, bottom=0.12, hspace=0.35)
        tiles = []
        for k, ind in enumerate(query.items):
            r0, c = divmod(k, ncols)
            axes = [fig.add_subplot(gs[r0 * rows_per + j, c]) for j in range(rows_per)]
            if column:
                self.problem.draw_column(ind.genome, axes)
            else:
                axes[0].imshow(self.problem.to_image(ind.genome, 160))
                axes[0].set_xticks([])
                axes[0].set_yticks([])
            axes[0].set_title(f"{k + 1}", fontsize=8)
            tiles.append(axes)
        fig.suptitle(f"Generation {query.generation}: {query.goal or ''}"[:120], fontsize=9)
        state = {"done": False, "fig": fig, "ctrl": ctrl, "tiles": tiles}

        def refresh():
            for k, axes in enumerate(tiles):
                lab = ctrl.label(k)
                m = 1 if lab.startswith(("chosen", "rank", "best")) else (2 if lab.startswith(("keep", "worst")) else 0)
                for ax in axes:
                    for s in ax.spines.values():
                        s.set_color(_EDGE[m])
                        s.set_linewidth(3 if m else 1)
                axes[0].set_title(f"{k + 1} {lab}".strip(), fontsize=8, color=_EDGE[m] if m else "#1F2A36")
            fig.canvas.draw_idle()

        def on_click(event):
            for k, axes in enumerate(tiles):
                if event.inaxes in axes:
                    if query.kind == "rate":
                        lo, hi = query.scale
                        ctrl.rate(k, lo + (hi - lo) * (1 - (event.ydata or 0) / max(axes[0].get_ylim()[0], 1)))
                    else:
                        ctrl.toggle(k)
                    refresh()

        def finish(stop=False):
            ctrl.stop = stop
            ok, msg = ctrl.ready()
            if not ok:
                fig.suptitle(msg, color="#D55E00", fontsize=9)
                fig.canvas.draw_idle()
                return
            state["done"] = True
            try:
                fig.canvas.stop_event_loop()
            except Exception:  # noqa: BLE001
                pass

        def edit(_):
            chosen = [k for k, m in enumerate(ctrl.marks) if m] or [0]
            k = chosen[0]
            if getattr(self.problem, "editable", False):
                g = edit_handles_dialog(self.problem, ctrl.edits.get(k, query.items[k].genome))
            else:
                g = None
            if g is not None:
                ctrl.edit(k, g)
                refresh()

        fig.canvas.mpl_connect("button_press_event", on_click)
        bx = fig.add_axes([0.62, 0.02, 0.11, 0.06])
        bs = fig.add_axes([0.75, 0.02, 0.1, 0.06])
        be = fig.add_axes([0.87, 0.02, 0.1, 0.06])
        state["buttons"] = (Button(bx, "Next"), Button(bs, "Stop"), Button(be, "Edit"))
        state["buttons"][0].on_clicked(lambda _: finish(False))
        state["buttons"][1].on_clicked(lambda _: finish(True))
        state["buttons"][2].on_clicked(edit)
        state["refresh"] = refresh
        state["click"] = on_click
        state["finish"] = finish
        refresh()
        return state

    def evaluate(self, query: Query, suggestion: Feedback | None = None) -> Feedback:
        import matplotlib.pyplot as plt
        st = self.build(query, suggestion)
        plt.show(block=False)
        while not st["done"] and plt.fignum_exists(st["fig"].number):
            st["fig"].canvas.start_event_loop(timeout=0.5)
        if not st["done"]:
            st["ctrl"].stop = True
        plt.close(st["fig"])
        return st["ctrl"].feedback()


def edit_handles_dialog(problem, genome, block: bool = True):
    """Drag the problem's handles; returns the edited genome (``None`` if cancelled).

    Left: handles connected in order (drag with the mouse); right: live preview
    of the phenotype. Close the window or press *Apply* to accept.
    """
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Button
    H = np.array(problem.edit_handles(genome), float)
    fig, (ax, axp) = plt.subplots(1, 2, figsize=(9, 4))
    line, = ax.plot(H[:, 0], H[:, 1], "-o", color="#285780", ms=8, picker=True)
    axp.imshow(problem.to_image(genome, 220))
    axp.axis("off")
    ax.set_title("drag the handles", fontsize=9)
    state = {"idx": None, "H": H, "ok": False}
    pad_x = (H[:, 0].max() - H[:, 0].min()) * 0.1 + 1e-3
    lo, hi = (problem.space.lower.min(), problem.space.upper.max())
    ax.set_xlim(H[:, 0].min() - pad_x, H[:, 0].max() + pad_x)
    ax.set_ylim(min(lo, H[:, 1].min()) - 0.05 * (hi - lo), max(hi, H[:, 1].max()) + 0.05 * (hi - lo))

    def press(ev):
        if ev.inaxes is not ax:
            return
        d = np.hypot(*(ax.transData.transform(state["H"]) - np.array([ev.x, ev.y])).T)
        state["idx"] = int(np.argmin(d)) if d.min() < 12 else None

    def move(ev):
        if state["idx"] is None or ev.inaxes is not ax:
            return
        state["H"][state["idx"]] = [ev.xdata, ev.ydata]
        line.set_data(state["H"][:, 0], state["H"][:, 1])
        fig.canvas.draw_idle()

    def release(ev):
        if state["idx"] is not None:
            g = problem.apply_edit(genome, state["H"])
            axp.images[0].set_data(problem.to_image(g, 220))
            fig.canvas.draw_idle()
        state["idx"] = None

    fig.canvas.mpl_connect("button_press_event", press)
    fig.canvas.mpl_connect("motion_notify_event", move)
    fig.canvas.mpl_connect("button_release_event", release)
    bok = Button(fig.add_axes([0.85, 0.01, 0.12, 0.07]), "Apply")

    def ok(_):
        state["ok"] = True
        plt.close(fig)

    bok.on_clicked(ok)
    if block:
        plt.show(block=True)
    return problem.apply_edit(genome, state["H"]) if (state["ok"] or not block) else None
