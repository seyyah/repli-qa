"""JEV System One hybrid router: cache -> guard -> keywords -> LLM -> validation/fallback.

Every call returns the JSON contract defined in SPEC.md.
"""

from __future__ import annotations

import json
import sys
import time
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeout

from src import keywords
from src.catalog import Clip, load_catalog, routable_ids
from src.config import Settings, get_settings
from src.guard import check, has_git_signal
from src.llm import MAX_QUERY_CHARS, LLMError, OpenRouterClient
from src.textnorm import normalize

CONTRACT_KEYS = frozenset({"clip_id", "category", "confidence", "reason", "fallback", "layer", "latency_ms"})
LAYERS = frozenset({"guard", "keyword", "llm", "cache", "fallback"})
CACHE_SIZE = 512

_POOL = ThreadPoolExecutor(max_workers=4, thread_name_prefix="llm")


class Router:
    def __init__(self, catalog: dict[str, Clip], llm=None, use_cache: bool = True, timeout_ms: int = 2500):
        self.catalog = catalog
        self.llm = llm
        self.use_cache = use_cache
        self.timeout_s = timeout_ms / 1000
        self._allowed = routable_ids(catalog)
        self._cache: OrderedDict[str, dict] = OrderedDict()

    @property
    def model(self) -> str | None:
        return getattr(self.llm, "model", None)

    def clear_cache(self) -> None:
        self._cache.clear()

    def route(self, query) -> dict:
        t0 = time.perf_counter()
        text = query if isinstance(query, str) else ""
        norm = normalize(text[:MAX_QUERY_CHARS])

        cached = self._cache.get(norm) if self.use_cache else None
        if cached is not None:
            return self._finish({**cached, "layer": "cache"}, t0)

        decision, cacheable = self._decide(text[:MAX_QUERY_CHARS], norm)
        result = self._finish(decision, t0)
        if self.use_cache and cacheable:
            self._cache[norm] = {k: v for k, v in result.items() if k != "latency_ms"}
            while len(self._cache) > CACHE_SIZE:
                self._cache.popitem(last=False)
        return result

    # -- layers -----------------------------------------------------------

    def _decide(self, text: str, norm: str) -> tuple[dict, bool]:
        hit = check(norm)
        if hit:
            return self._make(hit.clip_id, 1.0, hit.reason, "guard"), True

        scores = keywords.score(norm, self.catalog)
        decided = keywords.decide(scores)
        if decided:
            clip_id, conf = decided
            return self._make(clip_id, conf, self._keyword_reason(norm, clip_id, scores), "keyword"), True

        if self.llm is None:
            return self._offline(norm, scores, "LLM yapılandırılmadı"), True

        try:
            choice = _POOL.submit(self.llm.choose, text, self.catalog).result(timeout=self.timeout_s)
        except FutureTimeout:
            return self._offline(norm, scores, f"LLM {int(self.timeout_s * 1000)} ms içinde yanıt vermedi (zaman aşımı)"), False
        except LLMError as exc:
            return self._offline(norm, scores, str(exc).rstrip(".")), False
        except Exception as exc:  # defensive: a client bug must never break routing
            return self._offline(norm, scores, f"LLM beklenmeyen hata: {type(exc).__name__}"), False

        if choice["clip_id"] not in self._allowed:
            return self._offline(norm, scores, f"LLM katalog dışı bir id döndürdü ({choice['clip_id'][:40]})"), False
        reason = choice["reason"] or "LLM bu klibi seçti."
        return self._make(choice["clip_id"], choice["confidence"], f"LLM ({self.model}): {reason}", "llm"), True

    def _offline(self, norm: str, scores: list[tuple[str, float]], why: str) -> dict:
        if scores:
            clip_id = scores[0][0]
            return self._make(clip_id, 0.4, f"{why}; en güçlü anahtar kelime adayı ({clip_id}) düşük güvenle seçildi.", "fallback")
        if has_git_signal(norm):
            return self._make("FB_BELIRSIZ", 0.5, f"{why}; Git ile ilgili ama durum belirsiz, daha fazla bilgi gerekli.", "fallback")
        return self._make("FB_KONU_DISI", 0.5, f"{why}; soruda Git ile ilgili bir ifade bulunamadı.", "fallback")

    def _keyword_reason(self, norm: str, clip_id: str, scores: list[tuple[str, float]]) -> str:
        phrases = [p for p in self.catalog[clip_id].keywords if p in norm]
        shown = ", ".join(f"'{p}'" for p in phrases[:4])
        second = f", en yakın aday {scores[1][0]} {scores[1][1]:g}" if len(scores) > 1 else ""
        return f"Anahtar ifadeler eşleşti: {shown} (puan {scores[0][1]:g}{second})."

    # -- contract ---------------------------------------------------------

    def _make(self, clip_id: str, confidence: float, reason: str, layer: str) -> dict:
        clip = self.catalog[clip_id]
        return {
            "clip_id": clip_id,
            "category": clip.category,
            "confidence": round(float(confidence), 2),
            "reason": reason,
            "fallback": clip.is_fallback,
            "layer": layer,
        }

    @staticmethod
    def _finish(decision: dict, t0: float) -> dict:
        return {**decision, "latency_ms": round((time.perf_counter() - t0) * 1000, 2)}


def validate_contract(obj: dict, catalog: dict[str, Clip]) -> list[str]:
    """Return a list of contract violations (empty list = valid)."""
    errors = []
    if set(obj) != CONTRACT_KEYS:
        return [f"alanlar hatalı: {sorted(set(obj) ^ CONTRACT_KEYS)}"]
    clip = catalog.get(obj["clip_id"])
    if clip is None or clip.kind == "loop":
        errors.append(f"geçersiz clip_id: {obj['clip_id']}")
    elif obj["category"] != clip.category:
        errors.append("category katalogla uyuşmuyor")
    conf = obj["confidence"]
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not 0 <= conf <= 1:
        errors.append("confidence 0-1 arası sayı olmalı")
    if not isinstance(obj["reason"], str) or not obj["reason"].strip():
        errors.append("reason boş olamaz")
    if not isinstance(obj["fallback"], bool) or (clip is not None and obj["fallback"] != clip.is_fallback):
        errors.append("fallback alanı klip türüyle tutarsız")
    if obj["layer"] not in LAYERS:
        errors.append(f"bilinmeyen layer: {obj['layer']}")
    lat = obj["latency_ms"]
    if isinstance(lat, bool) or not isinstance(lat, (int, float)) or lat < 0:
        errors.append("latency_ms negatif olmayan sayı olmalı")
    return errors


def make_router(settings: Settings | None = None, model: str | None = None, use_llm: bool = True) -> Router:
    settings = settings or get_settings()
    llm = None
    if use_llm and settings.api_key:
        llm = OpenRouterClient(settings.api_key, model or settings.model, settings.timeout_ms / 1000)
        if settings.llm_daily_budget > 0:
            from src.limits import BudgetedLLM
            llm = BudgetedLLM(llm, settings.llm_daily_budget)
    return Router(load_catalog(), llm, timeout_ms=settings.timeout_ms)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(make_router().route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
