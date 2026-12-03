#!/usr/bin/env python3
"""Git Acil Servis 112 — Ozgun Video (.webm), Ses (.wav) ve Poster (.png) Uretici."""

import json
import math
import os
import wave
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = Path(__file__).resolve().parent.parent
CATALOG_PATH = BASE_DIR / "clips" / "catalog.json"
WIDTH, HEIGHT, FPS = 640, 360, 12


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def load_font(size: int, mono: bool = False, bold: bool = False) -> ImageFont.FreeTypeFont:
    candidates = []
    if mono:
        candidates += [
            "C:/Windows/Fonts/consolab.ttf" if bold else "C:/Windows/Fonts/consola.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        ]
    else:
        candidates += [
            "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


FONT_BADGE = load_font(14, mono=True, bold=True)
FONT_TITLE = load_font(22, mono=False, bold=True)
FONT_SUB = load_font(14, mono=False, bold=False)
FONT_CMD = load_font(17, mono=True, bold=True)
FONT_SMALL = load_font(12, mono=True, bold=False)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, cur = [], ""
    for w in words:
        test = f"{cur} {w}".strip()
        if draw.textlength(test, font=font) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_ekg_wave(draw: ImageDraw.ImageDraw, x0: int, y_mid: int, w: int, phase: float, color: tuple[int, int, int]):
    pts = []
    for i in range(0, w, 3):
        t = ((i / w) * 3.0 - phase) % 1.0
        if 0.42 < t < 0.46:
            y = -12
        elif 0.46 <= t < 0.50:
            y = 18
        elif 0.50 <= t < 0.54:
            y = -46
        elif 0.54 <= t < 0.58:
            y = 26
        elif 0.62 <= t < 0.70:
            y = -10 * math.sin((t - 0.62) / 0.08 * math.pi)
        else:
            y = 2.0 * math.sin(i * 0.08 + phase * 6.28)
        pts.append((x0 + i, int(y_mid + y)))
    if len(pts) >= 2:
        draw.line(pts, fill=color, width=3)


def render_frame(clip: dict, frame_idx: int, total_frames: int) -> Image.Image:
    progress = frame_idx / max(total_frames - 1, 1)
    accent = hex_to_rgb(clip.get("accent", "#22c55e"))
    bg = (13, 17, 23)
    panel = (22, 27, 34)
    border = (48, 54, 61)
    ink = (240, 246, 252)
    muted = (139, 148, 158)

    img = Image.new("RGB", (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)

    # Subtle grid
    for gx in range(0, WIDTH, 40):
        draw.line([(gx, 0), (gx, HEIGHT)], fill=(18, 24, 32), width=1)
    for gy in range(0, HEIGHT, 40):
        draw.line([(0, gy), (WIDTH, gy)], fill=(18, 24, 32), width=1)

    # Top header bar
    draw.rectangle([(0, 0), (WIDTH, 46)], fill=(17, 22, 29))
    draw.line([(0, 46), (WIDTH, 46)], fill=border, width=1)

    # Pulsing status dot
    pulse = 0.5 + 0.5 * math.sin(frame_idx * 0.65)
    dot_color = tuple(int(c * (0.55 + 0.45 * pulse)) for c in accent)
    draw.ellipse([(18, 15), (34, 31)], fill=dot_color)
    draw.text((44, 15), "GIT ACİL SERVİS 112", font=FONT_BADGE, fill=ink)

    # Badge on top right
    badge_text = f" {clip.get('badge', clip['id'])} · {clip['id']} "
    bw = int(draw.textlength(badge_text, font=FONT_SMALL)) + 14
    draw.rounded_rectangle([(WIDTH - bw - 16, 11), (WIDTH - 16, 35)], radius=5, fill=accent)
    draw.text((WIDTH - bw - 9, 16), badge_text, font=FONT_SMALL, fill=(10, 12, 16))

    if clip["id"] == "WAIT_LOOP":
        # Waiting loop: EKG monitor + rotating prompt
        draw.rounded_rectangle([(24, 64), (WIDTH - 24, 212)], radius=10, fill=panel, outline=border, width=2)
        draw_ekg_wave(draw, 40, 145, WIDTH - 80, phase=progress * 2.0, color=accent)
        draw.text((40, 74), "LIVE TELEMETRY // TELSİZ HATTI AÇIK", font=FONT_SMALL, fill=accent)

        msgs = [
            "Sakin ol, git push --force tuşuna basma!",
            "Git felaketini aşağıya yaz, doğru klibi seçeyim...",
            "Reflog ve kurtarma protokolleri beklemede...",
        ]
        msg = msgs[int(progress * len(msgs)) % len(msgs)]
        draw.text((28, 232), "BEKLEME DÖNGÜSÜ · SYSTEM-1 HAZIR", font=FONT_BADGE, fill=accent)
        draw.text((28, 258), msg, font=FONT_TITLE, fill=ink)
        draw.text((28, 296), "Örnek: 'reset --hard attım', 'detached HEAD', '.env commitledim'", font=FONT_SUB, fill=muted)
    else:
        # Title
        title_lines = wrap_text(draw, clip["title"], FONT_TITLE, WIDTH - 56)[:2]
        ty = 60
        for line in title_lines:
            draw.text((28, ty), line, font=FONT_TITLE, fill=ink)
            ty += 28

        # Terminal command box with typewriter reveal
        box_top = 124
        box_bottom = 248
        draw.rounded_rectangle([(28, box_top), (WIDTH - 28, box_bottom)], radius=9, fill=(10, 14, 19), outline=accent, width=2)
        draw.text((42, box_top + 10), f"$ {clip['category'].upper()} // KURTARMA PROTOKOLÜ", font=FONT_SMALL, fill=muted)

        cmds = clip.get("commands", ["git status"])
        all_chars = sum(len(c) + 2 for c in cmds)
        reveal = int(min(1.0, progress * 1.35 + 0.15) * all_chars)
        cy = box_top + 34
        rem = reveal
        for idx, cmd in enumerate(cmds[:3]):
            line_str = f"> {cmd}"
            shown = line_str[: max(0, rem)]
            rem -= len(line_str)
            cursor = "_" if (0 <= rem <= 2 and frame_idx % 2 == 0) else ""
            if shown:
                draw.text((42, cy + idx * 28), shown + cursor, font=FONT_CMD, fill=accent if idx == 0 else ink)

        # Mini animated audio spectrum bars
        bar_x = WIDTH - 148
        bar_y = 296
        for bi in range(14):
            bh = int(6 + 18 * abs(math.sin(frame_idx * 0.55 + bi * 0.7)))
            draw.rectangle([(bar_x + bi * 8, bar_y - bh), (bar_x + bi * 8 + 5, bar_y)], fill=accent)

        # Short transcript / warning preview
        warn_lines = wrap_text(draw, clip.get("warning", clip["transcript"]), FONT_SUB, WIDTH - 190)[:2]
        wy = 264
        for wl in warn_lines:
            draw.text((28, wy), wl, font=FONT_SUB, fill=muted)
            wy += 20

    # Bottom progress bar
    draw.rectangle([(0, HEIGHT - 8), (WIDTH, HEIGHT)], fill=(25, 31, 39))
    draw.rectangle([(0, HEIGHT - 8), (int(WIDTH * progress), HEIGHT)], fill=accent)
    return img


def synthesize_audio(clip: dict, out_path: Path):
    sr = 11025
    dur = float(clip.get("duration_sec", 4.0))
    n = int(sr * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    sig = np.zeros(n, dtype=np.float64)
    cat = clip["category"]

    def add_tone(start: float, length: float, freq: float, amp: float = 0.28):
        i0 = int(start * sr)
        i1 = min(n, int((start + length) * sr))
        if i1 <= i0:
            return
        lt = np.linspace(0, (i1 - i0) / sr, i1 - i0, endpoint=False)
        env = np.minimum(1.0, lt * 40.0) * np.minimum(1.0, ((i1 - i0) / sr - lt) * 25.0)
        sig[i0:i1] += amp * env * np.sin(2.0 * np.pi * freq * lt)

    if clip["id"] == "WAIT_LOOP":
        # Rhythmic EKG heartbeat beep every 1.0s + subtle low drone
        sig += 0.03 * np.sin(2.0 * np.pi * 110.0 * t)
        for sec in range(int(dur)):
            add_tone(sec + 0.08, 0.09, 880.0, 0.25)
            add_tone(sec + 0.24, 0.06, 660.0, 0.14)
    elif cat == "guvenlik":
        # Urgent double-beep dispatch alert
        for offset in (0.05, 0.28, 1.4, 1.63):
            add_tone(offset, 0.16, 980.0, 0.30)
            add_tone(offset + 0.08, 0.10, 740.0, 0.18)
    elif cat == "kurtarma":
        # Reassuring ascending triad
        add_tone(0.05, 0.22, 523.25, 0.26)
        add_tone(0.28, 0.22, 659.25, 0.26)
        add_tone(0.52, 0.45, 783.99, 0.28)
        add_tone(1.60, 0.18, 659.25, 0.14)
    elif cat == "catisma":
        # Sonar ping + resolution chord
        add_tone(0.05, 0.18, 600.0, 0.26)
        add_tone(0.35, 0.18, 600.0, 0.22)
        add_tone(0.85, 0.50, 720.0, 0.24)
    elif cat == "branch":
        # Crisp switch chirp
        add_tone(0.05, 0.14, 440.0, 0.24)
        add_tone(0.20, 0.18, 660.0, 0.26)
        add_tone(0.42, 0.25, 880.0, 0.22)
    elif cat == "calisma-alani":
        # Vault click + soft pulse
        add_tone(0.05, 0.12, 480.0, 0.24)
        add_tone(0.22, 0.28, 587.33, 0.24)
    elif cat == "duzenleme":
        # Clean confirmation ding
        add_tone(0.05, 0.18, 587.33, 0.25)
        add_tone(0.25, 0.35, 880.0, 0.25)
    else:
        # Fallback: brief gentle radio static + descending two-tone
        rng = np.random.default_rng(112)
        sig += 0.035 * rng.normal(0, 1, n) * np.exp(-t * 1.4)
        add_tone(0.10, 0.22, 440.0, 0.24)
        add_tone(0.38, 0.32, 330.0, 0.24)

    sig = np.clip(sig, -0.95, 0.95)
    pcm = (sig * 32767.0).astype(np.int16)
    with wave.open(str(out_path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for sub in ("videos", "audio", "posters"):
        (BASE_DIR / "clips" / sub).mkdir(parents=True, exist_ok=True)

    for clip in catalog["clips"]:
        cid = clip["id"]
        dur = float(clip.get("duration_sec", 4.0))
        total_frames = int(round(dur * FPS))

        video_path = BASE_DIR / clip["video"]
        audio_path = BASE_DIR / clip["audio"]
        poster_path = BASE_DIR / clip["poster"]

        writer = cv2.VideoWriter(
            str(video_path),
            cv2.VideoWriter_fourcc(*"VP80"),
            FPS,
            (WIDTH, HEIGHT),
        )
        if not writer.isOpened():
            raise RuntimeError(f"VideoWriter acilamadi: {video_path}")

        poster_frame = None
        for idx in range(total_frames):
            pil_img = render_frame(clip, idx, total_frames)
            if idx == int(total_frames * 0.78):
                poster_frame = pil_img.copy()
            bgr = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
            writer.write(bgr)
        writer.release()

        if poster_frame is not None:
            poster_frame.save(poster_path, format="PNG", optimize=True)

        synthesize_audio(clip, audio_path)
        print(
            f"[OK] {cid:20s} video={video_path.stat().st_size // 1024:3d}KB  "
            f"audio={audio_path.stat().st_size // 1024:3d}KB  "
            f"poster={poster_path.stat().st_size // 1024:2d}KB"
        )


if __name__ == "__main__":
    main()
