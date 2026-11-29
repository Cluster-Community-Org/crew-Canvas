"""The hosted copy's totals on Vercel (it lands at api/stats.py): GET /api/stats adds up every visitor's finished runs
for the stats page (/stats). Everything it does is crew.totals."""
import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # the crew sits one folder up from api/
import crew  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            code, out = 200, {**crew.totals(), "inr_per_usd": crew.INR_PER_USD}
        except KeyError:  # no BLOB_READ_WRITE_TOKEN: the store is not connected yet
            code, out = 503, {"error": "off"}
        except (OSError, ValueError) as e:
            code, out = 502, {"error": str(e)[:200]}
        body = json.dumps(out).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        # the edge answers everyone watching for 20 seconds, so a room of open stats pages costs one listing per 20 seconds
        self.send_header("Cache-Control", "public, s-maxage=20" if code == 200 else "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
