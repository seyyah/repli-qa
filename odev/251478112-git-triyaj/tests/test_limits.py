import threading

import pytest

from src.config import get_settings
from src.limits import BudgetedLLM, RateLimiter
from src.llm import LLMError


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


def test_rate_limiter_window():
    clock = Clock()
    rl = RateLimiter(3, window_s=60, clock=clock)
    assert [rl.allow("a") for _ in range(4)] == [True, True, True, False]
    assert rl.allow("b") is True  # separate key
    clock.t = 61
    assert rl.allow("a") is True


def test_rate_limiter_disabled_when_zero():
    rl = RateLimiter(0)
    assert all(rl.allow("a") for _ in range(1000))


class FakeLLM:
    model = "fake/m"

    def __init__(self):
        self.calls = 0

    def choose(self, query, catalog):
        self.calls += 1
        return {"clip_id": "KR01", "confidence": 1.0, "reason": "r"}


def test_budget_blocks_after_daily_limit_and_resets_next_day():
    clock = Clock(1_000_000)  # some UTC day
    inner = FakeLLM()
    llm = BudgetedLLM(inner, 2, clock=clock)
    assert llm.model == "fake/m"
    llm.choose("q", {})
    llm.choose("q", {})
    with pytest.raises(LLMError, match="kota"):
        llm.choose("q", {})
    assert inner.calls == 2 and llm.remaining() == 0
    clock.t += 86_400
    llm.choose("q", {})
    assert inner.calls == 3 and llm.remaining() == 1


def test_budget_is_thread_safe():
    inner = FakeLLM()
    llm = BudgetedLLM(inner, 50)
    errors = []

    def worker():
        for _ in range(20):
            try:
                llm.choose("q", {})
            except LLMError:
                errors.append(1)

    threads = [threading.Thread(target=worker) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    assert inner.calls == 50 and len(errors) == 50


def test_settings_deploy_values(tmp_path, monkeypatch):
    for k in ("HOST", "RATE_LIMIT_PER_MIN", "LLM_DAILY_BUDGET"):
        monkeypatch.delenv(k, raising=False)
    p = tmp_path / ".env"
    p.write_text("", encoding="utf-8")
    s = get_settings(p)
    assert s.host == "127.0.0.1" and s.rate_limit_per_min == 30 and s.llm_daily_budget == 0
    monkeypatch.setenv("HOST", "0.0.0.0")
    monkeypatch.setenv("LLM_DAILY_BUDGET", "300")
    s = get_settings(p)
    assert s.host == "0.0.0.0" and s.llm_daily_budget == 300


def test_make_router_wraps_llm_with_budget(tmp_path, monkeypatch):
    from src.router import make_router
    for k in ("OPENROUTER_API_KEY", "LLM_DAILY_BUDGET"):
        monkeypatch.delenv(k, raising=False)
    p = tmp_path / ".env"
    p.write_text("OPENROUTER_API_KEY=k\nLLM_DAILY_BUDGET=5\n", encoding="utf-8")
    r = make_router(get_settings(p))
    assert isinstance(r.llm, BudgetedLLM) and r.llm.remaining() == 5
