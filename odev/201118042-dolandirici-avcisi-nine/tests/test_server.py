import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import router  # noqa: E402
import server  # noqa: E402


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.replik_path = Path(cls.tmp.name) / "replikler.json"
        cls.catalog = router.attach_replikler(router.load_catalog(), {})
        handler = server.make_handler(cls.catalog, None, replik_path=cls.replik_path)
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.tmp.cleanup()

    def post(self, path, body):
        req = urllib.request.Request(self.base + path, data=body, headers={"Content-Type": "application/json"})
        return urllib.request.urlopen(req)

    def test_route_returns_valid_contract(self):
        res = json.loads(self.post("/api/route", json.dumps({"question": "kargonuz teslim edilemedi adres güncelle"}).encode()).read())
        self.assertEqual(res["clip_id"], "sahte_kargo")
        self.assertEqual(router.validate_contract(res, self.catalog), [])

    def test_bad_json_gives_400(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/route", b"{bozuk")
        self.assertEqual(ctx.exception.code, 400)

    def test_oversized_body_gives_413(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/route", b"x" * 5000)
        self.assertEqual(ctx.exception.code, 413)

    def test_public_catalog_hides_keywords_and_reports_replik_status(self):
        data = json.loads(urllib.request.urlopen(self.base + "/api/clips").read())
        self.assertGreaterEqual(len(data["clips"]), 12)
        for clip in data["clips"].values():
            self.assertNotIn("keywords", clip)
        self.assertEqual(data["replik_durumu"]["toplam"], 15)

    def test_unknown_path_and_traversal_give_404(self):
        for path in ["/yok", "/klipler/../router.py", "/klipler/yok.mp4", "/klipler/Kotu%20Ad.mp4"]:
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(self.base + path)
            self.assertEqual(ctx.exception.code, 404, path)

    def test_media_supports_range_requests(self):
        clip_dir = Path(server.ROOT) / "klipler"
        f = clip_dir / "zz_test_range.mp4"
        f.write_bytes(bytes(range(256)) * 4)
        try:
            full = urllib.request.urlopen(self.base + "/klipler/zz_test_range.mp4")
            self.assertEqual(full.headers["Accept-Ranges"], "bytes")
            self.assertEqual(len(full.read()), 1024)
            req = urllib.request.Request(self.base + "/klipler/zz_test_range.mp4", headers={"Range": "bytes=100-199"})
            part = urllib.request.urlopen(req)
            self.assertEqual(part.status, 206)
            self.assertEqual(part.headers["Content-Range"], "bytes 100-199/1024")
            self.assertEqual(part.read(), (bytes(range(256)) * 4)[100:200])
            req = urllib.request.Request(self.base + "/klipler/zz_test_range.mp4", headers={"Range": "bytes=5000-"})
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(req)
            self.assertEqual(ctx.exception.code, 416)
        finally:
            f.unlink()

    def test_klip_doldur_page_is_served(self):
        html = urllib.request.urlopen(self.base + "/klip-doldur").read().decode("utf-8")
        self.assertIn("Replik kliplerini doldur", html)

    def test_valid_replik_is_saved_and_attached(self):
        data = {"sahte_kargo": {"kaynak": "Test", "sahne": "s", "youtube": "https://youtu.be/dQw4w9WgXcQ",
                                "dosya": "", "baslangic": 10, "bitis": 18, "transkript": "replik", "neden": "uyuyor"}}
        res = json.loads(self.post("/api/replikler", json.dumps(data).encode()).read())
        self.assertTrue(res["ok"])
        self.assertEqual(res["replik_durumu"]["hazir"], 1)
        self.assertEqual(json.loads(self.replik_path.read_text(encoding="utf-8")), data)
        self.assertEqual(self.catalog["clips"]["sahte_kargo"]["replik"]["kaynak"], "Test")

    def test_invalid_replik_is_rejected_and_not_saved(self):
        before = self.replik_path.read_text(encoding="utf-8") if self.replik_path.exists() else None
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/replikler", json.dumps({"olmayan": {}}).encode())
        self.assertEqual(ctx.exception.code, 400)
        after = self.replik_path.read_text(encoding="utf-8") if self.replik_path.exists() else None
        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()
