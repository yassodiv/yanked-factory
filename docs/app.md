# App (app\index.html)

A claude.ai artifact, installed as a Windows app. Capabilities: `artifact` (self-update), `assets`, `db`, `desktop` (files, child processes, dock badge, shell), `sample` (asks Claude). Without the installed app (plain browser) it runs in offline mode and saves to the browser only; rendering needs the installed app.

## Sections (left sidebar; view id in brackets)
Look: "Clean studio" (dark, Inter, red only for the brand and the main action). Under 860 px wide the sidebar becomes a top row.

| Group | Section | What |
|---|---|---|
| – | Today (`today`, start page) | Daily goal (post one reel), streak and last 7 days, "Do now" list (approve, post, check-ins due, failed renders, sketches at Animate, idea bank under 5, followers not saved for 7 days), latest reels compared at 24 h and 7 days. Sidebar badge counts the urgent items |
| Make | Board (`floor`) | 7 station columns: Idea, Script, Cast & set, Animate, Approve, Post, Numbers. Opening a sketch shows its workbench as its own page with a "← Board" button (`benchMode()`) |
| Make | Inbox (`inbox`) | Reels waiting for Yasser's OK, and reels ready to post (Post buttons) |
| Make | Magic (`magic`) | Autopilot: makes N reels (from new ideas, the idea bank or trends) up to the Approve station; render queue |
| Grow | Trends (`trends`) | Deep search of what is going viral this week, ideas to pick, tips, playbook |
| Grow | Ideas (`ideas`) | Idea bank and competitor notes |
| Grow | Numbers (`plat`) | Handles, followers for all 3 platforms (one entry per day, growth line), each reel's numbers with its 24 h and 7 day views |
| Studio | Cast (`chars`) | Character library with stats, and the studio: create a character by prompt, review the sheet, approve / change / new take |
| Studio | Video library (`lib`) | Rendered videos on the laptop |
| Business | Business (`biz`) | Build log (milestones with a numbers snapshot), money log (income and costs by hand, totals per currency), monetization checklist (programs and requirements typed by Yasser; bars from his numbers or a typed current number), media kit and "The method" (written by Claude from the real numbers, editable, Copy) |
| System | Claude usage (`use`), Roadmap (`road`), Updates (`upd`) | Token use, plan with to-dos, app self-update with Publish button |

## Database (artifact db)
`episodes/` (sketches: `kind:'sketch'`; older docs without it are the retired news format; text per platform `caption` (Instagram), `ttCaption`, `ytTitle`, `ytDesc` (empty = falls back to `caption`); `postedAt {ig,tt,yt}` ms when the link was pasted; `checks [{at,stats}]` number snapshots (one per save, merged within 30 min, last 60); `hooks`, `hookPick` from the Hook lab; `cmts`, `cmtAi {replies,part2}` from Comments), `cast/` (characters; `design` for designed looks, `portrait {at,key}`), `todos/`, `ideas/`, `notes/`, `usage/`, `meta/account` (handles, `fol {ig,tt,yt}`, `folHist [{d,ig,tt,yt}]`, `followers` = Instagram for the roadmap), `meta/roadmap`, `meta/business` (`log`, `money`, `progs [{name,reqs:[{label,metric,target,cur}]}]`, `kit {text,at,edited}`, `method {text,at,edited}`, `lastCur`), `meta/trends` (last trend report), `src/<build>` + `srcchunks/` (self-update source copies).

## Character studio flow
1. Yasser writes a prompt (or "Surprise me", or "Redesign by prompt" on a card).
2. Claude returns `{name, bio, voice, speed, stick, note}` (stickman house look since v3 F3); `normStick()` cleans the spec. Older characters may still carry `design` (`figure.py`) or the bean fields; the engine prefers `stick`.
3. `design.py` renders the sheet in `jobs\_design\<take id>\`.
4. Approve: the character is saved to `cast/` and `front.jpg` becomes `portraits\<id>.jpg`. Change it: Claude edits only what the feedback says (same `seed`). New take: a clearly different design.
5. Cast & set "Design a character with Claude" opens this studio with the sketch's idea as the prompt; a new character approved there also joins that sketch (`studio.forEp`).
6. The script writer (`new_cast`, also used by Magic) and the chat tool `add_character` also return a `stick` spec, so every new character is a stickman. The Cast page button "Stickman versions for the old looks" gives each old character a stickman look made by `toStick()` (keeps the main colour, hat, glasses, tie, hair); the old spec stays in the record.

## Sketch data notes
- Beats are `{who, say, action, face, cam, pause}`. `face` (Script tab; empty = the action picks it): neutral, happy, laugh, sad, angry, scared, surprised, smug, confused, tired, embarrassed. Actions include nod, salute, clap, cross_arms (v3 F3). `pause` is extra silence in seconds after the line (0-1.2), set in the Script tab; the engine adds it after the line.
- Sketches from the database are updated in place (same object), so a screen that holds a sketch always sees newer saves (for example a render that finished while the workbench was open).

## Story format (v3 F7)
- Sketch field `format: "story"` ("+ New story" on the board, "Make 5 story ideas" in Ideas, Magic "Format: True stories"). Story fields: `topic`, `angle`, `links`, `sources` (id, title, url; the full text stays in `jobs\<id>\research.json`), `brief` {facts:[{t,src}], hook, payoff, score, why, warning}, `briefOk`, `outline`, `outlineOk`, `narrator` {voice, speed}.
- Idea tab = gates: Research (`research.py`) -> Write fact brief (Claude, only from the source text) -> Brief OK -> Write outline -> Outline OK. The sketch cannot leave Idea, and the script writer (`writeStory`) refuses, until both are OK. Research again or a new brief resets the later gates.
- Story beats add `show` (who acts on screen during a narrator line), `src` (source numbers) and `check` (red badge: not backed by the sources). The script writer adds a "Sources" list to the YouTube description.
- Why not Claude's web search: the `sample` web search fails on pages with `full-access`, and the app needs full access for the engine. So the engine fetches the sources and Claude reads them.
- Magic with True stories: idea -> research -> fact brief, then it stops and waits for Yasser's Brief OK (no render).

## Script logic (spine first)
- "Write script" for a sketch: 1) `writeSpine`: genre, logline, the question of second 1, 5-8 beats each starting BUT or THEREFORE, plant, payoff; the story source is premise/twist/hook, else Notes (a pasted story is followed, any genre). Saved as `e.spine` (text, editable in the Script tab; "Re-plan the spine" makes a new one). 2) the lines are written from the spine. 3) `coldFix`: a cold read of the lines only (no premise) scores the logic 0-10 and lists broken links; if anything is broken (or logic under 7, or the payoff is not planted) one fix call rewrites only those beats. Saved as `e.logic` {story, logic, broken, planted, fixed}. Story reels get the cold read too.
- The Claude brief has a "Story logic" rule (one thread, every line follows the one before, unpredictable is not random). Punch up keeps the chain.

## Black Crown audit
- Script tab "Black Crown audit": Claude scores the script 0-10 on hook, logic (does every line follow the one before; broken links listed), retention, payoff and shareability (Black Crown part 5), out of 50, verdict ship / fix / kill, the weakest beat and one rewrite ("Use this fix"), up to 3 notes. Saved as `e.audit` with `key` = hash of the beats (`scriptKey`); any script change makes it out of date ("script changed: run it again").
- Animate tab: a banner when there is no audit, it is out of date, or it is low (under 60% of the maximum, logic under 6, or verdict kill; old 4-score audits count out of 40). With a current low audit, Quick preview and Render final need a second tap (`auditGuard`). The grey draft is never blocked. Magic does not run the audit.

## Posting
Assisted only. Post buttons copy the caption (or YouTube title), show the video in Explorer, and open the platform's upload page. Yasser pastes the reel link back and types the numbers in by hand in the sketch's Numbers tab. The app does not fetch numbers any more (removed 2026-12-13: Instagram hides views without a login and Yasser chose to type them).

## Music
Cast & set has a **Music** select (`MUSICS`): Auto, Bouncy, Sneaky, Chill, Tense, Funky, No music. The script writers (sketch and story) ask Claude for "music" (`MUSIC_ASK`) and store it in `e.music`; `update_sketch` accepts it too. The render job sends `music` (`auto` when empty); the engine makes the track (`engine\music.py`, see `docs\engine.md`).

## Story events and cards (v3 F8)
Script rows have a second line: **event** (`FX_DOS`: appear, drop, grow, move, burst, flood, fire, smoke, explode, rain, snow, crowd run), **prop** (`STORY_PROPS` first, then the kit) and **card** (a number or date on screen, max 28 characters). The row edits the first event of a beat; Claude can give up to 3 (`fixFx` cleans them, "+N more events" shows the rest). Both script writers get `FX_RULE` (the picture must show what the words say; numbers and dates go on cards; the hook beat gets an event or a card) and `FX_ASK` in their JSON. The Black Crown audit sees `{on screen: ...}` and `{card: ...}` per beat and counts "words say X happens, screen shows nothing" as a broken link. The render job sends `fx` and `card` per beat (see `docs\engine.md`).
