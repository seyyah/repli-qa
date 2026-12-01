"""Guvenli fallback testleri: bos girdi, konu disi, timeout, API hatasi, gecersiz clip_id ve dusuk guven."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import run_router_batch


def test_empty_and_short_messages_trigger_fallback():
    results = run_router_batch(
        [
            {"id": "e1", "query": ""},
            {"id": "e2", "query": "   "},
            {"id": "e3", "query": "a"},
            {"id": "e4", "query": "?"},
        ]
    )
    for r in results:
        assert r["decision"]["clip_id"] == "fallback-001"
        assert r["decision"]["category"] == "fallback"
        assert r["decision"]["fallback"] is True


def test_off_topic_query_triggers_fallback():
    res = run_router_batch([{"id": "ot1", "query": "Bugun hava durumu nasil ve kek tarifi"}])[0]
    assert res["decision"]["clip_id"] == "fallback-001"
    assert res["decision"]["fallback"] is True


def test_llm_timeout_triggers_safe_fallback(mock_openrouter_server):
    url, state = mock_openrouter_server
    state["delay_sec"] = 0.5
    state["body"] = {"choices": [{"message": {"content": "{}"}}]}

    res = run_router_batch(
        [
            {
                "id": "to1",
                "query": "Belirsiz ag sorunu",
                "options": {"forceLlm": True, "apiKey": "mock-key", "baseUrl": url, "timeoutMs": 60},
            }
        ]
    )[0]
    assert res["decision"]["clip_id"] == "fallback-001"
    assert res["decision"]["fallback"] is True
    assert res["meta"]["stage"] == "safe-fallback-llm"
    assert "zaman aşım" in res["decision"]["reason"].lower()


def test_llm_api_error_triggers_safe_fallback(mock_openrouter_server):
    url, state = mock_openrouter_server
    state["status"] = 502
    state["body"] = {"error": "Bad Gateway"}

    res = run_router_batch(
        [
            {
                "id": "err1",
                "query": "Belirsiz web sorunu",
                "options": {"forceLlm": True, "apiKey": "mock-key", "baseUrl": url},
            }
        ]
    )[0]
    assert res["decision"]["clip_id"] == "fallback-001"
    assert res["decision"]["fallback"] is True
    assert "HTTP 502" in res["decision"]["reason"]


def test_llm_invalid_clip_id_and_low_confidence_rejected(mock_openrouter_server):
    url, state = mock_openrouter_server

    state["status"] = 200
    state["body"] = {
        "choices": [
            {
                "message": {
                    "content": '{"clip_id":"non-existent-clip","category":"ssh","confidence":0.95,"reason":"Uydurma","fallback":false}'
                }
            }
        ]
    }
    r_bad_clip = run_router_batch(
        [
            {
                "id": "bad1",
                "query": "SSH kontrol",
                "options": {"forceLlm": True, "apiKey": "mock-key", "baseUrl": url},
            }
        ]
    )[0]
    assert r_bad_clip["decision"]["clip_id"] == "fallback-001"
    assert r_bad_clip["decision"]["fallback"] is True
    assert "reddedildi" in r_bad_clip["decision"]["reason"].lower()

    state["body"] = {
        "choices": [
            {
                "message": {
                    "content": '{"clip_id":"ssh-001","category":"ssh","confidence":0.30,"reason":"Dusuk guven.","fallback":false}'
                }
            }
        ]
    }
    r_low_conf = run_router_batch(
        [
            {
                "id": "low1",
                "query": "SSH kontrol",
                "options": {
                    "forceLlm": True,
                    "apiKey": "mock-key",
                    "baseUrl": url,
                    "confidenceThreshold": 0.6,
                },
            }
        ]
    )[0]
    assert r_low_conf["decision"]["clip_id"] == "fallback-001"
    assert r_low_conf["decision"]["fallback"] is True
    assert "güven skoru" in r_low_conf["decision"]["reason"].lower()
