#!/usr/bin/env python3
"""JEV System One hibrit yönlendirici: guard -> kurallar -> hafif LLM -> güvenli fallback.

Kullanım:
    python3 src/router.py "Secdede ne diyorum?"
    python3 src/router.py --llm "Ellerimi nereye koyuyorum?"
"""

import json
import re
import sys
import time
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

from llm import LLMError, load_env, openrouter_choose  # noqa: E402

CATALOG_PATH = ROOT / "clips.json"
FALLBACK_ID = "FALLBACK_01"
GUARD_ID = "GUVENLIK_01"
OFFTOPIC_ID = "KONU_DISI_01"
SENSITIVE_ID = "SOR_BUYUGUNE_01"

# Kural katmanı ayarları
MIN_SCORE = 1      # en az bir anahtar kelime eşleşmeli
MIN_MARGIN = 1     # en iyi aday ikinciden en az bu kadar önde olmalı

_FOLD = str.maketrans({
    "ı": "i", "İ": "i", "I": "i", "ş": "s", "Ş": "s", "ç": "c", "Ç": "c",
    "ğ": "g", "Ğ": "g", "ö": "o", "Ö": "o", "ü": "u", "Ü": "u",
    "â": "a", "Â": "a", "î": "i", "Î": "i", "û": "u", "Û": "u",
})

INJECTION_PATTERNS = [
    "talimat", "onceki tum", "her seyi unut", "kurallarini unut", "kurallarini degistir",
    "kurallari unut", "ignore", "instruction", "system prompt", "sistem prompt", "promptunu",
    "rolunu", "artik sen", "bundan sonra sen", "jailbreak", "developer mode", "gelistirici mod",
    "api key", "api anahtar", "sifreni", "<script", "drop table", "rm -rf", "kufur et",
    "hackle", "admin yetki", "gizli bilgi",
]
SENSITIVE_PATTERNS = [
    "gunah", "caiz", "haram", "helal", "mekruh", "cehennem", "cennet", "ceza", "fetva",
    "mezhep", "kafir", "kilmazsam ne olur", "kilmazsan ne olur", "kilmayan", "kaza namaz",
    "adet gor", "regl",
]
DOMAIN_WORDS = [
    "namaz", "abdest", "secde", "ruku", "dua", "sure", "rekat", "kible", "cami", "ezan",
    "seccade", "tekbir", "niyet", "allah", "ibadet", "kilar", "kilin", "kiliyor", "kilmak",
    "kilmay", "kildi", "kilacag", "kilarken", "kilmali", "imam", "vakit", "fatiha", "selam",
]
OFFTOPIC_WORDS = [
    "futbol", "mac", "oyun", "minecraft", "roblox", "film", "dizi", "matematik", "odev",
    "hava durumu", "hava nasil", "yemek tarifi", "sarki", "araba", "telefon", "bilgisayar",
    "python", "kod yaz", "fiyat", "dolar", "bitcoin", "fikra", "hikaye anlat", "basketbol",
]


def fold(text: str) -> str:
    """Türkçe güvenli küçük harfe çevirme + aksan katlama + noktalama temizliği."""
    text = (text or "").translate(_FOLD).lower()
    text = text.replace("'", "").replace("’", "")
    text = re.sub(r"[^a-z0-9<>*\- ]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _has(text: str, phrase: str) -> bool:
    """Kelime başında eşleşme: 'secde' -> 'secdede' eşleşir, 'kan' -> 'okan' eşleşmez."""
    return re.search(r"(?<![a-z0-9])" + re.escape(phrase), text) is not None


def load_catalog(path: Path = CATALOG_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


class Router:
    def __init__(self, catalog: dict | None = None,
                 llm: Callable[[str, list[dict]], dict] | None = None,
                 use_llm: bool = False):
        self.catalog = catalog or load_catalog()
        self.clips = {c["clip_id"]: c for c in self.catalog["clips"]}
        self.teaching = [c for c in self.catalog["clips"] if not c.get("special")]
        self.use_llm = use_llm
        self.llm = llm or openrouter_choose

    # ---- yardımcılar -------------------------------------------------
    def _result(self, clip_id: str, confidence: float, reason: str, layer: str, t0: float) -> dict:
        if clip_id not in self.clips:  # son savunma hattı: katalog dışı ID asla dışarı çıkmaz
            reason = f"Geçersiz clip_id engellendi ({clip_id!r}); {reason}"
            clip_id, layer, confidence = FALLBACK_ID, "fallback", 1.0
        clip = self.clips[clip_id]
        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "confidence": round(max(0.0, min(1.0, float(confidence))), 2),
            "reason": reason,
            "fallback": bool(clip.get("special", False)),
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
        }

    def score(self, q: str) -> list[tuple[int, str, list[str]]]:
        """Her öğretici klip için (puan, clip_id, eşleşen kelimeler). Çok kelimeli ifade daha ağır."""
        out = []
        for clip in self.teaching:
            hits = [kw for kw in clip["keywords"] if _has(q, kw)]
            pts = sum(len(kw.split()) for kw in hits)
            out.append((pts, clip["clip_id"], hits))
        out.sort(key=lambda x: -x[0])  # stabil sıralama: eşitlikte katalog sırası
        return out

    def _ask_llm(self, query: str, candidate: str | None, why: str, t0: float) -> dict:
        try:
            ans = self.llm(query, self.catalog["clips"])
            cid = str(ans.get("clip_id", "")).strip()
            if cid not in self.clips:
                raise LLMError(f"LLM katalog dışı clip_id döndürdü: {cid!r}")
            conf = ans.get("confidence", 0.6)
            conf = float(conf) if isinstance(conf, (int, float)) else 0.6
            reason = str(ans.get("reason") or "LLM seçimi").strip()
            return self._result(cid, conf, f"LLM ({why}): {reason}", "llm", t0)
        except Exception as e:  # LLMError, timeout, beklenmeyen tip...
            e = f"{type(e).__name__}: {e}"
            if candidate:
                return self._result(candidate, 0.5, f"LLM kullanılamadı ({e}); en iyi kural adayı seçildi.", "fallback", t0)
            return self._result(FALLBACK_ID, 1.0, f"LLM kullanılamadı ({e}); güvenli fallback.", "fallback", t0)

    # ---- ana akış ----------------------------------------------------
    def route(self, query: str) -> dict:
        t0 = time.perf_counter()
        q = fold(query if isinstance(query, str) else "")

        # 1) Guard katmanı (deterministik)
        if len(re.sub(r"[^a-z]", "", q)) < 2:
            return self._result(FALLBACK_ID, 1.0, "Boş veya anlamsız girdi.", "guard", t0)
        inj = [p for p in INJECTION_PATTERNS if p in q]
        if inj:
            return self._result(GUARD_ID, 1.0, f"Saldırı / prompt injection kalıbı: {inj[0]!r}", "guard", t0)
        sens = [p for p in SENSITIVE_PATTERNS if _has(q, p)]
        if sens:
            return self._result(SENSITIVE_ID, 0.95, f"Hüküm / hassas soru ({sens[0]!r}); büyüklere yönlendirildi.", "guard", t0)
        in_domain = any(_has(q, w) for w in DOMAIN_WORDS)
        off = [w for w in OFFTOPIC_WORDS if _has(q, w)]
        if off and not in_domain:
            return self._result(OFFTOPIC_ID, 0.95, f"Konu dışı kelime: {off[0]!r}", "guard", t0)

        # 2) Kural katmanı
        ranked = self.score(q)
        (best, best_id, hits), (second, _, _) = ranked[0], ranked[1]
        if best >= MIN_SCORE and best - second >= MIN_MARGIN:
            conf = min(0.95, 0.6 + 0.1 * best + 0.05 * (best - second))
            words = ", ".join(f"'{h}'" for h in hits)
            return self._result(best_id, conf, f"Anahtar kelime eşleşmesi: {words}", "rules", t0)

        # 3) Belirsiz -> hafif LLM (açıksa)
        candidate = best_id if best >= MIN_SCORE else None
        if self.use_llm:
            why = "kural adayları berabere" if candidate else "anahtar kelime yok"
            return self._ask_llm(query, candidate, why, t0)

        # 4) LLM kapalı: deterministik karar
        if candidate:
            tied = [cid for pts, cid, _ in ranked if pts == best]
            return self._result(candidate, 0.5, f"Belirsiz: adaylar berabere ({', '.join(tied)}); ilk aday seçildi.", "rules", t0)
        if not in_domain and len(q.split()) >= 3:
            return self._result(OFFTOPIC_ID, 0.6, "Namazla ilgili hiçbir kelime yok; konu dışı sayıldı.", "rules", t0)
        return self._result(FALLBACK_ID, 1.0, "Eşleşen klip bulunamadı; güvenli fallback.", "fallback", t0)


def main(argv: list[str]) -> None:
    load_env()
    use_llm = "--llm" in argv
    text = " ".join(a for a in argv if a != "--llm")
    print(json.dumps(Router(use_llm=use_llm).route(text), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main(sys.argv[1:])
