# Engine (Blender, the live one)

The new painted engine is described in `engine-v4.md`.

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
| `stick.py` | Builds a stickman character (v3 look) from a `stick` spec: drawn face with expressions, bending elbows and knees, costume kit. Same rig as `Figure`. | imported by `blender_scene.py` |
| `world.py` | The sets (v3 F2): 9 detailed worlds built in code (textured floors and walls, furniture, houses, far hills/skyline, clouds) and a prop kit (`PROPS`, 52 names) that a job can place by name. | imported by `blender_scene.py` |
| `figure.py` | Builds a designed character (human, animal, robot) from a `design` spec, with the same rig as the old bean `Toon`. | imported by `blender_scene.py` |
| `design.py` | Character review sheet: front, three-quarter, face -> `front.jpg`, `three.jpg`, `face.jpg`, `sheet.jpg`. About 3 s. | `python design.py <job.json>` with `{"cast":[{id,name,design}]}` |
| `voice.py` | One Kokoro line for "Hear voice". | `python voice.py <voice> <speed> <out.wav> <text...>` |
| `research.py` | Story sources (v3 F7): English Wikipedia search, plain-text extracts of the best 3 articles (7000 characters each) + the text of up to 5 pasted links (6000 each) -> `{topic, sources:[{id,title,url,text}], errors}`. Only the topic and links leave the laptop. | `python research.py <out.json> <topic> [link...]` |
| `trends.py` | YouTube Shorts from the last 7 days (search filter `sp=EgQIAxAB`) + Google Trends RSS. | `python trends.py <out.json> [geo] [extra topics...]` |
| `stats.py` | **Not used by the app any more** (numbers are typed by hand). Public numbers via yt-dlp (no login). | `python stats.py account <ig\|tt\|yt> <handle> [limit]` or `python stats.py urls <file.json>` |
| `usage.py` | Sums Claude Code token usage from `~/.claude/projects/**/*.jsonl`. | `python usage.py [days]` |
| `render.py` | Old news-format renderer. Kept because the other scripts import its helpers (`MODELS`, `say`, `write_wav`, `find_ffmpeg`). | |

## Sketch job.json
```json
{
  "out": "D:/Videos/Yanked Factory/Yanked_Sk01_Title.mp4",
  "title": "The Subscription",
  "set": "living | kitchen | office | street | park | station | beach | factory | farm",
  "props": [{"name": "crate", "x": 2.4, "y": 1.6, "rot": 0, "scale": 1.0, "color": "#hex"}],
  "quality": "draft | preview | final",
  "mood": "",
  "music": "auto",
  "shake": 1,
  "handle": "@yanked.x",
  "caption": "optional, saved next to the video",
  "hook_title": "optional title in a red box at the top, first 2.2 s",
  "cast": [{"id": "max", "name": "Max", "voice": "am_puck", "speed": 1.05, "design": {}}],
  "beats": [{"who": "max", "say": "line", "action": "talk", "cam": "close", "face": "happy", "pause": 0.0, "key": "optional key word",
             "fx": [{"do": "appear", "what": "tank", "x": 1.5}], "card": "21 DEAD"}],
  "format": "sketch | story",
  "narrator": {"voice": "am_onyx", "speed": 1.05}
}
```
- Story format (v3 F7): a beat with `"who": "narrator"` is voice-over (voice from `narrator`, not a cast member). `"show": "<cast id>"` = that character acts on screen (its action and face; no lip-sync), empty = the camera moves over the set: auto shots `rise` (crane up, used on beat 1) and `drift` (slow sideways dolly), never the same twice in a row. Narrator key words are amber. Story reels warn at 65 s instead of 45 s. Test renders: `jobs\_f7` (time zones, 14.7 s), `jobs\_f7b` (molasses flood).
- Story events (v3 F8, `engine\fx_blender.py`, keyframes only, no simulations): a beat's `fx` (up to 3) = things that happen on screen at the start of that beat. `do`: `appear` (pops in), `drop` (falls with a bounce, dust, camera shake), `grow`, `move` (comes in from the far side and stops at `x`; `"through": true` crosses and leaves), `burst` / `explode` (the prop breaks into flying chunks; explode adds a flash and smoke), `flood` (liquid rises with a rolling wave, `color`, `level` 0.2-2 m), `fire` (flickering flames + smoke, on a `what` shown earlier), `smoke`, `rain`, `snow`, `crowd_run`. Other keys: `what` (prop name), `x`, `y`, `z`, `scale`, `color`, `n`, `stay` (fire/smoke/rain/flood keep going to the end of the reel; default only during the beat). A prop made by an event stays for the rest of the reel; a later burst/explode/fire/smoke on the same `what` acts on it (if none was made, it is there from frame 1). Big props stand behind the cast (`FAR`); on indoor sets they come in smaller and in front of the back wall. On auto camera the first event of a beat leads the shot (`fx_blender.shot`, slow push in on the event); drop/burst/explode/flood add camera shake. Each event has a sound made in code (`music.fx_sound`: boom, crash, rush, crackle, hiss, murmur, whoosh, pop), about 6 dB under the voices. Errors show as STEP "Note: FX_..." lines and never stop the render.
- Story props (v3 F8, `world.py`): tank, ship, plane, tower, bridge, rocket, wave, crowd (`n` extras), money_pile, big_phone, newspaper, map_board. Usable as normal `props` too.
- `card` (v3 F8): a short number or date (max 28 characters, shown upper case) slammed in the middle of the screen (yellow on a dark box, y 690) for its beat, up to 2.6 s; never over the hook title.
- `pause`: extra silence in seconds after the line (0-1.5). A beat with no line lasts its pause (or 1.2 s).
- `quality: "draft"` (v3 F6): grey draft. Workbench engine (`draft_setup`, `draft_greys` in `blender_scene.py`): each material becomes a grey of the same lightness, the inverted-hull ink shells (`ol` solidify) are switched off and Workbench draws its own outline; studio light, cavity, soft shadows, exposure 0.7, no compositor, no depth of field, half size. Only the first whole beats up to 6 s are rendered (`DRAFT_MIN`), cut at 10 s at most (`DRAFT_MAX`); sound and captions are cut to the same length, a red "GREY DRAFT" tag sits top left. The 18.2 s park clip: 6.9 s of draft in about 40 s (voices included).
- Costumes per sketch are done in the app: it changes the cast member's `stick` spec (headwear, top type, top colour) in the job only; the engine sees a normal `stick` spec.
- `still`: frame number for a single still (clamped to the last frame); writes `still.jpg`.
- `mood` (optional): light mood: `day`, `golden`, `morning`, `overcast`, `night`, `indoor_warm`, `indoor_cool`, `storm`. Empty = the set's default (living → indoor_warm, kitchen/office/factory → indoor_cool, street/farm → golden, park/beach → day, station → morning).
- `music` (optional): `auto` (default), `bouncy`, `sneaky`, `chill`, `tense`, `funky` or `off`. Auto: stories → `tense` (`chill` in golden/morning light); sketches by mood (night → sneaky, storm → tense, overcast/indoor_cool → chill, golden → funky), else bouncy or funky from the title. The app sends Claude's pick from the script step.
- `props` (optional, up to 12): extra props from `world.PROPS` (sofa, armchair, coffee_table, table, chair, desk, monitor, laptop, office_chair, tv, bookshelf, floor_lamp, plant, tree, pine, palm, bush, bench, street_lamp, car, bus_stop, crate, box_stack, barrel, fence, haystack, umbrella, rock, traffic_cone, trash_can, sign, cart, door, picture, fridge, stove, counter, water_cooler, whiteboard, clock, tractor, machine, shelving, lifeguard_tower, towel, house, shop, barn, train, conveyor, window, cloud). x = left/right (cast stands on y 0 at x -3..3), y = depth behind the cast (keep ≥ 0.9). An unknown name prints `PROP_UNKNOWN` and is skipped.
- Sets come from `world.py` (`world.build`); `"old_sets": true` in the scene uses the old simple sets in `blender_scene.build_set`. Wide shots stand back further (distance 5.0 + 0.62 × cast span) so the world shows above the cast.
- Speed with the detailed sets: the 18.2 s stick clip in the street set took 111 s as a preview (98 s on the old park set). Character sheets use `studio`.
- `look` (optional): `lit` (default since v3 F1: real light and soft shadows, AgX colour, sky gradient, far haze, bloom on glowing things, depth of field per shot) or `flat` (the old cel look).
- Lit look, in `blender_scene.py`: `MOODS` (key sun, back rim, camera-side fill, sky light, haze, exposure, saturation), `FSTOP` per shot (close 0.55 ... wide 1.8; low f-stops give the small-world blur), `paint()` lit material, `emit()` glow. `flat(color, strength)` with strength ≥ 1.15 glows; lower is lit paint with a little emission so faces stay readable. Outlines stay pure emission.
- Speed (RTX 2050, 16 samples, 1080x1920): about 0.66 s a frame, so a 30 s reel takes about 10 minutes.
- `action`: talk, wave, point, shrug, jump, surprised, laugh, angry, sad, facepalm, think, dance, walk_in, walk_out, idle, nod, salute, clap, cross_arms (the last four look best on stick figures, which bend their elbows)
- `face` (optional): neutral, happy, laugh, sad, angry, scared, surprised, smug, confused, tired, embarrassed. Empty = the action's own face (angry → angry, laugh → laugh, think → confused, ...). Stick figures keep a face until their next beat; laugh and surprised go back to neutral after the beat. Designed/bean characters only move their brows for it.
- `cam`: wide, medium, close, over, low, push (push-in), pull (pull back), orbit (arc around the speaker), high (looking down), two (speaker + nearest listener), face (extreme close-up); empty/auto = the auto shot list
- A cast member with `stick` is a stickman (`stick.py`, preferred since v3 F3); with `design` a designed character (`figure.py`).
- A cast member **without** `stick` or `design` uses the old bean look (`color`, `body`, `hat`, `hat_color`, `glasses`, `tie`).

## Reel output (sketch.py)
- 1080x1920, 30 fps, H.264 high profile, bt709 tagged; finals render PNG frames (previews JPEG).
- Audio: loudness normalised to about -14 LUFS (`loudnorm`), 48 kHz stereo AAC 192k. Music: `engine\music.py`, made in code (no samples). Each title gets its own tempo, key, chords and tune; 4-bar sections (A A B) with a fill or riser and a crash at each change. Level -13 dB RMS under the voices, ducked about 7 dB under each line, stops 0.12 s before the punchline (the last spoken beat, when there are 3+ lines) and a stinger hits right after it. Samples: `python engine\music.py` → `jobs\_music_test\music_<style>.wav`.
- Timing: 0.12 s lead, 0.28 s gap between lines, no gap after the last line, 0.45 s tail (so the reel loops). A STEP note warns when a reel is over 45 s.
- Captions (F5): big word-by-word captions (Arial Black 102, thick outline), groups of up to 3 words / ~15 letters, a break after . ! ? (and after a comma once the group has 2 words), no lonely last word. The word being said is yellow and pops (118% -> 100% in 90 ms); the key word is in the speaker's colour (made bright enough to read; grey/white speakers and cast without a colour get a fixed palette). Key word = `*word*` in the line (stars are not spoken), else the beat's `key`, else the longest non-filler word on lines of 4+ words. Bottom of the caption 590 px above the frame bottom; margins left 90, right 160 (side buttons).
- Hook title: job `hook_title`, white on a red box (`#e64639`), top-centre 380 px down, pops in and fades out by 2.2 s. @handle tag stays at 290 px down, above it.
- Camera (v3 F4): every shot is a path `shot_path(kind, ...)` -> `p(u)` = (camera, target); `key_shot` samples it every 2 frames with an ease-in-out, so moves start and stop softly and orbits are arcs; cuts stay hard. Auto shots (`auto_shot`): hook = push; walk/dance/jump = wide; surprised/scared = push or face; angry = low; sad/tired = high; smug = face; facepalm/think = close; laugh/clap = two; last beat = pull; otherwise a cycle (close, over, orbit, medium, two, close, push); never the same shot twice in a row. An auto line longer than 3.6 s gets a cut half way (`SPLIT`). The same speaker with the same shot twice in a row continues the move instead of jumping back.
- Shake (`shake()`): noise modifiers on the camera and its target: small all the time, stronger for ~0.8 s on surprised/angry/jump beats and scared/surprised/angry faces. Scene field `shake` 0-2 (job field `shake`, default 1).
- Living world (`world.animate()`, scene field `living`, default on): trees/pines/palms/bushes/haystacks sway (drivers with simple expressions, no Python needed), clouds drift, foam and wet sand move, the sea texture slides, looping smoke/steam puffs from machine pipes (`mc_pipe`) and tractor pipes (`tx_pipe`). Dust puffs at feet on walk steps and jump landings (`dust()` in `blender_scene.py`). An error there prints `ANIMATE_SKIPPED` and the render goes on. Listener head/eye turns are held until 4 frames before each line. No blinks during laugh/surprised.
- ffmpeg errors are reported with ffmpeg's own message (`run_ff`).

## Stickman spec (`stick`, v3 F3)
Built by `stick.py`. All keys optional. Look: off-white round head with ink outline, face drawn in ink, slim dressed body, white mitten hands.

| Key | Values |
|---|---|
| `build` | slim, average, broad |
| `age` | adult, kid, old |
| `height` | 0.85 - 1.15 |
| `skin` | `#hex` head and hands (default `#f3efe6`; keep it for the house look) |
| `hair` | `{style: short/none/buzz/spiky/bun/ponytail/long/curly/bald, color}` (old: bald + grey by default). Short hair is not built under helmets, hard hats and other covering hats. |
| `headwear` | `{type: none/army_helmet/hard_hat/cap/pilot_cap/chef_hat/beret/top_hat/beanie, color}` |
| `top` | `{type: tshirt/shirt/sweater/hoodie/jacket/suit/uniform/coat/labcoat/overalls/dress, color, color2}` (`color2` = shirt under jacket/suit/labcoat, shirt and sleeves for overalls) |
| `bottom` | `{type: pants/shorts/skirt, color}` (ignored with a dress) |
| `shoes` | `{type: shoes/boots/sneakers, color}` |
| `facial_hair` | none, handlebar, walrus, beard, stubble. Mustaches are always wide or curled, never a short square one. |
| `glasses` | none, round, square, sunglasses |
| `extras` | tie, bowtie, scarf, badge, backpack, blush, freckles, lashes, earrings (suit adds a tie, uniform a badge) |
| `acc_color`, `hands`, `seed` | tie/scarf colour, glove colour, random-detail seed |

Rig extras: `elbows{-1,1}` (keyable second elbow joint), `headp` (head, used by `nod`); the first elbow and the knees are driven by the shoulder/hip rotation. Faces: `add_face(f, name)`, `speak(segs)`, `finalize()` (called by `blender_scene.main` after lip-sync).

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
