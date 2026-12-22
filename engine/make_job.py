"""Turn a written sketch (JSON) into an engine v4 job, and name every mistake before a render is wasted on it.

Usage: python make_job.py <sketch.json> [final|preview|draft]
Writes jobs/v4_<title>/job.json; then: python sketch.py <that job.json>
Sketch: title, set, mood, music, hook_title, cast [ids], marks {id: x}, props, beats, captions.instagram,
        fps (24, 30, 60, 120 or 144; missing = 30)
A cast entry may also be a thing written in the sketch: {"id", "name", "char": {ThingSpec}, "voice"?, "speed"?}
(any object drawn in the character style: see engine/v4/src/thing/spec.ts). A thing needs no lines.
Narrated stories: beats with "who": "narrator" (a voice-over, up to 28 words, "show": a cast id that acts during it,
or empty/the hero's id = the hero or the world), "narrator": {"voice", "speed"}, "format": "story" (set by itself when
there are narrator lines), "hero": {"id" (a thing in the cast) | "thing" (an example in v4/fixtures/things) | "char",
"x", "z", "h" (metres tall) | "scale", "path": [{"t", "x", "z"}]} in the open set "field".
"""
import json
import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SETS = ("office", "living", "kitchen", "street", "park", "field")
ACTIONS = ("talk wave point shrug jump surprised laugh angry sad facepalm think dance walk_in walk_out idle nod salute clap "
           "cross_arms groove").split()
FACES = ("neutral happy laugh sad angry rage scared shock surprised smug confused tired embarrassed worried greedy wink squint "
         "sob bored").split()
CAMS = "push pull close face low over two wide orbit rise sweep auto aerial top track lowhero closeobj orbithero crane".split()
HIGH_CAMS = ("aerial", "top", "crane")  # story shots that go high: only the open set has room for them
NARRATOR = "narrator"  # the voice-over's beat speaker (same as sketch.NARRATOR)
NARR_WORDS = 28  # a narrator line may be longer than a character's (16)
OPEN_SETS = ("field",)
THINGS_DIR = os.path.join(HERE, "v4", "fixtures", "things")
PROPS = ("office_chair sofa armchair coffee_table table chair tv fridge door plant floor_lamp bench street_lamp car bus_stop sign "
         "crate box_stack trash_can traffic_cone tree bush rock money_pile crowd").split()
MOODS = ("", "day", "morning", "overcast", "golden", "storm", "night", "indoor_warm", "indoor_cool")
LOOKS = ("camera", "other", "away", "around")
FPS_OPTIONS = (24, 30, 60, 120, 144)  # same list as v4bridge.FPS_OPTIONS
NEAR = 0.8  # metres: closer than this two heads overlap

# Things: the same lists as engine/v4/src/thing/spec.ts (keep the two in step)
THING_SHAPES = ("ellipse", "rrect", "poly", "capsule", "blob", "tri", "arc")
THING_JOINTS = ("spin", "swing", "jaw", "bob", "wag")
THING_RIGS = ("none", "wheels", "walker", "creature", "machine")
THING_FACES = ("human", "screen", "none")
THING_DETAILS = ("stripes", "dots", "spots", "line")
THING_COLORS = ("main", "second", "accent", "eyes", "white", "dark")
THING_PIVOTS = ("center", "top", "bottom", "left", "right")
THING_MAX_PARTS = 40
THING_BLOCKED = re.compile(
    r"godzilla|king ?kong|pikachu|pok[eé]mon|mickey|minnie|shrek|sonic|mario|luigi|yoda|grogu|groot|minion|stitch|totoro|sully|"
    r"mike wazowski|cookie monster|elmo|transformer|optimus|bumblebee|mcqueen|herbie|batmobile|ferrari|lamborghini|porsche|tesla|"
    r"bmw|mercedes|toyota|honda|nissan|ford|chevrolet|volkswagen|audi|lego|disney|pixar|marvel|nintendo", re.I)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and abs(v) != float("inf")


def thing_problems(t):
    """Mistakes in a thing spec, named so the writer can fix them (the engine would quietly repair them)."""
    if not isinstance(t, dict) or t.get("kind") != "thing":
        return ["char.kind must be 'thing'"]
    out = []
    if THING_BLOCKED.search(str(t.get("name") or "")):
        out.append(f"name '{t.get('name')}' is a known character or brand: make up an original thing")
    size = t.get("size") or {}
    if not isinstance(size, dict):
        out.append(f"size must be an object {{w_m, h_m}} (got {size!r})")
        size = {}
    for k, lo, hi in (("w_m", 0.3, 6), ("h_m", 0.3, 4)):
        if not is_num(size.get(k)) or not lo <= size[k] <= hi:
            out.append(f"size.{k} must be {lo}-{hi} m (got {size.get(k)!r})")
    if t.get("view", "side") not in ("side", "front"):
        out.append(f"view '{t.get('view')}' (side or front)")
    rig = t.get("rig") or {}
    if not isinstance(rig, dict):
        out.append(f"rig must be an object {{type}} (got {rig!r}; type is one of {', '.join(THING_RIGS)})")
    elif rig.get("type", "none") not in THING_RIGS:
        out.append(f"rig.type '{rig.get('type')}' ({', '.join(THING_RIGS)})")
    parts = t.get("parts")
    if not isinstance(parts, list) or not 1 <= len(parts) <= THING_MAX_PARTS:
        return out + [f"parts: 1-{THING_MAX_PARTS} parts (got {len(parts) if isinstance(parts, list) else 'none'})"]
    ids = [p.get("id") if isinstance(p, dict) else None for p in parts]
    for i, p in enumerate(parts):
        if not isinstance(p, dict) or not isinstance(p.get("id"), str) or not p["id"]:
            out.append(f"part {i + 1}: needs an id")
            continue
        at = f"part '{p['id']}'"
        if ids.count(p["id"]) > 1:
            out.append(f"{at}: the id is used twice")
        if p.get("shape") not in THING_SHAPES:
            out.append(f"{at}: unknown shape '{p.get('shape')}' ({', '.join(THING_SHAPES)})")
        for k in ("x", "y", "w", "h"):
            if not is_num(p.get(k)):
                out.append(f"{at}: {k} must be a number (metres)")
        if p.get("shape") == "poly" and not (isinstance(p.get("pts"), list) and 3 <= len(p["pts"]) <= 12):
            out.append(f"{at}: a poly needs 3-12 pts")
        c = p.get("color")
        if not (isinstance(c, str) and (HEX.match(c) or c in THING_COLORS)):
            out.append(f"{at}: color '{c}' (a palette name or #rrggbb)")
        pv = p.get("pivot", "center")
        if not (pv in THING_PIVOTS or (isinstance(pv, list) and len(pv) == 2 and all(is_num(v) for v in pv))):
            out.append(f"{at}: pivot '{pv}' ({', '.join(THING_PIVOTS)} or [fx, fy])")
        if "joint" in p:
            j = p.get("joint")
            if not isinstance(j, dict):
                out.append(f"{at}: joint must be an object {{kind, ...}} (got {j!r}; kind is one of {', '.join(THING_JOINTS)})")
            elif j.get("kind") not in THING_JOINTS:
                out.append(f"{at}: unknown joint '{j.get('kind')}' ({', '.join(THING_JOINTS)})")
        det = p.get("detail") or []
        if not isinstance(det, list):
            out.append(f"{at}: detail must be a list of {{type}} (got {det!r})")
            det = []
        for d in det:
            if not isinstance(d, dict):
                out.append(f"{at}: each detail must be an object {{type, ...}} (got {d!r})")
            elif d.get("type") not in THING_DETAILS:
                out.append(f"{at}: unknown detail '{d.get('type')}' ({', '.join(THING_DETAILS)})")
        if "parent" in p and (not isinstance(p["parent"], str) or p["parent"] not in ids):
            out.append(f"{at}: parent '{p['parent']}' does not exist (a part id)")
    parent = {p["id"]: p.get("parent") for p in parts if isinstance(p, dict) and isinstance(p.get("id"), str)
              and isinstance(p.get("parent"), (str, type(None)))}
    for start in parent:
        seen, q = set(), start
        while q in parent and q not in seen:
            seen.add(q)
            q = parent[q]
        if q == start:
            out.append(f"part '{start}': its parents go round in a loop")
    face = t.get("face")
    if face is not None and not isinstance(face, dict):
        out.append(f"face must be an object {{part, style}} (got {face!r})")
    elif face is not None:
        if not isinstance(face.get("part"), str) or face.get("part") not in ids:
            out.append(f"face.part '{face.get('part')}' is not a part")
        if face.get("style", "human") not in THING_FACES:
            out.append(f"face.style '{face.get('style')}' ({', '.join(THING_FACES)})")
    return out


def hero_problems(sketch, ids, things):
    """Mistakes in the story's hero (sketch "hero"). things = {id: thing entry} of the cast."""
    h = sketch.get("hero")
    if h in (None, ""):
        return []
    if not isinstance(h, dict):
        return ["hero: must be an object with id (a thing in the cast), thing (an example name) or char (a thing spec)"]
    out = []
    if sketch.get("set") not in OPEN_SETS:
        out.append(f"hero: needs the open set ({', '.join(OPEN_SETS)}), not '{sketch.get('set')}'")
    if h.get("id") in ids:
        if h["id"] not in things:
            out.append(f"hero: '{h['id']}' is a person; the hero must be a thing")
    elif isinstance(h.get("char"), dict):
        out += [f"hero: {p}" for p in thing_problems(h["char"])]
    elif h.get("thing"):
        known = sorted(f[:-5] for f in os.listdir(THINGS_DIR) if f.endswith(".json"))
        if h["thing"] not in known:
            out.append(f"hero: thing '{h['thing']}' does not exist ({', '.join(known)})")
    else:
        out.append("hero: give id (a thing in the cast), thing (an example name) or char (a thing spec)")
    for k in ("x", "z"):
        if h.get(k) is not None and not is_num(h[k]):
            out.append(f"hero: {k} must be a number (metres)")
    if h.get("h") is not None and not (is_num(h["h"]) and 1 <= h["h"] <= 9):
        out.append(f"hero: h must be 1-9 m (got {h['h']!r})")
    if h.get("scale") is not None and not (is_num(h["scale"]) and 0.5 <= h["scale"] <= 6):
        out.append(f"hero: scale must be 0.5-6 (got {h['scale']!r})")
    path = h.get("path")
    if path is not None:
        if not isinstance(path, list) or not all(isinstance(p, dict) and all(is_num(p.get(k)) for k in ("t", "x", "z")) for p in path):
            out.append("hero: path must be a list of {t, x, z} numbers")
        else:
            ts = [p["t"] for p in path]
            if ts != sorted(ts) or len(set(ts)) != len(ts):
                out.append("hero: path times must go up")
            if any(abs(p["x"]) > 60 or abs(p["z"]) > 60 for p in path):
                out.append("hero: path must stay within 60 m of the middle")
    return out


def cast_id(c):
    """A cast entry is a cast.json id, or a thing written in the sketch (a dict with an id)."""
    return c.get("id") if isinstance(c, dict) else c


def half_width(c):
    """Half the room someone takes on stage: 0.4 m for a person (so two people need NEAR), half a thing's width."""
    if isinstance(c, dict):
        ch = c.get("char") if isinstance(c.get("char"), dict) else {}
        w = (ch.get("size") if isinstance(ch.get("size"), dict) else {}).get("w_m")
        if is_num(w):
            return max(0.4, min(3.0, w / 2))
    return NEAR / 2


def cast_list():
    with open(os.path.join(HERE, "v4", "fixtures", "cast.json"), encoding="utf-8") as fh:
        return {c["id"]: c for c in json.load(fh)}


def hero_member(sketch, ids):
    """The cast id of the story's hero when the hero is a member of the cast (it leaves the stage line), else None."""
    hd = sketch.get("hero") if isinstance(sketch.get("hero"), dict) else {}
    hero_id = (hd.get("id") or hd.get("thing") or "hero") if hd else None  # the same id as v4bridge.hero_of
    return hero_id if hero_id in ids else None


def marks(sketch):
    """Stage marks {id: x}. A hero that is a cast member is not on the stage line: the others spread without it
    (review fix 2026-12-22: it took a place, so a lone person stood 0.8 m off centre), and it gets 0 (not used)."""
    all_ids = [cast_id(c) for c in sketch["cast"]]
    hero = hero_member(sketch, all_ids)
    ids = [i for i in all_ids if i != hero]
    n = len(ids)
    spread = {0: [], 1: [0.0], 2: [-0.8, 0.8], 3: [-1.25, 0.0, 1.25]}.get(n) or [-1.6 + 3.2 * i / (n - 1) for i in range(n)]
    out = {i: float((sketch.get("marks") or {}).get(i, x)) for i, x in zip(ids, spread)}
    if hero is not None:
        out[hero] = 0.0
    return out


def problems(sketch):
    out = []
    known = cast_list()
    entries = sketch.get("cast") or []
    ids = [cast_id(c) for c in entries]
    out += [f"cast: '{i}' does not exist" for c, i in zip(entries, ids) if not isinstance(c, dict) and i not in known]
    for c in entries:
        if isinstance(c, dict):
            if not isinstance(c.get("id"), str) or not c["id"]:
                out.append("cast: a thing needs an id")
            elif c["id"] in known:
                out.append(f"cast: thing '{c['id']}' has the id of a cast member")
            out += [f"cast '{c.get('id')}': {p}" for p in thing_problems(c.get("char"))]
    out += [f"cast: '{i}' is in the cast twice" for i in sorted({i for i in ids if isinstance(i, str) and ids.count(i) > 1})]
    room = {cast_id(c): half_width(c) for c in entries}
    things = {c["id"]: c for c in entries if isinstance(c, dict) and isinstance(c.get("id"), str)}
    out += hero_problems(sketch, ids, things)
    hd = sketch.get("hero") if isinstance(sketch.get("hero"), dict) else {}
    hero_id = (hd.get("id") or hd.get("thing") or "hero") if hd else None  # the same id as v4bridge.hero_of
    hero = hero_id if hero_id in ids else None  # the hero is this cast member
    if sketch.get("set") not in SETS:
        out.append(f"set: '{sketch.get('set')}' is not built yet ({', '.join(SETS)})")
    if (sketch.get("mood") or "") not in MOODS:
        out.append(f"mood: unknown '{sketch['mood']}'")
    fps = sketch.get("fps")
    if fps not in (None, "") and (isinstance(fps, bool) or not isinstance(fps, (int, float)) or fps not in FPS_OPTIONS):
        out.append(f"fps: '{fps}' is not allowed ({', '.join(map(str, FPS_OPTIONS))})")
    out += [f"props: v4 has no '{p.get('name')}'" for p in sketch.get("props") or [] if p.get("name") not in PROPS]
    at = marks(sketch) if ids else {}
    staged = [i for i in ids if i != hero]  # the hero is not on the stage line

    def actor(b):  # who acts a line on stage: the speaker; on a narrator line the cast member it shows
        return (b.get("show") or None) if b.get("who") == NARRATOR else b.get("who")

    on = {i: not any(actor(b) == i for b in sketch["beats"]) or next(b for b in sketch["beats"] if actor(b) == i).get("action") != "walk_in"
          for i in staged}
    words = 0
    for n, b in enumerate(sketch["beats"], 1):
        who, say = b.get("who"), b.get("say") or ""
        words += len(say.split())
        narr = who == NARRATOR
        if hero_id and who == hero_id:
            out.append(f"beat {n}: the hero '{who}' cannot speak; let the narrator tell it")
            continue
        if not narr and who not in ids:
            out.append(f"beat {n}: speaker '{who}' is not in the cast")
            continue
        if b.get("show") and not narr:
            out.append(f"beat {n}: show is only for narrator lines")
        if narr and b.get("show") and b["show"] not in staged and b["show"] != hero_id:
            out.append(f"beat {n}: show '{b['show']}' is not in the cast")
        if b.get("cam") in HIGH_CAMS and sketch.get("set") not in OPEN_SETS:
            out.append(f"beat {n}: the '{b['cam']}' shot needs the open set ({', '.join(OPEN_SETS)})")
        who = actor(b) if narr else who
        if narr and who not in staged:
            who = None  # nobody acts this line on stage
        for key, ok in (("action", ACTIONS), ("face", FACES), ("react", FACES), ("cam", CAMS), ("look", LOOKS)):
            if b.get(key) and b[key] not in ok:
                out.append(f"beat {n}: unknown {key} '{b[key]}'")
        if n == 1 and b.get("action") == "walk_in":
            out.append("beat 1: walk_in leaves the first frame empty")
        if len(say.split()) > (NARR_WORDS if narr else 16):
            out.append(f"beat {n}: {len(say.split())} words is too long for one {'narrator ' if narr else ''}line")
        for f in b.get("fx") or []:
            if f.get("do") not in ("appear", "drop"):
                out.append(f"beat {n}: v4 cannot show the event '{f.get('do')}'")
            if f.get("what") not in PROPS:
                out.append(f"beat {n}: v4 has no '{f.get('what')}'")
        if who:
            on[who] = True  # who speaks comes in by themselves if they were out
        if who and b.get("move") is not None:
            at[who] = float(b["move"])
        for a in b.get("also") or []:
            if a.get("who") not in staged:
                out.append(f"beat {n}: '{a.get('who')}' in also is not in the cast")
            elif a.get("action") == "walk_out":
                on[a["who"]] = False
            elif a.get("move") is not None:
                at[a["who"]] = float(a["move"])
                on[a["who"]] = True
            elif not on.get(a["who"]):
                out.append(f"beat {n}: '{a['who']}' has left the scene and cannot be directed")
        if who and b.get("action") == "walk_out":
            on[who] = False
        here = sorted((at[i], i) for i in staged if on.get(i))
        out += [f"beat {n}: {p} and {q} stand on top of each other ({y - x:.2f} m apart)"
                for (x, p), (y, q) in zip(here, here[1:]) if y - x < room.get(p, NEAR / 2) + room.get(q, NEAR / 2) - 1e-6]
    story = any(b.get("who") == NARRATOR for b in sketch["beats"])
    if not story and not 85 <= words <= 150 and len(sketch["beats"]) > 8:
        out.append(f"{words} words: a 40-55 s sketch needs about 100-135")
    return out


def slug(title):
    """folder name; titles that are cut or have no Latin letters get a number so two sketches never share a folder"""
    s = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")
    return s if s and len(s) <= 40 else f"{s[:32]}_{zlib.crc32(title.encode('utf-8')) % 100000}".strip("_")


def keep_audio(job, old):
    """carry recorded lines over from the job file that is being replaced; returns the lines that no longer fit"""
    lost = []
    for o in old.get("beats") or []:
        if o.get("audio"):
            hit = next((b for b in job["beats"] if b["who"] == o["who"] and b["say"] == o["say"] and "audio" not in b), None)
            if hit:
                hit["audio"] = o["audio"]
            else:
                lost.append(o["say"])
    return lost


def thing_member(c, x):
    """A thing in the job's cast: its spec as char (the engine never mixes person fields into it)."""
    t = c["char"]
    m = {"id": c["id"], "name": c.get("name") or t.get("name") or c["id"],
         "color": c.get("color") or (t.get("palette") or {}).get("main") or "#ffb703", "char": t, "x": x}
    for k in ("voice", "speed", "voice_fx"):
        if c.get(k) is not None:
            m[k] = c[k]
    return m


def build(sketch, quality="final"):
    known = cast_list()
    at = marks(sketch)
    out = os.path.join(ROOT, "jobs", f"v4_{slug(sketch['title'])}", {"final": "final.mp4", "draft": "draft.mp4"}.get(quality, "preview.mp4"))
    cast = [thing_member(c, at[c["id"]]) if isinstance(c, dict) else {**{k: v for k, v in known[c].items() if k != "bio"}, "x": at[c]}
            for c in sketch["cast"]]
    job = {"engine": "v4", "out": out, "title": sketch["title"], "set": sketch["set"], "quality": quality,
            "mood": sketch.get("mood") or "", "music": sketch.get("music") or "auto", "shake": 1, "handle": "@yanked.x",
            "caption": (sketch.get("captions") or {}).get("instagram", ""), "hook_title": sketch.get("hook_title") or "", "ending": sketch.get("ending") or "",
            "cast": cast, "beats": sketch["beats"], "props": sketch.get("props") or []}
    if sketch.get("fps") not in (None, ""):  # no fps = 30 (old sketches give the same job as before)
        job["fps"] = int(sketch["fps"])
    # narrated stories (only when the sketch has them, so old sketches give the same job as before)
    if sketch.get("format") or any(b.get("who") == NARRATOR for b in sketch["beats"]):
        job["format"] = sketch.get("format") or "story"
    for k in ("narrator", "hero"):
        if sketch.get(k):
            job[k] = sketch[k]
    return job


def main():
    sketch = json.load(open(sys.argv[1], encoding="utf-8"))
    bad = problems(sketch)
    for b in bad:
        print("PROBLEM", b)
    if any(not re.match(r"\d+ words", b) for b in bad):
        sys.exit(1)
    job = build(sketch, sys.argv[2] if len(sys.argv) > 2 else "final")
    path = os.path.join(os.path.dirname(job["out"]), "job.json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            for say in keep_audio(job, json.load(fh)):
                print("RECORDING LOST (the line changed):", say)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(job, indent=1, ensure_ascii=False) + "\n")
    print(path)


if __name__ == "__main__":
    main()
