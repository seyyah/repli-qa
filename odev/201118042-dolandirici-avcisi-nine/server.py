"""Dolandırıcı Avcısı Nine yerel sunucusu (yalnızca standart kütüphane).

Çalıştır: python3 server.py
  http://127.0.0.1:8000             -> uygulama
  http://127.0.0.1:8000/klip-doldur -> replik kliplerini seçme ve kaydetme sayfası
"""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import router
from eval_runner import load_env

ROOT = Path(__file__).parent
MAX_BODY = 4096
MAX_REPLIK_BODY = 64 * 1024
_KLIP_PATH = re.compile(r"^/klipler/([a-z0-9_-]+\.(mp4|webm|mp3))$")
_MIME = {"mp4": "video/mp4", "webm": "video/webm", "mp3": "audio/mpeg"}
_RANGE = re.compile(r"^bytes=(\d*)-(\d*)$")


def public_catalog(catalog):
    """Tarayıcıya anahtar kelimeleri göndermeden klip ve replik verisini verir."""
    clips = {cid: {k: v for k, v in c.items() if k != "keywords"} for cid, c in catalog["clips"].items()}
    ready = sum(router.replik_hazir(c.get("replik")) for c in
                [catalog["bekleme"], *catalog["clips"].values(), catalog["fallback"]])
    return {"fallback": catalog["fallback"], "bekleme": catalog["bekleme"], "clips": clips,
            "replik_durumu": {"hazir": ready, "toplam": len(router.replik_slots(catalog))}}


def make_handler(catalog, llm_call, replik_path=None):
    replik_path = Path(replik_path or ROOT / "replikler.json")

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status, body, ctype="application/json; charset=utf-8"):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)

        def _read_json(self, limit):
            length = int(self.headers.get("Content-Length", "0"))
            if length > limit:
                return None, (413, {"error": "govde cok buyuk"})
            try:
                return json.loads(self.rfile.read(length) or b"{}"), None
            except (ValueError, UnicodeDecodeError):
                return None, (400, {"error": "gecersiz JSON"})

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path in ("/", "/index.html"):
                self._send(200, (ROOT / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif path == "/klip-doldur":
                self._send(200, (ROOT / "klip_doldur.html").read_bytes(), "text/html; charset=utf-8")
            elif path == "/api/clips":
                self._send(200, public_catalog(catalog))
            else:
                m = _KLIP_PATH.match(path)
                f = ROOT / "klipler" / m.group(1) if m else None
                if f and f.is_file():
                    self._send_media(f.read_bytes(), _MIME[m.group(2)])
                else:
                    self._send(404, {"error": "bulunamadi"})

        def _send_media(self, data, ctype):
            """Tarayıcının videoda ileri sarabilmesi için HTTP Range (206) destekler."""
            size = len(data)
            rng = _RANGE.match(self.headers.get("Range", ""))
            if not rng:
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Accept-Ranges", "bytes")
                self.send_header("Content-Length", str(size))
                self.end_headers()
                self.wfile.write(data)
                return
            start = int(rng.group(1)) if rng.group(1) else max(0, size - int(rng.group(2) or 0))
            end = int(rng.group(2)) if rng.group(1) and rng.group(2) else size - 1
            end = min(end, size - 1)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            chunk = data[start:end + 1]
            self.send_response(206)
            self.send_header("Content-Type", ctype)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(len(chunk)))
            self.end_headers()
            self.wfile.write(chunk)

        def do_POST(self):
            if self.path == "/api/route":
                payload, err = self._read_json(MAX_BODY)
                if err:
                    return self._send(*err)
                question = payload.get("question", "") if isinstance(payload, dict) else ""
                return self._send(200, router.route(question, llm_call=llm_call, catalog=catalog))
            if self.path == "/api/replikler":
                payload, err = self._read_json(MAX_REPLIK_BODY)
                if err:
                    return self._send(*err)
                errors = router.validate_replikler(payload, catalog)
                if errors:
                    return self._send(400, {"error": "gecersiz replik", "hatalar": errors})
                tmp = replik_path.with_suffix(".tmp")
                tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
                tmp.replace(replik_path)
                router.attach_replikler(catalog, payload)
                return self._send(200, {"ok": True, "replik_durumu": public_catalog(catalog)["replik_durumu"]})
            return self._send(404, {"error": "bulunamadi"})

        def log_message(self, fmt, *args):
            pass

    return Handler


def load_catalog_with_replikler(replik_path=None):
    catalog = router.load_catalog()
    data = router.load_replikler(replik_path)
    errors = router.validate_replikler(data, catalog)
    if errors:
        print("UYARI: replikler.json gecersiz, klipler videosuz oynatilacak:")
        for e in errors:
            print("  -", e)
        data = {}
    return router.attach_replikler(catalog, data)


def main():
    load_env()
    catalog = load_catalog_with_replikler()
    llm_call = router.default_llm_call()
    port = int(os.environ.get("PORT", "8000"))
    mode = "kural + LLM" if llm_call else "yalnizca kurallar (OPENROUTER_API_KEY yok)"
    durum = public_catalog(catalog)["replik_durumu"]
    print(f"Dolandirici Avcisi Nine: http://127.0.0.1:{port}  [{mode}]")
    print(f"Replik klipleri: {durum['hazir']}/{durum['toplam']} hazir  ->  http://127.0.0.1:{port}/klip-doldur")
    ThreadingHTTPServer(("127.0.0.1", port), make_handler(catalog, llm_call)).serve_forever()


if __name__ == "__main__":
    main()
