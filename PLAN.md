# PLAN — Yanked Factory (@yanked.x reels)

Last updated: 2026-12-20 (factory rebuilt: new look, one workflow, five characters, old data archived)

## FACTORY REBUILT 2026-12-20 (Yasser: clean the old data, new look, one workflow, do not wait for my OK)
His OK covered everything in this task: deleting old data, publishing the app, pushing. It does not cover posting or approving reels.
1. [x] **Old data cleaned.** The app's database keeps only the cast of five: Ray, Clerk-9 (the robot), Max, Bibi (his sister), Dex. Nine old reels, ideas, notes, to-dos, the trend report and the other characters are deleted. Full backup first, checked: `backups\db-2026-12-20\*.jsonl` (laptop only, not in git).
2. [x] **Old files moved, not deleted:** `jobs\*` (except `v4_*`) and `portraits\` to `backups\archive-2026-12-20\`; old videos in `D:\Videos\Yanked Factory` to `_old 2026-12-20\` in the same folder. Yasser can delete these folders to free space.
3. [x] **New page, written from zero** (`docs\app.md`): Produce, Reels, Cast, More. Idea -> Script -> Cast -> Render -> Final show -> Publish, each step approved or rejected, then the next one opens by itself.
4. [x] **Characters are painted by the engine's own code inside the page** (`engine\v4\build_painter.mjs`), so they always look like the video. No portrait files any more.
5. [x] Engine v4 is the only engine the app uses. `voice.py --fx=robot` so Clerk-9 can be heard in the app.
6. [x] Tested in the browser with a stand-in for Claude and the laptop: every page, the whole workflow, 390 px wide. Independent review: 19 real bugs found and fixed (for example: work typed before the database answered was lost; a queued reel could render lines he had not approved), then a second check of the fixes: 6 more, fixed.
7. [x] **Page updated 2026-12-20:** build `b1797780000`, artifact version `1797772920-5563`, file checked by sha256. Roll back if needed: version `1797740177-4b0e` (git `b69e14a`).

Decisions:
- A finished render waits at Render for Yasser's click; only that click approves. Going back clears the approval.
- Approving the cast starts the render at once on the laptop.
- Audit, hooks and the checklist are help, not gates.
- Removed: story format, Blender choice, grey draft, narrator, Today, Inbox, station board.
Know this:
- **"Look Busy" (picked as the next reel) uses Nova, "One Chair" uses Brock and Juno: they are not in the cast any more.** The finished videos are still in `jobs\v4_look_busy\final.mp4` and `jobs\v4_one_chair\final.mp4`. "Free Park" (`jobs\v4_free_park\final.mp4`: Max, Bibi, Dex) uses only characters he kept. None of them is in the app's reel list.
- Not tested: the live page inside the installed app (the test browser is not signed in), real Claude answers with the new prompts, and a render started from the app. A short job in the app's format was rendered by the engine from the command line.
Next: Yasser opens the app, makes the first reel through the new workflow, and says what feels wrong.

## START 2026-12-19 01:00 (Yasser 2026-12-18: "start everything 19/12 1 AM")
Yasser's answers (2026-12-18, in chat):
- **Scope: v4 + lift the whole freeze.** v4 Plan 1 starts at Task 0, and the app prompts get the public-figure parody policy (the 4 places listed under NEXT). The posting sprint goal (10 reels + numbers) still stands; only the "no features" rule is gone.
- **Node: install without asking.** This answer is Yasser's OK for `winget install OpenJS.NodeJS.LTS` (system-wide) and the `npm install` of the Plan 1 Task 0 packages inside `engine\v4` only. Any other install still needs a yes.
- **Script: stop at the script.** The run does Task 0 and Task 1 (Black Crown ranks the top 3, writes the script for #1) and then stops until Yasser OKs the script. Tasks 2+ only after that OK.
- Still needs Yasser's yes: publishing the app (the parody prompt edit is made and tested, not published) and pushing to GitHub.
- How it starts: local scheduled task `v4-start-2026-12-19` (Claude desktop app, fires 2026-12-19 01:00 +02:00; runs only if the app is open and the laptop awake, else on next launch).

### Progress of the scheduled run (ran 2026-12-20 03:32, a day late: the laptop/app was not open at 01:00 on the 19th)
- [x] **A. App prompts: public-figure parody policy. DONE in code on main, NOT published, yf-build not bumped.** `app\index.html`: BRIEF hard rules, studio rule (+ the `name` hint, which said "not a famous person"), trends rule, QC item `safe`.
  - Tested with `_test.html` (deleted): page starts, every section opens, no JS errors (only the blocked font); BRIEF, QC and the studio prompt carry the new text. The trends prompt is a text edit only (Deep search needs the installed app). No real Claude call was made.
  - Left as is: Story format lines (generic roles only, parked format) and the media kit prompt ("original characters only, no real people"), which is not one of the 4 listed places. Yasser may want the media kit line changed once a parody reel is posted.
- [x] **B. v4 Plan 1 Task 0 DONE** on branch `engine-v4`. Node v26.15.1 + npm 11.21.3 installed with winget (restart open terminals / the app so they see `node`). Remotion 4.0.550, three 0.180, React 19, vitest; only the Task 0 package list was installed. vitest 2/2 pass, typecheck clean. Smoke still opened and looked at: red cube on grey, 1080x1920.
  - Decision: `remotion.config.ts` uses the Chrome already on the laptop (`--chrome-mode=chrome-for-testing`), because by default Remotion downloads its own browser, and that download was not approved.
  - Known: npm skipped esbuild's postinstall script (npm's allowScripts rule); bundling works without it. `npm audit`: 5 moderate issues in `@remotion/bundler` / `studio-server` (`semver`), dev tools on this laptop only; not forced.
- [x] **C. v4 Plan 1 Task 1 DONE: script "Best Manager" APPROVED by Yasser 2026-12-20.** Fixture `engine\v4\fixtures\slice_job.json`, 16 beats, 2 cast, office with 12 empty chairs, 40.1 s with the real voices.
  - Yasser brought the idea ("My boss got replaced", Ray vs the robot Clerk-9); Claude rewrote it and he picked the rewrite. Rejected before it: "The AI Landlord" (abstract wordplay, nothing visible) and "The Late Key" (do not bring it back).
  - Lesson: one situation that reads with the sound off, every line answers the one before, trouble grows on screen, ending planted early.
  - Clerk-9 is new: voice `am_adam` 0.95 (Claude's pick, Yasser has not judged it), look in the job's `char` block (`kind: robot`, `head: rect`, an exception to the round/squircle rule). Not added to the app's cast yet.
  - Script:
    1. Ray: I fired twelve people today. Best *manager* in the company.
    2. Ray: I replaced them all with *one* robot.
    3. Clerk9: Hello, Ray. Your performance *review* is ready.
    4. Ray: Finally! Someone who sees my *talent*.
    5. Clerk9: Your score is *zero*.
    6. Ray: Zero?! I fired twelve people *today*!
    7. Clerk9: Yes. I did all their work in four *minutes*. Then I looked for yours.
    8. Ray: And?
    9. Clerk9: I am still *looking*.
    10. Ray: I'm the manager! I tell people what to *do*!
    11. Clerk9: Which *people*?
    12. Ray: You! I tell *you* what to do!
    13. Clerk9: Then please give me an *order*.
    14. Ray: Fine! Find the most useless person here and *fire* him!
    15. Clerk9: Done.
    16. Clerk9: I fired one person today. Best *manager* in the company.
- [x] **D. Task 2 DONE** `engine\words.py` + tests. faster-whisper and `small.en` (464 MB) installed. All words of the slice got whisper times. Not done: checking two words by ear (Claude cannot listen).
- [x] **E. Task 3 DONE** `engine\v4bridge.py`, `engine\v4\src\timeline.ts`, `char\spec.ts`, v4 branch in `sketch.py` (stops at `timeline.json` until Task 11). 1202 frames. Old Blender path checked: sketch 3 grey draft renders as before (64 s).
  - Decision: word times are seconds from the start of the line (`beat.s0`), beat times are seconds in the reel.
- [x] **F. Tasks 4-10 DONE, Task 11 nearly** (2026-12-20). Line colour 2 `#1b2a52` picked by Yasser. Pictures: `docs\v4-faces.png`, `docs\v4-office.png`. Tests: `npx vitest run` in `engine\v4` (57), `python -m unittest engine.tests.test_v4bridge engine.tests.test_words` (21).
  - Pipeline works end to end: `python engine\sketch.py <job.json>` with `engine: "v4"`. Full-length draft (no DOF, no floor reflections) looked at on a contact sheet: story reads without sound.
  - Light kit `engine\v4\src\light\lightkit.tsx` is the skill's file (take `source\src\`, the copy in `light-kit\` is older and has no brightness cap: faces burned out).
  - Decisions: a robot's head never tilts (deadpan); new beat field `react` = the listener's face; the listener otherwise takes the face of their own next line on the key word; `render.mjs` plans the camera itself (same code as `plan.mjs`), so it does not read `plan.json`; `ap` (blur in pixels) instead of an f-stop; chairs are orange because teal ones vanished on the teal wall.
  - Fixed after looking: sweep over the chairs went behind Ray's face; SCORE card covered his brows; robot too small in the over-the-shoulder shot.
- [x] **G. Voices picked by Yasser 2026-12-20:** Ray `am_fenrir` 1.08, Clerk-9 `am_echo` 1.05 + cast field `voice_fx: "robot"` (`engine\voicefx.py`). All v4 lines are levelled to the same loudness. ElevenLabs was offered, not used.
- [x] **H. Task 11 DONE: final rendered** `jobs\v4_slice\final.mp4`, 38.9 s, 1080x1920, -15.5 LUFS, no frozen or black frames. Looked at on contact sheets (Claude cannot hear it).
  - **Render runs on the RTX 2050 now** (Yasser asked; Chrome was on the Intel graphics, RTX at 0%). Flag `--force_high_performance_gpu`, added in `render.mjs` where Chrome is started. Whole job 342 s -> 234 s. Failed: env `SHIM_MCCOMPAT=0x800000001` (no effect). More than 2 pages at once is not faster and fills the 4 GB.
  - Known, small: in the two-shot Ray and the robot sit close to the frame edges; captions touch Ray's chin in the closest shot.
- **Yasser's first verdict 2026-12-20: "really strong, as a start"**, with 3 notes: (1) nobody moves, they face the camera all the time; (2) Ray's angry mouth is a grid of squares, it does not open; (3) the voice is robotic, no feeling.
  - (1) DONE: 3/4 turns, they look at each other, walking with steps, a new gesture per phrase, the camera follows. New beat fields: `move` (x in metres the speaker walks to), `look` (camera/other/away/around), `also` (directions for the others, incl. `walk_out`). This replaces the spec's "dead still between actions" for humans.
  - (2) DONE: angry/rage speech uses a new `snarl` mouth (opens with the voice, teeth top and bottom); clenched teeth only for silent rage.
  - (3) **DONE, waiting for his verdict on the video.** Yasser OK'd sending Ray's lines (2026-12-20). 3 samples, model `eleven_v4` with emotion tags, all lines in one take (better acting), words checked with whisper: `jobs\v4_slice\voices\ray_el_1.mp3` Adam `pNInz6obpgDQGcFmaJgB`, `ray_el_2.mp3` Callum `N2lVS1w4EtoT3dr4eOWO`, `ray_el_3.mp3` Roger `CwhRBWXzGAHq8TQ4Fs17`; raw files `el_*.mp3`. Pitch moves 111-314 Hz between quiet and shouting lines. Cost 524 credits each, 1,572 used of about 9,300 left this month.
  - Free plan = no commercial licence (their help center): these files are for private testing only. Before posting: Starter (listed $6 a month, first month $1), then generate again. Clerk-9 stays on Kokoro + robot effect.
  - **Yasser picked 1, Adam (2026-12-20). Built in and rendered:** `jobs\v4_slice\final.mp4`, 47.1 s, -14.5 LUFS (Kokoro version kept as `final_kokoro.mp4`, 39.5 s). How: `python engine\split_take.py <take.mp3> <job.json> ray <folder>` cuts one take into lines and sets beat field `audio` (path relative to the job file); beats without it still use Kokoro. `voicefx.level` now gives one gain per speaker, so shouts stay louder than whispers.
  - The recorded lines are only in `jobs\` (not in git). The committed fixture has no `audio`, so it renders with Kokoro.
  - Known: the acted take is 7.6 s longer (pauses inside his lines; can be tightened); in beat 2 the caption "I" comes on during the chuckle; Ray is off screen when he says "And?".
  - Second video: `jobs\v4_slice\final.mp4`, 39.5 s. Failed first: the camera aimed at where people end up, so faces were cut off while walking; now it follows per frame (`Shot.follow`).
- Next: voice decision -> final with new voices -> his OK on the look -> one fresh reviewer on the branch -> Plan 2.
- **Published + pushed 2026-12-20 (Yasser: "captions for each one, push and publish the app"):** app build `b1797400000`, artifact version `1797740177-4b0e` (parody policy in the prompts; the live file was checked by sha256 against git before replacing it). `main` and `engine-v4` pushed. v4 itself is NOT in the app yet (Plan 2).
- **Captions for Best Manager:** `docs\captions-best-manager.md`. Posting is Yasser's. `final.mp4` has the free-plan ElevenLabs voice (no commercial licence): post `final_kokoro.mp4`, or subscribe to Starter and generate Ray's take again first. Log the reel in the Reel log when posted.
- "Claude Duet": no such tool found, asked him what it is.

## OVERNIGHT 2026-12-20 (Yasser, about 07:12: "when I wake up I want everything ready and waiting for the new video idea")
Goal: any idea with our cast can become a v4 video in two commands. First part of Plan 2. How: `docs\engine-v4.md`.
1. [x] Every kit part painted, all 10 cast members: `docs\v4-cast.png`.
2. [x] Sets living, kitchen, street (dusk/day/night), park (day/golden/night): `docs\v4-set-*.png`. 25 props, events drop and appear.
3. [x] 3 finished scripts: `docs\next-ideas.md`, sketches `engine\v4\fixtures\idea_1..3.json`, jobs `jobs\v4_one_chair`, `v4_look_busy`, `v4_free_park`.
4. [x] Fresh review of the branch: 22 reports, all confirmed by a second reviewer (some double), fixed. A test plays 250 random sketches (3000 lines): the speaker is in the picture in all but at most 2.
5. [x] App: "Picture engine" choice on the Animate tab, stage directions kept on beats, v4 rules in the script prompts. Browser-tested only. **NOT published.** The file on disk is newer than the live build but still says `b1797400000`: bump it when publishing.
6. [x] Videos rendered end to end in three sets.
- **Windows Smart App Control blocks faster-whisper** (`ctranslate2\_ext...pyd`: "An Application Control policy has blocked this file"; it worked the night before). Not bypassed and not turned off: that is Yasser's decision. Fallback `words.times_from_sound` (pauses + letter count): mean difference 0.09 s from whisper on 47 words. `split_take.py` uses the fallback too then: check the cut lines by ear.
- Not done: Clerk-9 is not in the app's cast; v4 has no station, beach, factory or farm; Library page; studio sheet in v4. The three videos use Kokoro voices (no emotion).
- Needs his yes: publishing the app, pushing, posting, ElevenLabs credits, installs.
- **Next reel: "Look Busy"** (Max, Nova, Ray). Yasser picked it 2026-12-20 as the best of the three. File `jobs\v4_look_busy\final.mp4` (38.3 s, Kokoro voices), captions in `docs\next-ideas.md`. Waiting for: final approval as it is, or emotional voices first (ElevenLabs: needs a paid plan for commercial use and his yes). Small leftover: the STAFF 12 to 1 board from Best Manager is still on the office wall. Free Park and One Chair stay in reserve.

## Goal
One app (Yanked Factory) that runs the whole @yanked.x reels project: animated 3D cartoon sketches made in Blender on this laptop, posted by Yasser to Instagram, TikTok and YouTube Shorts. Claude helps with ideas, scripts, characters and trends. Yasser approves every reel and presses Post himself.

## CURRENT: 2-week posting sprint, 2026-12-17 → 2026-12-31 — FEATURE FREEZE (Yasser asked for this plan 2026-12-17)
**Why:** in 5 days (2026-12-13 → 17): 61 commits, about 8 app publishes, the app is 288 KB with ~13 pages, a script costs ~6 Claude calls. But only 2 comedy sketches are posted (sketch 1 and 3, plus 3 old "Yanked News"/test reels). We were building the factory, not reels. Black Crown says "test and kill by real numbers": that needs numbers first. Yasser agreed (2026-12-17): "the program is growing for nothing and getting complicated".
**Goal:** 10 reels posted on all 3 platforms by 2026-12-31, each with its 24 h and 7 day numbers typed in. The goal is reels + data, not a view count (never promise views).

### Rules for the 2 weeks
- **No new features, pages, formats, styles or engine looks.** Only fix what stops a reel from being made or posted (render fails, broken video, app won't open, post button broken). Any other idea goes to "Parked" below, not into the code.
- **One format: the comedy sketch** (stickman house cast). Story format is parked: slower render (~7 min for 30 s) and not proven yet. (Claude's recommendation; Yasser can switch it, but only one format at a time.)
- **Same pipeline every day:** idea → script (spine, cold read, hook lab, audit) → grey draft → final → Yasser approves → Yasser posts on all 3.
- Publishing the app only for a blocking fix, and only after Yasser's yes.
- Claude's job in the sprint: ideas, scripts, hooks, reading the numbers. Not code.

### Day 0 (2026-12-17)
1. Installed-app checklist (close and reopen the app first): laptop engine connects; Hear voice; grey draft + final from the queue; Stop a render; the 3 Post buttons open the upload pages and copy the caption. A failure here = the only allowed fix work.
2. ~~Type sketch 3's numbers~~ already typed (checked in the app db 2026-12-17: 2026-12-16 23:25 UTC, 31 h after posting, counts as the 24 h check). Correction: 2 sketches are posted with numbers (sketch 1 and sketch 3), not 1 with missing numbers. Still to do: check sketch 3's YouTube 2 views on YouTube Studio (typo or the short really got no reach).

### Cast + idea bank (2026-12-17, Yasser: "add all the characters, add this idea and delete any old ideas")
- New stickman cast in the app db: **Nova** (`nova`, human-shaped AI assistant, polite and literal, `af_nicole`), **Brock** (`brock`, gym bro, `am_michael`), **Vince** (`vince`, motivational coach who sells a course, `bm_lewis`). Archetypes only, no look-alikes of famous characters (Yasser asked for look-alikes; refused: hard rule + takedown/strike risk). Recommendation: use only Nova in the next reel (one new variable at a time).
- Idea bank: all 34 old ideas deleted (Yasser confirmed); backup in `backups\ideas-2026-12-17.jsonl` (not in git). Only idea left: **"The AI Landlord"** (`ideas/i-ailandlord`, Max + Juno + Nova, 8 lines, judge at 24 h: TikTok > 1151, IG skip < 28.6%, ≥ 1 share).
- Not checked inside the installed app yet (new cast cards, portraits).

### Every day (target 1 reel a day; 10 in 14 days leaves 4 spare days)
1. Pick one idea, write the script, read the captions alone as a viewer: does every line follow the one before? Grey draft.
2. Final render, watch it once full screen, approve, post on TikTok, Instagram and YouTube Shorts.
3. Post at about the **same time every day** (Yasser picks the slot), so reels compare fairly.
4. Next day: type the 24 h numbers. After 7 days: the 7 day numbers. Then add a row to the log below.
5. Per reel also note, where the platform shows it: average watch time / retention % (YouTube Studio, TikTok analytics) and shares. Instagram views are typed by hand.

### Reel log (fill as we go)
| # | Sketch | Posted (date, time) | Hook (first line) | Length | 24 h views TT / YT / IG | 7 d views TT / YT / IG | Retention / avg watch | Notes |
|---|---|---|---|---|---|---|---|---|
| 1 | Sketch 1 "Eleven Alarms on a Saturday" | TT 2026-12-13 07:03, YT 06:19 | "Max, that's your eleventh alarm. It's Saturday." | 36 s | only an early check (~16 h after noon, IG/TT ~4 h): TT 345 / YT 1000 / IG 422 | day 9 (read by Claude 2026-12-22 ~02:00): TT 353 / YT 1,218 / IG 448 (IG+FB; FB 216) | TT avg 5.17 s, 1.8% to the end; YT 34.5% stayed / 65.5% swiped; IG skip 28.6%, watch 11 s (early) | 0 shares everywhere; YT +1 sub |
| 2 | Sketch 3 "Max's Side Hustle Empire" (old title "The last message") | TT 2026-12-15 18:21 | "Somebody just paid me five dollars to do absolutely nothing." | 36 s | 31 h check: TT 1151 / YT **2** / IG 293 | day 7 (read 2026-12-22): TT 1,160 / YT **4** / IG 257 (IG+FB; FB 33) | TT avg 6.67 s, 2.7% to the end | 0 shares. **YT 4 views because the Short is set "made for kids"** (comments and notifications off, no reach); not a typo |
| 4 | **Look Busy** (v4, Max + Nova) | TT 2026-12-20 18:42, YT 18:38 | (boss is coming; Max has done nothing) | 38 s | ~31 h (read 2026-12-22 ~02:00): TT 1,183 / YT 1,098 / IG 1,574 (IG+FB; FB 218) | due 2026-12-27 | TT avg 7.88 s, 9% to the end, most leave at 0:01; YT 53.8% stayed / 46.2% swiped | 0 shares; TT +1 follower, YT +2 subs; likes TT 8 / YT 18 / IG 14; YT audience US 37% |
| 3 | **Best Manager** (first v4 reel, Ray + Clerk-9) | TikTok 2026-12-20 14:10 (from TikTok) | "I fired twelve people today. Best manager in the company." | **47 s = the ElevenLabs free-plan file** (`final.mp4`, no commercial licence) | ~35 h check (screen recordings 2026-12-22 01:32-01:41): TT 1,042 / YT 1,202 / IG 5,520 (IG 1,860 + Facebook 3,660) | due 2026-12-27 | IG avg 25 s, skip 21.8% (Lower than his typical); TT avg 12.7 s = 27%, 15.45% watched to the end, most viewers leave at 0:01; YT avg 0:29 = 61.8%, 60.4% stayed / 39.6% swiped | 0 shares and 0 follows on all 3; likes TT 17 / IG+FB 35, 1 comment (IG), 1 save (TT), 8 IG profile visits. Audience: TT 92% Egypt, YT Philippines 34.5% / US 11.8%, IG 18-24 46%. Beat check: TT 1151 missed (1,042), IG skip < 28.6% yes, IG watch > 11 s yes, 1+ share no |

Read with Claude in Chrome (his signed-in Chrome, read only) 2026-12-22 ~02:00. Instagram web insights show no watch time or skip rate (phone only). Grid view counts on IG = Instagram + Facebook together. IG account: 3 followers, 7 posts.
First read (Black Crown): v4 reels hold viewers 2-5x longer than the Blender ones (TT end rate 15.4% and 9% vs 1.8% and 2.7%); Best Manager beats Look Busy on every hold number. TikTok stops every reel at ~1.1k (first test batch only) and everyone leaves at 0:01 (first frame problem). Shares are 0 on every reel on every platform: the next fix is a share-worthy ending and a reason to follow, not more engine work.

### Blockers log (anything that stopped a reel: date, what, fixed?)
- (none yet)

### Day 14 review (2026-12-31, Black Crown mode)
1. Rank the reels by 7 day views and retention. What do the top 3 share (hook type, length, cast, topic, set)? What do the bottom 3 share? Kill the bottom pattern.
2. Decide by the numbers only: keep sketches only or test the story format; what the factory should improve next, only where the numbers point (weak first 2 s → hooks; drop in the middle → length/pacing; low shares → payoff).
3. Simplify the app: which pages were really used in the 2 weeks. Candidates to move under a "More" menu or remove: Business, Trends, Ideas, Magic (if not used), Claude usage, Roadmap, Updates. Decide then, not now.
4. Claude cost: if usage limits were hit, cut calls per script (e.g. merge cold read + audit, shorter Black Crown in the per-call brief).

### Removed from the plan (2026-12-17, Yasser OK'd after the plan review in chat) — not parked, gone
- **v4 "Studio" (Brism-like features), all of it:** style system, long 16:9, reference look, shot review, "run without stopping", SFX library. It builds a product, not reels. Comes back only as a new plan, and only if the numbers ask for it.
- **F7 Story format** as a direction: code stays in the app (no code removal during the freeze) but it is not used or improved. Reopen only if the comedy sketches have numbers and a test is worth it.
- Experiment lab, CC0 model packs, more story FX, any new page.
- Full debug: closed (list finished). New problems go to the Blockers log only.

### Parked until after 2026-12-31 (needs a number to come back)
- Business page work. F4/F5/F6 tweaks only if the numbers point at them (weak first 2 s → hooks/captions).
- Cut Claude calls per script (~6 now): merge cold read + audit into one call. No new calls.
- Cast card 3D portrait reads worse than the drawn avatar (Yasser, screenshots 2026-12-17). Cause: the portrait is a 9:16 sketch still (`jobs\_portrait_<id>\still.jpg`, living set, frame 34) shown as a small square crop: character small and low, beige wall/sofa behind an off-white head, the shirt colour (the character's identity) cut off. The full still looks fine. Fix later: tighter full-body framing or a plain dark backdrop for portraits. Also seen: Max's and Dex's caps render like round helmets. Not a blocker for reels.
- **Character studio ignores parts of the brief** (Yasser, screenshot 2026-12-17: "gangsta" with "buzz cut, no beard, tattoos" came out looking like an office worker). Diagnosed, nothing changed. Causes, checked in code + app db (cast `ch0gi` "New", colour `#c0c8ce`, bio "Angry, Aggressive, Loud voice, sharp look, tattos."):
  1. No tattoos in the stickman kit (`SK.extras` in `app\index.html`, `engine\stick.py`); `normStick()` drops unknown items silently and the studio does not tell Yasser. Also no street items (chain, bandana, tank top).
  2. "New look for <X>" tells Claude "keep that main colour". X was the "+ New character" placeholder whose colour is random (`newChar`), so the random silver became a silver jacket; on the off-white body it reads as a plain shirt.
  3. `buzz` hair = same dark cap as `short` (only a thinner shell, `stick.py` ~line 675), so it reads as a bowl cut.
  4. Claude's rename ("Rocco") did not reach the card name in new-look mode (not checked yet).
  - Workaround now (no code): Discard, set "This is for" to **A new character**, describe the look with kit words (e.g. black hoodie, gold accents, cap, sunglasses, earrings, stubble, short hair).
  - Fix if Yasser lifts the freeze for it: (a) studio note lists brief items the kit cannot draw; (b) don't keep a placeholder's random colour; (c) buzz = short stubble shell in a lighter mix; (d) new kit items: tattoos (ink sleeves/neck), chain, tank top. (d) is a new engine look = freeze rule says park.
- Canva (connector connected 2026-12-17, Yasser: "add it to the design flow if it will help"). Not added: the freeze, and it fixes nothing the numbers point at (bottleneck = hook/retention; the engine already makes the video, captions and hook title; Canva can't build Blender characters). Comes back only if the numbers show a profile problem (profile visits but no follows → reel covers / grid template / profile banner in Canva, done by hand, no app code).

## NEXT (build from 2027-01-01): engine v4 in Remotion — DESIGN in progress 2026-12-18
Yasser (2026-12-18): "take this skill as a reference … with our style … ask me many questions … reverse engineering". Reference = third-party skill `master-animated-shorts` (contest freebie, folder on D:, not in the repo; licence: no redistribution). Notes: `docs\reverse-master-animated-shorts.md`. Design: `docs\superpowers\specs\2026-12-18-remotion-engine-design.md`.
- Decisions (Yasser, 6 question rounds): move picture + captions to Remotion/three.js (Kokoro, music, mix stay Python); comedy sketch only, but 40-65 s; fixed cast; kit + Claude designs missing items/faces/props, approved on a separate Library page; skill body plan with our twist (navy-ish line, rounder heads, Yanked red touch); skill motion, acting, light and camera exactly; our captions re-made with whisper word timing; mouths per expression; checks = face timing + camera in set; render time doesn't matter; Node installed system-wide on the laptop; first reel picked by Black Crown; no old reels re-made; if approved, archive the Blender engine on the laptop.
- Builder check answers (Yasser): events + prop kit carried over; word-level acting = engine rules + Claude marks; thin slice first (one idea, one set) before building the rest; approving a reel approves its pending library items; Story format code removed at the switch. Claude's call: v4 is a separate test path (`engine: "v4"` jobs) until the switch.
- Status: **design approved by Yasser 2026-12-18**. Plan 1 (thin slice) written: `docs\superpowers\plans\2027-01-01-engine-v4-thin-slice.md`. Yasser reviewed it and chose **Native** execution (2026-12-18): one session runs the tasks itself with superpowers:executing-plans, then one fresh reviewer checks the whole branch. ~~Start on 2027-01-01~~ **Start moved to 2026-12-19 01:00** (Yasser 2026-12-18, see START above). Work on branch `engine-v4`.
- Plan 1 steps (details in the plan file): 0 Node + empty Remotion project (ask before installs) · 1 Black Crown picks the idea, Yasser OKs the 40-65 s script · 2 word timestamps (faster-whisper) · 3 timeline.json + `engine:"v4"` branch in sketch.py · 4 character painter, **Yasser picks the navy line colour** · 5 face kit (19 moods) + mood mouths · 6 lit card in 3D · 7 light kit + the slice's set/props/events · 8 acting planner + motion · 9 camera planner + whooshes · 10 captions/hook title/cards · 11 render CLI + end-to-end draft and final · 12 Yasser judges the look → Plan 2 (rest of v4, app switch, app prompts incl. parody policy) → Plan 3 (switch, archive Blender, remove Story code).
- **Policy change 2026-12-18 (Yasser: "make it allowed"):** real public figures are allowed as cartoon parody (limits in CLAUDE.md: no private people, no sexual content, no fake news, no hate symbols); the skill's files may be copied into this private repo and its code reused (repo stays private). Brands and copyrighted characters still banned. Updated: CLAUDE.md, docs\black-crown.md, design doc, reverse notes. ~~Not yet updated: the app prompts~~ (done, published 2026-12-20 as b1797400000) (BRIEF hard rules, studio "do not copy a real person", trends "never about real people", QC "No real people") — needs an app edit + publish. ~~Yasser 2026-12-18: do it after 2026-12-31~~ Moved to 2026-12-19 01:00 with the freeze lift (edit + test; publish only after Yasser's yes).
- Node is not installed yet.

## REMOVED: v4 "Studio" (Brism-like) — removed from the plan 2026-12-17
OK'd 2026-12-14, removed 2026-12-17 after the plan review: it builds the factory, not reels. Full text (Brism notes, gap table, 8 steps) is in git history before this change. Step 1 (F3 stickman + F2 worlds) was done and published and stays.

## DONE: v3 "Look upgrade" — F1-F6 done and published (F7 removed from the plan 2026-12-17)
Asked 2026-12-14: "I want yanked factory to do the same graphics and quality of animation" as https://www.instagram.com/segmentzerostories/ .
Rule: match the **quality level**, not copy them. Our own cast, our own sets, our own stories; no copies of their characters, films or titles.

### What they do (looked 2026-12-14: Instagram grid + their public page codedshorts.com/segment-zero; reels need a login, so only stills were seen)
- Format: 30-90 s narrated "Why did …?" true stories (history, trains, tanks, planes). One narrator voice + a few short character lines.
- Picture: detailed 3D worlds full of props (trenches, trains, hangars, ships, control rooms), real sun light with long soft shadows, golden-hour and moody light, depth of field (soft background), smoke, water, dust, haze. Rich colour grade.
- Characters: very simple: round white head, drawn cartoon face, clear costume (helmet, uniform, cap). Small next to the world. The world carries the quality, not the faces.
- Camera: many shots, slow push-ins, pull-backs and orbits, close-ups on faces, a cut on almost every sentence.
- Text: big bold word-by-word captions in the middle (white with dark outline), a hook title on top for the first seconds.
- Method (from their page): built in code with Claude, story → voice → **grey draft** (blocks, approved first) → final film; light "moods", costume and action libraries.

### What we have (checked 2026-12-14, `jobs\sk01-gee3\still.jpg`, `engine\blender_scene.py`)
- Materials are flat emission colours (`toon()`), so the sun does nothing: no real shadows, no depth. View transform "Standard". No depth of field, no haze, no bloom.
- 5 sets of 3 flat colours (wall, floor, sky) and almost no props. Characters fill the frame.
- Laptop: RTX 2050 (4 GB), i5-12450H, 8 GB RAM. EEVEE only; render time has to stay acceptable.

### Plan (each phase: change the engine, render the same test sketch before/after and look at the frames, commit; ask before publishing the app)
**F1 — Light and lens.** `engine\blender_scene.py`. Lit toon material (real light and shadows, outlines kept), sun + sky light with soft shadows, ambient occlusion, AgX colour, light "moods" (morning, golden hour, noon, overcast, night, warm indoor, cold indoor, storm), depth of field, light bloom and haze. Check: before/after still and render time for 10 s.
**F2 — Worlds.** `engine\blender_scene.py`, `engine\sketch.py`. Replace the 5 flat sets with detailed sets built in code (rooms with furniture and windows, street with houses, park, train station, beach/sea, factory, farm), ground with texture, background layers, far haze. A prop kit (about 30 props) that Claude can place by name. Characters smaller in frame on wide shots.
**F3 — Characters: our own stickman (changed 2026-12-14).** Yasser: "the characters don't appeal to me at all; simpler is better; think in the stickman direction, like segmentzerostories took the stickman and adapted it his way; make something similar." So the designed characters (`engine\figure.py`) are replaced by a new stickman figure (new file, e.g. `engine\stick.py`), our own look, not a copy of theirs: off-white round head with an ink outline, a face drawn with ink strokes (eyes, brows, mouth that change with the mood), simple body, a costume kit (helmets, caps, hair shapes, uniforms, dresses, coats, overalls), mustaches only wide/curled (never a short square one under the nose). Then: expressions, more actions, mouth shapes for lip-sync, background extras.
  - Mockups of 3 directions (rough, made in the scratchpad, no engine code changed): `docs\v3-stickman-options.jpg`: 1 "Real stick" (black stick arms and legs, costume only on the body), 2 "Slim dressed" (thin sleeves and trousers, white mitten hands), 3 "Chunky cute" (bigger head, short thick limbs). **Yasser picked 2 "Slim dressed" and "characters first" (2026-12-14): order is now F1 → F3 → F2 → F4 → F5 → F6 → F7.**
  - Mockup code to start from: `docs\stick_mockup.py` (variant 2 = `V == 2`; helpers `limb`, `stroke`, `on_head`, `face`). Design in short: head R 0.26 off-white `#f3efe6` (paint, emit 0.12) + ink outline 0.012; eyes = ink ellipsoids (0.09R × 0.13R) at x ±0.33R, z +0.12R; brows = ink strokes at z +0.36R, tilt for mood; mouth = ink stroke at z −0.3R (happy curve / angry / worried wave / smug); body = tapered torso (r 0.18-0.2, bevel) + shoulder cap, sleeves and trousers = tubes r 0.055 with round ends and thin outline, white mitten hands r ×1.25, dark round shoes; hats = squashed spheres + brim; hair = dark shell + bun.
  - F3 steps:
    1. Read how `blender_scene.py` drives a character (`Toon` / `figure.Figure`: root, bob, tilt, face, eyes, pupils, mouth, mouth_w, head_z, arms used by `arm`, `act`, `walk`, `blinks`, `look`, `brows`, `lipsync`) and copy that interface.
    2. New `engine\stick.py`: `Stick(c, x)` built from a `stick` spec: build (slim/average/broad), age (kid/adult/old), height, hair (none, short, bun, ponytail, long, curly, bald), headwear (none, army helmet, hard hat, cap, pilot cap + goggles, chef hat, beret, top hat), top (tshirt, shirt, jacket, uniform, dress, coat, overalls, labcoat, suit, sweater), bottom, shoes, colours, facial hair (none, handlebar, walrus, beard, stubble), glasses. Elbows and knees so arms and legs bend.
    3. Face: ink eyes with blink and look, brows with mood tilt, mouth shapes (smile, frown, flat, O, open, wavy, grin) switched per beat, extras (sweat drop, blush). New beat field `face` (happy, sad, angry, scared, surprised, smug, confused, tired, embarrassed).
    4. Hook into `make_char` (cast member with `stick` → `Stick`), `design.py` sheet, lip-sync to mouth shapes.
    5. App: Claude's character designer writes a `stick` spec; Cast page shows it; Max, Juno, Ray and the designed characters get stick versions (keep names, voices and main colours).
    6. Check: sheet per costume, a lineup, a 10 s clip with every action and face, render time; then a full preview reel.
**F4 — Camera and motion.** `engine\blender_scene.py`, `engine\sketch.py`. Shot list per sentence: push-in, pull-back, orbit, low angle, close-up, small hand-held shake; eased moves; living world (smoke, dust, splashes, clouds, trees moving).
**F5 — Captions and hook.** `engine\sketch.py` (`caps.ass`). Big word-by-word captions, key word coloured, hook title for the first 2 s, safe from the side buttons.
**F6 — Grey draft + app controls.** `engine\sketch.py`, `app\index.html`. A fast block preview of the first seconds to approve before the long render; in the workbench: pick set, light mood, camera moves, costumes; Claude's brief knows the new kits.
**F7 (only if Yasser wants it) — Story format.** A narrated "true story" format next to the comedy sketches (narrator voice, fact check with sources in the script step).

Decisions from Yasser (2026-12-14): **keep comedy sketches and add the story format** (F7 is in). **Code + free CC0 model packs** (Kenney, Quaternius, Poly Haven): tell him each pack's name and size before downloading; packs go in a `assets\` folder that is not in git. **Plan OK, start F1.**

### Progress (v3)
- **F1 done (2026-12-14), engine only, nothing published.** `engine\blender_scene.py`, `engine\sketch.py`, `docs\engine.md`. Picture: `docs\v3-f1-light.jpg` (before / indoor warm / golden hour / night).
  - New default look `lit`; `look: "flat"` in the job keeps the old cel look.
  - Materials: Principled "paint" (takes light and soft shadows) instead of the emission cel ramp. `flat()` below 1.15 strength = lit paint with a little emission (faces stay readable), 1.15 and up = glow. Outlines stay emission.
  - Light: 9 moods (`MOODS`), each with key sun (colour temperature, softness), back rim, a no-shadow fill from the camera side (faces went too dark in golden hour without it), sky light, haze, exposure, saturation. The set picks a default mood; job field `mood` overrides it.
  - Colour: AgX + "Medium High Contrast". Sky: gradient from the haze colour at the horizon to the mood's sky colour (night is dark, golden is warm). Outdoor sets hide the painted back wall so the sky shows.
  - Compositor (Blender 5 API: `scene.compositing_node_group`, node group with an "Image" output): far haze from the mist pass, bloom (Glare type "Bloom"), mood saturation. Wrapped in try: a compositor error prints `COMPOSITOR_SKIPPED` and the render still runs.
  - Depth of field: focus on the camera target (the speaker), f-stop per shot, changes on the cut. Low f-stops (0.55-1.8) on purpose: at f/2.8 the blur did not show at this scale.
  - Fixed old street set bugs that the painted wall used to hide: buildings were half height and the windows floated 0.5 m in front of them.
  - Checks: stills of 3 shots × 5 sets/moods; character sheet via `design.py`; 60 frames at 16 samples = 0.66 s/frame (30 s reel ≈ 10 min); full-size crop has no visible noise.
  - Failed or weak first tries: ambient light 0.85-0.95 made everything flat and washed out (lowered to about 0.5); f/1.8-5.6 gave almost no blur.
  - Full preview reel through `sketch.py` (sk01 with designed cast): 28.3 s, 1080x1920, voices + captions + lit look, no errors.
  - Gotcha: PowerShell 5.1 `Get-Content -Raw` without `-Encoding UTF8` read PLAN.md as Windows-1252 and garbled every arrow, dash and Arabic word; `Set-Content -Encoding utf8` also adds a BOM. Fixed by reversing the encoding in Python and checking every old line came back. Edit text files with the Edit tool or Python, not Get-Content/Set-Content.
  - Not done yet: the app cannot pick a mood yet (F6); not seen inside the installed app.
- **F3 started 2026-12-14** (another session relayed "start f3"; Yasser had already picked "Slim dressed" and characters first). Engine only so far, nothing published.
  - Step 1 done: rig interface read (`root`, `bob`, `tilt`, `face`, `eyes`, `pupils`, `brows`, `mouth`, `mouth_w`, `arms`, `legs`, `tz`, `bz`, `head_z`, `hr`).
  - Steps 2-4 in code: new `engine\stick.py` (`Stick`), chosen in `make_char` when the cast member has `stick`. Elbows and knees bend by drivers from the shoulder/hip rotation (no change needed in the actions); a second elbow empty (`elbows`) can be keyed by actions. Torso = rounded cylinder (`pill`); clothes details are layers cut out of the torso surface (`layer(keep)`), so they fit exactly. Face parts are drawn on the head: ink curves (`stroke`) and filled shapes bent onto the sphere (`patch`).
  - Faces: beat field `face` (neutral, happy, laugh, sad, angry, scared, surprised, smug, confused, tired, embarrassed); default from the action (`ACTION_FACE`); laugh/surprised go back to neutral after the beat. Brows and eye shapes ease over 3 frames; mouths, eye arcs, lids, sweat drop and blush switch with keyed `hide_render` (made CONSTANT in `linearize`). While a character speaks, the drawn mouth hides and the lip-sync mouth shows.
  - New actions: nod, salute, clap, cross_arms. `brows()` and `eyes_scale()` do nothing for stick figures (their faces own the brows and eyes). Designed/bean characters get brows from an explicit `face`.
  - `sketch.py` passes `face`; `design.py` takes an optional `face` for the sheet.
  - Checked: soldier sheet (`design.py`, 9 s), 10-costume lineup, all 11 faces in close-up. Fixes after looking: ink lines were too thick (mouth 0.028 → 0.017 face units), a bulge at the waist (separate hips shape → trousers are now a layer on a longer torso), shoulder balls too big, short hair poking out under helmets, trouser band showing under coats, calm brows looked angry from a camera above eye level (outer ends lowered).
  - Found, not fixed: in `brows()` for designed/bean characters, "angry" tilts the inner ends **up** (reads worried) and "sad" tilts them down (the signs are swapped). Stick figures do not use it.
  - Test clip (`jobs\_stick\clip\job.json`, park, 3 stick characters, 16 beats with every action and 8 faces): 18.2 s; preview render 98 s for 545 frames. Faces, lip-sync mouth, costumes, walking, dance, laugh, surprised all look right.
  - Fixed after the clip: (1) legs drifted into the walk-out pose across the whole sketch: an old bug (Bezier keys ease from the end of one walk to the start of the next), only visible now because knees bend; `walk()` now pins legs and arms 2 frames before each walk. (2) Facepalm, think, salute and cross_arms poses: angles solved numerically from where the hand should land (scratch script, same joint math as the rig); arms made a bit longer (upper 0.245, fore 0.225) so the hand can reach the big head. Checked in a pose still: hand on face, hand under chin, hand at the brow, arms crossed. (3) Smoother hairline.
  - Gotcha: Python `open(p,'w')` on Windows writes CRLF; the repo is LF (`core.autocrlf false`), so the diff showed every line changed. Fixed by rewriting with LF. Write files in binary or with `newline='\n'`.
  - Final-quality render of the same clip: 5 min 10 s for 18.2 s (545 frames, about 0.57 s a frame incl. voices). Frames checked: all poses right, legs no longer drift.
  - Engine part committed (`749ef7c`) and pushed to GitHub by the Brism session with Yasser's OK.
  - **Step 5 (app) done in code 2026-12-14, NOT published** (`d82663c`, Brism session; Yasser: "continue everything" before leaving the laptop; that is not an OK to publish or push). In `app\index.html`:
    - Studio: Claude writes a `stick` spec (`STICK_SPEC`, `normStick()`, list `SK`); takes render with `design.py`; approve saves `c.stick`. Studio text describes the house look.
    - Cast page: `stickSVG()` drawn avatar, label "stickman" (old looks say "(old)"), button "✦ Stickman look by prompt", and **"Stickman versions for the old looks (n)"** (tap again): `toStick()` maps bean/designed characters to a stick spec (main colour, cap/top hat/beanie, glasses, tie, tall+tie → suit, Juno's bow → long hair + lashes + earrings). Old `design`/bean fields stay in the record; the engine prefers `stick`. Changing Color on a stick character also changes its top colour.
    - Script tab: Face select per beat (`FACES`, "face: auto"), actions nod/salute/clap/cross_arms; `face` saved, sent to the engine, kept by `fixBeats`, asked for in the script writer and punch-up. Brief: house look + faces. `new_cast` and chat `add_character` make stick characters.
    - Tested with `app\_test.html` (copy deleted): converting Max/Juno/Ray, labels, castList text, Script tab face/action saved (`salute` + `smug`), no JS errors. Engine sheets of the converted Max/Juno/Ray built fine (3 s each).
    - `engine\figure.py` `shell()`: outside verts next to the kept part are moved onto the cut line (bisection), so hair and hat edges are smooth (they were stepped, following the sphere grid). Old designed characters checked: no change except smoother edges.
    - Not done: Yasser presses the button himself after the app is published (his live cast is not changed by Claude). Old designed beard is still a big square (old look, left as is).
- **F2 Worlds done in code 2026-12-14, NOT published** (`cee4a39`, Brism session). Picture: `docs\v3-f2-worlds.jpg`.
  - New `engine\world.py`: 9 sets built in code, no downloads: living, kitchen, office, street, park (rebuilt) + **station, beach, factory, farm** (new). Textured materials (`tex()`: noise / brick / checker in object space, `vertical=True` for walls), room shell (floor, back wall, skirting, side walls), far hills / skyline / clouds that the mist haze fades.
  - Prop kit `PROPS` (52 names, e.g. sofa, desk, monitor, tree, palm, car, bus_stop, crate, barrel, fence, haystack, train, conveyor, barn, shop, house). Job field `props` [{name, x, y, rot, scale, color}] (max 12 in the engine, 6 in the app). Unknown names are skipped.
  - `blender_scene.build_set` uses `world.build` (old sets behind `old_sets`). Moods: station morning, beach day, factory indoor_cool, farm golden. Wide shot: distance 5.0 + 0.62 × span, camera 1.75 × head height, target 1.3 × (cast in the lower half, world above; also fixes the 4th cast member being cut off).
  - App: `SETS` has 9 sets; `PROPS` + `fixProps()`; brief and script writer know sets and props (`e.props`); Cast & set tab: props list with ✕ and "+ Add prop" (left / middle / right); props go to the render job.
  - Checks: wide still of all 9 sets (about 6 s each), medium shots, street at night (windows glow), 18.2 s stick clip in the street with props: preview 111 s (old park set 98 s). Browser test of the app part (set picker, add/remove props, brief), no JS errors.
  - Fixed after looking: `window` and `cloud` were missing from `PROPS`; house and barn roofs were flipped; brick walls were vertical stripes (needed the wall mapping); wood floor and dirt too orange; palm leaves were a flat star (now droop from the crown).
  - CC0 model packs (Kenney, Quaternius, Poly Haven) NOT downloaded: Yasser was away and wants each pack's name and size first. The code-built sets may be enough; ask him after he sees the picture.
  - Open: a sketch can't change set mid-way; no living things in the world yet (smoke, trees moving: F4); props are placed only behind the cast.
- **Published + pushed 2026-12-14 (Yasser: "publish, push and continue F4")**: build `b1797240000`, artifact version `1797257133-0573` (F3 stickman app + F2 worlds in the app).
- **F4 — Camera and motion: started 2026-12-14** (Yasser: "continue F4"). Steps:
  1. New camera moves in `blender_scene.py`: `push` (push-in), `pull` (pull-back), `orbit` (arc around the speaker), `high` (looking down), `two` (two-shot: speaker + listener), `face` (extreme close-up). Paths are sampled every 2 frames with ease-in-out, so moves start and stop softly and orbits are real arcs. Cuts stay hard.
  2. Smarter `auto` shot list: hook = push-in; walk_in = wide; surprised/scared = push-in/face; angry = low; sad/tired = high; replies = over or two; never the same shot twice in a row; lines longer than ~3.5 s get a cut half way to a second angle.
  3. Hand-held shake: small noise on the camera all the time, stronger on surprised/angry/scared beats. Job field `shake` (0 off, 1 normal, 2 strong).
  4. Living world (`world.py` `animate()`): trees, palms and bushes sway, clouds drift, sea and foam move, smoke from factory pipes and the train, dust puffs at feet when walking and when landing a jump.
  5. `sketch.py` doc lines, app `CAMS` + script writer prompt, `docs\engine.md`.
  6. Check: still of every shot kind, a clip with all moves (look at frames), render time before/after; then commit. Publishing waits for Yasser.
  - **Steps 1-6 done in code 2026-12-14, NOT published, not pushed.** Picture: `docs\v3-f4-camera.jpg`; preview video with sound: `jobs\_f4\f4_preview.mp4` (the 18.2 s stick clip, all cameras on auto).
    - `blender_scene.py`: `shot_path` (11 shots), `key_shot` (eased, sampled every 2 frames), `auto_shot` + `SPLIT` (cut half way through auto lines > 3.6 s), `shake()` (noise modifiers), `dust()` (walk steps, jump landing). `FSTOP` has the new shots.
    - `world.py` `animate()`: sway, clouds, foam/wet sand, sea texture, smoke/steam puffs (Cycles modifier). Scene field `living` (default on).
    - `sketch.py`: job field `shake` (0-2, default 1) passed to the scene. App: `CAMS` has the 6 new shots; script writer told that auto is best.
    - Fixed after looking: facepalm + tired face picked the high shot and the helmet hid the face (action now wins over face; high shot less steep); dance right after a wide shot lost its wide framing (now wide or medium).
    - Render time: park clip preview 104 s (was 98 s before F4). Stills of factory (steam), farm, beach: no errors.
    - Open: walk dust is small and hard to see; wide shots still have a big empty foreground (from F2; captions sit there); camera shake only checked by numbers in the code, not watched in motion by me (frames look steady, no jumps). No house chimney smoke yet.
- **F5 — Captions and hook: started 2026-12-15** (Yasser: "كمل" after F4). Steps:
  1. `engine\sketch.py` `write_ass`: word-by-word captions: groups of 1-3 words (break on punctuation), one event per spoken word so the word being said is yellow and pops (scale 118% → 100% in 90 ms), the rest white with a thick dark outline; sits at about 66% of the height, wider right margin (side buttons).
  2. Key word: the beat field `key` (a word of the line) is drawn in the speaker's accent colour every time it shows; if empty, the engine picks the longest word that is not a filler word. `*word*` in the line also marks it (stars are not spoken).
  3. Hook title: job field `hook_title` (max ~6 words), big white text on a red box near the top for the first 2.2 s, pop in, fade out. Empty = no title.
  4. Safe zones: nothing in the top 12% (app bars) or right 15% (buttons) or bottom 22% (caption + handle of the apps). The @handle tag moves into the safe area.
  5. App: Idea tab field "Top title (first 2 s)", Claude's sharpen/brief fills it; Script tab: key word per beat (optional); both sent in the render job.
  6. Check: render captions over a still/short clip and look at frames (word pop, key colour, title), then commit.
  - **Steps 1-6 done in code 2026-12-15 (`7638835`), NOT published, not pushed.** Full preview through `sketch.py` with a title and a `*starred*` word: `jobs\_f5\full\f5_full.mp4` (18.2 s, stars not shown or spoken). Test video: `jobs\_f5\f5_test.mp4` (F4 clip frames + new captions), frames `jobs\_f5\contact.jpg`, `contact2.jpg`.
    - `sketch.py`: `write_ass(path, beats, handle, hook_title, colors)`, helpers `word_groups`, `key_index`, `bright`, `ass_col`, `wrap_title`, `FILLER`. Caption style Arial Black 102, outline 9, bottom margin 590, L 90 / R 160. Hook style = BorderStyle 3 (opaque red box) at 380 px from the top; @handle tag stays at 290.
    - Key word only auto-picked on lines of 4+ words (on short lines the yellow active word is enough). Cast without a colour (stick characters have none in the job) get a palette by cast order.
    - TTS strips `*` (engine `tts` and app `playVoice`).
    - App: Idea tab "Top title (first 2 s on screen, max 6 words)" = `e.hookTitle`; sharpen idea and the script writer fill it (script writer only if empty); brief tells Claude about `*key*` words and the hook title; render job sends `hook_title`. No separate key field in the beat row (row already full): stars in the line do it.
    - Decided: captions not in the exact middle (they would cover faces in close shots); at ~66% height they cross the body, not the face.
    - Failed first: `groups[-2] += groups.pop()` (Python reads the index before the pop → IndexError); a comma always breaking the group gave one-word flashes ("MORNING," / "SIR!").
    - Browser test (`app\_test.html`, deleted): Idea field saves, Script tab opens, no JS errors (only the blocked font).
- **Published + pushed 2026-12-15 (Yasser: "publish, push and continue F6")**: build `b1797250000`, artifact version `1797300447-0859` (F4 camera + F5 captions/hook title in the app).
- **F6 — Grey draft + app controls: started 2026-12-15** (Yasser: "publish, push and continue F6"). Steps:
  1. Engine: job `quality: "draft"`: Workbench render (grey tones from each material's colour, cavity + outline, no compositor), half size, only the first whole beats up to ~6-10 s; sound and captions cut to the same length; small "DRAFT" tag. Goal: under ~1 min instead of minutes.
  2. App Render tab: "Grey draft (first seconds)" button before the preview; "Play draft".
  3. App Cast & set tab: light mood (auto + 9 moods), camera shake (off / normal / strong), per-sketch costume (headwear + top for each stick cast member, this sketch only); all sent in the render job.
  4. Claude's brief and script writer know moods, shake and costumes (JSON fields `mood`, `costumes`).
  5. Docs: `sketch.py` doc lines, `docs\engine.md`.
  6. Check: draft of the test clip (time + frames), browser test of the app (`_test.html`, then delete), commit. Publish waits for Yasser.
  - **Steps 1-6 done in code 2026-12-15, NOT published, not pushed.** Engine `d64369b`, app + docs in the next commit. Draft video: `jobs\_f6\draft.mp4`, frames `jobs\_f6\contact.jpg`.
    - Engine: `quality: "draft"` → `draft_setup()` (Workbench, studio light, cavity, shadows, exposure 0.7, grey sky) + `draft_greys()` (each material → grey of the same lightness; `ol` outline shells off). `sketch.py`: `DRAFT_MIN` 6 s / `DRAFT_MAX` 10 s, scene `frame_end`, ffmpeg `-t`, "GREY DRAFT" tag (`write_ass(..., corner=)`). Park clip: 6.9 s of draft in 38-51 s total (the full preview was 104 s for 18.2 s).
    - App: Animate tab "Grey draft (first seconds)" + "Play draft" (`e.render.draft`); Cast & set: Light mood (`e.mood`, `MOODS`), Camera shake (`e.shake`, `SHAKES`), "Costumes in this sketch" (`e.costumes`, `fixCostumes`, `dressed()`: headwear, top, top colour, only in the render job; "Own look" clears). Script writer returns `mood` + `costumes`; brief explains them; chat `update_sketch` takes hookTitle/mood/shake/costumes; `render_sketch` takes `draft`.
    - Failed first: (1) Workbench ignores the material's backface culling, so the inverted-hull outline shells covered everything (characters and trees came out black); turning on the viewport culling hid the face patches (eyes) instead, so the `ol` modifiers are switched off. (2) Studio light made the off-white head mid-grey: exposure 0.7 + lum^0.6 greys. (3) The brief used `SK` before it was defined (TDZ error, whole app did not start): caught in the browser test, the brief text now names no list.
    - Browser test: mood/shake/costume controls save, the job gets the costume and the cast record does not change, "Own look" clears, no JS errors. Draft button only shows in the installed app (not tested there).
    - Open: costumes only for stickman cast members (old looks are skipped); mood is per sketch, not per beat.
- **Black Crown added 2026-12-15** (Yasser pasted his "BLACK CROWN, ruthless viral content strategist" instructions: "add this to the instructions then publish and push"). Full text in `docs\black-crown.md`; `CLAUDE.md` section "Strategy mode"; app: `BLACK_CROWN` const added to the end of `BRIEF` (every Claude call in the app, ~9 KB more per call). Decided: the project's hard rules win on conflict (no posting, Yasser approves, no real people/brands, never promise income or views).
- **Published + pushed 2026-12-15**: build `b1797260000`, artifact version `1797301240-1286` (F6 grey draft + mood/shake/costumes + Black Crown brief). Draft button not yet tried inside the installed app.
- **Published + pushed 2026-12-15 (Yasser: "yes publish, push and start the audit")**: build `b1797270000`, artifact version `1797305392-de94` (F7 story format). Story flow not yet tried inside the installed app.
- **Board title fix 2026-12-15** (`33d7ae4`, Yasser sent a screenshot: "fix this shit"): sketch 3's title was a whole pasted prompt (markdown, many lines), so its card filled the Script column. Now `cleanTitle`/`fixTitle`: a title over 60 characters, with line breaks or starting with `#` becomes its first line without markdown and without a "PROJECT:" prefix (cut at 60 with …), and the full text goes to Notes. Runs on new sketches, the typed title, chat `update_sketch`, and once on every saved sketch when it loads (sketch 3 heals itself after the publish). Cards show at most 3 lines, the workbench title 2. Browser test OK.
- **Stickman for every character 2026-12-15** (Yasser, screenshot of Cast & set: "why did it return to the old character design"): checked the artifact db: only Otis had a `stick` spec. Max, Juno, Ray (bean) and Bibi, Dex (designed) had never been switched (the "Stickman versions for the old looks" button on the Cast page was never tapped), and Cast & set "+ New character" still made a bean ("New", made today). Fix: `newChar` makes a stickman; `stickAll()` gives every character without `stick` its `toStick` version once when the cast loads (db and offline; the old spec stays in the record, old portraits go stale and the drawn stickman shows until "new portrait"). Browser test OK.
- **Published + pushed 2026-12-15 (Yasser: "yes publish and push")**: build `b1797280000`, artifact version `1797306203-410b` (Black Crown audit + board title fix + stickman for every character). To check in the installed app: sketch 3 card short, cast all stickman, a real audit score.
- **Sketch 3 posted by Yasser 2026-12-15** (after b1797350000; he said "خلاص تم النشر سكيتش 3"). Numbers due: 24 h check-in 2026-12-16, 7 d check-in 2026-12-22 (type them in Numbers).
- **Next (order agreed 2026-12-15):** story props/effects so the world shows the story → experiment lab (test and kill formats by real numbers) once 5-10 reels are posted. Grey draft still to be tried in the installed app.

### Script quality: lines that follow each other (Black Crown method) — DONE in code 2026-12-15 (Yasser: "approved"), NOT published
Asked 2026-12-15: "the reel doesn't make any sense, every line has nothing to do with the next line; improve the script writing quality using the black crown method".

Diagnosis (sketch 3 "The last message", read from the artifact db):
- Yasser's horror brief was pasted into the title (now in Notes); premise and twist were empty. The script writer only sends title/premise/twist/hook/notes and always writes a comedy sketch with the house cast, so it bent a horror story into a landlord gag.
- The result breaks the chain: Max "don't open the door" → Juno answers about bills (side joke, no reaction) → "who has a spare key?" → Ray "Nobody needed to open it. I'm the landlord" (answers nothing) → "why text me from MY number?" → "Rent's late" (the twist is not set up anywhere).
- The writer goes from idea straight to final beats in one call, and the same call also picks action, camera, face, props, mood, costumes and 4 captions: the logic gets the least attention. There is no step that plans the cause-and-effect chain first.
- Black Crown part 4 pushes "unpredictable structures", "pattern interruptions", "surreal": without a counter-rule Claude reads that as random jumps. Black Crown part 5 itself asks for progression and a payoff that pays off what was set up.
- The audit scores hook/retention/payoff/share but never checks if line N follows from line N-1.

Plan (`app\index.html`; each step: change, browser test on `_test.html`, commit; publish only after Yasser says yes):
1. **Story source:** the writer reads the premise, twist, hook and Notes (a pasted brief counts as the story); if premise is empty and Notes hold a story, it follows the Notes. Genre is free (horror, thriller, comedy), not always a gag. `cleanTitle` also cuts at an inline "#" heading.
2. **Spine first (new step, Black Crown part 5):** Claude writes a spine before any line: logline (one sentence), the question that opens in second 1, the chain of 5-8 beats where each one is "BUT" or "THEREFORE" of the one before (never "and then"), what the payoff answers, and the setup line that plants it. Shown in the Script tab, editable; Magic uses it without stopping.
3. **Lines from the spine:** the writer turns the spine into lines with rules: every line reacts to or answers the line before; one thread only (side jokes only if they push the thread); a viewer who reads only the captions understands the story; surprise comes from escalation inside the logic, never from a random jump; the twist must be planted earlier. Action, camera and face stay in the same call but come after the line.
4. **Cold-read check + one auto-fix:** after writing, a second Claude call reads only the lines (no premise) and says what happens in two sentences and which links are broken (line N does not follow line N-1). If anything is broken, the writer rewrites only those lines once. The audit gets a 5th score: LOGIC (0-10) with the broken links listed; low logic counts as a low audit.
5. **Brief rule:** add to the Claude brief: "unpredictable is not random: escalate inside one logic". Black Crown text itself stays as Yasser wrote it.
6. **Check:** browser test with a fake Claude; then Yasser rewrites sketch 3 in the installed app (real Claude) and we compare old vs new script. Docs + commit.
Cost: about 2-3 Claude calls per script instead of 1.
- **Steps 1-6 done in code 2026-12-15.** `writeSpine`, `coldFix`, `spineHtml`, `linesOnly`, `logicNote` in `app\index.html`; brief "Story logic" rule; audit LOGIC (5 scores, /50, broken links); `cleanTitle` cuts at an inline `#` heading (sketch 3 title becomes "THE LAST MESSAGE"). Docs in `docs\app.md`.
  - Browser test with a fake Claude (`_test.html`, deleted): spine → lines (prompt carries the spine and the logic rule) → cold read (lines only, no premise) → fix rewrote only beat 2 → audit 29/50 with Logic and broken links; Script tab shows the Spine card (cold read badge) and "Re-plan the spine". No JS errors.
  - **Published + pushed 2026-12-15 (Yasser: "yes publish and push")**: build `b1797310000`, artifact version `1797349028-8f51`.
  - Not tested: real Claude in the installed app. Test: open sketch 3, Re-plan the spine (its story is in Notes), Rewrite script, read the lines; compare with the old script in this plan's diagnosis.

### Full debug of the factory (app + engine) — OK'd 2026-12-15 (Yasser: "ابدأ الـ debug"), CLOSED 2026-12-17 (list finished; new problems → Blockers log) (asked 2026-12-15: "عايزك ت ديباج البرنامج بتاع المصنع كله")
Goal: find every bug in `app\index.html` and `engine\`, rank them, fix the ones Yasser picks. Finding = no code changes; fixing starts only after his OK on the bug list.
Steps:
1. **Static checks:** `python -m py_compile` on every `engine\*.py` + a name check (unused/undefined names); the app script parsed in the browser pane; look for leftovers (dead functions, old fields, `TODO`).
2. **Engine smoke tests** (outputs looked at, not just exit codes): `design.py` sheet, `sketch.py` draft + preview (sketch and story, with music, fx, cards), still frame, `music.py` samples, `research.py`, `trends.py` (network drop: no retry today, 2026-12-15 `getaddrinfo` stop).
3. **App, every page** in a `_test.html` copy (offline mode): Today, Board, Inbox, Magic, Trends, Ideas, Numbers, Cast, Video library, Business, chat; every button that works without Claude or the laptop; console errors; desktop and phone width.
4. **App flows with a fake Claude** (stub `ask`): idea → spine → script → cold read → audit; story research → brief → outline → script; Magic autopilot; check what is saved and what reaches the render job (cast, music, fx, cards, mood, costumes).
5. **Known open bugs from this plan:** `brows()` angry/sad swapped for old characters; Hook lab not used by Magic autopilot; old reels count as posted at 12:00; wide shot cuts off a 4th cast member; Script row is cramped at ~800 px width.
6. **Installed-app only** (runPy, Blender from the app, portraits, Hear voice, post buttons, self-update): a short checklist for Yasser, since they can't be tested here.
7. **Report:** bug list by severity (breaks / wrong / ugly) with where and how to reproduce → Yasser picks → fix, test, commit each; ask before publish + push.
Broad code reading goes to a subagent that brings back only findings (CLAUDE.md rule).

**Results 2026-12-15 (steps 1-7 done, no code changed; WAITING for Yasser to pick what to fix):**
- Step 1: every `engine\*.py` compiles; name check clean (bind() globals are fine). Only `render.py:22` unused `ImageFilter`. App script parses and loads, no console errors.
- Step 2: all engine scripts pass (design 11 s, still 33 s, sketch/story drafts 46-49 s, voice, research 3 sources, trends 80 shorts, usage). Outputs looked at (test files in the session scratchpad `eng\`).
- Steps 3-4: all 13 tabs open with 0 errors (empty and with data); new sketch + every Script Claude button with bad replies ({}, null, string, rate limit): no crashes.
- Bug list (B = breaks/wrong for the reel, W = wrong, U = ugly):
  1. B `firstPost` (index.html:888): mixes exact post time with 12:00 of the same day → any reel posted after 12:00 gets t0 = 12:00; 24 h / 7 day check-ins start up to 12 h early.
  2. B Punch up (1060-1062) and Apply notes (1704): the JSON Claude is asked for has no `fx`/`card` (story: `src`/`show`/`check`) → story events, fact cards and sources are dropped. `coldFix` merges correctly.
  3. B Frame 1 empty: Claude can put `walk_in` on beat 1 (sketch 3: frame 1 = Juno + empty couch, speaker enters at 0.5 s). Rule needed: no walk_in on beat 1.
  4. W Magic: Hook lab and Black Crown audit are skipped (`magic()` 1659-1687 → writeScript → enqueue final). Magic also turns story ideas from the bank into comedy sketches (1665/1682 drops `format`).
  5. W Story flood wave covers the whole screen for ~0.5 s on the hook line (`_f8` draft at 1.3-1.8 s).
  6. W Script row: line box 31 px at 826 px width, 18 px at 1000, 223 px at 1280 (`.bt` CSS 155-157; breakpoint 760 too low).
  7. W `brows()` (blender_scene.py:736) angry/sad swapped (math: angry raises the inner end). Only designed/bean chars; stickmen not affected.
  8. W Set list offered to Claude (1704, 1890) has 5 sets; SETS has 9.
  9. W Two renders can run at once (Animate buttons + chat `render_sketch` call `renderLocal` directly, only the queue serialises); the same sketch queued later fails "Already rendering".
  10. W Fake "1" Instagram follower before anything is typed (`acct.followers:1`, 852).
  11. W Version history: `loadSource` (2112) labels new builds with an old hard-coded summary.
  12. W (offline only) Claude usage not saved locally (950); saved queue lost if desktop loads first (1637 + loadLocal 2231); late db answer overwrites local edits (2235).
  13. U Stop button doesn't appear for a render started from the pane until it re-renders (1501/1508); queued drafts show as "preview" (1646); `.chips` CSS defined twice (291/512) restyles prop ✕; chat `create_sketch` jumps the screen to Board; empty Claude answer shows nothing (no "Claude returned nothing" message); character sheet: overall straps break into pieces at the shoulder (design sheet face view).
  14. Dead code: `DESIGN_SPEC` (1111), `assets` (852), `e.feedback` (1547), `CFG.engine` default render.py (1456), `render.py:22` import.
  - Low/unsure: Inbox Approve doesn't check a final file exists (1738); `paneScript` sets cast without saving (1043); `update_sketch` accepts unknown cast ids (2193); final re-render at Post resets approval (1492).
- Step 6 checklist for Yasser (installed app only): Laptop engine connects; Hear voice; portraits load; render a draft + final from the queue; Stop a render; Post buttons open the 3 upload pages and copy the caption; self-update Prepare (don't publish).
**Fixes 2026-12-16 (Yasser: "صلّح 1 و2 و3 و4 و6") — DONE, tested in `_test.html` (deleted); published 2026-12-17 as build `b1797370000` (artifact version `1797458890-f40d`) and pushed (Yasser: "أرفع رقم الـ build وأنشر التطبيق وأعمل push على GitHub"):**
  1. `firstPost`: per platform the exact `postedAt` wins; noon of the date only for a platform with no exact time. Tested: posted 17:30 → t0 17:30 (was 12:00).
  2. Punch up + Apply notes: ask for `fx`/`card` (story: `show`/`src`/`check`) with a "keep them unless your change needs different ones" rule (`EXTRAS_RULE`, `extrasAsk`), and `keepExtras()` carries them over when Claude leaves them out (matched by the same line, or the same place when the beat count is unchanged). Apply notes also asks for `face` now.
  3. walk_in on beat 1: `fixBeats` turns it into talk; rule added to the brief and to writeScript; engine `sketch.py` also turns beat-1 walk_in into talk (old saved sketches). py_compile OK.
  4. Magic: new shared `hookLab(e,outId,auto)` (the Script button uses it too); Magic runs Hook lab (Claude picks `best`, put on beat 1; the 3 hooks stay in the Script tab to switch), then the Black Crown audit; verdict fix/low with a rewrite → applies the rewrite and audits once more; still low or kill → not queued, left in the Script tab with a log line. Bank ideas with `format:'story'` now go to `magicStory(…, idea)` instead of becoming sketches. Tested with a fake Claude: calls spine → script → cold → hook → audit → audit; story idea routed.
  6. Script row: new 761-1279 px layout (who + line + ✕ / action-face-camera-pause / event row). Line box: 487 px at 826 (was 31), 433 at 1000 (was 18), 222 at 1279, 223 at 1280 (unchanged 8-column layout), 552 at 700.
  - Decision: Magic auto-picks a hook only because Magic is autopilot; Yasser still approves every render in Inbox.
  - Note: Python rewrites files with CRLF on Windows: write with newline='' / convert back to LF (happened once here, fixed before commit).
**Fixes 2026-12-17 (Yasser: "صلّح 5 و7 و9") — DONE, tested; published as build `b1797380000` (artifact version `1797461104-0f89`) and pushed (Yasser: "أرفع رقم الـ build وأنشر التطبيق وأعمل push على GitHub و كمل تصليح كل ال bugs"):**
  5. Flood wave (`fx_blender.py`): it now stops at y 3.2 behind the cast (was y -1.2, in front of them) at a smaller size, then sinks while the liquid rises. Rendered `_f8` beats 1-2 at 1.2/1.5/1.8 s: no full-screen wave, the cast stays visible.
  7. `brows()` (`blender_scene.py`): angry/sad rotation signs swapped. Checked on renders of a bean character before and after: angry now has the inner ends down, sad up (before it was the reverse).
  9. One render at a time: `busyId()` + `startRender(e,q)`; Animate buttons (draft/preview/final) and chat `render_sketch` call `startRender`, which renders now if the laptop is free and the queue is empty, otherwise adds to the queue (no double entries). `renderLocal` refuses to start while another render runs (a still says "The laptop is rendering sketch N"). `runQueue` waits for a running manual render. Queue log and labels now say grey draft / preview instead of "ready in the Inbox". Tested with a stubbed desktop in `_test.html` (deleted).
**Fix ALL remaining bugs — OK'd 2026-12-17 ("كمل تصليح كل ال bugs") — DONE, tested; published as build `b1797390000` (artifact version `1797461848-01ef`) and pushed (Yasser: "أرفع رقم الـ build وأنشر التطبيق وأعمل push على GitHub"):**
  - [x] 8 set lists for Claude (Apply notes, trend ideas) built from SETS (9 sets).
  - [x] 10 no fake follower: default `followers:1` removed; an old saved 1 with no typed numbers (`acct.fol`) counts as nothing.
  - [x] 11 version history: a build copied from disk is labelled "Published from Claude Code on the laptop…" (`fromDisk:true`), not an old summary.
  - [x] 12 offline: Claude usage saved locally (`useDays` in saveLocal/loadLocal); `loadLocal` calls `restoreQueue` (queue no longer lost when desktop loads first); `goOffline()` + `pushOffline()`: when the database arrives after offline mode started, only what was changed after the offline copy loaded is written to it first (compared with `offSnap.upd`, so the stamped default cast never overwrites the real one). Tested with a fake db: no edits → 0 writes; new sketch + usage → exactly those 2.
  - [x] 13 Stop button always in the Animate pane, shown/hidden by `paintRender`, kills the current render; chat chip CSS scoped to `#chips`; chat create_sketch stays on screen (toast) and checks the set; empty Claude reply → "Claude returned nothing…"; overall straps are now one clean strip per side over the shoulder (`Stick.band()` in `stick.py`, replaces the cut-out layer). Sheet rendered before/after: before = loose pieces on the shoulder; a denser cut-out mesh was tried first and gave jagged edges (failed approach).
  - [x] 14 dead code: `DESIGN_SPEC`, `e.feedback`, `render.py` ImageFilter import removed; CFG.engine default now `sketch.py` (only its folder is used). `assets` KEPT: removing `use('assets')` could change the app's declared capabilities.
  - [x] Low: Approve (Inbox and workbench) refuses when there's no final or the file is not in Videos (`finalMissing`, laptop only); Script tab saves the default cast it picks; chat update_sketch drops unknown cast ids and unknown sets. Kept: re-rendering the final resets approval (a new video must be approved again).
  - Tested: all pages and all 7 workbench tabs open with no console errors (offline `_test.html`, deleted); engine scripts compile.
Next: Yasser checks in the installed app (Approve file check, Stop button, Magic hook lab + audit, render queue, offline → db). Debug bug list is finished.
### Story FX: the picture shows the story — steps 1-8 DONE 2026-12-15 (Yasser: "ابدأ نفّذ"), published and pushed
Problem: in a story reel the narrator says "a wave of molasses killed 21 people" and the screen shows a man standing in an empty set. Sound and picture tell two stories, and the viewer swipes. Props today are static per sketch (`job.props`, set once); nothing happens on a beat.
Goal: every story beat can call an **event** that happens on screen at that moment, made with keyframes (no physics simulations), so a preview render stays about as fast as now.
Steps (impact first; each step: change, render the molasses story `jobs\_f7b` before/after, look at frames, commit):
1. **Story props** (`engine\world.py`): about 12 big, simple, generic cartoon objects: `tank`, `ship`, `plane`, `tower`, `bridge`, `rocket`, `wave`, `crowd` (5-12 grey extras), `money_pile`, `big_phone`, `newspaper`, `map_board`. No brands, no real places or people.
2. **Beat events** (`beats[].fx`, Blender side in a new `engine\fx_blender.py` called from `blender_scene.py`): `appear` (pop in), `drop` (falls with a bounce), `grow`, `move` (crosses the frame), `burst` (break into pieces + flash), `flood` (water/goo rises with a wave front), `fire` (flickering flames), `smoke` (rising puffs), `explode` (burst + flash + shake), `rain`/`snow`, `crowd_run`. Format: `{"do": "flood", "what": "tank", "x": 0, "color": "#5a3a1a"}`.
3. **Camera follows the event:** a beat with an event gets a shot that frames it (wide or low), with a camera shake on `burst`/`explode`. The cast stays readable.
4. **Big fact cards** (`sketch.py` ASS layer): `beats[].card` = a short number or date ("JAN 15, 1919", "21 DEAD", "$2,000,000") slammed on screen for that beat. Cheap and strong for retention.
5. **Event sounds** (`engine\sketch.py` sfx, made in code): boom, splash/flood rush, crackle, crash, crowd murmur, whoosh, under the music.
6. **Claude uses it** (`app\index.html`): the story writer (and the sketch writer, for big moments) gets the event and prop lists and must give each physical claim an event or a card. The cold-read/audit flags "beat says something happens, screen shows nothing". Script tab: per-beat Event + Card fields.
7. **Small fix:** the white cadet cap reads as a bald head (darker band or a visor).
8. Docs (`docs\engine.md`, `docs\app.md`), commit; ask before publish + push.
Checks: draft and preview render time (budget: at most +25%); a contact sheet of the molasses story where every beat shows its event; no JS errors in the `_test.html` copy.
Not in this plan: real fluid or smoke simulations (too slow on this laptop), maps of real places, the 16:9 long format.
Progress 2026-12-15:
- Done: 12 story props (`world.py`); `engine\fx_blender.py` (12 events, REG so later events act on the same prop, FLOODS); `blender_scene.py` runs events before the camera, an event beat on auto camera gets `fx_blender.shot`, shake spans, `above_liquid()` keeps every shot above a flood; `sketch.py` `clean_fx`, `fx`/`card` per beat, Card style in captions, event sounds (`music.fx_sound`), FX_/PROP_UNKNOWN lines shown as STEP notes; white cap gets a dark band and a darker brim (`stick.py`); app: `FX_DOS`, `STORY_PROPS` (also in the props kit), `fixFx`, `FX_ASK` + `FX_RULE` in both script writers, audit sees events/cards and flags "words say X happens, screen shows nothing", second line per script row (event, prop, card); docs.
- Test: molasses story `jobs\_f8\job.json` (flood + card on the hook, tank appears, tank bursts, flood stays). Preview `jobs\_f8\f8_preview.mp4`, 277 s render (no slower than before), frames `jobs\_f8\contact2.jpg`. App test copy: fields save, no JS errors, deleted.
- Fixed after the first render: the camera went under the liquid on a low shot (frame all brown) → `above_liquid`; burst chunks too small for a big tank → chunks and spread scale with the prop size + dust; the wave slid sideways behind the cast like a wall → it now rushes at the camera and grows, then the liquid rises.
- Failed: multi-string PowerShell `.Replace` arrays again broke strings → use the Edit tool for code edits (rule).
- Open: event sounds not checked by ear; a flood with "stay" lasts to the end even when the story jumps in time (the script writer decides); real Claude scripts with events not tried yet (installed app).
- **Published + pushed 2026-12-15 (Yasser: "انشر وارفع")**: build `b1797360000`, artifact version `1797353642-ec1f`. Next agreed: experiment lab once 5-10 reels are posted; sketch 3 numbers due 2026-12-16 (24 h) and 2026-12-22 (7 d).
### Music that isn't boring — steps 1-4 DONE in code 2026-12-15 (Yasser OK'd: "yes go ahead"), approved and published
Diagnosis: `music_bed()` in `engine\sketch.py` is one fixed loop: the same C G Am F arpeggio at 112 bpm, no drums, at 6% volume, in **every** reel. It never changes, never builds, never reacts to the punchline. That is why it's boring.
Path (recommended): a better music generator in code, free and offline, no downloads. A real CC0 music library stays for Studio step 5 (needs Yasser's yes per download).
Steps:
1. `engine\sketch.py`: `music_bed(seconds, style, seed, beats)` with 5 styles: **bouncy** (comedy, 120 bpm), **sneaky** (pizzicato, plotting/suspense), **chill** (lo-fi, swung hats), **tense** (low pulse, rising), **funky** (fast, slap bass). Each: tempo, key, chord progressions, instruments (pluck, bass, pad, lead) and synthesized drums (kick, snare, hats).
2. Variation: the seed (from the title) picks the key, the progression and the melody, so no two reels sound the same; 4-bar sections A/B with a drum fill before each change.
3. Follow the story: music ducks under the lines, drops out right before the punchline (1 beat of silence), then a stinger hit on the punchline; short tail at the end so the reel loops.
4. Job field `"music": "auto|bouncy|sneaky|chill|tense|funky|off"`; auto = Claude picks it with the script (`e.music`), else from the light mood. App (`app\index.html`): a Music select next to Light mood + the job carries it. Docs: `docs\engine.md`, `docs\app.md`.
5. Test: render 5 audio-only samples (one per style, 15 s) to `jobs\_music_test\` → Yasser listens and kills/keeps styles; then one full preview render of a sketch.
6. Commit after each step; ask before publishing/pushing.
Progress 2026-12-15:
- Done: `engine\music.py` (5 styles, seed variation, A A B sections, fills/risers/crash, duck, punchline drop + stinger, `pick()` for auto); `sketch.py` uses it (old `tone`/`music_bed` removed, prints "Music: <style>"); app Music select + Claude picks `music` in both script writers + `update_sketch` + job field; docs.
- Level: first try -15 dB under the voices measured about 21 dB under in the mix: too far back, raised to `LEVEL_DB = -13`.
- Tested: samples render in about 1 s for all 5. Spectrograms show the sections, drop and stinger. Sketch 3's real voices mixed with each style; app test copy: Music select shows, saves `e.music`, no JS errors.
- Can't be checked by Claude: how it actually sounds. **Yasser listens**: `jobs\_music_test\sketch3_<style>.mp4` (old sketch 3 video + new music) and `music_<style>.wav` (music only, 16 s).
- Failed approaches: patching `subprocess.Popen` globally to stop before Blender broke `asyncio` import (kokoro) → subclass that stops only Blender. Multi-string PowerShell `.Replace` with `+` joins inside `@(...)` broke 2 app edits → reverted, redone with the Edit tool.
- **Yasser approved all 5 styles as they are (2026-12-15: "تمام اعتمد").** **Published + pushed 2026-12-15 (Yasser: "اعمل كدا")**: build `b1797350000`, artifact version `1797351861-1dde`.
### Black Crown audit — DONE in code 2026-12-15, NOT published (Yasser: "yes publish, push and start the audit", 2026-12-15; scope as described to him)
Goal: before a render, Claude scores the script on Black Crown part 5 (HOOK, RETENTION, PAYOFF, SHAREABILITY, 0-10 each), names the weakest beat and gives one rewrite; the app warns before a render when the score is low.
Steps (`app\index.html` only):
1. `runAudit(e)`: Claude call (BRIEF already holds Black Crown) → `e.audit` {key (hash of the script), scores, total /40, verdict ship|fix|kill, weakest {beat, why}, fix {beat, who, say}, notes}. Story reels: also flag lines that promise more than the facts.
2. Script tab: "Black Crown audit" button + result card (score bars, verdict, weakest beat, "Use this fix", notes); "script changed: run again" when the script changed after the audit.
3. Animate tab: banner when there is no audit, it is out of date, or it is low (under 24/40 or "kill"); preview and final buttons need a second tap when the current audit is low. Grey draft is never blocked.
4. Check: browser test on `_test.html` (then delete), docs (`docs\app.md`), commit. Publish waits for Yasser.
Not in scope: auto-audit in Magic (costs a Claude call per reel; ask Yasser later).
- **Steps 1-4 done 2026-12-15.** Functions `runAudit`, `auditHtml`, `auditBanner`, `auditGuard`, `scriptKey` (`app\index.html`), docs in `docs\app.md`. Browser test with a fake Claude answer (`_test.html`, deleted): card with 4 score bars, verdict, weakest beat, "Use this fix" rewrites the beat and marks the audit out of date, Animate banner (low / out of date), final button needs a second tap at 18/40, the prompt carries the Black Crown brief. No JS errors.
- Not tested: a real Claude audit inside the installed app (how harsh the scores really are).

### F7 — Story format: REMOVED from the plan 2026-12-17 (code stays in the app, not used or improved)
Goal: next to the comedy sketches, a narrated 30-60 s "Why did…?" true-story reel: research with real sources → fact brief (gate) → outline (gate) → narrator script → the same render pipeline.

Found while planning (2026-12-15):
- The app's Claude (`sample`) has a web search option, but it **does not work on a page with `full-access`** (our manifest has it, the desktop engine needs it). So research cannot use Claude's web search inside the app.
- Instead: a new engine script fetches real sources (Wikipedia's free API + links Yasser pastes), and Claude writes only from that text. Only the topic is sent to Wikipedia, nothing private.
- The engine has no narrator yet: every beat needs a cast member who is on screen.

Steps (each: change, test, look at the output, commit; publish only after Yasser says yes):
1. **Engine narrator** (`engine\sketch.py`, `engine\blender_scene.py`): job field `narrator` {voice, speed}; beat `who: "narrator"` = voice-over, not a cast member; optional `show` = cast id that acts on screen while the narrator talks (action/face go to it), else a wide shot of the set with a slow move; narrator captions white. Check: 20 s test story preview, look at frames.
2. **Research script** (new `engine\research.py`): topic + optional links → Wikipedia search, top 3 article extracts + text of the pasted links (cleaned, capped) → `sources.json` (id, title, url, text). Check on 2 topics.
3. **App, story sketch** (`app\index.html`): sketch `format: "sketch" | "story"`; "New story" button; story Idea tab: topic, angle ("Why did…?"), links box, "Research" → sources list (title + link) → Claude writes a **fact brief** (each fact with its source number, hook, payoff); **gate "Brief OK"**.
4. **Outline gate:** Claude writes a 5-7 part outline (hook in the first 2 s, setup, turn, payoff, loop line); Yasser edits it; **gate "Outline OK"**.
5. **Story script writer:** 90-150 words, mostly narrator beats + a few short character lines, `show`/action/cam per beat, every claim tied to a source number; a claim not in the sources is flagged in red. YouTube description gets a "Sources" list.
6. **Narrator voice** in Cast & set (Kokoro voice + speed, "Hear voice"); Claude's brief + Black Crown know the story format and its gates; Magic gets a "Story" option that stops at the brief gate.
7. **Check:** full story preview reel (time, frames), browser test (`_test.html`, then delete), docs (`docs\engine.md`, `docs\app.md`), commit. Publish waits for Yasser.

**Decided 2026-12-15 (Yasser approved the proposal):** the hard rule says **no real people or brands in sketches**, but true stories are about real events. Proposal: narration may name **historical** people and events; on screen only generic stickman roles ("a soldier", "an engineer"), never a look-alike; no living people and no brands as the subject.
- **Steps 1-7 done in code 2026-12-15, NOT published, not pushed.** Commits `0d5efd6` (engine narrator + drift/rise shots + plan), research.py commit, `e264db7` (app + docs).
  - Engine: `who: "narrator"` beats = voice-over (`job.narrator`, default `am_onyx` 1.05), `show` = who acts on screen (no lip-sync), empty = camera over the set (`rise` on beat 1, then `drift`/`wide`). Narrator key words amber. Story warn at 65 s.
  - `engine\research.py`: Wikipedia (3 articles, 7000 chars) + up to 5 pasted links (6000 chars). Tested: "railway time zones 1883" (3 sources), "Great Molasses Flood" + a history.com link (4 sources).
  - App: "+ New story", "Make 5 story ideas", Magic "Format: True stories" (stops after the fact brief). Idea tab gates: Research → fact brief (score /10, remove weak facts) → Brief OK → outline (editable) → Outline OK; the sketch cannot leave Idea before both. Story script writer: narrator beats + 1-3 reenacted lines, `src` per beat, red "not in the sources" badge, Sources list in the YouTube description. Cast & set: narrator voice + speed + Hear.
  - Decided: Claude's web search is not used (the `sample` web search fails on `full-access` pages); the engine fetches sources and Claude writes only from them.
  - Checks: 14.7 s time-zone story (`jobs\_f7`), 30.6 s molasses-flood story preview (`jobs\_f7b\story_preview.mp4`, 11 beats, ~7 min render); browser test of the story flow on `_test.html` (deleted): gates, brief, outline, narrator rows, narrator voice, comedy sketches unchanged, no JS errors.
  - Failed first: `const srcList` clashed with the app's existing `srcList` state (renamed `storySrcs`); the Windows Python wrote CRLF into `index.html`/docs (whole-file diff), converted back to LF: write files with `newline="\n"` or in binary.
  - Not tested: real Claude calls (brief, outline, story script) and research inside the installed app; chat tool `create_sketch` cannot make stories yet.
  - **Weakest point (strategist view):** the world does not show the story (no tank, no wave): a man standing while the narrator says "a wave killed 21 people". Next for retention: story props/events (big objects, flood/fire/smoke effects, crowds of extras) the script can call per beat. The white cadet cap reads as a bald head.

## DONE: v2 upgrade (debug, fixes, redesign, new features) — Phases A-E done, pushed and published as b1797230000
Asked 2026-12-13: fix what needs fixing, debug the app, add the features we need, redesign (he does not like the look), fix the reels workflow; goal is to grow the account and later sell the method. Never promise income or views.
Decisions from Yasser (2026-12-13): design direction **"Clean studio"** (dark, calm, left sidebar instead of 11 top tabs, a "Today" page, simple cards, red only as the brand colour). App text stays **English**.

### Debug results (2026-12-13)
- App in the browser pane (offline mode): no JS errors; every tab and every workbench tab opens. The only console error is the Google font being blocked in the preview.
- Engine: all 9 scripts compile; `design.py` test sheet rendered in 3.9 s. Latest reel `Yanked_Sketch01_ElevenAlarmsOn.mp4`: 36.2 s, 1080x1920, 30 fps, 2.2 Mbps, audio 24 kHz mono at **-24.8 LUFS** (about 10 dB quieter than normal reels).
- Bugs found by reading the code (app = `app\index.html`, engine = `engine\`):
  1. App: the workbench keeps an old copy of the sketch. If a render finishes while Yasser is typing in that sketch, his next edit saves the old copy and undoes the render (stage and file lost). Fix: every handler works on the live sketch (`eps[id]`).
  2. App: "Render final again" on a sketch at Post or Numbers clears the approval but leaves it at Post, so an unapproved reel shows in "Ready to post". Fix: send it back to Approve.
  3. App: Inbox "Approve → Post" skips the checklist completely. Fix: a short checklist in the Inbox.
  4. App: Claude's brief still says the characters are "bean-shaped", and the script writer (`new_cast`), Cast & set "Design with Claude" and chat `add_character` still make old bean characters. Fix: brief describes designed characters; all three go through the design spec (`normDesign`).
  5. App: beat `pause` is never sent to the engine (no way to hold before a punchline); the still frame index can land past the end; a broken `config.json` is ignored silently (videos would go to C:\Users\user1\Videos). Fix all three; show a warning for the config.
  6. Engine: blinks fight the laugh/surprised eye keys; listener head turns drift across the whole previous line; same speaker + same shot twice makes the camera jump back; `hash(title)` changes every run (use `zlib.crc32`); ffmpeg errors lose the real message; a beat with no line counts its pause twice; blended voice names break "Hear voice"; `usage.py` prints no RESULT on a crash.
- Reel quality (engine `sketch.py`, `blender_scene.py`):
  1. Loudness: add `loudnorm=I=-14:TP=-1.5`, output 48 kHz stereo.
  2. Ending: about 1.3 s of dead air after the punchline and the music is hard-cut. Cut to a 0.3-0.5 s tail with a short fade so the reel loops.
  3. Captions reach under the TikTok/Reels side buttons (margins 70): use about 160. The @handle at the top sits under the app header: move it down or remove it.
  4. First beat defaults to a wide shot (weak on a phone): default to medium/close. Warn when a reel is over 45 s.

### Plan (each phase: edit, test in the browser pane with `_test.html`, ask Yasser before publishing, commit)
**Phase A — App bug fixes** (bugs 1-5 above). Files: `app\index.html`.
**Phase B — Engine fixes + reel quality** (bug 6, reel quality 1-4). Files: `engine\sketch.py`, `engine\blender_scene.py`, `engine\voice.py`, `engine\usage.py`. Check by rendering a preview of an existing sketch and measuring loudness/length.
**Phase C — Redesign "Clean studio"**. Files: `app\index.html` (CSS + layout only, same features and ids).
  - Left sidebar in groups: Today · Make (Board, Inbox, Magic) · Grow (Trends, Ideas, Numbers) · Studio (Cast, Video library) · Business · System (Claude usage, Roadmap, Updates).
  - Board fits the window without sideways scrolling; workbench opens as its own page with a Back button.
  - Inter for text, calmer headings, more space, one card style, red only for the main action and the brand.
  - Keep the self-update section, approval steps, `yf-build` meta and manifest tag.
**Phase D — Workflow and growth features**. Files: `app\index.html`.
  1. Today page: what to do now (approve, post, numbers due, ideas running low), daily goal of one reel and a streak.
  2. Number check-ins: each save keeps a dated snapshot; show views at 24 h and at 7 days so reels are compared fairly; reminders when a check-in is due.
  3. Followers for all 3 platforms (not only Instagram) with history and a growth chart.
  4. Hook lab: before rendering, Claude writes 3 first lines; Yasser picks one.
  5. Comments → replies and part 2: Yasser pastes top comments; Claude drafts replies (Yasser posts them himself) and part-2 ideas for the idea bank.
  6. Per-platform text: TikTok caption, Instagram caption, YouTube title + description.
**Phase E — Business (to sell the method later)**. Files: `app\index.html`.
  1. Build log: dated milestones with a numbers snapshot and notes (raw material for the course/case study).
  2. Money log: income and costs typed by hand. No income promises anywhere.
  3. Monetization checklist: Yasser types each program's current requirements (checked on the platform's own page); progress bars from his numbers.
  4. Media kit: Claude writes a one-page kit from the real numbers; Yasser sends it himself.
  5. "The method": a living write-up of the workflow and what the numbers taught, kept up to date by Claude, as the base for selling the method.

Order: A → B → C → D → E. Yasser said OK to start (2026-12-13).

### Progress
- **Phase A done in code, NOT published yet** (2026-12-14). In `app\index.html`:
  - Bug 1: the episodes database listener now updates each sketch object in place (`Object.assign` on the existing object), so every screen's reference stays live. Chosen over "fetch the live sketch in every handler" because it fixes all handlers at once.
  - Bug 2: a new final render sends the sketch back to Approve (approval and checklist cleared), unless it is already at Numbers or archived (then only the file changes).
  - Bug 3: Inbox has the 8-item checklist (open when not all ticked); "Approve → Post" asks "Approve anyway" when items are missing, like the Approve station.
  - Bug 4: brief no longer says "bean-shaped"; `castList()` describes each look (`lookShort`); script writer `new_cast` asks for a full `design`; `normCast` sets `color` from the design; Cast & set "Design a character with Claude" opens the studio with the sketch idea and adds the approved character to that sketch (`studio.forEp`, with a "Not for a sketch" button); chat `add_character` needs a `design`.
  - Bug 5: beats have `pause` (Script tab select: none / 0.3 / 0.6 / 1 s, sent to the engine, counted in the length estimate, asked for in the script writer and notes prompts); `cfg()` warns (toast + Video library note) when `config.json` is missing or broken; "Hear voice" wav name is made safe. The still-frame clamp is left for Phase B (engine side).
  - Tested in the browser pane with `app\_test.html` (fake deep-frozen database + fake Claude; copy deleted after): render finishing while typing keeps stage `approve` + file and the edit; pause saves 0.6; Inbox approve needs a second press with unticked items, then saves 8/8 and moves to Post; Cast & set opens the studio with the prompt and the sketch link; a script with `new_cast` makes "Nina" with a designed look and colour from the hoodie; app boots and every tab opens with no errors.
  - Gotcha: the Edit tool turned `﻿` into a real invisible BOM character in the file; replaced it with the escape using PowerShell. Check for this after any edit that mentions BOMs.
  - Published together with Phase B (see below).
- **Phase B done** (2026-12-14). Engine changes:
  - `sketch.py`: `run_ff()` (ffmpeg with `-nostdin`, real error text); loudness `loudnorm=I=-14:TP=-1.5:LRA=11`, 48 kHz stereo; music bed fades over 0.3 s and the mix over 30 ms; lead 0.12 s, no gap after the last line, tail 0.45 s; silent beat no longer counts its pause twice; pause clamped 0-1.5; STEP note when over 45 s; `zlib.crc32` seed; caption margins 160, @handle tag 290 px down; finals render PNG frames (previews/stills JPEG); bt709 conversion + tags (`setparams`, because PNG frames carry sRGB metadata); H.264 high profile; still frame clamped and `still.jpg` checked.
  - `blender_scene.py`: frame format from the scene (`frame_format`); no blinks during laugh/surprised (`busy` ranges); `hold()` keys pupils and body turn 4 frames before each line (evaluates the existing fcurve, handles Blender 5 layered actions); same speaker + same shot continues the camera move; first beat defaults to medium; still frame clamped.
  - `voice.py`: blended voices (`a:0.6,b:0.4`) like `sketch.py`. `usage.py`: `sys.excepthook` prints `RESULT {"error"}`.
  - Checked: all scripts compile; usage.py with a bad arg prints the error RESULT; blended voice wav made; full final render of sketch 01 (job copy in the scratchpad, +0.5 s pause on beat 9): 35.7 s (old 36.2 s), 1080x1920, High profile, 48 kHz stereo, **-15.0 LUFS** (old -24.8), peak -4.5 dBFS; frames look right (hook medium shot, captions inside the margins, handle below the header); bt709 tags confirmed with the `setparams` chain on a test clip; still with frame 99999 writes `still.jpg` in 6 s.
  - Render took 670 s for 1073 frames on this laptop (the app says "about 5 minutes"); not compared with the old engine on the same job, so PNG frames may or may not be the cause. Check next time.
  - Seen in the test frames, not fixed: the default wide shot cuts off the 4th character when a sketch has 4 cast members (`shot_pose` wide distance `3.9 + span*0.55`). Dex's beard renders as a flat brown square.
- **Published 2026-12-14**: build `b1797220000`, artifact version `1797200417-82d8` (Phase A + B; Yasser said "publish the final version"). Capabilities kept (artifact, assets, db, desktop, sample). Not tested inside the installed app yet. Not pushed to GitHub yet (ask first).
- **Phase C done in code, NOT published yet** (2026-12-14). In `app\index.html` (CSS + layout; JS only for the board and the workbench page):
  - Left sidebar (`.side` > `.nav`, same `data-view` ids) in groups: Make (Board, Inbox, Magic) · Grow (Trends, Ideas, Numbers) · Studio (Cast, Video library) · System (Claude usage, Roadmap, Updates). Renamed labels only: Floor → Board, Characters → Cast, Platforms → Numbers (view ids `floor`, `chars`, `plat` unchanged). Under 860 px the sidebar is a top row that scrolls sideways.
  - Slim sticky top bar: followers / posted / views / best, status, Install, "Ask the factory".
  - Board: each station is one column (header with count + its cards), 7 columns with no sideways scroll; a container query wraps them under 1000 px. Conveyor belt and machine look removed (`renderFloor` builds one `.st` per station).
  - Workbench is its own page: `benchMode(on)` hides the board and "Views by reel", shows `#benchSec` with a "← Board" button. Clicking Board in the sidebar, Back, or deleting the open sketch returns to the board.
  - Inter for everything (Anton dropped), smaller calmer headings, radius 12 for every card, red only for the logo and main buttons (`.b.r`); selections, counters, progress bars and ticks use a light grey (`--hi`). Platform colours: Instagram pink `#ff7aa2`, TikTok cyan `#63d8e0`, YouTube white.
  - "Today" and "Business" sidebar entries come with Phases D and E.
  - Tested with `app\_test.html` (hook + 10 sample sketches; copy deleted): at 1366 px each column is 145 px and the page has no sideways scroll; at 400 px no sideways scroll on any section; open card → workbench page, Back → board, sidebar Board closes the workbench; every section opens, no JS errors (only the blocked Google font). localStorage is blocked in the file preview, so sample data was injected through the hook.
  - `docs\app.md` updated with the new sections.
- Yasser (from his phone, relayed by another session, 2026-12-14): "خليه يكمل البروسيس" → went on to Phase D. That is not an OK to publish or push.
- **Phase D done in code, NOT published yet** (2026-12-14). In `app\index.html`:
  1. **Today page** (`today`, now the start page, first in the sidebar, badge = urgent items): daily goal "post one reel" (a day counts when a sketch first went live that day), streak, last 7 days, "Do now" list, latest 5 reels compared at 24 h / 7 days. Helpers `firstPost`, `postDays`, `streak`, `todayTasks`, `renderToday`.
  2. **Check-ins**: every number save (Save button or leaving a field) stores a snapshot in `e.checks` (`snap()`, merged within 30 min). The 24 h check-in is the snapshot closest to 24 h inside 18-48 h after the first post; 7 days inside 6-9 days (`CHECKS`, `checkOf`). Due from 2 h before the target until the window closes (`dueChecks`), shown on Today, the sidebar badge, the Numbers tab line and the Numbers table. Pasting a post link now also saves `postedAt` (exact time); older sketches use noon of the posted date.
  3. **Followers for all 3 platforms**: Numbers page card (Instagram, TikTok, YouTube + Save), `acct.fol`, `acct.folHist` (one entry per day), SVG growth line with the change since the first entry. Top bar shows total followers (the old IG-only input `#fol` is gone; `acct.followers` still = Instagram for the roadmap and Claude's brief).
  4. **Hook lab** (Script tab): Claude writes 3 first lines; "Use this" replaces beat 1 (line and speaker) and `e.hook`. Not wired into Magic (autopilot still writes its own first line).
  5. **Comments → replies and part 2** (Numbers tab): paste comments, Claude drafts replies (Copy reply; Yasser posts them himself) and 2 part-2 ideas ("Save to idea bank", source `comments`).
  6. **Per-platform text**: `caption` (Instagram), `ttCaption`, `ytTitle`, `ytDesc` at Approve and in the Inbox; "Write the text for each platform" and the script writer fill all four; TikTok Post button copies `ttCaption` (falls back to `caption`), YouTube "Copy description" copies `ytDesc` (falls back to `caption`).
  - Tested with `app\_test.html` (hook with a fake Claude, sample sketches posted 50 h / 25 h / 1 h ago; copy deleted): Today shows "Done for today", streak 3, 24 h due for the 25 h sketch; saving its views clears it and shows 777 at 24 h; leaving a field merges into the same snapshot; followers save + an older entry draws 2 lines with +30 / +100; Hook lab replaces beat 1 and marks "In use"; per-platform text fills all 4 fields at Approve and in the Inbox; Post buttons copy TT / IG / YT title / YT description correctly; pasting a link saves `postedAt`; part-2 idea saved with unknown cast ids dropped; every section opens with no JS errors and no sideways scroll.
  - `docs\app.md` updated (Today, Numbers, new fields).
- Yasser (from his phone, relayed, 2026-12-14): "يعمل بوش بعدين يكمل" (push, then continue). The push (`git push origin main`, 5 commits incl. Phase C + D) was **blocked by Claude Code's auto-mode permission check**, so it is NOT pushed. Yasser has to approve it in this session or run `git push origin main` himself. Went on to Phase E.
- **Phase E done in code, NOT published yet** (2026-12-14). In `app\index.html`, new sidebar group "Business" with the Business page (`biz`), saved in one db doc `meta/business` (`biz`, `putBiz()`; offline copy in `saveLocal`):
  1. Build log: date, milestone, notes; each entry keeps a snapshot (`numbersNow()`: followers per platform, total, views, reels posted).
  2. Money log: date, cost/income, amount, currency (USD, EGP, EUR, SAR, AED, GBP; remembers the last one), what for; net / income / costs per currency; last 30 entries.
  3. Monetization checklist: Yasser adds programs and types each requirement and target from the platform's own page (no requirements are built in, they change). Measured by followers per platform or all, views per platform or all, views of reels posted in the last 30 days (an approximation, labelled so), reels posted (all / last 30 days), or "I type the current number". Bars + "n of m met".
  4. Media kit: Claude writes it from `bizFacts()` only (no invented demographics, rates or deals; unknowns as "(add: …)"; no promises). Editable, Copy. Yasser sends it himself.
  5. The method: Claude updates the living write-up from the build log, money log, every reel's numbers (24 h / 7 days, diagnoses) and the playbook; keeps what is still true. Editable, Copy.
  - Deletes are tap-again buttons. Claude buttons hide when Claude is not available.
  - Tested with `app\_test.html` (fake Claude; copy deleted): log entry with snapshot (4,370 followers, 5.8K views); money totals −14.5 USD and −300 EGP; program with 2 requirements shows "1 of 2 met" (4.2K / 10K, manual 120K / 100K ✓); requirement delete needs a second tap; media kit and method prompts contain the real numbers, the money entries and the log; text lands in the boxes, Copy works, an edit is saved as "Edited"; no JS errors, no sideways scroll.
- All phases A-E are done in code.
- **Pushed 2026-12-14**: commits up to `0119378` (plan + Phases A-E) on `yassodiv/yanked-factory` main. Yasser approved from his phone. The laptop session's push was refused by Claude Code's permissions because the approval was relayed by another session, so the phone session pushed instead.
- **Published 2026-12-14**: build `b1797230000`, artifact version `1797209408-1861` (Phases C + D + E; Yasser said yes from his phone). Capabilities kept (artifact, assets, db, desktop, sample), contract 0.2.110. Not tested inside the installed app yet.
- Next: Yasser checks the new look and features in the installed app (close and reopen it). Open items: Hook lab is not used by Magic autopilot; old reels count as posted at 12:00 on their post day; wide shot cuts off a 4th cast member; Dex's beard is a flat square.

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
- ~~Old "bean" characters from Magic's `new_cast`, Cast & set "Design with Claude", chat `add_character`~~: fixed in Phase A (not published yet).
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

---

## Phase 1 (2026-12-20): ideas from the reels study, in the app — DONE in code, tested and fixed on the laptop 2026-12-20, PUBLISHED 2026-12-21 (build `b1797810000`), real Claude answers still to test
Asked by Yasser (via the supervisor session): apply the best ideas from the ~150 reels he studied. Only the gaps were built; the rest already existed (spine, cold read, audit, first lines, beats with cam/look/react/fx, sets/light/music, engine sounds, part 2 ideas). Done from a cloud session: no shell on the laptop, so no browser test, no Claude call, no render. yf-build NOT bumped. Untouched copies: `backups\phase1-2026-12-20\app\index.html` and `backups\phase1-2026-12-20\PLAN.md`.

What changed (all in `app\index.html`; PAINTER block, self-update, approvals, yf-build and manifest untouched):
1. **Story engine in the script prompts.** New `STORY_RULE` (dopamine loop: stakes by line 2, a big question in line 1 inside 3 s, a fake-out: expect A, land on B, the punchline lives on the switch, a clear payoff; illusion of novelty: the least expected angle on a familiar situation). Added to `writeSpine` and `writeScript`. BRIEF, BLACK_CROWN and every old rule are unchanged. The spine now also asks for and stores `Angle`, `Stakes`, `Fake-out` lines.
2. **5 typed first lines with scores.** `hookLab` writes one line of each type (shocking fact, question, contradiction, imagine, cold open), scores each 1-10 on curiosity, clarity, fit, and always marks Claude's pick (`e.hookBest`). Script page: button "5 first lines", each line shows type and scores, "Claude's pick" badge, Yasser taps Use it (the old button) to override. Autopilot still uses Claude's pick. The script itself is not changed until a line is used (same as before).
3. **"In This Town" format** (`TOWN_RULE`): one impossible rule treated as normal, stated in line 1, fast, the twist comes from the rule. Pick it on the start page (Format, under "Let Claude write it") or per reel on the Idea step. Saved as `e.format = 'town'` and on ideas.
4. **A or B ending (series mode)** (`AB_RULE`): the payoff lands, then the last short beat asks viewers to choose A or B (card shows both). Pick it on the start page (Ending) or on the Idea step: `e.ending = 'ab'`. The script and captions prompts then ask for captions that end with the A or B question and a `pinned` comment; the Publish step shows "Comment to pin" with Copy. Cold read, audit, punch up, fix-from-notes and the logic fix are told to keep the last beat and not to treat the open choice as a missing ending.
5. **Part 2 from the winning choice.** On Numbers, "Draft replies and part 2 ideas" on an A or B reel also counts A vs B in the pasted comments (`cmtAi.votes`), shows the result, and the part 2 ideas follow the winner. "Save this idea" keeps the format and puts the Part 1 lines and the winner in the idea's notes, so the spine of Part 2 starts from them.
- Diff: 37 lines changed, 14 lines added (the three rules and two helpers). Checked in the cloud: the main script parses (`node --check`); the page loads in jsdom with the `_test.html`-style hook and the same console errors as before; with a fake Claude: the rules reach the right prompts (and do not appear for a plain reel), spine fields are stored, 5 hooks with scores, best pick and autopilot pick work, panes show the new selects, badge, pin and vote line, part 2 idea gets format, winner and notes.

NOT tested on the laptop — how to test (Claude Code on the laptop):
1. Browser pane: copy `app\index.html` to `app\_test.html`, add `window.__t={get eps(){return eps},get ideas(){return ideas}}` before the closing `}` of the main script, open it, check: start page shows Format and Ending; Idea step shows both selects and changing one clears the spine; Script page button says "5 first lines"; Publish shows "Comment to pin" only when a pinned text exists; Numbers shows the A or B line after comments. No new console errors. Delete `_test.html`.
2. In the installed app (real Claude): make one plain reel and one "In This Town" + A or B reel through the script step. Look at: spine has Angle/Stakes/Fake-out; the town rule is in line 1; the last beat is the A or B question with a card; captions end with A or B; the audit does not punish the open choice; 5 first lines come back with sane scores. Cost: no new Claude calls (same calls, longer prompts).
3. Render the A or B reel once: check the A/B card is readable and the cut does not come too early after the last line.
4. Then ask Yasser before publishing (bump yf-build), and update `docs\app.md` (new fields `format`, `ending`, `pinned`, `hookBest`, `cmtAi.votes`).

Not built (proposals only, need Yasser's yes; note: a "style system" and an "SFX library" were removed from the plan on 2026-12-17):
- Director card per scene: beats already carry cam/look/react/move/also/fx/card, the reel has set/mood/music. Gap is only a one-line "shot note" per beat for Yasser to read; no engine change.
- Style presets: a saved "series" (cast, set, mood, music, hook title style, format, ending) applied with one tap on the Cast step.
- Sound: action sounds, drop/appear sounds, camera whooshes, ducked music and a stinger already exist (`engine\sketch.py`, `engine\music.py`). Gap: a quiet ambience bed per set (office hum, street, park birds).

### Test results on the laptop (2026-12-20)
`_test.html` deleted, yf-build and manifest untouched.
- [x] **1. Browser (stand-in for Claude): pass, with the bugs below.** Format and Ending on the start page and the Idea step, a change clears the spine, "5 first lines" with scores, badge and Use it, autopilot uses the best one, Comment to pin only when there is text, Copy works, A or B line on Numbers, part 2 idea keeps format, winner and lines. No rules leak into a plain reel. 390 px: nothing runs off the screen. No new console errors (only the blocked font).
- [ ] **2. Real Claude answers: NOT done.** The installed app runs the published build, and `claude.exe` started from a session has no sign-in. Needs the new build in the app.
- [x] **3. Render: done, the ending is too quick.** `jobs\test_phase1_ab\final.mp4` (script by Claude Code from hand, job fields as the app writes them, Kokoro voices), 28.7 s. The card is readable and covers no face, but it is on screen for only 1.5 s and the video ends 0.5 s after the last word. The card comes in on the starred word: a star on the second option would leave about 0.85 s.

Bugs found (all FIXED the same day, Yasser OK'd; see below):
1. `numbers`/`part2`: 0 votes shows "follow A" and saves "viewers picked A" in the part 2 idea; a tie also always says A, while the prompt lets Claude choose.
2. `pinned` is left over: after switching the ending back to Punchline and writing a new script, and after "Give me a different idea", Publish still shows the old A or B comment.
3. `hookLab`: if Claude returns an empty line, it is removed but `best` is not moved, so "Claude's pick" (and autopilot) lands on the wrong line.
4. A or B ending: hold the last beat longer (card from the start of the beat, about 1.5 s after the last word).
5. `AB_RULE` says the card is max 4 words, its own example has 5.
- Older, not from Phase 1: the app's length estimate is too long. App vs real: this reel 44 / 28.7 s, Look Busy 52 / 38.3, Free Park 52 / 36.3, One Chair 52 / 39.2. So "Good length" (40-55 s) shows on reels that come out under 40 s.

### Fixes (2026-12-20, Yasser: "اعمل كدا")
- [x] 1. `winOf(votes)`: no winner on a tie or 0 votes; then part 2 idea 1 follows A and idea 2 follows B, and nothing says "viewers picked A".
- [x] 2. `pinned` shows only on an A or B reel, and is cleared by a new script from zero and by "Give me a different idea".
- [x] 3. `hookBest` follows the line Claude picked even when an empty line is dropped; without a usable pick the highest score wins.
- [x] 4. The app sends `ending: "ab"` to the engine: the card comes in with the line and stays (`hold`), the reel ends 1.5 s after the last word. Other reels keep 0.45 s. The ending is part of `renderKey`, so changing it marks the video as old; old plain reels keep their key.
- [x] 5. The A or B card may have 5 words, 24 characters.
- [x] Length estimate: 3.8 words a second + 0.28 s a line (measured on 4 Kokoro reels, within about 2 s). Acted ElevenLabs lines are slower: Best Manager was 47 s.
- Checked: 44 Python tests, 125 v4 tests, typecheck, every fixed case again in the browser. Rendered again: `jobs\test_phase1_ab\final_fixed.mp4`, 29.7 s, card on screen 3.0 s.
- Open, Yasser's decision: the prompts ask for 100-135 words and call it 40-55 s, but with Kokoro that is about 33-43 s. Either ask for about 130-165 words, or keep the shorter reels and change the target.
- **Published 2026-12-21** (Yasser: "publish the new version ... and push engine-v4"): build `b1797810000`, artifact version `1797815786-a74f`, live file checked by sha256 against the local file. The replaced live file was checked first: same as git `10f4c2d`. Roll back if needed: version `1797772920-5563`. `engine-v4` pushed.
- Next: step 2 in the installed app (close and reopen it so it loads the new build): one plain reel and one "In This Town" + A or B reel up to the script. Then the length decision above.

## GPU: draw v4 on the RTX 2050 with Vulkan (asked by Yasser 2026-12-21) — PLAN, waiting for his OK
Goal: the v4 picture is drawn on the NVIDIA RTX 2050 with Vulkan when it is there; DirectX 11 on the RTX if Vulkan does not start; never silently on the Intel UHD or on the CPU.

Measured first (2026-12-21, no code changed):
- Chrome on its own draws on the **Intel** card. The engine already adds `--force_high_performance_gpu` (render.mjs), and with it Chrome draws on the **RTX 2050 with DirectX 11** (ANGLE). Vulkan also works and lands on the RTX (`Vulkan 1.4.341, NVIDIA GeForce RTX 2050`).
- Real 120-frame render, one run each: DirectX 45.2 s, Vulkan 49.5 s. During both, the render's Chrome used the RTX (about 7-10 %) and the Intel card almost not at all (0.5 % with DirectX, 0 with Vulkan). The RTX is mostly idle: the CPU is the slow part (taking each frame as a picture, the scene code, the x264 video encoding).
- Same picture: Vulkan vs DirectX SSIM 0.994, PSNR 42.7 dB (only edge pixels differ).
- A Chrome drawing process from the first test run stayed alive about 6 minutes after the render and kept using the RTX, then closed by itself. To check after real renders.
- The Intel card that shows in Task Manager during a render is the Claude app window and Windows itself, not the render.

Yasser added (2026-12-21): detect the external card at render time; no external card -> the built-in one; with an external card he chooses built-in or external, and for the external card Vulkan or DirectX.
Also measured: Chrome can be sent to either card (`--force_low_power_gpu` = Intel, `--force_high_performance_gpu` = RTX), about 2 s each. Vulkan always lands on the RTX, even when the low-power card is asked for, so Vulkan is offered only for the external card; the built-in card uses DirectX 11.

Steps:
1. **Detect** (`engine\v4\gpu.mjs`): ask Chrome once with the low-power card and once with the high-performance card and read the name of the card each one draws on. Two different cards = an external card is there (built-in = the low-power one). One card = use it. Run at the start of every render, so a card that is switched off or unplugged is noticed. `node gpu.mjs` prints the result for the app.
2. **Choose** (`render.mjs`): setting `gpu: {card: "auto" | "external" | "internal", api: "vulkan" | "directx"}`, default auto + Vulkan (auto = external if there is one). External asked for but not there -> built-in, with a note in the log. Vulkan does not start -> DirectX 11 on the same external card. Every render log says which card and which API drew it (`GPU NVIDIA GeForce RTX 2050, Vulkan`).
3. **Where the choice lives:** `config.json` on the laptop (`"gpu"`), because it belongs to this laptop, not to the reels. `sketch.py` passes it to `render.mjs`, so command-line renders use it too.
4. **App** (`app\index.html`, Reels > Video files, next to the laptop setup card): a "Graphics card" card shows the cards found. With an external card: Built-in / External, and for External: Vulkan / DirectX. With no external card: one line saying the built-in card is used, no choice. Saved to `config.json`. App change, so it needs his yes to publish (bump yf-build).
5. **Benchmark** on the laptop: 3 runs of 240 frames each for external Vulkan, external DirectX and built-in, plus the still frame. Show him the numbers (the built-in card will be slower; the numbers say by how much).
6. Full render of `jobs\test_phase1_ab` with each choice, contact sheet, frame comparison.
7. Check that no headless Chrome is left running after a render; if one is, close it at the end of `render.mjs`.
8. Optional, needs his yes: encode on the RTX's encoder chip (`h264_nvenc`) instead of the CPU (`libx264`) in `sketch.py`, after measuring time, size and quality.
9. Independent review of the change (ultracode workflow), tests (vitest for the choose logic, tsc, Python tests), browser test of the app card with `_test.html`, `docs\engine-v4.md` and `docs\app.md`, PLAN, local commit.
Yasser asked again (2026-12-21): external card always when it is there, built-in only when it is not, as a permanent project rule.
- Already true since commit b86ee08: `render.mjs` adds `--force_high_performance_gpu` to every Chrome it starts, and every engine render (video and still) goes through `render.mjs` (`sketch.py` line ~358). With that flag Windows ranks the cards by power and gives Chrome the strongest one; with only one card it gives that one, so the fallback to the built-in card needs no extra code.
- Gap: nothing checks it. If a Remotion or Chrome update stopped the flag from working, renders would quietly move to Intel. `remotion.config.ts` (Remotion Studio, previews only, not reels) has no way to add Chrome flags.
- Step 0 (small, can be done alone before steps 1-9): the 3D scene prints the card it draws on once (`WEBGL_debug_renderer_info`); `render.mjs` catches it (`onBrowserLog`) and writes `GPU <name>` in every render log; if Windows lists an NVIDIA/AMD card but Intel drew, the render stops with a clear error instead of going on slowly. vitest for the check, one real render to see the log line.
Rejected: setting Windows' GPU choice for chrome.exe (Settings, Graphics): it would also change his normal Chrome.
Files: `engine\v4\gpu.mjs` (new), `engine\v4\render.mjs`, `engine\v4\test\`, `engine\sketch.py`, `app\index.html`, `docs\engine-v4.md`, `docs\app.md`, `PLAN.md`.

## Frame rate choice per reel (asked by Yasser 2026-12-21) — IN PROGRESS (he said go 2026-12-21: slider in the Script stage)
Goal: each reel can be rendered at 24 / 30 / 60 / 120 / 144 fps (Yasser added 30); 30 stays the default so old reels and approved files do not change. Engine v4 only; the old Blender engine stays at 30.
Told him: Instagram, TikTok and Shorts play at most 60 fps (120/144 get brought down by the platform); render time grows with fps (35 s reel: ~6.5 min at 30, ~13 at 60, ~26 at 120, ~31 at 144); file size grows about 2-3x at 120/144.

Audit (read-only workflow wf_34a28bbe-624, 2026-12-21): the single FPS literal is the small part. About 30 timing constants are counted in frames, so at other fps the acting, blinks, camera cuts and pop/land effects would run faster or slower.
- Python: `sketch.py` FPS = 30 (nfr, nout, ffmpeg -t, progress every 30, drop thump 10/FPS, lip-sync hop SR // FPS: 24000/144 is not whole, so the mouth lags at 144), `v4bridge.py` fps 30, `make_job.py` sends no fps. Times are otherwise in seconds already.
- v4: `timeline.ts` fps: 30 literal type; `Root.tsx` calculateMetadata does not return fps (Remotion 4.0.550 allows it); two separate seconds->frames helpers (`act/plan.ts` FPS/SPEED, `cam/plan.ts` round(t*30)); frame constants in `act/plan.ts` (holds, wind/move, look-around, walk minimum), `act/motion.ts` (BACK, TILT/TURN, blink 4 of 97, breath /16, env per frame), `cam/plan.ts` (shot MIN 40 / MAX 120, last 30, snap, lag smoothing 0.35 per frame), `fx/timing.ts` (POP, LAND, SQUASH), `plan.mjs` (f0/30).
- App: picker missing; job has no fps; renderKey; job.still = beats*45 is a frame number; update_reel tool; the PAINTER copy of plan.ts (regenerate with build_painter.mjs, never by hand).

Steps:
1. **v4 engine:** fps in the timeline (type 24|30|60|120|144), Root returns it; one helper `sec(s, fps)`; every frame constant written as seconds = old frames / 30, so at 30 fps every frame lands exactly where it does now; lag smoothing made fps-independent (1-(1-0.35)^(30/fps)); env read by time. Rebuild the painter (`node engine\v4\build_painter.mjs`). vitest: the same timings in seconds at 24/30/60/144, and a 30 fps plan identical to today's.
2. **Python:** `make_job.py` passes fps (anything else is a PROBLEM); `sketch.py` reads job fps (v4 only, default 30), lip-sync by fractional sample bounds and smoothing sized in seconds, nfr/nout/-t/progress/drop thump from fps, still sent in seconds and turned into a frame; `v4bridge.py` writes fps. Python tests incl. an envelope of exactly fps values per second at 144.
3. **App** (`app\index.html`): a "Frame rate" slider in the Script stage (Yasser's choice; stops 24 / 30 / 60 / 120 / 144, default 30) with a warning above 60 (platforms play 60 at most; render time x fps/30) and the time estimate scaled; saved as a number; job gets fps; renderKey adds fps only when it is not 30 (old reels stay approved); still by seconds; update_reel tool knows fps; small preview stays at 30 so it is quick. Docs `app.md`, `engine-v4.md`.
4. **Checks:** 30 fps render of `jobs\test_phase1_ab` compared frame by frame with today's file (must match); renders at 24, 60 and 144 with contact sheets, lip-sync and timing checks, render time and file size per fps; `_test.html` browser test of the picker; independent review workflow; all tests.
5. Local commit; publish the app only after his yes (bump yf-build).
Files: `engine\v4\src\timeline.ts`, `Root.tsx`, `act\plan.ts`, `act\motion.ts`, `cam\plan.ts`, `fx\timing.ts`, `engine\v4\plan.mjs`, `engine\v4\test\*`, `engine\sketch.py`, `engine\v4bridge.py`, `engine\make_job.py`, `engine\tests\*`, `app\index.html` (+ regenerated PAINTER), `docs\app.md`, `docs\engine-v4.md`, `PLAN.md`.
Done 2026-12-21 (workflow wf_a9144b3d-ada, 3 builders + integrator + 2 reviewers): steps 1-3 in code. v4: new src\time.ts (at30/sec), all frame timings via at30, 30 fps proven byte-identical (hash lock test on 3 real timelines; reviewer reran HEAD code through the dump: same hashes). Python: job_fps/frames_of/still_frame in v4bridge, envelope by fractional sample bounds (exact old result at 30, exactly fps values per second at 144), BLENDER_FPS = 30, drop thump 1/3 s. App: slider in the Script step (under the big title), fpsOf/renderKey only when not 30, fps sent only for final renders, still_sec for still renders. Painter rebuilt. Tests: vitest 156, tsc clean, Python 54.\nReview fixes: make_job copied the sketch's still_sec into final jobs (sketch.py treats any still_sec as still-only: would render only the thumbnail) -> removed; job_fps refused NaN/Infinity with an unfriendly error -> isfinite check.\nStill open: step 4 renders (30 fps frame compare, 24/60/144), browser test of the slider, review nits (above-60 note uses the red err style; tick labels not exactly under the stops).\nSide note from the audit (not fps): renderKey hashes e.shake but the job never sends shake; to check.

## Graphics API slider before render: OpenGL / Vulkan / DirectX (asked by Yasser 2026-12-21) — DONE in code 2026-12-21 (not published yet)
- These are the drawing APIs Chrome uses (not video encoders; the encoder is libx264, or NVENC later).
- Probe 2026-12-21 (headless Chrome 159, WEBGL renderer string): `--use-angle=gl` draws on the **Intel UHD (OpenGL 4.5)** with the high-performance flag, the low-power flag and no flag alike (~4 s each). So OpenGL breaks his rule "external card whenever it is there". Vulkan and DirectX 11 land on the RTX 2050 (measured earlier).
- His answer 2026-12-21: keep OpenGL, labelled "built-in card only, slower" (breaks the external-card rule on purpose when picked). Default stays Vulkan (his preference). Was asked: OpenGL marked "built-in card only" on the slider, or try to push it to the RTX (Windows GPU preference for a separate Chrome copy only, not his normal Chrome; untested), or leave OpenGL out.
- To build after the frame-rate workflow (it is editing app\index.html now): render.mjs --gl vulkan|directx|opengl, fallback to DirectX with a log line, log names card + API; sketch.py passes job gpu_api; app slider right before the render button, saved as a laptop setting, NOT in renderKey (same picture, SSIM 0.994, so no re-approval).

## NEW DIRECTION 2026-12-22 (Yasser) — PLAN being written, waiting for his OK
- He deleted all characters in the app (did not like them) and does not like the character generator.
- Reference he sent: Segment Zero reel DgkVmguOWkH (narrated true WW2 story, 3D tank as the hero, small round-head soldiers as extras, many shots: aerial, top-down, tracking, close; 48.6K likes, 1,165 shares). Their skill is the base of engine v4.
- His answers: (1) both new formats — (a) original monster story with shots and a narrator, (b) true weird stories / "how it works" on our own topics — start with one; (2) English; (3) change the running Queue/characters/length work to fit the new direction.
- He also wants: a stronger, freer script writer, not glued to fixed rules; the generator can make ANYTHING from a prompt (monster, car, machine...) drawn the same way as the characters (outline, look).
- Running workflow wf_24777cb3-c24 (length 6153740, characters 2610fea, Queue building) is left to finish so app\index.html is not left half-edited; the new direction builds on top. Read-only map workflow wf_83fd61a3-ee9 feeds the plan.

What the map found (wf_83fd61a3-ee9):
- Script: writeScript asks for story + dialogue + engine beat JSON + props + guests + 4 captions in ONE answer, so the writing fights the form. ~13 KB of BRIEF+BLACK_CROWN goes on every call, never cached. Rules like STORY_RULE, IDEA_RULES ("everyday situation, 2-3 cast"), the 16-word cap, "comedy sketch" in the audit are style, not engine needs, and they block other genres.
- Painter: characters are ONE hand-coded human body; the ink line is a 2D canvas stroke baked into a card, not a 3D shader. Props are 3D with no ink, so objects never look like the characters today. Cards are fixed 2x2.6 m.
- Engine: no narrator in v4 (raises); camera locked to 0.5-1.3 m height and aimed at heads, so aerial / top-down / crane are impossible; outdoor sets are front-facing stages; one set per reel; no big hero object.

### Plan (each phase: build, tests, look at real frames, independent review, local commit; publish the app only after his yes)
1. **Finish the running work and fit it to the new direction.** Queue + length stay. "Characters" control becomes "Only my cast / Create what the script needs (characters AND things)"; with an empty cast the default is "create". Reel-only + "Add to my cast" stays.
2. **Generator for anything ("Things"), same look as the characters.** New engine\v4\src\thing (spec + paintThing): a thing is a tree of simple painted shapes (ellipse, rounded box, polygon, capsule, blob...) each drawn with the SAME ink function as the characters (navy double line, violet shade, flat colours), with a rig: wheels spin with travel, legs walk, jaw opens with the voice, tail/antenna wag, body bobs. Card size per thing (0.3-6 m). Engine: Actor/texCache take the size from the spec, act/plan uses "has arms / has head" instead of the robot checks, v4bridge keeps thing specs. App: normThing validation (shape/joint whitelist, ~40 parts max, sizes clamped, colours checked), painter rebuilt with build_painter.mjs, Studio redone: ONE box "describe what you want" (a person, a monster, a car, an animal, a machine), Claude returns 3 takes, preview still + moving + faces, he picks, Add to my cast. Hard rules kept: no brands/logos/known characters or monster IPs, public figures only as parody. Tests (vitest) + look at frames.
- **Publish + push OK'd 2026-12-22 (Yasser: "لما يخلص بابلش كله و اعمل بوش"):** when the engine workflow wf_e509c8be-8bd is done: check its results, run build_painter (engine char code changed), all tests, browser smoke test of a served copy, bump yf-build, publish app\index.html to the artifact, commit, push engine-v4. Covers this one publish/push only.
- **Engine workflow wf_e509c8be-8bd DONE:** Things 225da95 (spec + normThing + paintThing with the characters' own inked(), wheels/legs/jaw/wag, per-thing card size, capability checks instead of robot checks; fixtures car Putt-Putt, monster Grumbo, dog Pip; ThingSheet looked at), Stories 7f0e4ab (narrator + show, hero with path, 7 shots aerial/top/track/lowhero/closeobj/orbithero/crane in cam/story.ts, open set 'field' with fog/full sky; story_test rendered and looked at), review 9 findings all fixed 816f821. vitest 204, tsc clean, Python 85. Open: closeobj soft (card stretched ~2.5x); stage_plan places by count not width; jobs\v4_story_test_bench still has the old monster snout (re-render); the app does not know narrator/show/hero/field/new cams yet (app phase).
- **Published 2026-12-22:** painter rebuilt (build_painter), tests green, served copy checked in the browser (all tabs, no console errors), build b1797840000 as artifact version 1797903897-e772 (live sha256 = local file; the replaced live file was checked first = git 251e5dd). Rollback: 1797895469-29e9. Contains Queue, length, reel-only characters, rule 3, the Things/story painter (app UI for them comes in the app phase). Known publish warning: the Notebook export download link (open item).
- **Bug "The 3PM Pigeon" (Yasser 2026-12-22 04:30, "WTF"), FIXED 532e050:** in `D:\Videos\Yanked Factory\Yanked_02_The3PMPigeon.mp4` Vince and Dot stood inside each other for most of the reel. Root cause (jobs\sk02-y76i3f): stage_plan put Vince at -0.8 / Dot at 0.8, the script (Claude) sent Dot to -0.8, -0.7, -0.6, -0.2 = onto Vince; the 0.85 m spacing was only a sentence in STAGE_RULE, no code checked moves, and the prompt never tells Claude where each person starts. Fix: v4bridge.clear_of: a clear move is kept, a move onto someone stops beside them (0.85 m) on the side they aim for, inside +-1.6; moves in the same beat are checked against where the others END. Tests: the pigeon case, a same-beat swap kept, a clear move kept (Python 86 OK, vitest 204). Still open: (a) the stager prompt should be told the start marks (left/right) so Claude stops guessing; (b) two people swapping sides in one beat walk through each other mid-walk; (c) the app's stageOf should warn about spacing too. He re-rendered the reel at 04:34 (new job.json, sides swapped by the new script): positions recomputed with the fix are clean (closest 1.2 m).
- **App phase started 2026-12-22 (Yasser: "ابدا"):** workflow wf_593c6a78-35d, builders one at a time: (1) engine free parts on characters + thug proof sheet, (2) Studio for anything + Characters control, (3) writer/stager split + HARD_RULES + Black Crown only on strategy calls, (4) story mode in the app, (5) Score vs results calibration; then 3 reviewers + fixer. Local commits only; publishing again needs his yes (the earlier OK covered one publish).
- **Hard rule 3 widened 2026-12-22 (Yasser: "موافق"):** real public figures may appear as cartoon characters in our style in ANY genre, not only parody. Still banned: private people, sexual content about real people, invented quotes/events as real news, invented crimes/wrongdoing about a living person presented as fact, hate symbols; true stories: real facts, caption says what is made up. Changed in CLAUDE.md, docs\black-crown.md and 9 prompt/QC texts in app\index.html (not published). The new HARD_RULES constant in step 3 must carry this wording.
2b. **Free parts on characters too (Yasser 2026-12-22, after the "Brick" test).** His brief "high thug, white tank top ('cut'), scar on the face, always holding a swiss knife, threatens anyone" came out as a cute beanie/scarf guy because the character kit is a fixed list: no tank top, no scars, nothing can be held in a hand, 19 fixed faces, and the Studio prompt softens to comedy. Fix: a character may carry extra free parts (same shapes and ink as Things: ellipse, rrect, poly, capsule, blob, tri, arc, small details) anchored to head / face / torso / either hand / legs, with z order in front of or behind the body; a part on a hand follows that hand's pose (so a held knife moves with the arm); an optional eye style (e.g. red, droopy) and simple clothing shapes (tank top, vest) as parts. Engine: paintChar draws the extra parts with inked(); paintKey includes them; normThing rules reused for validation; build_painter after. Studio prompt rewritten: carry out the brief as written (look, mood, menace), use free parts for anything the kit lacks, list anything it still could not draw; only the hard rules can change a brief (no brands/known characters, public figures only as parody, no private people). Test with his exact "thug" brief and look at the result.
   - **2b ENGINE side DONE 2026-12-22 (workflow wf_593c6a78-35d, builder 1, local commit only):** `char.parts` (max 24, Thing shapes/details/colours via the shared `normShapePart` in thing\spec.ts, + `anchor` head|face|torso|handL|handR|legs, `z` <0 under / >=0 over, `clip` to body or head), `char.eye_style` {whites, pupil, lids heavy|droopy, glow, veins, brow scowl, frown}, `top.sleeves` long|short|none. Code: src\char\free.ts (normCharParts, normEyeStyle), paint.ts (paintFree with inked() + shadeAcross), faces.ts (styled eyes), mouth.ts (frown). Hand parts turn with the forearm and the left hand is mirrored (x always away from the body). paintKey already holds JSON of the spec, so parts change the key and old keys stay. Exported from appPainter (normCharParts, normEyeStyle, CHAR_PART_KINDS, PARTS.sleeves); painter rebuilt from the project root. CharSheet takes `actions` (gesture rows, whole cards). Proof: fixtures\chars\thug.json, sheets in jobs\thug_sheet (sheet.png, rows.png, faces.png, card3d.png) looked at: bald broad, stubble, ribbed tank top, scar through the brow/eye, red droopy veined eyes, scowl + hard mouth, open red pocket knife in the right hand that follows every gesture. Tests: vitest 217 (13 new in test\charParts.test.ts incl. a hash of every canvas call of the whole cast fixture taken from the painter before the change = old characters byte-identical), tsc clean, Python 86, fps hashes green. Decisions: knife held at ~65 degrees to the forearm, because along the forearm the blade left the 448 px card when pointing (a person's card size is unchanged); no Swiss cross on the handle (brand mark, hard rule); dropped scar stitches (blobs), gold chain (only outline showed), buzz cut (read as a bowl helmet). Open: a person's card is fixed 448x576, so big held props or wide capes can be cut (would need a per-character card size like Things); make_job.py does not check person parts (only the painter repairs them; people come from the app cast, not inline); the Studio prompt and the app do not use parts yet (step 2 app side).
3. **Freer, stronger script writer.** Split writing from engine form: (a) WRITER call: a free screenplay in plain text, any genre, two modes: dialogue sketch or narrated story with SHOT / VO / DIALOGUE lines; only the hard rules + his taste (one visible situation, lines that answer each other) as guidance, not law; (b) STAGER call turns the screenplay into engine beats (vocabulary, stage, props, new characters/things); (c) captions separately. Code safety nets stay after the stager (fixBeats, stage limit, props, scriptProblems). One shared HARD_RULES constant in every creative prompt. BLACK_CROWN only on strategy calls (ideas, audit, numbers); smaller prefix per call. Old fixed rule blocks become optional craft notes; hook lab free; audit and cold read genre-aware and advisory (not gates). His notes and punch-ups edit the screenplay, then re-stage. Autopilot, Queue and the MCP write_script tool follow the new chain.
3b. **Black Crown learns from our numbers (audit calibration).** Every reel keeps its audit scores (hook, logic, retention, payoff, share, total) next to its real numbers (views, avg watch, % to the end, shares, follows per platform: typed, or read by Claude from his Chrome). A "Score vs results" card shows them side by side and, from 10 reels with numbers, which audit score really goes with views/shares (simple correlation, no invented stats); the audit prompt then gets the weights and the account's own top/bottom reels as examples. Until 10 reels: advisory only, never a gate. Black Crown text goes only to ideas, audit and numbers calls.
4. **Narrated stories with shots in the engine.** Narrator in v4 (voice + amber captions already exist): who='narrator', a `show` field for who acts, narrator not counted on stage, longer narrator lines. A big hero (a Thing from step 2, 3-6 m) with an optional path so the camera can follow it. New opt-in shots (old reels unchanged, fps hash test stays green): aerial, top (from high, not dead straight down), track, lowhero, closeobj, orbithero, crane; long holds up to ~6 s for aerial/crane. One open set ("field"): big ground, full sky, fog, wider sun shadows, trees/rocks. Story shot cycle for narrator beats. Draft render, contact sheet, tune.
   - Honest limit: painted cards are flat, so very steep top-down shots show them as cut-outs; shots stay at about 40-55 degrees down. True 3D hero models with the same ink would be a later, bigger job.
5. **First reel of the new direction:** format (b) first (true weird story / how it works, our own topics, not war history), because "I learned something" is what gets shares; facts must be real and the caption says what is made up (hard rule). Black Crown ranks 3 topics, he picks, writer + stager, draft, his OK, final. English. Kokoro narrator for tests; ElevenLabs only with a paid plan and his yes. Then format (a) monster story.
6. **Checks:** independent review workflow of the whole branch, all tests, browser test with _test.html, docs (app.md, engine-v4.md), PLAN, local commit, publish after his yes.
Order: 1 (running) -> 2 and the engine half of 4 can be built side by side (different files) -> 3 -> rest of 4 -> 5.
**He said go 2026-12-22 ("ضيفه وابدأ التنفيذ"), incl. 3b.** Progress:
- Engine workflow wf_e509c8be-8bd started (Things engine, then narrator/hero/shots/field, 2 reviewers, fixer). It does not touch app\index.html and does not run build_painter (the Queue builder is editing the page); commits by pathspec only. The app's PAINTER copy is stale until the app phase rebuilds it.
- Next after both running workflows finish: app workflow = characters control fit + Studio for anything (rebuild painter), writer/stager split + HARD_RULES + Black Crown only on strategy calls + 3b calibration card, app story mode (narrator voice, new cams, field set), then review/fix.

## Queue tab + character creation toggle + reel length (asked by Yasser 2026-12-21) — A, B, C DONE in code 2026-12-22, review next (he said go 2026-12-22: "ابدأها")
Order: C length -> B characters -> A Queue (the Queue's add form uses the length and the characters choice), then review and fixes, one builder at a time because all three edit app\index.html.
Audit (read-only workflow wf_68659b70-aaa, on HEAD's app\index.html):
- Today: a low-level render queue exists (queue/enqueue/runQueue/restoreQueue/paintQueue, localStorage yf-queue-v4, one at a time, survives restart, failures do not stop it; no pause; card inside Autopilot "More > Magic"). Autopilot (magic) writes, audits and queues reels and skips the Script and Cast approvals. Reel approval = okRender sets e.approved, never automatic (must stay).
- Cast: castLib (db cast/<id>), five kept characters (ray, clerk9, max, bibi, dex). Character Studio (designAsk/approveTake) already makes characters from a brief with the parody/brand rules and Yasser approves each. normCast/normStick already validate any spec (unknown values fall back). writeScript drops unknown cast ids; fixBeats silently gives an unknown speaker's lines to the first cast member (must change); renderKey does not hash a character's look.
- Stage: the app places people by count (1: 0, 2: ±0.8, 3: -1.25/0/1.25, more: spread -1.6..1.6): 5 people are 0.8 m apart (too close), 6+ overlap. Practical limit is 4 on stage at once. LENGTH_RULE says 2 cast, 3 at most, for 33-43 s reels.

Steps:
A. Queue tab
1. New top-level tab "Queue" (badge = items waiting). Items are reels with a saved queue order (db, so it survives restart and works on the phone too); the existing render runner stays underneath.
2. Add scripts: pick ideas from the idea bank, type an idea, paste a script, or add reels already at the Script step. Each new item gets its script written automatically (writeScript + hooks + audit, the same steps Autopilot uses, factored into one function).
3. Each row: title, faces, length, audit score, the lines (open/close), and buttons: Approve script, Fix with a note, Rewrite, Open in Produce, up/down, Remove. Status: Writing, Needs your approval, Approved/waiting, Rendering n%, Video ready (approve the reel), Failed (Try again).
4. After his Script approval the row asks for his Cast approval (same rules as the Cast step); after both, it is queued for the final render; renders run one by one; Start/Pause (pause = finish the current one, do not take the next). The reel approval after each video stays yours (okRender), never automatic.
5. The old "Render queue" card in Autopilot links to the tab.
B. New characters toggle
6. Per reel "Characters: Only my cast / Create new when the script needs them" (default Only my cast), on the Script step and in the Queue's add form, plus a default you set once.
7. When on, the script prompt may add up to 15 new characters (hard cap in code), each a full painter spec (name, bio, voice, look) checked by normCast/normStick, under the same rules as the Character Studio (public figures only as cartoon parody; no private people, brands or copied characters -> an original character). They belong to that reel; the Script step and the Queue row show their drawings, each with its own toggle "Add to my cast" (off by default: stays in the reel only).
8. Engine and checks: reel-only characters go into the job and the renderKey; fixBeats no longer reassigns unknown speakers silently (a problem is shown instead); at most 4 people on stage at once (others walk in/out), with positions spread by who is on stage at that moment, not by the total cast; a check blocks a render that would put 5+ on stage.
C. Reel length
9a. Per reel "Length": 30 s / 60 s / 120 s / write your own (free box, parsed to seconds, 15-180 s), on the Script step and in the Queue add form. LENGTH_RULE and the word target in every script prompt use it; secondsOf shows how close the script is; the old fixed "100-135 words, 40-55 s" text goes. More characters fit better in longer reels; the cap of 4 on stage at once stays.
D. Checks
9. Browser test with _test.html (fake Claude) of the tab, approvals, pause, restart, the toggle, 15-cap, 390 px; Python/vitest tests for the on-stage spacing; one real render with 6+ characters across the reel; independent review workflow; docs; local commit; publish only after his yes.
His answers 2026-12-21: (1) NO: in the Queue each item waits for his Script approval AND his Cast approval before it renders. (2) Each new character has its own toggle "Add to my cast" (off = stays in that reel only). (3) New option: reel length per reel, 30 s / 60 s / 120 s or a box where he writes the length he wants (e.g. "45", "1:30", "2 minutes"; read as seconds, kept between 15 s and 180 s, the Shorts/Reels limit); the script prompt word target and the length estimate follow it (about 3.1 spoken words a second with Kokoro, measured).
Questions were: (1) Does approving a script in the Queue also approve its cast (skip the Cast step)? (2) New characters: reel-only with a "Keep" button, or saved to the cast automatically? (3) With many characters, keep the 33-43 s length or allow longer reels?
Honest note told him: 15 characters in a 40 s reel means about one line each; retention usually drops when viewers cannot follow who is who.
Step C (length) DONE in code 2026-12-22 (not published): per-reel `e.len` (15-180 s) via `lenField` (Standard / 30 / 60 / 120 / own box) in the Script step (empty state before Generate, and above the frame-rate slider); default for new reels in meta/account `lenDef`; `lengthRule(e)` in writeScript, applyNotes, and with a length also spine, punch up and audit; estimate line + Notebooks show how close the script is. Decisions: Standard (no len) = the old rule word for word, so old reels do not change; targets use the app's own estimate (3.8 words/s + 0.28 s/line), not the 3.1 words/s Kokoro figure told to him, so target and estimate agree; cast capped at 4 for every length until step B spreads people by who is on stage; length not in renderKey; changing the length clears the spine and offers a rewrite. Browser-tested on a served copy with fake Claude at 390 px. Open: engine\make_job.py still warns outside 85-150 words (CLI only, not used by the app).
Step B (new characters + stage) DONE in code 2026-12-22 (not published): per-reel "Characters: Only my cast / Create new when the script needs them" (`e.newChars`, `charField` reusable for the Queue form, his default `acct.charsDef`), on the Script step (empty state and settings card). When on, writeScript adds GUEST_RULE (the Character Studio rules) and asks for "newCast"; takeGuests checks each with normCast/normStick, skips ids that clash with the cast, caps at 15 (GUEST_MAX, in code); they live on the reel (`e.guests`), shown under the lines with the painter, each with its own "Add to my cast" toggle (off by default; on copies to cast/<id>, off removes it again only if no other reel uses it). whoIs(id,e) = the reel's copy first; reel-only characters go into the job and renderKey (only reels that have them get the extra key part, so old keys and approvals are unchanged; keeping one does not change the key). fixBeats keeps an unknown speaker as written: red problem on the Script step, approve and render blocked. Stage: app stageOf(e) == engine v4bridge.on_stage (checked on 300 random scripts: 0 differences); 5+ on stage = red problem + "Fix the stage for me" (stageFix: late speaker walks in, else the one whose next line is furthest walks out a line earlier; fixed 143/143 random over-limit scripts); Cast-step Approve off; writeScript/applyNotes/punchUp run stageFix when Claude breaks it. Engine: sketch.py uses v4bridge.stage_plan (places by who is on stage at that moment, 1-4 = the old places, extra move/also moves, script's move wins; 5+ stops before the voices with the line number); plan.ts walk_out leaves by the nearer side. Tests: Python 66 OK (8 new stage tests), vitest 161 (1 new), tsc clean; browser test on _test.html (fake Claude, 390 px); real render jobs\test_stage6 (6 characters, max 4 on stage, contact sheet jobs\test_stage6\sheet.jpg). Seen: all 6 drawn, 4 on stage evenly spread; a person walking out can pass in front of/behind someone moving to their new place (brief overlap, about 1 s); in the 4-person wide shot the people at ±1.6 are cut at the picture edge (the old 4-person places; camera framing not changed). Open: the Queue (step A) must call charField(draft,{px}) and handle data-do chars/chardef itself; no real Claude call with GUEST_RULE yet.

Step A (Queue tab) DONE in code 2026-12-22 (not published): new top-level tab Queue (after Produce) with a badge of items that need him (script approval, cast approval, video ready, failed). Items are reels with `e.q` {at, from, need, err, wBy, wAt} saved with the reel in the db / offline copy; the old render runner (enqueue/runQueue, yf-queue-v4) stays underneath. Add form: idea bank (ticks), type an idea, paste a script (parseScript; unknown names need a second tap), reels at the Script step; with lenField/charField on the draft. Scripts: ONE shared `autoScript` (writeScript + hookLab + audit + one fix + re-audit) now used by Autopilot (refactored, same log) and the Queue writer (one at a time). Rows: title, faces, length vs target, audit, lines (open/close, new characters with Add to my cast), Approve script / Fix with a note / Rewrite / Audit it / Approve cast / Back to the script / Watch and approve the reel (opens Produce Render: only okRender approves) / Try again / Stop / Open in Produce / up-down / Remove (tap again). Approvals shared with Produce (scriptBlock+approveScript, castBlock+approveCast); approving the cast in Produce of a queued reel does not start the render. Start/Pause = `acct.qOn` (saved); qFeed hands one queued reel at a time to the runner; Pause finishes the current render. Autopilot's render-queue card links to the tab. Notebooks Scripts pages: "Add to Queue". Nav fits at 360-390 px (5 px padding, count badges on the button corner; More's render-queue count removed). docs\app.md updated for steps A, B, C.
Decisions (A): pasted scripts and reels that already have lines get an audit only (his lines are never rewritten; the automatic hook pick would replace his line 1); a reel added from an idea or typed idea starts at the Script step (choosing it in the Queue is his idea approval, as Autopilot does); "Video ready" opens Produce at Render instead of an Approve button in the row (he must watch it; okRender stays the only approval); Start is off by default (approved reels wait until he presses Start once; then it stays on); two devices: a 15-minute hold (`q.wBy`/`q.wAt`, device id in localStorage yf-dev-v4) stops both writing the same script; Rewrite runs the full autoScript fresh (plan, lines, hooks, audit), not only writeScript.
Bug found and fixed in test: qWriter redrew even with nothing to do, and renderTop calls qKick on every redraw, so the page redrew every 60 ms (lost tap-again buttons). Now it returns early when nothing is waiting.
Tests (A): served _test.html (fake Claude + fake desktop, offline db) at 390 px: 2 bank ideas written one after the other (5 Claude calls each, 60 s rule in the prompts), typed idea at Standard, pasted script (unknown name tap-again, audit only), reels at Script step, up/down, script then cast approval, Start renders one, Pause mid-render finishes it and does not take the next, reload keeps order and Pause, render failure -> Try again -> Video ready, e.approved stays null until okRender in Produce, Produce cast approval of a queued reel goes through the Queue, Fix with a note, Audit it, Rewrite (tap again, fresh plan), Remove (tap again), write failure -> Try again, low audit tap-again, other-device hold then takeover after 15 min, 120 s + new characters (GUEST_RULE sent, guest card + Add to my cast), length box 1:30 / 5 (clamped) / banana, default buttons, Notebooks Add to Queue, Autopilot via autoScript, no-desktop text, nav at 360/390/860/1280, no overflow, no console errors. _test.html deleted.
Next: review workflow of A+B+C, then publish only after his yes. Open: agent tools (create_reel etc.) know nothing about the Queue; no real Claude call with the new prompts yet.
Review of A+B+C (3 independent reviewers of bc08ba0..225da95, 14 findings) and fixes 2026-12-22 (not published):
- FIXED Queue writer could overwrite his lines: an item with need='write' that got lines while it waited (his "Use my script", or Produce "Generate") now only gets an audit (none if it already has one); Produce Generate / new script clear the Queue's need (qDone); "Use my script" asks for an audit only and is refused while Claude is writing that reel.
- FIXED Pause did not hold a Queue reel waiting behind other renders: qFeed hands a reel over only when the runner is empty and idle; Pause also takes waiting (not running) Queue reels out of the runner.
- FIXED create_reel length 0 became 15 s, unreadable text silently became his default, update_reel refused "Standard": one agentLen (0/""/"standard" any case = Standard, unreadable = error) for both.
- FIXED (2 findings, same bug) the Idea step counted as the Script step: a queued reel sent back to the idea now shows "Back at the idea: approve the idea in Produce" (needs him, only Open in Produce); the writer waits for it. A script row shows "The idea/length changed after these lines were written" and Approve script then needs a second tap.
- FIXED autoScript did not fix the stage after the hook pick or the audit's line rewrite (restage after both); the Queue row has "Fix the stage for me" when the stage is over 4.
- FIXED an approved reel the Queue can never render (unknown speaker after a character was deleted, or no lines) said "waiting for its turn" forever: new state "It cannot render: <reason> Fix it in Produce." (counts in the badge).
- FIXED new-character ids could equal another character's id: ids are now unique against the cast AND every reel's new characters (takeGuests and the Character Studio); the "Add to my cast" box is ticked only when the cast copy came from this reel (keptGuest); untick never deletes a different character; a clash is refused with a note.
- FIXED engine stage_plan: someone with an "also" walk_out on line 1 got mark 0 (drawn on top of the middle person) -> they now get their own place in the first frame and the others spread on line 2 (new Python test).
- FIXED "Only my cast" still offered the reel's old new characters to the writer: spine and script prompts leave them out and a new script drops them (a line for one shows as an unknown speaker).
- FIXED (note only) Claude reusing a cast id for a new character: still left out (the lines cannot be told apart), but writeScript now says so in its message.
- FIXED tap-again buttons in the Queue lost their state when the background writer redrew: renderQ keeps an armed button armed for the rest of its 3.5 s.
- FIXED Produce cast approval of a queued reel said "renders from the Queue" while the Queue was paused: now says to press Start.
- LEFT stageFix replaces that line's gesture with walk_in/walk_out: a line has one action in the data model and walk_in on the first line is the only way to start someone off stage; the fix note tells him.
Tests after the fixes: Python 71 OK (1 new), vitest 179 passed, tsc clean, syntax check of the page; browser test on a served _test.html (fake Claude + fake desktop, 390 px): own lines kept and audited, Produce Use my script / Generate clear the Queue's write, idea-step row + note + tap-again kept through a redraw, Pause with another render in the runner (nothing taken, Start renders in order, e.approved stays null), stuck state, create_reel/update_reel lengths, guest ids (reel 2 got nana1iq, Studio Nana got her own id, box state, untick), Only my cast drops old new characters, restage after the hook pick, Fix the stage button, paused cast toast, no overflow, no console errors. _test.html deleted.
Open: no real Claude call with the new prompts yet; agent tools still know nothing about the Queue; publish only after his yes. Another workflow was editing engine\v4 (timeline.ts, cam, story) at the same time: not part of this commit.
Published 2026-12-21: build b1797820000 = commit 527a1d6 app (frame-rate slider) only, as version 1797819600-77d4 (rollback: 1797815786-a74f). Browser smoke test before (served copy, 375 px): no console errors, slider saves 120, note above 60, 30 fps key unchanged, 60 changes it. The graphics-API slider was still being built (not in this build).

Graphics API slider done 2026-12-21 (workflow wf_0c6d614b-f74 + my fixes): engine\v4\gpuApi.mjs (vulkan -> gl vulkan, directx -> angle/D3D11, opengl -> angle + --use-angle=gl; Remotion's flags option replaces the switch, Chrome uses the LAST --use-angle, measured), render.mjs --gl, one GPU line per render from the page's WebGL renderer, WARNING if Intel/CPU drew when Vulkan/DirectX was asked; one DirectX retry only when a graphics start error happens before the first frame (review fix: other errors are not retried); --gl with no value is an error (review fix). sketch.py passes --gl for video and still; v4bridge.job_gl. App: 3-stop slider right before "Render the reel", saved in localStorage yf-laptop-v4 {gl} (laptop setting), job gl only when not vulkan, not in renderKey; the above-60 fps note uses a soft .warn style.
Measured (one run each, test_phase1_ab, ~5 s bundle included): Vulkan RTX still 15.7 s / 30 frames 20.0 s; DirectX RTX 12.7 / 21.8; OpenGL Intel 14.0 / 25.9. SSIM vs Vulkan: DirectX 0.997, OpenGL 0.994. Note: the default moves from D3D11 to Vulkan, so a re-render is timeline-identical but pixels differ slightly (SSIM >= 0.994).
Checks: vitest 160, tsc clean, Python 58; browser test (served copy with a fake desktop, 375 px): slider before the render button, OpenGL saves {"gl":"opengl"} with the warn note, renderKey unchanged, no overflow, no console errors.
Next: full renders (30 fps frame compare, 24/60/144), then the Queue/characters/length plan after his OK.

## Notebooks tab (asked by Yasser 2026-12-21) — DONE and published (b1797830000)
Goal: a friendly place to write: a new top tab "Notebooks" next to Produce / Reels / Cast / More. He creates and names notebooks; each notebook has the sections Ideas, Characters, Scripts and Lines; in each section he creates pages with a title and writes in them.
Design (my additions marked +):
1. Tab and list: "Notebooks" in the top nav. Notebook cards with name, + a colour/emoji cover, page count and last edit; New notebook (name it), rename, delete with tap-again + Trash (restore) instead of instant loss.
2. Inside a notebook: four section tabs (Ideas, Characters, Scripts, Lines) with a page list each; New page (title), rename, reorder, pin, delete to Trash. + Search across all notebooks; + "Recent pages" at the top.
3. Page editor: title + big writing area, autosave (no Save button), word count. + Scripts pages: "Name: line" lines get speaker colours from the cast, a live length estimate (same formula as the Script step) and a "Length" target hint. + Lines pages: one line per joke/line, each can be starred.
4. + Bridges to the factory (the point of writing here):
   - Ideas page -> "Make a reel from this" (new reel at the Idea/Script step with the text as premise).
   - Scripts page -> "Use as the script" (parses "Name: line" into a new reel at the Script step, same parser as "paste your own script"); later "Add to Queue" once the Queue tab exists.
   - Characters page -> "Design in Character Studio" (the page text becomes the brief; he still approves the character).
   - Lines -> "Copy" / insert a starred line into a Scripts page.
5. + Ask Claude on a page (only where Claude is available): Continue, Tighten, 5 punchier versions, Find the funniest line. Answers appear as suggestions under the page; nothing is overwritten until he taps Insert. Uses the Black Crown brief.
6. + Export a notebook as a Markdown file (laptop app) for backup.
Storage: artifact db (private, like the reels): notebooks/<id> {name, cover, order, created, updated, trashed} and nbpages/<id> {notebook, section, title, body, pinned, starred lines, order, updated, trashed}; one page per record so a long notebook stays fast; offline copy in localStorage like the reels. Never touches reels, approvals, self-update, yf-build or the PAINTER block.
Checks: browser test with _test.html (create/rename/delete/restore, pages per section, autosave after reload, search, the bridges create the right reel, 390 px, no console errors), independent review workflow, docs\app.md, local commit; update the app on claude.ai only after his yes.
Order with the Queue/characters/length plan: both edit app\index.html, so one after the other; ask him which first.

Notebooks built 2026-12-21 (workflow wf_73fbbcf6-c7b: build + review + fix; agents' own browser tests in Offline mode passed). Review found 7 issues, all fixed (offline sync of trash/restore/pin/reorder via rev, delete-for-ever while offline, Undo after typing, Tighten cutting long pages, export names (Arabic/same name), header status at laptop width). Decisions to tell Yasser: Ideas page -> new reel at the IDEA step (he approves the idea himself); a 5th nav button shows "Notes" under 480 px.
NEXT (usage limit hit before these): 1) my own browser test of Notebooks + the graphics slider in the working app (served copy with fake desktop, 375 px); 2) bump yf-build, update the app on claude.ai (he said yes 2026-12-21: "after finishing, publish the software, commit locally"; live version 1797819600-77d4), commit; 3) full renders (30 fps compare, 24/60/144); 4) ask which next: Queue/characters/length plan (answers recorded above).

Published 2026-12-22: build b1797830000 (graphics API slider + Notebooks) as version 1797895469-29e9 (rollback: 1797819600-77d4). My browser check before (served copy, fake desktop): Notebooks tab, new notebook with cover, Scripts page, typed 4 lines -> autosaved, length estimate, "Use as the script" button, text kept after reload, no console errors. Pushed engine-v4 to GitHub (he asked).
Open: (1) Notebook export outside the laptop app uses a blob download link, which the artifact viewer blocks (publish warning); in the installed app it writes notes\<name>.md through desktop.fs. Fix later by declaring the downloads capability and using window.claude.downloads.save, or drop the link. (2) The Scripts-page length hint still says "40 to 55 seconds"; the length choice in the Queue plan will replace it. (3) Full renders at 24/60/144 and the 30 fps frame compare. (4) Queue/characters/length plan waits for his go.
