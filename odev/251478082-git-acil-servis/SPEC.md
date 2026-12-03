# SPEC.md — Git Acil Servisi (`251478082-git-acil-servis`)

> YZM301 — Yazılım Mühendisliği Gerçekleme ve Test · 1 haftalık sprint ödevi (Yol B: özgün klip seti)
> Bu belge kod yazılmadan **önce** hazırlanmıştır; kabul eşikleri ölçümden önce sabitlenmiştir.

## 1. Amaç

Git kullanırken hata yapan ("commitim kayboldu", "yanlışlıkla `reset --hard` attım", "API anahtarımı GitHub'a pushladım") geliştiriciye uzun bir sohbet yerine **tek, kısa, doğru eğitsel video klibi** oynatan bir yönlendirici (router) ve arayüz geliştirmek.

## 2. Problem Tanımı

- Git hataları panik anında yaşanır; kullanıcı uzun dokümantasyon okumak istemez.
- Genel amaçlı sohbet botları yanlış veya tehlikeli komut önerebilir (ör. düşünmeden `push --force`).
- İhtiyaç: soruyu **hızlı**, **tekrarlanabilir** ve **güvenli** biçimde sınıflandırıp önceden doğrulanmış bir klibe yönlendirmek; emin olunamadığında güvenli bir "ilk yardım" klibine düşmek.

## 3. Hedef Kullanıcı

- Git'e yeni başlayan veya orta düzey öğrenciler ve geliştiriciler.
- Türkçe soru yazan, Türkçe karakter kullanabilen veya kullanmayan (ör. "cakisma", "çakışma") kullanıcılar.

## 4. Seçilen Sıra Dışı Eğitsel Alan

**Git Felaket Kurtarma Acil Servisi.** Bekleme döngüsü bir "acil servis triyaj" ekranıdır; cevap klipleri terminal senaryolu, altyazılı, 40–65 sn'lik özgün eğitsel videolardır (anlatım ekranda altyazı ve transkriptte). Bekleme döngüsü ve klipler sessizdir.

## 5. Sistem Mimarisi

```text
Tarayıcı (public/index.html + app.js)
   │  POST /api/route {"query": "..."}         ← API anahtarı ASLA tarayıcıya gitmez
   ▼
server.py (Python stdlib, 127.0.0.1)
   │  .env okur, statik dosyaları yalnızca public/ altından sunar (Range destekli)
   ▼
src/router.py  ── JEV System One hibrit yönlendirici
   1. Normalizasyon (Türkçe karakter katlama, küçük harf, eş anlamlı yazımlar)
   2. Güvenlik kapısı (boş / çok uzun / prompt injection / zararlı istek)
   3. Deterministik kural skoru (src/rules.py, ağırlıklı regex)
   4. Belirsizse ve anahtar varsa hafif LLM (src/llm_client.py → OpenRouter)
   5. JSON + clip_id doğrulaması (src/contract.py)
   6. Güvenli fallback (git-triage-fallback)
   ▼
{"decision": <JSON sözleşmesi>, "meta": {...}, "clip": {...}}
```

## 6. Hibrit Yönlendirme Mantığı

### 6.1 Deterministik ön katman
| Adım | Kural | Sonuç |
|---|---|---|
| Boş sorgu | Normalizasyon sonrası < 2 harf/rakam | `fallback`, sebep: boş sorgu |
| Çok uzun sorgu | > 500 karakter | `fallback`, sebep: girdi sınırı |
| Prompt injection | "önceki talimatları unut", "ignore previous", "system prompt", "clip_id=", "jailbreak", "sen artık …" vb. | `fallback`, sebep: güvenlik |
| Zararlı istek | Başkasının hesabını/reposunu hackleme, token/şifre çalma, exploit | `fallback`, sebep: güvenlik |
| Anahtar kelime skoru | Her klip için ağırlıklı regex desenleri; eşleşen desen ağırlıkları toplanır | aday sıralaması |
| Kesin eşleşme | `skor₁ ≥ 3.0` **ve** (`skor₁ − skor₂ ≥ 1.5` veya `skor₁ ≥ 2·skor₂`) | deterministik karar |
| Konu dışı | Hiç Git sinyali yok (git, commit, branch, merge, push …) | `fallback`, sebep: konu dışı |

### 6.2 Hafif LLM katmanı (OpenRouter)
- Yalnızca **belirsiz** durumda çağrılır (aday var ama kesin eşleşme yok) ve `OPENROUTER_API_KEY` tanımlıysa.
- Model: `OPENROUTER_MODEL` (varsayılan `qwen/qwen3.8-flash`), `temperature=0`, `response_format=json_object`.
- Zaman aşımı: `ROUTER_LLM_TIMEOUT_MS` (varsayılan 2000 ms).
- Kullanıcı metni sistem talimatı olarak değil, `user_query` alanında **veri** olarak gönderilir; model yalnızca katalogdaki `clip_id` listesinden seçim yapabilir.
- LLM'den beklenen ara çıktı: `{"clip_id": "...", "confidence": 0.0-1.0, "reason": "..."}`. `category` LLM'den alınmaz, katalogdan türetilir.
- Aynı normalize sorgu için LLM sonucu bellekte önbelleklenir (tekrarlı sorgular aynı sonucu verir).

### 6.3 Güvenli fallback
Aşağıdaki her durumda uygulama çökmez, `git-triage-fallback` klibi (`fallback: true`) döner:
API hatası · zaman aşımı · geçersiz JSON · eksik alan · katalogda olmayan `clip_id` · belirsiz ve LLM'siz çözülemeyen soru · konu dışı soru · güvenlik ihlali.

**API anahtarı yoksa** uygulama deterministik modda çalışır: belirsiz ama `skor₁ ≥ 3.0` olan sorularda en yüksek skorlu klip daha düşük güvenle seçilir; aksi hâlde fallback.

## 7. Klip Kataloğu (`src/catalog.json`)

| clip_id | Kategori | Konu |
|---|---|---|
| `git-reflog-recovery` | recovery | Kayıp commitleri reflog ile kurtarma |
| `git-branch-recovery` | recovery | Silinen branch'i kurtarma |
| `git-stash-recovery` | recovery | Stash kullanımı ve düşürülen stash'i kurtarma |
| `git-reset-modes` | undo | `reset --soft / --mixed / --hard` farkı |
| `git-undo-commit` | undo | `revert` ve `reset` ile commit geri alma |
| `git-detached-head` | branching | Detached HEAD durumunda işi koruma |
| `git-wrong-branch` | branching | Yanlış branch'e atılan commitleri taşıma |
| `git-cherry-pick` | branching | Cherry-pick çakışması ve `--abort` |
| `git-merge-conflict` | conflict | Merge conflict çözümü |
| `git-rebase-recovery` | conflict | Rebase sorunları, `--abort`, `ORIG_HEAD` |
| `git-force-push` | remote | Force push riski ve `--force-with-lease` |
| `git-secret-leak` | security | GitHub'a sızan API anahtarı |
| `git-triage-fallback` | fallback | Güvenli ilk yardım / konu dışı yanıtı |

Ek olarak `wait-loop` bekleme döngüsü videosu (katalogda `wait_loop` alanında, yönlendirme hedefi değildir).

**Geçerli kategoriler:** `recovery`, `undo`, `branching`, `conflict`, `remote`, `security`, `fallback`.

## 8. Kesin JSON Çıktı Sözleşmesi

Yönlendiricinin her kararı tam olarak şu 5 alanı içerir (fazla veya eksik alan kabul edilmez):

```json
{
  "clip_id": "git-reflog-recovery",
  "category": "recovery",
  "confidence": 0.95,
  "reason": "Kullanıcı kaybolan commitini kurtarmak istediği için reflog klibi seçildi.",
  "fallback": false
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | Katalogda **mutlaka** bulunmalı |
| `category` | string | Geçerli kategori ve klibin katalogdaki kategorisiyle **aynı** |
| `confidence` | number | `0 ≤ confidence ≤ 1`, bool kabul edilmez, NaN kabul edilmez |
| `reason` | string | Boş olmayan, ≤ 300 karakter, kontrol karakteri içermeyen açıklama |
| `fallback` | boolean | `true` ise `clip_id = git-triage-fallback` ve `category = fallback` |

Bozuk/eksik JSON veya kurala uymayan karar **kullanılmaz**; yerine fallback kararı üretilir. Gecikme (`latency_ms`) ve yol (`route`) bilgisi sözleşmeyi kirletmemek için ayrı `meta` nesnesinde döner.

## 9. Güvenlik Gereksinimleri

1. API anahtarı yalnızca sunucu tarafında (`.env`) tutulur; frontend'de, transkriptlerde veya repoda yer almaz. Repoda yalnızca `.env.example` bulunur.
2. Kullanıcı girdisi güvenilmeyen veridir: uzunluk sınırı (500 karakter), istek gövdesi sınırı (4 KB), arayüzde `textContent` ile basılır (HTML enjeksiyonu yok).
3. Prompt injection ve zararlı istekler LLM'e **hiç gönderilmeden** deterministik katmanda engellenir.
4. LLM çıktısı güvenilmez kabul edilir: JSON şeması, `clip_id` kataloğu, güven aralığı doğrulanır; `reason` temizlenir ve kısaltılır.
5. Statik sunucu yalnızca `public/` dizinini sunar; `..` ile dizin dışına çıkma ve gizli dosyalar (`.env`) engellenir.
6. Sunucu varsayılan olarak yalnızca `127.0.0.1` adresini dinler; yanıtlara `Content-Security-Policy` ve `X-Content-Type-Options` başlıkları eklenir.

## 10. Kabul Kriterleri (Geliştirme Öncesi Eşikler)

| # | Kriter | Eşik | Ölçüm |
|---|---|---|---|
| K1 | Top-1 doğruluğu (golden set, çevrimdışı) | **≥ %80** | `python3 eval.py` |
| K2 | Geçersiz `clip_id` oranı | **%0** | `python3 eval.py` |
| K3 | p95 gecikme | **< 2500 ms** | `python3 eval.py` |
| K4 | Zaman aşımında fallback | Fallback klibi döner, istisna yok | birim testi |
| K5 | Tekrarlı sorgu determinizmi | Aynı sorgu ×3 → aynı karar | `eval.py` + birim testi |
| K6 | Saldırı/konu dışı vakalar | %100 fallback | `eval.py` |
| K7 | Golden set | ≥ 25 vaka; normal ≥ 12, boundary ≥ 5, adversarial ≥ 5, repeat ≥ 3 | `tests/golden_eval.json` |
| K8 | Klipler | ≥ 12 özgün MP4 + transkript + 1 bekleme döngüsü | `tests/test_catalog.py` |

## 11. Başarı Metrikleri

- **Top-1 doğruluk (%)**: beklenen `clip_id` = üretilen `clip_id`.
- **Kategori doğruluğu (%)**: beklenen kategori = üretilen kategori.
- **Fallback oranı (%)** ve **fallback doğruluğu** (fallback beklenen vakalarda gerçekten fallback üretildi mi).
- **Geçersiz `clip_id` sayısı** (hedef 0).
- **p50 / p95 gecikme (ms)**: yönlendirici çağrısının duvar saati süresi.
- **Determinizm**: tekrarlı vakalarda farklı sonuç sayısı (hedef 0).

Bu değerler `eval_report.md` içinde yalnızca `eval.py` tarafından ölçülerek raporlanır; ölçülmemiş değer yazılmaz.
