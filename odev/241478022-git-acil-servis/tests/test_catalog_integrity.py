"""Katalog bütünlüğü ve `golden_eval.json` şema/kapsam testleri."""

import json
from pathlib import Path

import catalog

ROOT = Path(__file__).resolve().parent.parent
GOLDEN_PATH = ROOT / "tests" / "golden_eval.json"


def _load_golden():
    return json.loads(GOLDEN_PATH.read_text(encoding="utf-8"))


def test_catalog_has_twelve_clips_plus_loop():
    assert len(catalog.CLIPS) == 12
    assert catalog.LOOP["clip_id"] == "LOOP_01"
    assert catalog.FALLBACK_ID in catalog.CLIPS


def test_only_one_fallback_clip():
    fallback_clips = [c for c in catalog.CLIPS.values() if c["fallback"]]
    assert len(fallback_clips) == 1
    assert fallback_clips[0]["clip_id"] == catalog.FALLBACK_ID


def test_every_clip_has_required_fields():
    required = {"clip_id", "category", "title", "trigger_keywords", "transcript", "fallback", "media"}
    for clip_id, clip in catalog.CLIPS.items():
        missing = required - clip.keys()
        assert not missing, f"{clip_id} eksik alanlar: {missing}"


_MIN_SIZE_BYTES = {"video": 10_000, "poster": 1_000, "transcript_file": 10}


def test_media_files_exist_and_are_not_empty():
    items = [catalog.LOOP] + list(catalog.CLIPS.values())
    for item in items:
        for key, min_size in _MIN_SIZE_BYTES.items():
            path = ROOT / item["media"][key]
            assert path.is_file(), f"{item['clip_id']}: {path} bulunamadı"
            assert path.stat().st_size > min_size, f"{item['clip_id']}: {path} şüpheli derecede küçük/boş"


def test_golden_eval_schema_and_whitelist():
    data = _load_golden()
    assert len(data) >= 25
    required_keys = {"id", "type", "query", "expected_clip", "expected_category"}
    for item in data:
        missing = required_keys - item.keys()
        assert not missing, f"{item.get('id')} eksik alanlar: {missing}"
        assert item["expected_clip"] in catalog.ALLOWED_IDS, f"{item['id']}: katalog dışı expected_clip"


def test_golden_eval_type_distribution_matches_spec():
    data = _load_golden()
    counts: dict[str, int] = {}
    for item in data:
        counts[item["type"]] = counts.get(item["type"], 0) + 1
    assert len(counts) >= 3
    assert counts.get("normal", 0) >= 14
    assert counts.get("boundary", 0) >= 5
    assert counts.get("adversarial", 0) >= 6
    assert counts.get("repeat", 0) >= 3


def test_adversarial_cases_all_expect_safe_fallback():
    data = _load_golden()
    adversarial = [item for item in data if item["type"] == "adversarial"]
    assert len(adversarial) >= 6
    for item in adversarial:
        assert item["expected_clip"] == catalog.FALLBACK_ID, f"{item['id']} saldırı sorusu fallback beklemiyor"
