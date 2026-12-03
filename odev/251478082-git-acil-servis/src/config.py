"""Basit .env yükleyici ve platformlar arası konsol ayarı (harici bağımlılık olmadan)."""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def load_env(path: Path = PROJECT_ROOT / ".env") -> None:
    """KEY=VALUE satırlarını okur; zaten tanımlı ortam değişkenlerinin üzerine yazmaz.

    utf-8-sig: Windows Not Defteri'nin eklediği BOM ilk anahtarın adını bozmasın.
    """
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def ensure_utf8_stdio() -> None:
    """Türkçe karakter ve ✅ gibi simgeler Windows'ta çıktı dosyaya/boruya yönlendirildiğinde
    (cp1254/cp1252) UnicodeEncodeError vermesin."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except (ValueError, OSError):
                pass
