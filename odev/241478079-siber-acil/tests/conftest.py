"""Pytest fixture tanimlari."""

import json
import threading
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest


@pytest.fixture
def mock_openrouter_server():
    """Testler icin yerel sahte OpenRouter API sunucusu baslatir."""
    state = {"status": 200, "delay_sec": 0.0, "body": {}}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            if length:
                self.rfile.read(length)
            if state["delay_sec"] > 0:
                time.sleep(state["delay_sec"])
            try:
                self.send_response(state["status"])
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps(state["body"]).encode("utf-8"))
            except (BrokenPipeError, ConnectionAbortedError):
                pass

        def log_message(self, format, *args):
            return

    server = HTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}/v1/chat/completions", state
    finally:
        server.shutdown()
        server.server_close()
