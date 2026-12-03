"""Golden Eval ve Diferansiyel Eval için ek birim testleri."""

import json
import os
import socket
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TESTS_DIR = Path(__file__).resolve().parent
for p in (str(TESTS_DIR), str(PROJECT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import router
import run_differential_eval as diff_eval
import run_eval


class TestEvalAndDifferential(unittest.TestCase):
    """Aşama 5 ek doğrulama ve diferansiyel eval testleri (API anahtarsız)."""

    def test_01_missing_expected_clip_id_raises_in_eval(self) -> None:
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
            json.dump([
                {
                    "id": "BAD01",
                    "type": "normal",
                    "category": "undo-reset",
                    "question": "test",
                    "expected_clip_id": "NON_EXISTENT_CLIP_999",
                    "expected_fallback": False,
                }
            ], tmp)
            tmp_path = Path(tmp.name)
        try:
            with self.assertRaises(ValueError):
                run_eval.load_golden_eval(tmp_path)
        finally:
            tmp_path.unlink(missing_ok=True)

    def test_02_deterministic_mode_returns_same_clip_for_same_question(self) -> None:
        q = "Yanlışlıkla git reset --hard yaptım"
        r1 = router.route_question(q, use_llm=False)
        r2 = router.route_question(q, use_llm=False)
        self.assertEqual(r1["clip_id"], r2["clip_id"])
        self.assertEqual(r1["category"], r2["category"])

    def test_03_both_models_use_same_json_contract(self) -> None:
        items = run_eval.load_golden_eval()[:3]

        def mock_invoke(q: str, model_name: str) -> dict:
            return {"clip_id": "GIT_RESET_01", "confidence": 0.9, "reason": f"{model_name} seçimi"}

        res_a = diff_eval.evaluate_model("model-a", items, mock_invoke)
        res_b = diff_eval.evaluate_model("model-b", items, mock_invoke)
        expected_keys = {"model", "total", "top1_acc", "cat_acc", "avg_latency_ms", "p95_latency_ms", "json_errors", "invalid_clips", "fb_acc", "predictions"}
        self.assertEqual(set(res_a.keys()), expected_keys)
        self.assertEqual(set(res_b.keys()), expected_keys)

    def test_04_invalid_clip_in_model_response_rejected(self) -> None:
        out, j_err, c_err = diff_eval.validate_model_output(
            {"clip_id": "HALLUCINATED_CLIP", "confidence": 0.95, "reason": "test"}, 10.0
        )
        self.assertTrue(c_err)
        self.assertFalse(j_err)
        self.assertEqual(out["clip_id"], "FALLBACK_01")
        self.assertTrue(out["fallback"])

    def test_05_timeout_triggers_fallback_in_differential_eval(self) -> None:
        items = [run_eval.load_golden_eval()[0]]

        def timeout_invoke(q: str, model_name: str) -> dict:
            raise socket.timeout("timed out")

        res = diff_eval.evaluate_model("model-timeout", items, timeout_invoke)
        self.assertEqual(res["predictions"][items[0]["id"]], "FALLBACK_01")

    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "", "RUN_LIVE_DIFFERENTIAL_EVAL": "true"})
    def test_06_live_eval_blocked_without_api_key(self) -> None:
        allowed, reason = diff_eval.can_run_live_eval()
        self.assertFalse(allowed)
        self.assertIn("OPENROUTER_API_KEY", reason)

    def test_07_differential_eval_metrics_and_diffs_calculated(self) -> None:
        items = run_eval.load_golden_eval()[:4]

        def invoke_fn(q: str, model_name: str) -> dict:
            if model_name == "model-a":
                return {"clip_id": items[0]["expected_clip_id"], "confidence": 0.9, "reason": "ok"}
            return {"clip_id": "GIT_INIT_01", "confidence": 0.8, "reason": "diff"}

        res_a = diff_eval.evaluate_model("model-a", items, invoke_fn)
        res_b = diff_eval.evaluate_model("model-b", items, invoke_fn)
        diffs = diff_eval.compute_differences(items, res_a, res_b)
        self.assertGreater(len(diffs), 0)
        self.assertIn("top1_acc", res_a)
        self.assertIn("p95_latency_ms", res_b)

    def test_08_invalid_confidence_values_rejected(self) -> None:
        for bad_conf in (-0.2, 1.5, "not-a-number"):
            out, j_err, _ = diff_eval.validate_model_output(
                {"clip_id": "GIT_INIT_01", "confidence": bad_conf, "reason": "bad"}, 5.0
            )
            self.assertTrue(j_err)
            self.assertEqual(out["clip_id"], "FALLBACK_01")
            self.assertTrue(out["fallback"])

    def test_09_malformed_model_output_handled_safely(self) -> None:
        items = [run_eval.load_golden_eval()[0]]

        def broken_invoke(q: str, model_name: str) -> dict:
            raise ValueError("Bozuk JSON")

        res = diff_eval.evaluate_model("model-broken", items, broken_invoke)
        self.assertEqual(res["json_errors"], 1)
        self.assertEqual(res["predictions"][items[0]["id"]], "FALLBACK_01")

    def test_10_eval_report_generated_completely(self) -> None:
        metrics = run_eval.run_evaluation()
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as tmp:
            tmp_path = Path(tmp.name)
        try:
            run_eval.write_report(metrics, tmp_path)
            content = tmp_path.read_text(encoding="utf-8")
            for heading in (
                "1. Golden Eval Genel Sonuçları",
                "2. Test Dağılımı",
                "3. Top-1 Doğruluk Özeti",
                "4. Kategori Performansı",
                "5. Fallback Performansı",
                "6. Ortalama, p50 ve p95 Gecikme",
                "7. Yanlış Klip Analizleri",
                "8. Önceki ve Yeni Sonuçların Karşılaştırması",
                "9. Sınırlılıklar",
                "10. İyileştirme Önerileri",
            ):
                self.assertIn(heading, content)
        finally:
            tmp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
