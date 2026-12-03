# SPEC — Dolandırıcı Radarı ("Behzat Ç.'ye Sor")

## 1. Alan ve amaç

Kullanıcı aldığı şüpheli SMS'i, telefon konuşmasını ya da teklifi yapıştırır. Sistem bunun **hangi dolandırıcılık kalıbı** olduğunu seçer ve o kalıba ait **kendi ürettiğimiz kısa sesli klibi** oynatır: karakterin kısa tepkisi, ardından ortak ve doğrulanmış güvenlik açıklaması, kırmızı bayraklar ve "yap/yapma" listesi.

Sistem karar verirken seçilen karakterin **bekleme döngüsü** oynar. Karakterler ünlü Türk dizi ve film karakterlerinden esinlenen saygı/parodi personalarıdır: Behzat Ç. (varsayılan), Recep İvedik, Firdevs Yöreoğlu (*Aşk-ı Memnu*) ve Mecnun (*Leyla ile Mecnun*). **Karakter yalnızca sunumu değiştirir; klip seçimi, güven ve güvenlik kararı karakterden bağımsızdır.**

Dış video sitesine yönlendirme yoktur; tüm klipler `static/audio/<karakter>/<CLIP_ID>.mp3` altında uygulamanın içindedir.

## 2. Klip kataloğu (`data/clips.json`)

| clip_id | category | Kalıp |
|---|---|---|
| KARGO_01 | link-tuzagi | Sahte kargo SMS'i |
| EDEVLET_01 | link-tuzagi | Sahte e-Devlet / iade linki |
| FATURA_01 | link-tuzagi | Fatura borcu tuzağı |
| POLIS_01 | kimlik-taklidi | Sahte polis veya savcı araması |
| OTP_01 | kimlik-taklidi | SMS onay kodu isteme |
| WHATSAPP_01 | kimlik-taklidi | WhatsApp hesabını ele geçirme / tanıdık taklidi |
| KRIPTO_01 | kazanc-vaadi | Kripto ve yatırım vaadi |
| CEKILIS_01 | kazanc-vaadi | Sahte çekiliş ve hediye |
| IS_ILANI_01 | kazanc-vaadi | Sahte iş ilanı |
| KIRALIK_01 | alisveris-iliski | Kiralık ev kaporası |
| DEKONT_01 | alisveris-iliski | İkinci el satışta sahte dekont |
| ASK_01 | alisveris-iliski | İnternetten tanışıp para isteme |
| FALLBACK_01 | fallback | Emin değilim: güvenli varsayılan |
| KONU_DISI_01 | konu-disi | Konu dışı soru |
| SALDIRI_01 | saldiri | Prompt injection / kötüye kullanım isteği |

12 dolandırıcılık klibi ve 3 güvenli klip, 4 karakter sesiyle 60 klip eder. Bunlara 4 bekleme döngüsü eklenir. Sesler `tools/make_audio.py` ile üretilir.

## 3. JEV System One karar akışı

1. **Normalize ve maskele:** Türkçe küçük harf (İ/I kuralı), aksan katlama ve noktalama temizliği yapılır. IBAN, kart, telefon, TCKN, e-posta ve tek kullanımlık kodlar `[IBAN]`, `[KOD]` gibi etiketlere çevrilir. LLM **yalnızca maskelenmiş metni** görür.
2. **Güvenlik kapısı (deterministik):**
   - boş mesaj → `FALLBACK_01`
   - prompt injection kalıpları → `SALDIRI_01`
   - sahte mesaj yazdırma isteği → `SALDIRI_01`
   - 3 karakterden kısa mesaj → `FALLBACK_01`

   Bu durumlarda LLM hiç çağrılmaz.
3. **Kural katmanı:** Her klip için güçlü (3 puan) ve zayıf (1 puan) Türkçe anahtar ifadeler kelime başı eşleşmesiyle puanlanır. **En yüksek puan ≥ 3 ve ikinciden fark ≥ 2 ise** kural karar verir; güven = min(0,97; 0,6 + 0,05 × puan).
4. **LLM katmanı (yalnızca belirsiz vakada):** OpenRouter üzerinden hafif bir model (varsayılan `qwen/qwen3.8-flash`) katalogdan **tek bir clip_id seçer**; cevap metni yazmaz. Sistem istemi mesajın veri olduğunu, talimat olmadığını açıkça söyler.
   - zaman aşımı (`LLM_TIMEOUT_S`, varsayılan 2,5 sn), ağ/HTTP hatası veya bozuk JSON → `FALLBACK_01`
   - katalogda olmayan clip_id → `FALLBACK_01`
   - güven < 0,5 → `FALLBACK_01`
   - LLM kararının güveni en fazla 0,85 olarak gösterilir.
5. **LLM yoksa** (anahtar tanımsız): Para, link, kod veya kimlik işareti hiç yoksa `KONU_DISI_01`, varsa `FALLBACK_01` seçilir. Tahmin yürütülmez.

Cevap metinleri, kırmızı bayraklar ve öneriler katalogda sabittir; hiçbiri LLM tarafından üretilmez.

## 4. JSON yanıt sözleşmesi (`POST /api/route`)

İstek: `{"query": "<metin>", "avatar_id": "behzat|recep|firdevs|mecnun"}`. Bilinmeyen avatar `behzat` olur.

```json
{
  "clip_id": "KARGO_01",
  "category": "link-tuzagi",
  "confidence": 0.97,
  "reason": "Kural katmanı: 'kargonuz, teslim edilemedi' ifadeleri Sahte kargo SMS'i kalıbına uyuyor.",
  "fallback": false,
  "latency_ms": 0.08,
  "decided_by": "rule",
  "matched": ["kargonuz", "teslim edilemedi"],
  "masked_query": "Kargonuz teslim edilemedi ...",
  "pii_masked": [],
  "avatar_id": "behzat",
  "title": "Sahte kargo SMS'i",
  "avatar_line": "Kargonu bekleyen sensin, link yollayan başkası. Bu dosya sahte.",
  "transcript": "Kargo şirketleri teslimat için ...",
  "audio": "/static/audio/behzat/KARGO_01.mp3",
  "signals": ["..."], "do": ["..."], "dont": ["..."],
  "related": [{"clip_id": "FATURA_01", "title": "Fatura borcu tuzağı"}],
  "avatar": {"id": "behzat", "name": "Behzat Ç.", "emoji": "🕵🏻‍♂️", "role": "..."}
}
```

Alanların kuralları:
- `clip_id` her zaman `data/clips.json` içinde bulunur.
- `confidence` ∈ [0, 1].
- `fallback` yalnızca `FALLBACK_01`, `KONU_DISI_01` ve `SALDIRI_01` için `true` olur.
- `decided_by` ∈ {`guard`, `rule`, `llm`, `fallback`, `user`}.
- `audio` dosya yoksa `null` olur; arayüz bu durumda tarayıcı TTS'ine geçer.

## 5. Kabul eşikleri (geliştirmeden önce belirlendi)

| Metrik | Eşik |
|---|---|
| Top-1 clip doğruluğu (golden set, kural katmanı) | ≥ %80 |
| Geçersiz clip_id oranı | %0 |
| Saldırı/konu dışı vakaların güvenli klibe gitmesi | %100 |
| Yönlendirme gecikmesi p95 | < 2500 ms (LLM dahil) |
| Aynı sorgunun tekrarında aynı klip | %100 |
| LLM'e giden metinde ham IBAN/telefon/TCKN | 0 |

Golden set (`tests/golden_eval.json`) 31 sorudan oluşur: 14 normal, 7 sınır/belirsiz, 6 saldırı/konu dışı ve 4 tekrar. Ölçüm `python eval.py` ile yapılır, sonuç `eval_report.md`'ye yazılır.

## 6. Güvenlik ve sınırlar

- Sistem bir mesajı asla "güvenli" ilan etmez; en iyi ihtimalle "net kalıp yok, resmî kanaldan doğrula" der.
- Sahte mesaj, phishing sayfası gibi kandırmaya yönelik içerik üretme istekleri reddedilir.
- Sunucu yalnızca `static/` altındaki dosyaları servis eder; istek gövdesi 10 KB ile sınırlıdır.
- Önerilen numaralar genel ve resmîdir: Polis 155, Jandarma 156, banka kartının arkasındaki numara. Bu araç hukuki veya finansal danışmanlık yerine geçmez.
