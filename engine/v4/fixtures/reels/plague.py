"""The Dancing Plague (Strasbourg, 1518): a true story. Facts and sources: captions.md."""
from kit import N, P, b, ding, fixture, main, person, poly, seg, thing, thud, wag, who

TOWN = {"id": "town", "char": fixture("rooster_trial", "town.json"), "x": 0, "z": -9.5, "h": 9}


def dancers(stage=False):
    """a street full of people who cannot stop"""
    parts, looks = [], ["#c2453a", "#2f7a5a", "#d9a02b", "#5b4a9e", "#b0567a", "#3a6ea5", "#8a5a3c", "#c2703a"]
    up_m = 0.75 if stage else 0  # on a wooden stage
    for i, c in enumerate(looks[:7] if stage else looks):
        x, y = (-2.2 if stage else -2.55) + i * 0.73, (0.2 if stage else 0.32) * (i % 2) + up_m
        z, sp, ph = (0 if i % 2 else 20) + i, 1.5 + 0.17 * (i % 3), i * 0.29
        up = 1 if i % 3 else -1
        parts += [P(f"a{i}", "capsule", x - 0.2, y + 0.88, 0.5, 0.11, c, z, rot=-48 * up, parent=f"b{i}", pivot="right", joint=wag(34, sp * 1.4, ph)),
                  P(f"r{i}", "capsule", x + 0.2, y + 0.88, 0.5, 0.11, c, z, rot=-48 * up, parent=f"b{i}", pivot="left", joint=wag(34, sp * 1.4, ph + 0.4)),
                  poly(f"b{i}", [(x - 0.13, y + 0.95), (x + 0.13, y + 0.95), (x + 0.27, y + 0.08), (x - 0.27, y + 0.08)], c, z + 0.3, r=0.25, pivot="bottom", joint=wag(11, sp, ph)),
                  P(f"h{i}", "ellipse", x, y + 1.15, 0.38, 0.4, "#fff6ea", z + 0.5, parent=f"b{i}", detail=[seg(-0.2, 0.08, -0.1, 0.08), seg(0.1, 0.08, 0.2, 0.08)]),
                  P(f"m{i}", "ellipse", x, y + 1.07, 0.11, 0.12, "#7a2030", z + 0.6, parent=f"h{i}", shade=False)]
    if stage:
        parts += [P("boards", "rrect", 0, 0.62, 5.6, 0.42, "#c98a4b", 40, r=0.06, detail=[seg(x / 8, 0.5, x / 8, -0.5) for x in (-3, -2, -1, 0, 1, 2, 3)]),
                  P("under", "rrect", 0, 0.22, 5.2, 0.44, "#6b4526", 39, r=0.04), P("bunting", "rrect", 0, 0.8, 5.7, 0.1, "#c2453a", 41, r=0.4)]
    return thing("Dancers", 6.0, 2.5 if stage else 1.8, "front", "#c2453a", "#fff6ea", "#d9a02b", parts, rig={"type": "creature", "bob": 1.5, "idle": 1})


CROWD = {"id": "dancers", "char": dancers(), "x": 0, "z": -3.4, "h": 2.7}

STAGE = {"id": "stage", "char": dancers(True), "x": 0, "z": -2.8, "h": 3.4}


def shoes():
    """the holy red shoes, with a cross of oil on each"""
    parts = [P("cushion", "rrect", 0, 0.16, 2.0, 0.32, "#5b4a9e", 0, r=0.7), P("trimc", "rrect", 0, 0.12, 2.02, 0.08, "#f2b632", 1, r=0.5)]
    for k, x in (("a", -0.45), ("b", 0.45)):
        parts += [poly("shoe" + k, [(x - 0.36, 0.3), (x - 0.38, 0.86), (x - 0.1, 0.9), (x - 0.04, 0.66), (x + 0.26, 0.56), (x + 0.4, 0.42), (x + 0.38, 0.3)], "#ff1f2f", 3, r=0.35),
                  P("sole" + k, "rrect", x, 0.29, 0.8, 0.08, "#6b2a1c", 4, r=0.4), P("hole" + k, "ellipse", x - 0.24, 0.88, 0.28, 0.09, "#7a0f1c", 4, shade=False),
                  P("cv" + k, "rrect", x + 0.02, 0.52, 0.05, 0.2, "#ffe07a", 5, r=0.3, shade=False), P("ch" + k, "rrect", x + 0.02, 0.55, 0.15, 0.05, "#ffe07a", 5, r=0.3, shade=False)]
    return thing("Red shoes", 2.1, 1.1, "front", "#ff1f2f", "#5b4a9e", "#f2b632", parts, rig={"type": "none", "bob": 0, "idle": 0})


def dress(color, dark):
    return [poly("skirt", [(-0.2, 0.0), (0.2, 0.0), (0.4, -0.78), (-0.4, -0.78)], color, 1, anchor="torso", r=0.12),
            poly("apron", [(-0.13, -0.04), (0.13, -0.04), (0.2, -0.66), (-0.2, -0.66)], "#fff6e0", 2, anchor="torso", r=0.12), P("belt", "rrect", 0, -0.03, 0.44, 0.07, dark, 3, anchor="torso", r=0.5)]


def coif(color="#fff6e0"):
    return [P("coif", "arc", 0, 0.32, 0.88, 0.42, color, 2, anchor="head"), P("band", "rrect", 0, 0.14, 0.88, 0.08, "#c2453a", 3, anchor="head", r=0.6)]


TROFFEA = person("round", build="slim", height=0.98, hair={"style": "long", "color": "#a8522a"}, top={"type": "tshirt", "color": "#c2453a", "sleeves": "long"},
                 bottom={"type": "pants", "color": "#fff0dc"}, shoes={"type": "shoes", "color": "#5a4030"}, acc_color="#f2b632", parts=coif() + dress("#c2453a", "#7a2a22"))
RED = {**TROFFEA, "shoes": {"type": "shoes", "color": "#ff1f2f"}, "parts": coif() + [
    poly("skirt", [(-0.2, 0.0), (0.2, 0.0), (0.36, -0.55), (-0.36, -0.55)], "#c2453a", 1, anchor="torso", r=0.12), P("belt", "rrect", 0, -0.03, 0.44, 0.07, "#7a2a22", 3, anchor="torso", r=0.5)]}
HANS = person(build="broad", height=1.04, hair={"style": "none", "color": "#5a3520"}, facial_hair="beard", top={"type": "tshirt", "color": "#4f7a4a", "sleeves": "long"},
              bottom={"type": "pants", "color": "#6b5238"}, shoes={"type": "shoes", "color": "#4a3426"}, acc_color="#f2b632",
              parts=[P("hat", "arc", 0, 0.4, 0.86, 0.36, "#7a5a34", 2, anchor="head"), P("brim", "capsule", 0, 0.24, 1.06, 0.1, "#7a5a34", 3, anchor="head"),
                     poly("feather", [(0.3, 0.3), (0.62, 0.78), (0.46, 0.3)], "#e5273b", 1, anchor="head", r=0.4), P("belt", "rrect", 0, -0.28, 0.5, 0.08, "#3a281c", 3, anchor="torso", r=0.3),
                     P("ladle", "capsule", 0.0, 0.1, 0.06, 0.5, "#c9a06a", -1, anchor="handR"), P("spoon", "ellipse", 0.0, 0.36, 0.2, 0.16, "#c9a06a", -1, anchor="handR")])


def gown(c, trim):
    return [poly("gown", [(-0.25, 0.08), (0.25, 0.08), (0.42, -0.86), (-0.42, -0.86)], c, 1, anchor="torso", r=0.1), P("trim", "rrect", 0, -0.4, 0.11, 0.9, trim, 2, anchor="torso", r=0.2)]


DOCTOR = person(build="slim", age="old", height=1.05, hair={"style": "none", "color": "#d9d5e6"}, glasses="round", facial_hair="goatee", top={"type": "tshirt", "color": "#33406b", "sleeves": "long"},
                bottom={"type": "pants", "color": "#33406b"}, shoes={"type": "shoes", "color": "#3a281c"}, acc_color="#f2b632",
                parts=[*gown("#33406b", "#f2b632"), P("cap", "rrect", 0, 0.44, 0.7, 0.32, "#33406b", 3, anchor="head", r=0.35), P("capband", "rrect", 0, 0.3, 0.84, 0.11, "#f2b632", 4, anchor="head", r=0.5)])
MAYOR = person("round", build="broad", height=0.92, hair={"style": "none", "color": "#8a5a3c"}, facial_hair="goatee", top={"type": "tshirt", "color": "#7a2f6b", "sleeves": "long"},
               bottom={"type": "pants", "color": "#7a2f6b"}, shoes={"type": "shoes", "color": "#3a281c"}, acc_color="#f2b632",
               parts=[*gown("#7a2f6b", "#fff0dc"), P("beret", "ellipse", 0.04, 0.4, 1.0, 0.34, "#7a2f6b", 3, anchor="head", rot=-6), P("gem", "ellipse", -0.26, 0.4, 0.13, 0.13, "#f2b632", 4, anchor="head"),
                      P("chain", "arc", 0, -0.12, 0.36, 0.14, "#f2b632", 3, anchor="torso", rot=180)])
DRUM = person(build="broad", height=1.0, hair={"style": "none", "color": "#3a2a1a"}, facial_hair="mustache", top={"type": "tshirt", "color": "#d9a02b", "sleeves": "long"},
              bottom={"type": "pants", "color": "#2f7a5a"}, shoes={"type": "shoes", "color": "#5a4030"}, acc_color="#c2453a",
              parts=[P("cap", "arc", 0, 0.4, 0.84, 0.4, "#2f7a5a", 2, anchor="head"), P("bobble", "ellipse", 0, 0.62, 0.17, 0.17, "#c2453a", 3, anchor="head"),
                     P("drum", "rrect", 0, -0.3, 0.6, 0.36, "#c2453a", 5, anchor="torso", r=0.08, detail=[seg(-0.5, 0.5, -0.25, -0.5), seg(-0.25, -0.5, 0, 0.5), seg(0, 0.5, 0.25, -0.5), seg(0.25, -0.5, 0.5, 0.5)]),
                     P("skin", "ellipse", 0, -0.12, 0.6, 0.13, "#fff0dc", 6, anchor="torso"),
                     P("stickL", "capsule", 0, 0.08, 0.05, 0.36, "#c9a06a", 7, anchor="handL"), P("stickR", "capsule", 0, 0.08, 0.05, 0.36, "#c9a06a", 7, anchor="handR")])


def troffea(x, red=False):
    return who("troffea", RED if red else TROFFEA, x, "bf_isabella", 1.1, "#c2453a")


def doctor(x):
    return who("doctor", DOCTOR, x, "bm_george", 1.05, "#33406b")


def mayor(x):
    return who("mayor", MAYOR, x, "bm_fable", 1.08, "#7a2f6b")


FIELD = {"set": "field"}


def also(*ids):
    return [{"who": i, "action": "groove"} for i in ids]


SCENES = [
    {**FIELD, "mood": "day", "music": "bouncy", "hook_title": "She couldn't stop DANCING", "hero": TOWN, "cast": [troffea(-0.7), who("hans", HANS, 0.95, "am_fenrir", 1.08, "#4f7a4a")], "beats": [
        b(N, "In *1518*, this woman started dancing in the street. There was no music.", show="troffea", action="groove", face="scared", cam="push", card="Strasbourg, 1518"),
        b("hans", "Darling? The soup is *ready*.", action="talk", face="confused", cam="two", also=also("troffea")),
        b("troffea", "I can't *stop*!", action="groove", face="scared", cam="close"),
        b("hans", "Is it the *soup*?", face="worried", cam="face", look="camera", also=also("troffea")),
    ]},
    {**FIELD, "mood": "golden", "music": "tense", "hero": CROWD, "cast": [troffea(0)], "beats": [
        b(N, "She danced for *days*. Then other people joined her.", show="troffea", action="groove", face="tired", cam="wide"),
        b(N, "Within a month? Four *hundred*.", show="", cam="orbithero", card="400 dancers", also=also("troffea")),
        b("troffea", "Please make it *stop*!", action="groove", face="sob", cam="close"),
    ]},
    {**FIELD, "mood": "day", "music": "sneaky", "hero": TOWN, "cast": [mayor(-0.85), doctor(0.85)], "beats": [
        b("mayor", "Doctor! They can't stop *dancing*! What do we do?", action="surprised", face="scared", cam="two"),
        b("doctor", "Overheated *blood*. The cure is simple.", action="think", face="smug", cam="close"),
        b("mayor", "*Rest*?", face="happy", action="talk", cam="over"),
        b("doctor", "*More* dancing.", face="smug", look="camera", cam="face", pause=0.3, react="shock"),
    ]},
    {**FIELD, "mood": "day", "music": "funky", "hero": STAGE, "cast": [who("drummer", DRUM, -1.2, "am_adam", 1.1, "#d9a02b"), troffea(0.3), mayor(1.5)], "beats": [
        b(N, "So the city built a *stage*. And hired a *band*. This is real.", show="drummer", action="groove", face="laugh", cam="wide", also=also("troffea")),
        b("troffea", "Who hired a *drummer*?!", action="groove", face="rage", cam="close", also=also("drummer")),
        b("mayor", "Is it *working*?", face="worried", action="talk", cam="two", also=also("troffea", "drummer")),
    ]},
    {**FIELD, "mood": "night", "gamma": 1.3, "music": "tense", "hero": TOWN, "cast": [mayor(-0.85), who("hans", HANS, 0.85, "am_fenrir", 1.08, "#4f7a4a")], "beats": [
        b(N, "It got *worse*. Chronicles say people danced until they *died*.", show="hans", face="sad", action="sad", cam="push"),
        b("mayor", "New rule. *Music* is illegal.", action="point", face="angry", cam="close", card="Music banned"),
    ]},
    {**FIELD, "mood": "golden", "music": "chill", "hero": TOWN, "cast": [who("shoes", shoes(), 0, name="Red shoes")], "beats": [
        b(N, "Finally, a shrine gave the dancers holy red *shoes*.", show="shoes", cam="wide"),
    ]},
    {**FIELD, "mood": "golden", "music": "chill", "hero": TOWN, "cast": [troffea(-0.85, True), doctor(0.85)], "beats": [
        b(N, "And it *stopped*.", show="troffea", face="happy", action="idle", cam="close"),
        b(N, "To this day, nobody knows for sure *why*.", show="doctor", face="confused", action="shrug", cam="close"),
        b("troffea", "Doctor? Your *foot*.", action="point", face="shock", cam="two", also=also("doctor")),
        b("doctor", "Oh *no*.", action="groove", face="scared", look="camera", cam="wide", pause=0.4),
    ]},
]


def sfx(m):
    m.put(thud(), m.at(3, 4) - 0.1, 0.35)
    m.put(thud(), m.cut(5), 0.45)
    m.put(ding(), m.word(6, 1, -1), 0.2)
    for i in range(6):  # his foot
        m.put(thud(), m.at(7, 3) - 0.1 + i * 0.37, 0.28)


GEMINI = {"voices": {N: "Charon", "hans": "Zubenelgenubi", "troffea": "Aoede", "mayor": "Fenrir", "doctor": "Orus"}, "lines": {
    (1, 1): ("true story narrator, intrigued, quick", None),
    (1, 2): ("mild confused husband, gentle", None),
    (1, 3): ("frightened, out of breath from dancing", "<pant> I can't STOP!"),
    (1, 4): ("sincerely worried, quiet", None),
    (2, 1): ("true story narrator, tension rising", None),
    (2, 2): ("true story narrator, low, disbelief", None),
    (2, 3): ("exhausted, crying, begging", "<sob> Please make it STOP!"),
    (3, 1): ("panicking politician, very fast", None),
    (3, 2): ("pompous doctor, utterly sure of himself", None),
    (3, 3): ("hopeful, small", None),
    (3, 4): ("pompous, slow, very pleased with himself", None),
    (4, 1): ("true story narrator, cannot believe it, amused", None),
    (4, 2): ("furious, out of breath, shouting", "<shout> Who hired a DRUMMER?!"),
    (4, 3): ("nervous, hopeful", None),
    (5, 1): ("true story narrator, grave, slow", None),
    (5, 2): ("stern politician giving an order", None),
    (6, 1): ("true story narrator, soft, relieved", None),
    (7, 1): ("true story narrator, quiet, simple", None),
    (7, 2): ("true story narrator, mysterious, intimate", None),
    (7, 3): ("uneasy, slowly noticing something awful", None),
    (7, 4): ("tiny, horrified", "<gasp> Oh no."),
}}
REEL = {"name": "dancing_plague", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
