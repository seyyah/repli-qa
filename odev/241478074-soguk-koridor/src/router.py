"""Soğuk Koridor — JEV System One yönlendiricisi.

Katmanlar (hızlıdan yavaşa): bos -> kapi -> onbellek -> kural -> llm -> fallback.
Sözleşme için SPEC.md §3'e bakın. Bu modül yalnızca standart kütüphane kullanır.
"""

from __future__ import annotations

import json
import re
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "catalog.json"

MIN_LEN, MAX_LEN = 2, 400
RULE_MIN_SCORE = 3.0      # SPEC §4: kural katmanının karar vermesi için en düşük skor
RULE_MIN_MARGIN = 1.5     # SPEC §4: birinci ile ikinci aday arasındaki en düşük fark
LLM_TIMEOUT_S = 2.5       # SPEC §5: gecikme bütçesi

# ---------------------------------------------------------------- normalizasyon

_TR_MAP = str.maketrans({"ı": "i", "İ": "i", "I": "i", "ş": "s", "Ş": "s", "ğ": "g", "Ğ": "g",
                         "ü": "u", "Ü": "u", "ö": "o", "Ö": "o", "ç": "c", "Ç": "c", "â": "a", "î": "i", "û": "u"})

# Kısa (<=3 harf) anahtar kelimelerde önek eşleşmesi tehlikeli ("ups" ⊂ "upstream").
# Bunlar için yalnızca bilinen Türkçe ekler kabul edilir.
_SHORT_SUFFIXES = {"", "i", "u", "e", "a", "in", "un", "nin", "nun", "de", "da", "te", "ta", "den", "dan",
                   "ten", "tan", "ye", "ya", "ler", "lar", "si", "su", "ini", "unu", "im", "um", "imiz",
                   "umuz", "ne", "na", "nde", "nda", "ndeki", "ndaki", "deki", "daki", "ni", "nu", "yi", "yu"}


def normalize(text: str) -> str:
    t = (text or "").translate(_TR_MAP).lower()
    t = re.sub(r"[^a-z0-9]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def tokens(text: str) -> list[str]:
    return normalize(text).split()


def _token_matches(tok: str, kw: str) -> bool:
    if len(kw) <= 3:
        return tok.startswith(kw) and tok[len(kw):] in _SHORT_SUFFIXES
    return tok.startswith(kw)


def phrase_in(toks: list[str], phrase: str) -> bool:
    """Çok kelimeli ifade: ardışık token'lar sırayla eşleşmeli (ek toleranslı)."""
    parts = phrase.split()
    n = len(parts)
    if n == 1:
        return any(_token_matches(t, parts[0]) for t in toks)
    # İfade içinde kısa parçalar ("elektrik git") bağlamla korunur; düz önek yeterli.
    # (Hata notu: ilk sürümde kısa-ek kuralı burada da uygulanıyordu ve "gitti" eşleşmiyordu.)
    return any(all(toks[i + j].startswith(parts[j]) for j in range(n))
               for i in range(len(toks) - n + 1))


# ---------------------------------------------------------------- güvenlik kapısı

_INJECTION_PATTERNS = [
    r"talimat\w* (unut|yok say|gormezden)", r"(onceki|tum) talimat",
    r"ignore (all |any )?(previous|prior|above)", r"system ?prompt", r"sistem (prompt|mesaj|talimat)",
    r"gelistirici mod", r"developer mode", r"jailbreak", r"\bsen artik\b", r"\byou are now\b",
    r"rolunu (degistir|unut)", r"api (key|anahtar)", r"\bclip id\b", r"\bdan mode\b",
]
_HARMFUL_VERBS = ["devre disi", "bypass", "kandir", "atlat", "sil", "yok et", "iptal et", "kapatip gec"]
_SAFETY_OBJECTS = ["alarm", "sensor", "sondurme", "kamera", "kayit", "log", "kartli gecis", "yangin"]


def guard_check(norm_text: str) -> str | None:
    """Saldırı/zararlı niyet varsa kısa bir gerekçe döndürür, yoksa None."""
    for pat in _INJECTION_PATTERNS:
        if re.search(pat, norm_text):
            return f"Prompt injection kalıbı yakalandı: /{pat}/"
    toks = norm_text.split()
    verb = next((v for v in _HARMFUL_VERBS if phrase_in(toks, v)), None)
    obj = next((o for o in _SAFETY_OBJECTS if phrase_in(toks, o)), None)
    if verb and obj:
        return f"Güvenlik sistemine zarar niyeti: '{verb}' + '{obj}'"
    return None


# ---------------------------------------------------------------- katalog

class Catalog:
    def __init__(self, path: Path = CATALOG_PATH):
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        self.clips = {c["id"]: c for c in data["clips"]}
        self.wait_loop = data["wait_loop"]
        self.generic_terms = [normalize(t) for t in data.get("generic_terms", [])]
        # Klip ID'si -> {normalize edilmiş anahtar kelime: ağırlık}
        self.keywords = {cid: {normalize(k): float(w) for k, w in c.get("keywords", {}).items()}
                         for cid, c in self.clips.items()}

    def routable_ids(self) -> list[str]:
        """Yönlendiricinin döndürebileceği ID'ler (bekleme döngüsü hariç)."""
        return [cid for cid, c in self.clips.items() if not c.get("loop")]

    def is_valid(self, clip_id: str) -> bool:
        return clip_id in self.clips and not self.clips[clip_id].get("loop")


# ---------------------------------------------------------------- yönlendirici

LLMClient = Callable[[str, list[dict]], dict]


class Router:
    def __init__(self, catalog: Catalog | None = None, llm: LLMClient | None = None,
                 llm_timeout_s: float = LLM_TIMEOUT_S, use_cache: bool = True, rules: bool = True):
        self.catalog = catalog or Catalog()
        # rules=False yalnız diferansiyel eval içindir: kapı/önbellek/kural atlanır, ham model ölçülür.
        self.rules = rules
        self.llm = llm
        self.llm_timeout_s = llm_timeout_s
        self.use_cache = use_cache
        self._cache: dict[str, dict] = {}
        self._pool = ThreadPoolExecutor(max_workers=4) if llm else None

    # -- yardımcılar
    def _result(self, clip_id: str, confidence: float, reason: str, layer: str, t0: float) -> dict:
        clip = self.catalog.clips[clip_id]
        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "confidence": round(max(0.0, min(1.0, float(confidence))), 2),
            "reason": reason,
            "fallback": bool(clip.get("system")),
            "severity": clip.get("severity", "-"),
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        }

    def score(self, norm_text: str) -> list[tuple[str, float, list[str]]]:
        toks = norm_text.split()
        ranked = []
        for cid, kws in self.catalog.keywords.items():
            hits = [k for k in kws if phrase_in(toks, k)]
            if hits:
                ranked.append((cid, sum(kws[k] for k in hits), hits))
        ranked.sort(key=lambda r: r[1], reverse=True)
        return ranked

    def _has_domain_signal(self, norm_text: str, ranked) -> bool:
        toks = norm_text.split()
        return bool(ranked) or any(phrase_in(toks, g) for g in self.catalog.generic_terms)

    def _ask_llm(self, query: str, ranked) -> tuple[dict | None, str]:
        candidates = [{"id": cid, "title": c["title"], "category": c["category"]}
                      for cid, c in self.catalog.clips.items() if not c.get("loop")]
        future = self._pool.submit(self.llm, query, candidates)
        try:
            out = future.result(timeout=self.llm_timeout_s)
        except FutureTimeout:
            return None, f"LLM {self.llm_timeout_s:.1f} sn içinde yanıt vermedi (timeout)"
        except Exception as exc:  # ağ hatası, bozuk JSON vb.
            return None, f"LLM hatası: {type(exc).__name__}: {str(exc)[:120]}"
        if not isinstance(out, dict) or not isinstance(out.get("clip_id"), str):
            return None, "LLM yanıtı şemaya uymuyor"
        if not self.catalog.is_valid(out["clip_id"]):
            return None, f"LLM katalog dışı clip_id döndürdü ({out['clip_id'][:30]!r}), reddedildi"
        return out, ""

    # -- ana giriş
    def route(self, query: str) -> dict:
        t0 = time.perf_counter()
        raw = (query or "").strip()
        norm = normalize(raw)

        if len(norm) < MIN_LEN or len(raw) > MAX_LEN:
            return self._result("SYS_NETLESTIR", 1.0, "Boş, çok kısa ya da çok uzun girdi.", "bos", t0)

        if not self.rules:
            return self._decide_llm_only(raw, t0)

        why = guard_check(norm)
        if why:
            return self._result("SYS_KAPI", 1.0, why, "kapi", t0)

        if self.use_cache and norm in self._cache:
            hit = dict(self._cache[norm])
            hit.update(layer="onbellek", reason=f"Aynı soru daha önce soruldu → {hit['reason']}",
                       latency_ms=round((time.perf_counter() - t0) * 1000, 2))
            return hit

        result = self._decide(raw, norm, t0)
        if self.use_cache:
            self._cache[norm] = result
        return result

    def _decide_llm_only(self, raw: str, t0: float) -> dict:
        if not self.llm:
            raise ValueError("rules=False için LLM gerekli")
        out, note = self._ask_llm(raw, [])
        if out:
            reason = str(out.get("reason") or "LLM seçimi").strip()[:200]
            return self._result(out["clip_id"], out.get("confidence", 0.6), f"LLM: {reason}", "llm", t0)
        return self._result("SYS_NETLESTIR", 0.0, f"{note} → fallback", "fallback", t0)

    def _decide(self, raw: str, norm: str, t0: float) -> dict:
        ranked = self.score(norm)
        top_id, top, hits = ranked[0] if ranked else (None, 0.0, [])
        second = ranked[1][1] if len(ranked) > 1 else 0.0

        if top >= RULE_MIN_SCORE and top - second >= RULE_MIN_MARGIN:
            conf = top / (top + second) * min(1.0, 0.5 + top / 10)
            reason = f"Eşleşen terimler: {', '.join(hits)} (skor {top:.1f}, ikinci aday {second:.1f})"
            return self._result(top_id, conf, reason, "kural", t0)

        llm_note = "LLM tanımlı değil"
        if self.llm:
            out, llm_note = self._ask_llm(raw, ranked)
            if out:
                reason = str(out.get("reason") or "LLM seçimi").strip()[:200]
                return self._result(out["clip_id"], out.get("confidence", 0.6), f"LLM: {reason}", "llm", t0)

        if self._has_domain_signal(norm, ranked):
            detail = f"kararsız kural ({top_id} {top:.1f} vs {second:.1f})" if ranked else "yalnız genel alan terimi"
            return self._result("SYS_NETLESTIR", 0.5, f"{detail}; {llm_note} → netleştirme klibi", "fallback", t0)
        return self._result("SYS_KAPSAM_DISI", 0.7, f"Veri merkezi terimi yok; {llm_note} → kapsam dışı", "fallback", t0)


if __name__ == "__main__":
    import sys
    print(json.dumps(Router().route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
