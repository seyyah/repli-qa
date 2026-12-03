# SQL Dedektifi Eval Raporu

Çalıştırma: `python eval.py` · Vaka sayısı: **27**

| Metrik | Ölçüm | Eşik |
|---|---:|---:|
| Top-1 doğruluk | 100.00% | ≥ 80% |
| Kategori doğruluğu | 100.00% | ≥ 80% |
| Geçersiz clip_id | 0.00% | 0% |
| JSON sözleşmesi | 100.00% | 100% |
| Adversarial fallback | 100.00% | 100% |
| Ortalama gecikme | 0.03 ms | < 2500 ms |
| p95 gecikme | 0.05 ms | < 2500 ms |
| Başarılı / başarısız | 27 / 0 | — |

## Hata analizi

Tüm golden vakalar beklenen klibe yönlendirildi.


## Yöntem ve sınırlılıklar

Eval, API anahtarı olmadan deterministik katmanı ölçer; harici LLM karşılaştırması bu çalıştırmaya dahil değildir. Gecikme yerel makinede Python süreç içi ölçülmüştür. Medya üretimi için uygulama, katalog açıklamalarını ve geçerli WAV kliplerini kullanır.
