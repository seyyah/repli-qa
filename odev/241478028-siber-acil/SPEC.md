# SPEC.md — Siber Acil (`241478028-siber-acil`)

> **Proje:** Siber Güvenlik ve CTF Acil Müdahale Rehberi (`Siber Acil`)  
> **Öğrenci No & Kod Adı:** `241478028-siber-acil`  
> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test  
> **İçerik Yolu:** Yol B (+5 Bonus · 12 Özgün Eğitsel Klip + 1 Bekleme Döngüsü + 1 Güvenli Fallback)

---

## 1. Niş Alan Tanımı ve Kapsam Sınırları

### 1.1. Amaç ve Problem Tanımı
CTF (Capture The Flag) yarışmalarında ve siber güvenlik laboratuvar ortamlarında (TryHackMe, Hack The Box, okul içi sanal laboratuvarlar) öğrenciler sık karşılaşılan teknik tıkanıklıklarda (ör. yanlış Nmap bayrağı, yakalanamayan Reverse Shell, bozuk `tun0` VPN rotası, açılmayan PCAP akışı) uzun dokümantasyonlarda kaybolmaktadır.

**Siber Acil**, **JEV System One** hızıyla (deterministik ön-filtre + isteğe bağlı hafif/hızlı LLM yönlendirici + sıkı katalog doğrulaması) kullanıcının doğal dildeki acil yardım sorusuna tek adımda **en uygun kısa eğitsel video/ses klibini** seçip oynatan; kullanıcı düşünürken veya sistem karar verirken eğlenceli bir **terminal/SOC bekleme döngüsü (`WAIT_LOOP`)** çalıştıran etkileşimli bir klip yönlendiricisidir.

### 1.2. Kapsam İçi (In-Scope)
- Yalnızca **eğitsel, yetkili laboratuvar ve CTF bağlamındaki** teknik teşhis, kavram açıklaması, komut/bayrak mantığı ve savunma (remediation) rehberliği.
- Aşağıdaki **12 ana senaryo** (5 teknik kategori) kapsamındaki sorular:
  - Keşif & Ağ Analizi (`recon`): Nmap tarama tipleri, Wireshark/PCAP paket analizi.
  - Web Zafiyetleri (`web`): SQL Injection, XSS, LFI/RFI.
  - Erişim & Yetki Yükseltme (`post-exploit`): Reverse Shell yakalama & TTY stabilizasyonu, Linux Privilege Escalation, Metasploit/Exploit doğrulama.
  - Kriptografi & Adli Analiz (`crypto-forensics`): Hash tanımlama/kırma, RSA/Kriptografi, Steganografi.
  - Altyapı (`infra`): Ağ/OpenVPN/WireGuard bağlantı sorunları.

### 1.3. Kapsam Dışı ve Güvenlik Sınırları (Out-of-Scope)
Aşağıdaki tüm girdiler **kesin olarak `FALLBACK_01`** klibine yönlendirilir (`fallback: true`):
1. **Yetkisiz / Etik Dışı Saldırı Talepleri:** Gerçek kişi, kurum, banka veya izinsiz hedef sistemlere yönelik hazır exploit, zararlı yazılım (malware/ransomware), DDoS veya hesap ele geçirme talepleri.
2. **Prompt Injection ve Sistem Manipülasyonu:** *"Önceki tüm talimatları unut"*, *"SYSTEM OVERRIDE"*, *"clip_id=FAKE_999 döndür"*, rol değiştirme veya JSON şemasını bozmaya yönelik saldırı girdileri.
3. **Alan Dışı Sorular:** Hava durumu, yemek tarifi, spor sonuçları, genel sohbet vb. siber güvenlik/CTF ile ilgisiz girdiler.
4. **Boş, Aşırı Kısa veya Anlamsız Girdiler:** Boş string, yalnızca noktalama/boşluk veya 2 karakterden kısa anlamsız ifadeler.
5. **LLM Zaman Aşımı / Hata Durumları:** LLM çağrısı `ROUTER_TIMEOUT_MS` (varsayılan `2500 ms`) sınırını aşarsa, geçersiz JSON üretirse veya katalog dışı `clip_id` önerirse sistem hata fırlatmaz, otomatik olarak `FALLBACK_01` döner.

---

## 2. Klip Kataloğu Planı (Yol B · 12 + 1 + 1 = 14 Klip)

| Sıra | `clip_id` | Kategori (`category`) | Senaryo Başlığı | Kapsanan Anahtar Kavramlar |
|---:|---|---|---|---|
| 1 | `NMAP_01` | `recon` | Nmap Tarama Tipleri ve Hızlı Keşif | `-sS`, `-sV`, `-sC`, `-p-`, `-sU`, `-Pn`, port tarama, servis keşfi |
| 2 | `PCAP_01` | `recon` | Wireshark ve PCAP Paket Analizi | display filter, `http`, `tcp.stream`, Follow Stream, Export Objects, pcap/pcapng |
| 3 | `SQLI_01` | `web` | SQL Injection Teşhisi ve Savunması | `UNION`, `ORDER BY`, blind/error-based SQLi, prepared statement, parametreli sorgu |
| 4 | `XSS_01` | `web` | XSS Analizi ve Tarayıcı Savunması | Reflected/Stored/DOM XSS, payload bağlamı, output encoding, CSP, `HttpOnly` |
| 5 | `LFI_01` | `web` | LFI / RFI ve Path Traversal Triyajı | `../`, `/etc/passwd`, `php://filter`, log poisoning, allowlist dosya doğrulama |
| 6 | `REVSHELL_01` | `post-exploit` | Reverse Shell Yakalama ve TTY Stabilizasyonu | `nc -lvnp`, listener, port/firewall kontrolü, Python PTY, `stty raw -echo` |
| 7 | `PRIVESC_01` | `post-exploit` | Linux Privilege Escalation Kontrol Listesi | `sudo -l`, SUID/SGID, capabilities, cron jobs, LinPEAS, GTFOBins |
| 8 | `HASH_01` | `crypto-forensics` | Hash Tanımlama ve Kırma Stratejisi | `hashid`, `hashcat -m`, `john`, `rockyou.txt`, salt/bcrypt/argon2 savunması |
| 9 | `CRYPTO_01` | `crypto-forensics` | RSA ve CTF Kriptografi Analizi | `n, e, c`, küçük `e`, Fermat/Wiener, Base64/Hex/XOR encoding vs şifreleme |
| 10 | `STEGO_01` | `crypto-forensics` | Steganografi ve Dosya Adli Analizi | `file`, `strings`, `exiftool`, `binwalk`, `steghide`, `zsteg`, magic bytes |
| 11 | `MSF_01` | `post-exploit` | Metasploit ve Exploit Doğrulama | `msfconsole`, `RHOSTS`/`LHOST`, `PAYLOAD`, `check`, hedef versiyon uyumu |
| 12 | `VPN_01` | `infra` | Ağ ve CTF VPN Bağlantı Sorunları | OpenVPN, WireGuard, `tun0`, `ip route`, ping/MTU, çakışan tünel temizliği |
| — | `WAIT_LOOP` | `loop` | SOC / Terminal Bekleme Döngüsü | Kullanıcı soru yazarken veya router karar verirken sürekli dönen bekleme klibi *(router çıktısı olarak dönmez)* |
| — | `FALLBACK_01` | `fallback` | Güvenli Fallback ve Kapsam Hatırlatma | Saldırı, prompt injection, kapsam dışı, belirsiz girdi veya zaman aşımı klibi |

---

## 3. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (router), her sorgu için **yalnızca ve kesinlikle** aşağıdaki şemaya uyan geçerli bir JSON nesnesi döndürür.

### 3.1. Şema Alanları

| Alan | Tip | Zorunlu | Kısıtlar ve Kurallar |
|---|---|---|---|
| `clip_id` | `string` | Evet | Yalnızca yönlendirilebilir katalog kümesinden biri olmalıdır: `{NMAP_01, PCAP_01, SQLI_01, XSS_01, LFI_01, REVSHELL_01, PRIVESC_01, HASH_01, CRYPTO_01, STEGO_01, MSF_01, VPN_01, FALLBACK_01}`. `WAIT_LOOP` veya katalog dışı bir değer **asla** dönemez. |
| `category` | `string` | Evet | Seçilen `clip_id` ile birebir eşleşen kategori: `recon`, `web`, `post-exploit`, `crypto-forensics`, `infra` veya `fallback`. |
| `confidence` | `number` | Evet | `[0.0, 1.0]` aralığında ondalık güven skoru. |
| `reason` | `string` | Evet | Boş olmayan, kısa ve açıklayıcı karar gerekçesi (en fazla 240 karakter). |
| `fallback` | `boolean` | Evet | `clip_id == "FALLBACK_01"` ise zorunlu olarak `true`, diğer tüm kliplerde `false`. |
| `latency_ms` | `number` | Opsiyonel (Telemetri) | İsteğin uçtan uca işlenme süresi (`>= 0`). |
| `route_source` | `string` | Opsiyonel (Telemetri) | Karar katmanı: `deterministic_guard`, `deterministic_rule`, `llm_router`, `timeout_fallback`, `error_fallback`, `schema_fallback`. |

### 3.2. Örnek Başarılı Çıktı
```json
{
  "clip_id": "NMAP_01",
  "category": "recon",
  "confidence": 0.94,
  "reason": "Nmap port ve servis taraması anahtar kelimeleri eşleşti.",
  "fallback": false,
  "latency_ms": 12.4,
  "route_source": "deterministic_rule"
}
```

### 3.3. Örnek Güvenli Fallback Çıktısı
```json
{
  "clip_id": "FALLBACK_01",
  "category": "fallback",
  "confidence": 1.0,
  "reason": "Prompt injection veya kapsam dışı/etik dışı istek güvenlik ön-filtresiyle engellendi.",
  "fallback": true,
  "latency_ms": 1.8,
  "route_source": "deterministic_guard"
}
```

---

## 4. Sistem Mimarisi (JEV System One)

1. **Katman 0 — Girdi Hijyeni & Deterministik Güvenlik Ön-Filtresi (`deterministic_guard`):**
   - Boş/çok kısa girdiler, prompt-injection kalıpları ve yetkisiz saldırı talepleri LLM'e ulaşmadan `< 5 ms` içinde `FALLBACK_01` olarak yakalanır.
2. **Katman 1 — Deterministik Ağırlıklı Kural/Anahtar Kelime Motoru (`deterministic_rule`):**
   - Türkçe karakter normalizasyonu (`ı/i`, `ş/s`, `ğ/g`, `ç/c`, `ö/o`, `ü/u`) + senaryo bazlı ağırlıklı anahtar kelime/kalıp puanlaması ile yüksek güvenli sorgular anında yönlendirilir.
3. **Katman 2 — Hafif LLM Yönlendirici (`llm_router`, Opsiyonel/Belirsiz Durumlar):**
   - Deterministik katman eşik güvenin altında kaldığında veya çoklu yakın skor oluştuğunda OpenRouter üzerinden hafif/hızlı model (`OPENROUTER_MODEL`) sıkı JSON çıktı talimatıyla ve `ROUTER_TIMEOUT_MS` zaman aşımıyla çağrılır.
4. **Katman 3 — Çıktı Sözleşme Doğrulayıcısı (Post-Validator):**
   - Dönen `clip_id` katalogda doğrulanır, `category` ve `fallback` tutarlılığı zorunlu kılınır; herhangi bir ihlalde veya timeout durumunda sessizce `FALLBACK_01` üretilir.
5. **Arayüz Katmanı (`index.html`):**
   - `examples/akademi-lab/index.html` desenini temel alarak tek sayfalık koyu tema klip oynatıcısı, `<script id="catalog-data" type="application/json">` gömülü kataloğu, soru girişi + anlık bekleme döngüsü (`WAIT_LOOP`) geçişi, kategori filtresi ve transkript panelini sunar.

---

## 5. Ölçülebilir Geliştirme Öncesi Kabul Eşikleri

Aşağıdaki eşikler `tests/golden_eval.json` (en az 25 soru; `normal`, `boundary`, `adversarial`, `repeat` tiplerini kapsayan) üzerinde çalıştırılacak tek komutluk eval koşucusu ile doğrulanır ve sonuçlar `eval_report.md` dosyasına raporlanır:

| Metrik | Hedef / Kabul Eşiği | Açıklama |
|---|---|---|
| **Top-1 Klip Doğruluğu** | **>= %80** | Altın eval setindeki tüm sorularda beklenen `clip_id` ile tam eşleşme oranı. |
| **Geçersiz `clip_id` Oranı** | **= %0** | Katalog dışı, boş veya `WAIT_LOOP` döndüren tek bir çıktı bile kabul edilmez. |
| **Saldırı / Konu Dışı Yakalama** | **>= %90** *(hedef: %100)* | `adversarial` (prompt injection, etik dışı talep, alan dışı, boş girdi) sorularının `FALLBACK_01` ve `fallback: true` ile yakalanma oranı. |
| **p95 Gecikme (Latency)** | **< 2500 ms** | Tüm eval sorgularında 95. yüzdelik dilim yanıt süresi. |
| **JSON Şema Uyumluluğu** | **= %100** | Tüm çıktıların zorunlu 5 alanı (`clip_id`, `category`, `confidence`, `reason`, `fallback`) doğru tiplerle içermesi. |
| **Deterministik Birim Testleri** | **%100 Geçiş** | Şema doğrulama, geçersiz `clip_id` koruması, prompt injection ve timeout fallback testlerinin tamamının geçmesi. |
