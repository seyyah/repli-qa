# Git Komut Doğrulaması

> `python3 tools/verify_git_scenarios.py --write docs/git_command_audit.md` ile otomatik üretilir · git version 2.43.0 · git-filter-repo: var

Her klipteki komutlar geçici depolarda gerçekten çalıştırıldı. **65 / 65** iddia doğrulandı.

| Klip | İddia | Sonuç | Kanıt (kısaltılmış) |
|---|---|---|---|
| `git-reflog-recovery` | reset --hard HEAD~2 sonrası commit git log'da görünmez | ✅ |  |
| `git-reflog-recovery` | reflog 'reset: moving to HEAD~2' ve kayıp commiti gösterir | ✅ | b372740 HEAD@{0}: reset: moving to HEAD~2 |
| `git-reflog-recovery` | git branch kurtarma <hash> kayıp commiti dala bağlar | ✅ |  |
| `git-reflog-recovery` | reset --hard commitlenmemiş değişikliği (izlenen dosya) kalıcı olarak siler | ✅ | HEAD is now at 6f83660 Odeme dogrulama |
| `git-reflog-recovery` | reset --hard izlenmeyen dosyaya dokunmaz (bilgi) | ✅ |  |
| `git-reset-modes` | --soft: değişiklik staging'de kalır ('M  app.py') | ✅ | M app.py |
| `git-reset-modes` | --mixed: 'Unstaged changes after reset' ve ' M app.py' | ✅ | Unstaged changes after reset: M app.py \| M app.py |
| `git-reset-modes` | --hard: çalışma dizini de geri döner, status temiz | ✅ |  |
| `git-reset-modes` | Ardışık reset'ler kümülatiftir: --soft HEAD~1 + --mixed HEAD~1 iki commit geri gider (klipte her mod ayrı alternatif olarak gösterilmeli) | ✅ |  |
| `git-undo-commit` | git revert --no-edit <hash>: 'Revert "..."' commiti oluşturur, geçmiş korunur | ✅ | [main dc8a796] Revert "Vergi hesabi degisti" |
| `git-undo-commit` | revert sonrası dosya eski hâline döner | ✅ |  |
| `git-undo-commit` | Revert commiti revert edilerek değişiklik geri getirilebilir | ✅ |  |
| `git-undo-commit` | reset --soft HEAD~1: değişiklik staging'de korunur | ✅ |  |
| `git-undo-commit` | commit --amend son commit mesajını değiştirir | ✅ |  |
| `git-undo-commit` | Merge commitini -m olmadan revert etmek hata verir | ✅ | error: commit a49b543471d8749e7fb5b5269bce58ee3488a155 is a merge but no -m option was given. fatal: revert failed |
| `git-undo-commit` | git revert -m 1 <merge> çalışır | ✅ |  |
| `git-detached-head` | Hash'e checkout 'detached HEAD' uyarısı verir | ✅ | Note: switching to '078a799'. |
| `git-detached-head` | Detached iken commit '[detached HEAD <hash>]' olarak yazılır | ✅ | [detached HEAD daafef1] Hizli duzeltme |
| `git-detached-head` | git switch -c <dal> commiti yeni dala bağlar | ✅ | Switched to a new branch 'hizli-duzeltme' |
| `git-detached-head` | Dal değiştirdikten sonra git branch <dal> <hash> ile kurtarılır | ✅ |  |
| `git-detached-head` | git switch - önceki konuma döner | ✅ | Switched to branch 'hizli-duzeltme' |
| `git-merge-conflict` | Aynı satır çakışması 'CONFLICT (content)' verir | ✅ | Auto-merging src/odeme.py CONFLICT (content): Merge conflict in src/odeme.py Automatic merge failed; fix conflicts and then commit the result. |
| `git-merge-conflict` | git status --short 'UU' gösterir | ✅ |  |
| `git-merge-conflict` | İşaretler: üstte HEAD (mevcut dal), altta gelen dal | ✅ |  |
| `git-merge-conflict` | git merge --abort birleştirme öncesine döner (committen ÖNCE) | ✅ |  |
| `git-merge-conflict` | Çözüm + add + commit --no-edit iki ebeveynli merge commiti oluşturur | ✅ | [main 3cf8163] Merge branch 'feature/odeme' |
| `git-merge-conflict` | Merge commitlendikten sonra --abort artık çalışmaz | ✅ | fatal: There is no merge to abort (MERGE_HEAD missing). |
| `git-stash-recovery` | Takip edilmeyen dosya -u olmadan stash'lenmez | ✅ |  |
| `git-stash-recovery` | apply sonrası stash listede kalır | ✅ |  |
| `git-stash-recovery` | drop çıktısı 'Dropped refs/stash@{0} (<hash>)' biçimindedir | ✅ | Dropped refs/stash@{0} (c12d9bde97e21510b76fba17cbe56ded961f5345) |
| `git-stash-recovery` | Düşürülen stash listede yok | ✅ |  |
| `git-stash-recovery` | git fsck --no-reflog düşürülen stash'i 'dangling commit' olarak bulur | ✅ | dangling commit c12d9bde97e21510b76fba17cbe56ded961f5345 |
| `git-stash-recovery` | git stash apply <hash> düşürülen stash'i geri uygular | ✅ |  |
| `git-branch-recovery` | -d birleştirilmemiş dalı silmeyi reddeder | ✅ | error: the branch 'ozellik/rapor' is not fully merged. If you are sure you want to delete it, run 'git branch -D ozellik/rapor' |
| `git-branch-recovery` | -D çıktısı 'Deleted branch ... (was <hash>).' | ✅ | Deleted branch ozellik/rapor (was d82e34a). |
| `git-branch-recovery` | 'grep rapor' büyük harfli 'Rapor ...' commit satırını KAÇIRIR; 'grep -i' gerekir | ✅ | 7d765d3 HEAD@{0}: checkout: moving from ozellik/rapor to main d82e34a HEAD@{1}: commit: Rapor PDF ciktisi 7d765d3 HEAD@{2}: checkout: moving from main to ozelli |
| `git-branch-recovery` | git branch <dal> <hash> dalı geri getirir | ✅ |  |
| `git-wrong-branch` | main uzak sürüme döner | ✅ |  |
| `git-wrong-branch` | Commitler yeni dalda korunur | ✅ |  |
| `git-wrong-branch` | stash → switch → stash pop commitlenmemiş değişikliği taşır | ✅ |  |
| `git-force-push` | Yeniden yazılmış dal normal push'ta reddedilir | ✅ | To /tmp/gas-nz4ur_k7/remote.git ! [rejected] main -> main (fetch first) error: failed to push some refs to '/tmp/gas-nz4ur_k7/remote.git' hint: Updates were rej |
| `git-force-push` | --force-with-lease, uzak dal son fetch'ten sonra değiştiyse '(stale info)' ile reddeder | ✅ | To /tmp/gas-nz4ur_k7/remote.git ! [rejected] main -> main (stale info) error: failed to push some refs to '/tmp/gas-nz4ur_k7/remote.git' |
| `git-force-push` | UYARI doğrulandı: incelemeden fetch edip --force-with-lease yapmak ekibin commitini EZERDİ | ✅ | To /tmp/gas-nz4ur_k7/remote.git + 6acecf0...174b9e3 main -> main (forced update) |
| `git-force-push` | --force-if-includes bu durumu yakalar ve reddeder | ✅ | To /tmp/gas-nz4ur_k7/remote.git ! [rejected] main -> main (remote ref updated since checkout) error: failed to push some refs to '/tmp/gas-nz4ur_k7/remote.git'  |
| `git-force-push` | Rebase sonrası güvenli push başarılı ve ekibin commiti korunur | ✅ | Everything up-to-date |
| `git-force-push` | Düz --force, uzak daldaki ekip commitini daldan siler (veri kaybı) | ✅ | uzak main artık yalnızca dikkatsiz kopyanın commitini içeriyor |
| `git-force-push` | Ezilen commit, onu hâlâ içeren bir klondan geri push edilerek kurtarılabilir | ✅ |  |
| `git-secret-leak` | git rm --cached .env çıktısı "rm '.env'" ve dosya diskte kalır | ✅ | rm '.env' |
| `git-secret-leak` | rm --cached geçmişi temizlemez: eski committe .env hâlâ var | ✅ |  |
| `git-secret-leak` | filter-repo .env'i tüm geçmişten (etiketler dahil) kaldırır | ✅ |  |
| `git-secret-leak` | filter-repo 'origin' remote'unu kaldırır (yeniden eklenmeli) | ✅ |  |
| `git-secret-leak` | Yalnızca '--all' etiketleri güncellemez; '--tags' de force push edilmeli | ✅ | v1 etiketi uzakta hâlâ .env içeriyor |
| `git-secret-leak` | git push --force --tags sonrası uzak etikette .env kalmaz | ✅ |  |
| `git-cherry-pick` | Çakışmada 'could not apply <hash>...' hatası | ✅ | Auto-merging src/oturum.py |
| `git-cherry-pick` | git status 'You are currently cherry-picking commit' gösterir | ✅ |  |
| `git-cherry-pick` | git cherry-pick --abort işlem öncesine döner | ✅ |  |
| `git-cherry-pick` | Cherry-pick yeni hash'li kopya üretir | ✅ |  |
| `git-cherry-pick` | Push edilmemiş cherry-pick reset --hard HEAD~1 ile geri alınır | ✅ |  |
| `git-cherry-pick` | -x seçeneği mesaja '(cherry picked from commit <hash>)' ekler | ✅ |  |
| `git-rebase-recovery` | Rebase çakışması 'CONFLICT' ve 'could not apply' verir | ✅ | Auto-merging src/api.py CONFLICT (content): Merge conflict in src/api.py Rebasing (1/1) error: could not apply fdd5fc3... API surumu hint: Resolve all conflicts |
| `git-rebase-recovery` | git rebase --abort dalı rebase öncesine döndürür | ✅ |  |
| `git-rebase-recovery` | git rebase --skip çakışan commiti atlar (değişikliği kaybettirir!) | ✅ |  |
| `git-rebase-recovery` | Tek commitlik rebase'te reflog sırası: finish, pick/continue, start, önceki commit | ✅ | c25bf54 HEAD@{0}: rebase (finish): returning to refs/heads/ozellik/api / c25bf54 HEAD@{1}: rebase (continue): API surumu / 5c3d4e1 HEAD@{2}: rebase (start): che |
| `git-rebase-recovery` | git reset --hard HEAD@{3} rebase öncesi commite döner | ✅ | HEAD is now at fdd5fc3 API surumu |
| `git-rebase-recovery` | ORIG_HEAD rebase sonrası eski uca işaret eder; sonraki bir reset onu değiştirir (reflog daha güvenilir) | ✅ |  |
