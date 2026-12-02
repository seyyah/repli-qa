import struct

import pytest
from fastapi.testclient import TestClient

from app import app
from schemas import CATALOG, FALLBACK_ID, ROOT, WAITING_ID


@pytest.mark.parametrize("clip_id", CATALOG)
def test_clip_assets_and_transcript(clip_id):
    clip = CATALOG[clip_id]
    media = (ROOT / clip["media_path"].lstrip("/")).read_bytes()
    box_length, box_type = struct.unpack(">I4s", media[:8])
    assert 8 <= box_length < len(media) and box_type == b"ftyp"
    assert b"moov" in media and b"mdat" in media and b"avc1" in media
    assert bool(b"mp4a" in media) == (clip_id != WAITING_ID)
    duration = clip["duration"]
    assert 10 <= duration <= 30 if clip_id != WAITING_ID else 0 < duration < 10
    captions = (ROOT / clip["captions_path"].lstrip("/")).read_text(encoding="utf-8")
    assert captions.startswith("WEBVTT\n") and " --> " in captions
    assert clip["transcript"] == " ".join(clip["segments"])
    assert all(segment in captions for segment in clip["segments"])
    poster = (ROOT / clip["poster_path"].lstrip("/")).read_bytes()
    assert poster[:4] == b"RIFF" and poster[8:12] == b"WEBP"


def test_catalog_and_media_range(monkeypatch):
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        entries = client.get("/api/catalog").json()
        assert {item["clip_id"] for item in entries} == set(CATALOG)
        assert len(CATALOG.keys() - {FALLBACK_ID, WAITING_ID}) == 12
        url = CATALOG[WAITING_ID]["media_path"]
        response = client.get(url, headers={"Range": "bytes=0-31"})
        assert response.status_code == 206
        assert response.headers["content-range"].startswith("bytes 0-31/")
        assert len(response.content) == 32
