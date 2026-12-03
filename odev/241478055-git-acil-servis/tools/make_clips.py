#!/usr/bin/env python3
"""catalog.json'dan özgün klip seti üretir (Windows): Pillow kart + Türkçe TTS (tools/tts.ps1) + ffmpeg -> klipler/<ID>.mp4
Bekleme döngüsüne ffmpeg ile EKG bip sesi eklenir. Kullanım: python tools/make_clips.py"""
import json
import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / "klipler"
FONTS = Path("C:/Windows/Fonts")
COLORS = {"kayip-is": "#c0392b", "geri-alma": "#d35400", "dal": "#2471a3", "birlestirme": "#7d3c98",
          "uzak-repo": "#b03a2e", "sistem": "#1e8449"}


def card(clip, path):
    img = Image.new("RGB", (960, 540), "#101418")
    d = ImageDraw.Draw(img)
    big, mid = ImageFont.truetype(str(FONTS / "segoeuib.ttf"), 40), ImageFont.truetype(str(FONTS / "segoeui.ttf"), 26)
    mono = ImageFont.truetype(str(FONTS / "consola.ttf"), 28)
    color = COLORS[clip["category"]]
    d.rectangle([0, 0, 960, 64], fill=color)
    d.text((32, 12), "+ GIT ACİL SERVİS", font=mid, fill="white")
    d.text((928, 12), clip["id"], font=mid, fill="white", anchor="ra")
    d.text((32, 100), clip["title"], font=big, fill="white")
    d.text((32, 156), f"servis: {clip['category']}", font=mid, fill=color)
    d.rounded_rectangle([32, 210, 928, 470], radius=12, fill="#000000", outline="#2ecc71", width=2)
    for i, line in enumerate(clip["command"].splitlines()):
        d.text((56, 232 + i * 42), ("$ " if not line.startswith("#") else "") + line, font=mono, fill="#2ecc71")
    d.text((32, 492), "Yol B özgün klip · ses: Windows TTS (Tolga)", font=ImageFont.truetype(str(FONTS / "segoeui.ttf"), 18), fill="#7f8c8d")
    img.save(path)


def ecg_beeps(path, seconds=6, rate=22050):
    """Saniyede bir 0.12 sn'lik 880 Hz bip: hastane monitörü hissi."""
    frames = bytearray()
    for n in range(seconds * rate):
        t = n / rate
        on = (t % 1.0) < 0.12
        frames += struct.pack("<h", int(9000 * math.sin(2 * math.pi * 880 * t)) if on else 0)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate), w.writeframes(bytes(frames))


def main():
    catalog = json.loads((HERE / "src" / "catalog.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        for clip in catalog["clips"]:
            png, txt, wav = tmp / f"{clip['id']}.png", tmp / f"{clip['id']}.txt", tmp / f"{clip['id']}.wav"
            card(clip, png)
            txt.write_text(clip["transcript"], encoding="utf-8")
            (OUT / f"{clip['id']}.txt").write_text(clip["transcript"] + "\n", encoding="utf-8")
            subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                            str(HERE / "tools" / "tts.ps1"), str(txt), str(wav)], check=True)
            with wave.open(str(wav)) as w:  # -shortest düşük fps'te videoyu sesten uzun bırakıyor; süreyi açıkça ver
                seconds = w.getnframes() / w.getframerate()
            audio = ["-i", str(wav), "-t", f"{seconds + 0.5:.2f}"]
            if clip["id"] == catalog["wait_clip"]:
                beeps = tmp / "beeps.wav"
                ecg_beeps(beeps, seconds=8)
                audio = ["-i", str(wav), "-i", str(beeps), "-filter_complex", "[1:a][2:a]amix=inputs=2:duration=longest[a]",
                         "-map", "0:v", "-map", "[a]", "-t", "8"]
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", "2", "-i", str(png), *audio,
                            "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k",
                            "-movflags", "+faststart", str(OUT / f"{clip['id']}.mp4")], check=True)
            print("ok", clip["id"])


if __name__ == "__main__":
    main()
