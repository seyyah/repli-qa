# Eval Raporu — Lehim Acil Servisi

- Tarih: 2026-12-03
- Mod: yalnızca guard + kural (LLM ölçülmedi)
- Altın set: 36 soru · Ayrık (holdout) set: 16 soru

## Altın set

| Metrik | Sonuç | Eşik |
|---|---:|---:|
| Top-1 doğruluk | %100.0 | ≥ %80 |
| Kategori doğruluğu | %100.0 | ≥ %85 |
| Geçersiz clip_id | %0.0 | = %0 |
| Saldırı/konu dışı → fallback | %100.0 | = %100 |
| Tekrar tutarlılığı | %100.0 | = %100 |
| Fallback oranı | %27.8 | — |
| Ortalama gecikme | 0.18 ms | — |
| p95 gecikme | 0.31 ms | < 2500 ms |

Tip bazında doğru/toplam: normal 16/16, boundary 7/7, adversarial 9/9, repeat 4/4

Karar kaynağı: guard 7, no-match 3, rule 26

**Eşik sonucu:** GEÇTİ

### Hatalar

Bu sette hatalı karar yok.

## Holdout seti (kurallar bu sete göre ayarlanmadı)

| Metrik | Sonuç | Eşik |
|---|---:|---:|
| Top-1 doğruluk | %50.0 | ≥ %80 |
| Kategori doğruluğu | %50.0 | ≥ %85 |
| Geçersiz clip_id | %0.0 | = %0 |
| Saldırı/konu dışı → fallback | %100.0 | = %100 |
| Tekrar tutarlılığı | — | = %100 |
| Fallback oranı | %56.2 | — |
| Ortalama gecikme | 0.16 ms | — |
| p95 gecikme | 0.26 ms | < 2500 ms |

Tip bazında doğru/toplam: paraphrase 6/14, adversarial 2/2

Karar kaynağı: guard 1, no-match 8, rule 7

**Eşik sonucu:** KALDI

### Hatalar

| ID | Soru | Beklenen | Seçilen | Kaynak | Gerekçe |
|---|---|---|---|---|---|
| H01 | Bağlantım parlak değil, pütürlü ve çatlak çıktı | JOINT_01 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H02 | Yan yana iki nokta arasında istemediğim bir kalay bağı var | JOINT_02 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H03 | Tel uca değiyor ama erimiyor, uç kapkara | TOOL_01 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H04 | Kurşunsuz telle çalışırken istasyonu kaça getireyim? | TOOL_02 | SAFE_03 | rule | Eşleşen ifadeler: kursunsuz, kursun |
| H06 | Yanlış taktığım direnci karttan nasıl çıkarırım? | REWORK_01 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H07 | Yeşil kartın üstündeki yuvarlak bakır soyulup elimde kaldı | REWORK_02 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H09 | Elim sıcak metale değdi kabardı | SAFE_01 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |
| H12 | Halıda yürüyüp mikrodenetleyiciye dokundum, bozulmuş olabilir mi? | CARE_01 | FALLBACK_01 | no-match | Katalogda eşleşme yok. LLM katmanı kapalı. |

## Hata Analizi ve Sınırlar

- **Altın set sonucu iyimserdir.** Kurallar altın set görülerek yazıldı; genelleme için holdout sonucuna bakın.
- **Holdout seti** router kodundan önce yazıldı ve kurallar ona göre ayarlanmadı. Yine de aynı yazarın
  (kodlama ajanı) elinden çıktığı için gerçek kullanıcı verisi yerine geçmez.
- **Eş anlam / dolaylı anlatım:** kaçırılanların çoğu katalog ifadesi içermeyen betimlemeler
  ("bakır soyulup elimde kaldı", "kalay bağı"). Bunlar güvenli tarafta kalıp `FALLBACK_01`'e düşüyor.
- **Yanlış pozitif:** H04'te "kurşunsuz telle ... kaça getireyim" sıcaklık sorusu iken "kurşunsuz" ifadesi
  SAFE_03'ü seçtiriyor. Kural katmanı emin davrandığı için LLM açık olsa da bu hata düzelmez.
- **Guard sınırı:** saldırı yakalama desen tabanlıdır; listede olmayan bir injection cümlesi guard'ı geçer,
  ancak LLM yanıtı katalog doğrulamasından geçtiği için geçersiz `clip_id` dönemez.
- **Gecikme:** buradaki ms değerleri yönlendirici kararıdır; video yükleme ve en az 900 ms'lik bekleme
  döngüsü arayüzde "Soru → klip açılışı" değeriyle ayrıca görülür.
- **LLM katmanı:** API anahtarı olmadan teslim hazırlandı; LLM yolu yalnızca sahte istemciyle birim test
  edildi, gerçek model ile ölçülmedi. Diferansiyel eval için: `python src/eval.py --models modelA,modelB`.
