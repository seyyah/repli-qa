#!/usr/bin/env python3
"""Minimal standard-library HTTP server for Pipeline ER."""

from __future__ import annotations

import json
import os
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.catalog import CATALOG, get_clip
from src.router import route

INDEX_PATH = ROOT / "index.html"
MAX_BODY_BYTES = 65536


class PipelineERHandler(BaseHTTPRequestHandler):
    """Serves index.html and JSON endpoints backed by src/router.py."""

    server_version = "PipelineER/1.0"

    def log_message(self, format: str, *args) -> None:
        # Keep stdout clean during automated tests unless PIPELINE_ER_VERBOSE=1
        if os.getenv("PIPELINE_ER_VERBOSE", "0") == "1":
            super().log_message(format, *args)

    def _send_json(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if not INDEX_PATH.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "index.html not found"})
                return
            html = INDEX_PATH.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(html)))
            self.end_headers()
            self.wfile.write(html)
            return

        if path == "/api/catalog":
            clips = [
                {
                    "clip_id": c["clip_id"],
                    "category": c["category"],
                    "title": c["title"],
                }
                for c in CATALOG.values()
            ]
            self._send_json(HTTPStatus.OK, {"clips": clips, "count": len(clips)})
            return

        if path == "/health":
            self._send_json(HTTPStatus.OK, {"status": "ok", "clips": len(CATALOG)})
            return

        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:
        path = self.path.split("?", 1)[0]
        if path != "/api/route":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
            return

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid Content-Length"})
            return

        if content_length < 0 or content_length > MAX_BODY_BYTES:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Payload too large"})
            return

        raw_body = self.rfile.read(content_length)
        try:
            data = json.loads(raw_body.decode("utf-8")) if raw_body else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
            return

        if not isinstance(data, dict) or not isinstance(data.get("query", ""), str):
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Expected JSON object with string 'query'"})
            return

        query = data.get("query", "")
        routing = route(query)
        clip = get_clip(routing["clip_id"])
        self._send_json(
            HTTPStatus.OK,
            {
                "routing": routing,
                "clip": {
                    "clip_id": clip["clip_id"],
                    "category": clip["category"],
                    "title": clip["title"],
                    "transcript": clip["transcript"],
                },
            },
        )


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), PipelineERHandler)


def main() -> None:
    port = int(os.getenv("PORT", "8000"))
    server = create_server("127.0.0.1", port)
    print(f"Pipeline ER running at http://127.0.0.1:{port} (Ctrl+C to stop)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down Pipeline ER server.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
