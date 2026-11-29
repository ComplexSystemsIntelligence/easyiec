"""An offline mock of an LLM judge.

:class:`MockJudgeClient` implements the client interface without any network
access. It reads the candidates that the judge put into ``request.meta``,
scores them with a ``scorer`` (on images, genomes or text), adds controllable
noise, position bias and label bias, occasionally returns malformed output,
and replies with JSON in the format the prompt asked for. It lets the whole LLM
pipeline (prompting, debiasing, aggregation, panels, escalation, validation)
be tested and taught reproducibly, with a *known* ground truth.
"""

from __future__ import annotations

import json

import numpy as np

from ...imaging import image_features
from .clients import LLMClient, LLMRequest, LLMResponse

__all__ = ["MockJudgeClient"]


class MockJudgeClient(LLMClient):
    """Scorer-driven fake LLM.

    Parameters
    ----------
    scorer : callable, optional
        Score of a candidate; receives what ``score_on`` selects. Default: a
        generic "visual appeal" score (colourfulness + contrast + entropy).
    score_on : {"image", "genome", "text"}
    noise : float
        Gaussian noise on the scores (judgment inconsistency).
    position_bias : float
        Score bonus of the first displayed candidate (and of A in duels),
        decreasing to zero for the last.
    tie_threshold : float
        Duels closer than this are reported as ties.
    fail_rate : float
        Probability of an unparseable answer.
    seed : int
    """

    provider = "mock"

    def __init__(self, scorer=None, *, score_on: str = "image", noise: float = 0.05, position_bias: float = 0.0,
                 tie_threshold: float = 0.0, fail_rate: float = 0.0, seed: int = 0, model: str = "mock-judge",
                 tokens_per_image: int = 1000, **kw):
        super().__init__(model, **kw)
        self.scorer = scorer or _default_scorer
        self.score_on = score_on
        self.noise = noise
        self.position_bias = position_bias
        self.tie_threshold = tie_threshold
        self.fail_rate = fail_rate
        self.rng = np.random.default_rng(seed)
        self.tokens_per_image = tokens_per_image
        self.requests: list[LLMRequest] = []

    def _score(self, ind, img, text):
        if self.score_on == "genome":
            return float(self.scorer(ind.genome))
        if self.score_on == "text":
            return float(self.scorer(text))
        return float(self.scorer(img))

    def _scores(self, inds, imgs):
        n = len(inds)
        out = []
        for k, ind in enumerate(inds):
            img = imgs[k] if imgs is not None else None
            s = self._score(ind, img, None)
            s += self.noise * self.rng.standard_normal()
            s += self.position_bias * (1 - k / max(n - 1, 1)) if n > 1 else 0.0
            out.append(s)
        return np.array(out)

    def _complete(self, request: LLMRequest) -> LLMResponse:
        self.requests.append(request)
        m = request.meta
        kind = m.get("protocol")
        n_img = sum(1 for k, _ in request.parts if k == "image")
        n_txt = sum(len(v) for k, v in request.parts if k == "text")
        tin = n_img * self.tokens_per_image + n_txt // 4 + len(request.system) // 4
        if self.rng.random() < self.fail_rate:
            return LLMResponse(text="I am not able to decide.", model=self.model, input_tokens=tin, output_tokens=8, usd=0.0)
        ans: dict = {"rationale": "mock judgment based on the scorer", "confidence": 0.8}
        if kind == "pairs":
            res = []
            pimgs = m.get("pairs_images") or []
            for p, (a, b) in enumerate(m["pairs_display"], start=1):
                imgs = list(pimgs[p - 1]) if p - 1 < len(pimgs) else None
                s = self._scores([a, b], imgs)
                d = s[0] - s[1]
                res.append({"pair": p, "winner": "tie" if abs(d) <= self.tie_threshold else ("A" if d > 0 else "B")})
            ans["results"] = res
        elif kind == "steer":
            ans = {"changes": [{"name": m["names"][0], "delta": 0.2}]}
        elif kind == "generate":
            from ...problems.text import TemplateText
            tt = TemplateText()
            parents = m.get("parents") or []
            n = int(m.get("n", 1))
            if len(parents) >= 2:
                texts = [tt.crossover(parents[0], parents[1], self.rng) for _ in range(n)]
            elif parents:
                texts = [tt.mutate(parents[0], self.rng) for _ in range(n)]
            else:
                texts = [tt.random(self.rng) for _ in range(n)]
            ans = {"texts": texts}
        else:
            labels = m["labels"]
            inds = m.get("items_display", [])
            imgs = m.get("images_display")
            s = self._scores(inds, imgs)
            order = [labels[k] for k in np.argsort(-s)]
            if kind in ("select", "edit"):
                k = m.get("n_select") or max(1, int(np.ceil(len(labels) / 3)))
                ans["selected"] = order[:k]
            elif kind == "rank":
                ans["ranking"] = order
            elif kind == "rate":
                lo, hi = m.get("scale", (1, 10))
                z = (s - s.min()) / (np.ptp(s) + 1e-12)
                ans["ratings"] = [{"label": lab, "score": round(float(lo + zz * (hi - lo)), 1)} for lab, zz in zip(labels, z)]
            elif kind == "best_worst":
                ans["best"], ans["worst"] = order[0], order[-1]
            elif kind == "line":
                ans["choice"] = order[0]
        if request.json_schema and "suggestion" in request.json_schema.get("properties", {}):
            ans["suggestion"] = "more contrast"
        text = json.dumps(ans)
        return LLMResponse(text=text, model=self.model, input_tokens=tin, output_tokens=len(text) // 4, usd=0.0)


def _default_scorer(img) -> float:
    if img is None:
        return 0.5
    f = image_features(img, size=64)
    return float(0.4 * f[2] + 0.3 * f[1] + 0.3 * f[6])
