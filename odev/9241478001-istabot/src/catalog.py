"""Catalog loader, Turkish text normalizer, and environment helper."""

from __future__ import annotations

import json
import os
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "data" / "catalog.json"

_TR_FOLD = str.maketrans({
    "ç": "c",
    "ğ": "g",
    "ı": "i",
    "ö": "o",
    "ş": "s",
    "ü": "u",
})
_TOKEN_RE = re.compile(r"[a-z0-9]+")


def normalize_tr(text: str) -> str:
    """Fold Turkish characters into ASCII lowercase for deterministic matching."""
    if not text:
        return ""
    pre = text.replace("İ", "i").replace("I", "ı").lower()
    stripped = "".join(
        ch for ch in unicodedata.normalize("NFD", pre)
        if unicodedata.category(ch) != "Mn"
    )
    return stripped.translate(_TR_FOLD)


def tokenize_tr(text: str) -> list[str]:
    """Tokenize normalized Turkish text into alphanumeric words."""
    return _TOKEN_RE.findall(normalize_tr(text))


def load_dotenv_local(env_path: Path | None = None) -> dict[str, str]:
    """Read key=value pairs from .env if present without overriding real env vars."""
    path = env_path or (BASE_DIR / ".env")
    loaded: dict[str, str] = {}
    if not path.is_file():
        return loaded
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        loaded[key] = val
        os.environ.setdefault(key, val)
    return loaded


@dataclass(frozen=True)
class Catalog:
    """Immutable view of the Akademi-Lab 105-clip archive."""

    wait_clip_id: str
    categories: dict[str, dict]
    clips: dict[str, dict]
    clip_list: list[dict]

    @property
    def valid_ids(self) -> set[str]:
        return set(self.clips.keys())

    def get_clip(self, clip_id: str) -> dict | None:
        return self.clips.get(clip_id)


def load_catalog(path: Path | None = None) -> Catalog:
    """Load data/catalog.json into a Catalog object."""
    target = path or CATALOG_PATH
    raw = json.loads(target.read_text(encoding="utf-8"))
    categories = {c["id"]: c for c in raw["categories"]}
    clips = {c["id"]: c for c in raw["clips"]}
    return Catalog(
        wait_clip_id=raw["waitClipId"],
        categories=categories,
        clips=clips,
        clip_list=raw["clips"],
    )
