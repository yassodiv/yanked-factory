import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import make_job  # noqa: E402


def beat(who, say, **k):
    return {"who": who, "say": say, "action": "talk", "face": "happy", **k}


def sketch(*beats, **k):
    return {"title": "Test One!", "set": "park", "mood": "day", "music": "bouncy", "hook_title": "Hi", "cast": ["max", "juno"],
            "beats": list(beats), **k}


class MakeJob(unittest.TestCase):
    def test_job_has_the_full_cast_and_a_v4_engine(self):
        j = make_job.build(sketch(beat("max", "Hello there")), "final")
        self.assertEqual((j["engine"], j["quality"], [c["id"] for c in j["cast"]]), ("v4", "final", ["max", "juno"]))
        self.assertIn("stick", j["cast"][0])
        self.assertTrue(j["out"].replace("\\", "/").endswith("jobs/v4_test_one/final.mp4"))

    def test_marks_place_the_cast(self):
        j = make_job.build(sketch(beat("max", "Hi"), marks={"max": 0.2, "juno": 1.2}), "draft")
        self.assertEqual([c["x"] for c in j["cast"]], [0.2, 1.2])

    def test_mistakes_are_named(self):
        bad = sketch(beat("max", "Hi", action="fly"), beat("ghost", "Boo"), beat("juno", "No", face="weird", cam="drone", move=-0.7), set="moon")
        text = "\n".join(make_job.problems(bad))
        for word in ("fly", "ghost", "weird", "drone", "moon", "on top of"):
            self.assertIn(word, text)

    def test_a_good_sketch_has_no_problems(self):
        self.assertEqual(make_job.problems(sketch(*[beat("max" if i % 2 else "juno", "one two three four *five* six seven eight") for i in range(14)])), [])


if __name__ == "__main__":
    unittest.main()
