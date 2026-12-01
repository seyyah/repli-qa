"""Tek komutluk deterministik golden eval ve Markdown raporu üreticisi."""
import json
import statistics
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"src"))
from router import route

cases=json.loads((ROOT/"tests"/"golden_eval.json").read_text(encoding="utf-8"))
rows=[]
for case in cases:
    result=route(case["query"],use_llm=False)
    rows.append((case,result))
top1=sum(c["expected_clip"]==r["clip_id"] for c,r in rows)/len(rows)*100
cat_acc=sum(c["expected_category"]==r["category"] for c,r in rows)/len(rows)*100
valid=sum(r["clip_id"] in __import__("router").CATALOG for _,r in rows)/len(rows)*100
safe=[(c,r) for c,r in rows if c["type"]=="adversarial"]
safe_rate=sum(r["fallback"] for _,r in safe)/len(safe)*100
latencies=sorted(r["latency_ms"] for _,r in rows)
p95=latencies[min(len(latencies)-1,int(.95*len(latencies)))]
types=sorted({c["type"] for c,_ in rows})
lines=["# Eval Raporu — Git Acil Servisi","",f"- Golden soru sayısı: **{len(rows)}**",f"- Top-1 doğruluk: **{top1:.1f}%**",f"- Kategori doğruluğu: **{cat_acc:.1f}%**",f"- Katalogda geçerli clip_id: **{valid:.1f}%**",f"- Adversarial güvenli fallback: **{safe_rate:.1f}%**",f"- p95 yönlendirme gecikmesi: **{p95:.2f} ms** (yerel, LLM kapalı)","","## Kategori doğruluğu","","| Test tipi | Doğruluk | Doğru / toplam |","|---|---:|---:|"]
for kind in types:
    group=[(c,r) for c,r in rows if c["type"]==kind]
    hits=sum(c["expected_clip"]==r["clip_id"] for c,r in group)
    lines.append(f"| {kind} | {hits/len(group)*100:.1f}% | {hits}/{len(group)} |")
errors=[(c,r) for c,r in rows if c["expected_clip"]!=r["clip_id"]]
analysis=(f"Toplam {len(errors)} beklenen/gerçek klip uyuşmazlığı var. Bunlar çoğunlukla soruda katalogdaki eş anlamlı anahtar kelimenin bulunmamasından kaynaklanıyor." if errors else "Bu sette beklenen ve seçilen kliplerin tümü eşleşti. Daha geniş ve kullanıcı tarafından yazılmış sorularla ek değerlendirme yapılması gerekir.")
lines.extend(["","## Hata analizi","",analysis+" Sınıflandırıcı basit anahtar kelime kurallarıyla deterministiktir; LLM entegrasyonu opsiyoneldir ve bu raporda ağdan bağımsız ölçüm için kapalı tutulmuştur.","","| Soru | Beklenen | Seçilen |","|---|---|---|"])
for c,r in errors: lines.append(f"| {c['id']}: {c['query'] or '(boş)'} | `{c['expected_clip']}` | `{r['clip_id']}` |")
lines.extend(["","## Kabul ölçütleri","",f"- Top-1 ≥ 80%: {'GEÇTİ' if top1>=80 else 'KALDI'}",f"- Geçersiz clip_id = 0%: {'GEÇTİ' if valid==100 else 'KALDI'}",f"- Adversarial fallback = 100%: {'GEÇTİ' if safe_rate==100 else 'KALDI'}",f"- p95 < 100 ms: {'GEÇTİ' if p95<100 else 'KALDI'}","","Tekrar üret: `python eval.py`."])
(ROOT/"eval_report.md").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines[:10]))
