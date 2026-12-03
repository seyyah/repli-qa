"""Plan kartı: SPEC §5.2 sınır durumları ve §5.4 değişmezleri."""

import itertools
import unittest

from helpers import ROOT  # noqa: F401  (yol ayarı)
import plan

COURSE_SETS = [["matematik"], ["fizik", "kimya"], ["matematik", "fizik", "kimya", "biyoloji"],
               ["tarih", "edebiyat", "ingilizce", "turkce", "cografya", "istatistik", "algoritma", "ekonomi", "hukuk"]]


def all_inputs():
    """Gün (1..16) × ders kümesi × zayıf ders var/yok kombinasyonları."""
    for days, courses, weak in itertools.product(range(1, 17), COURSE_SETS, (False, True)):
        text = f"{days} gün kaldı " + " ".join(courses) + " var"
        if weak:
            text += f" {courses[0]}te çok kötüyüm"
        yield text


def study(day):
    return [b for b in day["blocks"] if b["kind"] in ("new", "review")]


class TestInvariants(unittest.TestCase):
    def test_invariants_hold_for_all_combinations(self):
        n = 0
        for text in all_inputs():
            p = plan.build(text)
            self.assertEqual(p["status"], "ok", text)
            last = p["days"][-1]
            # 1) son gün yeni konu yok, yalnızca tekrar + uyku
            self.assertTrue(all(b["kind"] in ("review", "break", "sleep") for b in last["blocks"]), text)
            self.assertEqual(last["blocks"][-1]["kind"], "sleep", text)
            for d in p["days"]:
                s = study(d)
                # 2) günde en fazla 6 çalışma bloğu
                self.assertLessEqual(len(s), plan.MAX_BLOCKS_PER_DAY, text)
                # 3) her 2 çalışma bloğundan sonra mola
                run = 0
                for b in d["blocks"]:
                    run = run + 1 if b["kind"] in ("new", "review") else 0
                    self.assertLessEqual(run, 2, text)
            # 4) zayıf ders diğer her dersten az blok almaz
            totals = {c: sum(b["course"] == c for d in p["days"] for b in d["blocks"] if b["kind"] == "new")
                      for c in p["courses"]}
            for w in p["weak"]:
                self.assertTrue(all(totals[w] >= v for v in totals.values()), text)
            # 5) determinizm
            self.assertEqual(p, plan.build(text))
            # gün sayısı ve kırpma
            self.assertLessEqual(p["days_left"], plan.MAX_DAYS)
            self.assertLessEqual(len(p["courses"]), plan.MAX_COURSES)
            n += 1
        self.assertGreater(n, 100)

    def test_no_new_blocks_when_info_missing_or_exam_today(self):           # değişmez 6
        for text in ["çok konu var", "matematik fizik var", "4 gün kaldı", "sınav bugün matematik", "birazdan fizik sınavım var"]:
            p = plan.build(text)
            self.assertIn(p["status"], ("needs_info", "exam_today"), text)
            self.assertFalse(any(b["kind"] == "new" for d in p["days"] for b in d["blocks"]), text)


class TestExtraction(unittest.TestCase):
    def test_days(self):
        cases = {"3 gün kaldı": 3, "üç gün kaldı": 3, "yarın sınav": 1, "haftaya sınav": 7, "2 hafta var": 14,
                 "sınav 2 saat sonra": 0, "bugün final": 0, "birazdan sınav": 0, "çok konu var": None}
        for text, days in cases.items():
            self.assertEqual(plan.extract(text)["days_left"], days, text)

    def test_courses_and_weak(self):
        ex = plan.extract("2 gün kaldı istatistik ve algoritma var istatistikte berbatım")
        self.assertEqual(ex["courses"], ["İstatistik", "Algoritma"])
        self.assertEqual(ex["weak"], ["İstatistik"])                  # algoritma yanlışlıkla zayıf sayılmamalı

    def test_course_count_without_names(self):
        p = plan.build("haftaya 5 sınavım var")
        self.assertEqual((p["status"], len(p["courses"])), ("ok", 5))

    def test_overflow(self):
        p = plan.build("2 gün kaldı matematik fizik kimya biyoloji tarih edebiyat ingilizce var matematikte çok kötüyüm")
        self.assertTrue(p["overflow"])
        self.assertIn("öncelik sırası", p["note"])

    def test_single_day_is_not_overflow(self):
        p = plan.build("yarın kimya var")
        self.assertFalse(p["overflow"])
        self.assertEqual([b["kind"] for b in p["days"][0]["blocks"]], ["review", "sleep"])

    def test_clipping(self):
        self.assertEqual(plan.build("30 gün kaldı kimya var")["days_left"], 14)


if __name__ == "__main__":
    unittest.main()
