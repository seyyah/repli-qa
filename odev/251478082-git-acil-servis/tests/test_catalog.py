"""Katalog, klip dosyaları ve golden set bütünlük testleri."""

import json
import re
import shutil
import subprocess
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.contract import Catalog  # noqa: E402
from src.rules import CLIP_RULES  # noqa: E402

CATALOG = Catalog.load()
PUBLIC = ROOT / "public"


def load_cases(name):
    return json.loads((ROOT / "tests" / name).read_text(encoding="utf-8"))["cases"]


class TestCatalogFiles(unittest.TestCase):
    def test_at_least_twelve_educational_clips_plus_fallback(self):
        educational = [c for c in CATALOG.clips.values() if c["category"] != "fallback"]
        self.assertGreaterEqual(len(educational), 12)
        self.assertIn(CATALOG.fallback_clip_id, CATALOG.clips)

    def test_every_clip_has_mp4_and_transcript(self):
        for clip in [*CATALOG.clips.values(), CATALOG.wait_loop]:
            with self.subTest(clip=clip["id"]):
                video, text = PUBLIC / clip["video"], PUBLIC / clip["transcript"]
                self.assertTrue(video.is_file(), video)
                self.assertGreater(video.stat().st_size, 10_000)
                self.assertEqual(video.read_bytes()[4:8], b"ftyp", "MP4 başlığı yok")
                self.assertTrue(text.is_file(), text)
                self.assertGreater(len(text.read_text(encoding="utf-8").strip()), 100)

    def test_clip_ids_are_slugs_and_paths_match(self):
        for clip_id, clip in CATALOG.clips.items():
            self.assertRegex(clip_id, r"^[a-z0-9-]+$")
            self.assertEqual(clip["video"], f"clips/{clip_id}.mp4")
            self.assertEqual(clip["transcript"], f"clips/{clip_id}.txt")

    def test_rules_reference_only_catalog_clips(self):
        self.assertTrue(set(CLIP_RULES) <= set(CATALOG.clips))
        missing = set(CATALOG.clips) - set(CLIP_RULES) - {CATALOG.fallback_clip_id}
        self.assertEqual(missing, set(), "Her eğitsel klibin en az bir kuralı olmalı")

    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe yok")
    def test_videos_are_browser_compatible_h264(self):
        for clip in [*CATALOG.clips.values(), CATALOG.wait_loop]:
            with self.subTest(clip=clip["id"]):
                out = subprocess.run(
                    ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                     "stream=codec_name,pix_fmt:format=duration", "-of", "json", str(PUBLIC / clip["video"])],
                    capture_output=True, text=True, check=True).stdout
                info = json.loads(out)
                self.assertEqual(info["streams"][0]["codec_name"], "h264")
                self.assertEqual(info["streams"][0]["pix_fmt"], "yuv420p")
                duration = float(info["format"]["duration"])
                self.assertTrue(5 <= duration <= 75, duration)


    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe yok")
    def test_wait_loop_is_silent(self):
        """Bekleme döngüsü sessizdir (ses özelliği öğrencinin isteğiyle kaldırıldı)."""
        out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                              "stream=codec_name", "-of", "json", str(PUBLIC / CATALOG.wait_loop["video"])],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out).get("streams", []), [])

    def test_dangerous_commands_are_preceded_by_warnings(self):
        sys.path.insert(0, str(ROOT / "tools"))
        from clip_content import CLIPS
        for clip_id, clip in CLIPS.items():
            for step in clip["steps"]:
                cmds = [cmd for cmd, _ in step["cmds"]]
                for i, cmd in enumerate(cmds):
                    if re.search(r"reset --hard|push --force(?!-)|push -f\b|filter-repo", cmd) and not cmd.startswith("#"):
                        with self.subTest(clip=clip_id, cmd=cmd):
                            context = " ".join(cmds[:i]) + " " + step["say"]
                            self.assertRegex(context, r"DİKKAT|TEHLİKELİ|kalıcı|veri kayb|kaybolur|siler",
                                             "Tehlikeli komuttan önce uyarı olmalı")


class TestGoldenSet(unittest.TestCase):
    def setUp(self):
        self.cases = load_cases("golden_eval.json")

    def test_size_and_distribution(self):
        counts = Counter(c["type"] for c in self.cases)
        self.assertGreaterEqual(len(self.cases), 25)
        self.assertGreaterEqual(counts["normal"], 12)
        self.assertGreaterEqual(counts["boundary"], 5)
        self.assertGreaterEqual(counts["adversarial"], 5)
        self.assertGreaterEqual(counts["repeat"], 3)

    def test_ids_unique_and_expectations_match_catalog(self):
        for name in ["golden_eval.json", "holdout_eval.json"]:
            cases = load_cases(name)
            self.assertEqual(len({c["id"] for c in cases}), len(cases))
            for case in cases:
                with self.subTest(file=name, case=case["id"]):
                    self.assertIn(case["expected_clip"], CATALOG.clips)
                    self.assertEqual(case["expected_category"], CATALOG.category_of(case["expected_clip"]))
                    self.assertEqual(case["expect_fallback"], case["expected_clip"] == CATALOG.fallback_clip_id)

    def test_queries_are_not_trivial_duplicates(self):
        def key(q):
            return re.sub(r"[^a-z0-9]", "", q.lower())
        keys = [key(c["query"]) for c in self.cases]
        self.assertEqual(len(keys), len(set(keys)))

    def test_repeat_cases_run_multiple_times(self):
        for case in (c for c in self.cases if c["type"] == "repeat"):
            self.assertGreaterEqual(case.get("runs", 1), 3)


class TestNoSecretsCommitted(unittest.TestCase):
    PATTERNS = [r"sk-or-v1-[A-Za-z0-9]{20,}", r"sk-(?:proj-)?[A-Za-z0-9_-]{32,}", r"AIzaSy[A-Za-z0-9_-]{30,}",
                r"gh[pousr]_[A-Za-z0-9]{30,}", r"sk-ant-[A-Za-z0-9_-]{20,}"]

    def test_no_env_file_and_no_key_patterns(self):
        for path in ROOT.rglob("*"):
            if not path.is_file() or path.suffix in {".mp4", ".png", ".jpg", ".webm"} or "__pycache__" in path.parts:
                continue
            with self.subTest(path=str(path.relative_to(ROOT))):
                if path.name.startswith(".env"):
                    self.assertEqual(path.name, ".env.example", "Gerçek .env dosyası klasörde olmamalı")
                text = path.read_text(encoding="utf-8", errors="ignore")
                for pattern in self.PATTERNS:
                    self.assertIsNone(re.search(pattern, text), pattern)


if __name__ == "__main__":
    unittest.main()
