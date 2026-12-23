import os
import tempfile
import unittest
from unittest import mock

import numpy as np

import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import acted
import gemini_voice as g
from render import SR, write_wav


def beat(who, say, **k):
    return {"who": who, "say": say, **k}


class Acted(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.asked = []
        self.old = g.CACHE
        g.CACHE = self.dir.name

    def tearDown(self):
        g.CACHE = self.old
        self.dir.cleanup()

    def fake(self, turns, take=1):
        self.asked.append(turns)
        t = np.arange(SR) / SR
        for _, v, st, tx in turns:
            write_wav(g.kept(v, st, tx, take), (0.3 * np.sin(2 * np.pi * 200 * t)).astype(np.float32))

    def run_act(self, cast, beats):
        with mock.patch.object(g, "speak_many", self.fake):
            return acted.act(cast, {"voice": "am_onyx"}, beats, self.dir.name)

    def test_two_speakers_a_request_and_a_file_for_every_line(self):
        cast = [{"id": "a", "voice": "am_puck"}, {"id": "b", "voice": "af_bella"}]
        got = self.run_act(cast, [beat("a", "Hello *there*"), beat("b", "No"), beat("a", ""), beat("narrator", "Once")])
        self.assertEqual([len(x) for x in self.asked], [2, 1])
        self.assertEqual([bool(x.get("audio")) for x in got], [True, True, False, True])
        self.assertEqual(self.asked[0][0][3], "Hello there")
        self.assertTrue(all(os.path.exists(x["audio"]) for x in got if x.get("audio")))

    def test_second_render_asks_for_nothing(self):
        cast, beats = [{"id": "a", "voice": "am_puck"}], [beat("a", "Same line")]
        self.run_act(cast, beats)
        self.run_act(cast, beats)
        self.assertEqual(len(self.asked), 1)

    def test_recorded_line_stays(self):
        got = self.run_act([{"id": "a"}], [beat("a", "Mine", audio="x.wav")])
        self.assertEqual((got[0]["audio"], self.asked), ("x.wav", []))

    def test_voices_never_shared_and_keep_the_gender(self):
        v = acted.voices_for([("a", "am_michael"), ("b", "am_eric"), ("c", "af_bella"), ("d", "af_bella"), ("narrator", "bm_george"), ("e", None)])
        self.assertEqual(len(set(v.values())), 6)
        self.assertIn(v["d"], acted.WOMEN)
        self.assertIn(v["b"], acted.MEN)

    def test_style(self):
        self.assertEqual(acted.style_of(beat("a", "x", face="rage")), "furious, shouting")
        self.assertEqual(acted.style_of(beat("a", "x", face="rage", acting="very  quiet")), "very quiet")

    def test_limit_and_missing_key_are_explained(self):
        for err, text in ((RuntimeError("Gemini answered 429: x"), "free limit"), (SystemExit("No GEMINI_API_KEY"), "Built-in"), (OSError("down"), "offline")):
            with mock.patch.object(g, "speak_many", side_effect=err), self.assertRaisesRegex(RuntimeError, text):
                acted.act([{"id": "a"}], None, [beat("a", "x")], self.dir.name)


if __name__ == "__main__":
    unittest.main()
