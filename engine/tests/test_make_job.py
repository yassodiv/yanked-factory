import json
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

    def test_fps_is_passed_on_but_never_still_sec(self):
        # still_sec in a job means "render only the thumbnail", so a final job must never carry it
        j = make_job.build(sketch(beat("max", "Hi"), fps=60, still_sec=2.5), "final")
        self.assertEqual(j["fps"], 60)
        self.assertNotIn("still_sec", j)
        j = make_job.build(sketch(beat("max", "Hi")), "final")  # old sketches: no field, the engine uses 30
        self.assertNotIn("fps", j)
        self.assertNotIn("still_sec", j)

    def test_a_bad_fps_is_named(self):
        good = [beat("max" if i % 2 else "juno", "one two three four *five* six seven eight") for i in range(14)]
        for fps in (24, 30, 60, 120, 144):
            self.assertEqual(make_job.problems(sketch(*good, fps=fps)), [], fps)
        for fps in (25, 29.97, "60", True):
            self.assertTrue(any(p.startswith("fps:") for p in make_job.problems(sketch(*good, fps=fps))), fps)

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

    def test_props_events_and_mood_are_checked(self):
        bad = sketch(beat("max", "Hi", fx=[{"do": "explode", "what": "sofa"}, {"do": "drop", "what": "piano"}]), props=[{"name": "whiteboard"}], mood="foggy")
        text = "\n".join(make_job.problems(bad))
        for word in ("explode", "piano", "whiteboard", "foggy"):
            self.assertIn(word, text)

    def test_speaking_after_leaving_is_fine_but_moving_the_absent_is_named(self):
        s = sketch(beat("max", "Bye", action="walk_out"), beat("juno", "Good", also=[{"who": "max", "look": "around"}]))
        self.assertIn("has left", "\n".join(make_job.problems(s)))

    def test_every_title_gets_its_own_folder(self):
        names = {make_job.slug(t) for t in ("\u0643\u0631\u0633\u064a", "\u0628\u0627\u0628", "a" * 50, "a" * 51, "One Chair")}
        self.assertEqual(len(names), 5)
        self.assertEqual(make_job.slug("One Chair"), "one_chair")

    def thing(self, **k):
        with open(os.path.join(make_job.HERE, "v4", "fixtures", "things", "car.json"), encoding="utf-8") as fh:
            spec = json.load(fh)
        return {"id": "putt", "name": "Putt-Putt", "char": {**spec, **k}}

    def test_a_thing_can_join_the_cast_without_lines(self):
        good = [beat("max" if i % 2 else "juno", "one two three four *five* six seven eight") for i in range(14)]
        s = sketch(*good, cast=["max", "juno", self.thing()], marks={"max": -1.6, "juno": -0.4, "putt": 1.4})
        self.assertEqual(make_job.problems(s), [])
        j = make_job.build(s)
        putt = j["cast"][2]
        self.assertEqual((putt["id"], putt["x"], putt["char"]["kind"], putt["color"]), ("putt", 1.4, "thing", "#4cc9f0"))
        self.assertNotIn("stick", putt)
        # it may speak too
        self.assertEqual(make_job.problems(sketch(*good, beat("putt", "Beep beep"), cast=["max", "juno", self.thing()],
                                                  marks={"max": -1.6, "juno": -0.4, "putt": 1.4})), [])

    def test_a_wide_thing_needs_room(self):
        good = [beat("max" if i % 2 else "juno", "one two three four *five* six seven eight") for i in range(14)]
        s = sketch(*good, cast=["max", "juno", self.thing()], marks={"max": -1.6, "juno": -0.4, "putt": 0.5})
        self.assertIn("juno and putt stand on top of each other", "\n".join(make_job.problems(s)))

    def test_thing_mistakes_are_named(self):
        bad = self.thing(name="Godzilla", size={"w_m": 9, "h_m": 1}, rig={"type": "flying"},
                         parts=[{"id": "a", "shape": "star", "x": 0, "y": 0, "w": 1, "h": 1, "color": "pink", "parent": "b"},
                                {"id": "b", "shape": "ellipse", "x": 0, "y": 0, "w": 1, "h": 1, "color": "main", "parent": "a",
                                 "joint": {"kind": "fly"}}],
                         face={"part": "nope"})
        text = "\n".join(make_job.problems(sketch(beat("max", "Hi"), cast=["max", bad])))
        for want in ("known character or brand", "size.w_m must be 0.3-6", "rig.type 'flying'", "unknown shape 'star'",
                     "color 'pink'", "unknown joint 'fly'", "go round in a loop", "face.part 'nope'"):
            self.assertIn(want, text)
        self.assertIn("char.kind must be 'thing'", "\n".join(make_job.problems(sketch(beat("max", "Hi"), cast=["max", {"id": "x", "char": {}}]))))
        self.assertIn("has the id of a cast member", "\n".join(make_job.problems(sketch(beat("max", "Hi"), cast=["max", {**self.thing(), "id": "juno"}]))))

    def test_recorded_lines_survive_a_new_job(self):
        old = {"beats": [{"who": "max", "say": "Hi", "audio": "a.wav"}, {"who": "max", "say": "Gone", "audio": "b.wav"}]}
        new = {"beats": [beat("juno", "New"), beat("max", "Hi")]}
        self.assertEqual(make_job.keep_audio(new, old), ["Gone"])
        self.assertEqual(new["beats"][1]["audio"], "a.wav")
        self.assertNotIn("audio", new["beats"][0])



def story(*beats, **k):
    return {"title": "Story", "set": "field", "mood": "day", "cast": ["brock"], "marks": {"brock": 1.0},
            "hero": {"thing": "monster", "x": -4, "z": -4, "h": 4.4}, "beats": list(beats), **k}


def narr(say, **k):
    return {"who": "narrator", "say": say, **k}


class Story(unittest.TestCase):
    LONG = " ".join(["word"] * 28)

    def test_a_good_story_has_no_problems_and_becomes_a_story_job(self):
        s = story(narr("Every morning the giant crossed the meadow.", cam="aerial"), narr(self.LONG, show="brock"),
                  beat("brock", "Morning, big guy."), narr("He sat down anyway.", show="monster", cam="crane"), narr("The end.", cam="track"),
                  narrator={"voice": "am_onyx", "speed": 1.05})
        self.assertEqual(make_job.problems(s), [])
        j = make_job.build(s, "preview")
        self.assertEqual((j["format"], j["narrator"]["voice"], j["hero"]["thing"], j["set"]), ("story", "am_onyx", "monster", "field"))

    def test_old_sketches_get_no_story_fields(self):
        j = make_job.build(sketch(beat("max", "Hello there")), "final")
        for k in ("format", "narrator", "hero"):
            self.assertNotIn(k, j)

    def test_narrator_mistakes_are_named(self):
        ps = make_job.problems(story(narr(self.LONG + " more"), narr("Hi", show="ghost"), beat("brock", "Hi", show="brock"),
                                     narr("Look up", cam="zoom")))
        self.assertTrue(any("29 words is too long for one narrator line" in p for p in ps), ps)
        self.assertTrue(any("show 'ghost' is not in the cast" in p for p in ps), ps)
        self.assertTrue(any("show is only for narrator lines" in p for p in ps), ps)
        self.assertTrue(any("unknown cam 'zoom'" in p for p in ps), ps)

    def test_high_story_shots_need_the_open_field_but_the_others_do_not(self):
        good = [beat("max" if i % 2 else "juno", "one two three four *five* six seven eight") for i in range(14)]
        for cam in ("aerial", "top", "crane"):
            ps = make_job.problems(sketch(*good[:-1], beat("max", "one two three four five six seven eight", cam=cam)))
            self.assertTrue(any("needs the open set" in p for p in ps), (cam, ps))
        for cam in ("lowhero", "closeobj", "orbithero", "track"):
            self.assertEqual(make_job.problems(sketch(*good[:-1], beat("max", "one two three four five six seven eight", cam=cam))), [], cam)

    def test_hero_mistakes_are_named(self):
        bad = [({"thing": "dragon"}, "does not exist"), ({"thing": "monster", "h": 30}, "h must be 1-9 m"),
               ({"thing": "monster", "path": [{"t": 3, "x": 0, "z": 0}, {"t": 1, "x": 1, "z": 0}]}, "path times must go up"),
               ({"thing": "monster", "path": [{"t": 1, "x": 0}]}, "path must be a list"), ({"id": "brock"}, "is a person"), ({"x": 1}, "give id")]
        for hero, said in bad:
            ps = make_job.problems(story(narr("Once."), hero=hero))
            self.assertTrue(any(said in p for p in ps), (hero, ps))
        self.assertTrue(any("needs the open set" in p for p in make_job.problems(story(narr("Once."), set="park"))))

    def test_the_hero_never_speaks_and_a_cast_thing_can_be_the_hero(self):
        ps = make_job.problems(story(narr("Once."), beat("monster", "Roar")))
        self.assertTrue(any("cannot speak" in p for p in ps), ps)
        with open(os.path.join(make_job.THINGS_DIR, "car.json"), encoding="utf-8") as fh:
            thing = json.load(fh)
        s = story(narr("The car rolled in.", show="putt"), beat("brock", "Nice car."), hero={"id": "putt", "h": 3},
                  cast=["brock", {"id": "putt", "name": "Putt", "char": thing}], marks={"brock": 0.0})
        self.assertEqual(make_job.problems(s), [])  # the hero is not on the stage line: no overlap with Brock at 0

        self.assertEqual(make_job.marks(s), {"brock": 0.0, "putt": 0.0})
        s.pop("marks")  # review fix 2026-12-22: the hero took a place, so Brock alone stood at -0.8
        self.assertEqual(make_job.marks(s)["brock"], 0.0)

    def test_wrong_types_in_a_thing_are_named_not_a_crash(self):
        with open(os.path.join(make_job.THINGS_DIR, "monster.json"), encoding="utf-8") as fh:
            base = json.load(fh)
        self.assertEqual(make_job.thing_problems(base), [])
        cases = [(lambda t: t.update(rig="wheels"), "rig must be an object"), (lambda t: t.update(size=[1, 1]), "size must be an object"),
                 (lambda t: t["parts"][0].update(joint="spin"), "joint must be an object"), (lambda t: t.update(face="a"), "face must be an object"),
                 (lambda t: t["parts"][1].update(parent=["x"]), "does not exist"), (lambda t: t["parts"][1].update(detail="stripes"), "detail must be a list"),
                 (lambda t: t["parts"][1].update(detail=["stripes"]), "each detail must be an object")]
        for change, said in cases:
            t = json.loads(json.dumps(base))
            change(t)
            ps = make_job.thing_problems(t)
            self.assertTrue(any(said in p for p in ps), (said, ps))
        self.assertEqual(make_job.half_width({"id": "x", "char": "oops"}), 0.4)


if __name__ == "__main__":
    unittest.main()
