"""Minimal .env okuyucu (bağımlılıksız). Gerçek anahtarlar yalnızca ortamdan/.env'den gelir."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path | None = None) -> None:
    path = path or ROOT / ".env"
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def setting(name: str, default: str = "") -> str:
    return os.environ.get(name, default)
