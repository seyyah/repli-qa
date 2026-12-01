import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from eval import percentile_95, evaluate


class EvalMetricTests(unittest.TestCase):
    def test_percentile_95_uses_nearest_rank(self):
        self.assertEqual(percentile_95([1, 2, 3, 4, 5]), 5)

    def test_category_and_invalid_id_metrics_use_actual_decisions(self):
        metrics = evaluate([{"id":"x","query":"reflog","expected_clip":"GIT_REFLOG_01","expected_category":"recovery"}])
        self.assertEqual(metrics["categories"]["recovery"], 100.0)
        self.assertEqual(metrics["invalid_clip_percent"], 0.0)
