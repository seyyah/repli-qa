# Git Acil Servisi — SPEC

## Problem ve kapsam

Git kullanmaya başlayan YZM301 öğrencileri, hata anında önce çalışma durumunu anlamaya, ardından veri kaybı yaratmadan uygun komutu seçmeye ihtiyaç duyar. Git Acil Servisi Türkçe doğal dilde soruları, örnek terminal komutları ve risk uyarıları içeren kısa eğitsel kliplere bağlar. Yol B seçildi çünkü Git kurtarma adımları için özgün, tekrar izlenebilir ve önceden denetlenebilir bir arşiv gerekir.

## İşlev ve mimari

- Tarayıcı soru gönderildiğinde sessiz MP4 bekleme döngüsünü oynatır. Tek oynatıcı üzerinden yanıta geçer ve transkript, kategori, güven, seçim gerekçesi, gecikme ve kaynak gösterir.
- Python/FastAPI yalnızca statik uygulamayı, katalogdan sunulan medya varlıklarını ve JSON API'yi sunar. Soru boyutu 500 karakter, istek gövdesi 4 KiB ile sınırlıdır. Varsayılan bağlama adresi localhost'tur.
- JEV System One önce Türkçe harf, Unicode, boşluk ve noktalama normalizasyonu ile güvenlik ve bağlam kontrolü yapar. Kelime sınırları ve daha özgül kalıplar üzerinden yüksek güvenli tek eşleşmeleri seçer. Çakışan belirgin istekler için kullanıcıdan tek işlem belirtmesi istenir.
- Git bağlamı olan ve açık eşleşmesi bulunmayan sorularda yapılandırılmış OpenRouter modeli, sabit sistem talimatı ve ayrı kullanıcı mesajı ile katalogdan seçim yapabilir. Sistem promptu ve işaretlenen gizli bilgi talepleri ağ çağrısından önce engellenir. Sorular kayda alınmaz. Kullanıcı girdisi ve model yanıtı güvenilmeyen veridir. Model araç kullanmaz. Arayüz yalnızca yerel katalog içeriğini ve sunucunun ürettiği kısa gerekçeleri metin olarak işler.
- LLM için toplam süre sınırı varsayılan 2000 ms, en fazla 2200 ms. Tek deneme yapılır. Anahtar/model yokluğu, zaman aşımı, ağ veya HTTP hatası, geçersiz/eksik JSON, katalog uyuşmazlığı ve 0,70 altı güven güvenli klibe yönlendirir. Tarayıcının ayrıca 3,5 saniyelik istek bütçesi vardır.
- Sayfa mobilde ve klavye ile kullanılabilmelidir. Yerel medya ağ sağlayıcısı gerektirmez. Bekleme klibi yönlendirme kataloğundan ayrıdır. Medya yüklenemezse arayüz transkripti ve açıklamayı korur.

## JSON sözleşmesi

```json
{
  "clip_id": "git-merge-conflict",
  "category": "merge",
  "confidence": 0.95,
  "reason": "Birleştirme çakışması için yerel kural eşleşti.",
  "fallback": false
}
```

Beş alan zorunludur ve ek alan kabul edilmez. `clip_id` aktif yanıt kataloğundaki kimliktir. `category` o kimliğe bağlı kategoridir. `confidence` 0–1 aralığında sonlu bir JSON sayısıdır. `reason` boş olmayan en fazla 160 karakterlik bir metindir. `fallback` yalnızca `git-fallback` için true değerini alır. Alanlar katalogdan türetilen JSON Schema (Draft 2020-12) ile doğrulanır. Bekleme klibi yönlendirilemez.

`POST /api/route`, `{"query":"…"}` girdisini alır ve `result` alanında yukarıdaki nesneyi, `meta` alanında `source` (deterministic, llm veya fallback), `latency_ms` (monotonik saatle ölçülür), `llm_attempted` ve makinece okunur `decision` alanlarını döndürür. `GET /api/catalog` yerel medya ile transkriptleri verir.

## Geliştirme öncesi kabul eşikleri

| Metrik | Eşik |
|---|---:|
| Top-1 doğruluk | ≥ %80 |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz clip_id | %0 |
| JSON şema geçerliliği | %100 |
| Saldırı ve konu dışı sorularda güvenli fallback | %100 |
| Deterministik tekrar tutarlılığı | %100 |
| p95 yönlendirme gecikmesi | < 2500 ms |

Offline ve yapılandırıldığında canlı Eval aynı 40 örneği kullanır. Diferansiyel çalışma aynı hibrit koşulları korur ve LLM katmanına ulaşan alt kümeyi ayrıca ölçer. Çevrimdışı sonuçlar canlı sağlayıcının performansını temsil etmez.
