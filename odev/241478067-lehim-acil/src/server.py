"""Arayüz + /api/route sunucusu: python src/server.py -> http://localhost:8000"""

import argparse
import io
import json
import re
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from llm import from_env
from router import route

WEB = Path(__file__).resolve().parent.parent / "web"
MAX_BODY = 8192


class Handler(SimpleHTTPRequestHandler):
    llm = None

    def do_POST(self):
        if self.path != "/api/route":
            return self.send_error(404)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_BODY:
                raise ValueError
            query = json.loads(self.rfile.read(length))["query"]
        except (ValueError, KeyError, TypeError):
            return self.send_error(400)
        payload = json.dumps(route(query, llm=type(self).llm), ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def send_head(self):
        """Video döngüsü ve Safari için tek aralıklı Range desteği."""
        match = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        path = Path(self.translate_path(self.path))
        if not match or not path.is_file():
            return super().send_head()
        data = path.read_bytes()
        start = int(match[1])
        end = min(int(match[2] or len(data) - 1), len(data) - 1)
        if start > end:
            self.send_error(416)
            return None
        self.send_response(206)
        self.send_header("Content-Type", self.guess_type(str(path)))
        self.send_header("Content-Range", f"bytes {start}-{end}/{len(data)}")
        self.send_header("Content-Length", str(end - start + 1))
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        return io.BytesIO(data[start : end + 1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    Handler.llm = from_env()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), partial(Handler, directory=str(WEB)))
    mode = "kural + LLM" if Handler.llm else "yalnızca kural (LLM yapılandırılmadı)"
    print(f"Lehim Acil Servisi: http://localhost:{args.port}  [{mode}]")
    server.serve_forever()


if __name__ == "__main__":
    main()
