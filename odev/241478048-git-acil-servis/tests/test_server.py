"""Sunucu testleri: gizli dosyalar sunulmaz, API sözleşmeye uygun yanıt verir, video sarılabilir."""

import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

import router
import server


@pytest.fixture(scope="module")
def base_url():
    server.Handler.llm = None
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def status(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(url, method=method, headers=headers or {}, data=data)
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, r.headers, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.headers, b""


@pytest.mark.parametrize("path", ["/.env", "/.env.example", "/src/router.py", "/server.py",
                                  "/tests/golden_eval.json", "/web/../server.py", "/media/../.env"])
def test_private_files_are_not_served(base_url, path):
    assert status(base_url + path)[0] == 404


@pytest.mark.parametrize("path", ["/", "/index.html", "/clips.json", "/web/app.js", "/media/IDLE_LOOP.mp4"])
def test_public_files_are_served(base_url, path):
    assert status(base_url + path)[0] == 200


def test_api_route_returns_contract(base_url):
    body = json.dumps({"query": "dalımı sildim"}).encode("utf-8")
    code, _, raw = status(base_url + "/api/route", "POST", {"Content-Type": "application/json"}, body)
    d = json.loads(raw)
    assert code == 200 and d["clip_id"] == "GIT_BRANCH_01"
    assert router.contract_errors(d) == []


def test_api_rejects_bad_json_and_huge_body(base_url):
    assert status(base_url + "/api/route", "POST", data=b"{bozuk")[0] == 400
    assert status(base_url + "/api/route", "POST", data=b"x" * 10_000)[0] == 413


def test_video_range_request_returns_206(base_url):
    code, headers, raw = status(base_url + "/media/IDLE_LOOP.mp4", headers={"Range": "bytes=10-19"})
    assert code == 206 and len(raw) == 10
    assert headers["Content-Range"].startswith("bytes 10-19/")
