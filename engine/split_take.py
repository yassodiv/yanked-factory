"""Cut one recorded take of a character into the lines of a sketch (engine v4).

Usage: python split_take.py <take.mp3> <job.json> <who> <out folder> [longest pause in seconds, default 0.35]
The take must hold all of that character's lines in order, with a pause between them. Writes line_<beat number>.wav and
sets "audio" on those beats in the job file. One take for all lines is better acted than a file per line.
"""
import json
import os
import subprocess
import sys

import numpy as np

from render import SR, find_ffmpeg, write_wav

QUIET = 0.012  # below this it is silence
HOP = 0.01
FAINT = 0.003  # the end of a soft "s" or "m" lies between this and QUIET


def fade_out(take, sr, end, limit):
    """end = sample where the loud part stops -> where the word really stops: at most 0.2 s on, never past limit"""
    hop, last = int(sr * HOP), end
    for i in range(end, min(limit, end + int(0.2 * sr)) - hop + 1, hop):
        if np.sqrt(np.mean(take[i:i + hop] ** 2)) > FAINT:
            last = i + hop
    return min(limit, last + hop)


def load_audio(path):
    p = subprocess.run([find_ffmpeg(), "-nostdin", "-loglevel", "error", "-i", path, "-f", "f32le", "-ar", str(SR), "-ac", "1", "pipe:1"],
                       capture_output=True)
    if p.returncode != 0 or not p.stdout:
        raise RuntimeError(f"Could not read {path}: {p.stderr.decode('utf-8', 'replace').strip()[-200:]}")
    return np.frombuffer(p.stdout, dtype=np.float32).copy()


def split(take, sr, words, counts):
    """counts = words per line. Cuts in the middle of the longest silence between two lines, then trims both ends."""
    hop = int(sr * HOP)
    loud = np.array([np.sqrt(np.mean(take[i:i + hop] ** 2)) > QUIET for i in range(0, len(take), hop)])
    cuts, n = [0], 0
    for c in counts[:-1]:
        n += c
        a, b = int(words[n - 1]["t1"] / HOP), int(words[n]["t0"] / HOP)
        best, run = (0, (a + b) // 2), 0
        for i in range(max(0, a - 10), min(len(loud), b + 10)):
            run = 0 if loud[i] else run + 1
            if run > best[0]:
                best = (run, i - run // 2)
        cuts.append(best[1])
    cuts.append(len(loud))
    out = []
    for a, b in zip(cuts, cuts[1:]):
        on = np.where(loud[a:b])[0]
        lo, hi = (a + on[0] - 2, a + on[-1] + 4) if len(on) else (a, b)
        stop = min(len(take), max(hi * hop, fade_out(take, sr, (a + on[-1] + 1) * hop, b * hop) if len(on) else 0))
        out.append(take[max(0, lo) * hop:stop])
    return out


def tighten(clip, sr, keep):
    """Silences inside a line longer than keep seconds are cut down to it."""
    hop = int(sr * HOP)
    loud = [np.sqrt(np.mean(clip[i:i + hop] ** 2)) > QUIET for i in range(0, len(clip), hop)]
    most, out, run = round(keep / HOP), [], []
    for i, on in enumerate([*loud, True]):
        if not on:
            run.append(i)
            continue
        if len(run) > most:  # keep the two ends, drop the middle
            run = run[:most // 2] + run[len(run) - (most - most // 2):]
        out += run + [i]
        run = []
    return np.concatenate([clip[i * hop:(i + 1) * hop] for i in out])


def main():
    from words import word_times

    src, jobp, who, folder = sys.argv[1:5]
    keep = float(sys.argv[5]) if len(sys.argv) > 5 else 0.35
    job = json.load(open(jobp, encoding="utf-8"))
    lines = [(i, b) for i, b in enumerate(job["beats"]) if b["who"] == who and b.get("say")]
    take = load_audio(src)
    words = word_times(take, SR, " ".join(b["say"] for _, b in lines))
    os.makedirs(folder, exist_ok=True)
    for (i, b), clip in zip(lines, split(take, SR, words, [len(b["say"].split()) for _, b in lines])):
        path = os.path.abspath(os.path.join(folder, f"line_{i + 1:02d}.wav"))
        clip = tighten(clip, SR, keep)
        write_wav(path, clip)
        b["audio"] = os.path.relpath(path, os.path.dirname(os.path.abspath(jobp))).replace("\\", "/")
        print(f"{i + 1:2} {len(clip) / SR:4.1f} s  {b['say']}")
    with open(jobp, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(job, indent=1, ensure_ascii=False) + "\n")
    print("words estimated:", [w["w"] for w in words if w["src"] == "est"])


if __name__ == "__main__":
    main()
