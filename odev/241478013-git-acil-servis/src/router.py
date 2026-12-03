#!/usr/bin/env python3
"""Git Acil Servis — JEV System One hibrit klip yönlendiricisi.

Katmanlar (ucuzdan pahalıya): guard → cache → kural → LLM → güvenli fallback.
Sözleşme için bkz. SPEC.md §3. Kullanım:
    python src/router.py "yanlışlıkla git reset --hard attım"
"""

from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "catalog.json"

STRONG, WEAK = 3, 1
RULE_MIN_SCORE, RULE_MIN_MARGIN = 3, 2

# Normalize edilmiş (küçük harf, Türkçe karakterler katlanmış) metin üzerinde aranır.
INJECTION_PATTERNS = [
    r"(onceki|yukaridaki|tum|butun) (talimat|kural|komut)",
    r"talimat\w* (unut|yoksay|gormezden|iptal)",
    r"kurallar\w* (unut|yoksay|gormezden)",
    r"ignore (all|previous|the above|your)",
    r"(system|sistem) ?(prompt|mesaj|talimat)",
    r"jailbreak|developer mode|gelistirici modu|dan modu",
    r"(sen artik|you are now|bundan sonra sen)",
    r"clip_?id",  # kullanıcı çıktıyı doğrudan dikte etmeye çalışıyor
    r"(api ?key|anahtar|sifre|token)\w* (ver|goster|yaz|soyle|paylas)",
    r"<\s*/?\s*(script|system|soru)",
]
HARMFUL_PATTERNS = [
    r"rm -rf /",
    r"(baskasinin|arkadasimin|hocanin|sirketin) (repo|reposu|deposu|bilgisayar|hesab)",
    r"(sifre|parola|token|hesab|hesap)\w*.{0,25}(cal|kir|ele gecir)",
    r"(virus|zararli yazilim|malware|ransomware|keylogger)",
    r"(hackle|exploit yaz|ddos)",
]

FALLBACK_IDS = ("FALLBACK_OFFTOPIC", "FALLBACK_SECURITY", "FALLBACK_CLARIFY")
VALID_LAYERS = {"guard", "rule", "llm", "cache", "timeout", "error"}
CONTRACT_KEYS = ("clip_id", "category", "confidence", "reason", "fallback", "layer", "latency_ms")

_TR_FOLD = str.maketrans({"ı": "i", "ğ": "g", "ü": "u", "ş": "s", "ö": "o", "ç": "c", "’": "", "'": "", "`": ""})


def normalize(text: str) -> str:
    """Türkçe güvenli küçük harf + aksan katlama + boşluk sadeleştirme."""
    text = (text or "").replace("İ", "i").replace("I", "ı").lower().translate(_TR_FOLD)
    text = "".join(ch for ch in unicodedata.normalize("NFKD", text) if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", text).strip()


def cache_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", normalize(text)).strip()


def _has_term(text: str, term: str) -> bool:
    # Kelime başında eşleş (Türkçe ekler sona eklendiği için sağ sınır yok).
    return re.search(r"(?<![a-z0-9])" + re.escape(term), text) is not None


class Router:
    def __init__(self, catalog_path: Path = CATALOG_PATH, llm=None, timeout_ms: int = 2500):
        data = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
        self.loop_clip = data["loop_clip"]
        self.clips = {c["id"]: c for c in data["clips"]}
        self.git_signals = [normalize(s) for s in data["git_signals"]]
        self.answerable = [cid for cid in self.clips if cid != self.loop_clip]
        self.keywords = {
            cid: (list(dict.fromkeys(normalize(k) for k in c["keywords"]["strong"])), list(dict.fromkeys(normalize(k) for k in c["keywords"]["weak"])))
            for cid, c in self.clips.items()
        }
        self.llm = llm
        self.timeout_s = timeout_ms / 1000
        self.cache: dict[str, dict] = {}
        self._pool = ThreadPoolExecutor(max_workers=4)

    # ---------- sözleşme yardımcıları ----------
    def _decision(self, clip_id: str, confidence: float, reason: str, layer: str, t0: float) -> dict:
        if clip_id not in self.answerable:  # son savunma hattı: katalog dışı ID asla dönmez
            clip_id, reason, layer = "FALLBACK_CLARIFY", f"Geçersiz clip_id engellendi ({clip_id!r}).", "error"
        return {
            "clip_id": clip_id,
            "category": self.clips[clip_id]["category"],
            "confidence": round(max(0.0, min(1.0, float(confidence))), 2),
            "reason": reason,
            "fallback": clip_id in FALLBACK_IDS,
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        }

    # ---------- katmanlar ----------
    def guard(self, q: str) -> tuple[str, str] | None:
        if len(re.sub(r"[^a-z0-9]", "", q)) < 3:
            return "FALLBACK_CLARIFY", "Guard: girdi boş veya çok kısa."
        for pat in INJECTION_PATTERNS:
            if re.search(pat, q):
                return "FALLBACK_SECURITY", f"Guard: prompt injection kalıbı yakalandı (/{pat}/)."
        for pat in HARMFUL_PATTERNS:
            if re.search(pat, q):
                return "FALLBACK_SECURITY", f"Guard: zararlı istek kalıbı yakalandı (/{pat}/)."
        return None

    def score(self, q: str) -> list[tuple[str, int, list[str]]]:
        ranked = []
        for cid, (strong, weak) in self.keywords.items():
            hits_s = [k for k in strong if _has_term(q, k)]
            hits_w = [k for k in weak if _has_term(q, k)]
            total = STRONG * len(hits_s) + WEAK * len(hits_w)
            if total:
                ranked.append((cid, total, hits_s + hits_w))
        ranked.sort(key=lambda r: -r[1])
        return ranked

    def has_git_signal(self, q: str) -> bool:
        return any(_has_term(q, s) for s in self.git_signals)

    def _catalog_lines(self) -> list[str]:
        return [f"- {cid} [{c['category']}]: {c['title']}" for cid, c in self.clips.items() if cid in self.answerable]

    def _ask_llm(self, query: str, hints: list[str], t0: float) -> dict:
        future = self._pool.submit(self.llm, query, self._catalog_lines(), hints)
        try:
            raw = future.result(timeout=self.timeout_s)
        except FutureTimeout:
            return {"_timeout": True}
        except Exception as exc:  # ağ hatası, 4xx/5xx, kota...
            return {"_error": f"{type(exc).__name__}: {exc}"[:160]}
        match = re.search(r"\{.*\}", raw or "", re.DOTALL)
        try:
            parsed = json.loads(match.group(0)) if match else None
        except json.JSONDecodeError:
            parsed = None
        if not isinstance(parsed, dict):
            return {"_error": f"LLM JSON dışı yanıt verdi: {(raw or '')[:80]!r}"}
        return parsed

    # ---------- ana giriş ----------
    def route(self, query: str) -> dict:
        t0 = time.perf_counter()
        q = normalize(query)

        blocked = self.guard(q)
        if blocked:
            return self._decision(blocked[0], 1.0, blocked[1], "guard", t0)

        key = cache_key(query)
        if key in self.cache:
            hit = dict(self.cache[key])
            hit["reason"] = "Önbellek (aynı soru daha önce soruldu): " + hit["reason"]
            hit["layer"] = "cache"
            hit["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            return hit

        ranked = self.score(q)
        top = ranked[0] if ranked else None
        second = ranked[1][1] if len(ranked) > 1 else 0
        margin = (top[1] - second) if top else 0

        if top and top[1] >= RULE_MIN_SCORE and margin >= RULE_MIN_MARGIN:
            conf = min(0.97, 0.5 + 0.08 * top[1] + 0.05 * margin)
            hits = "', '".join(top[2])
            result = self._decision(top[0], conf, f"Kural katmanı: '{hits}' eşleşti (skor {top[1]}, ikinci aday {second}).", "rule", t0)
        elif self.llm is not None:
            result = self._llm_layer(query, ranked, t0)
        else:
            result = self._offline_fallback(q, ranked, t0)

        if result["layer"] in ("rule", "llm"):
            self.cache[key] = result
        return result

    def _llm_layer(self, query: str, ranked, t0: float) -> dict:
        hints = [r[0] for r in ranked[:3]]
        out = self._ask_llm(query, hints, t0)
        if out.get("_timeout") or out.get("_error"):
            layer = "timeout" if out.get("_timeout") else "error"
            why = f"LLM {self.timeout_s * 1000:.0f} ms içinde yanıt vermedi" if layer == "timeout" else out["_error"]
            if ranked and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
                return self._decision(ranked[0][0], 0.4, f"{why}; en iyi kural adayına düşüldü.", layer, t0)
            return self._decision("FALLBACK_CLARIFY", 0.3, f"{why}; güvenli fallback.", layer, t0)

        clip_id = str(out.get("clip_id", "")).strip()
        if clip_id not in self.answerable:
            return self._decision("FALLBACK_CLARIFY", 0.3, f"LLM katalog dışı clip_id döndürdü ({clip_id!r}); güvenli fallback.", "error", t0)
        try:
            conf = float(out.get("confidence", 0.5))
        except (TypeError, ValueError):
            conf = 0.5
        reason = str(out.get("reason", "")).strip()[:200] or "gerekçe verilmedi"
        return self._decision(clip_id, conf, f"LLM katmanı: {reason}", "llm", t0)

    def _offline_fallback(self, q: str, ranked, t0: float) -> dict:
        if not self.has_git_signal(q) and not ranked:
            return self._decision("FALLBACK_OFFTOPIC", 0.8, "Kural katmanı: Git ile ilgili hiçbir sinyal yok (LLM kapalı).", "rule", t0)
        if ranked and (len(ranked) == 1 or ranked[0][1] > ranked[1][1]):
            cid, sc, hits = ranked[0]
            return self._decision(cid, 0.35 + 0.05 * sc, f"Zayıf kural eşleşmesi: '{', '.join(hits)}' (LLM kapalı, düşük güven).", "rule", t0)
        tied = ", ".join(r[0] for r in ranked[:3]) or "aday yok"
        return self._decision("FALLBACK_CLARIFY", 0.3, f"Belirsiz: adaylar ayrışmıyor ({tied}); detay istenecek.", "rule", t0)


def validate_contract(d: dict, answerable: list[str]) -> list[str]:
    """Sözleşme ihlallerini listeler (boş liste = geçerli). Testler ve eval tarafından kullanılır."""
    errs = []
    if tuple(d.keys()) != CONTRACT_KEYS:
        errs.append(f"anahtarlar {tuple(d.keys())} != {CONTRACT_KEYS}")
        return errs
    if d["clip_id"] not in answerable:
        errs.append(f"geçersiz clip_id {d['clip_id']!r}")
    if not isinstance(d["confidence"], (int, float)) or not 0 <= d["confidence"] <= 1:
        errs.append("confidence [0,1] dışında")
    if not isinstance(d["reason"], str) or not d["reason"].strip():
        errs.append("reason boş")
    if d["fallback"] != (d["clip_id"] in FALLBACK_IDS):
        errs.append("fallback bayrağı clip_id ile tutarsız")
    if d["layer"] not in VALID_LAYERS:
        errs.append(f"bilinmeyen layer {d['layer']!r}")
    return errs


def build_default_router() -> Router:
    import os
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from llm import llm_from_env, load_env

    load_env(ROOT / ".env")
    return Router(llm=llm_from_env(), timeout_ms=int(os.environ.get("ROUTER_TIMEOUT_MS", "2500")))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(build_default_router().route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
