"""Offline tests against the actual notebook gateway. No GPU or secrets required."""
import ast
import json
from pathlib import Path

import httpx
from fastapi.testclient import TestClient


def test_gateway(monkeypatch):
    notebook = Path(__file__).resolve().parents[1] / "Qwen3_8_27B.ipynb"
    cells = json.loads(notebook.read_text())["cells"]
    for cell in cells:
        if cell["cell_type"] == "code":
            compile("".join(cell["source"]), cell["id"], "exec")
    code = next("".join(c["source"]) for c in cells if c["id"] == "step-7")
    gateway = ast.literal_eval(ast.parse(code).body[0].value)
    settings = dict(CLIENT_KEYS=json.dumps({"a":"a"*32, "b":"b"*32}),
                    INTERNAL_API_KEY="internal", MODEL_NAME="model", UPSTREAM="http://fake/v1",
                    MAX_CONCURRENT=4, RPM=3, REQUEST_TIMEOUT=10, MAX_OUTPUT=32768,
                    DEFAULT_OUTPUT=8192, MAX_BODY_MB=20, THINKING=0, HIDE_REASONING=1)
    for name, value in settings.items():
        monkeypatch.setenv(name, str(value))
    namespace = {}
    exec(gateway, namespace)
    app = namespace["app"]

    def fake(req):
        assert req.headers["authorization"] == "Bearer internal"
        body = json.loads(req.content)
        assert body["max_tokens"] == 8192
        field = "delta" if body.get("stream") else "message"
        msg = {"content":"ok","reasoning":"hidden","reasoning_content":"hidden",
               "tool_calls":[{"id":"test"}]}
        chunk = {"choices":[{field:msg}]}
        usage = {"total_tokens":5}
        if body.get("stream"):
            events = [json.dumps(chunk),json.dumps({"choices":[],"usage":usage}),"[DONE]"]
            return httpx.Response(200,text="".join(f"data: {event}\n\n" for event in events))
        return httpx.Response(200,json=dict(chunk, usage=usage))

    with TestClient(app) as client:
        app.state.client._transport = httpx.MockTransport(fake)
        a = {"Authorization":"Bearer " + "a"*32}
        b = {"Authorization":"Bearer " + "b"*32}
        url = "/v1/chat/completions"
        usage = "/v1/gateway/usage"
        assert client.get(usage).status_code == 401
        for stream in [False, True, True]:
            payload = dict(messages=[], stream=stream)
            if stream and client.get(usage,headers=a).json()["requests"] == 2:
                payload["stream_options"] = {"include_usage":True}
            r = client.post(url,headers=a,json=payload)
            assert r.status_code == 200 and "hidden" not in r.text and "tool_calls" in r.text
            if stream:
                assert "[DONE]" in r.text
                assert ("total_tokens" in r.text) == ("stream_options" in payload)
        assert client.post(url,headers=a,json=payload).status_code == 429
        counters = client.get(usage,headers=a).json()
        assert counters["total_tokens"] == 15 and counters["active"] == 0
        assert client.get(usage,headers=b).json()["requests"] == 0
        assert client.post(url,headers=b,json=dict(messages=[],max_tokens=32769)).status_code == 400
        assert client.post(url,headers=b,json=dict(messages=[])).status_code == 200
