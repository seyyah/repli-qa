#!/usr/bin/env python3
"""Yerel sunucu: arayüz, klipler ve /api/route. API anahtarı tarayıcıya hiç gitmez."""
import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import llm  # noqa: E402
from router import CATALOG, route  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TYPES = {".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8",
         ".mp4": "video/mp4", ".jpg": "image/jpeg"}
# Yalnızca bu dosyalar sunulur; yol birleştirme yapılmadığı için dizin dışına çıkılamaz.
FILES = {"/" + p.name: p for p in (ROOT / "web").iterdir()} | {"/klipler/" + p.name: p for p in (ROOT / "klipler").iterdir()}
FILES["/"] = FILES.get("/index.html")


def make_server(port, client):
    class Handler(BaseHTTPRequestHandler):
        def reply(self, code, body, ctype="application/json; charset=utf-8", extra=()):
            self.send_response(code)
            for k, v in (("Content-Type", ctype), ("Content-Length", len(body)), ("X-Content-Type-Options", "nosniff"), *extra):
                self.send_header(k, str(v))
            self.end_headers()
            try:
                self.wfile.write(body)
            except ConnectionError:
                pass  # tarayıcı klip değiştirirken indirmeyi yarıda bırakabilir

        def json(self, code, data):
            self.reply(code, json.dumps(data, ensure_ascii=False).encode())

        def do_GET(self):
            path = self.path.split("?")[0]
            if path == "/api/catalog":
                return self.json(200, {**CATALOG, "llm": client is not None})
            f = FILES.get(path)
            if f is None or f.suffix not in TYPES:
                return self.json(404, {"error": "bulunamadı"})
            data, ctype = f.read_bytes(), TYPES[f.suffix]
            m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
            if m and int(m[1]) < len(data):
                a, b = int(m[1]), min(int(m[2] or len(data)), len(data) - 1)
                return self.reply(206, data[a:b + 1], ctype, [("Content-Range", f"bytes {a}-{b}/{len(data)}"), ("Accept-Ranges", "bytes")])
            self.reply(200, data, ctype, [("Accept-Ranges", "bytes")])

        def do_POST(self):
            if self.path != "/api/route":
                return self.json(404, {"error": "bulunamadı"})
            try:
                size = int(self.headers.get("Content-Length", 0))
                query = json.loads(self.rfile.read(size))["query"] if 0 < size <= 10_000 else None
            except (ValueError, KeyError, TypeError):
                query = None
            if not isinstance(query, str):
                return self.json(400, {"error": 'Beklenen gövde: {"query": "metin"}'})
            self.json(200, route(query, client))

        def log_message(self, *a):
            pass  # kullanıcı soruları günlüğe yazılmaz

    return ThreadingHTTPServer(("127.0.0.1", port), Handler)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ask = llm.from_env()
    srv = make_server(int(os.environ.get("PORT", 8000)), ask)
    print(f"Ses Acil Servisi: http://localhost:{srv.server_port}  (model katmanı {'açık' if ask else 'kapalı, yalnızca kurallar'})", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
