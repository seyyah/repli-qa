"""Klip üretici: clips/catalog.json → clips/<ID>.mp4 (seslendirme + terminal görünümlü video).

Kullanım:  pip install -r tools/requirements-tools.txt   (ffmpeg PATH'te olmalı)
           python tools/make_clips.py            # hepsi
           python tools/make_clips.py RESET_HARD_01 WAIT_LOOP
Üretilen mp4'ler repoya commit'lenir; uygulamayı çalıştırmak için bu betik gerekmez.
"""

from __future__ import annotations

import asyncio
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent.parent
CATALOG = json.loads((ROOT / "clips" / "catalog.json").read_text(encoding="utf-8"))
OUT = ROOT / "clips"
VOICE, LOOP_VOICE = "tr-TR-AhmetNeural", "tr-TR-EmelNeural"
W, H = 960, 540
FONT_UI = "C\\:/Windows/Fonts/segoeuib.ttf"
FONT_MONO = "C\\:/Windows/Fonts/consola.ttf"


def tts(text: str, voice: str, path: Path, rate: str = "+0%") -> float:
    asyncio.run(edge_tts.Communicate(text, voice, rate=rate).save(str(path)))
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                           capture_output=True, text=True, check=True)
    return float(probe.stdout.strip())


def write(tmp: Path, name: str, text: str) -> str:
    p = tmp / name
    p.write_text(text, encoding="utf-8")
    return p.as_posix().replace(":", "\\:")


def text_filter(file: str, font: str, size: int, color: str, x: str, y: str, enable: str = "1") -> str:
    return (f"drawtext=fontfile='{font}':textfile='{file}':fontsize={size}:fontcolor={color}"
            f":x={x}:y={y}:line_spacing=10:enable='{enable}'")


def render_clip(clip: dict, tmp: Path) -> None:
    audio = tmp / f"{clip['id']}.mp3"
    # speech: okunuşa göre yazılmış metin (semboller ve İngilizce terimler Türkçe sesi bozuyordu)
    dur = tts(clip.get("speech", clip["transcript"]), VOICE, audio, rate="-6%") + 0.8
    lines = [ln for ln in clip.get("command", "").splitlines() if ln.strip()]
    f = [
        "drawbox=x=0:y=0:w=iw:h=56:color=0x161b22:t=fill",
        "drawbox=x=24:y=22:w=14:h=14:color=0xff5f56:t=fill",
        "drawbox=x=46:y=22:w=14:h=14:color=0xffbd2e:t=fill",
        "drawbox=x=68:y=22:w=14:h=14:color=0x27c93f:t=fill",
        text_filter(write(tmp, "hdr.txt", f"GIT ACİL SERVİS  ·  {clip['category']}"), FONT_UI, 22, "0xf85149", "100", "16"),
        text_filter(write(tmp, "title.txt", clip["title"]), FONT_UI, 40, "white", "48", "92"),
        "drawbox=x=40:y=170:w=iw-80:h=300:color=0x010409:t=fill",
    ]
    step = max(1.0, (dur * 0.5) / max(1, len(lines)))
    for i, line in enumerate(lines[:7]):
        prompt = "  " if line.startswith("#") else "$ "
        fn = write(tmp, f"l{i}.txt", prompt + line)
        color = "0x8b949e" if line.startswith("#") else "0x3fb950"
        f.append(text_filter(fn, FONT_MONO, 28, color, "64", str(196 + i * 40), f"gte(t,{0.6 + i * step:.2f})"))
    if not lines:
        f.append(text_filter(write(tmp, "nocmd.txt", "# komut yok — sadece dinle"), FONT_MONO, 28, "0x8b949e", "64", "196"))
    f += [
        text_filter(write(tmp, "id.txt", clip["id"]), FONT_MONO, 20, "0x6e7681", "48", "490"),
        f"drawbox=x=0:y=ih-8:w=iw*t/{dur:.2f}:h=8:color=0xf85149:t=fill",
    ]
    encode(tmp, audio, dur, ",".join(f), OUT / f"{clip['id']}.mp4")


def render_wait_loop(loop: dict, tmp: Path) -> None:
    audio = tmp / "loop.mp3"
    speech = tts(loop.get("speech", loop["transcript"]), LOOP_VOICE, audio, rate="-10%")
    dur = math.ceil((speech + 2.0) / 8) * 8  # 8 sn'nin katı: döngü başa sararken daire zıplamaz
    # 8 sn'lik nefes döngüsü: 0–4 sn daire büyür (nefes al), 4–8 sn küçülür (nefes ver).
    # drawbox boyutu yalnız bir kez hesaplar; geq her karede T ile yeniden çizer.
    inside = "lte(hypot(X-W/2,Y-H/2+30),85-55*cos(2*PI*T/8))"
    f = [
        "format=rgb24",
        f"geq=r='if({inside},31,13)':g='if({inside},111,17)':b='if({inside},235,23)'",
        "format=yuv420p",
        text_filter(write(tmp, "in.txt", "nefes al…"), FONT_UI, 34, "white", "(w-text_w)/2", "h-130", "lt(mod(t,8),4)"),
        text_filter(write(tmp, "out.txt", "nefes ver…"), FONT_UI, 34, "white", "(w-text_w)/2", "h-130", "gte(mod(t,8),4)"),
        text_filter(write(tmp, "hdr.txt", "GIT ACİL SERVİS  ·  sıradasın, sakin ol"), FONT_UI, 22, "0xf85149", "(w-text_w)/2", "28"),
        text_filter(write(tmp, "tip.txt", "Hiçbir komut çalıştırma — özellikle force push."), FONT_UI, 22, "0x8b949e", "(w-text_w)/2", "h-70"),
    ]
    encode(tmp, audio, dur, ",".join(f), OUT / "WAIT_LOOP.mp4")


def encode(tmp: Path, audio: Path, dur: float, vf: str, out: Path) -> None:
    script = tmp / "vf.txt"
    script.write_text(vf, encoding="utf-8")
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c=0x0d1117:s={W}x{H}:r=24:d={dur:.2f}",
           "-i", str(audio), "-/filter:v", str(script), "-map", "0:v", "-map", "1:a",
           "-af", "apad", "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "slow", "-crf", "30",
           "-tune", "stillimage", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart",
           str(out)]
    subprocess.run(cmd, check=True)
    print(f"{out.name}: {dur:.1f} sn, {out.stat().st_size // 1024} KB")


def main(only: list[str]) -> None:
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d)
        if not only or "WAIT_LOOP" in only:
            render_wait_loop(CATALOG["wait_loop"], tmp)
        for clip in CATALOG["clips"]:
            if not only or clip["id"] in only:
                render_clip(clip, tmp)


if __name__ == "__main__":
    main(sys.argv[1:])
