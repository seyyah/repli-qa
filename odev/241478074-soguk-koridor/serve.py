#!/usr/bin/env python3
"""Yerel sunucu: arayüzü, klipleri ve /api/route uç noktasını sunar (yalnız stdlib).

  python3 serve.py          → http://127.0.0.1:8000
"""

import json
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from llm import client_from_env, load_env  # noqa: E402
from router import Router  # noqa: E402

load_env(ROOT / ".env")
LLM = client_from_env()
ROUTER = Router(llm=LLM)
SERVED = {"index.html", "catalog.json"}  # kök dizinden yalnız bunlar; .env asla


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0].lstrip("/") or "index.html"
        if path == "api/status":
            return self._json(200, {"llm": bool(LLM), "model": getattr(LLM, "model", None)})
        if path in SERVED or path.startswith("klipler/"):
            self.path = "/" + path
            return super().do_GET()
        self.send_error(404)

    def do_POST(self):
        if self.path != "/api/route":
            return self.send_error(404)
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 4096)
            query = json.loads(self.rfile.read(length) or b"{}").get("query", "")
        except (ValueError, AttributeError):
            return self._json(400, {"error": "Geçersiz JSON"})
        result = ROUTER.route(str(query))
        print(f"[route] {result['layer']:>8} {result['clip_id']:<16} {result['latency_ms']:>8.2f} ms  {str(query)[:60]!r}")
        self._json(200, result)

    def log_message(self, fmt, *args):  # statik dosya loglarını sustur
        pass


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    mode = f"kural + LLM ({LLM.model})" if LLM else "yalnız kural (OPENROUTER_API_KEY yok)"
    print(f"Soğuk Koridor → http://127.0.0.1:{port}  · mod: {mode}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
