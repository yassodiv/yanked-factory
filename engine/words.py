"""Word timestamps for one spoken line (engine v4): faster-whisper when it works, a letter-count estimate when not."""
import difflib
import re

import numpy as np

MIN_WORD = 0.06  # seconds a word keeps when whisper missed it and left no gap for it
_cache = {}


def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


def _spread(ws, a, b):
    """share a..b between the words by letter count"""
    weights = [max(2, len(_norm(w))) for w in ws]
    tot, cur, out = sum(weights), 0, []
    for w, k in zip(ws, weights):
        t0 = a + (b - a) * cur / tot
        cur += k
        out.append({"w": w, "t0": t0, "t1": b if cur == tot else a + (b - a) * cur / tot, "src": "est"})
    return out


def estimate_times(dur, words):
    return _spread(words, 0.0, float(dur)) if words else []


def times_from_sound(clip, sr, words):
    """Without whisper: pauses in the sound are matched to the punctuation, words share each phrase by letter count."""
    if not words:
        return []
    hop = int(sr * 0.01)
    env = np.array([np.sqrt(np.mean(clip[i:i + hop] ** 2)) for i in range(0, len(clip), hop)])
    loud = np.where(env > 0.06 * (np.percentile(env, 95) or 1))[0]
    if not len(loud):
        return estimate_times(len(clip) / sr, words)
    start, end = loud[0] * 0.01, (loud[-1] + 1) * 0.01
    gaps = [(a * 0.01 + 0.01, b * 0.01) for a, b in zip(loud, loud[1:]) if b - a > 10]
    plain = _spread(words, start, end)
    breaks = [i for i, w in enumerate(words[:-1]) if re.search(r"[.!?,;:\u2026]\*?$", w)]
    # best way to give breaks to pauses, both in order: long pauses matter most, far from the expected place costs
    best = {(-1, -1): (0.0, [])}
    for bi, w in enumerate(breaks):
        for gi, (a, b) in enumerate(gaps):
            gain = min(b - a, 0.6) * 2 - abs((a + b) / 2 - plain[w]["t1"])
            score, path = max((v for (x, y), v in best.items() if x < bi and y < gi), key=lambda v: v[0])
            best[(bi, gi)] = (score + gain, path + [(w, a, b)])
    path = max(best.values(), key=lambda v: v[0])[1]
    out, first, t = [], 0, start
    for w, a, b in path:
        out += _spread(words[first:w + 1], t, a)
        first, t = w + 1, b
    return out + _spread(words[first:], t, end)


def align(script_words, heard, dur=None):
    """One entry per script word, in order. Words whisper did not hear share the time between matched neighbours."""
    end = float(dur if dur is not None else (heard[-1][2] if heard else 0.0))
    out = [None] * len(script_words)
    sm = difflib.SequenceMatcher(None, [_norm(w) for w in script_words], [_norm(h[0]) for h in heard], autojunk=False)
    prev = 0.0
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            t0 = max(prev, float(heard[j + k][1]))
            t1 = prev = max(t0, float(heard[j + k][2]))
            # whisper starts a word at the laugh or breath before it: no word takes this long to say
            t0 = max(t0, t1 - 0.35 - 0.12 * len(_norm(script_words[i + k])))
            out[i + k] = {"w": script_words[i + k], "t0": t0, "t1": t1, "src": "whisper"}
    i = 0
    while i < len(out):
        if out[i] is not None:
            i += 1
            continue
        j = i
        while j < len(out) and out[j] is None:
            j += 1
        left, right = (out[i - 1] if i else None), (out[j] if j < len(out) else None)
        a = left["t1"] if left else 0.0
        b = right["t0"] if right else max(end, a)
        short = MIN_WORD * (j - i) - (b - a)
        if short > 0:  # no gap: take a little from the neighbours
            if left:
                a -= min(short / 2 if right else short, 0.4 * (left["t1"] - left["t0"]))
                left["t1"] = a
            if right:
                b += min(short / 2 if left else short, 0.4 * (right["t1"] - right["t0"]))
                right["t0"] = b
        out[i:j] = _spread(script_words[i:j], a, b)
        i = j
    return out


def _model():
    if "m" not in _cache:
        from faster_whisper import WhisperModel

        _cache["m"] = WhisperModel("small.en", device="cpu", compute_type="int8")
    return _cache["m"]


def word_times(clip, sr, text):
    """[{"w", "t0", "t1", "src"}] per word of text, seconds from the clip start"""
    ws = text.split()
    dur = len(clip) / sr
    if not ws:
        return []
    try:
        audio = np.interp(np.arange(int(dur * 16000)) / 16000, np.arange(len(clip)) / sr, clip).astype(np.float32)
        segs, _ = _model().transcribe(audio, language="en", word_timestamps=True, beam_size=5,
                                      condition_on_previous_text=False)
        heard = [(w.word, w.start, min(w.end, dur)) for s in segs for w in (s.words or [])]
    except Exception as ex:
        print(f"WORDS_ESTIMATED {ex}", flush=True)
        return times_from_sound(clip, sr, ws)
    return align(ws, heard, dur)
