"""Voice effects for cast members (cast field "voice_fx") and one loudness for all lines (engine v4)."""
import subprocess

import numpy as np

from render import SR, find_ffmpeg

PITCH = 1.2
# higher and smaller, then a monotone copy (every phase set to zero) is laid under the dry voice; Yasser picked this mix 2026-12-20
EFFECTS = {
    "robot": f"asetrate={int(SR * PITCH)},aresample={SR * 2},atempo={1 / PITCH:.4f},asplit=2[a][b];"
             "[b]afftfilt=real='hypot(re,im)*sin(0)':imag='hypot(re,im)*cos(0)':win_size=512:overlap=0.75[r];"
             "[a]volume=0.6[d];[d][r]amix=inputs=2:normalize=0,highpass=f=160,acrusher=bits=9:mix=0.25",
}


def apply(clip, name):
    if not name or name == "none":
        return clip
    if name not in EFFECTS:
        raise RuntimeError(f"Unknown voice effect '{name}' (there is: {', '.join(EFFECTS)})")
    raw = ["-f", "f32le", "-ar", str(SR), "-ac", "1"]
    p = subprocess.run([find_ffmpeg(), "-loglevel", "error", *raw, "-i", "pipe:0", "-filter_complex", EFFECTS[name], *raw, "pipe:1"],
                       input=np.asarray(clip, dtype=np.float32).tobytes(), capture_output=True)
    if p.returncode != 0:
        raise RuntimeError(f"Voice effect failed: {p.stderr.decode('utf-8', 'replace').strip()[-300:]}")
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def level(clips, who, rms=0.1):
    """Every speaker equally loud over all their lines, so a quiet voice does not disappear next to a strong one.
    One gain per speaker: inside a voice, a shout stays louder than a whisper."""
    gain = {}
    for w in set(who):
        said = [c for c, x in zip(clips, who) if x == w and c is not None]
        if said:
            gain[w] = rms / (float(np.sqrt(np.mean(np.concatenate(said) ** 2))) or 1)
    return [None if c is None else (c * gain[w]).astype(np.float32) for c, w in zip(clips, who)]
