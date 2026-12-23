"""In This Town #1: dogs can talk for one minute a year."""
from kit import N, P, b, bark, ding, main, person, poly, seg, thing, tick, wag, who

DOG = thing("Biscuit", 2.4, 1.45, "side", "#e8a45c", "#a8612c", "#e5273b", [
    P("tail", "capsule", -0.56, 0.76, 0.36, 0.13, "main", 0, rot=38, pivot="right", joint=wag(30, 3.2)),
    P("legBF", "capsule", -0.36, 0.17, 0.14, 0.36, "second", 1, pivot="top", joint={"kind": "swing", "range": 26, "phase": 0.5}),
    P("legFF", "capsule", 0.2, 0.17, 0.14, 0.36, "second", 1, pivot="top", joint={"kind": "swing", "range": 26, "phase": 0}),
    P("body", "capsule", -0.08, 0.5, 0.98, 0.5, "main", 3, detail=[{"type": "spots", "n": 3, "color": "#fff0d8"}]),
    P("belly", "ellipse", -0.02, 0.36, 0.66, 0.2, "#fff0d8", 3.2, shade=False),
    P("legBN", "capsule", -0.26, 0.17, 0.15, 0.36, "main", 4, pivot="top", joint={"kind": "swing", "range": 26, "phase": 0}),
    P("legFN", "capsule", 0.3, 0.17, 0.15, 0.36, "main", 4, pivot="top", joint={"kind": "swing", "range": 26, "phase": 0.5}),
    P("pawB", "ellipse", -0.22, 0.05, 0.22, 0.12, "#fff0d8", 4.2, parent="legBN"),
    P("pawF", "ellipse", 0.34, 0.05, 0.22, 0.12, "#fff0d8", 4.2, parent="legFN"),
    P("collar", "rrect", 0.27, 0.66, 0.12, 0.4, "accent", 4.5, rot=24, r=1),
    P("tag", "ellipse", 0.36, 0.5, 0.12, 0.13, "#ffd23f", 4.6),
    P("earF", "ellipse", 0.6, 1.16, 0.2, 0.4, "second", 4.8, rot=-16, pivot="top", joint=wag(6, 0.8, 0.3)),
    P("head", "ellipse", 0.36, 1.04, 0.82, 0.72, "main", 5, pivot="center", joint=wag(3, 0.6)),
    P("mouthin", "ellipse", 0.64, 0.8, 0.26, 0.12, "#8e2338", 5.2, parent="head", shade=False),
    P("jaw", "capsule", 0.63, 0.75, 0.32, 0.12, "#fff0d8", 5.4, parent="head", pivot="left", joint={"kind": "jaw", "range": 28}),
    P("snout", "ellipse", 0.66, 0.88, 0.42, 0.24, "#fff0d8", 6, parent="head"),
    P("nose", "ellipse", 0.83, 0.95, 0.15, 0.12, "dark", 7, parent="head"),
    P("earN", "ellipse", 0.04, 1.04, 0.25, 0.54, "second", 7.2, parent="head", rot=16, pivot="top", joint=wag(8, 0.8)),
], face={"part": "head", "x": 0.1, "y": 0.2, "scale": 0.8, "style": "human"}, rig={"type": "walker", "walk": 0.6, "bob": 1, "idle": 1.4})

for _p in DOG["parts"]:  # the camera frames the middle of a drawing: put the head near it
    _p["x"] = round(_p["x"] - 0.38, 3)

STRIPE = "#4d5170"
CAT = thing("Duchess", 1.0, 1.15, "front", "#8b90ad", "#fff0f5", "#8b3fd0", [
    P("tail", "capsule", 0.36, 0.34, 0.13, 0.62, "main", 0, rot=28, pivot="bottom", joint=wag(14, 0.5)),
    P("body", "ellipse", 0, 0.32, 0.64, 0.64, "main", 1),
    P("bib", "ellipse", 0, 0.34, 0.32, 0.44, "second", 2, shade=False),
    P("pawL", "ellipse", -0.13, 0.05, 0.2, 0.12, "second", 3),
    P("pawR", "ellipse", 0.13, 0.05, 0.2, 0.12, "second", 3),
    P("collar", "rrect", 0, 0.52, 0.42, 0.09, "accent", 3.5, r=1),
    P("bell", "ellipse", 0, 0.46, 0.11, 0.11, "#ffd23f", 3.6),
    poly("earL", [(-0.33, 0.9), (-0.31, 1.15), (-0.08, 1.02)], "main", 4, r=0.25),
    poly("earR", [(0.33, 0.9), (0.31, 1.15), (0.08, 1.02)], "main", 4, r=0.25),
    P("head", "ellipse", 0, 0.8, 0.74, 0.56, "main", 5, detail=[seg(0, 0.5, 0, 0.3, STRIPE), seg(-0.12, 0.5, -0.1, 0.34, STRIPE), seg(0.12, 0.5, 0.1, 0.34, STRIPE)]),
    P("whL", "capsule", -0.37, 0.72, 0.22, 0.02, "dark", 6, rot=8, shade=False),
    P("whR", "capsule", 0.37, 0.72, 0.22, 0.02, "dark", 6, rot=-8, shade=False),
], face={"part": "head", "x": 0, "y": 0.0, "scale": 0.8, "style": "human", "mouth": True})

DAVE = person(build="broad", height=1.05, hair={"style": "short", "color": "#5a3520"}, facial_hair="stubble",
              top={"type": "tshirt", "color": "#2fa36b"}, bottom={"type": "shorts", "color": "#38406b"}, shoes={"type": "sneakers", "color": "#ffffff"},
              acc_color="#ffd23f", parts=[P("band", "rrect", 0, 0.2, 0.78, 0.1, "#ff5a3c", 1, anchor="head", r=0.6)])
NINA = person("round", build="slim", height=0.98, hair={"style": "bun", "color": "#b3322c"}, glasses="round",
              top={"type": "sweater", "color": "#7a4fd0", "color2": "#f4c95d"}, bottom={"type": "pants", "color": "#2c3358"}, shoes={"type": "shoes", "color": "#f4c95d"}, acc_color="#f4c95d")


def dave(x):
    return who("dave", DAVE, x, "am_michael", 1.12, "#2fa36b")


def nina(x):
    return who("nina", NINA, x, "af_heart", 1.08, "#7a4fd0")


def dog(x):
    return who("biscuit", DOG, x, "am_puck", 1.16, "#e8a45c")


ROOM = {"set": "living", "mood": "indoor_warm"}
SCENES = [
    {**ROOM, "music": "bouncy", "hook_title": "Dogs can talk for 60 seconds", "cast": [dave(-1.4), dog(0.0), nina(1.45)], "beats": [
        b(N, "In this town, dogs can *talk*. For one minute a *year*.", show="biscuit", cam="push", face="happy", look="camera"),
        b("biscuit", "Dave! Dave! *Dave*! I love you!", face="laugh", look="other", cam="two", react="happy", card="1:00"),
        b("dave", "He loves me! Nina, ask him *anything*!", action="jump", face="laugh", cam="two"),
        b("nina", "Okay! Who's a good *boy*?", action="clap", face="happy", cam="two"),
        b("biscuit", "Not *Dave*.", face="bored", look="camera", cam="close", pause=0.3, react="shock"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [dave(-1.4), dog(0.0), nina(1.45)], "beats": [
        b("biscuit", "The *birthday* cake, Nina. It wasn't me.", face="sad", look="other", cam="close", card="0:41", react="scared"),
        b("nina", "He said you *ate* it.", action="cross_arms", face="squint", cam="over"),
        b("biscuit", "I was at the *vet*, Nina.", face="angry", cam="face", react="embarrassed"),
        b("dave", "He's confused! Dogs get *confused*!", action="shrug", face="worried", cam="close", look="camera"),
        b("biscuit", "Dave doesn't go to the *gym*. We sit in the car. We eat *chicken*.", face="smug", look="other", cam="two", react="rage", card="0:24"),
        b("dave", "How much time is *left*?!", action="surprised", face="scared", cam="face", look="around"),
    ]},
    {**ROOM, "music": "tense", "cast": [dave(-1.4), dog(0.0), nina(1.45)], "beats": [
        b("biscuit", "And one more thing. The *vacuum*.", face="worried", look="camera", cam="push", card="0:09", react="squint"),
        b("nina", "What about the *vacuum*?", action="think", face="worried", cam="close"),
        b("biscuit", "It never hurt anyone. I was *rude*.", face="sob", cam="close", react="sad"),
        b("dave", "*Time's* up! Good boy! Good boy!", action="groove", face="laugh", cam="two", card="0:00", react="bored"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [dave(-0.85), who("cat", CAT, 0.75, "bf_emma", 0.95, "#8b90ad", "Duchess")], "beats": [
        b("dave", "At least the *cat* can't talk.", action="talk", face="smug", cam="two", look="camera"),
        b("cat", "We can talk all *year*, Dave.", face="bored", look="camera", cam="push", pause=0.35, react="shock"),
        b("cat", "We just don't *like* you.", face="smug", look="camera", cam="face", react="sob"),
    ]},
]


def sfx(m):
    m.put(bark(), m.at(1, 2) - 0.5, 0.25)
    m.put(ding(), m.at(1, 5) - 0.25, 0.12)
    for i in range(int((m.at(3, 4) - 0.3 - m.at(3, 1)) / 0.5) + 1):  # the clock runs until time is up
        m.put(tick(), m.at(3, 1) + 0.5 * i, 0.12)
    m.put(ding(), m.at(3, 4) - 0.15, 0.3)
    m.put(bark(), m.end(3, 4) - 0.1, 0.25)


GEMINI = {"voices": {N: "Charon", "dave": "Fenrir", "nina": "Kore", "biscuit": "Puck", "cat": "Gacrux"}, "lines": {
    (1, 1): ("mysterious storyteller, dry and quick, a small smile", None),
    (1, 2): ("an overexcited dog, out of breath with love, very fast", "<pant> Dave! Dave! DAVE! I love you!"),
    (1, 3): ("overjoyed, shouting to his wife", "He loves me! <laugh> Nina, ask him ANYTHING!"),
    (1, 4): ("sweet baby talk to a dog", None),
    (1, 5): ("completely flat, deadpan, quiet", None),
    (2, 1): ("a guilty confession, voice shaking", "<sigh> The birthday cake, Nina. It wasn't me."),
    (2, 2): ("cold and suspicious, slow", None),
    (2, 3): ("deeply offended, outraged", "I was at the VET, Nina!"),
    (2, 4): ("panicking, forced nervous laugh", "<chuckle> He's confused! Dogs get CONFUSED!"),
    (2, 5): ("a smug gossip enjoying every word, quick", None),
    (2, 6): ("pure panic, shouting", "<shout> How much time is LEFT?!"),
    (3, 1): ("a grave whisper, like a war secret", "<whispers> And one more thing. The vacuum."),
    (3, 2): ("worried, almost whispering", None),
    (3, 3): ("breaking down in tears of regret", "It never hurt anyone. <sob> I was RUDE."),
    (3, 4): ("hugely relieved, loud and too cheerful", "Time's up! Good boy! GOOD boy!"),
    (4, 1): ("relieved and smug", "<phew> At least the cat can't talk."),
    (4, 2): ("bored aristocrat, slow, icy", None),
    (4, 3): ("bored aristocrat, quiet and cruel, enjoying it", None),
}}
REEL = {"name": "town_dogs", "gemini": GEMINI, "narrator": {"voice": "am_onyx", "speed": 1.14}, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
