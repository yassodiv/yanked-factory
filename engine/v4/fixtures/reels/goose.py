"""In This Town #4: if you owe money, a goose follows you. The town and its rule first (scenes 1-2), then Rob visits Sam."""
from kit import N, P, b, main, np, person, poly, seg, SR, thing, thud, wag, who

BROWN = "#6b3418"
DEBT = "#8d2f45"
# one moustache for Sam and for his goose: that is the joke, so it must be the same drawing
MOUSTACHE = [(0, 0.05), (0.13, 0.08), (0.24, 0.0), (0.33, 0.07), (0.26, -0.1), (0.12, -0.09), (0, -0.03), (-0.12, -0.09), (-0.26, -0.1), (-0.33, 0.07), (-0.24, 0.0), (-0.13, 0.08)]


def goose(name, h, moustache=False):
    """turned a little to the left, toward the person who owes. h = height in metres"""
    k = h / 1.5
    p = lambda i, s, x, y, w, hh, c, z, **q: P(i, s, round(x * k, 4), round(y * k, 4), round(w * k, 4), round(hh * k, 4), c, z, **q)  # noqa: E731
    pl = lambda i, pts, c, z, **q: poly(i, [(x * k, y * k) for x, y in pts], c, z, **q)  # noqa: E731
    parts = [
        p("legL", "capsule", 0.02, 0.13, 0.06, 0.26, "accent", 1), p("legR", "capsule", 0.26, 0.13, 0.06, 0.26, "accent", 1),
        p("footL", "ellipse", -0.03, 0.03, 0.22, 0.08, "accent", 1.2), p("footR", "ellipse", 0.21, 0.03, 0.22, 0.08, "accent", 1.2),
        pl("tail", [(0.42, 0.5), (0.72, 0.74), (0.56, 0.4)], "main", 2, r=0.2, joint=wag(8, 1.4), pivot="left"),
        p("neck", "capsule", -0.16, 0.82, 0.2, 0.92, "main", 3, rot=-4),
        p("body", "ellipse", 0.14, 0.45, 0.86, 0.56, "main", 4),
        p("wing", "ellipse", 0.24, 0.48, 0.5, 0.32, "second", 5, rot=12, pivot="left", joint=wag(5, 0.7)),
        p("head", "ellipse", -0.2, 1.24, 0.5, 0.44, "main", 6),
        pl("beakLow", [(-0.36, 1.1), (-0.04, 1.1), (-0.2, 0.98)], "#d9681c", 7, r=0.3),
        pl("beak", [(-0.4, 1.17), (-0.2, 1.23), (0.0, 1.17), (-0.05, 1.08), (-0.2, 1.05), (-0.36, 1.08)], "accent", 8, r=0.4),
    ]
    if moustache:
        parts.append(pl("moustache", [(-0.2 + x * 1.0, 1.17 + y * 1.0) for x, y in MOUSTACHE], BROWN, 9, r=0.4))
    return thing(name, 1.5 * k, h, "front", "#fffdf6", "#dfe4f2", "#ff9a2e", parts, face={"part": "head", "x": 0, "y": 0.17, "scale": 0.8, "style": "human", "mouth": False},
                 rig={"type": "creature", "bob": 1, "idle": 1.2})


def letters(word, x0, y, w, h, z):
    """a word made of lines (drawings have no text)"""
    L = {"B": [(-.4, .5, -.4, -.5), (-.4, .46, .3, .4), (.3, .4, .3, .1), (-.4, .04, .3, .04), (.38, 0, .38, -.4), (-.4, -.46, .38, -.42)], "A": [(-.42, -.5, 0, .5), (0, .5, .42, -.5), (-.22, -.12, .22, -.12)],
         "N": [(-.4, -.5, -.4, .5), (-.4, .5, .4, -.5), (.4, -.5, .4, .5)], "K": [(-.4, -.5, -.4, .5), (-.38, 0, .4, .5), (-.38, 0, .4, -.5)]}
    return [P(f"L{i}{c}", "rrect", x0 + i * w * 1.35, y, w, h, "#2c3358", z, r=0.02, shade=False, detail=[seg(*s, "#ffd23f") for s in L[c]]) for i, c in enumerate(word)]


def wall(shape=0, open_=False):
    """Sam's living room wall: a wide window, closed curtains with something behind them (shape 1-3 = how close), or open"""
    parts = [P("wall", "rrect", 0, 1.75, 6.4, 3.5, "#f0c987", 0, r=0.02, shade=False), P("skirt", "rrect", 0, 0.12, 6.4, 0.24, "#a8612c", 1, r=0.02)]
    if open_:
        y = 1.8
        parts += [P("sky", "rrect", 0, 2.0, 3.3, 2.5, "#8fd3ff", 1, r=0.03, shade=False),
                  P("neck", "rrect", 0, 1.05, 1.0, 0.8, "#fffdf6", 2, r=0.1), P("head", "ellipse", 0, y, 2.5, 2.05, "#fffdf6", 3),
                  *[P(f"eye{s}", "ellipse", s * 0.56, y + 0.3, 0.8, 0.84, "white", 4, shade=False) for s in (-1, 1)],
                  *[P(f"pup{s}", "ellipse", s * 0.5, y + 0.22, 0.24, 0.28, "dark", 5, shade=False) for s in (-1, 1)],
                  poly("brL", [(-1.02, y + 0.86), (-0.2, y + 0.56), (-0.2, y + 0.46), (-1.02, y + 0.7)], "#4a4f7c", 6, r=0.2, shade=False), poly("brR", [(1.02, y + 0.86), (0.2, y + 0.56), (0.2, y + 0.46), (1.02, y + 0.7)], "#4a4f7c", 6, r=0.2, shade=False),
                  poly("beakLow", [(-0.5, y - 0.45), (0.5, y - 0.45), (0, y - 0.95)], "#d9681c", 6, r=0.3), poly("beak", [(-0.72, y - 0.2), (0, y + 0.06), (0.72, y - 0.2), (0.5, y - 0.52), (0, y - 0.62), (-0.5, y - 0.52)], "#ff9a2e", 7, r=0.4),
                  P("hatTop", "rrect", 0, y + 1.12, 1.3, 0.56, "#2c3358", 8, r=0.12), P("brim", "capsule", 0, y + 0.84, 1.8, 0.14, "#2c3358", 9), *letters("BANK", -0.45, y + 1.13, 0.22, 0.36, 10)]
        cx, cw = 1.86, 0.62
    else:
        cx, cw = 0.84, 1.72
    parts += [P(f"cur{s}", "rrect", s * cx, 1.98, cw, 2.66, DEBT, 12, r=0.04, shade=False, detail=[{"type": "stripes", "n": 5 if not open_ else 2, "dir": "v", "color": "#a33a53"}]) for s in (-1, 1)]
    if shape:
        k, y = (0.62, 0.85, 1.12)[shape - 1], 0.72
        c = "#54182a"
        # one shape, no parts: it must read as a shadow
        pts = [(1.2, 0.35), (1.0, 0.0), (-0.3, 0.0), (-0.45, 0.35), (-0.45, 1.35), (-1.05, 1.55), (-0.6, 1.8), (-0.3, 2.02), (0.05, 1.85), (0.08, 1.4), (-0.02, 0.85), (0.8, 0.85)]
        parts.append(poly("shadow", [(px * k, y + py * k) for px, py in pts], c, 13, r=0.45, shade=False))
    parts.append(P("rod", "capsule", 0, 3.36, 4.3, 0.1, "#a8612c", 15))
    return thing("Window", 6.4, 3.5, "front", "#f0c987", DEBT, "#ffd23f", parts, rig={"type": "none", "bob": 0, "idle": 0})


OWER = person("round", build="slim", height=1.0, hair={"style": "short", "color": "#2f2a3f"}, top={"type": "shirt", "color": "#2fa36b"}, bottom={"type": "pants", "color": "#38406b"}, shoes={"type": "sneakers", "color": "#ffffff"})
RICH = person(build="slim", height=1.0, hair={"style": "bun", "color": "#b3322c"}, top={"type": "suit", "color": "#7a4fd0"}, bottom={"type": "pants", "color": "#2c3358"}, shoes={"type": "shoes", "color": "#2c3358"}, acc_color="#ffd23f")
SAM = person("squircle", build="broad", height=1.04, hair={"style": "short", "color": BROWN}, top={"type": "sweater", "color": "#3f8f8a", "color2": "#f4c95d"}, bottom={"type": "pants", "color": "#5a4030"},
             shoes={"type": "shoes", "color": "#fff0d8"}, parts=[poly("moustache", [(x * 0.82, y * 0.75 - 0.105) for x, y in MOUSTACHE], BROWN, 8, anchor="face", r=0.4)])
NOTE = [P("note", "rrect", 0.04, -0.08, 0.3, 0.16, "#7ed08a", 3, rot=-12, anchor="handR", r=0.1), P("noteC", "ellipse", 0.04, -0.08, 0.09, 0.09, "#2f8f56", 4, anchor="handR", shade=False)]
SACK = [P("sack", "rrect", 0.0, -0.24, 0.42, 0.5, "#d9a566", 2, anchor="handL", r=0.15), P("sackT", "rrect", 0.0, 0.0, 0.34, 0.07, "#a8612c", 3, anchor="handL", r=0.4),
        P("sg1", "ellipse", 0.04, -0.3, 0.22, 0.14, "#fffdf6", 4, anchor="handL"), P("sg2", "capsule", -0.05, -0.2, 0.06, 0.2, "#fffdf6", 4.2, anchor="handL"), P("sg3", "ellipse", -0.06, -0.12, 0.11, 0.09, "#fffdf6", 4.4, anchor="handL"),
        poly("sg4", [(-0.1, -0.1), (-0.18, -0.13), (-0.1, -0.15)], "#ff9a2e", 4.6, anchor="handL")]


def rob(x, stuff=()):
    c = person("round", build="slim", height=0.98, hair={"style": "curly", "color": "#c9772c"}, facial_hair="stubble", top={"type": "hoodie", "color": "#5b8fe0"}, bottom={"type": "pants", "color": "#4a4f7c"},
               shoes={"type": "sneakers", "color": "#ffffff"}, parts=[P("patch", "rrect", 0.1, -0.36, 0.14, 0.13, "#ffb52e", 2, rot=10, anchor="torso", clip=True, r=0.1), *stuff])
    return who("rob", c, x, "am_puck", 1.1, "#5b8fe0", "Rob")


def sam(x):
    return who("sam", SAM, x, "am_fenrir", 1.08, "#3f8f8a", "Sam")


def bird(x, h, moustache=True):
    return who("goose", goose("Goose", h, moustache), x, name="Goose")


def home(shape=0, open_=False):
    return {"set": "living", "mood": "indoor_warm", "hero": {"id": "window", "char": wall(shape, open_), "x": 0, "z": -1.35, "h": 3.6}}


SCENES = [
    {"set": "street", "mood": "day", "music": "sneaky", "hook_title": "Owe money? You get a GOOSE", "cast": [who("ower", OWER, -0.5, name="Man"), bird(0.62, 1.4, False)], "beats": [
        b(N, "In this town, if you *owe* money, a *goose* follows you.", show="ower", action="idle", face="scared", look="camera", cam="wide", react="squint"),
    ]},
    {"set": "office", "mood": "day", "music": "sneaky", "cast": [who("rich", RICH, -0.6, name="Woman"), bird(0.75, 2.35, False)], "beats": [
        b(N, "*Big* debt, *big* goose.", show="rich", action="idle", face="worried", look="camera", cam="wide", react="squint"),
    ]},
    {**home(1), "music": "sneaky", "cast": [sam(-1.15), bird(0.1, 1.32), rob(1.15)], "beats": [
        b(N, "And today, Rob visits *Sam*.", show="rob", action="wave", face="embarrassed", cam="wide"),
        b("sam", "Rob. Whose *goose* is that?", action="cross_arms", face="squint", cam="two", react="embarrassed"),
        b("rob", "Could be *anyone's*.", action="shrug", face="worried", look="away", cam="close", pause=0.2),
        b("sam", "It has my *moustache*.", face="bored", look="camera", cam="two", pause=0.25, react="embarrassed"),
        b("rob", "Okay. It's the *fifty* from March.", action="sad", face="sad", cam="two", react="squint"),
    ]},
    {**home(2), "music": "sneaky", "cast": [sam(-1.15), bird(0.1, 1.32), rob(1.15)], "beats": [
        b("sam", "So you came to pay me *back*?", action="clap", face="happy", cam="close", react="scared"),
        b("rob", "I came to borrow *twenty*.", action="talk", face="embarrassed", cam="two", react="shock"),
        b("sam", "Twenty *more*? For *what*?", action="angry", face="angry", cam="close"),
        b("rob", "Goose *food*.", face="embarrassed", look="camera", cam="close", pause=0.2),
        b("sam", "And my *fifty*?", action="think", face="worried", cam="two", react="sad", pause=0.25),
        b("rob", "*Also* goose food.", face="sad", look="camera", cam="face", pause=0.3),
        b("sam", "Fine! Take it and *go*!", action="point", face="rage", cam="two", react="scared"),
    ]},
    {**home(3), "music": "tense", "cast": [sam(-1.25), bird(0.0, 2.05), rob(1.2, [*NOTE, *SACK])], "beats": [
        b("rob", "Now I need *forty*.", face="tired", look="camera", cam="wide", react="shock"),
        b("sam", "Get that thing *out* of my house!", action="point", face="rage", cam="close", pause=1.0),
        b("rob", "That one wasn't *mine*.", face="scared", look="camera", cam="two", pause=0.1, react="scared"),
        b("sam", "Don't open the *curtain*.", face="scared", look="camera", cam="close", pause=0.2),
    ]},
    {**home(0, True), "music": "tense", "cast": [sam(-1.25), rob(1.2, SACK)], "beats": [
        b("rob", "", action="surprised", face="shock", look="camera", cam="wide", pause=0.95, react="shock"),
        b("rob", "Sam? Did you ever pay for this *house*?", action="point", face="shock", look="camera", cam="wide", pause=0.4, react="embarrassed"),
        b("sam", "Thirty more *years*.", face="sad", look="camera", cam="close", pause=0.4),
        b("sam", "Can I borrow some goose *food*?", action="talk", face="embarrassed", cam="wide", pause=0.9, react="squint"),
    ]},
]


def honk(f=300, dur=0.34, seed=2):
    """a goose: a buzzy reed that jumps up and falls, through a narrow 'nose' band"""
    t = np.arange(int(dur * SR)) / SR
    bend = 1 + 0.22 * np.minimum(1, t / (0.18 * dur)) - 0.2 * (t / dur) ** 2
    ph = 2 * np.pi * np.cumsum(f * bend * (1 + 0.02 * np.sin(2 * np.pi * 38 * t))) / SR
    amp = [np.exp(-((k * f - 1150 * (f / 300) ** 0.5) / (620 * (f / 300) ** 0.5)) ** 2) + 0.25 / k for k in range(1, 15)]
    w = sum(a * np.sin(ph * k) for k, a in enumerate(amp, 1)) + 0.12 * np.random.default_rng(seed).normal(0, 1, len(t))
    w = np.tanh(1.6 * w / np.max(np.abs(w))) * np.minimum(1, t / 0.012) * np.minimum(1, (dur - t) / (0.25 * dur))
    return (w / np.max(np.abs(w))).astype(np.float32)


def sfx(m):
    """every honk sits in a gap between lines"""
    m.put(honk(), m.end(1, 1) + 0.03, 0.4)
    m.put(honk(170, 0.55), m.end(2, 1) + 0.03, 0.45)
    m.put(honk(320, 0.2), m.at(3, 2) - 0.24, 0.25)
    m.put(honk(330, 0.22), m.end(4, 4) + 0.02, 0.3)
    m.put(thud(), m.cut(5), 0.5)
    m.put(honk(200, 0.24), m.end(5, 1) + 0.02, 0.35)
    m.put(honk(82, 1.0), m.end(5, 2) + 0.12, 0.7)
    m.put(thud(), m.end(5, 2) + 0.12, 0.5)
    m.put(thud(), m.cut(6), 0.6)
    m.put(honk(82, 0.8), m.cut(6) + 0.1, 0.6)
    m.put(honk(76, 1.1), m.end(6, 4) + 0.06, 0.75)


GEMINI = {"voices": {N: "Charon", "sam": "Fenrir", "rob": "Puck"}, "calm": {(3, 4), (4, 6), (6, 3)}, "lines": {
    (1, 1): ("a dry local explaining normal weather, matter of fact, quick", None),
    (2, 1): ("flat and short, like reading a sign", None),
    (3, 1): ("dry storyteller, amused, a little sorry for him", None),
    (3, 2): ("slow, suspicious", None),
    (3, 3): ("bad liar, far too casual", "Uh. Could be anyone's."),
    (3, 4): ("deadpan, flat, offended", None),
    (3, 5): ("giving up, small guilty voice", "<sigh> Okay. It's the fifty from March."),
    (4, 1): ("suddenly hopeful and happy", None),
    (4, 2): ("wincing, quick, hoping he does not notice", None),
    (4, 3): ("loud and offended", "Twenty MORE? For WHAT?"),
    (4, 4): ("tiny, ashamed", None),
    (4, 5): ("quiet, already afraid of the answer", None),
    (4, 6): ("even smaller, more ashamed", None),
    (4, 7): ("loses his patience, shouting", "<shout> FINE! Take it and GO!"),
    (5, 1): ("flat, tired, defeated", None),
    (5, 2): ("shouting, furious", "<shout> Get that thing OUT of my house!"),
    (5, 3): ("scared whisper", "<whispers> That one wasn't mine."),
    (5, 4): ("quiet, fast, through a frozen smile", None),
    (6, 2): ("slow, amazed, looking up at something enormous", None),
    (6, 3): ("dead inside, flat", "<sigh> Thirty more years."),
    (6, 4): ("small, polite, ashamed", None),
}}
REEL = {"name": "town_goose", "gemini": GEMINI, "narrator": {"voice": "am_onyx", "speed": 1.14}, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
