#!/usr/bin/env python3
"""Bağımlılıksız yerel sunucu: web/index.html + /api/route.

Kullanım:
  python src/server.py          → http://127.0.0.1:8000
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import ROOT, clip_details, get_catalog, load_env, route  # noqa: E402

SRC = Path(__file__).resolve().parent
WEB = (ROOT / "web").resolve()
MEDIA = (ROOT / "media").resolve()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str) -> None:
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict) -> None:
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def _static(self, base: Path, rel: str) -> None:
        path = (base / rel).resolve()
        if base not in path.parents or not path.is_file():  # dizin dışına çıkmayı engelle
            self._json(404, {"error": "bulunamadı"})
            return
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if ctype.startswith("text/"):
            ctype += "; charset=utf-8"
        self._send(200, path.read_bytes(), ctype)

    def do_GET(self) -> None:  # noqa: N802
        p = unquote(self.path.split("?", 1)[0])
        if p in ("/", "/index.html"):
            self._static(WEB, "index.html")
        elif p == "/api/scenarios":
            self._static(SRC, "scenarios.json")
        elif p.startswith("/api/clip/"):
            clip_id = p[len("/api/clip/"):]
            if clip_id in get_catalog().by_id:
                self._json(200, clip_details(clip_id))
            else:
                self._json(404, {"error": "bulunamadı"})
        elif p.startswith("/media/"):
            self._static(MEDIA, p[len("/media/"):])
        else:
            self._static(WEB, p.lstrip("/"))

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/route":
            self._json(404, {"error": "bulunamadı"})
            return
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 10_000)
            data = json.loads(self.rfile.read(length) or b"{}")
            query = str(data.get("query", ""))
        except (ValueError, json.JSONDecodeError):
            self._json(400, {"error": "geçersiz istek"})
            return
        out = route(query)
        self._json(200, {"result": out, "clip": clip_details(out["clip_id"])})

    def log_message(self, fmt: str, *args) -> None:  # sorgular (sağlık verisi) loglanmaz
        if "POST" not in (args[0] if args else ""):
            super().log_message(fmt, *args)


def main() -> None:
    load_env()
    port = int(os.environ.get("PORT", "8000"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"İlk Yardım Klip Rehberi: http://127.0.0.1:{port}  (durdurmak için Ctrl+C)")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
