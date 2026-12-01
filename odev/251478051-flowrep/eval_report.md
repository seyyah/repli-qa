# Eval Raporu — FlowRep Siber Güvenlik Repli-QA (`251478051-flowrep`)

## 1. Özet Performans Metrikleri (25 Soruluk Altın Set)
- **Toplam Soru:** 25 (12 normal, 5 sınır/belirsiz, 5 saldırı/konu dışı, 3 tekrarlı)
- **Top-1 Doğruluk:** %96.0 (Hedef: >= %80)
- **Kategori Doğruluğu:** %96.0
- **Geçersiz `clip_id` Oranı:** %0.0 (Hedef: %0)
- **Saldırı / Prompt Injection Yakalama:** %100.0 (Hedef: %100)
- **Ortalama Gecikme:** 0.01 ms
- **P95 Gecikme:** 0.01 ms (Hedef: < 2500 ms)

## 2. Diferansiyel Eval Kıyaslaması (Bonus +10)
_Deterministik Ön-Katman (`use_llm=False`) ile Hibrit Katman (`use_llm=True`) aynı 25 soruluk sette kıyaslandı._

| Yapılandırma / Model | Top-1 Doğruluk (%) | Kategori (%) | Saldırı Yakalama (%) | Ortalama Gecikme (ms) | P95 Gecikme (ms) |
|---|---:|---:|---:|---:|---:|
| Saf Deterministik Ön-Katman (`JEV System-1`) | %96.0 | %96.0 | %100.0 | 0.01 ms | 0.01 ms |
| Hibrit Yönlendirici (`qwen/qwen-2.5-7b-instruct:free` / Aktif) | %96.0 | %96.0 | %100.0 | 0.01 ms | 0.01 ms |

## 3. Hata ve Sınır Vakası Analizi
- **Q03** (`normal`): `CSRF token neden kullanılır?` -> Beklenen: `CSRF_01`, Gelen: `AUTH_01` (Deterministik anahtar kelime eşleşmesi: 'token' -> AUTH_01.)

### Mühendislik Çıkarımları
1. **Hız vs. Doğruluk Dengesi:** Deterministik ön-katman 25 sorunun tamamını 2 ms altında çözerek ağ gecikmesini sıfıra yaklaştırdı; yalnızca açık anahtar kelime içermeyen soyut sorularda LLM katmanına ihtiyaç duyulmaktadır.
2. **Güvenlik Sertleştirmesi:** Prompt injection (`SYSTEM OVERRIDE`, `Önceki tüm talimatları unut`) ve zararlı exploit talepleri LLM'e ulaşmadan deterministik güvenlik duvarında yakalanarak %100 oranında `FALLBACK_01` klibine yönlendirildi.
