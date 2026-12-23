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
              "cam": "wide|medium|close|over|low|push|pull|orbit|high|two|face" (empty = auto shot list), "pause": 0.0 (extra silence after the line, seconds),
              "key": "optional key word of the line, drawn in the speaker's colour (or mark it *like this* in say)",
              "show": "story beats only: cast id that acts on screen while the narrator talks (empty = wide shot of the set)"} ],
  "format": "sketch" | "story",   (story = narrated true story: beats with "who": "narrator" are voice-over)
  "narrator": {"voice": "am_onyx", "speed": 1.05}   (voice of the "narrator" beats),
  "hero": {"id" | "thing" | "char", "x", "z", "h" | "scale", "path": [{"t", "x", "z"}]}   (engine v4 only: one big
          thing the story is about, in the open set "field"; see v4bridge.hero_of and docs/engine-v4.md),
  "hook_title": "optional big title in a red box at the top for the first 2.2 s (max 8 words)",
  "caption": "optional caption saved next to the video",
  "quality": "draft" | "preview" | "final",   (draft = grey Workbench render of the first ~6-10 s, about a minute)
  "mood": "day|golden|morning|overcast|night|indoor_warm|indoor_cool|storm" (empty = the set's default),
  "shake": 0 | 1 | 2  (camera shake: off, normal, strong),
  "music": "auto|bouncy|sneaky|chill|tense|funky|off"  (background music style, see music.py; auto = from format + mood),
  "props": [ {"name": "prop from world.PROPS", "x": 0, "y": 1.6} ]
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
from music import fx_sound, music_bed, pick as pick_music  # noqa: E402

# v3 F8 story events (made in Blender by fx_blender.py; listed here because that file needs Blender)
FX_DOS = ("appear", "drop", "grow", "move", "burst", "flood", "fire", "smoke", "explode", "rain", "snow", "crowd_run")


def clean_fx(v):
    """beat "fx": up to 3 events {"do", "what", "x", "y", "z", "scale", "color", "n", "level", "stay", "through"}"""
    out = []
    for ev in (v if isinstance(v, list) else [v] if isinstance(v, dict) else []):
        if isinstance(ev, dict) and ev.get("do") in FX_DOS:
            out.append({k: ev[k] for k in ("do", "what", "x", "y", "z", "scale", "color", "n", "level", "stay", "through", "dark", "text", "rot")
                        if k in ev and ev[k] not in (None, "")})
    return out[:3]

BLENDER_FPS = 30  # the old Blender engine always renders at 30 fps; engine v4 takes the job fps (v4bridge.job_fps)
DROP_LAND = 1 / 3  # seconds from a drop to its landing thump (= the v4 LAND effect; 10 frames at 30 fps)
ENV_SMOOTH = 1 / 30  # mouth smoothing half-width in seconds: the old 3-tap kernel at 30 fps, about 0.1 s in all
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
STORY_WARN = 65  # story reels may run longer
V4_WARN = 65  # engine v4 sketches are 40-65 s
NARRATOR = "narrator"  # beat speaker id of the voice-over (v3 F7 story format)
NARR_VOICE = "am_onyx"  # deep, calm storyteller
DRAFT_MIN, DRAFT_MAX = 6.0, 10.0  # grey draft length: whole beats up to DRAFT_MIN s, cut at DRAFT_MAX s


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


ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen "
        "eighteen nineteen").split()
TENS = "x x twenty thirty forty fifty sixty seventy eighty ninety".split()


def say_years(text):
    """1474 -> "fourteen seventy-four" for the voice only (captions keep the digits): Kokoro reads a bare year as
    "one thousand four hundred seventy four". 1100-1999, not money, decimals or part of a longer number."""
    def two(n):
        return ONES[n] if n < 20 else TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")

    def year(m):
        a, z = int(m[1]), int(m[2])
        return two(a) + " " + ("hundred" if z == 0 else "oh " + ONES[z] if z < 10 else two(z))

    return re.sub(r"(?<![\d$€£.,])(1[1-9])(\d\d)(?![\d%]|[.,]\d)", year, text)


def tts(job):
    from kokoro_onnx import Kokoro

    k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    cast = {c["id"]: c for c in job["cast"]}
    clips = []
    beats = job["beats"]
    for i, b in enumerate(beats):
        if b.get("audio"):  # a recorded line (engine v4, see split_take.py)
            from split_take import load_audio

            clips.append(load_audio(b["audio"]))
            continue
        text = (b.get("say") or "").replace("*", "").strip()  # *word* only marks the key word of the caption
        text = say_years(text)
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


def envelope(clip, fps=BLENDER_FPS):
    """One mouth-opening value (0-1) per frame at fps. The frame edges are fractional in samples (24000 / 144 is
    not whole), so the mouth never drifts from the voice; at 30 fps this is exactly the old hop of 800 samples."""
    size = len(clip)
    hop = SR / fps
    n = int(np.ceil(size * fps / SR))
    bounds = []
    for i in range(n):
        a = min(int(round(i * hop)), size - 1)
        bounds.append((a, max(a + 1, int(round((i + 1) * hop)))))
    e = np.array([np.sqrt(np.mean(clip[a:b] ** 2) + 1e-9) for a, b in bounds])
    ref = np.percentile(e, 92) or 1
    e = np.clip(e / ref, 0, 1)
    e = np.where(e < 0.12, 0, e)
    # smooth a little so the mouth doesn't flicker: a triangle over the same time at every fps ([1, 2, 1] / 4 at 24 and 30)
    half = max(1, int(round(ENV_SMOOTH * fps)))
    k = np.array([half + 1 - abs(j) for j in range(-half, half + 1)], dtype=float)
    e = np.convolve(e, k / k.sum(), mode="same")
    return [round(float(v), 3) for v in e]


# ---------------------------------------------------------------- sound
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


FILLER = set("""a an the and but or so to of in on at for with from by is are was were be been am i you he she it we they
me my your his her its our their this that these those what who how why when where just very really do does did not no yes
oh ok okay hey well like than then there here have has had will would can could should gonna wanna gotta im youre dont cant
its thats whats lets ill ive""".split())


def ass_col(hexc, alpha=0):
    """#rrggbb -> ASS &HAABBGGRR"""
    h = (hexc or "#ffffff").lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"&H{alpha:02X}{b:02X}{g:02X}{r:02X}"


def bright(hexc):
    """speaker colour made light enough to read with a dark outline (mixed with white until bright)"""
    try:
        h = hexc.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    except Exception:
        return "#ffb703"
    for _ in range(12):
        if 0.2126 * r + 0.7152 * g + 0.0722 * b >= 0.55:
            break
        r, g, b = (v + (1 - v) * 0.18 for v in (r, g, b))
    if max(r, g, b) - min(r, g, b) < 0.12:  # grey or white speaker: the key word would not stand out
        return "#ffb703"
    return "#%02x%02x%02x" % tuple(int(v * 255) for v in (r, g, b))


def bare(w):
    return re.sub(r"[^\w']", "", w).lower().replace("'", "")


def key_index(words, key):
    """index of the key word: *starred* word, else the beat's key, else the longest word that is not a filler"""
    for i, w in enumerate(words):
        if w.startswith("*") or w.rstrip(".,!?;:").endswith("*"):
            return i
    if key:
        k = bare(str(key).split()[0]) if str(key).split() else ""
        for i, w in enumerate(words):
            if k and bare(w) == k:
                return i
    best, bi = 0, None
    if len(words) < 4:  # short lines: the yellow word already carries them
        return None
    for i, w in enumerate(words):
        n = len(bare(w))
        if bare(w) not in FILLER and n >= 4 and n > best:
            best, bi = n, i
    return bi


def word_groups(words, maxw=3, maxc=15):
    """split a line into caption groups: at most 3 words / about 15 letters, and a break after , . ! ? ..."""
    groups, cur = [], []
    for i, w in enumerate(words):
        if cur and (len(cur) >= maxw or len(" ".join(words[j] for j in cur + [i]).replace("*", "")) > maxc):
            groups.append(cur)
            cur = []
        cur.append(i)
        end = w.strip("*")
        if re.search(r"[.!?;:\u2026]$", end) or (end.endswith(",") and len(cur) >= 2):
            groups.append(cur)
            cur = []
    if cur:
        groups.append(cur)
    # no lonely last word ("NOBODY WAVES / HERE!"): join it to the group before when that still fits on two lines
    if len(groups) >= 2 and len(groups[-1]) == 1 and len(groups[-2]) <= 3 \
            and not re.search(r"[.!?;:\u2026]$", words[groups[-2][-1]].strip("*")) \
            and len(" ".join(words[j] for j in groups[-2] + groups[-1]).replace("*", "")) <= 22:
        last = groups.pop()
        groups[-1] += last
    return groups


def wrap_title(t, width=16):
    """hook title on 1-2 lines (ASS line break), split at the space nearest the middle"""
    t = " ".join(t.split()).upper()
    if len(t) <= width or " " not in t:
        return t
    mid = len(t) / 2
    sp = min((i for i, ch in enumerate(t) if ch == " "), key=lambda i: abs(i - mid))
    return t[:sp] + "\\N" + t[sp + 1:]


def write_ass(path, beats, handle, hook_title="", colors=None, corner=""):
    """Big word-by-word captions: the word being said is yellow and pops, the key word of the line is in the
    speaker's colour, the rest white. Optional hook title in a red box at the top for the first 2.2 s.
    Safe zones (9:16, 1080x1920): nothing in the top ~12% or bottom ~22% (app bars) or the right ~15% (buttons)."""
    colors = colors or {}
    head = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Arial Black,102,&H00FFFFFF,&H00FFFFFF,&H00141414,&H78000000,1,0,0,0,100,100,0,0,1,9,4,2,90,160,590,1
Style: Hook,Arial Black,76,&H00FFFFFF,&H00FFFFFF,&H003946E6,&H64000000,1,0,0,0,100,100,0,0,3,22,0,8,120,170,380,1
Style: Tag,Arial Black,40,&H66FFFFFF,&H66FFFFFF,&H55141414,&H00000000,1,0,0,0,100,100,0,0,1,3,0,8,40,170,290,1
Style: Card,Arial Black,112,&H0000E5FF,&H0000E5FF,&H00141414,&H00000000,1,0,0,0,100,100,2,0,3,26,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    YEL = ass_col("#ffe500")
    ev = []
    end_all = max(b["t1"] for b in beats)
    if handle:
        ev.append(f"Dialogue: 0,{ass_time(0)},{ass_time(end_all)},Tag,,0,0,0,,{handle}")
    if corner:  # e.g. "GREY DRAFT", top left
        ev.append(f"Dialogue: 3,{ass_time(0)},{ass_time(end_all)},Tag,,0,0,0,,{{\\an7\\pos(40,70)\\c&H3946E6&\\alpha&H00&}}{corner}")
    hook_title = " ".join(str(hook_title or "").replace("{", "").replace("}", "").split()[:8])
    if hook_title:
        hend = min(2.2, end_all)
        ev.append(f"Dialogue: 2,{ass_time(0.05)},{ass_time(hend)},Hook,,0,0,0,,"
                  "{\\fad(0,220)\\fscx55\\fscy55\\t(0,150,\\fscx108\\fscy108)\\t(150,240,\\fscx100\\fscy100)}"
                  + wrap_title(hook_title))
    # v3 F8 fact cards: a short number or date slammed in the middle of the screen for its beat
    hook_end = min(2.2, end_all) if hook_title else 0
    for b in beats:
        card = (b.get("card") or "").upper()
        if not card:
            continue
        a = max(b["t0"] + 0.05, hook_end + 0.05)
        e = min(b["t1"] - 0.05, a + 2.6)
        if e - a < 0.4:
            continue
        ev.append(f"Dialogue: 2,{ass_time(a)},{ass_time(e)},Card,,0,0,0,,"
                  "{\\an5\\pos(540,690)\\frz-3\\fad(40,140)\\fscx175\\fscy175\\t(0,110,\\fscx94\\fscy94)\\t(110,190,\\fscx100\\fscy100)}"
                  + wrap_title(card))
    for b in beats:
        words = (b.get("say") or "").replace("{", "").replace("}", "").split()
        if not words:
            continue
        dur = b["dur"]
        weights = [max(2, len(re.sub(r"\W", "", w))) for w in words]
        tot = sum(weights)
        times, cur = [], b["s0t"]
        for w in weights:
            times.append((cur, cur + dur * w / tot))
            cur += dur * w / tot
        ki = key_index(words, b.get("key"))
        kcol = ass_col(bright(colors.get(b["who"]) or "#ffb703"))
        show = [w.replace("*", "").upper() for w in words]
        groups = word_groups(words)
        for gi, grp in enumerate(groups):
            gend = times[grp[-1]][1] + 0.1
            if gi + 1 < len(groups):  # never overlap the next group, or two lines stack on screen
                gend = min(gend, times[groups[gi + 1][0]][0] - 0.01)
            for n, i in enumerate(grp):
                a = times[i][0]
                e = times[grp[n + 1]][0] if n + 1 < len(grp) else gend
                parts = []
                for j in grp:
                    col = kcol if j == ki else None
                    if j == i:
                        tag = "{\\c%s\\fscx118\\fscy118\\t(0,90,\\fscx100\\fscy100)}" % (col or YEL)
                    elif col:
                        tag = "{\\c%s}" % col
                    else:
                        tag = ""
                    parts.append(tag + show[j] + ("{\\r}" if tag else ""))
                fade = "{\\fad(50,0)}" if n == 0 else ""
                ev.append(f"Dialogue: 1,{ass_time(a)},{ass_time(e)},Cap,,0,0,0,,{fade}{' '.join(parts)}")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(head + "\n".join(ev) + "\n")


def render_v4(ff, job, work, timeline, wav, out, nout, draft, fps, still):
    """Picture from the Remotion engine (text is already in it), then the sound is added."""
    from v4bridge import V4_DIR, job_gl, run_node

    render = os.path.join(V4_DIR, "render.mjs")
    gl = ["--gl", job_gl(job)]  # graphics API (laptop setting, not part of the picture)

    def gpu_note(line):  # render.mjs: "GPU <card> (<API>)", warnings, and the DirectX retry
        if line.startswith(("GPU ", "WARNING: ", "GPU_FALLBACK ")):
            say("STEP", line.replace("GPU_FALLBACK ", "Note: "))

    if still is not None:  # still = a frame number at fps (from still_sec, or an old job's still at 30 fps)
        pic = os.path.join(work, "still.jpg")  # the app reads this name
        if os.path.exists(pic):
            os.remove(pic)
        run_node([render, timeline, pic, "--still", str(still), *gl], work, gpu_note)
        say("DONE", pic)
        return
    say("STEP", f"Animating ({nout} frames{', draft' if draft else ''})")
    say("PROGRESS", 18)

    def on_line(line):
        if line.startswith("FRAME "):
            n = int(line[6:])
            if n % 5 == 0 or n == nout:
                say("PROGRESS", int(18 + 74 * min(1, n / nout)))
            if n % fps == 0:  # about once a second of reel
                say("STEP", f"Rendering frame {n}/{nout}")
        elif line.startswith(("CHAR_FALLBACK", "PROP_UNKNOWN", "FX_UNKNOWN")):
            say("STEP", "Note: " + line)
        else:
            gpu_note(line)

    pic = os.path.join(work, "picture.mp4")
    run_node([render, timeline, pic, "--frames", str(nout), *(["--draft"] if draft else ["--half"] if job.get("quality") == "preview" else []), *gl], work, on_line)
    say("STEP", "Adding the sound")
    say("PROGRESS", 93)
    run_ff(ff, ["-i", pic, "-i", wav, "-map", "0:v", "-map", "1:a", "-vf", "scale=1080:1920:flags=lanczos,format=yuv420p",
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{nout / fps:.3f}", "-shortest", "-movflags", "+faststart", out], cwd=work)
    if job.get("caption"):
        with open(os.path.splitext(out)[0] + "_caption.txt", "w", encoding="utf-8") as fh:
            fh.write(job["caption"])
    say("PROGRESS", 100)
    say("DONE", out)


# ---------------------------------------------------------------- main
def main():
    jobp = os.path.abspath(sys.argv[1])
    job = json.load(open(jobp, encoding="utf-8"))
    work = os.path.dirname(jobp)
    out = job["out"]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ff = find_ffmpeg()
    v4 = job.get("engine") == "v4"  # new Remotion picture engine (engine/v4); everything else stays on Blender
    from v4bridge import job_fps, job_gl, still_frame

    fps = job_fps(job) if v4 else BLENDER_FPS  # engine v4 only: 24, 30, 60, 120 or 144 (missing = 30)
    if v4:
        job_gl(job)  # unknown graphics API: stop now, before the voices are made
    blender = None if v4 else find_blender()
    cast = job.get("cast") or []
    if not cast and not (v4 and job.get("hero")):  # a story may be told about its hero alone
        raise RuntimeError("The sketch has no cast")
    beats = [b for b in job.get("beats", []) if b.get("who")]
    if beats and beats[0].get("action") == "walk_in":  # frame 1 must show the speaker: no walk-in on the first beat
        beats[0] = {**beats[0], "action": "talk"}
    if not beats:
        raise RuntimeError("The sketch has no beats")
    hero = None
    if v4:  # the story's hero (one big thing in an open set) leaves the stage line and never speaks
        from v4bridge import hero_of

        hero, cast = hero_of(job, cast)
        for b in beats:
            if hero and b["who"] == hero["id"]:
                raise RuntimeError(f"The hero '{hero['name']}' cannot speak a line: let the narrator tell it")
    ids = [c["id"] for c in cast]
    for b in beats:
        if b["who"] not in ids and b["who"] != NARRATOR:
            raise RuntimeError(f"Beat speaker '{b['who']}' is not in the cast")
        if b["who"] == NARRATOR and b.get("show") not in ids + ([hero["id"]] if hero else []):
            b["show"] = ""
    nar = job.get("narrator") or {}
    narr = {"id": NARRATOR, "name": "Narrator", "voice": nar.get("voice") or NARR_VOICE,
            "speed": max(0.8, min(1.3, float(nar.get("speed") or 1.05)))}
    if v4:  # at most 4 on stage at once, places spread by who is on stage at that moment (v4bridge.stage_plan)
        from v4bridge import stage_plan

        marks, beats, _ = stage_plan(cast, beats)
        for c in cast:
            c["x"] = marks[c["id"]]
    else:
        n = len(cast)
        marks = {1: [0.0], 2: [-0.8, 0.8], 3: [-1.25, 0.0, 1.25]}.get(n) or [(-1.6 + 3.2 * i / (n - 1)) for i in range(n)]
        for c, x in zip(cast, marks):
            c["x"] = x

    say("STEP", "Loading voices")
    say("PROGRESS", 1)
    if v4:  # recorded lines are given relative to the job file
        beats = [{**b, "audio": os.path.join(work, b["audio"])} if b.get("audio") else b for b in beats]
        if job.get("voices") == "gemini":  # acted voices (acted.py); without the field: Kokoro, on this laptop
            from acted import act

            beats = act(cast, narr, beats, work, say)
    clips = tts({"cast": cast + [narr], "beats": beats})
    if v4:
        import voicefx

        fx_of = {c["id"]: c.get("voice_fx") for c in cast}  # the narrator has no voice effect
        clips = voicefx.level([c if c is None else voicefx.apply(c, fx_of.get(b["who"])) for b, c in zip(beats, clips)],
                              [b["who"] for b in beats])

    # timeline
    # short lead so the hook starts at once; no gap after the punchline and a short tail, so the reel loops
    lead, gap, tail = 0.12, 0.28, 0.45
    if v4:
        from v4bridge import tail_of

        tail = tail_of(job)
    cur = lead
    sbeats = []
    last = len(beats) - 1
    for i, (b, c) in enumerate(zip(beats, clips)):
        pause = min(1.5, max(0.0, float(b.get("pause") or 0)))
        if c is not None:
            dur = len(c) / SR
        else:  # a silent beat lasts its pause (or 1.2 s); the pause is not added a second time
            dur, pause = max(0.8, pause or 1.2), 0.0
        act_pad = (0.15 if i == 0 else 1.1 if v4 else 0.5) if b.get("action") in ("walk_in",) else 0
        s0t = cur + act_pad
        e = {"who": b["who"], "say": b.get("say", ""), "action": b.get("action") or "talk", "cam": b.get("cam"), "face": b.get("face"),
             "key": b.get("key"), "react": b.get("react"),
             "move": b.get("move"), "look": b.get("look"), "also": b.get("also"), "show": b.get("show") or "", "t0": cur,
             "fx": clean_fx(b.get("fx")), "card": " ".join(str(b.get("card") or "").replace("{", "").replace("}", "").split())[:28], "s0t": s0t, "dur": dur, "clip": c}
        if b["who"] == NARRATOR:  # the narrator is not on screen: the shown character acts, nobody lip-syncs
            e["action"] = b.get("action") or ("idle" if not e["show"] else "talk")
        cur = s0t + dur + (0 if i == last else gap) + pause
        e["t1"] = cur
        sbeats.append(e)
    total = cur + tail
    warn = V4_WARN if v4 else STORY_WARN if job.get("format") == "story" else LONG_WARN
    if total > warn:
        say("STEP", f"Note: this reel is {total:.0f} s long. Under {warn} s gets rewatched more; consider cutting a beat.")
    nfr = int(np.ceil(total * fps))
    for i, e in enumerate(sbeats):  # f0/s0/f1 are only read by the Blender path (always 30 fps there)
        e["f0"] = max(1, int(round(e["t0"] * fps)) + 1)
        e["s0"] = int(round(e["s0t"] * fps)) + 1
        nxt = sbeats[i + 1]["t0"] if i + 1 < len(sbeats) else total
        e["f1"] = max(e["f0"] + 2, int(round(nxt * fps)))
        e["env"] = envelope(e["clip"], fps) if e["clip"] is not None and e["who"] != NARRATOR else []
    sbeats[-1]["f1"] = nfr

    if v4:
        from v4bridge import V4_DIR, build_timeline, hero_on_beats, run_node
        from words import word_times

        say("STEP", "Timing every word")
        for e in sbeats:
            e["words"] = word_times(e["clip"], SR, e["say"]) if e["clip"] is not None else []
        hero = hero_on_beats(hero, [e["t0"] for e in sbeats], total)  # its moves start with the lines as really spoken
        tlp = os.path.join(work, "timeline.json")
        with open(tlp, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(build_timeline(job, sbeats, total, nfr, cast, job.get("quality"), hero), fh, ensure_ascii=False)
        planp = os.path.join(work, "plan.json")
        run_node([os.path.join(V4_DIR, "plan.mjs"), tlp, planp], work)
        with open(planp, encoding="utf-8") as fh:
            whoosh = json.load(fh)["whoosh"]

    # v3 F6 grey draft: only the first whole beats up to about 6 s (never more than 10 s)
    draft = job.get("quality") == "draft"
    cut = total
    if draft:
        cut = next((e["t1"] for e in sbeats if e["t1"] >= DRAFT_MIN), total)
        cut = min(cut, DRAFT_MAX, total)
    nout = min(nfr, int(np.ceil(cut * fps)))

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
    # music: ducks under the lines, drops out for the punchline (the last spoken beat), stinger right after it
    seed = zlib.crc32(str(job.get("title", "")).encode("utf-8"))
    style = pick_music(job, seed)
    spoken = [e for e in sbeats if e["clip"] is not None]
    speech = [(e["s0t"], e["s0t"] + e["dur"]) for e in spoken]
    punch = speech[-1] if len(spoken) >= 3 and speech[-1][0] > 3 else None
    vrms = float(np.sqrt(np.mean(np.concatenate([e["clip"] for e in spoken]) ** 2))) if spoken else None
    say("STEP", f"Music: {style}")
    bed = music_bed(total, style, seed, speech, punch, vrms)
    mix[: len(bed)] += bed
    # v3 F8 story event sounds (boom, rush, crackle ...), about 6 dB under the voices
    fxlvl = (vrms or 0.1) * 10 ** (-6 / 20) * 3.0
    for k, e in enumerate(sbeats):
        for ev in e["fx"]:
            if v4 and ev["do"] not in ("appear", "drop"):  # v4 does not draw the others: no sound without a picture
                continue
            s = fx_sound(ev["do"], e["t1"] - e["t0"], seed + k)
            if s is None:
                continue
            a = int((e["s0t" if v4 else "t0"] + (DROP_LAND if ev["do"] == "drop" else 0)) * SR)
            if a < len(mix):
                n = min(len(s), len(mix) - a)
                mix[a:a + n] += s[:n] * fxlvl
    if v4:  # a whoosh on every fast camera move, about 6 dB under the voices
        wh = sfx("walk_in")
        wh = wh * ((vrms or 0.1) * 10 ** (-6 / 20) / (float(np.sqrt(np.mean(wh ** 2))) or 1))
        for t in whoosh:
            a = int(t * SR)
            n = min(len(wh), len(mix) - a)
            mix[a:a + n] += wh[:n]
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

    if v4:
        render_v4(ff, job, work, tlp, wav, out, nout, draft, fps, still_frame(job, fps, nfr))
        return

    # scene for Blender (finals use PNG frames: JPEG rings around the black outlines)
    preview = job.get("quality") in ("preview", "draft")
    setname = job.get("set") if job.get("set") in SETS else "living"
    scene = {
        "fps": BLENDER_FPS, "frames": nfr, "seed": zlib.crc32(str(job.get("title", "")).encode("utf-8")) % 1000,
        "frame_format": "JPEG" if preview else "PNG",
        "set": setname, "set_info": SETS[setname],
        "props": [p for p in (job.get("props") or []) if isinstance(p, dict)][:12],
        "cast": cast,
        # narrator beats: "who" = the shown character (or "" for a wide shot of the set), "narr" = voice-over
        "beats": [{**{k: e[k] for k in ("who", "action", "cam", "face", "f0", "f1", "s0", "env", "fx")},
                   **({"who": e["show"], "narr": True} if e["who"] == NARRATOR else {})} for e in sbeats],
        "scale": 50 if preview else 100,
        "samples": 8 if preview else 16,
        # v3 look: light mood (day, golden, morning, overcast, night, indoor_warm, indoor_cool, storm);
        # empty = the set's default. look "flat" = the old cel look.
        "mood": job.get("mood") or "",
        # v3 F4: hand-held camera shake, 0 off, 1 normal, 2 strong
        "shake": max(0.0, min(2.0, float(job.get("shake", 1) or 0))),
        "look": job.get("look") or "lit",
    }
    if draft:
        scene["draft"] = True
        scene["frame_end"] = nout
    bstill = still_frame(job, BLENDER_FPS, nfr, first=1)  # Blender frames start at 1
    if bstill is not None:
        scene["still"] = bstill
    scp = os.path.join(work, "scene.json")
    json.dump(scene, open(scp, "w", encoding="utf-8"))
    fdir = os.path.join(work, "frames")
    shutil.rmtree(fdir, ignore_errors=True)

    say("STEP", f"Animating in Blender ({nout} frames{', grey draft' if draft else ''})")
    say("PROGRESS", 18)
    proc = subprocess.Popen([blender, "-b", "--factory-startup", "-noaudio", "-P", os.path.join(HERE, "blender_scene.py"), "--", scp],
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
    tailbuf = []
    done = 0
    for line in proc.stdout:
        line = line.strip()
        if line.startswith("FRAME "):
            done += 1
            if done % 5 == 0 or done == nout:
                say("PROGRESS", int(18 + 74 * min(1, done / nout)))
            if done % BLENDER_FPS == 0:
                say("STEP", f"Rendering frame {done}/{nout}")
        elif line.startswith(("FX_", "PROP_UNKNOWN")):  # v3 F8: a story event that could not be made
            say("STEP", "Note: " + line)
        elif line:
            tailbuf = (tailbuf + [line])[-12:]
    rc = proc.wait()
    ext = "jpg" if scene["frame_format"] == "JPEG" else "png"
    frames = sorted(glob.glob(os.path.join(fdir, f"f_*.{ext}")))
    if rc != 0 or (bstill is None and not frames):
        raise RuntimeError("Blender failed: " + " | ".join(tailbuf[-6:]))
    if bstill is not None:
        still = os.path.join(work, "still.jpg")
        if not os.path.exists(still):
            raise RuntimeError("Blender did not write the still frame: " + " | ".join(tailbuf[-4:]))
        say("DONE", still)
        return

    say("STEP", "Captions and final video")
    say("PROGRESS", 93)
    pal = ["#ff9f1c", "#4cc9f0", "#ff70a6", "#9ef01a", "#c77dff"]  # when a cast member has no main colour
    colors = {NARRATOR: "#ffb703"}  # narrator key words in amber
    colors.update({c["id"]: c.get("color") or ((c.get("stick") or {}).get("top") or {}).get("color") or pal[i % len(pal)]
              for i, c in enumerate(cast)})
    write_ass(os.path.join(work, "caps.ass"), sbeats, job.get("handle", "@yanked.x"), job.get("hook_title", ""), colors,
              "GREY DRAFT" if draft else "")
    digits = len(re.search(r"f_(\d+)", os.path.basename(frames[0])).group(1))
    # captions are drawn on the RGB frames, then one conversion to bt709 video (tagged, so phones show the right colours)
    vf = ("scale=1080:1920:flags=lanczos,subtitles=caps.ass,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,"
          "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv")  # PNG frames say sRGB otherwise
    run_ff(ff, ["-framerate", str(BLENDER_FPS), "-start_number", "1",
                "-i", os.path.join("frames", f"f_%0{digits}d.{ext}"), "-i", "mix.wav", "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-profile:v", "high", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
                "-c:a", "aac", "-b:a", "192k", "-t", f"{nout / BLENDER_FPS:.3f}", "-shortest", "-movflags", "+faststart", out], cwd=work)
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
