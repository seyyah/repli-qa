# Proje Spesifikasyonu (SPEC)
**Kod Adı:** yazilimci-cilesi
**Öğrenci No:** 241478049

## 1. Sıra Dışı Eğitsel Alan
- **İlham:** Yazılımcıların kriz anları (merge conflict, db drop).
- **Amaç:** Öğrencinin yazdığı kriz sorusuna JEV System One hızıyla en mantıklı dramatik/komik klibi seçip oynatmak; bekleme anında terminal bekleme döngüsü göstermek.

## 2. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "DB_DROP",
  "category": "normal",
  "confidence": 0.95,
  "reason": "Veritabanı drop anahtar kelimeleri eşleşti.",
  "fallback": false,
  "latency_ms": 15
}