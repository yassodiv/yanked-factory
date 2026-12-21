"""Turn a written sketch (JSON) into an engine v4 job, and name every mistake before a render is wasted on it.

Usage: python make_job.py <sketch.json> [final|preview|draft]
Writes jobs/v4_<title>/job.json; then: python sketch.py <that job.json>
Sketch: title, set, mood, music, hook_title, cast [ids], marks {id: x}, props, beats, captions.instagram,
        fps (24, 30, 60, 120 or 144; missing = 30)
"""
import json
import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SETS = ("office", "living", "kitchen", "street", "park")
ACTIONS = ("talk wave point shrug jump surprised laugh angry sad facepalm think dance walk_in walk_out idle nod salute clap "
           "cross_arms").split()
FACES = ("neutral happy laugh sad angry rage scared shock surprised smug confused tired embarrassed worried greedy wink squint "
         "sob bored").split()
CAMS = "push pull close face low over two wide orbit rise sweep auto".split()
PROPS = ("office_chair sofa armchair coffee_table table chair tv fridge door plant floor_lamp bench street_lamp car bus_stop sign "
         "crate box_stack trash_can traffic_cone tree bush rock money_pile crowd").split()
MOODS = ("", "day", "morning", "overcast", "golden", "storm", "night", "indoor_warm", "indoor_cool")
LOOKS = ("camera", "other", "away", "around")
FPS_OPTIONS = (24, 30, 60, 120, 144)  # same list as v4bridge.FPS_OPTIONS
NEAR = 0.8  # metres: closer than this two heads overlap


def cast_list():
    with open(os.path.join(HERE, "v4", "fixtures", "cast.json"), encoding="utf-8") as fh:
        return {c["id"]: c for c in json.load(fh)}


def marks(sketch):
    ids = sketch["cast"]
    n = len(ids)
    spread = {1: [0.0], 2: [-0.8, 0.8], 3: [-1.25, 0.0, 1.25]}.get(n) or [-1.6 + 3.2 * i / (n - 1) for i in range(n)]
    return {i: float((sketch.get("marks") or {}).get(i, x)) for i, x in zip(ids, spread)}


def problems(sketch):
    out = []
    known = cast_list()
    ids = sketch.get("cast") or []
    out += [f"cast: '{i}' does not exist" for i in ids if i not in known]
    if sketch.get("set") not in SETS:
        out.append(f"set: '{sketch.get('set')}' is not built yet ({', '.join(SETS)})")
    if (sketch.get("mood") or "") not in MOODS:
        out.append(f"mood: unknown '{sketch['mood']}'")
    fps = sketch.get("fps")
    if fps not in (None, "") and (isinstance(fps, bool) or not isinstance(fps, (int, float)) or fps not in FPS_OPTIONS):
        out.append(f"fps: '{fps}' is not allowed ({', '.join(map(str, FPS_OPTIONS))})")
    out += [f"props: v4 has no '{p.get('name')}'" for p in sketch.get("props") or [] if p.get("name") not in PROPS]
    at = marks(sketch) if ids else {}
    on = {i: not any(b["who"] == i for b in sketch["beats"]) or next(b for b in sketch["beats"] if b["who"] == i).get("action") != "walk_in"
          for i in ids}
    words = 0
    for n, b in enumerate(sketch["beats"], 1):
        who, say = b.get("who"), b.get("say") or ""
        words += len(say.split())
        if who not in ids:
            out.append(f"beat {n}: speaker '{who}' is not in the cast")
            continue
        for key, ok in (("action", ACTIONS), ("face", FACES), ("react", FACES), ("cam", CAMS), ("look", LOOKS)):
            if b.get(key) and b[key] not in ok:
                out.append(f"beat {n}: unknown {key} '{b[key]}'")
        if n == 1 and b.get("action") == "walk_in":
            out.append("beat 1: walk_in leaves the first frame empty")
        if len(say.split()) > 16:
            out.append(f"beat {n}: {len(say.split())} words is too long for one line")
        for f in b.get("fx") or []:
            if f.get("do") not in ("appear", "drop"):
                out.append(f"beat {n}: v4 cannot show the event '{f.get('do')}'")
            if f.get("what") not in PROPS:
                out.append(f"beat {n}: v4 has no '{f.get('what')}'")
        on[who] = True  # who speaks comes in by themselves if they were out
        if b.get("move") is not None:
            at[who] = float(b["move"])
        for a in b.get("also") or []:
            if a.get("who") not in ids:
                out.append(f"beat {n}: '{a.get('who')}' in also is not in the cast")
            elif a.get("action") == "walk_out":
                on[a["who"]] = False
            elif a.get("move") is not None:
                at[a["who"]] = float(a["move"])
                on[a["who"]] = True
            elif not on.get(a["who"]):
                out.append(f"beat {n}: '{a['who']}' has left the scene and cannot be directed")
        if b.get("action") == "walk_out":
            on[who] = False
        here = sorted((at[i], i) for i in ids if on.get(i))
        out += [f"beat {n}: {p} and {q} stand on top of each other ({y - x:.2f} m apart)"
                for (x, p), (y, q) in zip(here, here[1:]) if y - x < NEAR - 1e-6]
    if not 85 <= words <= 150 and len(sketch["beats"]) > 8:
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


def build(sketch, quality="final"):
    known = cast_list()
    at = marks(sketch)
    out = os.path.join(ROOT, "jobs", f"v4_{slug(sketch['title'])}", {"final": "final.mp4", "draft": "draft.mp4"}.get(quality, "preview.mp4"))
    cast = [{**{k: v for k, v in known[i].items() if k != "bio"}, "x": at[i]} for i in sketch["cast"]]
    job = {"engine": "v4", "out": out, "title": sketch["title"], "set": sketch["set"], "quality": quality,
            "mood": sketch.get("mood") or "", "music": sketch.get("music") or "auto", "shake": 1, "handle": "@yanked.x",
            "caption": (sketch.get("captions") or {}).get("instagram", ""), "hook_title": sketch.get("hook_title") or "", "ending": sketch.get("ending") or "",
            "cast": cast, "beats": sketch["beats"], "props": sketch.get("props") or []}
    if sketch.get("fps") not in (None, ""):  # no fps = 30 (old sketches give the same job as before)
        job["fps"] = int(sketch["fps"])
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
