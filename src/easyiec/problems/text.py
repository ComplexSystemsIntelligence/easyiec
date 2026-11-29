"""Text design: slogans and short texts evolved with lexical or LLM-based variation.

Genomes are strings. Two representations are provided:

* :class:`TemplateText` — template-based generation and part-of-speech-aware
  word substitutions, insertions, deletions and one-point crossover at word
  boundaries (offline, deterministic, for tests and teaching);
* :class:`LLMText` — a language model generates, mutates ("vary this slogan
  slightly") and recombines ("combine these slogans", language-model crossover;
  Meyerson et al., 2024) candidates, as in evolution through large models
  (Lehman et al., 2023) and Promptbreeder (Fernando et al., 2024).

Selection is then done by people, simulated users or LLM judges.
"""

from __future__ import annotations

import re

import numpy as np

from ..core.problem import Problem
from ..imaging import text_card

__all__ = ["TextDesign", "TemplateText", "LLMText"]

_BANK = {
    "adj": ["bold", "bright", "open", "smart", "green", "human", "curious", "real", "shared", "brave", "creative",
            "digital", "sustainable", "inspiring", "next"],
    "noun": ["future", "ideas", "minds", "science", "engineering", "innovation", "talent", "knowledge", "world",
             "community", "technology", "discovery", "careers", "Veszprém", "Pannonia"],
    "verb": ["build", "shape", "discover", "create", "explore", "engineer", "imagine", "join", "solve", "connect"],
    "adv": ["together", "today", "here", "boldly", "every day", "for real"],
}
_TEMPLATES = [
    "{verb} the {noun} {adv}", "{adj} {noun}, {adj} {noun}", "Where {noun} meets {noun}", "{verb} your {adj} {noun}",
    "{noun}. {noun}. {noun}.", "{verb} {adv}, {verb} {adv}", "The {noun} is {adj}", "Your {noun}, our {noun}",
    "{verb} {adj} {noun} with us", "{adj} {noun} start here",
]
_POS = {w.lower(): pos for pos, ws in _BANK.items() for w in ws}
_POSITIVE = {"bold", "bright", "open", "smart", "brave", "creative", "inspiring", "curious", "real", "shared", "future",
             "discover", "create", "imagine", "together", "innovation", "talent"}


def _fill(template, rng):
    def rep(m):
        ws = _BANK[m.group(1)]
        return ws[rng.integers(len(ws))]
    s = re.sub(r"\{(\w+)\}", rep, template)
    return s[0].upper() + s[1:]


class TemplateText:
    """Offline representation of short texts (template generation, lexical operators)."""

    def __init__(self, templates=None, bank=None):
        self.templates = templates or _TEMPLATES
        self.bank = bank or _BANK

    def random(self, rng):
        return _fill(self.templates[rng.integers(len(self.templates))], rng)

    def mutate(self, g, rng):
        words = g.split()
        if not words:
            return self.random(rng)
        op = rng.random()
        idx = [i for i, w in enumerate(words) if w.strip(".,").lower() in _POS]
        if op < 0.6 and idx:
            i = idx[rng.integers(len(idx))]
            core = words[i].strip(".,")
            pos = _POS[core.lower()]
            new = self.bank[pos][rng.integers(len(self.bank[pos]))]
            words[i] = words[i].replace(core, new if not core[0].isupper() else new[0].upper() + new[1:])
        elif op < 0.75 and len(words) < 9:
            i = rng.integers(len(words) + 1)
            words.insert(i, self.bank["adj"][rng.integers(len(self.bank["adj"]))])
        elif op < 0.9 and len(words) > 2:
            del words[rng.integers(len(words))]
        else:
            return self.random(rng)
        s = " ".join(words)
        return s[0].upper() + s[1:]

    def crossover(self, a, b, rng):
        wa, wb = a.split(), b.split()
        if len(wa) < 2 or len(wb) < 2:
            return a
        i, j = rng.integers(1, len(wa)), rng.integers(1, len(wb))
        s = " ".join(wa[:i] + wb[j:])
        return s[0].upper() + s[1:]

    def vector(self, g):
        return _text_features(g, [], 8)


class LLMText:
    """LLM-based generation, mutation and crossover of texts (with an offline fallback)."""

    def __init__(self, client, topic: str, language: str = "English", style: str = "", fallback=None, max_words: int = 10):
        self.client = client
        self.topic = topic
        self.language = language
        self.style = style
        self.fallback = fallback or TemplateText()
        self.max_words = max_words
        self._pool: list[str] = []

    def _ask(self, instruction: str, parents=(), n: int = 1, rng=None):
        from ..evaluators.llm.clients import LLMRequest
        from ..evaluators.llm.parsing import extract_json
        txt = (f"Topic: {self.topic}. Language: {self.language}. {self.style}\n"
               + ("Existing candidates:\n" + "\n".join(f"- {p}" for p in parents) + "\n" if parents else "")
               + f"{instruction} Each text must have at most {self.max_words} words. "
                 f"Reply as JSON {{\"texts\": [<{n} string(s)>]}}.")
        schema = {"type": "object", "properties": {"texts": {"type": "array", "items": {"type": "string"}}},
                  "required": ["texts"], "additionalProperties": False}
        req = LLMRequest("You write short, original marketing texts.", [("text", txt)], schema, 400,
                         meta={"protocol": "generate", "parents": list(parents), "n": n,
                               "repeat": int(rng.integers(1 << 30)) if rng is not None else 0})
        try:
            data = extract_json(self.client.complete(req).text) or {}
            out = [str(t).strip() for t in data.get("texts", []) if str(t).strip()]
        except Exception:  # noqa: BLE001
            out = []
        return out

    def random(self, rng):
        if not self._pool:
            self._pool = self._ask("Write 12 diverse slogans.", n=12, rng=rng) or [self.fallback.random(rng)]
        return self._pool.pop()

    def mutate(self, g, rng):
        out = self._ask("Write one slightly varied version of the first candidate.", [g], rng=rng)
        return out[0] if out else self.fallback.mutate(g, rng)

    def crossover(self, a, b, rng):
        out = self._ask("Write one new slogan that combines the strongest ideas of the candidates.", [a, b], rng=rng)
        return out[0] if out else self.fallback.crossover(a, b, rng)

    def vector(self, g):
        return _text_features(g, [], self.max_words)


def _text_features(text: str, keywords, max_words: int) -> np.ndarray:
    words = re.findall(r"[\wáéíóöőúüű]+", text.lower())
    n = len(words)
    kw = np.mean([any(k.lower() in w for w in words) for k in keywords]) if keywords else 0.0
    initials = [w[0] for w in words if w]
    allit = 0.0
    if len(initials) > 1:
        allit = max(initials.count(c) for c in set(initials)) / len(initials)
    pos = np.mean([w in _POSITIVE for w in words]) if words else 0.0
    return np.array([min(n / max_words, 1.0), kw, allit, pos, float("!" in text), float("." in text)])


class TextDesign(Problem):
    """Short texts (slogans, taglines) for a given topic.

    Parameters
    ----------
    topic : str
    keywords : sequence of str
        Words the default (simulated-user) utility rewards.
    client : LLMClient, optional
        Use :class:`LLMText` variation; otherwise :class:`TemplateText`.
    max_words : int
    language : str
    """

    name = "slogan"
    title = "Slogan design"
    domain = "communication"
    modality = "text"
    description = "Each candidate is a short slogan."

    def __init__(self, topic: str = "the open day of a university of technology",
                 keywords=("future", "together", "discover"), client=None, max_words: int = 8, language: str = "English"):
        self.topic = topic
        self.keywords = list(keywords)
        self.max_words = max_words
        self.goal = (f"Choose the slogans that would work best for {topic}: memorable, positive, short and on topic.")
        self.representation = LLMText(client, topic, language, max_words=max_words) if client else TemplateText()
        self.feature_names = ["length", "keywords", "alliteration", "positivity", "exclamation", "full_stop"]
        self.descriptors = ((0, (0.0, 1.0)), (3, (0.0, 1.0)))

    def random(self, rng, n=None):
        if n is None:
            return self.representation.random(rng)
        return [self.representation.random(rng) for _ in range(n)]

    def repair(self, x):
        return str(x).strip()

    def describe(self, x):
        return str(x)

    def _image(self, x, size):
        return text_card(str(x), size)

    def features(self, x):
        return _text_features(str(x), self.keywords, self.max_words)

    def utility(self, x, target=None):
        if target is not None:
            return super().utility(x, target)
        f = self.features(x)
        length_fit = np.exp(-((f[0] * self.max_words - 5) / 3) ** 2)
        return float(np.clip(0.35 * length_fit + 0.35 * f[1] + 0.15 * f[2] + 0.15 * f[3], 0, 1))
