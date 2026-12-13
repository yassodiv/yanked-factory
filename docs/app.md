# App (app\index.html)

A claude.ai artifact, installed as a Windows app. Capabilities: `artifact` (self-update), `assets`, `db`, `desktop` (files, child processes, dock badge, shell), `sample` (asks Claude). Without the installed app (plain browser) it runs in offline mode and saves to the browser only; rendering needs the installed app.

## Tabs
| Tab | What |
|---|---|
| Floor | Conveyor of sketches through 7 stations: Idea, Script, Cast & set, Animate, Approve, Post, Numbers |
| ✦ Magic | Autopilot: makes N reels (from new ideas, the idea bank or trends) up to the Approve station; render queue |
| Trends | Deep search of what is going viral this week, ideas to pick, tips, playbook |
| Inbox | Reels waiting for Yasser's OK, and reels ready to post (Post buttons) |
| Characters | Character library with stats, and the studio: create a character by prompt, review the sheet, approve / change / new take |
| Platforms | Handles and numbers for Instagram, TikTok, YouTube |
| Video library | Rendered videos on the laptop |
| Claude usage | Token use from local Claude Code logs |
| Roadmap, Ideas, Updates | Plan with to-dos, idea bank, app self-update with Publish button |

## Database (artifact db)
`episodes/` (sketches: `kind:'sketch'`; older docs without it are the retired news format), `cast/` (characters; `design` for designed looks, `portrait {at,key}`), `todos/`, `ideas/`, `notes/`, `usage/`, `meta/account` (handles), `meta/roadmap`, `meta/trends` (last trend report), `src/<build>` + `srcchunks/` (self-update source copies).

## Character studio flow
1. Yasser writes a prompt (or "Surprise me", or "Redesign by prompt" on a card).
2. Claude returns `{name, bio, voice, speed, design, note}`; `normDesign()` cleans the design.
3. `design.py` renders the sheet in `jobs\_design\<take id>\`.
4. Approve: the character is saved to `cast/` and `front.jpg` becomes `portraits\<id>.jpg`. Change it: Claude edits only what the feedback says (same `seed`). New take: a clearly different design.
5. Cast & set "Design a character with Claude" opens this studio with the sketch's idea as the prompt; a new character approved there also joins that sketch (`studio.forEp`).
6. The script writer (`new_cast`, also used by Magic) and the chat tool `add_character` also return a `design`, so no new character gets the old bean look.

## Sketch data notes
- Beats are `{who, say, action, cam, pause}`. `pause` is extra silence in seconds after the line (0-1.2), set in the Script tab; the engine adds it after the line.
- Sketches from the database are updated in place (same object), so a screen that holds a sketch always sees newer saves (for example a render that finished while the workbench was open).

## Posting
Assisted only. Post buttons copy the caption (or YouTube title), show the video in Explorer, and open the platform's upload page. Yasser pastes the reel link back and types the numbers in by hand in the sketch's Numbers tab. The app does not fetch numbers any more (removed 2026-12-13: Instagram hides views without a login and Yasser chose to type them).
