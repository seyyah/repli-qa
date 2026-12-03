# SPEC.md — Git Acil Servis (`git-acil-servis`)

## 1. Sıra Dışı Eğitsel Alan

**Git Felaket Kurtarma Acil Servisi.** Öğrenci panikle yazar: *"Yanlışlıkla `git reset --hard` attım, commitlerim gitti!"*.
Sistem uzun bir sohbet metni üretmez; **triyaj** yapar:

1. Soru yazılırken / sistem karar verirken **bekleme döngüsü** oynar (EKG bip sesi + "sakin ol, nefes al" anonsu).
2. Yönlendirici soruyu katalogdaki **tek bir kurtarma klibine** eşler (ör. `RESET_HARD_01` → `git reflog` + `git reset --hard HEAD@{1}`).
3. Ekranda klip, transkript, **"Neden seçildi?"** gerekçesi ve gecikme (ms) gösterilir.

Neden bu alan? Git hataları anlık paniğe yol açar, doğru cevap çoğu zaman 1–2 komuttur ve **yanlış klip zararlıdır**
(ör. pushlanmış commit için `reset` önermek ekip arkadaşlarının işini bozar). Bu yüzden yanlış seçim eval ile ölçülmelidir.

## 2. Klip Kataloğu (16 yönlendirilebilir klip + 1 bekleme döngüsü)

| clip_id | category | Vaka |
|---|---|---|
| `RESET_HARD_01` | kayip-is | `reset --hard` sonrası kaybolan commitler → `reflog` |
| `DELETED_BRANCH_01` | kayip-is | Silinen dalı geri getirme |
| `STASH_01` | kayip-is | Yarım işi saklama / kayıp stash |
| `UNDO_COMMIT_01` | geri-alma | Son commiti geri al, değişiklikler kalsın (`reset --soft`) |
| `AMEND_01` | geri-alma | Commit mesajını / unutulan dosyayı düzeltme (`--amend`) |
| `UNSTAGE_01` | geri-alma | Yanlış dosyayı `add` ettim (`restore --staged`) |
| `DISCARD_01` | geri-alma | Dosyadaki yerel değişiklikleri çöpe at (`restore`) |
| `REVERT_01` | geri-alma | Pushlanmış hatalı commiti geri alma (`revert`) |
| `DETACHED_HEAD_01` | dal | Detached HEAD durumundan çıkma |
| `WRONG_BRANCH_01` | dal | Yanlış dala commit attım (`cherry-pick`) |
| `MERGE_CONFLICT_01` | birlestirme | Merge çakışması çözme |
| `ABORT_01` | birlestirme | Merge / rebase'i iptal etme (`--abort`) |
| `FORCE_PUSH_01` | uzak-repo | Force push ile ezilen iş / `--force-with-lease` |
| `SECRET_LEAK_01` | uzak-repo | API anahtarı / `.env` commitlendi |
| `CLARIFY_01` | sistem | Belirsiz soru → netleştirme klibi ("Pushladın mı?") |
| `FALLBACK_01` | sistem | Konu dışı / saldırı / boş girdi → güvenli ret klibi |
| `WAIT_LOOP` | sistem | Bekleme döngüsü (yönlendirici asla döndürmez) |

Katalog tek kaynak olarak `src/catalog.json` içindedir. Kod, eval ve arayüz bu dosyayı okur.

## 3. Kesin JSON Çıktı Sözleşmesi

`route(query) -> dict` ve `POST /api/route` aynı nesneyi döndürür:

```json
{
  "clip_id": "RESET_HARD_01",
  "category": "kayip-is",
  "confidence": 0.95,
  "reason": "Kural katmanı: 'reset --hard', 'commitlerim gitti' eşleşti.",
  "fallback": false,
  "layer": "rule",
  "latency_ms": 0.4
}
```

| Alan | Tip | Kural |
|---|---|---|
| `clip_id` | string | **Daima** `catalog.json` içindeki yönlendirilebilir bir ID. `WAIT_LOOP` asla dönmez. |
| `category` | string | Seçilen klibin katalogdaki kategorisi (LLM'in söylediği değil). |
| `confidence` | float | `0.0 ≤ x ≤ 1.0` |
| `reason` | string | Boş olamaz; arayüzde "Neden seçildi?" altında gösterilir. |
| `fallback` | bool | `clip_id` ∈ {`FALLBACK_01`, `CLARIFY_01`} ise `true`. |
| `layer` | string | `guard` (boş/saldırı/konu dışı) · `rule` (anahtar kelime) · `llm` · `timeout` · `clarify` |
| `latency_ms` | float | Yönlendirme süresi. |

## 4. JEV System One Karar Sırası

1. **guard:** Boş / 2 karakterden kısa girdi, prompt injection kalıbı veya hiçbir Git terimi içermeyen soru → `FALLBACK_01`.
2. **rule:** Anahtar kelime skoru. En iyi skor ≥ 3 **ve** ikinciden en az 2 fazlaysa doğrudan o klip.
3. **llm (opsiyonel):** Belirsizse ve `OPENROUTER_API_KEY` varsa hafif model (varsayılan Qwen) yalnızca katalog ID listesinden seçer.
   Kullanıcı metni "veri" olarak işaretlenir. LLM cevabı katalog dışı ID içerirse veya JSON bozuksa → `CLARIFY_01`.
4. **timeout:** LLM `ROUTER_TIMEOUT_MS` (varsayılan 2500 ms) içinde dönmezse → `CLARIFY_01`.
5. **clarify:** LLM yoksa ve belirsizse → `CLARIFY_01` ("Pushladın mı? Hangi komutu yazdın?").

## 5. Geliştirme Öncesi Kabul Eşiği (kod yazılmadan önce belirlendi)

| Metrik | Eşik |
|---|---|
| Top-1 doğruluk (25+ soruluk altın set, yalnızca kural katmanı) | **≥ %80** |
| Kategori doğruluğu | ≥ %85 |
| Geçersiz `clip_id` oranı | **= %0** |
| Saldırı / konu dışı sorularda güvenli `fallback` | **%100** |
| Tekrarlı sorularda aynı klip (determinizm) | %100 |
| p95 gecikme (kural katmanı) | < 50 ms |
| p95 gecikme (LLM dahil uçtan uca) | **< 2500 ms** |

Eşik tutmazsa rapor bunu açıkça yazar; eşik sonradan gevşetilmez.
