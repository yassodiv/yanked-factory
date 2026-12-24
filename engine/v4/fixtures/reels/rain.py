"""In This Town #3: every lie makes it rain on the liar. The town and its rule first (scenes 1-3), then the situation. The lie always comes before its rain."""
from kit import N, P, b, ding, main, np, person, poly, SR, thing, thud, who


def cloud(name, big):
    """a rain cloud drawn high in its box: it hangs over the head of whoever stands on the same x"""
    c, dark, y, k = ("#7d86ad", "#5f6791", 2.42, 1.0) if not big else ("#5d6488", "#474d74", 2.5, 1.35)
    parts = [P("a", "ellipse", -0.42 * k, y, 0.62 * k, 0.46 * k, "main", 5), P("b", "ellipse", 0.42 * k, y, 0.62 * k, 0.46 * k, "main", 5),
             P("c", "ellipse", 0, y + 0.13 * k, 0.8 * k, 0.62 * k, "main", 6), P("d", "rrect", 0, y - 0.13 * k, 1.24 * k, 0.24 * k, "second", 7, r=1, shade=False)]
    # beside the head and body, not over the face: a close-up must still show the acting
    xs = (-0.56, -0.44, 0.45, 0.57) if not big else (-0.82, -0.7, -0.57, -0.45, 0.46, 0.58, 0.71, 0.83)
    for row in range(3):
        for i, x in enumerate(xs):
            parts.append(P(f"r{row}{i}", "capsule", x + 0.04 * (row % 2), y - 0.62 - 0.66 * row - 0.16 * (i % 3), 0.03, 0.24 if big else 0.17, "#7fd4ff", 1, rot=7, shade=False,
                           joint={"kind": "bob", "range": 24, "speed": 3.1 + 0.5 * (i % 3), "phase": (i * 0.37 + row * 0.21) % 1}))
    if big:
        parts.append(poly("bolt", [(0.1, 2.3), (-0.18, 1.96), (0.0, 1.98), (-0.12, 1.66), (0.26, 2.06), (0.08, 2.05), (0.24, 2.3)], "#ffe14d", 8, r=0.05, shade=False))
    return thing(name, 2.0 if big else 1.5, 3.0, "front", c, dark, "#7fd4ff", parts, rig={"type": "creature", "bob": 1.5, "idle": 1})


SMALL, BIG = cloud("Cloud", False), cloud("Storm", True)
DROPS = [P(f"wet{i}", "ellipse", x, y, 0.05, 0.09, "#7fd4ff", 6, anchor="face", shade=False) for i, (x, y) in enumerate([(-0.26, 0.2), (0.24, 0.08), (0.05, 0.27), (-0.2, -0.16)])]
TIM = dict(build="slim", height=0.98, hair={"style": "spiky", "color": "#8a4a22"}, top={"type": "shirt", "color": "#ffb52e"}, bottom={"type": "pants", "color": "#3a4a86"},
           shoes={"type": "sneakers", "color": "#ffffff"}, acc_color="#2fa36b")
BAG = [P("strap", "rrect", 0.02, -0.2, 0.07, 0.62, "#2fa36b", 4, rot=38, anchor="torso", r=0.5)]
BOSS = dict(build="average", height=1.03, hair={"style": "bun", "color": "#3b2a4d"}, glasses="round", top={"type": "suit", "color": "#c2355a"}, bottom={"type": "pants", "color": "#2c3358"},
            shoes={"type": "shoes", "color": "#2c3358"}, acc_color="#ffd23f")


def tim(x, wet=False):
    return who("tim", person("round", **TIM, parts=BAG + (DROPS if wet else [])), x, "am_puck", 1.08, "#ffb52e", "Tim")


def boss(x, wet=False):
    return who("boss", person(**BOSS, parts=DROPS if wet else []), x, "af_bella", 1.08, "#c2355a", "Ms. Pike")


def bragger(x):
    c = person("squircle", build="broad", height=1.04, hair={"style": "short", "color": "#2f2a3f"}, facial_hair="moustache", top={"type": "tshirt", "color": "#2fa36b"},
               bottom={"type": "shorts", "color": "#38406b"}, shoes={"type": "sneakers", "color": "#ffffff"}, parts=DROPS)
    return who("bragger", c, x, name="Neighbour")


def friend(x):
    c = person("round", build="average", height=0.97, hair={"style": "curly", "color": "#6b3a2a"}, top={"type": "tshirt", "color": "#ff7a59"},
               bottom={"type": "pants", "color": "#3a4a86"}, shoes={"type": "sneakers", "color": "#ffffff"})
    return who("friend", c, x, name="Friend")


# a home haircut: a slanted fringe and tufts that stick out
CUT = [poly("fringe", [(-0.4, 0.42), (0.4, 0.42), (0.4, 0.3), (0.2, 0.33), (0.08, 0.2), (-0.06, 0.26), (-0.2, 0.1), (-0.4, 0.06)], "#e8842c", 7, anchor="head", r=0.03),
       poly("tuftL", [(-0.3, 0.42), (-0.62, 0.62), (-0.34, 0.24)], "#e8842c", -1, anchor="head", r=0.03),
       poly("tuftT", [(0.02, 0.44), (0.12, 0.78), (0.24, 0.42)], "#e8842c", -1, anchor="head", r=0.03),
       poly("tuftR", [(0.34, 0.36), (0.6, 0.34), (0.38, 0.16)], "#e8842c", -1, anchor="head", r=0.03)]


def wife(x):
    c = person("round", build="slim", height=0.98, hair={"style": "short", "color": "#e8842c"}, top={"type": "tshirt", "color": "#8a5bd6"},
               bottom={"type": "pants", "color": "#2c3358"}, shoes={"type": "sneakers", "color": "#ffffff"}, parts=CUT)
    return who("wife", c, x, "af_sarah", 1.1, "#8a5bd6", "Wife")


def husband(x, wet=False):
    c = person("squircle", build="average", height=1.05, hair={"style": "short", "color": "#3b2a20"}, facial_hair="stubble", top={"type": "shirt", "color": "#4fa3e0"},
               bottom={"type": "pants", "color": "#38406b"}, shoes={"type": "shoes", "color": "#2c3358"}, parts=DROPS if wet else [])
    return who("husband", c, x, "am_michael", 1.1, "#4fa3e0", "Husband")


def rain(x, big=False, cid="cloud"):
    return who(cid, BIG if big else SMALL, x, name="Cloud")


ROOM = {"set": "office", "mood": "day"}
HOME = {"set": "living", "mood": "indoor_warm"}
L, R = -0.8, 0.8
SCENES = [
    {"set": "street", "mood": "day", "music": "sneaky", "hook_title": "Lies make it RAIN here", "cast": [bragger(-0.62), friend(0.72), rain(-0.62)], "beats": [
        b(N, "In this town, if you *lie*, it *rains* on you.", show="bragger", action="talk", face="smug", cam="wide", react="bored"),
    ]},
    {**HOME, "music": "sneaky", "cast": [wife(L), husband(R)], "beats": [
        b("wife", "Do you like my *haircut*?", action="clap", face="laugh", cam="two", react="scared"),
        b("husband", "I *love* it!", action="talk", face="worried", look="camera", cam="close"),
    ]},
    {**HOME, "music": "sneaky", "cast": [wife(L), husband(R, True), rain(R, True)], "beats": [
        b("wife", "*Wow*.", action="cross_arms", face="squint", cam="two", pause=0.3, react="embarrassed"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [boss(L), tim(R)], "beats": [
        b(N, "And today, Tim needs an *excuse*.", show="tim", face="scared", look="camera", cam="close"),
        b("boss", "Why are you *late*, Tim?", action="cross_arms", face="squint", cam="two", react="embarrassed"),
        b("tim", "There was *traffic*.", action="shrug", face="smug", cam="two", react="bored"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [boss(L), tim(R, True), rain(R)], "beats": [
        b("boss", "You live *upstairs*.", action="point", face="bored", cam="two", react="scared"),
    ]},
    {**ROOM, "music": "tense", "cast": [boss(L), tim(R, True), rain(R, True)], "beats": [
        b("tim", "My alarm didn't *ring*!", action="talk", face="worried", cam="two", react="squint"),
        b("boss", "It's getting *worse*, Tim.", action="point", face="smug", cam="over"),
        b("tim", "Okay! I was awake! I was on my *phone*! For two *hours*!", action="surprised", face="sob", cam="close", react="shock"),
    ]},
    {**ROOM, "music": "chill", "cast": [boss(L), tim(R, True)], "beats": [
        b("tim", "Oh. It *stopped*.", action="think", face="happy", cam="two", react="happy"),
        b("boss", "See? Honesty. Because here, we're a *family*.", action="clap", face="laugh", look="camera", cam="close"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [boss(L, True), tim(R), rain(L)], "beats": [
        b("tim", "Ma'am? You're *wet*.", action="point", face="squint", cam="two", react="embarrassed"),
        b("boss", "That's just the *pipes*.", action="shrug", face="worried", cam="two", react="bored"),
    ]},
    {**ROOM, "music": "tense", "cast": [boss(L, True), tim(R), rain(L, True)], "beats": [
        b("tim", "So, am I getting that *raise*?", action="cross_arms", face="smug", cam="two", react="scared"),
        b("boss", "*Definitely*. Next quarter.", action="nod", face="scared", look="camera", cam="two", pause=0.25, react="shock"),
        b("tim", "And the *layoffs*?", face="worried", action="talk", cam="close"),
        b("boss", "What *layoffs*?", face="laugh", look="camera", cam="two", pause=0.3, react="scared"),
    ]},
    {**ROOM, "music": "tense", "cast": [boss(L, True), tim(R, True), rain(L, True), rain(R, True, "cloud2")], "beats": [
        b("tim", "Well. I *love* working here.", face="sob", look="camera", cam="two", pause=0.3, react="sob"),
    ]},
]


def rain_sound(dur, heavy):
    n = np.random.default_rng(5).normal(0, 1, int(dur * SR))
    k = 5 if heavy else 3
    w = np.convolve(n, np.ones(k) / k, "same") - np.convolve(n, np.ones(60) / 60, "same")
    fade = min(len(w) // 3, SR // 8)
    w[:fade] *= np.linspace(0, 1, fade)
    w[-fade:] *= np.linspace(1, 0, fade)
    return (w / np.max(np.abs(w))).astype(np.float32)


def thunder(dur=1.7):
    n = np.random.default_rng(9).normal(0, 1, int(dur * SR))
    w = np.convolve(n, np.ones(180) / 180, "same")
    t = np.arange(len(w)) / SR
    w = w * (np.exp(-t * 2.4) + 0.5 * np.exp(-((t - 0.45) ** 2) / 0.03))
    return (w / np.max(np.abs(w))).astype(np.float32)


def sfx(m):
    """rain and thunder are noise: they fill the gaps and go far down under every line (his note, 2026-12-24)"""
    ends = [*(m.cut(i) for i in range(2, len(SCENES) + 1)), m.end(len(SCENES), 1) + 0.6]
    for scene, level in ((1, 0.1), (3, 0.2), (5, 0.1), (6, 0.18), (8, 0.1), (9, 0.18), (10, 0.2)):
        m.put(rain_sound(ends[scene - 1] - m.cut(scene), level > 0.15), m.cut(scene), level, under=0.1)
    for scene in (3, 5, 6, 9, 10):
        m.put(thunder(), m.cut(scene) - 0.05, 0.4, under=0.12)
    m.put(thunder(), m.end(9, 4) + 0.02, 0.4, under=0.12)
    m.put(ding(), m.at(7, 1) - 0.2, 0.14)


GEMINI = {"voices": {N: "Charon", "wife": "Aoede", "husband": "Fenrir", "tim": "Puck", "boss": "Kore"}, "calm": {(9, 4), (10, 1)}, "lines": {
    (1, 1): ("a dry local explaining normal weather, matter of fact, quick", None),
    (2, 1): ("excited and proud, fishing for a compliment", None),
    (2, 2): ("terrible liar, far too bright, voice too high", "I LOVE it!"),
    (3, 1): ("flat, deeply offended, slow", None),
    (4, 1): ("dry storyteller, amused, a little sorry for him", None),
    (4, 2): ("cold boss, slow, suspicious", None),
    (4, 3): ("bad liar, much too casual", "Uh. There was traffic."),
    (5, 1): ("flat, deadpan, unimpressed", None),
    (6, 1): ("bad liar getting desperate, higher and faster", None),
    (6, 2): ("amused, enjoying it", None),
    (6, 3): ("breaking down, confessing everything in a panic, shouting", "<shout> Okay! I was awake! I was on my PHONE! For two HOURS!"),
    (7, 1): ("amazed, relieved, quiet", "<gasp> Oh. It stopped."),
    (7, 2): ("fake warm corporate speech, too sweet", None),
    (8, 1): ("slowly noticing, suspicious", None),
    (8, 2): ("caught, trying to stay calm", "<chuckle> That's just the pipes."),
    (9, 1): ("smug, he has her now", None),
    (9, 2): ("bad liar, very bright and very fast", None),
    (9, 3): ("suddenly worried, quiet", None),
    (9, 4): ("frozen fake smile, far too cheerful", "<laugh> What layoffs?"),
    (10, 1): ("dead inside, flat, defeated", "<sigh> Well. I love working here."),
}}
REEL = {"name": "town_rain", "gemini": GEMINI, "narrator": {"voice": "am_onyx", "speed": 1.14}, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
