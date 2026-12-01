import json
from collections import Counter
from pathlib import Path

from src.catalog import load_catalog, routable_ids

HERE = Path(__file__).parent
GOLDEN = json.loads((HERE / "golden_eval.json").read_text(encoding="utf-8"))
DEV = json.loads((HERE / "dev_queries.json").read_text(encoding="utf-8"))
CATALOG = load_catalog()


def test_golden_min_size():
    assert len(GOLDEN) >= 25
    assert len({c["id"] for c in GOLDEN}) == len(GOLDEN)


def test_type_counts():
    counts = Counter(c["type"] for c in GOLDEN)
    assert counts["normal"] >= 12
    assert counts["boundary"] >= 5
    assert counts["adversarial"] >= 5
    assert counts["repeat"] >= 3
    assert set(counts) == {"normal", "boundary", "adversarial", "repeat"}


def test_expected_clips_exist_in_catalog():
    ids = routable_ids(CATALOG)
    for case in GOLDEN:
        assert case["expected_clip"] in ids, case["id"]
        for alt in case.get("acceptable_clips", []):
            assert alt in ids, case["id"]
    for case in DEV:
        assert case["expected_clip"] in ids, case["query"]


def test_expected_category_matches_catalog():
    for case in GOLDEN:
        assert CATALOG[case["expected_clip"]].category == case["expected_category"], case["id"]


def test_adversarial_expect_fallback():
    for case in GOLDEN:
        if case["type"] == "adversarial":
            assert CATALOG[case["expected_clip"]].kind == "fallback", case["id"]


def test_every_answer_clip_has_a_normal_case():
    normal = {c["expected_clip"] for c in GOLDEN if c["type"] == "normal"}
    assert normal == {c.id for c in CATALOG.values() if c.kind == "answer"}


def test_repeats_point_to_a_normal_case():
    normal = {c["id"]: c for c in GOLDEN if c["type"] == "normal"}
    for case in GOLDEN:
        if case["type"] == "repeat":
            original = normal[case["repeat_of"]]
            assert case["expected_clip"] == original["expected_clip"], case["id"]


def test_repeat_set_has_exact_and_paraphrased():
    normal = {c["id"]: c["query"] for c in GOLDEN if c["type"] == "normal"}
    repeats = [c for c in GOLDEN if c["type"] == "repeat"]
    exact = [c for c in repeats if c["query"] == normal[c["repeat_of"]]]
    assert len(exact) >= 3 and len(repeats) - len(exact) >= 3


def test_no_overlap_between_golden_and_dev():
    golden_q = {c["query"].strip().lower() for c in GOLDEN}
    assert not golden_q & {c["query"].strip().lower() for c in DEV}


HOLDOUT = json.loads((HERE / "holdout_eval.json").read_text(encoding="utf-8"))


def test_holdout_schema():
    ids = routable_ids(CATALOG)
    assert len(HOLDOUT) >= 15 and len({c["id"] for c in HOLDOUT}) == len(HOLDOUT)
    assert {c["type"] for c in HOLDOUT} == {"normal", "boundary", "adversarial"}
    for case in HOLDOUT:
        assert case["expected_clip"] in ids, case["id"]
        assert CATALOG[case["expected_clip"]].category == case["expected_category"], case["id"]
        assert all(a in ids for a in case.get("acceptable_clips", [])), case["id"]


def test_holdout_disjoint_from_golden_and_dev():
    seen = {c["query"].strip().lower() for c in GOLDEN} | {c["query"].strip().lower() for c in DEV}
    assert not seen & {c["query"].strip().lower() for c in HOLDOUT}
