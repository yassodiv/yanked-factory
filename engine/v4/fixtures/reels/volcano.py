"""The Volcano Interview: a nervous volcano really needs this job. Two speakers. The town from the first scene comes back in the last line."""
from kit import P, b, ding, main, np, person, poly, SR, thing, thud, tone, wag, who

RED = "#e5273b"


def volcano(state):
    """0 nervous (thin smoke), 1 glowing, 2 just erupted, 3 first day: headset, name tag, bright crater"""
    lava = ("#7a3a2e", "#ff8a2e", "#ff6a1f", "#ffb12e")[state]
    parts = [P("armL", "capsule", -0.72, 0.62, 0.17, 0.52, "main", 1, rot=32, pivot="top", joint=wag(8, 0.6)), P("armR", "capsule", 0.72, 0.62, 0.17, 0.52, "main", 1, rot=-32, pivot="top", joint=wag(8, 0.6, 0.5)),
             P("footL", "ellipse", -0.36, 0.07, 0.46, 0.17, "second", 2), P("footR", "ellipse", 0.36, 0.07, 0.46, 0.17, "second", 2),
             poly("body", [(-0.92, 0.08), (-0.66, 0.72), (-0.46, 1.4), (-0.36, 1.9), (0.36, 1.9), (0.46, 1.4), (0.66, 0.72), (0.92, 0.08)], "main", 3, r=0.25),
             P("rock1", "ellipse", -0.56, 0.36, 0.2, 0.12, "second", 4, shade=False), P("rock2", "ellipse", 0.6, 0.28, 0.24, 0.13, "second", 4, shade=False), P("rock3", "ellipse", 0.4, 1.62, 0.12, 0.09, "second", 4, shade=False),
             P("rim", "ellipse", 0, 1.9, 0.8, 0.24, "second", 5), P("crater", "ellipse", 0, 1.92, 0.6, 0.14, lava, 6, shade=False),
             P("knot", "rrect", 0, 0.74, 0.14, 0.11, RED, 7, r=0.3), poly("tie", [(-0.06, 0.69), (0.06, 0.69), (0.12, 0.3), (0, 0.18), (-0.12, 0.3)], RED, 7, r=0.1)]
    if state < 2:
        parts += [P("sweatL", "ellipse", -0.44, 1.52, 0.08, 0.13, "#7fd4ff", 8, joint={"kind": "bob", "range": 8, "speed": 1.2}), P("sweatR", "ellipse", 0.46, 1.36, 0.07, 0.12, "#7fd4ff", 8, joint={"kind": "bob", "range": 8, "speed": 1.4, "phase": 0.4})]
    if state >= 1:  # lava over the rim
        n = (0, 1, 3, 2)[state]
        parts += [P(f"drip{i}", "capsule", x, 1.9 - h / 2, 0.13, h, lava, 6.5 + i / 10, shade=False) for i, (x, h) in enumerate([(0.27, 0.34), (-0.27, 0.42), (0.02, 0.17)][:n])]
    puffs = ([(0.02, 2.16, 0.2), (0.1, 2.36, 0.15)], [(-0.1, 2.16, 0.34), (0.16, 2.3, 0.4), (-0.06, 2.52, 0.34), (0.14, 2.7, 0.24)],
             [(-0.22, 2.2, 0.46), (0.2, 2.24, 0.5), (0, 2.5, 0.6), (-0.24, 2.72, 0.4), (0.24, 2.76, 0.36)], [(-0.08, 2.14, 0.28), (0.12, 2.32, 0.3)])[state]
    parts += [P(f"puff{i}", "ellipse", x, y, s, s * 0.86, "#a9acc4" if state != 2 else "#6b6e8a", 0.5 - i / 20, joint={"kind": "bob", "range": 14, "speed": 0.9 + 0.2 * i, "phase": i * 0.3}) for i, (x, y, s) in enumerate(puffs)]
    if state == 3:
        parts += [P("bandL", "rrect", -0.5, 1.28, 0.15, 0.27, "#38406b", 9, r=0.5), P("bandR", "rrect", 0.5, 1.28, 0.15, 0.27, "#38406b", 9, r=0.5), P("mic", "capsule", -0.36, 1.0, 0.34, 0.05, "#38406b", 9, rot=32, shade=False),
                  P("micB", "ellipse", -0.21, 0.91, 0.1, 0.09, "#38406b", 9.2), P("tag", "rrect", 0.36, 0.56, 0.28, 0.16, "#ffffff", 8, r=0.15, detail=[{"type": "line", "x1": -0.3, "y1": 0, "x2": 0.3, "y2": 0, "color": "#38406b"}])]
    k = 1.12 if state == 3 else 1.0
    if k != 1:
        for p in parts:
            for a in "xywh":
                p[a] = round(p[a] * k, 4)
    return thing("Vern", 2.0 * k, 2.95 * k, "front", "#d98f68", "#a8654a", RED, parts, face={"part": "body", "x": 0, "y": 0.12, "scale": 1.5, "style": "human", "mouth": True}, rig={"type": "creature", "bob": 1.2, "idle": 1.3})


def plant(burnt=False):
    pot = [poly("pot", [(-0.2, 0.34), (0.2, 0.34), (0.15, 0.02), (-0.15, 0.02)], "#ff7a59", 3, r=0.1), P("lip", "rrect", 0, 0.35, 0.46, 0.09, "#e8603f", 4, r=0.3)]
    if burnt:
        pot += [P("stick", "capsule", 0, 0.6, 0.06, 0.5, "#2b2a35", 1), P("tw1", "capsule", 0.09, 0.72, 0.04, 0.22, "#2b2a35", 1, rot=42), P("tw2", "capsule", -0.08, 0.62, 0.04, 0.2, "#2b2a35", 1, rot=-46),
                poly("flame", [(-0.08, 0.86), (-0.05, 1.0), (0, 1.14), (0.07, 0.99), (0.08, 0.86), (0, 0.81)], "#ffb12e", 2, r=0.4, shade=False, joint=wag(12, 3))]
    else:
        pot += [P(f"leaf{i}", "ellipse", x, y, 0.2, 0.5, "#35b85a" if i % 2 else "#4fd070", 1 + i / 10, rot=r, pivot="bottom", joint=wag(3, 0.5, i * 0.2)) for i, (x, y, r) in enumerate([(-0.2, 0.62, -42), (0.2, 0.62, 42), (-0.1, 0.74, -16), (0.1, 0.74, 16), (0, 0.8, 0)])]
    return thing("Plant", 0.9, 1.2, "front", "#4fd070", "#35b85a", "#ff7a59", pot, rig={"type": "none", "bob": 0, "idle": 0.6})


PAGE = [P("page", "rrect", 0.02, 0.0, 0.3, 0.38, "#ffffff", 3, rot=-6, anchor="handR", r=0.04, detail=[{"type": "line", "x1": -0.3, "y1": y, "x2": 0.3, "y2": y, "color": "#8b93b5"} for y in (0.3, 0.12, -0.06, -0.24)])]
SOOT = [P(f"soot{i}", "ellipse", x, y, w, h, "#3a3848", 2, anchor="face", clip=True, shade=False) for i, (x, y, w, h) in enumerate([(-0.27, -0.12, 0.22, 0.15), (0.26, 0.24, 0.24, 0.13), (0.2, -0.24, 0.16, 0.1), (-0.12, 0.29, 0.2, 0.09)])]
HAT = [P("hatD", "arc", 0, 0.38, 0.82, 0.36, "#ffc53d", 9, anchor="head"), P("hatB", "capsule", 0, 0.22, 0.98, 0.09, "#ffc53d", 9.2, anchor="head"), P("hatR", "rrect", 0, 0.42, 0.13, 0.32, "#e8a51e", 9.4, anchor="head", r=0.3, shade=False)]


def grant(x, parts=()):
    c = person(build="average", height=1.0, hair={"style": "bun", "color": "#3b2a4d"}, glasses="square", top={"type": "suit", "color": "#2f7fb8"}, bottom={"type": "pants", "color": "#2c3358"},
               shoes={"type": "shoes", "color": "#2c3358"}, acc_color="#ffd23f", parts=list(parts))
    return who("grant", c, x, "af_bella", 1.08, "#4fb3ff", "Ms. Grant")


def vern(x, state):
    return who("vern", volcano(state), x, "am_onyx", 1.08, "#ff8a2e", "Vern")


def pot(x, burnt=False):
    return who("plant", plant(burnt), x, name="Plant")


ROOM = {"set": "office", "mood": "day"}
G, V, T = -1.02, 0.9, -0.3
SCENES = [
    {**ROOM, "music": "sneaky", "hook_title": "Would you HIRE him?", "cast": [grant(G, PAGE), pot(T), vern(V, 0)], "beats": [
        b("grant", "There's a *gap* in your resume.", action="talk", face="squint", cam="wide", react="scared"),
        b("vern", "I was *dormant*.", face="embarrassed", cam="close"),
        b("grant", "For three hundred *years*?", face="bored", action="cross_arms", cam="two", react="worried"),
        b("vern", "Things got heated at my last *town*.", face="worried", look="away", cam="close", react="confused"),
        b("grant", "Can I *call* them?", action="talk", face="neutral", cam="two", react="scared", pause=0.35),
        b("vern", "Not *anymore*.", face="sad", look="camera", cam="face", pause=0.25, react="shock"),
    ]},
    {**ROOM, "music": "tense", "cast": [grant(G, PAGE), pot(T), vern(V, 1)], "beats": [
        b("grant", "Is that *smoke*?", action="point", face="squint", cam="wide", react="scared"),
        b("vern", "I'm just *nervous*! I really need this job!", face="scared", cam="close"),
        b("grant", "So how do you handle *pressure*?", action="talk", face="bored", look="camera", cam="two", react="rage", pause=0.55),
    ]},
    {**ROOM, "music": "sneaky", "cast": [grant(G, SOOT), pot(T, True), vern(V, 2)], "beats": [
        b("vern", "", face="embarrassed", look="camera", cam="wide", pause=1.1, react="bored"),
        b("vern", "Not *great*.", face="embarrassed", cam="wide", pause=0.3, react="bored"),
        b("grant", "That was my *plant*.", face="bored", look="camera", cam="close"),
        b("vern", "Sorry! I'll *go*.", face="sob", cam="two", react="squint"),
        b("grant", "Wait. Customers *shout* at us all day.", action="think", face="greedy", cam="close"),
        b("vern", "Can I shout *back*?", face="happy", cam="two", react="greedy"),
        b("grant", "*Please*.", face="sob", look="camera", cam="face", pause=0.3),
    ]},
    {**ROOM, "music": "chill", "cast": [grant(G, HAT), pot(T, True), vern(V, 3)], "beats": [
        b("grant", "", face="greedy", cam="wide", card="First day", pause=0.8, react="happy"),
        b("vern", "Thank you for *holding*!", face="happy", look="camera", cam="wide", react="happy", pause=0.15),
        b("grant", "What does he *want*?", face="greedy", action="talk", cam="close", card="WORST SERVICE EVER!!!"),
        b("vern", "To speak to someone *bigger*.", face="sad", cam="close"),
        b("grant", "There *is* no one bigger.", face="smug", action="cross_arms", cam="two", react="smug", pause=0.75),
        b("vern", "Sir? What *town* are you in?", face="smug", look="camera", cam="push", pause=0.8, react="laugh"),
    ]},
]


def rumble(dur=0.8, f=44):
    t = np.arange(int(dur * SR)) / SR
    n = np.convolve(np.random.default_rng(4).normal(0, 1, len(t)), np.ones(220) / 220, "same")
    w = (n / np.max(np.abs(n)) + 0.5 * np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.02 * t)) * np.sin(np.pi * t / dur) ** 0.6
    return (w / np.max(np.abs(w))).astype(np.float32)


def blast(dur=1.1):
    t = np.arange(int(dur * SR)) / SR
    n = np.random.default_rng(6).normal(0, 1, len(t))
    w = np.convolve(n, np.ones(24) / 24, "same") * np.exp(-t * 5) * 3 + np.sin(2 * np.pi * (48 + 60 * np.exp(-t * 14)) * t) * np.exp(-t * 4)
    w = np.tanh(1.4 * w)
    return (w / np.max(np.abs(w))).astype(np.float32)


def ring():
    one = tone([(1050, 1), (1320, 0.8)], 0.26, 5)
    return np.concatenate([one, np.zeros(int(0.05 * SR), np.float32), one])


def sfx(m):
    m.put(rumble(0.9), m.cut(2), 0.4, under=0.15)
    m.put(rumble(1.0, 52), m.end(2, 3) + 0.02, 0.5, under=0.15)
    m.put(blast(), m.cut(3) - 0.04, 0.85)
    m.put(ding(), m.at(3, 5) - 0.2, 0.16)
    m.put(ring(), m.cut(4) + 0.03, 0.3)
    m.put(rumble(0.85), m.at(4, 6) - 0.9, 0.35, under=0.15)
    m.put(rumble(1.4, 38), m.end(4, 6) + 0.02, 0.75)


GEMINI = {"voices": {"grant": "Gacrux", "vern": "Algenib"}, "calm": {(1, 6), (3, 2), (4, 6)}, "lines": {
    (1, 1): ("cold interviewer reading a page, suspicious", None),
    (1, 2): ("deep voice trying hard to sound professional, nervous", None),
    (1, 3): ("flat, not impressed", None),
    (1, 4): ("avoiding it, far too casual", "Uh. Things got heated at my last town."),
    (1, 5): ("routine question, bored", None),
    (1, 6): ("quiet, guilty", "<sigh> Not anymore."),
    (2, 1): ("annoyed, not afraid", None),
    (2, 2): ("panicking, higher and faster", "I'm just NERVOUS! I really need this job!"),
    (2, 3): ("calm, bored, back to her list", None),
    (3, 2): ("tiny, ashamed", None),
    (3, 3): ("deadpan, in shock, flat", None),
    (3, 4): ("almost crying", "<sob> Sorry! I'll go."),
    (3, 5): ("tired at first, then a greedy idea arrives", None),
    (3, 6): ("careful, hopeful", None),
    (3, 7): ("desperate whisper", "<whispers> Please."),
    (4, 2): ("sweet, perfect phone voice, very proud", None),
    (4, 3): ("excited whisper", "<whispers> What does he want?"),
    (4, 4): ("confused, a little hurt", None),
    (4, 5): ("slow, proud", None),
    (4, 6): ("polite and gentle, and quietly terrifying", None),
}}
REEL = {"name": "volcano_interview", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
