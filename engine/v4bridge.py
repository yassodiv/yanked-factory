"""Python side of engine v4: job -> timeline.json, and running the Node engine (engine/v4)."""
import copy
import json
import math
import os
import re
import shutil
import subprocess
import threading

LINE = "#1b2a52"  # outline navy, picked by Yasser 2026-12-20 (same as LINE_DEFAULT in v4/src/char/spec.ts)
NODE_TIMEOUT = 6 * 3600
V4_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v4")


FPS_OPTIONS = (24, 30, 60, 120, 144)  # frame rates a reel can be rendered at (engine v4); 30 = the default and the old output
STILL_FPS = 30  # old jobs give "still" as a frame number at 30 fps


def job_fps(job):
    """The reel's frame rate from job.json: missing = 30; anything outside FPS_OPTIONS is an error."""
    v = job.get("fps")
    if v is None or v == "":
        return 30
    try:
        f = float(v)
        if not math.isfinite(f):
            f = None
    except (TypeError, ValueError):
        f = None
    if isinstance(v, bool) or f is None or f != int(f) or int(f) not in FPS_OPTIONS:
        raise RuntimeError(f"Frame rate '{v}' is not allowed: use one of {', '.join(map(str, FPS_OPTIONS))} fps")
    return int(f)


GL_OPTIONS = ("vulkan", "directx", "opengl")  # graphics API Chrome draws with (laptop setting, same picture)


def job_gl(job):
    """The graphics API from job.json "gl": missing = vulkan; anything else outside GL_OPTIONS is an error.
    vulkan and directx draw on the external card (RTX); opengl always on the built-in Intel card (measured)."""
    v = job.get("gl")
    if v is None or v == "":
        return "vulkan"
    if not isinstance(v, str) or v.strip().lower() not in GL_OPTIONS:
        raise RuntimeError(f"Graphics API '{v}' is not known: use one of {', '.join(GL_OPTIONS)}")
    return v.strip().lower()


def frames_of(total, fps):
    """Frames for a reel of total seconds."""
    return int(math.ceil(total * fps))


def still_sec(job):
    """Seconds of the thumbnail still, or None when no still is asked for. "still_sec" wins; old jobs carry
    "still" as a frame number at 30 fps (0 or missing = no still, as before)."""
    if job.get("still_sec") is not None and job.get("still_sec") != "":
        return max(0.0, float(job["still_sec"]))
    if job.get("still"):
        return float(job["still"]) / STILL_FPS
    return None


def still_frame(job, fps, nfr, first=0):
    """The still as a frame number at fps, inside [first, nfr - 1 + first]; None when no still is asked for."""
    s = still_sec(job)
    if s is None:
        return None
    return max(first, min(nfr - 1 + first, int(round(s * fps))))


def char_from_stick(stick, color):
    """v4 look from today's stick spec: same fields + head shape (fixed by the seed) + line colour"""
    c = copy.deepcopy(stick or {})
    c["top"] = {"type": "tshirt", **(c.get("top") or {})}
    c["top"].setdefault("color", color)
    c["head"] = ("round", "squircle")[int(c.get("seed") or 0) % 2]
    c["line"] = LINE
    return c


NARRATOR = "narrator"  # the voice-over's beat speaker id (same as sketch.NARRATOR)
THINGS_DIR = os.path.join(V4_DIR, "fixtures", "things")


def speaker(b, ids=None):
    """Who acts a line on stage: the speaker; on a narrator line the cast member it shows ("show"), or nobody ("")."""
    if b.get("who") == NARRATOR:
        s = b.get("show") or ""
        return s if ids is None or s in ids else ""
    return b["who"]


def is_thing(member):
    """A cast member whose char is a thing (any object drawn in the character style, v4/src/thing/spec.ts)."""
    return isinstance(member.get("char"), dict) and member["char"].get("kind") == "thing"


def char_of(member):
    """The v4 look of a cast member. A thing keeps its own spec (only the outline colour is forced): the person
    fields of char_from_stick must never be mixed into it."""
    if is_thing(member):
        return {**copy.deepcopy(member["char"]), "line": LINE}
    return {**char_from_stick(member.get("stick"), member.get("color") or "#ffb703"), **(member.get("char") or {})}


def tail_of(job):
    """Seconds after the last line. Short, so the reel loops; an A or B ending gives the viewer time to choose."""
    return 1.5 if job.get("ending") == "ab" else 0.45


def hero_of(job, cast):
    """The story's hero (job "hero") for engine/v4/src/story/hero.ts, and the cast without it. The hero is one big
    thing: "id" names a thing in the cast (it leaves the stage line), else "char" is a thing spec, else "thing" names an
    example in engine/v4/fixtures/things. x, z = where it stands (metres); h = height in metres or scale = times its
    size; path = [{t, x, z}] it walks or rolls through (t in seconds). Returns (None, cast) without a hero."""
    h = job.get("hero")
    if not h:
        return None, cast
    if not isinstance(h, dict):
        raise RuntimeError("hero must be an object: {\"id\" or \"thing\" or \"char\", \"x\", \"z\", \"h\", \"path\"}")
    hid = str(h.get("id") or h.get("thing") or "hero")
    member = next((c for c in cast if c["id"] == hid), None)
    if member is not None:
        if not is_thing(member):
            raise RuntimeError(f"The hero '{hid}' is a person: the hero must be a thing (char.kind 'thing')")
        char, name = member["char"], member.get("name") or member["char"].get("name") or hid
        cast = [c for c in cast if c["id"] != hid]
    elif isinstance(h.get("char"), dict):
        char = h["char"]
        name = h.get("name") or char.get("name") or hid
    elif h.get("thing"):
        if not re.fullmatch(r"[a-z0-9_]+", str(h["thing"])):
            raise RuntimeError(f"hero thing '{h['thing']}': use the name of a file in engine/v4/fixtures/things")
        path = os.path.join(THINGS_DIR, f"{h['thing']}.json")
        if not os.path.exists(path):
            known = sorted(f[:-5] for f in os.listdir(THINGS_DIR) if f.endswith(".json"))
            raise RuntimeError(f"hero thing '{h['thing']}' does not exist (there are: {', '.join(known)})")
        with open(path, encoding="utf-8") as fh:
            char = json.load(fh)
        name = h.get("name") or char.get("name") or hid
    else:
        raise RuntimeError("The hero needs the id of a thing in the cast, a thing spec (char) or an example name (thing)")
    if not isinstance(char, dict) or char.get("kind") != "thing":
        raise RuntimeError(f"The hero '{hid}' must be a thing (char.kind 'thing')")

    def num(v, d=0.0):
        try:
            f = float(v)
        except (TypeError, ValueError):
            return d
        return f if math.isfinite(f) else d

    out = {"id": hid, "name": name, "char": {**copy.deepcopy(char), "line": LINE}, "x": num(h.get("x")), "z": num(h.get("z"))}
    for k in ("h", "scale"):
        if h.get(k) not in (None, "") and num(h.get(k)) > 0:
            out[k] = num(h[k])
    keys = [p for p in h.get("path") or [] if isinstance(p, dict)]
    if keys:
        out["path"] = sorted(({"t": max(0.0, num(p.get("t"))), "x": num(p.get("x")), "z": num(p.get("z")),
                               **({"beat": int(p["beat"])} if num(p.get("beat")) >= 1 else {})} for p in keys), key=lambda p: p["t"])
    return out, cast


def hero_on_beats(hero, starts, total):
    """Path keys with "beat" (1 = the first line) are reached when that line really starts; one past the last line = the
    end of the reel. The app only guesses "t" from the word count, and real voices drift from it by seconds.
    starts = the start of each line in seconds. "beat" is dropped: the timeline has t, x, z only."""
    if not hero or not any("beat" in p for p in hero.get("path") or []):
        return hero
    at = [*starts, total]
    keys = {}
    for p in hero["path"]:
        t = at[min(p["beat"], len(at)) - 1] if "beat" in p else p["t"]
        keys[t] = {"t": t, "x": p["x"], "z": p["z"]}
    return {**hero, "path": [keys[t] for t in sorted(keys)]}


def build_timeline(job, sbeats, total, nfr, cast, quality, hero=None):
    """The contract with engine/v4/src/timeline.ts. Beat times are seconds in the reel; word times are seconds
    from the start of the line (beat.s0); env is one mouth-opening value per frame (at the timeline fps) from s0."""
    from sketch import key_index

    fps = job_fps(job)

    beats = []
    for e in sbeats:
        ws = e.get("words") or []
        ki = key_index([w["w"] for w in ws], e.get("key")) if ws else -1
        beats.append({
            "who": e["who"], "say": (e.get("say") or "").replace("*", ""), "action": e["action"],
            "face": e.get("face") or None, "cam": e.get("cam") or None, "fx": e.get("fx") or [], "card": e.get("card") or "",
            "react": e.get("react") or None, "move": e.get("move"), "look": e.get("look") or None, "also": e.get("also") or [],
            "hold": job.get("ending") == "ab" and e is sbeats[-1],
            **({"narr": True, "show": e.get("show") or ""} if e["who"] == NARRATOR else {}),
            "t0": e["t0"], "t1": e["t1"], "s0": e["s0t"], "dur": e["dur"],
            "words": [{"w": w["w"].replace("*", ""), "t0": w["t0"], "t1": w["t1"], "key": i == ki} for i, w in enumerate(ws)],
            "env": [float(v) for v in e.get("env") or []],
        })
    t = {
        "version": 1, "fps": fps, "frames": nfr, "width": 1080, "height": 1920,
        "quality": "draft" if quality == "draft" else "final",
        "set": job.get("set") or "living", "mood": job.get("mood") or "",
        "props": [p for p in job.get("props") or [] if isinstance(p, dict)],
        "cast": [{"id": c["id"], "name": c.get("name") or c["id"], "color": c.get("color") or "#ffb703", "x": c["x"],
                  "char": char_of(c)} for c in cast],
        "beats": beats, "hookTitle": job.get("hook_title") or "", "handle": job.get("handle") or "@yanked.x",
        "draftLabel": "DRAFT" if quality == "draft" else "",
    }
    if hero:
        t["hero"] = hero
    still = still_frame(job, fps, nfr)
    if still is not None:  # not read by v4 (render.mjs takes --still); kept as the same frame number
        t["still"] = still
    return t


def find_node():
    p = shutil.which("node") or r"C:\Program Files\nodejs\node.exe"
    if not os.path.exists(p):
        raise RuntimeError("v4 render failed: Node.js not found")
    return p


def run_node(args, work, on_line=None):
    """Run node in the work folder and return its output lines (each also goes to on_line as it comes);
    on failure raise with the last 6 of them."""
    p = subprocess.Popen([find_node(), *args], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    late = threading.Event()
    timer = threading.Timer(NODE_TIMEOUT, lambda: (late.set(), p.kill()))
    timer.start()
    try:
        lines = []
        for l in p.stdout:
            if l.strip():
                lines.append(l.rstrip())
                if on_line:
                    on_line(lines[-1])
        rc = p.wait()
    finally:
        timer.cancel()
        p.stdout.close()
    if rc != 0:
        with open(os.path.join(work, "node.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        # node prints the reason first and a long stack after it: keep the reason
        said = [l for l in lines if not re.match(r"\s+at |Node\.js v|FRAME ", l)]
        reason = [l for l in said if re.match(r"\w*Error\b", l)][-1:]
        why = ["timed out"] if late.is_set() else []
        raise RuntimeError("v4 render failed: " + (" | ".join(why + reason + [l for l in said[-6:] if l not in reason]) or f"exit code {rc}"))
    return lines


# ---------------------------------------------------------------- who stands where (engine v4)
# Asked by Yasser 2026-12-21: more characters across a reel, but at most 4 on stage at once (5 people 0.8 m apart
# crowd together, 6 overlap). People come and go with the beat fields the app already has (walk_in, walk_out,
# "also" walk_out, a returning speaker hurries back), and the places are spread by who is on stage at that moment,
# not by the size of the whole cast. The app (stageOf in app/index.html) counts the same way and blocks the render
# before it is sent; this is the engine's own guard.
MAX_ON_STAGE = 4
STAGE_LAYOUT = {0: [], 1: [0.0], 2: [-0.8, 0.8], 3: [-1.25, 0.0, 1.25], 4: [-1.6, -1.6 / 3, 1.6 / 3, 1.6]}  # 1-4 as before


def on_stage(ids, beats):
    """Who is on stage during each beat, the way engine/v4/src/act/plan.ts moves people: everyone whose first line
    is not a walk_in starts on stage (also cast members with no lines); the speaker is always on (a walk_in, or a
    quick return after leaving); an "also" with a move brings that person in. Someone who leaves in a beat still
    counts in that beat, because they are still walking out while the next one walks in."""
    first = {}
    for b in beats:
        if speaker(b, ids):
            first.setdefault(speaker(b, ids), b.get("action"))
    on = {c for c in ids if first.get(c) != "walk_in"}
    out = []
    for b in beats:
        who = speaker(b, ids)  # a narrator line puts only the one it shows on stage (or nobody)
        during = set(on) | ({who} if who else set())
        also = [a for a in b.get("also") or [] if isinstance(a, dict) and a.get("who") in ids and a.get("who") != who]
        during |= {a["who"] for a in also if a.get("action") != "walk_out" and a.get("move") is not None}
        out.append(during)
        on = during - {a["who"] for a in also if a.get("action") == "walk_out"}
        if who and b.get("action") == "walk_out":
            on.discard(who)
    return out


GAP = 0.85  # metres between two people on stage: closer and the cards stand inside each other
STRIP = 1.6  # the outer places of four on stage


def clear_of(p, x, at, on, start=None):
    """Where p really stops when the script sends them to x: x itself if nobody on stage stands (or ends this beat,
    `at`) within GAP of it, else beside the nearest one on the side p aims for (or comes from), inside the strip.
    The script's move is kept whenever it is clear ("The 3PM Pigeon", 2026-12-22: Dot was sent onto Vince's spot
    and they stood in each other)."""
    others = [at[q] for q in on if q != p and at.get(q) is not None]
    for _ in range(2 * len(others) + 1):
        clash = [o for o in others if abs(o - x) < GAP - 1e-9]
        if not clash:
            return round(x, 3)
        o = min(clash, key=lambda o: abs(o - x))
        d = (1 if x > o else -1) if abs(x - o) > 1e-9 else (1 if (start if start is not None else x) >= o else -1)
        cand = o + d * GAP
        if abs(cand) > STRIP + 1e-9:
            cand = o - d * GAP
        x = cand
    return round(start, 3) if start is not None else round(x, 3)  # no free spot: stay where they are


def stage_plan(cast, beats):
    """Places for engine v4. Returns (marks {id: x}, beats with the extra walks, where {id: x} after each beat).
    Raises a clear error when a beat would put more than MAX_ON_STAGE people on stage.
    When the people on stage change, everyone on stage goes to the places for that many people (1-4: the same
    places as before); newcomers join at the side they come in from (a new face comes in on the side of someone
    leaving in the same beat, else new faces take turns: right, left, ...).
    The script's own "move" for a person in that beat wins. A cast where every member has "x" keeps those marks."""
    ids = [c["id"] for c in cast]
    name = {c["id"]: c.get("name") or c["id"] for c in cast}
    sets = on_stage(ids, beats)
    for i, s in enumerate(sets):
        if len(s) > MAX_ON_STAGE:
            who = ", ".join(name[p] for p in ids if p in s)
            raise RuntimeError(
                f"Line {i + 1} would put {len(s)} people on stage at once ({who}). At most {MAX_ON_STAGE} fit: "
                "let someone walk out first (walk_out) or bring the new one in later (walk_in).")
    beats = [{**b, "also": [dict(a) for a in b.get("also") or [] if isinstance(a, dict)]} for b in beats]
    if cast and all(c.get("x") is not None for c in cast):
        return {c["id"]: float(c["x"]) for c in cast}, beats, []
    mark, pos, side, order, where, prev, turn = {}, {}, {}, [], [], None, 0
    for i, (b, s) in enumerate(zip(beats, sets)):
        spk = speaker(b, ids)  # "" on a narrator line that shows nobody
        # someone told to walk out in this beat counts for the limit but gets no place: the rest spread out now.
        # In the first beat they still need a place (they stand there in the first frame, then leave), so the
        # others spread out in the next beat instead (review fix 2026-12-22: they were put at 0, on top of someone)
        gone = [a.get("who") for a in b["also"] if a.get("action") == "walk_out"]
        if i > 0:
            s = s - set(gone)
        door = next((-1 if pos[p] < 0 else 1 for p in gone if pos.get(p) is not None), None)
        order = [p for p in order if p in s]
        for p in [p for p in ids if p in s and p not in order]:
            if i == 0:
                order.append(p)
                continue
            if p not in side:  # a new face takes the place of one who leaves now, or comes in right, left, right ...
                side[p] = door or (1 if turn % 2 == 0 else -1)
                turn += 0 if door else 1
            order = order + [p] if side[p] > 0 else [p] + order
        if s != prev:
            for p, x in zip(order, STAGE_LAYOUT[len(order)]):
                if p not in mark:  # their mark is the first place they stand: no walk needed to get there
                    mark[p] = x
                    side.setdefault(p, -1 if x < 0 else 1)
                    if pos.get(p) is None and (p == spk or i == 0):
                        pos[p] = x
                        continue
                if pos.get(p) is not None and abs(pos[p] - x) < 0.05:
                    continue
                if pos.get(p) is None and p == spk and abs(x - mark[p]) < 0.05 and b.get("move") is None:
                    pos[p] = x  # coming back to their own mark: the engine walks them there anyway
                    continue
                if p == spk:
                    if b.get("move") is None:
                        b["move"] = round(x, 3)
                else:
                    a = next((a for a in b["also"] if a.get("who") == p), None)
                    if a is None:
                        b["also"].append({"who": p, "move": round(x, 3)})
                    elif a.get("action") != "walk_out" and a.get("move") is None:
                        a["move"] = round(x, 3)
                pos[p] = x
        prev = s
        # everyone told to move in this beat moves at the same time: check each one against where the others END
        goal = {k: pos.get(k) for k in pos}
        if spk and b.get("move") is not None:
            goal[spk] = float(b["move"])
        for a in b["also"]:
            if a.get("action") != "walk_out" and a.get("move") is not None:
                goal[a["who"]] = float(a["move"])
        if spk and b.get("move") is not None:
            b["move"] = clear_of(spk, float(b["move"]), goal, s, pos.get(spk))
            goal[spk] = pos[spk] = float(b["move"])
        for a in b["also"]:
            if a.get("action") == "walk_out":
                pos[a["who"]], side[a["who"]] = None, -1 if (pos.get(a["who"]) or 0) < 0 else 1
            elif a.get("move") is not None:
                a["move"] = clear_of(a["who"], float(a["move"]), goal, s, pos.get(a["who"]))
                goal[a["who"]] = pos[a["who"]] = float(a["move"])
        where.append({p: pos[p] for p in s if pos.get(p) is not None})
        if spk and b.get("action") == "walk_out":
            pos[spk], side[spk] = None, -1 if (pos.get(spk) or 0) < 0 else 1
    for p in ids:  # never on stage (cannot happen with the rules above): wait at the side
        mark.setdefault(p, 0.0)
    for b in beats:
        if not b["also"]:
            del b["also"]
    return mark, beats, where
