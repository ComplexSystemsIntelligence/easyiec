"""Minimal, dependency-free clients of LLM and VLM APIs.

All clients take an :class:`LLMRequest` (system prompt, a list of text and
PNG-image parts, an optional JSON schema) and return an :class:`LLMResponse`
(text, token usage, latency, estimated cost). They use only the Python
standard library (``urllib``), retry on rate limits and server errors, and
never log API keys.

Providers
---------
``anthropic``  Claude models through the Messages API (images as base64 blocks,
               optional structured outputs via ``output_config.format``)
``openai``     OpenAI Chat Completions and every compatible endpoint
               (OpenRouter, vLLM, LM Studio, Azure-style gateways) via ``base_url``
``gemini``     Google Gemini ``generateContent`` (inline image data)
``ollama``     local models served by Ollama (``/api/chat``)
``mock``       an offline judge for tests and teaching (:mod:`.mock`)

Keys are read from the environment (``ANTHROPIC_API_KEY``, ``OPENAI_API_KEY``,
``GEMINI_API_KEY`` / ``GOOGLE_API_KEY``) unless passed explicitly; in Google
Colab the client also looks into ``google.colab.userdata`` secrets.
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

__all__ = ["LLMRequest", "LLMResponse", "LLMError", "LLMClient", "AnthropicClient", "OpenAIClient", "GeminiClient",
           "OllamaClient", "CachedClient", "make_client", "PRICES", "get_api_key"]

#: USD per million input/output tokens (Claude API list prices, platform.claude.com, November 2026).
#: Prices change; pass ``prices=`` to a client to override. Unknown models report no cost.
PRICES = {
    "claude-fable-5-2": (8.0, 40.0), "claude-opus-5-5": (4.0, 20.0), "claude-sonnet-5-5": (2.0, 10.0),
    "claude-haiku-5-5": (0.10, 0.50), "claude-opus-5": (5.0, 25.0), "claude-sonnet-5": (2.0, 10.0),
    "claude-haiku-4-5": (1.0, 5.0), "claude-sonnet-4-6": (3.0, 15.0), "claude-opus-4-6": (5.0, 25.0),
}


class LLMError(RuntimeError):
    """An API call failed after all retries."""


@dataclass
class LLMRequest:
    """Provider-independent request.

    Attributes
    ----------
    system : str
        System prompt.
    parts : list of (kind, value)
        ``("text", str)`` or ``("image", png_bytes)`` in presentation order.
    json_schema : dict, optional
        JSON schema of the expected answer (structured output where supported).
    max_tokens : int
    meta : dict
        Not sent; carries the protocol, labels and candidate data for logging
        and for the offline mock judge.
    """

    system: str
    parts: list
    json_schema: dict | None = None
    max_tokens: int = 1024
    meta: dict = field(default_factory=dict)

    def fingerprint(self, model: str) -> str:
        h = hashlib.sha256()
        h.update(model.encode())
        h.update(self.system.encode())
        for kind, v in self.parts:
            h.update(kind.encode())
            h.update(v if isinstance(v, bytes) else str(v).encode())
        if self.json_schema:
            h.update(json.dumps(self.json_schema, sort_keys=True).encode())
        h.update(str(self.meta.get("repeat", 0)).encode())
        return h.hexdigest()


@dataclass
class LLMResponse:
    text: str
    model: str
    input_tokens: int | None = None
    output_tokens: int | None = None
    latency: float = 0.0
    usd: float | None = None
    cached: bool = False
    raw: dict = field(default_factory=dict)


def get_api_key(*names: str) -> str | None:
    """First non-empty key among environment variables (and Colab secrets)."""
    for n in names:
        v = os.environ.get(n)
        if v:
            return v
    try:  # Google Colab secrets
        from google.colab import userdata  # type: ignore
        for n in names:
            try:
                v = userdata.get(n)
            except Exception:  # noqa: BLE001
                v = None
            if v:
                return v
    except Exception:  # noqa: BLE001
        pass
    return None


class LLMClient:
    """Base class with HTTP, retries and cost accounting."""

    provider = "base"

    def __init__(self, model: str, *, timeout: float = 120.0, max_retries: int = 4, prices: dict | None = None,
                 min_interval: float = 0.0):
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries
        self.prices = dict(PRICES)
        if prices:
            self.prices.update(prices)
        self.min_interval = min_interval
        self._last = 0.0
        self.usage = {"calls": 0, "input_tokens": 0, "output_tokens": 0, "usd": 0.0}

    @property
    def name(self) -> str:
        return f"{self.provider}:{self.model}"

    def cost(self, tin, tout) -> float | None:
        p = self.prices.get(self.model)
        if p is None or tin is None or tout is None:
            return None
        return tin / 1e6 * p[0] + tout / 1e6 * p[1]

    def _post(self, url: str, payload: dict, headers: dict) -> dict:
        data = json.dumps(payload).encode("utf-8")
        delay = 2.0
        last_err = None
        for attempt in range(self.max_retries + 1):
            wait = self.min_interval - (time.time() - self._last)
            if wait > 0:
                time.sleep(wait)
            req = urllib.request.Request(url, data=data, headers={"content-type": "application/json", **headers},
                                         method="POST")
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    self._last = time.time()
                    return json.loads(r.read().decode("utf-8"))
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")[:500]
                last_err = f"HTTP {e.code}: {body}"
                if e.code in (408, 409, 425, 429, 500, 502, 503, 504, 529) and attempt < self.max_retries:
                    ra = e.headers.get("retry-after") if e.headers else None
                    time.sleep(float(ra) if ra and ra.replace(".", "").isdigit() else delay)
                    delay *= 2
                    continue
                raise LLMError(last_err) from None
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                last_err = str(e)
                if attempt < self.max_retries:
                    time.sleep(delay)
                    delay *= 2
                    continue
                raise LLMError(last_err) from None
        raise LLMError(last_err or "request failed")

    def complete(self, request: LLMRequest) -> LLMResponse:
        t0 = time.time()
        resp = self._complete(request)
        resp.latency = time.time() - t0
        if resp.usd is None:
            resp.usd = self.cost(resp.input_tokens, resp.output_tokens)
        self.usage["calls"] += 1
        self.usage["input_tokens"] += resp.input_tokens or 0
        self.usage["output_tokens"] += resp.output_tokens or 0
        self.usage["usd"] += resp.usd or 0.0
        return resp

    def _complete(self, request: LLMRequest) -> LLMResponse:
        raise NotImplementedError

    def __repr__(self) -> str:
        return f"{type(self).__name__}(model={self.model!r})"


class AnthropicClient(LLMClient):
    """Claude through the Anthropic Messages API.

    Parameters
    ----------
    model : str
        Model ID (default ``claude-sonnet-5-5``; ``claude-haiku-5-5`` is the
        low-cost option, ``claude-opus-5-5`` the strongest general model).
    api_key : str, optional
        Default ``ANTHROPIC_API_KEY``.
    api_version : str
        ``anthropic-version`` header. With ``2026-10-21`` the sampling
        parameters (temperature, top_p, top_k) no longer exist, so the client
        never sends them; diversity of repeated judgments comes from
        presentation permutations instead.
    effort : {"low", "medium", "high", "xhigh", "max"}, optional
        ``output_config.effort`` (thinking effort on models that support it).
    structured : bool
        Send the JSON schema as ``output_config.format`` (structured outputs).
    base_url : str
    """

    provider = "anthropic"

    def __init__(self, model: str = "claude-sonnet-5-5", *, api_key: str | None = None,
                 api_version: str = "2026-10-21", effort: str | None = "low", structured: bool = True,
                 base_url: str = "https://api.anthropic.com", **kw):
        super().__init__(model, **kw)
        self.api_key = api_key or get_api_key("ANTHROPIC_API_KEY")
        self.api_version = api_version
        self.effort = effort
        self.structured = structured
        self.base_url = base_url.rstrip("/")

    def payload(self, request: LLMRequest) -> dict:
        content = []
        for kind, v in request.parts:
            if kind == "text":
                content.append({"type": "text", "text": v})
            else:
                content.append({"type": "image", "source": {"type": "base64", "media_type": "image/png",
                                                            "data": base64.b64encode(v).decode("ascii")}})
        body = {"model": self.model, "max_tokens": request.max_tokens, "system": request.system,
                "messages": [{"role": "user", "content": content}]}
        oc = {}
        if self.effort:
            oc["effort"] = self.effort
        if self.structured and request.json_schema:
            oc["format"] = {"type": "json_schema", "schema": request.json_schema}
        if oc:
            body["output_config"] = oc
        return body

    def _complete(self, request: LLMRequest) -> LLMResponse:
        if not self.api_key:
            raise LLMError("no Anthropic API key: set ANTHROPIC_API_KEY or pass api_key=")
        data = self._post(f"{self.base_url}/v1/messages", self.payload(request),
                          {"x-api-key": self.api_key, "anthropic-version": self.api_version})
        text = "".join(b.get("text", "") for b in data.get("content", []) if b.get("type") == "text")
        u = data.get("usage", {})
        return LLMResponse(text=text, model=data.get("model", self.model), input_tokens=u.get("input_tokens"),
                           output_tokens=u.get("output_tokens"), raw={"stop_reason": data.get("stop_reason"),
                                                                       "id": data.get("id")})


class OpenAIClient(LLMClient):
    """OpenAI Chat Completions (and compatible endpoints through ``base_url``).

    Images are sent as ``data:`` URLs; ``response_format={"type": "json_object"}``
    is requested when a schema is given (``json_mode=False`` disables it for
    servers that do not support it).
    """

    provider = "openai"

    def __init__(self, model: str = "gpt-4o-mini", *, api_key: str | None = None,
                 base_url: str = "https://api.openai.com/v1", json_mode: bool = True, temperature: float | None = 0.0,
                 extra_headers: dict | None = None, **kw):
        super().__init__(model, **kw)
        self.api_key = api_key or get_api_key("OPENAI_API_KEY", "OPENROUTER_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.json_mode = json_mode
        self.temperature = temperature
        self.extra_headers = extra_headers or {}

    def payload(self, request: LLMRequest) -> dict:
        content = []
        for kind, v in request.parts:
            if kind == "text":
                content.append({"type": "text", "text": v})
            else:
                url = "data:image/png;base64," + base64.b64encode(v).decode("ascii")
                content.append({"type": "image_url", "image_url": {"url": url}})
        body = {"model": self.model, "max_tokens": request.max_tokens,
                "messages": [{"role": "system", "content": request.system}, {"role": "user", "content": content}]}
        if self.temperature is not None:
            body["temperature"] = self.temperature
        if self.json_mode and request.json_schema:
            body["response_format"] = {"type": "json_object"}
        return body

    def _complete(self, request: LLMRequest) -> LLMResponse:
        headers = dict(self.extra_headers)
        if self.api_key:
            headers["authorization"] = f"Bearer {self.api_key}"
        data = self._post(f"{self.base_url}/chat/completions", self.payload(request), headers)
        ch = (data.get("choices") or [{}])[0]
        text = (ch.get("message") or {}).get("content") or ""
        u = data.get("usage", {})
        return LLMResponse(text=text, model=data.get("model", self.model), input_tokens=u.get("prompt_tokens"),
                           output_tokens=u.get("completion_tokens"), raw={"finish_reason": ch.get("finish_reason")})


class GeminiClient(LLMClient):
    """Google Gemini ``generateContent`` with inline PNG data and JSON responses."""

    provider = "gemini"

    def __init__(self, model: str = "gemini-2.5-flash", *, api_key: str | None = None,
                 base_url: str = "https://generativelanguage.googleapis.com/v1beta", temperature: float | None = 0.0, **kw):
        super().__init__(model, **kw)
        self.api_key = api_key or get_api_key("GEMINI_API_KEY", "GOOGLE_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature

    def payload(self, request: LLMRequest) -> dict:
        parts = []
        for kind, v in request.parts:
            if kind == "text":
                parts.append({"text": v})
            else:
                parts.append({"inline_data": {"mime_type": "image/png", "data": base64.b64encode(v).decode("ascii")}})
        cfg = {"maxOutputTokens": request.max_tokens}
        if self.temperature is not None:
            cfg["temperature"] = self.temperature
        if request.json_schema:
            cfg["responseMimeType"] = "application/json"
        return {"systemInstruction": {"parts": [{"text": request.system}]},
                "contents": [{"role": "user", "parts": parts}], "generationConfig": cfg}

    def _complete(self, request: LLMRequest) -> LLMResponse:
        if not self.api_key:
            raise LLMError("no Gemini API key: set GEMINI_API_KEY or pass api_key=")
        url = f"{self.base_url}/models/{self.model}:generateContent"
        data = self._post(url, self.payload(request), {"x-goog-api-key": self.api_key})
        cand = (data.get("candidates") or [{}])[0]
        text = "".join(p.get("text", "") for p in (cand.get("content") or {}).get("parts", []))
        u = data.get("usageMetadata", {})
        return LLMResponse(text=text, model=self.model, input_tokens=u.get("promptTokenCount"),
                           output_tokens=u.get("candidatesTokenCount"), raw={"finishReason": cand.get("finishReason")})


class OllamaClient(LLMClient):
    """A local model served by Ollama (``http://localhost:11434``)."""

    provider = "ollama"

    def __init__(self, model: str = "llava", *, base_url: str = "http://localhost:11434", temperature: float = 0.0, **kw):
        super().__init__(model, **kw)
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature

    def payload(self, request: LLMRequest) -> dict:
        text = "\n\n".join(v for k, v in request.parts if k == "text")
        images = [base64.b64encode(v).decode("ascii") for k, v in request.parts if k == "image"]
        msg = {"role": "user", "content": text}
        if images:
            msg["images"] = images
        body = {"model": self.model, "messages": [{"role": "system", "content": request.system}, msg],
                "stream": False, "options": {"temperature": self.temperature, "num_predict": request.max_tokens}}
        if request.json_schema:
            body["format"] = request.json_schema
        return body

    def _complete(self, request: LLMRequest) -> LLMResponse:
        data = self._post(f"{self.base_url}/api/chat", self.payload(request), {})
        return LLMResponse(text=(data.get("message") or {}).get("content", ""), model=data.get("model", self.model),
                           input_tokens=data.get("prompt_eval_count"), output_tokens=data.get("eval_count"), usd=0.0)


class CachedClient(LLMClient):
    """Disk cache in front of any client: identical requests are answered from file.

    Makes experiments reproducible and re-analysable without new API costs.
    The key is a SHA-256 of the model, the prompt, the image bytes, the schema
    and ``meta['repeat']`` (set it to ask the same question again on purpose).
    """

    def __init__(self, inner: LLMClient, path: str = ".easyiec_cache"):
        super().__init__(inner.model)
        self.inner = inner
        self.provider = inner.provider
        self.path = path
        os.makedirs(path, exist_ok=True)
        self.hits = 0
        self.misses = 0

    def complete(self, request: LLMRequest) -> LLMResponse:
        key = request.fingerprint(self.inner.model)
        fn = os.path.join(self.path, key[:2], key + ".json")
        if os.path.exists(fn):
            with open(fn, encoding="utf-8") as fh:
                d = json.load(fh)
            self.hits += 1
            return LLMResponse(text=d["text"], model=d["model"], input_tokens=d.get("input_tokens"),
                               output_tokens=d.get("output_tokens"), latency=0.0, usd=0.0, cached=True, raw=d.get("raw", {}))
        resp = self.inner.complete(request)
        self.misses += 1
        os.makedirs(os.path.dirname(fn), exist_ok=True)
        with open(fn, "w", encoding="utf-8") as fh:
            json.dump({"text": resp.text, "model": resp.model, "input_tokens": resp.input_tokens,
                       "output_tokens": resp.output_tokens, "usd": resp.usd, "raw": resp.raw}, fh)
        return resp

    @property
    def usage(self):
        return getattr(self.inner, "usage", {})

    @usage.setter
    def usage(self, v):
        pass


def make_client(provider: str = "anthropic", model: str | None = None, cache: str | None = None, **kw) -> LLMClient:
    """Create a client: ``make_client("anthropic", "claude-haiku-5-5", cache=".cache")``."""
    from .mock import MockJudgeClient
    classes = {"anthropic": AnthropicClient, "claude": AnthropicClient, "openai": OpenAIClient,
               "openrouter": OpenAIClient, "gemini": GeminiClient, "google": GeminiClient, "ollama": OllamaClient,
               "mock": MockJudgeClient}
    if provider not in classes:
        raise ValueError(f"unknown provider {provider!r}; choose from {sorted(classes)}")
    if provider == "openrouter":
        kw.setdefault("base_url", "https://openrouter.ai/api/v1")
    client = classes[provider](model, **kw) if model else classes[provider](**kw)
    return CachedClient(client, cache) if cache else client
