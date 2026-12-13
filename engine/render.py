"""Yanked Factory render engine.

Usage: python render.py <job.json>

job.json:
{
  "out": "C:/Users/user1/Videos/YankedNews_Ep03_Title.mp4",
  "episode": 3,
  "lines": [{"slot": 1, "vo": "text", "head": "HEADLINE"}],
  "ticker": "item  •  item",
  "images": ["path/slot1.png", ... six paths],
  "caption": "optional caption text, saved next to the video",
  "voice": "am_michael:0.6,am_fenrir:0.4",
  "speed": 1.0
}

Prints lines the factory app reads:  STEP <text> | PROGRESS <0-100> | DONE <path> | ERROR <text>
"""
import json, math, os, shutil, subprocess, sys, glob, wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MODELS = os.path.join(ROOT, "models")
W, H, FPS, SR = 1080, 1920, 30, 24000
RED = (232, 38, 44)
FONT_HEAD = "C:/Windows/Fonts/impact.ttf"
FONT_BODY = "C:/Windows/Fonts/arialbd.ttf"


def say(kind, text=""):
    print(f"{kind} {text}".strip(), flush=True)


def find_ffmpeg():
    p = shutil.which("ffmpeg")
    if p:
        return p
    pats = [
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe"),
        os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"),
        r"C:\Program Files\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe",
    ]
    for pat in pats:
        hits = glob.glob(pat)
        if hits:
            return hits[0]
    raise RuntimeError("ffmpeg not found")


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


# ---------------------------------------------------------------- audio
def make_voice(lines, voice_spec, speed):
    from kokoro_onnx import Kokoro

    k = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    style = None
    for part in (voice_spec or "am_michael:0.6,am_fenrir:0.4").split(","):
        name, _, w = part.partition(":")
        v = k.get_voice_style(name.strip()) * float(w or 1)
        style = v if style is None else style + v
    clips = []
    for i, ln in enumerate(lines):
        say("STEP", f"Voice line {i + 1}/{len(lines)}")
        text = (ln.get("vo") or "").strip() or "..."
        if text.upper().strip(".! ") == "COO":
            text = "Coo."
        samples, sr = k.create(text, voice=style, speed=float(speed or 1.0), lang="en-us")
        samples = np.asarray(samples, dtype=np.float32)
        if sr != SR:
            idx = np.linspace(0, len(samples) - 1, int(len(samples) * SR / sr))
            samples = np.interp(idx, np.arange(len(samples)), samples).astype(np.float32)
        # trim silence at both ends
        nz = np.where(np.abs(samples) > 0.01)[0]
        if len(nz):
            samples = samples[max(0, nz[0] - 600): nz[-1] + 1200]
        clips.append(samples)
        say("PROGRESS", int(5 + 30 * (i + 1) / len(lines)))
    return clips


def synth_sting(seconds=1.2):
    t = np.arange(int(SR * seconds)) / SR
    env = np.exp(-t * 3.2)
    chord = sum(np.sin(2 * np.pi * f * t) for f in (220, 277.2, 329.6, 440)) / 4
    hit = np.random.default_rng(1).standard_normal(len(t)) * np.exp(-t * 18) * 0.5
    return ((chord * env * 0.55) + hit * 0.35).astype(np.float32)


def synth_bed(seconds):
    t = np.arange(int(SR * seconds)) / SR
    pulse = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 2.0 * t))  # 120 bpm
    tone = np.sin(2 * np.pi * 55 * t) * 0.6 + np.sin(2 * np.pi * 110 * t) * 0.25
    tick = np.sin(2 * np.pi * 1760 * t) * (np.mod(t, 0.5) < 0.02) * 0.15
    return ((tone * (0.6 + 0.4 * pulse) + tick) * 0.07).astype(np.float32)


def build_audio(clips, gap=0.14, lead=0.25, tail=0.6):
    starts, cur = [], lead
    for c in clips:
        starts.append(cur)
        cur += len(c) / SR + gap
    total = cur + tail
    mix = np.zeros(int(total * SR) + SR, dtype=np.float32)
    for s, c in zip(starts, clips):
        a = int(s * SR)
        mix[a: a + len(c)] += c
    sting = synth_sting()
    mix[: len(sting)] += sting * 0.8
    bed = synth_bed(total + 1)
    mix[: len(bed)] += bed[: len(mix)]
    peak = np.max(np.abs(mix)) or 1
    mix = mix / peak * 0.9
    return mix[: int(total * SR)], starts, total


def write_wav(path, data):
    pcm = (np.clip(data, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- visuals
def cover(img, w, h):
    r = max(w / img.width, h / img.height)
    img = img.resize((math.ceil(img.width * r), math.ceil(img.height * r)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def load_images(paths):
    out = []
    for p in paths:
        try:
            im = Image.open(p).convert("RGB")
        except Exception:
            im = Image.new("RGB", (W, H), (20, 22, 28))
        out.append(cover(im, int(W * 1.18), int(H * 1.18)))
    while len(out) < 6:
        out.append(Image.new("RGB", (int(W * 1.18), int(H * 1.18)), (20, 22, 28)))
    return out


def kenburns(big, p, mode):
    bw, bh = big.size
    z = 1.0 + 0.12 * (p if mode % 2 == 0 else 1 - p)
    cw = bw / z
    ch = cw * H / W
    if ch > bh:
        ch = bh
        cw = ch * W / H
    dx = (bw - cw) * (0.5 + (0.25 if mode % 3 == 1 else -0.25 if mode % 3 == 2 else 0) * (p - 0.5) * 2)
    dy = (bh - ch) * 0.5
    box = (dx, dy, dx + cw, dy + ch)
    return big.resize((W, H), Image.BILINEAR, box=box)


def wrap(draw, text, fnt, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


class Overlay:
    def __init__(self, ticker, episode):
        self.f_head = font(FONT_HEAD, 74)
        self.f_tag = font(FONT_HEAD, 44)
        self.f_tick = font(FONT_BODY, 34)
        self.f_cap = font(FONT_HEAD, 92)
        self.f_bug = font(FONT_HEAD, 40)
        self.ticker = ("   •   ".join([t.strip() for t in (ticker or "MORE ON THIS STORY AS IT DEVELOPS").split("•")]) + "   •   ").upper()
        self.episode = episode
        tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        self.tick_w = tmp.textlength(self.ticker, font=self.f_tick)

    def draw(self, frame, t, head, words, word_i):
        d = ImageDraw.Draw(frame, "RGBA")
        # top bug
        d.rounded_rectangle((48, 70, 200, 128), 8, fill=RED + (255,))
        d.text((124, 99), "LIVE", font=self.f_bug, fill="white", anchor="mm")
        d.text((222, 99), f"YANKED NEWS · EP {self.episode}", font=self.f_bug, fill="white", anchor="lm", stroke_width=3, stroke_fill="black")
        # lower third
        y0 = 1370
        d.rectangle((0, y0, 300, y0 + 70), fill=RED + (255,))
        d.text((150, y0 + 35), "BREAKING", font=self.f_tag, fill="white", anchor="mm")
        lines = wrap(d, (head or "").upper(), self.f_head, W - 100)[:2]
        bh = 30 + 84 * max(1, len(lines))
        d.rectangle((0, y0 + 70, W, y0 + 70 + bh), fill=(250, 250, 250, 245))
        for i, ln in enumerate(lines):
            d.text((50, y0 + 70 + 18 + i * 84), ln, font=self.f_head, fill=(15, 15, 18))
        # ticker
        ty = 1790
        d.rectangle((0, ty, W, ty + 64), fill=(10, 10, 12, 235))
        off = (t * 220) % self.tick_w
        x = -off
        while x < W:
            d.text((x, ty + 32), self.ticker, font=self.f_tick, fill="white", anchor="lm")
            x += self.tick_w
        d.rectangle((0, ty, 150, ty + 64), fill=RED + (255,))
        d.text((75, ty + 32), "NEWS", font=self.f_tag, fill="white", anchor="mm")
        # captions: groups of 3 words, current word on red
        if words and word_i is not None:
            g = word_i // 3 * 3
            group = words[g: g + 3]
            widths = [d.textlength(w_.upper(), font=self.f_cap) for w_ in group]
            sp = 26
            total = sum(widths) + sp * (len(group) - 1)
            x = (W - total) / 2
            cy = 1150
            for j, (w_, ww) in enumerate(zip(group, widths)):
                if g + j == word_i:
                    d.rounded_rectangle((x - 14, cy - 62, x + ww + 14, cy + 58), 14, fill=RED + (255,))
                d.text((x, cy), w_.upper(), font=self.f_cap, fill="white", anchor="lm", stroke_width=6, stroke_fill="black")
                x += ww + sp


def word_timeline(lines, clips, starts):
    out = []  # (line_index, word_list, [(start, end)])
    for i, (ln, c, s) in enumerate(zip(lines, clips, starts)):
        words = (ln.get("vo") or "").split() or ["…"]
        dur = len(c) / SR
        weights = [max(2, len(w_)) for w_ in words]
        tot = sum(weights)
        cur, spans = s, []
        for wt in weights:
            e = cur + dur * wt / tot
            spans.append((cur, e))
            cur = e
        out.append((i, words, spans))
    return out


def main():
    job = json.load(open(sys.argv[1], encoding="utf-8"))
    lines = [l for l in job.get("lines", []) if (l.get("vo") or "").strip()]
    if not lines:
        raise RuntimeError("The script has no lines")
    out = job["out"]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    work = os.path.dirname(os.path.abspath(sys.argv[1]))
    ff = find_ffmpeg()

    say("STEP", "Loading voice")
    say("PROGRESS", 3)
    clips = make_voice(lines, job.get("voice"), job.get("speed", 1.0))
    mix, starts, total = build_audio(clips)
    raw = os.path.join(work, "voice_raw.wav")
    wav = os.path.join(work, "voice.wav")
    write_wav(raw, mix)
    say("STEP", "Broadcast EQ")
    subprocess.run([ff, "-y", "-loglevel", "error", "-i", raw, "-af",
                    "highpass=f=80,lowpass=f=11000,equalizer=f=3000:t=q:w=1:g=3,acompressor=threshold=-18dB:ratio=3:attack=5:release=80,alimiter=limit=0.95",
                    wav], check=True)

    say("STEP", "Drawing frames")
    imgs = load_images(job.get("images", []))
    ov = Overlay(job.get("ticker"), job.get("episode", "?"))
    tl = word_timeline(lines, clips, starts)
    nframes = int(total * FPS)
    cmd = [ff, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    seg_ends = starts[1:] + [total]
    for f in range(nframes):
        t = f / FPS
        li = 0
        for i, s in enumerate(starts):
            if t >= s - 0.12:
                li = i
        seg_start = 0 if li == 0 else starts[li] - 0.12
        seg_end = seg_ends[li]
        p = min(1, max(0, (t - seg_start) / max(0.1, seg_end - seg_start)))
        slot = int(lines[li].get("slot") or 1) - 1
        frame = kenburns(imgs[max(0, min(5, slot))], p, li)
        # white flash on cuts
        if li > 0 and 0 <= t - seg_start < 2 / FPS:
            frame = Image.blend(frame, Image.new("RGB", (W, H), "white"), 0.6)
        _, words, spans = tl[li]
        wi = None
        for j, (a, b) in enumerate(spans):
            if a <= t < b + 0.15:
                wi = j
        ov.draw(frame, t, lines[li].get("head"), words, wi)
        proc.stdin.write(frame.tobytes())
        if f % 15 == 0:
            say("PROGRESS", int(40 + 58 * f / nframes))
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("ffmpeg could not encode the video")
    if job.get("caption"):
        with open(os.path.splitext(out)[0] + "_caption.txt", "w", encoding="utf-8") as fh:
            fh.write(job["caption"])
    say("PROGRESS", 100)
    say("DONE", out)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:  # report to the app
        say("ERROR", str(e).replace("\n", " "))
        sys.exit(1)
