#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Katalog yükleyici — `catalog/clips.json` tek doğruluk kaynağıdır (single source of truth)."""

import json
from pathlib import Path

CATALOG_PATH = Path(__file__).resolve().parent.parent / "catalog" / "clips.json"
_RAW = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

PERSONA: str = _RAW["persona"]
LOOP: dict = _RAW["loop"]
FALLBACK_ID: str = _RAW["fallback_clip_id"]
BLOCKED_PATTERNS: list[str] = [p.lower() for p in _RAW["blocked_patterns"]]
CLIPS: dict[str, dict] = {c["clip_id"]: c for c in _RAW["clips"]}
ALLOWED_IDS: set[str] = set(CLIPS.keys())
ALL_MEDIA_ITEMS: list[dict] = [LOOP] + _RAW["clips"]


def get_clip(clip_id: str) -> dict | None:
    return CLIPS.get(clip_id)


def as_dict() -> dict:
    """UI'nin /api/catalog uç noktası için ham katalog."""
    return _RAW
