#!/usr/bin/env python3
"""FlowRep yerel web sunucusu ve /api/route uç noktası."""

import json
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from router import CATALOG, route  # noqa: E402


class FlowRepHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/route":
            params = parse_qs(parsed.query)
            q = params.get("q", [""])[0]
            result = route(q)
            body = json.dumps(result, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/catalog":
            body = json.dumps(CATALOG, ensure_ascii=False).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


def main():
    port = 8051
    server = ThreadingHTTPServer(("127.0.0.1", port), FlowRepHandler)
    print(f"FlowRep calisiyor -> http://127.0.0.1:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()