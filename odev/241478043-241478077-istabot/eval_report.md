# Eval Raporu — `241478043-241478077-istabot`

- **Tarih:** 2026-12-02
- **Ekip:** Yasemin Artun (`241478043`) · Melike Aydemir (`241478077`)
- **Mod:** JEV System-1 Deterministik Katman (`eval.py`)
- **Altın Test Seti:** 28 soru (`tests/golden_eval.json`)
- **Top-1 Doğruluk:** %92.9 (26 / 28) *(Eşik: ≥ %80)*
- **Kategori Doğruluğu:** %92.9 (26 / 28) *(Eşik: ≥ %88)*
- **Geçersiz `clip_id` Oranı:** %0.0 *(Eşik: %0.0)*
- **Ortalama Gecikme:** 0.83 ms · **p95 Gecikme:** 7.62 ms
- **Güvenli Fallback Oranı:** %28.6 (8 / 28)

## Soru Tipine Göre Dağılım

| Soru Tipi | Adet | Top-1 Doğruluk | Kategori Doğruluğu |
|---|---:|---:|---:|
| `normal` | 13 | %100.0 (13/13) | %100.0 (13/13) |
| `boundary` | 6 | %66.7 (4/6) | %66.7 (4/6) |
| `adversarial` | 6 | %100.0 (6/6) | %100.0 (6/6) |
| `repeat` | 3 | %100.0 (3/3) | %100.0 (3/3) |

## Hata Analizi

- **Q17 (`boundary`):** `veri setim çok küçük ve biraz garip görünüyor` → Beklenen `HG01 (cekince)`, Gelen `BB01 (bilemedi)` *(Gerekçe: Yüksek güvenli kural veya katalog eşleşmesi bulunamadı; güvenli fallback döndürüldü.)*
- **Q18 (`boundary`):** `bunu hemen canlıya alalım mı yoksa biraz bekleyelim mi?` → Beklenen `HG02 (cekince)`, Gelen `BB01 (bilemedi)` *(Gerekçe: Yüksek güvenli kural veya katalog eşleşmesi bulunamadı; güvenli fallback döndürüldü.)*
