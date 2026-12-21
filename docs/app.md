# App (app\index.html)

A claude.ai artifact, installed as a Windows app. Rebuilt 2026-12-20 around one workflow. Capabilities: `artifact` (self-update), `assets`, `db`, `desktop` (files, child processes, dock badge, shell), `sample` (asks Claude). In a plain browser it works without rendering; without the database it saves to the browser and pushes the changes later.

Look: cartoon ink. Mint page, yellow bar, navy outlines (`--ink`), orange main action, green Approve, coral Reject. Fonts Lilita One and Nunito. Light only. Works at 390 px wide (the menu moves to the bottom).

## Pages
| Menu | What |
|---|---|
| **Produce** (`make`) | Start: write an idea or let Claude bring 5, approve or reject each, open reels below. Opening a reel shows its six steps |
| **Reels** (`reels`, `plat`, `lib`) | What waits for Yasser, the week, all reels, archive / numbers, followers, handles / video files on the laptop |
| **Cast** (`chars`) | The characters, and the studio for a new character or a new look |
| **More** (`ideas` + trends, `magic`, `biz` + `road`, `upd` + `use`) | Idea bank, competitor notes, trend search / Autopilot and render queue / business and roadmap / app self-update and usage |

## The workflow (one reel)
Stages in `e.stage`: `idea` -> `script` -> `cast` -> `render` -> `approve` (shown as **Final show**) -> `post` (shown as **Publish**) -> `numbers` -> `done` (archive). `PANES` draws a step, `DO` holds what its buttons do.

1. **Idea**: write or generate, Approve / Reject (note to Claude, another idea, delete).
2. **Script**: generate (`writeScript`: spine, lines, cold read, one fix) or paste your own lines (`Name: line`). Audit, first lines and punch up are optional. A **Frame rate** slider (24, 30, 60, 120, 144 fps; default 30) sits under the big title and saves `e.fps`; above 60 it warns that Instagram, TikTok and Shorts play at most 60 fps and that the render takes about fps/30 times as long. Approve / Reject with a note.
3. **Cast**: who, costume for this reel, set, light, music, props. On the laptop, approving starts the final render.
4. **Render**: a **Graphics** slider (OpenGL / Vulkan / DirectX; default Vulkan) sits right before the render buttons, then progress, then the video. Approve / Reject (Claude fixes the script from the note and renders again; or edit the script or cast).
5. **Final show**: the video with its captions. Approve goes to Publish.
6. **Publish**: each button copies the text, shows the file and opens the upload page. Yasser presses Post and pastes the link.
7. **Numbers**: typed by hand, snapshots for the 24 h and 7 day check-ins, comment replies, part 2 ideas.

Rules in the code:
- Only `DO.okRender` (Yasser's click, and the file must exist) sets `e.approved = {at, file}`. A new final render, or going back (`reopen`), clears it. Claude's chat tools can move a reel back, never forward.
- `renderKey(e)` is a hash of everything the video is made from. If it differs from `e.render.key`, the video is out of date and cannot be approved. `'fps'+fps` is added to it only when the reel's fps is not 30 (like `'ab'`), so reels made at 30 fps keep their keys and their approval.
- A posted reel is read only, except captions, links and numbers.
- One render at a time; the rest wait in the queue (kept in `localStorage`, picked up at the next start).
- The Graphics choice is a laptop setting, not part of the reel: it is not in `renderKey`, so changing it never makes a video out of date or clears an approval (Vulkan and DirectX give the same picture, SSIM 0.994).

## Characters are drawn by the engine's own painter
`engine/v4/src/tools/appPainter.ts` wraps the v4 painter. `node engine/v4/build_painter.mjs` bundles it into the page between `PAINTER START` and `PAINTER END` (`--check` only compares). **Run it after any change in `engine/v4/src/char`**, never edit that block by hand. There are no portrait files any more: every picture is painted from the cast record, so it always matches the next render.

Studio: Claude returns `{name, bio, voice, speed, stick, note}`, `normStick()` cleans it, the painter shows it at once. Nobody joins the cast before Approve. A reel can ask for a new character (`studio.forEp`). Clerk-9 (`char: {kind: "robot"}`) is not redesigned there.

## Database (artifact db)
`episodes/` (`kind: 'sketch'`; `beats` `{who, say, action, face, cam, pause, fx, card, move, look, react, also}`, `set`, `mood`, `music`, `props`, `costumes`, `hookTitle`, `caption` (Instagram), `ttCaption`, `ytTitle`, `ytDesc`, `render {status, file, at, key, error, preview}`, `approved`, `reviews`, `links`, `posted`, `postedAt`, `checks`, `stats`, `ig`, `audit`, `spine`, `logic`, `hooks` (each with `type` and `scores`), `hookBest` (index of Claude's pick), `format` (`town` = In This Town), `ending` (`ab` = A or B, also sent to the engine), `fps` (Number, one of 24/30/60/120/144, missing = 30; read with `fpsOf(e)`), `pinned` (the A or B comment to pin), `cmtAi` (with `votes {A, B}` on an A or B reel)), `cast/`, `ideas/` (status new / used / rejected), `notes/`, `todos/`, `usage/`, `meta/account`, `meta/roadmap`, `meta/business`, `meta/trends`, `src/<build>` + `srcchunks/` (self-update source copies).

Reels are updated in place (same object), so a screen that holds a reel always sees newer saves.

## Autopilot
Idea -> script -> strongest first line -> audit (one fix) -> render queue. A low audit stops at the Script step. Every video waits for Yasser at Render.

## Removed 2026-12-20
Story format, the Blender engine choice, grey draft, narrator, portraits on disk, the station board, Today and Inbox. The old page is in git (before build `b1797780000`); the old data is in `backups\` on the laptop.

## Frame rate (job.json)
- `fpsOf(e)` returns `e.fps` when it is one of `FPS_OK` = [24, 30, 60, 120, 144], else 30.
- `renderLocal` adds `fps` to `job.json` only for the final render and only when it is not 30, so a 30 fps reel writes the same job as before. The small preview and the one-picture still always render at 30 fps (quick).
- The still frame is sent as `still_sec` (seconds, `max(20/30, lines * 1.5)`), not `still` (old frame number at 30 fps); the engine turns it into a frame at its own fps.
- The Render step says how much longer the full render takes when fps is not 30.
- Claude's `update_reel` accepts `fps` (rejects other values); `list_reels` and `get_reel` show `fps` (30 when missing).

## Graphics API (job.json `gl`)
- The Render step's **Graphics** slider picks the API Chrome draws the frames with: stops OpenGL / Vulkan / DirectX (index 0..2), default Vulkan. Vulkan and DirectX draw on the external card (NVIDIA) when it is there; OpenGL is ANGLE's GL backend and lands on the built-in Intel card on this laptop, so its note says "Built-in card only (Intel), slower" (soft warning colour `.warn`, not red `.err`).
- Saved per laptop in `localStorage` key `yf-laptop-v4` as `{gl}` (the same browser storage as the render queue), not on the reel and not in the database. `glOf()` returns `'vulkan'` when it is missing or unknown; `setGl(g)` saves it on change.
- `renderLocal` adds `gl` to `job.json` only when it is not `'vulkan'` (`opengl` or `directx`), for the preview, the still and the final render. A missing `gl` means Vulkan, so a Vulkan job is the same as before.
- `gl` is not in `renderKey`. sketch.py passes it to render.mjs as `--gl <value>` (see `docs\engine-v4.md`).
- Above 60 fps the frame-rate notes (Script slider and Render step) also use `.warn`, not `.err`.
