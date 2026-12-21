"""Python side of engine v4: job -> timeline.json, and running the Node engine (engine/v4)."""
import copy
import math
import os
import re
import shutil
import subprocess
import threading

LINE = "#1b2a52"  # outline navy, picked by Yasser 2026-12-20 (same as LINE_DEFAULT in v4/src/char/spec.ts)
NODE_TIMEOUT = 6 * 3600
V4_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "v4")


FPS_OPTIONS = (24, 30, 60, 120, 144)  # frame rates a reel can be rendered at (engine v4); 30 = the default and the old output
STILL_FPS = 30  # old jobs give "still" as a frame number at 30 fps


def job_fps(job):
    """The reel's frame rate from job.json: missing = 30; anything outside FPS_OPTIONS is an error."""
    v = job.get("fps")
    if v is None or v == "":
        return 30
    try:
        f = float(v)
        if not math.isfinite(f):
            f = None
    except (TypeError, ValueError):
        f = None
    if isinstance(v, bool) or f is None or f != int(f) or int(f) not in FPS_OPTIONS:
        raise RuntimeError(f"Frame rate '{v}' is not allowed: use one of {', '.join(map(str, FPS_OPTIONS))} fps")
    return int(f)


GL_OPTIONS = ("vulkan", "directx", "opengl")  # graphics API Chrome draws with (laptop setting, same picture)


def job_gl(job):
    """The graphics API from job.json "gl": missing = vulkan; anything else outside GL_OPTIONS is an error.
    vulkan and directx draw on the external card (RTX); opengl always on the built-in Intel card (measured)."""
    v = job.get("gl")
    if v is None or v == "":
        return "vulkan"
    if not isinstance(v, str) or v.strip().lower() not in GL_OPTIONS:
        raise RuntimeError(f"Graphics API '{v}' is not known: use one of {', '.join(GL_OPTIONS)}")
    return v.strip().lower()


def frames_of(total, fps):
    """Frames for a reel of total seconds."""
    return int(math.ceil(total * fps))


def still_sec(job):
    """Seconds of the thumbnail still, or None when no still is asked for. "still_sec" wins; old jobs carry
    "still" as a frame number at 30 fps (0 or missing = no still, as before)."""
    if job.get("still_sec") is not None and job.get("still_sec") != "":
        return max(0.0, float(job["still_sec"]))
    if job.get("still"):
        return float(job["still"]) / STILL_FPS
    return None


def still_frame(job, fps, nfr, first=0):
    """The still as a frame number at fps, inside [first, nfr - 1 + first]; None when no still is asked for."""
    s = still_sec(job)
    if s is None:
        return None
    return max(first, min(nfr - 1 + first, int(round(s * fps))))


def char_from_stick(stick, color):
    """v4 look from today's stick spec: same fields + head shape (fixed by the seed) + line colour"""
    c = copy.deepcopy(stick or {})
    c["top"] = {"type": "tshirt", **(c.get("top") or {})}
    c["top"].setdefault("color", color)
    c["head"] = ("round", "squircle")[int(c.get("seed") or 0) % 2]
    c["line"] = LINE
    return c


def tail_of(job):
    """Seconds after the last line. Short, so the reel loops; an A or B ending gives the viewer time to choose."""
    return 1.5 if job.get("ending") == "ab" else 0.45


def build_timeline(job, sbeats, total, nfr, cast, quality):
    """The contract with engine/v4/src/timeline.ts. Beat times are seconds in the reel; word times are seconds
    from the start of the line (beat.s0); env is one mouth-opening value per frame (at the timeline fps) from s0."""
    from sketch import key_index

    fps = job_fps(job)

    beats = []
    for e in sbeats:
        ws = e.get("words") or []
        ki = key_index([w["w"] for w in ws], e.get("key")) if ws else -1
        beats.append({
            "who": e["who"], "say": (e.get("say") or "").replace("*", ""), "action": e["action"],
            "face": e.get("face") or None, "cam": e.get("cam") or None, "fx": e.get("fx") or [], "card": e.get("card") or "",
            "react": e.get("react") or None, "move": e.get("move"), "look": e.get("look") or None, "also": e.get("also") or [],
            "hold": job.get("ending") == "ab" and e is sbeats[-1],
            "t0": e["t0"], "t1": e["t1"], "s0": e["s0t"], "dur": e["dur"],
            "words": [{"w": w["w"].replace("*", ""), "t0": w["t0"], "t1": w["t1"], "key": i == ki} for i, w in enumerate(ws)],
            "env": [float(v) for v in e.get("env") or []],
        })
    t = {
        "version": 1, "fps": fps, "frames": nfr, "width": 1080, "height": 1920,
        "quality": "draft" if quality == "draft" else "final",
        "set": job.get("set") or "living", "mood": job.get("mood") or "",
        "props": [p for p in job.get("props") or [] if isinstance(p, dict)],
        "cast": [{"id": c["id"], "name": c.get("name") or c["id"], "color": c.get("color") or "#ffb703", "x": c["x"],
                  "char": {**char_from_stick(c.get("stick"), c.get("color") or "#ffb703"), **(c.get("char") or {})}} for c in cast],
        "beats": beats, "hookTitle": job.get("hook_title") or "", "handle": job.get("handle") or "@yanked.x",
        "draftLabel": "DRAFT" if quality == "draft" else "",
    }
    still = still_frame(job, fps, nfr)
    if still is not None:  # not read by v4 (render.mjs takes --still); kept as the same frame number
        t["still"] = still
    return t


def find_node():
    p = shutil.which("node") or r"C:\Program Files\nodejs\node.exe"
    if not os.path.exists(p):
        raise RuntimeError("v4 render failed: Node.js not found")
    return p


def run_node(args, work, on_line=None):
    """Run node in the work folder and return its output lines (each also goes to on_line as it comes);
    on failure raise with the last 6 of them."""
    p = subprocess.Popen([find_node(), *args], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    late = threading.Event()
    timer = threading.Timer(NODE_TIMEOUT, lambda: (late.set(), p.kill()))
    timer.start()
    try:
        lines = []
        for l in p.stdout:
            if l.strip():
                lines.append(l.rstrip())
                if on_line:
                    on_line(lines[-1])
        rc = p.wait()
    finally:
        timer.cancel()
        p.stdout.close()
    if rc != 0:
        with open(os.path.join(work, "node.log"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        # node prints the reason first and a long stack after it: keep the reason
        said = [l for l in lines if not re.match(r"\s+at |Node\.js v|FRAME ", l)]
        reason = [l for l in said if re.match(r"\w*Error\b", l)][-1:]
        why = ["timed out"] if late.is_set() else []
        raise RuntimeError("v4 render failed: " + (" | ".join(why + reason + [l for l in said[-6:] if l not in reason]) or f"exit code {rc}"))
    return lines
