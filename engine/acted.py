"""Acted voices for any job: "voices": "gemini" in the job makes every line with Gemini text to speech instead of Kokoro.

Each speaker gets the Gemini voice nearest to their Kokoro voice, never one that somebody else in the reel already has. How a
line is acted comes from the beat's "acting" ("begging, voice breaking"), else from its face and action. Tags such as <whispers> are
only allowed in "acting", never in "say" (captions are made from "say"). Lines are kept in jobs\\_voices, so a second render of the
same lines asks for nothing. The words go to Google: the free tier allows 10 requests a day (two speakers in one request) and
Google may read them.
"""
import os
import subprocess

import numpy as np

from render import SR, find_ffmpeg, write_wav
from split_take import QUIET, fade_out, load_audio, tighten

TWIN = {"am_puck": "Puck", "am_echo": "Iapetus", "am_adam": "Orus", "am_liam": "Achird", "am_eric": "Umbriel", "am_michael": "Umbriel", "am_fenrir": "Fenrir", "am_onyx": "Algenib",
        "af_bella": "Kore", "af_nicole": "Achernar", "af_sky": "Leda", "af_heart": "Sulafat", "af_sarah": "Aoede", "af_nova": "Zephyr", "af_jessica": "Laomedeia", "af_kore": "Kore",
        "bf_emma": "Gacrux", "bf_isabella": "Vindemiatrix", "bf_lily": "Despina", "bm_george": "Charon", "bm_fable": "Zubenelgenubi", "bm_lewis": "Rasalgethi", "bm_daniel": "Schedar"}
MEN = "Puck Umbriel Fenrir Orus Algenib Iapetus Achird Zubenelgenubi Rasalgethi Schedar Charon Enceladus Sadaltager Algieba Alnilam".split()
WOMEN = "Kore Leda Aoede Sulafat Zephyr Gacrux Laomedeia Achernar Vindemiatrix Autonoe Despina Erinome Callirrhoe".split()
STYLE = {"happy": "happy, warm", "laugh": "laughing, delighted", "sad": "sad, quiet", "angry": "angry, sharp", "rage": "furious, shouting", "scared": "frightened, fast, voice shaking",
         "shock": "shocked, breathless", "surprised": "very surprised", "smug": "smug, slow, pleased with themselves", "confused": "confused, honest", "tired": "exhausted, flat",
         "embarrassed": "embarrassed, small", "worried": "worried, uneasy", "greedy": "greedy, purring", "wink": "playful, sharing a secret", "squint": "suspicious, slow",
         "sob": "crying, voice breaking", "bored": "bored, deadpan"}
NARRATOR = "narrator"


def style_of(b):
    if (b.get("acting") or "").strip():
        return " ".join(b["acting"].split())[:160]
    if b["who"] == NARRATOR:
        return "storyteller, intrigued, quick"
    return STYLE.get(b.get("face") or "", "natural, conversational, quick")


def voices_for(speakers):
    """[(id, kokoro voice)] -> {id: Gemini voice}, all different"""
    out = {}
    for sid, kokoro in speakers:
        first = str(kokoro or "").split(",")[0].split(":")[0].strip()
        want = "Charon" if sid == NARRATOR else TWIN.get(first)
        pool = WOMEN if first[1:2] == "f" else MEN
        out[sid] = next((v for v in [want, *pool] if v and v not in out.values()), want or pool[0])
    return out


def brisk(clip, words, most=1.35):
    """Acted lines come too slow for a reel (Dogs Can Talk: 60 s against 35 s). A slow line is played faster, same pitch."""
    f = min(most, len(clip) / SR / (0.3 + 0.33 * words))
    if f < 1.03:
        return clip
    r = subprocess.run([find_ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", f"atempo={f:.3f}", "-f", "f32le", "-"],
                       input=clip.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()


def trim(clip, words, calm=False):
    """a raw take -> the line for the reel. calm = a punch line that needs air: its own speed"""
    top = float(np.max(np.abs(clip))) if len(clip) else 0
    if top <= 0:
        raise RuntimeError("Gemini sent a silent line")
    gain = 0.8 / top  # a whispered line must not be taken for silence
    clip = clip * gain
    on = np.where(np.abs(clip) > QUIET)[0]
    clip = clip[max(0, on[0] - SR // 50):max(on[-1] + SR // 25, fade_out(clip, SR, int(on[-1]) + 1, len(clip)))]
    clip = tighten(clip, SR, 0.5) if calm else brisk(tighten(clip, SR, 0.15), words)
    return clip / gain


def act(cast, narrator, beats, work, say=lambda *a: None):
    """beats with a recorded line ("audio") for everyone who speaks. A beat that already has one keeps it."""
    import gemini_voice as g

    kokoro = {**{c["id"]: c.get("voice") for c in cast}, NARRATOR: (narrator or {}).get("voice")}
    todo = [i for i, b in enumerate(beats) if (b.get("say") or "").strip() and not b.get("audio")]
    ids = list(dict.fromkeys(beats[i]["who"] for i in todo))
    voice = voices_for([(sid, kokoro.get(sid)) for sid in ids])
    line = {i: (beats[i]["who"], voice[beats[i]["who"]], style_of(beats[i]), beats[i]["say"].replace("*", "").strip()) for i in todo}
    missing = [i for i in todo if not os.path.exists(g.kept(*line[i][1:], 1))]
    need = list(dict.fromkeys(beats[i]["who"] for i in missing))
    try:
        for k in range(0, len(need), 2):
            say("STEP", f"Gemini acts the lines, {k // 2 + 1} of {(len(need) + 1) // 2}")
            g.speak_many([line[i] for i in missing if line[i][0] in need[k:k + 2]])
    except SystemExit as e:
        raise RuntimeError(f"{e}. Switch Voices to Built-in, or set the key.") from None
    except RuntimeError as e:
        if "answered 429" in str(e):
            raise RuntimeError("Gemini's free limit is used up (10 requests a day, new ones at 10:00 Cairo). Render again later, or switch Voices to Built-in.") from None
        raise
    except OSError as e:
        raise RuntimeError(f"No connection to Gemini ({e}). Switch Voices to Built-in to render offline.") from None
    out = list(beats)
    for i in todo:
        path = os.path.join(work, f"line_{i + 1:02d}.wav")
        write_wav(path, trim(load_audio(g.kept(*line[i][1:], 1)), len(line[i][3].split()), float(beats[i].get("pause") or 0) >= 0.4))
        out[i] = {**beats[i], "audio": path}
    return out
