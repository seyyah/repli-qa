#!/usr/bin/env python3
"""git-112 yerel sunucu: statik arayüz + /api/ask JSON uç noktası.

Çalıştır: python src/server.py   ->  http://localhost:8112
"""
import json
import sys
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import ROOT, Router  # noqa: E402

ROUTER = Router()


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self.send_response(302)
            self.send_header("Location", "/web/index.html")
            self.end_headers()
            return
        if url.path == "/api/ask":
            q = parse_qs(url.query).get("q", [""])[0][:500]
            body = json.dumps(ROUTER.route(q), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if url.path == "/api/info":
            body = json.dumps({"llm": getattr(ROUTER.llm, "model", None)}).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
            return
        if url.path.startswith("/.env"):
            self.send_error(404)
            return
        super().do_GET()

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8112
    print(f"git-112 hazır: http://localhost:{port}  (LLM: {getattr(ROUTER.llm, 'model', 'kapalı')})")
    ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT))).serve_forever()
