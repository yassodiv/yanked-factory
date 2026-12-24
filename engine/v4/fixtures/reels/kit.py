"""Shared parts of the hand-made multi-scene reels: drawing helpers (Things and free parts), one engine v4 job per scene,
and the join (one voice level, one music bed per scene, sound effects, brightness per scene).

A reel file (dogs.py, moon.py, ...) defines REEL = {"name", "narrator", "scenes": [...], "sfx": fn(Mix)} and calls main(REEL).
    python <reel>.py [preview|final] [scene numbers]    render scenes, then join
    python <reel>.py join [preview|final]               join only
    python <reel>.py sheet                              paint every cast member once (jobs/<name>/sheet.png)
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
V4 = os.path.dirname(os.path.dirname(HERE))
ENGINE = os.path.dirname(V4)
ROOT = os.path.dirname(ENGINE)
sys.path.insert(0, ENGINE)
from music import fx_sound, music_bed  # noqa: E402
from sketch import SR, find_ffmpeg, run_ff, write_wav  # noqa: E402

LINE = "#1b2a52"
N = "narrator"


# ---- drawing
def P(id, shape, x, y, w, h, color, z, **k):
    return {"id": id, "shape": shape, "x": x, "y": y, "w": w, "h": h, "color": color, "z": z, **k}


def poly(id, pts, color, z, **k):
    """a polygon from points in metres"""
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x, y, w, h = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2, max(xs) - min(xs), max(ys) - min(ys)
    return P(id, "poly", round(x, 4), round(y, 4), round(w, 4), round(h, 4), color, z,
             pts=[[round((a - x) / w, 4), round((b - y) / h, 4)] for a, b in pts], **k)


def seg(x1, y1, x2, y2, color=LINE):
    return {"type": "line", "x1": x1, "y1": y1, "x2": x2, "y2": y2, "color": color}


def wag(r, speed=0.5, phase=0.0):
    return {"kind": "wag", "range": r, "speed": speed, "phase": phase}


def thing(name, w, h, view, main, second, accent, parts, face=None, rig=None, eyes="#3ef0ff"):
    t = {"kind": "thing", "name": name, "line": LINE, "size": {"w_m": w, "h_m": h}, "view": view,
         "palette": {"main": main, "second": second, "accent": accent, "eyes": eyes}, "rig": rig or {"type": "creature", "bob": 1, "idle": 1},
         "parts": parts}
    if face:
        t["face"] = face
    return t


def person(head="squircle", **k):
    return {"head": head, "line": LINE, **k}


def fixture(*path):
    with open(os.path.join(V4, "fixtures", *path), encoding="utf-8") as fh:
        return json.load(fh)


def who(cid, char, x, voice="am_michael", speed=1.0, color="#ffb703", name=None):
    return {"id": cid, "name": name or cid.title(), "color": color, "voice": voice, "speed": speed, "x": x, "char": char}


def b(speaker, say, **k):
    return {"who": speaker, "say": say, **k}


# ---- voices
def acted(reel, i, s, folder):
    """the scene with recorded lines from Gemini. reel["acting"] = {"voices": {who: voice}, "lines": {(scene, line): (style, text with tags or None)}}"""
    from gemini_voice import speak
    from render import write_wav as save
    from acted import trim
    from split_take import load_audio
    a, beats = reel["acting"], []
    for n, x in enumerate(s["beats"], 1):
        if not x["say"]:  # a silent beat: room for a sound or a look
            beats.append(x)
            continue
        style, text = a["lines"].get((i, n), ("", None))
        clip = load_audio(speak(text or x["say"].replace("*", ""), a["voices"][x["who"]], style))
        clip = trim(clip, len(x["say"].split()), (i, n) in a.get("calm", ()))
        path = os.path.join(folder, f"line_{n:02d}.wav")
        save(path, clip)
        beats.append({**x, "audio": path})
    return {**s, "beats": beats}


def takes(reel):
    """ask for every missing line of the reel in as few requests as possible: two speakers a request"""
    from gemini_voice import kept, speak_many
    a, by = reel["acting"], {}
    for i, s in enumerate(reel["scenes"], 1):
        for n, x in enumerate(s["beats"], 1):
            if not x["say"]:
                continue
            style, text = a["lines"].get((i, n), ("", None))
            v, text = a["voices"][x["who"]], text or x["say"].replace("*", "")
            if not os.path.exists(kept(v, style, text, 1)):
                by.setdefault(x["who"], []).append(((i, n), (str(x["who"] or "narrator"), v, style, text)))
    ids = list(by)
    for k in range(0, len(ids), 2):
        turns = [t for _, t in sorted(sum((by[w] for w in ids[k:k + 2]), []))]
        speak_many(turns)
        print(reel["name"], "take:", len(turns), "lines,", " + ".join(str(w) for w in ids[k:k + 2]), flush=True)


# ---- render
def render(reel, i, s, quality):
    d = os.path.join(ROOT, "jobs", reel["name"], f"s{i}")
    os.makedirs(d, exist_ok=True)
    if reel.get("acting"):
        s = acted(reel, i, s, d)
    s = {k: v for k, v in s.items() if k not in ("gamma", "music")}
    job = {"engine": "v4", "format": "story", "quality": quality, "handle": "@yanked.x", "title": f"{reel['name']} {i}", "props": [],
           "narrator": reel.get("narrator") or {"voice": "am_onyx", "speed": 1.12}, **s, "music": "off", "out": os.path.join(d, "final.mp4")}
    with open(os.path.join(d, "job.json"), "w", encoding="utf-8") as fh:
        json.dump(job, fh, ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, os.path.join(ENGINE, "sketch.py"), os.path.join(d, "job.json")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    notes = [x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ("WARNING", "FALLBACK", "UNKNOWN", "Error", "error"))]
    print(f"{reel['name']} scene {i}: exit {r.returncode}", *notes[-6:], sep="\n  ", flush=True)
    if r.returncode:
        raise SystemExit(1)


# ---- sound
def tone(freqs, dur, decay):
    t = np.arange(int(dur * SR)) / SR
    w = sum(a * np.sin(2 * np.pi * f * t) for f, a in freqs) * np.exp(-t * decay)
    w[:60] *= np.linspace(0, 1, 60)
    return (w / np.max(np.abs(w))).astype(np.float32)


def ding():
    return tone([(1320, 1), (2640, 0.4), (3960, 0.15)], 0.9, 6)


def tick():
    return tone([(1900, 1), (950, 0.6)], 0.06, 90)


def thud():
    return tone([(70, 1), (110, 0.5)], 0.5, 11)


def growl(dur=1.6, f0=62):
    t = np.arange(int(dur * SR)) / SR
    f = f0 + 26 * np.sin(np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(2 * np.pi * 23 * t))) / SR
    w = np.tanh(1.8 * sum(np.sin(ph * k) / k for k in range(1, 9))) * np.sin(np.pi * t / dur) ** 0.6
    return (w / np.max(np.abs(w))).astype(np.float32)


def bark():
    def one(f):
        t = np.arange(int(0.16 * SR)) / SR
        ph = 2 * np.pi * np.cumsum(f * (1 + 0.5 * np.exp(-t * 25))) / SR
        rough = np.random.default_rng(3).normal(0, 0.35, len(t))
        return np.tanh(2.5 * (sum(np.sin(ph * k) / k for k in range(1, 7)) + rough)) * np.sin(np.pi * t / 0.16) ** 0.5
    gap = np.zeros(int(0.09 * SR))
    w = np.concatenate([one(330), gap, one(380)])
    return (w / np.max(np.abs(w))).astype(np.float32)


class Mix:
    """what a reel's sfx(m) gets: m.put(sound, time in the reel, level), m.at(scene, line), m.end(scene, line), m.cut(scene)"""
    def __init__(self, mix, cuts, tls):
        self.mix, self.cuts, self.tls = mix, cuts, tls

    def cut(self, scene):
        return self.cuts[scene - 1] / SR

    def at(self, scene, line):
        return self.cut(scene) + self.tls[scene - 1]["beats"][line - 1]["s0"]

    def end(self, scene, line):
        x = self.tls[scene - 1]["beats"][line - 1]
        return self.cut(scene) + x["s0"] + x["dur"]

    def word(self, scene, line, n):
        """when the n-th word of a line is said (0 = first, -1 = last)"""
        return self.at(scene, line) + self.tls[scene - 1]["beats"][line - 1]["words"][n]["t0"]

    def put(self, w, t, level, under=None):
        """under = how much of the sound is left while somebody speaks (0.1 = -20 dB). Always give it to rain, wind, thunder: noise hides consonants"""
        if w is None:
            return
        a = max(0, int(t * SR))
        k = min(len(w), len(self.mix) - a)
        if k > 0:
            w = w[:k] * level
            self.mix[a:a + k] += w if under is None else w * self.gaps(under)[a:a + k]

    def gaps(self, low):
        """1 where nobody speaks, `low` under a line, with 0.12 s ramps that are finished before the first word"""
        g = np.ones(len(self.mix), np.float32)
        for i, tl in enumerate(self.tls, 1):
            for n, x in enumerate(tl["beats"], 1):
                if x["dur"] > 0 and x.get("words"):
                    g[max(0, int((self.at(i, n) - 0.12) * SR)):int((self.end(i, n) + 0.12) * SR)] = low
        k = int(0.12 * SR)
        c = np.cumsum(np.concatenate([np.full(k, g[0]), g, np.full(k, g[-1])]), dtype=np.float64)
        return ((c[2 * k:] - c[:-2 * k]) / (2 * k))[:len(g)].astype(np.float32)


def join(reel, quality):
    ff, work, scenes = find_ffmpeg(), os.path.join(ROOT, "jobs", reel["name"]), reel["scenes"]
    voices, beds, cuts, tls = [], [], [], []
    for i, s in enumerate(scenes, 1):
        d = os.path.join(work, f"s{i}")
        with open(os.path.join(d, "timeline.json"), encoding="utf-8") as fh:
            tl = json.load(fh)
        n = int(round(tl["frames"] / tl["fps"] * SR))
        raw = subprocess.run([ff, "-v", "error", "-i", os.path.join(d, "mix.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        v = np.frombuffer(raw, np.float32)[:n]
        v = np.pad(v, (0, n - len(v)))
        speech = [(x["s0"], x["s0"] + x["dur"]) for x in tl["beats"] if x["dur"] > 0 and x.get("words")]
        rms = float(np.sqrt(np.mean(np.concatenate([v[int(a * SR):int(z * SR)] for a, z in speech]) ** 2)))
        bed = music_bed((n + 2) / SR, s["music"], reel.get("seed", 7), speech, speech[-1] if i == len(scenes) else None, 0.12)
        cuts.append(sum(len(x) for x in voices))
        voices.append(v * (0.12 / rms))
        beds.append(np.resize(bed[:n], n))
        tls.append(tl)
    m = Mix(np.concatenate(voices) + np.concatenate(beds), cuts, tls)
    for i in range(2, len(scenes) + 1):
        m.put(fx_sound("move", 0.9, 2), m.cut(i) - 0.35, 0.12)
    if reel.get("sfx"):
        reel["sfx"](m)
    raw, wav, lst = (os.path.join(work, x) for x in ("mix_raw.wav", "mix.wav", "pics.txt"))
    write_wav(raw, m.mix / np.max(np.abs(m.mix)) * 0.9)
    run_ff(ff, ["-i", raw, "-af", "highpass=f=55,acompressor=threshold=-18dB:ratio=2:attack=5:release=90,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                "-ar", "48000", "-ac", "2", wav])
    with open(lst, "w") as fh:
        fh.writelines(f"file 's{i}/picture.mp4'\n" for i in range(1, len(scenes) + 1))
    ends = cuts[1:] + [len(m.mix)]
    eq = [f"eq=gamma={s['gamma']}:contrast=1.12:saturation=1.3:enable='between(t,{a / SR:.3f},{z / SR - 0.017:.3f})'" for s, a, z in zip(scenes, cuts, ends) if s.get("gamma")]
    out = os.path.join(work, f"{quality}.mp4")
    run_ff(ff, ["-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", ",".join([*eq, "scale=1080:1920:flags=lanczos", "format=yuv420p"]),
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print(reel["name"], "cuts (s):", [round(c / SR, 2) for c in cuts], "length", round(len(m.mix) / SR, 2), out, flush=True)
    run_ff(ff, ["-i", out, "-vf", "fps=1.4,scale=200:-1,tile=10x7", "-frames:v", "1", "-update", "1", os.path.join(work, "contact.jpg")])


def sheet(reel):
    """every different look in the reel on one picture"""
    seen, cast = set(), []
    for s in reel["scenes"]:
        for c in [*s["cast"], *([{**s["hero"], "name": s["hero"]["id"]}] if s.get("hero") else [])]:
            key = json.dumps(c["char"], sort_keys=True)
            if key not in seen:
                seen.add(key)
                cast.append({"id": f"{c['id']}{len(cast)}", "name": c["name"], "color": "#ffb703", "x": 0, "char": c["char"]})
    work = os.path.join(ROOT, "jobs", reel["name"])
    os.makedirs(work, exist_ok=True)
    props = os.path.join(work, "sheet.json")
    with open(props, "w", encoding="utf-8") as fh:
        json.dump({"cast": cast}, fh)
    r = subprocess.run(["npx.cmd", "remotion", "still", "src/index.ts", "ThingSheet", os.path.join(work, "sheet.png"), f"--props={props}"], cwd=V4, capture_output=True, text=True, encoding="utf-8", errors="replace")
    print(reel["name"], "sheet: exit", r.returncode, *[x for x in (r.stdout + r.stderr).splitlines() if "FALLBACK" in x or "rror" in x][:12], sep="\n  ")


def main(reel):
    args = sys.argv[1:]
    if "gemini" in args:  # acted voices, in a folder of its own: the first version stays
        reel = {**reel, "name": reel["name"] + "_gemini", "acting": reel["gemini"]}
        takes(reel)
        if "takes" in args:
            return
    if "sheet" in args:
        return sheet(reel)
    q = "final" if "final" in args else "preview"
    if "join" not in args:
        want = [int(a) for a in args if a.isdigit()] or range(1, len(reel["scenes"]) + 1)
        for i in want:
            render(reel, i, reel["scenes"][i - 1], q)
    join(reel, q)
