"""Catalog loader and strict clip_id validation guard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import BASE_DIR

CATALOG_PATH = BASE_DIR / "clips" / "catalog.json"
FALLBACK_CLIP_ID = "FALLBACK_01"
WAIT_CLIP_ID = "WAIT_LOOP_01"


class Catalog:
    """In-memory validated representation of the Git Acil Servis clip archive."""

    def __init__(self, path: Path = CATALOG_PATH) -> None:
        if not path.is_file():
            raise FileNotFoundError(f"Katalog dosyası bulunamadı: {path}")
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.domain: str = raw.get("domain", "Git Felaket Kurtarma Acil Servisi")
        self.wait_clip_id: str = raw.get("waitClipId", WAIT_CLIP_ID)
        self.fallback_clip_id: str = raw.get("fallbackClipId", FALLBACK_CLIP_ID)
        self.categories: list[dict[str, Any]] = raw.get("categories", [])
        self.clips: list[dict[str, Any]] = raw.get("clips", [])
        self.clips_by_id: dict[str, dict[str, Any]] = {c["id"]: c for c in self.clips}

        if self.fallback_clip_id not in self.clips_by_id:
            raise ValueError(f"Fallback klibi katalogda yok: {self.fallback_clip_id}")

    def get(self, clip_id: str) -> dict[str, Any] | None:
        """Return a clip dictionary by ID if present."""
        return self.clips_by_id.get(clip_id)

    def routable_clips(self) -> list[dict[str, Any]]:
        """Return clips eligible for question routing (excludes wait loop & fallback)."""
        return [c for c in self.clips if c.get("routable", True)]

    def is_valid_routable_or_fallback(self, clip_id: str) -> bool:
        """Return True iff clip_id exists and is either routable or the fallback clip."""
        clip = self.clips_by_id.get(clip_id)
        if not clip:
            return False
        return bool(clip.get("routable", True)) or clip_id == self.fallback_clip_id

    def enforce_contract(
        self,
        clip_id: str,
        confidence: float,
        reason: str,
        latency_ms: float,
        route_stage: str,
        model: str,
    ) -> dict[str, Any]:
        """
        Enforce the strict JSON output contract from SPEC.md.
        Any unknown or non-routable clip_id is coerced to FALLBACK_01.
        """
        if not self.is_valid_routable_or_fallback(clip_id):
            clip_id = self.fallback_clip_id
            is_fallback = True
            confidence = 0.0
            reason = f"Katalog dışı veya geçersiz klip kimliği engellendi; güvenli fallback ({self.fallback_clip_id}) uygulandı."
        else:
            is_fallback = clip_id == self.fallback_clip_id

        clip = self.clips_by_id[clip_id]
        clamped_conf = round(max(0.0, min(1.0, float(confidence))), 3)
        clean_reason = (reason or "Katalog yönlendirmesi tamamlandı.").strip()

        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "confidence": clamped_conf,
            "reason": clean_reason,
            "fallback": is_fallback,
            "latency_ms": round(max(0.0, float(latency_ms)), 2),
            "route_stage": route_stage,
            "model": model,
        }


_DEFAULT_CATALOG: Catalog | None = None


def get_catalog() -> Catalog:
    """Return cached default Catalog instance."""
    global _DEFAULT_CATALOG
    if _DEFAULT_CATALOG is None:
        _DEFAULT_CATALOG = Catalog()
    return _DEFAULT_CATALOG

