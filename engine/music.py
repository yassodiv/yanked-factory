"""Background music for the sketches, made in code (no samples, nothing downloaded).

    music_bed(seconds, style, seed, speech=[(t0, t1), ...], punch=(t0, t1) or None, voice_rms=None)

Five styles (STYLES): bouncy (comedy), sneaky (plotting, pizzicato), chill (lo-fi), tense (pulse that builds),
funky (slap bass). Every reel gets its own tempo, key, chords and melody from the seed (the title).
Music runs in 4-bar sections (A A B A A B ...) with a drum fill or riser before each change and a crash on it.
It ducks under the lines, drops out for the punchline and lands a stinger right after it.

Test: python music.py <out_dir>   writes a 16 s sample per style (music_<style>.wav).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import SR, write_wav  # noqa: E402

STYLES = ("bouncy", "sneaky", "chill", "tense", "funky")
F32 = np.float32
MAJOR = (0, 2, 4, 5, 7, 9, 11)
MINOR = (0, 2, 3, 5, 7, 8, 10)
DORIAN = (0, 2, 3, 5, 7, 9, 10)

LEVEL_DB = -13.0  # music loudness (RMS) against the voices, between lines
DUCK = 0.45       # music gain under a line (about -7 dB)


def hz(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _t(dur):
    return np.arange(max(1, int(SR * dur))) / SR


def _env(t, attack=0.004, decay=0.0, release=0.02):
    e = np.minimum(1.0, t / attack) if attack else np.ones_like(t)
    if decay:
        e = e * np.exp(-t * decay)
    r = int(release * SR)
    if r and len(t) > r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _partials(f, t, amps, decays=None):
    w = np.zeros_like(t)
    for h, a in enumerate(amps, 1):
        if a and f * h < SR / 2 - 300:
            p = a * np.sin(2 * np.pi * f * h * t)
            if decays:
                p = p * np.exp(-t * decays[h - 1])
            w += p
    return w


def _hp(n):
    """cheap high-pass: brighter noise"""
    return np.diff(n, prepend=0.0)


def _smooth(x, k):
    return np.convolve(x, np.ones(k) / k, mode="same") if k > 1 else x


# ---------------------------------------------------------------- instruments
def pluck(f, dur, bright=1.0):
    t = _t(dur)
    w = _partials(f, t, [1, .5, .33, .25, .2, .16], [3 + 3 * h * bright for h in range(1, 7)])
    return (w * _env(t, 0.002)).astype(F32)


def marimba(f, dur):
    t = _t(dur)
    w = _partials(f, t, [1, 0, 0, .35, 0, 0, 0, 0, 0, .08], [7, 0, 0, 30, 0, 0, 0, 0, 0, 70])
    return (w * _env(t, 0.002)).astype(F32)


def keys(f, dur):
    """electric piano"""
    t = _t(dur)
    w = _partials(f, t, [1, .3, 0, 0, 0, 0, .1], [1.3, 4, 0, 0, 0, 0, 22])
    w *= 1 + 0.07 * np.sin(2 * np.pi * 4.5 * t)
    return (w * _env(t, 0.003, 0, 0.06)).astype(F32)


def lead(f, dur):
    """soft whistle with vibrato that comes in late"""
    t = _t(dur)
    fm = f * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3))
    ph = 2 * np.pi * np.cumsum(fm) / SR
    w = np.sin(ph) + 0.12 * np.sin(3 * ph) + 0.04 * np.sin(5 * ph)
    return (w * _env(t, 0.02, 1.2, 0.05)).astype(F32)


def pad(freqs, dur):
    t = _t(dur)
    w = np.zeros_like(t)
    for f in freqs:
        for det in (0.9975, 1.0025):
            w += _partials(f * det, t, [1, .5, .33, .25, .2])
    return (w * 0.12 * _env(t, 0.35, 0, min(0.3, dur / 3))).astype(F32)


def bass(f, dur, kind="round"):
    t = _t(dur)
    if kind == "pulse":
        w = _partials(f, t, [1, 0, .33, 0, .2, 0, .14], [5, 0, 9, 0, 14, 0, 18])
    elif kind == "pizz":
        w = _partials(f, t, [1, .6, .4, .25, .15], [9, 12, 16, 22, 30])
    else:
        w = _partials(f, t, [1, .35, .12], [2.5, 4, 6])
        if kind == "slap":
            w = w * np.exp(-t * 3) + _partials(f, t, [0, .7, .45, .3], [0, 22, 35, 50])
    return (w * _env(t, 0.004, 0, 0.025)).astype(F32)


class Kit:
    def __init__(self, rng):
        self.rng = rng

    def noise(self, n):
        return self.rng.standard_normal(n)

    def kick(self):
        t = _t(0.32)
        f = 42 + 110 * np.exp(-t * 28)
        w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 8)
        return (w * _env(t, 0.001)).astype(F32)

    def snare(self, soft=False):
        t = _t(0.2)
        w = 0.6 * _hp(self.noise(len(t))) * np.exp(-t * (30 if soft else 20)) + 0.45 * np.sin(2 * np.pi * 185 * t) * np.exp(-t * 28)
        return (w * (0.4 if soft else 1.0)).astype(F32)

    def hat(self, open_=False):
        t = _t(0.22 if open_ else 0.045)
        return (0.18 * _hp(_hp(self.noise(len(t)))) * np.exp(-t * (13 if open_ else 90))).astype(F32)

    def clap(self):
        t = _t(0.18)
        n = _hp(self.noise(len(t)))
        e = np.zeros_like(t)
        for d in (0.0, 0.011, 0.022):
            e += (t >= d) * np.exp(-np.maximum(0, t - d) * (60 if d < 0.02 else 18))
        return (0.45 * n * e).astype(F32)

    def snap(self):
        t = _t(0.06)
        return (0.5 * _smooth(_hp(self.noise(len(t))), 2) * np.exp(-t * 70)).astype(F32)

    def tick(self):
        t = _t(0.03)
        return (0.3 * np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 150)).astype(F32)

    def crash(self):
        t = _t(1.4)
        return (0.16 * _hp(_hp(self.noise(len(t)))) * np.exp(-t * 2.2) * _env(t, 0.002)).astype(F32)

    def boom(self):
        t = _t(1.6)
        f = 35 + 60 * np.exp(-t * 6)
        w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + 0.4 * _smooth(self.noise(len(t)), 40) * np.exp(-t * 4)
        return (w * _env(t, 0.002)).astype(F32)

    def riser(self, dur):
        t = _t(dur)
        n = _hp(self.noise(len(t)))
        return (0.22 * n * (t / t[-1]) ** 2.5 * _env(t, 0.01, 0, 0.01)).astype(F32)

    def crackle(self, seconds):
        """vinyl: soft hiss plus random clicks"""
        n = int(SR * seconds)
        w = 0.012 * _smooth(self.noise(n), 6)
        pos = self.rng.integers(0, n, size=int(seconds * 9))
        w[pos] += self.rng.uniform(0.1, 0.35, size=len(pos)) * self.rng.choice([-1, 1], size=len(pos))
        return w.astype(F32)


# ---------------------------------------------------------------- styles
CFG = {
    "bouncy": dict(bpm=(116, 128), scale=MAJOR, swing=0.0,
                   progs=[(0, 4, 5, 3), (0, 5, 3, 4), (3, 4, 0, 5), (0, 3, 4, 4), (0, 2, 3, 4)]),
    "sneaky": dict(bpm=(96, 108), scale=MINOR, swing=0.0,
                   progs=[(0, 0, 5, 4), (0, 3, 0, 4), (0, 5, 3, 4), (0, 1, 0, 4)]),
    "chill": dict(bpm=(76, 88), scale=MAJOR, swing=0.55,
                  progs=[(1, 4, 0, 0), (3, 2, 1, 0), (0, 5, 1, 4), (3, 4, 2, 5)]),
    "tense": dict(bpm=(124, 136), scale=MINOR, swing=0.0,
                  progs=[(0, 5, 0, 6), (0, 0, 5, 5), (0, 6, 5, 4), (0, 3, 5, 4)]),
    "funky": dict(bpm=(102, 112), scale=DORIAN, swing=0.0,
                  progs=[(0, 0, 3, 3), (0, 3, 0, 3), (0, 6, 5, 6), (0, 0, 6, 3)]),
}
RHYTHMS = [  # melody hits, in eighths over 2 bars
    (0, 2, 3, 4, 6, 8, 10, 11, 12),
    (0, 1, 2, 4, 6, 7, 8, 12, 14),
    (0, 3, 4, 6, 8, 11, 12, 14, 15),
    (0, 2, 4, 5, 6, 8, 9, 10, 12),
    (0, 2, 4, 7, 8, 10, 12),
]
FUNK_BASS = [  # (16th step, semitones from chord root, accent)
    [(0, 0, 1), (3, 12, .6), (6, 0, .8), (7, 10, .6), (10, 7, .8), (12, 0, .7), (14, 12, .6)],
    [(0, 0, 1), (2, 0, .4), (4, 12, .7), (7, 0, .8), (8, 10, .6), (10, 7, .7), (13, 5, .5), (14, 7, .7)],
    [(0, 0, 1), (3, 0, .5), (5, 12, .7), (8, 0, .9), (10, 10, .6), (11, 12, .6), (14, 7, .7)],
]


class Song:
    def __init__(self, seconds, style, seed):
        self.style = style
        self.seconds = seconds
        self.rng = rng = np.random.default_rng(seed)
        cfg = CFG[style]
        lo, hi = cfg["bpm"]
        self.bpm = int(rng.integers(lo, hi + 1))
        self.beat = 60.0 / self.bpm
        self.bar = 4 * self.beat
        self.scale = cfg["scale"]
        self.swing = cfg["swing"]
        self.root = 48 + int(rng.integers(-5, 7))  # key: C3 moved -5..+6 semitones
        i, j = rng.choice(len(cfg["progs"]), size=2, replace=False)
        self.progs = {"A": cfg["progs"][i], "B": cfg["progs"][j]}
        self.motifs = {"A": self.motif(), "B": self.motif()}
        self.kit = Kit(rng)
        self.out = np.zeros(int(SR * (seconds + 3)), dtype=F32)

    # helpers
    def put(self, t, w, g=1.0):
        a = int(t * SR)
        if a < 0 or a >= len(self.out):
            return
        n = min(len(w), len(self.out) - a)
        self.out[a:a + n] += w[:n] * g

    def midi(self, deg, octave=0):
        return self.root + 12 * octave + self.scale[deg % 7] + 12 * (deg // 7)

    def chord(self, deg, octave=0, size=3):
        return [self.midi(deg + 2 * k, octave) for k in range(size)]

    def eighth(self, t0, h):
        return t0 + h * self.beat / 2 + (self.swing * self.beat / 6 if h % 2 else 0)

    def motif(self):
        rng = self.rng
        hits = RHYTHMS[int(rng.integers(len(RHYTHMS)))]
        d = int(rng.choice([2, 4, 0, 7]))
        notes = []
        for i, h in enumerate(hits):
            nxt = hits[i + 1] if i + 1 < len(hits) else 16
            notes.append((h, min(nxt - h, 3), d))
            d += int(rng.choice([-2, -1, 1, 2, 0, 3, -3], p=[.15, .25, .25, .15, .08, .06, .06]))
            d = max(-1, min(9, d))
        return notes

    @staticmethod
    def snap(d, cdeg):
        tones = [cdeg + k for k in (-7, -5, -3, 0, 2, 4, 7, 9, 11)]
        return min(tones, key=lambda x: (abs(x - d), x))

    def melody(self, b, kind, pos, inst, octave, g, legato=0.9):
        """plays the half of the 2-bar motif that falls in bar b; bars 3-4 of a section resolve to the chord root"""
        motif = self.motifs[kind]
        half = pos % 2
        t0 = b * self.bar
        cdeg = self.progs[kind][pos]
        notes = [n for n in motif if n[0] // 8 == half]
        for k, (h, ln, d) in enumerate(notes):
            if h % 4 == 0:
                d = self.snap(d, cdeg)
            if pos == 3 and k == len(notes) - 1:  # end of the section: land on the chord root
                d = self.snap(cdeg, cdeg)
            dur = ln * self.beat / 2 * legato
            self.put(self.eighth(t0, h % 8), inst(hz(self.midi(d, octave)), max(0.08, dur)), g)

    # ------------------------------------------------------------ compose
    def compose(self):
        nb = int(np.ceil(self.seconds / self.bar)) + 1
        if self.style == "chill":
            self.put(0, self.kit.crackle(self.seconds + 1), 1.0)
        for b in range(nb):
            sec, pos = b // 4, b % 4
            kind = "AAB"[sec % 3]
            deg = self.progs[kind][pos]
            fill = pos == 3
            t0 = b * self.bar
            if pos == 0 and sec > 0:
                self.put(t0, self.kit.crash(), 1.0 if self.style != "chill" else 0.4)
            getattr(self, "bar_" + self.style)(b, t0, sec, pos, kind, deg, fill)
        return self.out

    def bar_bouncy(self, b, t0, sec, pos, kind, deg, fill):
        k, be = self.kit, self.beat
        for i in range(4):
            if i in (0, 2):
                self.put(t0 + i * be, k.kick(), 0.9)
            elif not (fill and i == 3) and b > 0:
                self.put(t0 + i * be, k.snare(), 0.55)
        for h in range(8):
            if not (fill and h >= 6):
                self.put(self.eighth(t0, h), k.hat(open_=(h == 7 and not fill)), 0.8 if h % 2 == 0 else 0.5)
        if fill:
            for s in range(4):
                self.put(t0 + 3 * be + s * be / 4, k.snare(), 0.25 + 0.12 * s)
        r = self.midi(deg, -1)
        for at, n, g, ln in ((0, r, 0.9, 1.2), (1.5, r, 0.45, 0.4), (2, r + 7, 0.9, 1.2), (3.5, r + 12, 0.45, 0.4)):
            self.put(t0 + at * be, bass(hz(n), ln * be), g)
        for i in (1, 3):
            for n in self.chord(deg, 1):
                self.put(t0 + i * be, pluck(hz(n), 0.2, 1.5), 0.13)
        self.melody(b, kind, pos, marimba, 2, 0.45)
        if sec % 3 == 1:  # second A: a whistle doubles the tune an octave up, quietly
            self.melody(b, kind, pos, lead, 2, 0.12, legato=0.7)

    def bar_sneaky(self, b, t0, sec, pos, kind, deg, fill):
        k, be = self.kit, self.beat
        self.put(t0, k.kick(), 0.55)
        for i in (1, 3):
            self.put(t0 + i * be, k.snap(), 0.7)
        for h in range(8):
            self.put(self.eighth(t0, h), k.hat(), 0.25 if h % 2 else 0.4)
        nxt = self.midi(self.progs[kind][(pos + 1) % 4] if pos < 3 else self.progs["AAB"[(b // 4 + 1) % 3]][0], -1)
        r = self.midi(deg, -1)
        walk = [r, None, r + 7, None, r + 12, None, r + 7, nxt - 1]
        for h, n in enumerate(walk):
            if n is not None:
                self.put(self.eighth(t0, h), bass(hz(n), be * 0.35, "pizz"), 0.9)
        if kind == "A":
            self.melody(b, kind, pos, lambda f, d: pluck(f, min(d, 0.16), 2.5), 2, 0.4)
        else:  # B: the tune goes low and legato, like a creeping bassoon
            self.melody(b, kind, pos, lead, 0, 0.35)
        if fill:
            for s, d in enumerate((0, 2, 4, 7)):
                self.put(t0 + 3 * be + s * be / 4, pluck(hz(self.midi(deg + d, 1)), 0.12, 2.5), 0.3)

    def bar_chill(self, b, t0, sec, pos, kind, deg, fill):
        k, be = self.kit, self.beat
        for at, g in ((0, 0.8), (2.5, 0.55)):
            self.put(t0 + at * be, k.kick(), g)
        for i in (1, 3):
            self.put(t0 + i * be, k.snare(soft=True), 0.9)
        for h in range(8):
            self.put(self.eighth(t0, h), k.hat(open_=fill and h == 7), 0.35 if h % 2 else 0.5)
        ch = self.chord(deg, 0, 4)
        for n in ch:
            self.put(t0, keys(hz(n), 1.8 * be), 0.16)
        for n in ch[1:]:
            self.put(self.eighth(t0, 5), keys(hz(n + 12), 0.6 * be), 0.08)
        r = self.midi(deg, -1)
        self.put(t0, bass(hz(r), 2 * be), 0.85)
        self.put(self.eighth(t0, 5), bass(hz(r + 7), 0.8 * be), 0.6)
        if kind == "B" or sec % 3 == 1:
            self.melody(b, kind, pos, lead, 1, 0.22)

    def bar_tense(self, b, t0, sec, pos, kind, deg, fill):
        k, be = self.kit, self.beat
        r = self.midi(deg, -1)
        for h in range(8):
            self.put(t0 + h * be / 2, bass(hz(r), be * 0.42, "pulse"), 0.8 if h % 2 == 0 else 0.55)
        for s in range(16):
            self.put(t0 + s * be / 4, k.tick(), 0.35 if s % 4 == 0 else 0.18)
        if pos == 0:
            self.put(t0, k.boom(), 0.7)
            self.put(t0, pad([hz(n) for n in self.chord(deg, 0)], 4 * self.bar), 0.9)
        if sec >= 1:  # builds: a heartbeat kick from the second section
            for at in (0, 0.45, 2, 2.45):
                self.put(t0 + at * be, k.kick(), 0.7 if at in (0, 2) else 0.4)
            self.put(t0 + 3 * be, k.snare(), 0.35)
        if sec >= 2 or kind == "B":  # then a ticking ostinato that climbs in B
            up = 1 if kind == "B" else 0
            for h in range(8):
                d = deg + 7 + up if h % 2 == 0 else deg + 4 + up
                self.put(t0 + h * be / 2, pluck(hz(self.midi(d, 1)), 0.15, 2), 0.18)
        if fill:
            self.put(t0, k.riser(self.bar), 1.0)

    def bar_funky(self, b, t0, sec, pos, kind, deg, fill):
        k, be = self.kit, self.beat
        s16 = be / 4
        for s in (0, 7, 10):
            self.put(t0 + s * s16, k.kick(), 0.9)
        for s in (4, 12):
            self.put(t0 + s * s16, k.snare(), 0.55)
            self.put(t0 + s * s16, k.clap(), 0.5)
        for s in (6, 9, 15):
            self.put(t0 + s * s16, k.snare(soft=True), 0.6)
        for s in range(16):
            if not (fill and s >= 12):
                self.put(t0 + s * s16, k.hat(open_=(s == 14)), 0.55 if s % 2 == 0 else 0.3)
        if fill:
            for s in range(12, 16):
                self.put(t0 + s * s16, k.snare(), 0.3 + 0.1 * (s - 12))
        r = self.midi(deg, -1)
        riff = FUNK_BASS[(b // 4 + (1 if kind == "B" else 0)) % len(FUNK_BASS)] if pos != 3 else FUNK_BASS[2]
        for s, semi, acc in riff:
            self.put(t0 + s * s16, bass(hz(r + semi), 1.6 * s16, "slap"), 0.85 * acc)
        for s in (3, 6, 11, 14):
            for n in self.chord(deg, 1):
                self.put(t0 + s * s16, pluck(hz(n), 0.08, 3), 0.11)
        if kind == "B":
            self.melody(b, kind, pos, lead, 2, 0.3, legato=0.6)

    # ------------------------------------------------------------ stinger
    def stinger(self):
        k = self.kit
        self.out[:] = 0
        tonic = self.chord(0, 1)
        r = self.midi(0, -1)
        st = self.style
        if st == "bouncy":
            self.put(0, k.kick(), 1.0)
            self.put(0, k.crash(), 1.2)
            self.put(0, bass(hz(r), 0.6), 1.0)
            for i, n in enumerate(tonic + [tonic[0] + 12]):
                self.put(i * 0.03, marimba(hz(n + 12), 0.6), 0.5)
        elif st == "sneaky":
            self.put(0, bass(hz(r), 0.25, "pizz"), 1.2)
            self.put(0, pluck(hz(r + 24), 0.2, 2.5), 0.5)
            self.put(0.18, bass(hz(r - 5), 0.4, "pizz"), 1.3)
            self.put(0.18, k.snap(), 0.9)
        elif st == "chill":
            for n in self.chord(0, 0, 4):
                self.put(0, keys(hz(n), 1.2), 0.22)
            self.put(0, bass(hz(r), 1.0), 0.9)
            self.put(0, k.hat(open_=True), 0.6)
        elif st == "tense":
            self.put(0, k.boom(), 1.2)
            self.put(0, k.crash(), 1.2)
            self.put(0, pad([hz(n) for n in self.chord(0, 0)], 1.2), 1.4)
        else:  # funky
            self.put(0, k.kick(), 1.0)
            self.put(0, k.clap(), 0.8)
            self.put(0, bass(hz(r), 0.5, "slap"), 1.0)
            self.put(0, bass(hz(r + 12), 0.3, "slap"), 0.5)
            for n in tonic:
                self.put(0, pluck(hz(n), 0.12, 3), 0.25)
            self.put(0, k.hat(open_=True), 0.8)
        return self.out[: int(1.2 * SR)].copy()


# ---------------------------------------------------------------- story event sounds (v3 F8)
FX_SOUND = {"drop": "boom", "explode": "boom", "burst": "crash", "flood": "rush", "fire": "crackle", "rain": "hiss",
            "crowd_run": "murmur", "move": "whoosh", "appear": "pop", "grow": "pop"}


def fx_sound(do, dur, seed=0):
    """sound for a story event ("do"), float32 mono at SR, peak about 1; None for silent events"""
    kind = FX_SOUND.get(do)
    if not kind:
        return None
    rng = np.random.default_rng(seed)
    k = Kit(rng)
    dur = max(0.6, min(6.0, dur))
    if kind == "boom":
        w = np.zeros(int(1.8 * SR), dtype=F32)
        b = k.boom()
        w[:len(b)] += b
        c = k.crash()
        w[:len(c)] += c * 1.6
        kk = k.kick()
        w[:len(kk)] += kk
    elif kind == "crash":
        t = _t(0.9)
        n = _hp(k.noise(len(t)))
        w = (0.7 * n * np.exp(-t * 7) + 0.6 * np.sin(2 * np.pi * np.cumsum(60 + 80 * np.exp(-t * 20)) / SR) * np.exp(-t * 9)).astype(F32)
        for j in range(6):  # bits landing
            a = int(SR * (0.15 + 0.1 * j + rng.uniform(0, 0.05)))
            s = k.snare(soft=True)
            w[a:a + len(s)] += s[: len(w) - a] * 0.8
    elif kind == "rush":
        t = _t(dur)
        n = _smooth(k.noise(len(t)), 10)
        env = np.minimum(1, t / 1.0) * np.exp(-np.maximum(0, t - 1.4) * 1.2)
        w = (n * env * (1 + 0.3 * np.sin(2 * np.pi * 0.7 * t)) * 2.5).astype(F32)
    elif kind == "crackle":
        t = _t(dur)
        w = 0.25 * _smooth(k.noise(len(t)), 3) * _env(t, 0.3, 0, 0.3)
        pos = rng.integers(0, len(t), size=int(dur * 25))
        w[pos] += rng.uniform(0.3, 0.9, size=len(pos)) * rng.choice([-1, 1], size=len(pos))
        w = _smooth(w, 2).astype(F32)
    elif kind == "hiss":
        t = _t(dur)
        w = (0.5 * _hp(k.noise(len(t))) * _env(t, 0.4, 0, 0.4)).astype(F32)
    elif kind == "murmur":
        t = _t(dur)
        n = _smooth(k.noise(len(t)), 14)
        mod = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 3.1 * t) * np.sin(2 * np.pi * 1.7 * t + 1))
        w = (n * mod * _env(t, 0.3, 0, 0.4) * 3).astype(F32)
    elif kind == "whoosh":
        t = _t(0.9)
        w = (_smooth(k.noise(len(t)), 5) * np.sin(np.pi * t / t[-1]) ** 2 * 2).astype(F32)
    else:  # pop
        t = _t(0.25)
        w = (np.sin(2 * np.pi * np.cumsum(900 - 600 * t / t[-1]) / SR) * np.exp(-t * 18)).astype(F32)
    return w / (np.max(np.abs(w)) or 1)


# ---------------------------------------------------------------- public
def music_bed(seconds, style="bouncy", seed=0, speech=(), punch=None, voice_rms=None):
    """the music track for a reel, float32 mono at SR, exactly `seconds` long ("off" = silence)"""
    n = int(SR * seconds)
    if style == "off" or n <= 0:
        return np.zeros(max(0, n), dtype=F32)
    if style not in STYLES:
        style = "bouncy"
    song = Song(seconds, style, seed)
    m = song.compose()[:n].copy()
    rms = float(np.sqrt(np.mean(m ** 2))) or 1.0
    level = (voice_rms or 0.1) * 10 ** (LEVEL_DB / 20) / rms
    m *= level

    # gain curve at 200 Hz: duck under lines, drop out for the punchline (the music ends there)
    cr = 200
    g = np.ones(int(seconds * cr) + 2)

    def span(a, b, v):
        a, b = max(0, int(a * cr)), min(len(g), int(b * cr))
        if b > a:
            g[a:b] = np.minimum(g[a:b], v)

    for a, b in speech:
        span(a - 0.05, b + 0.1, DUCK)
    if punch:
        span(punch[0] - 0.12, seconds + 1, 0.0)
    g = _smooth(np.concatenate([g, np.full(8, g[-1])]), 8)[: len(g)]  # 40 ms ramps
    m *= np.interp(np.arange(n) / SR, np.arange(len(g)) / cr, g).astype(F32)

    if punch:
        s = song.stinger() * level * 1.3
        a = int(punch[1] * SR)
        if a < n:
            k = min(len(s), n - a)
            m[a:a + k] += s[:k]
    fade = min(n, int(0.12 * SR))  # short fade so the loop point does not click
    if fade:
        m[-fade:] *= np.linspace(1, 0, fade, dtype=F32)
    return m


def pick(job, seed=0):
    """the music style for a job: its "music" field, else from the format and the light mood"""
    m = str(job.get("music") or "auto").lower()
    if m in STYLES or m == "off":
        return m
    mood = job.get("mood") or ""
    if job.get("format") == "story":
        return "chill" if mood in ("golden", "morning") else "tense"
    by_mood = {"night": "sneaky", "storm": "tense", "overcast": "chill", "indoor_cool": "chill", "golden": "funky"}
    return by_mood.get(mood) or ("bouncy", "funky")[seed % 2]


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "jobs", "_music_test")
    os.makedirs(out, exist_ok=True)
    for i, st in enumerate(STYLES):
        m = music_bed(16.0, st, seed=7 + i, punch=(13.3, 14.9))
        m = m / (np.max(np.abs(m)) or 1) * 0.89
        p = os.path.join(out, f"music_{st}.wav")
        write_wav(p, m)
        print(p, f"peak ok, {Song(16.0, st, 7 + i).bpm} bpm")
