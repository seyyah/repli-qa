# Klip Denetimi

> `python3 tools/audit_clips.py --write docs/clip_audit.md --playback docs/playback_check.json` ile otomatik üretilir.

Beklenen süre: eğitsel/fallback 30–75 sn, bekleme döngüsü 4–15 sn. İçerik benzersizliği: dosya SHA-256 ve orta kare (64×36 gri) özeti.

| Klip | Tür | Süre (sn) | KB | Video | Ses | Çözme | $ komut | Tarayıcı | Sonuç |
|---|---|---:|---:|---|---|---|---:|---|---|
| `git-reflog-recovery` | recovery | 55.1 | 393 | h264/yuv420p 1280x720 | yok | ok | 6 | ok | ✅ |
| `git-branch-recovery` | recovery | 46.0 | 253 | h264/yuv420p 1280x720 | yok | ok | 5 | ok | ✅ |
| `git-stash-recovery` | recovery | 45.4 | 256 | h264/yuv420p 1280x720 | yok | ok | 6 | ok | ✅ |
| `git-reset-modes` | undo | 61.9 | 385 | h264/yuv420p 1280x720 | yok | ok | 5 | ok | ✅ |
| `git-undo-commit` | undo | 47.9 | 270 | h264/yuv420p 1280x720 | yok | ok | 5 | ok | ✅ |
| `git-detached-head` | branching | 47.8 | 262 | h264/yuv420p 1280x720 | yok | ok | 4 | ok | ✅ |
| `git-wrong-branch` | branching | 52.5 | 287 | h264/yuv420p 1280x720 | yok | ok | 7 | ok | ✅ |
| `git-cherry-pick` | branching | 55.4 | 306 | h264/yuv420p 1280x720 | yok | ok | 7 | ok | ✅ |
| `git-merge-conflict` | conflict | 56.6 | 347 | h264/yuv420p 1280x720 | yok | ok | 6 | ok | ✅ |
| `git-rebase-recovery` | conflict | 49.0 | 300 | h264/yuv420p 1280x720 | yok | ok | 6 | ok | ✅ |
| `git-force-push` | remote | 58.0 | 332 | h264/yuv420p 1280x720 | yok | ok | 6 | ok | ✅ |
| `git-secret-leak` | security | 60.9 | 368 | h264/yuv420p 1280x720 | yok | ok | 7 | ok | ✅ |
| `git-triage-fallback` | fallback | 42.5 | 198 | h264/yuv420p 1280x720 | yok | ok | 4 | ok | ✅ |
| `wait-loop` | bekleme | 8.0 | 95 | h264/yuv420p 1280x720 | yok | ok | 0 | ok | ✅ |
Eğitsel klip: 12 · fallback: 1 · bekleme: 1 · sorunlu: 0
