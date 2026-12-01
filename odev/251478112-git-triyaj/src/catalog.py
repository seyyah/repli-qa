"""Clip catalog: single source of truth for clip ids, categories and keyword weights."""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "src" / "catalog.json"

ANSWER_CATEGORIES = (
    "geri-alma",
    "kurtarma",
    "dal",
    "birlestirme",
    "uzak",
    "guvenlik",
    "calisma-alani",
)
CATEGORIES = ANSWER_CATEGORIES + ("fallback", "loop")
KINDS = ("answer", "fallback", "loop")


@dataclass(frozen=True)
class Clip:
    id: str
    category: str
    kind: str
    title: str
    description: str
    keywords: dict[str, float] = field(default_factory=dict, hash=False, compare=False)

    @property
    def video(self) -> str:
        return f"clips/{self.id}.mp4"

    @property
    def transcript_path(self) -> str:
        return f"clips/{self.id}.txt"

    @property
    def poster(self) -> str:
        return f"clips/{self.id}.jpg"

    @property
    def is_fallback(self) -> bool:
        return self.kind == "fallback"


def load_catalog(path: Path = CATALOG_PATH) -> dict[str, Clip]:
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    catalog: dict[str, Clip] = {}
    for item in raw["clips"]:
        clip = Clip(
            id=item["id"],
            category=item["category"],
            kind=item["kind"],
            title=item["title"],
            description=item["description"],
            keywords={k: float(v) for k, v in item.get("keywords", {}).items()},
        )
        if clip.id in catalog:
            raise ValueError(f"duplicate clip id: {clip.id}")
        if clip.kind not in KINDS or clip.category not in CATEGORIES:
            raise ValueError(f"invalid kind/category for {clip.id}")
        catalog[clip.id] = clip
    return catalog


def answer_clips(catalog: dict[str, Clip]) -> list[Clip]:
    return [c for c in catalog.values() if c.kind == "answer"]


def routable_ids(catalog: dict[str, Clip]) -> set[str]:
    """Ids the router is allowed to return (answers + fallbacks, never the loop)."""
    return {c.id for c in catalog.values() if c.kind != "loop"}


def read_transcript(clip: Clip, root: Path = ROOT) -> str:
    path = root / clip.transcript_path
    return path.read_text(encoding="utf-8").strip() if path.exists() else ""
