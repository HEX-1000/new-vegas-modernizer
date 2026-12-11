# HEX 1000 episode plan: NVCombat

Written 2026-12-10 (middle lane, Opus 5.5). The design, the shot list and the middle lane's steps were decided
on 2026-12-10 (heavy lane, Fable 5.2). Replaced, not appended to, when the plan changes.

## Decided

- A HEX 1000 episode about NVCombat (YouTube, the HEX 1000 channel, 2026-12-10 evening), linked from the Nexus
  Videos tab. This reverses the afternoon rule of 2026-12-10 (no YouTube for this project).
- HEX 1000 format and pipeline: the `hex1000-episode-package` skill and
  `D:\Videos\Hex1000\HEX1000_project_custom_instructions.md` (Studio opens, tiered proof, Studio closes on AI;
  draft, LLM review, master, prompter; diagrams in the brand; Arca edits in DaVinci Resolve).
- The narrator's lines are in the Rocket register, as in Arca's other episodes. Reference:
  `D:\Videos\Hex1000\Rocket Racoon vocabulistics.txt` (film subtitles: a register to write in, never lines to
  quote or reuse).
- Footage: a long play session by Arca on a pad, with the current character (Dustin; Arca, 2026-12-10, no new character); Claude records it.
- The design below: a special with the ID S01, one question taught in three steps and an AI part, a shot
  list, no generated clips.
- Arca's answers of 2026-12-10 to the design's three open points: a new Mafia clip is recorded for the
  measurement part (the game is installed); the episode's timeline is 60 fps; the folder takes whichever
  number is next.

## The episode's design (decided 2026-12-10, heavy lane)

### ID, folder, series

- A special, outside Series A and B. ID `S01`. Series A is a ladder toward the model and its next rungs are
  promised (A08's script names attention as A09 and the tokenizer as B10); Series B is Python. This episode
  adds no rung. It uses what Series A taught (bytes, instructions, the call, the process) on a real program.
- Folder `D:\Videos\Hex1000\<n> - Game Modding\remastered\`, where n is the next free number when the folder
  is made (18 on 2026-12-10). Arca, 2026-12-10: whichever number is next.
- File names as the skill gives them, with `S01` and `game_modding`:
  `S01_game_modding_remastered_draft_v1.md`, `S01_game_modding_LLM_review_package.md`,
  `S01_game_modding_remastered_master.md`, `s01_game_modding_prompter.txt`, `S01_VSCode_Guide.md`,
  `s01_windows_check.py`. Demo file `D:\Projects\HEX 1000\game_modding.py`. Diagram footer
  `HEX 1000 · GAME MODDING`.
- `HEX1000_status.md` gets the episode, under a heading of its own for specials. Claude Code cannot write
  that file (it is in the claude.ai project), so Arca pastes this line:
  `S01 Game Modding (NVCombat special): designed 2026-12-10, footage being recorded; plan:
  new-vegas-modernizer/docs/video-plan.md; folder: the next free number (18 today).`

### What it teaches

One question: how do you change a program when nobody gave you its source code? The answer comes in three
steps, each deeper than the one before, each proved in the game:

1. A setting is a number at an address. Write the number and the camera moves.
2. A call is five bytes. Change four of them and the game calls your function, which then calls the game's.
3. Read the code itself. New Vegas holds group tactics that it never runs, behind a switch built as off and
   a comparison written the wrong way round.

Then the AI part: who did the reading and the writing (Claude, in Claude Code), who set the goals and judged
every result (Arca, by playing), and the language model that was measured as the enemies' brain and not
used.

The mod is the proof, not the subject. A feature is on screen only when it proves a step. Out of the
episode: an install guide, a tour of the INI's sections, the modlist, and the repository's other parts
(flashlight, glove, Pip-Boy clock, aim assist, pad tap, the two fixes).

Each step shows three things in this order: a Python model of the idea that runs on the recording machine
(the channel's viewers read Python, and the check script can run it), the real lines of the plugin, and the
game. Line numbers below are as read on 2026-12-10; step M3 checks each before it is used.

### ROOKIE: a number at an address

- Idea: the game keeps its settings as numbers at fixed addresses in its own memory. A DLL loaded into the
  same process can write them.
- Python model: a `bytearray` as memory; `struct.pack_into("<f", mem, addr, 55.0)`; the four bytes printed
  in hex; read back as 55.0.
- Real code, `plugin/src/main.cpp`: the entry points and the version check (`NVSEPlugin_Query`,
  `NVSEPlugin_Load`, 7094 to 7102; runtime 1.4.0.525 in `engine.h` 16); `WriteRest` (1805), which writes the
  side, height and distance settings once per camera frame (`fOverShoulderPosX` at 0x011CDC5C and the others,
  `engine.h` 63 to 78); `CheckSettings` (1179), which reads `NVCombat.ini` again when the file's write time
  changes, checked every half second.
- Game: G01, G02, G03, and G19 for the measurement.
- Where the numbers came from (studio, or over D03 and G19): recordings of Mafia: Definitive Edition, measured
  from the picture. The new clip (G19) is measured on screen with `tools/measure_clip.py`, and the number
  said is the one that run prints. Background points tracked through a full turn give the field of view; the growth of a facade
  gives the aim times (`reference/mafia-de-measurements.md`). Then Arca played with the measured view and
  changed it: "65 looks bad", "90 clearly looks better" (`docs/camera-design.md` 92), later 85, then 81
  (`MODLOG.md`, the entries of 2026-12-09). A reference gives a starting value; the play test decides.

### INTERMEDIATE: a call, redirected

- Idea: a call instruction is the byte E8 and a four-byte distance to the function. Write a new distance
  and the call lands in the DLL. The hook does its work, then calls the function the game meant to call.
- Python model: wrapping a function while keeping the original (`original = game.set_fov`). First the clumsy
  way: the wrapper never calls the original, so another mod's wrapper is lost. Then chained. Then the
  distance as arithmetic, `hook - (site + 5)`, with the real addresses.
- Real code, `main.cpp`: `Chain` (5162 to 5187) refuses a place that is not a call or that calls an
  unexpected game function, keeps the old target, and logs "patched, chained to it" when the old target is
  another plugin's; `VirtualProtect` before the write. `FovHookA` (2246 to 2252) and its install line (5912);
  the place 0x0094AF2E in the camera update and the function 0x00C52020 (`engine.h` 21, 25).
- Game: G04 (the aim camera is this hook at work: the field of view changes over 0.154 s in and 0.275 s
  out, Mafia's measured times), G05. Movement is the second proof, with one glance at the code (the two
  speed formula calls, 0x885B88 and 0x885D24, `docs/movement-design.md`): G06, G07.
- Error first: the wrapper that forgets the original.

### ADVANCED: the code was already there

- Facts (`docs/feature-plan.md` 3796 to 3830, read in the 1.4.0.525 image on 2026-12-01): every combat group
  can run one of four strategies (fall back, advance, flank, ambush), picked every 5 s. The pick returns
  "none" while the INI setting `bDisableCombatGroupStrategies` is not 0, and the exe builds that setting as
  1; no INI of the game names it. Behind the switch, flank and ambush could not start anyway: their start
  tests need the highest detection level any member has of its target, and the function that fills it
  compares the wrong way round (`if (v < max) max = v`, with max started at the lowest integer), so the
  value never changes.
- Python model: that loop over three detection levels; it prints -2147483648. One character changed, and it
  prints 87, the level in the log when the first flank started (feature-plan 3943 to 3946).
- Real code: `[Squad] bEnable` holds the engine's setting at 0. `bFlank` stands at the one call that reads
  the faulty value and gives the start test the real one (places 0x9908FB and 0x990C7A); the faulty function
  is left alone. `plugin/test/engine_model.h` has the start rules as code. Version 23: the engine's pick
  cannot read a group with the player in it (it reads a combat controller the player does not have), which
  crashed a fight with two teammates (`MODLOG.md` 8718; feature-plan 4218 to 4258); the plugin leaves such a
  group out.
- Game: G08, G09, G10, G11. What was built on top, shortly: G12, G13, G14.
- Error first, as an experiment made for the episode: the switch alone (G09: strategies run, nobody
  flanks), then the comparison, then the fix (G10). In the project's history the switch and the comparison
  were found in the same reading, before any fight. The script does not tell it as a surprise that happened.

### AI PAYOFF: who did the reading

The swagger drops here, as the register asks. Beats:

1. How the layer was found. The exe on disk is encrypted (the Steam stub), so the image was copied out of the
   running game (`tools/fnv_mem.py`), and the class names in its type information
   (`CombatGroupStrategyFallBack`, `CombatGoalFlank`) named what was there (`MODLOG.md` 8614).
2. The loop. Arca sets the goal and plays; the recording and `NVCombat.log` are measured; Arca's verdict
   decides. On screen: a review video built for a verdict (G15) and the FOV entries of 2026-12-09 (90, then
   85 "just as I want", then 81).
3. The numbers, printed by commands on screen (G17): 244 handoff files from 2026-11-22 to 2026-12-09, plugin
   version 37, 12,529 lines in `plugin/src`, 12,382 in `plugin/test`, 159 Python tools.
4. The model that was not used. Arca's idea: a local model as the enemies' brain. Measured, not built
   (feature-plan 4634 to 4646, 4756): `qwen3.5:4b`, 653 tokens in, about 42 out, 1.05 to 1.10 s per plan on
   the GPU, 13.9 to 14.2 s on the CPU; one state run ten times at temperature 0.4 gave the man at 35 % health
   four different orders. The code that plans in time was already in the exe.
5. What the AI did not do: play. Cover (F5) and the unpaused Pip-Boy (F4) were dropped by Arca.

Studio close, the meaning: a language model read machine code and wrote the patches, and it had no way to
tell whether the game was better. That judgement came from play, every time. The closing line connects the
topic to LLMs, as the channel's rule asks; its wording is the script's.

### On screen

- Diagrams with `hex_brand.py`, 1920x1080:
  D01 two programs in one memory (FalloutNV.exe, xNVSE, NVCombat.dll; the settings; the code).
  D02 the camera's numbers, top and side view (side 55, height -22, distance 100, FOV 81), with the game's
  own values beside them (the log names the originals, `main.cpp` 1817 to 1819).
  D03 from a recording to a number (points tracked through a turn; the facade's growth; 81.5 degrees, 0.15 s
  in, 0.275 s out).
  D04 the call before and after (the five bytes at 0x0094AF2E).
  D05 chained hooks (the game's call, another plugin's hook, NVCombat's hook, the game's function), with the
  log line.
  D06 the squad layer (the pick every 5 s, the four strategies in the order they are tried, the switch, the
  comparison marked).
  D07 the flank from above, drawn from the squad log of the take that is shown (G10).
  D08 the loop (goal, read and write, build with the host tests, play, recording and log, measure, verdict).
  D09 the timeline: versions 7 to 37 by date with what each added (`plugin/README.md`, the version headings).
  D10 the model that was not used (beat 4's numbers).
- The AI payoff has its two visuals in D08 to D10.
- Tier cards and micro-indication cards as in every episode, one micro card per VS Code block.
- RECALL candidates: A01 (hex bytes), A03 (instructions), A04 (the call and the return), A05 (the process
  and its memory), A06 (source becomes machine code), B08 (a function is a value), B06 or B07 (the
  comparison in the loop), A08 (a model reads tokens). Only episodes live at the upload, checked against
  `HEX1000_status.md`, and only where the earlier episode explains the step.
- No Magnific plan and no generated clip. The episode's claim is that all of it is real; the footage and the
  logs carry it.

### Claims the script must hold to

- "The game never runs it" is right for the game as shipped and for this modlist. "Nobody ever switched it
  on" is not known: the GECK wiki lists the setting with its default 1, and a web search on 2026-12-01 found
  no account of a game played with it at 0 (feature-plan 3845 to 3847). Why it shipped off was not read
  (feature-plan 3848); the script does not guess.
- The comparison and the switch are "as read in the 1.4.0.525 image".
- FOV: the INI's 81 is the game's own number and is 97.4 degrees wide at 16:9. Mafia's measured 81.5 degrees
  is the picture's width and equals the game's number 65. The two are never called the same.
- Mafia's numbers are measurements of the picture, not values read from the game. No Mafia clip of the
  project survives (`reference/DELETED.md`); G19 is a new recording, shown without the game's sound. If its
  measured values differ from the old ones, the fact sheet holds both and the script says the new ones.
- The five bytes at 0x0094AF2E: `E8 ED 70 30 00` is arithmetic from the two addresses in `engine.h`; it is
  checked against the image or `NVCombat.log` before it is shown.
- The count of patched places: 52 is the count of `Chain` entries in the source, an upper bound. The number
  on screen is the one in the recorded session's `NVCombat.log`.
- Who made it, in the README's words: the code, the tools and the documents were written by Claude in Claude
  Code (Fable 5.2, Opus 5.5, Sonnet 5.5) under the author's direction; the author set the goals, made the
  decisions and played every in-game test.
- Dates: first handoff 2026-11-22, version 37 on 2026-12-07, release 0.37.0 on 2026-12-10. Version 1's date
  is not recorded.
- Played only inside the FNV Wild Card list (239 plugins).
- The notices' texts are quoted exactly as the game shows them.
- Modern Camera (xNVSE) 2.1 is credited in the description (`plugin/THIRD_PARTY.md`).
- Not NVCombat's, so never shown as its work: sprint (Enhanced Movement), bullet time (JAM), the bash, aim
  assist and pad tap (other parts of the repository), the flashlight, the HUD, the weapons.
- New Vegas's release year (2010) is from memory; check it before "sixteen years" is said.

## Shot list

Sources: F is free play (no setup; Arca does it while playing), T is a targeted take (step M2 writes its
order), X is a capture that exists. "Must" shots are needed for the tier's proof; "want" shots have the
fallback named.

| ID | Tier | What must be seen | Source | |
|---|---|---|---|---|
| G01 | ROOKIE | The game's own third-person camera: walk 5 s, stop, draw, aim, three shots at a fixed target | T, `[Camera] bEnable = 0` | must |
| G02 | ROOKIE | The same save, path and target with the release values | T | must |
| G03 | ROOKIE | Live tune: the character stands, nobody touches the pad, the camera moves as `fRestSide` goes 55, 0, 110, 55 and `fRestFOV` 81, 65, 90, 81, one change every 3 s; the time of each change written down | T | must |
| G04 | INTERMEDIATE | Aim in and out, five slow cycles with a pistol and five with a rifle at a target about 10 m away; one shoulder swap | T or F4 | must |
| G05 | INTERMEDIATE | The aim camera in power armor beside the jumpsuit | X, `reference/wildcard/p1/p1_clips.mp4` | want; else left out |
| G06 | INTERMEDIATE | Start and stop seen from the side: run 3 s, let go, stand; `[Weight] bEnable` 0, then 1 | T; else X `reference/fnv/probe/move/m1/review/M1_review.mp4` | must |
| G07 | INTERMEDIATE | The camera still, the character runs a circle and a line left and right; `[Turn] bEnable` 0, then 1 | T; else X `reference/wildcard/s3b/review/S3b_review.mp4` | must |
| G08 | ADVANCED | One fight with the layer off (`[Squad] bEnable = 0`): four or more gunmen of one gang in the open against a player who stays in one place, filmed from above | T | must |
| G09 | ADVANCED | The same fight with the switch on and the comparison not worked round (`bEnable = 1`, `bFlank = 0`): strategies run, nobody flanks | T | want; else the squad log's line with the engine's value |
| G10 | ADVANCED | The same fight with the release values: two men go round on opposite sides | T; X candidates `reference/wildcard/f3/step6b/review_step6.mp4`, `play-20261210/take2.mkv` at 336 s | must |
| G11 | ADVANCED | The notice "They are moving to flank you." in the player's own view | X `play-20261210/take2.mkv` 336 s; F6 | must |
| G12 | ADVANCED | Outnumbered men give way and a group falls back | X `review_step6.mp4` from 27 s; F7 | want |
| G13 | ADVANCED | The notice that a man got away ("... This is not over.") | X `take2.mkv` 338 to 351 s; F7 | must |
| G14 | ADVANCED | The rival's return: his name on screen, his men with him | T from F7's save, or the lab way of `reference/wildcard/f7/take35/results.md`; F8 | want; else G13's notice and one sentence |
| G15 | AI PAYOFF | A review video as Claude built it for a verdict, labels on | X `reference/wildcard/p4/v19/p4v19_review.mp4` or `M1_review.mp4` | must |
| G16 | AI PAYOFF | `NVCombat.log` of the recorded session: the patched places with their owners, and the exit line with the camera frames and the faults | VS Code, from the copy in `D` | must |
| G17 | AI PAYOFF | The handoff folder and `MODLOG.md` scrolled; the counts printed by commands | VS Code | must |
| G18 | open, studio cover | Travel and one clean fight (F1, F2) | F | must |
| G19 | ROOKIE | Mafia: Definitive Edition in Free Ride: a slow full camera turn at rest, then five aim cycles with a pistol, as the clips M01 and M02 were (`reference/mafia-de-measurements.md`) | T, Arca's copy; `tools/mafia_drive.py` sends the input; the game's music and radio off | want; else D03 alone |

The X paths are under `D:\Projects\New Vegas Mods\showcase\`.

### Free play (what Arca does while playing; no setup)

- F1. Travel: 10 s or more of walking or running in third person with the camera left alone, in three
  different places.
- F2. One fight from first sight to the last shot with no menu opened; hold the aim for a second before the
  first shot.
- F3. A sneak approach and an aim from behind cover, the stealth indicator in view.
- F4. Aim in and out slowly a few times with a pistol and with a rifle; swap the shoulder once.
- F5. From a run let go of the stick, stand a second, run again. Run a circle while the camera stays still.
- F6. Three or more human enemies in the open: stay in one place for a minute if it is safe, so a flank can
  start. Say "flank" in chat when the notice shows.
- F7. When a man runs, let him go. Say "got away" when the notice shows, and make a named save right after
  (`S01 rival 1`, 2, ...), so his return can be filmed later.
- F8. When a rival comes back, say "rival".
- F9. Sprint 5 s in a straight line. With power armor on, aim once.

### Rules for every take meant for the episode

- Sound: in the game's audio settings, Radio 0 and Music 0. Radio songs are licensed recordings and bring
  Content ID claims, and the channel takes music only from its YouTube Audio Library folder. Effects and
  voices stay on.
- No console and no pause menu inside the part of a take that is kept.
- A pair (G01 and G02, G06, G07, G08 to G10) uses one save, place, hour, weapon and outfit; only the named
  key differs.
- 1920x1080 at 60 fps, as the recorder is set. The episode's timeline is 60 fps too (Arca, 2026-12-10).

## Recording (light lane: Sonnet 5.5, medium)

Run from the repository root. `D` below is `../showcase/play-YYYYMMDD` with the day's date (outside git, like
`../showcase/play-20261210`).

1. Free space on D: must be at least 50 GB (2026-12-10: 250 GB free; a 15-minute take is about 4 GB, 3.7 and
   4.2 GB on 2026-12-10). Less: stop and report.
2. The user starts the game through MO2 and brings its window to the front. Nothing may cover the window.
   Show the user "Free play" and "Rules for every take" above before the first take.
3. Test take: `python tools/capture_clip.py rec D/test 10 --exe FalloutNV.exe`, then
   `python tools/capture_clip.py check D/test.mkv`. Expected: `D/test.mkv`, `D/test.json` and a non-empty
   `D/test.audio.raw`. If any is missing, or `check` reports a problem: stop and hand up to the middle lane.
   (The 2026-12-10 folder holds no `.audio.raw` although its `.json` files name them; whether they were deleted
   later or never written is not known.)
4. Takes, one after another. The recorder writes over a file of the same name, so N starts one above the
   highest take number already in `D` (`../showcase/play-20261210` holds take1 and take2 of the afternoon:
   a session on that day starts at take3):
   `python tools/capture_clip.py rec D/takeN 900 --exe FalloutNV.exe --stop-file D/STOP`
   After each take: run `check` on it and write its start time, length and size to `D/takes.md`.
5. Moments: when the user names a moment in chat ("flank", "got away", "rival", "good fight now"), write the
   PC time, the take and the user's words to `D/moments.md`.
6. End: when the user says they will stop, create `D/STOP` first and wait for the recorder's stop beeps; only then
   does the user quit the game. (A take whose game was closed first wrote no `.json`; MODLOG, line 6495.)
7. Copy `NVCombat.log` from the game folder (beside `FalloutNV.exe`) to `D/`. Not found: report, do not search
   elsewhere.
8. Report: the takes with lengths and `check` results, the moments file, free space left. Upload nothing.

Do not touch: the game's files, the modlist, the plugin, `NVCombat.ini`, anything in the repository except a
MODLOG entry naming the folder and the takes.

## After the design (middle lane: Opus 5.5, high)

- M1. Footage prep. Mux each take (`um video mux`), contact sheets, and `D/usable.md`: the usable moments
  with take and time, from `D/moments.md` and the sheets, each with the shot ID it can serve. The X captures
  are checked the same way. Check: every ID of the shot list has a line saying covered, partly or missing.
- M2. The take order for what is missing: `docs/video-take-order.md`, in the form of
  `docs/f3-step8-take-order.md`. Per take: the save, the INI keys and values, the console lines, what the
  user does, the length, what the frame must show, and the stop rule. The squad fights (G08 to G10) reuse
  the lab fight of F3's step 3 (feature-plan 3922 to 3957) with `[Squad] bLog = 1`; the first take tries the
  free camera (`tfc`) with NVCombat on, and the order says what follows if it gives no free view. INI changes
  go through `tools/nvc_ini.py`; before the first one the INI is copied to `D/NVCombat.ini.before`, after
  the last take it is copied back and the two files' sha256 are compared. This is the one exception to the
  recording's "do not touch `NVCombat.ini`". The Mafia take (G19) is in the same order, recorded with
  `tools/capture_clip.py` and `tools/mafia_drive.py` the way M01 and M02 were. The light lane runs the order;
  the user plays where it says.
  Check: after the takes, M1's list has no "missing" among the must shots.
- M3. The fact sheet, `S01_fact_sheet.md` in the episode folder: every number, address, quoted line and
  log line the script will use, with its source (file and line, or the command) and the value as checked on
  that day. It starts from "Claims the script must hold to". `game_modding.py` and `s01_windows_check.py`
  run every Python block on the recording machine. Check: the check script's output is saved beside it.
- M4. The script package as the skill describes: draft v1 in the Rocket register, the LLM review package,
  v2, the master, the prompter (`[ PAUSE ]` markers, no em dashes or ellipses), the VS Code guide for the
  code shown, the diagrams D01 to D10. Check: every number in the master is in the fact sheet.
- M5. Arca records the studio parts, the voice-over and the VS Code shots, and edits in Resolve on a timeline
  made at 60 fps; an edit map when Arca asks for one.
- M6. The release package after the render (upload texts, Shorts prompt), then the Nexus Videos link. Nothing
  is uploaded or posted without Arca's approval.

Not to be touched for the episode: the plugin's code and the 0.37.0 release, the modlist, the saves (new
named saves only), the decisions above. If a shot cannot be filmed as written, the shot changes, not the mod.
A fault of the mod seen while filming gets a MODLOG entry and is handled outside the episode.

Back to the heavy lane: if two tries at the squad pair (G08, G10) show no difference that a viewer can see,
or if the review models agree that the three steps do not carry the episode.
