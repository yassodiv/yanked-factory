"""Parent-Teacher Night: Toby is a black hole with a school bag. His teacher complains, his mom is proud, the room disappears.
Dad's tie floats around Toby from the first frame; Mom's car key hangs on her bag (scene 1), is gone (2), floats in sight (3)."""
from kit import P, b, main, np, person, poly, seg, SR, thing, thud, tone, wag, who

DARK, RED = "#120b26", "#e5273b"


# ---- what floats around him: each at its own centre
def bob(i, r=8):
    return {"kind": "bob", "range": r, "speed": 0.5 + 0.07 * (i % 4), "phase": (i * 0.23) % 1}


def tie(x, y, i=0):
    return [poly("tieK", [(x - 0.07, y + 0.24), (x + 0.07, y + 0.24), (x + 0.05, y + 0.13), (x - 0.05, y + 0.13)], "#ffd23f", 30, joint=bob(i)),
            poly("tie", [(x - 0.05, y + 0.13), (x + 0.05, y + 0.13), (x + 0.11, y - 0.16), (x, y - 0.27), (x - 0.11, y - 0.16)], "#ffd23f", 30.1, joint=bob(i), detail=[{"type": "stripes", "n": 3, "dir": "h", "color": "#3a6fd8"}])]


def wheel(x, y, i=1):
    return [P("wh", "ellipse", x, y, 0.44, 0.44, "#ff8fb3", 28, joint=bob(i)), P("whI", "ellipse", x, y, 0.3, 0.3, DARK, 28.1, joint=bob(i), shade=False), P("whS", "capsule", x, y, 0.34, 0.035, "#ff8fb3", 28.2, joint=bob(i), rot=35, shade=False), P("whT", "capsule", x, y, 0.34, 0.035, "#ff8fb3", 28.3, joint=bob(i), rot=-55, shade=False)]


def hamster(x, y, i=2):
    return [P("hE", "ellipse", x - 0.1, y + 0.11, 0.09, 0.09, "#e0913a", 31, joint=bob(i)), P("hB", "ellipse", x, y, 0.34, 0.24, "#ffb35c", 31.1, joint=bob(i)), P("hT", "ellipse", x + 0.04, y - 0.04, 0.17, 0.12, "#fff0d8", 31.2, joint=bob(i), shade=False), P("hZ", "capsule", x - 0.1, y + 0.02, 0.07, 0.018, "dark", 31.3, joint=bob(i), shade=False)]


def apple(x, y, i=3):
    return [P("ap", "ellipse", x, y, 0.24, 0.24, RED, 29, joint=bob(i)), P("apS", "capsule", x + 0.02, y + 0.14, 0.03, 0.1, "#6b3418", 29.1, rot=-15, joint=bob(i), shade=False), P("apL", "ellipse", x + 0.08, y + 0.15, 0.11, 0.06, "#35b85a", 29.2, rot=25, joint=bob(i), shade=False)]


def whistle(x, y, i=4):
    return [P("wsM", "rrect", x - 0.12, y + 0.05, 0.2, 0.1, "#c8cede", 27, r=0.2, joint=bob(i)), P("wsB", "ellipse", x + 0.05, y, 0.22, 0.22, "#c8cede", 27.1, joint=bob(i)), P("wsH", "ellipse", x + 0.05, y, 0.08, 0.08, "dark", 27.2, joint=bob(i), shade=False)]


def key(x, y, i=5, k=1.0, **a):
    q = {"joint": bob(i, 10)} if not a else a
    return [P("kyR", "ellipse", x, y + 0.13 * k, 0.2 * k, 0.2 * k, "#ffd23f", 33, **q), P("kyH", "ellipse", x, y + 0.14 * k, 0.08 * k, 0.08 * k, DARK if not a else "#ffffff", 33.1, shade=False, **q), P("kyS", "rrect", x, y - 0.08 * k, 0.07 * k, 0.28 * k, "#ffd23f", 32.9, r=0.2, **q), P("kyT", "rrect", x + 0.06 * k, y - 0.17 * k, 0.09 * k, 0.06 * k, "#ffd23f", 32.8, r=0.1, **q)]


def clock(x, y, i=6):
    return [P("ck", "ellipse", x, y, 0.3, 0.3, "#ffffff", 26, joint=bob(i)), P("ckA", "capsule", x, y + 0.05, 0.025, 0.11, "dark", 26.1, joint=bob(i), shade=False), P("ckB", "capsule", x + 0.04, y, 0.09, 0.025, "dark", 26.2, joint=bob(i), shade=False)]


def scarf(x, y, i=7):
    return [P("scA", "capsule", x, y, 0.5, 0.12, RED, 25, rot=16, joint=bob(i)), P("scB", "capsule", x + 0.2, y - 0.1, 0.12, 0.3, RED, 24.9, rot=-14, joint=bob(i))]


def toby(h, floats, teacher=False):
    """a round black hole; h = height with the cap. floats sit on his disc. teacher = her face looks out of him (and speaks)"""
    d = h - 0.42
    y, r = 0.1 + d / 2, d / 2
    parts = [P("bagL", "rrect", -r * 0.86, y - r * 0.15, r * 0.5, r * 1.0, "#3a8de0", 0, r=0.3), P("bagR", "rrect", r * 0.86, y - r * 0.15, r * 0.5, r * 1.0, "#3a8de0", 0, r=0.3),
             P("glow", "ellipse", 0, y, d * 1.06, d * 1.06, "#8b5ff0", 1, shade=False), P("ringA", "ellipse", 0, y, d * 0.98, d * 0.93, "#ff8ae0", 2, rot=25, shade=False, joint={"kind": "spin", "range": 180, "speed": 0.12}),
             P("ringB", "ellipse", 0, y, d * 0.95, d * 0.87, "#5a35c8", 3, rot=-20, shade=False, joint={"kind": "spin", "range": 180, "speed": 0.18}), P("hole", "ellipse", 0, y, d * 0.86, d * 0.86, DARK, 4, shade=False),
             P("strL", "capsule", -r * 0.6, y - r * 0.12, 0.1, r * 1.15, "#3a8de0", 6, rot=-9), P("strR", "capsule", r * 0.6, y - r * 0.12, 0.1, r * 1.15, "#3a8de0", 6, rot=9),
             P("capD", "arc", 0, y + r * 0.98, r * 1.1, 0.36, RED, 20), P("capP", "capsule", -r * 0.42, y + r * 0.88, r * 0.95, 0.11, "#b81c2e", 21, rot=5), P("capN", "ellipse", 0, y + r * 0.98 + 0.18, 0.1, 0.07, "#ffd23f", 21)]
    if teacher:
        ey = y + r * 0.42
        parts += [P(f"eye{s}", "ellipse", s * r * 0.27, ey, r * 0.42, r * 0.46, "#ffffff", 7, shade=False) for s in (-1, 1)] + [P(f"pup{s}", "ellipse", s * r * 0.24, ey - 0.02, r * 0.23, r * 0.27, "dark", 8, shade=False) for s in (-1, 1)] + [P(f"gl{s}", "ellipse", s * r * 0.24 + 0.05, ey + 0.06, 0.09, 0.09, "#ffffff", 9, shade=False) for s in (-1, 1)]
        fy = y - r * 0.32
        parts += [P("hairT", "ellipse", 0, fy + 0.13, 0.66, 0.6, "#8a4a22", 10), P("hairN", "ellipse", 0, fy + 0.46, 0.26, 0.22, "#8a4a22", 9.5), P("face", "ellipse", 0, fy, 0.58, 0.54, "#fcf9f4", 11)]
        face = {"part": "face", "x": 0, "y": 0, "scale": 0.78, "style": "human", "mouth": True}
    else:
        parts.append(P("nose", "ellipse", 0, y + r * 0.16, 0.05, 0.04, DARK, 8, shade=False))  # the face is painted over its own part: above the eye whites
        face = {"part": "nose", "x": 0, "y": 0, "scale": round(1.25 * d, 3), "style": "human", "mouth": True, "whites": "#ffffff"}
    parts += floats
    return thing("Toby", round(d * 1.3, 3), h, "front", DARK, "#8b5ff0", RED, parts, face=face, rig={"type": "creature", "bob": 1.6, "idle": 1}, eyes="#ffffff")


# ---- the classroom
def room(state):
    """1 everything, 2 no desk, 3 bare"""
    parts = [P("wall", "rrect", 0, 1.75, 6.4, 3.5, "#ffd98f", 0, r=0.02, shade=False), P("skirt", "rrect", 0, 0.12, 6.4, 0.24, "#c9824a", 1, r=0.02)]
    if state < 3:
        parts += [P("board", "rrect", -0.1, 2.42, 2.7, 1.3, "#2f7a55", 3, r=0.03), P("rim", "rrect", -0.1, 1.74, 2.8, 0.1, "#a8612c", 4, r=0.2), P("chalk", "rrect", 0.5, 1.82, 0.2, 0.05, "#ffffff", 5, shade=False),
                  *[P(f"L{i}", "rrect", -0.95 + i * 0.44, 2.62, 0.3, 0.38, "#2f7a55", 5, shade=False, detail=[seg(*s, "#ffffff") for s in L]) for i, L in enumerate([
                      [(-.4, -.5, 0, .5), (0, .5, .4, -.5), (-.2, -.1, .2, -.1)], [(-.35, .5, -.35, -.5), (-.35, .46, .3, .3), (.3, .3, -.35, .02), (-.35, 0, .35, -.22), (.35, -.22, -.35, -.46)], [(.38, .42, -.2, .4), (-.2, .4, -.38, 0), (-.38, 0, -.2, -.4), (-.2, -.4, .38, -.42)]])],
                  P("clockO", "ellipse", 1.75, 2.75, 0.52, 0.52, "#ffffff", 5), P("clockA", "capsule", 1.75, 2.84, 0.035, 0.18, "dark", 6, shade=False), P("clockB", "capsule", 1.82, 2.75, 0.15, 0.035, "dark", 6, shade=False)]
        for i, (x, y, c) in enumerate([(-1.85, 2.75, "#7fdcff"), (-1.9, 2.05, "#ffb3cf"), (1.78, 2.0, "#c9f0b0")]):
            parts += [P(f"pic{i}", "rrect", x, y, 0.5, 0.42, "#ffffff", 5, rot=(-5, 4, 6)[i], r=0.03), P(f"art{i}", "ellipse", x, y, 0.26, 0.22, c, 6, shade=False), P(f"smile{i}", "capsule", x, y - 0.02, 0.1, 0.025, "dark", 7, shade=False)]
    else:
        parts += [P("ghost", "rrect", -0.1, 2.42, 2.7, 1.3, "#ffe7b8", 2, r=0.02, shade=False), P("ghostC", "ellipse", 1.75, 2.75, 0.52, 0.52, "#ffe7b8", 2, shade=False)] + [P(f"nail{i}", "ellipse", x, y, 0.06, 0.06, "#8b6a3a", 3, shade=False) for i, (x, y) in enumerate([(-1.35, 3.0), (1.15, 3.0), (1.75, 2.95), (-1.85, 2.9)])]
    if state == 1:
        parts += [P("desk", "rrect", -2.0, 0.78, 1.5, 0.14, "#c9824a", 8, r=0.2), P("deskB", "rrect", -2.0, 0.42, 1.3, 0.62, "#a8612c", 7, r=0.04), *[{**p, "joint": None} for p in apple(-1.75, 0.97)]]
    elif state == 2:
        parts += [P("mark", "rrect", -2.0, 0.5, 1.4, 0.72, "#ffe7b8", 2, r=0.02, shade=False)]
    for p in parts:
        if p.get("joint", 1) is None:
            del p["joint"]
    return thing("Classroom", 6.4, 3.5, "front", "#ffd98f", "#c9824a", "#2f7a55", parts, rig={"type": "none", "bob": 0, "idle": 0})


# ---- people
def bell(x, windy=False):
    parts = [P("scarfN", "capsule", 0, 0.0, 0.5, 0.15, RED, 6, anchor="torso")]
    parts += [P("scarfE", "capsule", 0.36, 0.0, 0.5, 0.13, RED, 5, anchor="torso", rot=8)] if windy else [P("scarfE", "capsule", 0.13, -0.2, 0.14, 0.42, RED, 5, anchor="torso", rot=5)]
    c = person("round", build="slim", height=1.02, hair={"style": "bun", "color": "#8a4a22"}, glasses="round", top={"type": "sweater", "color": "#2f9e8f", "color2": "#ffe7b8"}, bottom={"type": "skirt", "color": "#4a4f7c"}, shoes={"type": "shoes", "color": "#5a4030"}, acc_color=RED, parts=parts)
    return who("bell", c, x, "af_bella", 1.1, "#2f9e8f", "Ms. Bell")


def mom(x, keys=False):
    bag = [P("strap", "rrect", 0.0, -0.06, 0.2, 0.2, "#7a2f1c", 1, anchor="handR", r=0.4), P("bag", "rrect", 0.0, -0.3, 0.42, 0.32, "#b8452e", 2, anchor="handR", r=0.15), P("clasp", "ellipse", 0.0, -0.24, 0.08, 0.08, "#ffd23f", 3, anchor="handR", shade=False)]
    if keys:
        bag += key(-0.14, -0.36, k=1.25, anchor="handR")
    c = person("squircle", build="average", height=1.02, hair={"style": "long", "color": "#e0a02e"}, top={"type": "jacket", "color": "#f06fa0"}, bottom={"type": "pants", "color": "#38406b"}, shoes={"type": "sneakers", "color": "#ffffff"}, acc_color="#ffffff", extras=["earrings"], parts=bag)
    return who("mom", c, x, "af_nova", 1.08, "#f06fa0", "Mom")


def kid(x, state):
    h = (1.45, 1.8, 2.05)[state - 1]
    d = h - 0.42
    y, r = 0.1 + d / 2, d / 2
    f = [lambda: wheel(-r * 1.05, y + r * 0.5) + hamster(r * 0.72, y - r * 0.62) + tie(r * 1.1, y + r * 0.45),
         lambda: wheel(r * 0.95, y - r * 0.65) + tie(-r * 1.08, y + r * 0.4) + apple(r * 1.05, y + r * 0.45) + whistle(-r * 0.75, y - r * 0.68),
         lambda: tie(r * 0.98, y + r * 0.42) + key(-r * 0.52, y - r * 0.42, k=1.5) + clock(-r * 0.98, y + r * 0.3) + whistle(r * 0.72, y - r * 0.7) + apple(0, y - r * 0.82)][state - 1]()
    return who("toby", toby(h, f), x, name="Toby", color="#8b5ff0")


def full(x):
    """scene 4: the teacher speaks from inside him"""
    h = 2.45
    d = h - 0.42
    y, r = 0.1 + d / 2, d / 2
    return who("bell", toby(h, tie(-r * 0.95, y + r * 0.35) + key(r * 0.92, y + r * 0.35, k=1.5) + scarf(-r * 0.6, y - r * 0.72) + whistle(r * 0.66, y - r * 0.66), True), x, "af_bella", 1.1, "#2f9e8f", "Ms. Bell")


def school(state):
    return {"set": "office", "mood": "day", "hero": {"id": "room", "char": room(state), "x": 0, "z": -1.35, "h": 3.6}}


B, T, M = -1.2, 0.0, 1.2
SCENES = [
    {**school(1), "music": "sneaky", "hook_title": "Her son eats EVERYTHING", "cast": [bell(B), kid(T, 1), mom(M, True)], "beats": [
        b("bell", "Your son ate the class *hamster*.", action="point", face="angry", cam="wide", react="embarrassed"),
        b("mom", "He gets that from his *father*.", action="talk", face="laugh", cam="two", react="embarrassed"),
        b("bell", "He also ate the *cage*.", action="cross_arms", face="squint", cam="close"),
        b("mom", "At least he finished his *plate*.", action="clap", face="happy", cam="wide", pause=0.75, react="happy"),
    ]},
    {**school(2), "music": "sneaky", "cast": [bell(-1.26), kid(T, 2), mom(1.26)], "beats": [
        b("bell", "Where is my *desk*?", action="surprised", face="shock", look="around", cam="wide", react="embarrassed"),
        b("mom", "Toby! What do we *say*?", action="point", face="squint", cam="two", react="scared"),
        b("toby", "", face="shock", look="camera", cam="close", pause=1.45),
        b("bell", "That was not a *sorry*.", face="bored", look="camera", cam="close"),
        b("mom", "He's *shy*. Give him a *hug*.", action="talk", face="happy", cam="two", react="scared"),
        b("bell", "Nobody hugs Toby! It's a *rule*!", action="angry", face="scared", cam="close"),
        b("mom", "Since *when*?", action="cross_arms", face="squint", cam="two", react="embarrassed"),
        b("bell", "Since the *gym* teacher.", face="scared", look="camera", cam="face", pause=0.75),
    ]},
    {**school(3), "music": "tense", "cast": [bell(-1.36), kid(T, 3), mom(1.36)], "beats": [
        b("bell", "I need to talk to his *father*.", action="sad", face="scared", cam="wide", react="neutral"),
        b("mom", "Go ahead. He's in *there*.", action="talk", face="neutral", cam="wide", pause=0.65, react="shock"),
        b("bell", "Take Toby *home*! *Now*!", action="point", face="rage", cam="close"),
        b("mom", "I can't find my car *keys*.", action="think", face="confused", cam="wide", react="embarrassed", also=[{"who": "bell", "face": "rage"}]),
        b("bell", "Then *walk*!", action="angry", face="rage", cam="face"),
        b("mom", "Fine. Toby, *hug* your teacher goodbye.", action="cross_arms", face="angry", cam="wide", pause=0.35, react="scared"),
    ]},
    {**school(3), "music": "chill", "cast": [full(-0.35), mom(1.2)], "beats": [
        b("mom", "", face="neutral", look="other", cam="wide", pause=0.85, react="embarrassed"),
        b("bell", "Mrs. Moss? Your *husband* says hi.", face="confused", cam="close", react="bored"),
        b("mom", "Ask him if he has my *keys*.", action="cross_arms", face="tired", cam="wide", pause=1.0, react="squint"),
    ]},
]


# ---- sounds
def gulp(k=1.0):
    t = np.arange(int(0.42 * k * SR)) / SR
    f = 95 + 150 * np.exp(-((t / k - 0.1) / 0.05) ** 2) + 90 * np.exp(-((t / k - 0.28) / 0.05) ** 2)
    w = np.sin(2 * np.pi * np.cumsum(f / k) / SR) * (np.exp(-((t / k - 0.1) / 0.06) ** 2) + 0.9 * np.exp(-((t / k - 0.28) / 0.07) ** 2))
    return (w / np.max(np.abs(w))).astype(np.float32)


def burp(dur=0.85):
    t = np.arange(int(dur * SR)) / SR
    f = 58 + 26 * np.sin(np.pi * t / dur) + 5 * np.random.default_rng(8).normal(0, 1, len(t)).cumsum() / np.sqrt(np.arange(1, len(t) + 1))
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.tanh(2.2 * sum(np.sin(ph * k) / k ** 0.8 for k in range(1, 12))) * (0.7 + 0.3 * np.sin(2 * np.pi * 27 * t)) * np.sin(np.pi * t / dur) ** 0.4
    return (w / np.max(np.abs(w))).astype(np.float32)


def far_whistle(dur=0.45):
    """the gym teacher is still in there"""
    t = np.arange(int(dur * SR)) / SR
    w = np.sin(2 * np.pi * np.cumsum(2100 + 130 * np.sign(np.sin(2 * np.pi * 26 * t))) / SR) * np.sin(np.pi * t / dur) ** 0.5
    e = np.zeros(int(0.8 * SR))
    for d, g in ((0, 1), (0.12, 0.45), (0.24, 0.2)):
        a = int(d * SR)
        n = min(len(w), len(e) - a)
        e[a:a + n] += w[:n] * g
    return (e / np.max(np.abs(e))).astype(np.float32)


def jingle():
    out = np.zeros(int(0.7 * SR), np.float32)
    for i, f in enumerate((3100, 3900, 3400, 4300)):
        w = tone([(f, 1), (f * 1.51, 0.5)], 0.3, 14)
        a = int(i * 0.09 * SR)
        out[a:a + len(w)] += w[:len(out) - a]
    return out / np.max(np.abs(out))


def sfx(m):
    m.put(gulp(1.2), m.end(1, 4) + 0.14, 0.7)
    m.put(burp(), m.at(2, 3) + 0.08, 0.6)
    m.put(far_whistle(), m.end(2, 8) + 0.06, 0.16)
    m.put(thud(), m.end(3, 2) + 0.15, 0.35)
    m.put(gulp(1.6), m.cut(4) - 0.12, 0.85)
    m.put(jingle(), m.end(4, 3) + 0.12, 0.2)


GEMINI = {"voices": {"bell": "Gacrux", "mom": "Aoede"}, "calm": {(2, 8), (4, 2)}, "lines": {
    (1, 1): ("furious teacher keeping it under control", None),
    (1, 2): ("proud mother, fond little laugh", "<chuckle> He gets that from his father."),
    (1, 3): ("flat, slow, not amused", None),
    (1, 4): ("sweet, very proud of him", None),
    (2, 1): ("frozen, quiet shock", "<gasp> Where is my DESK?"),
    (2, 2): ("sweet warning voice of a parent, singsong", None),
    (2, 4): ("deadpan, shaken", None),
    (2, 5): ("soft, tender", None),
    (2, 6): ("panic, too fast", "Nobody hugs Toby! It's a RULE!"),
    (2, 7): ("offended", None),
    (2, 8): ("quiet, haunted", None),
    (3, 1): ("begging, nearly crying", None),
    (3, 2): ("completely casual", None),
    (3, 3): ("shouting", "<shout> Take Toby HOME! NOW!"),
    (3, 4): ("mildly annoyed, searching a bag", None),
    (3, 5): ("full rage, screaming", "<shout> Then WALK!"),
    (3, 6): ("huffy, offended", None),
    (4, 2): ("confused, oddly polite, as if she just met him", "Mrs. Moss? Your husband says hi."),
    (4, 3): ("tired wife, not surprised at all", "<sigh> Ask him if he has my keys."),
}}
REEL = {"name": "toby_school", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
