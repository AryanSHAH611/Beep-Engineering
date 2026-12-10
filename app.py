"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Standard library only.

Run: python app.py   (PORT env var, default 8000)
Extra params: fresher=false returns every post, not only fresher ones.
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

from jobfeed.feed import load, search

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "jobs.json")
JOBS = load(DATA)


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path.rstrip("/") != "/jobs":
            return self._send(404, {"error": "not found"})
        qs = parse_qs(url.query)
        first = lambda k: (qs.get(k) or [None])[0]
        fresher = (first("fresher") or "true").lower() not in ("false", "0", "no")
        results = search(JOBS, city=first("city"), role_contains=first("q"), fresher_only=fresher)
        self._send(200, results)

    def log_message(self, *a):
        pass


def make_server(port=0):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print(f"Serving on http://0.0.0.0:{port}/jobs")
    make_server(port).serve_forever()
