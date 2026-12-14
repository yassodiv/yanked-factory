"""Yanked Sketches: animated cartoon sketch renderer (Blender 3D).

Usage: python sketch.py <job.json>

job.json:
{
  "out": "D:/Videos/Yanked Factory/Yanked_Sk01_Title.mp4",
  "title": "The Subscription",
  "set": "living" | "kitchen" | "office" | "street" | "park",
  "cast": [ {"id": "max", "name": "Max", "color": "#ff8c42", "body": "bean|round|tall|small",
             "hat": "none|cap|tophat|beanie|bow|hair", "hat_color": "#2b2d42", "glasses": false,
             "tie": "#c0392b" or null, "belly": "#ffd8b0" or null, "voice": "am_puck", "speed": 1.05} ],
  "beats": [ {"who": "max", "say": "line of dialogue", "action": "talk|wave|point|shrug|jump|surprised|laugh|angry|sad|facepalm|think|dance|walk_in|walk_out|idle",
              "cam": "wide|medium|close|over|low|push|pull|orbit|high|two|face" (empty = auto shot list), "pause": 0.0 (extra silence after the line, seconds)} ],
  "caption": "optional caption saved next to the video",
  "quality": "preview" | "final"
}

Prints lines the factory app reads:  STEP <text> | PROGRESS <0-100> | DONE <path> | ERROR <text>
"""
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import zlib

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import MODELS, SR, find_ffmpeg, say, write_wav  # noqa: E402

FPS = 30
ROOT = os.path.dirname(HERE)

SETS = {
    "living": {"sky": "#bfe3f5", "wall": "#f7e6d0", "floor": "#c89f7a", "accent": "#e76f51"},
    "kitchen": {"sky": "#cdeefd", "wall": "#e6f2ea", "floor": "#e9e1d3"},
    "office": {"sky": "#dfe9f5", "wall": "#e9edf2", "floor": "#9aa5b1"},
    "street": {"sky": "#9fd3f7", "wall": "#9fd3f7", "floor": "#5b6170"},
    "park": {"sky": "#9fd8fb", "wall": "#9fd8fb", "floor": "#8fd16a"},
    # v3 F2 worlds (built by world.py)
    "station": {"sky": "#a9cdf0", "wall": "#a9cdf0", "floor": "#c7c2b8"},
    "beach": {"sky": "#8fd0f7", "wall": "#8fd0f7", "floor": "#ecd9a8"},
    "factory": {"sky": "#cfdde9", "wall": "#9c4a3c", "floor": "#9aa0a6"},
    "farm": {"sky": "#a3d3f5", "wall": "#a3d3f5", "floor": "#9cc65a"},
}
VOICES = ["am_puck", "af_bella", "am_echo", "af_nicole", "bm_george", "af_sky"]
LONG_WARN = 45  # seconds: warn when a reel is longer than this


def run_ff(ff, args, cwd=None):
    """Run ffmpeg; on failure raise with ffmpeg's own last lines, not just the exit code."""
    p = subprocess.run([ff, "-nostdin", "-y", "-loglevel", "error", *args], cwd=cwd,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        msg = " | ".join([l for l in (p.stderr or "").strip().splitlines() if l.strip()][-3:])
        raise RuntimeError(f"ffmpeg failed ({p.returncode}): {msg or 'no message'}")


def find_blender():
    cfgp = os.path.join(ROOT, "config.json")
    try:
        c = json.load(open(cfgp, encoding="utf-8"))
        if c.get("blender") and os.path.exists(c["blender"]):
            return c["blender"]
    except Exception:
        pass
    hits = sorted(glob.glob(os.path.join(ROOT, "blender", "*", "blender.exe")))
    hits += glob.glob(r"C:\Program Files\Blender Foundation\*\blender.exe")
    if hits:
        return hits[-1]
    p = shutil.which("blender")
    if p:
        return p
    raise RuntimeError("Blender not found. Expected it in YankedFactory\\blender")


def tts(job):
    from kokoro_onnx import Kokoro

    k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    cast = {c["id"]: c for c in job["cast"]}
    clips = []
    beats = job["beats"]
    for i, b in enumerate(beats):
        text = (b.get("say") or "").strip()
        if not text:
            clips.append(None)
            continue
        c = cast.get(b["who"], {})
        say("STEP", f"Voice {i + 1}/{len(beats)} ({c.get('name', b['who'])})")
        voice = c.get("voice") or VOICES[list(cast).index(b["who"]) % len(VOICES)] if b["who"] in cast else VOICES[0]
        style = None
        for part in voice.split(","):
            name, _, w = part.partition(":")
            v = k.get_voice_style(name.strip()) * float(w or 1)
            style = v if style is None else style + v
        samples, sr = k.create(text, voice=style, speed=float(c.get("speed", 1.0)), lang="en-us")
        s = np.asarray(samples, dtype=np.float32)
        if sr != SR:
            idx = np.linspace(0, len(s) - 1, int(len(s) * SR / sr))
            s = np.interp(idx, np.arange(len(s)), s).astype(np.float32)
        nz = np.where(np.abs(s) > 0.01)[0]
        if len(nz):
            s = s[max(0, nz[0] - 400): nz[-1] + 900]
        clips.append(s)
        say("PROGRESS", int(2 + 13 * (i + 1) / len(beats)))
    return clips


def envelope(clip):
    hop = SR // FPS
    n = int(np.ceil(len(clip) / hop))
    e = np.array([np.sqrt(np.mean(clip[i * hop:(i + 1) * hop] ** 2) + 1e-9) for i in range(n)])
    ref = np.percentile(e, 92) or 1
    e = np.clip(e / ref, 0, 1)
    e = np.where(e < 0.12, 0, e)
    # smooth a little so the mouth doesn't flicker
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 3) for v in e]


# ---------------------------------------------------------------- sound
def tone(freq, dur, decay=6.0, harm=(1, 0.5, 0.25)):
    t = np.arange(int(SR * dur)) / SR
    w = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harm))
    return (w * np.exp(-t * decay)).astype(np.float32)


def music_bed(seconds):
    """Light plucky loop: C G Am F at 112 bpm."""
    beat = 60 / 112
    chords = [(261.6, 329.6, 392.0), (196.0, 246.9, 293.7), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6)]
    out = np.zeros(int(SR * (seconds + 2)), dtype=np.float32)
    t, i = 0.0, 0
    while t < seconds:
        ch = chords[(i // 8) % 4]
        note = ch[[0, 1, 2, 1][i % 4]] * (2 if i % 8 >= 4 else 1)
        p = tone(note, beat * 1.2, decay=7)
        a = int(t * SR)
        out[a:a + len(p)] += p * 0.5
        if i % 2 == 0:
            b = tone(ch[0] / 2, beat * 1.6, decay=3.5, harm=(1, 0.3))
            out[a:a + len(b)] += b * 0.6
        t += beat / 2
        i += 1
    return out[: int(SR * seconds)] * 0.06


def sfx(kind):
    t = np.arange(int(SR * 0.5)) / SR
    if kind == "jump":  # boing
        f = 180 + 500 * t
        return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) * 0.5).astype(np.float32)
    if kind == "surprised":  # pop
        return (np.sin(2 * np.pi * 900 * t * (1 - t)) * np.exp(-t * 30) * 0.6).astype(np.float32)
    if kind in ("walk_in", "walk_out"):  # whoosh
        n = np.random.default_rng(3).standard_normal(len(t))
        env = np.sin(np.pi * t / t[-1]) ** 2
        return (np.convolve(n, np.ones(30) / 30, mode="same") * env * 0.5).astype(np.float32)
    return None


# ---------------------------------------------------------------- captions
def ass_time(s):
    h = int(s // 3600)
    m = int(s % 3600 // 60)
    return f"{h}:{m:02d}:{s % 60:05.2f}"


def write_ass(path, beats, handle):
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,84,&H0000E5FF,&H00FFFFFF,&H00141414,&H64000000,1,0,0,0,100,100,0,0,1,7,3,2,160,160,560,1
Style: Who,Arial Black,44,&H00FFFFFF,&H00FFFFFF,&H00141414,&H64000000,1,0,0,0,100,100,0,0,1,5,0,2,160,160,680,1
Style: Tag,Arial Black,40,&H66FFFFFF,&H66FFFFFF,&H55141414,&H00000000,1,0,0,0,100,100,0,0,1,3,0,8,40,40,290,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    end_all = max(b["t1"] for b in beats)
    if handle:
        ev.append(f"Dialogue: 0,{ass_time(0)},{ass_time(end_all)},Tag,,0,0,0,,{handle}")
    for b in beats:
        words = (b.get("say") or "").split()
        if not words:
            continue
        dur = b["dur"]
        weights = [max(2, len(re.sub(r"\W", "", w))) for w in words]
        tot = sum(weights)
        times, cur = [], b["s0t"]
        for w in weights:
            times.append((cur, cur + dur * w / tot))
            cur += dur * w / tot
        for g in range(0, len(words), 3):
            grp = words[g:g + 3]
            gt = times[g:g + 3]
            a, e = gt[0][0], gt[-1][1] + 0.08
            if g + 3 < len(words):  # never overlap the next group, or two lines stack on screen
                e = min(e, times[g + 3][0] - 0.01)
            txt = "".join("{\\k%d}%s " % (max(1, round((te - ts) * 100)), w.upper().replace("{", "").replace("}", ""))
                          for w, (ts, te) in zip(grp, gt))
            ev.append(f"Dialogue: 1,{ass_time(a)},{ass_time(e)},Cap,,0,0,0,,{{\\fad(40,0)}}{txt.strip()}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(head + "\n".join(ev) + "\n")


# ---------------------------------------------------------------- main
def main():
    jobp = os.path.abspath(sys.argv[1])
    job = json.load(open(jobp, encoding="utf-8"))
    work = os.path.dirname(jobp)
    out = job["out"]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ff = find_ffmpeg()
    blender = find_blender()
    cast = job.get("cast") or []
    if not cast:
        raise RuntimeError("The sketch has no cast")
    beats = [b for b in job.get("beats", []) if b.get("who")]
    if not beats:
        raise RuntimeError("The sketch has no beats")
    ids = [c["id"] for c in cast]
    for b in beats:
        if b["who"] not in ids:
            raise RuntimeError(f"Beat speaker '{b['who']}' is not in the cast")
    n = len(cast)
    marks = {1: [0.0], 2: [-0.8, 0.8], 3: [-1.25, 0.0, 1.25]}.get(n) or [(-1.6 + 3.2 * i / (n - 1)) for i in range(n)]
    for c, x in zip(cast, marks):
        c["x"] = x

    say("STEP", "Loading voices")
    say("PROGRESS", 1)
    clips = tts({"cast": cast, "beats": beats})

    # timeline
    # short lead so the hook starts at once; no gap after the punchline and a short tail, so the reel loops
    lead, gap, tail = 0.12, 0.28, 0.45
    cur = lead
    sbeats = []
    last = len(beats) - 1
    for i, (b, c) in enumerate(zip(beats, clips)):
        pause = min(1.5, max(0.0, float(b.get("pause") or 0)))
        if c is not None:
            dur = len(c) / SR
        else:  # a silent beat lasts its pause (or 1.2 s); the pause is not added a second time
            dur, pause = max(0.8, pause or 1.2), 0.0
        act_pad = (0.15 if i == 0 else 0.5) if b.get("action") in ("walk_in",) else 0
        s0t = cur + act_pad
        e = {"who": b["who"], "say": b.get("say", ""), "action": b.get("action") or "talk", "cam": b.get("cam"), "face": b.get("face"),
             "t0": cur, "s0t": s0t, "dur": dur, "clip": c}
        cur = s0t + dur + (0 if i == last else gap) + pause
        e["t1"] = cur
        sbeats.append(e)
    total = cur + tail
    if total > LONG_WARN:
        say("STEP", f"Note: this reel is {total:.0f} s long. Under {LONG_WARN} s gets rewatched more; consider cutting a beat.")
    nfr = int(np.ceil(total * FPS))
    for i, e in enumerate(sbeats):
        e["f0"] = max(1, int(round(e["t0"] * FPS)) + 1)
        e["s0"] = int(round(e["s0t"] * FPS)) + 1
        nxt = sbeats[i + 1]["t0"] if i + 1 < len(sbeats) else total
        e["f1"] = max(e["f0"] + 2, int(round(nxt * FPS)))
        e["env"] = envelope(e["clip"]) if e["clip"] is not None else []
    sbeats[-1]["f1"] = nfr

    # audio mix
    say("STEP", "Mixing sound")
    mix = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for e in sbeats:
        if e["clip"] is not None:
            a = int(e["s0t"] * SR)
            mix[a:a + len(e["clip"])] += e["clip"]
        fx = sfx(e["action"])
        if fx is not None:
            a = int((e["t0"] + (0.12 if e["action"] in ("jump", "surprised") else 0)) * SR)
            mix[a:a + len(fx)] += fx[: len(mix) - a]
    bed = music_bed(total)
    fade = min(len(bed), int(0.3 * SR))  # fade the music out instead of a hard cut
    if fade:
        bed[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    mix[: len(bed)] += bed
    peak = np.max(np.abs(mix)) or 1
    mix = (mix / peak * 0.9)[: int(total * SR)]
    click = min(len(mix), int(0.03 * SR))  # tiny fade so the loop point does not click
    if click:
        mix[-click:] *= np.linspace(1, 0, click, dtype=np.float32)
    raw = os.path.join(work, "mix_raw.wav")
    wav = os.path.join(work, "mix.wav")
    write_wav(raw, mix)
    # loudness like other reels (about -14 LUFS), 48 kHz stereo
    run_ff(ff, ["-i", raw, "-af",
                "highpass=f=70,acompressor=threshold=-18dB:ratio=2.5:attack=5:release=90,"
                "loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
                "-ar", "48000", "-ac", "2", wav])

    # scene for Blender (finals use PNG frames: JPEG rings around the black outlines)
    preview = job.get("quality") == "preview"
    setname = job.get("set") if job.get("set") in SETS else "living"
    scene = {
        "fps": FPS, "frames": nfr, "seed": zlib.crc32(str(job.get("title", "")).encode("utf-8")) % 1000,
        "frame_format": "JPEG" if preview else "PNG",
        "set": setname, "set_info": SETS[setname],
        "props": [p for p in (job.get("props") or []) if isinstance(p, dict)][:12],
        "cast": cast,
        "beats": [{k: e[k] for k in ("who", "action", "cam", "face", "f0", "f1", "s0", "env")} for e in sbeats],
        "scale": 50 if preview else 100,
        "samples": 8 if preview else 16,
        # v3 look: light mood (day, golden, morning, overcast, night, indoor_warm, indoor_cool, storm);
        # empty = the set's default. look "flat" = the old cel look.
        "mood": job.get("mood") or "",
        # v3 F4: hand-held camera shake, 0 off, 1 normal, 2 strong
        "shake": max(0.0, min(2.0, float(job.get("shake", 1) or 0))),
        "look": job.get("look") or "lit",
    }
    if job.get("still"):
        scene["still"] = max(1, min(nfr, int(job["still"])))
    scp = os.path.join(work, "scene.json")
    json.dump(scene, open(scp, "w", encoding="utf-8"))
    fdir = os.path.join(work, "frames")
    shutil.rmtree(fdir, ignore_errors=True)

    say("STEP", f"Animating in Blender ({nfr} frames)")
    say("PROGRESS", 18)
    proc = subprocess.Popen([blender, "-b", "--factory-startup", "-noaudio", "-P", os.path.join(HERE, "blender_scene.py"), "--", scp],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    tailbuf = []
    done = 0
    for line in proc.stdout:
        line = line.strip()
        if line.startswith("FRAME "):
            done += 1
            if done % 5 == 0 or done == nfr:
                say("PROGRESS", int(18 + 74 * done / nfr))
            if done % 30 == 0:
                say("STEP", f"Rendering frame {done}/{nfr}")
        elif line:
            tailbuf = (tailbuf + [line])[-12:]
    rc = proc.wait()
    ext = "jpg" if scene["frame_format"] == "JPEG" else "png"
    frames = sorted(glob.glob(os.path.join(fdir, f"f_*.{ext}")))
    if rc != 0 or (not job.get("still") and not frames):
        raise RuntimeError("Blender failed: " + " | ".join(tailbuf[-6:]))
    if job.get("still"):
        still = os.path.join(work, "still.jpg")
        if not os.path.exists(still):
            raise RuntimeError("Blender did not write the still frame: " + " | ".join(tailbuf[-4:]))
        say("DONE", still)
        return

    say("STEP", "Captions and final video")
    say("PROGRESS", 93)
    write_ass(os.path.join(work, "caps.ass"), sbeats, job.get("handle", "@yanked.x"))
    digits = len(re.search(r"f_(\d+)", os.path.basename(frames[0])).group(1))
    # captions are drawn on the RGB frames, then one conversion to bt709 video (tagged, so phones show the right colours)
    vf = ("scale=1080:1920:flags=lanczos,subtitles=caps.ass,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
          "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv")  # PNG frames say sRGB otherwise
    run_ff(ff, ["-framerate", str(FPS), "-start_number", "1",
                "-i", os.path.join("frames", f"f_%0{digits}d.{ext}"), "-i", "mix.wav", "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], cwd=work)
    if job.get("caption"):
        with open(os.path.splitext(out)[0] + "_caption.txt", "w", encoding="utf-8") as fh:
            fh.write(job["caption"])
    shutil.rmtree(fdir, ignore_errors=True)
    say("PROGRESS", 100)
    say("DONE", out)


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        say("ERROR", str(ex).replace("\n", " "))
        sys.exit(1)
