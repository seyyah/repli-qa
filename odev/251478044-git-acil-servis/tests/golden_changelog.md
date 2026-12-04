# Golden Set Değişiklik Günlüğü

Bu dosya `tests/golden_eval.json` üzerindeki etiket değişikliklerini kayıt altına alır.
`eval.py` bu dosyayı okuyup `eval_report.md` içindeki "Golden Set Revizyonları" bölümüne aktarır.

## v2 — B04: GA04 → GA02 (`dal-yonetimi` → `geri-alma`)

- **Soru:** "yanlış branch'e commit attım ve pushladım bile, ekip de çekmiş olabilir"
- **Eski etiket:** `GA04` / `dal-yonetimi` · **Yeni etiket:** `GA02` / `geri-alma`
- **Gerekçe (alan bilgisi):** Commit push edilmiş ve ekip onu çekmiş olabilir. Bu durumda `cherry-pick` + `reset --hard` ile geçmişi yeniden yazmak, ekip arkadaşlarının deposuyla çatışma yaratır. Doğru yol geçmişi koruyan `git revert`'tür; bunu anlatan klip `GA02`'dir. `GA04` bu durumu yalnızca tek cümleyle anar.
- **Zamanlama:** Bu değişiklik, v1 golden set ile `rules` modu eval sonuçları **görüldükten sonra** yapılmıştır. Karar router'ın tahminine göre değil, yukarıdaki alan bilgisine dayanır (rules modu B04 için zaten `SYS-UNSURE` döndürüyordu; değişiklik rules skorunu yükseltmez).
- **Karar veren:** öğrenci (251478044). B01 (`SYS-UNSURE`) aynı incelemede değerlendirildi ve değiştirilmedi.
