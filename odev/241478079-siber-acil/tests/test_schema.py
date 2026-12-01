"""JSON sozlesmesi, katalog tutarliligi ve yerel medya dosyasi testleri."""

import json
import sys
from pathlib import Path

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bridge import CATALOG_PATH, PROJECT_ROOT, run_router_batch

CATALOG = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
CLIP_MAP = {c["clip_id"]: c for c in CATALOG["clips"]}


class RouterDecisionContract(BaseModel):
    model_config = ConfigDict(extra="forbid")

    clip_id: str
    category: str
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str = Field(min_length=1)
    fallback: bool

    @model_validator(mode="after")
    def validate_catalog_consistency(self):
        if self.clip_id not in CLIP_MAP:
            raise ValueError(f"Gecersiz clip_id: {self.clip_id}")
        expected_cat = CLIP_MAP[self.clip_id]["category"]
        if self.category != expected_cat:
            raise ValueError(f"Kategori uyusmazligi: {self.category} != {expected_cat}")
        if not self.reason.strip():
            raise ValueError("reason bos olamaz")
        if (self.clip_id == "fallback-001") != self.fallback:
            raise ValueError("fallback bayragi clip_id ile tutarsiz")
        return self


def test_schema_accepts_valid_contract():
    sample = {
        "clip_id": "ssh-001",
        "category": "ssh",
        "confidence": 0.92,
        "reason": "Soru SSH baglanti problemleriyle ilgili.",
        "fallback": False,
    }
    parsed = RouterDecisionContract.model_validate(sample)
    assert parsed.clip_id == "ssh-001"


def test_schema_rejects_extra_fields_and_unknown_clip_id():
    with pytest.raises(ValidationError):
        RouterDecisionContract.model_validate(
            {
                "clip_id": "ssh-001",
                "category": "ssh",
                "confidence": 0.9,
                "reason": "Tamam",
                "fallback": False,
                "extra_field": "yasak",
            }
        )

    with pytest.raises(ValidationError):
        RouterDecisionContract.model_validate(
            {
                "clip_id": "hayali-999",
                "category": "ssh",
                "confidence": 0.9,
                "reason": "Uydurma",
                "fallback": False,
            }
        )


def test_all_catalog_clips_and_waiting_loop_media_exist_and_valid():
    public_dir = PROJECT_ROOT / "public"
    assert len(CATALOG["clips"]) >= 13

    for clip in CATALOG["clips"]:
        webm = public_dir / clip["video"]
        wav = public_dir / clip["audio"]
        poster = public_dir / clip["poster"]
        txt = public_dir / clip["text_file"]
        assert webm.is_file() and webm.stat().st_size > 1000
        assert wav.is_file() and wav.stat().st_size > 1000
        assert poster.is_file() and poster.stat().st_size > 1000
        assert txt.is_file() and len(txt.read_text(encoding="utf-8").strip()) > 10
        assert webm.read_bytes()[:4] == b"\x1a\x45\xdf\xa3"
        assert wav.read_bytes()[:4] == b"RIFF"

    wait = CATALOG["waiting_loop"]
    assert (public_dir / wait["video"]).read_bytes()[:4] == b"\x1a\x45\xdf\xa3"
    assert (public_dir / wait["audio"]).read_bytes()[:4] == b"RIFF"
    assert (public_dir / wait["poster"]).is_file()


def test_golden_eval_outputs_conform_to_strict_schema():
    golden = json.loads((PROJECT_ROOT / "tests" / "golden_eval.json").read_text(encoding="utf-8"))
    assert len(golden) >= 25
    results = run_router_batch([{"id": g["id"], "query": g["question"]} for g in golden])
    assert len(results) == len(golden)
    for row in results:
        RouterDecisionContract.model_validate(row["decision"])
