"""In This Town #5: you only get older when somebody sings Happy Birthday to you. The rule first (scenes 1-2), then Linda, 29 for thirty years."""
from kit import N, P, b, ding, main, np, person, poly, seg, SR, thing, thud, wag, who

PINK, CREAM, WOOD = "#ff8fb8", "#fff4dc", "#a8612c"


# ---- drawings
def cake_parts(k, x=0.0, y=0.0, z=10, digit=None, **a):
    """a round cake, bottom middle at (x, y); digit 6 = one big candle in the shape of a 6, else one thin candle"""
    p = lambda i, s, px, py, w, h, c, dz, **q: P(i, s, round(x + px * k, 4), round(y + py * k, 4), round(w * k, 4), round(h * k, 4), c, z + dz, **a, **q)  # noqa: E731
    out = [p("plate", "ellipse", 0, 0.03, 0.92, 0.1, "#dfe6f5", 0), p("cake", "rrect", 0, 0.2, 0.74, 0.32, CREAM, 1, r=0.12), p("jam", "rrect", 0, 0.17, 0.74, 0.07, "#e5273b", 2, r=0.1, shade=False),
           p("icing", "rrect", 0, 0.34, 0.8, 0.12, PINK, 3, r=0.5)] + [p(f"dr{i}", "capsule", dx, 0.27, 0.08, dh, PINK, 2.5, shade=False) for i, (dx, dh) in enumerate([(-0.27, 0.18), (-0.06, 0.13), (0.14, 0.2), (0.3, 0.12)])]
    if digit:
        blue = "#3aa0ff"
        out += [p("sixTail", "capsule", -0.06, 0.78, 0.14, 0.52, blue, 4, rot=24), p("six", "ellipse", 0, 0.58, 0.42, 0.42, blue, 5), p("sixHole", "ellipse", 0, 0.58, 0.16, 0.16, "#ffffff", 6, shade=False)]
        fx, fy = 0.05, 1.12
    else:
        out += [p("candle", "rrect", 0, 0.5, 0.08, 0.26, "#3aa0ff", 4, r=0.2)]
        fx, fy = 0.0, 0.72
    out.append(p("flame", "ellipse", fx, fy, 0.11, 0.18, "#ffb12e", 7, shade=False))
    return out


def table_cake():
    parts = [P("legL", "rrect", -0.42, 0.26, 0.09, 0.52, WOOD, 1), P("legR", "rrect", 0.42, 0.26, 0.09, 0.52, WOOD, 1), P("top", "rrect", 0, 0.55, 1.15, 0.12, "#c9824a", 2, r=0.3), *cake_parts(1.0, 0, 0.6, 3, digit=6)]
    return thing("Cake", 1.25, 1.95, "front", CREAM, PINK, "#3aa0ff", parts, rig={"type": "none", "bob": 0, "idle": 0.4})


def party():
    """balloons and a banner on the wall of the living room"""
    parts = [P("wall", "rrect", 0, 1.75, 6.4, 3.5, "#bfe6f2", 0, r=0.02, shade=False), P("skirt", "rrect", 0, 0.12, 6.4, 0.24, "#ffffff", 1, r=0.02)]
    cols = ["#e5533d", "#ffc53d", "#35b88a", "#8b5fd6", "#ff8fb3", "#3aa0ff", "#ffc53d"]
    for i, c in enumerate(cols):
        x = -1.8 + i * 0.6
        y = 2.95 - 0.16 * (1 - ((i - 3) / 3) ** 2)
        parts.append(poly(f"flag{i}", [(x - 0.22, y), (x + 0.22, y), (x, y - 0.42)], c, 3, r=0.05, shade=False))
    for i, (x, y, c) in enumerate([(-1.55, 1.95, "#e5533d"), (-1.15, 2.2, "#ffc53d"), (1.35, 2.15, "#8b5fd6"), (1.72, 1.85, "#35b88a")]):
        parts += [P(f"str{i}", "capsule", x, y - 0.6, 0.025, 0.8, "#8b93b5", 1.5, shade=False), P(f"bal{i}", "ellipse", x, y, 0.46, 0.56, c, 2 + i / 10, joint={"kind": "bob", "range": 6, "speed": 0.5, "phase": i * 0.25})]
    return thing("Party", 6.4, 3.5, "front", "#bfe6f2", "#ffffff", "#ffc53d", parts, rig={"type": "none", "bob": 0, "idle": 0})


def office(poster=True):
    """Linda's office wall with the beach she looks at all day, or the pale patch it left"""
    parts = [P("wall", "rrect", 0, 1.75, 6.4, 3.5, "#8fb3c9", 0, r=0.02, shade=False), P("skirt", "rrect", 0, 0.12, 6.4, 0.24, "#5b7690", 1, r=0.02)]
    x, y, w, h = 0.32, 2.42, 1.7, 1.2
    if poster:
        parts += [P("frame", "rrect", x, y, w + 0.14, h + 0.14, "#ffffff", 2, r=0.03), P("sky", "rrect", x, y, w, h, "#7fdcff", 3, r=0.02, shade=False), P("sun", "ellipse", x + 0.5, y + 0.34, 0.3, 0.3, "#ffd23f", 4, shade=False),
                  P("sea", "rrect", x, y - 0.08, w, 0.32, "#1f9ad6", 5, r=0.02, shade=False), P("sand", "rrect", x, y - 0.42, w, 0.36, "#ffe09a", 6, r=0.02, shade=False),
                  P("trunk", "capsule", x - 0.52, y - 0.1, 0.09, 0.72, "#a8612c", 7, rot=-8), *[P(f"palm{i}", "ellipse", x - 0.5 + dx, y + 0.28 + dy, 0.42, 0.13, "#2fb55f", 8 + i / 10, rot=r) for i, (dx, dy, r) in enumerate([(-0.17, 0, 28), (0.17, 0, -28), (-0.1, 0.09, -20), (0.12, 0.09, 24)])],
                  P("seat", "capsule", x + 0.26, y - 0.36, 0.46, 0.08, "#e5273b", 9), P("back", "capsule", x + 0.47, y - 0.2, 0.08, 0.42, "#e5273b", 9, rot=-28), P("leg1", "capsule", x + 0.12, y - 0.45, 0.05, 0.18, "#ffffff", 8.5), P("leg2", "capsule", x + 0.42, y - 0.45, 0.05, 0.18, "#ffffff", 8.5)]
    else:
        parts += [P("patch", "rrect", x, y, w + 0.1, h + 0.1, "#b3cfe0", 2, r=0.02, shade=False), P("tapeL", "rrect", x - 0.82, y + 0.6, 0.2, 0.09, "#fff4b8", 3, rot=40, shade=False), P("tapeR", "rrect", x + 0.82, y + 0.6, 0.2, 0.09, "#fff4b8", 3, rot=-40, shade=False)]
    return thing("Office", 6.4, 3.5, "front", "#8fb3c9", "#5b7690", "#ffd23f", parts, rig={"type": "none", "bob": 0, "idle": 0})


def paper(h):
    """the work that waits for Linda: h metres of it"""
    n = max(4, round(h / 0.13))
    parts = [P(f"s{i}", "rrect", 0.05 * ((i * 7) % 5 - 2) / 2, 0.07 + i * h / n, 0.62, h / n + 0.035, "#ffffff" if i % 3 else "#fff0c2", 1 + i / 10, rot=((i * 5) % 7 - 3) * 0.7, r=0.08, shade=i % 2 == 0) for i in range(n)]
    parts.append(P("top", "rrect", 0.0, h + 0.05, 0.64, 0.06, "#e5533d", 20, r=0.1, rot=-2))
    return thing("Paper", 0.85, h + 0.12, "front", "#ffffff", "#fff0c2", "#e5533d", parts, rig={"type": "none", "bob": 0, "idle": 0.3})


def case():
    """her suitcase, with the rolled poster sticking out"""
    parts = [P("roll", "capsule", 0.12, 0.98, 0.16, 0.8, "#ffffff", 1, rot=-14), P("rollB", "capsule", 0.12, 0.98, 0.17, 0.12, "#7fdcff", 2, rot=-14, shade=False), P("handle", "rrect", -0.12, 0.86, 0.3, 0.2, "#7a2f1c", 0.5, r=0.3), P("case", "rrect", 0, 0.42, 0.86, 0.72, "#e5533d", 3, r=0.12),
             P("belt1", "rrect", -0.24, 0.42, 0.08, 0.72, "#ffd23f", 4, shade=False), P("belt2", "rrect", 0.24, 0.42, 0.08, 0.72, "#ffd23f", 4, shade=False), P("wh1", "ellipse", -0.28, 0.05, 0.12, 0.12, "#2c3358", 2), P("wh2", "ellipse", 0.28, 0.05, 0.12, 0.12, "#2c3358", 2)]
    return thing("Suitcase", 1.0, 1.42, "front", "#e5533d", "#ffd23f", "#7fdcff", parts, rig={"type": "none", "bob": 0, "idle": 0.4})


# ---- people
PROP = [P("capD", "arc", 0, 0.34, 0.76, 0.3, "#e5273b", 9, anchor="head"), P("capB", "capsule", 0, 0.2, 0.84, 0.08, "#ffd23f", 9.2, anchor="head"), P("pin", "capsule", 0, 0.54, 0.04, 0.14, "#2c3358", 9.3, anchor="head", shade=False),
        P("blL", "ellipse", -0.13, 0.62, 0.26, 0.09, "#3aa0ff", 9.4, anchor="head", rot=-6), P("blR", "ellipse", 0.13, 0.62, 0.26, 0.09, "#35b88a", 9.4, anchor="head", rot=-6)]
STRIPES = [P(f"st{i}", "rrect", 0, -0.12 - i * 0.14, 0.8, 0.06, "#e5273b", 1, anchor="torso", clip=True, shade=False) for i in range(3)]
BIRTHDAY = person("round", build="slim", height=1.04, hair={"style": "short", "color": "#c9ccda"}, facial_hair="beard", top={"type": "tshirt", "color": "#ffffff"}, bottom={"type": "shorts", "color": "#3a6fd8"}, shoes={"type": "sneakers", "color": "#ffd23f"}, parts=[*STRIPES, *PROP])


def hats():
    out = []
    for i, c in enumerate(["#e5273b", "#3aa0ff", "#ffc53d"]):
        y = 0.33 + i * 0.2
        out.append(poly(f"hat{i}", [(-0.17 + i * 0.02, y), (0.17 - i * 0.02, y), (0.02, y + 0.36)], c, 9 + i, anchor="head", r=0.1))
    return [*out, P("pom", "ellipse", 0.02, 1.09, 0.1, 0.1, "#ffffff", 13, anchor="head", shade=False)]


CANE = [P("cane", "capsule", 0.03, -0.24, 0.05, 0.66, "#8a5a2b", -1, anchor="handR"), P("caneH", "capsule", -0.02, 0.07, 0.17, 0.06, "#8a5a2b", -1, anchor="handR")]
TWIN = dict(build="slim", glasses="round", top={"type": "sweater", "color": "#2f9e8f", "color2": "#ffd23f"}, bottom={"type": "pants", "color": "#38406b"}, shoes={"type": "shoes", "color": "#5a4030"})
YOUNG = person("squircle", height=1.0, hair={"style": "short", "color": "#6b3418"}, **TWIN)
OLD = person("squircle", age="old", height=0.98, hair={"style": "bald", "color": "#e8e9f2"}, facial_hair="walrus", parts=[*hats(), *CANE], **TWIN)


def linda(x, age):
    """0 = 29, 1 = 45, 2 = 60, 3 = retired"""
    hair = ("#5a2f1a", "#7d6a66", "#b9bccb", "#f4f4fa")[age]
    parts = []
    if age == 1:
        parts = [P("grey", "capsule", 0.14, 0.27, 0.07, 0.2, "#c9ccda", 3, anchor="head", rot=-38, shade=False)]
    if age in (1, 2):
        parts += [P(f"wr{s}", "capsule", s * 0.26, -0.08, 0.07, 0.02, "#8f93ad", 4, anchor="face", rot=s * 20, shade=False) for s in (-1, 1)]
    if age == 2:
        parts += [P("cardL", "rrect", -0.19, -0.26, 0.19, 0.62, "#9a7bd0", 2, anchor="torso", clip=True, r=0.05), P("cardR", "rrect", 0.19, -0.26, 0.19, 0.62, "#9a7bd0", 2, anchor="torso", clip=True, r=0.05)]
    top = {"type": "shirt", "color": "#ff5d73", "color2": "#ffffff"}
    if age == 3:
        top = {"type": "shirt", "color": "#ffd23f", "color2": "#ffffff"}
        parts += [P(f"fl{i}", "ellipse", x0, y0, 0.12, 0.12, c, 2, anchor="torso", clip=True, shade=False) for i, (x0, y0, c) in enumerate([(-0.17, -0.14, "#e5273b"), (0.17, -0.22, "#1f9ad6"), (-0.08, -0.36, "#2fb55f"), (0.2, -0.44, "#e5273b")])]
        parts += [P("brim", "ellipse", 0, 0.24, 1.14, 0.24, "#f3d08a", 9, anchor="head"), P("crown", "arc", 0, 0.4, 0.66, 0.34, "#f3d08a", 10, anchor="head"), P("ribbon", "rrect", 0, 0.29, 0.66, 0.08, "#e5273b", 11, anchor="head", r=0.2, shade=False),
                  poly("slice", [(-0.13, -0.2), (0.15, -0.2), (0.15, -0.02), (-0.13, -0.06)], CREAM, 3, anchor="handR", r=0.05), poly("sliceI", [(-0.14, -0.06), (0.16, -0.02), (0.16, 0.05), (-0.14, 0.0)], PINK, 4, anchor="handR", r=0.1)]
    c = person("round", build="slim", height=1.0 if age < 3 else 0.97, hair={"style": "bun", "color": hair}, top=top, bottom={"type": "pants" if age < 3 else "shorts", "color": "#3a4a86" if age < 3 else "#1f9ad6"},
               shoes={"type": "shoes" if age < 3 else "sneakers", "color": "#2c3358" if age < 3 else "#ffffff"}, acc_color="#ffd23f", parts=parts, **({"glasses": "round"} if age in (1, 2) else {}), **({"age": "old"} if age == 3 else {}))
    voice = ("af_heart", "af_bella", "af_nicole", "af_nicole")[age]
    return who("linda", c, x, voice, 1.08, "#ff5d73", "Linda")


def omar(x, pile=False):
    if pile:  # Linda's work, up to his chin
        parts = [P(f"sh{i}", "rrect", 0.03 * ((i * 7) % 5 - 2) / 2, -0.62 + i * 0.075, 0.74, 0.085, "#ffffff" if i % 3 else "#fff0c2", 6 + i / 10, anchor="torso", rot=((i * 5) % 7 - 3) * 0.8, r=0.1, shade=i % 2 == 0) for i in range(9)]
        parts.append(P("red", "rrect", 0, 0.05, 0.74, 0.06, "#e5533d", 8, anchor="torso", rot=-2, r=0.1))
    else:
        parts = cake_parts(0.78, 0.0, -0.5, 5, anchor="torso")
    c = person("squircle", build="broad", height=1.05, hair={"style": "curly", "color": "#1f1a2b"}, facial_hair="stubble", top={"type": "shirt", "color": "#35b88a", "color2": "#ffffff"}, bottom={"type": "pants", "color": "#4a4f7c"}, shoes={"type": "sneakers", "color": "#ffffff"},
               extras=["bowtie"], acc_color="#ffd23f", parts=parts)
    return who("omar", c, x, "am_puck", 1.1, "#35b88a", "Omar")


def at_work(poster=True):
    return {"set": "office", "mood": "indoor_cool", "hero": {"id": "wall", "char": office(poster), "x": 0, "z": -1.35, "h": 3.6}}


def pile(h, x=-1.02):
    return who("pile", paper(h), x, name="Paper")


L, O = -0.2, 0.92
SCENES = [
    {"set": "living", "mood": "day", "music": "sneaky", "hero": {"id": "party", "char": party(), "x": 0, "z": -1.35, "h": 3.6}, "hook_title": "Don't let them SING to you", "cast": [who("boy", BIRTHDAY, -0.62, name="Boy"), who("cake", table_cake(), 0.66, name="Cake")], "beats": [
        b(N, "In this town, you only get *older* when someone sings *Happy Birthday*.", show="boy", action="surprised", face="shock", look="camera", cam="wide"),
    ]},
    {"set": "street", "mood": "day", "music": "sneaky", "cast": [who("young", YOUNG, -0.6, name="Twin"), who("old", OLD, 0.6, name="Twin")], "beats": [
        b(N, "These two are *twins*. One is *popular*.", show="young", action="idle", face="smug", look="camera", cam="wide", react="tired"),
    ]},
    {**at_work(), "music": "sneaky", "cast": [pile(0.72), linda(L, 0), omar(O)], "beats": [
        b(N, "And Linda has been twenty-nine for *thirty* years.", show="linda", action="idle", face="smug", look="camera", cam="wide", react="happy"),
        b("omar", "Linda! Guess whose *birthday* it is!", action="talk", face="laugh", cam="two", react="scared"),
        b("linda", "*Nobody's*. Put the cake *down*.", action="point", face="squint", cam="close", react="confused"),
        b("omar", "But I practiced the *song*!", action="sad", face="sad", cam="two", react="scared"),
        b("linda", "Omar, *no*! I have *yoga* at six!", action="angry", face="scared", cam="close"),
        b("omar", "Happy *birthday* to you!", action="talk", face="happy", look="camera", cam="wide", react="shock"),
    ]},
    {**at_work(), "music": "tense", "cast": [pile(1.15), linda(L, 1), omar(O)], "beats": [
        b("linda", "Ow! My *back*!", action="surprised", face="shock", cam="wide", react="happy", pause=0.1),
        b("omar", "That was just the *first* line!", action="talk", face="laugh", cam="two", react="rage"),
        b("linda", "Don't you *dare* do the second.", action="point", face="squint", cam="close", pause=0.3),
        b("omar", "*Happy* birthday to you!", action="wave", face="laugh", look="camera", cam="wide", react="shock"),
    ]},
    {**at_work(), "music": "sneaky", "cast": [pile(1.75), linda(L, 2), omar(O)], "beats": [
        b("linda", "Omar! How *old* do I look?", action="angry", face="rage", cam="wide", react="scared"),
        b("omar", "Sixty. *Ish*.", action="shrug", face="scared", look="away", cam="two", react="shock"),
        b("linda", "Sixty? So when can I *retire*?", action="think", face="squint", cam="close"),
        b("omar", "At sixty-*five*.", action="shrug", face="confused", cam="two", react="greedy"),
        b("linda", "Then *finish* the song.", action="cross_arms", face="greedy", look="camera", cam="push", pause=0.5),
    ]},
    {**at_work(False), "music": "chill", "cast": [who("case", case(), -1.05, name="Suitcase"), linda(L, 3), omar(O, True)], "beats": [
        b("linda", "", face="happy", look="camera", cam="wide", pause=0.7, react="tired"),
        b("omar", "Linda, wait! Now sing to *me*!", action="idle", face="sob", cam="wide", react="smug"),
        b("linda", "Not my *job*. I'm *retired*.", action="wave", face="smug", look="camera", cam="two", pause=0.9, react="sob"),
    ]},
]


# ---- sounds
def pop():
    """a cork and a puff: she jumps in age"""
    t = np.arange(int(0.42 * SR)) / SR
    w = np.sin(2 * np.pi * (180 + 520 * np.exp(-t * 45)) * t) * np.exp(-t * 26) + 0.35 * np.convolve(np.random.default_rng(5).normal(0, 1, len(t)), np.ones(9) / 9, "same") * np.exp(-t * 11)
    return (w / np.max(np.abs(w))).astype(np.float32)


def horn(dur=0.5):
    """a paper party horn that rolls out and gives up"""
    t = np.arange(int(dur * SR)) / SR
    f = 392 * (1 + 0.05 * np.sin(2 * np.pi * 31 * t)) * np.where(t > dur * 0.7, 1 - 0.7 * (t - dur * 0.7), 1)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.tanh(1.5 * sum(np.sin(ph * k) / k for k in range(1, 9))) * np.minimum(1, t / 0.015) * np.minimum(1, (dur - t) / 0.1)
    return (w / np.max(np.abs(w))).astype(np.float32)


def sfx(m):
    m.put(horn(), m.end(1, 1) + 0.02, 0.28)
    m.put(horn(0.34), m.end(2, 1) + 0.02, 0.22)
    for s in (4, 5, 6):
        m.put(pop(), m.cut(s) - 0.05, 0.7)
    m.put(ding(), m.at(5, 5) - 0.16, 0.14)
    m.put(horn(), m.cut(6) + 0.12, 0.28)
    m.put(thud(), m.end(6, 3) + 0.25, 0.4)


GEMINI = {"voices": {N: "Charon", "linda": "Kore", "omar": "Puck"}, "calm": {(5, 5), (6, 3)}, "lines": {
    (1, 1): ("a dry local explaining normal weather, matter of fact, quick", None),
    (2, 1): ("flat, like reading a sign, a small gap before the second sentence", None),
    (3, 1): ("dry storyteller, amused, a little impressed", None),
    (3, 2): ("huge friendly office energy, singsong", None),
    (3, 3): ("low, slow and careful, as if he holds a bomb", None),
    (3, 4): ("hurt like a small child", None),
    (3, 5): ("real panic, begging, fast", "Omar, NO! I have YOGA at six!"),
    (3, 6): ("singing the birthday song loudly, badly, very proud", "Happy BIRTHDAY to YOU!"),
    (4, 1): ("sharp sudden back pain, older and rougher voice", "<gasp> Ow! My BACK!"),
    (4, 2): ("happy to share good news", None),
    (4, 3): ("quiet deadly threat, older voice", None),
    (4, 4): ("singing the birthday song even louder, like a terrible opera singer", "HAPPY birthday to YOUUU!"),
    (5, 1): ("furious sixty year old woman", "OMAR! How OLD do I look?"),
    (5, 2): ("scared to answer, the second word is tiny", None),
    (5, 3): ("angry at first, then an idea arrives, slower", None),
    (5, 4): ("confused, simple answer", None),
    (5, 5): ("calm, greedy, older woman, savouring every word", None),
    (6, 2): ("desperate, out of breath behind a heavy pile", None),
    (6, 3): ("sweet old lady, slow, completely free", None),
}}
REEL = {"name": "town_linda", "gemini": GEMINI, "narrator": {"voice": "am_onyx", "speed": 1.14}, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
