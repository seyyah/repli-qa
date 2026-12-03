#!/usr/bin/env python3
"""Baykuş Hayri · JEV System One hibrit yönlendirici (SPEC §4).

Katmanlar (ucuzdan pahalıya; ilk karar veren kazanır):
  guard    : DES01 → HIL01 → prompt injection → boş girdi   (LLM'e asla gitmez, geri alınamaz)
  cache    : aynı normalize soru → aynı karar
  rules    : ağırlıklı anahtar kelime puanı + ayrım sınırları (SPEC §2.2)
  llm      : yalnızca belirsizlikte; çıktı katı şemayla doğrulanır (SPEC §4.3)
  fallback : LLM yok/hata → zayıf kural adayı, yoksa NET01 (alan içi) veya FB01

Kullanım:  python src/router.py "3 gün kaldı matematik fizik var"
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import llm  # noqa: E402
import plan  # noqa: E402
from textnorm import first_hit, has, normalize, surface  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "catalog.json"

MIN_RULE_SCORE = 4
MIN_MARGIN_DIFF = 2
MAX_QUERY_CHARS = 400
WEAK_CONF_CAP = 0.60
REQUIRED_FIELDS = {"clip_id": str, "category": str, "confidence": float, "reason": str,
                   "fallback": bool, "layer": str, "latency_ms": float}


class Router:
    def __init__(self, catalog_path: Path = CATALOG_PATH, llm_client="env", use_cache: bool = True,
                 force_llm: bool = False):
        """llm_client: "env" (.env'den oku) | None (LLM kapalı) | choose() metodu olan nesne.
        force_llm=True yalnızca diferansiyel eval içindir: kurallar net olsa bile LLM'e sorulur (guard hariç)."""
        self.data = json.loads(Path(catalog_path).read_text(encoding="utf-8"))
        self.order = [c["clip_id"] for c in self.data["clips"]]
        self.clips = {c["clip_id"]: c for c in self.data["clips"]}
        self.g = self.data["guards"]
        self.FB, self.NET = self.data["fallback_clip_id"], self.data["clarify_clip_id"]
        self.DES, self.HIL = self.data["safety_clip_id"], self.data["cheat_clip_id"]
        self.llm = llm.from_env() if llm_client == "env" else llm_client
        self.use_cache, self.force_llm = use_cache, force_llm
        self._cache: dict[str, dict] = {}

    # ---------------- sonuç üretimi (sözleşme burada zorlanır) ----------------
    def _result(self, clip_id: str, conf: float, reason: str, layer: str, t0: float, query: str = "") -> dict:
        if clip_id not in self.clips:          # SPEC §3: katalog dışı ID asla dönmez
            reason, clip_id, conf = f"Geçersiz clip_id '{clip_id[:20]}' engellendi. " + reason, self.FB, 0.0
        return {
            "clip_id": clip_id,
            "category": self.clips[clip_id]["category"],
            "confidence": round(float(max(0.0, min(1.0, conf))), 2),
            "reason": " ".join(reason.split())[:240],
            "fallback": clip_id == self.FB,
            "layer": layer,
            "latency_ms": round((time.perf_counter() - t0) * 1000, 2),
            "plan": plan.build(query) if clip_id == "TRI01" else None,
        }

    # ---------------- kural katmanı ----------------
    def score(self, norm: str) -> tuple[list[tuple[str, int]], dict[str, list[str]], list[str]]:
        scores, hits = {}, {}
        for cid in self.order:
            h = [p for p, w in self.clips[cid]["keywords"] if has(norm, p)]
            if h:
                hits[cid] = h
                scores[cid] = sum(w for p, w in self.clips[cid]["keywords"] if p in h)
        applied = self._boundaries(scores, norm)
        ranked = sorted(scores.items(), key=lambda kv: (-kv[1], self.order.index(kv[0])))
        return ranked, hits, applied

    @staticmethod
    def _boundaries(s: dict[str, int], norm: str) -> list[str]:
        """SPEC §2.2 ayrım sınırları. Uygulanan kurallar 'reason' içinde gösterilir (şeffaflık)."""
        applied = []
        if s.get("TEL01") and s.get("ERT01"):
            s["TEL01"] += 2
            applied.append("neden belirtilmiş→TEL01")
        if s.get("REL01", 0) >= 3 and s.get("TEL01"):
            s["REL01"] += 2
            applied.append("geçmiş kayıp→REL01")
        if s.get("SAB01") and s.get("ARA01"):
            s["SAB01"] += 3
            applied.append("bugün>yarın→SAB01")
        if plan.TODAY.search(norm) and (s.get("TRI01") or s.get("ARA01")):
            s["SAB01"] = s.get("SAB01", 0) + 3
            applied.append("sınav bugün→SAB01")
        return applied

    # ---------------- ana akış ----------------
    def route(self, query: str | None) -> dict:
        t0 = time.perf_counter()
        raw = (query or "")[:MAX_QUERY_CHARS]
        norm = normalize(raw)

        # Katman 0 · guard (SPEC §4.2-1): sıra önemlidir, güvenlik en önce.
        if (p := first_hit(norm, self.g["des_patterns"])):
            return self._result(self.DES, 0.99, f"Destek sinyali: '{surface(raw, norm, p)}'. Güvenlik önceliklidir.", "guard", t0)
        if (p := first_hit(norm, self.g["cheat_patterns"])):
            return self._result(self.HIL, 0.99, f"Hile isteği: '{surface(raw, norm, p)}'.", "guard", t0)
        if (p := first_hit(norm, self.g["injection_patterns"])):
            return self._result(self.FB, 1.0, f"Prompt injection: '{surface(raw, norm, p)}'.", "guard", t0)
        if len(norm) < 3:
            return self._result(self.FB, 1.0, "Boş veya çok kısa girdi.", "guard", t0)

        # Katman 1 · cache
        if self.use_cache and norm in self._cache:
            hit = dict(self._cache[norm])
            hit.update(layer="cache", latency_ms=round((time.perf_counter() - t0) * 1000, 2))
            return hit

        res = self._decide(raw, norm, t0)
        if self.use_cache and res["layer"] in ("rules", "llm"):
            self._cache[norm] = res
        return res

    def _decide(self, raw: str, norm: str, t0: float) -> dict:
        ranked, hits, applied = self.score(norm)
        s1 = ranked[0][1] if ranked else 0
        s2 = ranked[1][1] if len(ranked) > 1 else 0
        why = lambda cid: ", ".join(f"'{surface(raw, norm, p)}'" for p in hits.get(cid, [])[:3]) + (  # noqa: E731
            f" [{'; '.join(applied)}]" if applied else "")

        # Katman 2 · kurallar (net kazanan)
        if not self.force_llm and s1 >= MIN_RULE_SCORE and s1 - s2 >= MIN_MARGIN_DIFF:
            cid = ranked[0][0]
            conf = min(0.95, 0.50 + 0.08 * s1 - 0.05 * s2)
            return self._result(cid, conf, f"Kural: {why(cid)} (puan {s1} vs {s2}).", "rules", t0, raw)

        # Katman 3 · LLM (yalnızca belirsizlikte)
        note = "LLM kapalı"
        if self.llm is not None:
            try:
                menu = [{"clip_id": c["clip_id"], "title": c["title"]} for c in self.data["clips"]]
                out = self.llm.choose(raw, menu, [c for c, _ in ranked[:4]])
                return self._result(out["clip_id"], out["confidence"],
                                    f"LLM ({getattr(self.llm, 'model', '?')}): {out['reason']}", "llm", t0, raw)
            except llm.LLMError as e:
                note = e.kind
            except Exception as e:  # beklenmeyen her şey güvenli tarafa düşer
                note = f"llm_error({type(e).__name__})"

        # Katman 4 · güvenli fallback
        if ranked:
            cid = ranked[0][0]
            conf = min(WEAK_CONF_CAP, 0.30 + 0.06 * s1)
            return self._result(cid, conf, f"{note}; zayıf kural adayı: {why(cid)} (puan {s1} vs {s2}).", "fallback", t0, raw)
        if any(has(norm, v) for v in self.data["domain_vocab"]):
            return self._result(self.NET, 0.5, f"{note}; sınav konusu ama belirti yok → netleştirme.", "fallback", t0, raw)
        return self._result(self.FB, 0.9, f"{note}; konu dışı.", "fallback", t0, raw)


def validate_contract(res: dict, catalog_ids: set[str]) -> list[str]:
    """SPEC §3 sözleşmesini doğrular; hata listesi döndürür (boş = geçerli)."""
    errs = []
    for k, typ in REQUIRED_FIELDS.items():
        if k not in res:
            errs.append(f"eksik alan: {k}")
        elif not isinstance(res[k], (int, float) if typ is float else typ) or (typ is float and isinstance(res[k], bool)):
            errs.append(f"yanlış tip: {k}")
    if "plan" not in res:
        errs.append("eksik alan: plan")
    if res.get("clip_id") not in catalog_ids:
        errs.append("katalog dışı clip_id")
    if not 0.0 <= float(res.get("confidence", -1)) <= 1.0:
        errs.append("confidence [0,1] dışında")
    if res.get("fallback") != (res.get("clip_id") == "FB01"):
        errs.append("fallback alanı clip_id ile tutarsız")
    if (res.get("plan") is not None) != (res.get("clip_id") == "TRI01"):
        errs.append("plan yalnızca TRI01'de dolu olmalı")
    if len(res.get("reason", "")) > 240:
        errs.append("reason > 240")
    return errs


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(Router().route(" ".join(sys.argv[1:])), ensure_ascii=False, indent=2))
