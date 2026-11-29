"""Self-contained HTML reports of IEC sessions."""

from __future__ import annotations

import base64
import html
import io

from matplotlib import pyplot as plt

__all__ = ["session_report"]

_CSS = """
body{font-family:Raleway,Helvetica,Arial,sans-serif;color:#1F2A36;max-width:1080px;margin:2em auto;padding:0 1em}
h1{color:#285780;border-bottom:3px solid #D55E00;padding-bottom:.2em}h2{color:#285780;margin-top:1.6em}
table{border-collapse:collapse;font-size:.9em}td,th{border-bottom:1px solid #D9DEE4;padding:.25em .8em;text-align:left}
.fig{margin:.6em 0}.fig img{max-width:100%}.small{color:#6B7785;font-size:.85em}
"""


def _png(fig) -> str:
    bio = io.BytesIO()
    fig.savefig(bio, format="png", dpi=110, bbox_inches="tight")
    plt.close(fig)
    return base64.b64encode(bio.getvalue()).decode("ascii")


def _img(fig, caption=""):
    return f'<div class="fig"><img src="data:image/png;base64,{_png(fig)}"/><div class="small">{html.escape(caption)}</div></div>'


def session_report(result, path: str, *, evaluator=None, title: str | None = None, max_history: int = 12) -> str:
    """Write an HTML report of a finished session (``Result`` or ``Session``) and return its path.

    Sections: summary and effort, the session film strip, the best candidate
    and its lineage, ground-truth curves (when an oracle was recorded), the
    genealogy, the search trajectory, gene trajectories, position bias of the
    answers, and the escalation timeline of hybrid evaluators.
    """
    from ..validation.judges import position_bias
    from ..validation.runs import burden
    from . import evaluation as ev
    from . import process as pr
    if hasattr(result, "result") and callable(result.result):
        evaluator = evaluator or getattr(result, "evaluator", None)
        result = result.result()
    log, problem = result.log, result.problem
    parts = [f"<h1>{html.escape(title or f'easyiec session — {problem.title}')}</h1>"]
    s = result.summary()
    b = burden(log)
    rows = "".join(f"<tr><th>{html.escape(str(k))}</th><td>{html.escape(str(v))}</td></tr>" for k, v in {**s, **b}.items())
    parts.append(f"<h2>Summary</h2><p>Goal: {html.escape(str(log.meta.get('goal')))}</p><table>{rows}</table>")
    if log.records:
        steps = list(range(len(log.records)))
        if len(steps) > max_history:
            idx = [round(i * (len(steps) - 1) / (max_history - 1)) for i in range(max_history)]
            steps = sorted(set(idx))
        cap = "one row per query; chosen candidates framed in vermilion, kept ones in green"
        parts.append("<h2>What the evaluator saw and chose</h2>" + _img(pr.plot_history(log, problem, steps), cap))
    if result.best is not None:
        fig = pr.plot_gallery(problem, [result.best], size=3.2, title="best candidate")
        parts.append("<h2>Best candidate</h2>" + _img(fig, problem.describe(result.best.genome)[:600]))
        try:
            parts.append(_img(pr.plot_lineage(log, problem, result.best.id), "lineage of the best candidate"))
        except Exception:  # noqa: BLE001
            pass
    xs, ys = log.curve()
    if len(xs):
        fig, ax = plt.subplots(figsize=(6.5, 3.6))
        pr.plot_anytime(result, ax=ax)
        parts.append("<h2>Ground truth</h2>" + _img(fig, "best-so-far utility of the shown candidates (oracle)"))
        fig, ax = plt.subplots(figsize=(7, 3.4))
        pr.plot_utility_by_step(log, ax=ax)
        parts.append(_img(fig, "utility distribution per query, chosen candidates in vermilion"))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    pr.plot_genealogy(log, ax=ax)
    parts.append("<h2>Genealogy</h2>" + _img(fig, "parent → child relations; the line marks the lineage of the best"))
    if problem.space is not None and len(log.shown_ids()) >= 4:
        fig, ax = plt.subplots(figsize=(6, 5))
        pr.plot_embedding(log, problem, ax=ax, color="true_utility" if len(xs) else "generation")
        parts.append("<h2>Search trajectory</h2>" + _img(fig, "PCA map of all shown candidates; the line connects chosen centroids"))
        fig, ax = plt.subplots(figsize=(7, 3.8))
        pr.plot_gene_trajectories(log, problem, ax=ax)
        parts.append(_img(fig, "gene values of the chosen candidates"))
    pb = position_bias(log)
    if pb["rate"]:
        fig, ax = plt.subplots(figsize=(5, 3))
        ev.plot_position_bias(pb, ax=ax)
        parts.append("<h2>Answer diagnostics</h2>" + _img(fig, "choice rate by display position"))
    if evaluator is not None and getattr(evaluator, "trace", None):
        fig, ax = plt.subplots(figsize=(7, 3.4))
        ev.plot_escalation(evaluator, ax=ax)
        parts.append("<h2>Escalation to people</h2>" + _img(fig, str(evaluator.summary())))
    rats = [r.feedback.rationale for r in log.records if r.feedback.rationale][:8]
    if rats:
        parts.append("<h2>Judge rationales (first queries)</h2><ul>" +
                     "".join(f"<li>{html.escape(t[:400])}</li>" for t in rats) + "</ul>")
    parts.append('<p class="small">Generated by easyiec.</p>')
    head = f"<meta charset='utf-8'><title>{html.escape(problem.title)}</title><style>{_CSS}</style>"
    doc = f"<!DOCTYPE html><html><head>{head}</head><body>{''.join(parts)}</body></html>"
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(doc)
    return path
