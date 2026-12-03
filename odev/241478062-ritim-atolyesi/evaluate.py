"""Klasör içinden python evaluate.py ile çalıştırılır."""
import json
import math
import os
import time
import unittest
from collections import Counter
from router import ROOT, route, valid

def main():
    os.environ.pop("OPENROUTER_API_KEY",None)
    suite = unittest.defaultTestLoader.discover(str(ROOT/"tests"))
    if not unittest.TextTestRunner().run(suite).wasSuccessful():
        return 1
    cases=json.loads((ROOT/"tests/golden_eval.json").read_text("utf-8"))
    times, errors, counts = [], [], Counter()
    for case in cases:
        start=time.perf_counter_ns()
        r=route(case["question"])
        times.append((time.perf_counter_ns()-start)/1e6)
        correct=r["clip_id"]==case["expected_clip_id"]
        counts["top"]+=correct
        counts["category"]+=r["category"]==case["expected_category"]
        counts["invalid"]+=not valid(r)
        if not correct:
            errors.append(f'- {case["question"]} → beklenen {case["expected_clip_id"]}, seçilen {r["clip_id"]}. {r["reason"]}')
    n=len(cases)
    top=100*counts["top"]/n
    category=100*counts["category"]/n
    p95=sorted(times)[math.ceil(.95*n)-1]
    report=f"""# Çevrimdışı eval

{n} etiketli soru, her biri bir kez, dosya sırasında. Tekrarlı sorular dahildir.

| Ölçüt | Sonuç |
|---|---:|
| Top-1 | %{top:.2f} ({counts['top']}/{n}) |
| Kategori doğruluğu | %{category:.2f} ({counts['category']}/{n}) |
| Geçersiz sözleşme veya kimlik | %{100*counts['invalid']/n:.2f} |
| p95 yönlendirme | {p95:.3f} ms |

Gecikme, aynı Python sürecinde yönlendirici çağrısını kapsar. En yakın üst sıra yöntemi kullanıldı. HTTP, oynatma ve canlı model gecikmesi bu ölçümün dışındadır.

## Hata analizi

"""+"\n".join(errors or ["Bu sette yanlış seçim gözlenmedi."])+"\n\nKüçük set, terim içeren sorulara ağırlık verir. Dolaylı anlatımlarda sözlük eşleşmesi azalır. Model yolu birim testinde denetimli yanıtla sınanır.\n"
    (ROOT/"eval_report.md").write_text(report,"utf-8")
    print(report)
    return int(top<80 or category<80 or counts["invalid"]>0 or p95>=2500)

if __name__=="__main__":
    raise SystemExit(main())
