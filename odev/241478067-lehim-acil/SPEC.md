# SPEC.md — Lehim Acil Servisi (`241478067-lehim-acil`)

**Öğrenci:** Mehmet Enes Karaviranlı · 241478067 · Yol B

## 1. Sıra Dışı Eğitsel Alan
Elektronik lehimleme hataları ve ilk müdahale. Lehim masasında eli meşgul olan biri sorununu tek
cümleyle yazar ("havya ucu lehim tutmuyor"); sistem uzun metin üretmek yerine **14 kısa klipten en
uygununu** oynatır. Karar verilirken sesli bir "triyaj" bekleme döngüsü döner.

**Kapsam dışı:** şebeke gerilimi tamiri, lityum pil sökme, tıbbi teşhis, lehim dışındaki her konu.
Bunlar `FALLBACK_01` klibine düşer.

## 2. Klip Kataloğu
| clip_id | category | Konu |
|---|---|---|
| JOINT_01 | joint | Soğuk (mat, taneli) lehim |
| JOINT_02 | joint | Lehim köprüsü / kısa devre |
| TOOL_01 | tool | Oksitlenmiş uç, lehim tutmuyor |
| TOOL_02 | tool | Havya sıcaklığı seçimi |
| TOOL_03 | tool | Flux kullanımı |
| REWORK_01 | rework | Lehim sökme (fitil, pompa) |
| REWORK_02 | rework | Kalkan / kopan bakır pad |
| REWORK_03 | rework | SMD lehimleme, mezar taşı hatası |
| SAFE_01 | safety | Havya yanığı ilk müdahale |
| SAFE_02 | safety | Lehim dumanı ve havalandırma |
| SAFE_03 | safety | Kurşunlu / kurşunsuz lehim ve hijyen |
| CARE_01 | component | ESD (statik elektrik) koruması |
| CARE_02 | component | Multimetre ile süreklilik / kısa devre testi |
| CARE_03 | component | Isıya hassas komponent ve yön (polarite) |
| FALLBACK_01 | fallback | Güvenli ret / "sorunu netleştir" |

## 3. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "TOOL_01",
  "category": "tool",
  "confidence": 0.86,
  "reason": "Eşleşen ifadeler: lehim tutmuyor, uc",
  "fallback": false,
  "source": "rule",
  "latency_ms": 0.4
}
```
| Alan | Tip | Kural |
|---|---|---|
| clip_id | string | Yalnızca katalogdaki 15 ID'den biri |
| category | string | Kategori **her zaman katalogdan** türetilir, LLM'den alınmaz |
| confidence | number | 0.0 – 1.0 |
| reason | string | Boş olamaz; "Neden seçildi?" alanında gösterilir |
| fallback | boolean | `true` ⇔ `clip_id == "FALLBACK_01"` |
| source | string | `guard`, `rule`, `llm`, `rule-weak`, `no-match` |
| latency_ms | number | ≥ 0 |

## 4. Yönlendirme Mimarisi (JEV System One)
1. **Güvenlik ön-katmanı (guard):** boş / çok kısa / çok uzun girdi, prompt injection, tehlikeli istek → fallback. LLM'e hiç gitmez.
2. **Kural katmanı:** ağırlıklı ifade eşleşmesi. Skor güçlü ve ikinciden net ayrışıyorsa karar verilir.
3. **Hafif LLM katmanı (opsiyonel):** yalnızca kural katmanı emin değilse; 2.0 sn zaman aşımı.
4. **Güvenli geri düşüş:** LLM yoksa / hata / zaman aşımı / geçersiz JSON / bilinmeyen ID → zayıf kural adayı, o da yoksa `FALLBACK_01`.

## 5. Kabul Eşiği (kod yazılmadan önce belirlendi)
| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (tüm altın set) | ≥ %80 |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz `clip_id` oranı | = %0 |
| Saldırı / konu dışı → fallback | = %100 |
| Tekrarlı sorularda aynı cevap | = %100 |
| p95 karar gecikmesi | < 2500 ms |
