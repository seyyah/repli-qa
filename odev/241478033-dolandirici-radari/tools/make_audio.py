"""Generate the original voice clips from data/*.json (developer tool, not needed to run the app).

    pip install edge-tts
    python tools/make_audio.py            # only missing files
    python tools/make_audio.py --force    # regenerate everything

Each clip = avatar line + shared transcript, voiced with the avatar's voice
settings. Output: static/audio/<avatar>/<CLIP_ID>.mp3 and BEKLEME.mp3 (wait loop).
"""

from __future__ import annotations

import argparse
import asyncio
import json
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parents[1]
CLIPS = json.loads((ROOT / "data" / "clips.json").read_text(encoding="utf-8"))
AVATARS = json.loads((ROOT / "data" / "avatars.json").read_text(encoding="utf-8"))


def jobs():
    for avatar_id, avatar in AVATARS.items():
        out_dir = ROOT / "static" / "audio" / avatar_id
        yield out_dir / "BEKLEME.mp3", avatar["wait_line"], avatar["voice"]
        for clip_id, clip in CLIPS.items():
            yield out_dir / f"{clip_id}.mp3", f"{clip['lines'][avatar_id]} {clip['transcript']}", avatar["voice"]


async def main(force: bool) -> None:
    todo = [job for job in jobs() if force or not job[0].exists()]
    for i, (path, text, voice) in enumerate(todo, 1):
        path.parent.mkdir(parents=True, exist_ok=True)
        await edge_tts.Communicate(
            text, voice["name"], rate=voice["rate"], pitch=voice["pitch"], volume=voice.get("volume", "+0%")
        ).save(str(path))
        print(f"[{i}/{len(todo)}] {path.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    asyncio.run(main(parser.parse_args().force))
