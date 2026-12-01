import json
from pathlib import Path

from src.catalog import load_catalog
from src.keywords import MIN_MARGIN, MIN_SCORE, decide, score
from src.textnorm import normalize

CAT = load_catalog()
DEV = json.loads((Path(__file__).parent / "dev_queries.json").read_text(encoding="utf-8"))


def test_clear_match():
    scores = score(normalize("reset --hard attım commitler gitti"), CAT)
    assert scores[0][0] == "KR01"
    assert decide(scores)[0] == "KR01"


def test_scores_sorted_and_answers_only():
    scores = score(normalize("merge conflict çıktı, rebase de yaptım"), CAT)
    values = [s for _, s in scores]
    assert values == sorted(values, reverse=True)
    assert all(CAT[cid].kind == "answer" for cid, _ in scores)


def test_ambiguous_returns_none():
    # Two equally strong signals: conflict (BR01) and abort (BR02)
    assert decide([("BR01", 3.0), ("BR02", 3.0)]) is None
    assert decide([("BR01", MIN_SCORE), ("BR02", MIN_SCORE - MIN_MARGIN + 0.1)]) is None


def test_weak_signal_returns_none():
    assert decide([("KR01", MIN_SCORE - 0.5)]) is None


def test_no_signal_empty():
    assert score(normalize("merhaba nasılsın"), CAT) == []
    assert decide([]) is None


def test_confidence_range():
    _, conf = decide([("KR01", 9.0)])
    assert 0.6 <= conf <= 0.99
    _, conf2 = decide([("KR01", 9.0), ("KR02", 6.0)])
    assert conf2 < conf


def test_dev_set_few_confident_mistakes():
    answers = [c for c in DEV if CAT[c["expected_clip"]].kind == "answer"]
    wrong = decided = 0
    for case in answers:
        d = decide(score(normalize(case["query"]), CAT))
        if d is not None:
            decided += 1
            wrong += d[0] != case["expected_clip"]
    assert wrong / len(answers) <= 0.10
    assert decided / len(answers) >= 0.6  # rules should handle most clear cases without the LLM
