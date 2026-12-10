"""Catalog loader, YouTube embed builder, and strict clip_id validation guard."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import BASE_DIR

CATALOG_PATH = BASE_DIR / "clips" / "catalog.json"
FALLBACK_CLIP_ID = "FALLBACK_01"


def build_embed_url(video_id: str, start_s: int, end_s: int) -> str:
    """Build YouTube IFrame embed URL bounded to exact start/end timestamps."""
    return f"https://www.youtube.com/embed/{video_id}?start={int(start_s)}&end={int(end_s)}&autoplay=1&rel=0"


class Catalog:
    """In-memory validated representation of the Football Rules & Tactics YouTube catalog."""

    def __init__(self, path: Path = CATALOG_PATH) -> None:
        if not path.is_file():
            raise FileNotFoundError(f"Katalog dosyası bulunamadı: {path}")
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.domain: str = raw.get("domain", "Futbol Oyun Kuralları, Hakem Kararları ve Taktik Analiz Rehberi")
        self.fallback_clip_id: str = raw.get("fallbackClipId", FALLBACK_CLIP_ID)
        self.categories: list[dict[str, Any]] = raw.get("categories", [])
        self.clips: list[dict[str, Any]] = []
        self.clips_by_id: dict[str, dict[str, Any]] = {}

        for item in raw.get("clips", []):
            cid = item.get("clip_id") or item.get("id")
            if not cid:
                continue
            start_s = int(item["start_s"])
            end_s = int(item["end_s"])
            dur = end_s - start_s
            if not (10 <= dur <= 60):
                raise ValueError(f"Klip süresi 10-60 sn aralığında olmalı ({cid}: {dur}s)")
            enriched = {
                **item,
                "clip_id": cid,
                "embed_url": build_embed_url(item["video_id"], start_s, end_s),
            }
            self.clips.append(enriched)
            self.clips_by_id[cid] = enriched

        if self.fallback_clip_id not in self.clips_by_id:
            raise ValueError(f"Fallback klibi katalogda yok: {self.fallback_clip_id}")

    def get(self, clip_id: str) -> dict[str, Any] | None:
        """Return a clip dictionary by clip_id if present."""
        return self.clips_by_id.get(clip_id)

    def routable_clips(self) -> list[dict[str, Any]]:
        """Return clips eligible for question routing (excludes FALLBACK_01)."""
        return [c for c in self.clips if c.get("routable", True) and c["clip_id"] != self.fallback_clip_id]

    def valid_enum_ids(self) -> list[str]:
        """Return all valid clip_id values permitted by the decision enum."""
        return [c["clip_id"] for c in self.clips]

    def is_valid_routable_or_fallback(self, clip_id: str) -> bool:
        """Return True iff clip_id exists and is either routable or the fallback clip."""
        clip = self.clips_by_id.get(clip_id)
        if not clip:
            return False
        return bool(clip.get("routable", True)) or clip_id == self.fallback_clip_id

    def enforce_contract(
        self,
        *,
        clip_id: str,
        confidence: float,
        reason: str,
        layer: str,
        latency_ms: float,
        tokens_used: int = 0,
        cost_usd: float = 0.0,
        model: str = "jev-system1",
    ) -> dict[str, Any]:
        """
        Enforce the strict 'Decision, not Generate' JSON contract from SPEC.md.
        Any out-of-catalog clip_id is coerced to FALLBACK_01 with layer='fallback'.
        """
        if not self.is_valid_routable_or_fallback(clip_id):
            clip_id = self.fallback_clip_id
            layer = "fallback"
            confidence = 0.0
            reason = (
                f"Katalog dışı veya geçersiz clip_id engellendi; güvenli fallback ({self.fallback_clip_id}) uygulandı."
            )

        is_fallback = clip_id == self.fallback_clip_id
        if is_fallback:
            layer = "fallback"
        elif layer not in {"keyword", "llm", "fallback"}:
            layer = "keyword"

        clip = self.clips_by_id[clip_id]
        return {
            "clip_id": clip_id,
            "category": clip["category"],
            "title": clip["title"],
            "source_url": clip["source_url"],
            "embed_url": clip["embed_url"],
            "start_s": int(clip["start_s"]),
            "end_s": int(clip["end_s"]),
            "confidence": round(max(0.0, min(1.0, float(confidence))), 3),
            "reason": (reason or "Katalog seçimi tamamlandı.").strip(),
            "layer": layer,
            "fallback": is_fallback,
            "latency_ms": round(max(0.0, float(latency_ms)), 2),
            "tokens_used": max(0, int(tokens_used)),
            "cost_usd": round(max(0.0, float(cost_usd)), 6),
            "model": model,
        }


_DEFAULT_CATALOG: Catalog | None = None


def get_catalog() -> Catalog:
    """Return cached default Catalog instance."""
    global _DEFAULT_CATALOG
    if _DEFAULT_CATALOG is None:
        _DEFAULT_CATALOG = Catalog()
    return _DEFAULT_CATALOG
