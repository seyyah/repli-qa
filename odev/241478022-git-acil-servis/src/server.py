#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repli-qa | 241478022-git-acil-servis
Git-112 Acil Repo Kurtarma Hattı — bağımlılıksız (stdlib-only) yerel sunucu.

Uç noktalar:
    GET  /                  -> src/static/index.html
    GET  /static/...        -> src/static/ altındaki statik dosyalar
    GET  /assets/...         -> klip videoları / posterler / transkriptler (Range destekli)
    GET  /api/catalog       -> catalog/clips.json (UI'nin kendi kendini kurması için)
    POST /api/route         -> {"query": "..."} -> router.route(query) JSON sonucu

Kullanım:
    python3 src/server.py            # http://localhost:8000
    PORT=8080 python3 src/server.py
"""

import json
import mimetypes
import os
import sys
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog  # noqa: E402
from router import route  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "src" / "static"


class Handler(BaseHTTPRequestHandler):
    server_version = "repli-qa-git112/1.0"

    def log_message(self, fmt, *args):
        sys.stderr.write(f"[server] {self.address_string()} - {fmt % args}\n")

    # -- yardımcılar -----------------------------------------------------
    def _send_bytes(self, data: bytes, content_type: str, status: int = 200,
                     extra_headers: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra_headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def _send_json(self, obj: dict, status: int = 200) -> None:
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self._send_bytes(data, "application/json; charset=utf-8", status)

    def _send_file(self, path: Path) -> None:
        if not path.is_file():
            self._send_json({"error": f"Bulunamadı: {path.name}"}, status=404)
            return
        ctype, _ = mimetypes.guess_type(str(path))
        ctype = ctype or "application/octet-stream"
        data = path.read_bytes()
        size = len(data)

        range_header = self.headers.get("Range")
        if range_header and range_header.startswith("bytes="):
            try:
                rng = range_header.split("=", 1)[1]
                start_s, _, end_s = rng.partition("-")
                start = int(start_s) if start_s else 0
                end = int(end_s) if end_s else size - 1
                end = min(end, size - 1)
                if start > end or start < 0:
                    raise ValueError
            except ValueError:
                self._send_bytes(b"", ctype, status=416)
                return
            chunk = data[start:end + 1]
            self._send_bytes(
                chunk, ctype, status=206,
                extra_headers={
                    "Content-Range": f"bytes {start}-{end}/{size}",
                    "Accept-Ranges": "bytes",
                },
            )
            return

        self._send_bytes(data, ctype, extra_headers={"Accept-Ranges": "bytes"})

    # -- yönlendirme -------------------------------------------------------
    def do_GET(self):  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = urllib.parse.unquote(parsed.path)

        if path == "/" or path == "":
            self._send_file(STATIC_DIR / "index.html")
        elif path == "/api/catalog":
            self._send_json(catalog.as_dict())
        elif path.startswith("/assets/"):
            self._send_file(ROOT / path.lstrip("/"))
        elif path.startswith("/static/"):
            self._send_file(STATIC_DIR / path[len("/static/"):])
        else:
            self._send_json({"error": "Bilinmeyen yol."}, status=404)

    def do_HEAD(self):  # noqa: N802
        self.do_GET()

    def do_POST(self):  # noqa: N802
        if self.path != "/api/route":
            self._send_json({"error": "Bilinmeyen uç nokta."}, status=404)
            return
        length = int(self.headers.get("Content-Length", 0) or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8") or "{}")
        except (json.JSONDecodeError, UnicodeDecodeError):
            payload = {}
        query = str(payload.get("query", ""))
        result = route(query)
        self._send_json(result)


def main() -> int:
    port = int(os.environ.get("PORT", 8000))
    httpd = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Git-112 Acil Repo Kurtarma Hattı · http://127.0.0.1:{port}/")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
