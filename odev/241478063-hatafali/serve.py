#!/usr/bin/env python3
"""Yerel demo sunucusu: python odev/241478063-hatafali/serve.py  ->  http://127.0.0.1:8000"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router  # noqa: E402

FILES = {
    "/": (ROOT / "web" / "index.html", "text/html; charset=utf-8"),
    "/index.html": (ROOT / "web" / "index.html", "text/html; charset=utf-8"),
    "/clips.json": (ROOT / "src" / "clips.json", "application/json; charset=utf-8"),
}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        entry = FILES.get(self.path.split("?")[0])
        if not entry:
            return self._send(404, b"not found", "text/plain")
        self._send(200, entry[0].read_bytes(), entry[1])

    def do_POST(self):
        if self.path != "/route":
            return self._send(404, b"not found", "text/plain")
        try:
            length = min(int(self.headers.get("Content-Length", 0)), 20000)
            query = str(json.loads(self.rfile.read(length) or b"{}").get("query", ""))
        except Exception:
            query = ""
        body = json.dumps(router.route(query), ensure_ascii=False).encode("utf-8")
        self._send(200, body, "application/json; charset=utf-8")

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    print("Hata Falı çalışıyor: http://127.0.0.1:8000  (durdurmak için Ctrl+C)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
