"""Checks the Groq and NVIDIA turns against a stand-in server on this machine: no key, no cost, no internet.

    python check_providers.py

The stand-in answers with the canned sample, and misbehaves the way the real hosts do: one "slow down", one retired
model, one model thinking aloud, one wrong key. It proves the plumbing, not the models: a real run with a real key is
still the only test of what Groq's or NVIDIA's models actually write.
"""
import json
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import crew

seen = {"slow": set(), "gone": set(), "bodies": []}


class Stub(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, code, data, headers=()):
        raw = json.dumps(data).encode()
        self.send_response(code)
        for k, v in (("Content-Type", "application/json"), ("Content-Length", str(len(raw))), *headers):
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        step = next(s for s in crew.STEPS if "task" in s and s["task"] in body["messages"][1]["content"])
        host = self.path.strip("/")
        seen["bodies"].append((host, step["key"], body))
        if self.headers["Authorization"] != "Bearer good":
            return self.reply(401, {"error": "bad key"})
        if step["key"] == "pm" and host not in seen["slow"]:  # a free tier's "slow down", once
            seen["slow"].add(host)
            return self.reply(429, {"error": "rate limit"}, [("retry-after", "1")])
        if step["key"] == "copy" and host not in seen["gone"]:  # a retired model, once: the step has to move to the other one
            seen["gone"].add(host)
            return self.reply(410, {"error": "model retired"})
        answer = json.dumps(crew.SAMPLE[step["key"]], ensure_ascii=False)
        if not body["stream"]:
            return self.reply(200, {"choices": [{"message": {"content": answer}}], "usage": {"prompt_tokens": 100, "completion_tokens": 50}})
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.end_headers()
        for piece in ["<think>hmm, {braces} in here</think>", *(answer[i:i + 40] for i in range(0, len(answer), 40))]:
            self.wfile.write(f"data: {json.dumps({'choices': [{'delta': {'content': piece}}]})}\n\n".encode())
        self.wfile.write(b'data: {"choices": [], "usage": {"prompt_tokens": 100, "completion_tokens": 50}}\n\ndata: [DONE]\n\n')


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 0), Stub)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for name in ("groq", "nvidia"):
        crew.PROVIDERS[name]["url"] = f"http://127.0.0.1:{server.server_port}/{name}"
        events = []
        with tempfile.TemporaryDirectory() as tmp:
            crew.run(crew.SAMPLE["_problem"], events.append, lambda n: 0, Path(tmp) / "run", crew.turn_for(name, "good"))
        kinds = [e["t"] for e in events]
        assert events[-1]["t"] == "end" and events[-1]["launched"], f"{name}: the run did not finish"
        assert "wait" in kinds, f"{name}: the board was never told about the pause"
        assert any(e["t"] == "retry" and e["key"] == "copy" for e in events), f"{name}: the retired model was not retried on the other one"
        assert not any("think" in e.get("text", "") for e in events if e["t"] == "type"), f"{name}: a model's thinking reached the board"
        bodies = [b for host, _, b in seen["bodies"] if host == name]
        strict = bool(crew.PROVIDERS[name].get("strict"))
        assert all(b["stream"] != strict and ("response_format" in b) == strict for b in bodies), f"{name}: wrong JSON mode"
        models = sorted({b["model"] for b in bodies})
        print(f"{name}: finished in {events[-1]['stats']['secs']}s over {len(bodies)} requests, models {models}")
    try:
        crew.turn_for("groq", "wrong")(crew.STEP["cofounder"], {"Problem": "x"}, lambda s: None, lambda q: None, 1)
        raise AssertionError("a wrong key was accepted")
    except crew.CrewError as e:
        print("wrong key ->", e)
    print("providers check passed")
