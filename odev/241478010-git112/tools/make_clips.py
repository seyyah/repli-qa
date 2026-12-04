"""manifest.json'daki her klibin transkriptini Windows TTS (tr-TR) ile clips/audio/<id>.wav dosyasına çevirir.

Kullanım: python tools/make_clips.py   (yalnızca Windows; ses dosyaları repoda hazır geldiği için kurulumda gerekmez)
"""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "clips" / "manifest.json"
OUT = ROOT / "clips" / "audio"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    clips = json.loads(MANIFEST.read_text(encoding="utf-8"))["clips"]
    for clip in clips:
        target = OUT / f"{clip['id']}.wav"
        text = clip["transcript"]
        if clip.get("repeat"):  # bekleme döngüsü: biraz daha uzun olsun
            text = text + " ... " + text
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
             str(ROOT / "tools" / "tts.ps1"), "-Text", text, "-Out", str(target)],
            check=True,
        )
        print(f"ok  {target.name}  {target.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
