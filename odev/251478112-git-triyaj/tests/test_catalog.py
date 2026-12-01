from src.catalog import CATEGORIES, Clip, answer_clips, load_catalog, read_transcript


def test_ids_unique_and_match_keys():
    cat = load_catalog()
    assert all(k == c.id for k, c in cat.items())
    assert len(set(cat)) == len(cat)


def test_19_clips_with_expected_kinds():
    kinds = [c.kind for c in load_catalog().values()]
    assert kinds.count("answer") == 15
    assert kinds.count("fallback") == 3
    assert kinds.count("loop") == 1


def test_fallback_and_loop_ids():
    cat = load_catalog()
    assert {c.id for c in cat.values() if c.kind == "fallback"} == {"FB_BELIRSIZ", "FB_KONU_DISI", "FB_GUVENLIK"}
    assert cat["LOOP_TRIYAJ"].kind == "loop"


def test_categories_valid():
    for c in load_catalog().values():
        assert c.category in CATEGORIES
        if c.kind == "answer":
            assert c.category not in ("fallback", "loop")


def test_answer_clips_have_keywords():
    answers = answer_clips(load_catalog())
    assert len(answers) == 15
    for c in answers:
        assert len(c.keywords) >= 8, c.id
        assert all(1.0 <= w <= 3.0 for w in c.keywords.values()), c.id


def test_paths_and_missing_transcript():
    c = Clip(id="XX", category="dal", kind="answer", title="t", description="d", keywords={})
    assert c.video == "clips/XX.mp4" and c.transcript_path == "clips/XX.txt" and c.poster == "clips/XX.jpg"
    assert read_transcript(c) == ""
