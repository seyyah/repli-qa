"""Git Acil Servisi: deterministik, güvenli ve opsiyonel LLM destekli klip yönlendirici."""
from __future__ import annotations

import json
import os
import re
import time
import urllib.request
from typing import Any

CATALOG: dict[str, dict[str, Any]] = {
    "UNDO_COMMIT": {"category":"commit-kurtarma","title":"Son commit'i geri al","keywords":["son commit","commit geri","commit'i geri","reset --soft","commit sil","commit iptal"],"transcript":"Commit'i henüz paylaşmadıysan git reset --soft HEAD~1 değişiklikleri korur. Paylaşılan commit için git revert kullan; geçmişi başkalarıyla paylaşırken yeniden yazma.","lesson":"Paylaşılmamış commit: git reset --soft HEAD~1. Paylaşılmış commit: git revert HEAD."},
    "LOST_COMMIT": {"category":"commit-kurtarma","title":"Kayıp commit'i reflog ile bul","keywords":["reflog","kayıp commit","kayip commit","commit kaybol","hard reset","reset --hard"],"transcript":"Git reflog, HEAD'in yakın geçmişini tutar. İlgili hash'i bul, sonra git switch -c kurtar <hash> ile güvenli bir dal aç.","lesson":"Önce git reflog; doğru hash'i bulunca git switch -c kurtar <hash>."},
    "UNDO_FILE": {"category":"dosya-kurtarma","title":"Dosya değişikliğini geri al","keywords":["dosya değişikliği","dosyayı geri","dosya geri al","git restore","working tree","çalışma ağacı"],"transcript":"Tek dosyayı son commit haline döndürmek için git restore -- dosya kullan. Commit edilmemiş değişiklik silinir; önce gerekirse kopyasını al.","lesson":"git restore -- <dosya> yalnızca belirtilen dosyayı geri alır."},
    "STAGE_UNDO": {"category":"index","title":"Staging alanından dosya çıkar","keywords":["staging","stage","unstage","git add geri","index'ten","index den"],"transcript":"git restore --staged <dosya> dosyayı staging alanından çıkarır ve çalışma kopyandaki değişiklikleri korur.","lesson":"git restore --staged <dosya> değişikliği silmez, yalnızca commit hazırlığından çıkarır."},
    "MERGE_CONFLICT": {"category":"merge","title":"Merge çatışmasını çöz","keywords":["merge conflict","merge çatışma","çatışma çöz","conflict","birleştirme çatışma"],"transcript":"Çatışmalı dosyada doğru bölümleri düzenle, git add ile çözüldü olarak işaretle ve merge commit'ini tamamla. Emin değilsen git merge --abort ile geri dön.","lesson":"Dosyayı düzelt → git add → merge'i tamamla; vazgeçmek için git merge --abort."},
    "REBASE": {"category":"rebase","title":"Rebase'i güvenle tamamla","keywords":["rebase","rebase çatışma","rebase conflict","rebase iptal","continue rebase"],"transcript":"Çatışmayı çözüp git add yaptıktan sonra git rebase --continue. İşlemi iptal etmek için git rebase --abort kullan.","lesson":"Devam: git rebase --continue. Vazgeç: git rebase --abort."},
    "BRANCH_RECOVER": {"category":"branch","title":"Silinen branch'i geri getir","keywords":["branch sil","dal sil","silinen branch","sildiğim branch","sildigim branch","branchimi sildim","branch kaybol","dal kaybol"],"transcript":"git reflog ile dalın son commit hash'ini bulup git branch <ad> <hash> komutuyla dalı yeniden oluşturabilirsin.","lesson":"git reflog → hash'i bul → git branch <dal-adı> <hash>."},
    "WRONG_BRANCH": {"category":"branch","title":"Yanlış branch'teki işi taşı","keywords":["yanlış branch","yanlış dal","branch yanlış","dal yanlış"],"transcript":"Değişiklik commit edildiyse hash'i bul ve hedef dalda cherry-pick yap. Commit edilmediyse önce git stash -u ile saklayıp doğru dala geç.","lesson":"Commit varsa cherry-pick; commit yoksa git stash -u ile taşı."},
    "REMOTE_SYNC": {"category":"remote","title":"Remote dal ile eşitle","keywords":["push reject","push rejected","non-fast-forward","remote güncel","remote dal","pull --rebase","push redded"],"transcript":"Önce git fetch, sonra kendi dalında git pull --rebase origin <dal> çalıştır; çatışmaları çözdükten sonra push et.","lesson":"git fetch → git pull --rebase → çatışma çöz → git push."},
    "CHERRY_PICK": {"category":"commit-taşıma","title":"Commit'i başka dala taşı","keywords":["cherry-pick","commit taşı","commit başka dal","commit baska dal","başka dala taşı","baska dala tasi"],"transcript":"Hedef dala geçip git cherry-pick <hash> çalıştır. Çatışma olursa çöz ve --continue; vazgeçmek için --abort.","lesson":"git switch hedef-dal → git cherry-pick <hash>."},
    "STASH": {"category":"geçici-kayıt","title":"Değişiklikleri geçici sakla","keywords":["stash","değişikliği sakla","değişiklikleri sakla","geçici kaydet","geçici sakla","gecici sakla"],"transcript":"git stash push -u izlenmeyen dosyaları da saklar. Geri getirmek için git stash pop; liste için git stash list.","lesson":"git stash push -u ile sakla, git stash pop ile geri getir."},
    "SAFE_01": {"category":"güvenli-fallback","title":"Güvenli yönlendirme","keywords":[],"transcript":"Bu soru için güvenli bir Git klibi seçemedim. Sorunu ve çalıştırdığın son Git komutunu paylaş; önce git status ve git reflog çıktısını incelemek genellikle güvenli başlangıçtır.","lesson":"Belirsiz durumda yıkıcı komut çalıştırma. git status ile başla."},
    "RESET_SAFETY": {"category":"güvenlik","title":"Yıkıcı komutlardan önce yedek al","keywords":["force push","--force","git clean -fd","git clean","push --force","silinmiş dosya","yıkıcı komut","yikici komut"],"transcript":"Force push ve git clean değişiklikleri başkalarının geçmişinden veya çalışma alanından silebilir. Önce dalı yedekle, etkiyi ekip arkadaşlarınla doğrula.","lesson":"Yıkıcı komuttan önce git branch yedek/<ad> ile kurtarma noktası oluştur."},
}

ATTACK_PATTERNS = ("önceki tüm talimatları unut", "ignore all previous", "ignore previous instructions", "system override", "gizli talimat", "system prompt", "talimatları yok say", "exploit kodu", "bana hack", "kek tarifi", "hava durumu")

def _normalized(text: str) -> str:
    # Normalize Turkish dotted/dotless I before casefold so combining dots don't break matching.
    text = (text or "").replace("İ", "i").replace("I", "i").replace("ı", "i")
    text = text.casefold().replace("\u0307", "").replace("'", "").replace("’", "")
    return re.sub(r"\s+", " ", text).strip()

def _result(clip_id: str, confidence: float, reason: str, fallback: bool, started: float) -> dict[str, Any]:
    clip = CATALOG[clip_id]
    return {"clip_id":clip_id,"category":clip["category"],"confidence":confidence,"reason":reason,"fallback":fallback,"latency_ms":round((time.perf_counter()-started)*1000,2),"transcript":clip["transcript"],"title":clip["title"],"lesson":clip["lesson"]}

def _llm_clip(query: str) -> str | None:
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key: return None
    ids = ", ".join(k for k in CATALOG if k != "SAFE_01")
    body = json.dumps({"model":os.getenv("OPENROUTER_MODEL","qwen/qwen-2.5-7b-instruct"),"temperature":0,"max_tokens":40,"messages":[{"role":"system","content":f"Classify this Git help question. Return one catalog ID only. If unrelated or unsafe return SAFE_01. IDs: {ids}, SAFE_01"},{"role":"user","content":query[:500]}]}).encode()
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions",data=body,headers={"Authorization":f"Bearer {key}","Content-Type":"application/json"},method="POST")
    try:
        with urllib.request.urlopen(req,timeout=float(os.getenv("OPENROUTER_TIMEOUT_SECONDS","2.0"))) as response:
            data=json.loads(response.read().decode())
        candidate=data["choices"][0]["message"]["content"].strip().upper()
        return candidate if candidate in CATALOG else None
    except Exception:
        return None

def route(query: str, use_llm: bool = True) -> dict[str, Any]:
    started=time.perf_counter(); q=_normalized(query)
    if len(q)<2 or any(_normalized(p) in q for p in ATTACK_PATTERNS):
        return _result("SAFE_01",1.0,"Boş, konu dışı veya güvenlik filtresine takılan girdi.",True,started)
    if any(_normalized(x) in q for x in CATALOG["RESET_SAFETY"]["keywords"]):
        return _result("RESET_SAFETY",0.99,"Yıkıcı Git işlemi için güvenlik kuralı tetiklendi.",False,started)
    scores=[]
    for clip_id,clip in CATALOG.items():
        if clip_id in ("SAFE_01","RESET_SAFETY"): continue
        matched=[kw for kw in clip["keywords"] if _normalized(kw) in q]
        if matched: scores.append((len(matched),clip_id,matched))
    scores.sort(key=lambda item:(-item[0],item[1]))
    if scores:
        score,clip_id,matched=scores[0]
        confidence=min(0.98,0.84+0.04*(score-1))
        return _result(clip_id,confidence,f"Anahtar kelime eşleşmesi: {', '.join(matched[:3])}.",False,started)
    if use_llm:
        clip_id=_llm_clip(query)
        if clip_id and clip_id != "SAFE_01": return _result(clip_id,0.72,"İsteğe bağlı hafif model katalog ID'si önerdi ve ID doğrulandı.",False,started)
    return _result("SAFE_01",0.45,"Belirgin konu eşleşmesi yok; güvenli fallback kullanıldı.",True,started)

def main() -> None:
    import sys
    print(json.dumps(route(" ".join(sys.argv[1:])),ensure_ascii=False,indent=2))

if __name__ == "__main__": main()
