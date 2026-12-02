#!/usr/bin/env python3
"""
Reproducible generator for Git Acil Servis original audio (.wav),
transcript (.txt), and poster (.svg) clip assets.
Zero external dependencies (Python 3.11+ stdlib only).
"""

import json
import math
import struct
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / "catalog.json"
MEDIA_DIR = ROOT / "media"
SAMPLE_RATE = 16000


def synthesize_wav(path: Path, tones: list[int], duration_sec: float, is_loop: bool = False) -> None:
    """Synthesize a crisp, pleasant retro-terminal chime or pulse loop as PCM WAV."""
    total_samples = int(SAMPLE_RATE * duration_sec)
    seg_len = max(1, total_samples // max(1, len(tones)))
    frames = bytearray()

    for i in range(total_samples):
        t = i / SAMPLE_RATE
        seg_idx = min(len(tones) - 1, i // seg_len)
        freq = tones[seg_idx]
        local_t = (i % seg_len) / SAMPLE_RATE
        seg_dur = seg_len / SAMPLE_RATE

        if is_loop:
            # Soft sonar EKG heartbeat pulse every 1.5s
            beat_pos = t % 1.5
            env = math.exp(-beat_pos * 5.0) * 0.45 if beat_pos < 0.6 else 0.04
            val = math.sin(2 * math.pi * freq * t) + 0.35 * math.sin(2 * math.pi * (freq * 1.5) * t)
        else:
            # Smooth ADSR envelope per note
            attack = min(1.0, local_t / 0.02)
            release = min(1.0, max(0.0, (seg_dur - local_t) / 0.08))
            env = attack * release * 0.40
            val = math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(4 * math.pi * freq * t)

        sample = max(-32767, min(32767, int(val * env * 18000)))
        frames.extend(struct.pack("<h", sample))

    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(bytes(frames))


def build_svg_poster(clip: dict, cat_name: str) -> str:
    """Generate a crisp dark-terminal poster SVG for each clip."""
    palette = {
        "commit-rescue": ("#10231b", "#34d399"),
        "branch-conflict": ("#241c10", "#fbbf24"),
        "stash-secrets": ("#26131c", "#fb7185"),
        "remote-sync": ("#111e2e", "#60a5fa"),
        "loop": ("#191724", "#c084fc"),
        "fallback": ("#221414", "#f87171"),
    }
    bg, accent = palette.get(clip["category"], ("#18181b", "#a1a1aa"))
    cmd_preview = (clip["commands"][0] if clip.get("commands") else "git status")[:42]
    # Escape XML chars safely
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
  <defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{bg}"/>
      <stop offset="100%" stop-color="#0b0d10"/>
    </linearGradient>
  </defs>
  <rect width="640" height="360" fill="url(#g)" rx="12"/>
  <rect x="20" y="20" width="600" height="320" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="2" rx="10"/>
  <circle cx="48" cy="48" r="7" fill="#ef4444"/>
  <circle cx="70" cy="48" r="7" fill="#f59e0b"/>
  <circle cx="92" cy="48" r="7" fill="#10b981"/>
  <text x="596" y="54" text-anchor="end" fill="{accent}" font-family="monospace" font-size="16" font-weight="bold">{esc(clip["id"])}</text>
  <text x="42" y="108" fill="{accent}" font-family="sans-serif" font-size="16" font-weight="600">{esc(cat_name)}</text>
  <text x="42" y="152" fill="#f8fafc" font-family="sans-serif" font-size="24" font-weight="700">{esc(clip["title"][:38])}</text>
  <rect x="42" y="210" width="556" height="58" rx="8" fill="#090b0f" stroke="{accent}" stroke-opacity="0.4"/>
  <text x="60" y="246" fill="{accent}" font-family="monospace" font-size="18">$ {esc(cmd_preview)}</text>
  <text x="42" y="312" fill="#94a3b8" font-family="monospace" font-size="14">112 GIT ACIL SERVIS · {clip["duration"]:.1f}s</text>
</svg>
"""


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_map = {c["id"]: c["name"] for c in catalog["categories"]}
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)

    for clip in catalog["clips"]:
        cid = clip["id"]
        wav_path = MEDIA_DIR / f"{cid}.wav"
        txt_path = MEDIA_DIR / f"{cid}.txt"
        svg_path = MEDIA_DIR / f"{cid}.svg"

        synthesize_wav(
            wav_path,
            clip.get("tone_hz", [440, 523]),
            float(clip.get("duration", 3.5)),
            is_loop=(cid == catalog["waitClipId"]),
        )
        txt_content = (
            f"[{cid}] {clip['title']}\n"
            f"Kategori: {cat_map.get(clip['category'], clip['category'])}\n\n"
            f"{clip['transcript']}\n\n"
            f"Kurtarma Komutları:\n" + "\n".join(f"$ {c}" for c in clip.get("commands", [])) + "\n"
        )
        txt_path.write_text(txt_content, encoding="utf-8")
        svg_path.write_text(build_svg_poster(clip, cat_map.get(clip["category"], clip["category"])), encoding="utf-8")

    print(f"[OK] {len(catalog['clips'])} klip için .wav, .txt ve .svg dosyaları üretildi: {MEDIA_DIR}")


if __name__ == "__main__":
    main()

