
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SOURCE_URLS = {
    "kneading": "https://www.pexels.com/video/calico-cat-kneading-blanket-on-cozy-sofa-29376375/",
    "slow_blink": "https://pin.it/F2Ikv86iC",
    "tail_swishing": "https://pin.it/5ZoLzUzQW",
    "purring": "https://pin.it/7xSKvW78S",
    "belly_showing": "https://pin.it/6kGTpsNnS",
    "zoomies": "https://pin.it/6O2FxA1cX",
    "licking": "https://pin.it/2SbDL4OAn",
    "flattened_ears": None,
    "self_grooming": "https://pin.it/7HvaeygTH",
    "rubbing": "https://pin.it/3isgQwKDN",
    "box_hiding": "https://pin.it/1Towrxa7J",
    "yawning": "https://pin.it/4fYQ0zOb2",
    "waiting": "https://pin.it/59g85whMc",
    "fallback": "https://pin.it/6Y3IH8dI7"
}

DURATIONS = {
    "kneading": 20.30,
    "slow_blink": 13.44,
    "tail_swishing": 15.23,
    "purring": 5.96,
    "belly_showing": 16.30,
    "zoomies": 6.43,
    "licking": 15.85,
    "flattened_ears": 9.16,
    "self_grooming": 32.99,
    "rubbing": 13.88,
    "box_hiding": 6.50,
    "yawning": 10.43,
    "fallback": 14.23,
    "waiting": 8.03
}

with (BASE_DIR / "clips.json").open(
    encoding="utf-8"
) as file:
    clips = json.load(file)

catalog = []

for clip in clips:
    cid = clip["clip_id"]

    entry = {
        "clip_id": cid,
        "source_url": SOURCE_URLS.get(cid),
        "start_s": 0,
        "end_s": DURATIONS[cid],
        "title": clip["title"],
        "transcript": clip["transcript"],
        "tags": clip["keywords"],
        "category": clip["category"],
        "file": clip["file"],
        "source_range_verified": False,
        "license_verified": False,
        "transcript_type": "educational_description"
    }

    catalog.append(entry)

with (BASE_DIR / "catalog.json").open(
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        catalog,
        file,
        ensure_ascii=False,
        indent=2
    )

print("CatDecoder V2 katalog olusturuldu.")
print(f"Toplam kayit: {len(catalog)}")

educational = [
    c for c in catalog
    if c["clip_id"] not in ("waiting", "fallback")
]

print(f"Egitici klip: {len(educational)}")

for clip in educational:
    duration = clip["end_s"] - clip["start_s"]

    status = (
        "OK" if 10 <= duration <= 60
        else "SURE SINIRI DISINDA"
    )

    print(
        f"{clip['clip_id']}: "
        f"{duration:.2f} sn - {status}"
    )
