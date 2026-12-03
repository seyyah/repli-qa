"""Özgün ritim örneklerini yalnızca standart kütüphane ile sentezler."""
import json
import math
import wave
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RATE = 16000

def render(clip):
    samples = bytearray()
    for _ in range(3):
        for i, level in enumerate(clip["pattern"]):
            step = clip["step"]
            if clip["id"] == "hizlan":
                step -= i * .036
            elif clip["id"] == "yavas":
                step += i * .044
            freq = (0, 520, 320, 195)[level]
            if clip["id"] == "ters":
                freq = 680 if level == 3 else 220
            for n in range(round(step * RATE)):
                t = n / RATE
                tone = math.sin(2 * math.pi * freq * t) * math.exp(-38*t)
                gain = .18 if clip["id"] == "bekle" else .65
                samples.extend(struct.pack("<h", round(32767 * gain * level / 3 * tone)))
    target = ROOT / "media" / (clip["id"] + ".wav")
    target.parent.mkdir(exist_ok=True)
    with wave.open(str(target), "wb") as out:
        out.setparams((1, 2, RATE, 0, "NONE", ""))
        out.writeframes(samples)

if __name__ == "__main__":
    for item in json.loads((ROOT / "catalog.json").read_text("utf-8")):
        render(item)
