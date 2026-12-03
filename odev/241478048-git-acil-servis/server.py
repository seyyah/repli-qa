#!/usr/bin/env python3
"""Git Acil Servis yerel sunucusu: arayüzü sunar, POST /api/route ile router'ı çağırır.

Kullanım:  py server.py [--port 8000] [--offline]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router  # noqa: E402

# Yalnızca bu yollar dışarı açılır; .env, src/, tests/ vb. asla sunulmaz.
PUBLIC_PREFIXES = ("/index.html", "/web/", "/media/", "/clips.json")
MAX_BODY = 4096


class Handler(SimpleHTTPRequestHandler):
    llm = None

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, fmt, *args):  # sade log
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def _json(self, code: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _static_path(self) -> str | None:
        """İzinli statik yol ya da None (.env, src/, ../ vb. engellenir)."""
        path = self.path.split("?", 1)[0]
        if path == "/":
            self.path = path = "/index.html"
        if ".." in path or "/." in path or not path.startswith(PUBLIC_PREFIXES):
            return None
        return path

    def do_GET(self):
        if self.path.split("?", 1)[0] == "/api/health":
            return self._json(200, {"ok": True, "llm": bool(self.llm), "model": getattr(self.llm, "model", None)})
        path = self._static_path()
        if path is None:
            return self.send_error(404)
        if path.startswith("/media/") and self.headers.get("Range"):
            return self._send_range(ROOT / path.lstrip("/"))
        return super().do_GET()

    def do_HEAD(self):
        if self._static_path() is None:
            return self.send_error(404)
        return super().do_HEAD()

    def _send_range(self, file: Path):
        """Video sarma / döngü için HTTP 206 (tek aralık) desteği."""
        if not file.is_file():
            return self.send_error(404)
        size = file.stat().st_size
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers["Range"].strip())
        if not m or (not m.group(1) and not m.group(2)):
            return self.send_error(416)
        if m.group(1):
            start = int(m.group(1))
            end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
        else:  # bytes=-N (son N bayt)
            start, end = max(0, size - int(m.group(2))), size - 1
        if start > end or start >= size:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{size}")
            self.end_headers()
            return
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(file)))
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        if self.command == "HEAD":
            return
        with file.open("rb") as f:
            f.seek(start)
            remaining = end - start + 1
            while remaining > 0:
                chunk = f.read(min(64 * 1024, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def do_POST(self):
        if self.path != "/api/route":
            return self.send_error(404)
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            return self._json(413, {"error": "istek çok büyük"})
        try:
            data = json.loads(self.rfile.read(length) or b"{}")
            query = data.get("query", "") if isinstance(data, dict) else ""
        except (json.JSONDecodeError, UnicodeDecodeError):
            return self._json(400, {"error": "geçersiz JSON"})
        decision = router.route(query, llm=self.llm)
        self.log_message("route %s via %s in %sms", decision["clip_id"], decision["layer"], decision["latency_ms"])
        return self._json(200, decision)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--offline", action="store_true", help="LLM katmanını kapat (yalnızca guard + kural)")
    args = ap.parse_args()

    router.load_dotenv()
    Handler.llm = None if args.offline else router.client_from_env()
    mode = f"LLM: {Handler.llm.model}" if Handler.llm else "çevrimdışı (guard + kural)"
    print(f"Git Acil Servis → http://localhost:{args.port}  [{mode}]")
    ThreadingHTTPServer(("127.0.0.1", args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
