#!/usr/bin/env python3
"""Yerel geliştirme sunucusu:  python dev_server.py  ->  http://localhost:8000

Vercel'deki ile aynı kodu (src/http_api.py) çalıştırır. Bağımlılık yok.
Yalnızca index.html ve katalog servis edilir; .env asla dışarı verilmez.
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from eval import load_env  # noqa: E402  (.env okuyucuyu tekrar yazmamak için)

load_env(ROOT / ".env")
import http_api  # noqa: E402

STATIC = {"/": ("index.html", "text/html; charset=utf-8"),
          "/index.html": ("index.html", "text/html; charset=utf-8"),
          "/src/catalog.json": ("src/catalog.json", "application/json; charset=utf-8")}


class Dev(BaseHTTPRequestHandler):
    def _send(self, status, body: bytes, ctype):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path not in STATIC:
            return self._send(404, b"not found", "text/plain")
        name, ctype = STATIC[path]
        self._send(200, (ROOT / name).read_bytes(), ctype)

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b"not found", "text/plain")
        length = int(self.headers.get("content-length") or 0)
        status, payload = http_api.handle(self.rfile.read(min(length, http_api.MAX_BODY + 1)))
        self._send(status, json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                   "application/json; charset=utf-8")


if __name__ == "__main__":
    print("Dizi Kalıp -> http://localhost:8000  (durdurmak için Ctrl+C)")
    ThreadingHTTPServer(("127.0.0.1", 8000), Dev).serve_forever()
