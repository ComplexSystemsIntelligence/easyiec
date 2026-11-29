"""Verbal steering: natural-language comments become search directions.

People rarely say only "this one"; they say "brighter, but much less busy".
Verbal steering turns such comments into a displacement of the next offspring
in the unit cube. Two mechanisms are provided:

* **Lexical steering** with fuzzy linguistic hedges: each problem lists
  *semantic axes* (``{"brighter": direction, ...}``); hedges scale the step as
  in Zadeh's interpretation of hedges as modifiers of fuzzy sets (Zadeh, 1972):
  *very*/*much* concentrate (stronger move), *slightly*/*a bit* dilate
  (weaker move), *not*/*less* negate the direction.
* **LLM steering**: a language model reads the comment, the parameter names,
  units, ranges and current values, and returns a signed change per parameter.

The resulting direction is passed to :meth:`Strategy.steer` by the session.
This connects the qualitative, linguistic feedback of a person (or the
critique of an LLM judge) with numeric search, a coupling that interactive
evolution of parametric designs has largely lacked.
"""

from __future__ import annotations

import re

import numpy as np

__all__ = ["VerbalSteering", "HEDGES", "parse_hedged_phrases"]

#: hedge → multiplier of the base step (negative values negate)
HEDGES = {
    "extremely": 2.5, "very": 2.0, "much": 2.0, "a lot": 2.0, "far": 2.0, "way": 2.0, "significantly": 1.8,
    "more": 1.0, "rather": 0.8, "somewhat": 0.6, "a little": 0.5, "a bit": 0.5, "slightly": 0.4, "marginally": 0.3,
    "less": -1.0, "not": -1.0, "no": -1.0, "nem": -1.0, "kevésbé": -1.0, "nagyon": 2.0, "kicsit": 0.5,
    "egy kicsit": 0.5, "sokkal": 2.0, "jobban": 1.0,
}

_SPLIT = re.compile(r"[,;.!?]|\band\b|\bbut\b|\bés\b|\bde\b", re.IGNORECASE)


_TRAILING = {"a lot": 2.0, "much more": 2.0, "a little": 0.5, "a bit": 0.5, "slightly": 0.4, "please": 1.0}


def _aliases(vocabulary):
    """Matchable phrases: every axis phrase, and for ``"more X"`` also the bare ``"X"`` (sign carried by hedges)."""
    out = {}
    for phrase in vocabulary:
        p = phrase.lower()
        out.setdefault(p, phrase)
        if p.startswith("more ") and len(p) > 5:
            out.setdefault(p[5:], phrase)
    return sorted(out.items(), key=lambda kv: -len(kv[0]))


def parse_hedged_phrases(comment: str, vocabulary) -> list[tuple[str, float]]:
    """Find vocabulary phrases in ``comment`` with their hedge multipliers.

    Hedges before a phrase multiply (``"slightly less"`` gives −0.4); a few
    hedges may also follow it (``"lift the shadows a lot"``). For an axis
    ``"more X"`` the bare ``"X"`` is recognised too, so ``"less contrast"``
    negates ``"more contrast"``.

    >>> parse_hedged_phrases("much brighter, but slightly less contrast", ["brighter", "contrast"])
    [('brighter', 2.0), ('contrast', -0.4)]
    >>> parse_hedged_phrases("not so saturated", ["more saturated"])
    [('more saturated', -1.0)]
    """
    out = []
    aliases = _aliases(vocabulary)
    for clause in _SPLIT.split(comment.lower()):
        clause = clause.strip()
        if not clause:
            continue
        for alias, phrase in aliases:
            if alias not in clause:
                continue
            i = clause.index(alias)
            before, after = clause[:i], clause[i + len(alias):]
            mult, found = 1.0, False
            for h, m in sorted(HEDGES.items(), key=lambda kv: -len(kv[0])):
                if re.search(rf"(^|\s){re.escape(h)}(\s|$)", before):
                    mult = m if not found else mult * abs(m) * (1 if m > 0 else -1)
                    found = True
                    before = re.sub(rf"(^|\s){re.escape(h)}(\s|$)", " ", before)
            if not found:
                for h, m in sorted(_TRAILING.items(), key=lambda kv: -len(kv[0])):
                    if re.search(rf"(^|\s){re.escape(h)}(\s|$)", after):
                        mult = m
                        break
            if phrase not in [o[0] for o in out]:
                out.append((phrase, mult))
            clause = clause.replace(alias, " ")
    return out


class VerbalSteering:
    """Convert comments into unit-cube directions.

    Parameters
    ----------
    problem : Problem
        Supplies ``semantic_axes`` and the search space.
    client : LLMClient, optional
        Use a language model when no lexical axis matches (or always, with
        ``prefer_llm=True``).
    step : float
        Length of a unit (unhedged) move in the unit cube.
    """

    def __init__(self, problem, client=None, step: float = 0.12, prefer_llm: bool = False):
        self.problem = problem
        self.client = client
        self.step = step
        self.prefer_llm = prefer_llm
        self.history: list[dict] = []

    def lexical(self, comment: str):
        axes = getattr(self.problem, "semantic_axes", {}) or {}
        hits = parse_hedged_phrases(comment, axes.keys())
        if not hits:
            return None
        d = np.zeros(self.problem.space.dim)
        for phrase, mult in hits:
            v = np.asarray(axes[phrase], float)
            n = np.linalg.norm(v)
            if n > 0:
                d += mult * v / n
        return self.step * d

    def llm(self, comment: str, reference=None):
        from .llm.clients import LLMRequest
        from .llm.parsing import extract_json
        sp = self.problem.space
        x = reference.genome if reference is not None else sp.center()
        prompt = (
            f"An interactive design tool optimizes the parameters of: {self.problem.title}.\n"
            f"{self.problem.description}\nCurrent parameters:\n{sp.describe(x)}\n\n"
            f"The user commented: \"{comment}\"\n"
            "For each parameter, give a signed change between -1 and 1 as a fraction of its range "
            "(0 = keep). Change only the parameters that the comment implies. Reply with JSON "
            "{\"changes\": [{\"name\": <parameter>, \"delta\": <number>}]}."
        )
        schema = {"type": "object", "properties": {"changes": {"type": "array", "items": {
            "type": "object", "properties": {"name": {"type": "string", "enum": list(sp.names)}, "delta": {"type": "number"}},
            "required": ["name", "delta"], "additionalProperties": False}}}, "required": ["changes"],
            "additionalProperties": False}
        req = LLMRequest(system="You map design feedback to parameter changes.", parts=[("text", prompt)],
                         json_schema=schema, max_tokens=600, meta={"protocol": "steer", "names": list(sp.names)})
        resp = self.client.complete(req)
        data = extract_json(resp.text) or {}
        d = np.zeros(sp.dim)
        for ch in data.get("changes", []):
            if ch.get("name") in sp.names:
                d[sp.names.index(ch["name"])] = float(np.clip(ch.get("delta", 0), -1, 1))
        return d * 0.5

    def direction(self, comment: str, query=None, feedback=None):
        """Direction for ``comment`` (``None`` when nothing could be understood)."""
        ref = None
        if query is not None and feedback is not None:
            ch = feedback.chosen(query)
            ref = query.item(ch[0]) if ch else None
        d = None if self.prefer_llm else self.lexical(comment)
        if d is None and self.client is not None:
            d = self.llm(comment, ref)
        if d is not None:
            self.history.append({"comment": comment, "norm": float(np.linalg.norm(d))})
        return d
