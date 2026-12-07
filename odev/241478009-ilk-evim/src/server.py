#!/usr/bin/env python3
"""Bağımlılıksız web sunucusu: arayüz + klipler + /api/route.

  python3 src/server.py   ->  http://localhost:8000
"""

import json
import mimetypes
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import CATALOG, llm_from_env, route  # noqa: E402
from settings import ROOT, load_env  # noqa: E402

STATIC_DIRS = {"web", "klipler"}
LLM = None


def public_catalog() -> dict:
    clips = [{k: c[k] for k in ("id", "title", "category", "critical", "transcript")} for c in CATALOG["clips"]]
    for c in clips:
        c["video"] = f"klipler/{c['id']}.mp4"
    return {"domain": CATALOG["domain"], "wait_loop": CATALOG["wait_loop"], "clips": clips,
            "llm": LLM.name if LLM else None}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _json(self, code: int, obj):
        self._send(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            path = "/web/index.html"
        if path == "/api/catalog":
            return self._json(200, public_catalog())
        rel = Path(path.lstrip("/"))
        target = (ROOT / rel).resolve()
        if rel.parts[:1] and rel.parts[0] in STATIC_DIRS and target.is_relative_to(ROOT) and target.is_file():
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            return self._send(200, target.read_bytes(), ctype)
        self._send(404, b"not found", "text/plain")

    def do_HEAD(self):  # arayüz bekleme döngüsü videosu var mı diye yoklar
        rel = Path(self.path.split("?", 1)[0].lstrip("/"))
        target = (ROOT / rel).resolve()
        ok = rel.parts[:1] and rel.parts[0] in STATIC_DIRS and target.is_relative_to(ROOT) and target.is_file()
        self.send_response(200 if ok else 404)
        self.end_headers()

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 4096)
            query = str(json.loads(self.rfile.read(length) or b"{}").get("query", ""))[:500]
        except (ValueError, json.JSONDecodeError):
            return self._json(400, {"error": "geçersiz JSON"})
        self._json(200, route(query, llm=LLM))

    def log_message(self, fmt, *args):
        if "/api/route" in (args[0] if args else ""):
            sys.stderr.write("%s\n" % (fmt % args))


def main():
    global LLM
    load_env()
    LLM = llm_from_env()
    port = int(os.environ.get("PORT", 8000))
    print(f"İlk Evim → http://localhost:{port}  (LLM: {LLM.name if LLM else 'kapalı, yalnızca kural katmanı'})")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
