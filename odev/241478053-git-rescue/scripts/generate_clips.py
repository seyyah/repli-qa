"""Özgün terminal klipleri. Pillow, imageio-ffmpeg ve isteğe bağlı edge-tts."""
import argparse
import asyncio
import json
import math
import os
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "static" / "clips"
WORK = ROOT / ".media-tmp"
WIDTH, HEIGHT, FPS = 960, 540, 12
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()


def font(size, bold=False, mono=False):
    windows = Path(os.getenv("WINDIR", "C:/Windows")) / "Fonts"
    family = "Mono" if mono else "Sans"
    weight = "-Bold" if bold else ""
    windows_name = "consola.ttf" if mono else ("segoeuib.ttf" if bold else "segoeui.ttf")
    for name in (windows / windows_name,
                 Path(f"/usr/share/fonts/truetype/dejavu/DejaVu{family}{weight}.ttf")):
        if name.exists():
            return ImageFont.truetype(str(name), size)
    return ImageFont.truetype(f"DejaVu{family}{weight}.ttf", size)


MONO = font(25, mono=True)
SMALL = font(18, mono=True)
TITLE = font(50, bold=True)
BODY = font(29)


def wrap(text, face, width):
    lines = [""]
    for word in text.split():
        test = (lines[-1] + " " + word).strip()
        if face.getlength(test) > width and lines[-1]:
            lines.append(word)
        else:
            lines[-1] = test
    return "\n".join(lines)


def frame(clip, step, progress, waiting=False):
    img = Image.new("RGB", (WIDTH, HEIGHT), "#131b16")
    draw = ImageDraw.Draw(img)
    for x in range(20, WIDTH, 32):
        for y in range(18, HEIGHT, 32):
            draw.point((x, y), "#405447")
    draw.rounded_rectangle((34, 31, 926, 510), 18, fill="#18221b", outline="#475c4c", width=2)
    draw.line((35, 89, 925, 89), fill="#475c4c", width=2)
    for i, color in enumerate(("#ffb779", "#75887a", "#a5ef98")):
        x = 57 + 19 * i
        draw.ellipse((x, 53, x + 9, 62), fill=color)
    draw.text((131, 47), "git/rescue  ›  " + clip["category"], font=SMALL, fill="#b9cbbb")
    draw.text((62, 108), "GİT ACİL SERVİSİ" if waiting else
              ("SORUN  /  01", "ADIM  /  02", "KONTROL  /  03")[step], font=SMALL, fill="#ffb779")
    draw.text((62, 135), clip["title"], font=TITLE, fill="#e8f5e8")
    if waiting:
        nodes = [(123, 306), (299, 306), (478, 251), (656, 306), (837, 306)]
        draw.line(nodes, fill="#445b4a", width=4)
        for index, (x, y) in enumerate(nodes):
            distance = abs((progress * len(nodes) - index + 2.5) % 5 - 2.5)
            radius = 11 + round(max(0, 1 - distance) * 11)
            draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                         fill="#a5ef98" if distance < .55 else "#2b4331",
                         outline="#a5ef98", width=2)
        draw.text((62, 403), clip["transcript"], font=BODY, fill="#c7d9ca")
    else:
        draw.multiline_text((62, 218), wrap(clip["segments"][step], BODY, 830),
                            font=BODY, spacing=10, fill="#c7d9ca")
        draw.rounded_rectangle((61, 370, 899, 434), 9, fill="#101813", outline="#3e5546")
        command = "> " + clip["commands"][min(step, len(clip["commands"]) - 1)]
        draw.text((78, 388), command, font=MONO, fill="#a5ef98")
    draw.rounded_rectangle((61, 471, 899, 479), 4, fill="#3b5141")
    head = max(4, round(838 * progress))
    draw.rounded_rectangle((61, 471, 61 + head, 479), 4, fill="#a5ef98")
    return img


async def produce_audio(clip):
    import edge_tts

    wavs = []
    for i, line in enumerate(clip["segments"]):
        stem = WORK / f'{clip["clip_id"]}-{i}'
        mp3 = stem.with_suffix(".mp3")
        wav = stem.with_suffix(".wav")
        speech = edge_tts.Communicate(line, "tr-TR-AhmetNeural", rate="+14%")
        await asyncio.wait_for(speech.save(str(mp3)), timeout=25)
        # Her ses parçasını sekiz saniyelik altyazı ve terminal adımına sığdır.
        with subprocess.Popen(
            [FFMPEG, "-v", "error", "-i", str(mp3), "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
            stdout=subprocess.PIPE,
        ) as process:
            raw, _ = process.communicate()
            if process.returncode or not raw:
                raise RuntimeError(f"Ses okunamadı: {mp3}")
        tempo = max(1.0, len(raw) / (48000 * 7.75))
        subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(mp3), "-af",
                        f"atempo={tempo:.4f},apad", "-t", "8", "-ar", "24000", "-ac", "1", str(wav)],
                       check=True)
        wavs.append(wav)
    concat = WORK / f'{clip["clip_id"]}.txt'
    concat.write_text("".join(f"file '{p.name}'\n" for p in wavs), encoding="utf-8")
    return ["-f", "concat", "-safe", "1", "-i", str(concat), "-c:a", "aac", "-b:a", "64k"]


def stamp(seconds):
    return f"00:{seconds // 60:02d}:{seconds % 60:02d}.000"


async def make_clip(clip, with_speech):
    clip_id, duration = clip["clip_id"], clip["duration"]
    waiting = clip_id == "waiting-loop"
    segments = clip["segments"]
    seconds = duration // len(segments)
    audio = await produce_audio(clip) if with_speech and not waiting else []
    captions = ["WEBVTT", ""]
    for i, line in enumerate(segments):
        captions.extend([f"{stamp(i * seconds)} --> {stamp((i+1) * seconds)}", line, ""])
    (OUT / f"{clip_id}.vtt").write_text("\n".join(captions), encoding="utf-8")
    frame(clip, 0, .1, waiting).save(OUT / f"{clip_id}.webp", quality=88)
    output = OUT / f"{clip_id}.mp4"
    staged = WORK / output.name
    command = [FFMPEG, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
               "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-", *audio,
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "25", "-preset", "fast",
               "-movflags", "+faststart", str(staged)]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        for i in range(duration * FPS):
            step = min(len(segments) - 1, math.floor(i / (seconds * FPS)))
            image = frame(clip, step, i / (duration * FPS), waiting)
            process.stdin.write(image.tobytes())
        process.stdin.close()
        if process.wait():
            raise RuntimeError(f"Klip kodlanamadı: {clip_id}")
    shutil.move(staged, output)
    print(f"{clip_id}: {duration} s" + (" + Türkçe ses" if audio else ""), flush=True)


async def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--speech", action="store_true", help="Türkçe sentezli ses ekle")
    parser.add_argument("--clip", action="append", help="Yalnızca belirtilen klip kimliklerini üret")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(exist_ok=True)
    clips = json.loads((ROOT / "clips.json").read_text(encoding="utf-8"))
    if args.clip and set(args.clip) - {clip["clip_id"] for clip in clips}:
        parser.error("Katalogda bulunmayan klip kimliği")
    # Ağ ve kodlama yükünü sınırlamak için klipler sırayla üretilir.
    for clip in clips:
        if not args.clip or clip["clip_id"] in args.clip:
            await make_clip(clip, args.speech)


if __name__ == "__main__":
    asyncio.run(main())
