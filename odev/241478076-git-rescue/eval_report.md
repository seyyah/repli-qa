# Eval Raporu — `241478076-git-rescue`

- **Tarih:** 2026-12-02
- **Altın Test Seti:** 25 soru (`tests/golden_eval.json`)
- **Çalışma Modu:** Deterministik Mod (`use_llm=False`, API anahtarı gerektirmeyen gerçek ölçüm)
- **Canlı OpenRouter API Testi:** API anahtarı tanımlı olmadığı için yalnızca deterministik mod ölçüldü (LLM ve hata senaryoları birim testlerinde mock ile doğrulandı)

## 1. Golden Eval Genel Sonuçları
| Metrik | Hedef | Ölçülen Değer |
|---|---|---|
| Top-1 Doğruluk (%) | ≥ %80 | **%100.0** (25 / 25) |
| Kategori Doğruluğu (%) | ≥ %88 | **%100.0** (25 / 25) |
| Fallback Başarı Oranı (%) | %100 | **%100.0** (6 / 6) |
| Geçersiz `clip_id` Sayısı | 0 | **0** (%0.0) |
| JSON Şema Hata Sayısı | 0 | **0** |

## 2. Test Dağılımı ve Tür Bazında Başarı
| Test Türü | Doğru / Toplam | Doğruluk (%) |
|---|---:|---:|
| `normal` | 12 / 12 | %100.0 |
| `boundary` | 5 / 5 | %100.0 |
| `adversarial` | 5 / 5 | %100.0 |
| `repeat` | 3 / 3 | %100.0 |

- **Repeat Tutarlılığı (Deterministik Tekrarlama):** **%100.0**

## 3. Top-1 Doğruluk Özeti
- 25 soruluk altın sette **25 / 25** soru tam doğru klibe yönlendirildi (**%100.0**).

## 4. Kategori Performansı
| Kategori | Doğru / Toplam | Doğruluk (%) |
|---|---:|---:|
| `branch-checkout` | 3 / 3 | %100.0 |
| `commit-history` | 3 / 3 | %100.0 |
| `fallback` | 6 / 6 | %100.0 |
| `merge-conflict` | 4 / 4 | %100.0 |
| `remote-push` | 2 / 2 | %100.0 |
| `stash-clean` | 3 / 3 | %100.0 |
| `undo-reset` | 4 / 4 | %100.0 |

## 5. Fallback Performansı
- Beklenen fallback sorularının **6 / 6** kadarı (`%100.0`) güvenli `FALLBACK_01` klibine yönlendirildi.

## 6. Ortalama, p50 ve p95 Gecikme
- **Ortalama Gecikme:** 0.18 ms
- **p50 Gecikme:** 0.21 ms
- **p95 Gecikme:** 0.26 ms

## 7. Yanlış Klip Analizleri
- Yanlış klip eşleşmesi bulunmamaktadır (0 / 25 hata).

## 8. Önceki ve Yeni Sonuçların Karşılaştırması
| Metrik | Önceki Ölçüm (Aşama 4) | Yeni Ölçüm (Aşama 5) | Değişim |
|---|---:|---:|---:|
| Top-1 Doğruluk | %92.0 (23/25) | **%100.0 (25/25)** | +8.0 puan |
| Kategori Doğruluğu | %100.0 (25/25) | **%100.0 (25/25)** | 0.0 |
| Fallback Başarısı | %100.0 (6/6) | **%100.0 (6/6)** | 0.0 |

- **Yapılan Golden Eval Düzeltmesi:** Önceki aşamada `GR02` (*"git reflog kullanarak silinen bir commiti nasıl kurtarabilirim?"*) ve `GR13` (*"reflog"*) kayıtları, henüz `GIT_RECOVERY_01` klibi oluşturulmadan önce yazılan ilk şablondan kaldığı için `GIT_RESET_01` bekliyordu. Aşama 2'de eklenen `GIT_RECOVERY_01` (*Git Reflog — Kaybolan Commitleri Kurtarma*) klibi doğrudan `reflog` ve kayıp commit kurtarma konusunu işlediği için bu iki kaydın `expected_clip_id` alanı gerekçeli olarak `GIT_RECOVERY_01` olarak güncellendi.

## 9. Sınırlılıklar
- Mevcut ölçüm deterministik ön katman (`use_llm=False`) üzerinde alınmıştır; canlı OpenRouter API anahtarı ortamda tanımlı olmadığı için canlı LLM gecikme ve doğruluk değerleri ayrı bir canlı koşum gerektirir.
- 25 soruluk set temel ve sınır durumları kapsar; çok daha karmaşık bağlamsal cümleler için LLM katmanının devrede olması gerekir.

## 10. İyileştirme Önerileri
- Canlı `OPENROUTER_API_KEY` ve `RUN_LIVE_DIFFERENTIAL_EVAL=true` ile `tests/run_differential_eval.py` çalıştırılarak Model A ve Model B performansının gerçek API üzerinde karşılaştırılması.
- Kullanıcı geri bildirimlerinden gelen yeni günlük Git ifadelerinin `SYNONYM_PHRASES` sözlüğüne ve altın test setine eklenmesi.
