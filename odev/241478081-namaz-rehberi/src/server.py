#!/usr/bin/env python3
"""Küçük yerel sunucu: arayüzü sunar ve /api/route ile yönlendiriciyi çağırır.

    python3 src/server.py          -> http://localhost:8000
"""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm import load_env  # noqa: E402
from router import ROOT, Router  # noqa: E402

STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/clips.json": ("clips.json", "application/json; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    router: Router

    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in STATIC:
            name, ctype = STATIC[path]
            return self._send(200, (ROOT / name).read_bytes(), ctype)
        if path == "/api/status":
            body = json.dumps({"llm": self.router.use_llm}).encode()
            return self._send(200, body, "application/json")
        self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 4000)
            query = json.loads(self.rfile.read(length) or b"{}").get("query", "")
        except (ValueError, AttributeError):
            query = ""
        result = self.router.route(str(query)[:500])
        self._send(200, json.dumps(result, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def log_message(self, fmt, *args):
        pass


def main() -> None:
    load_env()
    key = os.environ.get("OPENROUTER_API_KEY", "")
    use_llm = bool(key) and not key.startswith("your_")
    Handler.router = Router(use_llm=use_llm)
    port = int(os.environ.get("PORT", "8000"))
    print(f"Minik Namaz Rehberi -> http://localhost:{port}  (LLM katmanı: {'açık' if use_llm else 'kapalı, sadece kurallar'})")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
