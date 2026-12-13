"""Say a line in a Kokoro voice, for the character library's "Hear voice" button.

Usage: python voice.py <voice> <speed> <out.wav> <text...>
Prints RESULT {"path": ...}
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import MODELS, SR, write_wav  # noqa: E402


def main():
    voice, speed, out = sys.argv[1], float(sys.argv[2] or 1), sys.argv[3]
    text = " ".join(sys.argv[4:]).strip() or "Hi, this is my voice."
    from kokoro_onnx import Kokoro

    k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    # same voice handling as sketch.py: "am_puck" or a blend like "am_puck:0.6,am_echo:0.4"
    style = None
    for part in voice.split(","):
        name, _, w = part.partition(":")
        v = k.get_voice_style(name.strip()) * float(w or 1)
        style = v if style is None else style + v
    s, sr = k.create(text[:300], voice=style, speed=speed, lang="en-us")
    s = np.asarray(s, dtype=np.float32)
    if sr != SR:
        idx = np.linspace(0, len(s) - 1, int(len(s) * SR / sr))
        s = np.interp(idx, np.arange(len(s)), s).astype(np.float32)
    write_wav(out, s / (np.max(np.abs(s)) or 1) * 0.9)
    print("RESULT " + json.dumps({"path": out}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("RESULT " + json.dumps({"error": str(e)[:300]}), flush=True)
        sys.exit(1)
