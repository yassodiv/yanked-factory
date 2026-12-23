"""In This Town #2: never smile back at the moon."""
from kit import N, P, b, ding, growl, main, person, poly, seg, thing, thud, who

ROOF = ["#8b3fd0", "#c2453a", "#2c7da0", "#d9762b"]


def houses():
    out = []
    for i, (x, w, h, wall) in enumerate([(-2.35, 0.95, 0.75, "#5c5f94"), (-1.35, 0.85, 0.55, "#6d5a8f"), (1.4, 0.85, 0.6, "#5c5f94"), (2.35, 0.95, 0.8, "#6d5a8f")]):
        out += [P(f"wall{i}", "rrect", x, h / 2, w, h, wall, 10 + i, r=0.05),
                poly(f"roof{i}", [(x - w * 0.62, h - 0.03), (x, h + 0.45), (x + w * 0.62, h - 0.03)], ROOF[i], 14 + i, r=0.12),
                P(f"win{i}", "rrect", x, h * 0.55, 0.2, 0.24, "#ffd76a", 18 + i, r=0.2, shade=False, detail=[seg(0, 0.5, 0, -0.5), seg(-0.5, 0, 0.5, 0)])]
    return out


def moon(mode, cap=False, town=True):
    """a huge moon over the roofs. mode: smile, grin (too wide), stare, sad"""
    y, r = 2.15, 1.72
    parts = [P("glow", "ellipse", 0, y, 2 * r + 0.24, 2 * r + 0.24, "#8f8a6a" if mode == "sad" else "#b8a85a", 0, shade=False),
             P("moon", "ellipse", 0, y, 2 * r, 2 * r, "main", 1),
             P("c1", "ellipse", -1.12, y + 0.72, 0.46, 0.4, "second", 2, shade=False),
             P("c2", "ellipse", 1.18, y - 0.62, 0.38, 0.34, "second", 2, shade=False),
             P("c3", "ellipse", 0.72, y + 1.24, 0.34, 0.26, "second", 2, shade=False),
             P("c4", "ellipse", -1.22, y - 0.5, 0.24, 0.2, "second", 2, shade=False)]
    big = {"smile": 0.62, "grin": 0.8, "stare": 0.86, "sad": 0.6}[mode]
    pup = {"smile": 0.26, "grin": 0.2, "stare": 0.14, "sad": 0.3}[mode]
    for k, s in (("L", -1), ("R", 1)):
        parts += [P("eye" + k, "ellipse", s * 0.56, y + 0.36, big, big * 1.08, "white", 3, shade=False),
                  P("pup" + k, "ellipse", s * 0.56 + (0.0 if mode != "sad" else 0.1), y + (0.3 if mode != "sad" else 0.2), pup, pup * 1.1, "dark", 4, shade=False)]
        if mode == "stare" and k == "L":  # her husband lives in there
            ex, ey = -0.56, y + 0.36
            parts[-1:] = [P("man", "ellipse", ex, ey - 0.02, 0.46, 0.5, "#fdf6ee", 4), P("hat", "arc", ex, ey + 0.21, 0.42, 0.2, "#7a5230", 5), P("brim", "capsule", ex, ey + 0.12, 0.56, 0.06, "#7a5230", 5.1),
                          P("me1", "ellipse", ex - 0.09, ey, 0.07, 0.09, "dark", 5.2, shade=False), P("me2", "ellipse", ex + 0.09, ey, 0.07, 0.09, "dark", 5.2, shade=False),
                          P("must", "capsule", ex, ey - 0.11, 0.2, 0.06, "#c9c4dc", 5.3)]
        if mode == "sad":
            parts.append(P("lid" + k, "arc", s * 0.56, y + 0.6, 0.72, 0.34, "second", 5, rot=s * 16))
    if mode in ("smile", "grin"):
        w, h, my = (1.5, 0.52, y - 0.62) if mode == "smile" else (2.35, 0.95, y - 0.66)
        top = [(-w / 2, my + h / 2), (-w * 0.25, my + h * 0.26), (0, my + h * 0.2), (w * 0.25, my + h * 0.26), (w / 2, my + h / 2)]
        parts.append(poly("mouth", [*top, (w * 0.36, my - h * 0.2), (w * 0.14, my - h / 2), (-w * 0.14, my - h / 2), (-w * 0.36, my - h * 0.2)], "#fffdf2", 6, r=0.45, shade=False,
                          detail=[seg(x, 0.5, x, -0.5) for x in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3)] + [seg(-0.5, 0.02, 0.5, 0.02)]))
    elif mode == "sad":
        parts.append(P("mouth", "arc", 0, y - 0.72, 0.6, 0.2, "#6b5a3a", 6, shade=False))
        parts.append(P("tear", "ellipse", 0.62, y - 0.18, 0.17, 0.26, "#6cc7ff", 6))
    else:
        parts.append(P("mouth", "capsule", 0, y - 0.66, 1.3, 0.05, "dark", 6, shade=False))
    if cap:
        parts += [P("cap", "arc", 0, y + 1.5, 1.9, 0.78, "#e5273b", 8), P("peak", "capsule", 0.55, y + 1.13, 1.7, 0.24, "#b3172a", 9, rot=4)]
    return thing("The Moon", 6.0, 4.0, "front", "#fff0a0", "#f0cc6a", "#e5273b", parts + (houses() if town else []), rig={"type": "creature", "bob": 0.4, "idle": 1},
                 face={"part": "eyeL", "x": 0, "y": 0, "scale": 1, "style": "none"} if mode == "stare" else None)


def moon_talks():
    """the moon as a speaking character: his cap, his customer service face"""
    y, r = 2.6, 1.2
    return thing("The Moon", 2.7, 4.0, "front", "#fff0a0", "#f0cc6a", "#e5273b", [
        P("glow", "ellipse", 0, y, 2 * r + 0.2, 2 * r + 0.2, "#b8a85a", 0, shade=False),
        P("moon", "ellipse", 0, y, 2 * r, 2 * r, "main", 1),
        P("c1", "ellipse", -0.86, y + 0.3, 0.3, 0.26, "second", 2, shade=False),
        P("c2", "ellipse", 0.86, y - 0.4, 0.26, 0.24, "second", 2, shade=False),
        P("cap", "arc", 0, y + 0.96, 1.5, 0.66, "accent", 8),
        P("peak", "capsule", 0.42, y + 0.66, 1.35, 0.2, "#b3172a", 9, rot=4),
    ], face={"part": "moon", "x": 0, "y": -0.04, "scale": 2.0, "style": "human", "mouth": True}, rig={"type": "creature", "bob": 1, "idle": 1})


MILO = person(build="slim", height=1.0, hair={"style": "short", "color": "#3a2a1a"}, headwear={"type": "cap", "color": "#e5273b"},
              top={"type": "jacket", "color": "#e5273b", "color2": "#ffd23f"}, bottom={"type": "pants", "color": "#2c3358"}, shoes={"type": "sneakers", "color": "#ffffff"}, acc_color="#ffd23f",
              parts=[P("box", "rrect", 0.0, -0.1, 0.5, 0.12, "#f3dcae", -3, anchor="handR", r=0.1), P("lid", "rrect", 0.0, -0.05, 0.54, 0.05, "#d99a58", -2, anchor="handR", r=0.2)])
GRETA = person("round", build="slim", age="old", height=0.86, hair={"style": "bun", "color": "#d9d5e6"}, glasses="round",
               top={"type": "dress", "color": "#3f7f7a", "color2": "#f4c95d"}, bottom={"type": "pants", "color": "#2c3358"}, shoes={"type": "shoes", "color": "#5a4030"}, acc_color="#f4c95d",
               eye_style={"frown": 0.9, "brow": 0.15},
               parts=[poly("shawl", [(-0.36, 0.1), (0.36, 0.1), (0.42, -0.16), (0, -0.38), (-0.42, -0.16)], "#b3322c", 2, r=0.3, anchor="torso")])


def milo(x):
    return who("milo", MILO, x, "am_puck", 1.12, "#e5273b")


def greta(x):
    return who("greta", GRETA, x, "bf_lily", 1.0, "#3f7f7a")


def sky(mode, z=-7, h=8.0, cap=False):
    return {"id": "moon", "char": moon(mode, cap), "x": 0, "z": z, "h": h}


NIGHT = {"set": "field", "mood": "night", "gamma": 1.2}
SCENES = [
    {**NIGHT, "music": "tense", "hook_title": "Do NOT smile at the moon", "hero": sky("grin"), "cast": [milo(-0.75), greta(0.85)], "beats": [
        b(N, "In this town, if the *moon* smiles at you, do *not* smile back.", show="", cam="lowhero"),
        b("milo", "Pizza's here! Beautiful *night*!", action="wave", face="laugh", cam="two", react="scared"),
        b("greta", "Stop *smiling*. It's looking.", action="point", face="scared", cam="close"),
    ]},
    {**NIGHT, "music": "sneaky", "hero": sky("stare"), "cast": [milo(-0.75), greta(0.85)], "beats": [
        b("milo", "It's a moon. What's it going to *do*?", action="shrug", face="laugh", cam="two"),
        b("greta", "My husband smiled at it. Just to be *polite*.", action="talk", face="sad", cam="close"),
        b("milo", "And where is he *now*?", action="talk", face="happy", cam="over"),
        b("greta", "Left *eye*.", action="point", face="neutral", look="camera", cam="face", pause=0.2),
        b(N, "He *blinks* when it rains.", show="", cam="closeobj"),
        b("milo", "I can't stop! I work in customer *service*!", action="surprised", face="laugh", cam="face", look="camera"),
        b("greta", "Then think of something *sad*!", action="angry", face="rage", cam="close"),
    ]},
    {**NIGHT, "music": "chill", "hero": sky("sad"), "cast": [milo(-0.75), greta(0.85)], "beats": [
        b("milo", "My *salary*.", action="sad", face="sob", cam="close", pause=0.3),
        b(N, "And for the first time ever, the moon felt *bad* for someone.", show="", cam="orbithero"),
        b(N, "So it left a *tip*.", show="milo", action="surprised", face="shock", cam="wide", fx=[{"do": "drop", "what": "money_pile", "x": 0.05, "y": 0.7, "stay": True}]),
        b("milo", "Finally! Somebody *tips*!", action="jump", face="laugh", cam="close", react="shock"),
        b("greta", "Milo. Your *face*.", action="talk", face="scared", cam="face"),
    ]},
    {**NIGHT, "music": "tense", "hero": sky("smile", cap=True), "cast": [greta(-0.6)], "beats": [
        b(N, "The town has a new *moon* now.", show="", cam="lowhero"),
    ]},
    {**NIGHT, "music": "sneaky", "cast": [who("moon", moon_talks(), 0, "am_puck", 1.12, "#e5273b", "The Moon")], "beats": [
        b("moon", "Hi! How can I *help* you today?", face="laugh", look="camera", cam="wide", pause=0.5),
    ]},
]


def sfx(m):
    m.put(growl(2.4, 50), m.cut(1) + 0.05, 0.16)
    m.put(growl(1.6, 46), m.end(2, 4) + 0.15, 0.3)
    m.put(thud(), m.end(2, 4) + 0.15, 0.4)
    m.put(ding(), m.at(3, 3) + 0.9, 0.25)
    m.put(growl(1.6, 50), m.at(3, 5) + 0.3, 0.22)
    m.put(thud(), m.cut(4), 0.5)
    m.put(ding(), m.cut(5), 0.2)


GEMINI = {"voices": {N: "Charon", "milo": "Puck", "greta": "Gacrux", "moon": "Puck"}, "calm": {(3, 5)}, "lines": {
    (1, 1): ("campfire horror storyteller, low, slow, a hidden smile", None),
    (1, 2): ("sunny delivery boy, far too cheerful", "Pizza's here! <chuckle> Beautiful night!"),
    (1, 3): ("terrified old woman, urgent hiss", "<whispers> Stop smiling. It's looking."),
    (2, 1): ("laughing it off, careless", "<chuckle> It's a moon. What's it going to do?"),
    (2, 2): ("old widow, haunted, quiet", "<sigh> My husband smiled at it. Just to be polite."),
    (2, 3): ("cheerful, no idea of the danger", None),
    (2, 4): ("completely flat, deadpan", None),
    (2, 5): ("calm storyteller, very dry", None),
    (2, 6): ("panicking through a frozen customer service smile, fast", "<shout> I can't stop! I work in customer SERVICE!"),
    (2, 7): ("furious old woman, shouting an order", "<shout> Then think of something SAD!"),
    (3, 1): ("heartbroken, voice cracking, tiny", "<sob> My salary."),
    (3, 2): ("tender storyteller, honestly moved", None),
    (3, 3): ("tender storyteller, dry little punch line", None),
    (3, 4): ("overjoyed, shouting, laughing", "Finally! <laugh> Somebody TIPS!"),
    (3, 5): ("slow dawning horror, quiet", "<gasp> Milo. Your face."),
    (4, 1): ("campfire horror storyteller, low, slow, final", None),
    (5, 1): ("painfully cheerful customer service greeting, frozen smile", None),
}}
REEL = {"name": "town_moon", "gemini": GEMINI, "narrator": {"voice": "am_onyx", "speed": 1.1}, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
