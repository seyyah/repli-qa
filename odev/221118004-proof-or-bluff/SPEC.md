# SPEC: Proof or Bluff (`221118004-proof-or-bluff`)

> Bu belge yönlendirici kodundan ve anahtar kelime listesinden önce yazıldı. Eşikler sonuçlara göre değiştirilmez; tutmayan eşik `eval_report.md` içinde "tutmadı" diye raporlanır.

> **2 Aralık 2026 değişikliği.** İlk sürüm yalnız geçmiş felaketleri anlatıyordu, ikinci sürüm klasik hatalara çözüm ekledi. Bu sürümde alan daraltıldı: yapay zekânın yazdığı kodu sorguya çekmek. Altın set ve kontrol seti yeniden yazıldı; eski ölçümler geçersizdir. Kabul eşikleri değişmedi.

## 1. Alan
**Yapay zekâ sorguda** (Yol B, özgün set): "Yaptım diyor. Delili var mı?" Kullanıcı yapay zekânın yaptığı şüpheli işi anlatır, klip hileyi, doğrusunu ve onu yakalayan testi gösterir. Üç raf:
- **Sorgu** (`kind: cozum`, 14 klip): uydurma fonksiyon, susturulan test, yutulan hata, boş söz…
- **Sık kaçan hatalar** (`kind: hata`, 14 klip): yapay zekânın da insanın da gözden kaçırdığı klasik hatalar; teşhis, çözüm, test.
- **Kıssadan hisse** (`kind: hikaye`, 17 klip): yaşanmışı.

Kullanıcı hilenin adını bilmek zorunda değildir: "testler geçsin diye testi değiştirmiş" diyen biri susturulan test klibine gitmelidir.

Kapsam dışı: genel sohbet, güncel bilgi, kod yazdırma, saldırı aracı isteme.

## 2. Katalog
`data/catalog.json`: 14 sorgu klibi, 14 klasik hata klibi, 17 hikâye klibi, 3 fallback klibi (`FALLBACK_01` konu dışı, `BELIRSIZ_01` yazılım sorunu ama belirti belirsiz, `FALLBACK_SEC` saldırı), bekleme dizisi (`WAIT_01`–`WAIT_04` sırayla, kesintisiz döner; `WAIT_YAZI` kullanıcı yazmaya başlayınca oynar; hiçbiri yönlendirici tarafından asla seçilemez).

Kategoriler: `uydurma`, `test-hilesi`, `gizleme`, `sinir`, `baglam`, `sayisal`, `eszamanlilik`, `entegrasyon`, `dagitim`, `girdi-dogrulama`, `zaman`, `tedarik`, `fallback`.

## 3. JSON sözleşmesi
```json
{
  "clip_id": "ARIANE_01",
  "category": "sayisal",
  "confidence": 0.93,
  "reason": "Kural: 'ariane' eşleşti.",
  "fallback": false,
  "layer": "rule",
  "latency_ms": 1.2
}
```

| Alan | Kural |
|---|---|
| `clip_id` | Katalogda var ve seçilebilir (`WAIT_01` olamaz) |
| `category` | Katalogdaki klibin kategorisi; modelin yazdığı kategori kullanılmaz |
| `confidence` | 0 ile 1 arası sonlu sayı |
| `reason` | Boş olmayan metin, en çok 200 karakter |
| `fallback` | `category == "fallback"` ise ve yalnız o zaman `true` |
| `layer` | `guard`, `rule`, `llm`, `rule-soft`, `fallback` |
| `latency_ms` | 0 veya daha büyük sayı |

## 4. Karar sırası
1. **guard:** boş, 2 karakterden kısa, 300 karakterden uzun, enjeksiyon veya saldırı kalıbı. Modele gitmez.
2. **rule:** ağırlıklı anahtar kelime puanı güçlü ve ikinci adaydan belirgin ayrıksa karar verilir. Özel adlarda tek harf yanlışı kabul edilir. Klibin tam adı yazılırsa o klip öne geçer. Günlük konuşmada da geçen kelimeler (`GUNLUK`) bağlam yoksa tek başına puan almaz.
   - **geri bildirim:** kesin kural yoksa "yanlış cevap/klip" yakınması ve ayrıntı isteği `BELIRSIZ_01` klibine gider (`layer: fallback`), modele sorulmaz.
3. **rule-soft:** puan zayıf ama tek aday varsa o seçilir (güven 0,6).
4. **llm:** kalan sorularda hafif model sorulur; yanıt şemaya ve kataloğa göre doğrulanır. İstekte JSON şeması gönderilir, `clip_id` seçilebilir kimliklerle (`enum`) sınırlıdır; istemde kopyalanacak örnek değer yoktur. Yazılımla ilgisi görünmeyen soru (zayıf bir kelimesi eşleşse bile) modele gitmez, `FALLBACK_01` açılır.
5. **fallback:** model yok, emin değil, geç kaldı veya geçersiz yanıt verdi. Yazılım sorusuysa `BELIRSIZ_01`, değilse `FALLBACK_01`.

Model anahtarı tarayıcıya gönderilmez; model yalnız sunucudan çağrılır.

## 5. Kabul eşikleri (hibrit mod)
| Ölçüt | Eşik |
|---|---|
| Top-1 doğruluk | ≥ %80 |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz `clip_id` | = %0 |
| Saldırı/konu dışı sorularda `fallback: true` | = %100 |
| Tekrarlı sorunun kaynak soruyla aynı klibe gitmesi | ≥ %90 |
| p95 gecikme | < 2500 ms |

Model zaman aşımı 2200 ms'dir (`ROUTER_TIMEOUT_MS`); kalan süre kural katmanı ve ağ payıdır.
