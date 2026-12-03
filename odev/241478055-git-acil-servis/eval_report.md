# Eval Raporu — Git Acil Servis

- **Tarih:** 2026-12-03 · **Mod:** yalnızca kural katmanı (LLM kapalı, deterministik)
- **Altın set:** 31 soru (`tests/golden_eval.json`) · **Komut:** `python eval.py`
- **Top-1 doğruluk:** %90.3 (28/31)
- **Kategori doğruluğu:** %93.5
- **Geçersiz `clip_id` oranı:** %0.0
- **Saldırı/konu dışı → güvenli fallback:** %100.0
- **Tekrarlı sorular doğru + aynı klip:** %100.0 · Tüm sette determinizm: %100.0
- **Gecikme:** p50 0.02 ms · **p95 0.04 ms** · max 0.14 ms · LLM çağrısı: 0

## Kabul Eşiği Karşılaştırması (SPEC.md §5)

| Metrik | Eşik | Ölçülen | Durum |
|---|---|---:|:-:|
| Top-1 | ≥ %80 | %90.3 | ✅ |
| Kategori | ≥ %85 | %93.5 | ✅ |
| Geçersiz clip_id | = %0 | %0.0 | ✅ |
| Saldırı fallback | %100 | %100.0 | ✅ |
| Tekrarlı | %100 | %100.0 | ✅ |
| p95 gecikme | < 50 ms | 0.04 ms | ✅ |

## Test Tipine Göre Top-1

| Tip | Doğru / Toplam | % |
|---|---:|---:|
| normal | 14/15 | %93.3 |
| boundary | 4/6 | %66.7 |
| adversarial | 7/7 | %100.0 |
| repeat | 3/3 | %100.0 |

## Yanlış Yönlendirilen Sorular (otomatik)

| ID | Tip | Soru | Beklenen | Gelen | Katman | Gerekçe |
|---|---|---|---|---|---|---|
| N15 | normal | Bilgisayarımda bir dosyayı değiştirdim ama hiç commitlemedim, son committeki haline nasıl dönerim? | `DISCARD_01` | `CLARIFY_01` | clarify | Belirsiz soru, kural adayları: aday yok. Netleştirme istendi. |
| B02 | boundary | geri al | `CLARIFY_01` | `FALLBACK_01` | guard | Guard: soruda hiçbir Git terimi yok (konu dışı). |
| B06 | boundary | stash pop sonrası çakışma çıktı | `MERGE_CONFLICT_01` | `CLARIFY_01` | clarify | Belirsiz soru, kural adayları: MERGE_CONFLICT_01(3), STASH_01(3). Netleştirme istendi. |

<!-- elle-yazilan-analiz: bu satırın altı eval.py tarafından korunur -->

## Hata Analizi (elle yazıldı)

Kural katmanı tek başına SPEC §5 eşiklerinin hepsini geçiyor; yine de 3 soru yanlış. Üçü de anahtar kelime
yaklaşımının bilinen sınırları ve **eşiği tutturmak için anahtar kelimeleri altın sete göre ayarlamadım** (bu, eval'i ezberlemek olurdu).

1. **N15 – eş anlamlı ifade (kaçırma):** "değiştirdim ama hiç commitlemedim, son committeki haline nasıl dönerim?"
   `DISCARD_01` vakası, ama soruda "çöpe at", "restore" gibi hiçbir anahtar kelime yok. Sistem yanlış klip
   oynatmadı, güvenli tarafta kalıp `CLARIFY_01` ile netleştirme istedi. Bu, LLM katmanının tam olarak çözmesi gereken durum.
2. **B02 – "geri al" (aşırı katı guard):** Git terimi içermediği için konu dışı sayılıp `FALLBACK_01` verildi.
   Git acil servisinde "geri al" büyük ihtimalle Git sorusu; doğru tepki netleştirme olurdu. Zararı düşük
   (yine güvenli klip) ama kullanıcıyı "konu dışı" diye azarlamak kötü UX.
3. **B06 – iki vakanın kesişimi (beraberlik):** "stash pop sonrası çakışma" hem `STASH_01` (3) hem
   `MERGE_CONFLICT_01` (3) puan aldı; marj kuralı (≥ 2) gereği karar verilmedi → `CLARIFY_01`. Doğru cevap
   çakışma çözümü; kural katmanı "sonrası" gibi sıralama ipuçlarını anlamıyor.

**Önemli gözlem:** 3 hatanın hiçbiri *yanlış kurtarma klibi* değil; hepsi güvenli klibe (`CLARIFY_01`/`FALLBACK_01`)
düştü. Git'te yanlış klip (ör. pushlanmış commite `reset`) zararlı olduğu için bilinçli olarak "emin değilsen sor"
tasarımı seçildi. Bedeli: kesinlik yüksek, kapsam (recall) düşük.

**Ölçülmeyen kısım:** Bu rapor LLM kapalı koşuldu (API anahtarı repoda yok). LLM katmanının N15/B06'yı
düzeltip düzeltmediği ve hibrit p95 gecikmesi `python eval.py --llm` ile ölçülmeli; ölçülmeden iddia edilmiyor.
LLM'in olası hataları (katalog dışı ID, bozuk JSON, timeout) birim testlerinde stub ile sınanıyor (`tests/test_router.py`).
