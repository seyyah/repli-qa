#!/usr/bin/env python3
"""
İLK SÜRÜM (kullanılmıyor — sesler fazla robotik bulundu, yerine uret_klipler_gemini.py).
Klip üretici: catalog.json'daki her klibi iki karakterin sesiyle mp3'e çevirir.

    pip install edge-tts
    python3 tools/uret_klipler.py            # eksik klipleri üretir
    python3 tools/uret_klipler.py --force    # hepsini yeniden üretir
    python3 tools/uret_klipler.py --only CAMASIR,BEKLEME

Çıktı: klipler/<karakter>/<CLIP_ID>.mp3 + aynı adla .txt transkript
       klipler/<karakter>/BEKLEME.mp3 (bekleme döngüsü)
Sesler: Microsoft Edge nöral TTS (tr-TR-EmelNeural / tr-TR-AhmetNeural), internet gerekir.
"""

import argparse
import asyncio
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Karakterlere biraz kişilik: Hayriye biraz hızlı ve tiz, Nizamettin ağır ve pes
PROSODY = {
    "hayriye": {"rate": "+6%", "pitch": "+4Hz"},
    "nizamettin": {"rate": "-6%", "pitch": "-6Hz"},
}


async def synth(text: str, voice: str, out: Path, rate: str, pitch: str):
    import edge_tts
    await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(out))


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", default="", help="virgülle ayrılmış clip_id listesi")
    args = ap.parse_args()
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Önce: pip install edge-tts")

    cat = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    only = {x.strip().upper() for x in args.only.split(",") if x.strip()}
    jobs = []
    for key, ch in cat["characters"].items():
        d = ROOT / "klipler" / key
        d.mkdir(parents=True, exist_ok=True)
        items = [(c["clip_id"], c["text"][key]) for c in cat["clips"]] + [("BEKLEME", ch["loop_text"])]
        for cid, text in items:
            if only and cid not in only:
                continue
            mp3 = d / f"{cid}.mp3"
            (d / f"{cid}.txt").write_text(text + "\n", encoding="utf-8")
            if mp3.exists() and not args.force:
                continue
            jobs.append((cid, key, text, ch["voice"], mp3))

    print(f"{len(jobs)} klip üretilecek...")
    for i, (cid, key, text, voice, mp3) in enumerate(jobs, 1):
        p = PROSODY.get(key, {"rate": "+0%", "pitch": "+0Hz"})
        for attempt in range(3):
            try:
                await synth(text, voice, mp3, p["rate"], p["pitch"])
                break
            except Exception as e:  # ağ hatası: kısa bekleyip tekrar dene
                if attempt == 2:
                    print(f"  ! {key}/{cid} üretilemedi: {e}")
                await asyncio.sleep(1.5)
        print(f"  [{i}/{len(jobs)}] {key}/{cid}.mp3")
    print("Bitti. Klipler: klipler/<karakter>/")


if __name__ == "__main__":
    asyncio.run(main())
