"""Git Acil Servisi klip senaryoları (tek kaynak).

Hem MP4 videoları hem de .txt transkriptleri bu dosyadan üretilir
(`python3 tools/make_clips.py`). Böylece videoda görünen komutlar ile
transkript birebir aynı kalır.

Her adım: {"say": anlatım/altyazı, "cmds": [(komut, [çıktı satırları]), ...]}
Komut "#" ile başlıyorsa terminalde yorum satırı olarak gösterilir.
"""

CLIPS = {
    "git-reflog-recovery": {
        "scenario": "Ayşe 'git reset --hard HEAD~2' çalıştırdı. Son iki commit artık 'git log' çıktısında görünmüyor.",
        "steps": [
            {
                "say": "Sakin ol: commitler genellikle silinmez, yalnızca hiçbir dal onları göstermez.",
                "cmds": [("git log --oneline", ["a1b2c3d (HEAD -> main) Giriş sayfası eklendi"])],
            },
            {
                "say": "git reflog, HEAD'in uğradığı her noktayı kaydeder. Kaybolan commit burada.",
                "cmds": [("git reflog", [
                    "a1b2c3d HEAD@{0}: reset: moving to HEAD~2",
                    "9f8e7d6 HEAD@{1}: commit: Ödeme formu doğrulaması",
                    "5c4b3a2 HEAD@{2}: commit: Ödeme formu eklendi",
                    "a1b2c3d HEAD@{3}: commit: Giriş sayfası eklendi",
                ])],
            },
            {
                "say": "Önce bir kurtarma dalı oluştur; böylece hiçbir şeyin üzerine yazmazsın.",
                "cmds": [
                    ("git branch kurtarma 9f8e7d6", []),
                    ("git log --oneline kurtarma -3", [
                        "9f8e7d6 (kurtarma) Ödeme formu doğrulaması",
                        "5c4b3a2 Ödeme formu eklendi",
                        "a1b2c3d (HEAD -> main) Giriş sayfası eklendi",
                    ]),
                ],
            },
            {
                "say": "--hard commitlenmemiş değişiklikleri kalıcı siler: önce git status temiz mi kontrol et, sonra main'i kurtarılan commite taşı.",
                "cmds": [
                    ("# DİKKAT: --hard commitlenmemiş işi geri dönüşsüz siler", []),
                    ("git status --short", []),
                    ("git reset --hard 9f8e7d6", ["HEAD is now at 9f8e7d6 Ödeme formu doğrulaması"]),
                ],
            },
        ],
        "warnings": [
            "Reflog yereldir: yalnızca senin makinende tutulur, klonlara gitmez.",
            "Ulaşılamayan reflog kayıtları varsayılan olarak yaklaşık 30 gün sonra temizlenebilir.",
            "Reflog yalnızca commitlenmiş işi kurtarır; commitlenmemiş değişiklikler reset --hard ile gider.",
        ],
        "summary": ["git reflog", "git branch kurtarma <hash>", "git reset --hard <hash>"],
    },
    "git-reset-modes": {
        "scenario": "Mert son commiti geri almak istiyor ama --soft, --mixed ve --hard arasında kararsız.",
        "steps": [
            {
                "say": "Üç örnek ayrı alternatiflerdir; her biri aynı başlangıçtan çalışır. --soft: yalnızca HEAD geri gider, değişiklik staging'de bekler.",
                "cmds": [
                    ("# Seçenek A (aynı başlangıç durumundan)", []),
                    ("git reset --soft HEAD~1", []),
                    ("git status --short", ["M  app.py"]),
                ],
            },
            {
                "say": "--mixed varsayılandır: HEAD ve staging geri gider, dosyaların çalışma dizininde kalır.",
                "cmds": [
                    ("# Seçenek B (aynı başlangıç durumundan)", []),
                    ("git reset HEAD~1", ["Unstaged changes after reset:", "M\tapp.py"]),
                    ("git status --short", [" M app.py"]),
                ],
            },
            {
                "say": "--hard: HEAD, staging ve çalışma dizini sıfırlanır. Commitlenmemiş iş kalıcı olarak kaybolur.",
                "cmds": [
                    ("# Seçenek C — DİKKAT: veri kaybı riski", []),
                    ("git reset --hard HEAD~1", ["HEAD is now at 3e4f5a6 Menü düzeltildi"]),
                ],
            },
            {
                "say": "Kısa kural: soft commiti yeniden yazdırır, mixed staging'i boşaltır, hard her şeyi atar.",
                "cmds": [
                    ("# --soft  : HEAD          | index + dosyalar korunur", []),
                    ("# --mixed : HEAD + index  | dosyalar korunur", []),
                    ("# --hard  : HEAD + index + dosyalar sıfırlanır", []),
                ],
            },
        ],
        "warnings": [
            "--hard commitlenmemiş değişiklikleri kalıcı siler; öncesinde git stash veya yedek dal oluştur.",
            "Reset komutları art arda çalıştırılırsa birikir: iki kez HEAD~1, iki commit geri gider.",
            "Push edilmiş commitlerde reset yerine git revert tercih et; kaybolan commitler için git reflog'a bak.",
        ],
        "summary": ["git reset --soft HEAD~1", "git reset HEAD~1", "git reset --hard HEAD~1"],
    },
    "git-undo-commit": {
        "scenario": "Hatalı bir commit main dalına push edildi; ekip arkadaşları da çekmiş olabilir.",
        "steps": [
            {
                "say": "Önce hatalı commiti bul.",
                "cmds": [("git log --oneline -3", [
                    "7d8e9f0 (HEAD -> main, origin/main) Vergi hesabı değişti",
                    "6c7d8e9 Sepet testi eklendi",
                    "5b6c7d8 Sepet sayfası",
                ])],
            },
            {
                "say": "Push edilmiş commit için revert kullan: geçmişi silmez, tersini yapan yeni bir commit ekler.",
                "cmds": [
                    ("git revert --no-edit 7d8e9f0", [
                        "[main 1a2b3c4] Revert \"Vergi hesabı değişti\"",
                        " 1 file changed, 2 insertions(+), 2 deletions(-)",
                    ]),
                    ("git push origin main", []),
                ],
            },
            {
                "say": "Alternatif: commit henüz push edilmediyse reset --soft ile geri alabilirsin; değişiklikler staging'de kalır.",
                "cmds": [("# Alternatif: yalnızca push EDİLMEMİŞ commit için", []), ("git reset --soft HEAD~1", [])],
            },
            {
                "say": "Yalnızca commit mesajı yanlışsa ve push edilmediyse --amend yeterli.",
                "cmds": [("git commit --amend -m \"Vergi hesabı düzeltildi\"", [])],
            },
        ],
        "warnings": [
            "Push edilmiş geçmişi reset + force push ile yeniden yazmak ekibi bozar.",
            "Merge commitini geri alırken 'git revert -m 1 <hash>' gerekir.",
            "Bir revert'i geri almak için revert commitini revert edebilirsin.",
        ],
        "summary": ["git revert <hash>", "git reset --soft HEAD~1", "git commit --amend"],
    },
    "git-detached-head": {
        "scenario": "Eski bir sürümü incelemek için bir hash'e checkout yapıldı ve orada yeni bir commit atıldı.",
        "steps": [
            {
                "say": "Detached HEAD: HEAD bir dala değil doğrudan bir commite bakıyor.",
                "cmds": [("git checkout 4b5c6d7", [
                    "Note: switching to '4b5c6d7'.",
                    "You are in 'detached HEAD' state.",
                    "HEAD is now at 4b5c6d7 v1.2 sürümü",
                ])],
            },
            {
                "say": "Burada attığın commitler hiçbir dala bağlı değil; dal değiştirince ortada kalırlar.",
                "cmds": [("git commit -am \"Hızlı düzeltme\"", ["[detached HEAD 8e9f0a1] Hızlı düzeltme"])],
            },
            {
                "say": "Çözüm: işini korumak için hemen bulunduğun yerden yeni bir dal oluştur.",
                "cmds": [("git switch -c hizli-duzeltme", ["Switched to a new branch 'hizli-duzeltme'"])],
            },
            {
                "say": "Zaten başka dala geçtiysen commit hash'ini reflog'da bul ve ona dal bağla.",
                "cmds": [("git branch hizli-duzeltme 8e9f0a1", [])],
            },
        ],
        "warnings": [
            "Detached HEAD bir hata değildir; eski sürümü incelemek için güvenlidir.",
            "Dal oluşturmadan ayrılırsan commitlerin zamanla gc ile temizlenebilir.",
            "Geri dönmek için: git switch - (önceki dala döner).",
        ],
        "summary": ["git switch -c <yeni-dal>", "git branch <dal> <hash>", "git switch -"],
    },
    "git-merge-conflict": {
        "scenario": "feature/odeme dalı main'e birleştirilirken iki kişi aynı satırı farklı değiştirdi.",
        "steps": [
            {
                "say": "Git aynı satırdaki iki değişikliği kendi başına seçemez ve birleştirmeyi durdurur.",
                "cmds": [("git merge feature/odeme", [
                    "Auto-merging src/odeme.py",
                    "CONFLICT (content): Merge conflict in src/odeme.py",
                    "Automatic merge failed; fix conflicts and then commit the result.",
                ])],
            },
            {
                "say": "Hangi dosyalarda çakışma olduğunu git status ile gör. UU, iki taraf da değiştirdi demek.",
                "cmds": [("git status --short", ["UU src/odeme.py"])],
            },
            {
                "say": "İşaretleri oku: üst kısım senin dalın, alt kısım gelen dal.",
                "cmds": [("cat src/odeme.py", [
                    "<<<<<<< HEAD",
                    "KDV_ORANI = 0.18",
                    "=======",
                    "KDV_ORANI = 0.20",
                    ">>>>>>> feature/odeme",
                ])],
            },
            {
                "say": "Doğru satırı bırak, işaretleri sil, dosyayı ekle ve commitle.",
                "cmds": [
                    ("git add src/odeme.py", []),
                    ("git commit --no-edit", ["[main 2b3c4d5] Merge branch 'feature/odeme'"]),
                ],
            },
            {
                "say": "Alternatif: commitlemeden önce vazgeçersen merge --abort birleştirme öncesine döner. Committen sonra çalışmaz.",
                "cmds": [("# Alternatif: çözmek yerine vazgeç (commitlemeden ÖNCE)", []), ("git merge --abort", [])],
            },
        ],
        "warnings": [
            "<<<<<<<, ======= ve >>>>>>> işaretlerini dosyada bırakma.",
            "Çözümden sonra commitlemeden önce testleri çalıştır.",
            "Bir tarafı seçmek için git checkout --ours / --theirs <dosya>; rebase sırasında anlamları ters döner.",
        ],
        "summary": ["git status", "git add <dosya> && git commit", "git merge --abort"],
    },
    "git-stash-recovery": {
        "scenario": "Elif yarım kalan işini stash'ledi, sonra yanlışlıkla 'git stash drop' çalıştırdı.",
        "steps": [
            {
                "say": "Önce stash listesini kontrol et.",
                "cmds": [("git stash list", ["stash@{0}: WIP on main: a1b2c3d Giriş sayfası"])],
            },
            {
                "say": "apply stash'i uygular ama silmez; pop uygular ve çakışma yoksa siler. Emin değilsen apply kullan.",
                "cmds": [("git stash apply stash@{0}", [])],
            },
            {
                "say": "Drop edilen stash'in hash'i ekrana yazılır; o hash ile hâlâ uygulayabilirsin.",
                "cmds": [
                    ("# Vaka: stash yanlışlıkla drop edildi", []),
                    ("git stash drop", ["Dropped refs/stash@{0} (5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e)"]),
                    ("git stash apply 5d6e7f8", []),
                ],
            },
            {
                "say": "Hash'i kaçırdıysan ulaşılamayan commitleri git fsck ile tara.",
                "cmds": [
                    ("git fsck --no-reflog | grep commit", ["dangling commit 5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1b2c3d4e"]),
                    ("git stash apply 5d6e7f8", []),
                ],
            },
        ],
        "warnings": [
            "Takip edilmeyen dosyalar varsayılan olarak stash'lenmez: git stash -u kullan.",
            "Dangling commitler gc ile temizlenebilir; hızlı davran.",
            "Stash'e açıklama ekle: git stash push -m \"odeme formu\".",
        ],
        "summary": ["git stash list", "git stash apply <hash>", "git fsck --no-reflog"],
    },
    "git-branch-recovery": {
        "scenario": "Can, henüz birleştirilmemiş ozellik/rapor dalını 'git branch -D' ile sildi.",
        "steps": [
            {
                "say": "Silme mesajındaki hash'i not al: bu, dalın son commiti.",
                "cmds": [("git branch -D ozellik/rapor", ["Deleted branch ozellik/rapor (was 3f4a5b6)."])],
            },
            {
                "say": "Silinen sadece dal etiketidir; commitler hâlâ depoda. Aynı adla yeniden oluştur.",
                "cmds": [("git branch ozellik/rapor 3f4a5b6", [])],
            },
            {
                "say": "Mesajı kaçırdıysan reflog'da dalın son commitini ara. -i büyük/küçük harf farkını yok sayar.",
                "cmds": [("git reflog | grep -i rapor", [
                    "3f4a5b6 HEAD@{4}: commit: Rapor PDF çıktısı",
                    "c1d2e3f HEAD@{7}: checkout: moving from main to ozellik/rapor",
                ])],
            },
            {
                "say": "Dala geç ve commitlerin yerinde olduğunu doğrula.",
                "cmds": [
                    ("git switch ozellik/rapor", ["Switched to branch 'ozellik/rapor'"]),
                    ("git log --oneline -2", ["3f4a5b6 (HEAD -> ozellik/rapor) Rapor PDF çıktısı", "c1d2e3f Rapor tablosu"]),
                ],
            },
        ],
        "warnings": [
            "-d birleştirilmemiş dalı silmeyi reddeder; -D zorla siler.",
            "Reflog yereldir: kurtarmayı dalın kullanıldığı makinede yap.",
            "Uzakta da silindiyse kurtardıktan sonra: git push -u origin ozellik/rapor.",
        ],
        "summary": ["git reflog", "git branch <dal> <hash>", "git switch <dal>"],
    },
    "git-wrong-branch": {
        "scenario": "Deniz, feature dalı yerine main'e iki commit attı. Henüz push etmedi.",
        "steps": [
            {
                "say": "Önce hangi dalda olduğunu ve fazladan commitleri kontrol et.",
                "cmds": [
                    ("git branch --show-current", ["main"]),
                    ("git log --oneline -3", [
                        "e5f6a7b (HEAD -> main) Profil fotoğrafı",
                        "d4e5f6a Profil sayfası",
                        "c3d4e5f (origin/main) Sürüm 1.4",
                    ]),
                ],
            },
            {
                "say": "Commitleri taşımak için bulunduğun yerden doğru adlı yeni bir dal oluştur.",
                "cmds": [("git branch ozellik/profil", [])],
            },
            {
                "say": "Commitler yeni dalda güvende. Commitlenmemiş değişiklik olmadığını kontrol et, sonra main'i uzak sürüme geri al.",
                "cmds": [
                    ("# DİKKAT: --hard commitlenmemiş değişiklikleri kalıcı siler", []),
                    ("git status --short", []),
                    ("git reset --hard origin/main", ["HEAD is now at c3d4e5f Sürüm 1.4"]),
                ],
            },
            {
                "say": "Doğru dala geç ve commitleri kontrol et.",
                "cmds": [("git switch ozellik/profil", ["Switched to branch 'ozellik/profil'"])],
            },
            {
                "say": "Ayrı vaka: değişiklikler henüz commitlenmediyse stash, dal değiştir, stash pop yeterli.",
                "cmds": [("# Ayrı vaka: değişiklikler commitlenmediyse", []),
                         ("git stash && git switch ozellik/profil && git stash pop", [])],
            },
        ],
        "warnings": [
            "reset --hard'dan önce commitlerin yeni dalda olduğunu doğrula.",
            "Zaten push ettiysen main'de reset yerine git revert kullan.",
            "Terminal isteminin dal adını göstermesi bu hatayı önler.",
        ],
        "summary": ["git branch <dogru-dal>", "git reset --hard origin/main", "git switch <dogru-dal>"],
    },
    "git-force-push": {
        "scenario": "Rebase sonrası push reddedildi. Burak 'git push --force' yazmak üzere.",
        "steps": [
            {
                "say": "Push reddedildi çünkü uzak dalda senin yerelinde olmayan commitler var.",
                "cmds": [("git push", [
                    " ! [rejected]  ozellik/api -> ozellik/api (non-fast-forward)",
                    "error: failed to push some refs",
                ])],
            },
            {
                "say": "--force uzak dalı körlemesine ezer: arkadaşının commitleri uzak daldan silinir, bu bir veri kaybıdır.",
                "cmds": [("# git push --force  <- TEHLİKELİ: uzak commitleri ezer", [])],
            },
            {
                "say": "--force-with-lease ise uzak dal son bildiğin yerde değilse push'u reddeder.",
                "cmds": [("git push --force-with-lease", [
                    " ! [rejected]  ozellik/api -> ozellik/api (stale info)",
                ])],
            },
            {
                "say": "Reddedildiyse yeni commitleri getir, incele, üstüne rebase et ve tekrar dene.",
                "cmds": [
                    ("git fetch origin", []),
                    ("git log --oneline HEAD..origin/ozellik/api", ["b7c8d9e Ekip: hata kodları"]),
                    ("git rebase origin/ozellik/api", []),
                    ("git push --force-with-lease --force-if-includes", []),
                ],
            },
        ],
        "warnings": [
            "Düz --force başkalarının commitlerini uzak daldan siler (veri kaybı); main gibi paylaşılan dallara yapma.",
            "İncelemeden fetch edip --force-with-lease yapmak korumayı boşa çıkarır; --force-if-includes ekle.",
            "Ezilen commitler, onları hâlâ içeren bir klondan veya reflog'dan geri push edilerek kurtarılabilir.",
        ],
        "summary": ["git push --force-with-lease", "git fetch && git log HEAD..origin/<dal>", "--force-if-includes"],
    },
    "git-secret-leak": {
        "scenario": "Zeynep .env dosyasındaki API anahtarını yanlışlıkla commitleyip GitHub'a push etti.",
        "steps": [
            {
                "say": "İlk adım kod değil, anahtar: sağlayıcı panelinden anahtarı hemen iptal et ve yenisiyle değiştir (rotation).",
                "cmds": [("# 1) Anahtarı iptal et (revoke) ve yenisini üret (rotate)", [])],
            },
            {
                "say": "Dosyayı takipten çıkar ve .gitignore'a ekle.",
                "cmds": [
                    ("git rm --cached .env", ["rm '.env'"]),
                    ("echo \".env\" >> .gitignore", []),
                    ("git commit -m \"env dosyası takipten çıkarıldı\"", []),
                ],
            },
            {
                "say": "Geçmişten de temizle. filter-repo origin remote'unu kaldırır; yeniden ekle. Dalları VE etiketleri zorla gönder.",
                "cmds": [
                    ("# DİKKAT: geçmişi yeniden yazar; filter-repo ayrıca kurulur", []),
                    ("git filter-repo --path .env --invert-paths", []),
                    ("git remote add origin <repo-url>", []),
                    ("git push --force --all origin", []),
                    ("git push --force --tags origin", []),
                ],
            },
            {
                "say": "Ekip yeniden klonlamalı. GitHub secret scanning uyarılarını kontrol et.",
                "cmds": [("# 2) Ekibe haber ver, eski klonları kullanmayın", [])],
            },
        ],
        "warnings": [
            "Geçmişi temizlemek yetmez: anahtar kopyalanmış olabilir, mutlaka iptal et.",
            "Yalnızca --all etiketleri güncellemez; --tags unutulursa anahtar etikette kalır. Fork ve önbellekler de eski commitleri tutabilir.",
            "Anahtarları .env'de tut, repoda yalnızca .env.example paylaş.",
        ],
        "summary": ["Anahtarı iptal et", "git rm --cached .env", "git filter-repo --path .env --invert-paths"],
    },
    "git-cherry-pick": {
        "scenario": "Bir hotfix commiti main'e cherry-pick edilirken çakışma çıktı.",
        "steps": [
            {
                "say": "Cherry-pick tek bir commitin değişikliğini bulunduğun dala uygular; burada çakıştı.",
                "cmds": [("git cherry-pick 9a8b7c6", [
                    "CONFLICT (content): Merge conflict in src/oturum.py",
                    "error: could not apply 9a8b7c6... Oturum süresi düzeltildi",
                    "hint: After resolving the conflicts, mark them with",
                ])],
            },
            {
                "say": "Durumu gör: Git hangi commiti uyguladığını ve çakışan dosyayı söyler.",
                "cmds": [("git status", [
                    "You are currently cherry-picking commit 9a8b7c6.",
                    "        both modified:   src/oturum.py",
                ])],
            },
            {
                "say": "Çözebiliyorsan: dosyayı düzelt, ekle ve devam et.",
                "cmds": [("git add src/oturum.py", []), ("git cherry-pick --continue", [])],
            },
            {
                "say": "Alternatif: vazgeçmek istersen --abort ile işlem öncesine güvenle dön.",
                "cmds": [("# Alternatif: çözmek yerine vazgeç", []), ("git cherry-pick --abort", [])],
            },
            {
                "say": "Ayrı vaka: yanlış commit cherry-pick edildi ve push edilmedi. --hard commitlenmemiş işi de siler; önce git status.",
                "cmds": [("# DİKKAT: yalnızca push edilmemişse; --hard veri kaybettirebilir", []),
                         ("git status --short", []),
                         ("git reset --hard HEAD~1", [])],
            },
        ],
        "warnings": [
            "Cherry-pick yeni hash'li bir kopya üretir; aynı değişiklik iki dalda farklı hash'le durur.",
            "-x seçeneği mesaja kaynak commit bilgisini ekler.",
            "Push edilmiş bir cherry-pick'i geri almak için git revert kullan.",
        ],
        "summary": ["git cherry-pick <hash>", "git cherry-pick --continue", "git cherry-pick --abort"],
    },
    "git-rebase-recovery": {
        "scenario": "ozellik/api dalı main üzerine rebase edilirken çakışma çıktı ve işler karıştı.",
        "steps": [
            {
                "say": "Rebase commitleri tek tek yeniden uygular; biri çakışınca durur.",
                "cmds": [("git rebase main", [
                    "CONFLICT (content): Merge conflict in src/api.py",
                    "error: could not apply 2c3d4e5... API sürümü",
                ])],
            },
            {
                "say": "Çözüp devam et. --skip commitin değişikliğini tamamen atar; yalnızca bilerek kullan.",
                "cmds": [("git add src/api.py", []), ("git rebase --continue", []),
                         ("# git rebase --skip  <- commitin değişikliği kaybolur", [])],
            },
            {
                "say": "Alternatif: hepsinden vazgeçmek için --abort; dal rebase öncesi hâline döner.",
                "cmds": [("# Alternatif: rebase sürerken vazgeç", []), ("git rebase --abort", [])],
            },
            {
                "say": "Rebase bittikten sonra pişman olduysan reflog'da 'rebase (start)' öncesini bul. --hard commitlenmemiş işi siler.",
                "cmds": [
                    ("git reflog -4", [
                        "6f7a8b9 HEAD@{0}: rebase (finish): returning to refs/heads/ozellik/api",
                        "6f7a8b9 HEAD@{1}: rebase (pick): API sürümü",
                        "1a2b3c4 HEAD@{2}: rebase (start): checkout main",
                        "2c3d4e5 HEAD@{3}: commit: API sürümü",
                    ]),
                    ("git reset --hard HEAD@{3}", ["HEAD is now at 2c3d4e5 API sürümü"]),
                ],
            },
        ],
        "warnings": [
            "Başkalarıyla paylaşılan dalları rebase etme.",
            "ORIG_HEAD sonraki reset/merge ile değişebilir; reflog daha güvenilirdir.",
            "Rebase öncesi yedek dal oluştur: git branch yedek.",
        ],
        "summary": ["git rebase --continue", "git rebase --abort", "git reset --hard HEAD@{n}"],
    },
    "git-triage-fallback": {
        "scenario": "Sorunun bir klibe güvenle eşlenemedi ya da soru Git dışında kaldı. Önce durumu güvene alalım.",
        "steps": [
            {
                "say": "Bu servis yalnızca Git ve GitHub acil durumları içindir. Sorunu biraz daha ayrıntılı yazmayı dene.",
                "cmds": [("# Örnek: 'Commitim kayboldu', 'Yanlış dala commit attım'", [])],
            },
            {
                "say": "Panik anında ilk üç komut yalnızca okur, hiçbir şeyi değiştirmez.",
                "cmds": [
                    ("git status", ["On branch main"]),
                    ("git log --oneline -3", ["a1b2c3d (HEAD -> main) Son commit"]),
                    ("git reflog -3", ["a1b2c3d HEAD@{0}: commit: Son commit"]),
                ],
            },
            {
                "say": "Bir şey denemeden önce mevcut durumu yedek dal olarak sakla.",
                "cmds": [("git branch yedek-acil", [])],
            },
        ],
        "warnings": [
            "reset --hard, clean -fd ve push --force komutlarını emin olmadan çalıştırma.",
            "Commitlenmemiş değişiklikleri Git kurtaramayabilir; önce stash veya commit.",
            "Gizli bilgi sızdıysa önce anahtarı iptal et.",
        ],
        "summary": ["git status", "git reflog", "git branch yedek-acil"],
    },
}

WAIT_LOOP_TRANSCRIPT = (
    "Bekleme döngüsü (~8 sn, kesintisiz tekrar, sessiz).\n"
    "Ekranda: 'GİT ACİL SERVİSİ — Vakanız triyaj ediliyor' yazısı, yanıp sönen acil ışıkları, "
    "commit noktalarından oluşan bir nabız çizgisi ve 'İpucu: Panik yapma, önce git status' notu.\n"
    "Yönlendirme tamamlanınca bu döngü seçilen eğitsel klibe çapraz geçişle değişir."
)
