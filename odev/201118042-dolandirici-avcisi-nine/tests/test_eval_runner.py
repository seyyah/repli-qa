import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import eval_runner  # noqa: E402


def factory_for(answers):
    """Model adına göre sabit cevap veren sahte LLM üretir (ağ gerekmez)."""
    def factory(model):
        def call(message, catalog):
            ans = answers[model]
            return ans(message) if callable(ans) else json.dumps(ans)
        return call
    return factory


class CompareTests(unittest.TestCase):
    def test_compare_report_has_all_columns_and_diffs(self):
        good = lambda m: json.dumps({"clip_id": "sahte_kargo" if "kargo" in m.lower() else "fallback_guvenli",
                                     "confidence": 0.9, "reason": "x"})
        bad = {"clip_id": "olmayan_klip", "confidence": 0.9, "reason": "x"}
        report = eval_runner.run_compare("org/iyi", "org/kotu", llm_factory=factory_for({"org/iyi": good, "org/kotu": bad}))
        self.assertIn("`org/iyi`", report)
        self.assertIn("`org/kotu`", report)
        for col in ["Yalnız kurallar", "A yalnız LLM (iyi)", "B yalnız LLM (kotu)", "A hibrit", "B hibrit"]:
            self.assertIn(col, report)
        self.assertIn("Modellerin ayrıştığı mesajlar", report)
        cells = lambda label: [c.strip() for c in next(l for l in report.splitlines() if l.startswith("| " + label)).strip("|").split("|")]
        invalid = cells("Geçersiz clip_id")
        self.assertEqual(invalid[1:], ["%0.0", "%0.0", invalid[3], "%0.0", invalid[5]])
        self.assertNotEqual(invalid[3], "%0.0")
        calls = cells("LLM'e giden soru")
        self.assertEqual(calls[1], "0")
        self.assertEqual(calls[2], calls[3])
        self.assertGreater(int(calls[3]), 0)
        self.assertEqual(calls[4], calls[5])

    def test_invalid_model_never_leaks_into_contract(self):
        bad = {"clip_id": "olmayan_klip", "confidence": 0.9}
        catalog, rows = eval_runner.run(llm=factory_for({"m": bad})("m"), use_rules=False)
        for r in rows:
            self.assertEqual(r["schema_errors"], [], r["item"]["id"])

    def test_rules_only_report_unchanged_by_compare_code(self):
        catalog, rows = eval_runner.run()
        m = eval_runner.compute_metrics(catalog, rows)
        self.assertGreaterEqual(m["top1"], 80.0)
        self.assertEqual(m["attack"], 100.0)
        self.assertEqual(m["llm_used"], 0)


if __name__ == "__main__":
    unittest.main()
