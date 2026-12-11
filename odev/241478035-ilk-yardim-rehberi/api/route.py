"""Vercel Python Serverless Function: POST /api/route (API anahtarı istemciye sızmaz)."""
from __future__ import annotations

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from router import decide  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size < 0 or size > 8192:
                self.send_error(413)
                return
            payload = json.loads(self.rfile.read(size) or b"{}")
            if not isinstance(payload, dict):
                self.send_error(400, "Geçersiz JSON")
                return
            raw_query = payload.get("query")
            query = "" if raw_query is None else str(raw_query)
            raw = json.dumps(decide(query), ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
        except (ValueError, json.JSONDecodeError):
            self.send_error(400, "Geçersiz JSON")
