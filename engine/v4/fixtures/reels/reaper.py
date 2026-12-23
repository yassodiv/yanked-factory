"""Hard Stop: Death comes for Greg, but Greg has a meeting. Two speakers."""
from kit import P, b, ding, main, person, poly, thud, who

ROBE = "#4a4f7c"
GREG = person(build="average", height=0.98, hair={"style": "bald", "color": "#7a5230"}, glasses="square", facial_hair="stubble", top={"type": "shirt", "color": "#8fc7f2"},
              bottom={"type": "pants", "color": "#6b5a48"}, shoes={"type": "shoes", "color": "#4a3426"}, acc_color="#e5273b",
              eye_style={"whites": "#ffe9e4", "lids": "heavy", "veins": True},
              parts=[poly("tie", [(-0.05, -0.02), (0.05, -0.02), (0.08, -0.36), (0, -0.44), (-0.08, -0.36)], "#e5273b", 3, anchor="torso", r=0.1),
                     P("mug", "rrect", 0.03, -0.1, 0.18, 0.2, "#ffffff", 2, anchor="handL", r=0.15), P("mugline", "rrect", 0.03, -0.1, 0.18, 0.05, "#2fa36b", 3, anchor="handL", r=0.1, shade=False),
                     P("ear", "rrect", 0.36, 0.0, 0.1, 0.2, "#38406b", 5, anchor="head", r=0.6), P("mic", "capsule", 0.27, -0.17, 0.24, 0.04, "#38406b", 5, rot=-28, anchor="head", shade=False)])


def death():
    return person(build="slim", height=1.12, hair={"style": "none", "color": ROBE}, top={"type": "tshirt", "color": ROBE, "sleeves": "long"}, bottom={"type": "pants", "color": ROBE},
                  shoes={"type": "shoes", "color": ROBE}, acc_color="#9fb4ff", eye_style={"whites": "#20244a", "pupil": "#8fe3ff", "glow": True},
                  parts=[P("hoodback", "ellipse", 0, 0.05, 1.02, 1.02, ROBE, -2, anchor="head"),
                         poly("hoodtop", [(-0.46, 0.08), (-0.38, 0.4), (-0.02, 0.62), (0.38, 0.4), (0.46, 0.08), (0.3, 0.26), (0, 0.33), (-0.3, 0.26)], ROBE, 4, anchor="head", r=0.3),
                         poly("robe", [(-0.24, 0.1), (0.24, 0.1), (0.44, -0.84), (0.26, -0.78), (0.1, -0.88), (-0.1, -0.78), (-0.28, -0.88), (-0.44, -0.8)], ROBE, 1, anchor="torso", r=0.12),
                         P("rope", "rrect", 0, -0.32, 0.5, 0.07, "#d9c08a", 2, anchor="torso", r=0.5),
                         poly("noseL", [(-0.015, 0.03), (-0.055, -0.05), (-0.012, -0.04)], "#20244a", 3, anchor="face", shade=False),
                         poly("noseR", [(0.015, 0.03), (0.055, -0.05), (0.012, -0.04)], "#20244a", 3, anchor="face", shade=False),
                         P("shaft", "capsule", 0.23, 0.38, 0.06, 1.5, "#c98a4b", -1, rot=20, anchor="handR"),
                         poly("blade", [(0.42, 1.12), (0.56, 1.2), (0.78, 0.98), (0.84, 0.52), (0.7, 0.8), (0.5, 0.94)], "#dfe8f7", -0.5, anchor="handR", r=0.15)])


def greg(x):
    return who("greg", GREG, x, "am_michael", 1.1, "#8fc7f2", "Greg")


def reaper(x):
    return who("death", death(), x, "am_onyx", 1.0, "#9fb4ff", "Death")


ROOM = {"set": "office", "mood": "night", "props": [{"name": "office_chair", "x": -1.75, "y": 0.7, "rot": 25}]}
SCENES = [
    {**ROOM, "music": "tense", "hook_title": "Death came. Greg had a meeting.", "cast": [greg(-0.88), reaper(0.62)], "beats": [
        b("death", "Greg. Your *time* has come.", action="point", face="rage", look="other", cam="close", react="bored"),
        b("greg", "I don't see an *invite*.", action="shrug", face="bored", cam="two", react="shock"),
        b("death", "I am *Death*.", action="angry", face="rage", cam="low", look="camera"),
        b("greg", "Okay, Death. I have a hard stop at *three*.", action="talk", face="tired", cam="close"),
        b("death", "*Everyone* has a hard stop, Greg.", face="smug", look="camera", cam="face", pause=0.3, react="squint"),
    ]},
    {**ROOM, "music": "sneaky", "cast": [greg(-0.88), reaper(0.62)], "beats": [
        b("greg", "Could this be an *email*?", action="think", face="squint", cam="two", react="angry"),
        b("death", "I sent *signs*! The chest pain! The eye *twitch*!", action="angry", face="angry", cam="close", react="confused"),
        b("greg", "Oh. That all went to *spam*.", action="shrug", face="bored", cam="over", react="shock"),
        b("death", "When did you last see the *sun*?", action="think", face="worried", cam="close"),
        b("greg", "Is that a *client*?", face="confused", cam="face", look="other", pause=0.25, react="sad"),
        b("death", "Greg. You're already *dead*.", face="sad", cam="over", action="sad"),
        b("greg", "No. I'm on *salary*.", face="tired", look="camera", cam="close", react="sob"),
    ]},
    {**ROOM, "music": "chill", "cast": [greg(-0.88), reaper(0.62)], "beats": [
        b("death", "Fine. I'll come back *later*.", action="wave", face="tired", cam="two", react="happy"),
        b("greg", "Great! I'll send an *invite*.", action="point", face="happy", cam="close", card="Weekly sync"),
        b("death", "*Weekly*?!", action="surprised", face="scared", cam="face", react="smug"),
        b("greg", "Every Monday. No end *date*.", action="nod", face="smug", cam="two", card="Repeats: forever", react="sob"),
        b("death", "Just take *me*.", action="facepalm", face="sob", look="camera", cam="close", pause=0.4, react="laugh"),
    ]},
]


def sfx(m):
    m.put(thud(), m.at(1, 1) - 0.15, 0.55)
    m.put(thud(), m.at(1, 3) - 0.1, 0.45)
    m.put(thud(), m.at(2, 6) - 0.1, 0.3)
    m.put(ding(), m.word(3, 2, -1), 0.28)
    m.put(ding(), m.word(3, 4, -1), 0.28)


GEMINI = {"voices": {"greg": "Umbriel", "death": "Algenib"}, "calm": {(1, 5), (2, 5), (3, 5)}, "lines": {
    (1, 1): ("the voice of Death: deep, slow, terrifying", None),
    (1, 2): ("exhausted office worker on a call, not even looking up, flat", None),
    (1, 3): ("thundering, furious, enormous", "<shout> I am DEATH."),
    (1, 4): ("polite, busy, tired, corporate", None),
    (1, 5): ("quiet, dark, pleased with himself", None),
    (2, 1): ("polite corporate suggestion", None),
    (2, 2): ("losing his temper, frustrated", "I sent SIGNS! The chest pain! The eye TWITCH!"),
    (2, 3): ("mild, not interested", "Oh. That all went to spam."),
    (2, 4): ("the monster is starting to worry about him, softer", None),
    (2, 5): ("sincerely confused, thinking hard", None),
    (2, 6): ("gently, like a doctor with terrible news", "<sigh> Greg. You're already dead."),
    (2, 7): ("completely flat, dead inside", None),
    (3, 1): ("giving up, tired", "<sigh> Fine. I'll come back later."),
    (3, 2): ("suddenly bright, cheerful corporate voice", None),
    (3, 3): ("horrified, voice cracking", "<gasp> WEEKLY?!"),
    (3, 4): ("calm, pleasant, cruel without knowing it", None),
    (3, 5): ("broken, begging, almost crying", "<sob> Just take ME."),
}}
REEL = {"name": "hard_stop", "gemini": GEMINI, "scenes": SCENES, "sfx": sfx}
if __name__ == "__main__":
    main(REEL)
