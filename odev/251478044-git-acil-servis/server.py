"""Git Acil Servis yerel sunucusu (SPEC.md §7). Yalnızca Python standart kütüphanesi.

Kullanım:  python server.py [--port 8000] [--env-file YOL]      -> http://127.0.0.1:8000
Uçlar:     GET /  ·  GET /api/catalog  ·  POST /api/route  ·  GET /clips/media/<dosya>
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
import router  # noqa: E402

HOST = "127.0.0.1"
INDEX_PATH = ROOT / "index.html"
MEDIA_DIR = ROOT / "clips" / "media"
MEDIA_PREFIX = "/clips/media/"
MEDIA_TYPES = {".mp4": "video/mp4", ".webm": "video/webm", ".mp3": "audio/mpeg"}
# Tek bileşenli, nokta ile başlamayan, ".." içermeyen, izinli uzantılı dosya adı.
SAFE_MEDIA_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*(?:\.[A-Za-z0-9_-]+)*\.(?:mp4|webm|mp3)", re.I)
MAX_BODY_BYTES = 10 * 1024
DRAIN_LIMIT_BYTES = 1024 * 1024
SOCKET_TIMEOUT_S = 15
CHUNK = 64 * 1024
CATALOG_FIELDS = ("clip_id", "category", "title", "transcript", "media")
INDEX_CSP = ("default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; "
             "media-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; "
             "form-action 'self'; frame-ancestors 'none'")


def media_file(name: str) -> Path | None:
    """Güvenli medya yolu; izin yoksa veya dosya yoksa None."""
    if not SAFE_MEDIA_NAME.fullmatch(name):
        return None
    base = MEDIA_DIR.resolve()
    path = (base / name).resolve()
    if path.parent != base or not path.is_file():
        return None
    return path


def public_media(clip: dict) -> str | None:
    """Katalogdaki media yolu; dosya henüz diskte yoksa None (istemci metin kartına düşer)."""
    media = clip.get("media") or ""
    if not media.startswith(MEDIA_PREFIX.lstrip("/")):
        return None
    return media if media_file(media[len(MEDIA_PREFIX) - 1:]) else None


def public_catalog() -> list[dict]:
    out = []
    for clip in router.CLIPS.values():
        item = {k: clip.get(k) for k in CATALOG_FIELDS}
        item["media"] = public_media(clip)
        out.append(item)
    return out


def parse_range(header: str, size: int):
    """-> None (Range yok say, 200), (start, end) (206) veya 'unsatisfiable' (416)."""
    if not header or not header.startswith("bytes="):
        return None
    spec = header[len("bytes="):].strip()
    if "," in spec:  # çoklu aralık desteklenmiyor: RFC 9110'a göre yok sayılabilir
        return None
    m = re.fullmatch(r"(\d*)-(\d*)", spec)
    if not m or (m.group(1) == "" and m.group(2) == ""):
        return None
    if size == 0:
        return "unsatisfiable"
    if m.group(1) == "":  # bytes=-N (son N bayt)
        suffix = int(m.group(2))
        if suffix == 0:
            return "unsatisfiable"
        return max(0, size - suffix), size - 1
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) else size - 1
    end = min(end, size - 1)
    if start >= size or start > end:
        return "unsatisfiable"
    return start, end


def _redact(text: str) -> str:
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if key:
        text = text.replace(key, "***")
    return text


class Handler(BaseHTTPRequestHandler):
    server_version = "GitAcilServis/1.0"
    sys_version = ""
    protocol_version = "HTTP/1.1"
    timeout = SOCKET_TIMEOUT_S  # yavaş/askıda istemciler thread'i sonsuza kadar tutmasın

    # ------------------------------------------------------------- loglama (anahtar/gövde yok)
    def log_message(self, format, *args):  # noqa: A002 - stdlib imzası
        line = _redact(f"{self.address_string()} {format % args}")
        sys.stderr.write(line.encode("ascii", "backslashreplace").decode("ascii") + "\n")

    def log_request(self, code="-", size="-"):
        path = (getattr(self, "path", "") or "").split("?", 1)[0][:200]
        code = code.value if isinstance(code, HTTPStatus) else code
        self.log_message("%s %s %s", getattr(self, "command", "-"), path, code)

    def log_error(self, format, *args):  # noqa: A002
        pass  # send_error zaten log_request ile durum kodunu yazar

    # ------------------------------------------------------------- yanıt yardımcıları
    def _send_json(self, code: int, obj, extra: dict | None = None) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if self.close_connection:
            self.send_header("Connection", "close")
        self.end_headers()
        if getattr(self, "command", "") != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        """http.server'ın HTML hata sayfaları yerine JSON (ör. 501, bozuk istek satırı)."""
        try:
            phrase = HTTPStatus(code).phrase
        except ValueError:
            phrase = "Hata"
        self._send_json(int(code), {"error": phrase})

    def _not_found(self):
        self._send_json(404, {"error": "Bulunamadı"})

    # ------------------------------------------------------------- yönlendirme
    def do_GET(self):
        self._safe(self._get)

    def do_HEAD(self):
        self._safe(self._get)

    def do_POST(self):
        self._safe(self._post)

    def _safe(self, fn):
        try:
            fn()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            self.close_connection = True
        except Exception as exc:  # stack trace istemciye sızmaz
            self.log_message("dahili hata: %s", type(exc).__name__)
            self.close_connection = True
            try:
                self._send_json(500, {"error": "Sunucu hatası"})
            except Exception:
                pass

    def _path(self) -> str:
        return self.path.split("?", 1)[0].split("#", 1)[0]

    def _get(self):
        path = self._path()
        if path in ("/", "/index.html"):
            self._serve_index()
        elif path == "/api/catalog":
            self._send_json(200, public_catalog())
        elif path.startswith(MEDIA_PREFIX):
            self._serve_media(path[len(MEDIA_PREFIX):])
        else:
            self._not_found()

    def _serve_index(self):
        if not INDEX_PATH.is_file():
            return self._not_found()
        body = INDEX_PATH.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", INDEX_CSP)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _serve_media(self, raw_name: str):
        try:
            name = unquote(raw_name, errors="strict")
        except UnicodeDecodeError:
            return self._not_found()
        path = media_file(name)
        if path is None:
            return self._not_found()
        size = path.stat().st_size
        rng = parse_range(self.headers.get("Range", ""), size)
        if rng == "unsatisfiable":
            return self._send_json(416, {"error": "Range Not Satisfiable"},
                                   {"Content-Range": f"bytes */{size}", "Accept-Ranges": "bytes"})
        start, end = rng if rng else (0, size - 1)
        length = max(0, end - start + 1)
        self.send_response(206 if rng else 200)
        self.send_header("Content-Type", MEDIA_TYPES[path.suffix.lower()])
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if rng:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        if self.command == "HEAD" or length == 0:
            return
        with open(path, "rb") as f:
            f.seek(start)
            remaining = length
            while remaining > 0:
                chunk = f.read(min(CHUNK, remaining))
                if not chunk:
                    break
                self.wfile.write(chunk)
                remaining -= len(chunk)

    def _post(self):
        if self._path() != "/api/route":
            return self._not_found()
        raw_len = self.headers.get("Content-Length")
        if raw_len is None:
            self.close_connection = True
            return self._send_json(411, {"error": "Content-Length gerekli"})
        try:
            n = int(raw_len)
            if n < 0:
                raise ValueError
        except ValueError:
            self.close_connection = True
            return self._send_json(400, {"error": "Geçersiz Content-Length"})
        if n > MAX_BODY_BYTES:
            self.close_connection = True
            if n <= DRAIN_LIMIT_BYTES:  # okunmamış veriyle kapatmak istemciye RST gönderebilir
                remaining = n
                while remaining > 0:
                    got = self.rfile.read(min(CHUNK, remaining))
                    if not got:
                        break
                    remaining -= len(got)
            return self._send_json(413, {"error": f"İstek gövdesi {MAX_BODY_BYTES} bayttan büyük"})
        body = self.rfile.read(n)
        try:
            data = json.loads(body.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return self._send_json(400, {"error": "Geçersiz JSON"})
        if not isinstance(data, dict) or not isinstance(data.get("question"), str):
            return self._send_json(400, {"error": "'question' alanı zorunlu ve string olmalı"})
        result = router.route(data["question"])
        clip = router.CLIPS.get(result.get("clip_id"), {})
        response = dict(result)
        response["clip"] = {"media": public_media(clip) if clip else None,
                            "title": clip.get("title", ""), "transcript": clip.get("transcript", "")}
        self._send_json(200, response)


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = False  # Windows'ta SO_REUSEADDR aynı portu iki sürecin almasına izin verir

    def handle_error(self, request, client_address):
        exc = sys.exc_info()[1]
        sys.stderr.write(f"baglanti hatasi: {type(exc).__name__}\n")


def make_server(port: int = 8000) -> Server:
    return Server((HOST, port), Handler)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Git Acil Servis yerel sunucusu (yalnızca 127.0.0.1)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--env-file", help="ortam dosyası (varsayılan: .env, yoksa %%USERPROFILE%%\\repli-qa.env)")
    args = ap.parse_args(argv)
    if not 0 <= args.port <= 65535:
        ap.error("port 0-65535 aralığında olmalı")
    router.load_env(args.env_file)  # yalnızca yol loglanır, içerik asla
    srv = make_server(args.port)
    cfg = router._config()
    llm = (f"acik ({cfg['provider']}: {cfg['model']})" if cfg["api_key"] and not cfg.get("error")
           else f"kapali ({cfg.get('error') or cfg['key_env'] + ' yok'}, kural modu)")
    print(f"Git Acil Servis: http://{HOST}:{srv.server_address[1]}  | LLM: {llm}  | Ctrl+C ile durdur", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        srv.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
