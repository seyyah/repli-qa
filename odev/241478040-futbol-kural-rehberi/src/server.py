#!/usr/bin/env python3
"""Local HTTP server for Futbol Kural & Taktik Rehberi (REST API + Static Frontend)."""

from __future__ import annotations

import json
import mimetypes
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.catalog import Catalog, get_catalog
from src.config import BASE_DIR, Settings, get_settings
from src.router import route
from src.storage import Storage

STATIC_MIME_MAP = {
    ".html": "text/html; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
}


class AppContext:
    """Shared application state injected into the HTTP request handler."""

    def __init__(self, settings: Settings, catalog: Catalog, storage: Storage) -> None:
        self.settings = settings
        self.catalog = catalog
        self.storage = storage


def make_handler(ctx: AppContext) -> type[BaseHTTPRequestHandler]:
    """Build a request handler bound to the provided AppContext."""

    class FootballGuideHandler(BaseHTTPRequestHandler):
        server_version = "FutbolKuralRehberi/2.0"

        def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
            sys.stdout.write(f"[http] {self.address_string()} - {fmt % args}\n")

        def _send_json(self, status: int, payload: Any) -> None:
            raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(raw)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(raw)

        def _read_json_body(self) -> dict[str, Any]:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length <= 0 or length > 32768:
                raise ValueError("Geçersiz veya aşırı büyük istek gövdesi.")
            raw = self.rfile.read(length)
            data = json.loads(raw.decode("utf-8"))
            if not isinstance(data, dict):
                raise ValueError("İstek gövdesi JSON nesnesi olmalıdır.")
            return data

        def _serve_static(self, rel_path: str) -> None:
            clean_rel = rel_path.lstrip("/") or "index.html"
            candidate = (BASE_DIR / clean_rel).resolve()
            if not str(candidate).startswith(str(BASE_DIR.resolve())):
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Erişim reddedildi."})
                return
            allowed = clean_rel in ("index.html", "clips/catalog.json")
            if not allowed or not candidate.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Dosya bulunamadı."})
                return
            ext = candidate.suffix.lower()
            mime = STATIC_MIME_MAP.get(ext) or mimetypes.guess_type(str(candidate))[0] or "application/octet-stream"
            data = candidate.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            path = parsed.path

            if path in ("/api/health", "/api/route"):
                llm_ready = bool(ctx.settings.gemini_api_key or ctx.settings.openrouter_api_key)
                active_model = (
                    ctx.settings.gemini_model
                    if ctx.settings.gemini_api_key
                    else (ctx.settings.openrouter_model if ctx.settings.openrouter_api_key else "jev-system1-keyword")
                )
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "status": "ok",
                        "domain": ctx.catalog.domain,
                        "clip_count": len(ctx.catalog.clips),
                        "llm_enabled": llm_ready,
                        "model": active_model,
                    },
                )
                return

            if path == "/api/catalog":
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "domain": ctx.catalog.domain,
                        "fallbackClipId": ctx.catalog.fallback_clip_id,
                        "categories": ctx.catalog.categories,
                        "clips": ctx.catalog.clips,
                    },
                )
                return

            if path == "/api/stats":
                self._send_json(HTTPStatus.OK, ctx.storage.get_stats())
                return

            if path == "/api/history":
                qs = parse_qs(parsed.query)
                search = qs.get("q", [""])[0]
                category = qs.get("category", ["all"])[0]
                try:
                    limit = int(qs.get("limit", ["20"])[0])
                except ValueError:
                    limit = 20
                items = ctx.storage.list_history(limit=limit, search=search, category=category)
                self._send_json(HTTPStatus.OK, {"items": items})
                return

            if path in ("/", "/index.html", "/clips/catalog.json"):
                self._serve_static("index.html" if path == "/" else path)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Bilinmeyen uç nokta."})

        def do_POST(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            try:
                body = self._read_json_body()
            except ValueError as exc:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                return
            except Exception:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Geçersiz JSON gövdesi."})
                return

            if parsed.path in ("/api/route", "/api/ask"):
                query = body.get("query", "")
                if not isinstance(query, str):
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": "'query' metin olmalıdır."})
                    return
                mode = str(body.get("mode", "hybrid"))
                if mode not in ("hybrid", "offline", "llm"):
                    mode = "hybrid"

                result = route(query, mode=mode, catalog=ctx.catalog, settings=ctx.settings)
                log_id = ctx.storage.log_query(query, result)
                clip = ctx.catalog.get(result["clip_id"])
                self._send_json(
                    HTTPStatus.OK,
                    {
                        **result,
                        "log_id": log_id,
                        "transcript": clip.get("transcript", "") if clip else "",
                        "tags": clip.get("tags", []) if clip else [],
                    },
                )
                return

            if parsed.path == "/api/feedback":
                try:
                    log_id = int(body.get("log_id", 0))
                    helpful = int(body.get("helpful", 0))
                    updated = ctx.storage.set_feedback(log_id, helpful)
                except (TypeError, ValueError) as exc:
                    self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
                    return
                if not updated:
                    self._send_json(HTTPStatus.NOT_FOUND, {"error": "Kayıt bulunamadı."})
                    return
                self._send_json(HTTPStatus.OK, {"updated": True, "log_id": log_id, "helpful": helpful})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Bilinmeyen POST uç noktası."})

    return FootballGuideHandler


def create_server(
    *,
    host: str | None = None,
    port: int | None = None,
    settings: Settings | None = None,
) -> ThreadingHTTPServer:
    """Create and return a configured ThreadingHTTPServer instance."""
    cfg = settings or get_settings()
    cat = get_catalog()
    storage = Storage(cfg.db_path)
    ctx = AppContext(cfg, cat, storage)
    bind_host = host if host is not None else cfg.host
    bind_port = port if port is not None else cfg.port
    return ThreadingHTTPServer((bind_host, bind_port), make_handler(ctx))


def main() -> None:
    cfg = get_settings()
    srv = create_server(settings=cfg)
    actual_host, actual_port = srv.server_address
    print(f"[OK] Futbol Kural & Taktik Rehberi sunucusu hazır: http://{actual_host}:{actual_port}")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Sunucu kapatılıyor...")
        srv.server_close()


if __name__ == "__main__":
    main()
