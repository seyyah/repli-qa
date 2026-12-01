#!/usr/bin/env python3
"""Hackertubes yerel telifsiz video (.webm), ses (.wav), poster (.png) ve transkript (.txt) ureticisi."""

import json
import math
import os
import textwrap
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
CATALOG_PATH = ROOT / "src" / "clips" / "catalog.json"
PUBLIC_DIR = ROOT / "public"
CLIPS_DIR = PUBLIC_DIR / "clips"
WAITING_DIR = PUBLIC_DIR / "waiting"
POSTERS_DIR = PUBLIC_DIR / "assets" / "posters"

WIDTH, HEIGHT = 640, 360
FPS = 8


def load_font(name: str, size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts") / name,
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for c in candidates:
        if c.exists():
            return ImageFont.truetype(str(c), size)
    return ImageFont.load_default()


FONT_MONO_SM = load_font("consola.ttf", 13)
FONT_MONO_MD = load_font("consolab.ttf", 15)
FONT_SANS_SM = load_font("segoeui.ttf", 14)
FONT_SANS_LG = load_font("segoeuib.ttf", 21)
FONT_MONO_LG = load_font("consolab.ttf", 20)


def generate_wav(path: Path, duration_sec: float, base_freq: float, is_waiting: bool = False, is_fallback: bool = False):
    sample_rate = 22050
    n_samples = int(sample_rate * duration_sec)
    t = np.linspace(0.0, duration_sec, n_samples, endpoint=False)

    if is_waiting:
        # Yumusak radar nabiz sesi
        pulse = 0.5 + 0.5 * np.sin(2 * np.pi * 1.5 * t)
        sig = 0.16 * pulse * np.sin(2 * np.pi * 330.0 * t) + 0.08 * np.sin(2 * np.pi * 495.0 * t)
    elif is_fallback:
        # Iki tonlu guvenli uyari sinyali + yumusak dusuk ton
        gate = ((t % 1.5) < 0.35).astype(np.float32)
        sig = 0.18 * gate * np.sin(2 * np.pi * 392.0 * t) + 0.07 * np.sin(2 * np.pi * 196.0 * t)
    else:
        # Kategoriye ozgu acilis akoru + yumusak arpej nabzi
        step = (t * 2).astype(int) % 4
        ratios = np.array([1.0, 1.25, 1.5, 1.25])
        freqs = base_freq * ratios[step]
        phase = np.cumsum(2 * np.pi * freqs / sample_rate)
        env = np.exp(-((t % 0.5) * 4.0))
        sig = 0.16 * env * np.sin(phase) + 0.05 * np.sin(2 * np.pi * (base_freq * 0.5) * t)

    # Smooth fade in/out
    fade = int(0.08 * sample_rate)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)

    pcm = np.clip(sig * 32767, -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm.tobytes())


def render_clip_frame(
    clip: dict,
    frame_idx: int,
    total_frames: int,
    is_waiting: bool = False,
) -> np.ndarray:
    is_fallback = clip.get("clip_id") == "fallback-001"
    bg = (10, 14, 24)
    panel = (16, 24, 40)
    accent = (255, 145, 77) if is_fallback else ((0, 229, 255) if is_waiting else (0, 255, 156))
    cyan = (0, 229, 255)
    ink = (232, 244, 255)
    muted = (140, 165, 195)
    line_col = (34, 52, 82)

    img = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)

    # Subtle cyber grid
    for gx in range(0, WIDTH, 32):
        draw.line([(gx, 0), (gx, HEIGHT)], fill=(15, 22, 36), width=1)
    for gy in range(0, HEIGHT, 32):
        draw.line([(0, gy), (WIDTH, gy)], fill=(15, 22, 36), width=1)

    # Top header bar
    draw.rectangle([(0, 0), (WIDTH, 44)], fill=(12, 19, 34))
    draw.line([(0, 44), (WIDTH, 44)], fill=accent, width=2)
    draw.text((16, 13), "HACKERTUBES // ACIL SERVIS", fill=accent, font=FONT_MONO_MD)

    badge_text = clip.get("clip_id", "WAITING").upper()
    draw.rounded_rectangle([(WIDTH - 135, 9), (WIDTH - 14, 35)], radius=5, fill=(22, 36, 58), outline=accent)
    draw.text((WIDTH - 123, 14), badge_text, fill=ink, font=FONT_MONO_SM)

    progress = frame_idx / max(1, total_frames - 1)
    elapsed_sec = frame_idx / FPS
    total_sec = total_frames / FPS

    if is_waiting:
        # Waiting loop cyber radar animation
        cx, cy = 140, 178
        for r in (36, 64, 92):
            draw.ellipse([(cx - r, cy - r), (cx + r, cy + r)], outline=(24, 65, 85), width=2)
        angle = progress * 2 * math.pi * 2
        rx = cx + int(90 * math.cos(angle))
        ry = cy + int(90 * math.sin(angle))
        draw.line([(cx, cy), (rx, ry)], fill=cyan, width=3)
        draw.ellipse([(cx - 6, cy - 6), (cx + 6, cy + 6)], fill=accent)

        draw.rounded_rectangle([(265, 76), (618, 280)], radius=8, fill=panel, outline=line_col)
        draw.text((284, 94), "JEV SYSTEM-ONE TRIYAZ", fill=cyan, font=FONT_MONO_MD)
        draw.text((284, 126), "Soru analiz ediliyor...", fill=ink, font=FONT_SANS_LG)
        dots = "." * ((frame_idx // 3) % 4)
        steps = [
            "[1] On-katman guvenlik taramasi",
            "[2] Kategori & anahtar kelime skoru",
            "[3] En uygun klip hazirlaniyor" + dots,
        ]
        for idx, s in enumerate(steps):
            col = (0, 255, 156) if idx <= (frame_idx // 14) % 3 else muted
            draw.text((284, 170 + idx * 28), s, fill=col, font=FONT_MONO_SM)
    else:
        # Title & category
        cat_label = clip.get("category_label", clip.get("category", ""))
        draw.text((18, 56), f"[{cat_label}]", fill=cyan, font=FONT_MONO_SM)
        title_lines = textwrap.wrap(clip["title"], width=48)[:2]
        y_title = 75
        for tl in title_lines:
            draw.text((18, y_title), tl, fill=ink, font=FONT_SANS_LG)
            y_title += 25

        # Terminal command panel
        draw.rounded_rectangle([(18, 132), (WIDTH - 18, 258)], radius=8, fill=panel, outline=line_col)
        draw.text((30, 140), "root@hackertubes:~#", fill=accent, font=FONT_MONO_SM)
        cmds = clip.get("terminal_commands", [])
        visible_count = max(1, min(len(cmds), int(progress * (len(cmds) + 0.8)) + 1))
        for idx in range(visible_count):
            cmd = cmds[idx][:58]
            cmd_col = (255, 165, 110) if is_fallback else (0, 255, 156)
            draw.text((30, 164 + idx * 22), cmd, fill=cmd_col, font=FONT_MONO_SM)

        # Animated waveform bar on right side of terminal header
        for b in range(10):
            bh = 4 + int(8 * abs(math.sin(frame_idx * 0.45 + b * 0.7)))
            bx = WIDTH - 140 + b * 10
            draw.rectangle([(bx, 152 - bh), (bx + 6, 152)], fill=accent)

        # Subtitle box synced to progress
        lines = [ln.strip() for ln in clip.get("transcript", "").splitlines() if ln.strip()]
        if lines:
            line_idx = min(len(lines) - 1, int(progress * len(lines)))
            sub_lines = textwrap.wrap(lines[line_idx], width=62)[:2]
            draw.rounded_rectangle([(18, 268), (WIDTH - 18, 330)], radius=6, fill=(11, 17, 29), outline=(45, 70, 100))
            for si, sl in enumerate(sub_lines):
                draw.text((28, 276 + si * 22), sl, fill=ink, font=FONT_SANS_SM)

    # Bottom progress bar
    draw.rectangle([(18, 342), (WIDTH - 95, 348)], fill=(28, 40, 62))
    bar_w = int((WIDTH - 113) * progress)
    if bar_w > 0:
        draw.rectangle([(18, 342), (18 + bar_w, 348)], fill=accent)
    draw.text((WIDTH - 86, 337), f"{int(elapsed_sec):02d}s / {int(total_sec):02d}s", fill=muted, font=FONT_MONO_SM)

    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)


def write_webm(video_path: Path, clip: dict, duration_sec: float, is_waiting: bool = False) -> Image.Image:
    total_frames = max(16, int(duration_sec * FPS))
    fourcc = cv2.VideoWriter_fourcc(*"VP80")
    writer = cv2.VideoWriter(str(video_path), fourcc, FPS, (WIDTH, HEIGHT))
    if not writer.isOpened():
        raise RuntimeError(f"VideoWriter acilamadi: {video_path}")

    poster_bgr = None
    mid_idx = total_frames // 2
    for idx in range(total_frames):
        bgr = render_clip_frame(clip, idx, total_frames, is_waiting=is_waiting)
        writer.write(bgr)
        if idx == mid_idx:
            poster_bgr = bgr
    writer.release()

    poster_rgb = cv2.cvtColor(poster_bgr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(poster_rgb)


def main():
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    WAITING_DIR.mkdir(parents=True, exist_ok=True)
    POSTERS_DIR.mkdir(parents=True, exist_ok=True)

    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))

    for i, clip in enumerate(catalog["clips"]):
        cid = clip["clip_id"]
        dur = float(clip.get("duration_sec", 6.0))
        webm_path = CLIPS_DIR / f"{cid}.webm"
        wav_path = CLIPS_DIR / f"{cid}.wav"
        poster_path = POSTERS_DIR / f"{cid}.png"
        txt_path = CLIPS_DIR / f"{cid}.txt"

        poster_img = write_webm(webm_path, clip, dur, is_waiting=False)
        poster_img.save(poster_path)
        generate_wav(wav_path, dur, base_freq=260 + i * 24, is_fallback=(cid == "fallback-001"))
        txt_path.write_text(clip["transcript"] + "\n", encoding="utf-8")
        print(f"Generated {cid}: video={webm_path.stat().st_size}B audio={wav_path.stat().st_size}B")

    wait_clip = catalog["waiting_loop"]
    wait_dur = float(wait_clip.get("duration_sec", 6.0))
    wait_webm = WAITING_DIR / "waiting-loop.webm"
    wait_wav = WAITING_DIR / "waiting-loop.wav"
    wait_png = WAITING_DIR / "waiting-loop.png"

    wait_poster = write_webm(wait_webm, wait_clip, wait_dur, is_waiting=True)
    wait_poster.save(wait_png)
    generate_wav(wait_wav, wait_dur, base_freq=330, is_waiting=True)
    print(f"Generated waiting-loop: video={wait_webm.stat().st_size}B audio={wait_wav.stat().st_size}B")


if __name__ == "__main__":
    main()

