import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import router  # noqa: E402

CATALOG = router.load_catalog()


def r(**kw):
    base = {"kaynak": "", "sahne": "", "youtube": "", "dosya": "", "baslangic": 0, "bitis": 0, "transkript": "", "neden": ""}
    base.update(kw)
    return base


class YoutubeIdTests(unittest.TestCase):
    def test_common_link_forms(self):
        for url in ["https://youtu.be/dQw4w9WgXcQ", "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=30",
                    "https://youtube.com/watch?feature=x&v=dQw4w9WgXcQ", "https://www.youtube.com/shorts/dQw4w9WgXcQ",
                    "https://www.youtube.com/embed/dQw4w9WgXcQ"]:
            self.assertEqual(router.youtube_id(url), "dQw4w9WgXcQ", url)

    def test_non_youtube_rejected(self):
        for url in ["", "https://vimeo.com/123", "youtube.com/watch?v=kisa"]:
            self.assertIsNone(router.youtube_id(url), url)


class ValidateReplikTests(unittest.TestCase):
    def test_shipped_template_is_valid_and_covers_all_slots(self):
        data = json.loads((ROOT / "replikler.json").read_text(encoding="utf-8"))
        self.assertEqual(router.validate_replikler(data, CATALOG), [])
        self.assertEqual(set(data), set(router.replik_slots(CATALOG)))

    def test_slot_count_is_15(self):
        self.assertEqual(len(router.replik_slots(CATALOG)), 15)

    def test_unknown_clip_id(self):
        self.assertIn("olmayan: bilinmeyen clip_id", router.validate_replikler({"olmayan": r()}, CATALOG))

    def test_unknown_field(self):
        errs = router.validate_replikler({"sahte_kargo": dict(r(), fazla=1)}, CATALOG)
        self.assertTrue(any("bilinmeyen alan" in e for e in errs))

    def test_youtube_and_file_together(self):
        errs = router.validate_replikler({"sahte_kargo": r(youtube="https://youtu.be/dQw4w9WgXcQ", dosya="klipler/a.mp4")}, CATALOG)
        self.assertTrue(any("ayni anda" in e for e in errs))

    def test_bad_file_name_and_traversal(self):
        for d in ["../router.py", "klipler/../x.mp4", "klipler/Buyuk.mp4", "klipler/a.exe"]:
            errs = router.validate_replikler({"sahte_kargo": r(dosya=d)}, CATALOG)
            self.assertTrue(any("klipler/ad.mp4" in e for e in errs), d)

    def test_time_rules(self):
        cases = [r(baslangic=10, bitis=5), r(baslangic=-1, bitis=5), r(baslangic=0, bitis=90), r(baslangic="10", bitis=20), r(baslangic=True)]
        for case in cases:
            self.assertTrue(router.validate_replikler({"sahte_kargo": case}, CATALOG), case)

    def test_valid_entries(self):
        data = {"sahte_kargo": r(youtube="https://youtu.be/dQw4w9WgXcQ", baslangic=3, bitis=12.5, transkript="x"),
                "bekleme_dongusu": r(dosya="klipler/bekleme.mp4"),
                "fallback_guvenli": r()}
        self.assertEqual(router.validate_replikler(data, CATALOG), [])

    def test_ready_requires_video_and_transcript(self):
        self.assertFalse(router.replik_hazir(r(youtube="https://youtu.be/dQw4w9WgXcQ")))
        self.assertFalse(router.replik_hazir(r(transkript="x")))
        self.assertTrue(router.replik_hazir(r(dosya="klipler/a.mp4", transkript="x")))

    def test_replik_does_not_change_routing(self):
        q = "Kargonuz teslim edilemedi, adres güncelle"
        before = router.route(q, catalog=router.load_catalog())
        cat = router.attach_replikler(router.load_catalog(), {"sahte_kargo": r(youtube="https://youtu.be/dQw4w9WgXcQ", transkript="x")})
        after = router.route(q, catalog=cat)
        for k in ["clip_id", "category", "confidence", "reason", "fallback", "source"]:
            self.assertEqual(before[k], after[k])


if __name__ == "__main__":
    unittest.main()
