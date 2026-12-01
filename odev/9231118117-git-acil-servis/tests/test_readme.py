import unittest
from pathlib import Path


class ReadmeContractTests(unittest.TestCase):
    def test_readme_contains_setup_demo_and_agent_statement(self):
        text = (Path(__file__).resolve().parents[1] / "README.md").read_text(encoding="utf-8").lower()
        for phrase in ("kurulum", "demo video", "ai ajan beyanı", "14 gerçek mp3", "edge tts"):
            self.assertIn(phrase, text)
