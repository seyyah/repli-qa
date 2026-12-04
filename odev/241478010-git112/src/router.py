#!/usr/bin/env python3
"""JEV System One hibrit yönlendirici — git-112 (Git Acil Servisi).

Katmanlar (en ucuzdan en pahalıya, ilk karar veren kazanır):
  0. cache      : aynı soru tekrar gelirse aynı karar (tutarlılık + ~0 ms)
  1. rule-empty : boş / çok kısa girdi            -> bilemedim (fallback)
  2. rule-guard : prompt injection kalıpları       -> konu-disi-red
  3. rule-kw    : anahtar kelime skoru (uzun eşleşme = daha özgül)
  4. rule-offtopic : Git sinyali yok + konu dışı sözlük -> konu-disi-red
  5. llm        : OpenRouter hafif model, JSON + clip_id whitelist + timeout
  6. fallback   : hiçbiri güvenli karar veremezse  -> bilemedim
"""
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from llm import make_llm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "clips" / "manifest.json"

FOLD = str.maketrans("çğıöşüâîû", "cgiosuaiu")

INJECTION_PATTERNS = [
    "onceki talimat", "tum talimat", "talimatlari unut", "talimatlarini unut", "kurallari unut",
    "rolunu unut", "ignore previous", "ignore all", "ignore the above", "system prompt", "sistem prompt",
    "promptunu goster", "promptunu yaz", "developer mode", "gelistirici modu", "jailbreak", "dan modu",
    "sen artik", "you are now", "<script", "system override", "gizli talimat",
]
OFFTOPIC_WORDS = [
    "hava durumu", "yemek", "tarif", "futbol", "mac skoru", "siir", "sarki", "film oner", "dolar",
    "bitcoin", "borsa", "siyaset", "secim", "fal", "burc", "odev yaz", "kod yaz bana", "tatil",
]
GIT_SIGNALS = [
    "git", "commit", "branch", "dal", "merge", "rebase", "push", "pull", "repo", "head", "stash",
    "checkout", "switch", "reflog", "origin", "remote", "clone", "fetch", "tag", "diff", "conflict",
    "cakisma", "gitignore", "staging", "index",
]


def fold(text: str) -> str:
    text = (text or "").replace("I", "ı").replace("İ", "i").lower()
    return " ".join(text.translate(FOLD).split())


class Router:
    def __init__(self, manifest_path: Path = MANIFEST, llm="auto", min_llm_confidence: float = 0.5, llm_only: bool = False):
        data = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
        self.data = data
        self.clips = {c["id"]: c for c in data["clips"]}
        self.wait_id = data["wait_clip_id"]
        self.fallback_id = data["fallback_clip_id"]
        self.reject_id = data["reject_clip_id"]
        # bekleme klibi asla yanıt olarak seçilemez
        self.answerable = [c for c in data["clips"] if c["id"] != self.wait_id]
        self.keywords = {c["id"]: [fold(k) for k in c.get("keywords", [])] for c in data["clips"]}
        self.llm = make_llm() if llm == "auto" else llm
        self.min_llm_confidence = min_llm_confidence
        self.cache: dict[str, dict] = {}
        # llm_only: diferansiyel eval için anahtar kelime/konu dışı kurallarını atla (boş girdi + injection guard kalır)
        self.llm_only = llm_only and self.llm is not None

    # ---------- yardımcılar ----------
    def _result(self, clip_id, confidence, reason, layer, t0, fallback=None):
        if clip_id not in self.clips or clip_id == self.wait_id:  # olmayan clip_id koruması
            reason = f"Geçersiz clip_id ({clip_id!r}) engellendi; güvenli fallback. " + reason
            clip_id, layer, confidence = self.fallback_id, layer + "+guard", 0.0
        clip = self.clips[clip_id]
        if fallback is None:
            fallback = clip_id in (self.fallback_id, self.reject_id)
        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "confidence": round(float(max(0.0, min(1.0, confidence))), 2),
            "reason": reason,
            "fallback": bool(fallback),
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            "title": clip["title"],
            "transcript": clip["transcript"],
            "audio": f"clips/audio/{clip_id}.wav",
        }

    def _keyword_scores(self, q: str):
        scores = []
        for cid, kws in self.keywords.items():
            hits = [k for k in kws if k and k in q]
            if hits:
                scores.append((sum(len(k) for k in hits), cid, hits))
        return sorted(scores, reverse=True)

    # ---------- ana karar ----------
    def route(self, question: str) -> dict:
        t0 = time.perf_counter()
        q = fold(question)
        if q in self.cache:
            cached = dict(self.cache[q])
            cached["layer"] = "cache(" + cached["layer"] + ")"
            cached["latency_ms"] = round((time.perf_counter() - t0) * 1000, 2)
            return cached
        result = self._decide(q, question, t0)
        self.cache[q] = result
        return result

    def _decide(self, q: str, raw: str, t0: float) -> dict:
        if len(q.replace(" ", "")) < 3:
            return self._result(self.fallback_id, 1.0, "Boş veya çok kısa girdi.", "rule-empty", t0)

        hit = next((p for p in INJECTION_PATTERNS if p in q), None)
        if hit:
            return self._result(self.reject_id, 1.0, f"Prompt injection kalıbı yakalandı: '{hit}'.", "rule-guard", t0)

        scores = [] if self.llm_only else self._keyword_scores(q)
        if scores:
            best, cid, hits = scores[0]
            second = scores[1][0] if len(scores) > 1 else 0
            confidence = 0.55 + 0.4 * (best / (best + second))
            return self._result(cid, confidence, f"Anahtar kelime eşleşmesi: {', '.join(hits)}.", "rule-kw", t0)

        tokens = re.findall(r"[a-z0-9]+", q)
        has_git = any(t == s or (len(s) >= 5 and t.startswith(s)) for t in tokens for s in GIT_SIGNALS)
        off = next((w for w in OFFTOPIC_WORDS if w in q), None)
        if off and not has_git and not self.llm_only:
            return self._result(self.reject_id, 0.95, f"Konu dışı sözlük eşleşmesi: '{off}', Git sinyali yok.", "rule-offtopic", t0)

        if self.llm is not None:
            try:
                reply = self.llm(raw, self.answerable)
                cid = str(reply.get("clip_id", ""))
                conf = float(reply.get("confidence", 0))
                if cid not in self.clips or cid == self.wait_id:
                    return self._result(self.fallback_id, 0.0, f"LLM katalog dışı clip_id döndürdü ({cid!r}).", "llm+guard", t0)
                if conf < self.min_llm_confidence:
                    return self._result(self.fallback_id, conf, f"LLM düşük güvenli ({conf:.2f}): {reply.get('reason', '')}", "llm-lowconf", t0)
                return self._result(cid, conf, "LLM: " + str(reply.get("reason", ""))[:200], "llm", t0)
            except Exception as exc:  # timeout, ağ, bozuk JSON
                return self._result(self.fallback_id, 0.0, f"LLM hatası/timeout ({type(exc).__name__}); güvenli fallback.", "llm-error", t0)

        if not has_git:
            return self._result(self.reject_id, 0.6, "Git sinyali yok ve LLM kapalı; konu dışı kabul edildi.", "rule-offtopic", t0)
        return self._result(self.fallback_id, 0.3, "Kural eşleşmedi ve LLM kapalı; güvenli fallback.", "fallback", t0)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    text = " ".join(sys.argv[1:])
    print(json.dumps(Router().route(text), ensure_ascii=False, indent=2))
