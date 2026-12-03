#!/usr/bin/env python3
"""Bağımlılıksız yerel sunucu: arayüzü, klipleri ve /api/route uç noktasını sunar.

    python3 src/server.py            -> http://localhost:8008
"""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from router import ROOT, current_model, get_catalog, has_llm_key, load_env, route  # noqa: E402

mimetypes.add_type("audio/mpeg", ".mp3")
mimetypes.add_type("audio/wav", ".wav")
mimetypes.add_type("video/mp4", ".mp4")
mimetypes.add_type("image/svg+xml", ".svg")
MAX_QUERY = 500


def video_url(character: str, clip_id: str):
    """SadTalker ile üretilmiş konuşan video (klipler/<karakter>/<CLIP_ID>.mp4) varsa yolu."""
    if (ROOT / "klipler" / character / f"{clip_id}.mp4").exists():
        return f"/klipler/{character}/{clip_id}.mp4"
    return None


def audio_url(character: str, clip_id: str):
    """mp3 varsa onu, yoksa wav'ı döndürür (Gemini TTS ffmpeg olmadan WAV üretir)."""
    for ext in ("mp3", "wav"):
        if (ROOT / "klipler" / character / f"{clip_id}.{ext}").exists():
            return f"/klipler/{character}/{clip_id}.{ext}"
    return None


def clip_payload(clip_id: str, character: str) -> dict:
    cat = get_catalog()
    c = cat.clips[clip_id]
    return {
        "clip_id": clip_id,
        "title": c["title"],
        "transcript": c["text"][character],
        "audio": audio_url(character, clip_id),
        "video": video_url(character, clip_id),
        "actions": c.get("actions", []),
        "safety": bool(c.get("safety")),
    }


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, fmt, *args):  # sade log
        sys.stderr.write("[server] " + (fmt % args) + "\n")

    def _json(self, obj, status=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self.path = "/web/index.html"
        elif path == "/api/config":
            cat = get_catalog()
            chars = {}
            for key, ch in cat.characters.items():
                chars[key] = {**ch, "loop_audio": audio_url(key, "BEKLEME"), "loop_video": video_url(key, "BEKLEME"),
                              "welcome": clip_payload("KARSILAMA", key),
                              "repeat": clip_payload("TEKRAR", key)}
            return self._json({
                "characters": chars,
                "llm": has_llm_key() and os.environ.get("ROUTER_MODE") != "rules",
                "model": current_model(),
            })
        elif not (path.startswith("/web/") or path.startswith("/klipler/")):
            return self.send_error(404)  # .env, src/ vb. dışarı açılmaz
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/route":
            return self.send_error(404)
        try:
            n = int(self.headers.get("Content-Length", "0"))
            req = json.loads(self.rfile.read(min(n, 10_000)) or b"{}")
        except (ValueError, json.JSONDecodeError):
            return self._json({"error": "geçersiz istek"}, 400)
        query = str(req.get("query", ""))[:MAX_QUERY]
        character = req.get("character") if req.get("character") in get_catalog().characters else "hayriye"
        last = req.get("last_clip") or None
        res = route(query, last_clip=last)
        res["clip"] = clip_payload(res["clip_id"], character)
        return self._json(res)


def main():
    load_env()
    port = int(os.environ.get("PORT", "8008"))
    srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    mode = f"hibrit (kural + {current_model()})" if has_llm_key() and os.environ.get("ROUTER_MODE") != "rules" else "yalnızca kural (API anahtarı yok)"
    print(f"Hayriye Abla hazır -> http://localhost:{port}  [{mode}]")
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
