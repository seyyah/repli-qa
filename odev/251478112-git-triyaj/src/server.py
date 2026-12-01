"""Local server: serves the UI, the clips and the routing API (stdlib only).

    python -m src.server        # http://localhost:8000
"""

from __future__ import annotations

import json
import re
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlsplit

from src.catalog import ROOT, read_transcript
from src.config import get_settings
from src.limits import RateLimiter
from src.router import Router, make_router

INDEX = ROOT / "web" / "index.html"
CLIPS = ROOT / "clips"
MAX_BODY = 20 * 1024
CLIP_NAME = re.compile(r"^[A-Za-z0-9_]+\.(mp4|txt|jpg)$")
TYPES = {"mp4": "video/mp4", "txt": "text/plain; charset=utf-8", "jpg": "image/jpeg"}
RANGE = re.compile(r"^bytes=(\d*)-(\d*)$")


def make_handler(router: Router, limiter: RateLimiter | None = None):
    limiter = limiter or RateLimiter(0)
    catalog_payload = [
        {
            "id": c.id, "category": c.category, "kind": c.kind, "title": c.title,
            "description": c.description, "transcript": read_transcript(c),
            "video": "/" + c.video, "poster": "/" + c.poster,
        }
        for c in router.catalog.values()
    ]

    class Handler(BaseHTTPRequestHandler):
        server_version = "GitTriyaj/1.0"
        timeout = 10  # seconds; a stalled client must not hold a handler thread forever

        def log_message(self, fmt, *args):  # keep the console quiet
            pass

        # -- helpers ------------------------------------------------------
        def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store" if ctype.startswith("application/json") else "max-age=300")
            for k, v in (extra or {}).items():
                self.send_header(k, v)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)

        def _json(self, status: int, obj) -> None:
            self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

        def _error(self, status: int, message: str) -> None:
            self._json(status, {"error": message})

        # -- routes -------------------------------------------------------
        def do_GET(self):  # noqa: N802
            path = unquote(urlsplit(self.path).path)
            if path in ("/", "/index.html"):
                return self._send(200, INDEX.read_bytes(), "text/html; charset=utf-8")
            if path == "/api/catalog":
                return self._json(200, catalog_payload)
            if path == "/api/health":
                budget = getattr(router.llm, "remaining", None)
                return self._json(200, {"llm": router.llm is not None, "model": router.model,
                                        "timeout_ms": int(router.timeout_s * 1000),
                                        "llm_budget_left": budget() if budget else None})
            if path == "/favicon.ico":
                return self._send(204, b"", "image/x-icon")
            if path.startswith("/clips/"):
                return self._clip(path[len("/clips/"):])
            return self._error(404, "bulunamadı")

        do_HEAD = do_GET

        def do_POST(self):  # noqa: N802
            if urlsplit(self.path).path != "/api/route":
                return self._error(404, "bulunamadı")
            if not limiter.allow(self._client_ip()):
                self.close_connection = True
                return self._json(429, {"error": "çok fazla istek; bir dakika sonra tekrar dene"})
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                length = -1
            if length < 0:
                return self._error(400, "geçersiz Content-Length")
            if length > MAX_BODY:
                # Drain a moderately large body so the client can read the 413 (Windows resets otherwise).
                remaining = min(length, 1024 * 1024)
                while remaining > 0:
                    chunk = self.rfile.read(min(65536, remaining))
                    if not chunk:
                        break
                    remaining -= len(chunk)
                self.close_connection = True
                return self._error(413, "istek çok büyük")
            try:
                payload = json.loads(self.rfile.read(length) or b"null")
            except (json.JSONDecodeError, UnicodeDecodeError):
                return self._error(400, "geçersiz JSON")
            if not isinstance(payload, dict) or not isinstance(payload.get("query"), str):
                return self._error(400, "'query' alanı (metin) gerekli")
            result = router.route(payload["query"])
            print(f"[route] {result['layer']:<8} {result['clip_id']:<12} {result['latency_ms']:>8.1f} ms  "
                  f"{payload['query'][:60]!r}", flush=True)
            return self._json(200, result)

        def _client_ip(self) -> str:
            forwarded = self.headers.get("X-Forwarded-For", "")  # set by the hosting proxy
            return forwarded.split(",")[0].strip() or self.client_address[0]

        def _clip(self, name: str):
            if not CLIP_NAME.match(name) or not (CLIPS / name).is_file():
                return self._error(404, "bulunamadı")
            data = (CLIPS / name).read_bytes()
            ctype = TYPES[name.rsplit(".", 1)[1]]
            size = len(data)
            rng = self.headers.get("Range")
            if not rng:
                return self._send(200, data, ctype, {"Accept-Ranges": "bytes"})
            m = RANGE.match(rng.strip())
            if not m or m.groups() == ("", ""):
                return self._send(416, b"", ctype, {"Content-Range": f"bytes */{size}"})
            start_s, end_s = m.groups()
            if start_s:
                start, end = int(start_s), min(int(end_s) if end_s else size - 1, size - 1)
            else:
                start, end = max(0, size - int(end_s)), size - 1
            if start > end or start >= size:
                return self._send(416, b"", ctype, {"Content-Range": f"bytes */{size}"})
            return self._send(206, data[start:end + 1], ctype,
                              {"Accept-Ranges": "bytes", "Content-Range": f"bytes {start}-{end}/{size}"})

    return Handler


def make_server(router: Router, port: int, host: str = "127.0.0.1", rate_limit_per_min: int = 0) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), make_handler(router, RateLimiter(rate_limit_per_min)))
    server.daemon_threads = True
    return server


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    settings = get_settings()
    router = make_router(settings)
    server = make_server(router, settings.port, settings.host, settings.rate_limit_per_min)
    llm = f"açık ({router.model})" if router.llm else "kapalı (.env içinde OPENROUTER_API_KEY yok; yalnızca kural katmanı)"
    print(f"Git Triyaj → http://localhost:{server.server_address[1]}   LLM: {llm}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
