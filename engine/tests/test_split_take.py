import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import split_take  # noqa: E402

SR = 24000


def sound(*parts):
    """(seconds, loud) pieces"""
    return np.concatenate([np.full(int(s * SR), 0.2 if loud else 0.0, dtype=np.float32) for s, loud in parts])


class Split(unittest.TestCase):
    def test_each_line_gets_its_own_sound_without_the_silence(self):
        take = sound((1, True), (1.5, False), (0.5, True), (1.2, False), (2, True))
        words = [{"t0": 0.0, "t1": 1.0}, {"t0": 2.5, "t1": 3.0}, {"t0": 4.2, "t1": 6.2}]
        out = split_take.split(take, SR, words, [1, 1, 1])
        for clip, want in zip(out, (1, 0.5, 2)):
            self.assertAlmostEqual(len(clip) / SR, want, delta=0.12)

    def test_a_chuckle_before_a_line_stays_with_it(self):
        take = sound((1, True), (1.2, False), (0.4, True), (0.2, False), (1, True))
        words = [{"t0": 0.0, "t1": 1.0}, {"t0": 2.8, "t1": 3.8}]
        out = split_take.split(take, SR, words, [1, 1])
        self.assertAlmostEqual(len(out[1]) / SR, 1.6, delta=0.12)

    def test_tighten_shortens_only_long_silences(self):
        clip = sound((1, True), (0.9, False), (1, True), (0.2, False), (1, True))
        out = split_take.tighten(clip, SR, 0.3)
        self.assertAlmostEqual(len(out) / SR, 4.1 - 0.6, delta=0.06)
        self.assertAlmostEqual(float(np.sum(out > 0.1)), float(np.sum(clip > 0.1)), delta=SR * 0.02)

    def test_a_soft_word_ending_is_not_cut_off(self):
        take = sound((1, True), (1.2, False), (1, True), (0.5, False))
        for end in (1.0, 3.2):  # 0.12 s of a soft "s" after each line
            i = int(end * SR)
            take[i:i + int(0.12 * SR)] = 0.006
        out = split_take.split(take, SR, [{"t0": 0.0, "t1": 1.0}, {"t0": 2.2, "t1": 3.2}], [1, 1])
        for clip in out:
            self.assertGreaterEqual(int(np.sum(np.abs(clip - 0.006) < 1e-6)), int(0.12 * SR) - 240)
            self.assertLess(len(clip) / SR, 1.25)


if __name__ == "__main__":
    unittest.main()
