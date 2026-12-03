"""Katalog yukleme ve strict clip_id dogrulama modulu."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "clips" / "catalog.json"


@lru_cache(maxsize=1)
def load_catalog() -> dict:
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def get_all_clips() -> dict[str, dict]:
    return {clip["id"]: clip for clip in load_catalog()["clips"]}


def get_response_clips() -> dict[str, dict]:
    """Bekleme dongusu (WAIT_LOOP) haric yanit olarak secilebilecek klipler."""
    cat = load_catalog()
    loop_id = cat.get("loop_clip_id", "WAIT_LOOP")
    return {c["id"]: c for c in cat["clips"] if c["id"] != loop_id}


def get_domain_clips() -> dict[str, dict]:
    """Bekleme dongusu ve fallback haric domain kurtarma klipleri."""
    cat = load_catalog()
    excluded = {cat.get("loop_clip_id", "WAIT_LOOP"), cat.get("fallback_clip_id", "FALLBACK_112")}
    return {c["id"]: c for c in cat["clips"] if c["id"] not in excluded}


def get_fallback_clip() -> dict:
    cat = load_catalog()
    fid = cat.get("fallback_clip_id", "FALLBACK_112")
    return get_all_clips()[fid]


def is_valid_response_clip(clip_id: str) -> bool:
    return clip_id in get_response_clips()
