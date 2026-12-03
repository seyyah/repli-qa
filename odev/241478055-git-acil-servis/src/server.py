#!/usr/bin/env python3
"""Yerel demo sunucusu: python src/server.py  ->  http://localhost:8000
GET: yalnızca index.html, src/catalog.json ve klipler/* (.env asla servis edilmez). POST /api/route: SPEC §3 JSON."""
import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import router

ROOT = router.ROOT
CLIP_DIR = (ROOT / "klipler").resolve()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body: bytes, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/index.html"):
            file = ROOT / "index.html"
        elif path == "/src/catalog.json":
            file = ROOT / "src" / "catalog.json"
        else:
            file = (ROOT / path.lstrip("/")).resolve()
            if file.parent != CLIP_DIR or not file.is_file():  # dizin dışına çıkmayı ve .env'i engeller
                return self._send(404, b"not found", "text/plain")
        ctype = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        self._send(200, file.read_bytes(), ctype + ("; charset=utf-8" if ctype.startswith(("text", "application/json")) else ""))

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 4096)
            query = str(json.loads(self.rfile.read(length) or b"{}").get("query", ""))[:500]
        except (ValueError, AttributeError):
            query = ""
        self._send(200, json.dumps(router.route(query), ensure_ascii=False).encode(), "application/json; charset=utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu (cp1252) Türkçe karakterde çökmesin
    port = int(os.environ.get("PORT", 8000))
    llm = "açık (" + os.environ.get("OPENROUTER_MODEL", "?") + ")" if router.default_llm() else "kapalı (yalnızca kural)"
    print(f"Git Acil Servis -> http://localhost:{port}  ·  LLM katmanı: {llm}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
