#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repli-qa | 241478022-git-acil-servis
Klip üretim hattı: `catalog/clips.json`'daki her giriş için
  1) Türkçe sentetik seslendirme (gTTS; çevrimdışı ise pyttsx3/SAPI5'e düşer),
  2) Renkli kart + transkript + (yalnızca bekleme döngüsünde) nokta animasyonu içeren MP4,
  3) Poster kare (.jpg) ve resmi transkript (.txt)
üretir ve `clips/<kategori>/<clip_id>.{mp4,jpg,txt}` olarak kaydeder.

Bu betik SADECE içerik üretimi içindir; `src/router.py` ve `src/server.py` bu
betiğin ürettiği dosyalara ihtiyaç duyar ama kendileri ek bağımlılık gerektirmez.

Kullanım:
    .venv/Scripts/python.exe src/generate_media.py            # eksik/bozuk olanları (yeniden) üretir
    .venv/Scripts/python.exe src/generate_media.py --force    # hepsini yeniden üretir
"""

import re
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLIPS_DIR = ROOT / "clips"
FONT_REGULAR = "C:/Windows/Fonts/arial.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"
VIDEO_SIZE = "1280x720"
BRAND = "GIT-112 ACIL REPO KURTARMA HATTI"

CATEGORY_COLORS = {
    "reset-recovery": "7f1d1d",
    "force-push-recovery": "b91c1c",
    "commit-recovery": "92400e",
    "branch-recovery": "78350f",
    "head-recovery": "1e3a8a",
    "rebase-recovery": "6d28d9",
    "merge-recovery": "065f46",
    "stash-recovery": "0e7490",
    "secret-recovery": "831843",
    "history-rewrite": "374151",
    "cherry-pick-recovery": "b45309",
    "fallback": "1f2937",
    "bekleme-dongusu": "111827",
}


def _safe_text(s: str) -> str:
    """ffmpeg drawtext `text='...'` değerleri içine gömülecek metin: düz kesme
    işareti (') filtergraph sözdizimini bozduğu için tipografik kesme işaretine çevrilir."""
    return s.replace("'", "’")


def _ffmpeg_path(path: str) -> str:
    """ffmpeg filtergraph sözdiziminde kullanılabilecek yol: / ayraç, sürücü ':' kaçışlı."""
    p = str(path).replace("\\", "/")
    if len(p) > 1 and p[1] == ":":
        p = p[0] + "\\:" + p[2:]
    return p


def synth_speech(text: str, out_path: Path) -> str:
    """Türkçe TTS üretir. Önce gTTS (çevrimiçi, doğal Türkçe), başarısız olursa
    pyttsx3/SAPI5'e (çevrimdışı, İngilizce ses) düşer. Döndürülen değer kullanılan motor adıdır."""
    try:
        from gtts import gTTS

        gTTS(text=text, lang="tr").save(str(out_path))
        return "gTTS(tr)"
    except Exception as exc:  # ağ yok / kota vb. -> çevrimdışı motora düş
        print(f"  ! gTTS başarısız ({exc}); pyttsx3/SAPI5'e düşülüyor.", file=sys.stderr)
        import pyttsx3

        engine = pyttsx3.init()
        wav_path = out_path.with_suffix(".wav")
        engine.save_to_file(text, str(wav_path))
        engine.runAndWait()
        engine.stop()
        return "pyttsx3(sapi5-fallback)"


def probe_duration(ffmpeg_exe: str, media_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_exe, "-i", str(media_path), "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="ignore",
    )
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", proc.stderr)
    if not m:
        return 6.0
    h, mnt, s = m.groups()
    return int(h) * 3600 + int(mnt) * 60 + float(s)


def build_video(ffmpeg_exe: str, *, audio_path: Path, out_mp4: Path, title: str,
                 clip_id: str, transcript: str, hexcolor: str, is_loop: bool) -> float:
    audio_duration = probe_duration(ffmpeg_exe, audio_path)
    video_duration = round(audio_duration + 0.9, 2)

    wrapped = "\n".join(textwrap.wrap(transcript, width=36)) or " "
    wrapped_file = out_mp4.with_suffix(".drawtext.txt")
    wrapped_file.write_text(wrapped, encoding="utf-8")

    font_r = _ffmpeg_path(FONT_REGULAR)
    font_b = _ffmpeg_path(FONT_BOLD)
    txt_f = _ffmpeg_path(wrapped_file)

    safe_clip_id = _safe_text(clip_id)
    safe_title = _safe_text(title)
    safe_brand = _safe_text(BRAND)
    filters = [
        f"drawtext=fontfile='{font_b}':text='{safe_clip_id}':fontcolor=white:fontsize=30:"
        f"x=40:y=36:box=1:boxcolor=0x000000@0.35:boxborderw=14",
        f"drawtext=fontfile='{font_r}':textfile='{txt_f}':fontcolor=white:fontsize=42:"
        f"line_spacing=12:x=(w-text_w)/2:y=(h-text_h)/2:box=1:boxcolor=0x000000@0.45:boxborderw=28",
        f"drawtext=fontfile='{font_r}':text='{safe_title}':fontcolor=white@0.85:fontsize=22:"
        f"x=40:y=h-96",
        f"drawtext=fontfile='{font_r}':text='{safe_brand}':fontcolor=white@0.5:fontsize=16:"
        f"x=40:y=h-56",
    ]
    if is_loop:
        # Bekleme döngüsünü belirgin kılan sıralı üç-nokta animasyonu (sağ alt köşe,
        # başlık/marka metinleriyle ve ortalanmış transkript kutusuyla çakışmayacak şekilde).
        for i in range(3):
            lo, hi = i * 0.4, (i + 1) * 0.4
            filters.append(
                f"drawtext=fontfile='{font_b}':text='●':fontcolor=white:fontsize=30:"
                f"x=w-150+{i * 45}:y=h-44:enable='between(mod(t,1.2),{lo},{hi})'"
            )

    vf = ",".join(filters)
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ffmpeg_exe, "-y",
        "-f", "lavfi", "-i", f"color=c=0x{hexcolor}:s={VIDEO_SIZE}:d={video_duration}",
        "-i", str(audio_path),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(out_mp4),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    wrapped_file.unlink(missing_ok=True)
    if proc.returncode != 0 or not out_mp4.is_file() or out_mp4.stat().st_size < 1024:
        raise RuntimeError(f"ffmpeg video üretimi başarısız ({out_mp4.name}):\n{proc.stderr[-2000:]}")
    return video_duration


def extract_poster(ffmpeg_exe: str, mp4_path: Path, poster_path: Path, duration: float) -> None:
    cmd = [
        ffmpeg_exe, "-y", "-ss", f"{duration / 2:.2f}", "-i", str(mp4_path),
        "-frames:v", "1", "-update", "1", str(poster_path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    if proc.returncode != 0 or not poster_path.is_file() or poster_path.stat().st_size < 512:
        raise RuntimeError(f"ffmpeg poster üretimi başarısız ({poster_path.name}):\n{proc.stderr[-1500:]}")


def generate_one(ffmpeg_exe: str, item: dict, *, force: bool, is_loop: bool) -> None:
    clip_id = item["clip_id"]
    category = item["category"]
    transcript = item["transcript"]
    title = item.get("title", clip_id)
    media = item["media"]

    mp4_path = ROOT / media["video"]
    poster_path = ROOT / media["poster"]
    txt_path = ROOT / media["transcript_file"]

    if not force and mp4_path.is_file() and poster_path.is_file() and txt_path.is_file() \
            and mp4_path.stat().st_size > 1024:
        print(f"= {clip_id}: zaten mevcut, atlandı (--force ile yeniden üret).")
        return

    print(f"> {clip_id} ({category}) üretiliyor...")
    tmp_audio = mp4_path.with_suffix(".tmp_audio.mp3")
    tmp_audio.parent.mkdir(parents=True, exist_ok=True)
    engine_used = synth_speech(transcript, tmp_audio)
    audio_file = tmp_audio if tmp_audio.is_file() else tmp_audio.with_suffix(".wav")

    hexcolor = CATEGORY_COLORS.get(category, "1f2937")
    duration = build_video(
        ffmpeg_exe, audio_path=audio_file, out_mp4=mp4_path, title=title,
        clip_id=clip_id, transcript=transcript, hexcolor=hexcolor, is_loop=is_loop,
    )
    poster_path.parent.mkdir(parents=True, exist_ok=True)
    extract_poster(ffmpeg_exe, mp4_path, poster_path, duration)

    txt_path.parent.mkdir(parents=True, exist_ok=True)
    txt_path.write_text(transcript.strip() + "\n", encoding="utf-8")

    for p in (tmp_audio, tmp_audio.with_suffix(".wav")):
        p.unlink(missing_ok=True)

    print(f"  ✓ {clip_id}: {duration:.1f}s video, ses motoru={engine_used}")


def main() -> int:
    force = "--force" in sys.argv

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import catalog
    import imageio_ffmpeg

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    print(f"ffmpeg: {ffmpeg_exe}")

    generate_one(ffmpeg_exe, catalog.LOOP, force=force, is_loop=True)
    for clip in catalog.CLIPS.values():
        generate_one(ffmpeg_exe, clip, force=force, is_loop=False)

    print("\nTüm medya varlıkları hazır: ", CLIPS_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
