"""Standard-library HTTP server: UI, static audio clips and the routing API."""

from __future__ import annotations

import json
import mimetypes
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from llm import client_from_env
from router import CLIPS, DEFAULT_AVATAR, play_clip, public_avatars, route

ROOT = Path(__file__).resolve().parents[1]
STATIC = (ROOT / "static").resolve()
LLM = client_from_env()


class Handler(BaseHTTPRequestHandler):
    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def _json(self, data, status: int = 200) -> None:
        self._send(status, json.dumps(data, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        url = urlparse(self.path)
        if url.path in {"/", "/index.html"}:
            self._send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/catalog":
            self._json({
                "avatars": public_avatars(),
                "default_avatar": DEFAULT_AVATAR,
                "llm_enabled": LLM is not None,
                "llm_model": getattr(LLM, "model", None),
                "clips": {cid: {"title": c["title"], "category": c["category"]} for cid, c in CLIPS.items()},
            })
        elif url.path == "/api/clip":
            # Play a related clip chosen by the user (no routing involved).
            params = parse_qs(url.query)
            clip_id = params.get("id", [""])[0]
            avatar_id = params.get("avatar", [DEFAULT_AVATAR])[0]
            if clip_id not in CLIPS:
                self._json({"error": "Bilinmeyen clip_id."}, 404)
                return
            self._json(play_clip(clip_id, avatar_id))
        elif url.path.startswith("/static/"):
            target = (ROOT / url.path.lstrip("/")).resolve()
            if not target.is_file() or STATIC not in target.parents:
                self.send_error(404)
                return
            content_type = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            self._send(200, target.read_bytes(), content_type)
        else:
            self.send_error(404)

    def do_POST(self):
        if urlparse(self.path).path != "/api/route":
            self.send_error(404)
            return
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size > 10_000:
                self._json({"error": "Mesaj çok uzun."}, 413)
                return
            payload = json.loads(self.rfile.read(size) or b"{}")
        except (ValueError, UnicodeDecodeError):
            self._json({"error": "Geçersiz JSON."}, 400)
            return
        if not isinstance(payload, dict) or not isinstance(payload.get("query", ""), str):
            self._json({"error": "Beklenen: {\"query\": string, \"avatar_id\": string}"}, 400)
            return
        self._json(route(payload.get("query", ""), payload.get("avatar_id", DEFAULT_AVATAR), llm=LLM))

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    mode = f"kural + LLM ({LLM.model})" if LLM else "yalnızca kural katmanı (OPENROUTER_API_KEY yok)"
    print(f"Dolandırıcı Radarı: http://{host}:{port}  ·  mod: {mode}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
