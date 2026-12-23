"""Numbers read by hand on 2026-12-23 about 21:35 from TikTok Studio, YouTube Studio and Instagram (its counts include Facebook).
Reads the app's episodes (a db_list file) and writes one update per reel to jobs/_factory/upd/, for db_write_files.
    python numbers_2026_12_23.py <db_list file>"""
import datetime as dt
import json
import os
import sys

from kit import ROOT

NOW = int(dt.datetime.fromisoformat("2026-12-23T21:35:00+02:00").timestamp() * 1000)
K = ("views", "likes", "comments", "shares", "follows", "watch", "end", "stay")
_ = None
NEW = {  # views, likes, comments, shares, follows, average watch s, % to the end, YouTube: % who stayed to watch. None = not read again
    "sk03-alarms": {"ig": (449,), "yt": (1220,)},
    "sk05-manager": {"tt": (1048, 17, 0, 0, 0, 12.73, 15.5), "ig": (5533,), "yt": (1382, 10, 0, _, 0, _, _, 61.2)},
    "sk06-lookbusy": {"tt": (1188, 8, 1, 0, 1, 7.9, 9), "ig": (1579,), "yt": (1330, 23, 1, _, 2, _, _, 54.3)},
    "sk07-interview": {"tt": (1153, 8, 0, 0, 0, 7.34, 10), "ig": (1587,), "yt": (257, 1, 0, _, 0, _, _, 27.4)},
    "sk08-rooster": {"tt": (449, 4, 0, 0, 0, 4.91, 3.9), "ig": (340, 3, 0, 0), "yt": (487, 5, 1, _, 0, _, _, 31.2)},
}
out = os.path.join(ROOT, "jobs", "_factory", "upd")
os.makedirs(out, exist_ok=True)
for line in open(sys.argv[1], encoding="utf-8"):
    try:
        d = json.loads(line)
    except ValueError:
        continue
    if d.get("id") not in NEW or "data" not in d:
        continue
    e, stats = d["data"], {p: dict(v) for p, v in (d["data"].get("stats") or {}).items()}
    for p, row in NEW[d["id"]].items():
        stats[p] = {**stats.get(p, {}), **{k: v for k, v in zip(K, row) if v is not None}, "at": NOW}
    up = {"stats": stats, "checks": [*(c for c in e.get("checks") or [] if c["at"] != NOW), {"at": NOW, "stats": stats, **({"ig": e["ig"]} if e.get("ig") else {})}], "updated": NOW}
    if d["id"] == "sk08-rooster":
        up["ig"] = {**(e.get("ig") or {}), "follows": 0, "saves": 0}
        up["checks"][-1]["ig"] = up["ig"]
    with open(os.path.join(out, d["id"] + ".json"), "w", encoding="utf-8") as fh:
        json.dump(up, fh, ensure_ascii=False)
    print(d["id"], "version", d.get("version"), {p: v.get("views") for p, v in stats.items()}, "snapshots", len(up["checks"]), e.get("links", {}).get("ig"))
json.dump({"fol": {"ig": 3, "tt": 3, "yt": 1}, "followers": 3, "folHist": [{"d": "2026-12-14", "ig": 1, "tt": 0, "yt": 0}, {"d": "2026-12-23", "ig": 3, "tt": 3, "yt": 1}]}, open(os.path.join(out, "account.json"), "w"))
