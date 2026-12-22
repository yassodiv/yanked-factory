import math
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import v4bridge  # noqa: E402

TMP = tempfile.gettempdir()
STICK = {"build": "average", "height": 1, "seed": 316413, "headwear": {"type": "cap", "color": "#2b59c3"},
         "top": {"type": "tshirt", "color": "#ff8c42"}, "extras": []}


def sbeat(say, t0, dur=1.0, who="max"):
    return {"who": who, "say": say, "action": "talk", "face": "happy", "cam": None, "key": None, "fx": [], "card": "",
            "t0": t0, "t1": t0 + dur + 0.28, "s0t": t0, "dur": dur, "clip": None, "env": [0.2] * 30,
            "words": [{"w": w, "t0": i * 0.1, "t1": i * 0.1 + 0.1, "src": "est"} for i, w in enumerate(say.split())]}


class Char(unittest.TestCase):
    def test_char_from_stick_keeps_colours(self):
        c = v4bridge.char_from_stick(STICK, "#ff8c42")
        self.assertEqual(c["top"]["color"], "#ff8c42")
        self.assertEqual(c["headwear"], {"type": "cap", "color": "#2b59c3"})
        self.assertIn(c["head"], ("round", "squircle"))
        self.assertRegex(c["line"], r"^#[0-9a-f]{6}$")

    def test_char_from_stick_without_a_top_colour_uses_the_main_colour(self):
        self.assertEqual(v4bridge.char_from_stick({"seed": 1}, "#112233")["top"]["color"], "#112233")

    def test_char_from_stick_leaves_the_job_alone(self):
        s = {"seed": 1, "top": {"type": "suit"}}
        v4bridge.char_from_stick(s, "#112233")
        self.assertEqual(s, {"seed": 1, "top": {"type": "suit"}})


class Timeline(unittest.TestCase):
    def build(self, beats, **job):
        cast = [{"id": "max", "name": "Max", "color": "#ff8c42", "x": 0.0, "stick": STICK},
                {"id": "bot", "name": "Bot", "color": "#3ef0ff", "x": 1.0, "stick": {"seed": 2}, "char": {"kind": "robot", "head": "rect"}}]
        return v4bridge.build_timeline({"set": "office", "hook_title": "Hi", **job}, beats, 3.0, 90, cast, "final")

    def test_build_timeline_frames(self):
        t = self.build([sbeat("I tell people what to do", 0.12), sbeat("You fired *them* all today", 1.5)])
        self.assertEqual((t["version"], t["fps"], t["frames"]), (1, 30, 90))
        for b in t["beats"]:
            ts = [w["t0"] for w in b["words"]]
            self.assertEqual(ts, sorted(ts))
            self.assertEqual(sum(w["key"] for w in b["words"]), 1)

    def test_starred_word_is_the_key_and_loses_its_stars(self):
        b = self.build([sbeat("You fired *them* all today", 0.12)])["beats"][0]
        self.assertEqual([w["w"] for w in b["words"] if w["key"]], ["them"])
        self.assertNotIn("*", b["say"])

    def test_reaction_is_passed_on(self):
        self.assertEqual(self.build([{**sbeat("Done", 0.12), "react": "scared"}])["beats"][0]["react"], "scared")

    def test_stage_directions_are_passed_on(self):
        b = {**sbeat("Done", 0.12), "move": 0.1, "look": "camera", "also": [{"who": "bot", "move": 0.5}]}
        out = self.build([b])["beats"][0]
        self.assertEqual((out["move"], out["look"], out["also"]), (0.1, "camera", [{"who": "bot", "move": 0.5}]))

    def test_a_or_b_ending_holds_only_the_last_card(self):
        t = self.build([sbeat("One two", 0.12), sbeat("A or B", 1.5)], ending="ab")
        self.assertEqual([b["hold"] for b in t["beats"]], [False, True])
        t = self.build([sbeat("One two", 0.12), sbeat("A or B", 1.5)])
        self.assertEqual([b["hold"] for b in t["beats"]], [False, False])

    def test_a_or_b_ending_leaves_time_to_choose(self):
        self.assertEqual(v4bridge.tail_of({"ending": "ab"}), 1.5)
        self.assertEqual(v4bridge.tail_of({}), 0.45)

    def test_silent_beat_has_no_words(self):
        self.assertEqual(self.build([sbeat("", 0.12)])["beats"][0]["words"], [])

    def test_old_jobs_stay_at_30_fps(self):
        self.assertEqual(self.build([sbeat("Hi", 0.12)])["fps"], 30)

    def test_every_frame_rate_reaches_the_timeline(self):
        cast = [{"id": "max", "name": "Max", "color": "#ff8c42", "x": 0.0, "stick": STICK}]
        for fps in (24, 30, 60, 120, 144):
            nfr = v4bridge.frames_of(3.0, fps)
            t = v4bridge.build_timeline({"set": "office", "fps": fps}, [sbeat("Hi there", 0.12)], 3.0, nfr, cast, "final")
            self.assertEqual((t["fps"], t["frames"]), (fps, math.ceil(3.0 * fps)))

    def test_a_bad_frame_rate_is_refused(self):
        for bad in (25, 29.97, "fast", 0, True, float("inf"), float("nan"), "Infinity"):
            with self.assertRaises(RuntimeError) as cm:
                v4bridge.job_fps({"fps": bad})
            self.assertIn("24, 30, 60, 120, 144", str(cm.exception))
        self.assertEqual([v4bridge.job_fps({"fps": f}) for f in (None, "", 60, 60.0, "120")], [30, 30, 60, 60, 120])

    def test_still_is_seconds_and_old_jobs_give_a_frame_at_30(self):
        self.assertIsNone(v4bridge.still_frame({}, 60, 100))
        self.assertIsNone(v4bridge.still_frame({"still": 0}, 60, 100))
        self.assertEqual(v4bridge.still_frame({"still": 45}, 30, 900), 45)  # today's frame
        self.assertEqual(v4bridge.still_frame({"still": 45}, 60, 900), 90)  # same moment at 60 fps
        self.assertEqual(v4bridge.still_frame({"still_sec": 1.5, "still": 10}, 144, 900), 216)
        self.assertEqual(v4bridge.still_frame({"still_sec": 99}, 24, 72), 71)
        self.assertEqual(v4bridge.still_frame({"still_sec": 0}, 24, 72), 0)
        self.assertEqual(v4bridge.still_frame({"still": 5000}, 30, 90, first=1), 90)  # Blender frames start at 1
        t = self.build([sbeat("Hi", 0.12)], still=45)
        self.assertEqual(t["still"], 45)

    def test_a_thing_keeps_its_own_spec(self):
        thing = {"kind": "thing", "name": "Putt", "line": "#ff0000", "size": {"w_m": 2, "h_m": 1}, "parts": [{"id": "b", "shape": "rrect"}]}
        cast = [{"id": "putt", "name": "Putt", "color": "#4cc9f0", "x": 0.8, "stick": {"seed": 3}, "char": thing}]
        c = v4bridge.build_timeline({"set": "park"}, [sbeat("Hi", 0.12)], 3.0, 90, cast, "final")["cast"][0]["char"]
        self.assertEqual(c, {**thing, "line": v4bridge.LINE})  # no top, head or stick fields mixed in
        self.assertEqual(thing["line"], "#ff0000")  # the job is left alone
        self.assertTrue(v4bridge.is_thing(cast[0]))
        self.assertFalse(v4bridge.is_thing({"char": {"kind": "robot"}}))

    def test_char_block_wins_over_the_stick_look(self):
        bot = self.build([sbeat("Hi", 0.12)])["cast"][1]
        self.assertEqual((bot["char"]["kind"], bot["char"]["head"]), ("robot", "rect"))


class Node(unittest.TestCase):
    def test_run_node_returns_the_lines(self):
        self.assertEqual(v4bridge.run_node(["-e", "console.log('a');console.log('b')"], TMP), ["a", "b"])

    def test_run_node_passes_each_line_on(self):
        seen = []
        v4bridge.run_node(["-e", "console.log('FRAME 1');console.log('FRAME 2')"], TMP, seen.append)
        self.assertEqual(seen, ["FRAME 1", "FRAME 2"])

    def test_run_node_error(self):
        with self.assertRaises(RuntimeError) as cm:
            v4bridge.run_node(["-e", "for(let i=1;i<=10;i++)console.log('line '+i);process.exit(1)"], TMP)
        self.assertTrue(str(cm.exception).startswith("v4 render failed"))
        self.assertIn("line 10", str(cm.exception))
        self.assertNotIn("line 4 ", str(cm.exception))

    def test_the_reason_comes_before_the_stack(self):
        with self.assertRaises(RuntimeError) as cm:
            v4bridge.run_node(["-e", "function a(n){if(n)return a(n-1);throw new Error('no set called moon')}a(9)"], TMP)
        self.assertIn("no set called moon", str(cm.exception))
        self.assertNotIn("    at ", str(cm.exception))


class GraphicsApi(unittest.TestCase):
    def test_missing_is_vulkan(self):
        self.assertEqual(v4bridge.job_gl({}), "vulkan")
        self.assertEqual(v4bridge.job_gl({"gl": ""}), "vulkan")
        self.assertEqual(v4bridge.job_gl({"gl": None}), "vulkan")

    def test_known_values(self):
        for v in ("vulkan", "directx", "opengl"):
            self.assertEqual(v4bridge.job_gl({"gl": v}), v)
        self.assertEqual(v4bridge.job_gl({"gl": "DirectX"}), "directx")

    def test_unknown_is_a_clear_error(self):
        for v in ("metal", "d3d11", 1, True, ["vulkan"]):
            with self.assertRaises(RuntimeError) as cm:
                v4bridge.job_gl({"gl": v})
            self.assertIn("vulkan, directx, opengl", str(cm.exception))

    def test_sketch_passes_gl_to_render_for_video_and_still(self):
        from unittest import mock
        import sketch
        calls = []
        work = tempfile.mkdtemp()  # render_v4 clears work\still.jpg before a still
        fake = lambda args, work, on_line=None: calls.append(args) or []  # noqa: E731
        with mock.patch.object(v4bridge, "run_node", fake), mock.patch.object(sketch, "run_ff", lambda *a, **k: None), \
                mock.patch.object(sketch, "say", lambda *a: None):
            sketch.render_v4("ff", {"gl": "opengl"}, work, "t.json", "a.wav", os.path.join(work, "o.mp4"), 30, False, 30, None)
            sketch.render_v4("ff", {}, work, "t.json", "a.wav", os.path.join(work, "o.mp4"), 30, False, 30, 12)
        self.assertEqual(calls[0][-2:], ["--gl", "opengl"])
        self.assertIn("--still", calls[1])
        self.assertEqual(calls[1][-2:], ["--gl", "vulkan"])


def pb(who, action="talk", **o):
    return {"who": who, "say": "line", "action": action, **o}


def spacing(where):
    """The smallest distance between two people on stage in any beat."""
    gaps = [b - a for w in where for a, b in zip(sorted(w.values()), sorted(w.values())[1:])]
    return min(gaps) if gaps else 9


class Stage(unittest.TestCase):
    CAST6 = [{"id": c, "name": c.title()} for c in ("ray", "max", "bibi", "dex", "zed", "ola")]

    def test_two_or_three_people_keep_the_old_places_and_no_extra_walks(self):
        for ids, xs in ((["ray", "max"], [-0.8, 0.8]), (["ray", "max", "bibi"], [-1.25, 0.0, 1.25])):
            beats = [pb(i) for i in ids] * 2
            marks, out, _ = v4bridge.stage_plan([{"id": i} for i in ids], beats)
            self.assertEqual([marks[i] for i in ids], xs)
            self.assertEqual(out, beats)

    def test_four_on_stage_keep_the_old_spread(self):
        ids = ["ray", "max", "bibi", "dex"]
        marks, _, _ = v4bridge.stage_plan([{"id": i} for i in ids], [pb(i) for i in ids])
        self.assertAlmostEqual(marks["ray"], -1.6)
        self.assertAlmostEqual(marks["dex"], 1.6)

    def test_places_follow_who_is_on_stage_not_the_whole_cast(self):
        beats = [pb("ray"), pb("max"), pb("bibi", "walk_in"), pb("ray"), pb("dex", "walk_in", also=[{"who": "ray", "action": "walk_out"}]),
                 pb("max"), pb("zed", "walk_in", also=[{"who": "bibi", "action": "walk_out"}]), pb("dex"), pb("ola", "walk_in"), pb("zed"),
                 pb("ray")]
        # ola comes in while max, dex and zed are on: 4. ray comes back at the end: 5, so let max leave first
        beats[9]["also"] = [{"who": "max", "action": "walk_out"}]
        sets = v4bridge.on_stage([c["id"] for c in self.CAST6], beats)
        self.assertLessEqual(max(map(len, sets)), 4)
        marks, out, where = v4bridge.stage_plan(self.CAST6, beats)
        self.assertEqual(len(where), len(beats))
        self.assertEqual((marks["ray"], marks["max"]), (-0.8, 0.8))  # two on stage at the start, not six
        self.assertGreaterEqual(spacing(where), 0.85)
        for w, s in zip(where, sets):
            self.assertLessEqual(len(w), 4)
            xs = sorted(w.values())
            self.assertEqual(xs, sorted(round(x, 3) for x in v4bridge.STAGE_LAYOUT[len(xs)]) if len(xs) == len(s) else xs)
        # when bibi walks in, the two already there make room (an "also" move for the listener, a move for the speaker)
        self.assertIn({"who": "ray", "move": -1.25}, out[2]["also"])
        self.assertIn({"who": "max", "move": 0.0}, out[2]["also"])
        self.assertNotIn("move", out[2])  # bibi walks in to her own mark
        # the input beats are not changed
        self.assertNotIn("also", beats[2])

    def test_the_scripts_own_move_wins(self):
        beats = [pb("ray", move=-1.4), pb("max"), pb("bibi", "walk_in", also=[{"who": "max", "move": -0.4}])]
        _, out, _ = v4bridge.stage_plan([{"id": i} for i in ("ray", "max", "bibi")], beats)
        self.assertEqual(out[0]["move"], -1.4)
        self.assertEqual([a for a in out[2]["also"] if a["who"] == "max"], [{"who": "max", "move": -0.4}])

    def test_a_move_onto_someone_stops_beside_them(self):
        # "The 3PM Pigeon" 2026-12-22: Vince stands at -0.8, the script sent Dot to -0.8, -0.7, -0.6 and -0.2:
        # the two cards stood inside each other for most of the reel
        beats = [pb("vince", also=[{"who": "dot", "move": -0.8, "look": "other"}]), pb("dot"), pb("vince"),
                 pb("dot", move=-0.7), pb("vince", also=[{"who": "dot", "move": -0.6}]), pb("vince", move=1.3),
                 pb("vince", also=[{"who": "dot", "move": -0.2}])]
        marks, out, where = v4bridge.stage_plan([{"id": "vince"}, {"id": "dot"}], beats)
        self.assertEqual((marks["vince"], marks["dot"]), (-0.8, 0.8))
        self.assertGreaterEqual(spacing(where), 0.85 - 1e-9)
        self.assertAlmostEqual(out[0]["also"][0]["move"], 0.05)  # walks up to him and stops at his side
        self.assertEqual(out[0]["also"][0]["look"], "other")
        # two moving in the same beat are checked against where the other ends: a swap of sides is kept
        swap = [pb("vince", move=0.6, also=[{"who": "dot", "move": -0.9}]), pb("dot")]
        _, out3, where3 = v4bridge.stage_plan([{"id": "vince"}, {"id": "dot"}], swap)
        self.assertEqual((out3[0]["move"], out3[0]["also"][0]["move"]), (0.6, -0.9))
        self.assertGreaterEqual(spacing(where3), 0.85 - 1e-9)
        # a move that is already clear is kept as written
        free = [pb("vince"), pb("dot", move=1.4)]
        _, out2, _ = v4bridge.stage_plan([{"id": "vince"}, {"id": "dot"}], free)
        self.assertEqual(out2[1]["move"], 1.4)

    def test_five_on_stage_is_stopped_with_the_line_number(self):
        beats = [pb(c["id"]) for c in self.CAST6[:5]]
        with self.assertRaises(RuntimeError) as e:
            v4bridge.stage_plan(self.CAST6[:5], beats)
        self.assertIn("Line 1 would put 5 people on stage", str(e.exception))
        self.assertIn("At most 4", str(e.exception))

    def test_someone_walking_out_still_counts_in_that_beat(self):
        beats = [pb("ray"), pb("max"), pb("bibi"), pb("dex"), pb("zed", "walk_in", also=[{"who": "ray", "action": "walk_out"}])]
        with self.assertRaises(RuntimeError) as e:
            v4bridge.stage_plan(self.CAST6[:5], beats)
        self.assertIn("Line 5", str(e.exception))
        beats[3]["also"] = [{"who": "ray", "action": "walk_out"}]  # leaves one line earlier: fine
        v4bridge.stage_plan(self.CAST6[:5], beats)

    def test_a_late_speaker_without_walk_in_is_on_stage_from_the_start(self):
        beats = [pb("ray"), pb("max"), pb("bibi"), pb("dex"), pb("zed")]
        self.assertEqual(len(v4bridge.on_stage([c["id"] for c in self.CAST6[:5]], beats)[0]), 5)

    def test_someone_leaving_in_the_first_line_gets_their_own_place_first(self):
        # review 2026-12-22: dex was given mark 0, on top of max, and walked off through the others
        ids = ["ray", "max", "bibi", "dex"]
        beats = [pb("ray", also=[{"who": "dex", "action": "walk_out"}]), pb("max"), pb("bibi")]
        marks, out, where = v4bridge.stage_plan([{"id": i} for i in ids], beats)
        self.assertEqual(sorted(round(marks[i], 3) for i in ids), sorted(round(x, 3) for x in v4bridge.STAGE_LAYOUT[4]))
        self.assertNotIn("dex", where[0])  # gone after line 1
        self.assertEqual(sorted(where[1].values()), sorted(round(x, 3) for x in v4bridge.STAGE_LAYOUT[3]))
        self.assertGreaterEqual(spacing(where), 0.85)

    def test_given_marks_are_kept(self):
        marks, _, _ = v4bridge.stage_plan([{"id": "ray", "x": -1.0}, {"id": "max", "x": 1.0}], [pb("ray"), pb("max")])
        self.assertEqual(marks, {"ray": -1.0, "max": 1.0})


class Story(unittest.TestCase):
    """Narrated story reels: the narrator is not on stage, the hero is one big thing that leaves the stage line."""

    def test_the_narrator_is_not_counted_or_placed_and_show_puts_one_on_stage(self):
        ids = ["ray", "max"]
        beats = [pb("ray"), pb("narrator"), pb("narrator", show="max", move=0.3), pb("narrator", show="ghost")]
        sets = v4bridge.on_stage(ids, beats)
        self.assertEqual(sets, [{"ray", "max"}] * 4)
        marks, out, _ = v4bridge.stage_plan([{"id": i} for i in ids], beats)
        self.assertEqual(set(marks), {"ray", "max"})
        self.assertEqual(out[2]["move"], 0.3)
        # four people and a narrator line is still four
        four = ["ray", "max", "bibi", "dex"]
        v4bridge.stage_plan([{"id": i} for i in four], [pb(i) for i in four] + [pb("narrator")])

    def test_a_beat_with_nobody_on_stage_does_not_crash(self):
        # review fix 2026-12-22: STAGE_LAYOUT had no entry for 0 people (KeyError 0)
        self.assertEqual(v4bridge.stage_plan([], [pb("narrator")])[0], {})
        marks, _, where = v4bridge.stage_plan([{"id": "ray"}], [pb("narrator"), pb("ray", "walk_in")])
        self.assertEqual((marks, where), ({"ray": 0.0}, [{}, {"ray": 0.0}]))
        marks, _, where = v4bridge.stage_plan([{"id": "ray"}], [pb("ray"), pb("ray", "walk_out"), pb("narrator")])
        self.assertEqual(where[-1], {})

    def test_a_narrator_line_that_shows_someone_brings_them_in(self):
        sets = v4bridge.on_stage(["ray", "max"], [pb("ray"), pb("narrator", "walk_in", show="max")])
        self.assertEqual(sets, [{"ray"}, {"ray", "max"}])

    def test_narrator_beats_reach_the_timeline_marked_and_old_beats_do_not_change(self):
        cast = [{"id": "max", "name": "Max", "color": "#ff8c42", "x": 0.0, "stick": STICK}]
        n = {**sbeat("Once upon a time", 0.12, who="narrator"), "show": "max", "env": []}
        t = v4bridge.build_timeline({"set": "field"}, [sbeat("Hi there", 0.1), n], 3.0, 90, cast, "final")
        self.assertNotIn("narr", t["beats"][0])
        self.assertNotIn("show", t["beats"][0])
        self.assertEqual((t["beats"][1]["narr"], t["beats"][1]["show"], t["beats"][1]["env"]), (True, "max", []))
        self.assertNotIn("hero", t)

    def test_hero_from_an_example_with_its_path(self):
        h, cast = v4bridge.hero_of({"hero": {"thing": "monster", "x": -4, "z": -6, "h": 4.5,
                                             "path": [{"t": 9, "x": 0, "z": -6}, {"t": 2, "x": -2, "z": -6}]}}, [{"id": "max"}])
        self.assertEqual((h["id"], h["name"], h["char"]["kind"], h["x"], h["z"], h["h"]), ("monster", "Grumbo", "thing", -4.0, -6.0, 4.5))
        self.assertEqual([k["t"] for k in h["path"]], [2.0, 9.0])
        self.assertEqual(h["char"]["line"], v4bridge.LINE)
        self.assertEqual(cast, [{"id": "max"}])

    def test_hero_from_the_cast_leaves_the_stage_line(self):
        thing = {"kind": "thing", "name": "Bolt", "size": {"w_m": 2, "h_m": 1.5}, "parts": []}
        cast = [{"id": "max"}, {"id": "bolt", "name": "Bolt", "char": thing}]
        h, rest = v4bridge.hero_of({"hero": {"id": "bolt", "scale": 2}}, cast)
        self.assertEqual((h["id"], h["scale"], [c["id"] for c in rest]), ("bolt", 2.0, ["max"]))
        t = v4bridge.build_timeline({"set": "field"}, [sbeat("Hi", 0.1)], 3.0, 90, [{**c, "x": 0.0} for c in rest], "final", h)
        self.assertEqual(t["hero"]["id"], "bolt")
        self.assertEqual([c["id"] for c in t["cast"]], ["max"])

    def test_a_bad_hero_is_a_clear_error(self):
        for hero, said in (({"id": "max"}, "is a person"), ({"thing": "dragon_king"}, "does not exist"), ({"thing": "../x"}, "fixtures/things"),
                           ({"x": 1}, "needs the id of a thing"), ("big", "must be an object"), ({"char": {"kind": "robot"}}, "must be a thing")):
            with self.assertRaises(RuntimeError) as e:
                v4bridge.hero_of({"hero": hero}, [{"id": "max", "stick": {}}])
            self.assertIn(said, str(e.exception), hero)
        self.assertEqual(v4bridge.hero_of({}, [{"id": "max"}]), (None, [{"id": "max"}]))

    def test_hero_moves_start_with_the_spoken_lines(self):
        h, _ = v4bridge.hero_of({"hero": {"thing": "monster", "path": [
            {"t": 2, "x": 1, "z": -4, "beat": 2}, {"t": 5, "x": 2, "z": -4, "beat": 3}, {"t": 9, "x": 3, "z": -4, "beat": 4}]}}, [])
        out = v4bridge.hero_on_beats(h, [0.1, 3.3, 7.7], 11.0)
        self.assertEqual(out["path"], [{"t": 3.3, "x": 1, "z": -4}, {"t": 7.7, "x": 2, "z": -4}, {"t": 11.0, "x": 3, "z": -4}])
        old, _ = v4bridge.hero_of({"hero": {"thing": "monster", "path": [{"t": 2, "x": 1, "z": -4}]}}, [])
        self.assertIs(v4bridge.hero_on_beats(old, [0.1], 3.0), old)


if __name__ == "__main__":
    unittest.main()
