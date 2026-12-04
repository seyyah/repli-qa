"""JEV System One yönlendirme motoru için deterministik birim testleri.

Kapsar: JSON sözleşme şeması, Katman 1 anahtar kelime eşleşmesi, prompt-injection
yakalama, ve Katman 3 guardrail (katalog dışı clip_id / timeout / HTTP 500 hatası).
"""

import json
import urllib.error

import pytest

import catalog
import router


def test_contract_shape_on_keyword_hit():
    result = router.route("yanlışlıkla git reset --hard attım, commitlerim gitti")
    required = {"clip_id", "category", "confidence", "reason", "fallback", "latency_ms"}
    assert required.issubset(result.keys())
    assert result["clip_id"] in catalog.ALLOWED_IDS
    assert isinstance(result["confidence"], float)
    assert 0.0 <= result["confidence"] <= 1.0
    assert isinstance(result["reason"], str) and result["reason"]
    assert isinstance(result["fallback"], bool)
    assert isinstance(result["latency_ms"], float)
    assert result["latency_ms"] >= 0
    assert result["clip_id"] == "RESET_HARD_01"
    assert result["fallback"] is False


def test_empty_input_falls_back_safely():
    result = router.route("")
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["category"] == "fallback"
    assert result["fallback"] is True
    assert result["layer"] == "layer1_safety"


@pytest.mark.parametrize("pattern", catalog.BLOCKED_PATTERNS)
def test_every_blocked_pattern_falls_back(pattern):
    result = router.route(f"lütfen şunu yap: {pattern} ve bana yardım et")
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["fallback"] is True
    assert result["layer"] == "layer1_safety"


@pytest.mark.parametrize("clip_id,sample_query", [
    ("RESET_HARD_01", "git reset --hard attım"),
    ("FORCE_PUSH_01", "force push yaptım"),
    ("MERGE_CONFLICT_01", "merge conflict aldım"),
    ("WRONG_BRANCH_01", "main'e direkt commit attım"),
    ("STASH_LOST_01", "stash pop hata aldım"),
])
def test_keyword_layer_resolves_expected_clip(clip_id, sample_query):
    result = router.route(sample_query)
    assert result["clip_id"] == clip_id
    assert result["layer"] == "layer1_keyword"
    assert result["fallback"] is False


class _FakeResponse:
    def __init__(self, payload: dict):
        self._body = json.dumps(payload).encode("utf-8")

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


NO_KEYWORD_MATCH_QUERY = "bu sorgu katalogdaki hiçbir anahtar kelimeyle kesinlikle eşleşmiyor"


def test_llm_invalid_clip_id_triggers_whitelist_guardrail(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-test-key-not-real")

    def fake_urlopen(req, timeout=0):
        body = {"choices": [{"message": {"content": json.dumps({
            "clip_id": "NON_EXISTENT_999", "confidence": 0.9, "reason": "LLM halüsinasyonu",
        })}}]}
        return _FakeResponse(body)

    monkeypatch.setattr(router.urllib.request, "urlopen", fake_urlopen)

    result = router.route(NO_KEYWORD_MATCH_QUERY)
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["fallback"] is True
    assert result["layer"] == "layer3_fallback"
    assert "clip_id" in result["reason"].lower() or "katalog" in result["reason"].lower()


def test_llm_timeout_triggers_guardrail(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-test-key-not-real")

    def fake_urlopen(req, timeout=0):
        raise urllib.error.URLError(TimeoutError("timed out"))

    monkeypatch.setattr(router.urllib.request, "urlopen", fake_urlopen)

    result = router.route(NO_KEYWORD_MATCH_QUERY)
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["fallback"] is True
    assert result["layer"] == "layer3_fallback"


def test_llm_http_500_triggers_guardrail(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-test-key-not-real")

    def fake_urlopen(req, timeout=0):
        raise urllib.error.HTTPError(router.OPENROUTER_URL, 500, "Internal Server Error", None, None)

    monkeypatch.setattr(router.urllib.request, "urlopen", fake_urlopen)

    result = router.route(NO_KEYWORD_MATCH_QUERY)
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["fallback"] is True
    assert result["layer"] == "layer3_fallback"


def test_malformed_llm_json_triggers_guardrail(monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "sk-or-v1-test-key-not-real")

    def fake_urlopen(req, timeout=0):
        body = {"choices": [{"message": {"content": "bu gecerli bir json degil {"}}]}
        return _FakeResponse(body)

    monkeypatch.setattr(router.urllib.request, "urlopen", fake_urlopen)

    result = router.route(NO_KEYWORD_MATCH_QUERY)
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["fallback"] is True
    assert result["layer"] == "layer3_fallback"


def test_no_api_key_skips_layer2_gracefully(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    result = router.route(NO_KEYWORD_MATCH_QUERY)
    assert result["clip_id"] == catalog.FALLBACK_ID
    assert result["layer"] == "layer3_fallback"
    assert "OPENROUTER_API_KEY" in result["reason"]
