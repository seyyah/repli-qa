import http.client
import json
import threading

import pytest

from src.catalog import load_catalog
from src.router import Router, validate_contract
from src.server import make_server

CAT = load_catalog()


@pytest.fixture(scope="module")
def port():
    server = make_server(Router(CAT, None), 0)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_address[1]
    server.shutdown()


def request(port, method, path, body=None, headers=None):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    conn.request(method, path, body=body, headers=headers or {})
    resp = conn.getresponse()
    data = resp.read()
    conn.close()
    return resp, data


def test_index_served(port):
    resp, data = request(port, "GET", "/")
    assert resp.status == 200 and "text/html" in resp.getheader("Content-Type")
    assert b"<html" in data.lower()


def test_catalog_endpoint(port):
    resp, data = request(port, "GET", "/api/catalog")
    items = json.loads(data)
    assert resp.status == 200 and len(items) == len(CAT)
    kr01 = next(i for i in items if i["id"] == "KR01")
    assert kr01["video"] == "/clips/KR01.mp4" and kr01["kind"] == "answer" and kr01["transcript"]
    assert set(kr01) >= {"id", "category", "kind", "title", "transcript", "video", "poster"}


def test_route_endpoint_contract(port):
    body = json.dumps({"query": "merge conflict çıktı"}).encode()
    resp, data = request(port, "POST", "/api/route", body, {"Content-Type": "application/json"})
    got = json.loads(data)
    assert resp.status == 200 and validate_contract(got, CAT) == [] and got["clip_id"] == "BR01"


def test_bad_json_400(port):
    resp, _ = request(port, "POST", "/api/route", b"{bozuk", {"Content-Type": "application/json"})
    assert resp.status == 400
    resp, _ = request(port, "POST", "/api/route", b'{"q": 1}', {"Content-Type": "application/json"})
    assert resp.status == 400


def test_body_too_large_413(port):
    body = json.dumps({"query": "x" * 30000}).encode()
    resp, _ = request(port, "POST", "/api/route", body, {"Content-Type": "application/json"})
    assert resp.status == 413


def test_path_traversal_blocked(port):
    for path in ("/clips/../.env", "/clips/..%2F.env", "/clips/%2e%2e/src/config.py", "/../SPEC.md"):
        resp, _ = request(port, "GET", path)
        assert resp.status == 404, path


def test_unknown_route_404(port):
    assert request(port, "GET", "/api/yok")[0].status == 404


def test_video_served_with_range(port):
    resp, data = request(port, "GET", "/clips/KR01.mp4")
    assert resp.status == 200 and resp.getheader("Content-Type") == "video/mp4"
    assert resp.getheader("Accept-Ranges") == "bytes"
    size = len(data)
    resp, part = request(port, "GET", "/clips/KR01.mp4", headers={"Range": "bytes=100-199"})
    assert resp.status == 206 and len(part) == 100 and part == data[100:200]
    assert resp.getheader("Content-Range") == f"bytes 100-199/{size}"
    resp, tail = request(port, "GET", "/clips/KR01.mp4", headers={"Range": "bytes=-50"})
    assert resp.status == 206 and tail == data[-50:]


def test_health(port):
    resp, data = request(port, "GET", "/api/health")
    info = json.loads(data)
    assert resp.status == 200 and info["llm"] is False and "key" not in json.dumps(info).lower()


def test_negative_content_length_400(port):
    resp, _ = request(port, "POST", "/api/route", b"", {"Content-Type": "application/json", "Content-Length": "-1"})
    assert resp.status == 400


def test_long_query_truncated_not_rejected(port):
    body = json.dumps({"query": "reset --hard attım commitlerim gitti " + "a" * 5000}).encode()
    resp, data = request(port, "POST", "/api/route", body, {"Content-Type": "application/json"})
    assert resp.status == 200 and validate_contract(json.loads(data), CAT) == []


def test_rate_limit_429():
    server = make_server(Router(CAT, None), 0, rate_limit_per_min=2)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    port = server.server_address[1]
    body = json.dumps({"query": "merge conflict"}).encode()
    hdr = {"Content-Type": "application/json", "X-Forwarded-For": "203.0.113.7, 10.0.0.1"}
    codes = [request(port, "POST", "/api/route", body, hdr)[0].status for _ in range(3)]
    other = request(port, "POST", "/api/route", body, {"Content-Type": "application/json", "X-Forwarded-For": "198.51.100.2"})
    server.shutdown()
    assert codes == [200, 200, 429] and other[0].status == 200
