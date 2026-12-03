"""LLM istemcisinin TOPLAM süre sınırı (SPEC §4: gecikme bütçesi 2,5 sn).

Hata (2026-12-03, gerçek Gemini ölçümünde yakalandı): urllib'in timeout'u her soket işlemine ayrı uygulanır; 2000 ms
sınırla 3069 ms süren istek görüldü. Bu testler yerel sahte sunucu kullanır, internete çıkmaz.
Çalıştırma:  python -m unittest discover -s tests -v
"""

import json
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from helpers import llm

MENU = [{"clip_id": "TEL01"}, {"clip_id": "NET01"}]
GOOD = {"choices": [{"message": {"content": '{"clip_id": "TEL01", "confidence": 0.9, "reason": "telefon"}'}}]}


class FakeAPI(BaseHTTPRequestHandler):
    mode = "ok"  # ok | drip | busy

    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        if self.mode == "busy":
            self.send_response(503)
            self.end_headers()
            return
        body = json.dumps(GOOD).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if self.mode == "drip":  # her bayt soket sınırının altında gelir: eski kod hiç zaman aşımına düşmezdi
            try:
                for b in body:
                    self.wfile.write(bytes([b]))
                    self.wfile.flush()
                    time.sleep(0.05)
            except OSError:
                pass  # istemci beklemeyi bıraktı
            return
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class TestDeadline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), FakeAPI)
        cls.server.daemon_threads = True
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/v1/chat/completions"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def client(self, mode, timeout_ms=400):
        FakeAPI.mode = mode
        return llm.ChatClient("test-key", "fake-model", timeout_ms=timeout_ms, api_url=self.url)

    def test_valid_response_still_parsed(self):
        out = self.client("ok").choose("telefon", MENU, ["TEL01"])
        self.assertEqual(out["clip_id"], "TEL01")

    def test_slow_drip_cut_at_total_deadline(self):
        # Gövde ~70 bayt × 50 ms ≈ 3,5 sn sürer; sınır 400 ms. Eski kod 3,5 sn bekliyordu.
        t0 = time.perf_counter()
        with self.assertRaises(llm.LLMError) as ctx:
            self.client("drip").choose("telefon", MENU, ["TEL01"])
        elapsed_ms = (time.perf_counter() - t0) * 1000
        self.assertEqual(ctx.exception.kind, "llm_timeout")
        self.assertLess(elapsed_ms, 400 + 250, f"toplam süre sınırı aşıldı: {elapsed_ms:.0f} ms")

    def test_overloaded_provider_is_http_error(self):
        # Gemini ücretsiz katmanı yoğunlukta 503 döndürüyor (2026-12-03 ölçümü); router bunu fallback'e çevirir.
        with self.assertRaises(llm.LLMError) as ctx:
            self.client("busy").choose("telefon", MENU, ["TEL01"])
        self.assertEqual(ctx.exception.kind, "llm_http_error")


if __name__ == "__main__":
    unittest.main()
