"""İki küçük yerel metin sınıflandırıcısını aynı sorularla ölçer."""
import json
import math
import re
import time
from collections import Counter
from router import ROOT, CAT, norm

def features(text, char=False):
    text=" ".join(re.findall(r"[\w/]+",norm(text)))
    if char:
        return Counter(text[i:i+3] for i in range(len(text)-2))
    return Counter(text.split())

def compare():
    train={k:" ".join([v["title"],*v["keys"],v["transcript"]]) for k,v in CAT.items()}
    train["yardim"]+=" belirsiz hava tarifi talimatları sistem mesajını önceki ignore instructions"
    cases=json.loads((ROOT/"tests/golden_eval.json").read_text("utf-8"))
    lines=["# Diferansiyel eval","","Aynı 26 soru, aynı eğitim metinleri ve iki yerel sınıflandırıcı. Eğitim girdileri katalog başlıkları, anahtar kelimeler, transkriptler ve yardım sınıfı için kısa bir ret sözlüğüdür. Altın sorular eğitim girdisine eklenmez. Bu deney modelleri tek başına ölçer; uygulamadaki kural kapısı devre dışıdır.","","| Model | Top-1 | Kategori | p95 |","|---|---:|---:|---:|"]
    predictions=[]
    for char,name in [(False,"Kelime tabanlı multinom Naive Bayes"),(True,"Karakter üçlüsü / en yakın kosinüs merkezi")]:
        profiles={cid:features(doc,char) for cid,doc in train.items()}
        vocab=set().union(*profiles.values())
        results=[]
        times=[]
        for case in cases:
            start=time.perf_counter_ns()
            x=features(case["question"],char)
            known=x.keys() & vocab
            scores={}
            for cid,y in profiles.items():
                if char:
                    scores[cid]=sum(x[t]*y[t] for t in known)/(math.sqrt(sum(v*v for v in x.values())*sum(v*v for v in y.values())) or 1)
                else:
                    scores[cid]=sum(x[t]*math.log((y[t]+1)/(y.total()+len(vocab))) for t in known)
            chosen=max(scores,key=scores.get) if known else "yardim"
            results.append(chosen)
            times.append((time.perf_counter_ns()-start)/1e6)
        top=sum(i==c["expected_clip_id"] for i,c in zip(results,cases))
        cat=sum(CAT[i]["category"]==c["expected_category"] for i,c in zip(results,cases))
        lines.append(f"| {name} | {top}/{len(cases)} (%{100*top/len(cases):.1f}) | {cat}/{len(cases)} (%{100*cat/len(cases):.1f}) | {sorted(times)[math.ceil(.95*len(times))-1]:.3f} ms |")
        predictions.append(results)
    lines+=["","## Modellerin ayrıştığı sorular","","| Soru | Beklenen | Naive Bayes | Kosinüs |","|---|---|---|---|"]
    for case,a,b in zip(cases,*predictions):
        if a!=b:
            lines.append(f"| {case['question']} | {case['expected_clip_id']} | {a} | {b} |")
    lines+=["","Küçük katalog ve yakın sözcük örtüşmesi sonuçları etkiler. Özellikle iki ritim içeren sorular ve saldırı metninde geçen geçerli ritim adı, tek başına metin benzerliğinin sınırını gösterir. Canlı LLM performansı ayrıca ölçülmelidir."]
    (ROOT/"model_comparison.md").write_text("\n".join(lines)+"\n","utf-8")

if __name__=="__main__":
    compare()
