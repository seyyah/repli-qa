"""Build the original clip set: terminal-style animation + Turkish TTS narration.

    pip install -r tools/requirements-tools.txt
    python tools/build_clips.py              # all clips
    python tools/build_clips.py --only KR01  # selected clips

Voices: "voice" in tools/clip_scripts.json is either an edge-tts voice (e.g. tr-TR-AhmetNeural)
or "elevenlabs:<voice_id>" (needs ELEVENLABS_API_KEY in .env).
    python tools/build_clips.py --list-voices                      # ElevenLabs voices (account + Turkish library)
    python tools/build_clips.py --sample KR01 --voices elevenlabs:ID1 elevenlabs:ID2

A recording in tools/voice/<CLIP_ID>.mp3 (e.g. downloaded from the ElevenLabs web app, see
tools/voice/METINLER.md) is used instead of TTS when present.

Pipeline per clip: TTS or recording -> mp3 (cached in tools/.cache) -> Pillow frames (15 fps)
-> imageio-ffmpeg (H.264 + AAC) -> clips/<ID>.mp4, clips/<ID>.txt (transcript), clips/<ID>.jpg (poster).
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import math
import re
import struct
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "tools" / "clip_scripts.json"
CATALOG = ROOT / "src" / "catalog.json"
OUT = ROOT / "clips"
CACHE = ROOT / "tools" / ".cache"
VOICE_DIR = ROOT / "tools" / "voice"  # optional hand-made recordings: <CLIP_ID>.mp3 overrides TTS

W, H, FPS = 960, 540, 15
BG = (13, 17, 23)
PANEL = (22, 27, 34)
BORDER = (48, 54, 61)
INK = (230, 237, 243)
MUTED = (139, 148, 158)
GREEN = (63, 185, 80)
YELLOW = (227, 179, 65)
RED = (248, 81, 73)
CYAN = (88, 166, 255)

FONT_DIRS = [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu"), Path("/Library/Fonts")]


def font(names: list[str], size: int) -> ImageFont.FreeTypeFont:
    for d in FONT_DIRS:
        for n in names:
            if (d / n).exists():
                return ImageFont.truetype(str(d / n), size)
    return ImageFont.load_default(size)


MONO = font(["CascadiaMono.ttf", "consola.ttf", "DejaVuSansMono.ttf"], 19)
SANS_B = font(["segoeuib.ttf", "DejaVuSans-Bold.ttf"], 27)
SANS = font(["segoeui.ttf", "DejaVuSans.ttf"], 17)
SANS_SMALL_B = font(["segoeuib.ttf", "DejaVuSans-Bold.ttf"], 14)
BIG_B = font(["segoeuib.ttf", "DejaVuSans-Bold.ttf"], 64)

TERM_X, TERM_Y, TERM_W, TERM_H = 40, 118, 880, 340
LINE_H = 26
MAX_LINES = (TERM_H - 50) // LINE_H
TYPE_CPS = 28  # typing speed (chars/second)
CATEGORY_LABELS = {
    "geri-alma": "geri alma", "kurtarma": "kurtarma", "dal": "dal", "birlestirme": "birleştirme",
    "uzak": "uzak depo", "guvenlik": "güvenlik", "calisma-alani": "çalışma alanı", "fallback": "yönlendirme",
}


# ---------------------------------------------------------------- audio

ELEVEN_API = "https://api.elevenlabs.io"
ELEVEN_MODEL = "eleven_multilingual_v2"


def eleven_key() -> str:
    sys.path.insert(0, str(ROOT))
    from src.config import load_env  # noqa: E402  (stdlib-only .env reader)

    import os
    key = os.environ.get("ELEVENLABS_API_KEY") or load_env(ROOT / ".env").get("ELEVENLABS_API_KEY", "")
    if not key:
        raise SystemExit("ELEVENLABS_API_KEY bulunamadı (.env).")
    return key


def eleven_request(path: str, body: dict | None = None, timeout: float = 90) -> bytes:
    req = urllib.request.Request(
        ELEVEN_API + path,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"xi-api-key": eleven_key(), "Content-Type": "application/json"},
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"ElevenLabs HTTP {exc.code}: {exc.read()[:300].decode('utf-8', 'ignore')}") from exc


def _eleven_tts(text: str, voice_id: str, path: Path) -> None:
    audio = eleven_request(
        f"/v1/text-to-speech/{voice_id}?output_format=mp3_44100_128",
        {
            "text": text,
            "model_id": ELEVEN_MODEL,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True},
        },
    )
    path.write_bytes(audio)


def list_voices() -> None:
    mine = json.loads(eleven_request("/v1/voices"))["voices"]
    print("Hesaptaki sesler:")
    for v in mine:
        labels = v.get("labels") or {}
        print(f"  elevenlabs:{v['voice_id']}  {v['name']:<28} {labels.get('gender', '')} {labels.get('accent', '')}")
    query = urllib.parse.urlencode({"language": "tr", "page_size": 30, "sort": "usage_character_count_1y"})
    shared = json.loads(eleven_request(f"/v1/shared-voices?{query}"))["voices"]
    print("Ses kütüphanesi (Türkçe):")
    for v in shared:
        print(f"  elevenlabs:{v['voice_id']}  {v['name'][:28]:<28} {v.get('gender', '')} {v.get('accent', '')} "
              f"{v.get('age', '')} {v.get('use_case', '')} owner={v.get('public_owner_id', '')}")


async def _tts(text: str, voice: str, rate: str, path: Path) -> None:
    await edge_tts.Communicate(text, voice, rate=rate).save(str(path))


def tts(text: str, voice: str, rate: str) -> Path:
    CACHE.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{rate}|{ELEVEN_MODEL}|{text}".encode()).hexdigest()[:16]
    path = CACHE / f"{key}.mp3"
    if path.exists() and path.stat().st_size < 2048:  # partial file left by an interrupted run
        path.unlink()
    for attempt in range(5):  # the services occasionally drop a connection
        if path.exists():
            break
        try:
            if voice.startswith("elevenlabs:"):
                _eleven_tts(text, voice.split(":", 1)[1], path)
            else:
                asyncio.run(_tts(text, voice, rate, path))
        except (edge_tts.exceptions.EdgeTTSException, urllib.error.URLError, TimeoutError) as exc:
            path.unlink(missing_ok=True)
            if attempt == 4:
                raise
            wait = 3 * (attempt + 1)
            print(f"  tts tekrar deneniyor ({type(exc).__name__}), {wait} sn...", flush=True)
            time.sleep(wait)
    return path


def duration(path: Path) -> float:
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.run([ffmpeg, "-i", str(path)], capture_output=True, text=True, errors="ignore")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", proc.stderr)
    if not m:
        raise RuntimeError(f"cannot read duration of {path}")
    h, mnt, s = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(s)


def heartbeat_wav(seconds: float, path: Path, rate: int = 22050) -> Path:
    """Quiet monitor beep once per second (loop-friendly)."""
    frames = bytearray()
    for i in range(int(seconds * rate)):
        t = i / rate
        phase = t % 1.0
        amp = 0.18 * math.exp(-phase * 30) if phase < 0.12 else 0.0
        frames += struct.pack("<h", int(32767 * amp * math.sin(2 * math.pi * 880 * t)))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))
    return path


# ---------------------------------------------------------------- timeline

def build_timeline(steps: list[dict], total: float) -> list[tuple[float, str, str, float]]:
    """Return events (start_time, kind, text, type_duration); lines appear in order."""
    raw = []
    for step in steps:
        if "cmd" in step:
            raw.append(("cmd", step["cmd"], len(step["cmd"]) / TYPE_CPS))
        elif "out" in step:
            for line in step["out"]:
                raw.append(("out", line, 0.0))
        elif "note" in step:
            raw.append(("note", step["note"], 0.0))
    busy = sum(d for _, _, d in raw) + 0.12 * len(raw)
    start, end = 0.8, total - 1.6
    gaps = [i for i, (k, _, _) in enumerate(raw) if k in ("cmd", "note")]
    pause = max(0.15, (end - start - busy) / max(1, len(gaps)))
    t, events = start, []
    for i, (kind, text, dur) in enumerate(raw):
        if i in gaps and i:
            t += pause
        events.append((t, kind, text, dur))
        t += dur + 0.12
    return events


def subtitle_chunks(narration: str, audio_len: float, lead: float) -> list[tuple[float, float, str]]:
    parts = [p.strip() for p in re.split(r"(?<=[.!?:;])\s+", narration) if p.strip()]
    chunks = []
    for p in parts:  # split long sentences on commas
        if len(p) > 95 and "," in p:
            bits = [b.strip() for b in p.split(",") if b.strip()]
            chunks += [b + ("," if j < len(bits) - 1 else "") for j, b in enumerate(bits)]
        else:
            chunks.append(p)
    total_chars = sum(len(c) for c in chunks)
    t, out = lead, []
    for c in chunks:
        d = audio_len * len(c) / total_chars
        out.append((t, t + d, c))
        t += d
    return out


# ---------------------------------------------------------------- drawing

def wrap(text: str, fnt, width: int) -> list[str]:
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        trial = f"{cur} {w_}".strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            lines.append(cur)
            cur = w_
    return lines + ([cur] if cur else [])


def draw_chrome(d: ImageDraw.ImageDraw, clip_id: str, category: str, title: str) -> None:
    # badge
    d.rounded_rectangle((40, 22, 196, 52), 6, fill=(60, 20, 22), outline=RED)
    d.rectangle((52, 34, 64, 38), fill=RED)
    d.rectangle((56, 30, 60, 42), fill=RED)
    d.text((72, 26), "GIT TRİYAJ", font=SANS_SMALL_B, fill=(255, 210, 205))
    right = f"{clip_id} · {CATEGORY_LABELS.get(category, category)}"
    d.text((W - 40 - SANS_SMALL_B.getlength(right), 30), right, font=SANS_SMALL_B, fill=MUTED)
    d.text((40, 66), title, font=SANS_B, fill=INK)


def draw_terminal(d: ImageDraw.ImageDraw, lines: list[tuple[str, str]], cursor_on: bool) -> None:
    x, y, w, h = TERM_X, TERM_Y, TERM_W, TERM_H
    d.rounded_rectangle((x, y, x + w, y + h), 10, fill=PANEL, outline=BORDER)
    for i, c in enumerate((RED, YELLOW, GREEN)):
        d.ellipse((x + 16 + i * 20, y + 13, x + 28 + i * 20, y + 25), fill=c)
    d.text((x + w / 2 - 40, y + 9), "~/proje", font=SANS_SMALL_B, fill=MUTED)
    visible = lines[-MAX_LINES:]
    ty = y + 44
    for idx, (kind, text) in enumerate(visible):
        tx = x + 20
        if kind == "cmd":
            d.text((tx, ty), "$", font=MONO, fill=GREEN)
            d.text((tx + 22, ty), text, font=MONO, fill=INK)
            end_x = tx + 22 + MONO.getlength(text)
        else:
            colour = YELLOW if kind == "note" else (RED if re.search(r"rejected|error|CONFLICT|failed", text) else MUTED)
            d.text((tx, ty), text, font=MONO, fill=colour)
            end_x = tx + MONO.getlength(text)
        if cursor_on and idx == len(visible) - 1 and kind == "cmd":
            d.rectangle((end_x + 3, ty + 3, end_x + 13, ty + 22), fill=INK)
        ty += LINE_H


def draw_subtitle(d: ImageDraw.ImageDraw, text: str) -> None:
    if not text:
        return
    lines = wrap(text, SANS, W - 140)[:2]
    box_h = 14 + 24 * len(lines)
    top = H - 18 - box_h
    d.rounded_rectangle((60, top, W - 60, H - 18), 8, fill=(0, 0, 0))
    for i, line in enumerate(lines):
        d.text(((W - SANS.getlength(line)) / 2, top + 7 + 24 * i), line, font=SANS, fill=INK)


def render_answer(spec: dict, clip: dict, audio_len: float):
    total = max(audio_len + 2.0, 8.0)
    events = build_timeline(spec["steps"], total)
    subs = subtitle_chunks(spec["narration"], audio_len, 0.5)
    for f in range(int(total * FPS)):
        t = f / FPS
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        draw_chrome(d, clip["id"], clip["category"], spec["title"])
        lines = []
        for start, kind, text, dur in events:
            if t < start:
                break
            shown = text if kind != "cmd" or dur == 0 else text[: int(len(text) * min(1.0, (t - start) / dur))]
            lines.append((kind, shown))
        draw_terminal(d, lines or [("cmd", "")], cursor_on=int(t * 2) % 2 == 0)
        draw_subtitle(d, next((s for a, b, s in subs if a <= t < b), ""))
        yield img
    return total


def render_loop(spec: dict, total: float):
    n = int(total * FPS)
    for f in range(n):
        phase = f / n  # 0..1, identical first/last frame -> seamless loop
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((40, 22, 196, 52), 6, fill=(60, 20, 22), outline=RED)
        d.rectangle((52, 34, 64, 38), fill=RED)
        d.rectangle((56, 30, 60, 42), fill=RED)
        d.text((72, 26), "GIT TRİYAJ", font=SANS_SMALL_B, fill=(255, 210, 205))
        pulse = 0.5 + 0.5 * math.cos(2 * math.pi * phase * total)  # once per second
        red = tuple(int(c * (0.55 + 0.45 * pulse)) for c in RED)
        label = "TRİYAJ"
        d.text(((W - BIG_B.getlength(label)) / 2, 140), label, font=BIG_B, fill=red)
        # ECG trace scrolling left, one beat per second
        pts = []
        for x in range(60, W - 60, 3):
            u = ((x - 60) / 220 + phase * total) % 1.0
            y = 0.0
            if 0.40 < u < 0.44:
                y = -(u - 0.40) / 0.04 * 70
            elif 0.44 <= u < 0.50:
                y = -70 + (u - 0.44) / 0.06 * 110
            elif 0.50 <= u < 0.54:
                y = 40 - (u - 0.50) / 0.04 * 40
            pts.append((x, 330 + y))
        d.line(pts, fill=GREEN, width=3)
        msg = "Sakin ol, commit'ler kolay kolay ölmez."
        d.text(((W - SANS_B.getlength(msg)) / 2, 420), msg, font=SANS_B, fill=INK)
        sub = "Seni triyaja alıyoruz, doğru klip seçiliyor…"
        d.text(((W - SANS.getlength(sub)) / 2, 462), sub, font=SANS, fill=MUTED)
        yield img


# ---------------------------------------------------------------- encode

def encode(frames, total: float, audio: Path, out: Path, extra_audio: Path | None = None) -> Image.Image:
    tmp = CACHE / f"{out.stem}.video.mp4"
    writer = imageio_ffmpeg.write_frames(
        str(tmp), (W, H), fps=FPS, codec="libx264", quality=None,
        output_params=["-crf", "30", "-preset", "slow"], macro_block_size=1,
    )
    writer.send(None)
    last = None
    for img in frames:
        writer.send(img.tobytes())
        last = img
    writer.close()
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-i", str(tmp), "-i", str(audio)]
    if extra_audio:
        cmd += ["-i", str(extra_audio), "-filter_complex",
                "[1:a]adelay=400|400,apad[v];[2:a]volume=0.6[b];[v][b]amix=inputs=2:duration=longest[a]",
                "-map", "0:v", "-map", "[a]"]
    else:
        cmd += ["-filter_complex", "[1:a]adelay=500|500,apad[a]", "-map", "0:v", "-map", "[a]"]
    cmd += ["-c:v", "copy", "-c:a", "aac", "-b:a", "64k", "-ac", "1", "-t", f"{total:.2f}",
            "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True)
    tmp.unlink(missing_ok=True)
    return last


def narration_audio(clip_id: str, text: str, voice: str, rate: str) -> Path:
    recorded = VOICE_DIR / f"{clip_id}.mp3"
    return recorded if recorded.exists() else tts(text, voice, rate)


def build(clip_id: str, spec: dict, clip: dict, voice: str, rate: str) -> None:
    audio = narration_audio(clip_id, spec["narration"], voice, rate)
    alen = duration(audio)
    out = OUT / f"{clip_id}.mp4"
    if spec.get("loop"):
        total = float(spec["duration"])
        beep = heartbeat_wav(total, CACHE / "heartbeat.wav")
        last = encode(render_loop(spec, total), total, audio, out, extra_audio=beep)
    else:
        total = max(alen + 2.0, 8.0)
        last = encode(render_answer(spec, clip, alen), total, audio, out)
    (OUT / f"{clip_id}.txt").write_text(spec["narration"] + "\n", encoding="utf-8", newline="\n")
    poster = last.copy()
    if not spec.get("loop"):  # full terminal, no subtitle box
        poster = Image.new("RGB", (W, H), BG)
        events = build_timeline(spec["steps"], 99)
        d = ImageDraw.Draw(poster)
        draw_chrome(d, clip["id"], clip["category"], spec["title"])
        draw_terminal(d, [(k, t) for _, k, t, _ in events], cursor_on=False)
    poster.save(OUT / f"{clip_id}.jpg", quality=80)
    source = "kayıt" if audio.parent == VOICE_DIR else "tts"
    print(f"{clip_id}: {total:.1f} s, {out.stat().st_size / 1024:.0f} KB ({source})")


def main(argv=None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--only", nargs="*")
    p.add_argument("--list-voices", action="store_true")
    p.add_argument("--sample", help="clip id whose narration is voiced with each of --voices (audio only)")
    p.add_argument("--voices", nargs="*", default=[])
    args = p.parse_args(argv)
    scripts = json.loads(SCRIPTS.read_text(encoding="utf-8"))
    global ELEVEN_MODEL
    ELEVEN_MODEL = scripts.get("eleven_model", ELEVEN_MODEL)
    if args.list_voices:
        list_voices()
        return 0
    if args.sample:
        out_dir = CACHE / "samples"
        out_dir.mkdir(parents=True, exist_ok=True)
        for i, v in enumerate(args.voices, 1):
            src = tts(scripts["clips"][args.sample]["narration"], v, scripts["rate"])
            dst = out_dir / f"{args.sample}-{i}-{v.replace(':', '_')}.mp3"
            dst.write_bytes(src.read_bytes())
            print(dst)
        return 0
    catalog = {c["id"]: c for c in json.loads(CATALOG.read_text(encoding="utf-8"))["clips"]}
    OUT.mkdir(exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    ids = args.only or list(catalog)
    missing = [i for i in ids if i not in scripts["clips"]]
    if missing:
        raise SystemExit(f"no script for: {missing}")
    for cid in ids:
        build(cid, scripts["clips"][cid], catalog[cid], scripts["voice"], scripts["rate"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
