"""The hosted copy's one endpoint on Vercel (it lands at api/run.py): play the next slice of a run and stream its events
back, one JSON object per line. Everything it does is crew.serve_slice; server.py serves the same thing on a laptop.

It is an ASGI app because Vercel plays many requests at once in one process: there, a BaseHTTPRequestHandler's stream was
held back until its slice ended, so a room of visitors watched frozen boards. Each slice runs on a thread of its own, and
its events go out as they happen.

    python run.py      checks that three visitors at once each stream their own run
"""
import asyncio
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the crew sits one folder up from api/
import crew  # noqa: E402


async def app(scope, receive, send):
    if scope["type"] != "http":  # lifespan: nothing to set up
        return
    raw, more = b"", True
    while more and len(raw) <= 400_000:
        msg = await receive()
        raw, more = raw + msg.get("body", b""), msg.get("more_body", False)
    try:
        body = json.loads(raw or b"{}") if scope["method"] == "POST" and not more else None
    except ValueError:
        body = None
    if not isinstance(body, dict):
        await send({"type": "http.response.start", "status": 400, "headers": []})
        await send({"type": "http.response.body", "body": b""})
        return
    key = dict(scope["headers"]).get(b"x-api-key", b"").decode() or None  # the visitor's key: used for this request, written nowhere
    loop, events = asyncio.get_running_loop(), asyncio.Queue()

    def work():
        put = lambda chunk: loop.call_soon_threadsafe(events.put_nowait, chunk)
        try:
            crew.serve_slice(body, key, lambda ev: put((json.dumps(ev, ensure_ascii=False) + "\n").encode()))
        finally:
            put(None)

    await send({"type": "http.response.start", "status": 200,
                "headers": [(b"content-type", b"application/x-ndjson; charset=utf-8"), (b"cache-control", b"no-store")]})
    threading.Thread(target=work, daemon=True).start()
    while True:  # whatever piled up while the process was busy goes out as one write: a busy room means fewer, bigger writes
        chunks = [await events.get()]
        while not events.empty():
            chunks.append(events.get_nowait())
        if body := b"".join(c for c in chunks if c):
            await send({"type": "http.response.body", "body": body, "more_body": True})
        if chunks[-1] is None:  # the thread's last word, after all its events
            break
    await send({"type": "http.response.body", "body": b""})


if __name__ == "__main__":
    import time

    async def visit(sample):
        """One visitor's first slice; returns when its first card landed, when it ended, and the brief it got."""
        body, got, t0 = json.dumps({"problem": sample["_problem"], "provider": "sample", "dir": "1129-000000", "state": {}}).encode(), [], time.time()

        async def receive():
            return {"type": "http.request", "body": body}

        async def send(msg):
            got.extend((time.time() - t0, json.loads(line)) for line in msg.get("body", b"").splitlines())

        await app({"type": "http", "method": "POST", "headers": []}, receive, send)
        done = [(t, ev) for t, ev in got if ev["t"] == "done"]
        return done[0][0], got[-1][0], done[0][1]["data"]["problem"], got[-1][1]["t"]

    async def main():
        picks = [crew.SAMPLE, *crew.SAMPLES[:2]]
        for sample, (first, last, brief, closer) in zip(picks, await asyncio.gather(*map(visit, picks))):
            assert brief == sample["_problem"], f"got another visitor's run: {brief}"
            assert closer == "state" and first < last / 3, f"not streamed: first card at {first:.0f}s of {last:.0f}s"
            print(f"ok  first card {first:4.1f}s, name pick {last:5.1f}s  {sample['_problem'][:50]}")

    crew.PACE = 0  # canned answers at full speed
    asyncio.run(main())
