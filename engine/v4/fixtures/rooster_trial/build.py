"""The Rooster Trial (Basel, 1474): a narrated true story in five scenes, each its own engine v4 job (own place, light and
hero), joined into one reel with one sound mix.

python engine/v4/fixtures/rooster_trial/build.py [preview|final] [scene numbers, e.g. 2 4]   render scenes, then join
python engine/v4/fixtures/rooster_trial/build.py join [preview|final]                        join only
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ENGINE = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
ROOT = os.path.dirname(ENGINE)
WORK = os.path.join(ROOT, "jobs", "rooster_trial")
sys.path.insert(0, ENGINE)
from music import fx_sound, music_bed  # noqa: E402
from sketch import SR, find_ffmpeg, run_ff, write_wav  # noqa: E402

N = "narrator"


def spec(name):
    with open(os.path.join(HERE, name + ".json"), encoding="utf-8") as fh:
        return json.load(fh)


def who(cid, file, x, voice="am_michael", speed=1.0, color="#8a5a3c"):
    s = spec(file)
    return {"id": cid, "name": cid.title(), "color": color, "voice": voice, "speed": speed, "x": x, "char": s}


def judge(x):
    return who("judge", "judge", x, "bm_george", 0.98, "#8e1f2f")


def lawyer(x):
    return who("lawyer", "lawyer", x, "am_puck", 1.12, "#2f4a7a")


def henri(x, ghost=False):
    return who("henri", "rooster_ghost" if ghost else "rooster", x, "bm_fable", 1.02, "#f4efe2")


def b(speaker, say, **k):
    return {"who": speaker, "say": say, **k}


TOWN = {"id": "town", "char": None, "x": 0, "z": -9.5, "h": 9}


def scenes():
    town = {**TOWN, "char": spec("town")}
    return [
        {"set": "field", "mood": "day", "music": "sneaky", "hook_title": "They put a ROOSTER on trial",
         "hero": town, "cast": [henri(1.05), judge(-1.2), who("egg", "egg", -0.1)],
         "beats": [
             b(N, "In 1474, a city put this rooster on *trial*. His crime? He laid an *egg*.", show="henri", cam="push", card="Basel, 1474"),
             b("judge", "Did you lay this *egg*?", action="point", face="angry", cam="two"),
             b("henri", "I want a *lawyer*.", action="talk", face="smug", cam="close"),
             b(N, "But nobody was laughing. The whole city was *terrified* of what was inside.", show="egg", cam="push"),
         ]},
        {"set": "field", "mood": "night", "music": "tense",
         "hero": {"id": "basilisk", "char": spec("basilisk"), "x": -9, "z": -8, "h": 7,
                  "path": [{"t": 0.2, "x": -9, "z": -8}, {"beat": 3, "t": 7, "x": -1.2, "z": -4.6}]},
         "cast": [lawyer(1.0)],
         "beats": [
             b(N, "A *basilisk*. Half rooster, half serpent.", show="", cam="track"),
             b(N, "People believed one look from it could *kill* you.", show="", cam="lowhero"),
             b("lawyer", "I'd like a different *client*.", action="surprised", face="scared", look="camera", cam="over"),
         ]},
        {"set": "field", "mood": "day", "music": "sneaky",
         "hero": town, "cast": [judge(-1.4), lawyer(-0.05), henri(1.65)],
         "beats": [
             b("lawyer", "Your honour, he didn't *mean* to lay it!", action="shrug", face="worried", cam="two"),
             b("judge", "*Guilty*.", action="angry", face="angry", cam="close", pause=0.25, card="Guilty"),
             b("henri", "Of being *talented*?", face="shock", cam="close"),
         ]},
        {"set": "field", "mood": "golden", "music": "tense",
         "hero": town, "cast": [who("bruno", "executioner", -1.45, "am_onyx", 0.95, "#5a4030"), who("pyre", "pyre", 0.0), henri(1.75)],
         "beats": [
             b(N, "So they burned him at the *stake*. Together with the *egg*.", show="bruno", face="neutral", action="idle", cam="wide"),
             b("bruno", "Nothing *personal*.", action="shrug", face="embarrassed", cam="close"),
             b("henri", "That's my *child*, Bruno.", face="angry", cam="close"),
         ]},
        {"set": "field", "mood": "day", "music": "bouncy",
         "hero": {"id": "fountain", "char": spec("fountain"), "x": -1.1, "z": -2.6, "h": 4.2}, "cast": [henri(0.95, True)],
         "beats": [
             b(N, "Today, experts think he was probably just a *hen*.", show="henri", face="bored", cam="push"),
             b(N, "And that city's symbol, to this day? The *monster*.", show="", cam="orbithero"),
             b("henri", "He got a *fountain*?!", face="rage", cam="face"),
         ]},
    ]


def render(i, s, quality):
    d = os.path.join(WORK, f"s{i}")
    os.makedirs(d, exist_ok=True)
    music = s["music"]
    job = {"engine": "v4", "format": "story", "quality": quality, "handle": "@yanked.x", "title": f"Rooster trial {i}",
           "props": [], "narrator": {"voice": "am_onyx", "speed": 1.12}, **s, "music": "off", "out": os.path.join(d, "final.mp4")}
    with open(os.path.join(d, "job.json"), "w", encoding="utf-8") as fh:
        json.dump(job, fh, ensure_ascii=False, indent=1)
    with open(os.path.join(d, "style.txt"), "w") as fh:
        fh.write(music)
    r = subprocess.run([sys.executable, os.path.join(ENGINE, "sketch.py"), os.path.join(d, "job.json")], capture_output=True, text=True, encoding="utf-8", errors="replace")
    notes = [x for x in (r.stdout + r.stderr).splitlines() if any(k in x for k in ("GPU", "WARNING", "FALLBACK", "Error", "error", "DONE"))]
    print(f"scene {i}: exit {r.returncode}", *notes[-6:], sep="\n  ", flush=True)
    if r.returncode:
        raise SystemExit(1)


def knock(n=2):
    """a wooden gavel"""
    w = np.zeros(int(0.7 * SR), np.float32)
    t = np.arange(int(0.18 * SR)) / SR
    hit = (np.sin(2 * np.pi * 210 * t) * np.exp(-t * 45) + 0.6 * np.sin(2 * np.pi * 640 * t) * np.exp(-t * 80)).astype(np.float32)
    for k in range(n):
        a = int(k * 0.17 * SR)
        w[a:a + len(hit)] += hit
    return w / np.max(np.abs(w))


def roar():
    """a low creature growl"""
    t = np.arange(int(2.2 * SR)) / SR
    f = 62 + 26 * np.sin(np.pi * t / 2.2)
    ph = 2 * np.pi * np.cumsum(f * (1 + 0.05 * np.sin(2 * np.pi * 23 * t))) / SR
    w = sum(np.sin(ph * k) / k for k in range(1, 9))
    w = np.tanh(1.8 * w * (0.7 + 0.3 * np.sin(2 * np.pi * 27 * t))) * np.sin(np.pi * t / 2.2) ** 0.6
    return (w / np.max(np.abs(w))).astype(np.float32)


def join(quality):
    ff = find_ffmpeg()
    voices, beds, cuts, tls = [], [], [], []
    for i in range(1, 6):
        d = os.path.join(WORK, f"s{i}")
        tl = json.load(open(os.path.join(d, "timeline.json"), encoding="utf-8"))
        n = int(round(tl["frames"] / tl["fps"] * SR))
        raw = subprocess.run([ff, "-v", "error", "-i", os.path.join(d, "mix.wav"), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        v = np.frombuffer(raw, np.float32)[:n]
        v = np.pad(v, (0, n - len(v)))
        speech = [(x["s0"], x["s0"] + x["dur"]) for x in tl["beats"]]
        rms = float(np.sqrt(np.mean(np.concatenate([v[int(a * SR):int(z * SR)] for a, z in speech]) ** 2)))
        v = v * (0.12 / rms)
        style = open(os.path.join(d, "style.txt")).read()
        beds.append(np.resize(music_bed((n + 2) / SR, style, 7, speech, speech[-1] if i == 5 else None, 0.12)[:n], n))
        cuts.append(sum(len(x) for x in voices))
        voices.append(v)
        tls.append(tl)
    mix = np.concatenate(voices) + np.concatenate(beds)

    def put(w, at, level):
        a = max(0, int(at))
        k = min(len(w), len(mix) - a)
        mix[a:a + k] += w[:k] * level

    at = lambda i, k: cuts[i - 1] + tls[i - 1]["beats"][k - 1]["s0"] * SR  # noqa: E731
    dur = lambda i: tls[i - 1]["frames"] / tls[i - 1]["fps"]  # noqa: E731
    boom, wh = fx_sound("explode", 1.8, 1), None
    for c in cuts[1:]:  # a whoosh on every change of place
        wh = fx_sound("move", 0.9, 2) if wh is None else wh
        if wh is not None:
            put(wh, c - 0.35 * SR, 0.12)
    if boom is not None:
        put(boom, cuts[1], 0.4)
    put(roar(), cuts[1] + 0.1 * SR, 0.2)
    put(roar(), at(2, 3) - 1.1 * SR, 0.13)
    put(knock(3), at(3, 2) - 0.42 * SR, 0.5)
    fire = fx_sound("fire", min(6, dur(4)), 3)
    if fire is not None:
        put(fire, cuts[3], 0.1)
    peak = np.max(np.abs(mix))
    raw, wav = os.path.join(WORK, "mix_raw.wav"), os.path.join(WORK, "mix.wav")
    write_wav(raw, mix / peak * 0.9)
    run_ff(ff, ["-i", raw, "-af", "highpass=f=55,acompressor=threshold=-18dB:ratio=2:attack=5:release=90,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                "-ar", "48000", "-ac", "2", wav])
    lst = os.path.join(WORK, "pics.txt")
    with open(lst, "w") as fh:
        fh.writelines(f"file 's{i}/picture.mp4'\n" for i in range(1, 6))
    out = os.path.join(WORK, f"{quality}.mp4")
    run_ff(ff, ["-f", "concat", "-safe", "0", "-i", lst, "-i", wav, "-map", "0:v", "-map", "1:a", "-vf",
                # the night scene is too dark for a phone in daylight: lift it
                f"eq=gamma=1.35:saturation=1.12:enable='between(t,{cuts[1] / SR:.3f},{cuts[2] / SR - 0.017:.3f})',scale=1080:1920:flags=lanczos,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-profile:v", "high", "-colorspace", "bt709", "-color_primaries", "bt709",
                "-color_trc", "bt709", "-color_range", "tv", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    print("cuts (s):", [round(c / SR, 2) for c in cuts], "length", round(len(mix) / SR, 2), out)


if __name__ == "__main__":
    args = sys.argv[1:]
    q = "final" if "final" in args else "preview"
    if "join" not in args:
        want = [int(a) for a in args if a.isdigit()] or [1, 2, 3, 4, 5]
        for i, s in enumerate(scenes(), 1):
            if i in want:
                render(i, s, q)
    join(q)
