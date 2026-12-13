# Engine

All scripts are run by the app as `python -u engine\<script> <args>` (see `runPy` in `app\index.html`).

## Stdout protocol
Every script prints lines the app reads:
- `STEP <text>`: what it is doing now
- `PROGRESS <0-100>`
- `DONE <path>`: finished file
- `ERROR <text>`
- `RESULT <json>`: final result (a `{"error": ...}` result means it failed)

## Scripts
| Script | What it does | Usage |
|---|---|---|
| `sketch.py` | Renders a sketch: Kokoro voices -> `scene.json` -> Blender (`blender_scene.py`) -> ffmpeg + ASS captions -> mp4. `still` in the job renders one frame to `still.jpg` instead. | `python sketch.py <job.json>` |
| `blender_scene.py` | Runs inside Blender: builds the set, the characters, animation, camera, lip-sync. Sheet mode renders a character review sheet. | started by `sketch.py` / `design.py` |
| `figure.py` | Builds a designed character (human, animal, robot) from a `design` spec, with the same rig as the old bean `Toon`. | imported by `blender_scene.py` |
| `design.py` | Character review sheet: front, three-quarter, face -> `front.jpg`, `three.jpg`, `face.jpg`, `sheet.jpg`. About 3 s. | `python design.py <job.json>` with `{"cast":[{id,name,design}]}` |
| `voice.py` | One Kokoro line for "Hear voice". | `python voice.py <voice> <speed> <out.wav> <text...>` |
| `trends.py` | YouTube Shorts from the last 7 days (search filter `sp=EgQIAxAB`) + Google Trends RSS. | `python trends.py <out.json> [geo] [extra topics...]` |
| `stats.py` | **Not used by the app any more** (numbers are typed by hand). Public numbers via yt-dlp (no login). | `python stats.py account <ig\|tt\|yt> <handle> [limit]` or `python stats.py urls <file.json>` |
| `usage.py` | Sums Claude Code token usage from `~/.claude/projects/**/*.jsonl`. | `python usage.py [days]` |
| `render.py` | Old news-format renderer. Kept because the other scripts import its helpers (`MODELS`, `say`, `write_wav`, `find_ffmpeg`). | |

## Sketch job.json
```json
{
  "out": "C:/Users/user1/Videos/Yanked_Sk01_Title.mp4",
  "title": "The Subscription",
  "set": "living | kitchen | office | street | park",
  "quality": "preview | final",
  "handle": "@yanked.x",
  "caption": "optional, saved next to the video",
  "cast": [{"id": "max", "name": "Max", "voice": "am_puck", "speed": 1.05, "design": {}}],
  "beats": [{"who": "max", "say": "line", "action": "talk", "cam": "close", "pause": 0.0}]
}
```
- `action`: talk, wave, point, shrug, jump, surprised, laugh, angry, sad, facepalm, think, dance, walk_in, walk_out, idle
- `cam`: wide, medium, close, over, low
- A cast member **without** `design` uses the old bean look (`color`, `body`, `hat`, `hat_color`, `glasses`, `tie`).

## Character design spec (`design`)
Written by Claude in the app's character studio, checked by `normDesign()` in the app, built by `figure.py`. All keys optional.

| Key | Values |
|---|---|
| `kind` | human, animal, robot |
| `height` | 0.7 - 1.3 |
| `build` | average, slim, stocky, round |
| `head` | `{shape: round/oval/square/long/pear/wide, size: 0.8-1.4}` |
| `skin`, `skin2` | `#hex` (fur or metal for animals/robots; `skin2` = muzzle/belly) |
| `eyes` | `{style: round/almond/wide/sleepy/dots/led, size, spacing, color}` |
| `brows` | `{style: normal/thin/bushy/none, color}` |
| `nose` | button, none, round, long, pointy, big, snout |
| `ears` | human, none, cat, dog, bunny, bear, mouse, fox |
| `mouth` | `{width: 0.7-1.4}` |
| `hair` | `{style: short/none/bald/buzz/messy/spiky/quiff/side_part/mohawk/bob/long/ponytail/pigtails/bun/afro/curly/mullet, color}` |
| `facial_hair` | none, stubble, mustache, beard, goatee |
| `top` | `{type: tshirt/hoodie/shirt/suit/jacket/sweater/dress/tank/uniform/labcoat/none, color, color2}` |
| `bottom` | `{type: pants/jeans/shorts/skirt/none, color}` |
| `shoes` | `{type: sneakers/boots/formal/none, color}` |
| `hands` | `#hex` gloves or paws |
| `tail` | none, cat, dog, fox, bunny, devil |
| `accessories` | up to 6 of: glasses, sunglasses, tie, bowtie, cap, beanie, tophat, crown, headband, headphones, earrings, necklace, scarf, backpack, watch, freckles, blush, mole, lashes, antenna, badge |
| `acc_color` | `#hex` |
| `seed` | integer; keeps random details (messy hair tufts, curls) the same in every render |

## Rig interface (what the animation code expects from a character)
`root`, `bob`, `tilt`, `face`, `eyes`, `pupils`, `brows`, `mouth`, `arms{-1,1}`, `legs{-1,1}`, `home`, `id`, plus `tz` (tilt rest height), `bz` (brow rest height), `mouth_w` (mouth rest width), `head_z` (head height, used by the camera).
