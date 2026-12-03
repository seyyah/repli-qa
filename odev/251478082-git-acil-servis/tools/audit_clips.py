#!/usr/bin/env python3
"""Klip denetim aracı: katalogdaki her videoyu ve transkripti bağımsız olarak doğrular.

    python3 tools/audit_clips.py                         # ekrana tablo
    python3 tools/audit_clips.py --write docs/clip_audit.md [--playback docs/playback_check.json]

Kontroller: dosya var/boş değil, MP4 başlığı, ffprobe (süre, codec, piksel formatı, ses akışı),
ffmpeg ile baştan sona çözme (bozuk kare yok), dosya içeriğinin benzersizliği (SHA-256),
orta karenin benzersizliği, transkriptin kliple eşleşmesi (başlık + clip_id) ve
transkriptteki komut sayısı. Tarayıcıda oynatma sonucu (tools/check_playback.js) varsa tabloya eklenir.
Gereksinim: ffmpeg/ffprobe (yalnızca bu denetim için).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.contract import Catalog  # noqa: E402

PUBLIC = ROOT / "public"
MIN_S, MAX_S = 30.0, 75.0          # eğitsel klipler için beklenen süre aralığı (kısa: ≤ 75 sn)
WAIT_MIN_S, WAIT_MAX_S = 4.0, 15.0  # bekleme döngüsü


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration:stream=codec_type,codec_name,pix_fmt,width,height,channels,sample_rate",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    data = json.loads(out)
    video = next((s for s in data["streams"] if s["codec_type"] == "video"), {})
    audio = [s for s in data["streams"] if s["codec_type"] == "audio"]
    return {
        "duration": float(data["format"]["duration"]),
        "vcodec": video.get("codec_name"), "pix_fmt": video.get("pix_fmt"),
        "size": f"{video.get('width')}x{video.get('height')}",
        "audio": f"{audio[0]['codec_name']} {audio[0].get('channels')}ch {audio[0].get('sample_rate')}Hz" if audio else "yok",
    }


def decodes_cleanly(path: Path) -> bool:
    res = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
                         capture_output=True, text=True)
    return res.returncode == 0 and not res.stderr.strip()


def middle_frame_hash(path: Path, duration: float) -> str:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{duration / 2:.2f}", "-i", str(path),
                          "-frames:v", "1", "-vf", "scale=64:36", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                         capture_output=True, check=True).stdout
    return hashlib.sha256(raw).hexdigest()


def audit(playback: dict | None = None) -> list[dict]:
    catalog = Catalog.load()
    entries = [(c, False) for c in catalog.clips.values()] + [(catalog.wait_loop, True)]
    rows, file_hashes, frame_hashes = [], {}, {}
    for clip, is_wait in entries:
        video, text = PUBLIC / clip["video"], PUBLIC / clip["transcript"]
        row = {"id": clip["id"], "kind": "bekleme" if is_wait else catalog.category_of(clip["id"]),
               "issues": []}
        if not video.is_file() or video.stat().st_size < 10_000:
            row["issues"].append("video yok veya çok küçük")
            rows.append(row)
            continue
        data = video.read_bytes()
        row["kb"] = len(data) // 1024
        if data[4:8] != b"ftyp":
            row["issues"].append("MP4 başlığı yok")
        row.update(probe(video))
        row["decode"] = decodes_cleanly(video)
        if not row["decode"]:
            row["issues"].append("ffmpeg çözme hatası")
        lo, hi = (WAIT_MIN_S, WAIT_MAX_S) if is_wait else (MIN_S, MAX_S)
        if not lo <= row["duration"] <= hi:
            row["issues"].append(f"süre {row['duration']:.1f} sn aralık dışı ({lo:g}–{hi:g})")
        if row["vcodec"] != "h264" or row["pix_fmt"] != "yuv420p":
            row["issues"].append("tarayıcı uyumlu H.264/yuv420p değil")
        file_hashes.setdefault(hashlib.sha256(data).hexdigest(), []).append(clip["id"])
        frame_hashes.setdefault(middle_frame_hash(video, row["duration"]), []).append(clip["id"])
        if text.is_file():
            transcript = text.read_text(encoding="utf-8")
            row["commands"] = sum(1 for line in transcript.splitlines() if line.strip().startswith("$ "))
            if not is_wait and (clip["title"] not in transcript or clip["id"] not in transcript):
                row["issues"].append("transkript başlık/clip_id ile eşleşmiyor")
        else:
            row["issues"].append("transkript yok")
        if playback is not None:
            result = playback.get(clip["id"])
            row["playback"] = "ok" if result and result.get("ok") else "HATA"
            if row["playback"] != "ok":
                row["issues"].append(f"tarayıcıda oynamadı: {result}")
        rows.append(row)
    for ids in [*file_hashes.values(), *frame_hashes.values()]:
        if len(ids) > 1:
            for row in rows:
                if row["id"] in ids:
                    row["issues"].append(f"içerik şununla aynı: {', '.join(i for i in ids if i != row['id'])}")
    return rows


def render(rows: list[dict], playback: bool) -> str:
    head = "| Klip | Tür | Süre (sn) | KB | Video | Ses | Çözme | $ komut |" + (" Tarayıcı |" if playback else "") + " Sonuç |"
    sep = "|---|---|---:|---:|---|---|---|---:|" + ("---|" if playback else "") + "---|"
    lines = [head, sep]
    for r in rows:
        cells = [f"`{r['id']}`", r["kind"], f"{r.get('duration', 0):.1f}", str(r.get("kb", "—")),
                 f"{r.get('vcodec')}/{r.get('pix_fmt')} {r.get('size')}", r.get("audio", "—"),
                 "ok" if r.get("decode") else "HATA", str(r.get("commands", "—"))]
        if playback:
            cells.append(r.get("playback", "—"))
        cells.append("✅" if not r["issues"] else "❌ " + "; ".join(r["issues"]))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    if not shutil.which("ffprobe") or not shutil.which("ffmpeg"):
        print("ffmpeg/ffprobe bulunamadı.", file=sys.stderr)
        return 2
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", type=Path)
    parser.add_argument("--playback", type=Path, help="tools/check_playback.js çıktısı (JSON)")
    args = parser.parse_args()
    playback = json.loads(args.playback.read_text(encoding="utf-8")) if args.playback else None
    rows = audit(playback)
    table = render(rows, playback is not None)
    print(table)
    failed = [r for r in rows if r["issues"]]
    edu = sum(1 for r in rows if r["kind"] not in ("bekleme", "fallback"))
    summary = (f"\nEğitsel klip: {edu} · fallback: {sum(r['kind'] == 'fallback' for r in rows)} · "
               f"bekleme: {sum(r['kind'] == 'bekleme' for r in rows)} · sorunlu: {len(failed)}")
    print(summary)
    if args.write:
        args.write.write_text(
            "# Klip Denetimi\n\n> `python3 tools/audit_clips.py --write docs/clip_audit.md --playback docs/playback_check.json` "
            "ile otomatik üretilir.\n\n"
            f"Beklenen süre: eğitsel/fallback {MIN_S:g}–{MAX_S:g} sn, bekleme döngüsü {WAIT_MIN_S:g}–{WAIT_MAX_S:g} sn. "
            "İçerik benzersizliği: dosya SHA-256 ve orta kare (64×36 gri) özeti.\n\n"
            + table + "\n" + summary.strip() + "\n", encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
