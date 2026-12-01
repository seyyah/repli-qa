"""Print dev-set queries the keyword layer gets wrong or leaves undecided (tuning aid).

Only tests/dev_queries.json is used here; the golden set is never used for tuning.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src.catalog import load_catalog  # noqa: E402
from src.guard import check  # noqa: E402
from src.keywords import decide, score  # noqa: E402
from src.textnorm import normalize  # noqa: E402

cat = load_catalog()
dev = json.loads(Path("tests/dev_queries.json").read_text(encoding="utf-8"))
for case in dev:
    norm = normalize(case["query"])
    hit = check(norm)
    if hit:
        got, scores = hit.clip_id, "guard"
    else:
        scores = score(norm, cat)
        d = decide(scores)
        got = d[0] if d else None
    mark = "OK " if got == case["expected_clip"] else ("-- " if got is None else "XX ")
    if mark != "OK ":
        print(mark, case["expected_clip"], got, scores[:3] if scores != "guard" else scores, "|", case["query"])
