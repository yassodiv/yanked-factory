"""Factory records: one app document (episodes/<id>) per reel, with real numbers and post links, into jobs/_factory/*.json.
Claude writes them to the app's database with db_write_files. Numbers were read by hand from TikTok Studio, YouTube Studio and
Instagram on 2026-12-22 about 21:30 (Instagram's view counts include Facebook)."""
import datetime as dt
import importlib
import json
import os
import re

from kit import ROOT, fixture

OUT = os.path.join(ROOT, "jobs", "_factory")
os.makedirs(OUT, exist_ok=True)


def ms(s):
    return int(dt.datetime.fromisoformat(s + "+02:00").timestamp() * 1000)


NOW = ms("2026-12-22T21:30:00")


def st(tt, ig, yt):
    """(views, likes, comments, shares, follows, average watch s, % to the end); None = the platform does not show it"""
    keys = ("views", "likes", "comments", "shares", "follows", "watch", "end")
    return {p: {**{k: v for k, v in zip(keys, row) if v is not None}, "at": NOW} for p, row in (("tt", tt), ("ig", ig), ("yt", yt)) if row}


def snap(at, tt, ig, yt):
    return {"at": ms(at), "stats": {"tt": {"views": tt}, "ig": {"views": ig}, "yt": {"views": yt}}}


def guest(c, eid):
    g = {"id": c["id"], "name": c["name"], "bio": "", "color": c.get("color", "#ffb703"), "voice": c.get("voice", "am_echo"), "speed": c.get("speed", 1), "created": NOW, "reel": eid}
    ch = c.get("char") or {}
    if ch.get("kind") == "thing":
        return {**g, "char": ch}
    if c.get("stick"):
        return {**g, "stick": c["stick"], **({"char": ch} if ch else {})}
    return {**g, "stick": {k: v for k, v in ch.items() if k not in ("parts", "eye_style", "line", "head", "kind")}, "char": {k: ch[k] for k in ("head", "parts", "eye_style") if k in ch}}


def captions(path, heading=None):
    text = open(path, encoding="utf-8").read()
    if heading:
        text = next(x for x in re.split(r"^# ", text, flags=re.M) if x.startswith(heading))
    sec = {m[1].strip(): m[2].strip() for m in re.finditer(r"^## (.+?)\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    yt = sec["YouTube Shorts"].replace("**", "")
    return {"caption": sec["Instagram"], "ttCaption": sec["TikTok"], "ytTitle": re.search(r"Title:\s*(.+)", yt)[1].strip(), "ytDesc": re.search(r"Description:\s*(.+)", yt, re.S)[1].strip()}


def reel(eid, n, title, scenes, **k):
    cast, beats = {}, []
    for s in scenes:
        for c in s.get("cast", []):
            cast.setdefault(c["id"], guest(c, eid))
        beats += [{kk: v for kk, v in x.items() if v is not None} for x in s["beats"] if x.get("say")]
    s0 = scenes[0]
    doc = {"id": eid, "kind": "sketch", "n": n, "title": title, "beats": beats, "cast": list(cast), "guests": cast, "costumes": {}, "props": [], "set": s0.get("set", "office"),
           "mood": s0.get("mood", ""), "music": s0.get("music") if s0.get("music") in ("bouncy", "sneaky", "chill", "tense", "funky") else "bouncy", "hookTitle": s0.get("hook_title", ""), "hook": beats[0]["say"].replace("*", ""),
           "hooks": [], "ideaChanged": False, "updated": NOW, "created": NOW, "notes": "", **k}
    with open(os.path.join(OUT, eid + ".json"), "w", encoding="utf-8") as fh:
        json.dump(doc, fh, ensure_ascii=False)
    print(eid, n, title, doc["stage"], len(beats), "lines", list(cast), {p: v.get("views") for p, v in doc.get("stats", {}).items()}, os.path.getsize(os.path.join(OUT, eid + ".json")))


def live(tt, ig, yt, posted, /, **k):
    at = {p: ms(t) for p, t in posted.items()}
    links = {p: u for p, u in (("tt", tt and f"https://www.tiktok.com/@yanked.x/video/{tt}"), ("ig", ig and f"https://www.instagram.com/reel/{ig}/"), ("yt", yt and f"https://youtube.com/shorts/{yt}")) if u}
    return {"stage": "numbers", "approved": min(at.values()), "links": links, "postedAt": at, "posted": {p: t[:10] for p, t in posted.items()}, **k}


def job(name):
    with open(os.path.join(ROOT, "jobs", name, "job.json"), encoding="utf-8") as fh:
        return json.load(fh)


def old(eid):
    for line in open(os.path.join(ROOT, "backups", "db-2026-12-20", "episodes.jsonl"), encoding="utf-8"):
        d = json.loads(line)
        if d["id"] == eid:
            return d.get("data", d)


def texts(d):
    return {k: d[k] for k in ("caption", "ttCaption", "ytTitle", "ytDesc", "premise", "twist") if d.get(k)}


def with_checks(k, *snaps):
    k["checks"] = [*snaps, {"at": NOW, "stats": k["stats"], **({"ig": k["ig"]} if "ig" in k else {})}]
    return k


def old_scene(d):
    return [{"set": "living", "mood": "", "hook_title": d.get("hookTitle", ""), "cast": [], "beats": [{"who": b.get("who"), "say": b.get("say", ""), "face": b.get("face"), "action": b.get("action")} for b in d["beats"]]}]


def posted_reels():
    a = old("sk01-ejrc")
    reel("sk03-alarms", 3, "Eleven Alarms on a Saturday", old_scene(a), **with_checks(live(
        "7718649820897889588", "Dg4AK-ICXMH", "OE6apHUQNDs", {"yt": "2026-12-13T06:19", "tt": "2026-12-13T07:03", "ig": "2026-12-13T07:03"}, **texts(a),
        stats=st((354, 3, 0, 0, 0, 3.86, 2.8), (448, 6, 0), (1220, 13, 0, 0, 1, 13)), ig={"skip": 28.6, "watch": 11, "follows": 0, "saves": 0}),
        snap("2026-12-13T21:00", 345, 422, 1000), snap("2026-12-22T02:00", 353, 448, 1218)))
    a = old("sk03-tr5i")
    reel("sk04-hustle", 4, "Max's Side Hustle Empire", old_scene(a), **with_checks(live(
        "7719566657550781702", "Dg-cav0CDng", "fQ3fg0qKWnw", {"tt": "2026-12-15T18:21", "yt": "2026-12-15T18:25", "ig": "2026-12-15T18:27"}, **texts(a),
        stats=st((1161, 13, 0, 0, 0, 6.67, 2.7), (257, 2, 0), (5, 0, 0, 0, 0, 15))),
        snap("2026-12-17T01:20", 1151, 293, 2), snap("2026-12-22T02:00", 1160, 257, 4)))
    cap = open(os.path.join(ROOT, "docs", "captions-best-manager.md"), encoding="utf-8").read().replace("# Captions", "Captions", 1)
    tmp = os.path.join(OUT, "bm.md")
    open(tmp, "w", encoding="utf-8").write(cap)
    reel("sk05-manager", 5, "Best Manager", [fixture("slice_job.json")], **with_checks(live(
        "7721357485105302785", "DhK9dWxRphP", "l8g7AV-dBXU", {"yt": "2026-12-20T07:17", "tt": "2026-12-20T14:10", "ig": "2026-12-20T14:10"}, **captions(tmp),
        stats=st((1045, 17, 0, 0, 0, 12.69, 15.4), (5528, 35, 1), (1384, 10, 0, 0, None, 29)), ig={"skip": 21.8, "watch": 25, "follows": 0}),
        snap("2026-12-22T01:35", 1042, 5520, 1202)))
    os.remove(tmp)
    reel("sk06-lookbusy", 6, "Look Busy", [job("v4_look_busy")], **with_checks(live(
        "7721427487594499349", "DhLmr2oxttM", "OuRHJrOlbGA", {"yt": "2026-12-20T18:38", "tt": "2026-12-20T18:42", "ig": "2026-12-20T18:42"},
        caption="Max only wanted to look busy for one minute. Nova is very good at her job.\n\nWhat do you do when the boss walks in?\n\n#animation #comedy #office #worklife",
        ttCaption="Never look too busy. What do you do when the boss walks in? #animation #comedy #office #worklife", ytTitle="He asked her to make him look busy #Shorts",
        ytDesc="The boss is coming and Max has done nothing all day. Nova can help, a little too much. Original animated comedy by @yanked.x. #animation #comedy #office #worklife",
        stats=st((1186, 8, 1, 0, 1, 7.92, 9), (1576, 15, 0), (1330, 23, 1, 0, 2, 22))), snap("2026-12-22T02:00", 1183, 1574, 1098)))
    reel("sk07-interview", 7, "The Interview", [job("v4_interview")], **with_checks(live(
        "7722075391690542388", "DhQHD3jxMS6", "bxj4ntwMF_I", {p: "2026-12-22T15:00" for p in ("tt", "ig", "yt")}, **captions(os.path.join(ROOT, "jobs", "v4_interview", "captions.md")),
        render={"status": "done", "file": "Yanked_02_TheInterview.mp4", "at": ms("2026-12-22T05:13")},
        stats=st((803, 6, 0, 0, 0, 8.07, 11.9), (187, 0, 0, 0), (169, 0, 0, 0, 0, 24)), ig={"follows": 0, "saves": 0})))


def rooster():
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "rooster_trial"))
    import build
    k = live("7722209513926921480", None, "1Maqyz_UEu8", {p: "2026-12-23T15:00" for p in ("tt", "ig", "yt")}, **captions(os.path.join(build.HERE, "captions.md")),
             render={"status": "done", "file": "Yanked_03_TheRoosterTrial.mp4", "at": ms("2026-12-22T13:47")}, mode="story")
    k["approved"] = ms("2026-12-22T21:05")
    k["notes"] = "Scheduled for 23 Dec 2026, 15:00 Cairo on TikTok, YouTube, Instagram and Facebook. The Instagram link comes when it goes live."
    reel("sk08-rooster", 8, "The Rooster Trial (goes live 23 Dec, 15:00)", build.scenes(), **k)


NEW = [("sk09-dogs", 9, "Dogs Can Talk", "dogs", "In This Town: Dogs", "Yanked_04_DogsCanTalk.mp4", "In this town dogs can talk for one minute a year, and Dave's dog tells his wife everything.", "The cat can talk all year. She just doesn't like him."),
       ("sk10-moon", 10, "Never Smile at the Moon", "moon", "In This Town: Never", "Yanked_05_NeverSmileAtTheMoon.mp4", "In this town you must not smile back at the moon. The new pizza guy works in customer service and cannot stop.", "The moon takes him, and now it says: Hi, how can I help you?"),
       ("sk11-adultfears", 11, "Adult Fears", "couch", "Adult Fears", "Yanked_06_AdultFears.mp4", "The monster under the couch cannot scare a 34 year old any more, so he tries bank and boss messages.", "The monster has a job problem too, and becomes as tired as Kevin."),
       ("sk12-plague", 12, "The Dancing Plague", "plague", "The Dancing Plague", "Yanked_07_TheDancingPlague.mp4", "True story, Strasbourg 1518: hundreds could not stop dancing and the city's cure was a stage and a band.", "To this day nobody knows for sure why, and then the doctor's foot starts.")]
WAITING = {  # python factory_docs.py sk13-rain ...: finals that wait for Yasser's approval
    "sk13-rain": (13, "Lies Make It Rain", "rain", "In This Town: Lies", "Yanked_08_InThisTown_LiesMakeItRain_NewVoice.mp4", "In this town a lie makes it rain on you (shown first on the street and at home). Tim is late, lies and gets soaked, and honesty saves him.", "Then his boss says they are a family, and her own cloud opens."),
    "sk14-hardstop": (14, "Hard Stop", "reaper", "Hard Stop", "Yanked_09_HardStop_NewVoice.mp4", "Death comes for Greg, but Greg has a hard stop at three and wants an agenda.", "Greg books Death into a weekly sync with no end date, and Death begs to be taken."),
    "sk15-checkout": (15, "Self Checkout", "checkout", "Self Checkout", "Yanked_10_SelfCheckout_NewVoice.mp4", "Dan only wants milk, but the self checkout wants an employee.", "He ends in the uniform, saying the machine's first line."),
    "sk16-goose": (16, "The Debt Goose", "goose", "In This Town: The Debt", "Yanked_11_InThisTown_TheDebtGoose.mp4", "In this town a goose follows you if you owe money, and it looks like the person you owe. Rob visits Sam to borrow more.", "The biggest goose is behind Sam's own curtain: the bank's. Now Sam needs goose food."),
    "sk17-volcano": (17, "The Volcano Interview", "volcano", "The Volcano Interview", "Yanked_12_TheVolcanoInterview.mp4", "A nervous volcano wants an office job, and pressure makes him erupt on the interviewer's plant.", "That is why customer service needs him. First day: 'Sir? What town are you in?'"),
    "sk18-toby": (18, "Parent-Teacher Night", "toby", "Parent-Teacher Night", "Yanked_13_ParentTeacherNight.mp4", "Toby is a shy little black hole with a school bag. His teacher complains, his mom is proud, and the classroom disappears.", "He hugs the teacher goodbye. She speaks from inside him: the husband says hi, and mom only wants her car keys."),
    "sk19-linda": (19, "Nobody Sings to Linda", "linda", "In This Town: Nobody", "Yanked_14_InThisTown_NobodySingsToLinda.mp4", "In this town you only get older when someone sings Happy Birthday to you. Linda has been twenty-nine for thirty years, then Omar brings a cake.", "At sixty she finds out she can retire at sixty-five and makes him finish the song. Omar gets her work."),
}


def waiting(eid):
    global NOW
    NOW = int(dt.datetime.now().timestamp() * 1000)
    n, title, mod, head, file, premise, twist = WAITING[eid]
    reel(eid, n, title, importlib.import_module(mod).REEL["scenes"], stage="approve", approved=None, mode="story", voices="gemini", premise=premise, twist=twist, spine="",
         **captions(os.path.join(os.path.dirname(os.path.abspath(__file__)), "captions.md"), head), render={"status": "done", "file": file, "at": NOW, "error": None})


if __name__ == "__main__":
    import sys
    if sys.argv[1:]:
        for eid in sys.argv[1:]:
            waiting(eid)
        sys.exit()
    posted_reels()
    rooster()
    cap = os.path.join(os.path.dirname(os.path.abspath(__file__)), "captions.md")
    for eid, n, title, mod, head, file, premise, twist in NEW:
        r = importlib.import_module(mod).REEL
        reel(eid, n, title, r["scenes"], stage="approve", approved=None, mode="story", premise=premise, twist=twist, **captions(cap, head),
             render={"status": "done", "file": file, "at": NOW, "error": None}, spine="")
