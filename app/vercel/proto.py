"""The hosted copy's prototype on Vercel (it lands at api/proto.py): GET /proto?<payload> returns the clickable app the QR code points at.
The address carries the whole app, so nothing is stored; everything it does is proto.serve, which server.py serves the same way on a laptop."""
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the crew sits one folder up from api/
import proto  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        code, page = proto.serve(self.path.partition("?")[2])
        body = page.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        # the page is a pure function of its address, so the edge can answer the rest of the room after the first scan (a deploy clears it)
        self.send_header("Cache-Control", "public, max-age=300, s-maxage=86400" if code == 200 else "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
