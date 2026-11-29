import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import numpy as np
import pytest

from easyiec.core import Individual, Query
from easyiec.evaluators.llm import (
    AnthropicClient,
    CachedClient,
    GeminiClient,
    LLMJudge,
    LLMRequest,
    MockJudgeClient,
    OllamaClient,
    OpenAIClient,
    build_instruction,
    extract_json,
    labels_in,
    make_client,
    schema_for,
)
from easyiec.imaging import png_bytes
from easyiec.problems import JuliaSet, SyntheticPreference, TextDesign


def test_parsing_and_labels():
    assert extract_json('noise {"a": {"b": 1}} tail') == {"a": {"b": 1}}
    assert extract_json("```json\n{\"x\": [1, 2]}\n```") == {"x": [1, 2]}
    assert extract_json("nothing") is None
    assert labels_in(["Candidate 3", "#1", 2, "9"], ["1", "2", "3"]) == ["3", "1", "2"]


@pytest.mark.parametrize("kind", ["select", "rank", "rate", "pairs", "best_worst", "line"])
def test_prompt_and_schema(kind):
    txt = build_instruction(kind, goal="g", labels=["1", "2"], n_pairs=1, criteria=["c1", "c2"], persona="a judge")
    assert "Goal: g" in txt and "JSON" in txt and "a judge" in txt
    sch = schema_for(kind, ["1", "2"], critique=True)
    assert sch["additionalProperties"] is False and "suggestion" in sch["properties"]


def _query(p, kind, n=6, seed=0):
    rng = np.random.default_rng(seed)
    items = [Individual(genome=p.random(rng), id=500 + k) for k in range(n)]
    kw = {}
    if kind == "pairs":
        kw["pairs"] = [(0, 1), (2, 3), (4, 5)]
    if kind == "select":
        kw["n_select"] = 2
    if kind == "line":
        kw["line_t"] = np.linspace(0, 1, n)
    return Query(kind, items, goal="best", **kw)


@pytest.mark.parametrize("kind", ["select", "rank", "rate", "pairs", "best_worst", "line"])
@pytest.mark.parametrize("debias", ["none", "reverse", "permute"])
def test_judge_with_mock_all_protocols(kind, debias):
    p = SyntheticPreference(dim=3, seed=0)
    j = LLMJudge(MockJudgeClient(scorer=p.utility, score_on="genome", noise=0.0, seed=0), p, debias=debias, n_views=3,
                 image_size=48, critique=True)
    q = _query(p, kind)
    fb = j.evaluate(q)
    fb.validate(q)
    best = q.ids[int(np.argmax([p.utility(i.genome) for i in q.items]))]
    if kind in ("rank", "best_worst", "line"):
        assert fb.order(q)[0] == best
    expected = 1 if debias == "none" else (2 if debias == "reverse" or kind == "line" else 3)
    assert fb.cost["calls"] == expected
    assert fb.meta["suggestion"]


def test_judge_failures_fall_back():
    p = SyntheticPreference(dim=3, seed=0)
    j = LLMJudge(MockJudgeClient(fail_rate=1.0), p, max_retries=1, image_size=32)
    fb = j.evaluate(_query(p, "select"))
    assert fb.uncertainty == 1.0 and fb.meta["fallback"] and fb.meta["parse_failures"] == 4


def test_text_and_image_modalities():
    t = TextDesign()
    j = LLMJudge(MockJudgeClient(scorer=lambda s: 0.5, score_on="genome"), t)
    fb = j.evaluate(_query(t, "rank"))
    assert len(fb.ranking) == 6
    req = j.client.requests[-1]
    assert all(k == "text" for k, _ in req.parts)
    p = JuliaSet()
    jv = LLMJudge(MockJudgeClient(), p, image_size=48, layout="separate", debias="none")
    jv.evaluate(_query(p, "select"))
    assert sum(k == "image" for k, _ in jv.client.requests[-1].parts) == 6


def test_cached_client(tmp_path):
    inner = MockJudgeClient(seed=0)
    c = CachedClient(inner, str(tmp_path))
    req = LLMRequest("s", [("text", "hello")], meta={"protocol": "steer", "names": ["a"]})
    r1 = c.complete(req)
    r2 = c.complete(req)
    assert r2.cached and r1.text == r2.text and c.hits == 1 and c.misses == 1


class _Handler(BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):  # noqa: N802
        body = json.loads(self.rfile.read(int(self.headers["content-length"])))
        _Handler.seen.append((self.path, {k.lower(): v for k, v in self.headers.items()}, body))
        ans = json.dumps({"rationale": "ok", "selected": ["1"], "confidence": 0.9})
        if self.path.startswith("/v1/messages"):
            out = {"content": [{"type": "thinking", "thinking": "x"}, {"type": "text", "text": ans}],
                   "usage": {"input_tokens": 100, "output_tokens": 20}, "model": body["model"]}
        elif self.path.endswith("/chat/completions"):
            out = {"choices": [{"message": {"content": ans}}], "usage": {"prompt_tokens": 50, "completion_tokens": 9}}
        elif ":generateContent" in self.path:
            out = {"candidates": [{"content": {"parts": [{"text": ans}]}}], "usageMetadata": {"promptTokenCount": 7,
                                                                                            "candidatesTokenCount": 3}}
        else:
            out = {"message": {"content": ans}, "prompt_eval_count": 3, "eval_count": 2}
        data = json.dumps(out).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


@pytest.fixture(scope="module")
def server():
    srv = HTTPServer(("127.0.0.1", 0), _Handler)
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    yield f"http://127.0.0.1:{srv.server_port}"
    srv.shutdown()


def test_client_payloads_against_fake_servers(server):
    img = png_bytes(np.zeros((8, 8, 3)))
    req = LLMRequest("sys", [("text", "look"), ("image", img)], json_schema=schema_for("select", ["1"]), max_tokens=50)
    a = AnthropicClient("claude-sonnet-5-5", api_key="k", base_url=server)
    r = a.complete(req)
    path, headers, body = _Handler.seen[-1]
    assert path == "/v1/messages" and headers["x-api-key"] == "k" and headers["anthropic-version"] == "2026-10-21"
    assert "temperature" not in body and body["output_config"]["format"]["type"] == "json_schema"
    assert body["messages"][0]["content"][1]["source"]["media_type"] == "image/png"
    assert extract_json(r.text)["selected"] == ["1"] and r.usd == pytest.approx(100 / 1e6 * 2 + 20 / 1e6 * 10)
    o = OpenAIClient("m", api_key="k", base_url=server + "/v1")
    o.complete(req)
    path, headers, body = _Handler.seen[-1]
    assert headers["authorization"] == "Bearer k" and body["messages"][1]["content"][1]["image_url"]["url"].startswith(
        "data:image/png;base64,")
    g = GeminiClient("gm", api_key="k", base_url=server)
    g.complete(req)
    path, headers, body = _Handler.seen[-1]
    assert path.endswith("/models/gm:generateContent") and "inline_data" in body["contents"][0]["parts"][1]
    ol = OllamaClient("llava", base_url=server)
    assert extract_json(ol.complete(req).text)["confidence"] == 0.9
    assert _Handler.seen[-1][2]["messages"][1]["images"]
    assert make_client("mock").provider == "mock"
