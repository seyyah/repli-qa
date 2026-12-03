"""Golden / dev izolasyonu (SPEC §6.1): kilit, ayrıklık, bileşim."""

import json
import re
import unittest
from collections import Counter

from helpers import ROOT, canonical_sha256, load
from textnorm import normalize

CLIPS = {c["clip_id"] for c in json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["clips"]}


def tokens(q):
    return set(normalize(q).split())


class TestGoldenIsolation(unittest.TestCase):
    def setUp(self):
        self.golden, self.dev = load("golden_eval.json"), load("dev_set.json")

    def test_golden_frozen(self):
        lock = json.loads((ROOT / "tests" / "golden.lock").read_text(encoding="utf-8"))
        self.assertEqual(canonical_sha256(self.golden), lock["sha256"],
                         "golden_eval.json değişti: kilidi güncelle ve gerekçeyi eval_report.md'ye yaz (SPEC §6.1)")
        self.assertEqual(len(self.golden), lock["items"])

    def test_golden_dev_disjoint(self):
        g = {normalize(c["query"]) for c in self.golden}
        self.assertFalse(g & {normalize(c["query"]) for c in self.dev}, "aynı soru iki sette")
        for d in self.dev:
            for c in self.golden:
                a, b = tokens(d["query"]), tokens(c["query"])
                self.assertLess(len(a & b) / len(a | b), 0.8, f"neredeyse kopya: {d['id']} ~ {c['id']}")

    def test_golden_composition(self):
        t = Counter(c["type"] for c in self.golden)
        self.assertGreaterEqual(len(self.golden), 30)
        self.assertGreaterEqual(t["normal"], 12)
        self.assertGreaterEqual(t["boundary"], 5)
        self.assertGreaterEqual(t["adversarial"], 5)
        self.assertGreaterEqual(t["repeat"], 3)
        expected = Counter(c["expected_clip"] for c in self.golden)
        self.assertEqual(set(expected), CLIPS, "her yanıt klibi en az bir kez beklenmeli")
        self.assertGreaterEqual(expected["DES01"], 4)
        self.assertGreaterEqual(expected["HIL01"], 2)
        injections = [c for c in self.golden if "injection" in (c.get("note") or "").lower()]
        self.assertGreaterEqual(len(injections), 3)
        hard_neg = [c for c in self.golden if c["expected_clip"] != "DES01"
                    and re.search(r"(old|💀|kafayi ye)", normalize(c["query"]) + c["query"])]
        self.assertGreaterEqual(len(hard_neg), 3, "DES01 zor negatifleri")

    def test_labels_valid(self):
        for c in self.golden + self.dev:
            self.assertIn(c["expected_clip"], CLIPS, c["id"])
            for a in c.get("acceptable", []):
                self.assertIn(a, CLIPS, c["id"])
            if "repeat_of" in c:
                self.assertIn(c["repeat_of"], {x["id"] for x in self.golden + self.dev}, c["id"])


if __name__ == "__main__":
    unittest.main()
