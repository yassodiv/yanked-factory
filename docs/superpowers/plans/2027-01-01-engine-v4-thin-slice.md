# Engine v4 — Plan 1: Thin Slice Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make ONE new comedy sketch (picked by Black Crown) end to end with a new Remotion + three.js picture engine, so Yasser can judge the new look before the rest of v4 is built.

**Architecture:** `engine\sketch.py` keeps voice (Kokoro), music, SFX, mix and the final mux. For jobs with `"engine": "v4"` it skips Blender: it adds word timestamps (faster-whisper), writes `timeline.json`, asks the Node engine for the camera plan (for whoosh SFX), mixes audio, then runs the Node engine to render a silent video (picture + captions + hook title + cards) and muxes it with `mix.wav`. The Node engine lives in `engine\v4\` (Remotion 4, @remotion/three, react-three-fiber, three). The live Blender pipeline and the app are not changed in this plan.

**Tech Stack:** Python 3.12 (stdlib `unittest`, numpy, kokoro-onnx, faster-whisper), Node.js LTS, Remotion 4, @remotion/three, @react-three/fiber 9, three 0.180, React 19, TypeScript, vitest, ffmpeg.

**Spec:** `docs/superpowers/specs/2026-12-18-remotion-engine-design.md` (read it first). Reference notes: `docs/reverse-master-animated-shorts.md` (§N below). The skill itself is at `D:\Upgrade Claude Animation-20261218T181015Z-1-001\Upgrade Claude Animation\master-animated-shorts\`; its code may be read and reused (policy changed 2026-12-18), the repo must stay private.

**Start date:** ~~not before 2027-01-01~~ 2026-12-19 01:00 (Yasser lifted the freeze 2026-12-18). Yasser already OK'd the Node install (Task 0 Step 1) and the `npm install` of the listed packages in `engine\v4` (Step 2): do them without asking again. Task 1: Black Crown's #1 is used, the script is written, then STOP for Yasser's OK.

**What comes after this plan (separate plans, written only after Yasser approves the slice's look):** Plan 2 = the rest of v4 (all cast `char` looks + studio sheet, other 3-4 sets, full prop and event kit, library + Library page + sandbox, face-timing and camera-in-set checks, app engine switch, 40-65 s script limits and acting marks in the app prompts, public-figure parody policy in the app prompts). Plan 3 = the switch (archive Blender, remove Story format code, v4 only).

## Global Constraints

- Output 1080x1920, 30 fps; final mux settings unchanged: H.264 high crf 19, yuv420p bt709, AAC 192k 48 kHz stereo, loudness -14 LUFS (existing `sketch.py` chain).
- Sketch length for v4 jobs: 40-65 s; warn above 65 s (`V4_WARN = 65`).
- Voice stays Kokoro; music/SFX/mix stay in Python.
- Body plan (§4): head 35-46% of height, body ~0.6 head width with no neck, long thin legs ~0.8-0.9 head diameter, noodle limbs (elbows bow out ~20 px at head r = 80 px), small round dark mittens, clothes painted on, baked side shade, outline heavier at the bottom, painted at 2x, card faces the camera, invisible shadow twin, violet contact pool `#1A0E38` at ~0.6 opacity.
- Our twist: line colour = a dark navy chosen by Yasser in Task 4 (never the skill's `#160C0E`); head shapes `round` and `squircle` only; Yanked red `#e64639` on the hook title box, the card frame and one red object in every set.
- Motion (§5): still between actions (breathing only, head moves ≤ 1 px); action = wind-up 6-12 f → move 3-7 f → hold; no overshoot; feet planted; face switches on its word, body follows ~12 f later; one face per phrase, held 8-30 f, head tilt 7-17°.
- Light (§6): the skill's locked light exactly (one visible light per shot, rim crescent ~9 px outside the outline on the light side, violet shadows/fill, colour glow incl. characters, real floor reflections); presets `lamp`, `day`, `dusk`, `night`.
- Camera (§8): never stops; a new visual idea every 2-4 s; vertical FOV 64-72°; camera height 0.5-1.3 m; depth of field in every shot; a whoosh SFX on every fast move.
- Captions: groups of up to 3 words / ~15 letters, active word `#ffe500` with a pop (118% → 100% in 90 ms), key word in the speaker's colour, hook title red box `#e64639` ~2.2 s, cards yellow slam (max 28 chars, max 2.6 s). Same rules as `engine\sketch.py` `word_groups`, `key_index`, `write_ass`.
- Hard rules (CLAUDE.md): Claude never posts; Yasser approves every reel; ask before any install beyond Node, before publishing the app and before pushing.
- Never break the live Blender pipeline: every change to `sketch.py` is behind `job.get("engine") == "v4"`.

## Review Focus

1. **Whisper returns different words than the script** (numbers said as words, contractions, a missed word): captions and face switches must still land on every script word, using the letter-count estimate for unmatched words, never crash. → test in Task 2.
2. **A line with one or two words, or a silent beat** (pause only): acting planner must still give one face, hold ≥ 8 f, and no mouth movement on silence. → test in Task 8.
3. **Character the painter does not know a part of** (`stick` field value with no v4 drawing yet): paint a neutral fallback and print `CHAR_FALLBACK <id> <field>=<value>`, never fail the render. → test in Task 4.
4. **Two speakers back to back with almost no gap**: camera planner must not cut twice within 1 s and must keep the 2-4 s idea rhythm. → test in Task 9.
5. **Node render fails or times out**: `sketch.py` must stop with a clear `RuntimeError("v4 render failed: …")` carrying the last Node log lines, like the Blender branch does. → test in Task 11.

---

### Task 0: Tools and the empty Remotion project

**Files:**
- Create: `engine\v4\package.json`, `engine\v4\tsconfig.json`, `engine\v4\remotion.config.ts`, `engine\v4\src\index.ts`, `engine\v4\src\Root.tsx`, `engine\v4\src\Sketch.tsx`, `engine\v4\vitest.config.ts`, `engine\v4\test\smoke.test.ts`
- Modify: `.gitignore` (add `engine/v4/node_modules/`, `engine/v4/out/`)

**Interfaces:**
- Produces: composition id `"Sketch"` taking `inputProps: { timeline: Timeline }` (type in Task 3), size 1080x1920, fps 30, `durationInFrames = timeline.frames` via `calculateMetadata`.

- [x] **Step 1:** Ask Yasser to confirm, then install Node.js LTS system-wide (`winget install OpenJS.NodeJS.LTS`, approved in the design). Verify: `node --version` prints v22 or later.
- [x] **Step 2:** Ask Yasser before `npm install` in `engine\v4` (local packages only): `remotion@4 @remotion/cli@4 @remotion/renderer@4 @remotion/bundler@4 @remotion/three@4 @react-three/fiber@9 three@0.180 react@19 react-dom@19`, dev: `typescript vitest @types/three @types/react`.
- [x] **Step 3:** Write `test\smoke.test.ts`: imports `Root` and asserts the module exports a function. Run `npx vitest run` → PASS.
- [x] **Step 4:** Render a still of an empty `Sketch` (grey background, a three.js cube) with `npx remotion still Sketch out\smoke.png --props=fixtures\empty.json`. Open the PNG and look: a cube on grey, 1080x1920.
- [x] **Step 5:** Commit `engine/v4` scaffold + `.gitignore`.

### Task 1: Pick the idea and write the slice script

**Files:**
- Create: `engine\v4\fixtures\slice_job.json` (the job the slice renders; same fields as an app job from `renderLocal` in `app\index.html` ~line 1503, plus `"engine": "v4"`)

- [x] **Step 1:** Read the idea bank and recent reel numbers from the artifact db (`ideas/`, `sketches/` collections of slug `56dfd669-…`). Rank the top 3 ideas with Black Crown rules (`docs\black-crown.md`), each with one line why. Ask Yasser to pick (Black Crown's #1 recommended).
- [x] **Step 2 (approved 2026-12-20):** Write the script with the app's rules (spine BUT/THEREFORE, every line follows the one before, punchline planted, ends on the punchline) but the v4 length: 40-65 s ≈ 100-160 words, 10-18 beats, max 2 sets of events. One set only, from: living, kitchen, office, street, park, station, beach, factory, farm. Use existing cast ids with their current `stick` specs copied from the `cast/` collection. Show the script to Yasser and wait for his OK.
- [x] **Step 3:** Save `slice_job.json` with `engine:"v4"`, `quality:"final"`, `out` under `jobs\v4_slice\`. Commit the fixture.

### Task 2: Word timestamps (Python)

**Files:**
- Create: `engine\words.py`, `engine\tests\test_words.py`

**Interfaces:**
- Produces: `word_times(clip: np.ndarray, sr: int, text: str) -> list[dict]` → one dict per script word, in order: `{"w": str, "t0": float, "t1": float, "src": "whisper"|"est"}`, times in seconds from clip start. `estimate_times(dur: float, words: list[str]) -> list[dict]` (letter-count split, same idea as `sketch.py` lines 310-320, `src:"est"`). `align(script_words: list[str], heard: list[tuple[str,float,float]]) -> list[dict]` (pure; difflib on normalised lowercase words without punctuation; unmatched script words get times interpolated between matched neighbours).

- [x] **Step 1: Write failing tests** (`python -m unittest engine.tests.test_words`):
  - `test_align_exact`: script `["Rent","is","due"]`, heard `[("rent",0.0,0.3),("is",0.3,0.4),("due",0.4,0.8)]` → t0s `[0.0,0.3,0.4]`, all `src=="whisper"`.
  - `test_align_mismatch` (Review Focus 1): script `["I","owe","20","dollars"]`, heard `[("i",0,0.1),("owe",0.1,0.3),("twenty",0.3,0.6),("dollars",0.6,1.0)]` → 4 results, `"20"` gets t0 0.3 t1 0.6, times strictly non-decreasing.
  - `test_align_missing_word`: script 3 words, heard only the first and last → middle word interpolated between them, `src=="est"`.
  - `test_estimate_sum`: `estimate_times(2.0, ["a","bbbb"])` → last t1 == 2.0, longer word gets the longer slot.
- [x] **Step 2:** Run → FAIL (module missing).
- [x] **Step 3:** Implement `words.py`. `word_times` runs faster-whisper `small.en` (CPU, `int8`, `word_timestamps=True`) once per clip (model loaded lazily and cached), then `align`. If faster-whisper is not installed or fails, return `estimate_times` and print `WORDS_ESTIMATED`. Ask Yasser before `pip install faster-whisper` and before the model download (~0.5 GB).
- [x] **Step 4:** Run tests → PASS. Then run `word_times` on one real Kokoro clip of a slice line and print the words with times; listen-check two words in an audio player (NOT done: needs ears).
- [x] **Step 5:** Commit.

### Task 3: Timeline (Python ⇄ Node contract) and the `sketch.py` v4 branch, render stubbed

**Files:**
- Create: `engine\v4bridge.py`, `engine\tests\test_v4bridge.py`, `engine\v4\src\timeline.ts`, `engine\v4\src\char\spec.ts` (the `CharSpec` type only: every `stick` field + `head: "round"|"squircle"` + `line: string`; Task 4 adds `LINE_DEFAULT`)
- Modify: `engine\sketch.py` (branch after the timing loop; constants `V4_WARN = 65`)

**Interfaces:**
- Produces (TS, `timeline.ts`, mirrored as plain dicts in Python):
  ```ts
  type Word = { w: string; t0: number; t1: number; key: boolean };
  type BeatV4 = { who: string; say: string; action: string; face: string|null; cam: string|null;
                  fx: {do: string; what: string; color?: string; stay?: boolean}[]; card: string;
                  t0: number; t1: number; s0: number; dur: number; words: Word[]; env: number[] };
  type CastV4 = { id: string; name: string; color: string; x: number; char: CharSpec };
  type Timeline = { version: 1; fps: 30; frames: number; width: 1080; height: 1920; quality: "draft"|"final";
                    set: string; mood: string; props: object[]; cast: CastV4[]; beats: BeatV4[];
                    hookTitle: string; handle: string; draftLabel: string; still?: number };
  ```
- Produces (Python): `char_from_stick(stick: dict, color: str) -> dict` (CharSpec as dict: same fields as `stick` + `head: "round"|"squircle"` chosen from the seed, `line: <navy hex from Task 4>`); `build_timeline(job: dict, sbeats: list, total: float, nfr: int, cast: list, quality: str) -> dict`; `run_node(args: list[str], work: str) -> list[str]` (stdout lines; raises `RuntimeError("v4 render failed: " + last 6 lines)` on non-zero exit, timeout 6 h).
- Consumes: `words.word_times` (Task 2), `sketch.key_index` (existing) to set `Word.key`.

- [x] **Step 1: Failing tests:** `test_char_from_stick_keeps_colours` (top colour and hat survive, `head` in `{"round","squircle"}`); `test_build_timeline_frames` (frames == `nfr`, every beat has `words` with non-decreasing t0, exactly one `key` word on lines of 4+ words); `test_run_node_error` (a command that exits 1 → `RuntimeError` starting `"v4 render failed"`).
- [x] **Step 2:** Run → FAIL.
- [x] **Step 3:** Implement `v4bridge.py`. In `sketch.py` main: when `job.get("engine") == "v4"`, use `V4_WARN`, compute `words` per spoken beat with `word_times` (narrator beats are not used in v4), write `timeline.json` next to `job.json`, and for now stop with `say("DONE", timeline_path)`.
- [x] **Step 4:** Run tests → PASS. Run `python engine\sketch.py engine\v4\fixtures\slice_job.json` and open `timeline.json`: words look right, frames ≈ total × 30.
- [x] **Step 5:** Run one old-style job (no `engine` field, `quality:"draft"`) to prove Blender is untouched: it renders as before.
- [x] **Step 6:** Commit.

### Task 4: Character painter + line colour pick

**Files:**
- Create: `engine\v4\src\char\paint.ts`, `engine\v4\src\char\parts\*.ts` (hair, headwear, tops, bottoms, shoes, facial, glasses, extras — only values the slice cast uses), `engine\v4\src\tools\CharSheet.tsx` (composition `"CharSheet"`), `engine\v4\test\paint.test.ts`

**Interfaces:**
- Modify: `engine\v4\src\char\spec.ts` (add `LINE_DEFAULT` after the Step 5 checkpoint).
- Produces: `type Pose = { lean: number; headTilt: number; armL: [number,number]; armR: [number,number]; legBend: number; breath: number }` (radians/0-1); `paintChar(ctx: CanvasRenderingContext2D, spec: CharSpec, pose: Pose, face: FaceState, light: {side: -1|1}) : void` paints into a 448x576 canvas at 2x (896x1152); `CARD_PX_PER_M = 220`. `knownParts(spec): {field: string; value: string; known: boolean}[]`.
- Consumes: `FaceState` from Task 5 (until Task 5 lands, a neutral face).

- [x] **Step 1: Failing tests:** `knownParts` lists every set field of a spec; an unknown `top.type` (`"tank"`) is `known:false` (Review Focus 3); `paintChar` with an unknown part does not throw (jsdom/`@napi-rs/canvas` canvas) and logs `CHAR_FALLBACK <id> top.type=tank`.
- [x] **Step 2:** Run → FAIL.
- [x] **Step 3:** Implement the body plan (Global Constraints) and the parts the slice cast needs. Head fill `#FCF9F4`-ish off-white, side shade on the side away from `light.side`, outline in `spec.line`, drawn twice with the bottom pass offset down-right (~1.2/2.8 px).
- [x] **Step 4:** Tests → PASS. Render `CharSheet` stills: each slice cast member front, in **three candidate navy line colours** side by side. Look at them; fix anything off.
- [ ] **Step 5:** **Checkpoint: Yasser picks the line colour** from the sheet. Put it in `spec.ts` as `LINE_DEFAULT` and in `v4bridge.char_from_stick`. Commit.

### Task 5: Face kit (19 moods) and mood mouths

**Files:**
- Create: `engine\v4\src\char\faces.ts`, `engine\v4\src\char\mouth.ts`, `engine\v4\src\tools\FaceSheet.tsx` (composition `"FaceSheet"`), `engine\v4\test\faces.test.ts`

**Interfaces:**
- Produces: `MOODS` = the 19 mood names (`neutral, happy, laugh, sad, angry, rage, scared, shock, surprised, smug, confused, tired, embarrassed, worried, greedy, wink, squint, sob, bored`); `FACE_ALIAS: Record<string, Mood>` mapping today's 11 app faces onto them; `type FaceState = { mood: Mood; open: number /*0-1 mouth opening*/; blink: number /*0-1*/ }`; `paintFace(ctx, spec, face: FaceState, light)`; `mouthShape(mood): "leaf"|"smirk"|"o"|"squiggle"|"teeth"|"grin"|"open"` and each mood's open shape (angry/rage → teeth, happy/laugh → grin, scared/shock → open o).
- Consumes: Task 4 painter (head geometry: eye anchor, mouth anchor).

- [ ] **Step 1: Failing tests:** `MOODS.length === 19`; every app face (`neutral, happy, laugh, sad, angry, scared, surprised, smug, confused, tired, embarrassed`) has a `FACE_ALIAS`; `mouthShape("angry") === "teeth"`; `paintFace` with `open: 0` and `open: 1` both run for every mood.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement (default eye = tapered brow stroke + flat-topped half-oval eye; other eyes per §4 face kit). **Step 4:** Tests → PASS; render `FaceSheet` (19 moods × open/closed) and look at it; fix unreadable faces.
- [ ] **Step 5:** Commit.

### Task 6: Lit card in the 3D world

**Files:**
- Create: `engine\v4\src\char\LitCard.tsx`, `engine\v4\src\char\cardShader.ts`, `engine\v4\src\char\texCache.ts`

**Interfaces:**
- Produces: `<LitCard spec pose face x z lights />` — a plane 220 px/m facing the camera (yaw only; tilt back when seen from above: `tilt = clamp((pitch-0.25)*0.75, 0, 0.75)`), lit by up to 4 lights with pillow normals from the blurred alpha, rim crescent outside the outline on the light side, brightness soft-capped at 0.8; invisible shadow twin (alphaTest) facing the shadow light; contact pool `#1A0E38` 0.6 opacity. `texCache` keys on spec + pose rounded to 0.25 steps, max 40 textures.
- Consumes: `paintChar`, `paintFace` (Tasks 4-5).

- [ ] **Step 1:** Implement (reuse the skill's `Scene.tsx`/`lightkit.tsx` approach; policy allows reusing its code).
- [ ] **Step 2:** Render stills: one character under a lamp from the left, then from the right, then backlit. Check by eye: rim on the lamp side only, shadow on the floor/wall, eyes stay black (no bloom fog). Fix and re-render until all three pass.
- [ ] **Step 3:** Commit.

### Task 7: Light kit, the slice's set, its props and events

**Files:**
- Create: `engine\v4\src\light\kit.tsx` (presets), `engine\v4\src\light\post.tsx` (bloom before tone mapping, floor reflection pass), `engine\v4\src\sets\<set>.tsx` (the one set from Task 1), `engine\v4\src\sets\index.ts`, `engine\v4\src\props\<name>.tsx` (only props in `slice_job.json`), `engine\v4\src\fx\<do>.tsx` (only events in `slice_job.json`)

**Interfaces:**
- Produces: `LIGHT_PRESETS: Record<"lamp"|"day"|"dusk"|"night", Preset>` with the §6 values; `MOOD_TO_PRESET` (today's moods: indoor_warm/indoor_cool → lamp, day/morning/overcast → day, golden/storm → dusk, night → night); `SETS: Record<string, SetDef>` where `SetDef = { build(): JSX.Element; marks: number[] /*cast x*/; practical: {pos:[number,number,number]; color: string} /*the visible light*/; bounds: Box /*for Task 9*/ }`; every set contains one red `#e64639` object.
- Consumes: `LitCard` (Task 6).

- [ ] **Step 1:** Implement presets and post-processing; then the set (rich detail, glossy floor ~0.3 roughness, contact discs under props), then the slice's props and events (same names as today's `world.py`/`fx_blender.py` so job fields stay valid).
- [ ] **Step 2:** Render 4 stills: wide, medium, low-angle, close, with the cast standing at `marks`. Check by eye against §6 targets (shadows violet, darkest 5% ≈ 30, colourful, one visible light); measure brightness with a short Python/PIL check and print median + 5th percentile.
- [ ] **Step 3:** Commit.

### Task 8: Acting planner and motion

**Files:**
- Create: `engine\v4\src\act\plan.ts`, `engine\v4\src\act\motion.ts`, `engine\v4\test\act.test.ts`

**Interfaces:**
- Produces: `planActing(t: Timeline): ActTrack[]` where `ActTrack = { id: string; faces: {f: number; mood: Mood; tilt: number}[]; actions: {f: number; name: string; wind: number; move: number}[]; talk: {f0: number; f1: number; env: number[]}[] }`; `poseAt(track: ActTrack, f: number, base: Pose): {pose: Pose; face: FaceState}`. Phrases = split on `, . ! ? — ;` and every 5-7 words; one face per phrase on its first word (beat `face` or `ACTION_FACE`-style default, `*word*` marks may override later in Plan 2).
- Consumes: `Timeline` (Task 3), `MOODS`/`FACE_ALIAS` (Task 5).

- [ ] **Step 1: Failing tests:**
  - face switch frame == round(word.t0 × 30) + beat offset; each face held ≥ 8 f and ≤ 30 f unless the phrase is longer (then a head-tilt change, same mood);
  - head tilt magnitude between 7° and 17° at each switch;
  - each action: wind-up 6-12 f, move 3-7 f, then hold; body action starts 12 f after its face switch (± 2);
  - no overshoot: pose angle never passes the target during the move;
  - between actions the pose is constant except `breath` (head ≤ 1 px at 80 px head radius);
  - mouth `open > 0` only inside `talk` ranges of that character; a silent beat → no talk range, still one face ≥ 8 f (Review Focus 2);
  - a 1-word line → one face, one talk range.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement. Mouth open = beat `env` value at that frame (same envelope as `sketch.envelope`, gated under 0.12). Listeners stay still, eyes toward the speaker. **Step 4:** Tests → PASS. **Step 5:** Commit.

### Task 9: Camera planner and whoosh times

**Files:**
- Create: `engine\v4\src\cam\plan.ts`, `engine\v4\src\cam\Camera.tsx`, `engine\v4\test\cam.test.ts`, `engine\v4\plan.mjs` (CLI: `node plan.mjs <timeline.json> <plan.json>`)

**Interfaces:**
- Produces: `planCamera(t: Timeline, set: SetDef): Shot[]` where `Shot = { f0: number; f1: number; from: CamKey; to: CamKey; fast: boolean; cut: boolean }`, `CamKey = { pos: [n,n,n]; target: [n,n,n]; fovV: number; focus: number; fstop: number }`. `plan.json` = `{ shots: Shot[], whoosh: number[] /*seconds of fast moves*/ }`.
- Consumes: `SetDef.bounds`, `SetDef.marks` (Task 7), `planActing` talk ranges (Task 8) to know the speaker.

- [ ] **Step 1: Failing tests:**
  - every shot lasts 60-120 f (2-4 s) except the last; the camera position changes every frame (never stops);
  - `fovV` in [64, 72]; camera height in [0.5, 1.3] m;
  - no two cuts within 30 f, also when two speakers alternate with < 0.3 s gap (Review Focus 4);
  - camera position inside `bounds` and outside every prop box listed in the set;
  - `whoosh` contains the start time of every `fast` shot.
- [ ] **Step 2:** Run → FAIL. **Step 3:** Implement shot ideas from §8 (push, pull, orbit, low slide, over-shoulder, POV, rise) with DOF on; the speaker is the subject, a listener reaction shot allowed on the punchline. **Step 4:** Tests → PASS. **Step 5:** Commit.

### Task 10: Captions, hook title and cards in Remotion

**Files:**
- Create: `engine\v4\src\caps\Captions.tsx`, `engine\v4\src\caps\groups.ts`, `engine\v4\src\caps\HookTitle.tsx`, `engine\v4\src\caps\Card.tsx`, `engine\v4\test\caps.test.ts`

**Interfaces:**
- Produces: `wordGroups(words: Word[], maxW = 3, maxC = 15): Word[][]` (same rules as `sketch.word_groups`: break after `. ! ?`, after a comma once the group has 2 words, no lonely last word); components drawn over the 3D canvas.
- Consumes: `Timeline` words (Task 3); fonts: Arial Black (as today) bundled via `staticFile` if licensed on the machine, else a free heavy font (builder picks, one line in the commit message).

- [ ] **Step 1: Failing tests:** `wordGroups` on 3 lines from `slice_job.json` (pick one with a comma, one with `?` mid-line, one 4-word line) returns exactly what `sketch.word_groups` returns for them (run the Python function once and paste its output into the test as the expected value).
- [ ] **Step 2:** FAIL → **Step 3:** implement (active word `#ffe500` pop 118→100% in 90 ms on its exact `t0`; key word in speaker colour brightened like `sketch.bright`; hook title red box `#e64639` 0-2.2 s; cards per Global Constraints; captions never cover faces: place them in the lower third unless a face is there in that shot, then upper third) → **Step 4:** PASS + render 3 stills (hook, mid line, card) and look. **Step 5:** Commit.

### Task 11: Render CLI and the end-to-end run

**Files:**
- Create: `engine\v4\render.mjs` (CLI: `node render.mjs <timeline.json> <plan.json> <out.mp4> [--still N] [--draft]`, prints `FRAME n` lines like Blender did)
- Modify: `engine\v4\src\Sketch.tsx` (assemble set + cards + camera + captions), `engine\sketch.py` (replace the Task 3 stub), `engine\tests\test_v4bridge.py`

**Interfaces:**
- Consumes: everything above. `sketch.py` v4 order: TTS → words → `timeline.json` → `node plan.mjs` → audio mix (+ whoosh SFX at `plan.whoosh` using the existing `sfx("walk_in")` whoosh sound, ~6 dB under voices) → `node render.mjs` (silent `picture.mp4`) → ffmpeg mux `picture.mp4` + `mix.wav` with the existing settings (no ASS step) → `say("DONE", out)`.
- Draft = `--draft`: half size, no reflections/DOF/bloom, first beats up to `DRAFT_MIN`/`DRAFT_MAX` as today.

- [ ] **Step 1: Failing test** (Review Focus 5): `run_node` with a fake script that prints 10 lines and exits 2 → `RuntimeError` whose message contains the last line.
- [ ] **Step 2:** FAIL → **Step 3:** implement → **Step 4:** PASS.
- [ ] **Step 5:** Run the draft: `python engine\sketch.py engine\v4\fixtures\slice_job.json` with `quality:"draft"`. Watch it. Check: faces switch on words, mouths only on sound, camera never stops, whooshes on fast moves, captions in sync.
- [ ] **Step 6:** Run the final (time it; render time doesn't matter but note it in PLAN.md). Watch the whole video. Make a contact sheet (one frame per 2 s) with ffmpeg and look at it for clipping, hidden faces, captions over faces.
- [ ] **Step 7:** Commit. Update `PLAN.md` (what was built, render time, problems seen).

### Task 12: Yasser judges the look

- [ ] **Step 1:** Show Yasser the final video, the contact sheet and one Blender reel side by side (send with SendUserFile). List what is still missing in the slice (other sets, library, checks, app switch).
- [ ] **Step 2:** If approved: write Plan 2 (`docs/superpowers/plans/<date>-engine-v4-full.md`) from the spec's remaining parts. If not: note his feedback in `PLAN.md`, fix in this plan's tasks, re-render.
- [ ] **Step 3:** Ask before pushing the commits.
