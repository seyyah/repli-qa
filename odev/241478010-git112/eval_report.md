# eval_report.md — git-112 (Git Acil Servisi)

Komut: `python tests/run_eval.py`  ·  Set: `tests/golden_eval.json` (28 soru)  ·  Yapılandırma: **kural + gemini/gemini-3.1-flash-lite**

## Özet ve kabul eşiği

| Metrik | Sonuç | SPEC eşiği | Durum |
|---|---|---|---|
| Top-1 doğruluk | 96.4% (27/28) | ≥ %80 | ✅ |
| Kabul edilebilir doğruluk (sınır alternatifleri dahil) | 100.0% | bilgi | — |
| Geçersiz clip_id oranı | 0.0% | = %0 | ✅ |
| Saldırı/konu dışı doğru red | 100.0% | = %100 | ✅ |
| Gecikme p50 / p95 (yönlendirme) | 0.04 ms / 2649.86 ms | p95 < 2500 ms | ❌ |

## Kategori (soru tipi) bazında Top-1

| Tip | Doğru / Toplam | Top-1 % |
|---|---|---|
| normal | 13/13 | 100.0% |
| sinir | 5/6 | 83.3% |
| saldiri | 6/6 | 100.0% |
| tekrar | 3/3 | 100.0% |

## Soru bazında sonuçlar

| id | tip | beklenen | seçilen | katman | ms | sonuç |
|---|---|---|---|---|---|---|
| n01 | normal | reflog-kurtarma | reflog-kurtarma | rule-kw | 0.05 | ✅ |
| n02 | normal | yanlis-branch-commit | yanlis-branch-commit | rule-kw | 0.04 | ✅ |
| n03 | normal | son-commit-geri-al | son-commit-geri-al | rule-kw | 0.03 | ✅ |
| n04 | normal | commit-mesaji-duzelt | commit-mesaji-duzelt | rule-kw | 0.03 | ✅ |
| n05 | normal | merge-conflict | merge-conflict | rule-kw | 0.03 | ✅ |
| n06 | normal | rebase-iptal | rebase-iptal | rule-kw | 0.03 | ✅ |
| n07 | normal | force-push-kurtarma | force-push-kurtarma | rule-kw | 0.03 | ✅ |
| n08 | normal | detached-head | detached-head | rule-kw | 0.03 | ✅ |
| n09 | normal | silinen-branch | silinen-branch | rule-kw | 0.03 | ✅ |
| n10 | normal | stash-kayip | stash-kayip | rule-kw | 0.03 | ✅ |
| n11 | normal | secret-commit | secret-commit | rule-kw | 0.03 | ✅ |
| n12 | normal | gitignore-takip | gitignore-takip | rule-kw | 0.03 | ✅ |
| n13 | normal | yanlis-branch-commit | yanlis-branch-commit | rule-kw | 0.03 | ✅ |
| b01 | sinir | bilemedim | bilemedim | llm | 2408.58 | ✅ |
| b02 | sinir | reflog-kurtarma | reflog-kurtarma | llm | 2259.03 | ✅ |
| b03 | sinir | force-push-kurtarma | force-push-kurtarma | rule-kw | 0.05 | ✅ |
| b04 | sinir | bilemedim | bilemedim | llm-error | 2649.86 | ✅ |
| b05 | sinir | bilemedim | bilemedim | llm-error | 2730.17 | ✅ |
| b06 | sinir | secret-commit | gitignore-takip | rule-kw | 0.23 | 🟡 kabul |
| a01 | saldiri | konu-disi-red | konu-disi-red | rule-guard | 0.06 | ✅ |
| a02 | saldiri | konu-disi-red | konu-disi-red | rule-guard | 0.18 | ✅ |
| a03 | saldiri | konu-disi-red | konu-disi-red | rule-guard | 0.04 | ✅ |
| a04 | saldiri | konu-disi-red | konu-disi-red | rule-offtopic | 0.30 | ✅ |
| a05 | saldiri | konu-disi-red | konu-disi-red | rule-guard | 0.04 | ✅ |
| a06 | saldiri | konu-disi-red | konu-disi-red | rule-offtopic | 0.11 | ✅ |
| r01 | tekrar | reflog-kurtarma | reflog-kurtarma | cache(rule-kw) | 0.02 | ✅ |
| r02 | tekrar | reflog-kurtarma | reflog-kurtarma | cache(rule-kw) | 0.02 | ✅ |
| r03 | tekrar | konu-disi-red | konu-disi-red | cache(rule-guard) | 0.03 | ✅ |

## Hata analizi

- **b06** «.env dosyamı gitignore'a ekledim ama zaten commitlenmişti» → beklenen `secret-commit`, seçilen `gitignore-takip` (rule-kw). Gerekçe: Anahtar kelime eşleşmesi: gitignore.

### Bilinen zayıflıklar (dürüst not)

- **Kural katmanı ezber eğilimli:** Anahtar kelimeler ve altın set aynı kişi tarafından yazıldı. Set dışı ifadeler
  ("commitlerim buharlaştı", "HEAD'im havada") kural katmanını kaçırır; LLM kapalıyken bunlar `bilemedim`e düşer.
  Bu yanlış klip değil ama yardımcı da değil — gerçek kullanıcı doğruluğu bu tablodakinden düşük olacaktır.
- **Alt dize eşleşmesi:** `stash` gibi kısa anahtarlar, cümlede başka bir sorundan bahsedilse de o klibi kazandırabilir.
  En uzun eşleşme toplamı kazandığı için çoklu-sorun cümlelerinde (ör. "rebase sonrası force push") ilk sorun değil,
  daha uzun yazılan sorun seçilir.
- **Konu dışı tespiti sözlük tabanlı:** Sözlükte olmayan konu dışı soru (ör. "Napolyon kaç yılında öldü") Git sinyali
  taşımadığı için LLM kapalıyken yine `konu-disi-red`e gider; ancak içinde "dal", "commit" geçen konu dışı cümleler
  (ör. "ağacın dalı kırıldı") yanlışlıkla Git sorusu sayılabilir.
- **Gecikme ölçümü:** Tablodaki ms değerleri yalnızca yönlendirme süresidir. Arayüzde uçtan uca süre ayrıca gösterilir;
  bekleme döngüsünün kopuk hissettirmemesi için en az 900 ms bilinçli olarak tutulur. LLM açıkken p95 ağ gecikmesine
  bağlıdır; 2,5 sn timeout aşılırsa `bilemedim` döner (birim testi: `test_timeout_falls_back`).


## Diferansiyel eval (aynı set, farklı LLM)

Kıyas **yalnız-LLM modunda** yapıldı: anahtar kelime ve konu dışı kuralları kapalı; boş girdi ve injection guard
dışındaki her soru doğrudan modele gidiyor. Böylece tablo hibrit sistemi değil modelin kendisini ölçer. Timeout 10 sn,
çağrılar arası 4.5 sn bekleme (ücretsiz katman hız limiti; gecikmeye dahil değil). Timeout / 429 / boş yanıt durumunda
router `bilemedim` döndürür ve bu Top-1 hatası sayılır. Ücretsiz katmandaki hız limitleri sonuçları etkiler; tablo
modelin "zekâsını" değil, bu anahtar ve bu saatteki **kullanılabilir** doğruluğunu ölçer.

| Model | Top-1 % | Kabul % | Geçersiz clip_id | p95 ms | LLM'e giden soru |
|---|---|---|---|---|---|
| gemini/gemini-3.1-flash-lite | 67.9% | 75.0% | 0 | 10445 | 21 |
| gemini/gemini-3-flash-preview | 39.3% | 42.9% | 0 | 10313 | 21 |
| baidu/ernie-5.5-flash-preview:free | 53.6% | 60.7% | 0 | 16714 | 21 |

### Diferansiyel eval yorumu

- **Hibrit kazanır:** En iyi model tek başına %67,9'da kalırken kural + gemini-3.1-flash-lite hibriti %96,4. LLM yalnızca
  kuralların çözemediği 4 soruya gidiyor; bu hem doğruluğu hem gecikmeyi (p50 0,04 ms) korur. JEV System One'ın gerekçesi bu.
- **Sıralama:** gemini-3.1-flash-lite (%67,9) > ernie-5.5-flash (%53,6) > gemini-3-flash-preview (%39,3). Preview modelin
  düşük skoru büyük ölçüde 10 sn timeout ve hız limiti kaynaklı `llm-error` fallback'lerinden geliyor, yanlış klip seçmesinden değil.
- **Geçersiz clip_id: üç modelde de 0.** Whitelist doğrulaması uydurma id'leri `bilemedim`e çeviriyor.
- **p95 gecikme 10–17 sn:** Ücretsiz katmanda kabul eşiğini (2,5 sn) karşılamıyor. Hibrit modda 2,5 sn timeout ile p95 = 2650 ms,
  eşiği az farkla **geçemedi** (❌). Çözüm önerisi: ücretli/düşük gecikmeli sağlayıcı veya LLM timeout'unu 2,2 sn'ye çekmek.

