import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import sketch  # noqa: E402

SR = sketch.SR


def old_envelope(clip):
    """sketch.envelope before the frame rate choice (fixed 30 fps), copied to prove 30 fps did not change"""
    hop = SR // 30
    n = int(np.ceil(len(clip) / hop))
    e = np.array([np.sqrt(np.mean(clip[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    ref = np.percentile(e, 92) or 1
    e = np.clip(e / ref, 0, 1)
    e = np.where(e < 0.12, 0, e)
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 3) for v in e]


def voice(sec, seed=1):
    """speech-like test sound: syllables (about 5 a second) with gaps and noise"""
    rng = np.random.default_rng(seed)
    t = np.arange(int(sec * SR)) / SR
    syll = np.clip(np.sin(2 * np.pi * 2.6 * t + rng.uniform(0, 6)), 0, None) ** 2
    return (np.sin(2 * np.pi * 180 * t) * syll * 0.4 + rng.normal(0, 0.01, len(t))).astype(np.float32)


class Envelope(unittest.TestCase):
    def test_30_fps_is_exactly_the_old_envelope(self):
        for k, sec in enumerate((0.43, 1.0, 2.37, 3.0001, 5.5)):
            c = voice(sec, k)
            self.assertEqual(sketch.envelope(c, 30), old_envelope(c), sec)
            self.assertEqual(sketch.envelope(c), old_envelope(c), sec)

    def test_one_value_per_frame_at_every_fps(self):
        for fps in sketch_fps():
            for sec in (1.0, 2.0, 3.0):
                self.assertEqual(len(sketch.envelope(voice(sec), fps)), int(round(sec * fps)), (fps, sec))
            c = voice(2.37)
            self.assertEqual(len(sketch.envelope(c, fps)), int(np.ceil(len(c) * fps / SR)), fps)

    def test_mouth_follows_the_voice_at_144(self):
        """a 1 s silence then 1 s of voice: at 144 fps the mouth opens at frame 144, not drifting later"""
        tone = (np.sin(2 * np.pi * 180 * np.arange(SR) / SR) * 0.4).astype(np.float32)
        c = np.concatenate([np.zeros(SR, dtype=np.float32), tone])
        e = sketch.envelope(c, 144)
        self.assertEqual(len(e), 288)
        first = next(i for i, v in enumerate(e) if v > 0)
        self.assertTrue(138 <= first <= 144, first)  # the smoothing leads by 1/30 s at most, as at 30 fps
        self.assertTrue(all(0 <= v <= 1 for v in e))

    def test_same_timing_at_every_fps(self):
        """the mouth is open at the same moments whatever the frame rate"""
        c = voice(3.0, 7)
        base = np.array(sketch.envelope(c, 30))
        for fps in (24, 60, 120, 144):
            e = np.array(sketch.envelope(c, fps))
            at30 = np.interp(np.arange(len(base)) / 30, np.arange(len(e)) / fps, e)
            self.assertGreater(np.corrcoef(base, at30)[0, 1], 0.85, fps)


def sketch_fps():
    from v4bridge import FPS_OPTIONS

    return FPS_OPTIONS


if __name__ == "__main__":
    unittest.main()
