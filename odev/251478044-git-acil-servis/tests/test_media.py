"""Klip medyası testleri. Ağa çıkmaz; ffmpeg gerektirmez (ffprobe testleri yoksa atlanır)."""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "clips" / "catalog.json", encoding="utf-8") as _f:
    CLIPS = json.load(_f)["clips"]
IDS = [c["clip_id"] for c in CLIPS]
BY_ID = {c["clip_id"]: c for c in CLIPS}


@pytest.mark.parametrize("cid", IDS)
def test_media_dosyasi_var_ve_bos_degil(cid):
    path = ROOT / BY_ID[cid]["media"]
    assert path.is_file(), f"{path.name} yok (python tools/make_clips.py çalıştırın)"
    assert path.stat().st_size > 0


@pytest.mark.parametrize("cid", IDS)
def test_duration_s_yazilmis(cid):
    d = BY_ID[cid].get("duration_s")
    assert isinstance(d, (int, float)) and d > 0


@pytest.mark.parametrize("cid", IDS)
def test_screen_commands_transkriptte_birebir_gecer(cid):
    clip = BY_ID[cid]
    cmds = clip.get("screen_commands")
    assert isinstance(cmds, list)
    for cmd in cmds:
        assert isinstance(cmd, str) and cmd.strip()
        assert cmd in clip["transcript"], f"{cid}: uydurma komut {cmd!r}"


@pytest.mark.parametrize("cid", [i for i in IDS if i.startswith("GA")])
def test_icerik_kliplerinde_2_4_komut(cid):
    assert 2 <= len(BY_ID[cid]["screen_commands"]) <= 4


def test_pronunciation_gecerli_json():
    with open(ROOT / "tools" / "pronunciation.json", encoding="utf-8") as f:
        data = json.load(f)
    assert isinstance(data, dict) and data
    for k, v in data.items():
        assert isinstance(k, str) and k and isinstance(v, str)


sys.path.insert(0, str(ROOT / "tools"))
from pronunciation import apply_pronunciation, compile_pronunciation, load_pronunciation  # noqa: E402

# Sözlük tek geçişte uygulanır: bir kaydın çıktısında İngilizce kelime kalırsa bir daha çevrilmez.
LEFTOVER_WORDS = ["with", "lease", "cached", "show", "heads", "clear", "detached", "was",
                  "force", "push", "commit", "merge", "branch"]
LEFTOVER_RX = re.compile(r"(?<![0-9A-Za-zÇĞİÖŞÜçğıöşü])(" + "|".join(LEFTOVER_WORDS) +
                         r")(?![0-9A-Za-zÇĞİÖŞÜçğıöşü])", re.IGNORECASE)


@pytest.mark.parametrize("cid", IDS)
def test_sozluk_sonrasi_ingilizce_kelime_kalmaz(cid):
    spoken = apply_pronunciation(BY_ID[cid]["transcript"], compile_pronunciation(load_pronunciation()))
    left = sorted({m.group(1).lower() for m in LEFTOVER_RX.finditer(spoken)})
    assert not left, f"{cid}: TTS metninde çevrilmemiş kelime(ler) {left}"


def test_sozluk_tek_gecis_cikti_dogrudan_kontrol():
    # Her sözlük değeri de kendi başına bu kelimeleri içermemeli (tek geçiş nedeniyle düzeltilmez).
    for key, value in load_pronunciation().items():
        assert not LEFTOVER_RX.search(value), f"{key!r} -> {value!r}"


def test_toplam_boyut_25mb_alti():
    total = sum((ROOT / c["media"]).stat().st_size for c in CLIPS if (ROOT / c["media"]).is_file())
    assert total < 25 * 1024 * 1024


# ----------------------------------------------------------------- ffprobe (kurulu değilse atla)
ffprobe = pytest.mark.skipif(shutil.which("ffprobe") is None, reason="ffprobe kurulu değil")


def stream_durations(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration", "-of", "json", str(path)],
        capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return {s["codec_type"]: float(s["duration"]) for s in json.loads(out)["streams"]}


@ffprobe
def test_sys_loop_suresi_6_10_sn():
    d = stream_durations(ROOT / BY_ID["SYS-LOOP"]["media"])
    assert 6.0 <= d["video"] <= 10.0


@ffprobe
@pytest.mark.parametrize("cid", IDS)
def test_ses_ve_video_suresi_50ms_icinde(cid):
    d = stream_durations(ROOT / BY_ID[cid]["media"])
    assert {"video", "audio"} <= set(d)
    assert abs(d["video"] - d["audio"]) < 0.050, f"{cid}: video {d['video']:.3f} / ses {d['audio']:.3f}"
