#!/usr/bin/env python3
"""Yerel demo sunucusu (yalnız standart kütüphane).

    python src/server.py            → http://127.0.0.1:8000

API anahtarı yalnızca bu süreçte kalır; tarayıcıya gönderilmez.
POST /api/route  {"query": "..."} → {"decision": <SPEC §3 sözleşmesi>, "clip": {...}, "llm_enabled": bool}
"""

from __future__ import annotations

import json
import os
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import ROOT, build_default_router  # noqa: E402

ROUTER = build_default_router()
STATIC = {"/": ("index.html", "text/html; charset=utf-8"), "/catalog.json": ("catalog.json", "application/json")}
CLIP_RE = re.compile(r"^/klipler/([A-Z0-9_]+)\.(mp4|txt)$")  # path traversal'a kapalı beyaz liste
MAX_QUERY = 500


def clip_meta(clip_id: str) -> dict:
    c = ROUTER.clips[clip_id]
    return {"id": clip_id, "title": c["title"], "transcript": c["transcript"], "src": f"klipler/{clip_id}.mp4"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store" if ctype.startswith("application/json") else "max-age=300")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj: dict):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in STATIC:
            name, ctype = STATIC[path]
            return self._send(200, (ROOT / name).read_bytes(), ctype)
        m = CLIP_RE.match(path)
        if m and (ROOT / "klipler" / f"{m[1]}.{m[2]}").exists():
            ctype = "video/mp4" if m[2] == "mp4" else "text/plain; charset=utf-8"
            return self._send(200, (ROOT / "klipler" / f"{m[1]}.{m[2]}").read_bytes(), ctype)
        if path == "/api/config":
            return self._json(200, {"llm_enabled": ROUTER.llm is not None, "loop_clip": clip_meta(ROUTER.loop_clip)})
        self._json(404, {"error": "bulunamadı"})

    def do_POST(self):
        if self.path != "/api/route":
            return self._json(404, {"error": "bulunamadı"})
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 10_000)
            query = str(json.loads(self.rfile.read(length) or b"{}").get("query", ""))[:MAX_QUERY]
        except (ValueError, AttributeError):
            return self._json(400, {"error": "geçersiz JSON"})
        decision = ROUTER.route(query)
        self._json(200, {"decision": decision, "clip": clip_meta(decision["clip_id"]), "llm_enabled": ROUTER.llm is not None})

    def log_message(self, fmt, *args):
        if "/api/route" in (args[0] if args else ""):
            sys.stderr.write("%s\n" % (fmt % args))


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # Windows konsolu (cp1254) Türkçe/oklu çıktıda çökmesin
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    port = int(os.environ.get("PORT", "8000"))
    mode = "kural + LLM (" + os.environ.get("OPENROUTER_MODEL", "?") + ")" if ROUTER.llm else "yalnız kural katmanı (LLM anahtarı yok)"
    print(f"Git Acil Servis → http://127.0.0.1:{port}  ·  mod: {mode}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
