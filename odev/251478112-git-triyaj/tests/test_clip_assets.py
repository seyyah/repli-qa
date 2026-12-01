from pathlib import Path

from src.catalog import ROOT, load_catalog, read_transcript

CAT = load_catalog()


def test_every_catalog_clip_has_assets():
    for clip in CAT.values():
        for rel in (clip.video, clip.transcript_path, clip.poster):
            assert (ROOT / rel).is_file(), rel


def test_transcripts_non_empty():
    for clip in CAT.values():
        assert len(read_transcript(clip).split()) >= 8, clip.id


def test_total_clip_size_under_15mb():
    total = sum(p.stat().st_size for p in (ROOT / "clips").iterdir() if p.is_file())
    assert total < 15 * 1024 * 1024


def test_no_orphan_clip_files():
    names = {Path(p).name for c in CAT.values() for p in (c.video, c.transcript_path, c.poster)}
    assert {p.name for p in (ROOT / "clips").iterdir()} <= names
