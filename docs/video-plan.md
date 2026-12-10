# HEX 1000 episode plan: NVCombat

Written 2026-12-10 (middle lane, Opus 5.5). Replaced, not appended to, when the plan changes.

## Decided

- A HEX 1000 episode about NVCombat (YouTube, the HEX 1000 channel, 2026-12-10 evening), linked from the Nexus
  Videos tab. This reverses the afternoon rule of 2026-12-10 (no YouTube for this project).
- HEX 1000 format and pipeline: the `hex1000-episode-package` skill and
  `D:\Videos\Hex1000\HEX1000_project_custom_instructions.md` (Studio opens, tiered proof, Studio closes on AI;
  draft, LLM review, master, prompter; diagrams in the brand; Arca edits in DaVinci Resolve).
- The narrator's lines are in the Rocket register, as in Arca's other episodes. Reference:
  `D:\Videos\Hex1000\Rocket Racoon vocabulistics.txt` (film subtitles: a register to write in, never lines to
  quote or reuse).
- Footage: a long play session by Arca on a pad, possibly a new character from the start; Claude records it.

## Open: the episode's design (heavy lane: Fable 5.2, xhigh)

The channel teaches CS and AI; a mod showcase is outside Series A and B. To decide, in a short heavy-lane chat that
ends with a plan written into this file:

- The episode's ID and folder (the next folder is `D:\Videos\Hex1000\18 - ...`), and whether it is a special
  outside the two series.
- What it teaches. Candidates from the work log: hooking a 2010 engine's code from a DLL (xNVSE, call patches,
  chaining), measuring another game's camera from video to set this one's (Mafia: DE), the game's unused group
  tactics switched on, and how Claude Code built it under Arca's direction (the AI payoff).
- The tiers (ROOKIE, INTERMEDIATE, ADVANCED, AI PAYOFF) mapped to those topics, and what each tier needs on
  screen: gameplay moments, code in VS Code, diagrams.
- The shot list of gameplay moments the script needs, so later targeted takes can fill what the free play lacks.
- Whether HEX1000_status.md (in the claude.ai project) gets the episode.

The free play below does not wait for this: it gives footage either way.

## Recording (light lane: Sonnet 5.5, medium)

Run from the repository root. `D` below is `../showcase/play-YYYYMMDD` with the day's date (outside git, like
`../showcase/play-20261210`).

1. Free space on D: must be at least 50 GB (2026-12-10: 250 GB free; a 15-minute take is about 4 GB, 3.7 and
   4.2 GB on 2026-12-10). Less: stop and report.
2. The user starts the game through MO2 and brings its window to the front. Nothing may cover the window.
3. Test take: `python tools/capture_clip.py rec D/test 10 --exe FalloutNV.exe`, then
   `python tools/capture_clip.py check D/test.mkv`. Expected: `D/test.mkv`, `D/test.json` and a non-empty
   `D/test.audio.raw`. If any is missing, or `check` reports a problem: stop and hand up to the middle lane.
   (The 2026-12-10 folder holds no `.audio.raw` although its `.json` files name them; whether they were deleted
   later or never written is not known.)
4. Takes, one after another, N = 1, 2, ...:
   `python tools/capture_clip.py rec D/takeN 900 --exe FalloutNV.exe --stop-file D/STOP`
   After each take: run `check` on it and write its start time, length and size to `D/takes.md`.
5. Moments: when the user names a moment in chat ("good fight now", "rival came back"), write the PC time, the
   take and the user's words to `D/moments.md`.
6. End: when the user says they will stop, create `D/STOP` first and wait for the recorder's stop beeps; only then
   does the user quit the game. (A take whose game was closed first wrote no `.json`; MODLOG, line 6495.)
7. Copy `NVCombat.log` from the game folder (beside `FalloutNV.exe`) to `D/`. Not found: report, do not search
   elsewhere.
8. Report: the takes with lengths and `check` results, the moments file, free space left. Upload nothing.

Do not touch: the game's files, the modlist, the plugin, `NVCombat.ini`, anything in the repository except a
MODLOG entry naming the folder and the takes.

## After the design (middle lane: Opus 5.5, high)

- Footage prep: mux each take (`um video mux`), contact sheets, a list of usable moments with take and time,
  using `D/moments.md`. Targeted takes for the shot list's gaps, recorded the same way.
- Script package as the skill describes: draft v1 in the Rocket register, LLM review package, v2, master,
  prompter (`[ PAUSE ]` markers, no em dashes or ellipses), VS Code guide for the code shown, diagrams with
  `hex_brand.py`.
- Arca records the studio parts and the voice-over and edits in Resolve; an edit map when Arca asks for one.
- Release package after the render (upload texts, Shorts prompt), then the Nexus Videos link. Nothing is uploaded
  or posted without Arca's approval.
