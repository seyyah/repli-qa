"""Yerel sunucu: yalnızca arayüzün ihtiyaç duyduğu dosyalar sunulur (izinli liste).

Hata (2026-12-03): yasaklı liste ham yolun "/.env" ile başlamasına bakıyordu; Windows büyük/küçük harfe duyarsız
olduğu ve yol sonradan çözüldüğü için /.ENV, /%2Eenv ve /klipler/../.env API anahtarını veriyordu.
Ağ gerektirmez (127.0.0.1, rastgele port).  Çalıştırma:  python -m unittest discover -s tests -v
"""

import http.client
import importlib.util
import threading
import unittest
from functools import partial
from http.server import ThreadingHTTPServer

from helpers import ROOT

spec = importlib.util.spec_from_file_location("hayri_server", ROOT / "server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
server.ROUTER = server.Router(llm_client=None)  # .env'deki anahtarla gerçek API'ye gitmesin


class TestStaticAllowlist(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), partial(server.Handler, directory=str(ROOT)))
        cls.httpd.daemon_threads = True
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def request(self, path, method="GET"):
        conn = http.client.HTTPConnection("127.0.0.1", self.httpd.server_port, timeout=5)
        conn.putrequest(method, path, skip_accept_encoding=True)  # yol olduğu gibi gönderilir (normalize edilmez)
        conn.endheaders()
        r = conn.getresponse()
        r.read()
        conn.close()
        return r.status

    def test_ui_files_served(self):
        for path in ("/", "/index.html", "/catalog.json", "/klipler/LOOP01.mp4", "/klipler/hayri.jpg"):
            self.assertEqual(self.request(path), 200, path)
        self.assertEqual(self.request("/api/route?q=telefon"), 200)

    def test_secrets_and_sources_hidden(self):
        for path in ("/.env", "/.ENV", "/%2Eenv", "/%2eENV", "/klipler/../.env", "/klipler/%2E%2E/.env",
                     "/.env.example", "/src/router.py", "/SRC/router.py", "/Tests/golden_eval.json",
                     "/README.md", "/server.py", "/araclar/klip_uret.py", "/klipler/", "/KLIPLER/LOOP01.mp4"):
            for method in ("GET", "HEAD"):
                self.assertEqual(self.request(path, method), 404, f"{method} {path}")


if __name__ == "__main__":
    unittest.main()
