import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from time import perf_counter
from urllib.parse import urlencode, urlsplit

from provider import configured_model
from router import CATALOG, route, video_search_query

ROOT = Path(__file__).resolve().parent


def load_env():
    path = ROOT / ".env"
    if path.is_file():
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() in {"OPENROUTER_API_KEY", "OPENROUTER_MODEL"}:
                os.environ.setdefault(key.strip(), value.strip())


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        name = urlsplit(path).path
        allowed = {"/": ROOT / "web/index.html", "/app.js": ROOT / "web/app.js",
                   "/style.css": ROOT / "web/style.css", "/media/bekleme.mp3": ROOT / "media/bekleme.mp3"}
        allowed.update({c["media"]: ROOT / c["media"].lstrip("/") for c in CATALOG.values()})
        return str(allowed.get(name, ROOT / "web/not-found"))

    def reply(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/api/route":
            return self.reply(404, {"error": "Uç nokta bulunamadı."})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 4096:
                raise ValueError
            body = json.loads(self.rfile.read(size))
            question = body["question"]
            vehicle = body.get("vehicle")
            if not isinstance(question, str):
                raise ValueError
            if vehicle is not None and (
                not isinstance(vehicle, dict)
                or set(vehicle) != {"brand", "model", "year"}
                or not all(isinstance(v, str) and 0 < len(v.strip()) <= 60 for v in vehicle.values())
                or not vehicle["year"].isascii() or not vehicle["year"].isdigit()
                or not 1886 <= int(vehicle["year"]) <= 2100
            ):
                raise ValueError
        except (ValueError, KeyError, TypeError, AttributeError):
            return self.reply(400, {"error": "Soruyu ve araç bilgilerini kontrol et."})
        start = perf_counter()
        result = route(question, self.server.model, vehicle)
        elapsed = round((perf_counter() - start) * 1000, 2)
        clip = CATALOG[result["clip_id"]]
        video_search_url = None
        search = video_search_query(question, result, vehicle)
        if search:
            params = urlencode({"search_query": search})
            video_search_url = "https://www.youtube.com/results?" + params
            result["reason"] = "Bu soruya uygun yerel klip bulunamadı. YouTube'da arayabilirsin."
        self.reply(200, {"decision": result, "latency_ms": elapsed,
                         "needs_vehicle": result["reason"].startswith("Araç bilgisi gerekli.") or bool(video_search_url and not vehicle),
                         "video_search_url": video_search_url,
                         "clip": {k: clip[k] for k in ("title", "transcript", "media")}})


if __name__ == "__main__":
    load_env()
    with ThreadingHTTPServer(("127.0.0.1", 8765), Handler) as server:
        server.model = configured_model()
        print("Garaj Rehberi  http://127.0.0.1:8765", flush=True)
        server.serve_forever()
