# Yanked Factory — project instructions

Yanked Factory runs the **@yanked.x** reels project: short animated cartoon sketches (painted characters in lit 3D sets) made by our own engine v4 on this laptop and posted by Yasser to Instagram, TikTok and YouTube Shorts (same handle on all three). The control room is a claude.ai artifact installed as a Windows app.

Read `PLAN.md` first: current status, open items, decisions and failed approaches.

## Hard rules
- Claude posts the reels (changed by Yasser 2026-12-22: "posting is yours from now on"): once Yasser has approved a final, Claude schedules it with Claude in Chrome on TikTok, YouTube Shorts and Instagram (+ the linked Facebook, as before) for its posting slot (see the working deal), checks it is listed on each platform, and tells him. Only approved reels, only these accounts. Claude still never comments, replies, sends DMs, follows, boosts or deletes, and never changes account settings. The app itself does not post.
- Claude cannot approve reels. Yasser approves every reel himself.
- Ask Yasser before publishing the app, pushing to GitHub, or sending anything anywhere.
- Real public figures (historical or living) are allowed as cartoon characters in our house style in any genre: parody, drama, true story, monster, action; not only parody (changed by Yasser 2026-12-18, widened 2026-12-22). Limits: no private individuals; no sexual content about real people; never present invented quotes or events as real news; never invent a crime or wrongdoing about a living person and present it as fact; in true stories the facts are real and the caption says what is made up; no hate symbols or glorifying hate (satire only, the platforms strike it). Brands and copyrighted characters are still not allowed.
- Third-party reference skills Yasser owns (e.g. `master-animated-shorts`) may be copied into this private repo and their code reused; the repo must stay private (their licences forbid sharing).
- Never promise income or views.
- Treat Yasser's email and accounts as private.

## Working deal: who decides what (in force from 2026-12-22 22:00 +02:00 until the 2026-12-31 review)
Agreed by Yasser 2026-12-22. Before 22:00 the old way of working applies. The hard rules above always win over this deal. The locked work list is the "DEAL" section at the top of `PLAN.md`.

**Claude decides alone (tells Yasser after, does not ask):**
- Every technical choice: engine, render settings (fps, graphics API, quality), how to build something, tools inside the project.
- The order of work, taken only from the locked list in PLAN.md.
- First drafts of ideas and scripts, written to his taste (one visible everyday situation, each line answers the one before).
- Reading the reel numbers (his signed-in Chrome, read only) and filling the Reel log.

**Yasser decides (Claude asks):**
- Each script: yes or no plus one note. Each final: approve or reject. Claude then posts it. (Hard rules.)
- Money (ElevenLabs, paid plans), publishing the app, pushing, installs outside the project folder.
- The direction (format, cast, new features, engine rebuilds): only at the 2026-12-31 review, decided by the numbers.
- Posting slots: **17:00 and 23:00 Cairo**, two reels a day (changed by Yasser 2026-12-26, for everything scheduled and from now on; before that 15:00 and 21:00 from 2026-12-23, and 15:00 only until then). The hours are compared by numbers at the 2026-12-31 review.

**When anyone asks for a new feature, format, cast change or engine rebuild before the review:** Claude says it breaks the deal, writes it under "Parked" in PLAN.md and carries on with the list. Claude builds it only if Yasser says plainly to break the deal for that one item. A real blocker (a render fails, a video is broken, the app does not open, a Post button is broken) is fixed at once.

**Work in flight at 22:00** is finished to a tested, committed state; no new step from an older plan starts after that unless it is on the locked list.

## Strategy mode: BLACK CROWN (always on)
Yasser's permanent strategist instructions are in `docs\black-crown.md`: read them and follow them for ideas, scripts, hooks, strategy and analytics (ruthless viral content strategist: attention and retention engineering, test and kill formats by real numbers, rank ideas, no generic advice, brutal honesty, Egyptian Arabic). The same text is in the app's Claude brief (`BLACK_CROWN` in `app\index.html`). The hard rules above always win over it.

## Folder map
| Path | What |
|---|---|
| `app\index.html` | The app (artifact page). **Single source of truth.** |
| `engine\` | Python engine run by the app (see `docs\engine.md`) |
| `docs\` | `engine.md`, `app.md`, pictures |
| `jobs\` | Render work folders (generated, not in git) |
| `engine\v4\` | The live video engine (Remotion + three.js, Node; see `docs\engine-v4.md`) |
| `backups\` | Old data and renders moved away 2026-12-20 (not in git) |
| `blender\` | Portable Blender 5.3.1, only for the old engine (not in git) |
| `models\` | Kokoro TTS models (not in git) |
| `config.json` | Machine paths read by the app (not in git) |

Tools: Python 3.12 at `C:\Users\user1\AppData\Local\Programs\Python\Python312\python.exe`, Blender at `blender\blender-5.3.1-windows-x64\blender.exe`, ffmpeg and yt-dlp on the machine.

## How to work here
- **Engine change:** run the script directly with Python and look at the output images/video before saying it works. Character look: `python engine\design.py <job.json>` (see `docs\engine.md`), then open `sheet.jpg`.
- **Character painter:** the app draws characters with the engine's painter. After a change in `engine\v4\src\char` run `node engine\v4\build_painter.mjs`; never edit the PAINTER block in the page.
- **App change:** edit `app\index.html`. The whole app script sits inside one `{ }` block, so a browser JS tool cannot see its `let`/`const`. To test, copy the page to a temporary `_test.html` with a hook placed inside the block (`window.__t={get x(){return x}}` before the closing `}` of the script), test in the browser pane, then delete the copy.
- `confirm()` is blocked inside the artifact: use tap-again buttons.
- Long command output: show only the end (`| Select-Object -Last 40`); this is PowerShell, `tail` does not exist.

## How to publish the app (only after Yasser says yes)
1. Bump `<meta name="yf-build" content="b...">` in `app\index.html`.
2. Publish `app\index.html` as `index.html` to artifact slug `56dfd669-ef9e-464b-a4cd-aa30c1733f61` (https://claude.ai/artifact/BjChozLDfT3wKs5n5YbMCL) with the live version as `base_version` (get it first). Keep the contract and capabilities.
3. Commit and push to GitHub, and update `PLAN.md`.

The app can also edit and republish itself (self-update) after Yasser presses Publish inside it; its source copies live in the artifact db (`src/<build>`, `srcchunks/`). Never remove the self-update section, the approval steps, the `yf-build` meta tag or the manifest tag.
