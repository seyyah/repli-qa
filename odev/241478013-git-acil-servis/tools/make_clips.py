#!/usr/bin/env python3
"""catalog.json'dan özgün klip setini üretir (Yol B): klipler/<ID>.mp4 + klipler/<ID>.txt

Her klip: "acil servis" başlığı + vaka başlığı + daktilo efektiyle yazılan kurtarma komutları.
Bekleme döngüsü (LOOP_PANIK): kayan EKG çizgisi + sentezlenmiş monitör bip sesi.
Yanıt kliplerinin sesi tarayıcıda transkriptten tr-TR olarak seslendirilir (index.html).

Gereksinim (yalnız klipleri yeniden üretmek için): pip install pillow imageio-ffmpeg
    python tools/make_clips.py
"""

from __future__ import annotations

import json
import math
import struct
import subprocess
import tempfile
import textwrap
import wave
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "klipler"
W, H, FPS = 640, 360, 12
CHARS_PER_SEC = 14  # seslendirme hızına yakın; klip süresi transkripte göre ayarlanır

BG, TERM_BG, FG, DIM = (15, 17, 21), (6, 8, 10), (235, 238, 240), (130, 140, 150)
GREEN, AMBER = (80, 220, 120), (255, 190, 70)
BAR = {"fallback": (200, 130, 20), "loop": (30, 110, 200)}
BAR_DEFAULT = (205, 40, 45)


def font(name: str, size: int):
    for candidate in (f"C:/Windows/Fonts/{name}", f"/usr/share/fonts/truetype/dejavu/{'DejaVuSansMono.ttf' if 'consola' in name else 'DejaVuSans.ttf'}"):
        try:
            return ImageFont.truetype(candidate, size)
        except OSError:
            continue
    return ImageFont.load_default()


F_BAR, F_TITLE, F_TERM, F_SMALL = font("segoeuib.ttf", 20), font("segoeuib.ttf", 21), font("consola.ttf", 15), font("segoeui.ttf", 13)


def draw_header(d: ImageDraw.ImageDraw, clip: dict):
    color = BAR.get(clip["category"], BAR_DEFAULT)
    d.rectangle([0, 0, W, 40], fill=color)
    d.rectangle([20, 12, 26, 30], fill=(255, 255, 255))  # artı işareti (fontlarda ✚ glifi yok)
    d.rectangle([14, 18, 32, 24], fill=(255, 255, 255))
    d.text((42, 8), "GIT ACİL SERVİS", font=F_BAR, fill=(255, 255, 255))
    d.text((W - 14, 12), clip["id"], font=F_SMALL, fill=(255, 255, 255), anchor="ra")
    for i, line in enumerate(textwrap.wrap(clip["title"], 52)[:2]):
        d.text((18, 52 + i * 26), line, font=F_TITLE, fill=FG)


def terminal_frame(clip: dict, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d, clip)
    box = (18, 112, W - 18, H - 34)
    d.rounded_rectangle(box, 8, fill=TERM_BG, outline=(40, 45, 52))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([box[0] + 10 + i * 16, box[1] + 8, box[0] + 20 + i * 16, box[1] + 18], fill=c)

    lines = clip["terminal"]
    total = sum(len(s) for s in lines)
    typed = int(total * min(1.0, t / (dur * 0.6)))  # ilk %60'ta yaz, sonra ekranda kalsın
    y = box[1] + 30
    for line in lines:
        shown = line[: max(0, typed)]
        typed -= len(line)
        color = GREEN if line.startswith("$") else AMBER if line.startswith("#") else FG
        d.text((box[0] + 14, y), shown, font=F_TERM, fill=color)
        if 0 < len(shown) < len(line) or (typed <= 0 < len(shown) + 1 and int(t * 2) % 2 == 0 and len(shown) == len(line)):
            cx = box[0] + 14 + d.textlength(shown, font=F_TERM)
            d.rectangle([cx + 2, y + 2, cx + 10, y + 17], fill=GREEN)
        y += 24
        if typed <= 0:
            break
    progress = t / dur
    d.rectangle([0, H - 6, int(W * progress), H], fill=BAR.get(clip["category"], BAR_DEFAULT))
    d.text((18, H - 26), f"kategori: {clip['category']}", font=F_SMALL, fill=DIM)
    return img


def ecg_y(x: float) -> float:
    """Tek kalp atışı dalga formu (0..1 aralığında periyodik)."""
    p = x % 1.0
    if 0.40 < p < 0.44:
        return -60 * math.sin((p - 0.40) / 0.04 * math.pi)
    if 0.44 < p < 0.48:
        return 25 * math.sin((p - 0.44) / 0.04 * math.pi)
    if 0.20 < p < 0.30:
        return -8 * math.sin((p - 0.20) / 0.10 * math.pi)
    if 0.60 < p < 0.75:
        return -12 * math.sin((p - 0.60) / 0.15 * math.pi)
    return 0.0


def loop_frame(clip: dict, t: float, dur: float) -> Image.Image:
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    draw_header(d, clip)
    mid, beats_on_screen = 205, 3
    head = (t / dur) % 1.0 * W  # tarama çizgisi
    pts = [(x, mid + ecg_y(x / W * beats_on_screen + t / dur * 0)) for x in range(0, W, 2)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        age = (head - x1) % W / W
        g = int(255 * max(0.15, 1 - age))
        d.line([x1, y1, x2, y2], fill=(40, g, 90), width=2)
    d.ellipse([head - 4, mid + ecg_y(head / W * beats_on_screen) - 4, head + 4, mid + ecg_y(head / W * beats_on_screen) + 4], fill=GREEN)
    msgs = clip["terminal"]
    idx = int(t / dur * len(msgs)) % len(msgs)
    d.text((18, 268), msgs[idx], font=F_TERM, fill=GREEN)
    d.text((18, 300), "Nefes al. Git neredeyse hiçbir şeyi hemen silmez.", font=F_TITLE, fill=FG)
    return img


def beep_wav(path: Path, dur: float, beats: int):
    """Her atışta 880 Hz kısa monitör bip'i."""
    rate = 22050
    n = int(rate * dur)
    beat_len = dur / beats
    frames = bytearray()
    for i in range(n):
        t = i / rate
        local = (t % beat_len) - beat_len * 0.40  # EKG tepe noktasıyla hizalı
        amp = 0.35 if 0 <= local < 0.12 else 0.0
        frames += struct.pack("<h", int(amp * 32767 * math.sin(2 * math.pi * 880 * t)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))


def encode(frames_dir: Path, out: Path, audio: Path | None):
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frames_dir / "%04d.png")]
    if audio:
        cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "64k", "-shortest"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "30", "-preset", "veryslow", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    for clip in catalog["clips"]:
        is_loop = clip.get("loop", False)
        dur = 6.0 if is_loop else max(7.0, len(clip["transcript"]) / CHARS_PER_SEC + 1.5)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            for i in range(int(dur * FPS)):
                t = i / FPS
                frame = loop_frame(clip, t, dur) if is_loop else terminal_frame(clip, t, dur)
                frame.save(tmp / f"{i:04d}.png")
            audio = None
            if is_loop:
                audio = tmp / "beep.wav"
                beep_wav(audio, dur, beats=3)
            encode(tmp, OUT / f"{clip['id']}.mp4", audio)
        (OUT / f"{clip['id']}.txt").write_text(clip["transcript"] + "\n", encoding="utf-8")
        print(f"✓ {clip['id']:<20} {dur:4.1f} sn  {(OUT / (clip['id'] + '.mp4')).stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
