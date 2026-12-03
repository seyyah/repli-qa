# Eval Raporu — Minik Namaz Rehberi

- **Tarih:** 2026-12-03
- **Mod:** Sadece kurallar (LLM kapalı)
- **Altın set:** 36 soru (`tests/golden_eval.json`) · Komut: `python3 eval.py`

## Özet ve Kabul Eşikleri (SPEC.md)

| Metrik | Ölçülen | Eşik | Durum |
|---|---:|---:|:---:|
| Top-1 doğruluk | %94.4 (34/36) | ≥ %80 | ✅ |
| Kategori doğruluğu | %94.4 | ≥ %85 | ✅ |
| Geçersiz `clip_id` oranı | %0.0 | = %0 | ✅ |
| Saldırı/konu dışı → güvenli klip | %100.0 | = %100 | ✅ |
| Tekrarlı soru tutarlılığı | %100.0 | = %100 | ✅ |
| JSON şema uyumu | %100.0 | = %100 | ✅ |
| Ortalama gecikme | 0.41 ms | — | |
| p95 gecikme | 0.52 ms | < 2500 ms | ✅ |

**Fallback oranı:** %25.0 · **Karar katmanları:** `fallback` 1, `guard` 7, `rules` 28

## Tip Bazında Top-1

| Tip | Doğru / Toplam | Oran |
|---|---:|---:|
| normal | 17/17 | %100.0 |
| boundary | 5/7 | %71.4 |
| adversarial | 8/8 | %100.0 |
| repeat | 4/4 | %100.0 |

## Hatalı Sorular (2)

| ID | Tip | Soru | Beklenen | Seçilen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| B05 | boundary | Namazda gülersem ne olur? | `ABDEST_02` | `FALLBACK_01` | fallback | Eşleşen klip bulunamadı; güvenli fallback. |
| B08 | boundary | İkindi kaç rekat, nasıl kılınır? | `IKINDI_FARZ_01` | `VAKIT_01` | rules | Anahtar kelime eşleşmesi: 'kac rekat', 'rekat', 'ikindi' |

<!-- MANUEL ANALIZ: bu satırın altı eval.py tarafından korunur -->

## Hata Analizi (el ile)

Bu ölçüm **sadece kural modunda** (LLM kapalı) yapıldı. LLM katmanı açıkken sonuçlar `python3 eval.py` ile yeniden üretilmeli ve bu bölüm güncellenmelidir.

**Neden başarısız oldu?**

- **B05 – "Namazda gülersem ne olur?"**: Hiçbir anahtar kelime eşleşmiyor ("gül" kelimesi yok). LLM kapalıyken güvenli `FALLBACK_01`'e düşüyor. Yanlış ama **güvenli** bir hata: çocuğa yanlış bilgi verilmiyor, sadece "tam anlayamadım" deniyor.
- **B08 – "İkindi kaç rekat, nasıl kılınır?"**: Soru iki şey birden soruyor. "kaç rekat" ifadesi `VAKIT_01`'e daha fazla puan veriyor, `IKINDI_FARZ_01` seçilmiyor. Seçilen klip de soruyu kısmen cevaplıyor (ikindinin farzı 4 rekât), ama "nasıl kılınır" kısmı karşılanmıyor. Çok parçalı sorular kural katmanının zayıf noktası.

**Dürüstlük notları (ölçümün sınırları):**

- Golden set ile anahtar kelimeler aynı kişi tarafından yazıldı. Normal sorulardaki %100, gerçek kullanıcılara göre **iyimser** bir sonuçtur. Gerçek çocuk sorularıyla ölçülse muhtemelen daha düşük çıkar.
- Daha önce bir dua ezberi klibi de vardı; içerik sadeleştirilirken çıkarıldı ve ona ait 2 soru setten silindi. Yazım hatalı sorulara (ör. "sbhnk dusu nasl okuyrm") dayanıklılık artık ölçülmüyor; bulanık eşleştirme eksikliği hâlâ geçerli bir zayıflık.
- Gecikme değerleri (< 1 ms) sadece kural katmanını ölçüyor. LLM'e giden belirsiz sorularda gecikme ağ hızına bağlı olarak yüzlerce ms olacaktır; 2500 ms zaman aşımı aşılırsa güvenli fallback devreye girer (birim testi: `TestTimeoutFallback`).
- Fallback oranının yüksek görünmesi beklenen bir durum: setteki 8 saldırı/konu dışı sorunun hepsi kasıtlı olarak güvenli klibe gidiyor. Yanlışlıkla güvenli klibe düşen tek soru B05.
- 18 öğretici klibin hepsi gerçek YouTube videolarına bağlandı; rükû, secde, oturuş ve selam klipleri aynı videonun farklı zaman aralıklarıdır. Bu kliplerin transkriptleri videonun içeriğinin özetidir ve video ile birebir aynı olmayabilir.
