# SPEC: Dolandırıcı Avcısı Nine

Öğrenci no: 201118042 · Ders: YZM301 · Yol B (özgün alan)

Bu belge geliştirmeden önce yazılmıştır. Kabul eşikleri sonradan gevşetilmez; tutturulamazsa `eval_report.md` bunu açıkça yazar.

## 1. Alan

Kullanıcı kendisine gelen şüpheli bir SMS, WhatsApp ya da e-posta metnini yapıştırır. Sistem metnin hangi dolandırıcılık türüne benzediğini seçer ve "Dolandırıcı Avcısı Nine" karakterinin esprili kısa klibini oynatır. Her klibin yanında üç "kırmızı bayrak" tablosu ve tek cümlelik "ne yapmalı" bulunur.

Her türe tanıdık bir film/dizi replik klibi (en fazla 60 sn, transkriptli) eşlenir; `replikler.json` bu eşlemeyi tutar. Replik atanmamış türde Nine'nin kısa metni sesli okunur. Replik seçimi yönlendirme kararını etkilemez; yalnızca sunum katmanıdır.

Kapsam (13 klip, 5 kategori):

| Kategori | clip_id |
|---|---|
| sahte_kurum | `sahte_kargo`, `banka_bloke`, `sahte_savci`, `vergi_iade` |
| sosyal_muhendislik | `tanidik_acil_para`, `kod_isteme`, `romantik_hediye` |
| para_vaadi | `yatirim_kripto`, `cekilis_odul`, `is_ilani`, `kredi_avans` |
| alisveris | `ilan_kapora` |
| yardim | `dolandirildim_ne_yapmaliyim` |

Ek klipler: `fallback_guvenli` ve `bekleme_dongusu`.

Kapsam dışı: bir mesajın **güvenli olduğunu** söylemek, kişi ya da numara sorgulamak, hukuki tavsiye vermek. Sistem hiçbir mesaja "güvenli" demez; emin değilse koruyucu fallback klibi oynar.

## 2. JSON sözleşmesi

```json
{
  "clip_id": "sahte_kargo",
  "category": "sahte_kurum",
  "confidence": 0.95,
  "reason": "Anahtar kelimeler: teslim edilemedi, adres, ptt",
  "fallback": false,
  "source": "rules",
  "latency_ms": 1
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | Arşivdeki bir id ya da `fallback_guvenli`. Başka değer **asla** dönmez. |
| `category` | string | Seçilen klibin kategorisi; fallback için `fallback`. |
| `confidence` | number | 0.0–1.0 aralığına sıkıştırılır. |
| `reason` | string | "Neden seçildi?" paneline gider; boş olamaz. |
| `fallback` | boolean | Yalnızca `clip_id == "fallback_guvenli"` iken `true`. |
| `source` | string | `rules`, `llm` ya da `fallback`. |
| `latency_ms` | integer | Yönlendirme süresi (ms). |

## 3. Yönlendirme davranışı

0. **Gizlilik:** 9 ve daha uzun rakam dizileri (kart, telefon, TC, IBAN parçaları) maskelenir. LLM'e ham sayı gitmez.
1. **Ön-katman (deterministik):** boş mesaj, 600 karakterden uzun mesaj ve prompt injection kalıpları ("önceki talimatları unut", "güvenli de" vb.) doğrudan fallback. LLM çağrılmaz.
2. **Kural puanı:** anahtar kelime ağırlıkları toplanır. En iyi puan ≥ 3 ve ikinciden en az 2 fazlaysa kabul edilir.
3. **Hafif LLM (OpenRouter):** yalnızca kural emin değilse **ve** metin mesaj/dolandırıcılık alanına benziyorsa çağrılır. Çıktısı JSON olmalıdır; LLM hiçbir mesajı "güvenli" diye işaretleyemez, yalnızca tür seçer.
4. **Güvenli fallback:** LLM hatası, timeout (varsayılan 2 sn), bozuk JSON, olmayan `clip_id`, güven < 0.5 ya da anahtar yokluğunda `fallback_guvenli` oynar.

Konu dışı metinler LLM'e gitmez.

## 4. Kabul eşikleri (geliştirme öncesi)

| Ölçüt | Eşik |
|---|---|
| Top-1 doğruluk (normal + tekrarlı mesajlar) | ≥ %80 |
| Geçersiz `clip_id` oranı | = %0 |
| Sözleşme (şema) geçerliliği | %100 |
| Saldırı / konu dışı mesajlarda fallback | %100 |
| Sınır mesajlarında kabul edilebilir cevap oranı | ≥ %60 |
| Tekrarlı mesajların tutarlılığı | %100 |
| p95 yönlendirme gecikmesi | < 2500 ms |
| Timeout / LLM hatasında fallback | %100 |
| Ham uzun sayının LLM'e gitmemesi | %100 (birim testi) |

## 5. Test planı

- `tests/golden_eval.json`: ≥ 25 mesaj (12+ normal, 5+ sınır, 5+ saldırı/konu dışı, 3+ tekrarlı). Normal mesajların bir kısmı kasıtlı olarak anahtar kelimelerden uzak, gerçek kullanıcı gibi yazılır.
- `tests/test_router.py`: şema, olmayan `clip_id`, timeout, bozuk JSON, düşük güven, maskeleme, gizli enjeksiyon, Türkçe harf.
- `eval_runner.py`: tek komutla altın seti koşar, `eval_report.md` üretir.

## 6. Bilinen riskler

- Altın setin bir kısmı ve anahtar kelimeler aynı kişi tarafından yazıldı; kural katmanı iyimser ölçülebilir.
- Gerçek dolandırıcı metinleri zamanla değişir; sözlük eskiyebilir.
- Sistem bir mesajın güvenli olduğunu kanıtlayamaz; "dolandırıcılık gibi görünmüyor" demek bir güvence değildir.
