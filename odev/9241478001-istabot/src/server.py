#!/usr/bin/env python3
"""Local HTTP server for İstaBot × Akademi-Lab (serves static files + /api/route)."""

from __future__ import annotations

import json
import os
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from .catalog import load_catalog, load_dotenv_local
from .router import route

SUBMISSION_DIR = Path(__file__).resolve().parent.parent
REPO_ROOT = SUBMISSION_DIR.parent.parent
CATALOG = load_catalog()


class IstaBotHandler(SimpleHTTPRequestHandler):
    """Serves repo static assets and exposes POST /api/route."""

    def do_GET(self) -> None:
        if self.path == "/" or self.path == "/index.html":
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", f"/odev/{SUBMISSION_DIR.name}/index.html")
            self.end_headers()
            return
        if self.path == "/api/health":
            self._send_json({"status": "ok", "clips": len(CATALOG.clips), "waitClipId": CATALOG.wait_clip_id})
            return
        super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/api/route":
            self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body"}, status=HTTPStatus.BAD_REQUEST)
            return
        query = str(payload.get("query", ""))
        mode = str(payload.get("mode", "hybrid"))
        if mode not in ("hybrid", "rule", "llm"):
            mode = "hybrid"
        result = route(query, mode=mode, catalog=CATALOG)
        self._send_json(result)

    def _send_json(self, data: dict, status: HTTPStatus = HTTPStatus.OK) -> None:
        encoded = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)

    def log_message(self, format: str, *args) -> None:
        # Keep console output concise during live demo
        return


def run_server(port: int | None = None) -> None:
    load_dotenv_local()
    chosen_port = port or int(os.environ.get("ISTABOT_PORT", "8765"))
    handler = partial(IstaBotHandler, directory=str(REPO_ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", chosen_port), handler)
    print(f"İstaBot sunucusu hazır: http://127.0.0.1:{chosen_port}/odev/{SUBMISSION_DIR.name}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu kapatıldı.")
    finally:
        server.server_close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="İstaBot Local Server")
    parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args()
    run_server(port=args.port)
