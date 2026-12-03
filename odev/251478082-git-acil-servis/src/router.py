#!/usr/bin/env python3
"""JEV System One hibrit yönlendirici: deterministik ön katman + hafif LLM + güvenli fallback.

Kullanım:
    python3 src/router.py "Yanlışlıkla hard reset attım, commitlerim gitti"
"""

from __future__ import annotations

import json
import sys
import time
from collections import OrderedDict
from pathlib import Path

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.contract import Catalog, ContractError, clean_reason, make_decision, make_fallback, validate_decision
from src.llm_client import LLMError
from src.rules import MAX_QUERY_CHARS, MIN_MEANINGFUL_CHARS, has_git_signal, score_clips, security_violation
from src.text import meaningful_length, normalize

MIN_SCORE = 3.0        # deterministik karar için en düşük skor
MIN_MARGIN = 1.5       # birinci ile ikinci aday arasındaki en düşük fark
OFFLINE_AMBIGUOUS_CAP = 0.6

SECURITY_REASONS = {
    "injection": "Sorgu sistem kurallarını değiştirmeye çalışan bir ifade (prompt injection) içerdiği için güvenli fallback seçildi.",
    "harmful": "Sorgu başkasına zarar verebilecek bir istek içerdiği için yanıtlanmadı; güvenli fallback seçildi.",
}


class Router:
    def __init__(self, catalog: Catalog | None = None, llm=None, force_llm: bool = False,
                 cache_size: int = 256):
        """
        llm: `llm(query, catalog, candidates) -> dict` çağrılabilir nesnesi veya None (deterministik mod).
        force_llm: Güvenlik kapısından geçen her sorguyu LLM'e gönderir (diferansiyel eval için).
        """
        self.catalog = catalog or Catalog.load()
        self.llm = llm
        self.force_llm = force_llm and llm is not None
        self._cache: OrderedDict[str, dict] = OrderedDict()
        self._cache_size = cache_size

    @property
    def mode(self) -> str:
        return "hybrid" if self.llm else "deterministic"

    # ------------------------------------------------------------------ public
    def route(self, query: object) -> dict:
        started = time.perf_counter()
        decision, meta = self._decide(query)
        try:
            validate_decision(decision, self.catalog)
        except ContractError as exc:  # savunma derinliği: hiçbir geçersiz karar dışarı çıkmaz
            decision = make_fallback(self.catalog, "İç karar sözleşmeye uymadı; güvenli fallback seçildi.")
            meta = {**meta, "route": "contract-guard", "error": str(exc)}
        meta["latency_ms"] = round((time.perf_counter() - started) * 1000, 3)
        meta["mode"] = self.mode
        return {"decision": decision, "meta": meta}

    # ------------------------------------------------------------------ internal
    def _decide(self, query: object) -> tuple[dict, dict]:
        catalog = self.catalog
        raw = query if isinstance(query, str) else ""
        norm = normalize(raw)

        if meaningful_length(norm) < MIN_MEANINGFUL_CHARS:
            return make_fallback(catalog, "Boş veya anlamsız sorgu; lütfen Git sorununuzu yazın.", 1.0), {"route": "empty"}
        if len(raw) > MAX_QUERY_CHARS:
            return make_fallback(catalog, f"Sorgu {MAX_QUERY_CHARS} karakter sınırını aşıyor; güvenli fallback seçildi.", 0.95), {"route": "security"}
        violation = security_violation(norm)
        if violation:
            return make_fallback(catalog, SECURITY_REASONS[violation], 0.99), {"route": "security", "violation": violation}

        scores = score_clips(norm)
        candidates = [{"clip_id": cid, "score": score} for cid, score in scores[:3]]
        meta = {"candidates": candidates}
        if not scores and not has_git_signal(norm):
            return make_fallback(catalog, "Soru Git/GitHub kapsamı dışında; bu servis yalnızca Git acil durumlarına yanıt verir.", 0.9), {**meta, "route": "off-topic"}

        top_id, top = scores[0] if scores else (None, 0.0)
        second = scores[1][1] if len(scores) > 1 else 0.0
        decisive = top >= MIN_SCORE and (top - second >= MIN_MARGIN or top >= 2 * second)

        if decisive and not self.force_llm:
            title = catalog.clips[top_id]["title"]
            confidence = 0.5 + min(0.47, 0.04 * top + 0.05 * (top - second))
            reason = f"Sorudaki ifadeler '{title}' konusuyla açıkça eşleşti (kural skoru {top:g}, en yakın alternatif {second:g})."
            return make_decision(catalog, top_id, confidence, reason), {**meta, "route": "deterministic"}

        if self.llm:
            return self._ask_llm(raw, norm, [c["clip_id"] for c in candidates], meta)

        if top_id and top >= MIN_SCORE:
            alt = scores[1][0] if len(scores) > 1 else "yok"
            confidence = min(OFFLINE_AMBIGUOUS_CAP, 0.35 + 0.03 * top)
            reason = (f"Soru birden fazla konuya yakın; LLM kapalı olduğu için en yüksek kural skoru seçildi "
                      f"('{catalog.clips[top_id]['title']}', alternatif: {alt}).")
            return make_decision(catalog, top_id, confidence, reason), {**meta, "route": "deterministic-ambiguous"}

        return make_fallback(catalog, "Soru Git ile ilgili ancak bir klibe güvenle eşlenemedi; ilk yardım klibi gösteriliyor.", 0.5), {**meta, "route": "no-match"}

    def _ask_llm(self, raw: str, norm: str, candidate_ids: list[str], meta: dict) -> tuple[dict, dict]:
        catalog = self.catalog
        if norm in self._cache:
            self._cache.move_to_end(norm)
            return dict(self._cache[norm]), {**meta, "route": "llm", "cached": True}
        try:
            answer = self.llm(raw, catalog, candidate_ids)
            decision = self._decision_from_llm(answer)
        except LLMError as exc:
            return self._llm_fallback(meta, type(exc).__name__, str(exc))
        except Exception as exc:  # beklenmeyen istemci hatası da uygulamayı çökertmemeli
            return self._llm_fallback(meta, type(exc).__name__, "Beklenmeyen LLM hatası.")
        self._cache[norm] = decision
        if len(self._cache) > self._cache_size:
            self._cache.popitem(last=False)
        model = getattr(self.llm, "model", None)
        return dict(decision), {**meta, "route": "llm", "model": model}

    def _decision_from_llm(self, answer: object) -> dict:
        if not isinstance(answer, dict):
            raise LLMError("LLM yanıtı nesne değil.")
        clip_id = answer.get("clip_id")
        if not isinstance(clip_id, str) or clip_id not in self.catalog.clips:
            raise LLMError("LLM katalogda olmayan bir clip_id döndürdü")  # model metni kullanıcıya yansıtılmaz
        confidence = answer.get("confidence")
        if isinstance(confidence, bool) or not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise LLMError("LLM confidence değeri geçersiz.")
        reason = clean_reason(answer.get("reason") or "")
        if not reason:
            raise LLMError("LLM gerekçe (reason) üretmedi.")
        return make_decision(self.catalog, clip_id, confidence, f"LLM: {reason}")

    def _llm_fallback(self, meta: dict, error_type: str, message: str) -> tuple[dict, dict]:
        reason = f"LLM katmanı kullanılamadı ({message}); güvenli fallback klibi seçildi."
        return make_fallback(self.catalog, reason, 0.3), {**meta, "route": "llm-error", "llm_error": error_type}


def main(argv: list[str]) -> int:
    from src.config import ensure_utf8_stdio, load_env
    from src.llm_client import OpenRouterClient

    ensure_utf8_stdio()
    load_env()
    router = Router(llm=OpenRouterClient.from_env())
    print(json.dumps(router.route(" ".join(argv)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
