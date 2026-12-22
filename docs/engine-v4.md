# Engine v4 (Remotion + three.js)

Painted 2D characters in a lit 3D world. Lives in `engine\v4\`. `engine\sketch.py` runs it for jobs with `"engine": "v4"`; every other job still goes to Blender.

## From an idea to a video
1. Write the sketch as JSON (example: `engine\v4\fixtures\idea_1.json`).
2. `python engine\make_job.py <sketch.json>` checks it (unknown sets, faces, actions, people on top of each other, length) and writes `jobs\v4_<title>\job.json`.
3. `python engine\sketch.py jobs\v4_<title>\job.json` makes `final.mp4` (about 4-5 minutes for 40-50 s, on the RTX).
4. Make a contact sheet and look at it: `ffmpeg -i final.mp4 -vf "fps=1.5,scale=200:-1,tile=12x7" -frames:v 1 sheet.png`.

Quality: `draft` (first seconds, half size, no blur or reflections), `preview` (whole reel, half size), `final`.

## Sketch fields v4 adds
| Field | What |
|---|---|
| `marks` | where each one starts: `{"max": -0.9}`, metres, 0 = middle. Keep people 0.8 m or more apart |
| (places) | `sketch.py` asks `v4bridge.stage_plan`: at most 4 people on stage at once (a job that would put 5 or more there stops before the voices, naming the line). When the people on stage change, everyone there goes to the places for that many (1: 0; 2: ±0.8; 3: -1.25/0/1.25; 4: -1.6..1.6, the old places), as extra `move` / `also` moves; the script's own move wins; a newcomer comes in on the side of someone leaving in the same line, else right, left, ... A cast where every member has `x` keeps it. `walk_out` leaves by the nearer side of the picture (`plan.ts`) |
| beat `move` | x the speaker walks to on this line |
| beat `look` | `camera`, `other`, `away`, `around`. Empty = at the one they talk to, with glances at the camera |
| beat `react` | the listeners' face, from the key word on |
| beat `also` | directions for the others: `[{"who", "move", "look", "action": "walk_out"}]` |
| beat `fx` | `{"do": "drop" or "appear", "what": prop, "x", "y", "scale", "text", "n", "stay"}` |
| `ending` | `"ab"`: the last beat asks the viewer A or B. Its card comes in with the line and stays, and the reel ends 1.5 s after the last word instead of 0.45 |
| `fps` | frame rate of the video: 24, 30, 60, 120 or 144 (default 30, which gives exactly the frames reels always had). Render time grows with it (about x fps/30: 60 takes twice as long, 144 almost five times). Instagram, TikTok and Shorts play 60 at most, so 120 and 144 are only for other uses |
| beat `audio` | a recorded line instead of Kokoro, path relative to the job file (made by `split_take.py`) |
| cast `voice_fx` | `"robot"` |
| cast `char` | v4-only look on top of `stick`: `{"kind": "robot", "head": "rect", "eyes": "#3ef0ff"}`, or a whole thing `{"kind": "thing", ...}` (see Things) |

Sets: office, living, kitchen, street (dusk, day, night), park (day, golden, night).
Cameras: push, pull, close, face, low, over, two, wide, orbit, rise, sweep (shows the telling part of the set).
Faces: the 19 moods in `src\char\moods.ts`. Props: `src\props\index.tsx`. Cast: `fixtures\cast.json`.

## Frame rate
Every timing in `act\`, `cam\` and `fx\` is in seconds: the old frame counts were tuned at 30 fps and `at30(n, fps)` in `src\time.ts` turns them into frames at the reel's rate (`sec(s, fps)` for seconds), so a face is still held 0.27-1 s, the body follows 0.4 s later, a blink is 0.13 s, a shot is 1.33-4 s and a drop falls 1/3 s at any fps. `timeline.json` carries `fps`, `frames` = ceil(seconds x fps) and one mouth value per frame at that fps; `render.mjs --still/--frames` take frames at that fps. The plans carry the fps (`ActTrack.fps`, `Shot.fps`) so `poseAt` and `camAt` need no timeline. `test\fps.test.ts` holds a hash of every plan and frame of three real 30 fps reels made before the change: if it fails, approved reels would render differently.

## Graphics API (job field `gl`)
`job.json` may carry `"gl": "vulkan" | "directx" | "opengl"` (missing = `vulkan`; anything else stops the job with a clear error before the voices are made). It is a **laptop setting, not part of the reel**: the picture is the same (frame 60 of `test_phase1_ab`: Vulkan vs DirectX SSIM 0.997, Vulkan vs OpenGL 0.994), so it is not in the app's renderKey and changing it does not un-approve reels. `sketch.py` passes it as `render.mjs --gl <api>` for videos and stills.
- `vulkan` -> Remotion `gl: 'vulkan'`; `directx` -> `gl: 'angle'` (ANGLE's default on Windows, Direct3D 11); `opengl` -> `gl: 'angle'` plus `flags: {'use-angle': 'gl'}` (Remotion's flags option removes any other `--use-angle`, so Chrome gets exactly one). Measured: with the switch given twice Chrome uses the **last** one.
- `render.mjs` adds `--force_high_performance_gpu` to every Chrome it starts: Vulkan and DirectX then draw on the **RTX 2050**. **OpenGL always draws on the Intel UHD** on this laptop (measured with the flag, the low-power flag and none): offered as "built-in card only, slower".
- Every render prints one line with the card and API that really drew, from the page's WebGL `UNMASKED_RENDERER` (`src\Stage.tsx` logs `GPU_RENDERER ...` once per page, `render.mjs` reads it with `onBrowserLog`): `GPU NVIDIA GeForce RTX 2050 (Vulkan)`. `WARNING:` lines (render goes on) when Vulkan/DirectX drew on Intel while Windows lists an NVIDIA/AMD card, when Chrome used another API than asked, or when it drew on the CPU (SwiftShader, or "Microsoft Basic Render Driver", which Chrome falls back to when ANGLE gets a backend it cannot start).
- If the chosen API fails before anything is drawn (Chrome/Remotion/WebGL error), `render.mjs` prints `GPU_FALLBACK <API> did not start (...); trying again with DirectX` and renders once more with DirectX. `sketch.py` shows the GPU, WARNING and fallback lines as STEP notes.
- Measured 2026-12-21 (Chrome 159, `test_phase1_ab`, includes the ~5 s bundle): still frame Vulkan 15.7 s, DirectX 12.7 s, OpenGL 14.0 s; `--frames 30` Vulkan 20.0 s, DirectX 21.8 s, OpenGL 25.9 s (one run each).
- `YF_SHOW_CHROME_ARGS=1` makes `render.mjs` print the `--use-gl/--use-angle/--use-vulkan` switches Chrome gets and the raw renderer string. Pure logic in `gpuApi.mjs` (tested in `test\gpuApi.test.ts`).

## Things (any object in the character style)
A cast member's `char` may be a **thing** instead of a person: a monster, car, machine, animal or prop, painted with the characters' own ink (the same `inked()` double navy outline, the same violet `shadeAcross` shade, the same `paintFace` faces), lit by the same LitCard shader and moving with the reel. Code: `v4\src\thing\spec.ts` (types, `normThing`, `thingCard`, `abilities`; pure, also read by the planners), `v4\src\thing\paint.ts` (`paintThing`, `thingPose`, `thingKeyParts`). Examples: `v4\fixtures\things\car.json`, `monster.json`, `animal.json`.

**ThingSpec** `{kind: "thing", name, line, size: {w_m, h_m}, view, palette: {main, second, accent, eyes}, parts: [...], rig: {...}, face?: {...}}`
- Every `x, y` is in **metres** in the thing's own frame at rest: x from the middle, y up from the ground (the ground middle stands on the cast member's mark). `size`: 0.3-6 m wide, 0.3-4 m tall. `view`: `side` (drawn facing right, mirrored when it goes or looks left) or `front` (the face slides with the look, like a character's).
- **Part** `{id, parent?, shape, x, y, w, h, r?, pts?, rot?, color, shade?, z, pivot, joint?, detail?}`, at most 40. `shape`: `ellipse`, `rrect` (r = corner roundness 0-1), `capsule`, `blob` (seeded lumpy ellipse, r = lumpiness), `tri` (point up), `arc` (a dome: top half of an ellipse, flat bottom), `poly` (3-12 `pts` as fractions of w, h, y up; r = corner rounding). `rot` degrees, clockwise on screen. `color`: `main`, `second`, `accent`, `eyes`, `white`, `dark` or `#rrggbb` (too dark colours are lifted off the outline, like costumes). `shade` defaults to on for parts 12 cm or bigger. `z` = drawing order. `pivot`: `center`, `top`, `bottom`, `left`, `right` or `[fx, fy]` (fractions of the part's box). A child keeps absolute coordinates; `parent` only means it follows the parent's joints.
- **Joints** (`range` in degrees, `bob` in cm; `speed` per second; `phase` 0-1): `spin` turns by distance rolled / radius (a wheel never slips; `speed` adds a steady spin for fans), `swing` follows the stride while walking (legs; phases alternate 0 / 0.5 when not given), `jaw` opens with the voice (hinged on a side it swings down, hinged on top it drops), `wag` swings with time and faster while walking (tails, antennas, ears), `bob` moves up and down.
- **detail** (max 8 a part, clipped inside it): `stripes` (n, dir h/v; with a colour they are bands), `dots` (rivets, buttons), `spots` (seeded patches, `second` by default), `line` (x1, y1, x2, y2 fractions; seams, doors).
- **rig** `{type: none|wheels|walker|creature|machine, walk?, roll?, bob?, idle?}`: `walk` = metres per stride (default half the height), `roll` = how much a car body rocks when rolling (0-1), `bob` = idle breathing (0-2), `idle` = scale of idle wags (0-2). Wheels and root legs stay on the ground; the body bobs a little each step.
- **face** `{part, x, y, scale, style: human|screen|none, mouth?}`: x, y fractions of the part's box, scale 1 = a character's face. `human` = the character eyes, brows and mouth; `screen` = the robot screen. With a jaw the face's own mouth is left out unless `mouth: true`.
- There is **no text field**: a thing cannot carry a logo or a brand name. `normThing` also refuses a short list of known character and brand names (renamed `thing`); the generator's prompt must forbid brands, logos and known characters or monsters, and real people only as cartoon parody.

**Validation.** `normThing(raw)` never throws: it whitelists shapes, joints, rigs, pivots and colours, clamps every number, drops parents that do not exist and breaks parent loops, forces the navy line, and lists each change as `field=value`; the painter prints each once as `THING_FALLBACK <id> <field>=<value>` (like `CHAR_FALLBACK`). `make_job.py` names the same mistakes as PROBLEM lines before a render (`thing_problems`, lists kept in step with `spec.ts`).

**In a reel.** A sketch cast entry may be a thing written in place: `{"id": "putt", "name": "Putt-Putt", "char": {ThingSpec}, "voice"?: ..., "speed"?: ...}`. It needs no lines (a silent prop or pet) but may speak (jaw or face mouth). The stage check gives it room by its width (half its width each side; people count 0.4 m). `v4bridge.char_of` keeps the spec as it is (only the line forced): person fields are never mixed in. The acting planner asks `abilities(char)`: things make no gestures and no head tilts (`hasArms`/`canTilt`/`gestures` false; robots keep exactly what they had) but walk in and out, move, look (a side-view thing faces where it looks, and toward the middle when it looks at the camera) and talk. `travelAt(track, f)` (act/motion.ts) is the distance walked so far, always forward: it turns wheels and legs. The camera looks at the face height (`thingFaceHeight`) and shared shots stretch to a wide thing's ends.

**Cards and cache.** Each thing has its own card from its parts (`thingCard`: width, height, ground line; 220 card pixels a metre like characters, so an outline is 8.5 card px, the same as on people). Big things paint at less than 2x so the texture is at most 2048 px long; the thing cache (`thingTexture` in `texCache.ts`) holds as many pixels as 40 character cards. The painting key holds every joint angle (in 600ths of a turn, mod a whole turn), drops, the body bob, the face and the facing. The violet pool is as wide as the thing.

**App.** `src\tools\appPainter.ts` exports `paintThing`, `normThing`, `thingCard`, `cardOf(member)` (card size for any member) and `THING_KINDS`; `paint()` sends a thing to `paintThing` (`look.thing` moves its joints). Nothing reaches the app until `build_painter.mjs` is run.

**Check sheet.** `ThingSheet` (`src\tools\ThingSheet.tsx`) paints the given cast at one scale in four rows: rest, moving, talking, going left: `npx remotion still src/index.ts ThingSheet out.png --props=props.json` with `{"cast": [CastV4...]}`.

Looked at 2026-12-22 (ThingSheet with Brock + the three examples, and three half-size park reels where each thing walks or rolls in, talks with Brock and leaves): same outline and shade as the characters, wheels turn, legs swing, the jaw opens on the voice, tail and antenna wag, mirrored correctly when going left. Not solved: `v4bridge.stage_plan` still gives everyone the people places (it does not know widths), so a cast with a wide thing should carry its own marks.

## Recorded voices
`python engine\split_take.py <take.mp3> <job.json> <who> <folder>` cuts one take with all of a character's lines (in order, with pauses) into files and sets `audio` on the beats.

## Where things are
| Path | What |
|---|---|
| `engine\words.py` | word times (faster-whisper, letter-count estimate as a fallback) |
| `engine\v4bridge.py` | job to `timeline.json`, runs Node; `job_fps`, `job_gl` |
| `v4\render.mjs`, `v4\gpuApi.mjs` | renders a timeline in Chrome; graphics API choice and the GPU log line |
| `engine\voicefx.py` | robot voice, one loudness per speaker |
| `v4\src\act\` | who does what when (`plan.ts`) and the poses (`motion.ts`) |
| `v4\src\cam\plan.ts` | shot list and cuts (`plan.mjs` runs it for the whoosh sounds) |
| `v4\src\char\` | the painter: body, costume parts, faces, mouths |
| `v4\src\sets\`, `props\`, `fx\`, `light\` | the world |
| `v4\src\caps\` | captions, hook title, cards |
| `v4\src\thing\` | things: any object in the character style (spec, validator, painter) |
| `v4\src\tools\` | check sheets: CharSheet, FaceSheet, CardTest, SetTest, ThingSheet |

`src\light\lightkit.tsx` comes from the master-animated-shorts skill: its licence forbids sharing, so the repo stays private.
Planner files are also read by Node directly: they may only import files with no browser code, with the `.ts` ending.

## Tests
`npx vitest run` and `npx tsc --noEmit` in `engine\v4`; `python -m unittest discover -s engine\tests -t .` in the project folder.
