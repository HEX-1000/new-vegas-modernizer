# HEX 1000 episode plan: NVCombat

Written 2026-12-17 (heavy lane, Fable 5.2); changed 2026-12-19 (heavy lane, Fable 5.2) after the free play footage
was mapped (`docs/s01-footage-map.md`): "Decided 2026-12-19", the shot list and steps 1 to 3. Changed again the
same day (heavy lane, Fable 5.2) after sitting 3 and Arca's request for no flight
(`docs/nvcombat-no-flee-request.md`): "Decided 2026-12-19, after sitting 3" (12 to 15), the shot list's G08 to
G12, steps 2 and 3, "Not to be touched".
It replaces the plan of 2026-12-10 (`git show 1c92d4a:docs/video-plan.md`):
that plan's character (Dustin), its recordings and every existing capture it named were deleted on 2026-12-12
(`MODLOG.md`, that day's entry), and the played profile changed after it (`docs/modern-into-needs-on.md`).
Replaced, not appended to, when the plan changes. Lines marked (Claude) are the heavy lane's choices without
Arca's word yet; Arca's word overrules them.

## Decided

### Kept from 2026-12-10 (Arca)

- A HEX 1000 episode about NVCombat on the HEX 1000 YouTube channel, linked from the Nexus Videos tab.
- HEX 1000 format and pipeline: the `hex1000-episode-package` skill and
  `D:\Videos\Hex1000\HEX1000_project_custom_instructions.md` (Studio opens, tiered proof, Studio closes on AI;
  draft, LLM review, master, prompter; diagrams in the brand; Arca edits in DaVinci Resolve).
- The narrator's lines are in the Rocket register. Reference: `D:\Videos\Hex1000\Rocket Racoon vocabulistics.txt`
  (film subtitles: a register to write in, never lines to quote or reuse).
- Arca plays on a pad, Claude records and picks.
- A special with the ID S01; a new Mafia clip is recorded for the measurement part; the episode's timeline is
  60 fps; the folder takes whichever number is next. No generated clips.

### Decided 2026-12-17 (heavy lane; 1 and 2 confirmed by Arca the same day)

1. **The footage is the character Arca, continued from `Save 14   Arca  Novac  08 10 57`, in the frozen profile
   `[NoDelete] MU Hardcore Performance Needs On`. No new game.**
   - Arca is the character the user started for the video (`MODLOG.md` 2026-12-12: "starts a new character for
     the video"; the new game of 2026-12-16).
   - The save holds a rival who is due. Sitting 1's `NVCombat.log`
     (`reference/wildcard/modern-into-needs-on/sitting1/logs`): "Coral (band viper, female, guns), due on day
     15.03 (now 11.52)". The rival's return (G14) can be filmed from this save with no setup.
   - The same log has a flank notice shown in ordinary play (a group of 5, 4 with the flank role), so the third
     step's proof happens with this character where it stands.
   - A new game costs the road to that state again and gives the episode nothing: no shot needs the game's start.
2. **The finding joins the episode, in the AI part, as the loop's hard case. It is not put into the third
   step.** The finding is `docs/findings/list-empty-test.md`.
   - The third step's claim is about the game's own code. The finding is in another mod's patch; there it would
     give the step a second subject.
   - The AI part asks who read and who judged. The finding is the project's clearest case of it: the player's
     hand felt the fault on the pad, single starts blamed the wrong parts for a day, counted starts by script
     settled it, and it ended at one compare instruction.
   - It gives the AI part the visual it lost with the review video (the old G15), and evidence a viewer can
     check: the note is public.
   - It answers the third step's comparison with a second wrong comparison. The script may use the echo.
3. **The design S01 holds: one question, three steps, an AI part. The shot list changes.**
   - No existing capture survives, so every shot is new. G05 (power armor) and G15 (a review video) are out;
     G20 and G21 (the finding) are in.
   - The squad fights (G08 to G10) are a natural group loaded from a hand save, not the lab fight: its save
     `F3Lab` is gone, it ran in the copy profile, and it placed men by console.
   - The take order is written before the first recording (step 1), since nothing is left to look through first.
   - Moments are read from `NVCombat.log`, not typed into chat: the game runs full screen, an Alt-Tab stops it
     and the recorder records the screen.

### Decided 2026-12-19 (heavy lane, from `docs/s01-footage-map.md`; 5 holds Arca's two answers of that day)

4. **Free play is closed.** 25 takes are kept (`../showcase/play-20261217`, sittings 1 and 2, three game starts);
   no more free play is recorded for the episode. On film or in the logs: G11 (three notices), G13 (three
   messages), G14 (four returns), G16, G18's travel, the log part of G20.
5. **One controlled sitting is left. Arca said yes to both of its parts.**
   - The camera take, about 5 minutes, in place of block A. Two parts from a save `S01cam`. In the first nobody
     touches the pad: the camera goes to the game's own values and back, then the side and the field of view
     change (G03). In the second Arca aims five times with a pistol (G04).
   - The squad fights G08 and G10 from a save `S01gang`, with the walk there recorded, as the take order has
     them. Asked whether the pair should be taken or left out, Arca answered "çekilsin".
   - Out: G01 and G02 as walked pairs (the game's own camera is G03's first change), the movement pairs G06
     and G07, G04's rifle cycles, block C.
   - Why block A is cut to two parts: Arca chose natural play over the fixed saves on 2026-12-17 and again on
     2026-12-18, so the sitting holds only what free play cannot give. G03 is the first step's sentence as a
     shot ("write the number and the camera moves"). The movement pairs were second in the cut order.
6. **The third step has a proof from ordinary play.** take27 at 03:04 (start 2 of sitting 2, log 34234.490 s):
   `Flank's start test for group 0x88D9628C at frame 425047: the engine's value -2147483648, the highest
   detection level of 4 members 74, passed on 74`, then `strategy none -> flank` with two men in the flank
   role, and one frame later the notice in the player's view. The squad CSV of that start holds the fight's
   tracks. Nothing in it was staged. It is shown beside the pair G08 and G10, and it carries the step alone if
   the pair shows no difference a viewer can see (one try, or two if Arca wants the second): G08 and G10 are
   then dropped, and that does not come back to the heavy lane.
7. **G14 is take26, 06:20 to 06:40** (Lefty: the message with "And not alone", the player's shots, "Lefty is
   dead."; the kept part starts after the weapon menu closes). Alternate: take13, 04:12 to 04:36 (Coral, third
   person, the player in cover). Block C is not run: it costs four waited game days in Arca's own playthrough
   and up to two takes of 15 minutes, and in the five returns logged the rival was dead 7 to 39 s after he
   appeared, so a third try would most likely end the same way, before a meeting in view. If a rival returns
   on the controlled sitting's walk and is seen as a person before the first shot, that take replaces take26.
8. **The escort spawn fault is not fixed before the last take.** (`docs/s01-footage-map.md`, "The FAILED line of
   sitting 1": an escort base whose traits come from a leveled list fails `RivalSpawn`'s base check and its NPC
   stays in the world untracked; 2 of the 5 returns logged.) The controlled sitting is filmed with version 38,
   the release that the script and the log on screen name. The harm until then is one more hostile member of
   the rival's band 3500 to 7000 units behind the player, and the message stays true (no "And not alone"). The
   fix is the first item of version 39: `docs/feature-plan.md`, F7, "Open after 0.38.0".
9. **The rivals' quick deaths change no claim of the episode.** In three of the four returns on film the player
   fired no shot and the rival died 37 to 88 m away; the log does not name the killer. The rival is "built on
   top, shortly", not a step's proof, and the take shown (take26) ends with the player's shots. The script's
   rule is in "Claims the script must hold to". For the mod it is a finding about F7's design, recorded with
   the fault of 8.
10. **Steps 3 to 5 do not wait for the controlled sitting.** If Arca decides against it later, these stand in
    with no new heavy lane chat: for G03, third-person travel from free play and D02; for G04, a third-person
    aim from free play, with no aim FOV number said; for G08 and G10, take27 (6). The script's lines that
    depend on the sitting are marked in the fact sheet until it is done.
11. **G19 (the Mafia take) and G21 (the fault filmed) are not scheduled.** Both are wants with a fallback in the
    shot list. They are taken only on Arca's word (sittings 5 and 4 of the take order).

### Decided 2026-12-19, after sitting 3 (heavy lane; 12's last point and 13 hold Arca's answers of that day, the rest is Claude's until Arca says otherwise)

Sitting 3 gave the camera take (take29, take30) and one long fight with G08's keys (take32 to take37). Arca then
asked for a change of the mod: no flight in general combat (`docs/feature-plan.md`, F11).

12. **G10 is not filmed with version 38, and take32 to take37 are not G08.**
    - The pair's rules were not kept: no 60 s in one spot, three loads of `S01gang`, one fight over six takes.
    - In that fight 76 of 215 actors gave way to Arca's character, 75 of them before any hit (F11, "Decided",
      item 1). Flight, not the squad switch, decides what a viewer sees there, with the switch on or off.
    - Arca finds version 38's fights against this character not worth playing; a second sitting in them would
      be played for the camera only.
    - The third step is carried by take27 (Decided 6 and 10). take32 to take37 are not used in the episode:
      `[Squad] bEnable` was 0, which is not the release. Their logs (`fights/take32`, `logs/sit3-start1`) stay as
      F11's evidence. The video files stay for now (Arca, 2026-12-19) and are deleted when Arca and Claude call
      the episode's footage complete.
13. **The pair is taken with version 39, after version 39's play verdict (Arca, 2026-12-19: "çekelim").** It is
    the one shot that shows the switch off and on side by side in the game; take27 proves the step without it,
    so the pair is a want and nothing waits for it.
    - When: after Arca's yes to version 39 (`docs/feature-plan.md`, F11, "Version 39's take", item 5), in a
      sitting of its own or, on Arca's word, in the same game start right after that verdict.
    - How: the middle lane writes it into `docs/video-take-order.md` as a new sitting from the old items 3.6 to
      3.9: a new save `S01gang39` at a place of Arca's choice (four or more gunmen of one group in the open),
      the 60 s in one spot, G08 with `Squad.bEnable=0 Squad.bFlank=1`, G10 with both at 1, `F10.bNoGiveWay=1` in
      both, one take each; G09 and the free camera on Arca's word; the deaths rule of 3.7.
    - The fact sheet names the plugin version of every take, and the script says which version is on screen.
    - No difference a viewer can see (step 3, item 5): the pair is out, with no second try unless Arca asks.
14. **The episode's game takes with version 38 are complete** (free play, take30 for G03 and G04). The plugin's
    code is free for version 39 from now. Sitting 4 (G21) and sitting 5 (G19) stay on Arca's word; G21 does not
    depend on NVCombat's version, and after version 39's install it verifies against the freeze made then.
15. **G12 is out, and the script does not say that outmatched enemies flee.** That is version 38's behaviour and
    the release at the upload may no longer have it. G13 and G14 stand: a man who got away still becomes a rival
    in version 39, by another rule. If 0.39.0 is out at the upload, the description names the version filmed
    (0.38.0) and says that since 0.39.0 only a man who becomes a rival leaves a fight.

## The episode's design

### ID, folder, series

- A special, outside Series A and B. ID `S01`. It adds no rung to Series A; it uses what Series A taught (bytes,
  instructions, the call, the process) on a real program.
- Folder `D:\Videos\Hex1000\<n> - Game Modding\remastered\`, where n is the next free number when the folder is
  made (18 on 2026-12-17; the highest folder is `17 - Tokens Embeddings`).
- File names as the skill gives them, with `S01` and `game_modding`:
  `S01_game_modding_remastered_draft_v1.md`, `S01_game_modding_LLM_review_package.md`,
  `S01_game_modding_remastered_master.md`, `s01_game_modding_prompter.txt`, `S01_VSCode_Guide.md`,
  `s01_windows_check.py`, `S01_fact_sheet.md`. Demo file `D:\Projects\HEX 1000\game_modding.py`. Diagram footer
  `HEX 1000 · GAME MODDING`.
- `HEX1000_status.md` is in the claude.ai project, so Arca pastes this line under the heading for specials:
  `S01 Game Modding (NVCombat special): plan replaced 2026-12-17 (footage with the character Arca in the frozen
  profile; the Stewie's Tweaks finding in the AI part); take order next; plan:
  new-vegas-modernizer/docs/video-plan.md; folder: the next free number (18 on 2026-12-17).`

### What it teaches

One question: how do you change a program when nobody gave you its source code? The answer comes in three
steps, each deeper than the one before, each proved in the game:

1. A setting is a number at an address. Write the number and the camera moves.
2. A call is five bytes. Change four of them and the game calls your function, which then calls the game's.
3. Read the code itself. New Vegas holds group tactics that it never runs, behind a switch built as off and a
   comparison written the wrong way round.

Then the AI part: who did the reading and the writing (Claude, in Claude Code), who set the goals and judged
every result (Arca, by playing), the fault that play found and counting named, and the language model that was
measured as the enemies' brain and not used.

The mod is the proof, not the subject. A feature is on screen only when it proves a step. Out of the episode:
an install guide, a tour of the INI's sections, the modlist, and the repository's other parts (flashlight,
glove, Pip-Boy clock, aim assist, pad tap, the fixes).

Each step shows three things in this order: a Python model of the idea that runs on the recording machine, the
real lines of the plugin, and the game. The code is named below by function and symbol. Line numbers of
`plugin/src/main.cpp` are as read on 2026-12-17 (plugin version 38); the fact sheet (step 4) gives every line
number, address and value on the day it is used.

### ROOKIE: a number at an address

- Idea: the game keeps its settings as numbers at fixed addresses in its own memory. A DLL loaded into the same
  process can write them.
- Python model: a `bytearray` as memory; `struct.pack_into("<f", mem, addr, 55.0)`; the four bytes printed in
  hex; read back as 55.0.
- Real code, `plugin/src/main.cpp`: the entry points and the version check (`NVSEPlugin_Query` 7100,
  `NVSEPlugin_Load` 7108; the runtime 1.4.0.525 in `engine.h`); `WriteRest` (1810), which writes the side,
  height and distance settings once per camera frame (`fOverShoulderPosX` and the others, `engine.h`);
  `CheckSettings` (1184), which reads `NVCombat.ini` again when the file's write time changes, checked every
  half second.
- Game: G03, whose first change is the game's own camera beside the mod's; third-person travel from free play
  for the camera at work; G19 for the measurement if it is taken.
- Where the numbers came from (studio, or over D03 and G19): recordings of Mafia: Definitive Edition, measured
  from the picture. The new clip (G19) is measured on screen with `tools/measure_clip.py`, and the number said
  is the one that run prints (`reference/mafia-de-measurements.md` has the old ones). Then Arca played with the
  measured view and changed it: "65 looks bad", "90 clearly looks better" (`docs/camera-design.md`), later 85,
  then 81 (`MODLOG.md`, the entries of 2026-12-09). A reference gives a starting value; the play test decides.

### INTERMEDIATE: a call, redirected

- Idea: a call instruction is the byte E8 and a four-byte distance to the function. Write a new distance and
  the call lands in the DLL. The hook does its work, then calls the function the game meant to call.
- Python model: wrapping a function while keeping the original (`original = game.set_fov`). First the clumsy
  way: the wrapper never calls the original, so another mod's wrapper is lost. Then chained. Then the distance
  as arithmetic, `hook - (site + 5)`, with the real addresses.
- Real code, `main.cpp`: `Chain` (5167) refuses a place that is not a call or that calls an unexpected game
  function, keeps the old target, and logs "patched, chained to it" when the old target is another plugin's;
  `VirtualProtect` before the write. `FovHookA` (2251) and its install line (5917, `kSiteWorldFov` and
  `kSetCameraFOV` in `engine.h`).
- Game: G04 (the aim camera is this hook at work: the field of view changes over the aim-in and aim-out times,
  Mafia's measured ones), with a pistol. The movement proof (G06, G07) is out since 2026-12-19; the step is
  proved by the hook its code shows.
- Error first: the wrapper that forgets the original.

### ADVANCED: the code was already there

- How the layer was found, as the step's opening: the exe on disk is encrypted (the Steam stub), so the image
  was copied out of the running game (`tools/fnv_mem.py`), and the class names in its type information
  (`CombatGroupStrategyFallBack`, `CombatGoalFlank`) named what was there.
- Facts (`docs/feature-plan.md`, F3, "The engine's squad layer (2026-12-01, ...)"; read in the 1.4.0.525
  image): every combat group can run one of four strategies (fall back, advance, flank, ambush), picked every
  5 s. The pick returns "none" while the INI setting `bDisableCombatGroupStrategies` is not 0, and the exe
  builds that setting as 1; no INI of the game names it. Behind the switch, flank and ambush could not start
  anyway: their start tests need the highest detection level any member has of its target, and the function
  that fills it compares the wrong way round (`if (v < max) max = v`, with max started at the lowest integer),
  so the value never changes.
- Python model: that loop over the members' detection levels; it prints -2147483648. One character changed, and
  it prints the level of the flank that is on screen: 74 for take27's, where one log line holds both numbers
  (Decided 6).
- Real code: `[Squad] bEnable` holds the engine's setting at 0. `bFlank` stands at the one call that reads the
  faulty value and gives the start test the real one (sitting 1's log: "site 0x009908FB (the highest detection
  level in Flank's start test)"); the faulty function is left alone. `plugin/test/engine_model.h` has the start
  rules as code. Version 23 (`plugin/README.md`, "Version 23"): the engine's pick cannot read a group with the
  player in it, which crashed a fight with two teammates; the plugin leaves such a group out.
- Game: the proof from ordinary play (take27: the log line, G11, the tracks), then the pair G08 and G10 taken
  with version 39 (Decided 13), if it shows a difference. What was built on top, shortly: G13, G14.
- Error first: the Python model with the comparison as the exe has it, which prints -2147483648, then the one
  character changed. With the pair of Decided 13 it is also an experiment in the game: the switch alone (G09:
  strategies run, nobody flanks), then the fix (G10). In the project's history the switch and the comparison
  were found in the same reading, before any fight. The script does not tell it as a surprise that happened.

### AI PAYOFF: who did the reading

The swagger drops here, as the register asks. Beats:

1. The loop. Arca sets the goal and plays; the recording and `NVCombat.log` are measured; Arca's verdict
   decides. On screen: D08 and the FOV entries of 2026-12-09 in `MODLOG.md` (90, then 85 "just as I want",
   then 81).
2. The loop's hard case, the finding. This one did happen as a surprise, and the script tells it in the order
   it happened (`docs/modern-into-needs-on.md`, "State"; the note; `MODLOG.md` 2026-12-13 to 2026-12-15):
   - 2026-12-13: in a trial start Arca presses the draw button on the pad and the weapon never comes out.
   - The wrong turn, shown as one: for a day Claude judged single starts and blamed parts of the modlist (the
     30 files of one interface mod, then the controller set). Then one unchanged state gave a clean start and
     a locked one. A fault that comes by chance cannot be named by one start per state.
   - The count: a script with its own pad made the starts (103 rows in the 11 `starts.csv` files, counted
     2026-12-17). The counts cleared the suspects and pointed at a list: the player's list of animation files
     should hold 1317 entries and held 297 to 1151.
   - The cause: one instruction. Stewie's Tweaks 9.70 replaces the engine's "is this list empty" test at
     `0x8256D0` with an SSE compare. It reads two pointers as one double; when the second pointer lies from
     `0x7FF00000` to `0x7FFFFFFF` the double is a NaN, the compare reports it as equal to zero, and a full
     list is called empty.
   - Python model: `struct.pack("<II", item, next)` read back with `"<d"` prints `nan`; a ten-line model of
     `comisd` and `sete` (the three flags written out) answers "empty" for a list with an item in it.
   - The fix: the right 9 bytes written over the 11, with no hook. It is the first step's idea again, bytes
     at an address. Then the player's list was whole in 15 of 15 starts.
   - Said plainly: the test is right in Stewie's Tweaks 10.05, the current version; the modlist ships 9.70;
     the list's makers have the report; the note is public.
   - Game and screen: G20, G21, D11.
3. The numbers, printed by commands on screen (G17): the handoff files (297 on 2026-12-17, the first of
   2026-11-22), the plugin's version (38), the lines in `plugin/src` and `plugin/test`, the count of Python
   tools. The numbers said are the ones the commands print on the recording day.
4. The model that was not used. Arca's idea: a local model as the enemies' brain. Measured, not built
   (feature-plan, search `qwen3.5:4b`): 653 tokens in, about 42 out, 1.05 to 1.10 s per plan on the GPU, 13.9
   to 14.2 s on the CPU; one state run ten times at temperature 0.4 gave the man at 35 % health four different
   orders. The code that plans in time was already in the exe.
5. What the AI did not do: play. Cover (F5) and the unpaused Pip-Boy (F4) were dropped by Arca.

Studio close, the meaning: a language model read machine code and wrote the patches, and it had no way to tell
whether the game was better. That judgement came from play, every time; the fault in beat 2 was felt by a hand
on a pad before any log showed it. The closing line connects the topic to LLMs, as the channel's rule asks; its
wording is the script's.

### On screen

- Diagrams with `hex_brand.py`, 1920x1080:
  D01 two programs in one memory (FalloutNV.exe, xNVSE, NVCombat.dll; the settings; the code).
  D02 the camera's numbers, top and side view (side, height, distance, FOV as the INI has them), with the
  game's own values beside them (the log names the originals).
  D03 from a recording to a number (points tracked through a turn; the facade's growth).
  D04 the call before and after (the five bytes at the FOV site).
  D05 chained hooks (the game's call, another plugin's hook, NVCombat's hook, the game's function), with the
  log line.
  D06 the squad layer (the pick every 5 s, the four strategies in the order they are tried, the switch, the
  comparison marked).
  D07 the fights from above, drawn by `tools/wc_f3_squad.py` from the squad CSVs of the takes that are shown:
  take27's flank, and G08's tracks beside G10's if the pair of Decided 13 is taken.
  D08 the loop (goal, read and write, build with the host tests, play, recording and log, measure, verdict).
  D09 the timeline: versions 7 to 38 by date with what each added (`plugin/README.md`, the version headings).
  D10 the model that was not used (beat 4's numbers).
  D11 two pointers read as one double: `item` and `next`, the sign, exponent and mantissa bits, the window
  `0x7FF00000` to `0x7FFFFFFF`, and the 11 bytes beside the 9.
- Tier cards and micro-indication cards as in every episode, one micro card per VS Code block.
- RECALL candidates: A01 (hex bytes), A03 (instructions), A04 (the call and the return), A05 (the process and
  its memory), A06 (source becomes machine code), B08 (a function is a value), B06 or B07 (the comparison in the
  loop), A08 (a model reads tokens), and for the finding the episode in folder 8 (Stack vs Heap). Only episodes
  live at the upload, checked against `HEX1000_status.md`, and only where the earlier episode explains the step.
- No Magnific plan and no generated clip. The episode's claim is that all of it is real; the footage and the
  logs carry it.
- If Arca asks for a shorter episode, the cut order is (Claude): D09, beat 3's numbers (the movement proof and
  G12 are already out). The three steps, the finding and beat 4 stay.

### Claims the script must hold to

- "The game never runs it" is right for the game as shipped and for this modlist. "Nobody ever switched it on"
  is not known: the GECK wiki lists the setting with its default 1, and a web search on 2026-12-01 found no
  account of a game played with it at 0. Why it shipped off was not read; the script does not guess.
- The comparison and the switch are "as read in the 1.4.0.525 image".
- FOV: the INI's number is the game's own number, and 81 is 97.4 degrees wide at 16:9. Mafia's measured 81.5
  degrees is the picture's width and equals the game's number 65. The two are never called the same. The aim
  FOV said for G04 is the one `tools/fov_watch.py` reads in that take (open since Part 2: `GetWeaponSightFOV`
  gave 60 against 65 for the 9mm). It is one pistol's value, and with no G04 take no aim FOV number is said.
- G03's first change is called "the game's own values, written back", not "the mod switched off": the plugin
  stays loaded and its other parts run.
- Mafia's numbers are measurements of the picture, not values read from the game. No Mafia clip of the project
  survives (`reference/DELETED.md`); G19 is a new recording, shown without the game's sound. If its measured
  values differ from the old ones, the fact sheet holds both and the script says the new ones.
- The five bytes at the FOV site are arithmetic from the two addresses in `engine.h`; they are checked against
  the image or `NVCombat.log` before they are shown.
- The count of patched places on screen is the one in the recorded session's `NVCombat.log`.
- Who made it, in the README's words as they stand on the day: the code, the tools and the documents were
  written by Claude in Claude Code under the author's direction; the author set the goals, made the decisions
  and played every in-game test.
- Dates: first handoff 2026-11-22, version 37 on 2026-12-07, release 0.37.0 on 2026-12-10, version 38 on
  2026-12-15, release 0.38.0 on 2026-12-17. Version 1's date is not recorded.
- Played only inside the FNV Wild Card list (239 active plugins).
- The notices' texts are quoted exactly as the game shows them.
- G08 to G10, if taken (Decided 13), are a test made for the episode with version 39: the player holds one spot
  on purpose. If `tgm` was typed for them, the fact sheet says so and the script calls the fights a test.
  take27's flank is ordinary play with version 38, and the script says which of the two is on screen.
- Versions: every game take on film is version 38 (release 0.38.0) unless the fact sheet names another for it.
  The version G17's command prints is the source's on the recording day and may be higher; where the script
  says a version beside footage, it is the footage's.
- Flight: the script does not say that enemies give way when outmatched (Decided 15). A man who leaves a fight
  is told only as the start of a rival, as take27's notice shows it.
- The detection level the Python model prints is the one in the `Flank's start test` log line of the flank on
  screen. The members' levels in the model's list are the `det` column of that start's squad CSV at the line's
  frame if their highest agrees with the line; else the list is called an example.
- Rivals: the script says what the take shows. A man who got away is given a name and a record in the save and
  comes back days later; the game says so in the corner; in take26 the player shoots him. Never that a rival
  reaches, hunts down or fights the player, and never "every time". If a count is said, it is the fact sheet's:
  five returns in three game starts, each rival dead 7 to 39 s after he appeared, the player's shots seen in one
  of the four on film, two escorts that failed to join (Decided 8). The escort is named only by the message's
  words.
- The finding, only as the note has it:
  - Measured in one copy of FNV Wild Card 5.8 with five more interface mods; an unchanged profile of the list
    was not tested. With those mods the list was short in 6 of 6 starts; without them in 0 of 6 and, in an
    earlier count, 1 of 9.
  - The fault is in Stewie's Tweaks 9.70 with `[Inlines] bMisc` on, and not in 10.05. Never "Stewie's Tweaks
    is broken" and never "the list is broken". lStewieAl is named with the version and with the fix.
  - "Whole in 15 of 15" is the 6 starts of N1 and the 9 of L3. The count of scripted starts is the one the
    fact sheet counts from the `starts.csv` files, with what each series asked; "about a hundred" only if that
    count supports it.
  - `comisd` sets ZF, PF and CF for an unordered pair and `sete` reads ZF alone. Python's `nan == 0.0` is
    False, so the Python model writes the flags out and never uses `==` on the NaN. The example pointer is a
    real `next` value from a `nodes` line of `MUAnimList.log` if one is found, else a value in the window
    named as an example.
  - Not known, and said so if the script touches it: which other lists were cut (the test has 939 callers),
    how often the fault comes in other setups, in which version the test changed.
  - The list's and lStewieAl's answers are read on the day of the master and again on the day of the upload.
    If the list has moved to a fixed version, the script and the description say so.
  - The fix file `zMUAnimList.dll` is in the repository's source and in the played profile. It is called a
    download only if `docs/publish-order.md` C 2 has made it one by then.
- Credits in the description: Modern Camera (xNVSE) 2.1 (`plugin/THIRD_PARTY.md`), lStewieAl's Tweaks and
  Engine Fixes, FNV Wild Card, and the link to the note.
- Not NVCombat's, so never shown as its work: sprint (Enhanced Movement), bullet time (JAM), the bash, aim
  assist and pad tap (other parts of the repository), the flashlight, the HUD (M.U.X.), the crosshair (JDC), the
  scopes' lenses (B42 Optics), the handheld Pip-Boy, the weapons.
- New Vegas's release year (2010) is from memory; check it before "sixteen years" is said.

## Shot list

Sources: F is free play (no setup; Arca does it while playing), T is a targeted take (step 1 writes its
order), V is a VS Code or screen capture that Arca records with the studio parts. "Must" shots are needed for
the tier's proof; "want" shots have the fallback named.

| ID | Tier | What must be seen | Source, and the state on 2026-12-19 | |
|---|---|---|---|---|
| G01, G02 | ROOKIE | Out as walked pairs. The game's own camera beside the mod's is G03's first change | | out |
| G03 | ROOKIE | Live tune: the character stands, nobody touches the pad. The camera goes to the game's own values for 5 s and back, then `fRestSide` goes 0, 110, 55 and `fRestFOV` 65, 90, 81, one change every 3 s; the time of each change written down | on film: take30, part 1 (sitting 3; take29 is the same take in combat armor and fails the 5 % line); step 3 checks it against `cues.txt` | must; else third-person travel from free play and D02 |
| G04 | INTERMEDIATE | Third person, aim in and out: five slow cycles with a pistol without a scope at a target about 10 m away; `fov_watch.py` running | on film: take30, part 2 (sitting 3), with the `fov_watch.py` files; step 3 checks it | must; else a third-person aim from free play, no FOV number said |
| G06, G07 | INTERMEDIATE | Out (the movement pairs) | | out |
| G08 | ADVANCED | One fight with the layer off (`[Squad] bEnable = 0`): four or more gunmen of one group in the open against a player who holds one spot for 60 s; the squad CSV of the fight | not taken with version 38 (Decided 12; take32 to take37 are not it); T with version 39 from `S01gang39`, after that version's verdict (Decided 13) | want (Arca, 2026-12-19: take it); else take27 |
| G09 | ADVANCED | The same fight with the switch on and the comparison not worked round (`bEnable = 1`, `bFlank = 0`): strategies run, nobody flanks | with the pair of Decided 13, on Arca's word in that sitting | want; else the squad log's line with the engine's value |
| G10 | ADVANCED | The same fight with the release values: men go round the player; the squad CSV of the fight | not taken with version 38 (Decided 12); T with version 39 from `S01gang39`, with G08 (Decided 13) | want (Arca, 2026-12-19: take it); else take27 |
| G11 | ADVANCED | The notice "They are moving to flank you." in the player's own view | on film: take27 03:05, with its log line (Decided 6); alternates take26 09:45, take05 04:43 | must, covered |
| G12 | ADVANCED | Out (Decided 15): outnumbered men who give way are version 38's behaviour | | out |
| G13 | ADVANCED | The notice that a man got away | on film: take27 00:39; alternates take05 07:39, take07 14:20 | want, covered |
| G14 | ADVANCED | The rival's return: his name on screen, the escort in the message | on film: take26 06:20 to 06:40; alternate take13 04:12 to 04:36 (Decided 7) | must, covered |
| G16 | AI PAYOFF | `NVCombat.log` of a recorded session: the patched places with their owners, and the exit line with the camera frames and the faults | V, from `logs/sit2-start1` (exit line: 362030 camera frames, 0 faults) | must |
| G17 | AI PAYOFF | The handoff folder and `MODLOG.md` scrolled; the counts printed by commands | V | must |
| G18 | open, studio cover | Travel and one clean fight (F1, F2) | travel on film (take05, take07, take13, take27 and others); the fight is picked in step 3 | must |
| G19 | ROOKIE | Mafia: Definitive Edition in Free Ride: a slow full camera turn at rest, then five aim cycles with a pistol, as the clips M01 and M02 were (`reference/mafia-de-measurements.md`) | T, by Arca's hand; not scheduled (Decided 11) | want; else D03 alone, with the numbers the repository holds |
| G20 | AI PAYOFF | The finding's evidence: the note's table of measurements; the count of scripted starts printed by a command over the `starts.csv` files; `MUAnimList.log` of a recorded session with `fix written postpostload` and both lists whole (1317 and 512) | V; the log is in all three starts of `../showcase/play-20261217/logs` | must |
| G21 | AI PAYOFF | The fault as it was: a start with the fix off (`MUAnimList.ini`, `bFixEmptyTest = 0`). `MUAnimList.log` with the player's list short at the main menu; if the draw fails after the load, the draw button pressed and no weapon in the hand | T, at most four starts; not scheduled (Decided 11) | want; else the note's numbers alone |

G05 (the aim camera in power armor) and G15 (a review video built for a verdict) of the old plan are out: their
captures are deleted, Arca's character is not known to own power armor, and beat 2 of the AI part has G20.

### Free play (what Arca does while playing; no setup)

Done (Decided 4). The list stays as the record of what Arca was shown; F2 and F6 are named in the shot list.

- F1. Travel: 10 s or more of walking or running in third person with the camera left alone, in three
  different places.
- F2. One fight from first sight to the last shot with no menu opened; hold the aim for a second before the
  first shot.
- F3. A sneak approach and an aim from behind cover, the stealth indicator in view.
- F4. Three or more human enemies in the open: stay in one place for a minute if it is safe, so a flank can
  start.
- F5. When a man runs, let him go.
- F6. When a rival comes back, let the meeting play out in view before the first shot.

Arca does not mark moments during a take. Flank notices, escapes and returns are read from `NVCombat.log`
afterwards. Between takes Arca says what a log cannot know: a fight that looked good, a view worth keeping.

### Rules for every take meant for the episode

- Sound: Radio 0 and Music 0 in the game's audio menu, set at the start of every recorded session. Radio songs
  are licensed recordings and bring Content ID claims, and the channel takes music only from its YouTube Audio
  Library folder. Effects and voices stay on.
- No console and no menu inside the part of a take that is kept.
- Arca stays in the game for the length of a take: an Alt-Tab stops the game and the recorder records the
  screen. Talk is between takes.
- A pair (G01 and G02, G06, G07, G08 to G10) uses one save, place, hour, weapon and outfit; only the named key
  differs.
- 1920x1080 at 60 fps, as the recorder is set.
- Colours: Arca's character must not have the perk Friend of the Night (it tints every interior and every
  night; `MODLOG.md` 2026-12-12). Checked once before the first take.

## Step 1. The take order (middle lane: Opus 5.5, high; the game closed)

Done 2026-12-17: `docs/video-take-order.md`, changed the same evening after sitting 1. The change below (Decided 5)
was done 2026-12-19: `tools/s01_cue.py cam`, two parts (the code showed no load is needed; take order, item 21);
the controlled sitting is the take order's sitting 3, since sitting 2 was played as free play (item 19). As asked:

1. `tools/s01_cue.py` gets the short block, with its stub test in `tools/test_s01_cue.py`. Two parts, each
   started by Arca's load of `S01cam`:
   - Part 1, nobody touches the pad. After the go cue and a 3 s lead: `Camera.bEnable=0` with
     `Debug.iProbeWrite=9` (the game's own values), held 5 s; `Camera.bEnable=1` with `Debug.iProbeWrite=0`,
     held 3 s; then `fRestSide` 0, 110, 55 and `fRestFOV` 65, 90, 81, 3 s apart; the end cue. Each change waits
     for the plugin's "settings: camera" line and its time goes to `cues.txt`, as the block does now.
   - Part 2: `tools/fov_watch.py` for 40 s while Arca aims.
   - Read first, in `plugin/src/main.cpp` (lines as read 2026-12-19): `CheckSettings` at 1222 (a change of
     `iProbeWrite` while the game runs asks for one write) and `ProbeWrite` at 1840 (mode 9 writes the side,
     the height, the distance settings and the chase distance back; it does not write a field of view). If the
     code shows that the game's own camera cannot come and go without a load, or that its field of view does
     not come back with `bEnable=0`, the game's own camera becomes a part of its own (a load, 5 s standing),
     three parts in all. The code decides this; nothing else in the block is open.
2. `docs/video-take-order.md`:
   - Sitting 2 becomes the controlled sitting. Items 2.1 to 2.3 stay; 2.4 and 2.5 are written for the two
     parts; 2.6 to 2.10 stay. 2.2 asks for the pistol only.
   - The Turkish text of 2.4 is written new, in plain words with no letter or code names. Part 1: stand, touch
     nothing, about 30 s, until two long beeps. Part 2: aim at the target five times with the pistol, two
     seconds in, two seconds out, without firing.
   - 2.6's text gets a hint: up to two places where a group of four or more started a flank in the takes
     (take26 09:45, take27 03:04, take05 04:42), named in plain words from the frames and the log's cell. The
     choice of the place stays Arca's.
   - Sitting 3 (block C) is taken out. Sittings 4 and 5 stay, headed "only on Arca's word" (Decided 11).
   - `verify` now names one file, `Death Counter.ini`, and Arca accepted that on 2026-12-19. B4 and S4 expect
     that answer; any other file stops the sitting.
   - The stop rules get the freeze of 2026-12-18: when a load screen does not end, a memory dump is made in
     Task Manager before the game is ended, and the sitting stops.
   - "The shot list in this order" is brought to this plan's shot list.

Check: `test_s01_cue.py` passes three runs; a reader in the light lane meets no "or" that it has to decide;
every text shown to Arca is plain Turkish.

## Step 2. Recording (light lane: Sonnet 5.5, medium; with Arca)

Free play is done: sittings 1 and 2, take01 to take28, 25 takes kept (`../showcase/play-20261217/takes.md`).
The controlled sitting (sitting 3) was run on 2026-12-19: the camera take is on film (take29, take30); there was
no walk; take32 to take37 are one long fight with G08's keys and are not used (Decided 12). Nothing is left to
record with version 38. Left: the pair with version 39, after that version's play verdict, as a new sitting of
the take order (Decided 13). The base commands, as tested on 2026-12-10:

- A take: `python tools/capture_clip.py rec D/takeN 900 --exe FalloutNV.exe --stop-file D/STOP`, then
  `python tools/capture_clip.py check D/takeN.mkv`. The recorder writes over a file of the same name, so N
  starts one above the highest take number in `D`.
- After each take its start time, length, size and `check` result go to `D/takes.md`, with what Arca said
  about it.
- To stop: `D/STOP` is created first and the recorder's stop beeps are waited for; only then does Arca quit the
  game (a take whose game was closed first wrote no `.json`).
- Before the first take Arca is shown "Rules for every take" above, in Turkish.

Stop and report (to the middle lane): a `check` that names a problem or a missing file; a crash or a freeze
(with the crash log's name; a long frame after Arca's own Alt-Tab is not a freeze); an output that differs from
the order's; a `verify` that names a file other than `Death Counter.ini`. The light lane changes no file that
the order does not name and uploads nothing. One `MODLOG.md` entry names the folder, the takes and the report.

## Step 3. Footage prep (middle lane)

Done 2026-12-19: the log's events placed in the takes (`docs/s01-footage-map.md`, which takes the place of
`D/moments.md`). Left, in a chat of its own; items 1 to 4 do not wait for the controlled sitting:

1. `D/usable.md`: one line per ID of the shot list with the take and the in and out times that are used, and
   "covered", "partly" or "missing". The picks of Decided 6 and 7 are checked on the frames around them: no menu
   and no console in the kept part, 47 or more new frames per second.
2. G18's clean fight (F2): one fight from first sight to the last shot with no menu, in third person for most
   of it. Contact sheets of the 25 takes may be made and read by a subagent on a lighter model; the pick is
   the middle lane's. Arca's words in `takes.md` come first.
3. take27's tracks: `tools/wc_f3_squad.py` over `logs/sit2-start2/NVCombat_squad.csv` for the fight around
   34234.490 s. The report says whether the two men with the flank role (1B0016DC, 1B0016DB) are seen to go
   round the player's place in the picture. If they are not, the same is done for take26 (33732.040 s) and
   take05 (sitting 1, 5423.904 s), and the best of the three is D07's picture; G11's take stays take27.
4. G12 is out (Decided 15); this item is not done.
5. The controlled sitting's takes: take30 (and take29 as its alternate) checked and placed like the others;
   G03's changes against `cues.txt`, G04's aims against the `fov_watch.py` files. take32 to take37 are not
   prepared (Decided 12). If the pair of Decided 13 is taken later: the two track pictures and the takes, with
   one sentence on whether a viewer can see the difference; no difference, and the pair is out.
6. Only the takes with a pick are muxed (`um video mux`).
7. By-product, outside the episode: the moments fit to replace the pictures in `docs/media` are marked.

Check: every must shot is "covered", or its "else" of the shot list is named as the one in use.

## Step 4. The fact sheet (middle lane)

`S01_fact_sheet.md` in the episode folder: every number, address, quoted line and log line the script will use,
with its source (file and line, or the command) and the value as checked on that day. It starts from "Claims
the script must hold to" and adds, for the finding, the count of scripted starts by series and the day-by-day
order of beat 2 with the decision numbers (D19 to D30). `game_modding.py` holds the four Python models (the
float at an address, the wrapper, the comparison loop, the NaN test) and `s01_windows_check.py` runs every
block on the recording machine.

Check: the check script's output is saved beside the fact sheet.

## Step 5. The script package (middle lane)

As the skill describes: draft v1 in the Rocket register, the LLM review package, v2, the master, the prompter
(`[ PAUSE ]` markers, no em dashes or ellipses), the VS Code guide for the code and logs shown (G16, G17, G20),
the diagrams D01 to D11.

Check: every number in the master is in the fact sheet.

## Step 6. Arca

Arca records the studio parts, the voice-over and the VS Code shots, and edits in Resolve on a timeline made at
60 fps; an edit map when Arca asks for one.

## Step 7. The release (middle lane for the texts; nothing goes out without Arca's yes)

The release package after the render, as the skill describes (the render checked, the upload texts, the Shorts
prompt). Then `docs/publish-order.md` C 5: the Nexus Videos link and the sharing texts. The description links
the repository, the Nexus page and the note.

## Not to be touched

- The published 0.38.0 files; the modlist, its order and every mod folder but the one named next; Stewie's
  Tweaks and its INI files; `falloutcustom.ini`, `fallout.ini`. The plugin's code is free for version 39 since
  Decided 14. In needs-on only `[NoDelete] MU NVCombat` changes for it, after its version 38 files are copied
  with their sha256, and a new freeze is made after Arca's yes (`docs/feature-plan.md`, F11, "Decided", item 7).
- The frozen set, with three exceptions that are put back and checked by sha256 and `verify`: `NVCombat.ini`
  (only the keys the order names, through `nvc_ini.py`), the one key `bFixEmptyTest` of `MUAnimList.ini`
  (block D), and `falloutprefs.ini`, which the game writes at every exit. `verify` names `Death Counter.ini`
  since 2026-12-18 (the game wrote it at a death); Arca accepted that, and it is not put back.
- Arca's saves: none is deleted or written over. New saves are named `S01...`. What the playthrough goes on
  from after a sitting is Arca's choice; an autosave written in block D's session is not it.
- No console teleport (`coc`, `setpos`, `moveto`). Console lines are `save`, `load`, `tfc`, and `tgm` only
  where step 1 allows it, always outside the kept part.
- The decisions above. If a shot cannot be filmed as written, the shot changes, not the mod. A fault of the
  mod seen while filming gets a `MODLOG.md` entry and is handled outside the episode.

## Back to the heavy lane

- take27's tracks, take26's and take05's all fail to show men going round the player (step 3, item 3): the
  third step then has no picture of a flank, and the pair with version 39 (Decided 13) is the way to one.
- The review models agree that the three steps do not carry the episode, or that the finding does not belong
  in the AI part.
- The list's makers or lStewieAl answer the report in a way that changes a claim of the finding.
- After a put-back, `verify` names a file other than `Death Counter.ini`.

## Outside this plan

New pictures for `docs/media` and the Nexus page; the damage balance and the character's strength
(Arca's impression of 2026-12-13, not decided); the small open items of the handoff of 2026-12-17 (the GitHub
"About" line, Feminine Sound Variants not heard, the heap watch without data); no flight in general combat and
the rival's escape (`docs/feature-plan.md`, F11: version 39); the escort spawn fault and the rivals' quick
deaths (`docs/feature-plan.md`, F7, "Open after 0.38.0": versions 39 and 40); the freeze in a load into an
exterior (`MODLOG.md`, 2026-12-19).
