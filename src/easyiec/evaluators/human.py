"""People as evaluators: hand-over signal and a console front end.

Graphical front ends live in :mod:`easyiec.ui` (Jupyter/Colab gallery,
interactive matplotlib figure).
"""

from __future__ import annotations

import os
import tempfile

from ..core.feedback import Feedback, NeedsHuman, Query
from .base import Evaluator

__all__ = ["HumanProxy", "ConsoleEvaluator"]


class HumanProxy(Evaluator):
    """Stands for a person in an event-driven front end: raises :class:`NeedsHuman`.

    The Jupyter gallery catches the signal, shows the query (prefilled with the
    AI suggestion when the proxy sits inside an
    :class:`~easyiec.evaluators.hybrid.EscalationEvaluator`) and answers through
    :meth:`easyiec.Session.tell`.
    """

    name = "human"
    human = True

    def evaluate(self, query: Query) -> Feedback:
        raise NeedsHuman(query)


class ConsoleEvaluator(Evaluator):
    """Terminal front end: saves the gallery as a PNG and reads the answer from ``input()``.

    Accepted input: labels separated by spaces (``select``/``rank``),
    ``label=score`` pairs (``rate``), ``A``/``B``/``=`` per duel (``pairs``),
    two labels (``best_worst``), one label (``line``); ``q`` stops the session,
    ``# text`` adds a steering comment.
    """

    name = "console"
    human = True

    def __init__(self, problem=None, image_size: int = 160, input_fn=input, show=None):
        self.problem = problem
        self.image_size = image_size
        self.input_fn = input_fn
        self.show = show

    def attach(self, session):
        self.session = session
        self.problem = self.problem or session.problem

    def evaluate(self, query: Query) -> Feedback:
        from PIL import Image

        from ..imaging import compose_grid
        labels = [str(k + 1) for k in range(len(query.items))]
        imgs = [self.problem.to_image(it.genome, self.image_size) for it in query.items]
        path = os.path.join(tempfile.gettempdir(), f"easyiec_query_{query.id}.png")
        Image.fromarray(compose_grid(imgs, labels, tile=self.image_size)).save(path)
        if self.show:
            self.show(path)
        print(f"\nGeneration {query.generation} — goal: {query.goal}\nGallery saved to {path}")
        prompts = {"select": "Labels of the candidates you choose", "rank": "Labels best to worst",
                   "rate": f"label=score pairs on {query.scale}", "best_worst": "best and worst label",
                   "line": "label of the best sample",
                   "pairs": "for each pair (" + ", ".join(f"{query.pairs[k][0] + 1}-{query.pairs[k][1] + 1}"
                                                          for k in range(len(query.pairs or []))) + ") A, B or ="}
        raw = self.input_fn(prompts.get(query.kind, "answer") + " (q = stop, '# comment'): ").strip()
        fb = Feedback(query.id, query.kind, self.name)
        fb.cost["human"] = 1
        if "#" in raw:
            raw, fb.comment = raw.split("#", 1)[0].strip(), raw.split("#", 1)[1].strip()
        if raw.lower() in ("q", "quit", "stop"):
            fb.stop = True
            return fb
        toks = raw.replace(",", " ").split()
        ids = query.ids
        pick = [ids[int(t) - 1] for t in toks if t.isdigit() and 1 <= int(t) <= len(ids)]
        if query.kind in ("select", "edit"):
            fb.selected = pick or [ids[0]]
        elif query.kind == "rank":
            fb.ranking = pick + [i for i in ids if i not in pick]
        elif query.kind == "rate":
            for t in toks:
                if "=" in t:
                    a, b = t.split("=", 1)
                    if a.isdigit() and 1 <= int(a) <= len(ids):
                        fb.ratings[ids[int(a) - 1]] = float(b)
        elif query.kind == "pairs":
            for (a, b), t in zip(query.pairs, toks):
                fb.pair_results.append((ids[a], ids[b], 1.0 if t.upper() == "A" else (0.0 if t.upper() == "B" else 0.5)))
        elif query.kind == "best_worst":
            fb.best = pick[0] if pick else ids[0]
            fb.worst = pick[1] if len(pick) > 1 else None
        elif query.kind == "line":
            fb.line_index = ids.index(pick[0]) if pick else 0
        return fb
