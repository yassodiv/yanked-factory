# Design: new picture engine in Remotion ("engine v4")

Date: 2026-12-18. Decided by Yasser in chat through 6 rounds of questions (his answers are marked **Y**; Claude's calls are marked **C**).
Reference: `docs/reverse-master-animated-shorts.md` (reverse-engineering of the third-party skill "master-animated-shorts"; section numbers below point there as §N). Factory today: `docs/engine.md`, `docs/app.md`.

## 1. Intent and why

Yasser looked at the "master-animated-shorts" skill (flat-painted 2D characters standing in lit 3D worlds, a camera that never stops) and wants the factory to reach that quality level, **with our own style and our own cast**. The trigger was the character studio failing to follow briefs (a "gangsta, buzz cut, tattoos" brief came out as an office worker): the current Blender stickman can only draw a fixed kit, and anything outside it is dropped silently.

Success = one new reel, chosen by Black Crown, made end to end by the new engine, that Yasser approves as clearly better than the Blender reels. Then the Blender engine is archived.

## 2. Goals, non-goals, anti-goals

Goals
- Replace the **picture** (characters, sets, light, camera) and the **captions/titles/cards** with a Remotion + three.js engine. **Y**
- Characters are 2D painted cards in a lit 3D world, using the skill's body plan idea with our twist. **Y**
- The factory can **design new things it does not have yet** (costume items, props, faces, set pieces): Claude writes the drawing for it, and it joins a library after Yasser approves it on a separate Library page. **Y**
- Everything is timed to the real spoken words (word timestamps from the audio). **Y**

Non-goals
- No new format: comedy sketch only (no narrator explainer format). **Y**
- Voice stays Kokoro (ElevenLabs maybe later, not in this design). **Y**
- Music, SFX, mix and loudness stay in Python/ffmpeg as today. **Y**
- No support for re-rendering old reels or old Blender job files. **Y** ("forget the old reels")
- Not a copy of the skill's look (see our twist in 5.2). Its code **may be copied and reused** in our private repo (changed by Yasser 2026-12-18; licence allows changing it for own use). Its real-person costume kits and head shapes may be reused for **parody characters of real public figures**, within the CLAUDE.md limits (no private people, no sexual content, no fake news, no hate symbols). **Y**

Anti-goals (failure even if it "works")
- Looks like a copy of the skill (same line colour, same heads, same eyes as everyone else using that free skill).
- Claude-written drawing code that can touch files, the network, or crash a render without a clear error.
- The daily reel pipeline in the app gets harder to use (more taps, more Claude calls per reel than needed).

## 3. Constraints

- **Feature freeze until 2026-12-31** (PLAN.md). This document and the plan are written now; **implementation starts 2027-01-01**. **Y**
- Laptop: Windows 11, RTX 2050 4 GB, 8 GB RAM. Render time is not a concern ("doesn't matter"); renders can run long/overnight. **Y**
- Node.js is not installed. Yasser approved a normal system install on the laptop (Node LTS) when implementation starts. **Y**
- Hard rules (CLAUDE.md): real public figures only as cartoon parody within its limits; no brands or copyrighted characters; Claude never posts; Yasser approves every reel; ask before publishing the app or pushing.
- The app (`app\index.html`, artifact) stays the single control room; it already runs Python on the laptop (`runPy`) and writes `jobs\<id>\job.json`.
- Remotion licence: free for individuals and companies up to 3 people. Yasser alone = free. **C** (check again if the team grows.)
- The skill's licence forbids sharing it, not keeping it privately: its files may be copied into the private repo (e.g. `reference\master-animated-shorts\`) and its code reused. The repo must never be made public. **Y**
- Parody of real public figures is new for the app: the studio, script writer, trends, BRIEF and QC prompts still say "no real people" and must be updated (in v4 work, or earlier if Yasser asks; needs an app publish).

## 4. Approaches considered

| Approach | Trade-off | Picked? |
|---|---|---|
| A. Keep Blender, restyle the 3D stickman toward flat paint + rim + violet shadows | Lowest risk, but new items stay 3D primitives (hard to draw tattoos, chains); can't reach the painted look | No |
| B. 2D painted cards inside Blender | Painted look, but we would build a 2D painter + card lighting inside Blender ourselves; Blender is slow to iterate for this | No |
| C. Hybrid: 3D body, painted 2D face | Better acting, same item problem as A | No |
| **D. Move the picture to Remotion + three.js** (what the skill uses) | Closest to the target look; drawing any new item is just canvas code; needs Node and a full rebuild of characters, sets, light, camera, captions | **Yes (Y)** |

Inside D, "how things are generated":

| Option | Trade-off | Picked? |
|---|---|---|
| Fixed kit only | Same "tattoos dropped" problem | No |
| **Kit + Claude draws what's missing, library grows** | Bounded cost; quality grows over time; needs a safe way to run Claude-written drawing code | **Yes (Y)** |
| Claude writes each film from scratch (like the skill) | Most flexible; slow, costly in Claude usage, breaks between films, can't run from one app button | No |

## 5. What gets built (decided parts)

### 5.1 Pipeline (C, from Y's "picture + captions only")

```
App (unchanged flow: idea → spine → script → cold read → hook lab → audit → render job)
  └─ jobs\<id>\job.json  (new fields below)
Python orchestrator (engine\sketch.py, kept, picture step swapped):
  1. Kokoro TTS per line                     (kept)
  2. faster-whisper word timestamps per line (NEW)  → timeline.json
  3. music bed + SFX + mix + loudness        (kept; SFX also from camera whooshes, see 5.6)
  4. Remotion render (NEW engine\v4\)  ← job.json + timeline.json + library code
       picture + captions + hook title + cards, silent MP4 or PNG frames
  5. checks (NEW): face-timing check, camera-in-set check  → warnings in the job log
  6. ffmpeg mux picture + mixed audio → final.mp4 (kept settings: H.264 crf 19, AAC 192k, -14 LUFS)
```

Draft / preview / final quality levels stay as concepts (draft = fast, no reflections/DOF/bloom; final = everything). Exact settings: builder.

### 5.2 Characters

Body plan = the skill's idea (§4 "Body plan"): big head (35-46% of height), narrow body ~0.6 head width with no neck, long thin legs, curved "noodle" limbs that bend with the pose, small round mittens, clothes painted on, baked side shade, outline heavier at the bottom, painted at 2x, card turns to the camera, real shadow via an invisible twin, contact pool under the feet. **Y**

Our twist (so we are not a copy of every other user of the free skill): **Y**
- **Line colour:** not the skill's warm brown #160C0E. Use a dark navy/ink of our own (exact hex: builder proposes 2-3 on one sheet, Yasser picks).
- **Head shapes:** closer to round, like our current cast (soft rounds and soft squircles), not the skill's bean/egg set. Still one shape per character, fixed.
- **Yanked red #e64639** as a fixed brand touch: hook title box, card frame, and one recurring small red detail in every set (e.g. a red object somewhere in frame). Builder picks the set detail.
- Head fill stays off-white; side shade colour: builder (must harmonise with the navy line).
- Not chosen as differentiators (so these follow the skill's idea): dark mitten hands, eye style (brow stroke + half-oval eye).

Cast: fixed cast stays (Max, Juno, Ray, Nova, Brock, Vince, Otis, Bibi, Dex, plus "New" placeholders). **Y** Each gets a new painted look derived from its current `stick` spec (main colour, signature hat/glasses/hair kept). Yasser approves each in the character studio. Guests are possible through `new_cast` as today.

Character spec: a new `char` spec replaces `stick` (fields: head shape, height, build, hair, headwear, top, bottom, shoes, facial hair, glasses, extras, colours, plus `items: [library ids]`). Exact schema: builder. `normChar()` must **never drop silently**: anything not in the kit becomes a "needs a new item" request (5.4).

### 5.3 Faces, mouths, acting, motion

- **Face kit:** about 19 moods (the skill's range: open, happy arcs, shock rings, squint, `> <`, greed sparkle, wink, cross/worried brows, smirk, gritted teeth, sweat drop, rage steam, …) drawn in our style; Claude can add a new face through the library. **Y**
- **Mouths:** each mood has its own open mouth shape (angry = gritted teeth, happy = wide open grin, …); while talking the mouth opens/closes with the voice loudness **inside that mood's shape**, so the expression stays readable while talking. Mouth moves only when that character makes a sound. **Y**
- **Acting rules = the skill's** (§4 "Acting rules"): one strong face per phrase, switched on one frame on its word, held 8-30 frames, with a 7-17° head tilt; face first, body follows ~12 frames later. **Y**
- **Motion = the skill's** (§5): dead still between actions (breathing only, ≤1 px head), each action = slow 6-12 frame wind-up → fast 3-7 frame move → hold, no overshoot, feet planted. **Y**
- **Who decides word-level acting:** the engine, automatically, by fixed rules (split each line into phrases, place the beat's face/action/camera ideas on phrase words); Claude may add small marks inside a line to steer it (like today's `*key*` star), so the script format stays almost the same and Claude calls per reel stay about the same. **Y** Mark syntax and planner rules: builder.
- Actions: today's list (talk, wave, point, shrug, jump, surprised, laugh, angry, sad, facepalm, think, dance, walk_in, walk_out, idle, nod, salute, clap, cross_arms) re-made in this motion style. Listener behaviour: builder (the skill keeps listeners still; a small look toward the speaker is allowed).

### 5.4 The library (new things Claude designs)

Kinds: `item` (costume piece/accessory, e.g. tattoos, chain, bandana, tank top), `face`, `prop` (3D set object), `set` (later). **Y** (kit + Claude adds)

Flow:
1. A brief (character studio, script writer `new_cast`, costumes, props) asks for something not in the kit.
2. Claude writes the drawing for it (canvas 2D for items/faces; three.js builder for props) in a fixed module shape, plus a name, kind, where it attaches, and a one-line description.
3. It is saved as **pending** and can be used right away in the take/draft it was made for (so Yasser sees it in context).
4. Yasser approves or rejects it on a **separate Library page** in the app (preview image of the item alone + on a character). **Y** Approved = available to every character and sketch. Rejected = removed from the take; the take shows "item X rejected".
5. A reel that uses pending items can be approved: **approving the reel also approves its pending items**, which are listed in the reel's QC so Yasser sees them before pressing Approve. Magic may have Claude draw items; its reels still need Yasser's approval as today. **Y**
6. Nothing is dropped silently any more: if an item can't be made, the studio says so in plain words.

Safety for Claude-written drawing code (C): it runs only inside the Remotion render, gets only a drawing context and a small helper API (no `require`, no file/network access, no globals), has a time limit, and any error skips that item with a visible warning instead of failing the render. Exact sandbox mechanism: builder.

Storage: library entries live in the artifact db (like the cast) and are copied into each job so a render does not depend on the app being open. Exact layout: builder.

### 5.5 Sets and light

- **Sets:** rebuild 4-5 core sets at high quality in three.js (builder picks which, from today's 9: living, kitchen, office, street, park, station, beach, factory, farm, guided by which sets the idea bank uses most), then Claude can add props/set pieces through the library. **Y**
- **Events and props are carried over:** today's on-screen events (`fx_blender.py`: appear, drop, burst, flood, fire, explode, rain, crowd run, …, with their sounds and camera push) and the core prop kit (today 52 kit props + 12 story props) are rebuilt in three.js, so the script writers, punch-up, apply-notes, the audit's "words say X, screen shows nothing" rule and the Cast & set screen keep working unchanged. **Y** The Claude-drawn library is for what the kit lacks, not a replacement.
- **Light = the skill's locked light, exactly** (§6): one visible light source per shot that glows, lights the characters, draws the rim, casts the shadow and shows in the floor; violet shadows (not grey/black), coloured glow including characters, real reflections on polished floors/metal; presets lamp-lit / day / dusk / night with the skill's measured targets. **Y** Today's 8 moods map onto these presets (mapping: builder).

### 5.6 Camera

**Exactly the skill's camera** (§8): never stops; a new visual idea every 2-4 s even inside one line; low, wide lens (vertical FOV 64-72°, height 0.5-1.3 m); depth of field on in every shot; POV and tight-space shots allowed; a whoosh SFX on every fast camera move. **Y** The app's per-beat `cam` field and `auto` shot picker are redesigned for this (builder), keeping "auto" as the default.

### 5.7 Captions, hook title, cards

Our current style, re-made in Remotion with better animation and exact word timing: groups of up to 3 words, the word being said in yellow #ffe500 with a pop, a key word in the speaker's colour, red hook title box for ~2.2 s, yellow slam cards. **Y** Positions must avoid faces (builder checks on stills).

### 5.8 Voice timing

Kokoro per line as today, then **faster-whisper** on each clip to get word start/end times (free, on the laptop). All anchors (face switches, actions, cuts, camera ideas, captions, SFX) point at word indexes, so a re-voiced line re-times everything. **Y**

### 5.9 Story and length

- Writing rules stay ours (Black Crown, spine, cold read, hook lab, audit), **but the sketch gets longer: 40-65 s** instead of 20-40 s. **Y** The script writer's limits (beats, words, length estimate, engine warning at 45 s) move to match; exact numbers: builder (≈100-160 words at ~2.5 words/s).
- Risk noted to Yasser: sketch 1 had an 11 s average watch at 36 s; longer reels need stronger mid-reel escalation. Black Crown day-14 review should compare.

### 5.10 Checks

Build two automatic checks (§10): **Y**
- **Face-timing check:** flags one-frame faces, mouths moving with no sound, frozen heads.
- **Camera-in-set check:** flags the camera inside a wall or prop.
Results show as warnings in the render log and on the reel card. Not built now: the 20-minute pixel overlap audit, the head-stillness tracker, Claude looking at contact sheets.

### 5.11 Character studio in the app

Same flow as today (brief → Claude spec → sheet → Use / Change it / New take / Discard), but the sheet is rendered by the new engine (front, three-quarter, face close-up, plus a strip of 4-6 moods), and new items show as pending with a link to the Library page. Also fixes found on 2026-12-17: don't keep a placeholder's random colour in "New look for New"; Claude's rename reaches the card.

### 5.12 Migration

No old reels are re-made. **Y**

Side by side until the switch (C): v4 is a **separate test path**. A job carries `engine: "v4"`; only the test reel(s) use it. The live pipeline (Blender, `stick` specs, 20-40 s script limits, studio) is not changed until Yasser approves the switch. Characters for v4 get a `char` spec next to their `stick` spec (derived, then approved); `stick` stays until Blender is archived. The 40-65 s limits and new script marks apply to v4 jobs only until the switch.

Order (**Y**: thin slice first):
1. **Thin slice:** Black Crown picks the first idea **Y**; build only what that idea needs (one set, its cast, its events/props, captions, light, camera, timing) and render it end to end. Yasser judges the look.
2. If the look is approved: build the rest (all cast looks, the other sets, full prop/event kit, library + Library page, the two checks, new studio sheet), then make the next reel fully in v4.
3. Switch: v4 becomes the only engine; move the Blender engine files and the portable Blender to an archive folder on the laptop (outside the repo; exact path asked at that time, since it moves files). **Remove the parked Story format code from the app** (git history keeps it). **Y**
If the look is not approved at step 1: fix and try again; Blender keeps the daily reels running meanwhile.

## 6. Left to the builder (C)

Exact schemas (`char` spec, library entry, timeline.json), sandbox mechanism, which 4-5 sets, set red detail, line/shade hex shortlist, quality level settings, mood→preset mapping, listener behaviour, camera planner design, caption positions, script length numbers, folder layout of `engine\v4\`, how the app's render runner calls Node.

## 7. Builder check (2026-12-18)

A fresh reviewer read this as the builder. Its 6 questions were answered by Yasser and folded in above: events/props carried over (5.5), word-level acting by engine + Claude marks (5.3), thin slice first (5.12), reel approval covers pending items (5.4), Story format removed at the switch (5.12). One was Claude's call: v4 runs as a separate test path until the switch (5.12). Still to ask at build time: install approvals beyond Node (pip packages such as faster-whisper, npm packages, model downloads), and the archive folder path.
