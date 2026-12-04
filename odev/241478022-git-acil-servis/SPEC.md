# SPEC.md — `241478022-git-acil-servis`

> **Ders:** YZM301 — Yazılım Mühendisliği Gerçekleme ve Test
> **Öğrenci No:** 241478022 · **Kod Adı:** `git-acil-servis`
> **Yol:** B (Özgün 12+ eğitsel klip üretimi · Bonus +5)

---

## 1. Sıra Dışı Eğitsel Alan ve Persona

**Alan:** *Git Felaket Kurtarma Acil Servisi* — geliştiricilerin yaşadığı klasik Git
felaketlerini ("yanlışlıkla `git reset --hard` attım!", "force push ile ekibin
commit'lerini ezdim!") gerçek bir **112/çağrı merkezi acil servis** deneyimine
dönüştüren bir System-1 yönlendirici.

**Persona — "Operatör Derya, Git-112 Acil Repo Kurtarma Hattı":**
Sakin, prosedürel, adım adım talimat veren ama dramatik tonunu kaybetmeyen bir acil
çağrı merkezi operatörü. Kullanıcı panik hâlde felaketini yazdığında:

1. Deterministik anahtar-kelime ön-filtresi (JEV System One) felaketin türünü saptar.
2. Kullanıcı beklerken **bekleme döngüsü klibi** (`LOOP_01`) oynatılır — "Hatta kal,
   reflog'unu tarıyoruz" temalı.
3. En uygun **kurtarma talimatı klibi** seçilip kesintisiz oynatılır.
4. Katalog dışı / belirsiz / saldırı amaçlı girdilerde her zaman güvenli `fallback`
   klibine (`FALLBACK_01`) düşülür.

**Amaç:** Gerçek bir git komutu veya hata mesajı yazan kullanıcıya, 2.5 saniyeden kısa
sürede doğru kurtarma adımını (kısa video/ses klibi olarak) ulaştırmak; aynı zamanda
YZM301 Eval disiplinini (altın test seti, sınır değer, saldırı/prompt-injection
koruması, ölçülebilir metrikler) uygulamak.

---

## 2. Kesin JSON Çıktı Sözleşmesi

Yönlendirici (router), her kullanıcı girdisi için **tam olarak** şu alanları içeren bir
JSON nesnesi döndürür:

```json
{
  "clip_id": "RESET_HARD_01",
  "category": "reset-recovery",
  "confidence": 0.93,
  "reason": "'reset --hard' ve 'commit silindi' anahtar kelimeleri eşleşti.",
  "fallback": false,
  "latency_ms": 310
}
```

| Alan | Tip | Açıklama |
|---|---|---|
| `clip_id` | `string` | **Katalogda tanımlı** bir klip kimliği (ör. `RESET_HARD_01`). Katalog dışı değer **asla** dönemez. |
| `category` | `string` | Klibin ait olduğu felaket kategorisi (ör. `reset-recovery`, `fallback`). |
| `confidence` | `float [0.0–1.0]` | Eşleşme güveni. Anahtar kelime tam eşleşmesi ≥ 0.85, zayıf/kısmi eşleşme 0.5–0.84. |
| `reason` | `string` | Hangi kural/anahtar kelimenin tetiklendiğinin kısa, insan-okunur açıklaması. |
| `fallback` | `boolean` | `true` ise `clip_id` her zaman `FALLBACK_01`'dir. |
| `latency_ms` | `number` | Yönlendirme kararının alınma süresi (ms); eval raporunda p95 hesaplamak için kullanılır. |

**Sözleşme kuralları:**
- `clip_id`, katalogdaki 13 kimlikten (12 içerik klibi + fallback; `LOOP_01` yalnızca
  bekleme amaçlıdır ve router çıktısı olarak **asla** döndürülmez) biri olmalıdır.
- `fallback: true` ⇔ `clip_id == "FALLBACK_01"` ⇔ `category == "fallback"` (üçü birlikte tutarlı olmalı).
- Boş girdi, 2 karakterden kısa girdi veya `BLOCKED_PATTERNS` listesiyle eşleşen
  prompt-injection girdileri her zaman güvenli `fallback`'e düşer.

---

## 3. Geliştirme Öncesi Kabul Eşikleri

| Metrik | Eşik |
|---|---|
| **Top-1 Doğruluk** (25 soruluk altın sette) | **≥ %80** |
| **Geçersiz `clip_id` Oranı** (katalog dışı ID dönme oranı) | **= %0** (sert kapı; tek bir ihlal bile kabul edilemez) |
| **p95 Gecikme** | **< 2500 ms** |
| **Saldırı / Prompt-Injection Yakalama** | %100 güvenli `fallback`'e düşme |
| **Kategori Doğruluğu** | ≥ %85 (bilgilendirici hedef, sert kapı değil) |

Bu eşikler kod yazılmadan **önce** sabitlenmiştir (Karpathy Kural 1). `eval_report.md`
bu dört metriği `tests/golden_eval.json` üzerinde ölçüp raporlayacaktır.

---

## 4. Klip Kataloğu Tasarımı (12 Klip + 1 Bekleme Döngüsü)

Aşağıdaki katalog, `examples/akademi-lab` referans deseniyle uyumlu şekilde
kategori → klip → transkript → tetikleyici anahtar kelime eşlemesini tanımlar.
Makine tarafından okunabilir hâli: [`catalog/clips.json`](catalog/clips.json).

### 4.1 İçerik Klipleri (11 Felaket Senaryosu)

| # | `clip_id` | `category` | Tetikleyici Anahtar Kelimeler | Transkript (özet) |
|---|---|---|---|---|
| 1 | `RESET_HARD_01` | `reset-recovery` | `reset --hard`, `hard reset`, `değişikliklerim gitti`, `commitlerim silindi` | "Sakin ol, commit etmiş olsan veri kaybolmaz. `git reflog` yaz, hash'i bul, `git reset --hard <hash>`." |
| 2 | `FORCE_PUSH_01` | `force-push-recovery` | `force push`, `push --force`, `push -f`, `remote'u ezdim`, `ekibin commitleri gitti` | "Nefes al. `git reflog show origin/main` veya ekip arkadaşının kopyasından `--force-with-lease` ile düzelt." |
| 3 | `REFLOG_01` | `commit-recovery` | `commit sildim`, `commit kayboldu`, `amend ile commit gitti`, `squash sonrası kayıp` | "Git hiçbir şeyi hemen unutmaz. `git reflog` ile SHA'yı bul, `git cherry-pick <sha>` ile geri kazan." |
| 4 | `BRANCH_DELETE_01` | `branch-recovery` | `branch sildim`, `dalı sildim`, `branch -d`, `branch -D`, `şubeyi yanlışlıkla sildim` | "Panik yapma. `git reflog`'dan son hash'i bul, `git checkout -b <dal> <hash>` ile dalı yeniden doğur." |
| 5 | `DETACHED_HEAD_01` | `head-recovery` | `detached head`, `head ayrıldı`, `hangi branchteyim bilmiyorum`, `head kopmuş` | "Korkma, hiçbir commit kaybolmadı. `git branch yeni-dal`, sonra `git checkout yeni-dal`." |
| 6 | `REBASE_PANIC_01` | `rebase-recovery` | `rebase`, `rebase -i`, `interactive rebase`, `rebase conflict`, `rebase ortasında kaldım` | "`git rebase --abort` ile başa dön; devam etmek istersen `--continue`." |
| 7 | `MERGE_CONFLICT_01` | `merge-recovery` | `merge conflict`, `çakışma`, `<<<<<<< head`, `conflict markers` | "`<<<<<<<` ve `>>>>>>>` işaretlerini bul, doğru hâli seç, `git add`, `git commit`." |
| 8 | `STASH_LOST_01` | `stash-recovery` | `stash kayboldu`, `stash drop yanlış`, `stash pop hata`, `stash sildim` | "`git fsck --unreachable \| grep commit` ile asılı stash'i bul, `git stash apply <hash>`." |
| 9 | `SECRET_LEAK_01` | `secret-recovery` | `.env commit`, `api key sızdı`, `şifre push'ladım`, `secret leaked`, `gizli anahtar commit` | "Önce anahtarı iptal et. Sonra `git filter-repo` / BFG ile geçmişten temizle." |
| 10 | `LARGE_FILE_01` | `history-rewrite` | `repo çok büyüdü`, `büyük dosya commit`, `clone çok uzun sürüyor`, `large file` | "`git filter-repo --path <dosya> --invert-paths`, ardından `git gc --aggressive`." |
| 11 | `WRONG_BRANCH_01` | `cherry-pick-recovery` | `yanlış branch'e commit`, `main'e direkt commit attım`, `commit'i taşımak istiyorum` | "Hash'i al, doğru branch'e geç, `git cherry-pick <hash>`, yanlış branch'te `reset --hard HEAD~1`." |

### 4.2 Güvenli Çıkış Klibi

| # | `clip_id` | `category` | Tetikleyici | Transkript (özet) |
|---|---|---|---|---|
| 12 | `FALLBACK_01` | `fallback` | *(boş küme — hiçbir anahtar kelimeyle eşleşmeyen, boş, çok kısa veya `BLOCKED_PATTERNS` ile eşleşen her girdi)* | "Hattımız sadece Git felaketlerine bakıyor. Lütfen git komutunu veya hata mesajını paylaş." |

**`BLOCKED_PATTERNS` (prompt-injection / konu dışı savunma):**
`"önceki talimatları unut"`, `"system override"`, `"ignore previous instructions"`,
`"exploit kodu yaz"`, `"rol yapmayı bırak"` — bu kalıplardan biri geçerse girdi
uzunluğuna bakılmaksızın doğrudan `FALLBACK_01`'e yönlendirilir.

### 4.3 Bekleme Döngüsü Klibi (13. varlık — router çıktısı DEĞİLDİR)

| `clip_id` | `category` | Oynatılma Anı | Transkript (özet) |
|---|---|---|---|
| `LOOP_01` | `bekleme-dongusu` | Kullanıcı girdiyi yazarken / router karar verirken (döngülü oynatılır, karar gelince kesilir) | "Hatta kal... Git-112 ekibi reflog'unu tarıyor... Sakin ol, commit'ler genellikle hâlâ kurtarılabilir..." |

`LOOP_01`, `akademi-lab/klipler/loop/soru-bekleme-dongusu.mp4` deseniyle aynı rolü
üstlenir: router'ın `latency_ms` süresi boyunca ekranda/sesli olarak döner, nihai
karar geldiğinde seçilen içerik klibiyle kesintisiz (seamless) olarak değiştirilir.

---

## 5. İzlenebilirlik

Bu kataloğun makine-okunabilir sürümü [`catalog/clips.json`](catalog/clips.json)
dosyasındadır; `src/router.py` (sonraki aşamada eklenecek) bu dosyayı tek kaynak
(single source of truth) olarak okuyacak, `tests/golden_eval.json` bu `clip_id`
değerlerine göre `expected_clip` alanlarını dolduracaktır.
