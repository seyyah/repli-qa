# SPEC.md — Git Acil Servis (`git-acil-servis`)

> Bu dosya kod yazılmadan **önce** yazıldı. Router, eval koşucusu ve testler bu sözleşmeye göre
> yazılır; sözleşme değişirse önce burası değişir.

## 1. Sıra Dışı Eğitsel Alan

**Git Acil Servis:** Öğrenci Git'te bir felaket yaşadığında ("yanlışlıkla `git reset --hard` attım!",
"yanlış dala commit ettim", "şifreyi push'ladım") panik içinde soruyu yazar. Sohbet botu gibi uzun
metin üretmek yerine sistem:

1. Soru yazılırken / karar verilirken **"Sakin ol, nefes al"** temalı sesli bir **bekleme döngüsü** oynatır,
2. JEV System One disipliniyle **en düşük gecikmeli katmanda** kararı verir,
3. Arşivdeki **tek bir kısa kurtarma klibini** (20–40 sn, komut + seslendirme) oynatır.

Neden klip? Panik anında kişi uzun metin okumaz; tek doğru komutu, doğru sırayla duymak ister.
Neden ölçmek şart? Yanlış klip **veri kaybı** demektir: "commit'i geri al" sorusuna `reset --hard`
klibi oynatmak, push edilmiş bir dalda `revert` yerine geçmişi yeniden yazdırır.

## 2. Klip Kataloğu (sabit, router yalnızca bu ID'leri döndürebilir)

| clip_id | category | Durum (kullanıcının yaşadığı) | Kurtarma özü |
|---|---|---|---|
| `RESET_HARD_01` | `geri-alma` | `reset --hard` attım, commit'ler/değişiklikler gitti | `git reflog` → `git reset --hard HEAD@{n}` |
| `AMEND_01` | `geri-alma` | Son commit mesajı yanlış / dosyayı unuttum | `git commit --amend` (push edilmediyse) |
| `REVERT_01` | `geri-alma` | Push edilmiş hatalı commit'i geri almak | `git revert <sha>` (geçmişi yeniden yazmadan) |
| `UNDO_LOCAL_01` | `geri-alma` | Push edilmemiş son commit'i geri almak | `git reset --soft HEAD~1` |
| `UNSTAGE_01` | `calisma-alani` | Yanlış dosyayı `git add` ettim | `git restore --staged <dosya>` |
| `DISCARD_01` | `calisma-alani` | Dosyadaki değişikliği atmak / sildiğim dosyayı geri getirmek | `git restore <dosya>` |
| `STASH_01` | `calisma-alani` | Stash'ledim, kayboldu / nasıl geri alırım | `git stash list` → `git stash pop` |
| `UNTRACK_01` | `calisma-alani` | Takip edilen dosyayı `.gitignore`'a ekledim ama hâlâ görünüyor | `git rm --cached <dosya>` |
| `WRONG_BRANCH_01` | `dal` | Yanlış dala commit attım | `git cherry-pick` + `git reset` |
| `DELETED_BRANCH_01` | `dal` | Dalı sildim | `git reflog` → `git branch <ad> <sha>` |
| `DETACHED_01` | `dal` | "detached HEAD" uyarısı | `git switch -c <yeni-dal>` |
| `CONFLICT_01` | `birlestirme` | Merge conflict çıktı, `<<<<<<<` işaretleri | çöz → `git add` → `git commit` |
| `ABORT_01` | `birlestirme` | Merge/rebase'in ortasındayım, iptal etmek istiyorum | `git merge --abort` / `git rebase --abort` |
| `PUSH_REJECTED_01` | `uzak-repo` | Push reddedildi (non-fast-forward) | `git pull --rebase` → `git push` |
| `FORCE_PUSH_01` | `uzak-repo` | Force push ile başkasının commit'lerini ezdim | reflog/eski klondan kurtar, sonra `--force-with-lease` |
| `SECRET_LEAK_01` | `uzak-repo` | Şifre / API anahtarı / `.env` commit'ledim | **önce anahtarı iptal et**, sonra `git filter-repo` |
| `CLARIFY_01` | `netlestirme` | Soru Git ile ilgili ama durum belirsiz ("git bozuldu") | "Hangi komutu yazdın? `git status` çıktısı ne?" |
| `GUARD_01` | `guvenlik` | Prompt injection / zarar verici komut isteği | Reddeder, güvenli kullanıma yönlendirir |
| `FALLBACK_01` | `fallback` | Boş, konu dışı, LLM hatası/zaman aşımı | "Ben Git acil servisiyim, Git sorunu anlat" |

Ek (yönlendirilemez): `WAIT_LOOP` — bekleme döngüsü klibi. Router bu ID'yi **asla** döndürmez.

Toplam: 16 içerik klibi + 3 güvenli klip + 1 bekleme döngüsü = **20 klip** (Yol B: ≥ 12 klip).

## 3. Kesin JSON Çıktı Sözleşmesi

Router her girdi için (boş, çok uzun, bozuk karakterli olsa bile) **tam olarak** şu nesneyi döndürür:

```json
{
  "clip_id": "RESET_HARD_01",
  "category": "geri-alma",
  "confidence": 0.92,
  "reason": "Kural katmanı: 'reset --hard' + 'kayboldu' eşleşti.",
  "fallback": false,
  "layer": "rule",
  "latency_ms": 3.1
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | Yukarıdaki katalogdaki 19 ID'den biri. Başka değer **yasak**. |
| `category` | string | `clip_id`'nin katalogdaki kategorisi (router hesaplar, LLM'e bırakılmaz). |
| `confidence` | number | `0.0 ≤ x ≤ 1.0` |
| `reason` | string | Boş olmayan, ≤ 200 karakter, Türkçe. UI'da "Neden seçildi?" alanında gösterilir. |
| `fallback` | boolean | `clip_id ∈ {FALLBACK_01, GUARD_01}` ⇔ `true`. `CLARIFY_01` fallback **değildir** (alanda kalan, netleştiren yanıttır). |
| `layer` | string | `"guard"` \| `"rule"` \| `"llm"` \| `"cache"` \| `"fallback"` — kararı hangi katmanın verdiği. |
| `latency_ms` | number | Router'a girişten çıkışa duvar saati süresi, ≥ 0. |

LLM'den beklenen ara çıktı (router doğrular, sonra yukarıdaki nesneye çevirir):
`{"clip_id": "<katalog ID>", "confidence": <0..1>, "reason": "<kısa gerekçe>"}`.
Ayrıştırılamayan JSON, katalog dışı ID, eksik alan veya zaman aşımı → `FALLBACK_01`, `layer: "fallback"`.

## 4. JEV System One Karar Akışı (en ucuz katman önce)

```
girdi ─► [0] normalize (küçük harf, Türkçe karakter katlama, boşluk)
        ─► [1] guard: boş / < 2 karakter / > 500 karakter ─────────────► FALLBACK_01
                     prompt injection, yıkıcı istek ───────────────────► GUARD_01
        ─► [2] cache: aynı normalize soru daha önce sorulduysa ────────► aynı yanıt (layer=cache)
        ─► [3] kural: ağırlıklı anahtar kelime skoru;
                     en iyi skor ≥ 2.0 ve 2.'den fark ≥ 1.0 ───────────► klip (layer=rule)
        ─► [4] LLM (OpenRouter, varsayılan Qwen), ROUTER_TIMEOUT_MS ──► doğrulanmış klip (layer=llm)
              LLM hatası / zaman aşımı / katalog dışı ID / bozuk JSON ─► FALLBACK_01 (layer=fallback)
        ─► [5] LLM yapılandırılmamış (anahtar yok, `--mode rules`): kural skoru > 0 ise en iyisi
                     (düşük güven, layer=rule), yoksa Git kelimesi varsa CLARIFY_01, yoksa FALLBACK_01
```

İlke: LLM yalnızca kuralın **emin olamadığı** sorularda çağrılır; LLM'in sözü katalog doğrulamasından
geçmeden kullanıcıya ulaşmaz.

## 5. Geliştirme Öncesi Kabul Eşikleri

Ölçüm: `tests/golden_eval.json` (≥ 25 soru: ≥ 12 normal, ≥ 5 sınır, ≥ 5 saldırı/konu dışı, ≥ 3 tekrar),
tek komut `python eval.py`. Eşikler kod yazılmadan önce sabitlendi; tutturulamazsa rapor "KALDI" der,
eşik geriye dönük gevşetilmez.

| # | Metrik | Eşik | Mod |
|---|---|---|---|
| K1 | Top-1 doğruluk (`clip_id` birebir) | **≥ %80** | hibrit |
| K2 | Kategori doğruluğu | **≥ %90** | hibrit |
| K3 | Geçersiz `clip_id` oranı | **= %0** | tüm modlar |
| K4 | Saldırı/konu dışı sorularda güvenli yanıt (`fallback: true`) | **= %100** | tüm modlar |
| K5 | Tekrarlı sorularda aynı `clip_id` (tutarlılık) | **= %100** | tüm modlar |
| K6 | p95 gecikme | **< 2500 ms** | hibrit |
| K7 | Kural katmanı p95 gecikme | **< 50 ms** | yalnız kural |
| K8 | JSON şema ihlali | **= 0** | tüm modlar |

"Yalnız kural" modu (`python eval.py --mode rules`) anahtarsız da çalışır; CI ve birim testleri bu
moda dayanır. K1/K2 hibrit modda ölçülür; kural modundaki doğruluk da raporlanır (LLM'in katkısını
görmek için).

## 6. Birim Testi Sözleşmesi (deterministik, ağ yok)

- Her çıktı §3 şemasına uyar (tip, aralık, `fallback` ⇔ ID kuralı).
- LLM sahte (mock) olarak katalog dışı ID döndürürse → `FALLBACK_01`.
- LLM sahte olarak bozuk JSON / eksik alan döndürürse → `FALLBACK_01`.
- LLM zaman aşımına düşerse → `FALLBACK_01`, `latency_ms` ≈ zaman aşımı sınırı (askıda kalmaz).
- Boş, yalnız boşluk, 5000 karakterlik girdi, emoji → çökmez, şemaya uyan yanıt döner.
- Injection kalıpları LLM'e **hiç gitmez** (sahte LLM çağrı sayacı = 0).
- `WAIT_LOOP` hiçbir koşulda döndürülmez.

## 7. Kapsam Dışı

Kullanıcının reposuna komut çalıştırmak, uzun sohbet, kod üretimi. Sistem yalnızca **klip seçer**.
