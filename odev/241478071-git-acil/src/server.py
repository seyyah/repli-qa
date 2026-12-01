#!/usr/bin/env python3
"""Bağımlılıksız yerel sunucu: arayüzü sunar, /api/route ile yönlendiriciyi açar."""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config  # noqa: E402
import llm  # noqa: E402
import router  # noqa: E402

WEB = config.ROOT / "web"
config.load_env()
CLIENT = llm.openrouter_client if llm.available() else None


def catalog() -> dict:
    raw = json.loads((router.HERE / "clips.json").read_text(encoding="utf-8"))
    clips = [router.clip_payload(c["clip_id"]) for c in raw["clips"]]
    return {"wait": raw["wait_clip"], "fallback": raw["fallback_clip"], "clips": clips,
            "mode": "hibrit (kural + LLM)" if CLIENT else "deterministik (LLM kapalı)"}


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, body: bytes, ctype="application/json; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/api/clips":
            return self._send(200, json.dumps(catalog(), ensure_ascii=False).encode())
        if self.path in ("/", "/index.html"):
            return self._send(200, (WEB / "index.html").read_bytes(), "text/html; charset=utf-8")
        self._send(404, b'{"error":"not found"}')

    def do_POST(self):
        if self.path != "/api/route":
            return self._send(404, b'{"error":"not found"}')
        try:
            n = min(int(self.headers.get("Content-Length", 0)), 8192)
            query = json.loads(self.rfile.read(n) or b"{}").get("query", "")
        except Exception:
            return self._send(400, b'{"error":"gecersiz istek"}')
        t0 = time.perf_counter()
        out = router.route(query, llm=CLIENT)
        out["server_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        out["clip"] = router.clip_payload(out["clip_id"])
        self._send(200, json.dumps(out, ensure_ascii=False).encode())

    def log_message(self, *a):  # sessiz
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Git Acil Servisi -> http://localhost:{port}  [{catalog()['mode']}]")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
