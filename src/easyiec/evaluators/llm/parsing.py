"""Robust extraction of JSON answers from model output."""

from __future__ import annotations

import json
import re

__all__ = ["extract_json", "labels_in"]

_FENCE = re.compile(r"```(?:json)?\s*(\{.*?\})\s*```", re.DOTALL)


def extract_json(text: str):
    """The first JSON object in ``text`` (fenced or bare), or ``None``.

    >>> extract_json('Sure. ```json {"selected": ["2", "5"]} ```')
    {'selected': ['2', '5']}
    >>> extract_json('{"a": 1} trailing')
    {'a': 1}
    """
    if not text:
        return None
    text = text.strip()
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        pass
    m = _FENCE.search(text)
    if m:
        try:
            return json.loads(m.group(1))
        except ValueError:
            pass
    start = text.find("{")
    while start >= 0:
        depth = 0
        in_str = False
        esc = False
        for k in range(start, len(text)):
            ch = text[k]
            if in_str:
                if esc:
                    esc = False
                elif ch == "\\":
                    esc = True
                elif ch == '"':
                    in_str = False
                continue
            if ch == '"':
                in_str = True
            elif ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    try:
                        return json.loads(text[start:k + 1])
                    except ValueError:
                        break
        start = text.find("{", start + 1)
    return None


def labels_in(value, labels) -> list[str]:
    """Normalize a model's label answer (``"3"``, ``3``, ``"#3"``, ``"Candidate 3"``, ``"C"``) to known labels."""
    if value is None:
        return []
    if not isinstance(value, (list, tuple)):
        value = [value]
    out = []
    lab = [str(x) for x in labels]
    for v in value:
        s = str(v).strip()
        if s in lab:
            out.append(s)
            continue
        m = re.search(r"([A-Za-z]?\d+|[A-Z])\s*$", s)
        if m and m.group(1) in lab:
            out.append(m.group(1))
            continue
        digits = re.findall(r"\d+", s)
        if digits and digits[-1] in lab:
            out.append(digits[-1])
    return list(dict.fromkeys(out))
