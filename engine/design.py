"""Render a character sheet for review: front, three-quarter and face close-up, side by side.

Usage: python design.py <job.json>
job.json: {"cast": [ {id, name, design: {...}} ]}
Writes front.jpg, three.jpg, face.jpg and sheet.jpg next to job.json.
Prints STEP / PROGRESS lines, then RESULT {"sheet": ..., "front": ..., "face": ...}
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from render import find_ffmpeg, say  # noqa: E402
from sketch import find_blender  # noqa: E402


def main():
    jobp = os.path.abspath(sys.argv[1])
    job = json.load(open(jobp, encoding="utf-8"))
    work = os.path.dirname(jobp)
    c = dict(job["cast"][0])
    c["x"] = 0
    scene = {"fps": 30, "frames": 1, "seed": 1, "sheet": True, "set": "studio",
             "set_info": {"sky": "#eef1f6", "floor": "#d9dee6", "wall": "#eef1f6"},
             "cast": [c], "beats": [], "scale": 100, "samples": 16, "face": job.get("face") or ""}
    scp = os.path.join(work, "scene.json")
    json.dump(scene, open(scp, "w", encoding="utf-8"))
    for n in ("front", "three", "face", "sheet"):
        try:
            os.remove(os.path.join(work, n + ".jpg"))
        except OSError:
            pass
    say("STEP", "Building the character in Blender")
    say("PROGRESS", 10)
    p = subprocess.run([find_blender(), "-b", "--factory-startup", "-noaudio", "-P", os.path.join(HERE, "blender_scene.py"), "--", scp],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    imgs = [os.path.join(work, n + ".jpg") for n in ("front", "three", "face")]
    if p.returncode != 0 or not all(os.path.exists(x) for x in imgs):
        tail = [l for l in (p.stdout + p.stderr).splitlines() if l.strip()][-8:]
        raise RuntimeError("Blender failed: " + " | ".join(tail))
    say("PROGRESS", 85)
    sheet = os.path.join(work, "sheet.jpg")
    subprocess.run([find_ffmpeg(), "-y", "-loglevel", "error", "-i", imgs[0], "-i", imgs[1], "-i", imgs[2],
                    "-filter_complex", "[0][1][2]hstack=inputs=3,scale=1620:-2", "-q:v", "3", sheet], check=True)
    say("PROGRESS", 100)
    print("RESULT " + json.dumps({"sheet": sheet, "front": imgs[0], "face": imgs[2]}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("RESULT " + json.dumps({"error": str(e)[:400]}), flush=True)
        sys.exit(1)
