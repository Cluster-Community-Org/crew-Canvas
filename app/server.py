"""Stage server for the crew canvas.

    python server.py            live run with Claude (needs ANTHROPIC_API_KEY)
    python server.py --fake     offline run with canned answers, for rehearsing the screen

Then open http://127.0.0.1:8000 for the projects, or http://127.0.0.1:8000/canvas for the stage.
Only this laptop can reach it.
"""
import json
import os
import queue
import re
import shutil
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import crew

HERE = Path(__file__).parent
OUT = HERE / "out"
FAKE = "--fake" in sys.argv
HOSTED = "--hosted" in sys.argv  # behave like the copy on Vercel: runs go through /api/run and projects stay in the browser
PORT = 8000
RUN = re.compile(r"\d{4}-\d{6}")  # how a run's folder is named; nothing else in out/ is a project, and no path can hide in it
TRASH = OUT / "_trash"  # where the home page's Delete puts a run: out of the list, still on disk
HELLO ={"t": "hello", "plan": crew.PLAN, "fake": FAKE, "model": crew.MODEL}


class Stopped(Exception):
    """Raised inside a run that has been replaced or reset."""


class Bus:
    """Fans events out to every open canvas, keeps this run's history, and records it to disk."""

    def __init__(self):
        self.lock = threading.Lock()
        self.run_id, self.busy, self.history, self.subs, self.rec, self.t0 = 0, False, [], set(), None, 0.0
        self.answers = queue.Queue()

    def begin(self, record_to=None, busy=True):
        with self.lock:
            self.run_id += 1
            self.busy, self.history, self.t0 = busy, [], time.time()
            if self.rec:
                self.rec.close()
            self.rec = None
            if record_to:
                record_to.parent.mkdir(parents=True, exist_ok=True)
                self.rec = open(record_to, "w", encoding="utf-8")
            rid = self.run_id
        self.answers.put(None)  # wake a run that is still waiting on the human so it can stop
        self.publish({"t": "reset"}, rid)
        return rid

    def publish(self, ev, rid):
        with self.lock:
            if rid != self.run_id:
                raise Stopped
            ev = {**ev, "ms": int((time.time() - self.t0) * 1000)}
            self.history.append(ev)
            if self.rec:
                self.rec.write(json.dumps(ev, ensure_ascii=False) + "\n")
                self.rec.flush()
            for q in self.subs:
                q.put(ev)

    def finish(self, rid):
        with self.lock:
            if rid == self.run_id:
                self.busy = False

    def subscribe(self):
        """A new canvas gets the whole run so far, so a browser refresh mid-run is safe."""
        q = queue.Queue()
        with self.lock:
            for ev in [HELLO, *self.history]:
                q.put(ev)
            self.subs.add(q)
        return q

    def wait(self, n, rid):
        while not self.answers.empty():  # drop clicks made before this question was asked
            self.answers.get_nowait()
        while True:
            i = self.answers.get()
            if rid != self.run_id:
                raise Stopped
            if isinstance(i, int) and 0 <= i < n:
                return i


bus = Bus()


def config():
    """What the two pages ask first: where this copy runs, and who can do the thinking. The hosted copy serves the same thing as a file."""
    return {"mode": "hosted" if HOSTED else "local", "fake": FAKE, "model": crew.MODEL, "plan": crew.PLAN, "sample": crew.SAMPLE["_problem"],
            # `here` is true when this machine already holds that provider's key, so the browser need not send one
            "providers": {k: {"name": p["name"], "keys": p["keys"], "hint": p["hint"], "model": p.get("big", ""), "here": bool(not HOSTED and os.environ.get(p["env"]))}
                          for k, p in crew.PROVIDERS.items()}}


def live(problem, canned=FAKE, provider="claude", key=None, model=None):
    folder = OUT / time.strftime("%m%d-%H%M%S")
    rid = bus.begin(folder / "events.jsonl")
    emit = lambda ev: bus.publish(ev, rid)
    try:
        crew.run(problem, emit, lambda n: bus.wait(n, rid), folder, crew.fake_turn if canned else crew.turn_for(provider, key, model))
    except Stopped:
        pass
    except Exception as e:
        try:
            emit({"t": "error", "message": crew.explain(e)})
        except Stopped:
            pass
    finally:
        bus.finish(rid)


def finished(path):
    """True when a recording reached the end. A run cut off mid-write fails to parse, and counts as unfinished."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
        return bool(lines) and json.loads(lines[-1]).get("t") == "end"
    except (OSError, ValueError):
        return False


def last_good_run():
    """Newest recording that reached the end, or None."""
    return next((p for p in sorted(OUT.glob("*/events.jsonl"), reverse=True) if finished(p)), None)


def projects():
    """What the home page lists: every run folder, newest first, with the picks and numbers read from what it saved."""
    # ponytail: reads every recording on each call. Fine for dozens of runs; save a summary per folder if it ever drags.
    rows = []
    for d in sorted((p for p in OUT.glob("*") if p.is_dir() and RUN.fullmatch(p.name)), reverse=True):
        rec = d / "events.jsonl"
        row = dict(dir=d.name, name="", tagline="", problem="", brand="", layout="", error="", done=False, launched=False, live=False, secs=None, inr=None,
                   site=(d / "index.html").is_file(), replay=finished(rec), active=bool(bus.busy and bus.rec and Path(bus.rec.name) == rec))
        try:
            stats = json.loads((d / "stats.json").read_text(encoding="utf-8")) if (d / "stats.json").is_file() else {}
            taglines = {}
            for line in rec.read_text(encoding="utf-8").splitlines() if rec.is_file() else []:
                ev = json.loads(line)
                if ev["t"] == "problem":
                    row["problem"] = ev["text"]
                elif ev["t"] == "done" and ev["key"] == "cofounder":  # the Co-founder's one sentence reads better than a spoken paragraph
                    row["problem"] = ev["data"].get("problem") or row["problem"]
                elif ev["t"] == "done" and ev["key"] == "namer":
                    taglines = {o["name"]: o["tagline"] for o in ev["data"]["options"]}
                elif ev["t"] == "answer" and ev["ask"] in ("name", "brand", "look"):
                    row[{"look": "layout"}.get(ev["ask"], ev["ask"])] = ev["label"]
                elif ev["t"] == "error":
                    row["error"] = ev["message"]
                elif ev["t"] == "end":
                    stats = {**ev["stats"], "launched": ev["launched"], **stats}
            if not rec.is_file() and (d / "posts.md").is_file():  # a run from the terminal has no recording, only its files
                row["name"] = (d / "posts.md").read_text(encoding="utf-8").splitlines()[0].removeprefix("# Launch posts for ")
            row.update(tagline=taglines.get(row["name"], ""), done=bool(stats), launched=bool(stats.get("launched")),
                       secs=stats.get("secs"), inr=stats.get("inr"), live=bool(stats.get("live")))
        except (OSError, ValueError, KeyError, TypeError, IndexError):  # a folder from an older version, or half written: list what was read
            pass
        rows.append(row)
    return rows


def replay(path):
    """Plan B: play a recorded run back through the same canvas, with long waits shortened."""
    rid = bus.begin()
    try:
        prev = 0
        for line in path.read_text(encoding="utf-8").splitlines():
            ev = json.loads(line)
            time.sleep(min(max(ev["ms"] - prev, 0) / 1000, 4))
            prev = ev["ms"]
            if ev["t"] != "reset":
                bus.publish(ev, rid)
    except Stopped:
        pass
    finally:
        bus.finish(rid)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):  # keep the terminal quiet on stage
        pass

    def send(self, code, body=b"", kind="application/json"):
        self.send_response(code)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_file(self, base, rel):
        path = (base / rel).resolve()
        if not path.is_relative_to(base.resolve()) or not path.is_file():  # never serve outside the folder
            return self.send(404)
        kind = {".jpg": "image/jpeg", ".png": "image/png", ".mp4": "video/mp4"}.get(path.suffix)  # the key guide's screenshots, the home page's run video
        kind = kind or {".html": "text/html", ".js": "text/javascript", ".json": "application/json"}.get(path.suffix, "text/plain") + "; charset=utf-8"
        data, part = path.read_bytes(), re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        if part and int(part[1]) < len(data):  # a video asks for pieces; without them the browser cannot jump to a chapter
            a, z = int(part[1]), min(int(part[2] or len(data) - 1), len(data) - 1)
            self.send_response(206)
            for k, val in (("Content-Type", kind), ("Content-Range", f"bytes {a}-{z}/{len(data)}"), ("Content-Length", str(z - a + 1)), ("Accept-Ranges", "bytes")):
                self.send_header(k, val)
            self.end_headers()
            return self.wfile.write(data[a:z + 1])
        self.send(200, data, kind)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/":
            self.send_file(HERE / "static", "home.html")
        elif path == "/canvas":
            self.send_file(HERE / "static", "index.html")
        elif path == "/keys":  # how a visitor gets an API key, step by step
            self.send_file(HERE / "static", "keys.html")
        elif path == "/view":  # the hosted copy's viewer for a page kept in the browser
            self.send_file(HERE / "static", "view.html")
        elif path == "/config":
            self.send(200, json.dumps(config()).encode())
        elif path == "/proto":  # the clickable prototype; its address carries the whole app
            code, page = crew.proto.serve(self.path.partition("?")[2])
            self.send(code, page.encode(), "text/html; charset=utf-8")
        elif path.startswith("/static/"):
            self.send_file(HERE / "static", path[8:])
        elif path == "/projects":
            self.send(200, json.dumps({"fake": FAKE, "model": crew.MODEL, "busy": bus.busy, "projects": projects()}).encode())
        elif path == "/events":
            self.stream()
        elif path.startswith("/out/"):
            self.send_file(OUT, path[5:])
        else:
            self.send(404)

    def stream(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        q = bus.subscribe()
        try:
            while True:
                try:
                    self.wfile.write(f"data: {json.dumps(q.get(timeout=15))}\n\n".encode())
                except queue.Empty:
                    self.wfile.write(b": ping\n\n")
                self.wfile.flush()
        except OSError:  # the browser tab closed
            pass
        finally:
            with bus.lock:
                bus.subs.discard(q)

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if size > (400_000 if self.path == "/api/run" else 10_000):  # a hosted run sends its whole state back each time
            return self.send(413)
        try:
            body = json.loads(self.rfile.read(size) or b"{}")
        except ValueError:
            return self.send(400)
        key = self.headers.get("X-Api-Key") or None  # a visitor's own key: used for this request, written nowhere
        if self.path == "/api/run":  # the hosted app's one endpoint, here so that flow can be tried on this laptop
            self.send_response(200)
            self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()

            def write(ev):
                self.wfile.write((json.dumps(ev, ensure_ascii=False) + "\n").encode())
                self.wfile.flush()

            try:
                crew.serve_slice(body, key, write)
            except OSError:  # the browser left mid-slice
                pass
            return
        if self.path == "/answer":
            bus.answers.put(body.get("i"))
        elif self.path == "/reset":
            bus.begin(busy=False)
        elif self.path == "/delete":  # from the home page: move one run's folder to the trash
            name = str(body.get("dir", ""))
            folder = OUT / name
            if not RUN.fullmatch(name) or not folder.is_dir():
                return self.send(404)
            with bus.lock:
                if bus.rec and Path(bus.rec.name).parent == folder:
                    if bus.busy:  # this run is on the canvas right now
                        return self.send(409)
                    bus.rec.close()  # Windows will not move a folder while its recording is open
                    bus.rec = None
            TRASH.mkdir(parents=True, exist_ok=True)
            shutil.move(str(folder), str(TRASH / name))
        elif self.path in ("/start", "/replay"):
            if bus.busy:
                return self.send(409)
            problem = str(body.get("problem", "")).strip()[:2000]  # the same cap as the canvas's input box
            name = str(body.get("dir", ""))  # the home page replays the run it names; the canvas's Replay names none
            if not name:
                recording = last_good_run()
            elif RUN.fullmatch(name) and finished(OUT / name / "events.jsonl"):
                recording = OUT / name / "events.jsonl"
            else:
                return self.send(404)
            if self.path == "/start" and not problem:
                return self.send(400)
            if self.path == "/start":  # the canvas names a provider only when the visitor picked one in the settings
                target, args = live, (problem, FAKE, str(body.get("provider") or "claude"), key, body.get("model"))
            elif recording:
                target, args = replay, (recording,)
            else:  # nothing recorded yet: the canned run is the fallback
                target, args = live, (crew.SAMPLE["_problem"], True)
            bus.busy = True
            threading.Thread(target=target, args=args, daemon=True).start()
        else:
            return self.send(404)
        self.send(200, b"{}")


if __name__ == "__main__":
    if not FAKE:
        import anthropic  # noqa: F401  the SDK takes 2 to 3 seconds to load: pay that now, not in the first agent's turn
    print(f"Crew canvas on http://127.0.0.1:{PORT}  ({'offline rehearsal' if FAKE else 'live, model ' + crew.MODEL})")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
