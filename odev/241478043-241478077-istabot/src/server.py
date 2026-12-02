#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
İstaBot × Recep Abiye Sor — Yerel HTTP Sunucusu ve API Köprüsü.

Repo kökünü statik olarak sunar (böylece `examples/akademi-lab/` klipleri doğrudan oynatılır)
ve `POST /api/route` üzerinden JEV System-1 hibrit yönlendiriciyi çalıştırır.
"""

from __future__ import annotations

import functools
import json
import os
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

SUBMISSION_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[3]
SRC_DIR = Path(__file__).resolve().parent

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from router import CATALOG, route  # noqa: E402


def load_local_env(env_path: Path) -> None:
    """Varsa yerel .env dosyasından ortam değişkenlerini yükler (std-lib)."""
    if not env_path.is_file():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


class IstaBotHandler(SimpleHTTPRequestHandler):
    """Statik akademi-lab medyası + /api/route JSON endpoint'i."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if self.path in ("/", ""):
            self.send_response(HTTPStatus.FOUND)
            self.send_header("Location", f"/odev/{SUBMISSION_DIR.name}/")
            self.end_headers()
            return
        if self.path == "/api/health":
            self._send_json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "clips": len(CATALOG["clips"]),
                    "categories": len(CATALOG["categories"]),
                },
            )
            return
        super().do_GET()

    def do_POST(self) -> None:  # noqa: N802
        if self.path != "/api/route":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            data = json.loads(raw.decode("utf-8"))
            query = str(data.get("query", ""))
            mode = data.get("mode")
            result = route(query=query, mode=mode)
            self._send_json(HTTPStatus.OK, result)
        except Exception as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})


def main() -> None:
    load_local_env(SUBMISSION_DIR / ".env")
    port = int(os.getenv("PORT", "8080"))
    handler = functools.partial(IstaBotHandler, directory=str(REPO_ROOT))
    server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    print(f"İstaBot × Recep Abiye Sor hazır: http://127.0.0.1:{port}/odev/{SUBMISSION_DIR.name}/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nSunucu durduruldu.")
        server.server_close()


if __name__ == "__main__":
    main()

