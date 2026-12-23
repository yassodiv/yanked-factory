"""Self Checkout: a man wants to buy milk; the machine wants an employee. Two speakers. The last line is the first line."""
from kit import P, b, ding, main, np, person, poly, seg, SR, thing, thud, tone, wag, who

GREEN = "#2fb57a"


def machine(mood_light):
    parts = [P("tray", "rrect", 0.78, 0.62, 0.66, 0.1, "#dfe6f5", 2, r=0.3), P("trayleg", "rrect", 0.78, 0.3, 0.16, 0.58, "#8b93b5", 1, r=0.1),
             P("bagL", "rrect", 0.78, 0.88, 0.42, 0.46, "#f3d9a4", 3, r=0.08, detail=[seg(-0.25, 0.5, -0.25, 0.2), seg(0.25, 0.5, 0.25, 0.2)]),
             P("base", "rrect", 0, 0.5, 0.94, 1.0, "main", 4, r=0.12), P("stripe", "rrect", 0, 0.2, 0.94, 0.14, "accent", 5, r=0.05, shade=False),
             P("glass", "rrect", 0, 0.98, 0.84, 0.16, "#3a4478", 6, r=0.2), P("beam", "rrect", 0, 0.98, 0.56, 0.035, "#ff4a4a", 7, r=0.5, shade=False),
             P("slot", "rrect", -0.2, 0.62, 0.34, 0.07, "dark", 6, r=0.5, shade=False), P("pad", "rrect", 0.24, 0.62, 0.24, 0.24, "#4a5288", 6, r=0.15, detail=[{"type": "dots", "n": 6, "color": "#ffffff"}]),
             P("neck", "rrect", 0, 1.13, 0.2, 0.2, "#8b93b5", 3, r=0.1), P("head", "rrect", 0, 1.52, 1.04, 0.72, "second", 8, r=0.22, pivot="bottom", joint=wag(3, 0.5)),
             P("pole", "capsule", 0.4, 2.02, 0.05, 0.4, "#8b93b5", 2), P("lamp", "ellipse", 0.4, 2.24, 0.22, 0.24, mood_light, 3, shade=False)]
    return thing("Checkout", 2.3, 2.4, "front", "#f0f4ff", "#e2e9fb", GREEN, parts, face={"part": "head", "x": 0, "y": 0, "scale": 1.15, "style": "screen"}, rig={"type": "machine", "bob": 0.6, "idle": 1}, eyes="#5dffb0")


def shelves():
    """the shop behind them"""
    cols = ["#e5533d", "#ffc53d", "#4fb3ff", "#8b5fd6", "#35b88a", "#ff8fb3"]
    parts = [P("back", "rrect", 0, 1.75, 5.9, 3.5, "#c5d3f2", 0, r=0.02)]
    for r in range(3):
        y = 0.62 + r * 1.0
        parts.append(P(f"sh{r}", "rrect", 0, y, 5.9, 0.12, "#8b93b5", 3, r=0.1))
        for i in range(10):
            c, h = cols[(i * 2 + r) % 6], 0.42 + 0.1 * ((i + r) % 3)
            parts.append(P(f"i{r}{i}", "rrect", -2.6 + i * 0.578, y + 0.05 + h / 2, 0.44, h, c, 2, r=0.35 if (i + r) % 2 else 0.08, shade=False))
    return thing("Shelves", 6.0, 3.5, "front", "#c5d3f2", "#8b93b5", GREEN, parts, rig={"type": "none", "bob": 0, "idle": 0})


SHOP = {"set": "office", "mood": "day", "hero": {"id": "shelves", "char": shelves(), "x": 0, "z": -1.35, "h": 3.6}}
BASE = dict(build="average", height=1.02, hair={"style": "curly", "color": "#3a2418"}, bottom={"type": "pants", "color": "#3a4a86"}, shoes={"type": "sneakers", "color": "#ffffff"}, acc_color="#ffffff")
MILK = [P("milk", "rrect", 0.02, -0.12, 0.2, 0.3, "#ffffff", 2, anchor="handL", r=0.1), P("milkband", "rrect", 0.02, -0.14, 0.2, 0.1, "#4fb3ff", 3, anchor="handL", shade=False),
        poly("milktop", [(-0.08, 0.03), (0.12, 0.03), (0.07, 0.13), (-0.03, 0.13)], "#4fb3ff", 1, anchor="handL")]
DAN = person(**BASE, facial_hair="stubble", top={"type": "hoodie", "color": "#ff7a3d"}, parts=MILK)
STAFF = person(**BASE, facial_hair="stubble", top={"type": "tshirt", "color": "#ffffff"}, headwear={"type": "cap", "color": GREEN}, eye_style={"whites": "#ffecec", "lids": "droopy", "veins": True},
               parts=[poly("apron", [(-0.17, 0.0), (0.17, 0.0), (0.25, -0.66), (-0.25, -0.66)], GREEN, 3, anchor="torso", r=0.1), P("tag", "rrect", 0.09, -0.13, 0.15, 0.08, "#ffffff", 4, anchor="torso", r=0.2)])


def dan(x, staff=False):
    return who("dan", STAFF if staff else DAN, x, "am_fenrir", 1.1, "#ff7a3d", "Dan")


def till(x, light=GREEN):
    return who("till", machine(light), x, "af_nova", 1.1, GREEN, "Checkout")


SCENES = [
    {**SHOP, "music": "sneaky", "hook_title": "He just wanted MILK", "cast": [dan(-0.72), till(0.62, "#ff4a4a")], "beats": [
        b("till", "Unexpected *item* in the bagging area.", face="squint", look="other", cam="two", react="confused"),
        b("dan", "That's my *hand*.", action="wave", face="bored", cam="close"),
        b("till", "Please *bag* your hand.", face="happy", cam="two", react="shock"),
        b("dan", "I just want to buy *milk*!", action="angry", face="angry", cam="close"),
        b("till", "Please wait for a *human*.", face="bored", cam="over", react="squint"),
        b("dan", "There *are* no humans here!", action="shrug", face="worried", look="around", cam="two"),
        b("till", "*Correct*.", face="smug", look="camera", cam="face", pause=0.35, react="scared"),
    ]},
    {**SHOP, "music": "tense", "cast": [dan(-0.72), till(0.62)], "beats": [
        b("dan", "Okay. I'll scan it *myself*.", action="talk", face="tired", cam="two", react="greedy"),
        b("till", "Good. Would you like to leave a *tip*?", face="happy", cam="close", card="Tip: 25%", react="rage"),
        b("dan", "For *who*?! I did all the work!", action="angry", face="rage", cam="close"),
        b("till", "Yes. You're very *good* at it.", face="smug", look="camera", cam="face", pause=0.35, react="scared"),
    ]},
    {**SHOP, "music": "tense", "cast": [dan(-0.72, True), till(0.62)], "beats": [
        b("till", "Your shift ends at *nine*.", face="happy", cam="two", react="shock", card="Welcome to the team"),
        b("dan", "My *what*?!", action="surprised", face="scared", cam="close"),
        b("till", "Smile, Dan. *Customer*.", face="squint", cam="over"),
        b("dan", "Unexpected *item* in the bagging area.", face="tired", look="camera", action="idle", cam="close", pause=0.4),
    ]},
]


def beep(f=1150, d=0.13):
    return tone([(f, 1), (f * 2, 0.25)], d, 9)


def sfx(m):
    m.put(beep(), m.at(1, 1) - 0.2, 0.3)
    m.put(beep(520, 0.3), m.at(1, 3) - 0.25, 0.25)
    m.put(thud(), m.at(1, 7) - 0.1, 0.4)
    m.put(beep(), m.end(2, 1) - 0.05, 0.3)
    m.put(ding(), m.word(2, 2, -1), 0.25)
    m.put(thud(), m.at(2, 4) - 0.1, 0.35)
    m.put(thud(), m.cut(3), 0.5)
    m.put(beep(), m.end(3, 4) + 0.05, 0.3)


GEMINI = {"voices": {"till": "Kore", "dan": "Fenrir"}, "calm": {(1, 7), (2, 4), (3, 4)}, "lines": {
    (1, 1): ("automatic shop machine announcement, polite, cold, even", None),
    (1, 2): ("annoyed customer, flat", None),
    (1, 3): ("automatic shop machine announcement, polite, cold, even", None),
    (1, 4): ("losing patience", "I just want to buy MILK!"),
    (1, 5): ("automatic shop machine announcement, polite, cold, even", None),
    (1, 6): ("looking around, starting to get scared", None),
    (1, 7): ("a machine, quiet, slow, sinister, pleased", None),
    (2, 1): ("tired, giving up", "<sigh> Okay. I'll scan it myself."),
    (2, 2): ("machine voice, bright, fake friendly", None),
    (2, 3): ("outraged, shouting", "<shout> For WHO?! I did all the WORK!"),
    (2, 4): ("a machine, quiet, slow, sinister, pleased", None),
    (3, 1): ("machine voice, bright, fake friendly", None),
    (3, 2): ("horrified", "<gasp> My WHAT?!"),
    (3, 3): ("machine, quiet, a threat", "<whispers> Smile, Dan. Customer."),
    (3, 4): ("broken man copying a shop machine, dead inside, monotone", None),
}}
REEL = {"name": "self_checkout", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
