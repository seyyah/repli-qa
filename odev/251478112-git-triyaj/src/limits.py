"""Protection for a publicly hosted demo: per-client rate limit and a daily LLM call budget."""

from __future__ import annotations

import threading
import time
from collections import defaultdict, deque

from src.llm import LLMError


class RateLimiter:
    """Sliding-window limiter: at most `limit` events per `window_s` per key. limit=0 disables it."""

    def __init__(self, limit: int, window_s: float = 60.0, clock=time.monotonic):
        self.limit = limit
        self.window_s = window_s
        self.clock = clock
        self._events: dict[str, deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        if self.limit <= 0:
            return True
        now = self.clock()
        with self._lock:
            events = self._events[key]
            while events and now - events[0] >= self.window_s:
                events.popleft()
            if len(events) >= self.limit:
                return False
            events.append(now)
            if len(self._events) > 10_000:  # forget idle clients
                for k in [k for k, v in self._events.items() if not v]:
                    del self._events[k]
            return True


class BudgetedLLM:
    """Wraps an LLM client; after `daily_limit` calls in a UTC day it raises LLMError (router falls back)."""

    def __init__(self, inner, daily_limit: int, clock=time.time):
        self.inner = inner
        self.daily_limit = daily_limit
        self.clock = clock
        self._day = None
        self._used = 0
        self._lock = threading.Lock()

    @property
    def model(self) -> str | None:
        return getattr(self.inner, "model", None)

    def _roll(self) -> None:
        day = int(self.clock() // 86_400)
        if day != self._day:
            self._day, self._used = day, 0

    def remaining(self) -> int:
        with self._lock:
            self._roll()
            return max(0, self.daily_limit - self._used)

    def choose(self, query: str, catalog) -> dict:
        with self._lock:
            self._roll()
            if self._used >= self.daily_limit:
                raise LLMError("Günlük LLM kotası doldu; yalnızca kural katmanı kullanılıyor.")
            self._used += 1
        return self.inner.choose(query, catalog)
