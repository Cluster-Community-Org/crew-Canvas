"""The hosted copy's one endpoint on Vercel (it lands at api/run.py): play the next slice of a run and stream its events
back, one JSON object per line. Everything it does is crew.serve_slice; server.py serves the same thing on a laptop."""
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the crew sits one folder up from api/
import crew  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(size) or b"{}") if size <= 400_000 else None
        except ValueError:
            body = None
        if not isinstance(body, dict):
            self.send_response(400)
            self.end_headers()
            return
        self.send_response(200)  # no Content-Length: the events go out as they happen
        self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

        def write(ev):
            self.wfile.write((json.dumps(ev, ensure_ascii=False) + "\n").encode())
            self.wfile.flush()

        try:  # the visitor's key arrives in a header, is used for this request, and is written nowhere
            crew.serve_slice(body, self.headers.get("X-Api-Key") or None, write)
        except OSError:  # the browser left mid-slice
            pass
