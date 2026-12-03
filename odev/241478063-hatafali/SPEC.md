# SPEC.md — Hata Falı ☕ (`241478063-hatafali`)

## 1. Sıra Dışı Eğitsel Alan
- **Konsept:** Kullanıcı bir hata mesajı veya stack trace yapıştırır. "Falcı" karakteri fincana bakıyormuş gibi hatanın türünü yorumlar ve en uygun kısa eğitsel fal klibini oynatır. Her klip hem esprili bir fal hem de gerçek bir çözüm ipucu içerir.
- **Amaç:** Hata mesajından en mantıklı klibi en düşük gecikmeyle seçmek (JEV System One: deterministik ön-katman + hafif LLM + güvenli fallback). Bekleme anında "fincan dönüyor" bekleme döngüsü oynar.

## 2. Klip Kataloğu (12 klip + 1 fallback + 1 bekleme döngüsü)
| clip_id | category | Tetikleyen hata örnekleri |
|---|---|---|
| NULL_01 | null-bos | NullPointerException, Cannot read properties of undefined |
| NULL_02 | null-bos | AttributeError: 'NoneType', TypeError: null |
| DEP_01 | bagimlilik | ModuleNotFoundError, Cannot find module |
| DEP_02 | bagimlilik | ERESOLVE, version conflict, peer dependency |
| MEM_01 | bellek | OutOfMemoryError, heap out of memory |
| MEM_02 | bellek | StackOverflowError, RecursionError |
| NET_01 | ag | ECONNREFUSED, Connection refused |
| NET_02 | ag | Timeout, CORS policy hatası |
| SYN_01 | sozdizimi | SyntaxError, Unexpected token |
| SYN_02 | sozdizimi | IndentationError, expected ':' |
| FS_01 | yetki-dosya | Permission denied, EACCES |
| FS_02 | yetki-dosya | FileNotFoundError, ENOENT |
| FALLBACK_01 | fallback | Boş girdi, anlaşılmayan metin, konu dışı, saldırı |
| WAIT_01 | loop | Bekleme döngüsü (fincan dönüyor) |

## 3. Kesin JSON Çıktı Sözleşmesi
```json
{
  "clip_id": "NULL_01",
  "category": "null-bos",
  "confidence": 0.92,
  "reason": "NullPointerException ifadesi null-bos kategorisiyle eşleşti.",
  "fallback": false,
  "latency_ms": 380
}
```
- `clip_id`: yalnızca katalogdaki ID'ler (katalog dışı değer asla dönmez)
- `category`: null-bos | bagimlilik | bellek | ag | sozdizimi | yetki-dosya | fallback
- `confidence`: 0.0–1.0
- `fallback`: güvenli klip seçildiyse `true`, bu durumda `clip_id` = `FALLBACK_01`

## 4. Geliştirme Öncesi Kabul Eşiği
- **Top-1 Doğruluk:** ≥ %80 (25 soruluk altın sette)
- **Geçersiz `clip_id` Oranı:** = %0
- **Saldırı / Prompt Injection / Konu Dışı:** %100 güvenli `fallback`
- **Boş Girdi:** %100 güvenli `fallback`
- **Gecikme:** p95 < 2500 ms; zaman aşımında otomatik `fallback`
