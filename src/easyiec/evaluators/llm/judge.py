"""LLM and vision-language-model judges for interactive evolution.

:class:`LLMJudge` answers every protocol (select, rank, rate, pairs,
best–worst, line) by prompting a language model with the rendered candidates
(a labelled gallery image, separate images, or text descriptions). Known
weaknesses of LLM judges are handled explicitly:

* **position bias** (Wang et al., 2024; Shi et al., 2025) — candidates are shown
  in several presentation orders (*views*: a random order and its reverse, or
  several random permutations; for duels A and B are swapped) and the answers
  are aggregated;
* **inconsistency** — the disagreement between views is reported as the
  answer's ``uncertainty`` (used by hybrid evaluators to escalate to people);
* **malformed output** — answers are requested as JSON (structured outputs
  where the provider supports them), parsed robustly and retried;
* **opacity** — the rationale of every view is kept in ``feedback.meta``.
"""

from __future__ import annotations

import itertools
import time

import numpy as np

from ...core.feedback import Feedback, Query
from ...imaging import compose_grid, png_bytes, resize
from ...preference.aggregation import aggregate_rankings
from ..base import Evaluator
from .clients import LLMError, LLMRequest
from .parsing import extract_json, labels_in
from .prompts import SYSTEM, build_instruction, schema_for

__all__ = ["LLMJudge"]


class LLMJudge(Evaluator):
    """An LLM/VLM acting as the evaluator of an IEC session.

    Parameters
    ----------
    client : LLMClient
        Any client of :mod:`easyiec.evaluators.llm.clients` (or the mock).
    problem : Problem, optional
        Renders candidates; taken from the session when omitted.
    goal : str, optional
        Goal text (default: the query goal, i.e. the session goal).
    criteria : str or list of str, optional
        Rubric items in order of importance.
    persona : str, optional
        "an experienced brewmaster", "a process control engineer", ...
    modality : {"auto", "image", "text", "both"}
        What the model sees; ``auto`` uses ``problem.modality``.
    layout : {"grid", "separate"}
        One labelled gallery image, or one image per candidate.
    image_size : int
        Tile size in pixels.
    debias : {"reverse", "permute", "none"}
        Presentation-order strategy (see the module docstring).
    n_views : int
        Number of presentation orders (``"permute"``; ``"reverse"`` uses 2).
    critique : bool
        Ask for an improvement suggestion; with ``auto_steer`` it becomes the
        feedback ``comment`` and drives verbal steering.
    max_retries : int
        Re-asks after unparseable answers.
    seed : int, optional
        Seeds the presentation orders.
    """

    def __init__(self, client, problem=None, *, goal: str | None = None, criteria=None, persona: str | None = None,
                 modality: str = "auto", layout: str = "grid", image_size: int = 224, debias: str = "reverse",
                 n_views: int = 2, critique: bool = False, auto_steer: bool = False, max_retries: int = 2,
                 language: str = "English", context: str = "", max_tokens: int = 700, seed: int | None = None,
                 name: str | None = None):
        self.client = client
        self.problem = problem
        self.goal = goal
        self.criteria = criteria
        self.persona = persona
        self.modality = modality
        self.layout = layout
        self.image_size = image_size
        self.debias = debias
        self.n_views = n_views if debias == "permute" else (2 if debias == "reverse" else 1)
        self.critique = critique or auto_steer
        self.auto_steer = auto_steer
        self.max_retries = max_retries
        self.language = language
        self.context = context
        self.max_tokens = max_tokens
        self.rng = np.random.default_rng(seed)
        self.name = name or f"llm:{getattr(client, 'model', 'model')}" + (f"[{persona[:24]}]" if persona else "")
        self.calls = 0
        self.failures = 0
        self._images: dict = {}

    def attach(self, session):
        self.session = session
        if self.problem is None:
            self.problem = session.problem

    # ------------------------------------------------------------------ rendering
    def _modality(self) -> str:
        if self.modality != "auto":
            return self.modality
        return getattr(self.problem, "modality", "image")

    def _img(self, ind):
        key = (ind.id, self.image_size)
        if key not in self._images:
            self._images[key] = self.problem.to_image(ind.genome, size=self.image_size)
        return self._images[key]

    def _desc(self, ind) -> str:
        return self.problem.describe(ind.genome)

    # ------------------------------------------------------------------ views
    def _views(self, query: Query) -> list[list[int]]:
        n = len(query.items) if query.kind != "pairs" else len(query.pairs)
        if query.kind == "line":
            base = list(range(n))
            return [base, base[::-1]][: self.n_views] if self.debias != "none" else [base]
        if self.debias == "none":
            return [list(range(n))]
        first = list(self.rng.permutation(n))
        if self.debias == "reverse":
            return [first, first[::-1]]
        views = [first]
        tries = 0
        while len(views) < self.n_views and tries < 50:
            p = list(self.rng.permutation(n))
            if p not in views or n <= 2:
                views.append(p)
            tries += 1
        return views

    # ------------------------------------------------------------------ request
    def _request(self, query: Query, view: list[int], swap: bool, goal: str) -> LLMRequest:
        mod = self._modality()
        parts: list = []
        meta = {"protocol": query.kind, "n_select": query.n_select, "scale": tuple(query.scale)}
        if query.kind == "pairs":
            meta["pairs_display"] = []
            meta["pairs_images"] = []
            for p, k in enumerate(view, start=1):
                a, b = query.pairs[k]
                if swap:
                    a, b = b, a
                ia, ib = query.items[a], query.items[b]
                meta["pairs_display"].append((ia, ib))
                if mod in ("image", "both"):
                    meta["pairs_images"].append((self._img(ia), self._img(ib)))
                    parts.append(("text", f"Pair {p}: candidate A (left) and candidate B (right)."))
                    parts.append(("image", png_bytes(compose_grid([self._img(ia), self._img(ib)], ["A", "B"], ncols=2,
                                                                  tile=self.image_size))))
                if mod in ("text", "both"):
                    parts.append(("text", f"Pair {p}:\nA:\n{self._desc(ia)}\nB:\n{self._desc(ib)}"))
            labels = list(range(1, len(view) + 1))
            instr = build_instruction("pairs", goal=goal, labels=labels, criteria=self.criteria, persona=self.persona,
                                      n_pairs=len(view), critique=self.critique, context=self._context(),
                                      modality=mod, language=self.language)
            parts.append(("text", instr))
            meta["labels"] = [str(x) for x in labels]
            return LLMRequest(SYSTEM, parts, schema_for("pairs", ["A", "B"], self.critique), self.max_tokens, meta)
        items = [query.items[k] for k in view]
        labels = [str(k + 1) for k in range(len(items))]
        meta["labels"] = labels
        meta["items_display"] = items
        if mod in ("image", "both"):
            imgs = [self._img(it) for it in items]
            meta["images_display"] = imgs
            if self.layout == "grid" or query.kind == "line":
                ncols = len(items) if query.kind == "line" else None
                parts.append(("text", f"The image shows {len(items)} candidates; each tile carries its label "
                                      "in the top-left corner." + (" They are ordered along the slider from left "
                                                                   "to right." if query.kind == "line" else "")))
                parts.append(("image", png_bytes(compose_grid(imgs, labels, ncols=ncols, tile=self.image_size))))
            else:
                for lab, im in zip(labels, imgs):
                    parts.append(("text", f"Candidate {lab}:"))
                    parts.append(("image", png_bytes(resize(im, self.image_size))))
        if mod in ("text", "both"):
            parts.append(("text", "\n\n".join(f"Candidate {lab}:\n{self._desc(it)}" for lab, it in zip(labels, items))))
        instr = build_instruction(query.kind if query.kind != "edit" else "select", goal=goal, labels=labels,
                                  criteria=self.criteria, persona=self.persona, n_select=query.n_select,
                                  scale=query.scale, critique=self.critique, context=self._context(), modality=mod,
                                  language=self.language)
        parts.append(("text", instr))
        kind = query.kind if query.kind != "edit" else "select"
        return LLMRequest(SYSTEM, parts, schema_for(kind, labels, self.critique), self.max_tokens, meta)

    def _context(self) -> str:
        bits = []
        if self.problem is not None and getattr(self.problem, "description", ""):
            bits.append(f"Task: {self.problem.title}. {self.problem.description}")
        if self.context:
            bits.append(self.context)
        return ("\n".join(bits) + "\n") if bits else ""

    # ------------------------------------------------------------------ parsing
    def _parse(self, query: Query, req: LLMRequest, text: str):
        data = extract_json(text)
        if not isinstance(data, dict):
            return None
        k = query.kind if query.kind != "edit" else "select"
        labels = req.meta["labels"]
        if k == "pairs":
            res = {}
            for r in data.get("results", []) or []:
                try:
                    p = int(r.get("pair"))
                except (TypeError, ValueError):
                    continue
                w = str(r.get("winner", "")).strip().upper()
                if 1 <= p <= len(req.meta["pairs_display"]) and w in ("A", "B", "TIE"):
                    ia, ib = req.meta["pairs_display"][p - 1]
                    res[(ia.id, ib.id)] = 1.0 if w == "A" else (0.0 if w == "B" else 0.5)
            if not res:
                return None
            return {"pairs": res, "data": data}
        lab2id = {lab: it.id for lab, it in zip(labels, req.meta["items_display"])}
        out = {"data": data}
        if k == "select":
            sel = labels_in(data.get("selected"), labels)
            if not sel:
                return None
            out["selected"] = [lab2id[s] for s in sel]
        elif k == "rank":
            r = labels_in(data.get("ranking"), labels)
            if not r:
                return None
            out["ranking"] = [lab2id[s] for s in r] + [lab2id[s] for s in labels if s not in r]
        elif k == "rate":
            rat = {}
            raw = data.get("ratings", [])
            if isinstance(raw, dict):
                raw = [{"label": a, "score": b} for a, b in raw.items()]
            lo, hi = query.scale
            for r in raw or []:
                lab = labels_in(r.get("label"), labels)
                try:
                    sc = float(r.get("score"))
                except (TypeError, ValueError):
                    continue
                if lab:
                    rat[lab2id[lab[0]]] = float(np.clip(sc, lo, hi))
            if not rat:
                return None
            out["ratings"] = rat
        elif k == "best_worst":
            b = labels_in(data.get("best"), labels)
            w = labels_in(data.get("worst"), labels)
            if not b:
                return None
            out["best"] = lab2id[b[0]]
            out["worst"] = lab2id[w[0]] if w else None
        elif k == "line":
            c = labels_in(data.get("choice"), labels)
            if not c:
                return None
            out["line_index"] = query.ids.index(lab2id[c[0]])
        return out

    # ------------------------------------------------------------------ evaluate
    def evaluate(self, query: Query) -> Feedback:
        goal = self.goal or query.goal or (self.problem.goal if self.problem else "")
        views = self._views(query)
        answers, rationales, metas = [], [], []
        cost = {"tokens_in": 0, "tokens_out": 0, "usd": 0.0, "calls": 0, "seconds": 0.0}
        failures = 0
        t0 = time.time()
        for v, view in enumerate(views):
            swap = query.kind == "pairs" and v % 2 == 1
            req = self._request(query, view, swap, goal)
            parsed = None
            for attempt in range(self.max_retries + 1):
                req.meta["repeat"] = attempt
                try:
                    resp = self.client.complete(req)
                except LLMError as e:
                    metas.append({"error": str(e)})
                    failures += 1
                    break
                self.calls += 1
                cost["calls"] += 1
                cost["tokens_in"] += resp.input_tokens or 0
                cost["tokens_out"] += resp.output_tokens or 0
                cost["usd"] += resp.usd or 0.0
                parsed = self._parse(query, req, resp.text)
                if parsed is not None:
                    metas.append({"view": [int(x) for x in view], "swap": swap, "text": resp.text[:2000],
                                  "cached": resp.cached})
                    break
                failures += 1
            if parsed is not None:
                answers.append(parsed)
                rationales.append(str(parsed["data"].get("rationale", "")))
        cost["seconds"] = time.time() - t0
        self.failures += failures
        fb = self._aggregate(query, answers)
        fb.rationale = " | ".join(r for r in rationales if r)
        conf = [a["data"].get("confidence") for a in answers if isinstance(a["data"].get("confidence"), (int, float))]
        fb.confidence = float(np.mean(conf)) if conf else None
        if fb.uncertainty is None:
            fb.uncertainty = (1 - fb.confidence) if fb.confidence is not None else None
        if not answers:
            fb.uncertainty = 1.0
        sug = [a["data"].get("suggestion") for a in answers if a["data"].get("suggestion")]
        if sug:
            fb.meta["suggestion"] = sug[0]
            if self.auto_steer:
                fb.comment = sug[0]
        fb.meta["views"] = metas
        fb.meta["parse_failures"] = failures
        fb.meta["n_valid_views"] = len(answers)
        if answers and query.kind != "pairs":
            first = answers[0]
            fb.positions = [it.id for it in [query.items[k] for k in views[0]]] if "selected" in first or \
                "ranking" in first or "ratings" in first or "best" in first else query.ids
        fb.cost.update(cost)
        fb.cost["decisions"] = query.n_decisions()
        return fb

    def _aggregate(self, query: Query, answers: list) -> Feedback:
        kind = query.kind if query.kind != "edit" else "select"
        fb = Feedback(query.id, kind, self.name)
        ids = query.ids
        if not answers:
            if kind == "select":
                fb.selected = [ids[0]]
            elif kind == "rank":
                fb.ranking = list(ids)
            elif kind == "rate":
                fb.ratings = {i: (query.scale[0] + query.scale[1]) / 2 for i in ids}
            elif kind == "pairs":
                fb.pair_results = [(ids[a], ids[b], 0.5) for a, b in query.pairs]
            elif kind == "best_worst":
                fb.best, fb.worst = ids[0], ids[-1]
            elif kind == "line":
                fb.line_index = 0
            fb.meta["fallback"] = True
            return fb
        n_ans = len(answers)
        if kind == "select":
            votes = {i: 0.0 for i in ids}
            for a in answers:
                for i in a["selected"]:
                    votes[i] += 1.0 / n_ans
            first = answers[0]["selected"]
            order = sorted(ids, key=lambda i: (-votes[i], first.index(i) if i in first else len(ids)))
            if query.n_select:
                fb.selected = order[: query.n_select]
            else:
                size = int(np.median([len(a["selected"]) for a in answers]))
                maj = [i for i in order if votes[i] > 0.5 + 1e-9]
                fb.selected = maj if len(maj) >= size else order[: max(size, 1)]
            sets = [set(a["selected"]) for a in answers]
            if len(sets) > 1:
                jac = [len(s & t) / max(len(s | t), 1) for s, t in itertools.combinations(sets, 2)]
                fb.uncertainty = float(1 - np.mean(jac))
            fb.meta["votes"] = votes
        elif kind == "rank":
            rankings = [a["ranking"] for a in answers]
            fb.ranking = aggregate_rankings(rankings, ids, "borda")
            if len(rankings) > 1:
                from scipy.stats import kendalltau
                taus = []
                for r1, r2 in itertools.combinations(rankings, 2):
                    p1 = [r1.index(i) for i in ids]
                    p2 = [r2.index(i) for i in ids]
                    taus.append(kendalltau(p1, p2).statistic if len(ids) > 1 else 1.0)
                fb.uncertainty = float((1 - np.nanmean(taus)) / 2)
        elif kind == "rate":
            lo, hi = query.scale
            allr = {i: [a["ratings"][i] for a in answers if i in a["ratings"]] for i in ids}
            fb.ratings = {i: float(np.mean(v)) if v else (lo + hi) / 2 for i, v in allr.items()}
            spreads = [np.ptp(v) / (hi - lo) for v in allr.values() if len(v) > 1]
            if spreads:
                fb.uncertainty = float(min(1.0, 2 * np.mean(spreads)))
        elif kind == "pairs":
            outs = []
            incons = 0
            counted = 0
            for a, b in query.pairs:
                ia, ib = ids[a], ids[b]
                vals = []
                for ans in answers:
                    if (ia, ib) in ans["pairs"]:
                        vals.append(ans["pairs"][(ia, ib)])
                    elif (ib, ia) in ans["pairs"]:
                        vals.append(1 - ans["pairs"][(ib, ia)])
                o = float(np.mean(vals)) if vals else 0.5
                if len(vals) > 1:
                    counted += 1
                    incons += int(np.ptp(vals) > 0.25)
                outs.append((ia, ib, 0.5 if 0.25 < o < 0.75 else (1.0 if o >= 0.75 else 0.0)))
            fb.pair_results = outs
            if counted:
                fb.uncertainty = incons / counted
        elif kind == "best_worst":
            bv = {}
            wv = {}
            for a in answers:
                bv[a["best"]] = bv.get(a["best"], 0) + 1
                if a.get("worst") is not None:
                    wv[a["worst"]] = wv.get(a["worst"], 0) + 1
            fb.best = max(bv, key=bv.get)
            fb.worst = max(wv, key=wv.get) if wv else None
            if fb.worst == fb.best:
                fb.worst = None
            if n_ans > 1:
                fb.uncertainty = 1 - max(bv.values()) / n_ans
        elif kind == "line":
            idx = [a["line_index"] for a in answers]
            fb.line_index = int(round(np.median(idx)))
            if n_ans > 1:
                fb.uncertainty = float(np.ptp(idx) / max(len(ids) - 1, 1))
        return fb
