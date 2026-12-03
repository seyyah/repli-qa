#!/usr/bin/env python3
"""Git Acil Servisi web sunucusu (yalnızca Python standart kütüphanesi).

    python3 server.py              # http://127.0.0.1:8000
    python3 server.py --port 9000

- GET  /                → public/index.html
- GET  /clips/...       → MP4/TXT (HTTP Range destekli; video atlatma ve Safari için gerekli)
- GET  /api/catalog     → klip listesi (API anahtarı içermez)
- GET  /api/health      → {"status": "ok", "mode": "deterministic|hybrid"}
- POST /api/route       → {"query": "..."} → {"decision": {...}, "meta": {...}, "clip": {...}}

API anahtarı yalnızca bu süreçte (ortam değişkeni / .env) bulunur; tarayıcıya gönderilmez.
"""

from __future__ import annotations

import argparse
import errno
import json
import re
import sys
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC = ROOT / "public"
sys.path.insert(0, str(ROOT))

from src.config import ensure_utf8_stdio, load_env  # noqa: E402
from src.llm_client import OpenRouterClient  # noqa: E402
from src.router import Router  # noqa: E402

MAX_BODY_BYTES = 4096
CHUNK = 64 * 1024
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; media-src 'self'; img-src 'self' data:; "
        "style-src 'self'; script-src 'self'; connect-src 'self'; "
        "object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    ),
}
# Sabit MIME tablosu: Windows'ta mimetypes kayıt defterinden yanlış tür (ör. .js → text/plain)
# okuyabilir; "nosniff" başlığı nedeniyle bu, CSS/JS'in yüklenmemesine yol açardı.
MIME_TYPES = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8", ".json": "application/json; charset=utf-8",
    ".txt": "text/plain; charset=utf-8", ".mp4": "video/mp4", ".png": "image/png",
    ".jpg": "image/jpeg", ".svg": "image/svg+xml", ".ico": "image/x-icon", ".woff2": "font/woff2",
}
_RANGE = re.compile(r"bytes=(\d*)-(\d*)$")


def resolve_public(url_path: str) -> Path | None:
    """URL yolunu public/ altındaki bir dosyaya çevirir; dışarı çıkma ve gizli dosyaları reddeder."""
    path = urllib.parse.unquote(url_path.split("?", 1)[0].split("#", 1)[0])
    if path in ("", "/"):
        path = "/index.html"
    parts = [p for p in path.split("/") if p]
    if any(p.startswith(".") or "\\" in p or ":" in p or "\x00" in p for p in parts):  # ":" → Windows sürücü/ADS
        return None
    candidate = (PUBLIC / Path(*parts)).resolve()
    try:
        candidate.relative_to(PUBLIC.resolve())
    except ValueError:
        return None
    return candidate if candidate.is_file() else None


def clip_payload(router: Router, clip_id: str) -> dict:
    clip = router.catalog.clips[clip_id]
    transcript_path = PUBLIC / clip["transcript"]
    transcript = transcript_path.read_text(encoding="utf-8") if transcript_path.is_file() else ""
    return {
        "id": clip_id,
        "title": clip["title"],
        "category": clip["category"],
        "category_label": router.catalog.categories[clip["category"]],
        "video": clip["video"],
        "transcript": transcript,
    }


def make_handler(router: Router, quiet: bool = False):
    class Handler(BaseHTTPRequestHandler):
        server_version = "GitAcilServis/1.0"
        sys_version = ""

        def log_message(self, fmt, *args):  # sorgu içeriğini loglama, yalnızca yol/durum
            if quiet:
                return
            sys.stderr.write(f"[{self.log_date_time_string()}] {self.command} {self.path.split('?')[0]} {args[1] if len(args) > 1 else ''}\n")

        # ------------------------------------------------------------ yardımcılar
        def _headers(self, status: int, content_type: str, length: int, extra: dict | None = None):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(length))
            for key, value in {**SECURITY_HEADERS, **(extra or {})}.items():
                self.send_header(key, value)
            self.end_headers()

        def _json(self, status: int, payload: dict):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self._headers(status, "application/json; charset=utf-8", len(body), {"Cache-Control": "no-store"})
            self.wfile.write(body)

        # ------------------------------------------------------------ GET/HEAD
        def do_HEAD(self):
            self._serve_static(head_only=True)

        def do_GET(self):
            if self.path.startswith("/api/"):
                return self._api_get()
            self._serve_static()

        def _api_get(self):
            path = self.path.split("?", 1)[0]
            if path == "/api/health":
                return self._json(200, {"status": "ok", "mode": router.mode})
            if path == "/api/catalog":
                cat = router.catalog
                return self._json(200, {
                    "categories": cat.categories,
                    "wait_loop": {"video": cat.wait_loop["video"], "title": cat.wait_loop["title"]},
                    "clips": [{"id": c["id"], "title": c["title"], "category": c["category"], "video": c["video"]}
                              for c in cat.clips.values()],
                    "mode": router.mode,
                })
            if path.startswith("/api/clip/"):
                clip_id = path.rsplit("/", 1)[-1]
                if clip_id in router.catalog.clips:
                    return self._json(200, clip_payload(router, clip_id))
            return self._json(404, {"error": "Bulunamadı"})

        def _serve_static(self, head_only: bool = False):
            file_path = resolve_public(self.path)
            if file_path is None:
                return self._json(404, {"error": "Bulunamadı"})
            size = file_path.stat().st_size
            ctype = MIME_TYPES.get(file_path.suffix.lower(), "application/octet-stream")
            start, end, status = 0, size - 1, 200
            range_header = self.headers.get("Range")
            if range_header:
                match = _RANGE.match(range_header.strip())
                if not match or (not match.group(1) and not match.group(2)):
                    return self._headers(416, "text/plain", 0, {"Content-Range": f"bytes */{size}"})
                if match.group(1):
                    start = int(match.group(1))
                    end = min(int(match.group(2)), size - 1) if match.group(2) else size - 1
                else:  # son N bayt
                    start = max(0, size - int(match.group(2)))
                if start >= size or start > end:
                    return self._headers(416, "text/plain", 0, {"Content-Range": f"bytes */{size}"})
                status = 206
            length = end - start + 1
            extra = {"Accept-Ranges": "bytes", "Cache-Control": "no-cache"}
            if status == 206:
                extra["Content-Range"] = f"bytes {start}-{end}/{size}"
            self._headers(status, ctype, length, extra)
            if head_only:
                return
            try:
                with file_path.open("rb") as fh:
                    fh.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = fh.read(min(CHUNK, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass  # tarayıcı video isteğini iptal etti; normal durum

        # ------------------------------------------------------------ POST
        def do_POST(self):
            if self.path.split("?", 1)[0] != "/api/route":
                return self._json(404, {"error": "Bulunamadı"})
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                return self._json(400, {"error": "Geçersiz Content-Length"})
            if length <= 0 or length > MAX_BODY_BYTES:
                return self._json(413 if length > MAX_BODY_BYTES else 400, {"error": "İstek gövdesi boş veya çok büyük"})
            try:
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                query = payload.get("query", "") if isinstance(payload, dict) else ""
            except (UnicodeDecodeError, json.JSONDecodeError):
                return self._json(400, {"error": "Geçersiz JSON"})
            result = router.route(query if isinstance(query, str) else "")
            result["clip"] = clip_payload(router, result["decision"]["clip_id"])
            self._json(HTTPStatus.OK, result)

    return Handler


class _Server(ThreadingHTTPServer):
    # Windows'ta SO_REUSEADDR, port başka bir süreçte açıkken bile bind'e izin verir
    # (sessiz çakışma). Bu yüzden Windows'ta kapalı; POSIX'te hızlı yeniden başlatma için açık.
    allow_reuse_address = sys.platform != "win32"
    daemon_threads = True


def build_server(host: str = "127.0.0.1", port: int = 8000, router: Router | None = None,
                 quiet: bool = False) -> ThreadingHTTPServer:
    if router is None:
        load_env()
        router = Router(llm=OpenRouterClient.from_env())
    server = _Server((host, port), make_handler(router, quiet))
    return server


def main() -> int:
    ensure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Git Acil Servisi web sunucusu")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    load_env()
    router = Router(llm=OpenRouterClient.from_env())
    try:
        server = build_server(args.host, args.port, router)
    except OSError as exc:
        in_use = exc.errno in (errno.EADDRINUSE, getattr(errno, "WSAEADDRINUSE", -1)) or getattr(exc, "winerror", None) in (10048, 10013)
        hint = f"Port {args.port} kullanımda veya ayrılmış." if in_use else f"Sunucu başlatılamadı: {exc}"
        print(f"{hint} Başka bir port deneyin: python server.py --port 8080", file=sys.stderr)
        return 1
    router_mode = "hibrit (OpenRouter açık)" if router.llm else "deterministik (API anahtarı yok)"
    print(f"Git Acil Servisi → http://{args.host}:{args.port}  · mod: {router_mode}  · durdurmak için Ctrl+C")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nKapatılıyor…")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
