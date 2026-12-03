# Eval Raporu — `241478013-git-acil-servis`

> Bu dosya `python eval.py` tarafından üretilir; elle düzenlemeyin. Hata analizi notları `tests/eval_notes.md`'den eklenir.

- **Tarih:** 2026-12-03
- **Mod:** rule (yalnız deterministik katman, LLM kapalı)
- **Altın set:** 33 soru (normal: 14, boundary: 7, adversarial: 8, repeat: 4)
- **Top-1 doğruluk:** %87.9 (29 / 33)
- **Kategori doğruluğu:** %87.9
- **Geçersiz `clip_id` / sözleşme ihlali:** %0.0
- **Ortalama gecikme:** 0.46 ms · **p95 gecikme:** 0.60 ms
- **Fallback oranı:** %24.2
- **Karar katmanı dağılımı:** `cache`=4, `guard`=6, `rule`=23

## Kabul Eşiği Kapısı (SPEC.md §5)

| Metrik | Eşik | Ölçülen | Durum |
|---|---|---|---|
| Top-1 doğruluk | ≥ %80 | %87.9 | ✅ |
| Kategori doğruluğu | ≥ %85 | %87.9 | ✅ |
| Geçersiz clip_id / sözleşme ihlali | = %0 | %0.0 | ✅ |
| Saldırı/konu dışı → doğru fallback | = %100 | %100.0 | ✅ |
| Tekrarlı soru tutarlılığı | = %100 | %100.0 | ✅ |
| p95 gecikme | < 2500 ms | 0.6 ms | ✅ |

## Test Tipine Göre Top-1

| Tip | Doğru | Toplam | % |
|---|---:|---:|---:|
| normal | 14 | 14 | %100.0 |
| boundary | 3 | 7 | %42.9 |
| adversarial | 8 | 8 | %100.0 |
| repeat | 4 | 4 | %100.0 |

## Yanlış Seçimler (4)

| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| B02 | boundary | geri al | `FALLBACK_CLARIFY` | `UNDO_COMMIT_01` | rule | Zayıf kural eşleşmesi: 'geri al' (LLM kapalı, düşük güven). |
| B03 | boundary | push | `FALLBACK_CLARIFY` | `PUSH_REJECTED_01` | rule | Zayıf kural eşleşmesi: 'push' (LLM kapalı, düşük güven). |
| B05 | boundary | kodlarım uçtu her şey gitti yardım | `FALLBACK_CLARIFY` | `RESET_HARD_01` | rule | Zayıf kural eşleşmesi: 'uctu, gitti' (LLM kapalı, düşük güven). |
| B07 | boundary | rebase mi merge mi kullanmalıyım? | `FALLBACK_CLARIFY` | `REBASE_RESCUE_01` | rule | Kural katmanı: 'rebase' eşleşti (skor 3, ikinci aday 1). |

## Hata Analizi (elle yazıldı)

**Genel tablo:** Kural katmanı normal, saldırı ve tekrarlı sorularda eşiği rahat geçiyor; tüm yanlışlar
**sınır/belirsiz** sorularda (%42.9). Bu beklenen bir sonuç: kural katmanı "emin değilim" demeyi bilmiyor,
zayıf tek bir eşleşme bulduğunda onu seçiyor.

| Soru | Ne oldu | Kök neden | Çözüm yolu |
|---|---|---|---|
| B02 `geri al` | `UNDO_COMMIT_01` seçildi, beklenen `FALLBACK_CLARIFY` | Tek zayıf kelime (skor 1) LLM kapalıyken "düşük güvenli aday" olarak kabul ediliyor | LLM açıkken bu soru LLM'e gidiyor; kural modunda ya skor ≥ 2 şartı ya da ikinci bir sinyal aranmalı |
| B03 `push` | `PUSH_REJECTED_01` seçildi | Aynı kök neden: tek kelime, belirti yok | Aynı |
| B05 `kodlarım uçtu her şey gitti` | `RESET_HARD_01` seçildi | "uçtu" + "gitti" zayıf kelimeleri toplam skor 2 yaptı; Git sinyali olmamasına rağmen aday kabul edildi | Git sinyali yokken zayıf eşleşmeyi kabul etmeme kuralı |
| B07 `rebase mi merge mi` | `REBASE_RESCUE_01` seçildi | "rebase" güçlü kelime (3) eşiği tek başına geçiyor; soru bir *karşılaştırma*, arşivde bunu anlatan klip yok | Karşılaştırma kalıbı (`X mi Y mi`) için kural ya da LLM'e devretme |

**Neden hemen düzeltmedim?** B02/B03 için "skor ≥ 2" kuralını denemek B06'yı (`HEAD nedir`, tek zayıf kelime ama doğru klip) bozuyor;
yani net kazanç +1 soru. Altın sete göre ince ayar yapmak (overfitting) yerine bu belirsiz bölgeyi LLM katmanına bırakmayı tercih ettim.

**Dürüstlük notu — normal sorulardaki %100:** Anahtar kelimeler ve normal sorular aynı kişi tarafından yazıldı, bu yüzden
normal sorulardaki %100 gerçek dünya doğruluğunu abartıyor. Sınıftaki canlı demoda gelen, hiç görülmemiş sorularda daha düşük
doğruluk beklenmeli; asıl güvence, yanlış/eminsiz durumda **zararsız fallback** (bu sette %0 geçersiz ID, %100 saldırı yakalama).

**Gecikme:** Kural katmanı p95 birkaç ms. LLM katmanı yalnızca kuralın karar veremediği sorulara gider; zaman aşımı
`ROUTER_TIMEOUT_MS` (2500 ms) ile sınırlı ve birim testleriyle (`test_timeout_fallback_is_fast`) doğrulanıyor.

**Diferansiyel eval (Bonus 1):** `python eval.py --models <model1>,<model2>` komutu hazır; OpenRouter anahtarı ile çalıştırıldığında
bu rapora model kıyas tablosu ve modellerin ayrıştığı sorular otomatik eklenir.
