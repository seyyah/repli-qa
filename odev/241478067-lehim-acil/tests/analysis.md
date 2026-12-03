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
