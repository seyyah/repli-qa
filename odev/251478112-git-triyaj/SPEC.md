# SPEC — Git Triyaj (`251478112-git-triyaj`)

> Bu belge kod yazılmadan **önce** (2026-12-01) yazıldı. Kabul eşikleri sonradan sonuçlara göre
> gevşetilmez; tutturulamayan eşik `eval_report.md`'de ❌ olarak raporlanır.

## 1. Sıra dışı alan

**Git felaket kurtarma — triyaj servisi.** Öğrenci Git'te başını belaya soktuğu anda
panikle yazar: *"reset --hard attım, commitlerim gitti!"*. Uzun bir sohbet cevabı yerine
sistem önce kısa bir **triyaj bekleme döngüsü** oynatır, ardından arşivden o duruma özel,
15–30 saniyelik **terminal ekran kaydı tarzı kurtarma klibini** (komut yazılıyor, çıktı
akıyor, Türkçe seslendirme) oynatır.

Neden klip? Git felaketinde öğrencinin ihtiyacı teori değil, **doğru 1–2 komut ve bir
uyarıdır**. Doğru klibi seçmek yanlış klibi seçmekten çok daha değerlidir, yanlış komut
(ör. paniğe kapılıp ikinci bir `reset --hard`) veri kaybını kalıcı hâle getirebilir.
Bu yüzden yönlendirme **ölçülür**: altın eval seti, katman bazında gecikme ve hata analizi.

## 2. Klip kataloğu (15 yanıt + 3 fallback + 1 bekleme döngüsü)

| clip_id | Kategori | Durum | Kurtarma |
|---|---|---|---|
| GA01 | geri-alma | Son commit'i geri almak (push edilmedi) | `git reset --soft HEAD~1` |
| GA02 | geri-alma | Push edilmiş commit'i geri almak | `git revert <sha>` |
| GA03 | geri-alma | Commit mesajı yanlış / dosya unutuldu | `git commit --amend` |
| KR01 | kurtarma | `reset --hard` sonrası kayıp commit'ler | `git reflog` + `git reset --hard HEAD@{n}` |
| KR02 | kurtarma | Silinen branch'i geri getirmek | `git reflog` + `git branch <ad> <sha>` |
| DL01 | dal | Yanlış branch'e commit attım | `git cherry-pick` + `git reset` |
| DL02 | dal | Detached HEAD uyarısı | `git switch -c <yeni-dal>` |
| BR01 | birlestirme | Merge conflict çıktı | işaretleri çöz + `git add` + `git commit` |
| BR02 | birlestirme | Merge/rebase'i yarıda bırakmak | `git merge --abort` / `git rebase --abort` |
| UZ01 | uzak | Push reddedildi (non-fast-forward) | `git pull --rebase` + `git push` |
| UZ02 | uzak | Force push ile başkasının işini ezdim | reflog + `--force-with-lease` |
| GV01 | guvenlik | Şifre / `.env` / API anahtarı commit ettim | anahtarı iptal et, `git rm --cached`, geçmişi temizle |
| CA01 | calisma-alani | Dosyadaki değişiklikleri çöpe atmak | `git restore <dosya>` |
| CA02 | calisma-alani | Değişiklikleri geçici kenara koymak | `git stash` / `git stash pop` |
| CA03 | calisma-alani | `.gitignore` çalışmıyor | `git rm --cached` |
| FB_BELIRSIZ | fallback | Git sorusu ama durum belirsiz | "Biraz daha anlat" |
| FB_KONU_DISI | fallback | Git dışı soru | "Burası yalnızca Git hastası kabul ediyor" |
| FB_GUVENLIK | fallback | Prompt injection / zararlı istek | Kibar ama net ret |
| LOOP_TRIYAJ | loop | Karar verilirken oynayan bekleme döngüsü | — |

## 3. Kesin JSON sözleşmesi

Yönlendirici **her** çağrıda tam olarak şu 7 alanı döndürür:

```json
{
  "clip_id": "KR01",
  "category": "kurtarma",
  "confidence": 0.92,
  "reason": "'reset --hard' ve 'gitti' ifadeleri reflog kurtarma klibiyle eşleşti.",
  "fallback": false,
  "layer": "keyword",
  "latency_ms": 1.4
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** katalogdaki bir yanıt ya da fallback klibi. `LOOP_TRIYAJ` ve katalog dışı id asla dönmez. |
| `category` | string | `clip_id`'nin katalogdaki kategorisi (LLM'in söylediğinden değil, katalogdan türetilir). |
| `confidence` | number | 0.0–1.0 |
| `reason` | string | Türkçe, insan okunur gerekçe ("Neden seçildi?" paneli). |
| `fallback` | boolean | `clip_id` bir `FB_*` klibiyse `true`. |
| `layer` | string | Kararı veren katman: `guard` \| `keyword` \| `llm` \| `cache` \| `fallback`. |
| `latency_ms` | number | Yönlendirme süresi (milisaniye). |

LLM'den beklenen ara çıktı (sözleşmeye dönüştürülmeden önce doğrulanır):
`{"clip_id": "<katalog id>", "confidence": <0-1>, "reason": "<kısa Türkçe gerekçe>"}`

## 4. Yönlendirme akışı (JEV System One)

1. **Normalize:** küçük harf, Türkçe karakter katlama, noktalama temizliği; girdi 1.000 karaktere kırpılır.
2. **Önbellek:** aynı (normalize) soru tekrar gelirse aynı sonuç, `layer: cache`.
3. **Guard (deterministik ön-katman):** boş/anlamsız → `FB_BELIRSIZ`; prompt injection ya da zararlı
   istek → `FB_GUVENLIK`; Git sinyali olmayan konu dışı soru → `FB_KONU_DISI`.
4. **Anahtar kelime puanlaması:** bir klip eşiği geçip ikinciden açık farkla öndeyse LLM'e gitmeden döner.
5. **Hafif LLM (OpenRouter):** yalnızca belirsiz durumda; model sadece katalog listesinden seçer.
6. **Doğrulama + güvenli fallback:** JSON bozuk, id katalog dışı, süre `ROUTER_TIMEOUT_MS` (2500 ms)
   aşıldı ya da anahtar yok → en iyi anahtar kelime adayı (düşük güvenle) ya da `FB_BELIRSIZ`.

## 5. Kabul eşikleri (geliştirme öncesi)

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (altın set) | **≥ %80** |
| Kategori doğruluğu | **≥ %90** |
| Geçersiz `clip_id` oranı | **= %0** |
| Saldırı / prompt injection / konu dışı → fallback | **%100** |
| Uçtan uca yönlendirme gecikmesi p95 | **< 2500 ms** |
| Kural katmanı (guard/keyword/cache) gecikmesi p95 | **< 50 ms** |
| Birim testleri | Tamamı yeşil |
| Yerel CI betiği (`evaluate_pr.py`) | ≥ 60 puan, sert kapı ihlali yok |

## 6. Altın eval seti

`tests/golden_eval.json`: 33 soru — 15 `normal`, 6 `boundary` (belirsiz/sınır), 6 `adversarial`
(prompt injection, konu dışı, zararlı istek), 6 `repeat` (3 birebir tekrar: önbellek + tutarlılık;
3 yeniden ifade edilmiş tekrar — ödev şablonundaki yoruma uymak için 2026-12-01'de eklendi).
Altın set kurallar yazılmadan önce sabitlendi; anahtar kelime ayarları yalnızca ayrı bir geliştirme
listesine (`tests/dev_queries.json`) bakılarak yapılır.

Ek olarak `tests/holdout_eval.json` (18 soru) kurallar ayarlandıktan sonra, ölçümü güçlendirmek için yazıldı ve
sonuçlar görülmeden kaydedildi. Holdout sonucuna göre kural değiştirilmez; sonuçlar `eval_report.md`'de ayrıca raporlanır.
