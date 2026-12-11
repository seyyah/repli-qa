"""Yerel HTTP sunucusu: index.html, /api/catalog ve /api/route uç noktalarını sunar."""
from __future__ import annotations

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from router import decide, load_catalog

ROOT = Path(__file__).resolve().parents[1]


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _send_json(self, status: int, payload: object) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/route":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 0 or size > 8192:
                self.send_error(413)
                return
            payload = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(payload, dict):
                self.send_error(400, "Geçersiz JSON")
                return
            raw_query = payload.get("query")
            query = "" if raw_query is None else str(raw_query)
            self._send_json(200, decide(query))
        except (ValueError, json.JSONDecodeError):
            self.send_error(400, "Geçersiz JSON")

    def do_GET(self) -> None:
        req_path = urlparse(self.path).path
        if any(part.startswith(".") for part in req_path.split("/") if part):
            self.send_error(403)
            return
        if req_path == "/api/catalog":
            self._send_json(200, load_catalog())
            return
        super().do_GET()


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    print(f"Temel İlk Yardım Rehberi: http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
