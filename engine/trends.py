"""Collect what is trending right now, for the factory's Trends tab (public pages only, no login).

Usage: python trends.py <out.json> [geo] [extra topic ...]
  geo: two-letter country for Google Trends (default US)

Sources:
  - YouTube Shorts uploaded this week, per search query (views, channel, length) via yt-dlp
  - Google Trends daily trending searches RSS for the country
Prints PROGRESS lines, writes the JSON file, then prints RESULT {"ok": true, "path": ...}
"""
import json
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import yt_dlp

QUERIES = [
    "animated skit", "cartoon sketch comedy", "relatable animation", "3d animation funny",
    "comedy skit relatable", "office humor skit", "roommate skit", "money joke skit",
    "phone addiction funny", "subscription funny", "group chat funny", "animation meme",
    "pov skit", "when your friend", "funny animation shorts", "relatable comedy",
]
WEEK = "EgQIAxAB"  # YouTube search filter: uploaded this week, under 4 minutes


class Quiet:
    def debug(self, m):
        pass

    def warning(self, m):
        pass

    def error(self, m):
        pass


def yt_week(q, limit=30):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q) + "&sp=" + WEEK
    opts = {"quiet": True, "no_warnings": True, "skip_download": True, "extract_flat": "in_playlist",
            "playlistend": limit, "logger": Quiet(), "socket_timeout": 20}
    with yt_dlp.YoutubeDL(opts) as y:
        info = y.extract_info(url, download=False)
    out = []
    for e in (info.get("entries") or [])[:limit]:
        d = e.get("duration")
        if d and d > 75:
            continue
        vid = e.get("id")
        out.append({
            "title": (e.get("title") or "")[:140],
            "views": e.get("view_count"),
            "channel": e.get("channel") or e.get("uploader"),
            "duration": d,
            "url": f"https://www.youtube.com/shorts/{vid}" if vid else e.get("url"),
            "query": q,
        })
    return out


def google_trends(geo):
    req = urllib.request.Request(f"https://trends.google.com/trending/rss?geo={geo}",
                                 headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
    data = urllib.request.urlopen(req, timeout=20).read()
    root = ET.fromstring(data)
    ns = {"ht": "https://trends.google.com/trending/rss"}
    items = []
    for it in root.iter("item"):
        t = it.findtext("title")
        traffic = it.findtext("ht:approx_traffic", namespaces=ns) or it.findtext("{https://trends.google.com/trends/trendingsearches/daily}approx_traffic")
        news = [n.findtext("ht:news_item_title", namespaces=ns) for n in it.findall("ht:news_item", ns)][:2]
        items.append({"topic": t, "traffic": traffic, "news": [x for x in news if x]})
    return items[:25]


def main():
    out_path = sys.argv[1]
    geo = (sys.argv[2] if len(sys.argv) > 2 else "US").upper()
    extra = [a for a in sys.argv[3:] if a.strip()]
    queries = extra + QUERIES
    result = {"at": int(time.time() * 1000), "geo": geo, "queries": queries, "shorts": [], "searches": [], "errors": []}
    total = len(queries) + 1
    seen = set()
    for i, q in enumerate(queries):
        try:
            for r in yt_week(q):
                if r["url"] in seen:
                    continue
                seen.add(r["url"])
                result["shorts"].append(r)
        except Exception as ex:
            result["errors"].append(f"YouTube '{q}': {str(ex)[:120]}")
        print(f"PROGRESS {int(100 * (i + 1) / total)}", flush=True)
    try:
        result["searches"] = google_trends(geo)
    except Exception as ex:
        result["errors"].append(f"Google Trends: {str(ex)[:120]}")
    print("PROGRESS 100", flush=True)
    result["shorts"].sort(key=lambda r: -(r.get("views") or 0))
    result["shorts"] = result["shorts"][:80]
    json.dump(result, open(out_path, "w", encoding="utf-8"))
    print("RESULT " + json.dumps({"ok": True, "path": out_path, "shorts": len(result["shorts"]),
                                   "searches": len(result["searches"]), "errors": result["errors"][:5]}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("RESULT " + json.dumps({"error": str(e)[:300]}), flush=True)
        sys.exit(1)
