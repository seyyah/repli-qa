"""Vercel Python fonksiyonu: POST /api/route  {"query": "..."}  ->  SPEC.md §3 JSON'u."""

import json
import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import http_api  # noqa: E402


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(min(length, http_api.MAX_BODY + 1))
        ip = (self.headers.get("x-forwarded-for") or "unknown").split(",")[0].strip()
        status, payload = http_api.handle(body, ip)
        out = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(out)
