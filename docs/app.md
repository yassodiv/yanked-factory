# App (app\index.html)

A claude.ai artifact, installed as a Windows app. Rebuilt 2026-12-20 around one workflow. Capabilities: `artifact` (self-update), `assets`, `db`, `desktop` (files, child processes, dock badge, shell), `sample` (asks Claude). In a plain browser it works without rendering; without the database it saves to the browser and pushes the changes later.

Look: cartoon ink. Mint page, yellow bar, navy outlines (`--ink`), orange main action, green Approve, coral Reject. Fonts Lilita One and Nunito. Light only. Works at 390 px wide (the menu moves to the bottom).

## Pages
| Menu | What |
|---|---|
| **Produce** (`make`) | Start: write an idea or let Claude bring 5, approve or reject each, open reels below. Opening a reel shows its six steps |
| **Queue** (`queue`) | Many reels in a row: add ideas / your own idea / a pasted script / reels at the Script step, Claude writes each script, you approve script and cast per row, renders run one by one. See Queue below |
| **Reels** (`reels`, `plat`, `lib`) | What waits for Yasser, the week, all reels, archive / numbers, followers, handles / video files on the laptop |
| **Cast** (`chars`) | The characters and things, and the Studio that makes anything (3 takes) or a new look |
| **Notebooks** (`notes`, shown as "Notes" under 480 px) | Notebooks with pages for writing: Ideas, Characters, Scripts, Lines. See Notebooks below |
| **More** (`ideas` + trends, `magic`, `biz` + `road`, `upd` + `use`) | Idea bank, competitor notes, trend search / Autopilot and the laptop's render queue (links to the Queue tab) / business and roadmap / app self-update and usage |

## The workflow (one reel)
Stages in `e.stage`: `idea` -> `script` -> `cast` -> `render` -> `approve` (shown as **Final show**) -> `post` (shown as **Publish**) -> `numbers` -> `done` (archive). `PANES` draws a step, `DO` holds what its buttons do.

1. **Idea**: write or generate, Approve / Reject (note to Claude, another idea, delete).
2. **Script**: generate (`writeScript`: screenplay, staging, advisory cold read; see The script writer below) or paste your own lines (`Name: line`). Audit, first lines and punch up are optional. A **Frame rate** slider (24, 30, 60, 120, 144 fps; default 30) sits under the big title and saves `e.fps`; above 60 it warns that Instagram, TikTok and Shorts play at most 60 fps and that the render takes about fps/30 times as long. A **Length** control (Standard / 30 s / 60 s / 120 s / your own box) sits above it, and in the empty Script step before Generate (see Reel length below). Approve / Reject with a note.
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

Free parts on characters (engine, 2026-12-22): a person's `char` may carry `parts` (Thing shapes pinned to head / face / torso / handL / handR / legs, z under or over, `clip`), `eye_style` (whites, pupil, lids heavy|droopy, glow, veins, brow scowl, frown) and `top.sleeves` (long|short|none); see `docs\engine-v4.md` "Free parts on characters". The page's painter already draws them (painter rebuilt). `YFPaint` exports `normCharParts(parts)` and `normEyeStyle(eye_style)` (the validators, `{parts|eye_style, fixes}`), `CHAR_PART_KINDS` (anchors, colours, lids, max 24, shapes, details) and `PARTS.sleeves`. Example spec: `engine\v4\fixtures\chars\thug.json`. The Studio and the script writer use them (below). `YFPaint.paint` also takes `look.walk {stride, gait}` (a walk cycle for the Studio's moving preview; renders never use it).

### Cast records and checking (2026-12-22, new direction step 2)
A cast record is `{id, name, bio, color, voice, speed, stick?, char?, silent?, voice_fx?}`:
- **person**: `stick` (the costume kit, `normStick`; `top.sleeves` long|short|none is kept when given) + optional `char {parts, eye_style}` (free parts).
- **thing** (any object: monster, car, animal, machine): `char` is a ThingSpec (`kind: 'thing'`), no `stick`, `color` = its palette's main colour, `silent: true` when it never speaks.
- **robot** (Clerk-9 only): `char {kind:'robot', head:'rect', eyes}`.
- `normChar(char)` checks `char` by its kind with the **engine's own validators** bundled in the PAINTER block (`YFPaint.normThing`, `normCharParts`, `normEyeStyle`), so app and render use the same rules; `normCast` uses it (it used to pass `char` through raw) and puts what was repaired on a non-stored `fixes` property.
- Helpers: `isThingC`, `hasKit` (a kit person: costumes, main colour and "new look" apply), `freeLook` (thing, parts, eye style or sleeves), `speaks`, `lookChips` (the chips under a picture), `lookShort` (thing branch: size, motion, silent, part names, "no arms"). Costume per reel and Main colour are hidden for things and robots; Hear only for those that speak.
- Pictures: `picFrame(c, o)` gives the canvas and transform. People keep their fixed frames; a thing uses its own card (`YFPaint.cardOf`, sized by its spec), fitted into the same 448 x 560 box on the same floor line; a head is its face part (or the whole thing when it has no face).

### Studio (Cast page, `#studio`): make anything
- ONE box "Describe what you want" + "This is for" (Something new / A new look for a cast member; not Clerk-9). **Make 3 takes** / Surprise me.
- `designAsk(mode, o)` (new | again | fix) asks ONE call for 3 takes (fix: one). Claude decides the kind: `character` (kit + `parts` + `eye_style`) or `thing` (`thing`: ThingSpec). The prompt says: carry out the brief AS WRITTEN (look, mood, menace; never soften to comedy); free parts for anything the kit lacks; `cant_draw` lists what is still missing; only `HARD_RULES` may change a brief. It carries `STICK_SPEC`, `PARTS_HOW`/`PARTS_ASK`, `EYE_ASK`, `THING_HOW`/`THING_ASK` and three worked examples (`STUDIO_EX`: the thug, the car, the monster from the engine fixtures). Each take goes through `guestSpec` + `normCast`.
- `paintStudio`: a strip of take thumbnails; the chosen take shows still, turned, a **moving canvas** (`studioMotion`: a person walks, then talks with a gesture; a thing rolls or walks, then wags and talks with its jaw; one frame with reduced motion; stops when the take changes), and 10 mood faces when it has a face. Info: kind, voice or "Silent", chips, Claude's note, **Could not draw**, how many values the checker repaired.
- **Approve** writes the full spec to `cast/<id>` (`approveTake`; a new look keeps name and voice). **Reject** drops that take (tap again on the last one). **Change it** sends his note for that take (the changed take is put right after it). **3 new takes** asks again, different from the ones he saw. At most 12 takes are kept. Nothing joins the cast without Approve. A reel at the Cast step can send him here (`studio.forEp`, "Make something new in the Studio").
- `HARD_RULES` (the widened hard rule 3 wording) is part of `HOUSE`, so every `ask()` prompt carries it once.
- The cast is never re-seeded any more: an empty cast stays empty (the five default characters used to come back on the next load after he deleted them). The last character may be deleted.

## The script writer (2026-12-22, new direction step 3)
Writing is separate from the engine's form:
1. **Writer** `writePlay(e, out, {note | edit, base})`: a free screenplay in plain text, any genre. `e.mode` (missing = `sketch`; `story`) picks the form (`PLAY_FORM`): sketch = `[direction]` and `NAME (action): line`; story = `SHOT:`, `VO:` and a few character lines. `NEW: name - look` introduces a character or thing; a last `MADE UP:` line lists what is invented (never spoken). It gets the house brief, cast bios, a target in seconds and words (`lengthRule`) and optional craft notes (`CRAFT_SKETCH`, `CRAFT_STORY`); no beat JSON, props or captions. Saved in `e.screenplay`.
2. **Stager** `stagePlay(e, out, {fresh, keep, caps})`: screenplay -> beats, set, props, mood, music, costumes, `newCast` and captions, with the engine brief. It is told where everyone starts (`START_RULE`, the same numbers as `STAGE_LAYOUT` in `engine/v4bridge.py`: keep them the same); `clear_of` in the engine stays the safety net. Then code: `takeGuests`, `fixBeats`, `pruneGuests`, `stageFix`, `fixProps`, `fixCostumes`. `keep` = a re-stage: Claude sees the current beats and `keepExtras` keeps fx, card and directions of unchanged lines.
3. **Cold read** `coldRead`: advice only (`e.logic`), with "Fix these in the screenplay". Autopilot and the Queue skip it (the audit judges the logic).

- `scriptProblems` is the only hard gate. Audit and cold read never stop an approval or Autopilot.
- Notes (`applyNotes`) and Punch it up edit the screenplay, then re-stage. The Script step shows the screenplay with **Re-stage it** (`playHtml`). Beats change only on staging or by hand.
- Flags: `e.stagedKey` (`scriptKey` when staged), `e.playEdited` (screenplay newer than the lines), `e.playStale` (idea, length or kind changed: the next Generate writes a new one), `e.modeChanged`. `playOf(e)` is the text to edit: the lines as text when he changed them by hand after staging, or when a reel has no screenplay. `playSwap` copies a changed line (by hand, first line, audit fix) into the screenplay.
- **Narrator**: a beat with `who: 'narrator'` and optional `show` (cast id on screen). `actorOf(b)` = who acts, as `speaker` in `v4bridge.py`. Not in `e.cast`, not on stage, up to 28 words; a reel with only narrator lines needs someone in the cast. `VO:` or `Narrator:` in pasted lines makes them too.
- **Prompt prefixes** (`briefFor(feature)`): every `ask()` starts with `HOUSE` (look, his taste as guidance, `HARD_RULES`); `ENGINE_FEATS` (stage) add `ENGINE_BRIEF`; `STRATEGY_FEATS` (ideas, audit, trends, numbers, comments, the method) add `BLACK_CROWN`. The chat assistant gets all of it (`BRIEF`). A new strategy feature must be added to that set. The `sample` API has no prompt caching (its `cache` only replays an identical answer for 5 minutes), so the saving is only from smaller prompts.
- Measured with the same fake answers, 3 cast, short script: Generate 4 calls / 70.0 KB -> 3 / 14.6 KB; Autopilot or Queue script 6 / 103.5 KB -> 5 / 42.0 KB with a second audit (4 without); a note 1 / 18.0 KB -> 2 / 13.4 KB; 5 ideas 16.2 -> 12.8 KB.

## Database (artifact db)
`episodes/` (`kind: 'sketch'`; `beats` `{who, say, action, face, cam, pause, fx, card, move, look, react, also, show}`, `set`, `mood`, `music`, `props`, `costumes`, `hookTitle`, `caption` (Instagram), `ttCaption`, `ytTitle`, `ytDesc`, `render {status, file, at, key, error, preview}`, `approved`, `reviews`, `links`, `posted`, `postedAt`, `checks`, `stats`, `ig`, `audit`, `mode` (`story`, missing = sketch), `screenplay`, `stagedKey`, `playEdited`, `playStale`, `modeChanged`, `spine` (old reels only: a plan the writer may use once), `logic`, `hooks` (each with `type` and `scores`), `hookBest` (index of Claude's pick), `format` (`town` = In This Town), `ending` (`ab` = A or B, also sent to the engine), `fps` (Number, one of 24/30/60/120/144, missing = 30; read with `fpsOf(e)`), `len` (Number, seconds 15-180, missing = Standard; read with `lenOf(e)`), `lenChanged` (the length changed after the lines were written), `pinned` (the A or B comment to pin), `cmtAi` (with `votes {A, B}` on an A or B reel)), `cast/`, `ideas/` (status new / used / rejected), `notes/`, `todos/`, `usage/`, `meta/account`, `meta/roadmap`, `meta/business`, `meta/trends`, `src/<build>` + `srcchunks/` (self-update source copies).

Reels are updated in place (same object), so a screen that holds a reel always sees newer saves.

## Autopilot
Idea -> screenplay -> staging -> strongest first line -> audit (one line rewritten, audited again) -> render queue. A low audit is only noted in the log (step 3 2026-12-22); only a `scriptProblems` blocker keeps a reel at the Script step. Every video waits for Yasser at Render.
The script part is `autoScript(e, out, say, stop, fresh)` (writeScript without the cold read, hookLab with Claude's pick used, runAudit, `useFix`, second audit). Autopilot and the Queue both call it; do not copy it.

## Queue (`queue`, view `#v-queue` / `#qBox`)
Asked by Yasser 2026-12-21. Code: the `QUEUE TAB` section of the script (`renderQ`, `qRow`, `qAddHtml`, `QA` for the buttons, `qWriter`, `qFeed`).

- **An item is a reel with `e.q`** `{at, from: 'idea'|'typed'|'paste'|'reel', need: 'write'|'audit'|'', fresh, err, wBy, wAt, added}`. The order (`at`) is saved with the reel in `episodes/` (and in the offline copy), so the phone sees the same line. `inQ(e)`: has `q`, not archived, not past Render. A reel leaves the line by itself once he approves the video (stage `approve`); `e.q` stays on it but is ignored. `e.q` is not in `renderKey`.
- **Add form** (in memory `qd`): From the idea bank (ticks; the idea becomes `used`), Type an idea (same title/premise/notes split as "Write your idea"), Paste a script (`parseScript`, the "Write it yourself" parser; names not in the cast are listed first and need a second tap), Reels at the Script step (they keep their own length and characters). The form has `lenField(qd, {px:'qlen'})` and `charField(qd, {px:'qch'})` with their own handlers on `#qBox`; `qNewEp` stamps the form's Length and Characters on the new reel (Standard really means no `len`, even when his default is a length). New items start at the Script step.
- **Writing**: `qWriter` takes items with `need` one at a time: `write` -> `autoScript` (`fresh` after Rewrite), `audit` -> `runAudit` only (pasted scripts and reels that already have lines: his lines are never changed). Failure sets `q.err` (row: Failed, Try again). Two devices: the writer sets `q.wBy` (device id in `localStorage` `yf-dev-v4`) and `q.wAt`; another device leaves the item alone for 15 minutes (`QLEASE`); `qKick` also runs every minute.
- **Row**: number and title, faces, status badge, "about N s of your L s" (or Standard 40-55 s), lines count, audit score, Lines (open/close) with the new characters (`guestsHtml`, Add to my cast works here too), red script problems, up/down, and by status: Approve script (tap again only when the idea, length, kind or screenplay changed after the lines), Re-stage it, Fix with a note (`applyNotes`), Rewrite (tap again), Audit it; Approve cast, Back to the script; Watch and approve the reel (opens Produce at Render, where only `DO.okRender` approves); Try again; Stop the render; Open in Produce; Remove (tap again; the reel stays under Produce).
- **Statuses** (`qState`): Writing, Waiting for Claude, Failed, Needs your script approval, Needs your cast approval, Approved/waiting (press Start, or its turn), Rendering n%, Video ready. The **Queue badge** in the menu counts Q_HIM = script, cast, video ready, failed.
- **Same approvals as Produce**: `scriptBlock` + `approveScript` and `castBlock` + `approveCast` are shared by `DO.okScript`/`DO.okCast` and the Queue, so the two never disagree. In Produce, approving the cast of a reel that is in the Queue does not start the render; it says it renders from the Queue.
- **Renders**: `qFeed` gives the first approved, not-yet-rendered, not-failed item to the render queue (`enqueue`, `runQueue`, `localStorage` `yf-queue-v4`) only when none of the Queue's reels is rendering or waiting there, and only while **Start** is on (`acct.qOn` in `meta/account`, so it is saved). **Pause** takes no new item; a render that already started finishes. Only in the laptop app (`local()`); elsewhere the bar says renders run in the laptop app.
- Redraws: `renderTop` calls `qKick` on every redraw, so `qWriter` and `qFeed` must never redraw when they did nothing (that was a 60 ms loop, fixed). Rows keep open `details`, Claude's output and note text across redraws; nothing is redrawn under his typing (`lateQ`) or between press and release.
- Notebooks Scripts pages have **Add to Queue** next to "Use as the script" (same checks; the reel goes into the Queue with an audit instead of opening).
- Under 480 px the menu has six buttons: Notebooks shows as "Notes", buttons are 5 px padded and the count badges sit on the button corner (they take no width). Fits at 360 px. The render-queue count on More was removed (the Queue badge replaced it).


## Removed 2026-12-20
The v3 story format and narrator (a new story mode came back 2026-12-22), the Blender engine choice, grey draft, portraits on disk, the station board, Today and Inbox. The old page is in git (before build `b1797780000`); the old data is in `backups\` on the laptop.

## Reel length (script only, not the render)
- `e.len` in seconds, 15-180 (the Reels/Shorts limit); a reel without it is **Standard**: `lengthRule(e)` then gives `LEN_STD` (about 40-55 seconds, 100-135 spoken words). Every length is a target in seconds and words only; the writer chooses the lines and the cast. Not in `renderKey`.
- `lenPlan(L, ab)` turns seconds into beats, words and cast with the same numbers as `secondsOf` (3.8 words a second, 0.28 s per line, 0.5 s pause before the punchline, end tail), so the target and the shown estimate agree: about 8 words a line, a ±10 % window.
- `lengthRule(e)` goes to the writer (`writePlay`, also for notes and punch-up); the audit judges retention for a chosen length.
- `lenField(o, opts)` renders the control for any reel or draft (`opts.px` id prefix, `opts.off`, `opts.def:false` hides the default button); clicks are `data-do="len" data-len` and `data-do="lendef"`, the box is `[data-lenbox]` read with `lenTake(o, text)` → `{sec, note}` (`sec` null = bad text, the old value stays; clamped values say so). `parseLen` reads "45", "45s", "1:30", "2 minutes", "1.5 min", "1m 30s", Arabic digits and units.
- Default: `acct.lenDef` in `meta/account` (0 = Standard), set with "Make … my default for new reels"; `newEp` stamps it on new reels (Autopilot and Notebooks too). Changing a reel's length marks the screenplay stale (`planGone`) and shows "The length changed after these lines were written" with a rewrite button.
- The Queue's add form uses `lenField` on its draft too; Queue rows show "about N s of your L s".
- The Script estimate line and the Notebooks Scripts page (with the default length) show how close the script is (`lenNote`). `update_reel` and `create_reel` accept `length`; `list_reels` shows it.

## New characters for one reel, and who is on stage (script and render)
- `e.newChars` (the "Characters" control: **Only my cast** / **Create what the script needs (characters and things)**, default Only my cast; his default is `acct.charsDef` in `meta/account`, stamped by `newEp`). **With an empty cast it is always Create** (`castEmpty()`, `mayCreate(e)`; the Only my cast chip is off and the default button hidden); every writer check uses `mayCreate(e)`, not `e.newChars`. `charField(o, opts)` renders it for any reel or draft (same options as `lenField`; clicks carry `data-do="chars"` `data-chars="0|1"` and `data-do="chardef"`, so the Queue's add form needs its own handlers for them).
- When on, the stager adds `GUEST_RULE` (the Studio rules with `HARD_RULES`; characters with free parts and eye styles, or things; a thing may be silent and has no arms) and asks for `"newCast"` (`guestAsk`: `kind` character|thing, `speaks`, `stick` + `parts` + `eye_style`, or `thing`). `takeGuests` turns each into a record with `guestSpec` (a robot or other raw `char` from Claude is never taken) and checks it with `normCast` (engine validators), skips ids that clash with the cast, makes ids unique and keeps at most `GUEST_MAX` (15) per reel; `pruneGuests` keeps only the ones in the reel.
- They live on the reel: `e.guests` `{id: spec}`, never in `castLib` by themselves. `whoIs(id, e)` looks in the reel first, then the cast (the reel always uses its own copy, so a later change in the cast does not change this reel). The Script step draws them with the in-page painter (`guestsHtml`), each with its own **Add to my cast** toggle (off by default): on copies it to `cast/<id>` (`keepGuest`), off takes it out again when no other reel uses it. They are in the render job and in `renderKey` (only reels that have them get the extra part, so old keys are unchanged); keeping one does not change the key. A silent thing stays in `e.cast` after a new script although it has no lines. Cast members (not the reel's own) that are things or have free parts, an eye style or sleeves go into `renderKey` too (`freeCast(e)`, a `looks` part only when there are any, so older keys stay the same). The job's cast entry is `castJob` (a thing: `stick: {}` + `char` ThingSpec; `v4bridge.char_of` keeps it as it is).
- The Queue's add form uses `charField` on its draft; Queue rows show the new characters with their own Add to my cast toggle.
- `fixBeats` no longer gives an unknown speaker's lines to the first cast member: the speaker stays as written, `scriptProblems` shows it in red and the render waits.
- Stage: `stageOf(e)` counts who is on stage in each line exactly like `engine/v4bridge.py` `on_stage` (keep them the same): everyone whose first line is not a `walk_in` starts on stage, the speaker is always on, an `also` move brings someone in, someone who leaves still counts in that line. More than 4 (`STAGE_MAX`) is a red problem with **Fix the stage for me** (`stageFix`: a late speaker walks in on their first line, else the one whose next line is furthest away walks out one line earlier); the Cast step's Approve is off. `writeScript`, `applyNotes` and `punchUp` run `stageFix` when Claude's lines break the limit. The engine places people itself (see `docs/engine-v4.md`).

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

## Notebooks (`notes`)
A writing place next to Cast. Code: the `NOTEBOOKS` section of the script (`renderNotes`, `nb*` functions); view `#v-notes` / `#nbBox`.

- **Home**: notebook cards (cover emoji and colour, page count, last edit), New notebook (inline name + cover), search across every page (title and text, with highlights), Recent pages (5), Trash.
- **Notebook**: Rename (name and cover), Export, Delete (tap again, goes to Trash). Section tabs Ideas / Characters / Scripts / Lines with a page list each: title, when, first line; New page (title), pin, move up/down. Pinned pages stay on top.
- **Page editor**: title + writing area, autosave about 600 ms after typing stops and on leaving the field or the page (`nbFlush`), word count, "Saved". The editor is never rebuilt while he types (`typing()`), nor between pressing and releasing a button inside it (`pressing` + `nb.downIn`). Rename = edit the title. Delete page goes to Trash.
  - Edited on two devices: if the page body changed elsewhere since the editor loaded it (`nb.base`), `nbFlush` does not write; a note offers Keep mine / Load theirs (`nb.clash`, in memory; the editor keeps showing his text until he picks). AI insert and Undo wait for that choice.
  - Scripts pages: speaker chips for `Name: line` lines matched to the cast by name or id (case-insensitive, same pattern as `parseScript`), with the character's colour; names not in the cast are marked. Length estimate with `secondsOf` (same formula and 40-55 s hint as the Script step). Lines starting with `#` are notes, not lines.
  - Lines pages: one line per row; star a line (`starred` keeps the line text, a star goes when the line is edited away); a starred line has Copy and Insert into a Scripts page (pick the page; the line is added at its end).
- **Bridges** (never set an approval):
  - Ideas page: **Make a reel from this** -> `newEp` with the same title/premise/notes split as "Write your idea", opened at the **Idea** step (he approves the idea there).
  - Scripts page: **Use as the script** -> lines not in the cast or without a name are listed first ("Use it anyway" / "Fix it first"); then a new reel, beats from `parseScript` (the "Write it yourself" parser), `everyoneIn`, stage `script`, opened at the Script step. The page text is never changed.
  - Characters page: **Make it in the Studio** -> Cast page, studio brief = title + text, "Something new"; he presses Make 3 takes and approves one.
  - The page keeps the ids of reels made from it (`reels`, last 5) and links to them.
- **Ask Claude** (hidden without `sample`): Continue, Tighten, 5 punchier versions, Find the funniest line, on the selected text or the page. Answers are suggestions under the page (`nb.sugg`, not saved): Insert at the end, Insert in place of the selection (or of the page for Tighten), Dismiss; one Undo of the last insert. Claude sees at most the last 8000 characters (`NB_MAX`); "in place of the page" shows only when Claude saw the whole page and the page has not changed since the question (`nbWhole`). Undo goes as soon as he types in the page, and only works while the page is still exactly as the insert left it. Uses `ask()` (BRIEF with Black Crown), usage feature `notebook`.
- **Export**: Markdown. In the laptop app it writes `<home>\YankedFactory\notes\<name>-<last 6 of id>.md` (letters of any language kept, so Arabic names work; the id ending keeps two notebooks apart) with `desktop.fs` (the same project root the app uses for `config.json`), with Show in folder; elsewhere a Download link (Blob). `notes/` is in `.gitignore`.

Data (artifact db, one record per page):
- `notebooks/<id>`: `{id, name, cover: {emoji, color}, order, created, updated, trashed (0 or time), rev}`
- `nbpages/<id>`: `{id, notebook, section: 'ideas'|'chars'|'scripts'|'lines', title, body, pinned, starred: [line text], order, reels: [episode ids], created, updated, trashed, rev}`
- `updated` changes only on writing (not on pin or reorder), so Recent pages and last edit stay honest; `rev` counts every save and decides which copy is newer when the database answers (`nbSub`).
- Offline: `nbs` and `nbp` go into `yf-local-v4` with the rest, and `offStores` pushes them to the database when it connects. Delete for ever of a notebook deletes its pages too.
- Offline sync: notebooks and pages are pushed when their `rev` changed since offline mode started (trash, restore, pin and order do not change `updated`); deletes made offline are kept in `offGone` and sent when the database connects. Both live in memory only: a reload before the database connects loses that list (same as the other offline changes).
- A page whose notebook no longer exists (deleted for ever on another device) is listed in Trash; Restore moves it into a "Recovered" notebook (made if needed). Only once notebooks have loaded (`nbsIn`) or in offline mode.
- Top bar at 821-1180 px: the nav is tighter and `#status` (offline / saved / engine) shrinks to 190 px, up to 3 lines at 13 px; it is hidden only below 821 px, as before.
