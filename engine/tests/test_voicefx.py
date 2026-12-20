import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import voicefx  # noqa: E402
from render import SR  # noqa: E402

T = np.arange(int(SR * 1.5)) / SR
VOICE = (0.2 * np.sin(2 * np.pi * 140 * T) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * T))).astype(np.float32)


def rms(a):
    return float(np.sqrt(np.mean(a ** 2)))


class VoiceFx(unittest.TestCase):
    def test_robot_keeps_the_length_and_changes_the_sound(self):
        out = voicefx.apply(VOICE, "robot")
        self.assertLess(abs(len(out) - len(VOICE)) / SR, 0.08)
        self.assertEqual(out.dtype, np.float32)
        n = min(len(out), len(VOICE))
        self.assertLess(abs(np.corrcoef(out[:n], VOICE[:n])[0, 1]), 0.9)

    def test_no_effect_leaves_the_clip_alone(self):
        self.assertIs(voicefx.apply(VOICE, None), VOICE)

    def test_unknown_effect_says_so(self):
        with self.assertRaisesRegex(RuntimeError, "whale"):
            voicefx.apply(VOICE, "whale")

    def test_level_makes_speakers_equal_but_keeps_a_shout_louder_than_a_whisper(self):
        out = voicefx.level([VOICE, VOICE * 0.3, VOICE * 0.1, None], ["ray", "ray", "bot", "bot"])
        self.assertAlmostEqual(rms(out[1]) / rms(out[0]), 0.3, places=3)
        self.assertAlmostEqual(rms(np.concatenate(out[:2])), rms(out[2]), places=3)
        self.assertIsNone(out[3])


if __name__ == "__main__":
    unittest.main()
