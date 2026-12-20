"""Turn a written sketch (JSON) into an engine v4 job, and name every mistake before a render is wasted on it.

Usage: python make_job.py <sketch.json> [final|preview|draft]
Writes jobs/v4_<title>/job.json; then: python sketch.py <that job.json>
Sketch: title, set, mood, music, hook_title, cast [ids], marks {id: x}, props, beats, captions.instagram
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SETS = ("office", "living", "kitchen", "street", "park")
ACTIONS = ("talk wave point shrug jump surprised laugh angry sad facepalm think dance walk_in walk_out idle nod salute clap "
           "cross_arms").split()
FACES = ("neutral happy laugh sad angry rage scared shock surprised smug confused tired embarrassed worried greedy wink squint "
         "sob bored").split()
CAMS = "push pull close face low over two wide orbit rise sweep auto".split()
LOOKS = ("camera", "other", "away", "around")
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
        if b.get("action") == "walk_in":
            on[who] = True
        if b.get("move") is not None:
            at[who] = float(b["move"])
        for a in b.get("also") or []:
            if a.get("who") not in ids:
                out.append(f"beat {n}: '{a.get('who')}' in also is not in the cast")
            elif a.get("action") == "walk_out":
                on[a["who"]] = False
            elif a.get("move") is not None:
                at[a["who"]] = float(a["move"])
        if b.get("action") == "walk_out":
            on[who] = False
        here = sorted((at[i], i) for i in ids if on.get(i))
        out += [f"beat {n}: {p} and {q} stand on top of each other ({y - x:.2f} m apart)"
                for (x, p), (y, q) in zip(here, here[1:]) if y - x < NEAR - 1e-6]
    if not 85 <= words <= 150 and len(sketch["beats"]) > 8:
        out.append(f"{words} words: a 40-55 s sketch needs about 100-135")
    return out


def build(sketch, quality="final"):
    known = cast_list()
    at = marks(sketch)
    slug = re.sub(r"[^a-z0-9]+", "_", sketch["title"].lower()).strip("_")[:40]
    out = os.path.join(ROOT, "jobs", f"v4_{slug}", {"final": "final.mp4", "draft": "draft.mp4"}.get(quality, "preview.mp4"))
    cast = [{**{k: v for k, v in known[i].items() if k != "bio"}, "x": at[i]} for i in sketch["cast"]]
    return {"engine": "v4", "out": out, "title": sketch["title"], "set": sketch["set"], "quality": quality,
            "mood": sketch.get("mood") or "", "music": sketch.get("music") or "auto", "shake": 1, "handle": "@yanked.x",
            "caption": (sketch.get("captions") or {}).get("instagram", ""), "hook_title": sketch.get("hook_title") or "",
            "cast": cast, "beats": sketch["beats"], "props": sketch.get("props") or []}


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
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(job, indent=1, ensure_ascii=False) + "\n")
    print(path)


if __name__ == "__main__":
    main()
