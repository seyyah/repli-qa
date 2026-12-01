"""Yerel sunucu: arayüzü ve klipleri servis eder, POST /api/route ile router'ı çağırır.

python src/server.py [--rules]   →  http://127.0.0.1:8765
Yalnızca izin listesindeki dosyalar servis edilir (.env asla tarayıcıya gitmez).
"""

from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from llm import build_router, load_env

ROOT = Path(__file__).resolve().parent.parent
STATIC = {"/": "index.html", "/index.html": "index.html", "/clips/catalog.json": "clips/catalog.json"}
CLIP_PATH = re.compile(r"^/clips/[A-Z0-9_]+\.mp4$")
TYPES = {".html": "text/html; charset=utf-8", ".json": "application/json; charset=utf-8", ".mp4": "video/mp4"}

ROUTER = build_router("rules" if "--rules" in sys.argv else "hybrid")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # sade konsol: sadece API çağrıları
        if self.path.startswith("/api"):
            sys.stderr.write("%s\n" % (fmt % args))

    def _send(self, code: int, body: bytes, ctype: str, extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            info = {"llm": ROUTER.llm is not None, "model": ROUTER.model_name or None}
            return self._send(200, json.dumps(info).encode(), TYPES[".json"])
        rel = STATIC.get(path) or (path.lstrip("/") if CLIP_PATH.match(path) else None)
        file = ROOT / rel if rel else None
        if not file or not file.is_file():
            return self._send(404, b"not found", "text/plain")
        data = file.read_bytes()
        rng = self.headers.get("Range")
        if rng and file.suffix == ".mp4":  # Safari/Chrome video sarma için Range desteği
            m = re.match(r"bytes=(\d*)-(\d*)", rng)
            start = int(m.group(1) or 0)
            end = int(m.group(2)) if m.group(2) else len(data) - 1
            chunk = data[start:end + 1]
            self.send_response(206)
            self.send_header("Content-Type", TYPES[".mp4"])
            self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Length", str(len(chunk)))
            self.end_headers()
            return self.wfile.write(chunk)
        self._send(200, data, TYPES.get(file.suffix, "application/octet-stream"), {"Accept-Ranges": "bytes"})

    do_HEAD = do_GET

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 20_000)
            query = json.loads(self.rfile.read(length) or b"{}").get("query", "")
        except (ValueError, AttributeError):
            query = ""
        result = ROUTER.route(query if isinstance(query, str) else "")
        self._send(200, json.dumps(result, ensure_ascii=False).encode("utf-8"), TYPES[".json"])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # Windows konsolu (cp1254) '→' yazamıyor
    port =int(load_env().get("PORT", "8765"))
    mode = f"hibrit ({ROUTER.model_name})" if ROUTER.llm else "yalnız kural (LLM kapalı)"
    print(f"Git Acil Servis → http://127.0.0.1:{port}   [{mode}]")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
