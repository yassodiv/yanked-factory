# Reverse-engineering: "master-animated-shorts" (third-party Claude skill)

Source studied (read only, nothing run): `D:\Upgrade Claude Animation-20261218T181015Z-1-001\Upgrade Claude Animation\master-animated-shorts\`.
Purpose: borrow ideas, not code. The skill's licence forbids redistribution, so this file describes mechanisms in our own words.
Short identifiers, numbers and hex colours are quoted because they are facts we may want to match.

Files read in full: `SKILL.md`, `README.md`, `brand.example.json`, `LICENSE.md`, `acting/ACTING.md`, `acting/LOOK_MOTION.md`,
`light-kit/LIGHT.md`, `nature/NATURE.md`, all three `templates/*.md`, `audit/README.md`, `source/README.md`,
`source/PRODUCTION_BRIEF.md`. Code skimmed: `draw.ts`, `cast.ts`, `chars.ts`, `lookmotion.ts`, `cues.ts`, `Scene.tsx`,
`world.tsx`, `lightkit.tsx`, `props.ts`, `envkit.tsx`, `lookworld.tsx`, `seakit.ts`, `Video.tsx`, every `tools/*` header,
`tighten3.py`, `transcribe.py`, `mix.py`, `facecheck.mjs`, `track_head.py`, `camo-tree/tools/gen_take.mjs`, `camo-tree/src/story.tsx`,
`front.tsx`, `geo.ts`, `tex.ts`. Images looked at: `face_kit.jpg`, `film_faces.jpg`, `demo_sheet.jpg`, `camo_tree_v1_sheet.jpg`,
`four_changes.jpg`, `by_time_of_day.jpg`, `new_wide_all.jpg`, `trees_by_environment.jpg`.
The PDF guide could not be rendered (no PDF tool on this machine); see section 13.

---

## 0. One-paragraph summary

It is a long rulebook (SKILL.md, 715 lines) plus a working Remotion + three.js example film. Claude writes the story,
then hand-codes every film in TypeScript: a timing "contract" file, an acting file, a set file and costume code.
Characters are **2D paintings drawn with the HTML canvas API at run time**, uploaded as textures onto flat cards that stand in
a real lit 3D world. A custom shader lights those flat cards as if they were round, adds a rim outside the ink and lets them
cast real shadows. Everything is a pure function of time `t`, so frames render in any order. Quality comes from many numeric
rules (measured off five viral reference shorts) and from automatic checks (picture overlap audit, camera-in-wall check,
face timing check, head-stillness tracker, loudness), plus repeated rounds of contact-sheet stills that Claude looks at.

---

## 1. What the skill is, and the pipeline end to end

**What it is:** a writer/director skill for vertical shorts of 40-65 s (up to 3 min for "Build Chain"). Core idea: a strange
object or rule looks stupid, something hidden makes it brilliant or terrible, and the viewer stays to find out.
Core look: "simple characters, expensive-looking worlds, a camera that almost never stops".

**Order of work (Claude must show each step in chat):**

| # | Stage | Input | What Claude decides | Code that runs | Output | Checks |
|---|---|---|---|---|---|---|
| 0 | Identity | `brand.json` | If missing or empty: run the intake (section 11 below) | none | `brand.json` | Read back answers in one paragraph |
| 1 | Topic check | User topic | Real mechanism (must pass 4 of 6 tests) or "imagined scenario"; facts with sources; what is invented | Browser research | Topic note | Honesty rules |
| 2 | Hooks | Topic | Three hooks, pick the shortest that still creates curiosity | none | 3 hooks + pick | Hook rules (section 2) |
| 3 | Beat sheet + script | Story type | Beats, word counts, lines | none | Script table (time, beat, line) | Turn timing, rule of three, closer |
| 4 | Voiceover direction | Script | Emotion tag per line | TTS (ElevenLabs adapter optional) | Directed text, take, word timings | Transcribe vs script, word for word |
| 5 | Shot list | Script + timings | Per shot: visible light, camera start/end, transition, face, gag/sign, caption risk, sound | none yet | Shot list table | One visible light per shot |
| 6 | Sound + captions plan | Shot list | Sound cue list tied to words | later `mix.py` | Cue list | Licences |
| 7 | Final checklist | Everything | Pass/fail each item, fix failures | all tools | Checklist report | ~45 items (section 9) |

**For a finished video (the "v4 production method"), the build loop is:**
1. Copy `PRODUCTION_TEMPLATE_v4.md` to the project as `PRODUCTION_BRIEF.md`; copy the environments template as `SETS.md`.
2. Research 2-4 real web references per set and per hero object (museum, archive, product photos); log URLs and the details
   to match before modelling anything.
3. Write `cues.ts` (word anchors, cuts, set coordinates, palettes per shot, camera keys), `cast.ts` (who stands where with which
   face), `chars.ts` (costume specs), `world.tsx` (the set), `story.tsx` (props in hands).
4. Render stills of every shot (start, middle, end of moving shots) with `tools/stills.mjs`, contact-sheet them with Python/PIL,
   look at them, log problems and fixes in the brief. Repeat until a round finds nothing.
5. Run checks: picture overlap audit (`audit.mjs`, ~20 min per film), `overlap_check.ts`, `cam_check.ts`, `facecheck.mjs`,
   head tracker.
6. Sound in Python: dump cues to JSON, find fast camera moves, `mix.py` builds score + effects + beds around the voice.
7. Final render in the background: `<Title>_<voice>_v<N>.mp4`, h264 crf 17, AAC 256k, `--gl=angle`; never overwrite.
8. Probe specs, measure loudness with ffmpeg `ebur128`, sample frames across the film and compare each to what is said.
9. Show the video in chat; write `<Title>_v<N>_NOTES.md` (brief, topic check, sources, hooks, titles, script, honesty note,
   checklist).

**"Reference reels":** none needed. If the user gives one, break it down shot by shot, write a gap list (have / missing /
skip on purpose), and turn its numbers (cut rate, scatter density) into overrides. Never copy its story, characters or frames.

**Deliverables list (section 12 of SKILL.md):** topic check; 3 hooks + pick; 3 titles; script table; directed voiceover
text; character cards; world bible with a set sheet per location and an effect sheet row per physical event; shot list
(Time | Narration | Visible light source | Camera start to end | Transition out | Character and expression | In-world gag or
sign | Caption risk | Sound); sound cue list; honesty note; production brief.

---

## 2. Story system

### Topic check
- **Real-mechanism story:** go ahead only if at least 4 of these are true: a real hidden mechanism exists; it can be shown as
  an object or place; it looks wrong at first glance; the strangeness fits one jargon-free sentence; a non-expert feels
  clever getting it; the core fact is verifiable. Then state: hidden mechanism, what looks wrong, verified facts with
  sources, what is invented.
- **Imagined scenario:** "what if" stories skip the check. Frame as imagined in the script ("What if...", "Imagine..."),
  keep real facts correct, list inventions in the honesty note.
- **Honesty:** never present drama as history; flag legends ("the story goes"); leave real people unnamed when heavily
  dramatised; never retell another creator's video.

### Story types

| Type | Name | Length | Person / tense | Hook formula |
|---|---|---|---|---|
| A | Ridiculed Genius | 60-65 s | "he", past | A (strange act + stakes) |
| B | Inside the System | 45-60 s | "you", present | B (flat contradiction) |
| C | Weird Recipe | 35-40 s | "you", present | "do this odd thing, get a big result" |
| D | Escalating Trickster | 60-100 s | "he", past | C (status mismatch) |
| E | Build Chain | 60 s or 2-3 min | "you", present | D (too-simple start) |

Word counts assume ~215 wpm for 60 s.

**Type A beats (s / words):** 0-5 hook 18; 5-7 ridicule 8; 7-11 rules 15; 11-14 opposition 12; 14-18 false result 15;
18-25 worse ridicule (nickname) 25; 25-29 exile 15; 29-33 trigger (time cue + 3-step escalation) 15; 33-40 warning ignored
(one mocking line) 25; 40-44 payoff 12; 44-55 mechanism (go inside) 40; 55-60 closer 20. Option: drop the mechanism beat.

**Type B:** 0-4 contradiction hook 15; 4-12 "Imagine" 30; 12-19 offer/attempt 25; 19-23 false good 12; 23-35 evidence list of
three 45; 35-42 false hope or clue 25; 42-47 turn with time cue 18; 47-57 reveal of the rule/loophole 35; 57-60 dry closer 10.

**Type C:** 0-4 hook 15; 4-12 recipe (2-3 steps) 30; 12-19 the weird part 30; 19-23 authority (honest wording) 12;
23-31 science (real term once) 30; 31-38 closer that twists the hook's own words 25.

**Type D (shares of 100 s):** 0-4% hook 14; 4-32% repetition, three rounds 100; 32-36% open loop 14; 36-59% escalation with
higher-status opponent 82; 59-71% the ask 43; 71-90% twist 68; 90-100% double twist / status reversed 36.

**Type E Build Chain** (own template): engine is *simple act, "But" problem, "So you" fix with one hard number, "That's the
___.", repeat, fixes feed each other, back to the simple act.* Rules: 6-10 real problems; at least 2-3 caused by earlier
fixes and 1 by success; never the same problem type twice in a row (menu: containment, waste, cost, pests, loss, climate,
time, predator, scale); one checkable number per fix; tag line on about half the links; one "double-tap" (a fix that needs
its own fix); threat at 60-75%; one warm reward beat after it; loop closer names every part and calls back to the hook.
60 s plan: hook+first fix 0-8 s/30 w, link 8-16/30, self-caused link 16-23/25, link 23-31/30, threat 31-40/30,
reward 40-47/25, loop closer 47-60/45. Picture plan: one master diorama that grows after every fix; numbers live on
in-world thermometers/rulers/signs; the threat is the only dark scene; first frame may show the finished system.

**Rules for every type:**
- Something goes the wrong way at 25-50% (false alarm, lost race, fake paradise).
- The turn lands at 50-70%, opened by a calm time cue (a night, a season, a weekday). D's twist at 71-90%; E's threat at 60-75%.
- One rule-of-three in objects.
- Withhold the technical term until late, or drop it.
- Deliver the promised answer, in words or pictures.
- Stop hard: last line under 15 words, quotable; the last word lands within 1.2 s of the end; no CTA, no end card.

### Hook rules
- One sentence, finished by 2-6 s, under 20 words. No intro, greeting, channel name or "did you know".
- Must hold one strangely specific detail (a number, material or body part), no technical term, no answer; a stranger
  should ask "wait, why?".
- Formulas: A strange act + stakes; B flat contradiction; C status mismatch with an exact number; D too-simple start.
- Line 2 re-grounds ("You see," / "Imagine").
- Visual: frame 1 already shows the strange thing, camera already moving, no fade from black; object before person; a face
  or key object huge within ~3 s; ideally frame 1 secretly shows the ending.
- Write three, pick the shortest that still creates curiosity.

### Script voice
- Short plain words, average 11-17 words per sentence, none over 26.
- Turns start with But, Then, So, Now, You see, Meanwhile, Instead.
- Concrete details (numbers, days, materials, prices). Dry understatement, then keep moving.
- One or two short mocking lines in character; plant a nickname or insult that returns later.
- Banned: "did you know", "in this video", "let's dive in", "fascinating"; explaining a joke the picture tells; asking for
  likes or follows.

### Titles
About 4-7 words, an object plus a tension, never the mechanism. Patterns: "The [X] That [Verb] [Y]", "Why [Common Belief]
Don't Work", "The [X] Nobody Wants in [Place]", "[X] vs [Y]", "How [Odd Cause] [Effect]". Three titles per film.

---

## 3. Voiceover

| Setting | Target |
|---|---|
| Speaker | One narrator for everything, including dialogue |
| Persona (default) | American, young adult male, warm, conversational, "telling a friend something wild" |
| Pace | 200-230 wpm (demo placeholder timings use 202-215) |
| Pitch | Wide, swinging more than an octave; never flat |
| Pauses | Almost none; short beat only at the turn and before the closer |

**Direction:** every line gets an emotion. On tag-based TTS (ElevenLabs v3) the tags go inline in square brackets
(e.g. confident fast storyteller for the hook, amused for the crowd, dry/playful for setups, mocking for the taunt, low and
slower for the turn, quiet and chilling for the key question, low/steady/slow for the closer). Tags must describe something
audible. Capitals stress a word. On providers without tags: use their per-line style controls or split the take by emotion.
No real creator voice clones.

**Provider handling:** provider, voice name/id, model, accent, persona, language all come from `brand.json`. The optional
adapter `gen_take.mjs` posts the whole directed script in one request to ElevenLabs' "with timestamps" endpoint (model
default `eleven_v3`, stability 0.5, similarity 0.75), saves the mp3 plus the character alignment JSON, reads the key and voice
id from the project's `.env`, and refuses to overwrite an existing take so a re-run never pays twice. Two more scripts list
and re-download past takes from history for free.

**After generating (post-processing pipeline):**
1. Transcribe with faster-whisper `small.en` (CPU, int8, word timestamps), passing rare script words as the initial prompt.
   Compare word for word with the script; re-transcribe any gap alone.
2. `tighten3.py`: find real silences with ffmpeg `silencedetect` (-36 dB, 0.06 s), shrink each from its middle to a target
   (0.09 s after sentence punctuation, 0.04 s otherwise, longer hand-set pauses before the turn/reveal/closer, 0.02 s guard
   so consonants are kept, 6 ms fades), then `atempo` stretch to pace. Word times are mapped through the cuts and stretch.
3. Find phrase edges from the audio level, not the TTS alignment (alignment can be 100-200 ms late and clip a first
   consonant).
4. Re-transcribe after every trim and speed change. Then captions, camera and sound all read the final word timings.

**Removing a phrase later:** cut it from the clean voice file at silences (5 ms fades, ~0.1 s pause left), blank those words
in the timing file (keep the slots), shift later words earlier, re-space anything tied to them, rebuild music/effects,
re-render, re-transcribe. So the clean voice and all stems are always kept.

---

## 4. Character system

### How characters are drawn (the key technical answer)
- **2D painted card in a 3D world.** Each character is painted with the browser canvas 2D API (`drawChar` in `draw.ts`)
  into a 448x576 canvas, **at 2x** (896x1152) so lines stay crisp near the lens. The body rig lives in a 256x384 "body space"
  inside that canvas, with margins so props can stick out.
- The canvas becomes a three.js `CanvasTexture` on a flat plane (`LitCard`) that turns to face the camera (yaw) and stands
  at the actor's feet. Scale: 220 canvas px per metre (`PX`), so a character is about 1.8 m tall.
- **Re-painted per frame only when the pose changes:** pose numbers are rounded to 0.25 steps and the whole spec is used
  as a cache key; up to ~40 textures are cached (~5 MB each).
- **Lighting of the flat card** (custom shader): it estimates a soft "pillow" normal from the blurred alpha silhouette (16
  directions, three blur radii), so light wraps around the edges as if the card were round. Up to 4 lights; each adds
  wrap-diffuse light, warms the ink where light is strong, and draws a **rim**: the silhouette is sampled again, offset
  toward the light, minus itself, giving a crescent of light colour outside the outline. Brightness is soft-capped at 0.8
  so a lit face never crosses the bloom threshold (eyes never fog). A gain meters the lead to a target `level`.
- **Real shadows:** each card has an invisible twin turned toward the main shadow light, with the cut-out alpha test on its
  own material, so the true silhouette casts a shadow on walls and ground. Plus a violet contact pool under the feet.
- **Baked shade:** the lilac face shade and a body multiply-gradient sit on the side away from the strongest light
  (`lightSide()` picks the side per frame).
- **Seen from above** the card tilts back toward the lens (`tilt = clamp((pitch - 0.25) * 0.75, 0, 0.75)`), capped at 0.06
  rad in narrow spaces.

### How costumes and props are made
- **Parametric data + code.** A character is a big flat spec object (`CharSpec`): colours (`coat`, `trousers`, `accent`,
  `hatCol`), `hat` enum (~37 hats), `outfit` enum (~35 outfits), `propL/propR` enum (~100 props), face enums, pose numbers,
  shape enums, and many one-off flags.
- But each outfit/hat/prop is a **hand-written canvas drawing branch** inside `draw.ts` (2,000 lines). New costumes are
  **code Claude writes per film**, either as a new branch or as a "kit" file (`seakit.ts`, `genie.ts`, `acw.ts`,
  `mongol.ts`) with an `isX(spec)` test, a body pass and a hat pass, hooked into the painter. The kits carry comments with
  the real reference sources (archive photo ids) used to design them.
- Costume detail is drawn by hand: weave/twill strokes, pleats, hem bands, stitched dashed lines, creases with bright oily
  edges (oilskin), buttons, belts, puttees wound in spirals, hobnails on soles. Rule: lead costumes must be period-true and
  layered, never "plain coat + apron".
- **Props held in hand:** small props are painted on the card at the mitten. Larger 3D props are placed in world space at
  the mitten's computed position (`handWorld`: shoulder at body x 90/166, y 220, arm length 80 px, mapped through the card's
  yaw and scale). Animals and babies are separate painted sprites (`props.ts`: cow, horse, baby textures) with their own
  shadow twins.
- **Set props** are three.js geometry built in code (barrels, crates, nets, rope coils, lobster pots, rocks, trees) with
  procedural canvas textures + bump; signs and papers are canvas textures with real readable text (Open Sans).

### Body plan (locked; only costume changes)

| Part | Spec |
|---|---|
| Head | 35-46% of height (rig: radius 80 px, head 160 of ~400 px total = 40%). Never a circle: superellipse shapes `bean` (wide crown, flatter jaw), `squircle`, `egg` (plus `round`), tilted a few degrees (`headTilt` ~±0.05 rad). Fill flat off-white **#FCF9F4** |
| Face shade | Lilac-grey **#E2D3DB**, outer ~15-20% on the side away from the key light, curling under the jaw, made by filling the head with the shade then laying a blurred, offset lit head over it |
| Body | Narrow, about 0.6 of head width, attached under the head with **no neck**. Shapes `barrel`, `bell` (flared coat), `bean`, `stout`. Clothes painted on; baked multiply shade across the width with the dark edge around x0.68 (to rgb 168,172,180) |
| Legs | Long and thin (128 px, about 0.8-0.9 head diameters), curved strokes 8.5 px; knees bend outward when the hips dip; feet planted |
| Limbs | "Noodle" Bezier strokes, never straight: elbows bow out ~20 px at r=80; legs have a slight S; bend animates with pose |
| Hands | Small round dark mittens |
| Outline | Warm near-black brown **#160C0E**; ~8 px on the head (0.1 r), 8.5 px body and limbs; **heavier at the bottom** (stroked twice, second pass offset down-right by ~1.2/2.8 px); inner details solid line colour, never grey transparency |
| Night option | A faint dark separation ring round the head (1.08 r, alpha 0.25, blurred) on dark backgrounds |

### Face kit (r = 80 px)
- Eyes sit 11 px above centre, 24 px either side.
- **Eye types:** `half` (default, locked: flat-topped half-oval 12.4 x 16.5 hanging under the brow; bored/smug resting face),
  `dot` (upright oval 10.2 x 13.6 with a 2.6 px white catchlight), `ring` (white disc r 19.5, outline 4.5, pupil 5.6: shock),
  `arc` (happy), `line` (squint/blink), `shut` (`> <` belly laugh/sob), `sparkle` (gold star: greed), `wedge` (wink,
  untested). Arc/line/shut strokes 7.5 px. Eyes shift sideways with `look` (x7 px).
- **Brow:** a tapered filled stroke ~42 px long, 2.2 px at the tips to ~11.6 px in the middle, slight arch. Sits 15 px above
  a half eye, 24 above a dot, 32 above a ring. `brow` value tilts it: positive = angry (inner ends down), negative = worried.
- **Mouth:** 24 px below centre, all shapes scaled 1.32x. `line` = small leaf (pointed ends, fuller underside); `smirk` =
  tilted short leaf; `o`; `open` (dark red **#6A1E2C**, tongue **#E0708A**, strip of teeth on the wide one); `squiggle`
  (worry); `teeth` (white grid: biting/rage); `grin`; `smile`; plus `yawn`, `chew`, `laughHold`.
- **Accents:** stubble, mustache (two ellipses), beard styles, sweat drop, rage steam, blush, tears.
- Hats must start high enough to keep brows on skin (ring-eye brows sit highest and still slip under some hats).

**The 19 moods** (eyes / mouth / brow / headRot rad / headDY px / look, turn / extra):

| Mood | Eyes | Mouth | Brow | headRot | headDY | look / turn | Extra |
|---|---|---|---|---|---|---|---|
| Smug | half | smirk | 0.25 | -0.16 | -2 | 0.45 / 0.15 | |
| Proud | half | grin | -0.25 | 0.22 | -4 | 0.25 / 0 | lean -0.04 |
| Devious | half | teeth | 0.55 | -0.12 | 5 | 0.1 / -0.05 | lean 0.12 |
| Greedy | dot | grin | 0.35 | -0.24 | 7 | -0.7 / -0.3 | lean 0.1 |
| Gloating laugh | arc | open | -0.2 | -0.28 | -6 | 0 / 0 | body bounce 3 px |
| Worried | dot | line | -0.45 | 0.14 | 4 | -0.85 / -0.3 | |
| Alarm | ring | o | -0.4 | -0.1 | -4 | -0.8 / -0.25 | lean -0.05 |
| Shock | ring | open | -0.7 | -0.3 | -6 | -0.6 / -0.15 | sweat, arms up, stretch 0.06 |
| Gulp | dot | squiggle | -0.55 | 0.12 | 6 | eyes snap threat/lens every 7 f | |
| Rage | half | teeth | 0.65 | -0.22 | 3 | | steam, squash -0.04 |
| Brave | half | line | 0.4 | -0.2 | -5 | 0.3 / 0 | |
| In love | arc | grin | 0 | 0.26 | -3 | | blush, lean 0.1 |
| Defeated | half | line | -0.55 | 0.26 | 8 | | arms hang, lean 0.06 |
| Tender | arc | smile | -0.15 | 0.2 | 3 | -0.5 / -0.25 | |
| Beaming | dot | grin | -0.35 | -0.14 | -3 | 0.35 / 0.15 | blush |
| Belly laugh | shut | open | -0.3 | -0.22 | -5 | | blush, bounce |
| Suspicion | dot | line | 0.15 | -0.04 | 0 | 0.85 / 0.35 | |
| Scowl | half | squiggle | 0.6 | 0.16 | 5 | 0.8 / 0.3 | |
| Outrage | ring | open | -0.6 | -0.26 | -6 | 0.6 / 0.2 | arms up, lean -0.08 |

Plus "greed" (sparkle eyes, grin, brow -0.35, tilt 0.24, headDY -5, blush) and an untested wink. The face kit picture shows
all of them on one head; they read clearly at thumbnail size.

### Acting rules (ACTING.md)
1. One feeling per phrase; nameable in one word.
2. A face changes on **one frame**, 0-3 frames after its word starts; eyes, brows and mouth all together; never blended.
3. Hold 8-30 frames; a resting mood up to ~90; only wind-ups, hits and pre-beat flickers are shorter than 8.
4. **The head moves with every face change** (tilt, dip/lift or turn). Tilt 0.12-0.30 rad (7-17°); big beats up to 0.4;
   alternate tilt direction between beats. "Only the face changing looked like stickers."
5. Brows carry the feeling: thick, always on skin, hard tilts.
6. A mouth moves only when that character makes a sound the viewer hears. Under narration it stays still (or a held
   squiggle for nerves). Own line/laugh: new shape every 1-2 frames from 4-5 drawings, closed frame every ~5.
7. Face about a third of frame height on its beat, whole head in frame.
- **Beat run shape:** confident, more confident, biggest laugh, first doubt, shock, gulp ("build up before you knock them
  down"). Helpers: `beats()` (face windows that start exactly where the last ends), `flick` (2-3 quick faces of 0.08 s
  ending on the beat, at most one per big beat), `beat` (2-frame wind-up, ~0.12 s hit, ~0.18 s follow-through), `glance`
  (eyes jump and return, never slide).
- **Pose:** whole-body `lean` (radians about the hips), `bodyX/bodyY`, `sq` (squash/stretch), `headRot/headDX/headDY`,
  arm angles and bends, `legBend`. **Ducks and flinches go into the pose, never into the feet position** (`pos.y` only
  changes for jumps, falls, climbs).
- **Shot number in every character id** (`sailor2`) so the motion filter never blends across a cut.
- **Background characters:** react 2-5 frames after the lead with a small change; always busy with a prop; no mouth flaps.
- **Mistakes list:** one-frame face leaks from gaps between windows; face beats played off-screen or behind smoke; faces cut
  by the frame edge; twitching (too many changes); sticker faces with no head tilt; hidden brows under hats; sobbing with no
  sob in the mix; springy motion; cards leaning into walls; props through floors; a duck that sank the feet.

### Hero marker, extras, host, consistency
- One hero marker per story (a hat or colour) that never changes, so the hero reads in wides (demo: the only yellow is the
  sailor's sou'wester).
- Extras are recoloured copies. One species only, no realistic humans. Animals and machines may be more detailed.
- A design language, not a recurring cast: each film casts new people, except the optional host from `brand.json`.
- Line weight and colour never change; head shape varies between characters but is fixed per character.
- **Character card** per character: name, role, hero marker, costume, hex for head/body/accent/line, default expression,
  signature expression. Host card fields come from `brand.json`; its head colour and line colour stay locked.

---

## 5. Motion (LOOK_MOTION.md + `lookmotion.ts`)

The rule under everything: **hold, accent, drift, hold.** Measured on four reference shorts at 30 fps with a head tracker.
Distances in head diameters (D).

| Rule | Numbers |
|---|---|
| Still between actions | Head moves at most 1 px (breathing: 1 px sine, ~3 s); no idle sway, bob or loops. Track target: under ~0.016 D/frame between accents |
| Action = wind-up, move, hold | Wind-up 6-12 frames back at 1/4-1/6 of the move's speed, eased; move 3-7 frames; gestures ease out; impacts stop dead in 1 frame then hold |
| Measured examples | Heavy roll: 9 f back at ~0.03 D/f, 7 f forward peak 0.13 D/f, one slow 0.08 D return. Sword whack: 12 f back 0.6 D, 4 f strike at ~0.4 D/f, 1-frame stop, ~0.06 D impact shake. Laugh: 10 f hold, 3 f accent drop 0.31 D, sway 0.26 D, ~20 f drift at 0.03 D/f, hold |
| No overshoot | Pose filter is critically damped, `WN = 1.1`, 95% settled in ~4 frames. Faces are never filtered |
| Secondary | Hat/strap lags 2-4 frames, one hop, no ringing |
| Faces lead | Face swaps on one frame; body follows ~12 frames later (arms up over ~4 frames); **no size pop** |
| Head turn | Back of head to full face in ~5 frames, face slides round the head, then the body squares up |
| Walk | Legs scissor 15-20°, ~6 frames passing pose to full stride, body upright, head bob < 0.03 D, actor never lifted, planted foot never slides; entries slide in at steady speed, no hop |
| Run | A step every 4 frames (8-frame cycle), head bob ~0.1-0.12 D peak to peak, no squash, almost no sideways sway |
| Lean into work | Whole-body pitch 20-60° held (20° over a drill, 45° wind-up over 20 f, ~60° over a rail); hands stay on the crank/rail/hilt and the prop moves with the hand every frame |
| Seated pop | Seated to standing in 3-4 frames; the hat keeps rising after |
| Impacts | 4-frame camera jolt; character stops dead |
| Blinks | half, shut, shut, half (4 frames) every 2.3-5 s (69-150 frames, seeded per character), sometimes doubled 15 f later; never within ~6 frames of a face change |
| Animate on 1s | A new drawing every frame |

**How the filter works without state:** every frame, `castLook` re-evaluates the cast at the 32 previous frames and 4 next
frames and convolves the pose numbers with a fixed critically-damped kernel. So it is a pure function of `t` and frames can
render in parallel. The `act(t, at, wind, hit)` curve is: eased pull back to -0.18 over `wind` seconds, then a cubic
ease-out to 1 over `hit` seconds.

**What was rejected (and why it matters to us):** spring filter with 7% overshoot, 22% size pop on shock, constant ±6 px slide
and ~1 Hz head bob on everyone, a walk that lifted the actor 6.5 cm with 24° legs. All read as "animated as hell".

**Where the energy comes from instead:** the camera (always moving) plus rare fast accents.

---

## 6. Light (LOCKED LIGHT, LIGHT.md, `lightkit.tsx`)

**Plan first:** every shot has **one light the viewer can see** (bulb, sign, window, fire, screen, jewel or sun), chosen in
the shot list. It does five jobs: glows, lights the character, draws the rim, casts the shadow, shows in the floor.

**The four changes:**
1. **Whole character takes the light, ink included; rim outside the outline.** Rim ~9 px crescent of the light's colour,
   thick toward the light, gone on the far side, on hair/hat/limbs too. Strong for lamps behind, light at dusk, **zero under
   a high day sun** (else a white outline). Rim strength ~ intensity / distance², strongest when the lamp is beside or behind.
2. **Violet shadows, strong colour.** Blue-violet hemisphere fill; contact pools **#1A0E38** at 0.6; grade lifts blacks toward
   violet and raises saturation 1.28x; contrast curve around mid-grey (power 1.22); vignette 22%; 1/255 dither.
3. **Glow keeps its colour.** Frame stays linear half-float; bloom before tone mapping, characters included; the tone curve
   compresses only the brightest channel and the others follow (orange stays orange). Lit card paint capped under the bloom
   threshold.
4. **Real reflections.** Scene re-rendered from under the floor for polished floors (sharp at contact, softer with distance;
   floor's own specular x0.2 so the pool isn't bigger than the lamp); metal reflects a probe of the actual room.

**Presets by time of day:**

| | Lamp-lit room | Day | Dusk (low sun) | Night |
|---|---|---|---|---|
| Hemisphere sky / ground / strength | #5258E8 / #3A2470 / 0.5 | #8C98FF / #6A588C / 1.0 | as day | #3A48C0 / #1E1436 / 0.5 |
| Card ambient `amb`, `ambI` | #6E6CFF, 0.055 | #DCDCFF, 0.5 | #A89CFF, 0.3 | #C0B4F0, 0.14 |
| Card `level` | 1.65 | 1.3 | 1.15 | 0.75 |
| Rim | 4 on a lamp behind | 0 | 0.6 on the sun | 0.8 moon, 3 on a lamp |
| Bloom | 0.42 | 0.14 | 0.42 | 0.14 if a sign must read, else 0.42 |

Example lamp rig: key lamp #FFE3BC i 25 with `cardCol` #FFF1D6 (keeps faces from going pink), bulb behind #FF9838 i 26 rim 4,
small jewel fill #4C86FF i 0.5. Emissive strengths: bulb ~40, jewel 10-30. Max 3 effect point-lights at once; keep a flash
light 0.3-0.5 m from a card and modest (strength 29 burned a card white; 7 at 0.4 m read well).

**Targets measured on stills (0-255):** interior median 95-110; day exterior median 115-140 (never above ~150); darkest 5% ~30,
never crushed; average Lab chroma >= 20 (references average 27); shadow chroma >= 15 leaning violet (refs 28); lit face about
250/231/226 in warm light (pink = key too orange). Shadows ~0.4 of lit brightness, blue falling less than red (refs ~0.4 R,
0.43 G, 0.7 B). Faces are the brightest large area; background at most ~half their brightness.

**Sun and shadows:** sun shadow map 4096, frustum tight around what the shot sees (~±2.6-12 m; nature kit ±9-22 m), radius
~2-2.5, normal bias 0.02. Place the sun so character shadows land **inside** the shot (a Mediterranean set needed
elevation ~0.55 rad from the side). Reveals side-lit or backlit, long shadows toward the lens. Every important practical
casts shadows; hang the main lamp off-centre; moonlight through windows as narrow spotlights cut into bars. Contact discs
(0.6-0.85 opacity) under every grounded prop. Glossy floors roughness ~0.3. Sky: deep zenith, warm horizon, strong gradient.

**Colour:** one complementary scheme per video, saturation ~0.41-0.55; warm interiors around Lab a* +12, b* +20; cold where
light is ambient, warm at every visible source; change lighting set-ups on a cut or move, not a fade; hue shifts across the
story (day, sunset, night, dawn); colour carries meaning. Beige sets cap the colour, so paint sets in stronger colours.

**Admitted gaps:** props don't shadow onto characters yet; only one shot checked in motion; AO/mist/motion-blur not yet
combined with the kit.

---

## 7. Worlds, sets, nature, props

**Built how:** every set is hand-written three.js (react-three-fiber) code per film: a terrain height function in `cues.ts`
(e.g. sea level, beach ramp, dune ridge, level pads round the towers, forest ridge behind), plus `world.tsx` components.
Textures are procedural canvas paintings (sand with blotches, wind ripples, 40k speckles, shell bits; ripple normal maps from
summed sines; wood with grain/seams/knots; pressed tin; plaster) each reused as its own bump map through one cached material
factory `tm(key, tex, {rough, metal, bump, rep...})`. The rules prefer **photo texture plates** (tileable, flat-lit, from an
image generator such as Google Flow or a licensed library, warmed a little) with procedural only as fallback.

**Set sheet (one per set, before modelling):** what happened here just before; who lives here and how they cope; what
season/weather does to every surface; one joke the set tells by itself. Then dress in **five layers in order**: 3-6 story
props readable in the wide; traces (prints, scratches, ruts); weather on every top edge; lights with a story reason;
one written joke/sign that never gives away the twist.

**Fill the space:** something at the lens in every shot; characters in the middle; far layers in every direction the
camera looks; near-ground details; sky/palette per shot; plants; something moving in the air; sight lines cleared;
real references (place photo, a layout/plan/aerial, a material photo per main surface); ground and earthworks with
soil layers (topsoil, main soil, subsoil; spoil is subsoil colour); scatter types; an optional set metaphor that pays off.

**Numbers:** 10-20 story objects in a wide, 3-5 in a close-up, at least one readable sign per set; scatter 2-5k instanced
low-poly pieces in a wide, 3 sizes, 2-3 colours, dense where nobody walks, thin on paths, piled at wall feet; characters a
quarter to a third of frame height in wides and mediums (world big, people small); far layers fade into sky colour (village
fog ~14-210 m); ground is always a height field, never a flat plane; no primitive stand-ins (hero objects never one box);
break every straight edge (trim, sills, downpipes, steps).

**Keep detail from hurting the shot:** the face stays king (tone down bright things near it; darken walls a step in busy
sets); nothing crosses the eyes; steam/breath leaves from the side; caption band (58-66% down) kept clear; hero prop scaled
up if needed; whimsical never gory.

**Nature kit:** grass is a blotchy painted lawn (70 big blotches, 6000 streaks, faded to its average colour between 60-220 m
to stop moire) plus patchy tufts only where noise > 0.5 (near tufts 26 blades in 7 cm radius, 0.16-0.5 m tall, cast shadows;
~18k short scatter blades near the lens; mid tufts to 45-80 m, wider, no shadows); blade normals pulled 72% to up; no
back-face normal flip; roughness 0.92; never closer than 0.5 m to the lens. Trees: recursive tapered tubes (6 limbs from
62-100% of trunk height, length x0.72 per level, depth 3) with crowns of lumpy dark leaf-mass cores plus bright rosette leaf
cards breaking out (~11 cards/m², 0.42 m); foliage palettes per place/season (summer, golden, overcast, autumn,
mediterranean, cypress) where sun-side glow multiplies direct light (not emissive), back-light only when looking toward the
sun. Sky: raymarched cumulus dome (72 steps, 5 light steps, cover 0.25 fair to 0.7 overcast). Terrain by distance: flat to
45 m, ±3.5 m rolls to 200 m, 70-120 m hills to 560 m, mountains from 900-1600 m; fog colour = sky horizon hex; exp2 fog
~0.0006. Each nature still renders in ~7-9 s.

**Realism effect menu (16, tick only what the story needs):** motion blur (velocity buffer, 8-12 taps, max ~40 px, 180°
shutter, characters masked); particles (ballistic with drag, land on the real surface and stay); ground that reacts
(footprints/ruts stamped from `t`); vehicle weight (simple force model, damped pitch on impact, coupling slack); SSAO;
translucent ice/glass/wax; glow; fly-through fog; chase cameras and archive photos as in-world props; damage that stays;
fire/smoke held by the set's walls (additive sprite fire 0.3-0.6 s life, white to amber to orange, handing over to dark
smoke); impact jolt (8-14 Hz, settled 0.3-0.6 s, one frame after the hit); slow-motion proof; characters wear dust/mud
(never over the eyes); cloud shadows (20-60 m noise darkening 15-30%, also sampled for cards); in-world glowing outlines
drawn on with the word. Every effect is a function of `t` (seeded hashes, never `Math.random`).

**Effect sheet:** one row per physical event: word it lands on, cause, travel, impact layers (flash, puff, debris, mark,
jolt, light), where each piece lands and stays, what holds it in, slowed or not, sound layers.

**Explanations stay inside the world:** no infographic overlays. Use cutaways, x-ray, depth diagrams, corkboard + string,
screen dives, physical proof (a coin in a gap). In-world signs, banners, newspapers, chalkboards carry exposition and jokes.
**Every spoken claim has its picture on screen at that moment.** Mechanism films use three shots: hook (low and fast),
proof (high/over-shoulder, the one slowed event), reveal (crane to an aerial where the layout reads as the shape the script
names, with thin glowing in-world outlines if needed). Transitions happen in the world (fly through smoke, whip-pan).

**Handing the set to another model:** `cues.ts` is a frozen contract (timing, layout, camera, positions); the builder owns
only `world.tsx` and exports `World` + `fxLights(t)`; it must prove 3 rounds of stills, a clean overlap check and frame time.
Warning from experience: a builder ran out of usage and left a set that rendered black.

---

## 8. Camera

- **Always moving**, a new visual idea every 2-4 s; at minimum a slow drift. Two accepted patterns: one long unbroken move,
  or set-ups changing every 2.3-3 s by a hard cut or a fast ~0.5 s eased swoop routed over shoulders, not through heads.
- **Cut replacements:** fly-through with motion blur; foreground wipe (a head/pole sweeps past); shape-match dissolve;
  ghost dissolve (~0.4 s double exposure while moving); screen dive; follow through a doorway.
- **Inside a shot:** low wide lens, **64-72° vertical FOV**, camera low (0.5-1.3 m, in the grass or just above the table) so
  floors rush away; push-ins on punchlines ending on a huge face; Dutch tilt for comedy/unease; crane up for scale; orbit
  the key object; macro on the proof; slow moves for dread, fast for jokes. Open each location wide, swoop in ~0.5 s, push
  slowly through beats, **punch in on the shock**. Hard-cut to over-the-shoulder for reveals (character big in front, thing
  behind, sign turned to that lens).
- **Mechanism beats:** cut every ~2-2.5 s, at most 2-3 locations per 10 s.
- **Timing:** camera moves tie to words, not seconds. Cuts land half a frame before the first word of a shot (~0.08 s early).
  Hold key proof until its word ends plus ~0.3 s. Add a holding key before a swing so the camera doesn't drift off the
  speaker mid-line.
- **Implementation:** per-shot key list (position, look point, FOV, roll, aperture, focus, near plane), monotone cubic Hermite
  through the keys (no overshoot), shots marked by `cut: true`. Boat shots add the boat's heave.
- **Depth of field always on:** blur radius `min(ap*|z-fd|/z, ap*1.35)` px with golden-angle samples and a depth test.
  Apertures: close dialogue 12-18, mediums 10-12, wides 8-10, long-lens POV ~10 on the far subject; rack focus by moving
  `fd`. Foreground at the lens goes soft but never crosses a face. Near plane ~0.008 inside small things.
- **POV shots** (scope, keyhole, window): 2D dark frame with a hole over the picture; hand wobble 0.006-0.012 rad x min(1,
  fov/7); light the far subject from the front (own palette with sun behind the viewer); hold on each subject, whip on its
  word; things that stare back are rotated to face the lens.
- **Small spaces:** camera against the far wall, vertical FOV 96-102, character scaled ~0.75 and raised on a prop, headroom
  for shock poses; or cut to a halved cutaway; light only from the openings.
- **Framing in 9:16:** narrow horizontal view, check everyone is inside; never park the lens behind dark foreground (gear,
  signpost backs); show the lit side; shoot from above when the proof is on top; no half-cut faces at the frame edge.
- **Speed lines:** white comic lines only when camera speed > ~8 m/s (opacity ramps to 0.4 by ~14 m/s); motion blur is the
  main speed cue.
- **Camera checks:** `cam_check.ts` tests the camera plus 6 cm probes against the collision set every frame (a crane once
  passed through a trench wall for 13 frames); keep the lens on the actor's side of any wall (a body behind a parapet reads
  as a cut-out standing in the wall).

---

## 9. Captions, sound, delivery, final checklist

### Captions
| Setting | Value |
|---|---|
| Words | One word at a time; punctuation and quotes dropped; cleared 0.35 s after the word ends if the next hasn't started |
| Font | Heavy sans (Inter Black 900 in code; Poppins ExtraBold allowed) |
| Size | ~3.4% of frame height, 66 px at 1920; 11 px black stroke painted under the fill; soft drop shadow (0 4 px 12 px, 45%) |
| Colour | White only, no highlight colour, no background box |
| Position | Centred, top of word at y ~1150 (60-62% down) |
| Motion | Swap on each word start; tiny scale-in 0.82 to 1 over ~2 frames |
| Off by default | Title question over first 3-4 s; pop sounds on captions. Never a CTA card or watermark |

Keep the caption band clear of in-world text and key props; the demo even lowered look points 0.3 m so faces ride above it.

### Sound
| Setting | Target |
|---|---|
| Final | ~-14 LUFS integrated, true peak < -1 dBTP |
| Loudness range | 1.8-3.5 LU (compress firmly) |
| Voice | ~-14 LUFS |
| Music + effects | 15-19 LU under the voice (demo 16.5); effects-only films ~11 LU |
| Stereo | Effectively mono (voice centre, instruments panned slightly, beds decorrelated) |

- **Music:** sparse, tinkly, mysterious (music box, celesta, glockenspiel, plucked strings), no hard beat; thinned or dropped at
  the turn. In code: arpeggios per shot from chord lists, glock runs on anchor words, a single muted note instead of a "ding"
  where a ding read as a snare.
- **Effects:** a whoosh on each fast camera move (found automatically from the camera path's speed peaks), small pops/dings
  on gags, a few foley touches, rare risers; felt more than heard. Effects-led films: one bed per place; every physical
  event layered as cause, travel (panned), impact (thud + grit), aftermath; duck effects lightly under voice, never the big
  hit.
- **Process:** cue dump (cuts, word anchors, duration) to JSON so sound follows picture edits; stems and clean voice kept.
- Check every made or chosen sound (audio-analysis tool or owner listens); rebuild anything that reads as something else.
- Licences for music, effects, plates; confirm the TTS plan allows commercial use.

### Delivery
New versioned file per render `<Title>_<voice>_v<N>.mp4` (h264 crf 17, AAC 256k, `--gl=angle`), probe specs, measure loudness,
sample frames vs narration, show in chat, write NOTES.md.

### Final checklist (summary of every item, report pass/fail)
- **Setup:** brand.json read and used.
- **Story:** hook done by 6 s with an odd detail and no intro; something goes wrong before the turn; turn at 50-70% with a
  time cue (D 71-90%, E 60-75%); Build Chain checklist (if E); rule of three; promised answer delivered; closer < 15 words,
  no CTA.
- **Picture:** frame 1 shows the strange thing in motion; camera always moving, new idea every 2-4 s; every spoken claim
  visible; proof shots clear, lit, held; characters match the locked look; one visible light per shot, glow keeps colour;
  reflections, violet shadows, darkest 5% ~30, chroma >= 20 (measured); DOF on every shot without crossing a face; hero
  objects from logged web references, text reads right; no thin sets or stand-ins; no floating props, overlap check clean;
  motion lock (still between accents, wind-up / 3-7 f move / hold, no overshoot or size pop, no lifted walks); audit 0
  flagged frames (kept flags named), overlap and camera checks clean; narrow spaces (actors centred, tilt <= 0.06 rad, props
  inside clearance); POV rules; small spaces show head and shoulders; still of every shot reviewed after last fix; one strong
  colour scheme with hue shift; every set passes the environments check; photo plates visible, carved ground, scatter at
  density; every physical event finishes its arc; mechanism films slowed proof + readable aerial; acting check passes;
  characters lit by scene lights with rim on the light side (none in daylight), face shade away from key, real shadow inside
  the shot; low violet fill (~0.4), contact discs, practicals cast shadows, sun placed for side/back light; lead costumes
  period-true and layered.
- **Sound and captions:** 200-230 wpm with line direction; every word re-checked after the last trim; every effect checked;
  ~-14 LUFS with bed 15-19 LU under; captions one word, ~66 px, white with black edge, ~60% down.
- **If rendered:** frames sampled and compared with narration; audio measured; state what couldn't be verified (how it
  sounds, how it plays in motion); new versioned file.
- **Originality and honesty:** own story, characters, designs; facts sourced or framed as imagined; legends flagged; music,
  effects, plates and voice licensed.

---

## 10. Quality audits and tools

| Tool | What it checks / does | How |
|---|---|---|
| `audit.mjs` + `audit.tsx` (picture overlap audit) | Any character card buried in or touching the set, every frame | Renders at 432x768: (1) world depth with cards hidden and grass skipped, (2) each card alone with its props. A card pixel is a hit when set geometry on the same ray is within 0.11·scale m (body half-thickness). Floor pixels at/below feet + 0.05 m ignored (+0.08 on open ground). Red = buried (set in front), cyan = touching (set just behind). Card pairs flagged within 0.1·(s1+s2) m. Each hit logs id, pixel counts, box, object name, world point, a 27x48 grid, and the ray's object list. ~20 min per film. Output JSONL |
| `audit_overlay.py` | Draws the audit grid (red/cyan) over a still and prints what each ray hit | Python/PIL on stills from `stills.mjs` |
| `overlap_check.ts` | Feet with no floor under them; body outline (boots, torso, head at three widths) inside solid set | Numeric, per frame, on the filtered pose. Admitted weak: passed one film "clean" with 38 visible clips (ignores arms, props, card-vs-card) |
| `cam_check.ts` | Camera (plus 6 cm probes) inside ground, sea, towers, hull | Per frame against a collision function |
| `facecheck.mjs` | LEAK (a face on screen for 1 frame between two others), FLAP (mouth changes > 6 times in a second: needs a real sound in the mix), STILL (a lead's head within 3° for a whole shot > 45 frames) | Bundles `cast.ts` with esbuild and reads the acting frame by frame, no render. Prints hold-length percentiles and head-tilt stats |
| `track_head.py` | Head travel per frame in head diameters | OpenCV: tracks the largest bright, low-saturation blob (the off-white head) near a start point; compare ours with a reference clip; target < ~0.016 D/f between accents |
| `stills.mjs` / `sheet.py` / `render_ranges.mjs` | Stills of chosen frames; labelled contact sheet; muted clips of frame ranges | Remotion still render; PIL |
| `camspeed.mjs` | Fast camera moves (peaks of linear + angular speed) to JSON | Mixer places a whoosh on each peak |
| `dump_cues` | Cuts, word anchors, duration to `voice/cues.json` | So sound follows picture edits |
| `mix.py` | Whole soundtrack | Score + effects from an external sound bank ("earshot") + synthesised beds; voice to -14 LUFS, bed 16.5 LU under, limiter loop to -14 integrated; writes stems |
| `transcribe.py` | Word timings + check vs script | faster-whisper small.en with script words as prompt |
| `tighten3.py` (+ older `tighten`, `tighten_v2`) | Removes silences, time-stretches, remaps word times | See section 3 |
| `words.py` | TTS character alignment to spoken words (tags stripped), prints gaps | |
| `captions.py` / `caps_manual.py` | Alternative 1-3 word caption chunks (break at punctuation and before function words) or hand-picked chunks | Not the locked one-word style |
| `make_words.mjs` | Placeholder word timings at ~202-215 wpm so the picture can be timed before a voice exists | |
| `run-ts.mjs` | Tiny TypeScript runner for offline machines | |
| Still-review rounds | Claude looks at every shot: lens blocked, whole faces, POV subject inside hole, murk/black, foreground hiding subject, camera drift off speaker, text reads right, ground showing through | Logged per round in the brief; demo needed 10 rounds |

The demo's own log shows what the rounds catch: a beard read as an open mouth; tower cut by the frame edge; a washed-out
backlit shot; tiled sea ripples; a line that became false on screen (rewritten as a "what if"); legs inside a boat seat;
character too big; feet 0.17 m inside a deck for 66 frames; frozen heads; captions over the mouth.

---

## 11. brand.json intake

Asked in one round, defaults in brackets, then read back in one paragraph. Keys never go in it (they go in the project
`.env`).

| Field | Question | Default |
|---|---|---|
| `channel.name`, `channel.handle` | Channel/brand name and handle shown on in-world screens/posts | none |
| `host.use_host`, `name`, `role` | Recurring host? | no host |
| `host.head_shape`, `head_tilt_deg` | wide bean / rounded square / egg; tilt (example 3°) | |
| `host.hero_marker`, `costume` | A hat or colour that never changes; costume | |
| `host.colors` | head #FCF9F4 (locked), body, accent, line #160C0E (locked) | |
| `host.default_expression`, `signature_expression` | | smug (half eyes, smirk) |
| `voice.provider`, `voice_name`, `voice_id`, `model` | TTS provider and voice | ElevenLabs or other |
| `voice.accent`, `persona`, `language` | | American; young adult male, warm, conversational; English |
| `voice.commercial_use_confirmed` | Does the plan allow commercial use? | false |
| `format.width/height/fps` | | 1080 x 1920, 30 fps |
| `workspace.projects_folder`, `renders_folder` | Where projects and renders go | current folder |

Used for: voice section, format, host card, in-world screens, render file names.

---

## 12. The 25 rules with numbers that matter most (ranked by visual impact)

1. **Characters dead still between accents**: head travel < 0.016 D/frame; breathing max 1 px; no idle loops. (Biggest single
   "not amateur" signal.)
2. **Every action = slow wind-up 6-12 f at 1/4-1/6 speed, fast move 3-7 f, hold**; impacts stop in 1 frame; no overshoot
   (critically damped, 95% in ~4 f).
3. **Face swaps on one frame on its word (0-3 f late), held 8-30 f, with a head tilt of 0.12-0.30 rad**, alternating direction.
4. **Camera never static; new visual idea every 2-4 s; set-ups change every 2.3-3 s** by cut or ~0.5 s swoop.
5. **One visible light source per shot** that glows, lights, rims, shadows and reflects.
6. **Rim light ~9 px outside the outline on the light's side**, zero under high day sun.
7. **Violet shadows**: fill blue-violet, shadow ~0.4 of lit, contact pools #1A0E38 at 0.6, darkest 5% ~30, chroma >= 20.
8. **Depth of field on every shot**: aperture 12-18 close, 10-12 medium, 8-10 wide; foreground at the lens soft.
9. **Low wide lens**: 64-72° vertical FOV, camera 0.5-1.3 m high, floors rushing away.
10. **Face is the brightest large area**; background at most ~half its brightness; nothing busy behind the head.
11. **Head shape never a circle** (bean/squircle/egg superellipse), flat #FCF9F4 with lilac #E2D3DB shade away from the key.
12. **Bottom-heavy warm outline #160C0E**, ~8-8.5 px at r=80, painted at 2x.
13. **Noodle limbs**: elbows bow ~20 px at r=80, legs slight S; legs 15-20° in walks; actor never lifted.
14. **Brows carry feeling**: tapered 2.2-11.6 px, hard tilts, always visible on skin (hats sit high).
15. **Mouths still under narration**; flap only with an audible sound of that character.
16. **Glow keeps colour**: bloom before tone mapping, hue-keeping shoulder, lit paint capped below the bloom threshold.
17. **Brightness targets**: interior median 95-110, day exterior 115-140 (never > ~150).
18. **Every set has lens-near / middle / far layers + a finished sky**, far layers fading to horizon colour.
19. **Dense scatter: 2-5k pieces in a wide**, 3 sizes, 2-3 colours, following how the place is used.
20. **10-20 story objects in a wide, 3-5 in a close-up**, at least one readable in-world sign per set.
21. **Characters a quarter to a third of frame height in wides**; big faces only on punch-ins (face ~1/3 frame on its beat).
22. **Captions: one word, 66 px Inter Black, white, 11 px black stroke, top at y 1150**, nothing important in the 58-66% band.
23. **Hook finished by 2-6 s, < 20 words, one odd specific detail; frame 1 shows the strange thing already moving.**
24. **Turn at 50-70% with a calm time cue; closer < 15 words, last word within 1.2 s of the end.**
25. **Sound: voice -14 LUFS, bed 15-19 LU under, LRA 1.8-3.5, true peak < -1 dBTP; whoosh on every fast camera move.**

---

## 13. Surprising, weak or risky

**Surprising / clever (worth borrowing as ideas):**
- 2D painted characters lit by a 3D light rig through a pillow normal guessed from the silhouette, with a rim drawn outside
  the ink and a shadow-casting cut-out twin. This is the core of "flat characters, expensive world".
- A stateless motion filter: re-sample the cast over the last ~1 s every frame and convolve, so it renders in parallel
  without stored state.
- Word-anchored everything: cuts, faces, camera keys and sound all reference word indices, so a new voice take re-times the
  whole film automatically. Placeholder timings let picture work start before the voice exists.
- Automatic sound placement from the camera path (whoosh on speed peaks) and from word anchors.
- A per-frame **face timing linter** (LEAK / FLAP / STILL) that runs without rendering.
- A **picture-based overlap audit** (depth of set vs each card per pixel) because the geometric check missed 38 clips.
- Measuring the reference style numerically (head-tracker D/frame, brightness medians, chroma) and turning it into gates.

**Weak / fragile:**
- Everything is bespoke code per film: each set, costume and prop is hand-written canvas or three.js code. `draw.ts` is a
  2,000-line grab-bag with ~37 hats, ~35 outfits, ~100 props and many one-off flags from old films. Hard to maintain;
  every new costume is new code that must be reviewed in stills.
- Docs contradict code in places: ACTING.md still describes `life()` as a "restless idle" (k 0.5-0.8) while LOOK_MOTION and
  `cast.ts` make it a 1 px breath; SKILL.md says legs ~0.9 head diameters, the rig gives ~0.8. Comments in code sometimes
  carry older numbers (the docs say to trust the docs).
- The light kit is admitted to be checked in motion on only one shot; AO, mist and motion blur are not yet combined with it;
  props don't shadow onto characters.
- The rule set is enormous (~45 checklist items, 8 standing instructions, 16 effects, 4 audits). Risk of the model
  forgetting rules mid-film; the skill compensates with templates and tools, not simplicity.
- Brief/scene content had to be rewritten after stills showed a false claim on screen; quality depends heavily on many
  still-review rounds (10 for a 14 s demo).

**Costs and time:**
- ElevenLabs v3 takes cost money per generation (the adapter guards against accidental re-generation); commercial use needs
  a paid plan the owner must confirm.
- Render time: whole-film picture audit ~20 min; each 1080x1920 still ~7-9 s with ANGLE (more with raymarched clouds, mirror
  passes and DOF); full renders run in the background. Character textures ~5 MB GPU each, cache capped at ~40 per render tab.
- Real-reference web research for every shot and object (2-4 per item) is slow and needs a browser tool.
- A builder model can run out of usage mid-build (they warn about it).

**Missing pieces:**
- `mix.py` depends on "earshot", an external sound bank/analysis package that is **not included**; without it there is no
  soundtrack step.
- No voice is shipped; the demo uses placeholder timings.
- Photo texture plates are recommended but not supplied (Google Flow or licensed libraries).
- The PDF guide (`Master-Animated-Shorts_Guide.pdf`, 3 MB) could not be read here (no PDF renderer installed); it appears to be
  a buyer's guide to the same material. A `Contest Guide.pdf` also sits in the folder and was not part of this task.
- LICENSE.md is an unfinished draft ("review before selling", bracketed seller name). Redistribution is forbidden either way.

**Risks for Yanked Factory specifically:**
- **Real people:** the painter contains kits and head shapes modelled on real people (a "leader" head shape "from photos",
  a small square mustache with side-parted hair, "Albert" hair and mustache, "Buffett day", a "Kim"-style shape, Mao/KPA
  outfits) and the face kit is shown on a Napoleon film. Since 2026-12-18 our rules allow real public figures as cartoon
  parody (CLAUDE.md limits: no private people, no sexual content, no fake news, no hate symbols), so these may be reused
  for parody characters. Copyrighted characters and brands are still banned.
- **Style mimicry:** the "locked look" was measured off five specific viral shorts (one asset label even names a creator's
  "oak look"). Copying it too closely could read as imitating another channel. Borrow the principles (stillness, light,
  timing), not the exact character design.
- **Engine mismatch:** their stack is Remotion + three.js in a browser; ours is Blender. Ideas transfer, code does not.
- Hard-rule fit: their pipeline never posts anything and keeps the human in charge of publishing, which matches ours.

**Prompt-injection check:** no file tried to instruct me outside of describing the skill. SKILL.md is written as
instructions to an agent (e.g. "read brand.json first, run the intake"); that is normal for a skill and I treated it as data
only. Nothing was run, installed or executed from the folder. To read the PDF I tried a small text-extraction script of my
own in the scratchpad (Python `-I`, the PDF passed as an argument); it did not finish in time and is not needed for this report.

---

## 14. Ideas to borrow for our Blender factory (short list)

1. Word-anchored timing file as the single contract (cuts, faces, camera keys, sound) + placeholder timings before voice.
2. A face-timing linter (one-frame leaks, mouth flaps without sound, frozen heads) run on our job JSON before rendering.
3. The motion grammar: dead still between accents, wind-up / fast move / hold, no overshoot, faces snap and bodies follow
   ~12 f later. Implement as Blender F-curve rules (constant/stepped faces, eased poses, no bounce).
4. One visible light per shot that also rims the character; violet fill and contact shadows; measured brightness/chroma
   targets checked on stills with a small Python script.
5. Depth of field on every shot with an aperture table by shot size; low 64-72° lens.
6. Still-review rounds on a contact sheet with a fixed checklist, logged per round.
7. Head-stillness tracker (OpenCV) to compare our renders with the numbers.
8. Automatic whoosh placement from camera speed peaks; -14 LUFS with bed ~16 LU under.
9. One-word captions spec (66 px, white, 11 px stroke, y ~1150) and a clear caption band in set dressing.
10. Story templates (types A-E, Build Chain moulds), hook rules and the hard-stop closer.
