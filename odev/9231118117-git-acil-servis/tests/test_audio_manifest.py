import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from generate_audio import AUDIO_SCRIPTS


class AudioManifestTests(unittest.TestCase):
    def test_has_twelve_educational_plus_fallback_and_waiting_audio(self):
        self.assertEqual(len(AUDIO_SCRIPTS), 14)
        self.assertIn("WAITING_LOOP", AUDIO_SCRIPTS)
        self.assertIn("GIT_SAFE_01", AUDIO_SCRIPTS)
        self.assertTrue(all(text.strip() for text in AUDIO_SCRIPTS.values()))
        self.assertEqual(AUDIO_SCRIPTS["WAITING_LOOP"], "Seçiliyor.")
