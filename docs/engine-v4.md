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
| beat `move` | x the speaker walks to on this line |
| beat `look` | `camera`, `other`, `away`, `around`. Empty = at the one they talk to, with glances at the camera |
| beat `react` | the listeners' face, from the key word on |
| beat `also` | directions for the others: `[{"who", "move", "look", "action": "walk_out"}]` |
| beat `fx` | `{"do": "drop" or "appear", "what": prop, "x", "y", "scale", "text", "n", "stay"}` |
| `ending` | `"ab"`: the last beat asks the viewer A or B. Its card comes in with the line and stays, and the reel ends 1.5 s after the last word instead of 0.45 |
| `fps` | frame rate of the video: 24, 30, 60, 120 or 144 (default 30, which gives exactly the frames reels always had). Render time grows with it (about x fps/30: 60 takes twice as long, 144 almost five times). Instagram, TikTok and Shorts play 60 at most, so 120 and 144 are only for other uses |
| beat `audio` | a recorded line instead of Kokoro, path relative to the job file (made by `split_take.py`) |
| cast `voice_fx` | `"robot"` |
| cast `char` | v4-only look on top of `stick`: `{"kind": "robot", "head": "rect", "eyes": "#3ef0ff"}` |

Sets: office, living, kitchen, street (dusk, day, night), park (day, golden, night).
Cameras: push, pull, close, face, low, over, two, wide, orbit, rise, sweep (shows the telling part of the set).
Faces: the 19 moods in `src\char\moods.ts`. Props: `src\props\index.tsx`. Cast: `fixtures\cast.json`.

## Frame rate
Every timing in `act\`, `cam\` and `fx\` is in seconds: the old frame counts were tuned at 30 fps and `at30(n, fps)` in `src\time.ts` turns them into frames at the reel's rate (`sec(s, fps)` for seconds), so a face is still held 0.27-1 s, the body follows 0.4 s later, a blink is 0.13 s, a shot is 1.33-4 s and a drop falls 1/3 s at any fps. `timeline.json` carries `fps`, `frames` = ceil(seconds x fps) and one mouth value per frame at that fps; `render.mjs --still/--frames` take frames at that fps. The plans carry the fps (`ActTrack.fps`, `Shot.fps`) so `poseAt` and `camAt` need no timeline. `test\fps.test.ts` holds a hash of every plan and frame of three real 30 fps reels made before the change: if it fails, approved reels would render differently.

## Recorded voices
`python engine\split_take.py <take.mp3> <job.json> <who> <folder>` cuts one take with all of a character's lines (in order, with pauses) into files and sets `audio` on the beats.

## Where things are
| Path | What |
|---|---|
| `engine\words.py` | word times (faster-whisper, letter-count estimate as a fallback) |
| `engine\v4bridge.py` | job to `timeline.json`, runs Node |
| `engine\voicefx.py` | robot voice, one loudness per speaker |
| `v4\src\act\` | who does what when (`plan.ts`) and the poses (`motion.ts`) |
| `v4\src\cam\plan.ts` | shot list and cuts (`plan.mjs` runs it for the whoosh sounds) |
| `v4\src\char\` | the painter: body, costume parts, faces, mouths |
| `v4\src\sets\`, `props\`, `fx\`, `light\` | the world |
| `v4\src\caps\` | captions, hook title, cards |
| `v4\src\tools\` | check sheets: CharSheet, FaceSheet, CardTest, SetTest |

`src\light\lightkit.tsx` comes from the master-animated-shorts skill: its licence forbids sharing, so the repo stays private.
Planner files are also read by Node directly: they may only import files with no browser code, with the `.ts` ending.

## Tests
`npx vitest run` and `npx tsc --noEmit` in `engine\v4`; `python -m unittest discover -s engine\tests -t .` in the project folder.
