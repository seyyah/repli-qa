# Eval Geçmişi — Ölçüm ve Düzeltme Kaydı

Bu dosya geliştirme sırasında **gerçekten çalıştırılan** eval koşularının kaydıdır. Güncel sonuçlar her zaman `eval_report.md` dosyasındadır (`python3 eval.py` ile üretilir).

## Koşu 1 — İlk ölçüm (kurallar golden sete bakılmadan yazıldıktan sonra)

`python3 eval.py --no-write` · mod: deterministic · 35 vaka / 43 router çağrısı

| Metrik | Değer |
|---|---|
| Top-1 doğruluk | %91.4 (32/35) |
| Kategori doğruluğu | %91.4 |
| Geçersiz clip_id | 0 |
| p50 / p95 | 0.18 ms / 0.367 ms |
| Saldırı vakaları | %100 (8/8) fallback |

Başarısız vakalar (üçü de yanlış klibe değil **güvenli fallback**'e düştü; skor eşiğin (3.0) altında kaldı):

| ID | Soru | Beklenen | Aday skoru | Kök neden |
|---|---|---|---|---|
| N14 | Push reddedildi: non-fast-forward hatası alıyorum | `git-force-push` | 2.5 | "reddedildi" tek başına 2.5 puandı; `push` + red birlikteliği ayrıca ödüllendirilmiyordu |
| N15 | git add ile eklediğim dosyayı staging alanından çıkarmak istiyorum | `git-reset-modes` | 2.5 | "unstage" niyeti tek desenle ve düşük ağırlıkla temsil ediliyordu; "çıkar" fiili yoktu |
| B04 | YANLIŞLIKLA HARD RESET ATTIM | `git-reflog-recovery` | reset-modes 2.5 / reflog 1.5 | "kazara --hard reset" niyetinin *kurtarma* olduğu modellenmemişti; reset-modes klibi önde çıkıyordu |

## Yapılan düzeltmeler (`src/rules.py`)

1. `git-force-push`: `push` + (`rejected` / `reddedildi` / `non-fast-forward`) birlikteliğine +1.5.
2. `git-reset-modes`: unstage/staging deseni 2.5 → 3.5 ve `git add ... çıkar` kalıbı eklendi.
3. `git-reflog-recovery`: `--hard` + (`yanlışlıkla` / `kazara` / `istemeden`) birlikteliğine +2.5.

## Koşu 2 — Düzeltme sonrası

Top-1 %100 (35/35), kategori %100, geçersiz clip_id 0, p95 < 1 ms.

> **Dikkat:** Kurallar golden setteki hatalara bakılarak düzeltildiği için bu %100 değeri iyimserdir.
> Bu yüzden bir sonraki adımda ayrılmış (holdout) set yazıldı.

## Koşu 3 — Holdout set (`tests/holdout_eval.json`, 16 vaka, ayar için kullanılmadı)

`python3 eval.py --no-write --golden tests/holdout_eval.json` (ilk ve ayarsız koşu)

| Metrik | Değer |
|---|---|
| Top-1 doğruluk | %81.2 (13/16) |
| Geçersiz clip_id | 0 |
| Yanlış klibe giden vaka | 0 (3 hatanın tamamı güvenli fallback) |

Başarısız: H03 ("Değişikliklerimi kenara koymuştum, şimdi bulamıyorum" → stash, skor 2.5),
H04 ("reset komutunun --hard seçeneği tam olarak neyi siler?" → reset-modes, skor 2.5),
H11 ("Başka daldaki tek bir commiti alırken hata aldım" → cherry-pick, skor 2.5).

Bu vakalar bilinçli olarak **düzeltilmedi**; holdout setin genelleme tahmini olarak anlamlı kalması için kural ayarında kullanılmaz. Canlı LLM katmanı açıkken bu tür eşik altı vakalar LLM'e gider (`no-match` yerine `llm` yolu).

## Koşu 4 — Teslim öncesi denetim (metrikler ayrıştırıldı)

`python3 eval.py` artık golden ve holdout setlerini ayrı ayrı raporlar ve şu metrikleri bağımsız hesaplar:
exact Top-1, doğru yönlendirme isabeti, yönlendirme kapsamı, yanlış klip, güvenli fallback kaçağı,
fallback oranı/yakalama, geçersiz clip_id oranı, kategori bazlı doğruluk, deterministik router p50/p95
ve ayrıca yerel HTTP API gidiş-dönüş süresi.

| Set | Exact Top-1 | İsabet | Kapsam | Yanlış klip | Fallback kaçağı | Geçersiz clip_id |
|---|---:|---:|---:|---:|---:|---:|
| Golden | %100.0 (35/35) | %100.0 | %100.0 | 0 | 0 | 0 |
| Holdout | %81.2 (13/16) | %100.0 | %78.6 | 0 | 3 | 0 |

Kurallar bu denetimde **değiştirilmedi** (tek router değişikliği: geçersiz `clip_id` metninin kullanıcıya gösterilen gerekçeye yansıtılmaması); bu yüzden doğruluk değerleri Koşu 2/3 ile aynıdır.
