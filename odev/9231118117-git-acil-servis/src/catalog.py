"""Git Acil Servisi'nin doğrulanmış, değişmez klip kataloğu."""

FALLBACK_ID = "GIT_SAFE_01"

CLIPS = {
    "GIT_REFLOG_01": {"category": "recovery", "title": "Kaybolan commit'i reflog ile bul", "keywords": ["reflog", "kaybolan commit", "commit kayboldu", "geri getir"]},
    "GIT_RESET_01": {"category": "recovery", "title": "Yanlış reset sonrası güvenli kurtarma", "keywords": ["reset", "hard", "reset hard"]},
    "GIT_REVERT_01": {"category": "undo", "title": "Paylaşılan commit'i revert et", "keywords": ["revert", "geri al", "paylasilan commit"]},
    "GIT_CONFLICT_01": {"category": "collaboration", "title": "Merge conflict çözüm sırası", "keywords": ["conflict", "çakışma", "cakis", "merge conflict"]},
    "GIT_STASH_01": {"category": "workflow", "title": "Yarım işi stash'e al", "keywords": ["stash", "yarım iş", "yarim is"]},
    "GIT_BRANCH_01": {"category": "workflow", "title": "Yanlış branch'ten çık", "keywords": ["yanlış branch", "yanlis branch", "branch değişt", "branch degist"]},
    "GIT_CHERRY_01": {"category": "workflow", "title": "Tek commit'i cherry-pick ile taşı", "keywords": ["cherry-pick", "cherry pick", "tek commit taşı", "tek commit tasi"]},
    "GIT_FORCE_01": {"category": "safety", "title": "Force push öncesi koruma", "keywords": ["force push", "force-push", "--force", "zorla push"]},
    "GIT_REMOTE_01": {"category": "remote", "title": "Remote URL ve origin sorunu", "keywords": ["remote", "origin", "url", "push reddedildi"]},
    "GIT_COMMIT_01": {"category": "workflow", "title": "Yanlış commit mesajını düzelt", "keywords": ["commit mesaj", "amend", "mesaj düzelt", "mesaj duzelt"]},
    "GIT_IGNORE_01": {"category": "hygiene", "title": "Gizli dosyayı .gitignore'a al", "keywords": ["gitignore", ".env", "gizli dosya", "secret"]},
    "GIT_LOG_01": {"category": "diagnosis", "title": "Geçmişi git log ile incele", "keywords": ["git log", "geçmiş", "gecmis", "history"]},
    FALLBACK_ID: {"category": "fallback", "title": "Önce dur, güvenliği kontrol et", "keywords": []},
}
