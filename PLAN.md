# PLAN — Yanked Factory (@yanked.x reels)

Last updated: 2026-12-13

## Goal
One app (Yanked Factory) that runs the whole @yanked.x reels project: animated 3D cartoon sketches made in Blender on this laptop, posted by Yasser to Instagram, TikTok and YouTube Shorts. Claude helps with ideas, scripts, characters and trends. Yasser approves every reel and presses Post himself.

## Where things are
| What | Path |
|---|---|
| Project folder (open this in Claude Code) | `C:\Users\user1\YankedFactory` (see `CLAUDE.md`, `docs\`) |
| App source (single source of truth) | `C:\Users\user1\YankedFactory\app\index.html` |
| Engine (Python + Blender) | `C:\Users\user1\YankedFactory\engine\` |
| Render jobs / portraits / config | `C:\Users\user1\YankedFactory\jobs\`, `portraits\`, `config.json` |
| Portable Blender 5.3.1 | `C:\Users\user1\YankedFactory\blender\blender-5.3.1-windows-x64\blender.exe` |
| Python 3.12 | `C:\Users\user1\AppData\Local\Programs\Python\Python312\python.exe` |
| Live artifact | https://claude.ai/artifact/BjChozLDfT3wKs5n5YbMCL (slug `56dfd669-ef9e-464b-a4cd-aa30c1733f61`) |

## Status
- [x] Animated 3D sketches in Blender (EEVEE, toon shading, outlines), Kokoro voices, captions.
- [x] Claude usage tab, handles (@yanked.x on all 3), numbers fetching, bug fixes.
- [x] Magic autopilot, render queue, Inbox for approvals, numbers by reel link.
- [x] Character library, Trends deep search (YouTube Shorts last 7 days + Google Trends), tips playbook, Post buttons (assisted posting), review-pass fixes.
- [x] Real character designs: prompt -> Claude design spec -> `engine\figure.py` builds it in Blender -> `engine\design.py` renders a review sheet (front, 3/4, face) -> Approve / Change it / New take / Hear voice / Discard.
- [x] Caption overlap fix in `engine\sketch.py`.
- [x] **Published** 2026-12-13: build `b1797180000`, artifact version `1797134100-3baf`.
- [x] Numbers fetch fix, **published** 2026-12-13: build `b1797190000`, artifact version `1797169756-eb67`. a fetch no longer wipes numbers typed by hand when a platform hides them (Instagram views, YouTube comments). The app fetches on start, so before this every open erased the typed Instagram views. New helpers `mergeStat` / `pushHist` in `app\index.html`, used by fetchNumbers, saveLinkStats and the Platforms "link this post" picker. Post card now shows Instagram likes; Numbers tab explains that Instagram hides views without a login. Checked 2026-12-13: `stats.py` on Sketch 01 -> TikTok 341 views, YouTube 813, Instagram 5 likes / views null.

## Laptop cleanup (2026-12-13)
- Yasser ran `organize.bat` (moves only, has undo). All Yanked videos moved from `Videos` to `C:\Users\user1\Videos\Yanked Factory`.
- `config.json` -> `"videos"` changed to `C:\Users\user1\Videos\Yanked Factory` (the app reads/saves videos there by file name only, and the Video library does not look in subfolders). The app caches config: close and reopen it after a change.
- Checked: every sketch's saved video file is in the new folder, except `YankedNews_Ep03_Landlord_LIVE.mp4` (old news format), which is not anywhere on the laptop and was missing before the cleanup.
- Second cleanup (whole PC, C: -> D:, done by a separate session with Yasser's OK): the videos moved again to **`D:\Videos\Yanked Factory`** (all 11 files checked there) and that session set `config.json` `"videos"` to `D:\Videos\Yanked Factory`. Backup of the old config: `C:\Users\user1\Documents\Laptop cleanup\config.json.before-20261213-065256`.
- Undo: `C:\Users\user1\Documents\Laptop cleanup\Undo cleanup.bat` puts the files and the `"videos"` path back. Its log and plan are in the same folder. `C:\Users\user1\YankedFactory` itself stays on C: (the app has that path built in).

## Not tested yet inside the installed app
- Create a character by prompt end to end (Claude + Blender from the app).
- Magic autopilot, render queue, portraits, "Hear voice" button.
- Post buttons opening the browser; Instagram link numbers.

## Known gaps / TODO
- These still create old "bean" characters with no `design`: Magic's `new_cast`, Cast & set -> "Design with Claude", chat tool `add_character`. They should go through the design studio.
- Max, Juno and Ray still have the old look until Yasser redesigns them (button "✦ Give a real design").
- Hands are mittens, clothes are simple shapes (stylised, not movie quality).

## Decisions (and why)
- Characters are procedural Blender models, not AI 3D/image models: the laptop (RTX 2050 4 GB, 7.7 GB RAM) is too weak for local AI generation. Yasser chose "Blender-built by prompt".
- Posting is assisted only (copy caption, open upload page, show file). API uploads from unaudited apps stay private on YouTube/TikTok.
- Character random details use `design.seed` (fallback crc32 of id), because Python `hash()` changes every run.
- `confirm()` is blocked in the artifact: use tap-again buttons.
- Always ask Yasser before publishing the app or posting anything.

## Approaches that failed
- YouTube filter `sp=EgIIAw%3D%3D` returned 0 results -> use `sp=EgQIAxAB`.
- TikTok hashtag pages in yt-dlp need login ("No working app info is available") -> TikTok left out of trends.
- Instagram reel views via yt-dlp without login: only `like_count` and `comment_count` come back, no view count -> Instagram views are typed by hand (using browser cookies was not tried: it would need Yasser's OK).
- winget user-scope Blender install failed -> portable Blender.
- Browser JS tool cannot see the page's `let`/`const` (the app code sits inside a `{ }` block) -> for tests, copy to `factory\_test.html` with a hook inside the block, then delete the copy.

## How to publish (only after Yasser says yes)
See `CLAUDE.md` -> "How to publish the app".

---

## Typed numbers cleared + Save buttons — published 2026-12-13 (build `b1797210000`, artifact version `1797170383-400c`)
- Bug (Yasser's screen recording, 2026-12-13): a number typed in the Numbers tab vanished after leaving the field.
- Cause: the artifact database gives back **frozen** data ("`data()` ... is frozen, so edit a copy"). The app copied only the top level (`{...d.data()}`), so writing `e.stats.ig.views` into the frozen `stats` object failed silently, and `put()` saved the sketch without it. The stored sketch `sk01-ejrc` had only `stats.yt` (the old fetch error) after version 36. This also explains why fetching only ever saved YouTube.
- Fix: every database listener now makes a full copy (`clean(d.data())`) for episodes, cast, other collections, account, roadmap, trends. Added a "Save <platform> numbers" button under each platform row (saves its 4 boxes, then re-renders so totals update). Leaving a field still saves too.
- Checked in the browser pane with deep-frozen test data: old way loses the number (bug reproduced), new way keeps 555/5 after leaving the fields, Save button stores TikTok 341/3, totals show 896. Not tested inside the installed app yet.
- Rule for later code: never change objects that come straight from the database; copy first.

## Done: remove numbers fetching
**Done and published 2026-12-13** (Yasser said yes): build `b1797200000`, artifact version `1797169985-7194`. All steps below are done. Checked in the browser pane: no fetch button or section left, the number fields still save, an old stored fetch error no longer shows, no new console errors. `docs\app.md` and `docs\engine.md` updated. Not tested inside the installed app yet.

Goal: Yasser said (2026-12-13) "no more fetching, it's not working, I'll just put the numbers myself". The app stops reading numbers from Instagram, TikTok and YouTube. He types views, likes, comments and shares in each sketch's Numbers tab.

Steps (all in `app\index.html`):
1. Remove the fetch buttons: Floor "Fetch all numbers", Platforms "Fetch numbers for every reel" (with its progress bar and log), Numbers tab "Fetch numbers from all platforms".
2. Stop automatic fetching: the Autopilot setting "Fetch numbers for every posted reel" and its timer, and the fetch that runs when a link is pasted at the Post station.
3. Remove the Platforms sections "Numbers by reel link" and "Find my posts", and the chat tools `fetch_link` and `fetch_numbers`.
4. Fix texts that say "press Fetch" (Numbers stage card, playbook, "I posted it" toast, Platforms header) so they say to type the numbers in.
5. Keep: post links at the Post station, the number fields and Instagram insights in the Numbers tab, totals, bars, Platforms table, handles, Diagnose.
6. Bump the build, test in the browser pane, publish, commit, push.

Not touched: `engine\stats.py` stays on disk unused (delete only if Yasser says so).

---

## Done: organize into one Claude Code project + GitHub
Done (2026-12-13):
- [x] Project folder is `C:\Users\user1\YankedFactory`; `app\index.html` is the single app source (checked identical to the old `factory\index.html`).
- [x] Added `CLAUDE.md`, `docs\engine.md`, `docs\app.md`, `docs\character-lineup.jpg`, `.gitignore`; moved `PLAN.md` here.
- [x] Copied project memory to `~\.claude\projects\C--Users-user1-YankedFactory\memory\` and fixed the app path in it.
- [x] Deleted test render folders `jobs\_test`, `_sk_test`, `_designtest`, `_design`.
- [x] Added a "GitHub" section to the global `~\.claude\CLAUDE.md`: every project gets a private GitHub repo; ask before creating a repo and before pushing.

Next:
1. [x] Installed Git 2.56.1 (`C:\Program Files\Git`) and GitHub CLI 2.106.1 (`C:\Program Files\GitHub CLI`) with winget (Yasser said yes).
   - [x] `git init -b main` done, `core.autocrlf false` (keep files byte-identical), 16 files staged (385 KB). **No commit yet.**
2. [x] Yasser signed in: GitHub account `yassodiv` (token in Windows keyring). His first try from his own terminal did not save; running `gh auth login --web` in the app's Terminal panel worked.
3. [x] Repo-local identity `yassodiv` / `224435478+yassodiv@users.noreply.github.com` (keeps his real email private). First commit `84cd3ba`.
4. [x] Pushed to **private** repo https://github.com/yassodiv/yanked-factory (branch `main`). The repo already existed, empty and private (made a few minutes before), so nothing was overwritten. 16 files checked on GitHub.
   - Note: in Windows PowerShell 5.1, `gh ... --jq '...'` with quotes inside breaks; pipe `gh api` output to `ConvertFrom-Json` instead.
5. Yasser opens `C:\Users\user1\YankedFactory` as the folder of a new Claude Code session.
6. Delete the old folder `C:\Users\user1\Claude Code\Reels project factory UI` (still has the old `factory\index.html`) — only with Yasser's OK.