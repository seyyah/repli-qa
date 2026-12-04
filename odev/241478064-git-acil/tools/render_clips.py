#!/usr/bin/env python3
"""Klip üretim hattı: catalog.json → (TTS wav) + terminal animasyonu → clips/media/<ID>.mp4

Kullanım: python tools/render_clips.py <wav_klasoru>
- Ses: Windows OneCore tr-TR (Tolga) ile üretilen <ID>.wav dosyaları (tools/tts.ps1)
- Görüntü: tools/clip_render.html, Playwright (Chromium) ile 960x540 kaydedilir
- Birleştirme: ffmpeg (imageio-ffmpeg) → H.264 + AAC mp4
"""
import json, shutil, subprocess, sys, tempfile, time, wave
from pathlib import Path
import imageio_ffmpeg
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()


def main(wav_dir: Path) -> None:
    cat = json.loads((ROOT / "clips" / "catalog.json").read_text(encoding="utf-8"))
    out_dir = ROOT / "clips" / "media"; out_dir.mkdir(parents=True, exist_ok=True)
    page_url = (ROOT / "tools" / "clip_render.html").as_uri()
    with sync_playwright() as p:
        b = p.chromium.launch()
        for clip in [cat["loop"]] + cat["clips"]:
            wav = wav_dir / f"{clip['id']}.wav"
            with wave.open(str(wav)) as w:
                dur_ms = int(w.getnframes() / w.getframerate() * 1000) + 600
            tmp = Path(tempfile.mkdtemp())
            ctx = b.new_context(viewport={"width": 960, "height": 540}, record_video_dir=str(tmp),
                                record_video_size={"width": 960, "height": 540})
            pg = ctx.new_page()
            pg.add_init_script(f"window.CLIP = {json.dumps(clip, ensure_ascii=False)}; window.DUR = {dur_ms};")
            pg.goto(page_url)
            time.sleep(dur_ms / 1000 + 0.3)
            ctx.close()
            webm = next(tmp.glob("*.webm"))
            out = out_dir / f"{clip['id']}.mp4"
            # kayıt başındaki boş sayfa karesini atla, sesi ekle, süreyi sese eşitle
            subprocess.run([FF, "-y", "-loglevel", "error", "-ss", "0.25", "-i", str(webm), "-i", str(wav),
                            "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "30",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-t", f"{dur_ms/1000:.2f}",
                            "-movflags", "+faststart", str(out)], check=True)
            shutil.rmtree(tmp, ignore_errors=True)
            print(clip["id"], f"{dur_ms/1000:.1f}s", f"{out.stat().st_size//1024} KB")
        b.close()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
