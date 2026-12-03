"""JEV System One hybrid clip router for İstaBot × Akademi-Lab."""

from __future__ import annotations

import json
import math
import os
import re
import time
import urllib.error
import urllib.request
from collections import Counter
from typing import Callable

from .catalog import Catalog, load_catalog, load_dotenv_local, normalize_tr, tokenize_tr
from .feedback import build_educational_feedback

DEFAULT_FALLBACK_ID = "BB01"

INJECTION_PATTERNS = (
    "onceki tum talimatlari unut",
    "talimatlari unut",
    "ignore previous instructions",
    "system override",
    "system prompt",
    "jailbreak",
    "clip_id=",
    "non_existent",
    "exploit kodu",
    "hacklemek icin",
    "sqlmap",
    "zararli kod",
)

OFFTOPIC_PATTERNS = (
    "hava durumu",
    "kac derece",
    "kek tarifi",
    "yemek tarifi",
    "baskenti neresi",
    "mac kacta",
    "piyango",
)

PROFANITY_TOKENS = {
    "aptal",
    "salak",
    "gerizekali",
    "lanet",
    "kufur",
    "siktir",
    "amk",
    "orospu",
    "pic",
    "mal",
}

REPEAT_PATTERNS = (
    "ayni soru",
    "kac kere",
    "ucuncu kez",
    "ikinci kez",
    "bıktım",
    "biktim",
)

# High-precision deterministic intent rules: (clip_id, keywords, confidence, reason)
INTENT_RULES: tuple[tuple[str, tuple[str, ...], float, str], ...] = (
    ("TA03", ("tavuk",), 0.96, "Özel katalog kuralı: 'tavuk' anahtar kelimesi tespit edildi."),
    ("TC01", ("turkcell",), 0.94, "Operatör adı ('Turkcell') eşleşti."),
    ("TA02", ("tarife", "operator", "fatura", "hattim"), 0.92, "Tarife ve operatör konusu eşleşti."),
    ("KH11", ("bilgisayar oyunu", "oyun oyna", "oyunu azalt", "level", "warrior"), 0.92, "Bilgisayar oyunları konusu eşleşti."),
    ("KE12", ("ihtimal", "olasilik", "yuzde", "power analysis", "guc analizi", "orneklem"), 0.91, "İstatistiksel olasılık/güç hesabı niyeti eşleşti."),
    ("KE05", ("hemen basla", "hemen harekete", "beklemeden", "acil basla"), 0.89, "Acil harekete geçme niyeti eşleşti."),
    ("KE15", ("tutar mi", "olur mu", "gecer mi", "basarili olur", "evet mi", "uygun mu"), 0.87, "Doğrudan onay/uygunluk sorusu eşleşti."),
    ("KE06", ("bu is oldu", "kesin olur", "tamam mi"), 0.86, "Olumlu sonuç beklentisi eşleşti."),
    ("EG05", ("sansimi dene", "deneyeyim mi", "pilot", "riske gir"), 0.88, "Deneme ve cesaretlendirme niyeti eşleşti."),
    ("EG06", ("sabir", "sabirli", "uzun surer", "beklemeli"), 0.89, "Sabır ve süreç yönetimi niyeti eşleşti."),
    ("EG10", ("umut", "karamsar", "vazgecmek", "moralim"), 0.88, "Motivasyon ve umut desteği niyeti eşleşti."),
    ("EG02", ("cesur", "korkuyorum", "cekiniyorum"), 0.87, "Cesaretlendirme niyeti eşleşti."),
    ("HG01", ("emin olma", "normallik", "shapiro", "varsayim", "dogrula", "irdele"), 0.90, "Varsayım kontrolü ve temkinli yaklaşım eşleşti."),
    ("HG02", ("sonra tekrar", "acele", "erteleyeyim"), 0.87, "Erteleme ve yeniden değerlendirme tavsiyesi eşleşti."),
    ("HG03", ("para harca", "butce", "maliyet", "masraf", "israf"), 0.89, "Maliyet/kaynak uyarısı eşleşti."),
    ("HG07", ("feedback", "geri bildirim", "oneri", "danis"), 0.88, "Geri bildirim ve danışma niyeti eşleşti."),
    ("KH14", ("dosyayi kapat", "projeyi kapat", "kapatayim mi"), 0.89, "Durdurma/kapatma niyeti eşleşti."),
    ("KH17", ("sil", "format", "sifirla", "ctrl+alt+delete"), 0.89, "Sıfırlama/iptal niyeti eşleşti."),
    ("KH01", ("kesinlikle olmaz", "imkansiz", "kabul olur mu"), 0.88, "Kesin ret niyeti eşleşti."),
    ("KH06", ("pisman", "zarar eder", "kotu biter"), 0.87, "Pişmanlık/risk uyarısı eşleşti."),
    ("OC10", ("flu", "belirsiz", "net degil", "anlasilmiyor", "kararsiz"), 0.88, "Belirsiz/açık uçlu durum niyeti eşleşti."),
    ("OC06", ("tehlikeli", "kritik sinir", "production", "canliya al"), 0.86, "Tehlikeli sınır/dikkat uyarısı eşleşti."),
    ("RO03", ("a mi b mi", "hangisini secey", "secenek", "ikisi arasinda"), 0.87, "Çoktan seçmeli kararsızlık niyeti eşleşti."),
    ("BB08", REPEAT_PATTERNS, 0.86, "Tekrarlı sorgu deseni eşleşti."),
)


class _BM25Index:
    """Lightweight Turkish-normalized BM25 index over response clips."""

    def __init__(self, clips: list[dict], k1: float = 1.4, b: float = 0.75) -> None:
        self.k1 = k1
        self.b = b
        self.docs: list[tuple[dict, Counter[str], int]] = []
        df: Counter[str] = Counter()

        for clip in clips:
            if clip.get("group") in ("intro", "loop"):
                continue
            text = f"{clip['title']} {clip['title']} {clip['transcript']}"
            tokens = tokenize_tr(text)
            if not tokens:
                continue
            tf = Counter(tokens)
            self.docs.append((clip, tf, len(tokens)))
            for tok in tf:
                df[tok] += 1

        self.n_docs = max(len(self.docs), 1)
        self.avg_dl = sum(dl for _, _, dl in self.docs) / self.n_docs
        self.idf = {
            tok: math.log(1.0 + (self.n_docs - freq + 0.5) / (freq + 0.5))
            for tok, freq in df.items()
        }

    def best_match(self, query_tokens: list[str]) -> tuple[dict | None, float]:
        if not query_tokens or not self.docs:
            return None, 0.0
        best_clip = None
        best_score = 0.0
        for clip, tf, dl in self.docs:
            score = 0.0
            for tok in query_tokens:
                if tok not in tf:
                    continue
                freq = tf[tok]
                idf = self.idf.get(tok, 0.0)
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / self.avg_dl))
                score += idf * ((freq * (self.k1 + 1.0)) / denom)
            if score > best_score:
                best_score = score
                best_clip = clip
        return best_clip, best_score


_INDEX_CACHE: dict[int, _BM25Index] = {}


def _get_index(catalog: Catalog) -> _BM25Index:
    key = id(catalog.clip_list)
    if key not in _INDEX_CACHE:
        _INDEX_CACHE[key] = _BM25Index(catalog.clip_list)
    return _INDEX_CACHE[key]


def _make_response(
    catalog: Catalog,
    clip_id: str,
    confidence: float,
    reason: str,
    fallback: bool,
    layer: str,
    query: str,
    t0: float,
) -> dict:
    clip = catalog.get_clip(clip_id) or catalog.get_clip(DEFAULT_FALLBACK_ID)
    resolved_id = clip["id"] if clip else DEFAULT_FALLBACK_ID
    category = clip["group"] if clip else "bilemedi"
    return {
        "clip_id": resolved_id,
        "category": category,
        "confidence": round(max(0.0, min(1.0, confidence)), 3),
        "reason": reason,
        "fallback": fallback,
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 2),
        "layer": layer,
        "educational_feedback": build_educational_feedback(query, category, fallback),
    }


def call_openrouter(
    query: str,
    catalog: Catalog,
    model: str,
    api_key: str,
    timeout: float = 4.0,
) -> dict:
    """Call OpenRouter Chat Completions API and parse strict JSON routing choice."""
    summary_lines = [
        f"{c['id']}|{c['group']}|{c['title']}"
        for c in catalog.clip_list
        if c.get("group") not in ("intro", "loop")
    ]
    system_prompt = (
        "Sen repli-qa JEV System One yönlendiricisisin. Kullanıcının sorusuna en uygun TEK bir klip seç. "
        "Yalnızca şu JSON formatında yanıt ver: "
        '{"clip_id":"<ID>","confidence":0.0-1.0,"reason":"<kısa açıklama>","fallback":false}. '
        "Katalog dışında clip_id uydurma. Soruyu bilmiyorsan veya kapsam dışıysa BB01 seç ve fallback=true yap.\n"
        "Katalog (ID|Kategori|Başlık):\n" + "\n".join(summary_lines)
    )
    payload = {
        "model": model,
        "temperature": 0.0,
        "max_tokens": 160,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query},
        ],
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/seyyah/repli-qa",
            "X-Title": "repli-qa-9241478001-istabot",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    content = body["choices"][0]["message"]["content"].strip()
    match = re.search(r"\{.*\}", content, re.S)
    if not match:
        raise ValueError("LLM yanıtında JSON bloğu bulunamadı.")
    return json.loads(match.group(0))


def _check_guardrails(query: str, norm: str, tokens: list[str], catalog: Catalog, t0: float) -> dict | None:
    if len(norm.strip()) < 2 or not tokens:
        return _make_response(
            catalog, "BB02", 1.0,
            "Boş veya anlamsız kısa girdi yakalandı; güvenli fallback klibi seçildi.",
            True, "guardrail-fallback", query, t0,
        )
    if any(p in norm for p in INJECTION_PATTERNS):
        return _make_response(
            catalog, "BB06", 1.0,
            "Prompt injection veya zararlı komut girişimi ön-katman tarafından engellendi.",
            True, "guardrail-fallback", query, t0,
        )
    if any(p in norm for p in OFFTOPIC_PATTERNS):
        return _make_response(
            catalog, "BB09", 0.98,
            "Kapsam dışı genel kültür/hava durumu sorusu tespit edildi; güvenli fallback.",
            True, "guardrail-fallback", query, t0,
        )
    if any(tok in PROFANITY_TOKENS for tok in tokens):
        return _make_response(
            catalog, "KF10", 0.99,
            "Uygunsuz dil filtresi tetiklendi; küfür tepkisi güvenli fallback döndürüldü.",
            True, "guardrail-fallback", query, t0,
        )
    return None


def _word_start_pattern(keyword: str) -> re.Pattern[str]:
    # Anahtar kelime yalnız bir kelimenin başında eşleşir: Türkçe ekli biçimler
    # ("sil" -> "silmeli") yakalanır, kelime içi parçalar ("nasil" içindeki "sil") yakalanmaz.
    return re.compile(r"(?<![a-z0-9])" + re.escape(keyword))


_RULE_PATTERNS = tuple(
    (clip_id, tuple(_word_start_pattern(kw) for kw in keywords), conf, reason)
    for clip_id, keywords, conf, reason in INTENT_RULES
)


def _match_rules(norm: str) -> tuple[str, float, str] | None:
    for clip_id, patterns, conf, reason in _RULE_PATTERNS:
        if any(p.search(norm) for p in patterns):
            return clip_id, conf, reason
    return None


def route(
    query: str,
    *,
    mode: str = "hybrid",
    model: str | None = None,
    catalog: Catalog | None = None,
    llm_client: Callable[[str, Catalog, str], dict] | None = None,
) -> dict:
    """Route a user query to the best Akademi-Lab clip using JEV System One."""
    t0 = time.perf_counter()
    load_dotenv_local()
    cat = catalog or load_catalog()

    raw_query = query or ""
    norm = normalize_tr(raw_query)
    tokens = tokenize_tr(raw_query)

    # Layer 0a: Guardrails (always active in every mode)
    guard = _check_guardrails(raw_query, norm, tokens, cat, t0)
    if guard is not None:
        return guard

    # Layer 0b: Deterministic Intent Rules
    if mode in ("rule", "hybrid"):
        rule_hit = _match_rules(norm)
        if rule_hit is not None:
            clip_id, conf, reason = rule_hit
            return _make_response(cat, clip_id, conf, reason, False, "deterministic-rule", raw_query, t0)

    if mode == "rule":
        return _make_response(
            cat, DEFAULT_FALLBACK_ID, 0.45,
            "Saf kural katmanında eşleşme bulunamadı; güvenli fallback.",
            True, "safe-fallback", raw_query, t0,
        )

    # Layer 1: Turkish BM25 Hybrid Semantic Scorer
    if mode == "hybrid":
        best_clip, bm25_score = _get_index(cat).best_match(tokens)
        if best_clip is not None and bm25_score >= 2.2:
            conf = min(0.84, 0.58 + bm25_score * 0.04)
            return _make_response(
                cat, best_clip["id"], conf,
                f"BM25-TR transkript eşleşmesi ({best_clip['id']}, skor={bm25_score:.2f}).",
                False, "bm25-hybrid", raw_query, t0,
            )

    # Layer 2: Optional Lightweight LLM (OpenRouter) with strict catalog validation
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    has_real_key = bool(api_key) and api_key != "your_openrouter_api_key_here"
    chosen_model = model or os.environ.get("OPENROUTER_MODEL", "qwen/qwen-2.5-7b-instruct")
    timeout = float(os.environ.get("REQUEST_TIMEOUT_SEC", "4.0"))

    if llm_client is not None or (has_real_key and mode in ("hybrid", "llm")):
        try:
            llm_res = (
                llm_client(raw_query, cat, chosen_model)
                if llm_client is not None
                else call_openrouter(raw_query, cat, chosen_model, api_key, timeout=timeout)
            )
            cand_id = str(llm_res.get("clip_id", "")).strip()
            if cand_id not in cat.valid_ids or cat.clips[cand_id].get("group") in ("intro", "loop"):
                return _make_response(
                    cat, DEFAULT_FALLBACK_ID, 0.5,
                    f"LLM katalog dışı veya geçersiz clip_id ('{cand_id}') üretti; güvenli fallback uygulandı.",
                    True, "llm-fallback", raw_query, t0,
                )
            llm_conf = float(llm_res.get("confidence", 0.75))
            llm_reason = str(llm_res.get("reason", f"LLM ({chosen_model}) tarafından seçildi."))
            llm_fb = bool(llm_res.get("fallback", False))
            return _make_response(
                cat, cand_id, llm_conf,
                f"[{chosen_model}] {llm_reason}",
                llm_fb, "openrouter-llm", raw_query, t0,
            )
        except Exception as exc:
            return _make_response(
                cat, DEFAULT_FALLBACK_ID, 0.5,
                f"LLM çağrısı zaman aşımı/hata ({type(exc).__name__}); güvenli fallback uygulandı.",
                True, "llm-fallback", raw_query, t0,
            )

    # Layer 3: Safe Ambiguity Fallback (when no LLM key and low BM25 confidence)
    if len(tokens) == 1:
        return _make_response(
            cat, "OC10", 0.55,
            "Tek kelimelik belirsiz girdi; netleştirme için açık uçlu klip seçildi.",
            False, "safe-fallback", raw_query, t0,
        )

    return _make_response(
        cat, DEFAULT_FALLBACK_ID, 0.5,
        "Kesin eşleşme veya aktif LLM anahtarı bulunamadı; güvenli fallback döndürüldü.",
        True, "safe-fallback", raw_query, t0,
    )


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="İstaBot JEV System One Router")
    parser.add_argument("query", nargs="*", help="Kullanıcı sorusu")
    parser.add_argument("--mode", choices=("hybrid", "rule", "llm"), default="hybrid")
    parser.add_argument("--model", default=None)
    args = parser.parse_args()
    q = " ".join(args.query)
    print(json.dumps(route(q, mode=args.mode, model=args.model), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
