"""Adult Fears: the monster under Kevin's couch cannot scare a 34 year old any more, until he reads him his emails."""
from kit import P, b, ding, growl, main, person, poly, seg, thing, thud, wag, who


def monster(name, main_c, second, w=1.7, h=1.75, small=False):
    k = 0.62 if small else 1
    p = lambda *a, **q: P(a[0], a[1], *(round(v * k, 4) for v in a[2:6]), *a[6:], **q)  # noqa: E731
    pl = lambda i, pts, c, z, **q: poly(i, [(x * k, y * k) for x, y in pts], c, z, **q)  # noqa: E731
    parts = [
        p("tail", "capsule", 0.72, 0.36, 0.62, 0.2, "main", 0, rot=-32, pivot="left", joint=wag(12, 0.6)),
        p("footL", "ellipse", -0.32, 0.09, 0.46, 0.2, "second", 1), p("footR", "ellipse", 0.32, 0.09, 0.46, 0.2, "second", 1),
        pl("hornL", [(-0.5, 1.36), (-0.62, 1.74), (-0.24, 1.5)], "#fff0d0", 2, r=0.35), pl("hornR", [(0.5, 1.36), (0.62, 1.74), (0.24, 1.5)], "#fff0d0", 2, r=0.35),
        pl("body", [(-0.42, 1.52), (0, 1.62), (0.42, 1.52), (0.66, 1.16), (0.7, 0.6), (0.6, 0.12), (0.32, 0.2), (0.1, 0.08), (-0.1, 0.2), (-0.34, 0.08), (-0.62, 0.16), (-0.68, 0.7)], "main", 3, r=0.75),
        p("belly", "ellipse", 0, 0.46, 0.72, 0.6, "second", 4, shade=False, detail=[seg(-0.3, 0.12, 0.3, 0.12), seg(-0.33, -0.1, 0.33, -0.1), seg(-0.25, -0.3, 0.25, -0.3)]),
        p("armL", "capsule", -0.72, 0.66, 0.2, 0.62, "main", 6, rot=14, pivot="top", joint=wag(7, 0.45)),
        p("armR", "capsule", 0.72, 0.66, 0.2, 0.62, "main", 6, rot=-14, pivot="top", joint=wag(7, 0.45, 0.5)),
        pl("clawL", [(-0.92, 0.42), (-0.8, 0.22), (-0.74, 0.34), (-0.66, 0.2), (-0.64, 0.42)], "#fff0d0", 5.5, r=0.2, parent="armL"),
        pl("clawR", [(0.92, 0.42), (0.8, 0.22), (0.74, 0.34), (0.66, 0.2), (0.64, 0.42)], "#fff0d0", 5.5, r=0.2, parent="armR"),
    ]
    return thing(name, w * k + 0.2, h * k + 0.05, "front", main_c, second, "#ffd23f", parts,
                 face={"part": "body", "x": 0, "y": 0.19, "scale": 0.95 if small else 1.5, "style": "human", "mouth": True}, rig={"type": "creature", "bob": 1.2, "idle": 1})


GRUM = monster("Morty", "#8b5fd6", "#c9a8ff")
BABY = monster("Pip", "#35b88a", "#b4f0cf", small=True)
KEVIN = person(build="average", height=1.0, hair={"style": "spiky", "color": "#5a3520"}, facial_hair="stubble",
               top={"type": "tshirt", "color": "#4f7cc9"}, bottom={"type": "pants", "color": "#c94f5f"}, shoes={"type": "shoes", "color": "#fff0d8"}, acc_color="#ffd23f",
               eye_style={"whites": "#ffecec", "lids": "heavy", "veins": True},
               parts=[P("dotA", "ellipse", -0.12, -0.14, 0.07, 0.07, "#ffd23f", 1, anchor="torso", clip=True, shade=False), P("dotB", "ellipse", 0.1, -0.24, 0.07, 0.07, "#ffd23f", 1, anchor="torso", clip=True, shade=False),
                      P("dotC", "ellipse", -0.08, -0.38, 0.07, 0.07, "#ffd23f", 1, anchor="torso", clip=True, shade=False),
                      P("mug", "rrect", 0.03, -0.1, 0.17, 0.2, "#ffffff", 2, anchor="handR", r=0.15), P("mugline", "rrect", 0.03, -0.1, 0.17, 0.05, "#e5273b", 3, anchor="handR", r=0.1, shade=False)])


def kevin(x):
    return who("kevin", KEVIN, x, "am_michael", 1.05, "#4f7cc9")


def morty(x):
    return who("morty", GRUM, x, "am_onyx", 1.06, "#8b5fd6", "Morty")


ROOM = {"set": "living", "mood": "indoor_warm"}
SCENES = [
    {**ROOM, "music": "tense", "hook_title": "How to scare a 34 year old", "cast": [kevin(-0.85), morty(0.7)], "beats": [
        b("morty", "I will eat your *soul*!", face="rage", look="camera", cam="close", react="bored"),
        b("kevin", "Take a *number*. I have work tomorrow.", face="tired", look="camera", cam="two", action="talk", react="shock"),
        b("morty", "You used to *scream*, Kevin.", face="sad", cam="close"),
        b("kevin", "I'm thirty-*four*. My knees are scarier than you.", face="bored", action="shrug", cam="over", react="sob"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [kevin(-0.85), morty(0.7)], "beats": [
        b("morty", "Fine. New method. Your card was *declined*.", face="squint", look="camera", cam="close", card="Declined", react="shock"),
        b("kevin", "Wait. *What*?!", face="scared", action="surprised", cam="face", react="greedy"),
        b("morty", "Oh. That *works*?", face="greedy", cam="push"),
        b("morty", "Your boss wrote: can we *talk*?", face="smug", cam="low", card="Can we talk?", react="scared"),
        b("kevin", "No! Stop! *Please*!", face="scared", action="jump", cam="close"),
        b("morty", "The dentist *remembers* you.", face="laugh", look="camera", cam="face", react="sob"),
    ]},
    {**ROOM, "music": "chill", "cast": [kevin(-0.85), morty(0.7)], "beats": [
        b("kevin", "Okay, Morty. When was *your* last promotion?", face="squint", action="point", cam="over", react="shock"),
        b("morty", "Two *hundred* years ago.", face="sad", look="away", cam="close", pause=0.3),
        b("kevin", "Do you even have a *pension*?", face="worried", action="talk", cam="two"),
        b("morty", "What's a *pension*?!", face="scared", cam="face", look="camera", react="sad"),
        b("kevin", "Come here. *Sit* down.", face="sad", action="wave", cam="two", react="sob"),
    ]},
    {**ROOM, "music": "tense", "cast": [morty(-0.6), who("pip", BABY, 0.95, "af_sky", 1.1, "#35b88a", "Pip")], "beats": [
        b("pip", "*I* will eat your souls!", face="rage", look="camera", cam="close", react="bored", card="3:00 AM"),
        b("morty", "Take a *number*, kid.", face="tired", look="camera", cam="wide", react="shock", pause=0.4),
    ]},
]


def sfx(m):
    m.put(growl(1.2, 70), m.at(1, 1) - 0.1, 0.3)
    m.put(thud(), m.at(1, 1), 0.5)
    m.put(ding(), m.at(2, 1) - 0.1, 0.14)
    m.put(ding(), m.at(2, 4) - 0.15, 0.25)
    m.put(growl(0.7, 130), m.at(4, 1), 0.2)


GEMINI = {"voices": {"kevin": "Umbriel", "morty": "Algenib", "pip": "Leda"}, "calm": {(3, 5)}, "lines": {
    (1, 1): ("huge terrifying monster, roaring", "<shout> I will eat your SOUL!"),
    (1, 2): ("exhausted office worker, half asleep, not scared at all", "<sigh> Take a number. I have work tomorrow."),
    (1, 3): ("wounded monster, small and hurt", None),
    (1, 4): ("tired, flat, matter of fact", None),
    (2, 1): ("sly monster trying something new, slow", None),
    (2, 2): ("instantly awake, horrified", "<gasp> Wait. WHAT?!"),
    (2, 3): ("surprised, then delighted, purring", None),
    (2, 4): ("sadistic, savouring every word, sinister", None),
    (2, 5): ("begging in pure terror, shouting", "<shout> No! Stop! PLEASE!"),
    (2, 6): ("evil whisper with glee", "<whispers> The dentist remembers you."),
    (3, 1): ("calm and suspicious, turning the tables", None),
    (3, 2): ("ashamed monster, very quiet", "<sigh> Two hundred years ago."),
    (3, 3): ("gently worried friend", None),
    (3, 4): ("sudden panic, voice breaking", "<gasp> What's a PENSION?!"),
    (3, 5): ("soft, kind, sorry for him", None),
    (4, 1): ("tiny cute monster trying to roar, squeaky and fierce", "<shout> I will eat your SOULS!"),
    (4, 2): ("exhausted, flat, dead inside", "<sigh> Take a number, kid."),
}}
REEL = {"name": "adult_fears", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
