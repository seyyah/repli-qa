"""Git Rescue video klip kataloğu — tek veri kaynağı (assets/manifest.json)."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = PROJECT_ROOT / "assets" / "manifest.json"


@lru_cache(maxsize=1)
def _load_manifest() -> List[Dict[str, Any]]:
    """Manifest dosyasını yükler, benzersiz ID kontrolü yapar ve yolları çözümler."""
    raw = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    clips = raw["clips"] if isinstance(raw, dict) else raw
    if not isinstance(clips, list):
        raise ValueError("manifest.json geçerli bir klip listesi içermelidir.")

    seen_ids: set[str] = set()
    resolved: List[Dict[str, Any]] = []
    for entry in clips:
        clip_id = str(entry.get("clip_id", "")).strip()
        if not clip_id:
            raise ValueError("Manifest kaydında boş clip_id bulunamaz.")
        if clip_id in seen_ids:
            raise ValueError(f"Tekrarlayan clip_id tespit edildi: {clip_id}")
        seen_ids.add(clip_id)

        item = dict(entry)
        for key in ("video_path", "transcript_path", "poster_path"):
            rel = str(item.get(key, ""))
            item[f"resolved_{key}"] = str((PROJECT_ROOT / rel).resolve())
        resolved.append(item)
    return resolved


def get_all_clips() -> List[Dict[str, Any]]:
    """Katalogdaki tüm kliplerin kopyasını döner."""
    return [dict(c) for c in _load_manifest()]


def get_clip_by_id(clip_id: str) -> Optional[Dict[str, Any]]:
    """Verilen clip_id ile eşleşen klibi döner; yoksa None döner."""
    if not isinstance(clip_id, str) or not clip_id.strip():
        return None
    for clip in _load_manifest():
        if clip["clip_id"] == clip_id:
            return dict(clip)
    return None


def is_valid_clip_id(clip_id: str) -> bool:
    """Verilen clip_id'nin manifestte tanımlı olup olmadığını kontrol eder."""
    return get_clip_by_id(clip_id) is not None


def get_fallback_clip() -> Dict[str, Any]:
    """Güvenli fallback klibini (FALLBACK_01) döner."""
    clip = get_clip_by_id("FALLBACK_01")
    if clip is None:
        raise KeyError("FALLBACK_01 manifest içinde tanımlı olmalıdır.")
    return clip


def get_clip_keywords() -> Dict[str, List[str]]:
    """Her clip_id için anahtar kelime listesini eşleyen sözlük döner."""
    return {c["clip_id"]: list(c.get("keywords", [])) for c in _load_manifest()}
