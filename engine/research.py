"""Collect real sources for a story reel (v3 F7), so Claude writes from text it was given, not from memory.

Usage: python research.py <out.json> <topic> [link ...]

Sources:
  - English Wikipedia: search for the topic, plain-text extracts of the best articles (free API, no key)
  - Links Yasser pasted: the page text (scripts, menus and tags removed)
Only the topic and the links leave the laptop. Each text is capped so the Claude prompt stays small.
Prints PROGRESS lines, writes {"topic", "sources": [{"id", "title", "url", "text"}]}, then RESULT {"ok": true, "path": ...}
"""
import html
import json
import re
import sys
import urllib.parse
import urllib.request

UA = {"User-Agent": "YankedFactory-research/1.0 (personal video tool)"}
WIKI = "https://en.wikipedia.org/w/api.php"
N_WIKI = 3       # best Wikipedia articles kept
CAP_WIKI = 7000  # characters per article
CAP_LINK = 6000  # characters per pasted link


def get(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        raw = r.read(3_000_000)
        cs = r.headers.get_content_charset() or "utf-8"
    return raw.decode(cs, errors="replace")


def wiki(q, **kw):
    p = {"format": "json", "formatversion": "2", **kw}
    return json.loads(get(WIKI + "?" + urllib.parse.urlencode(p)))


def trim(text, cap):
    """Keep whole paragraphs up to the cap; drop the reference-like tail sections."""
    text = re.split(r"\n=+ (See also|References|Notes|External links|Further reading|Bibliography|Sources) =+\n", text)[0]
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) <= cap:
        return text
    cut = text.rfind("\n", 0, cap)
    return text[: cut if cut > cap * 0.6 else cap].rstrip() + "\n[...]"


def wiki_sources(topic):
    hits = wiki(topic, action="query", list="search", srsearch=topic, srlimit=6, srprop="").get("query", {}).get("search", [])
    out = []
    for h in hits:
        if len(out) >= N_WIKI:
            break
        t = h["title"]
        if "(disambiguation)" in t or t.startswith("List of"):
            continue
        pages = wiki(t, action="query", prop="extracts|info", explaintext=1, inprop="url", titles=t, redirects=1).get("query", {}).get("pages", [])
        if not pages or not pages[0].get("extract"):
            continue
        pg = pages[0]
        out.append({"title": pg["title"] + " (Wikipedia)", "url": pg.get("fullurl") or "https://en.wikipedia.org/wiki/" + urllib.parse.quote(t.replace(" ", "_")),
                    "text": trim(pg["extract"], CAP_WIKI)})
    return out


def page_text(url):
    h = get(url)
    m = re.search(r"<title[^>]*>(.*?)</title>", h, re.S | re.I)
    title = html.unescape(re.sub(r"\s+", " ", m.group(1))).strip() if m else url
    h = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer|aside|form)[^>]*>.*?</\1>", " ", h)
    h = re.sub(r"(?i)<(br|/p|/div|/h[1-6]|/li|/tr)[^>]*>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    lines = [re.sub(r"[ \t\r\f\v]+", " ", ln).strip() for ln in t.split("\n")]
    t = "\n".join(ln for ln in lines if len(ln) > 40)  # menus and buttons are short lines
    return {"title": title[:120], "url": url, "text": trim(t, CAP_LINK)}


def main():
    out, topic, links = sys.argv[1], sys.argv[2], [u for u in sys.argv[3:] if u.startswith(("http://", "https://"))]
    sources, errors = [], []
    print("PROGRESS 10", flush=True)
    try:
        sources += wiki_sources(topic)
    except Exception as ex:
        errors.append(f"Wikipedia: {ex}")
    print("PROGRESS 50", flush=True)
    for i, u in enumerate(links[:5]):
        try:
            s = page_text(u)
            if len(s["text"]) > 200:
                sources.append(s)
            else:
                errors.append(f"{u}: almost no text on the page")
        except Exception as ex:
            errors.append(f"{u}: {ex}")
        print(f"PROGRESS {50 + 45 * (i + 1) // max(1, len(links))}", flush=True)
    for i, s in enumerate(sources, 1):
        s["id"] = i
    json.dump({"topic": topic, "sources": sources, "errors": errors}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("RESULT " + json.dumps({"ok": bool(sources), "path": out, "n": len(sources), "errors": errors}), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("RESULT " + json.dumps({"ok": False, "error": str(ex)}), flush=True)
        sys.exit(1)
