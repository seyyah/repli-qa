#!/usr/bin/env python3
"""Çevrimdışı damıtma, adım 2: picks.json'daki elle seçilmiş aralıklardan catalog.json üretir.

Adım 1 (aday arama + transkript indirme) yt-dlp araması ve youtube-transcript-api ile yapıldı;
ham transkriptler repoya konmaz, yalnızca klip aralığına düşen kısım katalogda saklanır.

Kullanım: python tools/build_catalog.py <ham_transkript_klasoru>
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
raw_dir = sys.argv[1]

videos = {}
for path in glob.glob(os.path.join(raw_dir, "*.json")):
    for cand in json.load(open(path, encoding="utf-8"))["cands"]:
        videos[cand["id"]] = cand

picks = json.load(open(os.path.join(HERE, "picks.json"), encoding="utf-8"))
clips = []
for pick in picks["clips"]:
    video = videos[pick["video_id"]]
    start, end = pick["start_s"], pick["end_s"]
    assert 10 <= end - start <= 60, f"{pick['clip_id']}: süre {end - start} sn"
    # Ortası aralığa düşen altyazı satırları klibin transkriptidir.
    lines = [s["t"] for s in video["segs"] if start <= s["s"] + s["d"] / 2 <= end]
    text = re.sub(r"\[(Müzik|Music)\]", "", " ".join(lines).replace("\n", " "))
    clips.append({
        "clip_id": pick["clip_id"],
        "title": pick["title"],
        "source_url": f"https://www.youtube.com/watch?v={pick['video_id']}",
        "video_id": pick["video_id"],
        "channel": pick.get("channel") or video["channel"],
        "video_title": video["title"],
        "start_s": start,
        "end_s": end,
        "transcript": re.sub(r"\s+", " ", text).strip(),
        "tags": pick["tags"],
    })

out = {"fallback_clip_id": picks["fallback_clip_id"], "clips": clips}
with open(os.path.join(HERE, "..", "catalog.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
    f.write("\n")
print(f"{len(clips)} klip yazıldı")
