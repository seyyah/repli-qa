"""JSON çıktı sözleşmesi, katalog yükleme ve doğrulama."""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass
from pathlib import Path

CONTRACT_FIELDS = ("clip_id", "category", "confidence", "reason", "fallback")
MAX_REASON_CHARS = 300
CATALOG_PATH = Path(__file__).resolve().parent / "catalog.json"
_CONTROL_CHARS = re.compile(r"[\x00-\x1f\x7f]")


class ContractError(ValueError):
    """Karar sözleşmeye uymuyor."""


@dataclass(frozen=True)
class Catalog:
    clips: dict          # clip_id -> klip sözlüğü
    categories: dict     # kategori -> Türkçe etiket
    fallback_clip_id: str
    wait_loop: dict

    @classmethod
    def load(cls, path: Path = CATALOG_PATH) -> "Catalog":
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        clips = {clip["id"]: clip for clip in data["clips"]}
        if len(clips) != len(data["clips"]):
            raise ValueError("Katalogda tekrarlanan clip_id var.")
        catalog = cls(clips, data["categories"], data["fallback_clip_id"], data["wait_loop"])
        for clip in clips.values():
            if clip["category"] not in catalog.categories:
                raise ValueError(f"Geçersiz kategori: {clip['id']} -> {clip['category']}")
        if catalog.fallback_clip_id not in clips:
            raise ValueError("fallback_clip_id katalogda yok.")
        return catalog

    def category_of(self, clip_id: str) -> str:
        return self.clips[clip_id]["category"]


def clean_reason(text: object, limit: int = MAX_REASON_CHARS) -> str:
    """Kontrol karakterlerini temizler ve uzunluğu sınırlar."""
    text = _CONTROL_CHARS.sub(" ", str(text)).strip()
    return text[: limit - 1] + "…" if len(text) > limit else text


def validate_decision(decision: object, catalog: Catalog) -> dict:
    """Kararı sözleşmeye göre doğrular; geçerliyse aynısını döndürür, değilse ContractError."""
    if not isinstance(decision, dict):
        raise ContractError("Karar bir JSON nesnesi olmalı.")
    keys = set(decision)
    if keys != set(CONTRACT_FIELDS):
        missing = sorted(set(CONTRACT_FIELDS) - keys)
        extra = sorted(keys - set(CONTRACT_FIELDS))
        raise ContractError(f"Alan uyuşmazlığı (eksik={missing}, fazla={extra}).")

    clip_id = decision["clip_id"]
    if not isinstance(clip_id, str) or clip_id not in catalog.clips:
        raise ContractError(f"Katalogda olmayan clip_id: {clip_id!r}")

    category = decision["category"]
    if category not in catalog.categories:
        raise ContractError(f"Geçersiz kategori: {category!r}")
    if category != catalog.category_of(clip_id):
        raise ContractError(f"Kategori klip ile uyuşmuyor: {clip_id} -> {category}")

    confidence = decision["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ContractError("confidence sayı olmalı.")
    if math.isnan(confidence) or not 0.0 <= confidence <= 1.0:
        raise ContractError(f"confidence [0, 1] aralığında olmalı: {confidence}")

    reason = decision["reason"]
    if not isinstance(reason, str) or not reason.strip():
        raise ContractError("reason boş olmayan bir metin olmalı.")
    if len(reason) > MAX_REASON_CHARS or _CONTROL_CHARS.search(reason):
        raise ContractError("reason çok uzun veya kontrol karakteri içeriyor.")

    fallback = decision["fallback"]
    if not isinstance(fallback, bool):
        raise ContractError("fallback boolean olmalı.")
    if fallback != (clip_id == catalog.fallback_clip_id):
        raise ContractError("fallback bayrağı ile clip_id tutarsız.")
    return decision


def make_decision(catalog: Catalog, clip_id: str, confidence: float, reason: str) -> dict:
    """Katalogdan kategori türeterek sözleşmeye uygun karar üretir."""
    return {
        "clip_id": clip_id,
        "category": catalog.category_of(clip_id),
        "confidence": round(float(confidence), 2),
        "reason": clean_reason(reason),
        "fallback": clip_id == catalog.fallback_clip_id,
    }


def make_fallback(catalog: Catalog, reason: str, confidence: float = 0.5) -> dict:
    return make_decision(catalog, catalog.fallback_clip_id, confidence, reason)
