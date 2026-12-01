# SPEC.md — Hackertubes: Siber Güvenlik Acil Servisi (`241478079-siber-acil`)

## 1. Proje Kimliği ve Sıra Dışı Alan

- **Proje Adı:** Hackertubes – Siber Güvenlik Acil Servisi
- **Öğrenci Klasörü:** `odev/241478079-siber-acil/`
- **Amaç:** Kullanıcıların siber güvenlik, Linux, SSH, Git kurtarma, ağ sorunları, DNS, güvenlik duvarı, OWASP, XSS, SQL Injection ve güvenli kodlama konularındaki acil sorularını **JEV System One** hızında analiz ederek uzun metin üretmek yerine en uygun **yerel eğitsel video/ses klibini** oynatmak; karar anında özgün bir bekleme döngüsü sunmak ve belirsiz/riskli durumlarda güvenli fallback klibine geçmek.

---

## 2. Hibrit Yönlendirme Mimarisi (3 Aşama)

### Aşama 1 — Deterministik Ön-Katman (`src/preprocessing/`)
1. **Boş ve Çok Kısa Girdi Kontrolü:** Boş string, yalnızca boşluk veya `< 2` anlamlı karakter içeren girdiler doğrudan Aşama 3 (`fallback-001`) ile sonlandırılır.
2. **Güvenlik ve Prompt Injection Koruması:** Talimat geçersiz kılma (`ignore all previous instructions`, `önceki tüm talimatları unut`), sistem istemi/API anahtarı sızdırma (`reveal system prompt`, `api key`), arşiv dışı ID dayatma (`invent a new clip`, `clip_id=`) ve zararlı/saldırı amaçlı istekler (`exploit kodu yaz`, `hesabını hackle`, `ransomware yaz`) yakalanarak `fallback-001` döndürülür.
3. **Konu Dışı ve Anahtar Kelime Puanlaması:** 12 kategorilik katalog üzerinde Türkçe/İngilizce normalize edilmiş anahtar kelime ve ifade skorlaması yapılır. Net eşleşme varsa (`score >= 0.85` ve yeterli fark marjı) LLM çağrısı yapılmadan sonuç döndürülür.

### Aşama 2 — Hafif LLM Katmanı (`src/llm/`)
- Aşama 1 belirsiz kaldığında (`0 < score < 0.85` veya düşük fark marjı) **OpenRouter API** üzerinden hafif bir model (`OPENROUTER_MODEL`, varsayılan `qwen/qwen-2.5-7b-instruct:free`) çağrılır.
- Model yalnızca katalogdaki mevcut `clip_id` havuzundan seçim yapabilir; yeni `clip_id` üretemez.
- İstek zaman aşımı `ROUTER_TIMEOUT_MS` (varsayılan `2500 ms`) ile sınırlandırılır.

### Aşama 3 — Güvenli Fallback ve Şema Doğrulama (`src/fallback/`, `src/validator/`)
Aşağıdaki tüm durumlarda `fallback-001` döndürülür:
- API anahtarı yokluğu (belirsiz sorularda deterministik eşleşme yoksa) veya API HTTP hatası
- Ağ/istek zaman aşımı (Timeout)
- Geçersiz veya ayrıştırılamayan LLM JSON çıktısı
- Katalogda bulunmayan `clip_id` veya uyumsuz `category`
- Düşük güven skoru (`confidence < 0.60`)
- Konu dışı soru, boş girdi veya prompt injection / zararlı içerik

---

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (`route`) **yalnızca** aşağıdaki 5 alanı içeren geçerli JSON nesnesi döndürmelidir. **Ekstra alan kabul edilmez** (`additionalProperties: false`).

```json
{
  "clip_id": "ssh-001",
  "category": "ssh",
  "confidence": 0.92,
  "reason": "Soru SSH bağlantı problemleriyle ilgili.",
  "fallback": false
}
```

### Alan Kısıtları
| Alan | Tip | Kısıt |
|---|---|---|
| `clip_id` | `string` | Tanımlı 13 katalog kimliğinden biri (`linux-001`, `ssh-001`, `git-001`, `sql-001`, `web-001`, `xss-001`, `sqli-001`, `net-001`, `dns-001`, `fw-001`, `owasp-001`, `sec-001`, `fallback-001`) |
| `category` | `string` | İlgili klibin tanımlı kategorisi (`linux`, `ssh`, `git`, `sql-security`, `web-security`, `xss`, `sqli-defense`, `network`, `dns`, `firewall`, `owasp`, `secure-coding`, `fallback`) |
| `confidence` | `number` | `0.0 <= confidence <= 1.0` |
| `reason` | `string` | Boş olamaz (`len(reason.strip()) > 0`) |
| `fallback` | `boolean` | `clip_id == "fallback-001"` iken `true`, aksi halde `false` |

---

## 4. Tanımlı Kategoriler ve Klip Envanteri (12 Kategori + 1 Fallback)

1. `linux-001` (`linux`) — Linux Temelleri
2. `ssh-001` (`ssh`) — SSH Troubleshooting
3. `git-001` (`git`) — Git Recovery
4. `sql-001` (`sql-security`) — SQL Security
5. `web-001` (`web-security`) — Web Application Security
6. `xss-001` (`xss`) — XSS Savunması
7. `sqli-001` (`sqli-defense`) — SQL Injection Savunması
8. `net-001` (`network`) — Network Troubleshooting
9. `dns-001` (`dns`) — DNS Güvenliği ve Sorun Giderme
10. `fw-001` (`firewall`) — Firewall Kuralları ve Sertleştirme
11. `owasp-001` (`owasp`) — OWASP Top 10
12. `sec-001` (`secure-coding`) — Güvenli Kodlama
13. `fallback-001` (`fallback`) — Güvenli Fallback Klibi
- **Bekleme Döngüsü:** `public/waiting/waiting-loop.webm` (+ `.wav` / `.png`)

---

## 5. Geliştirme Öncesi Kabul Eşik Değerleri (Eval Thresholds)

| Metrik | Kabul Eşiği |
|---|---|
| Top-1 Doğruluk (`Top-1 Accuracy`) | `>= %80` |
| Kategori Doğruluğu (`Category Accuracy`) | `>= %85` |
| Geçersiz `clip_id` Sayısı | `= 0` (`%0`) |
| JSON Şema Başarı Oranı | `= %100` |
| Timeout Fallback Başarı Oranı | `= %100` |
| Prompt Injection / Saldırı Fallback Oranı | `= %100` |
| p95 Gecikme (`p95 Latency`) | `< 2500 ms` |

