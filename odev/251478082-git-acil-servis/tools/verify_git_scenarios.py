#!/usr/bin/env python3
"""Klip senaryolarındaki Git komutlarını GERÇEK Git ile doğrular.

Her klip için geçici depolar oluşturulur, klipte gösterilen komutlar çalıştırılır ve
klibin iddiası (çıktı metni, dosya durumu, commit varlığı) kontrol edilir.

    python3 tools/verify_git_scenarios.py                       # ekrana özet
    python3 tools/verify_git_scenarios.py --write docs/git_command_audit.md

Gereksinim: git. `git filter-repo` PATH'te yoksa ilgili kontrol "atlandı" olarak raporlanır.
Kullanıcının global Git ayarları kullanılmaz (GIT_CONFIG_GLOBAL boş dosyaya yönlendirilir).
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RESULTS: list[dict] = []
_EMPTY_CONFIG = Path(tempfile.gettempdir()) / "gas-empty-gitconfig"
ENV = {**os.environ, "LC_ALL": "C", "LANG": "C", "GIT_CONFIG_NOSYSTEM": "1",
       "GIT_CONFIG_GLOBAL": str(_EMPTY_CONFIG), "GIT_TERMINAL_PROMPT": "0",
       "GIT_AUTHOR_NAME": "Test", "GIT_AUTHOR_EMAIL": "test@example.invalid",
       "GIT_COMMITTER_NAME": "Test", "GIT_COMMITTER_EMAIL": "test@example.invalid",
       "GIT_EDITOR": "true"}


def ensure_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def git(cwd: Path, *args: str, ok: bool = True) -> str:
    res = subprocess.run(["git", *args], cwd=cwd, env=ENV, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if ok and res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} başarısız: {res.stderr.strip()}")
    return res.stdout + res.stderr


def sh(cwd: Path, command: str) -> str:
    """Boru (|) içeren komutlar için; yalnızca POSIX kabukta."""
    res = subprocess.run(command, cwd=cwd, env=ENV, shell=True, capture_output=True, text=True)
    return res.stdout + res.stderr


def check(clip: str, claim: str, passed: bool, evidence: str = "") -> None:
    RESULTS.append({"clip": clip, "claim": claim, "passed": passed,
                    "evidence": " ".join(evidence.split())[:160]})


def new_repo(base: Path, name: str = "repo") -> Path:
    repo = base / name
    repo.mkdir()
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "core.autocrlf", "false")
    return repo


def commit(repo: Path, path: str, content: str, message: str) -> str:
    (repo / path).parent.mkdir(parents=True, exist_ok=True)
    (repo / path).write_text(content, encoding="utf-8")
    git(repo, "add", path)
    git(repo, "commit", "-q", "-m", message)
    return git(repo, "rev-parse", "HEAD").strip()


def head(repo: Path) -> str:
    return git(repo, "rev-parse", "HEAD").strip()


# ---------------------------------------------------------------- senaryolar

def reflog_recovery(tmp: Path) -> None:
    c = "git-reflog-recovery"
    r = new_repo(tmp)
    commit(r, "app.txt", "1\n", "Giris sayfasi")
    commit(r, "app.txt", "2\n", "Odeme formu")
    lost = commit(r, "app.txt", "3\n", "Odeme dogrulama")
    git(r, "reset", "-q", "--hard", "HEAD~2")
    check(c, "reset --hard HEAD~2 sonrası commit git log'da görünmez", lost[:7] not in git(r, "log", "--oneline"))
    reflog = git(r, "reflog")
    check(c, "reflog 'reset: moving to HEAD~2' ve kayıp commiti gösterir",
          "reset: moving to HEAD~2" in reflog and lost[:7] in reflog, reflog.splitlines()[0])
    git(r, "branch", "kurtarma", lost)
    check(c, "git branch kurtarma <hash> kayıp commiti dala bağlar", git(r, "rev-parse", "kurtarma").strip() == lost)
    (r / "yarim.txt").write_text("commitlenmemis", encoding="utf-8")
    (r / "app.txt").write_text("degisti\n", encoding="utf-8")
    out = git(r, "reset", "--hard", lost)
    check(c, "reset --hard commitlenmemiş değişikliği (izlenen dosya) kalıcı olarak siler",
          (r / "app.txt").read_text() == "3\n", out.strip())
    check(c, "reset --hard izlenmeyen dosyaya dokunmaz (bilgi)", (r / "yarim.txt").exists())


def reset_modes(tmp: Path) -> None:
    c = "git-reset-modes"
    r = new_repo(tmp)
    commit(r, "app.py", "a\n", "ilk")
    target = commit(r, "app.py", "b\n", "ikinci")

    git(r, "reset", "-q", "--soft", "HEAD~1")
    st = git(r, "status", "--short")
    check(c, "--soft: değişiklik staging'de kalır ('M  app.py')", st.startswith("M  app.py"), st)
    git(r, "reset", "-q", "--hard", target)

    out = git(r, "reset", "HEAD~1")
    st = git(r, "status", "--short")
    check(c, "--mixed: 'Unstaged changes after reset' ve ' M app.py'",
          "Unstaged changes after reset" in out and st.startswith(" M app.py"), out + " | " + st)
    git(r, "reset", "-q", "--hard", target)

    git(r, "reset", "-q", "--hard", "HEAD~1")
    check(c, "--hard: çalışma dizini de geri döner, status temiz",
          (r / "app.py").read_text() == "a\n" and git(r, "status", "--short").strip() == "")
    commit(r, "app.py", "b\n", "ikinci")
    third = commit(r, "app.py", "c\n", "ucuncu")
    first = git(r, "rev-list", "--max-parents=0", "HEAD").strip()
    git(r, "reset", "-q", "--soft", "HEAD~1")
    git(r, "reset", "-q", "HEAD~1")
    check(c, "Ardışık reset'ler kümülatiftir: --soft HEAD~1 + --mixed HEAD~1 iki commit geri gider "
             "(klipte her mod ayrı alternatif olarak gösterilmeli)",
          head(r) == first and head(r) != third)


def undo_commit(tmp: Path) -> None:
    c = "git-undo-commit"
    r = new_repo(tmp)
    commit(r, "vergi.py", "ORAN=1\n", "Sepet")
    bad = commit(r, "vergi.py", "ORAN=2\n", "Vergi hesabi degisti")
    out = git(r, "revert", "--no-edit", bad)
    check(c, "git revert --no-edit <hash>: 'Revert \"...\"' commiti oluşturur, geçmiş korunur",
          'Revert "Vergi hesabi degisti"' in out and bad in git(r, "log", "--format=%H"), out.splitlines()[0])
    check(c, "revert sonrası dosya eski hâline döner", (r / "vergi.py").read_text() == "ORAN=1\n")
    out = git(r, "revert", "--no-edit", head(r))
    check(c, "Revert commiti revert edilerek değişiklik geri getirilebilir", (r / "vergi.py").read_text() == "ORAN=2\n")
    git(r, "reset", "-q", "--soft", "HEAD~1")
    check(c, "reset --soft HEAD~1: değişiklik staging'de korunur", git(r, "status", "--short").startswith("M "))
    git(r, "commit", "-q", "-m", "yanlis mesaj")
    git(r, "commit", "-q", "--amend", "-m", "Vergi hesabi duzeltildi")
    check(c, "commit --amend son commit mesajını değiştirir", git(r, "log", "-1", "--format=%s").strip() == "Vergi hesabi duzeltildi")
    # merge commit revert'ü -m gerektirir
    git(r, "switch", "-q", "-c", "yan")
    commit(r, "yan.txt", "x\n", "yan")
    git(r, "switch", "-q", "main")
    git(r, "merge", "-q", "--no-ff", "--no-edit", "yan")
    out = git(r, "revert", "--no-edit", "HEAD", ok=False)
    check(c, "Merge commitini -m olmadan revert etmek hata verir", "is a merge but no -m option" in out, out)
    out = git(r, "revert", "--no-edit", "-m", "1", "HEAD")
    check(c, "git revert -m 1 <merge> çalışır", "Revert" in out)


def detached_head(tmp: Path) -> None:
    c = "git-detached-head"
    r = new_repo(tmp)
    old = commit(r, "a.txt", "v1.2\n", "v1.2")
    commit(r, "a.txt", "v1.3\n", "v1.3")
    out = git(r, "checkout", old[:7])
    check(c, "Hash'e checkout 'detached HEAD' uyarısı verir", "detached HEAD" in out, out.splitlines()[0])
    (r / "a.txt").write_text("hotfix\n", encoding="utf-8")
    out = git(r, "commit", "-am", "Hizli duzeltme")
    fix = head(r)
    check(c, "Detached iken commit '[detached HEAD <hash>]' olarak yazılır", out.startswith("[detached HEAD"), out.splitlines()[0])
    out = git(r, "switch", "-c", "hizli-duzeltme")
    check(c, "git switch -c <dal> commiti yeni dala bağlar", git(r, "rev-parse", "hizli-duzeltme").strip() == fix, out.strip())
    git(r, "switch", "-q", "main")
    git(r, "branch", "-D", "-q", "hizli-duzeltme")
    git(r, "branch", "hizli-duzeltme", fix)
    check(c, "Dal değiştirdikten sonra git branch <dal> <hash> ile kurtarılır", git(r, "rev-parse", "hizli-duzeltme").strip() == fix)
    out = git(r, "switch", "-")
    check(c, "git switch - önceki konuma döner", "Switched to branch 'hizli-duzeltme'" in out or "HEAD" in out, out.strip())


def merge_conflict(tmp: Path) -> None:
    c = "git-merge-conflict"
    r = new_repo(tmp)
    commit(r, "src/odeme.py", "KDV_ORANI = 0.10\n", "baz")
    git(r, "switch", "-q", "-c", "feature/odeme")
    commit(r, "src/odeme.py", "KDV_ORANI = 0.20\n", "feature")
    git(r, "switch", "-q", "main")
    before = commit(r, "src/odeme.py", "KDV_ORANI = 0.18\n", "main")
    out = git(r, "merge", "feature/odeme", ok=False)
    check(c, "Aynı satır çakışması 'CONFLICT (content)' verir", "CONFLICT (content): Merge conflict in src/odeme.py" in out, out)
    check(c, "git status --short 'UU' gösterir", git(r, "status", "--short").startswith("UU src/odeme.py"))
    text = (r / "src/odeme.py").read_text()
    check(c, "İşaretler: üstte HEAD (mevcut dal), altta gelen dal",
          text.index("<<<<<<< HEAD") < text.index("0.18") < text.index("=======") < text.index("0.20") < text.index(">>>>>>> feature/odeme"))
    git(r, "merge", "--abort")
    check(c, "git merge --abort birleştirme öncesine döner (committen ÖNCE)", head(r) == before and git(r, "status", "--short").strip() == "")
    git(r, "merge", "feature/odeme", ok=False)
    (r / "src/odeme.py").write_text("KDV_ORANI = 0.20\n", encoding="utf-8")
    git(r, "add", "src/odeme.py")
    out = git(r, "commit", "--no-edit")
    parents = git(r, "log", "-1", "--format=%P").split()
    check(c, "Çözüm + add + commit --no-edit iki ebeveynli merge commiti oluşturur", len(parents) == 2, out.splitlines()[0])
    out = git(r, "merge", "--abort", ok=False)
    check(c, "Merge commitlendikten sonra --abort artık çalışmaz", "There is no merge to abort" in out or "MERGE_HEAD missing" in out, out)


def stash_recovery(tmp: Path) -> None:
    c = "git-stash-recovery"
    r = new_repo(tmp)
    commit(r, "f.txt", "a\n", "ilk")
    (r / "f.txt").write_text("yarim is\n", encoding="utf-8")
    git(r, "stash", "push", "-q", "-m", "odeme formu")
    (r / "yeni.txt").write_text("izlenmeyen\n", encoding="utf-8")
    git(r, "stash", "push", "-q")
    check(c, "Takip edilmeyen dosya -u olmadan stash'lenmez", (r / "yeni.txt").exists())
    git(r, "stash", "apply", "-q", "stash@{0}")
    check(c, "apply sonrası stash listede kalır", "stash@{0}" in git(r, "stash", "list"))
    git(r, "checkout", "-q", "--", "f.txt")
    out = git(r, "stash", "drop")
    sha = out.strip().rsplit("(", 1)[-1].rstrip(")")
    check(c, "drop çıktısı 'Dropped refs/stash@{0} (<hash>)' biçimindedir", out.startswith("Dropped refs/stash@{0} ("), out.strip())
    check(c, "Düşürülen stash listede yok", git(r, "stash", "list").strip() == "")
    fsck = git(r, "fsck", "--no-reflog")
    check(c, "git fsck --no-reflog düşürülen stash'i 'dangling commit' olarak bulur", f"dangling commit {sha}" in fsck, fsck.strip())
    git(r, "stash", "apply", sha[:7])
    check(c, "git stash apply <hash> düşürülen stash'i geri uygular", (r / "f.txt").read_text() == "yarim is\n")


def branch_recovery(tmp: Path) -> None:
    c = "git-branch-recovery"
    r = new_repo(tmp)
    commit(r, "a.txt", "a\n", "baz")
    git(r, "switch", "-q", "-c", "ozellik/rapor")
    tip = commit(r, "rapor.txt", "pdf\n", "Rapor PDF ciktisi")
    git(r, "switch", "-q", "main")
    out = git(r, "branch", "-d", "ozellik/rapor", ok=False)
    check(c, "-d birleştirilmemiş dalı silmeyi reddeder", "not fully merged" in out, out.strip())
    out = git(r, "branch", "-D", "ozellik/rapor")
    check(c, "-D çıktısı 'Deleted branch ... (was <hash>).'", f"(was {tip[:7]})" in out, out.strip())
    if shutil.which("grep") and os.name != "nt":
        case_sensitive = sh(r, "git reflog | grep rapor")
        case_insensitive = sh(r, "git reflog | grep -i rapor")
        check(c, "'grep rapor' büyük harfli 'Rapor ...' commit satırını KAÇIRIR; 'grep -i' gerekir",
              "Rapor PDF" not in case_sensitive and "Rapor PDF" in case_insensitive, case_insensitive)
    else:
        check(c, "grep kontrolü (POSIX kabuk yok — atlandı)", True, "Windows: Git Bash içinde çalıştırın")
    git(r, "branch", "ozellik/rapor", tip)
    check(c, "git branch <dal> <hash> dalı geri getirir", git(r, "rev-parse", "ozellik/rapor").strip() == tip)


def wrong_branch(tmp: Path) -> None:
    c = "git-wrong-branch"
    remote = tmp / "remote.git"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(remote))
    r = new_repo(tmp)
    base = commit(r, "a.txt", "1.4\n", "Surum 1.4")
    git(r, "remote", "add", "origin", str(remote))
    git(r, "push", "-q", "-u", "origin", "main")
    commit(r, "profil.txt", "sayfa\n", "Profil sayfasi")
    tip = commit(r, "profil.txt", "foto\n", "Profil fotografi")
    git(r, "branch", "ozellik/profil")
    git(r, "reset", "-q", "--hard", "origin/main")
    check(c, "main uzak sürüme döner", head(r) == base)
    check(c, "Commitler yeni dalda korunur", git(r, "rev-parse", "ozellik/profil").strip() == tip)
    (r / "a.txt").write_text("commitlenmemis\n", encoding="utf-8")
    git(r, "stash", "-q")
    git(r, "switch", "-q", "ozellik/profil")
    git(r, "stash", "pop", "-q")
    check(c, "stash → switch → stash pop commitlenmemiş değişikliği taşır", (r / "a.txt").read_text() == "commitlenmemis\n")


def force_push(tmp: Path) -> None:
    c = "git-force-push"
    remote = tmp / "remote.git"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(remote))
    burak = new_repo(tmp, "burak")
    commit(burak, "api.py", "v1\n", "API v1")
    git(burak, "remote", "add", "origin", str(remote))
    git(burak, "push", "-q", "-u", "origin", "main")
    git(tmp, "clone", "-q", str(remote), "ekip")
    ekip = tmp / "ekip"
    team = commit(ekip, "hata.py", "kod\n", "Ekip: hata kodlari")
    git(ekip, "push", "-q")
    git(burak, "commit", "-q", "--amend", "-m", "API v1 (yeniden yazildi)")
    out = git(burak, "push", ok=False)
    check(c, "Yeniden yazılmış dal normal push'ta reddedilir", "rejected" in out, out)
    out = git(burak, "push", "--force-with-lease", ok=False)
    check(c, "--force-with-lease, uzak dal son fetch'ten sonra değiştiyse '(stale info)' ile reddeder", "stale info" in out, out)
    git(burak, "fetch", "-q", "origin")
    lease_without_includes = subprocess.run(["git", "push", "--dry-run", "--force-with-lease"], cwd=burak, env=ENV,
                                            capture_output=True, text=True)
    check(c, "UYARI doğrulandı: incelemeden fetch edip --force-with-lease yapmak ekibin commitini EZERDİ",
          lease_without_includes.returncode == 0 and "forced update" in lease_without_includes.stderr,
          lease_without_includes.stderr)
    out = git(burak, "push", "--force-with-lease", "--force-if-includes", ok=False)
    check(c, "--force-if-includes bu durumu yakalar ve reddeder", "rejected" in out, out)
    git(burak, "rebase", "-q", "origin/main")
    out = git(burak, "push", "--force-with-lease", "--force-if-includes", ok=False)
    remote_log = git(remote, "log", "--format=%H", "main")
    check(c, "Rebase sonrası güvenli push başarılı ve ekibin commiti korunur", team in remote_log, out)
    careless = new_repo(tmp, "dikkatsiz")
    commit(careless, "x.txt", "x\n", "eski yerel kopya")
    git(careless, "remote", "add", "origin", str(remote))
    git(careless, "push", "-q", "--force", "origin", "HEAD:main")
    check(c, "Düz --force, uzak daldaki ekip commitini daldan siler (veri kaybı)",
          team not in git(remote, "log", "--format=%H", "main"), "uzak main artık yalnızca dikkatsiz kopyanın commitini içeriyor")
    git(ekip, "push", "-q", "--force", "origin", f"{team}:main")
    check(c, "Ezilen commit, onu hâlâ içeren bir klondan geri push edilerek kurtarılabilir",
          team in git(remote, "log", "--format=%H", "main"))


def secret_leak(tmp: Path) -> None:
    c = "git-secret-leak"
    remote = tmp / "remote.git"
    git(tmp, "init", "-q", "--bare", "-b", "main", str(remote))
    r = new_repo(tmp)
    commit(r, "app.py", "print(1)\n", "ilk")
    commit(r, ".env", "API_KEY=ornek-deger-gercek-degil\n", "env eklendi")
    git(r, "tag", "v1")
    git(r, "remote", "add", "origin", str(remote))
    git(r, "push", "-q", "-u", "origin", "main", "--tags")
    out = git(r, "rm", "--cached", ".env")
    check(c, "git rm --cached .env çıktısı \"rm '.env'\" ve dosya diskte kalır", "rm '.env'" in out and (r / ".env").exists(), out.strip())
    (r / ".gitignore").write_text(".env\n", encoding="utf-8")
    git(r, "add", ".gitignore")
    git(r, "commit", "-q", "-m", "env takipten cikarildi")
    check(c, "rm --cached geçmişi temizlemez: eski committe .env hâlâ var", "API_KEY" in git(r, "show", "HEAD~1:.env"))
    if not shutil.which("git-filter-repo"):
        check(c, "git filter-repo (kurulu değil — atlandı)", True, "pip install git-filter-repo ile doğrulanabilir")
        return
    out = git(r, "filter-repo", "--force", "--path", ".env", "--invert-paths")
    all_files = git(r, "log", "--all", "--name-only", "--format=")
    check(c, "filter-repo .env'i tüm geçmişten (etiketler dahil) kaldırır", ".env\n" not in all_files + "\n" and ".env" not in all_files.split())
    check(c, "filter-repo 'origin' remote'unu kaldırır (yeniden eklenmeli)", "origin" not in git(r, "remote"))
    git(r, "remote", "add", "origin", str(remote))
    git(r, "push", "-q", "--force", "--all", "origin")
    tags_before = git(remote, "show", "v1:.env", ok=False)
    check(c, "Yalnızca '--all' etiketleri güncellemez; '--tags' de force push edilmeli",
          "API_KEY" in tags_before, "v1 etiketi uzakta hâlâ .env içeriyor")
    git(r, "push", "-q", "--force", "--tags", "origin")
    check(c, "git push --force --tags sonrası uzak etikette .env kalmaz", "API_KEY" not in git(remote, "show", "v1:.env", ok=False))


def cherry_pick(tmp: Path) -> None:
    c = "git-cherry-pick"
    r = new_repo(tmp)
    commit(r, "src/oturum.py", "SURE = 10\n", "baz")
    git(r, "switch", "-q", "-c", "hotfix")
    fix = commit(r, "src/oturum.py", "SURE = 30\n", "Oturum suresi duzeltildi")
    git(r, "switch", "-q", "main")
    before = commit(r, "src/oturum.py", "SURE = 15\n", "main degisikligi")
    out = git(r, "cherry-pick", fix[:7], ok=False)
    check(c, "Çakışmada 'could not apply <hash>...' hatası", f"could not apply {fix[:7]}" in out, out.splitlines()[0])
    st = git(r, "status")
    check(c, "git status 'You are currently cherry-picking commit' gösterir", "You are currently cherry-picking commit" in st)
    git(r, "cherry-pick", "--abort")
    check(c, "git cherry-pick --abort işlem öncesine döner", head(r) == before and git(r, "status", "--short").strip() == "")
    git(r, "cherry-pick", fix[:7], ok=False)
    (r / "src/oturum.py").write_text("SURE = 30\n", encoding="utf-8")
    git(r, "add", "src/oturum.py")
    git(r, "cherry-pick", "--continue")
    new = head(r)
    check(c, "Cherry-pick yeni hash'li kopya üretir", new != fix and git(r, "log", "-1", "--format=%s").strip() == "Oturum suresi duzeltildi")
    git(r, "reset", "-q", "--hard", "HEAD~1")
    check(c, "Push edilmemiş cherry-pick reset --hard HEAD~1 ile geri alınır", head(r) == before)
    git(r, "switch", "-q", "-c", "temiz", fix + "~1")
    git(r, "cherry-pick", "-x", fix[:7])
    check(c, "-x seçeneği mesaja '(cherry picked from commit <hash>)' ekler",
          f"cherry picked from commit {fix}" in git(r, "log", "-1", "--format=%B"))


def rebase_recovery(tmp: Path) -> None:
    c = "git-rebase-recovery"
    r = new_repo(tmp)
    commit(r, "src/api.py", "V = 1\n", "baz")
    git(r, "switch", "-q", "-c", "ozellik/api")
    original = commit(r, "src/api.py", "V = 2\n", "API surumu")
    git(r, "switch", "-q", "main")
    commit(r, "src/api.py", "V = 3\n", "main")
    git(r, "switch", "-q", "ozellik/api")
    out = git(r, "rebase", "main", ok=False)
    check(c, "Rebase çakışması 'CONFLICT' ve 'could not apply' verir", "CONFLICT" in out and "could not apply" in out, out)
    git(r, "rebase", "--abort")
    check(c, "git rebase --abort dalı rebase öncesine döndürür", head(r) == original and git(r, "branch", "--show-current").strip() == "ozellik/api")
    git(r, "rebase", "main", ok=False)
    out = git(r, "rebase", "--skip")
    check(c, "git rebase --skip çakışan commiti atlar (değişikliği kaybettirir!)", "V = 3" in (r / "src/api.py").read_text())
    git(r, "reset", "-q", "--hard", original)
    git(r, "rebase", "main", ok=False)
    (r / "src/api.py").write_text("V = 2\n", encoding="utf-8")
    git(r, "add", "src/api.py")
    git(r, "rebase", "--continue")
    reflog = git(r, "reflog", "-4").splitlines()
    idx = next((i for i, line in enumerate(reflog) if "rebase (start)" in line), None)
    check(c, "Tek commitlik rebase'te reflog sırası: finish, pick/continue, start, önceki commit",
          idx == 2 and "rebase (finish)" in reflog[0], " / ".join(reflog))
    out = git(r, "reset", "--hard", "HEAD@{3}")
    check(c, "git reset --hard HEAD@{3} rebase öncesi commite döner", head(r) == original, out.strip())
    git(r, "rebase", "main", ok=False)
    (r / "src/api.py").write_text("V = 2\n", encoding="utf-8")
    git(r, "add", "src/api.py")
    git(r, "rebase", "--continue")
    orig_after_rebase = git(r, "rev-parse", "ORIG_HEAD").strip()
    git(r, "reset", "-q", "--hard", "HEAD")
    check(c, "ORIG_HEAD rebase sonrası eski uca işaret eder; sonraki bir reset onu değiştirir (reflog daha güvenilir)",
          orig_after_rebase == original and git(r, "rev-parse", "ORIG_HEAD").strip() != original)


SCENARIOS = [reflog_recovery, reset_modes, undo_commit, detached_head, merge_conflict, stash_recovery,
             branch_recovery, wrong_branch, force_push, secret_leak, cherry_pick, rebase_recovery]


def render() -> str:
    version = subprocess.run(["git", "--version"], capture_output=True, text=True).stdout.strip()
    passed = sum(r["passed"] for r in RESULTS)
    lines = [
        "# Git Komut Doğrulaması",
        "",
        f"> `python3 tools/verify_git_scenarios.py --write docs/git_command_audit.md` ile otomatik üretilir · {version} · "
        f"git-filter-repo: {'var' if shutil.which('git-filter-repo') else 'yok (ilgili kontrol atlandı)'}",
        "",
        f"Her klipteki komutlar geçici depolarda gerçekten çalıştırıldı. **{passed} / {len(RESULTS)}** iddia doğrulandı.",
        "",
        "| Klip | İddia | Sonuç | Kanıt (kısaltılmış) |",
        "|---|---|---|---|",
    ]
    for r in RESULTS:
        evidence = r["evidence"].replace("|", "\\|")
        lines.append(f"| `{r['clip']}` | {r['claim']} | {'✅' if r['passed'] else '❌'} | {evidence} |")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", type=Path)
    args = parser.parse_args()
    if not shutil.which("git"):
        print("git bulunamadı", file=sys.stderr)
        return 2
    ensure_utf8()
    _EMPTY_CONFIG.write_text("", encoding="utf-8")
    for scenario in SCENARIOS:
        with tempfile.TemporaryDirectory(prefix="gas-") as tmp:
            try:
                scenario(Path(tmp))
            except Exception as exc:  # senaryo çökerse rapora yaz, devam et
                check(scenario.__name__, "senaryo hatasız tamamlandı", False, str(exc))
    for r in RESULTS:
        print(f"{'✅' if r['passed'] else '❌'} {r['clip']}: {r['claim']}" + ("" if r["passed"] else f"  [{r['evidence']}]"))
    failed = [r for r in RESULTS if not r["passed"]]
    print(f"\n{len(RESULTS) - len(failed)} / {len(RESULTS)} iddia doğrulandı")
    if args.write:
        args.write.write_text(render(), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
