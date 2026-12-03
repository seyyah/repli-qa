#!/usr/bin/env python3
"""catalog.json'dan KORİDOR-1 kliplerini üretir (Yol B: özgün klip seti).

Gereksinim (yalnızca klipleri YENİDEN üretmek için): ffmpeg, espeak-ng, Pillow.
Kullanım:  python3 tools/make_clips.py            # tüm klipler
           python3 tools/make_clips.py GUC_01     # tek klip
Her klip: kod ile çizilmiş kare + espeak-ng (Türkçe) robot sesi + fan uğultusu
          + canlı ses dalgası + tarama çizgisi. Transkript .txt olarak yazılır.
"""

import json
import subprocess
import sys
import tempfile
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "klipler"
W, H = 640, 360
BG, GRID, INK, DIM = "#07101c", "#0f1f33", "#e6f1ff", "#7b8ba3"
SEV_COLOR = {"P1": "#ff4d4f", "P2": "#ffb020", "P3": "#38bdf8", "-": "#a78bfa"}
CAT_LABEL = {"guc": "GÜÇ", "sogutma": "SOĞUTMA", "ag": "AĞ", "donanim": "DONANIM", "fiziksel": "FİZİKSEL",
             "kavram": "KAVRAM", "sistem": "SİSTEM", "bekleme": "BEKLEME"}
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def draw_robot(d: ImageDraw.ImageDraw, x, y, color):
    """KORİDOR-1: 2U'luk bir sunucu kasasından kafa."""
    d.rounded_rectangle([x, y, x + 150, y + 110], 14, fill="#0d1a2b", outline=color, width=3)
    d.line([x + 75, y - 22, x + 75, y], fill=color, width=3)
    d.ellipse([x + 68, y - 30, x + 82, y - 16], fill=color)
    for ex in (x + 30, x + 92):                                  # gözler
        d.rounded_rectangle([ex, y + 30, ex + 28, y + 52], 6, fill=color)
    for i in range(6):                                           # ızgara (ağız)
        d.line([x + 35 + i * 16, y + 75, x + 35 + i * 16, y + 92], fill=DIM, width=3)


def make_frame(clip: dict, path: Path):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for gx in range(0, W, 32):
        d.line([gx, 0, gx, H], fill=GRID)
    for gy in range(0, H, 32):
        d.line([0, gy, W, gy], fill=GRID)
    color = SEV_COLOR.get(clip["severity"], SEV_COLOR["-"])
    d.rectangle([0, 0, W, 34], fill="#0b1626")
    d.text((14, 9), "KORİDOR-1 // NÖBET KANALI", font=font(MONO, 14), fill=DIM)
    d.text((W - 14, 9), clip["id"], font=font(MONO, 14), fill=INK, anchor="ra")
    draw_robot(d, 34, 92, color)
    badge = "SİSTEM" if clip["severity"] == "-" else clip["severity"]
    d.rounded_rectangle([220, 58, 220 + 18 + 11 * len(badge), 84], 6, fill=color)
    d.text((229, 62), badge, font=font(SANS_B, 15), fill=BG)
    d.text((220 + 30 + 11 * len(badge), 62), CAT_LABEL.get(clip["category"], clip["category"]), font=font(MONO, 15), fill=DIM)
    title_lines = textwrap.wrap(clip["title"], 24)[:2]
    for i, line in enumerate(title_lines):
        d.text((220, 96 + i * 34), line, font=font(SANS_B, 28), fill=INK)
    first = clip["transcript"].split(". ")[1:3] if not clip.get("loop") else ["Sensörler okunuyor..."]
    y = 110 + 34 * len(title_lines)
    for line in textwrap.wrap(". ".join(first).rstrip(".") + ".", 46)[:4]:
        d.text((220, y), line, font=font(SANS, 15), fill=DIM)
        y += 22
    d.line([220, 296, W - 20, 296], fill=GRID, width=2)
    img.save(path)


def make_overlays(tmp: Path):
    scan = Image.new("RGBA", (W, 6), (125, 211, 252, 0))
    ImageDraw.Draw(scan).rectangle([0, 2, W, 3], fill=(125, 211, 252, 70))
    scan.save(tmp / "scan.png")
    led = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
    ImageDraw.Draw(led).ellipse([0, 0, 13, 13], fill=(255, 77, 79, 255))
    led.save(tmp / "led.png")


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def build(clip: dict, tmp: Path):
    cid = clip["id"]
    (OUT / f"{cid}.txt").write_text(clip["transcript"] + "\n", encoding="utf-8")
    frame, voice = tmp / f"{cid}.png", tmp / f"{cid}.wav"
    make_frame(clip, frame)
    text = clip["transcript"].replace("KORİDOR-1", "Koridor bir")
    run(["espeak-ng", "-v", "tr", "-s", "168", "-p", "32", "-w", str(voice), text])
    pad = "3.0" if clip.get("loop") else "0.8"
    beeps = "aevalsrc='0.12*sin(2*PI*880*t)*lt(mod(t,1.5),0.07)':s=22050:d=30" if clip.get("loop") else "anullsrc=r=22050:cl=mono"
    graph = (
        f"[1:a]aformat=sample_rates=22050:channel_layouts=mono,aecho=0.8:0.6:14:0.25,apad=pad_dur={pad},asplit=2[v1][v2];"
        "[2:a]lowpass=f=320,volume=0.7[hum];[5:a]aformat=sample_rates=22050:channel_layouts=mono[bp];"
        "[v1][hum][bp]amix=inputs=3:duration=first:normalize=0[aout];"
        "[v2]showwaves=s=400x46:mode=cline:colors=0x7dd3fc:rate=25,format=rgba[wav];"
        "[0:v][wav]overlay=x=220:y=304:shortest=1[a1];"
        "[a1][3:v]overlay=x=0:y='mod(t*110,360)':shortest=1[a2];"
        "[a2][4:v]overlay=x=600:y=46:shortest=1:enable='lt(mod(t,1),0.5)'[vout]"
    )
    run(["ffmpeg", "-y", "-loop", "1", "-i", str(frame), "-i", str(voice),
         "-f", "lavfi", "-i", "anoisesrc=color=brown:amplitude=0.035:r=22050",
         "-loop", "1", "-i", str(tmp / "scan.png"), "-loop", "1", "-i", str(tmp / "led.png"),
         "-f", "lavfi", "-i", beeps,
         "-filter_complex", graph, "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-pix_fmt", "yuv420p", "-r", "25",
         "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", "-shortest", str(OUT / f"{cid}.mp4")])
    frame_out = OUT / "poster"
    frame_out.mkdir(exist_ok=True)
    Image.open(frame).convert("RGB").save(frame_out / f"{cid}.jpg", quality=80)


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    wanted = set(sys.argv[1:])
    OUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        make_overlays(tmp)
        for clip in catalog["clips"]:
            if wanted and clip["id"] not in wanted:
                continue
            build(clip, tmp)
            print(f"✓ {clip['id']}")


if __name__ == "__main__":
    main()
