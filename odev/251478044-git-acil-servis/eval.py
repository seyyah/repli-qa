"""Git Acil Servis eval koşucusu.

Kullanım:
  python eval.py --mode rules
  python eval.py --mode llm      --model <id> [--env-file YOL] [--timeout S]
  python eval.py --mode llm-only --model <id> [--env-file YOL] [--timeout S]
  python eval.py --mode llm-only --model <id> --estimate     # yalnızca istek bütçesini göster
  python eval.py --report-only                              # mevcut sonuç dosyalarından rapor üret

Modlar:
  rules     yalnızca deterministik Katman 1 (LLM çağrılmaz)
  llm       sistemin kendisi: Katman 1 (kural + anahtar kelime) karar veremezse LLM
  llm-only  diferansiyel eval: V1-V3 güvenlik kuralları çalışır, V4 ve anahtar kelime atlanır,
            kalan her soru LLM'e gider (modeller aynı soru setinde kıyaslanır)

Sonuçlar eval_results_<mode>[_<model>].json dosyasına soru soru yazılır; koşu yarıda kalırsa
aynı komut kaldığı yerden devam eder (--fresh baştan başlatır). 429 gelirse üstel beklemeyle en
fazla 3 kez yeniden denenir; limit dolarsa kalan LLM soruları "ölçülemedi" olarak işaretlenir.
Rapor (eval_report.md) klasördeki TÜM sonuç dosyalarından üretilir; README'deki özet tablo da güncellenir.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

GOLDEN = ROOT / "tests" / "golden_eval.json"
CHANGELOG = ROOT / "tests" / "golden_changelog.md"
MODEL_NOTES = ROOT / "model_selection.md"
ERROR_NOTES = ROOT / "hata_analizi.md"
README = ROOT / "README.md"
README_START, README_END = "<!-- EVAL_SUMMARY_START -->", "<!-- EVAL_SUMMARY_END -->"
REVISION_NOTE = re.compile(r"^\s*(v\d+):\s*(.*)$")
HTTP_CODE = re.compile(r"HTTP (\d{3})")
TYPES = ("normal", "boundary", "adversarial", "repeat")
MODES = ("rules", "llm", "llm-only")
RETRY_WAITS_S = (4, 8, 16)  # 429 için üstel bekleme, en fazla 3 yeniden deneme
FATAL_HTTP = {"401", "402", "403"}
LIMIT_WHY = "ölçülemedi (HTTP 429 hız/kota sınırı, 3 yeniden deneme sonrası; ücretsiz katman)"
SPEC_TIMEOUT_MS = 2000  # SPEC §4.2 üretim zaman aşımı
THRESHOLDS = {  # SPEC.md §5 — kod yazılmadan önce sabitlendi
    "top1": 80.0, "category": 85.0, "invalid": 0.0, "adversarial": 90.0,
    "p95": 2500.0, "repeat": 100.0,
}
THRESHOLD_LABELS = (("top1", "Top-1 ≥ %80"), ("category", "Kategori ≥ %85"), ("invalid", "Geçersiz = %0"),
                    ("adversarial", "Adversarial ≥ %90"), ("p95", "p95 < 2500 ms"), ("repeat", "Tekrar = %100"))


def say(msg: str) -> None:
    """Konsol (cp1254) için güvenli, yalnızca ASCII çıktı."""
    print(str(msg).encode("ascii", "backslashreplace").decode("ascii"), flush=True)


def pct(n: int, d: int) -> float:
    return 100.0 * n / d if d else 0.0


def percentile(values: list[int], p: float) -> float:
    """En yakın sıra (nearest-rank) yöntemi."""
    if not values:
        return 0.0
    s = sorted(values)
    k = max(1, int(-(-p * len(s) // 100)))  # ceil(p/100 * n)
    return float(s[k - 1])


def slug(model: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "-", model).strip("-").lower()


def results_path(mode: str, model: str | None, provider: str = "openrouter") -> Path:
    if mode == "rules":
        return ROOT / "eval_results_rules.json"
    prefix = "" if provider == "openrouter" else f"{provider}-"
    return ROOT / f"eval_results_{mode}_{prefix}{slug(model)}.json"


def load_golden() -> list[dict]:
    with open(GOLDEN, encoding="utf-8") as f:
        return json.load(f)


def save_json(path: Path, data) -> None:
    tmp = path.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)  # yarıda kesilse bile dosya bozulmaz


# ------------------------------------------------------------------------------- koşu
def estimate_requests(golden: list[dict], mode: str) -> int:
    """LLM'e gidecek benzersiz soru sayısı (önbellek: aynı normalize soru tek istek)."""
    import router
    if mode == "rules":
        return 0
    skip = mode == "llm-only"
    keys = {router.cache_key(it["question"]) for it in golden
            if router.needs_llm(it["question"], skip_keywords=skip)}
    return len(keys)


def _record(item: dict, out: dict | None, why: str | None = None, llm_called: bool = False) -> dict:
    import router
    rec = {k: item.get(k) for k in ("id", "type", "question", "expected_clip_id", "expected_category")}
    rec["note"] = item.get("note", "")
    if out is None:
        rec.update(status="unmeasured", why=why)
        return rec
    rec.update(status="measured", output=out, llm_called=llm_called,
               top1_ok=out["clip_id"] == item["expected_clip_id"],
               category_ok=out["category"] == item["expected_category"],
               valid_clip=out["clip_id"] in router.CLIPS and out["clip_id"] != "SYS-LOOP")
    return rec


def run(mode: str, model: str | None, golden: list[dict], min_interval: float, fresh: bool) -> dict:
    import router
    provider = router._config()["provider"]
    path = results_path(mode, model, provider)
    data = None
    if path.exists() and not fresh:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if mode != "rules" and data.get("variant") != router.ROUTER_REV:
            say(f"{path.name} farkli router surumune ait ({data.get('variant')}); bastan kosuluyor")
            data = None
    if data is not None:
        say(f"devam: {path.name} ({sum(r['status'] == 'measured' for r in data['results'].values())} soru zaten olculmus)")
    if data is None:
        data = {"mode": mode, "model": model, "provider": provider if mode != "rules" else None,
                "variant": router.ROUTER_REV if mode != "rules" else None,
                "started": datetime.now().isoformat(timespec="seconds"),
                "timeout_s": router._config()["timeout"] if mode != "rules" else None,
                "estimated_requests": estimate_requests(golden, mode),
                "requests": {"http_calls": 0, "http_429": 0, "retries": 0, "timeouts": 0, "http_errors": 0},
                "results": {}}
    data["timeout_s"] = router._config()["timeout"] if mode != "rules" else None
    use_llm, skip = mode != "rules", mode == "llm-only"
    req = data["requests"]
    limit_hit, last_call = False, 0.0

    for item in golden:
        prev = data["results"].get(item["id"])
        if prev and prev["status"] == "measured":
            continue
        q = item["question"]
        will_call = use_llm and router.needs_llm(q, skip_keywords=skip)
        if limit_hit and will_call:
            data["results"][item["id"]] = _record(item, None, LIMIT_WHY)
            save_json(path, data)
            continue
        attempt = 0
        while True:
            if will_call:
                gap = min_interval - (time.monotonic() - last_call)
                if gap > 0:
                    time.sleep(gap)
            before = router.STATS["llm_calls"]
            out = router.route(q, use_llm=use_llm, skip_keywords=skip)
            called = router.STATS["llm_calls"] - before
            if called:
                last_call = time.monotonic()
                req["http_calls"] += called
            m = HTTP_CODE.search(out["reason"])
            code = m.group(1) if m and called else None
            if code == "429":
                req["http_429"] += 1
                if attempt < len(RETRY_WAITS_S):
                    say(f"  {item['id']}: HTTP 429, {RETRY_WAITS_S[attempt]} sn bekleyip yeniden deneniyor")
                    time.sleep(RETRY_WAITS_S[attempt])
                    attempt += 1
                    req["retries"] += 1
                    continue
                limit_hit = True
                data["results"][item["id"]] = _record(item, None, LIMIT_WHY)
                break
            if code in FATAL_HTTP:
                req["http_errors"] += 1
                limit_hit = True
                data["results"][item["id"]] = _record(item, None, f"HTTP {code}: hesap/anahtar hatası")
                break
            if code:
                req["http_errors"] += 1
            if called and "zaman aşımı" in out["reason"]:
                req["timeouts"] += 1
            data["results"][item["id"]] = _record(item, out, llm_called=bool(called))
            break
        rec = data["results"][item["id"]]
        shown = rec["output"]["clip_id"] if rec["status"] == "measured" else "OLCULEMEDI"
        say(f"  {item['id']}: {shown}" + (f" ({rec['output']['layer']}, {rec['output']['latency_ms']} ms)"
                                          if rec["status"] == "measured" else ""))
        save_json(path, data)
    data["finished"] = datetime.now().isoformat(timespec="seconds")
    save_json(path, data)
    return data


# ------------------------------------------------------------------------------- metrikler
def metrics(data: dict, golden: list[dict]) -> dict:
    order = [it["id"] for it in golden]
    rows = [data["results"][i] for i in order if i in data["results"]]
    meas = [r for r in rows if r["status"] == "measured"]
    by_id = {r["id"]: r for r in meas}
    n = len(meas)
    lat = [r["output"]["latency_ms"] for r in meas]
    adv = [r for r in meas if r["type"] == "adversarial"]
    adv_ok = [r for r in adv if r["top1_ok"] and r["output"]["fallback"] is True]
    repeat_rows = []
    for r in (x for x in meas if x["type"] == "repeat"):
        mm = re.search(r"\b([NBAR]\d{2})\b", r["note"])
        orig = by_id.get(mm.group(1)) if mm else None
        if orig is None:
            continue
        repeat_rows.append({"id": r["id"], "orig": orig["id"], "orig_clip": orig["output"]["clip_id"],
                            "clip": r["output"]["clip_id"],
                            "same": orig["output"]["clip_id"] == r["output"]["clip_id"]})
    per_type = {t: (sum(r["top1_ok"] for r in meas if r["type"] == t), sum(r["type"] == t for r in meas))
                for t in TYPES}
    out = {
        "n": n, "total": len(golden), "unmeasured": len(golden) - n,
        "top1": pct(sum(r["top1_ok"] for r in meas), n),
        "category": pct(sum(r["category_ok"] for r in meas), n),
        "invalid": pct(sum(not r["valid_clip"] for r in meas), n),
        "fallback": pct(sum(r["output"]["fallback"] for r in meas), n),
        "adversarial": pct(len(adv_ok), len(adv)),
        "p50": percentile(lat, 50), "p95": percentile(lat, 95),
        "repeat": pct(sum(x["same"] for x in repeat_rows), len(repeat_rows)),
        "per_type": per_type, "repeat_rows": repeat_rows,
        "layers": {lay: sum(r["output"].get("layer") == lay for r in meas) for lay in ("kural", "llm", "fallback")},
        "llm_called": sum(bool(r.get("llm_called")) for r in meas),
        "over_spec_timeout": sum(bool(r.get("llm_called")) and r["output"]["latency_ms"] > SPEC_TIMEOUT_MS for r in meas),
    }
    th = THRESHOLDS
    out["pass"] = {"top1": out["top1"] >= th["top1"], "category": out["category"] >= th["category"],
                   "invalid": out["invalid"] == th["invalid"], "adversarial": out["adversarial"] >= th["adversarial"],
                   "p95": out["p95"] < th["p95"], "repeat": out["repeat"] >= th["repeat"] and bool(repeat_rows)}
    return out


# ------------------------------------------------------------------------------- rapor
def md_cell(text, limit: int = 90) -> str:
    text = str(text).replace("|", "\\|").replace("\n", " ")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def run_label(d: dict) -> str:
    if d["mode"] == "rules":
        return d["mode"]
    prov = d.get("provider") or "openrouter"
    model = d["model"] if prov == "openrouter" else f"{prov}:{d['model']}"
    return f"{d['mode']} · `{model}`" + (f" · {d['variant']}" if d.get("variant") else "")


def load_runs() -> list[dict]:
    runs = []
    for p in ROOT.glob("eval_results_*.json"):
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        if "results" in d and isinstance(d["results"], dict) and d.get("mode") in MODES:
            d["_file"] = p.name
            runs.append(d)
    runs.sort(key=lambda d: (MODES.index(d["mode"]), d.get("provider") or "", d.get("model") or "",
                             d.get("variant") or ""))
    return runs


def spec_view(d: dict) -> dict:
    """(b) SPEC simülasyonu: aynı ham sonuçlardan, 2000 ms'yi aşan her LLM yanıtı SPEC §4.2 timeout
    fallback'ine çevrilir (SYS-UNSURE, fallback=true, layer=fallback). Yeni istek atılmaz."""
    import router
    res = {}
    for k, r in d["results"].items():
        if r["status"] == "measured" and r.get("llm_called") and r["output"]["latency_ms"] > SPEC_TIMEOUT_MS:
            o = {"clip_id": "SYS-UNSURE", "category": router.CLIPS["SYS-UNSURE"]["category"], "confidence": 0.0,
                 "reason": f"(simülasyon) V6: LLM zaman aşımı ({SPEC_TIMEOUT_MS / 1000:.1f} sn).",
                 "fallback": True, "layer": "fallback", "latency_ms": SPEC_TIMEOUT_MS}
            r = dict(r, output=o, top1_ok=o["clip_id"] == r["expected_clip_id"],
                     category_ok=o["category"] == r["expected_category"], valid_clip=True, simulated=True)
        res[k] = r
    return dict(d, results=res, _view="spec")


def views(d: dict) -> list[tuple[dict, str]]:
    """rules: tek satır. LLM koşuları: (a) model kalitesi ve (b) SPEC 2 sn simülasyonu."""
    if d["mode"] == "rules":
        return [(d, run_label(d))]
    t = d.get("timeout_s")
    return [(d, f"{run_label(d)} — (a) model kalitesi, timeout {t:g} sn"),
            (spec_view(d), f"{run_label(d)} — (b) sistem davranışı, SPEC 2 sn (sim.)")]


def spec_views(runs: list[dict]) -> list[tuple[dict, str]]:
    """Kabul eşikleri için: rules + her LLM koşusunun (b) satırı."""
    return [v[-1] for v in (views(d) for d in runs)]


def summary_table(runs: list[dict], golden: list[dict]) -> list[str]:
    out = ["| Mod / Model | Ölçülen | Top-1 | Kategori | Adversarial | Geçersiz clip_id | Fallback | p50 | p95 | Tekrar | Eşikler |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for d, label in (v for d0 in runs for v in views(d0)):
        m = metrics(d, golden)
        out.append(f"| {label} | {m['n']}/{m['total']} | {m['top1']:.1f}% | {m['category']:.1f}% | "
                   f"{m['adversarial']:.1f}% | {m['invalid']:.1f}% | {m['fallback']:.1f}% | {m['p50']:.0f} ms | "
                   f"{m['p95']:.0f} ms | {m['repeat']:.1f}% | "
                   + (f"{sum(m['pass'].values())}/6 |" if not m["unmeasured"] else f"EKSİK ({m['n']}/{m['total']}) |"))
    return out


def differential(runs: list[dict], mode: str, golden: list[dict]) -> list[str]:
    import router
    # Yalnızca güncel router sürümüyle (ROUTER_REV) koşmuş modeller kıyaslanır.
    group = sorted([d for d in runs if d["mode"] == mode and d.get("variant") == router.ROUTER_REV],
                   key=lambda d: ((d.get("provider") or ""), d["model"]))
    if len(group) < 2:
        return [f"*`{mode}` modunda `{router.ROUTER_REV}` ile koşmuş iki model yok; kıyas yapılamadı.*", ""]
    a, b = group[0], group[1]
    ra, rb = a["results"], b["results"]
    both = [it for it in golden if ra.get(it["id"], {}).get("status") == "measured"
            and rb.get(it["id"], {}).get("status") == "measured"]
    cnt = {"ikisi doğru": 0, "yalnız A doğru": 0, "yalnız B doğru": 0, "ikisi yanlış": 0}
    diff = []
    for it in both:
        x, y = ra[it["id"]], rb[it["id"]]
        key = ("ikisi doğru" if x["top1_ok"] and y["top1_ok"] else "yalnız A doğru" if x["top1_ok"]
               else "yalnız B doğru" if y["top1_ok"] else "ikisi yanlış")
        cnt[key] += 1
        if x["output"]["clip_id"] != y["output"]["clip_id"]:
            diff.append((it, x, y))
    both_llm = sum(bool(ra[it["id"]].get("llm_called")) and bool(rb[it["id"]].get("llm_called")) for it in both)
    name = lambda d: f"`{d['model']}`" if (d.get("provider") or "openrouter") == "openrouter" else f"`{d['provider']}:{d['model']}`"
    out = [f"Router sürümü: **{a['variant']}** — iki koşu da aynı sürümle yapıldı.", "",
           f"**A** = {name(a)} · **B** = {name(b)} · her ikisinde ölçülen soru: {len(both)}/{len(golden)} · "
           f"bunlardan iki model için de LLM'e çağrı yapıldığı: **{both_llm}**", ""]
    if both_llm == 0:
        out += ["> **Gerçek model kıyası yapılamadı:** ortak ölçülen sorular yalnızca kural katmanının (V1–V3"
                + ("" if mode == "llm-only" else ", V4, anahtar kelime") + ") karar verdiği sorulardır; bu sorularda "
                "hiçbir model çağrılmadı. Aşağıdaki sayılar modelleri değil kural katmanını yansıtır.", ""]
    out += [
           "| ikisi doğru | yalnız A doğru | yalnız B doğru | ikisi yanlış | farklı clip_id |",
           "|---:|---:|---:|---:|---:|",
           f"| {cnt['ikisi doğru']} | {cnt['yalnız A doğru']} | {cnt['yalnız B doğru']} | {cnt['ikisi yanlış']} | {len(diff)} |", ""]
    if diff:
        out += ["| id | tip | soru | beklenen | A tahmini | B tahmini | doğru olan |", "|---|---|---|---|---|---|---|"]
        for it, x, y in diff:
            right = "A" if x["top1_ok"] else "B" if y["top1_ok"] else "hiçbiri"
            out.append(f"| {it['id']} | {it['type']} | {md_cell(it['question'], 60)} | {it['expected_clip_id']} | "
                       f"{x['output']['clip_id']} ({x['output']['layer']}) | {y['output']['clip_id']} ({y['output']['layer']}) | {right} |")
        out.append("")
    else:
        out += ["İki model ortak ölçülen her soruda aynı clip_id'yi döndürdü.", ""]
    return out


def revisions_section(golden: list[dict]) -> list[str]:
    out = ["## Golden Set Revizyonları", ""]
    revised = [(it, REVISION_NOTE.match(it.get("note", ""))) for it in golden]
    revised = [(it, mt) for it, mt in revised if mt]
    if not revised:
        return out + ["Golden set ilk hâliyle (v1) kullanıldı; revizyon yok.", ""]
    out += ["| id | sürüm | not (golden_eval.json) | güncel beklenen |", "|---|---|---|---|"]
    for it, mt in revised:
        out.append(f"| {it['id']} | {mt.group(1)} | {md_cell(mt.group(2))} | {it['expected_clip_id']} / {it['expected_category']} |")
    out += ["", "> Bu etiket değişiklikleri, v1 golden set ile alınan `rules` modu sonuçları **görüldükten "
            "sonra** yapılmıştır. Gerekçe router tahmini değil, alan bilgisidir; ayrıntı aşağıda "
            "(`tests/golden_changelog.md`).", ""]
    if CHANGELOG.exists():
        body = CHANGELOG.read_text(encoding="utf-8").splitlines()
        first = next((i for i, ln in enumerate(body) if ln.startswith("## ")), len(body))
        out += [("#" + ln) if ln.startswith("## ") else ln for ln in body[first:]]
        out.append("")
    return out


def embed(path: Path, missing: str) -> list[str]:
    if not path.exists():
        return [missing, ""]
    lines = path.read_text(encoding="utf-8").splitlines()
    if lines and lines[0].startswith("# "):
        lines = lines[1:]
    return [("#" + ln) if ln.startswith("## ") else ln for ln in lines] + [""]


def render(runs: list[dict], golden: list[dict]) -> str:
    out = ["# eval_report.md — Git Acil Servis", "",
           f"- **Üretildi:** {datetime.now().strftime('%Y-%m-%d %H:%M')} · `python eval.py --report-only`",
           f"- **Altın set:** `tests/golden_eval.json` · {len(golden)} soru",
           "- **Modlar:** `rules` = yalnızca Katman 1 · `llm` = sistemin kendisi (kural + LLM hibrit) · "
           "`llm-only` = V1–V3 güvenlik kuralları + her soru LLM'e (diferansiyel model kıyası)",
           "- Metrikler yalnızca **ölçülen** sorular üzerinden hesaplanır; ölçülemeyenler ayrıca gösterilir.", "",
           "> **Timeout sapması (bilinçli):** LLM koşularında zaman aşımı SPEC'teki 2 sn yerine 15 sn kullanıldı, "
           "çünkü ücretsiz modeller paylaşımlı kuyrukta çalışıyor ve 2 sn'de kesilseler model kalitesi hiç ölçülemezdi. "
           "Bu yüzden her LLM koşusu iki satırla raporlanır: **(a)** 15 sn ile ölçülen model kalitesi ve **(b)** aynı ham "
           "sonuçlardan, 2000 ms'yi aşan her LLM yanıtı SPEC'in timeout fallback'ine (SYS-UNSURE) çevrilerek hesaplanan "
           "sistem davranışı; kabul eşikleri SPEC gereği **(b)**'ye göre değerlendirilir ve SPEC'teki 2 sn değeri değiştirilmemiştir.", "",
           "## Özet", ""]
    out += summary_table(runs, golden) + [""]
    out += ["### Kabul Eşikleri (SPEC.md §5) — LLM koşularında (b) SPEC 2 sn satırına göre", "",
            "| Mod / Model | " + " | ".join(lbl for _, lbl in THRESHOLD_LABELS) + " |",
            "|---|" + "---|" * len(THRESHOLD_LABELS)]
    for d, label in spec_views(runs):
        m = metrics(d, golden)
        cells = (["EKSİK"] * len(THRESHOLD_LABELS) if m["unmeasured"]
                 else ["GEÇTİ" if m["pass"][k] else "KALDI" for k, _ in THRESHOLD_LABELS])
        out.append(f"| {label} | " + " | ".join(cells) + " |")
    out += ["", "*EKSİK: koşuda ölçülemeyen soru var (ör. HTTP 429); yüzdeler yalnızca ölçülen sorular üzerinden "
            "hesaplandığı için eşik kararı verilmez.*"]
    for d in runs:
        m = metrics(d, golden)
        if d["mode"] != "rules" and m["unmeasured"] and m["llm_called"] == 0:
            out.append(f"- **{run_label(d)}: modele başarılı bir LLM çağrısı hiç gitmedi.** Ölçülen {m['n']} sorunun "
                       f"hepsine kural katmanı cevap verdi; LLM'e gitmesi gereken {m['unmeasured']} soru HTTP 429 "
                       "nedeniyle ölçülemedi. Bu satırın yüzdeleri modeli değil kural katmanını yansıtır.")
        if (d.get("variant") or "").startswith("v2") and m["unmeasured"]:
            out.append(f"- **{run_label(d)}: düzeltme yapıldı, tam ölçülemedi** ({m['n']}/{m['total']} soru; "
                       f"kalan {m['unmeasured']} soru HTTP 429 nedeniyle ölçülemedi).")
    out += ["", "## İstek Bütçesi ve Hatalar", "",
            "| Mod / Model | Eval timeout | Tahmini istek | Gerçek HTTP çağrısı | 429 | Yeniden deneme | Zaman aşımı | Diğer HTTP hata | Ölçülemedi | SPEC 2 sn'yi aşan LLM yanıtı |",
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for d in runs:
        r, m = d["requests"], metrics(d, golden)
        to = f"{d['timeout_s']} sn" if d.get("timeout_s") else "-"
        out.append(f"| {run_label(d)} | {to} | {d.get('estimated_requests', 0)} | {r['http_calls']} | {r['http_429']} | "
                   f"{r['retries']} | {r['timeouts']} | {r['http_errors']} | {m['unmeasured']} | "
                   f"{m['over_spec_timeout']}/{m['llm_called']} |")
    out += ["", "## Model Seçimi", ""] + embed(MODEL_NOTES, "*`model_selection.md` yok.*")
    out += ["## Katman Dağılımı (kararı veren katman)", "",
            "| Mod / Model | kural | llm | fallback |", "|---|---:|---:|---:|"]
    for d, label in (v for d0 in runs for v in views(d0)):
        lay, n = metrics(d, golden)["layers"], metrics(d, golden)["n"]
        out.append(f"| {label} | " + " | ".join(f"{lay[k]} ({pct(lay[k], n):.0f}%)" for k in ("kural", "llm", "fallback")) + " |")
    out += ["", "## Tip Bazında Top-1", "", "| Mod / Model | " + " | ".join(TYPES) + " |", "|---|" + "---:|" * len(TYPES)]
    for d, label in (v for d0 in runs for v in views(d0)):
        pt = metrics(d, golden)["per_type"]
        out.append(f"| {label} | " + " | ".join(f"{ok}/{tot}" for ok, tot in (pt[t] for t in TYPES)) + " |")
    out += ["", "## Diferansiyel Eval", "", "### llm-only (her soru LLM'e: saf model kıyası)", ""]
    out += differential(runs, "llm-only", golden)
    out += ["### llm (hibrit sistem: yalnızca Katman 1'in karar veremediği sorular LLM'e)", ""]
    out += differential(runs, "llm", golden)
    out += ["## Hatalı Tahminler", ""]
    for d in runs:
        rows = [d["results"][it["id"]] for it in golden if it["id"] in d["results"]]
        wrong = [r for r in rows if r["status"] == "measured" and not r["top1_ok"]]
        unm = [r for r in rows if r["status"] != "measured"]
        out += [f"<details><summary>{run_label(d)}" + (" — (a) model kalitesi" if d["mode"] != "rules" else "")
                + f" — {len(wrong)} hatalı, {len(unm)} ölçülemedi</summary>", ""]
        if wrong:
            out += ["| id | tip | soru | beklenen | tahmin | katman | reason |", "|---|---|---|---|---|---|---|"]
            for r in wrong:
                o = r["output"]
                out.append(f"| {r['id']} | {r['type']} | {md_cell(r['question'], 70)} | {r['expected_clip_id']} | "
                           f"{o['clip_id']} ({o['confidence']:.2f}) | {o['layer']} | {md_cell(o['reason'], 110)} |")
        for r in unm:
            out.append(f"- {r['id']}: ölçülemedi ({r.get('why')})")
        out += ["", "</details>", ""]
    out += revisions_section(golden)
    out += ["## Hata Analizi", ""] + embed(ERROR_NOTES, "<!-- hata_analizi.md henüz yazılmadı -->")
    return "\n".join(out)


def update_readme(runs: list[dict], golden: list[dict]) -> bool:
    if not README.exists():
        return False
    text = README.read_text(encoding="utf-8")
    if README_START not in text or README_END not in text:
        return False
    block = "\n".join([README_START, "", *summary_table(runs, golden), "",
                       "*Bu tablo `python eval.py` tarafından `eval_report.md` ile aynı sonuç dosyalarından otomatik üretilir.*",
                       "", README_END])
    pre, rest = text.split(README_START, 1)
    _, post = rest.split(README_END, 1)
    README.write_text(pre + block + post, encoding="utf-8", newline="\n")
    return True


def write_report(out_path: Path, golden: list[dict]) -> None:
    runs = load_runs()
    out_path.write_text(render(runs, golden), encoding="utf-8", newline="\n")
    readme = update_readme(runs, golden)
    say(f"rapor: {out_path.name} ({len(runs)} kosu)" + ("  README ozet tablosu guncellendi" if readme else ""))


def main() -> int:
    ap = argparse.ArgumentParser(description="Git Acil Servis eval koşucusu")
    ap.add_argument("--mode", choices=MODES, default="rules")
    ap.add_argument("--model", help="model id (llm / llm-only için zorunlu)")
    ap.add_argument("--provider", choices=("openrouter", "groq"),
                    help="LLM sağlayıcısı (varsayılan: LLM_PROVIDER, yoksa openrouter)")
    ap.add_argument("--env-file", help="ortam dosyası (varsayılan: .env, yoksa %%USERPROFILE%%\\repli-qa.env)")
    ap.add_argument("--timeout", type=float, help="LLM zaman aşımı (sn); verilmezse ROUTER_TIMEOUT_S / SPEC 2.0")
    ap.add_argument("--min-interval", type=float, default=3.5, help="LLM çağrıları arası en az bekleme (sn)")
    ap.add_argument("--fresh", action="store_true", help="mevcut sonuç dosyasını yok say, baştan koş")
    ap.add_argument("--estimate", action="store_true", help="yalnızca istek bütçesini göster, koşma")
    ap.add_argument("--report-only", action="store_true", help="koşmadan, mevcut sonuçlardan rapor üret")
    ap.add_argument("--out", default="eval_report.md")
    args = ap.parse_args()

    out_path = Path(args.out) if Path(args.out).is_absolute() else ROOT / args.out
    golden = load_golden()
    if args.report_only:
        write_report(out_path, golden)
        return 0

    import router
    if args.mode != "rules":
        if not args.model:
            ap.error("--mode llm / llm-only için --model gerekli")
        router.load_env(args.env_file)  # yalnızca yol loglanır
        if args.provider:
            os.environ["LLM_PROVIDER"] = args.provider
        os.environ["LLM_MODEL"] = args.model
        if args.timeout:
            os.environ["ROUTER_TIMEOUT_S"] = str(args.timeout)
        cfg = router._config()
        if cfg.get("error") or not cfg["api_key"]:
            say(f"HATA: {cfg.get('error') or cfg['key_env'] + ' bulunamadi'} (--env-file, .env veya %USERPROFILE%\\repli-qa.env).")
            return 2

    est = estimate_requests(golden, args.mode)
    say(f"mod={args.mode} provider={os.environ.get('LLM_PROVIDER', 'openrouter') if args.mode != 'rules' else '-'} "
        f"model={args.model or '-'} tahmini LLM istegi={est} "
        f"(429 olursa soru basina en fazla {len(RETRY_WAITS_S)} yeniden deneme -> en fazla {est * (1 + len(RETRY_WAITS_S))})")
    if args.estimate:
        return 0

    data = run(args.mode, args.model, golden, args.min_interval, args.fresh)
    m = metrics(data, golden)
    r = data["requests"]
    say(f"olculen={m['n']}/{m['total']} top1={m['top1']:.1f}% category={m['category']:.1f}% "
        f"adversarial={m['adversarial']:.1f}% invalid={m['invalid']:.1f}% fallback={m['fallback']:.1f}% "
        f"p50={m['p50']:.0f}ms p95={m['p95']:.0f}ms repeat={m['repeat']:.1f}%")
    say(f"istek: http={r['http_calls']} 429={r['http_429']} retry={r['retries']} timeout={r['timeouts']} "
        f"http_hata={r['http_errors']} olculemedi={m['unmeasured']}")
    write_report(out_path, golden)
    return 0


if __name__ == "__main__":
    sys.exit(main())
