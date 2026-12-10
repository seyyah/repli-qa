"""Vercel Python Serverless Function for POST /api/route (Decision, not Generate)."""

from __future__ import annotations

import json
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from src.catalog import get_catalog  # noqa: E402
from src.router import route  # noqa: E402


class handler(BaseHTTPRequestHandler):  # noqa: N801
    """Vercel serverless entrypoint."""

    def _send_json(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802
        cat = get_catalog()
        self._send_json(
            HTTPStatus.OK,
            {"status": "ok", "domain": cat.domain, "clip_count": len(cat.clips)},
        )

    def do_POST(self) -> None:  # noqa: N802
        try:
            length = int(self.headers.get("Content-Length", "0") or "0")
            if length <= 0 or length > 32768:
                raise ValueError("Geçersiz istek gövdesi.")
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            query = body.get("query", "")
            if not isinstance(query, str):
                raise ValueError("'query' metin olmalıdır.")
            mode = body.get("mode", "hybrid")
            if mode not in ("hybrid", "offline", "llm"):
                mode = "hybrid"
        except Exception as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        result = route(query, mode=mode)
        clip = get_catalog().get(result["clip_id"])
        self._send_json(
            HTTPStatus.OK,
            {
                **result,
                "transcript": clip.get("transcript", "") if clip else "",
                "tags": clip.get("tags", []) if clip else [],
            },
        )
