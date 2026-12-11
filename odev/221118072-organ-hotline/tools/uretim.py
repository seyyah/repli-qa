#!/usr/bin/env python3
"""Klip seslerini üretir: src/catalog.js transkriptleri → klipler/<ID>.mp3 (edge-tts, Türkçe nöral sesler).

Kullanım:  pip install edge-tts  &&  python tools/uretim.py [--only BEYIN_UYKU,KALP_STRES]
İkiz organlarda (Akciğer, Böbrek) "Sol:" / "Sağ:" ile başlayan cümleler farklı seslerle okunur ve birleştirilir.
"""

import argparse
import asyncio
import json
import re
import subprocess
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "klipler"

AHMET, EMEL = "tr-TR-AhmetNeural", "tr-TR-EmelNeural"
# organ → (ses, hız, perde); ikizlerde ikinci ses "Sağ:" kısmı içindir
VOICES = {
    "BEYIN": [(AHMET, "-6%", "-4Hz")],
    "KALP": [(EMEL, "+12%", "+6Hz")],
    "MIDE": [(AHMET, "+4%", "-12Hz")],
    "KARACIGER": [(AHMET, "-12%", "-16Hz")],
    "AKCIGER": [(EMEL, "+6%", "+12Hz"), (EMEL, "+2%", "-6Hz")],
    "BOBREK": [(AHMET, "+10%", "+10Hz"), (AHMET, "+4%", "-8Hz")],
    "SANTRAL": [(EMEL, "+0%", "+0Hz")],
}


def load_clips():
    script = "import {CLIPS} from './src/catalog.js'; console.log(JSON.stringify(CLIPS));"
    out = subprocess.check_output(["node", "--input-type=module", "-e", script], cwd=ROOT, text=True, encoding="utf-8")
    return json.loads(out)


def segments(clip):
    """Transkripti (ses_indeksi, metin) parçalarına böler. Varsayılan ilk ses; 'Sağ:' ikinci ses."""
    parts = re.split(r"(Sol:|Sağ:)", clip["transcript"])
    voice, result = 0, []
    for part in parts:
        if part == "Sol:":
            voice = 0
        elif part == "Sağ:":
            voice = 1
        elif part.strip():
            result.append((voice, part.strip()))
    return result


async def synth(clip):
    voices = VOICES[clip["organ"]]
    audio = bytearray()
    for index, text in segments(clip):
        name, rate, pitch = voices[min(index, len(voices) - 1)]
        for attempt in range(3):  # servis bağlantıyı ara sıra erken kapatıyor
            try:
                part = bytearray()
                async for chunk in edge_tts.Communicate(text, name, rate=rate, pitch=pitch).stream():
                    if chunk["type"] == "audio":
                        part.extend(chunk["data"])
                break
            except edge_tts.exceptions.EdgeTTSException:
                if attempt == 2:
                    raise
                await asyncio.sleep(2)
        audio.extend(part)
    path = OUT / f"{clip['id']}.mp3"
    path.write_bytes(bytes(audio))
    print(f"{clip['id']:<20} {len(audio) / 1024:6.1f} KB")


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="Virgülle ayrılmış klip kimlikleri")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    for clip in load_clips():
        if only is None or clip["id"] in only:
            await synth(clip)


if __name__ == "__main__":
    asyncio.run(main())
