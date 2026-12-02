"""Katalog ve yönlendirme sözleşmesinin tek kaynağı."""
import json
import math
from pathlib import Path

from jsonschema import Draft202012Validator

ROOT = Path(__file__).resolve().parent
CATALOG = {clip["clip_id"]: clip for clip in json.loads(
    (ROOT / "clips.json").read_text(encoding="utf-8")
)}
WAITING_ID = "waiting-loop"
FALLBACK_ID = "git-fallback"
CLIPS = {key: clip for key, clip in CATALOG.items() if key != WAITING_ID}
RESPONSE_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["clip_id", "category", "confidence", "reason", "fallback"],
    "properties": {
        "clip_id": {"type": "string"},
        "category": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "reason": {"type": "string", "maxLength": 160, "pattern": r"\S"},
        "fallback": {"type": "boolean"},
    },
    "oneOf": [
        {"properties": {
            "clip_id": {"const": clip_id},
            "category": {"const": clip["category"]},
            "fallback": {"const": clip_id == FALLBACK_ID},
        }}
        for clip_id, clip in CLIPS.items()
    ],
}
VALIDATOR = Draft202012Validator(RESPONSE_SCHEMA)


def valid_response(data):
    if not isinstance(data, dict):
        return False
    score = data.get("confidence")
    return (
        type(score) in (int, float)
        and 0 <= score <= 1
        and math.isfinite(score)
        and VALIDATOR.is_valid(data)
    )


def strict_json(text):
    """Python'ın mükerrer anahtar ve JSON dışı sayı uzantılarını reddet."""
    def object_from_pairs(pairs):
        obj = dict(pairs)
        if len(obj) != len(pairs):
            raise ValueError("Mükerrer JSON alanı")
        return obj

    def reject_constant(value):
        raise ValueError("JSON dışı sabit: " + value)

    return json.loads(text, object_pairs_hook=object_from_pairs, parse_constant=reject_constant)
