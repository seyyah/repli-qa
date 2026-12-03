#!/usr/bin/env python3
"""Git Acil Servis 112 — Yerel Web & API Sunucusu (Sifir Harici Bagimlilik)."""

from __future__ import annotations

import json
import os
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import BASE_DIR, load_catalog
from src.router import load_local_env, route


class RepliQAHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def _send_json(self, data: dict, status: int = HTTPStatus.OK) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json(
                {
                    "status": "ok",
                    "project": "241478031-git-acil-servis",
                    "llm_configured": bool(os.environ.get("OPENROUTER_API_KEY", "").strip()),
                    "model": os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct"),
                }
            )
            return
        if parsed.path == "/api/catalog":
            self._send_json(load_catalog())
            return
        super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != "/api/route":
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(min(length, 16_384)).decode("utf-8")
            payload = json.loads(body) if body else {}
        except Exception:
            self._send_json({"error": "Gecersiz JSON istegi"}, status=HTTPStatus.BAD_REQUEST)
            return

        query = str(payload.get("query", ""))
        use_llm = bool(payload.get("use_llm", True))
        model = payload.get("model") or None
        decision = route(query, use_llm=use_llm, model=model)
        self._send_json(decision)

    def log_message(self, format: str, *args):
        sys.stderr.write(f"[server] {self.address_string()} - {format % args}\n")


def main():
    load_local_env()
    port = int(os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer(("127.0.0.1", port), RepliQAHandler)
    print(f"Git Acil Servis 112 hazir -> http://127.0.0.1:{port}/")
    print("Durdurmak icin Ctrl+C basin.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatildi.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
