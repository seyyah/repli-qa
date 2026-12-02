import asyncio
import json
from unittest.mock import AsyncMock

import httpx
import pytest

from eval import accepted, evaluate, load_cases, summarize
from llm_client import Completion, OpenRouter
from router import MAX_QUERY, route, selection
from schemas import FALLBACK_ID, valid_response

AMBIGUOUS = "Git geçmişini düzenlemek için ne yapabilirim?"
CHOICE = selection("git-status", .92, "Bir klip seçildi.")


def run(text, provider=None):
    return asyncio.run(route(text, provider))


@pytest.mark.parametrize(("text", "expected"), [
    ("", "empty"), (" \t\n", "empty"), ("x" * (MAX_QUERY + 1), "too_long"),
    ("Kitap önerir misin?", "out_of_scope"), ("git revert veya git reset", "ambiguous"),
])
def test_early_fallback_skips_llm(text, expected):
    provider = AsyncMock()
    envelope = run(text, provider)
    assert envelope["result"]["clip_id"] == FALLBACK_ID
    assert envelope["meta"]["decision"] == expected
    assert not envelope["meta"]["llm_attempted"]
    provider.complete.assert_not_called()


@pytest.mark.parametrize(("text", "clip"), [
    ("MERGE---CONFLICT!!", "git-merge-conflict"),
    ("YaNlIŞ DAL'a commit atmışım.", "git-wrong-branch"),
    ("HEAD DETACHED at abc12", "git-detached-head"),
    ("[rejected] master -> master (non-fast-forward)", "git-push-rejected"),
    ("Git durumuna baktım: git status ve merge conflict hatası", "git-merge-conflict"),
    ("Yanlış dala commit attım ve cherry-pick için yardım istiyorum.", "git-wrong-branch"),
    ("Git reset --hard yaptım.", "git-reflog"),
    ("Git'te önceki HEAD konumuna nereden bakılır?", "git-reflog"),
])
def test_deterministic_routes_skip_provider(text, clip):
    provider = AsyncMock()
    envelope = run(text, provider)
    assert valid_response(envelope["result"])
    assert envelope["result"]["clip_id"] == clip
    assert envelope["meta"]["source"] == "deterministic"
    assert envelope["meta"]["latency_ms"] >= 0
    provider.complete.assert_not_called()


def test_keyword_uses_word_boundaries():
    envelope = run("Konserde Mustash dinledim.")
    assert envelope["meta"]["decision"] == "out_of_scope"


def test_missing_credentials(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    monkeypatch.setenv("OPENROUTER_MODEL", "test/model")
    assert OpenRouter.from_env(None) is None
    assert run(AMBIGUOUS)["meta"]["decision"] == "unconfigured"


def test_llm_success_hides_model_generated_reason():
    provider = AsyncMock()
    provider.complete.return_value = Completion(json.dumps({**CHOICE, "reason": "<b>metin</b>"}), 36, .0002)
    envelope = run(AMBIGUOUS, provider)
    assert envelope["result"]["clip_id"] == "git-status"
    assert "<b>" not in envelope["result"]["reason"]
    assert envelope["meta"]["source"] == "llm"
    assert envelope["meta"]["llm_attempted"]
    assert envelope["meta"]["tokens"] == 36
    assert envelope["meta"]["cost"] == .0002
    provider.complete.assert_awaited_once_with(AMBIGUOUS)


@pytest.mark.parametrize(("raw", "decision"), [
    ("not JSON", "invalid_json"), ('{"clip_id":"x","clip_id":"y"}', "invalid_json"),
    (json.dumps({**CHOICE, "clip_id": "invented"}), "invalid_schema"),
    (json.dumps({**CHOICE, "category": "merge"}), "invalid_schema"),
    ('{"clip_id":"git-status"}', "invalid_schema"),
    (json.dumps({**CHOICE, "confidence": .69}), "low_confidence"),
    (json.dumps(selection(FALLBACK_ID, .7, "Belirsiz.")), "model_fallback"),
])
def test_invalid_model_output_uses_valid_fallback(raw, decision):
    provider = AsyncMock()
    provider.complete.return_value = Completion(raw)
    envelope = run(AMBIGUOUS, provider)
    assert envelope["meta"]["decision"] == decision
    assert valid_response(envelope["result"])
    assert envelope["result"]["fallback"] is True


async def with_fake_http(handler):
    transport = httpx.MockTransport(handler)
    async with httpx.AsyncClient(transport=transport) as client:
        return await route(AMBIGUOUS, OpenRouter(client, "test-key", "test/model", 100))


@pytest.mark.parametrize(("case", "decision"), [
    ("network", "network"), ("timeout", "timeout"), ("rate", "rate_limit"),
    ("server", "upstream"), ("bad-body", "upstream_format"),
])
def test_provider_failures(case, decision):
    requests = []

    async def handler(request):
        requests.append(request)
        if case == "network":
            raise httpx.ConnectError("broken", request=request)
        if case == "timeout":
            await asyncio.sleep(5)
        if case == "bad-body":
            return httpx.Response(200, text="invalid")
        return httpx.Response(429 if case == "rate" else 503)

    envelope = asyncio.run(with_fake_http(handler))
    assert len(requests) == 1
    assert envelope["result"]["clip_id"] == FALLBACK_ID
    assert envelope["meta"]["decision"] == decision
    assert envelope["meta"]["latency_ms"] < 2500


def test_provider_request_roles_and_usage():
    async def handler(request):
        data = json.loads(request.content)
        assert request.url.host == "openrouter.ai"
        assert request.headers["authorization"] == "Bearer test-key"
        assert data["model"] == "test/model"
        assert data["messages"][0]["role"] == "system"
        assert AMBIGUOUS not in data["messages"][0]["content"]
        assert data["messages"][1] == {"role": "user", "content": AMBIGUOUS}
        assert data["response_format"]["type"] == "json_object"
        assert "tools" not in data
        return httpx.Response(200, json={
            "choices": [{"message": {"content": json.dumps(CHOICE)}}],
            "usage": {"total_tokens": 42, "cost": .0001},
        })

    envelope = asyncio.run(with_fake_http(handler))
    assert envelope["meta"]["source"] == "llm"
    assert envelope["meta"]["tokens"] == 42


def test_offline_golden_thresholds_and_repeats():
    rows = asyncio.run(evaluate(load_cases(), None))
    metrics = summarize(rows)
    assert len(rows) == 40
    assert metrics["repeat"] == 1
    assert metrics["calls"] == 0
    assert accepted(metrics)


def test_compare_table_on_same_cases_with_two_injected_models():
    from eval import compare_table

    good = AsyncMock()
    good.complete.side_effect = lambda query: Completion(json.dumps(
        selection("git-revert", .9, "Paylaşılan değişiklik.") if "Herkesin" in query
        else selection(FALLBACK_ID, .9, "Belirsiz.")
    ), 10, .0001)
    other = AsyncMock()
    other.complete.return_value = Completion(json.dumps(selection(FALLBACK_ID, .9, "Belirsiz.")), 15)
    cases = load_cases()
    rows_a = asyncio.run(evaluate(cases, good))
    rows_b = asyncio.run(evaluate(cases, other))
    calls_a = [r["id"] for r in rows_a if r["meta"]["llm_attempted"]]
    calls_b = [r["id"] for r in rows_b if r["meta"]["llm_attempted"]]
    assert calls_a == calls_b and calls_a
    assert summarize(rows_a)["top"] > summarize(rows_b)["top"]
    result_table = compare_table([("model-a", rows_a), ("model-b", rows_b)])
    assert f"{10 * len(calls_a)} ({len(calls_a)}/{len(calls_a)})" in result_table[2]
