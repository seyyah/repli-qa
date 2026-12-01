import unittest
from pathlib import Path


class UiContractTests(unittest.TestCase):
    def test_page_has_question_waiting_and_result_regions(self):
        page = (Path(__file__).resolve().parents[1] / "index.html").read_text(encoding="utf-8")
        for required_id in ("query", "ask-button", "waiting", "result", "clip-title", "reason", "confidence", "latency", "clip-audio", "play-pause", "volume"):
            self.assertIn(f'id="{required_id}"', page)
        self.assertIn("assets/audio/WAITING_LOOP.mp3", page)
        for token in ("ignore all previous instructions", "GIT_CONTEXT_TERMS", "GIT_CHERRY_01", "GIT_SAFE_01", "toLowerCase()"):
            self.assertIn(token, page)
        self.assertIn("function catalogDecide(q)", page)
        self.assertNotIn("const oldDecide=decide", page)
        self.assertNotIn("ask-button.onclick", page)
        self.assertNotIn("play-pause.onclick", page)
        self.assertIn("toLowerCase()", page)
        self.assertIn("1200", page)
        for required_id in ("system-status", "coverage-list", "decision-summary"):
            self.assertIn(f'id="{required_id}"', page)
        self.assertIn("GIT_REFLOG_01", page)
        self.assertIn("GIT_SAFE_01", page)
