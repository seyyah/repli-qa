#!/usr/bin/env python3
"""Kod Morgu yerel sunucusu (yalnızca standart kütüphane).

  python3 src/server.py            → http://localhost:8000

GET  /                 arayüz (index.html)
GET  /clips.json       klip kataloğu
GET  /klipler/...      videolar ve transkriptler
GET  /api/health       çalışma modu (rules / auto) ve model
POST /api/route        {"query": "..."} → SPEC §3 JSON + server_ms
"""

import json
import os
import sys
import time
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import ROOT, Router  # noqa: E402

ROUTER = Router.from_env()
ALLOWED_PREFIXES = ("/index.html", "/clips.json", "/klipler/", "/favicon")
MAX_BODY = 4096


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):  # sade log
        sys.stderr.write("  %s\n" % (fmt % args))

    def _json(self, code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            return self._json(200, {"mode": ROUTER.mode, "llm": ROUTER.llm is not None, "model": ROUTER.model_name})
        if path == "/":
            self.path = "/index.html"
            path = "/index.html"
        # .env, src/, tests/ gibi dosyalar asla sunulmaz
        if ".." in path or not path.startswith(ALLOWED_PREFIXES):
            return self._json(404, {"error": "bulunamadı"})
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/route":
            return self._json(404, {"error": "bulunamadı"})
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self._json(413, {"error": "soru çok uzun"})
        t0 = time.perf_counter()
        try:
            query = json.loads(self.rfile.read(length) or b"{}").get("query", "")
        except (json.JSONDecodeError, AttributeError):
            query = ""
        result = ROUTER.route(str(query)[:1000])
        result["server_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        return self._json(200, result)


def main():
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, directory=str(ROOT)))
    mode = f"LLM açık ({ROUTER.model_name})" if ROUTER.llm else "yalnızca kurallar (.env'de OPENROUTER_API_KEY yok)"
    print(f"Kod Morgu açık: http://localhost:{port}   ·   mod: {mode}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nMorg kapatıldı.")


if __name__ == "__main__":
    main()
