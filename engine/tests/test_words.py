import contextlib
import io
import os
import sys
import unittest
from unittest import mock

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import words  # noqa: E402


def flat(res):
    return [t for r in res for t in (r["t0"], r["t1"])]


class Align(unittest.TestCase):
    def test_align_exact(self):
        r = words.align(["Rent", "is", "due"], [("rent", 0.0, 0.3), ("is", 0.3, 0.4), ("due", 0.4, 0.8)])
        self.assertEqual([x["t0"] for x in r], [0.0, 0.3, 0.4])
        self.assertEqual({x["src"] for x in r}, {"whisper"})

    def test_align_ignores_case_stars_and_punctuation(self):
        r = words.align(["I'm", "the", "*Manager*!"], [(" I'm", 0.0, 0.2), (" the", 0.2, 0.3), (" manager.", 0.3, 0.9)])
        self.assertEqual([x["src"] for x in r], ["whisper"] * 3)
        self.assertEqual(r[2]["w"], "*Manager*!")

    def test_align_mismatch(self):
        r = words.align(["I", "owe", "20", "dollars"],
                        [("i", 0, 0.1), ("owe", 0.1, 0.3), ("twenty", 0.3, 0.6), ("dollars", 0.6, 1.0)])
        self.assertEqual(len(r), 4)
        self.assertAlmostEqual(r[2]["t0"], 0.3)
        self.assertAlmostEqual(r[2]["t1"], 0.6)
        self.assertEqual(flat(r), sorted(flat(r)))

    def test_align_missing_word(self):
        r = words.align(["one", "two", "three"], [("one", 0.0, 0.3), ("three", 0.7, 1.0)])
        self.assertEqual(r[1]["src"], "est")
        self.assertAlmostEqual(r[1]["t0"], 0.3)
        self.assertAlmostEqual(r[1]["t1"], 0.7)

    def test_missing_word_without_a_gap_still_gets_time(self):
        r = words.align(["one", "two", "three"], [("one", 0.0, 0.5), ("three", 0.5, 1.0)])
        self.assertGreaterEqual(r[1]["t1"] - r[1]["t0"], 0.05)
        self.assertEqual(flat(r), sorted(flat(r)))

    def test_unmatched_at_both_ends_stays_inside_the_clip(self):
        r = words.align(["uh", "stop", "now"], [("stop", 0.4, 0.8)], 1.2)
        self.assertEqual((r[0]["t0"], r[2]["t1"]), (0.0, 1.2))
        self.assertEqual(flat(r), sorted(flat(r)))

    def test_nothing_heard_falls_back_to_the_estimate(self):
        r = words.align(["And?"], [], 0.5)
        self.assertEqual((r[0]["t0"], r[0]["t1"], r[0]["src"]), (0.0, 0.5, "est"))


    def test_a_word_does_not_swallow_the_laugh_before_it(self):
        r = words.align(["I", "replaced"], [("I", 0.0, 1.1), ("replaced", 1.1, 1.6)])
        self.assertGreater(r[0]["t0"], 0.5)
        self.assertEqual((r[0]["t1"], r[1]["t0"]), (1.1, 1.1))


class Estimate(unittest.TestCase):
    def test_estimate_sum(self):
        r = words.estimate_times(2.0, ["a", "bbbb"])
        self.assertEqual(r[-1]["t1"], 2.0)
        self.assertGreater(r[1]["t1"] - r[1]["t0"], r[0]["t1"] - r[0]["t0"])

    def test_no_words(self):
        self.assertEqual(words.estimate_times(1.0, []), [])


class WordTimes(unittest.TestCase):
    def test_whisper_failure_gives_the_estimate_and_says_so(self):
        out = io.StringIO()
        with mock.patch.object(words, "_model", side_effect=RuntimeError("no model")), contextlib.redirect_stdout(out):
            r = words.word_times(np.zeros(24000, dtype=np.float32), 24000, "Best *manager* here")
        self.assertEqual([x["w"] for x in r], ["Best", "*manager*", "here"])
        self.assertEqual(r[-1]["t1"], 1.0)
        self.assertIn("WORDS_ESTIMATED", out.getvalue())


if __name__ == "__main__":
    unittest.main()
