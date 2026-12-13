"""Fetch public numbers for reels on Instagram, TikTok and YouTube (uses yt-dlp, no login).

Usage:
  python stats.py account <ig|tt|yt> <handle> [limit]   -> recent posts with numbers
  python stats.py urls <file.json>                      -> numbers for given post URLs
     file.json: {"items": [{"id": "sk01", "urls": {"ig": "...", "tt": "...", "yt": "..."}}]}

Prints PROGRESS <n> lines, then one line: RESULT <json>
"""
import json
import sys

import yt_dlp

ACCOUNT_URL = {
    "tt": "https://www.tiktok.com/@{h}",
    "yt": "https://www.youtube.com/@{h}/shorts",
    "ig": "https://www.instagram.com/{h}/reels/",
}


class Quiet:
    def debug(self, m):
        pass

    def warning(self, m):
        pass

    def error(self, m):
        pass


def ydl(flat=False, limit=None):
    o = {"quiet": True, "no_warnings": True, "skip_download": True, "logger": Quiet(), "socket_timeout": 20}
    if flat:
        o["extract_flat"] = "in_playlist"
    if limit:
        o["playlistend"] = limit
    return yt_dlp.YoutubeDL(o)


def pick(info, plat):
    return {
        "platform": plat,
        "url": info.get("webpage_url") or info.get("url"),
        "id": info.get("id"),
        "title": (info.get("title") or info.get("description") or "")[:140],
        "date": info.get("upload_date") or (str(info.get("timestamp") or "") or None),
        "views": info.get("view_count"),
        "likes": info.get("like_count"),
        "comments": info.get("comment_count"),
        "shares": info.get("repost_count"),
        "duration": info.get("duration"),
    }


def one(url, plat):
    with ydl() as y:
        info = y.extract_info(url, download=False)
    return pick(info, plat)


def account(plat, handle, limit=20):
    h = handle.lstrip("@")
    if plat == "ig":
        return {"platform": plat, "handle": h, "posts": [],
                "note": "Instagram does not list posts without a login. Paste each reel's link on its episode instead."}
    url = ACCOUNT_URL[plat].format(h=h)
    try:
        with ydl(flat=True, limit=limit) as y:
            info = y.extract_info(url, download=False)
    except Exception as ex:
        if "does not have a shorts tab" in str(ex):
            return {"platform": plat, "handle": h, "posts": [], "note": "No Shorts on this channel yet."}
        raise
    entries = list(info.get("entries") or [])[:limit]
    out = []
    for i, e in enumerate(entries):
        row = pick(e, plat)
        if row["views"] is None or row["likes"] is None:  # flat listing lacks numbers: fetch the post
            u = e.get("url") or e.get("webpage_url")
            if u and not u.startswith("http"):
                u = {"yt": "https://www.youtube.com/shorts/" + u}.get(plat, u)
            try:
                row = one(u, plat)
            except Exception as ex:
                row["error"] = str(ex)[:160]
        out.append(row)
        print(f"PROGRESS {int(100 * (i + 1) / max(1, len(entries)))}", flush=True)
    return {"platform": plat, "handle": h, "posts": out}


def urls(path):
    items = json.load(open(path, encoding="utf-8"))["items"]
    jobs = [(it["id"], p, u) for it in items for p, u in (it.get("urls") or {}).items() if u]
    res = {}
    for i, (iid, p, u) in enumerate(jobs):
        try:
            res.setdefault(iid, {})[p] = one(u, p)
        except Exception as ex:
            res.setdefault(iid, {})[p] = {"platform": p, "url": u, "error": str(ex)[:200]}
        print(f"PROGRESS {int(100 * (i + 1) / max(1, len(jobs)))}", flush=True)
    return res


def main():
    mode = sys.argv[1]
    if mode == "account":
        r = account(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 20)
    elif mode == "urls":
        r = urls(sys.argv[2])
    else:
        raise SystemExit("unknown mode")
    print("RESULT " + json.dumps(r), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("RESULT " + json.dumps({"error": str(e)[:300]}), flush=True)
        sys.exit(1)
