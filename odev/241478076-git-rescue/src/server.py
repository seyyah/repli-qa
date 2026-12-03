#!/usr/bin/env python3
"""Git Rescue yerel HTTP sunucusu ve API katmanı (Python standart kütüphanesi)."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional
from urllib.parse import unquote, urlparse

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src import catalog, router

WEB_DIR = (PROJECT_ROOT / "web").resolve()
ASSETS_DIR = (PROJECT_ROOT / "assets").resolve()
MAX_BODY_BYTES = 8192

ALLOWED_WEB_FILES = {"index.html", "style.css", "app.js"}


def _allowed_asset_paths() -> set[Path]:
    """Yalnızca manifest.json içinde tanımlı medya dosyalarına erişim izni verir."""
    allowed: set[Path] = set()
    for clip in catalog.get_all_clips():
        for key in ("resolved_video_path", "resolved_poster_path", "resolved_transcript_path"):
            p = Path(clip[key]).resolve()
            allowed.add(p)
    return allowed


def _read_transcript(clip: Dict[str, Any]) -> str:
    t_path = Path(clip["resolved_transcript_path"])
    if t_path.is_file():
        return t_path.read_text(encoding="utf-8").strip()
    return ""


class GitRescueHandler(BaseHTTPRequestHandler):
    """Git Rescue API ve güvenli statik dosya sunucusu."""

    server_version = "GitRescueHTTP/1.0"

    def log_message(self, format: str, *args: Any) -> None:
        # Test ve terminal çıktısını temiz tutmak için standart logu bastırabiliriz
        if os.environ.get("GIT_RESCUE_VERBOSE") == "1":
            super().log_message(format, *args)

    def _send_json(self, status: int, payload: Dict[str, Any]) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def _serve_file(self, file_path: Path) -> None:
        if not file_path.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Dosya bulunamadı."})
            return

        ctype, _ = mimetypes.guess_type(str(file_path))
        if file_path.suffix.lower() == ".mp4":
            ctype = "video/mp4"
        elif not ctype:
            ctype = "application/octet-stream"

        file_size = file_path.stat().st_size
        range_header = self.headers.get("Range")

        if range_header and range_header.startswith("bytes="):
            try:
                spec = range_header.replace("bytes=", "", 1).split(",")[0].strip()
                start_s, end_s = spec.split("-", 1)
                start = int(start_s) if start_s else 0
                end = int(end_s) if end_s else file_size - 1
                if start < 0 or end >= file_size or start > end:
                    self.send_error(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                    return
                length = end - start + 1
                self.send_response(HTTPStatus.PARTIAL_CONTENT)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Range", f"bytes {start}-{end}/{file_size}")
                self.send_header("Content-Length", str(length))
                self.end_headers()
                with file_path.open("rb") as fh:
                    fh.seek(start)
                    self.wfile.write(fh.read(length))
                return
            except ValueError:
                pass

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{ctype}; charset=utf-8" if ctype.startswith("text/") else ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        req_path = unquote(parsed.path)

        if req_path == "/api/health":
            self._send_json(HTTPStatus.OK, {
                "status": "ok",
                "service": "git-rescue",
                "clips_count": len(catalog.get_all_clips()),
            })
            return

        if req_path == "/api/config":
            waiting = catalog.get_clip_by_id("WAITING_LOOP")
            fallback = catalog.get_fallback_clip()
            self._send_json(HTTPStatus.OK, {
                "project": "Git Rescue",
                "waiting_clip": {
                    "clip_id": waiting["clip_id"],
                    "title": waiting["title"],
                    "video_url": "/" + waiting["video_path"].lstrip("/"),
                    "poster_url": "/" + waiting["poster_path"].lstrip("/"),
                    "transcript": _read_transcript(waiting),
                } if waiting else None,
                "fallback_clip": {
                    "clip_id": fallback["clip_id"],
                    "category": fallback["category"],
                    "title": fallback["title"],
                    "video_url": "/" + fallback["video_path"].lstrip("/"),
                    "poster_url": "/" + fallback["poster_path"].lstrip("/"),
                    "transcript": _read_transcript(fallback),
                },
            })
            return

        # Güvenli statik web dosyaları
        if req_path in ("/", "/index.html"):
            self._serve_file(WEB_DIR / "index.html")
            return

        rel_web = req_path.lstrip("/")
        if rel_web in ALLOWED_WEB_FILES:
            candidate = (WEB_DIR / rel_web).resolve()
            if candidate.is_relative_to(WEB_DIR):
                self._serve_file(candidate)
                return

        # Güvenli asset dosyaları (yalnızca manifestte kayıtlı medya)
        if req_path.startswith("/assets/"):
            rel_asset = req_path.lstrip("/")
            candidate = (PROJECT_ROOT / rel_asset).resolve()
            if candidate.is_relative_to(ASSETS_DIR) and candidate in _allowed_asset_paths():
                self._serve_file(candidate)
                return
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Bu varlığa erişim izni yok."})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Kaynak bulunamadı."})

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path != "/api/route":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Uç nokta bulunamadı."})
            return

        try:
            content_len = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Geçersiz Content-Length başlığı."})
            return

        if content_len <= 0 or content_len > MAX_BODY_BYTES:
            self._send_json(
                HTTPStatus.REQUEST_ENTITY_TOO_LARGE if content_len > MAX_BODY_BYTES else HTTPStatus.BAD_REQUEST,
                {"error": "İstek gövdesi boş veya izin verilen sınırı aşıyor."},
            )
            return

        raw_body = self.rfile.read(content_len)
        try:
            data = json.loads(raw_body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Geçersiz JSON gövdesi."})
            return

        if not isinstance(data, dict) or not isinstance(data.get("question"), str):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "'question' alanı metin olmalıdır."})
            return

        question = data["question"]
        route_res = router.route_question(question)

        clip_id = str(route_res.get("clip_id", "FALLBACK_01"))
        if not catalog.is_valid_clip_id(clip_id) or clip_id == "WAITING_LOOP":
            clip = catalog.get_fallback_clip()
            clip_id = clip["clip_id"]
            is_fallback = True
        else:
            clip = catalog.get_clip_by_id(clip_id)
            assert clip is not None
            is_fallback = bool(route_res.get("fallback", False))

        response_payload = {
            "clip_id": clip_id,
            "category": clip["category"],
            "title": clip["title"],
            "confidence": route_res.get("confidence", 0.0),
            "reason": route_res.get("reason", ""),
            "fallback": is_fallback,
            "latency_ms": route_res.get("latency_ms", 0.0),
            "video_url": "/" + clip["video_path"].lstrip("/"),
            "poster_url": "/" + clip["poster_path"].lstrip("/"),
            "transcript": _read_transcript(clip),
        }
        self._send_json(HTTPStatus.OK, response_payload)


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), GitRescueHandler)


def run_server(host: str = "127.0.0.1", port: Optional[int] = None) -> None:
    resolved_port = port if port is not None else int(os.environ.get("PORT", "8000"))
    server = create_server(host=host, port=resolved_port)
    print(f"Git Rescue sunucusu çalışıyor: http://{host}:{resolved_port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatılıyor...")
    finally:
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Git Rescue yerel web sunucusu")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args()
    run_server(host=args.host, port=args.port)
