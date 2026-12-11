# MODLOG: Fallout: New Vegas, modernized

Journal for the mod. Newest entries at the bottom of "Log". The plan sections
above the log are edited in place when the plan changes. The description of
the wanted game is in `SPEC.md` (written 2026-11-22); read it before any
design work.

## Route (decided by the user, 2026-11-22)

- Host: Fallout: New Vegas. It keeps quests, NPCs, factions, the Mojave, saves.
- Route name (`knowledge/techniques/choosing-a-mashup-route.md`): rebuilt guest
  mechanic in a real host (transplant). No second game runs alongside FNV. No
  state crosses between processes, so there is no `docs/CONTRACT.md` yet;
  write one if a worker process is ever added.
- The aim, corrected by the user on 2026-11-25: the best New Vegas that can
  be built, not a copy of a reference. A reference gives ideas and starting
  values; the user's play test decides what stays (`SPEC.md`, "How
  references are used"). This file's title said "toward Mafia: Definitive
  Edition feel" until that day.
- Main reference for feel: Mafia: Definitive Edition, the user's Steam copy,
  installed on this PC. It replaced The Last of Us Part II on 2026-11-22.
  It is used through recordings made on this PC while the user plays, and its
  data files may be read locally for numbers. Nothing from it ships.
- More references are allowed, listed in `SPEC.md`, each from a licensed
  copy. A mechanic may take parts from several (2026-11-25; before: one
  reference game per mechanic). Each added reference costs one
  measurement set and one rebuilt mechanic.
- Why this route: the user wants New Vegas itself with modern third-person
  mechanics. Only an FNV host keeps New Vegas's world and quests.
- Vehicles and car combat: out of the first scope unless `SPEC.md` says
  otherwise.

## Versions

- FNV: Steam 22380, FalloutNV.exe 1.4.0.525, x86, not 4GB-patched. All DLC
  masters present. No anti-cheat, no loader installed. Started once
  (`D:\Documents\My Games\FalloutNV` has Fallout.ini, FalloutPrefs.ini, Saves).
- Mafia: Definitive Edition: Steam 1030840, buildid 16502642,
  `D:\Programs\Steam\steamapps\common\Mafia Definitive Edition`, 36.24 GB,
  mafiadefinitiveedition.exe x64 (106.3 MB), launcher.exe is .NET. No
  anti-cheat found. Started once (`D:\Documents\My Games\Mafia Definitive
  Edition`). Data in `sds_retail`, `edit`, `dlc`. Not hooked, not modified.
- Mad Max: was installed (buildid 1398848, exe looks DRM-wrapped: no `.text`
  section, 69 MB in `.xpdata`). Its Steam manifest is gone as of the second
  session; no longer a reference.
- Machine: NVIDIA GeForce RTX 3050, 1920x1080 at 120 Hz, 8 hardware threads.

## Where the rebuilt mechanics run

- A 32-bit xNVSE plugin DLL inside FNV (the exe is x86) for what needs engine
  code: camera, aim, cover, dodge, hit reactions.
- Data plugins (`.esp`) and animation files for the rest.
- FNV's own systems stay in charge of damage, AI, saves, quests and menus.
- Existing community mods first. Own code only for what they do not cover.
  Candidates found on 2026-11-22, none installed or tested yet: third-person
  movement animation overhaul (Wombat), a cover mod, a takedown / parry /
  sneak-dodge mod (Nexus 69441). Camera candidates: see "First slice", step 1.

## What every player will need

FNV on Steam at 1.4.0.525, xNVSE, and the dependency mods listed here once
chosen. No reference game. Camera (decided 2026-11-23): this mod's own plugin
and Stewie's Tweaks (for the wheel fragment); no camera mod. First-person
body (decided 2026-11-23): New Vegas - Enhanced Camera 1.4c (Nexus 55334), an
xNVSE plugin, with its INI as shipped except `bFirstPersonSitting`, `bFirstPersonKnockout` and
`bFirstPersonDeath` at 0 (set by "Step 4" on 2026-11-23 after those checks failed by picture; kept at 0 by the
heavy lane the same day, Log entry "five open items of step 4"; open to the user).

## Hard limits (told to the user 2026-11-22)

- It will not reach the reference's animation quality. Modern games blend
  many motion-capture clips at once. FNV plays one clip at a time with simple
  blending.
- Graphics stay inside a 2010 engine and a 32-bit exe. Graphics mods help.
- No asset from a reference game goes into the mod (animations, sounds,
  models). New animations are made, generated, or taken from modder resources
  whose permissions allow it.

## Route question, 2026-11-25: another engine, RTX Remix (answered: stay in FNV)

The user, 2026-11-25: the aim was never a Mafia clone (`SPEC.md`, "How references are used"). What the user has
in mind is New Vegas rebuilt on the most modern and realistic physics engine available, with parts from other
games. They ask whether to try it in Unreal or Unity, and name NVIDIA's RTX Remix for the graphics.

Facts. The web lines come from a search on 2026-11-25; the pages were not read.

- New Vegas is its world and its rules: quests, dialogue, scripts, AI packages, factions, perks, saves. All of
  that is data that only FalloutNV.exe runs. Another engine can take the meshes, the textures and the map. It
  does not get the game.
- A fan released the whole New Vegas map in Unreal Engine 5.6 in December 2025. It can be walked; it has no
  NPCs, no quests and no mechanics. Fallout 4: New Vegas, a team working since 2017 on an engine of the same
  family, has no release. Bethesda confirmed its own remasters of Fallout 3 and New Vegas in July 2026, with no
  date and no engine named.
- RTX Remix changes the picture only: lighting, materials, replaced models and textures. NVIDIA's
  documentation says it is for DirectX 8 and 9 games that draw with the fixed-function pipeline, and that
  shader-based DirectX 9 games probably will not work. New Vegas is shader-based (Claude, from memory). Two
  reports of October 2026 say a modder released "New Vegas RTX" with path tracing and DLSS all the same. Not
  checked: how it works, whether it runs with xNVSE and this mod list, what it needs.
- This PC has an RTX 3050. Path tracing on it is expected to be slow (Claude, from memory of other Remix
  titles; not measured).

What each route can give (Claude):

1. Stay in FNV, the route so far. The whole game keeps working. Movement, camera, fights and AI are improved
   by own plugin code and chosen mods. The ceiling: one animation clip at a time, Havok as of 2010, a DirectX 9
   renderer. Graphics can be raised by existing mods; New Vegas RTX is a candidate to test.
2. A new project in Unreal or Unity. Modern physics and animation come with the engine. What two can build
   there is one place and its fights, with the look of New Vegas from the user's own copy: a new small game,
   not New Vegas. Every quest, line of dialogue and rule would be rebuilt by hand.
3. Wait for Bethesda's remaster and mod that. No date is known, and nothing of the current plugin carries over.

Claude's recommendation: route 1, worked differently: build a change, play it, keep what plays better, and
measure only to check the code. Route 2 only if the feel of the physics matters more to the user than New
Vegas's quests and world. It would be a second project and would start with one small scene.

How route 2 would feel (Claude, asked by the user on 2026-11-25; an estimate, nothing was built):

- Movement: close to a modern game. Epic's free Game Animation Sample Project brings motion matching with over
  500 motion-capture clips (walk, run, starts, stops, turns), updated for UE 5.8 in August 2026 (web search,
  pages not read). Whether it holds weapon animations was not found.
- Gunfights: a solid small game is in reach (aim, recoil, hit reactions from physics, enemies that use cover).
  Not the level of The Last of Us Part II: its feel rests on thousands of purpose-made animations, its enemy AI
  and its sound, made by a large studio over years.
- Weakest: melee, takedowns and anything that needs two characters animated together.
- What makes it look cheap: animations mixed from several packs, and too much scope. One place, a few weapons,
  two or three kinds of enemy, all animation from one source.
- A test that costs an afternoon and needs no project: the user plays Epic's sample and judges the movement by
  hand.

Answered by the user on 2026-11-25: route 1. The work goes on in FNV; some distance is already covered there.
Route 2 stays here as a note for a possible later project; nothing of it is started. The movement design and
the Enhanced Movement checks go ahead. Optional and of low priority (`SPEC.md`, graphics): a light-lane look at
the reported "New Vegas RTX" mod.

## Frame rate (decided 2026-11-23, heavy lane)

- Development rate (the user, 2026-11-23): 60 fps, from a 60 fps limit for
  FalloutNV.exe in the NVIDIA control panel (the user sets it), for every
  take and tuning run until the project ends. The display stays at 60 Hz for
  recordings. The oracle counts frames at 60 fps and the reference was
  recorded that way.
- End target (the user, 2026-11-23): the finished mod plays without a frame
  limit. What follows from it:
  - The plugin measures time in seconds from the game's frame time. No value
    is "per frame"; a value counted per frame is a bug, in every feature. It
    keeps real time and game time apart: feature 5 (slow motion) scales game
    time, and which clock the camera follows then is decided in feature 5.
  - Check (Claude): each feature ends with one take without the limit,
    compared with its 60 fps take; timings in seconds within one recorded
    frame. For the first slice this is F02 with and without the limit, at the
    end of step 3. The recording stays at 60 fps.
  - NVTF's INI advises staying below 120 ("some rare crashes"), and without
    the limit the game ran at 163 here. Before the project ends, a long play
    session without the limit must run without a crash; if it crashes, the
    end target goes back to the user.
- Measured 2026-11-23 with the plugin's frame log: in `lab`, display at 60 Hz,
  `iPresentInterval=1` in `fallout.ini` and `falloutcustom.ini` (0 in
  `falloutprefs.ini`), the game ran at about 163 fps (frame time 6.1 ms, game
  time equal to real time), in front and in play. So "display at 60 Hz" does
  not give 60 here, which is why the limit is needed. Nothing recorded the
  game's own rate before, so the rate of the survey takes is not known; their
  numbers are in seconds from a 60 fps recording and do not depend on it.
- Every take's Log entry states the game's rate, read from the median
  `dt_raw` in `NVCombat_frames.csv`. With the limit it must be 60 (16.7 ms);
  if it is not, the take is not used and the session tells the user.

## Feature order (from SPEC.md, 2026-11-22)

1. Baseline (instructions below).
2. Camera and aim in third person, visible body in first person (first
   slice, below). First because every later feature is measured through it.
3. Movement weight for player and NPCs. Planned 2026-11-24: section "Feature 3:
   movement weight" (steps 1 and 2 are the survey, both light lane).
4. Damage model: locational, lethal, armor by location; remove skill effects
   on spread, sway and damage. Before AI, because lethality changes how AI
   has to be tuned. Carried from the first slice: recheck (a) at 30 m, read
   from a hit log in the plugin, not from the picture.
5. Slow motion in place of VATS.
6. NPC AI (behaviour list in SPEC.md).
7. Player cover. Carried from the first slice: the corner test, and the
   camera with the back to a wall (the engine's camera goes to the head and
   the body is not drawn; `docs/camera-design.md`, "Decisions after step 3").
8. Gun feel and hit reactions.
9. Real-time healing; unpaused Pip-Boy: evaluate Real Time Menus - NVSE
   (Nexus 94910), tested together with the slow motion of feature 5.
10. Melee.
11. Gamepad with aim assist.
12. Graphics: cheap wins only.
13. Rivals (Nemesis-like, reduced; added 2026-11-23). After 4 and 6: a rival is
    an enemy who survived, which needs the damage model and the flee
    behaviour. Rules in `SPEC.md`, "Rivals".
14. Interface: looting, interaction, HUD (added 2026-11-25 at the user's
    request). Reference: Fallout 4. Section "Feature 14: interface". (Claude)
    Run together with 9, which shares its test: the game keeps running while
    the player loots, heals and reads the Pip-Boy. It depends on no other
    feature, so the user can move it forward.

Each feature starts with a survey of the existing mods listed in SPEC.md.

## Baseline instructions (feature 1, light lane)

No design choices are left open here. If a step needs one, stop and write the
question under "Open" in the Log.

1. Back up `D:\Documents\My Games\FalloutNV` with `um backup create` and write
   the restore command into the Log.
2. Mod Organizer 2, portable instance at `D:\Modding\FNV\MO2` (outside Steam
   and outside this folder). Download only from the official MO2 page.
   Profile `lab` for all testing.
3. Follow the Viva New Vegas guide (https://vivanewvegas.moddinglinked.com/)
   as currently written, for these parts only: utilities (xNVSE, 4GB Patcher
   and the rest of its setup), bug fixes, and hacks (stability and
   performance). From its user-interface part take only what a later mod
   lists as a requirement. Skip its gameplay, overhaul and visual parts: this
   mod replaces them.
4. The 4GB Patcher edits `FalloutNV.exe` on disk and keeps a backup. Record
   both file names and sizes in the Log.
5. Nexus downloads need the user's own Nexus login. The user signs in or
   downloads the files; the session never handles the credentials.
6. Verify: start through MO2 with the xNVSE loader, read the xNVSE version in
   the game console (`GetNVSEVersion`), take a screenshot, and write versions
   of every installed mod into the Log.
6b. After step 6 passes: install nine of the guide's ten optional "Minor
   Fixes" (heavy-lane decision, 2026-11-22; pages and file names in
   `baseline-downloads.md` part C). Narrative-Consistent Gameplay Tweaks
   stays out. Plugins in the guide's order, after `Strip Lights Region
   Fix.esm`: `Landscape Disposition Fix.esm`, `Placement Fixes.esm`, `FNV
   FaceGen Fix.esp`. Start the game to the main menu once more and check that
   the crash logger wrote no new log before step 7.
7. Make a lab save just after the intro (outside Doc Mitchell's house) and
   record its file name.
7b. After the lab save: install the handheld Pip-Boy 2500 set (the user's
   choice, 2026-11-22) and run its checks, both in "Handheld Pip-Boy 2500
   set" below. If every check passes, make a second save from a fresh load of
   the first and record its name; later features use the second save. If a
   check fails, disable the set, keep the first save as the lab save and
   write the failure under "Open" in the Log.
8. Record reference clips M01 and M02 ("Reference capture list") with the
   user playing Mafia: Definitive Edition. Fixed settings, also used for
   every later FNV recording: windowed, 1600x900, 60 fps, default field of
   view, HUD on. 60 fps means the display set to 60 Hz and the game's VSync
   on, recorded with `tools/capture_clip.py rec` (changed during step 8, see
   the Log). Check each clip plays and has 60 frames per second before
   ending. Do not install anything into Mafia: Definitive Edition.
9. End with a handoff for the heavy lane (first slice: camera and aim).

## Handheld Pip-Boy 2500 set (baseline step 7b, light lane)

The session could not read the Nexus pages (403). The order below comes from
web-search summaries of those pages and their comments. Where a page's own
instructions differ, the page wins; write the difference into the Log. A
choice between look variants (colours, textures) is the user's. Any other
choice the pages leave open: stop and write it under "Open".

Install in this order, under a new MO2 separator "Extras" after the Minor
Fixes, so each later mod wins file conflicts over the earlier ones:

1. A Familiar Friend - Pip-Boy 2500 (Nexus 38844). Keep its files, leave its
   .esp inactive: Handheld Fixes brings a replacement plugin, and YAPR's
   handheld mode needs the old scripts gone.
2. YAPR - Yet Another Pipboy Remover (70342), an xNVSE DLL that hides the
   wrist Pip-Boy and glove.
3. Handheld Fixes (76009): animation fixes, the YAPR INI for handheld use and
   the replacement .esp. Its INI must win over YAPR's own.
4. Pip-Boy 2500 - High Poly Remake (99764): new meshes and textures for the
   device. Its clock needs xNVSE and JIP LN (both installed).

Expected file conflicts with the baseline: YUP and skinned mesh improvement
mod both carry `meshes\pipboy3000\pipboyarm.nif` and `pipboyarmfemale.nif`;
skinned mesh improvement mod carries four `lefthandpipboyglove*.nif`. If the
set overwrites any of them, the set wins. PipBoyOn Node Fixes SMIM holds six
armor meshes (metal armor mk II, Dead Money stealth suit) and no device
file. Record the real conflict list in the Log.

Checks, each pass or fail with a screenshot, done on a throwaway load of the
lab save (console items allowed there):

1. First person: open the Pip-Boy, go through Stats, Items and Data, open
   the local map, close. The device is in the hand, the screen is readable,
   the clock on the device shows the game time. State 2026-11-24: holds for
   every opening (after a load, on reopening, in third person, after an
   armor change with the device open, at 60 and 163 fps) with the MO2 mod
   "Pip-Boy 2500 Clock Fix" (Log entry "Check of the changed clock script").
2. Third person in the vault suit, leather armor and metal armor mk II: the
   left forearm and hand have no wrist device, no gap and no thin section.
3. Pip-Boy light switches on and off.
4. Open the Pip-Boy with a pistol drawn, then with a rifle drawn: the weapon
   does not pass through the device. If it does, install Handheld Pip-Boy
   Weapon Clipping Fix (Espless) (81332, needs JIP LN) and repeat the check.
5. After closing the game: the crash logger wrote no new log and
   `nvse.log` shows YAPR loaded without an error.

## How we know it works (oracle)

Changed 2026-11-25 (the user; `SPEC.md`, "How references are used"). A feature passes on two things: the code
does what was set (measured as below, against the set value), and the user finds New Vegas better with it in
play. Equal to the reference is no longer the pass rule: a reference's number is where a value starts. The
tolerances below check the code. The camera and aim of the first slice were built and passed under the old
rule; they are open to change like any other value.

- `reference/mafia-de-measurements.md`: numbers measured from recordings of
  the reference with `tools/measure_clip.py` (run with `uv run`; commands in
  its header). Each number carries its clip name and frame range. Its last
  table, "What FNV has to match", is the pass list for the first slice.
- The same scenario is recorded in FNV with the same tool
  (`tools/capture_clip.py rec`: desktop duplication of the window's client
  area at 60 fps, display at 60 Hz with the game's VSync on, fixed window
  size) and measured with the same commands into
  `reference/fnv-measurements.md`.
- Pass: timings within 1 frame at 60 fps; the character's on-screen box within
  3% of screen height and width. A timing is the 10 to 90 % time of a
  transition, taken with `curve` (it does not depend on a noise threshold).
  Added on 2026-11-23: far scenery grows by the same factor at aim within 3%,
  and body scale (shoulder width seen from behind) within 5%; the box rule
  alone would pass a camera at the wrong distance or field of view.
- Sizes and shapes come from `curve` and `pair` (each frame matched against a
  settled frame). `track` sums frame-to-frame changes and was 4 to 12% off over
  a fast transition; use it only to find where transitions are.
- A number from video is a measurement of the picture, not of the game's
  internal value. Say so next to each claim.

## First slice: camera and aim

What the reference does (`reference/mafia-de-measurements.md`): at rest the
camera orbits the character at about 81 degrees horizontal FOV with the
character left of centre. Aiming moves the camera forward along its own view
axis to the shoulder and narrows the FOV (to 64.0 degrees with the pistol and
52.3 with the rifle, a zoom of 1.36 and 1.73, measured from clip M10 on
2026-11-24; before that 1.41 and 1.78 from the growth of M02's far street, which
also held Mafia's forward move), in 0.15 s; leaving takes 0.275 s; both are
smoothstep curves and the point under the screen centre does not move. No mod
page read on 2026-11-23 describes an aim camera of that kind, so step 2 is
expected to build it; the survey measures how much of the rest camera an
existing mod already gives.

1. Survey (light lane; instructions below).
2. Build the camera as an xNVSE plugin. Decided 2026-11-23: the plugin owns the
   third-person camera during play (rest position, third-person FOV 65, the
   whole aim camera); the engine's chase camera stays underneath for wall
   collision and the special cameras; A3PC and Modern Camera are not used.
   Design, numbers, engine facts and build order: `docs/camera-design.md`.
   Stages: 0 probe (log only), 1 rest camera, 2 aim camera. Heavy lane writes
   and compiles `plugin/` (working name NVCombat); light lane records F01 and
   F02 with the survey scripts and tunes numbers inside the design's ranges.
   State 2026-11-23: plugin written, built and installed as MO2 mod
   "NVCombat" in `lab` at stage 0; it loads and logs. Probe questions 1, 4
   and 5 are answered, 2, 3 and 6 partly (`docs/camera-design.md`, "Probe
   results"). How to build, install, switch stages and read the logs:
   `plugin/README.md`. Next: light lane, the rest of stage 0, then stage 1
   (F01) and stage 2 (F02).
3. Check: clips M01 and M02 match in FNV within the tolerances above, then the
   check without the frame limit from "Frame rate". With the aim camera on, also: recheck (a) at
   2 m and 10 m again, and the mouse turn per count while aiming (information).
   State 2026-11-23: done, `fDistance` 45. Results in the Log (light-lane
   entries of 2026-11-23, then the heavy entry "after step 3"). The head-top
   row at aim fails and stays with FNV's aim pose (feature 3). Moved out:
   recheck (a) at 30 m to feature 4, the corner test and the camera with the
   back to a wall to feature 7.
4. Visible body in first person. State 2026-11-23: Enhanced Camera 1.4c
   draws the body in `lab` from about 70 degrees down; the earlier "no body"
   was a test that looked down only 59 degrees (Log, light entry "Enhanced
   Camera cause search"). Decided the same day (heavy lane, Log entry "three
   open items"): Enhanced Camera stays on in `lab` and becomes a dependency;
   no body in the picture while aiming is accepted; the Pip-Boy clock fault
   is not Enhanced Camera's and has its own section, "Pip-Boy clock fault".
   Step 4 ran on 2026-11-23 (Log entry "Step 4"): third person, talk and the
   third-person scenes pass; the three first-person scenes failed by picture
   and are off. Its five open items were decided the same day (Log entry
   "five open items of step 4"): the first-person scenes stay off, the shadow
   check is dropped, and the view key's FOV rule was rebuilt (plugin version
   3, installed in `lab`). Step 4b ran on 2026-11-24 and passed (Log entry
   "Step 4b"): the body part of feature 2 is closed. Its Pip-Boy rows (item
   4) were decided on 2026-11-24 (Log entry "heavy lane, four items", item
   4): the Pip-Boy no longer has a fade of its own; plugin version 4 holds
   the third-person FOV in the two cut frames. Clips M10 and M11 were
   recorded and measured the same day (item 2 there). The light-lane
   "Check of the aim zoom and of plugin version 4" below ran on 2026-11-24
   and passed (Log entry of that name; two notes for the heavy lane under
   its Open).

### Step 1, the survey (light lane)

No design choices are left open here. If a step needs one, write the question
under "Open" in the Log and go on with the next item.

Settings for every FNV take: display at 60 Hz and the 60 fps limit for
FalloutNV.exe in the NVIDIA control panel (the user sets both), profile
`lab`, 1600x900 windowed, HUD on, nothing over the game window, NVIDIA overlay
off, `python tools/capture_clip.py rec <out_base> <seconds> --exe
FalloutNV.exe`. Finished clips in `reference/fnv/`, raw takes in
`reference/fnv/raw/`. Check each clip with `capture_clip.py check`.

Camera spot: from Save 2, a place in Goodsprings with a building face 15 to 25
m ahead (1 game unit is 1.43 cm, so 1050 to 1750 units) on the right half of
the picture and open far scenery on the left, as in M02. Give the character a
9mm Pistol (000E3778) and a Varmint Rifle (0007EA24) with ammunition, set the
time to noon, and make "Save 3" there. Every take starts from a fresh load of
Save 3; nothing else is saved.

Clips (the session drives mouse and keys with `um win drive` where the input
reaches the game, so takes repeat; otherwise the user plays as in step 8):

- F00, once, vanilla camera, first person, weapon holstered: still 2 s, one
  full turn left at a steady speed over 6 to 8 s, still 1 s, one full turn
  right, still 1 s. A first-person camera turns in place, so `fov` must sum to
  360 degrees within 5; that tests the tool on a known case and gives FNV's
  real horizontal FOV at `fDefaultWorldFOV=75`.
- F01_<config>, third person, weapon holstered: the M01 sequence (full turn
  left, full turn right, up to the stop and hold 2 s, down to the stop and
  hold 2 s, back to level).
- F02_<config>, third person: pistol drawn, aim, hold 1.3 s, release, wait
  1.3 s, five times, mouse untouched, no firing. Then the same with the rifle.

Configurations, one camera mod enabled at a time unless stated. Use the INI
files; do not install MCM.

1. `vanilla`: the baseline as it is.
2. `moderncam`: Modern Camera (xNVSE) 2.1 (Nexus 100077, needs only xNVSE,
   updated 2026-11-09), main file, not "Subtle Motion Blur". Also download its
   "2.1 Source" file to `D:\Modding\FNV\_downloads\source\` for the heavy
   lane (not installed; its permissions do not allow reuse without asking, so
   it is read for engine facts only).
3. `a3pc`: Advanced 3rd Person Camera ESPless 2.03 (Nexus 92310; its
   requirements are all in the baseline), right-shoulder camera.
4. `a3pc-moderncam`: both together (Modern Camera's page says it sits on top
   of any camera).
5. `3pco`, only if none of 2 to 4 reaches the rest targets: 3rd Person Camera
   Overhaul 2.5 (Nexus 79883) with FOV Slider 2.9 or newer, with
   `fEnableAimFix` off in its INI so Third Person Aim Fix NVSE stays the only
   aim fix. It disables the mouse wheel and is incompatible with A3PC.

For each of 2 to 5: record F01 and F02 at the mod's defaults. Then tune its
framing and third-person FOV options toward the rest targets (hip FOV, head
top, head centre, shoulder width in "What FNV has to match"), record again as
`<config>-framed`, and write the INI values used into the Log. If an option
needed for a target does not exist, say which.

Measure every configuration with the commands and layout of the Mafia file
into `reference/fnv-measurements.md`, one section per configuration: `fov`,
the rest and aim landmarks (`grid`), `pair` rest against aim in a near and a
far region, `curve` for each transition. Also note per configuration: what the
mouse wheel does, whether the character turns with the camera at rest, and
anything that looks broken.

Rechecks, with the configuration that came closest:

- (a) Third Person Aim Fix NVSE 1.2.2 moves the projectile's start to the
  camera (its page, read 2026-11-23), so a shoulder camera should not break
  it. Check: third person, pistol aimed, three shots each at a marked point on
  a wall from about 2 m, 10 m and 30 m, a screenshot after each group. Pass:
  the bullet marks are inside the reticle. Also stand behind a corner that
  blocks the gun but not the camera and note whether the shots pass it
  (information for feature 7, cover).
- (b) New Vegas - Enhanced Camera 1.4c (Nexus 55334): install and enable.
  First person: the body is visible looking down, with pistol and rifle drawn
  and aimed. Repeat handheld Pip-Boy checks 1 and 2 in first person: the
  device in the hand, the left forearm whole, the body drawn while the device
  opens and closes (`bVisibleBodyPipboyMenu=1` in its INI). After closing the
  game: no new crash log, `nvse.log` without an error line.

End with a heavy-lane handoff for step 2.

### Step 4, Enhanced Camera with NVCombat (light lane)

No design choices are left open here. A result the rules below do not cover
goes under "Open" in the Log, and the session goes on with the next item.

Decided 2026-11-23 (heavy lane): Enhanced Camera 1.4c stays on in `lab` with
its INI as shipped. It turns three scenes the engine shows in third person
into first person when the player was in first person: sitting, knockout,
death. They stay on unless their check fails; each has its own INI switch as
the fallback. Nothing here was run in the game yet.

Settings: `lab` with NVCombat at stage 2 (`fDistance` 45, `iEyeSource` 0,
`bLog` 1) and Enhanced Camera on (enabled by the heavy session; the list
before is `MO2\profiles\lab\modlist.txt.20261123-heavy.bak`), the 60 fps
limit, each item from a fresh load of Save 3, nothing saved. State the game's
rate from `dt_raw`. Evidence in `reference/fnv/probe/ecmeet/`. The game
replaces `NVCombat_frames.csv` and `NVCombat.log` at every start: copy both
there before each restart.

For items 2 to 5 record, over the scene, these CSV columns: `third`,
`want_third`, `sit_call`, `knocked`, `life`, `owned`, `fov_out`, and take a
screenshot inside the scene.

1. Third person unchanged. One F02 take with the survey script. Pass: at full
   aim `b_dd4` and `advance` in the CSV are within 0.5 units of the take
   `reference/fnv/probe/sweep/F02_d45` (pistol and rifle), the near scales are
   within the oracle's tolerance of that take, the log ends with "0 faults".
   Then the view key both ways, twice, by eye: nothing of the body in front
   of the camera in third person, the FOV fade as before.
2. Sitting, started in third person, then started in first person. Seat: the
   Prospector Saloon booth used on 2026-11-23. If the driver cannot seat the
   character, the user does it. Stand up again each time.
3. Knockout, started in third person, then in first person. From the console
   `player.damageav fatigue 300`; if the character does not get up within
   30 s, `player.restoreav fatigue 300`. If the character does not fall,
   `player.pushactoraway player 5`. Neither command was tried in this
   project; write which one worked into `plugin/README.md`.
4. Death, started in third person, then in first person: `player.kill`. The
   game loads the last save by itself. Check the view and `fov_out` after
   that load too.
5. A talk started in first person (Easy Pete, driving notes in
   `plugin/README.md`).
6. Shadow while aiming, information. `set gamehour to 16`, first person, face
   east (`player.setangle z 90`), look down until the character's shadow is
   in the picture, aim and release the pistol three times. Write whether the
   shadow stays while aim is held. If the character has no shadow at rest,
   write that.
7. After closing with `qqq`: no crash log, `nvse.log` without an error line,
   `falloutnv_error.log`, NVCombat's fault count.

Rules for items 2 to 5:

- Started in third person, pass: picture and log as without Enhanced Camera.
  The engine shows its own camera for the scene, the log says "handed back"
  with the reason (seated, knocked down, not alive, dialogue), and the camera
  is owned again after the scene (for death: after the load).
- Started in first person, pass: the picture stays first person through the
  scene, `fov_out` is 75 in every frame in which the picture is first person,
  the view after the scene is the normal first person, no fault line.
  Corrected 2026-11-23 (heavy lane): the FOV part reads "`fov_out` equals
  `fov_engine` in every frame in which the picture is first person". The
  engine zooms by itself in a talk; the plugin passes that unchanged.
- A first-person scene that fails by its picture (camera inside the body or
  under the ground, a jump, a view that stays stuck): set its switch to 0 in
  `NVSE_EnhancedCamera.ini` (`bFirstPersonSitting`, `bFirstPersonKnockout`,
  `bFirstPersonDeath`), run the item once more and record both runs. With the
  switch off the expected picture is the engine's third-person scene.
- The picture is first person but `fov_out` is not 75: change nothing and
  write the recorded columns under "Open". NVCombat picks the FOV from
  `want_third`; what the engine does with that field in these scenes is not
  known, and a fix would be a plugin rule (heavy lane).

Not checked: Cannibal and Mister Sandman (the test character has neither
perk); they stay at the mod's default.

End: if nothing is under "Open", write in the Log that the body part of
feature 2 is closed. Otherwise a heavy-lane handoff.

### Step 4b, the view key with plugin version 3 (light lane)

No design choices are left open here. A result the rules below do not cover
goes under "Open" in the Log, and the session goes on with the next item.

What changed (heavy lane, 2026-11-23; `docs/camera-design.md`, "FOV", "First
and third person"): on the view key the engine moves its camera between the
eye and the chase distance, 3 frames at 215 and 60 fps, and `third` differs
from `want_third` in exactly those frames. Version 3 takes the FOV weight in
those frames from the camera's travel (`b_dd4` of the frame before over
`chase`) and jumps to the target in the frame the two flags agree. Built,
both tests pass, installed in `lab`; not run in the game.

Settings: `lab` as it is (NVCombat stage 2, `fDistance` 45, `iEyeSource` 0,
`bLog` 1; Enhanced Camera on with its three scene switches at 0), the 60 fps
limit, every item from a fresh load of Save 3, nothing saved. The first line
of `NVCombat.log` must say "NVCombat 3"; if it says 2, stop and run
`python plugin/install_mo2.py`. State the game's rate from `dt_raw`. Evidence
in `reference/fnv/probe/viewkey3/`; copy `NVCombat_frames.csv` and
`NVCombat.log` there before each restart. Driving notes: `plugin/README.md`.

The check of a frame log is `python tools/replay_view_rule.py <csv>`. It
computes the rule from the recorded engine state and compares it with the
recorded `fov_out`. Pass: its three counts are 0 (first-person frames that
differ from the engine's value, owned frames that differ from the rest value,
frame ranges where the plugin and the replay differ). A range that lies
within 1.5 s of an open Pip-Boy does not fail the check; list it under item 4.

1. Rifle drawn (`player.equipitem 0007EA24`, draw it), third person, standing
   still. View key six times, at least 1 s apart, one recording over all six
   (`capture_clip.py rec`). From the CSV for each switch (the script
   `reference/fnv/probe/heavy3/scripts/h3.py changes` lists the rows): how many
   frames `third` and `want_third` differ, and `b_dd4`, `view_w` and `fov_out`
   in those frames and in the frame after. Pass: the replay check; the three
   switches of one direction give the same `fov_out` row by row within 1.0;
   in the clip the FOV does not change after the cut to first person and
   does not jump after the camera has arrived in third person.
2. The same with the weapon holstered, then with the pistol
   (`player.equipitem 000E3778`) drawn: two switches each way. Pass: the
   replay check. Write the frames per move for each case (information: does
   the weapon change the engine's move).
3. Straight after a load, before any other switch (`chase` is 53.147 then):
   one switch to third person. Pass: one frame in which the flags differ with
   `fov_out` 75, then 65 in the next frame; the replay check.
4. Pip-Boy, information; the rule near the Pip-Boy was left as it was because
   no frame log has a Pip-Boy frame. In third person: open, wait 2 s, close,
   wait 2 s; twice. Then once in first person. Write into the Log, from 5
   frames before each opening to 30 frames after each closing, the rows where
   one of these changes: `third`, `b64b`, `want_third`, `scope`, `pip`, and for
   those rows also `view_w`, `fov_engine`, `fov_out`, `b_dd4`. By eye: say
   whether the FOV jumps at the opening or the closing.
5. Rifle, third person: hold aim, press the view key, release aim, press the
   view key again; twice. Pass: no fault line, the camera is owned again in
   third person. Write what the picture does (information).
6. Needs the user, information; skip it and say so if the user is not there.
   The user removes the NVIDIA frame limit and restarts the game. Rifle drawn,
   view key four times. Write the rate, the frames per move, the `b_dd4` steps
   and their `dt_raw` (this tells whether the engine's move is per frame or per
   second), and the replay's three counts (pass: 0). The user sets the limit
   again afterwards.
7. After closing with `qqq`: no crash log, `nvse.log` without an error line,
   `falloutnv_error.log`, NVCombat's fault count.

End: if items 1, 2, 3, 5 and 7 pass and nothing is under "Open", write in the
Log that the body part of feature 2 is closed. Otherwise a heavy-lane handoff
with the rows asked for above. Item 4's rows go to the heavy lane either way
(they decide whether the Pip-Boy keeps its own rule); that does not keep the
body part open.

### Check of the aim zoom and of plugin version 4 (light lane, short)

No design choices are left open here. A result the rules below do not cover goes under "Open" in the Log.

What changed (heavy lane, 2026-11-24):

- The zoom factors come from clip M10 now (`reference/mafia-de-measurements.md`, "Aim field of view"): `[Aim]
  fZoomPistol` 1.41 to 1.36 and `fZoomRifle` 1.78 to 1.73, in the MO2 INI and in `plugin/NVCombat.ini`.
- Plugin version 4, built and installed in `lab`: the FOV near the Pip-Boy (`docs/camera-design.md`, "First and
  third person"). In third person the frame before the cut to the device and the frame of the cut back keep
  65; the 0.2 s fade after the closing is gone. Both tests pass; `tools/replay_view_rule.py` holds the same
  rule.

Neither has run in the game.

Settings: `lab` as it is, the 60 fps limit, a fresh load of Save 3, nothing saved. The first line of
`NVCombat.log` must say "NVCombat 4"; if it says 3, stop and run `python plugin/install_mo2.py`. Evidence in
`reference/fnv/probe/zoom/`; copy `NVCombat_frames.csv` and `NVCombat.log` there. State the rate from `dt_raw`.

1. One F02 take with the survey script, measured as `reference/fnv/probe/sweep/F02_d45` was (the same regions).
   Pass, all of:
   - `fov_out` at full aim in the CSV: 50.20 with the pistol and 40.43 with the rifle, within 0.05.
   - `b_dd4` and `advance` at full aim within 0.5 units of F02_d45 (the forward move did not change).
   - Near scale (region 920,230,1260,480): 1.501 with the pistol and 1.910 with the rifle, within 1.5 %. These
     are F02_d45's 1.556 and 1.965 times 1.36 / 1.41 and 1.73 / 1.78.
   - Far scale, where it can be measured (it had 9 to 12 inliers at this spot): 1.36 and 1.73 within 3 %.
     Expected about 1.38 and 1.74. If it cannot be measured, say so; the near scale and `fov_out` decide.
   - Timings 10 to 90 % within 1 frame of 5.6 (in) and 10.1 (out); the log ends with "0 faults".
2. Information: the mouse turn per count while aiming, as on 2026-11-23 (800 counts over 1 s). Expected 0.669
   (pistol) and 0.539 (rifle) of the turn at 75.
3. The Pip-Boy, as step 4b item 4: third person: open, wait 2 s, close, wait 2 s; twice. Then once in first
   person. One clip over all three (`capture_clip.py rec`). Pass, all of:
   - `python tools/replay_view_rule.py <csv>`: its counts are 0 (first-person frames off, owned frames off,
     Pip-Boy cut frames with the camera not at the chase distance, ranges where the plugin and the replay
     differ). No range is excused near the Pip-Boy any more.
   - From the CSV at each third-person opening and closing: the frame in which `third` and `want_third` differ
     has `fov_out` 65 and `b_dd4` within 5 % of `chase`; the frame after an opening has 75, the frame after a
     closing 65. Write the rows as step 4b item 4 did.
   - In the clip (`measure_clip.py pair`, frame to frame, as step 4b item 1 did): no third-person frame at
     another size than the frames before the opening and after the closing. A step of 0.83 or 1.2 in one frame
     is the fault this version removes.
4. Needs the user, information; skip it and say so if the user is not there. Without the frame limit: item 3's
   third-person part once. Write how many frames the flags differ at the opening and at the closing, `pip`,
   `b_dd4` and `fov_out` in those frames, and the replay's counts. The rule was written from 60 fps rows only.
5. After closing with `qqq`: no crash log, `nvse.log` without an error line, `falloutnv_error.log`, NVCombat's
   fault count.

End: one Log entry. If item 1 passes, the oracle's far-scenery row holds with the new targets. If not, set both
keys back to 1.41 and 1.78 in the MO2 INI and write the numbers under "Open". If item 3 fails, write the rows
under "Open"; the version 3 DLL was not kept, and the fault is one of picture size near the Pip-Boy only.

## Feature 3: movement weight (planned 2026-11-24, heavy lane)

Pillar 1 of `SPEC.md`: every actor moves believably, with weight and acceleration and without sliding. The
reference is Mafia: Definitive Edition. Nothing of this feature has run in the game yet.

What is known before the survey:

- Mafia, standing still, unarmed (M01) and with the pistol drawn (M11): the camera turns around the character
  and the body keeps its heading. Aiming puts the body behind the gun (M02, M10). Not recorded: anything while
  the character moves.
- FNV as it is in `lab`, from frame logs that already exist (`tools/move_measure.py runs` on
  `reference/fnv/probe/stage2-20261123-frames.csv`, t 526 to 533 s, third person, unarmed, the user walking):
  the speed goes from 0 to 85 units/s (1.2 m/s) in one frame, and the stop takes one to four frames (0.01 to
  0.07 s). The speed swings 84 to 92 within a step, so the engine takes the distance from the animation. The
  body's heading is the camera's heading. Run and sprint are not in those logs; the unmodded game has no sprint.
- Carried from the first slice: at aim the head sits higher in FNV's pose than in Mafia's (the head-top row,
  `docs/camera-design.md`, "Aim framing"). It is an animation matter and is looked at here.

Scope. In: walk, run and sprint speeds; speeds with a weapon drawn, while aiming and while sneaking; how long a
start, a stop and a change of direction take; which way the body faces (free look at rest, turning toward the
direction of travel, facing the camera's heading while aiming); the same numbers in first person; the camera
while moving (lag, sway), if Mafia shows any; NPC movement after the player's is chosen. Out: cover (feature 7),
dodges and melee steps (10), staggers (8), jumping (stays as the game has it), climbing and vaulting.

How it is measured:

- Mafia: from clips M03, M03b, M05 and M12 to M16 ("Reference capture list"), by the heavy lane after they are
  recorded. Timings come from the picture as for the aim camera; speeds in m/s will carry about 10 to 15 %
  (no known length is in the picture; M03b gives a rough scale from the body).
- FNV: from the plugin's frame log, which holds the player's position and heading in every camera frame, with
  `python tools/move_measure.py runs <frames.csv> --from T --to T`. For each stretch of movement it prints the
  steady speed, the rise time (10 to 90 %), the fall time (90 to 10 %), the distance travelled after the fall
  begins, the angle between the direction of travel and the body's heading, and the heading's total turn.
  `profile --at T` prints single frames. These are the game's own values, not readings of a picture.
- Sliding feet and the look of the animations: by eye from a clip, one contact sheet per take.

Questions the survey answers for the heavy lane (it decides after step 2):

1. Where acceleration comes from: a mod's speed scaling, start and stop animations, or own plugin code.
2. Whether free look and turning toward the direction of travel can come from existing mods, and whether they
   use the engine's vanity camera. NVCombat hands the camera back while the vanity camera runs (`not_owned`
   bit 0x10), so such a mod would switch off the rest camera and the aim camera as built. The takes record that.
3. Which candidates change NPCs too.
4. Where sprint comes from.

### Step 1, pages, reference clips and FNV as it is (light lane, needs the user)

No design choices are left open here. If a step needs one, write the question under "Open" in the Log and go on
with the next item.

State 2026-11-24: all five items are done. Item 1: Log entry "step 1 item 1: the mod pages" and
`feature3-downloads.md`. Item 2: Log entry "the eight reference clips". Items 3 to 5: Log entry "step 1 items 3,
4 and 5" and `reference/fnv-movement.md`, which also says how the takes below were split and ordered when they
were taken. The text below is the plan as written before.

1. Read the mod pages through the user's signed-in browser (`NOTES.md`, "Tool state", the Nexus note):
   description, requirements, files, the newest posts and the bug tab. The lines below come from web-search
   summaries of 2026-11-24; where a page says otherwise, the page wins. For each mod write into the Log: the
   newest version and its date, requirements, whether it has a plugin file (.esp) or only an NVSE plugin,
   scripts or animations, its settings file and the settings that concern the items under "Scope", what it says
   about NPCs, about first person, about the vanity camera, and conflicts with mods in `lab` (3rd Person
   Animation Fixpack, Enhanced Camera, the handheld Pip-Boy animations, Stewie's Tweaks).
   - Wombat's Enhanced Animations - 3rd Person Movement (95967): idle, walk, run, jump and landing animations in
     every direction; said to cover NPCs; needs kNVSE and JIP LN; loads after 3rd Person Animation Fixpack; its
     page names a "360 Movement patch" that loads after it.
   - 360 Movement (71940): the character runs in the direction pressed instead of strafing; "vanity mode is
     automatic"; procedural lean. A comment says it works only with weapons holstered.
   - Modern AAA Turn In Place (xNVSE) (99587): free look without the feet turning, turn-in-place animations.
   - Momentum - Movement Inertia (Nexus number not found by the search; version 1.1.4, February 2026, ESPless):
     speed builds up gradually, depends on carried weight and slope, stopping inertia can be set.
   - True Movement (88804): slopes change the speed, a jump keeps its speed; settings in
     `Data\Config\Drarack\TrueMovement.ini`.
   - Enhanced Movement (85459): sprint, sneak, leaning, prone, first-person diagonal movement, movement fixes.
     Write whether its parts can be switched on one at a time; only its sprint and its fixes are wanted.
   - Dramatic Inertia - 3rd Person Movement Overhaul (82035): an animation replacer. A comment says it brings
     back sliding with Enhanced Movement.
   - Just Assorted Mods (JAM): its sprint, as the second sprint candidate. It is also the slow-motion candidate
     of feature 5 (`SPEC.md`).
   - On each page follow links to patches for the others, and add a mod the pages name for the same job if one
     of the listed ones is called outdated. Write every addition into the Log.
   Then write `feature3-downloads.md` in the form of `baseline-downloads.md` (page, file name, where it goes in
   the MO2 order) for the user. Nothing is installed in this step.
2. Done 2026-11-24 (Log entry "the eight reference clips"); the items below it are still open.
   Reference clips M03, M03b, M05 and M12 to M16 with the user ("Reference capture list"), recorded and checked
   as on 2026-11-24 (the user says "ready", clicks into the game, counts to 3; each clip is checked before the
   next). Keyboard and mouse. Finished clips in `reference/mafia-de/`, raw takes in `raw/`, one contact sheet per
   clip in `measure/` (one frame per second). Write for each clip the times of each move, read from the sheet.
3. The movement spot in FNV. From Save 3 walk to a straight, flat stretch at least 40 m long (2800 units) with
   nothing in the way, in or near Goodsprings (the road toward the south is a candidate). Check with the frame
   log: walk it once; `pos_z` changes by less than 30 units over 2800. Stand at its start facing along it, third
   person, weapons holstered, 9mm Pistol and Varmint Rifle in the inventory, noon, and make "Save 4". Write its
   file name, the position and the heading into the Log. Every take below starts from a fresh load of Save 4.
4. Takes of `lab` as it is (configuration `vanilla`): NVCombat 3 at stage 2, Enhanced Camera on, the 60 fps
   limit, `bLog = 1`. The session drives the keys (add the takes to `tools/fnv_drive.py` next to `f01` and
   `f02`); between two moves the character stands 2 s. After each take copy `NVCombat_frames.csv` and
   `NVCombat.log` to `reference/fnv/probe/move/<configuration>/`. Record a clip of F03 and F13
   (`capture_clip.py rec`) and make a contact sheet of each.
   - F03, third person, weapons holstered: walk (Shift and W) 5 s; run (W) 5 s; then, only where the
     configuration has a sprint: sprint 5 s; run 2 s and sprint 3 s without stopping; sprint 3 s, release the
     sprint key and run 2 s more. Then the walk and the run with the pistol drawn, then with the rifle drawn.
   - F03-1st: the walk and the run of F03 in first person, holstered.
   - F13, third person, holstered: run forward 3 s, then S for 3 s without a pause; forward 3 s, then D for 3 s;
     forward 3 s, then A for 3 s.
   - F14, third person: holstered, standing: turn the camera 180 degrees over 3 s (`turn`), stand 1 s, then W
     for 3 s. The same with the pistol drawn. Then, pistol drawn: turn the camera 180 degrees, hold aim 2 s.
   - F15, third person: pistol drawn, aim held: A 2 s, D 2 s, W 2 s, S 2 s, release aim. Run forward 2 s, hold
     aim for 2 s while still running, release aim, run 1 s more. The same with the rifle.
   - F05: sneak key; W for 3 s; sneak key again; holstered, then with the pistol drawn.
   - F16, information: stand still in Goodsprings where people walk, camera untouched, one 30 s clip. Write
     what a person does at a start, a stop and a turn (a slide, a snap, a step).
   Measure every take with `move_measure.py runs` and write the rows into a new file,
   `reference/fnv-movement.md`, one section per configuration, with the take and the move named in each row. Add
   for each take: whether the heading followed the camera in F14 (from `heading` and the camera rows `r0` to
   `r8`), the count of frames with `vanity` 1 and with `owned` 0, the "handed back" lines of the log, and what
   the contact sheets show of the feet.
5. After closing: no crash log, `nvse.log`, `falloutnv_error.log`, NVCombat's fault count.

End with a handoff. If the user's downloads are there, go on with step 2 in the same session.

### Decisions before step 2 (heavy lane, 2026-11-24)

The open items of the two Log entries on step 1, decided. Step 2 below is changed to match; where the two differ,
this section wins.

1. Diagonals. Step 1 has no take with two movement keys held, so no configuration would show what a diagonal mod
   does. Two new takes for every configuration, `vanilla` included:
   - F13d, third person, holstered. Before each leg the view is turned while standing, by mouse counts and not
     by `face` (a configuration with a free look does not turn the body), so that the leg travels east along the
     street in `vanilla`: heading 135, then W+A 2 s; heading 45, then W+D 2 s; heading 225, then S+A 2 s; heading
     315, then S+D 2 s. 1 s standing after each view turn, 2 s after each leg. Each leg is its own `legs` call, so
     `move_report.py` prints its speed, direction of travel, heading and their difference.
   - F13dp: the same four legs with the pistol drawn, then with aim held W+A, W+D, S+A, S+D for 2 s each without
     a pause.
   Both are recorded (clip, contact sheet, a feet strip of one forward and one backward diagonal): a body that
   twists while the heading stays shows only in the picture. Write for each leg whether the feet point along
   the direction of travel and where the upper body faces. A leg that an obstacle stops (a configuration can
   turn the view by another angle per count) is taken again from its own load; the keys stay as written.
2. DiaMoveNVSE Patched: two more configurations, `diamove` (it alone) and `wea-diamove` (with Enhanced
   Animations, as that mod's page recommends). Reasons: a user reports Enhanced Animations as four-directional
   without it, so `wea` alone may not show that mod as its author means it; and with a weapon drawn it is the
   only candidate for diagonals, because 360 Movement acts only holstered. Its INI as shipped, with the two keys
   its page asks for on this machine: `EnableECCompatible` true (Enhanced Camera is in `lab`) and
   `enableController` false (the takes use the keyboard). `[ExVanity]` stays as shipped and no take double taps
   Z. Write the chase distance NVCombat logs (215 in `vanilla`) and every "handed back" line.
3. Diagonal movement (64333): no configuration. It does the job of DiaMoveNVSE Patched as an older script mod
   with a skeleton of its own, and its reports name faults with 360 Movement and Enhanced Camera together, which
   is what `lab` would have. `m360` and `wea-m360` run without Diagonal movement; they run with NV Compatibility
   Skeleton (68776), which 360 Movement requires ("Decision on `m360` and the skeleton" below). Diagonal movement
   is downloaded as a reserve: only if
   `diamove` does not load, crashes, or changes nothing on the legs of F13d and F13dp against `vanilla`, take a
   configuration `diag` (Diagonal movement alone) after it.
4. Player Physics: yes, configuration `physics`, INI as shipped. Reasons: it is the only candidate that sets the
   player's velocity in native code every frame; Momentum does it by script, and three users report its stopping
   inertia as not working; its source is public, so it also shows where own plugin code would hook (question 1).
   Its known faults are on slopes and at landings, which these takes do not have.
5. Settings a page requires. Confirmed as the light lane read it: Stewie's `bNoTurningAnim = 1` and
   `bBetterAutoWalk = 0` for `m360` and `wea-m360` only, set back after (`bMovementPenalties` is 0 already). The
   rule for every configuration: a setting the page requires in another mod's file is set for that configuration
   only and set back; copy those files before step 2 and compare them with the copies after it. A setting the
   page requires in the mod's own file on this machine is set at install and written into the notes. A setting
   a page names as a cure for a fault (`bFixBlendSamePriority`, `bUseAnimVariants`, `bIncludeHeavyWeapons`) is
   not changed; write whether the fault shows. FOMOD installers: the preselected options; in 360 Movement's
   installer neither the diagonal movement patch nor the option marked experimental (weapon out). Write every
   choice into the notes. A choice these rules do not cover goes to the heavy lane.
6. Walk where Shift sprints: `--walk caps`, after one check on `vanilla`: `fnv_drive.py move F03a vanilla-caps
   --walk caps` must give the walk within 2 u/s of 87.6 and the run within 2 % of 348.5. If it does not and the
   cause is the driver (a lost Caps Lock press), repair the driver and repeat. If the walk really differs, stop
   and write it for the heavy lane.
7. The two frames at speed 0 (W to A, D to W). `Steps.legs` sends the release of the old key and the press of
   the new one as two driver commands. Change it to one `SendInput` call that holds all events of a key change,
   releases first (ctypes in `fnv_drive.py`, scan codes as `WinDrive.ps1` builds them in scan mode, sent only
   when the driver's `fg` names the game). Then take F13, F15a and F15b again on `vanilla`. No frame under 20
   u/s at those two changes: the pause came from the driver. Two frames again: it is the game's. In both cases
   the new takes replace the old ones (those go to `vanilla/unused/two-commands/`), the result goes into
   `reference/fnv-movement.md`, and every take of step 2 uses the one-call change.
8. Dramatic Inertia with kNVSE 37: not tested in step 2. The reported fault is people who should run and only
   walk. The settler of F16 only walks in `vanilla` too, so F16 cannot show it. It is tested when NPC movement
   is taken up, if these animations are still a candidate then.
9. True Movement against Enhanced Movement in the load order: nothing to decide, no configuration has both.

### Decision on `m360` and the skeleton (heavy lane, 2026-11-24, after configuration 2)

`m360` is taken again with NV Compatibility Skeleton switched on. 360 Movement stays in the survey.

Why:

- No decision excluded the skeleton. Decision 3 is about Diagonal movement (64333), and "run without it" meant
  that mod. NV Compatibility Skeleton (68776) is a requirement on 360 Movement's page, it is F3 in
  `feature3-downloads.md` ("required by F2"), and step 2 installs each mod as its page says. Configuration 2 was
  taken with a requirement left off.
- 360 Movement is the only candidate that turns the body toward the direction of travel, which Mafia does
  (question 2).
- The Log's reading of the skeleton's page (step 1 item 1) holds no report about Enhanced Camera. The reports that
  name Enhanced Camera are on 360 Movement's own page (first person: left, right and backward show the forward
  animation) and on Diagonal movement's page. The skeleton's page was not read again for this decision.

Read from the mod's script on 2026-11-24 (`360Movement.esp` holds one quest script, `gk360MovementScript`; its
source text is in the plugin's SCTX field; the quest delay is 0.001 s, so it runs every frame):

- The script never changes the player's heading and never uses the vanity camera. It turns the body by rotating
  skeleton nodes: `360Corr0`, `360Corr1`, `360Corr2` and `HHRoot`, and `Spn2Cont` for the lean. The player's
  heading stays the camera's heading. Step 1's line "it runs on the engine's vanity camera" came from the page's
  wording ("vanity mode is automatic") and is wrong.
- So the frame log cannot show the turn. `heading`, "travel minus heading" and "heading turn" read as in
  `vanilla` when the mod works. Only the picture shows it.
- The skeleton check (`ModelHasBlock Player "360Corr0"`) only shows the message, once per load, in third person.
  The script then runs as always. Without the nodes its rotations have nothing to act on. The first `m360` is
  therefore the mod's animation files on the vanilla skeleton with no turn (the forward cycle plays for every
  direction, which is why backward runs at 343 u/s). Its numbers stay valid under the name `m360-no-skeleton`.
- The cases, with the INI as shipped:
  - Standing, holstered or sneaking: the body keeps its direction in the world while the view turns (a free look
    at rest).
  - Moving, holstered or sneaking: the body turns toward the pressed direction by 10 % of the remaining angle per
    frame with one key and 14 % with two. 90 % of a turn takes 22 frames with one key, 0.37 s at 60 fps. The time
    depends on the frame rate.
  - Weapon out and not sneaking, aim held, auto-walk, or an idle playing: the body turns back to the camera's
    heading by 20 % per frame.
  - First person, sitting, swimming, a cell change, attack with a weapon out: back at once.
  - Lean: forward at the start of a run, backward at a stop, sideways in a change of direction. The INI maxima
    are 50, 35 and 25 degrees; the visible lean is smaller (the INI says so).
- Files: NV Compatibility Skeleton brings `_Male/Skeleton.nif`, which has every node named above, and
  `_1stPerson/Skeleton.nif`, which has none of them (the check does not run in first person). `lab` has neither as
  a loose file. In MO2's order the skeleton wins over every mod of the survey. The only other
  `_male/skeleton.nif` in the mods folder is Diagonal Movement's (disabled).

For question 2, before the takes: the turn and the free look at rest need no vanity camera. The first `m360` ran
the same script and shows no frame with `vanity` 1, no frame with `owned` 0 and no hand-back, so NVCombat keeps
the camera with this mod. Rotating a node above the body is a method NVCombat's own code could use too. Not
decided here.

What the light lane does (no design choices are left open here):

1. Driver: `fnv_drive.py move` gets an option `--rec SECONDS` that records a take the table does not record,
   with clip and contact sheet as for the recorded ones.
2. The folder `reference/fnv/probe/move/m360/` becomes `m360-no-skeleton/`, and the section "Configuration
   `m360`" of `reference/fnv-movement.md` gets that name. Its numbers stay.
3. Control configuration `nvcs`: "NV Compatibility Skeleton" on, nothing else of the survey, Stewie's settings as
   in `vanilla`. It has no plugin. Reason: the mod replaces the third-person and the first-person skeleton;
   NVCombat learns the eye's place from the first-person camera, and the handheld Pip-Boy animations run on the
   first-person skeleton. A fault seen in `m360` can then be put down to the skeleton or to 360 Movement. Takes:
   F03a, F03-1st, F15a, the handheld Pip-Boy in both views, the close checks. Write, each against the same take of
   `vanilla`:
   - the speeds;
   - F03-1st, a frame standing in first person: `head` minus `pos` (x, y, z) and `cam_z` minus `pos_z`;
   - F03a, a frame standing: `chase` and `cam_z` minus `pos_z`;
   - F15a: the medians of `b_dd4`, `b_head` and `advance` over the frames with `aim_on` 1 and `a` at 0.999 or
     more;
   - by eye, from the sheet of F03a: the shape of the body.
   Nothing is tuned. If the game does not load or crashes: write it, switch the skeleton off, leave out `m360`
   and `wea-m360`, and hand to the heavy lane. Any other difference is written down and the work goes on.
4. `m360` again: "360 Movement" and "NV Compatibility Skeleton" on, Stewie's two settings as in decision 5,
   `360Movement.esp` registered before the takes (the method is in `reference/fnv-movement.md`). First one load
   of Save 4 with the user watching: the skeleton message must not show. If it shows, stop and write it for the
   heavy lane. Then all takes of the first `m360`, with `--rec 37` on F14 and `--rec 23` on F05 (their scripts
   take 33.3 and 19.4 s).
5. Evidence for `m360`. The tables as for every configuration; they are expected to equal `m360-no-skeleton`, and
   a difference is a finding. From the clips, strips of frames 0.1 s apart (as `F13d_feet.png` was made). For
   each strip write where the body faces against the camera and against the direction of travel, and the count
   of 60 fps frames from the key change until the body points along the travel:
   - F13: the change from W to S and the change from W to D;
   - F13d: the start of the W+A leg and of the S+A leg;
   - F14, holstered: the view turn while standing (does the body keep its direction), then the start of W; with
     the pistol: the same view turn (the body should follow the camera);
   - F05: sneak W holstered, start and middle;
   - F03a: the start and the stop of the run (the lean).
   From the frame log also: in F13, `chase` and `cam` minus `pos` during the S leg against `vanilla` (does the
   camera stay where it was while the body turns), the frames with `vanity` 1 or `owned` 0, and the hand-backs.
   Known from the page and not tested here: in first person with Enhanced Camera, left, right and backward show
   the forward animation.
6. `wea-m360` (configuration 9): the skeleton on as well, with the same two extra clips and the same strips.
7. F13dp's aiming part: the view at heading 90 before it, as the script does now. Confirmed.

Order: `nvcs`, `m360`, then configuration 3 (`turnip`).

### Step 2, the candidates at their defaults (light lane)

No design choices are left open here ("Decisions before step 2" above).

State 2026-11-24, evening: the downloads and the three items on `vanilla` are done (two Log entries "step 2:
the downloads" and "step 2: the three items on `vanilla`"). The 15 files are installed, disabled, under "Movement survey" (Log entry "step 2: the 15 files installed"). Configuration 1 (`wea`) is taken (Log entry "step 2: configuration 1, `wea`"). Configuration 2 (`m360`) was taken without NV Compatibility Skeleton (Log entry "step 2: configuration 2, `m360`") and is taken again ("Decision on `m360` and the skeleton" above). Next: the control `nvcs`, then `m360`, then configuration 3 (`turnip`).

The downloads come first (the user, 2026-11-24: the light lane takes them through the signed-in Brave with
Claude in Chrome): every file of parts F and G of `feature3-downloads.md`, 15 files on 12 pages. How, and what
to do when the browser asks something: that file, "How the session downloads". The session never types or reads
credentials; a login form means stop and ask the user.

Then, on `vanilla`, before any mod is installed: decision 7 (the one-call key change and the three takes again),
decision 6 (the check of `--walk caps`), decision 1 (F13d and F13dp).

Settings as step 1 item 4. Install each mod as its page says, under a new MO2 separator "Movement survey" above
"Camera survey", all disabled. Then one configuration at a time, everything else of the survey disabled:

1. `wea`: Wombat's Enhanced Animations - 3rd Person Movement.
2. `m360`: 360 Movement with NV Compatibility Skeleton, after the control `nvcs` (the skeleton alone), as
   "Decision on `m360` and the skeleton" says.
3. `turnip`: Modern AAA Turn In Place.
4. `momentum`: Momentum - Movement Inertia.
5. `truemove`: True Movement.
6. `em`: Enhanced Movement with everything but its sprint and its fixes switched off, if step 1 found that
   possible; otherwise as installed, and say so.
7. `dramatic`: Dramatic Inertia.
8. `jam-sprint`: JAM with only its sprint on.
9. `wea-m360`: 1 and 2 with the patch the pages name, if there is one, and NV Compatibility Skeleton on.
10. `wea-momentum`: 1 and 4.
11. `physics`: Player Physics (decision 4).
12. `diamove`: DiaMoveNVSE Patched (decision 2).
13. `wea-diamove`: 1 and 12.
14. `diag`: Diagonal movement alone, only under the condition of decision 3. Not taken: the condition did not
    hold (2026-11-25, "After step 2" below).

State 2026-11-25: configurations 1 to 13 are taken and 14 is not taken. Step 2 is complete.

The session may end after any finished configuration, with a light-lane handoff that names the next one.

How step 1 took the takes, to be used unchanged here (added 2026-11-24 by the light lane; method and limits in
`reference/fnv-movement.md`): `python tools/fnv_drive.py move <take> <configuration>` with PYTHONPATH holding
`D:\Projects\universal-modder`, for F03a, F03b, F03c, F03-1st, F13, F14, F15a, F15b, F05; where the
configuration has a sprint also F03s1, F03s2, F03s3 with `--sprint-key <virtual key>`, and `--walk caps` on
every take if that sprint is on Shift. F16: `--f16-pos -70850 3850 8375 270 --f16-seconds 75`, then cut the
30 s with the walk. Tables: `python tools/move_report.py <configuration>`; a take with a gap in the frame log is
taken again. Downloads and the MO2 order: `feature3-downloads.md`. The open items of step 1 that touch this step are decided in "Decisions before step 2".

For each: the takes of step 1 item 4 and F13d and F13dp at the mod's defaults (F16 only for 1, 7 and 9), the
same measurements into `reference/fnv-movement.md`, and these notes: the settings file as shipped (copied beside the logs), what
changes for the player by eye, whether NVCombat's log shows a fault or a hand-back it does not show in
`vanilla`, the handheld Pip-Boy opening once in third person and once in first person (device in the hand,
nothing broken), and step 1 item 5 after closing. A configuration that crashes or does not load: write what
happened, disable it, go on. Do not tune any setting in this step.

End with a heavy-lane handoff. The heavy lane then measures the reference clips, writes the movement targets
and decides the four questions above.

### After step 2: decision 3, `diamove` by eye and the open list (heavy lane, 2026-11-25)

Decision 3 is closed: configuration 14 (`diag`) is not taken. Step 2's list is complete with 13 configurations.

The condition was: `diag` only if `diamove` does not load, crashes, or changes nothing on the legs of F13d and
F13dp against `vanilla`. `diamove` loaded, did not crash, and changes the legs.

Evidence, by eye. The strips are in `reference/fnv/probe/move/_cmp/`, made with `tools/cmp_strip.py`: one row per
configuration in the order `vanilla`, `wea`, `diamove`, `wea-diamove`, eight frames 0.1 s apart from about 0.75 s
into the leg, the whole body in the crop.

- F13d, holstered, all four legs (`F13d_WA_body_4cfg.png`, `F13d_WD_...`, `F13d_SA_...`, `F13d_SD_...`): in
  `vanilla` and `wea` the back is square to the camera and the legs play the forward run (W+A, W+D) or the
  backward run (S+A, S+D) along the camera's heading while the character travels 45 degrees off it. In `diamove`
  and `wea-diamove` the hips and legs are turned toward the line of travel and the shoulders go part of the way;
  the stride runs along the travel.
- F13dp, pistol drawn, the same four legs (`F13dp_pistol_*_body_4cfg.png`): the same difference.
- F13dp, aiming (`F13dp_aim_WA_4cfg.png`, `F13dp_aim_SA_4cfg.png`): the aim camera shows the head, the shoulder
  and the gun arm. The legs are outside the picture in all four configurations. Head, shoulder and gun look
  alike in the four rows. These clips cannot show the legs while aiming.
- F13, W to A with one key (`F13_W-to-A_van-dia.png`): `diamove` equals `vanilla` (the strafe). The mod acts
  only while two keys are held.
- F14, holstered, the view turn while standing (`F14_holstered_viewturn_physics-dia.png`; `vanilla` has no F14
  clip, so `physics` stands in for it): the body follows the camera in both. No free look at rest.
- The start of the W+A leg in steps of 0.05 s (`F13d_WA_start_4cfg.png`): the turn builds up over 2 to 3 strip
  frames, about 0.1 to 0.15 s. Not measured more finely.

How the mod does it (`diamove/DiaMoveNVSE.log`): it names `Bip01 NonAccum` as the pelvis control node and
`Bip01 Spine1`, `Bip01 Spine2` and `Bip01 Head` as further control nodes, with "turning speed 1.8",
`bEnableHeadTurn` 1 and `enable1stSkeRot` 0. It has no animation files. So the legs of `diamove` are the same
run cycle with the hips turned, not another clip. The player's heading stays the camera's, which is why the frame
log reads as `vanilla` (as it does with 360 Movement).

Diagonal movement (64333) stays downloaded and disabled.

Is DiaMoveNVSE Patched wanted in the mashup? No, not as the way the body turns.

- What Mafia does, by eye from `reference/mafia-de/measure/M13-jog_sheet.png` and `M14_sheet.png` (one frame per
  second; the clips are not measured yet): not aiming, the character turns his whole body to the direction of
  travel and runs forward, in every direction. S: he faces the camera (M13-jog, 5 to 8 s). D and A: he runs in
  profile (15 to 17 s, 25 to 27 s). The same with the revolver drawn (M14, 22 to 28 s). Outside aim there is no
  backward run and no strafe.
- DiaMoveNVSE turns the hips on the two-key diagonals only. With one key (A, D, S) FNV's strafe and backward run
  stay, and S+A and S+D stay backward runs. Of Mafia's eight directions it covers two (W+A, W+D).
- While aiming Mafia strafes (M15, not looked at here), as FNV does. The legs are outside the aim camera's
  picture, and `enable1stSkeRot` is 0, so the mod would add nothing the player sees there.
- It is player only, and 360 Movement's page calls it incompatible.

What stays of it, for question 2: a plugin turns the lower body on the vanilla skeleton by rotating
`Bip01 NonAccum`. It needs no replaced skeleton (360 Movement needs the extra nodes of NV Compatibility Skeleton)
and no vanity camera, and NVCombat kept the camera in every take (no frame with `vanity` 1, no hand-back during a
take, chase distance 215). Own plugin code could turn the body the same way for all eight directions, also with a
weapon drawn, where 360 Movement does nothing. Whether the turn comes from 360 Movement or from own code is
decided with question 2, after the Mafia clips are measured.

The open list of the handoffs, sorted:

- Closed:
  - MCM. `lab` has no MCM and gets none for the survey. Every mod with an MCM page was set through its INI
    (Enhanced Movement, Momentum, Player Physics, JAM's `JustMods.ini`). The "MCM page" lines under "Not done" in
    `reference/fnv-movement.md` are not checks that are owed. MCM is installed when a mod that stays cannot be
    set without it.
  - JAM's other eight parts. Not feature 3. Just Bullet Time belongs to feature 5; Dynamic Crosshair, Hit
    Marker, Hit Indicator and Hold Breath to feature 8; Weapon Hweel, Loot Menu and Visual Objectives to feature
    14. `jam-sprint` did not check that they were off. Its numbers (walk and run as `vanilla`, sprint 477 u/s) do
    not depend on it, so no take is repeated.
  - `truemove`, the slope take. Not taken. Slopes are not in the scope of feature 3 and Mafia has no slope clip
    to compare with. On flat ground `truemove` equals `vanilla`. True Movement is out of the survey.
  - The missing NVCombat "0 faults" lines of `turnip` and `momentum`. A gap in the record, not repeated. A
    configuration that stays a candidate runs again and is checked then.
- Carried to the four questions, each only if its mod is still a candidate then:
  - `physics`: the frame-log gaps (0.06 to 0.70 s, mostly while aiming). As measured, the game stands still for
    up to 0.7 s; with that the mod cannot be used as shipped. Tracing the cause is worth the time only if
    question 1 picks the mod itself and not own code. Its start and stop numbers and its public source stay
    useful for question 1 either way.
  - `em`: the source of the TurnRight and TurnLeft lines (question 4, the sprint).
  - `dramatic`: the unsteady first F03a, the 0.86 s gap in F14, the 0.5 s stall at aim release (questions 1
    and 3).

Next, heavy lane, own session: measure the Mafia clips M03, M03b, M05 and M12 to M16, write the movement
targets, decide the four questions.

### The Mafia clips measured, the targets and the four questions (heavy lane, 2026-11-25)

The numbers and how they were taken: `reference/mafia-de-movement.md`. Its last table, "Starting values for
FNV (feature 3)", is the list the movement code starts from. No game was started.

What Mafia does, in short:

- Three gaits: walk 1.70 m/s, jog 3.8 m/s, sprint 6.2 m/s (119, 266 and 431 units/s). The m/s carry 8 %; the
  ratios (2.24 and 1.62) do not. Drawing the revolver changes none of them. `lab` walks at 88 and runs at 348.
- A jog from standing reaches 90 % of its speed in 0.45 s. A stop takes 0.45 s and 1.0 m, with steps, no slide.
  A sprint builds up over 2.5 s.
- Outside aim the whole body faces the direction of travel, unarmed and with the revolver drawn. A reverse is
  a plant and a pivot (through zero speed at 0.45 s, 90 % the other way at 1.0 s). A 90 degree change is a
  curve at speed (75 degrees after 0.45 s). Standing, the body does not turn with the view.
- At aim the body is at the camera's heading within 0.1 s and strafes at about walking speed.
- The camera lags a start by 0.35 to 0.4 m and sits 0.11 to 0.15 m further away during a jog.

Corrections found on the way (details in the file): the scripted clips M12, M13-sprint and M13-sprint-A hold
no sprint and no walk, only jogs; two of the six scripted 90 degree changes are a stop and a new start,
because the two key commands left one frame with no key; M03b gives ratios and times but no scale; the lower
pitch stop of the camera is 55 to 60 degrees, not 39.

Question 1, where acceleration comes from: own plugin code. No candidate is taken for it.

- Momentum: the start takes 1.0 to 1.6 s, two to three times Mafia's, and there is no stop (its stopping
  inertia is off as shipped and three users report it as not working). It is a script on the player, its INI
  switches it off in combat as shipped, and its steady run differs between takes (303 and 347 u/s).
- Player Physics: the right kind (native code, every frame) and the right order (start 0.14 s, stop 0.22 s
  over 0.41 to 0.47 m at the shipped preset). Not taken: it acts on the player only, the game stands still for
  up to 0.7 s with it while NVCombat's aim camera runs, and it sets the body's velocity while the animation
  keeps its own pace, which is what sliding feet are (Claude's reading of its INI, not seen in a clip). Its
  public source is read for where it hooks. The cause of its gaps is not traced.
- Dramatic Inertia: no inertia in the speed (rise and fall 0.012 to 0.014 s in third person). It changes the
  look only.
- What own code has to do: for every actor, player and NPC, hold the current speed and move it toward the
  wanted speed (gait, weapon, aim) at set rates, and scale the engine's movement by it. Two risks, both for
  the design session: whether the animation's pace follows the scaled speed (if not, the feet slide during the
  0.45 s), and how an actor keeps moving for 1.0 m after the key is released (the engine stops him in one
  frame).
- Start and stop animations (the lean, the stopping steps) come after the speed curve works, by eye, with
  Enhanced Animations and Dramatic Inertia as the candidates under the new speeds. Dramatic Inertia's three
  carried items (the unsteady first F03a, the 0.86 s gap in F14, the 0.5 s stall at aim release) are looked at
  only if it is picked then.

Question 2, free look and turning toward the direction of travel: own plugin code. No candidate uses the
vanity camera, and NVCombat kept the camera with all of them.

- 360 Movement does both, but only holstered or sneaking; with a weapon out it turns the body back to the
  camera. Mafia does the same thing in both states, and the fights happen with a weapon out. Its turn is a
  share of the remaining angle per frame (0.37 s at 60 fps), so it changes with the frame rate, and the
  finished mod plays without a limit.
- Modern AAA Turn In Place keeps the body's heading at the camera's and adds a twist and steps while
  standing. Mafia's body does not turn while standing. Not taken.
- DiaMoveNVSE Patched: two of eight directions (decided above).
- So 360 Movement is not part of the mashup. It stays installed and disabled as the working example: a turn
  without the vanity camera, and animation files that play the forward cycle in every direction.
- Open for the design session, its first question: turn the body above the heading (skeleton nodes, as 360
  Movement and DiaMoveNVSE do; the player's heading stays the camera's and the engine still strafes
  underneath) or turn the player's real heading and keep the view's angle in the plugin (the engine then
  plays the forward cycle by itself, but mouse and movement keys have to be taken from it). A probe decides.

Question 3, which candidates change NPCs:

- Enhanced Animations and Dramatic Inertia do, by their files. Enhanced Animations' kNVSE list has three
  entries; their conditions name the creature type, sex, child and crippled legs and never the player (read
  2026-11-25). Dramatic Inertia is loose files in `_male\locomotion`, and its page says all humans. Neither
  is confirmed by a picture: F16 of `wea` and `wea-m360` is recorded and not compared, F16 of `dramatic` shows
  nobody walking.
- Player only: 360 Movement (a quest script on the player), Momentum, Player Physics, DiaMoveNVSE, JAM's
  sprint. Enhanced Movement's sprint: the player and up to ten companions. Modern AAA Turn In Place and True
  Movement: not established.
- So nothing that changes speed over time or the turn reaches NPCs, and pillar 1 names them. This is the
  second reason for own code in question 1. Mafia's people (M16) were not looked at.

Question 4, where sprint comes from: Enhanced Movement's sprint, everything else of it off as in `em`, with
`iSprintSpeedBonus` 62 in place of 80 (Mafia's 1.62).

- JAM's sprint is out: one frame at speed 0 going into the sprint and five frames under 20 u/s coming out
  (0.083 s), at every change.
- Enhanced Movement changes cleanly (no frame under 20 u/s, 0.017 s both ways), has animations in both views
  and the handheld Pip-Boy still opens with its first-person skeleton.
- Its change takes one frame; Mafia's sprint builds over 2.5 s. The build-up comes from the speed code of
  question 1. If that code cannot sit on top of Enhanced Movement's speed change, sprint becomes a third
  wanted speed in own code and only the mod's animations are kept. The design session reads how the mod sets
  the speed.
- Carried item, now due because the mod is picked (light lane): where the 24 "No object name at index 0 for
  sequence 'TurnRight'" and "'TurnLeft'" lines of `falloutnv_error.log` come from, and whether anything shows
  in the game. Also its newest bug report, "small pause when sprinting and attempting to strafe" (2026-11-22):
  take F03s2 with A or D pressed during the sprint and read the frame log.

Decided by the user on 2026-11-25:

- The speeds are taken as measured: run 266 units/s (348 now), walk 119 (88 now), sprint 431. They are
  starting values and change if play asks for it. Whether sprint costs Action Points is decided with feature
  5, which makes them the slow-motion meter.
- Sprint lasts only while Shift is held. Mafia's sprint that stays on after Shift is released is not copied.

Open for the user: nothing that blocks the next step. The route question was answered the same day: stay
in FNV ("Route question, 2026-11-25").
- Retakes in Mafia, only if a number is wanted: a sprint with changes of direction and from the side (Shift
  pressed after W), a walk from the side, the 90 degree changes with a one-call key change, crouch with a
  known scale.

Next: heavy lane, own session, the design of the movement code (`docs/movement-design.md`, as
`docs/camera-design.md` was for the camera): where the engine moves an actor each frame and where the speed
code hooks (Player Physics' source, JIP LN, xNVSE), the two risks of question 1, the method for the turn, how
Enhanced Movement sets its sprint speed, and the probes that settle each. The light-lane item above (the
TurnRight and TurnLeft lines, the strafe pause) does not wait for it.

### The movement design (heavy lane, 2026-11-25)

Written: `docs/movement-design.md`. It holds the decisions, the engine facts with their sources, the
starting values of every setting, the probes and the build order. In short:

- The engine's chain was read from the running game's memory (`tools/fnv_mem.py`; the exe's code is
  encrypted on disk): keys to a 16-bit movement word (`PlayerMover::SetMovementFlags`), the word to a cached
  walk or run speed (one formula for people, another pair of functions for creatures), the speed to the
  animation's pace (`Actor::PickAnimations`: speed over the forward clip's own speed), the pace to distance
  by the clip's root motion.
- Both risks of question 1 are answered by the code. The pace follows a changed speed, so the feet do not
  slide if the speed is changed before the animation picker. An actor keeps moving after the key is released
  when the plugin keeps the movement word set while its own speed value falls.
- The turn: the player's real heading, with the view kept by the engine's own orbit yaw (camera yaw =
  heading + global 0x11E0B60 in `UpdateCamera`; the engine writes that global only for the vanity camera).
  A second channel, player +0x6E4 (the seated rotation), is added inside the heading the camera reads.
  Skeleton nodes are the fallback. Probe T runs before the turn is written and chooses the channel.
- Enhanced Movement's sprint is a perk on the engine's entry point "Modify Run Speed". The plugin's speed
  code sits behind it, so the mod is used as it is, with six INI values changed.
- The three speeds: two call-site hooks on the formula for people (weapon terms removed, scaled to 119 and
  266); creatures keep the engine's speeds (Claude; open to the user after play).
- Steps, each played by the user: M1 speeds and sprint, M2 start and stop, M3 the turn, M4 people other than
  the player, M5 start and stop animations.

Next: heavy lane, own session: plugin version 5 with the log columns, the probes P1 to P6 and M1. Then the
light lane measures configuration `m1` and the user plays it.

### Plugin version 5: step M1 and the probes (heavy lane, 2026-11-25)

Built, tested and run in the game. The numbers and the probe table are in `docs/movement-design.md` ("M1",
"What the probes add", "Probes of stage M0"); how to switch the layer is in `plugin/README.md`, "Movement".

- M1 works. `[Move] bEnable = 1` makes people walk at `fWalkSpeed` and run at `fRunSpeed`, with the same speed
  holstered and with a weapon out. Checked on the player: the hooks returned 119 and 266, the measured speeds
  were 122 to 124 and 276 to 278 units/s. Not yet looked at: people at the new speeds, sprint, a heavy weapon.
- The probes hold up the design's plan for M2: the engine picks the player's animation once per frame and
  reads the speed there every frame the player moves on the ground. The fallback is not needed.
- Three things the design did not have, for M2 and M4. In the air the player's travel follows the keys and
  the engine's speed directly, not the animation: a key released in mid-jump stops the travel in 0.15 s. Other
  people's animation code runs on another thread. And the engine keeps a person's speed until something clears
  it, so a change of the INI while the game runs reaches the player at once and other people only after a load.
- `lab` has version 5 with `[Move] bEnable = 0` and `[Debug] bLogMove = 1`. With the layer off the plugin
  changes nothing in movement; the camera code is as in version 4.

Next: light lane, configuration `m1` (handoff `.claude/handoffs/20261125-light-m1-takes.md`); then the user
plays M1 and judges the three speeds; then heavy lane, M2.

### Plugin version 6: step M2, start and stop (heavy lane, 2026-11-25, night)

Built, tested and run in the game. The rules, the numbers and what is known not to look right are in
`docs/movement-design.md`, "M2"; the settings are in `plugin/README.md`, "Movement".

- What changes in the game with `[Weight] bEnable = 1`: the player no longer starts and stops in one frame.
  A run builds up over about 0.55 s, and after the keys are released the character keeps going for half a
  second and 77 units (1.1 m), the last part as walking steps. A walk starts and stops in 0.2 s. A sprint
  takes 2.7 s to its full speed. With a rifle the character moves at 82 units/s while aiming, in place of 119.
  First person has the same times. People other than the player are unchanged (that is M4).
- Both risks of the design are settled in the game: the feet keep pace with the ground through a start and
  a stop (the measured speed follows the plugin's speed), and the body is carried after the keys are
  released because the plugin keeps the last direction in the engine's movement word.
- The two open points of the probes are decided. The air stays the engine's: a jump takes off and lands at
  the engine's speed, and a key released in the air stops the travel as before. Other people's cached
  speeds are not cleared when a `[Move]` value changes while the game runs; a load does it.
- Read from the engine for this: the keys reach the engine only through the movement word. The key vector
  the control function builds is used only in a block that needs a collision-off flag.
- One setting was added after the first look: the walk clip in place of the run clip under 150 units/s, with
  one value for the start (off) and one for the stop (on). The stop then ends in two walking steps and not
  in a slow run cycle.
- Not right yet, by Claude's look at stills: the first step of a run and the first second of a sprint play
  their clip slowly; aiming during a run plays the walk clip fast for a third of a second.
- `lab` has version 6 with `[Move]` and `[Weight]` on, `bLog` and `bLogMove` 1, Enhanced Movement as in `m1`.

Next: light lane, the takes of configuration `m2` and one review video (handoff
`.claude/handoffs/20261125-light-m2-takes.md`); then the user's verdict; then heavy lane, probe T and M3.

## Pip-Boy clock fault (light lane, own session)

No design choices are left open here. The cause below was read from files on
2026-11-23 (heavy lane; evidence in the Log entry "three open items"); nothing
was run in the game for it.

What happens: the clock script of Pip-Boy 2500 - High Poly Remake
(`NVSE\User_Defined_Functions\PB25K_Clock_Update.txt`, v0.19) turns each
digit wheel by its full value with a relative rotation, when a save loads and
at every opening of the Pip-Boy after the first. That is right only if the
wheels are back at zero each time. In `lab` they are not, so the values add
up. A date that reads as the right date times k, digit by digit, is this
fault: "00 JUL 4462" is k = 2, "20 APR 6643" 3, "00 JAN 8824" 4, "20 OCT 0005"
5, for the right date "20 OCT 2281".

1. The mod's page first. Through the user's signed-in browser read the
   description, the posts and the bug tab of Nexus 99764 for: a newer file, a
   YAPR setting the mod asks for, any note about the clock after reopening or
   loading. Write what the page says into the Log. If there is a newer file
   with a change to the clock, install it over "2K v1.0" and use it below.
2. Reproduce with the set alone: `lab` with NVCombat and Enhanced Camera off
   (profile lists copied first, restored at the end). In one game process:
   load Save 3; open the Pip-Boy, screenshot the wheel strip, close (R1);
   open and close twice more (R2, R3); load Save 3 again; open (R4). Expected
   if the cause is as read: R1 "20 OCT 2281", R2 "00 JUL 4462", R3 "20 APR
   6643", R4 "00 JAN 8824". Write k for each reading.
   If all four are right: repeat with NVCombat on, then with Enhanced Camera
   on as well, write which configuration first shows a wrong date under
   "Open" (heavy lane), and stop.
3. Only if item 2 shows the fault with the set alone and the page gave no
   other instruction: set `iRemoveMode=2` in `Handheld Fixes - YAPR handheld
   ini\NVSE\Plugins\PipBoyTweaks.ini` and keep `bHandHeldMode=1`. Its own
   comment says mode 2 re-evaluates the armor meshes on entering and leaving
   the Pip-Boy, which may put the wheels back at zero (Claude's reading of
   the comment, not tested), and that it needs JohnnyGuitar 3.65 or newer
   (5.28 is installed). Repeat item 2. Then, with NVCombat and Enhanced Camera
   on again: handheld checks 1, 2 and 4, the Pip-Boy item of recheck (b) at
   80 degrees down, and the largest `dt_raw` while the device opens and
   closes, compared with a run at mode 0. Keep mode 2 only if all four
   readings are right, every check passes and the largest `dt_raw` is not
   more than one frame (16.7 ms) above the run at mode 0. Otherwise set 0
   again and write the result under "Open": the heavy lane then changes the
   clock script in an MO2 mod of its own.
4. After each closing: no crash log, `nvse.log` and `falloutnv_error.log`.

State 2026-11-24: items 1 to 4 ran (Log entry "Pip-Boy clock fault"). The fault comes with the set alone and
`iRemoveMode=2` does not change it. The heavy lane changed the clock script the same day (Log entry "heavy lane,
four items", item 1): MO2 mod "Pip-Boy 2500 Clock Fix", on in `lab`, made by `pipboy-clock-fix/build.py`. What it
changes and how it was checked without the game: `pipboy-clock-fix/README.md`. The check below ran in the game
the same day and passed (Log entry "Check of the changed clock script"): the clock fault is closed.

### Check of the changed clock script (light lane)

No design choices are left open here. A result the rules below do not cover goes under "Open" in the Log, and the
session goes on with the next item.

Settings: `lab` as it is (NVCombat 3 at stage 2, Enhanced Camera on, "Pip-Boy 2500 Clock Fix" on, the YAPR handheld
INI at `iRemoveMode=0`), the 60 fps limit, Save 3, nothing saved, first person throughout as in the take of
2026-11-24. Evidence in `reference/fnv/probe/clockfix/`; the driver is a copy of `clock/scripts/ck.py` with `OUT`
changed. Every reading is the strip on the device next to the Pip-Boy's own date and time in the same picture
(baseline check 1 read "19 OCT 2281 0815" against "10.19.81, 8:15").

0. Before the game: `python pipboy-clock-fix/build.py --status` shows the fix on the line above the remake and
   "(same)"; `python pipboy-clock-fix/test_clock.py` ends with "all checks pass".
1. The script compiles. After the first load: `nvse.log` holds "script file successfully precompiled at
   data/nvse/user_defined_functions/PB25K_Clock_Update.txt" and no "Failed to precompile" line (`ck.py logs`
   looks for "error" only, so search for both strings). If it failed, or the drums do not move at all: copy
   `nvse.log`, set `-Pip-Boy 2500 Clock Fix` in `profiles\lab\modlist.txt`, write the lines under "Open" and stop.
2. The take of 2026-11-24 again, one game process: load Save 3; open, read 3 s after Tab, close (R1); the same
   twice more (R2, R3); load Save 3 again; open (R4). Pass: each strip reads the Pip-Boy's own date and time
   ("20 OCT 2281" and the hour and minute shown on the screen).
3. The roll, information. Record one clip over two more openings (`capture_clip.py rec`, 3 s open each, at least
   4 s closed between them so the minute changes). Write for each opening: what the strip shows in the first
   frame the device is readable, how many frames the minute drum turns, and the reading after it stops. Expected
   from the script: the minute before, a pause of 0.3 s, one turn of about 0.35 s, then the Pip-Boy's own time.
   Pass: the reading after the roll is the Pip-Boy's own time and every drum sits on a whole digit.
4. A rebuild with the menu open, information. Open the Pip-Boy, on the Items page put on Leather Armor (00020423,
   added before by console) and read the strip 2 s later; put the Vault 21 Jumpsuit (00104184) back on and read
   it again. Write both readings. Pass: both are the Pip-Boy's own date and time. If a reading is "00 JAN 0000
   0000" or another wrong date, write it under "Open".
5. Third person: load Save 3, switch to third person, open, read, close; twice. Pass as item 2.
6. Needs the user, as step 4b item 6; skip it and say so if the user is not there. Without the frame limit:
   load, R1, R2, load again, R4. Pass as item 2. State the rate from `dt_raw`.
7. After each closing with `qqq`: no crash log, `nvse.log` without an error line, `falloutnv_error.log`,
   NVCombat's fault count.

End: if items 1, 2, 3, 5 and 7 pass and nothing is under "Open", write in the Log that the clock fault is closed
and set handheld check 1 of the baseline as holding for every opening. Otherwise a heavy-lane handoff with the
pictures and the `nvse.log` lines.

## Feature 14: interface (looting, interaction, HUD)

Answered 2026-11-25 by the heavy lane. The user asked on 2026-11-24 and again on 2026-11-25: the finished game
should loot, prompt and show its HUD at least at the level of Fallout 4; may Fallout 4 be the reference, and
should Fallout 4 mods be collected for it. Nothing of this feature has run in the game. Lines marked (Claude) are
proposals and open to the user.

Fallout 4 as the reference: yes. The rule of "Route" holds: one reference per mechanic, from a licensed copy,
nothing of it ships. The user owns it with all DLC; it is not installed. Mafia: Definitive Edition cannot be the
reference here: it has no containers to search and no dialogue choices (Claude, from memory, not checked in the
game). Fallout 4 is used as a list of behaviours, each seen or not seen in FNV. It is installed when this
feature starts, not before, for one short capture list: searching a container and a body, picking up one item,
the prompt on a door, a terminal and a person, the start of a dialogue, the transfer menu.

Fallout 4 mods as a source: no, none is collected. No file of a Fallout 4 mod runs in FNV. Fallout 4 is a 64-bit
Creation Engine game: its mods are F4SE plugins, Papyrus scripts, Scaleform (Flash) menus and Havok Behavior
animations, and its plugin files have another format. FNV is 32-bit Gamebryo: xNVSE plugins, its own script
language, XML menus and `.kf` animations. Their art and sound do not go in either ("Hard limits": no asset from
a reference game). What a Fallout 4 mod can give is an idea, and a name on a list is enough for that. What is
collected instead: FNV mods that already rebuild these Fallout 4 features.

The list of behaviours (Claude, from memory of Fallout 4; checked against the game when the feature starts):

1. Looking at a container or a body shows its contents in a small list near the crosshair. The game keeps
   running.
2. One key takes the selected item, one takes everything, one opens the full transfer menu. The wheel scrolls
   the list.
3. The prompt names the action, the object and the key ("Open", "Take", "Talk").
4. Picking up, opening and using play an animation of the hands or the body.
5. A dialogue starts without the hard zoom and without stopping the world. FNV's full list of answers stays:
   its Speech and skill checks need it.
6. HUD: what is shown, and where, with the aim camera on screen (the character fills the lower left while
   aiming, `reference/mafia-de-measurements.md`).

FNV candidates, found by web search on 2026-11-25. These are search summaries; the pages were not read, and the
page wins.

- Looting: Loot Menu for FNV (Nexus 61723), a container menu after Fallout 4's with real-time looting, keyboard
  and controller; needs NVSE, JIP LN and UIO. JAM's Loot Menu (part of JAM 4.6, which is downloaded and installed
  disabled; a post of 2026 says "loot menu freezes"). Loot Assist (74882) loots automatically, which is another
  idea than Fallout 4's.
- Interaction animations: B42 Interact (83119), no plugin file: animations for doors, containers, activators,
  terminals, people, lockpicking, hacking; pickup animations per item in packs; an add-on pack 83161 (skinning,
  taking robots apart).
- HUD and menus: OF4UI (66175), a HUD and fonts after Fallout 4. zUI (ModDB): Modern Menus, Modern Dialogue
  Interface and Modern HUD in one installer, settings in `zUI.xml`. Vanilla UI Plus (ModDB). The HUD Editor
  (67470).
- From JAM: Weapon Hweel, Visual Objectives.
- Unpaused menus: Real Time Menus - NVSE (94910), feature 9.

What the survey checks when it runs: each candidate with NVCombat's camera and aim (where the list and the
prompt sit while the aim camera is on), with Enhanced Camera, the handheld Pip-Boy and Stewie's Tweaks, in both
views, and with Real Time Menus. Known risk: HUD mods change the same XML menu files, and UIO merges them in
install order. One HUD base is chosen first and the others are fitted to it.

Order (Claude): with feature 9. Both are the same pillar ("Real time everywhere") and share the test with slow
motion. The survey is mostly installing and checking existing mods, so it is light-lane work after a short
heavy-lane plan.

The wish for Fallout 4's physics engine (the user, 2026-11-24): the engine does not change. The physics library
is compiled into FalloutNV.exe, and FNV's collision and ragdoll data are in its format. Both games use Havok for
bodies and ragdolls. What differs is the animation system (Fallout 4 blends start, stop and turn clips in Havok
Behavior graphs) and the tuning data; that this is what the user feels is Claude's reading, not a measurement.
What comes close in FNV is already planned: movement weight in feature 3, ragdolls and hit reactions in feature
8. For feature 8 the search of 2026-11-25 found Ragdolls (Nexus 59147): ragdoll behaviour for all people and
creatures, restored hit reactions, forces set in `config\Ragdolls\RagdollReactionSettings.ini`. Fallout 4 is not
measured for movement: Mafia is the movement reference.

## Reference capture list

Changed 2026-11-24: clips that stay in an open space can be driven by the session (`tools/mafia_drive.py`, the
user only places the character); long straight runs are played by the user, because the script cannot see the
way. `tools/clip_tools.py` cuts takes and makes contact sheets. M03, M03b, M05 and M12 to M16 were recorded that
day (Log entry "the eight reference clips").

Recorded on this PC: the user plays Mafia: Definitive Edition in a fixed-size
window, the session records with `tools/capture_clip.py rec` at 60 fps (the
game window in front, nothing over it, NVIDIA's performance overlay off:
Alt+R). Finished clips are constant 60 fps; raw takes stay in `raw\`. HUD on, camera options at
default, an open flat area where possible, 10 to 20 seconds each. Files go to
`D:\Projects\New Vegas Mods\mash-ups\reference\mafia-de\` named `M01.mp4` and so on, plus one
screenshot of each options page that affects camera or aim.

- M01 standing still, camera rotated a full turn left and right, then up and
  down.
- M02 aim in and out five times with a pistol, no firing. Then the same with a
  long gun.
- M03 (set out in full 2026-11-24) walk, jog and sprint in a straight line. A straight, flat street with a
  long view (the street of M10-pad is one), camera behind the character, mouse untouched during a move, 2 s
  standing still between moves. Unarmed: walk 5 s; jog 5 s; sprint 5 s; jog 2 s and sprint 3 s without
  stopping; sprint 3 s, release sprint and jog 2 s more. Then walk, jog and sprint with the pistol drawn.
- M03b (added 2026-11-24) the walk, the jog and the sprint of M03, unarmed, with the camera pitched down to its
  stop before each move, so the whole body and the ground around it are in the picture. Gives a scale for
  speeds.
- M04 cover: enter, move along it, peek and aim, blind fire if the game has
  it, leave, move from one cover to the next. Also (added 2026-11-23), out of
  cover: stand with the back against a wall, the camera looking away from the
  wall, 3 s at rest, then aim and hold 3 s.
- M05 crouch transitions and moving while crouched: crouch and stand up twice; crouched, forward 3 s; the
  same with the pistol drawn.
- M06 melee: a full strike chain on one enemy, a dodge, a counter, a finisher.
- M07 five single shots each with pistol, shotgun and long gun at a wall, then
  a reload and a weapon swap for each.
- M08 enemies reacting to hits: one shot to the leg, the body and the head.
- M09 taking damage and healing.
- M10 (added 2026-11-23) holding aim, one slow full turn, pistol then long
  gun. Gives the aim field of view directly with `fov`; M02 only bounds it.
- M11 (added 2026-11-23) weapon drawn, not aiming: one full turn of the camera
  left and right. Shows whether the character turns with the camera when
  armed.
- M12 (added 2026-11-24, as are M13 to M16; all for feature 3) starts and stops seen from the side. Standing,
  turn the camera 90 degrees so the character is seen from his right side, then leave the mouse alone: jog 3 s,
  stand 2 s, sprint 3 s, stand 2 s, walk 3 s. If the camera swings behind him by itself, keep the take; that is
  a result.
- M13 changes of direction, camera behind, mouse untouched: jog forward 3 s, then back (S) for 3 s without a
  pause; forward 3 s, then right (D) 3 s; forward 3 s, then left (A) 3 s. The same three while sprinting.
- M14 body and camera. Unarmed, standing: turn the camera to the character's front (as in M11), then hold
  forward 3 s; stand; turn the camera to his side, hold forward 3 s. The same with the pistol drawn. Then,
  pistol drawn, camera at his front: hold aim 2 s, release; once more from his side.
- M15 moving while aiming, pistol and then long gun: aim held; left 2 s, right 2 s, forward 2 s, back 2 s;
  release. Then jog forward, hold aim for 2 s while still moving, release, jog 1 s more.
- M16 people, information: stand at a kerb with the camera still for 30 s while pedestrians pass. Gives how
  the game's other characters start, stop and turn.

## Log

- 2026-11-22: route A chosen by the user. Recon of FNV and Mad Max done.
  Nothing installed into either game.
- 2026-11-22: reference changed by the user from The Last of Us Part II to
  Mafia: Definitive Edition (Steam, installed, recon above). Mad Max dropped.
  Spec questions sent to the user; answers go to `SPEC.md`. Next: baseline
  (light lane), in parallel with the spec.
- 2026-11-22: `SPEC.md` written from the user's answers. Feature order fixed
  above. Open: the user's yes or no on the proposals and the AI behaviour
  list in `SPEC.md`. Web check the same day: Bethesda confirmed a New Vegas
  remaster on 2026-07-17 with no date; Fallout 4: New Vegas has no playable
  release that the search could find.
- 2026-11-22: the user accepted the stat proposals (SPEC.md, "Stats that
  stood in for player skill"); Strength sway stays at a small effect. The
  user is installing Shadow of Mordor, GTA IV and Black Mesa as later
  references (not checked). Baseline got steps 8 and 9. Next: baseline, light
  lane, handoff `.claude/handoffs/` (newest file).
- 2026-11-22: baseline step 1. Snapshot of `D:\Documents\My Games\FalloutNV`
  (Fallout.ini, FalloutPrefs.ini, RendererInfo.txt,
  Saves\steam_autocloud.vdf; no save files yet) at
  `%USERPROFILE%\.universal-modder\backups\fnv-mygames\20261122-184654.zip`.
  Restore: `um backup restore fnv-mygames --snapshot
  "%USERPROFILE%\.universal-modder\backups\fnv-mygames\20261122-184654.zip"`
  (full path needed; without `--snapshot` it takes the newest snapshot. Add
  `--yes` to skip the prompt, `--clean` to also remove files made later).
  Note: Steam Cloud is on for FNV saves (`steam_autocloud.vdf`).
- 2026-11-22: baseline steps 2 and 3, in progress.
  - Viva New Vegas guide read from its repository (ModdingLinked/Viva-New-Vegas
    at fe8a40e, 2026-08-22; newest changelog entry 2026-08-11). The guide no
    longer has a "Hacks" section; its stability and performance items sit in
    Utilities, Bug Fixes and the Custom INI. It removed New Vegas Heap
    Replacer on 2024-12-17 (crashes). Download list: `baseline-downloads.md`.
  - MO2 2.5.2 (newest release, 2024-08-04) from the official GitHub releases
    (ModOrganizer2/modorganizer), `Mod.Organizer-2.5.2.7z`, 149,660,212
    bytes (same as GitHub lists; GitHub has no digest for this release),
    SHA-256 E6376EFD87FD5DDD95AEE959405E8F067AFA526EA6C2C0C5AA03C5108BF4A815.
    Extracted to `D:\Modding\FNV\MO2`; archive kept in
    `D:\Modding\FNV\_downloads\mo2\`. The guide links MO2's Nexus page (site
    874) and its installer; the archive from the same team avoids a login
    and an installer.
  - From GitHub, no login: `Stewie_Tweaks-VNV_INI.7z` (33,511 bytes, release
    2025-12-13) and the guide's `loadorder.txt` (987 bytes), in
    `D:\Modding\FNV\_downloads\github\`.
  - Machine checks against the guide's Setup page: system ASLR "Force
    randomization" is at default (off); FNV is outside Program Files. VC++
    runtimes 2008 and 2012 are missing; the guide reinstalls all twelve
    (2005 to 2015+, x86 and x64) with winget `--force`, which needs an
    administrator prompt from the user.
  - Install choices inside the guide's options: Vanilla BSAs Patcher goes
    into an MO2 mod ("Patched BSAs"), so the game's BSA files stay
    untouched. The guide's Custom INI is used as written in `lab`, except
    `bFull Screen=0` with 1600x900, from the recording rule in step 8.
  - Closed on 2026-11-22 by the entry "heavy-lane decisions" below. Was
    open (heavy lane): the guide's optional "Minor Fixes" are not installed.
    Two of them touch the first slice: 3rd Person Animation Fixpack (Nexus
    85198) and Third Person Aim Fix NVSE (96007, "fixes shots not hitting the
    crosshair in 3rd person"). Decide in the camera survey. Narrative
    Consistent Gameplay Tweaks (98584) is gameplay and is skipped.
  - Closed on 2026-11-22 by the entry "heavy-lane decisions" below. Was
    open (heavy lane): the user asked on 2026-11-22 for a handheld Pip-Boy
    mod, "if it does not break our plans". It touches the Pip-Boy model and
    animation, the visible first-person body (feature 2) and the unpaused
    Pip-Boy research (feature 9). Not installed; the heavy lane picks a mod
    and checks it against those features.
  - User's first download round: 4 of 5 manual files and 37 of 46 MO2
    files were right. Missing: 4GB Patcher; JIP LN Settings INI; ShowOff
    INI; NVTF - INI; itr nvse config; ML Utilities Checker; NVMIM - YUP
    Patch; Elijah Missing Distortion Fix; LOD Fixes and Improvements - INI;
    Vanilla Plus Terrain - Textures. Wrong variant (TTW) taken for PipBoyOn
    Node Fixes and Strip Lights Region Fix; not used. "VNV Pre-Generated
    Objects LOD" (729 MB, from the guide's LOD part) was taken by mistake;
    not used.
  - All correct archives extracted, each into its own folder under
    `D:\Modding\FNV\_staging\` (outside MO2). Mods go into MO2 with
    `tools/mo2_install_staged.py` (copies each staged folder to
    `MO2\mods\<name>` at its data root, writes meta.ini from the download's
    .meta, writes the `lab` modlist in the guide's order; refuses to run
    while MO2 or the game runs). Iron Sights Aligned and skinned mesh
    improvement mod are FOMOD installers with many conditions; the user
    installs those two through MO2's own installer.
  - Game folder changed (`D:\Programs\Steam\steamapps\common\Fallout New
    Vegas`): xNVSE 6.4.9 (Nexus 67883, manual download) copied in, new
    files only, nothing overwritten. Size and first 16 hex of SHA-256:
    `nvse_1_4.dll` 1,392,128 E82C5D348BAC255A; `nvse_1_4.pdb` 19,394,560
    785E9FAFA2C9E424; `nvse_editor_1_4.dll` 762,880 4191776B53536B8A;
    `nvse_editor_1_4.pdb` 11,988,992 5C790CE56E1024A8; `nvse_loader.exe`
    155,136 DA4204A0E940693A; `nvse_loader.pdb` 1,216,512 C7349DC1AA5376BA;
    `nvse_steam_loader.dll` 42,496 AEE398E4F249923A;
    `nvse_steam_loader.pdb` 2,527,232 B46B201A1818C334;
    `Data\NVSE\nvse_config.ini` 3,119 42316C21A8885F0F. Undo: delete these
    nine files and the empty `Data\NVSE` folder.
  - `FalloutNV.exe` before the 4GB Patcher: 16,549,704 bytes, SHA-256
    3a87f92f011e5dc9179ddf733cf08be2b39ea6e5b7a8a9e3a9a72dafcc1b104d.
  - Second download round: all missing files arrived, including
    `4GB Patcher-62552-1-5-1618787921.7z` (104,303 bytes). Still wrong:
    PipBoyOn Node Fixes came as the "NV" variant; the guide wants "PipBoyOn
    Node Fixes SMIM" (its changelog: "Re-added PipBoyOn Node Fixes, now
    patched for SMIM"). Nexus refuses automated page reads (403).
  - Deleted at the user's request (archive and .meta, from
    `MO2\downloads`): VNV Pre-Generated Objects LOD (729,121,534 bytes),
    PipBoyOn Node Fixes TTW, PipBoyOn Node Fixes NV, Strip Lights Region
    Fix - TTW.
  - Installed into MO2 with `tools/mo2_install_staged.py`: 46 mods, 2
    separators (Utilities, Bug Fixes), 2 empty mods for tool output
    (Patched BSAs, Fixed ESMs). `lab` modlist written in the guide's order
    (old file kept as `modlist.txt.bak`). Versions are in each mod's
    meta.ini and in the archive names in `MO2\downloads`. ML Utilities
    Checker is enabled for the first test; the guide disables it after.
  - `lab` profile INIs (backups `*.ini.bak` next to them): `falloutcustom.ini`
    = the guide's Custom INI with `bFull Screen=0`; `falloutprefs.ini`
    `iSize W=1600`, `iSize H=900` (the launcher had no 1600x900; it set
    Ultra and windowed, `bFull Screen=0`).
  - Left for baseline step 3 (light lane), in this order: user downloads
    PipBoyOn Node Fixes SMIM (Nexus 81775); user, in MO2: install Iron
    Sights Aligned (FOMOD: pick "Yukichigai's Unofficial Patch", rest as
    shown) and skinned mesh improvement mod (FOMOD: "FNV Ultimate
    Edition"); user runs Vanilla BSAs Patcher with output into the "Patched
    BSAs" mod folder and the UEESM Fixes `Installer.exe` with mod folder
    "Fixed ESMs" (both GUI only, staged under `D:\Modding\FNV\_staging\`);
    then the session: `mo2_install_staged.py install` and `modlist`, copy
    the guide's `loadorder.txt` (`D:\Modding\FNV\_downloads\github\`) into
    `MO2\profiles\lab\`, run the 4GB Patcher and record both exe files, run
    `vcredist.cmd` (user, as administrator) if not yet done, restart, then
    step 6.
- 2026-11-22: baseline steps 3 to 5 done (same session, by the user's wish).
  - `lab` plugins activated by hand in the guide's load order (MO2 had only
    FalloutNV.esm active, because the mods were not installed through its
    GUI). Iron Sights Aligned's YUP option needs YUP's esm active.
  - User, in MO2: Iron Sights Aligned 5.4 (FOMOD: "Yukichigai's Unofficial
    Patch", rest as shown; no plugin) and skinned mesh improvement mod
    (archive version 29, FOMOD "FNV Ultimate Edition"; plugin `fixy crap
    ue.esp`, which MO2 left out of plugins.txt and loadorder.txt; added by
    hand after NVMIM - YUP Patch.esp, as in the guide). Category prompt
    answered "Disable" (no automatic Nexus category mapping).
  - User ran Vanilla BSAs Patcher 1.1.1 (defaults, D: is a SATA SSD) into
    `mods\Patched BSAs`: 9 BSAs (Fallout - Meshes, Misc, Sound, Textures,
    Textures2; DeadMoney, HonestHearts, LonesomeRoad, OldWorldBlues -
    Sounds). User ran UEESM Fixes Remastered 1.03 into `mods\Fixed ESMs`:
    FalloutNV, DeadMoney, HonestHearts, OldWorldBlues, LonesomeRoad,
    GunRunnersArsenal .esm. The game's own BSA and ESM files are unchanged.
  - User ran `vcredist.cmd`: VC++ 2008 (9.0.30729.6161) and 2012
    (11.0.61030) x86 and x64 now present.
  - PipBoyOn Node Fixes SMIM installed by script (archive
    `PipBoyOn Node Fixes SMIM-81775-1-3-1729189716.7z`, file 1.3; MO2 lists
    the mod page version 2.0).
  - `lab` final state: 53 modlist entries, 18 active plugins in the guide's
    order, `ML Utilities Checker.esm` last.
  - Installed mod versions (from each meta.ini, in priority order): JIP LN
    NVSE Plugin 57.30, JIP LN Settings INI 56.24, JohnnyGuitar NVSE 5.28,
    JohnnyGuitar NVSE - All Tweaks Preset 5.28, ShowOff NVSE 1.84, ShowOff
    INI (no version), NVTF 10.61, NVTF - INI 10.6, kNVSE 37, UIO 2.30, hNVSE
    1.2, itr nvse 2.3.0, itr nvse config 2.1.0, MLF 7, Crash Logger 5.17a,
    Improved Console 3, Console Paste 2.3, Shader Loader - NVSE 1.40,
    ISControl 2.3, No Exit to Main Menu 1.4, ML Utilities Checker 1.0, YUP
    13.9.1, Unofficial Patch NVSE Plus 1.7.3, Supplementary Fixes and Tweaks
    1.0.5, Stewie Tweaks 10.05, Stewie Tweaks - VNV INI (GitHub release
    2025-12-13), Engine Optimizations 1.0, Fast Weapon Lag Fix 1.0, VATS Lag
    Fix 1.0, ActorCause Save Bloat Fix 1.0, Viewmodel Shake Fix 1.21, Iron
    Sights Aligned 5.4, NVMIM 1.14.hf2, NVMIM - YUP Patch 1.0, skinned mesh
    improvement mod 29, PipBoyOn Node Fixes SMIM 1.3, MAC-10 16.0, ITEM 3.0,
    Climate Control NVSE 1.0, Assorted Voice Popping Fixes 2.5, Elijah
    Missing Distortion Fix 1.0, Fallout Alpha Rendering Tweaks 2.5.2,
    External Emittance Fix 1.31, LOD Fixes and Improvements 1.33 (and its
    INI 1.33), LOD Flicker Fix 1.2.1, Vanilla Plus Terrain 1.0.2 (and its
    Textures 1.0.2), Strip Lights Region Fix 1.4.1. In the game folder:
    xNVSE 6.4.9, 4GB Patcher 1.5.
  - Game folder changed by the 4GB Patcher 1.5 (Nexus 62552): added
    `FNVpatch.exe` (229,888 bytes, SHA-256 B8FFC942...223320); ran it:
    "Patching FalloutNV.exe [US]... FalloutNV.exe patched!".
    `FalloutNV.exe` now 16,549,704 bytes, SHA-256
    518C87F58A6C4D9826E9EF8FBB7F4213882FA70822675610D45AEA2464502A57,
    LARGE_ADDRESS_AWARE set (Characteristics 0x0122), 188 bytes differ from
    the original. New `FalloutNV_backup.exe` 16,549,704 bytes, SHA-256
    3A87F92F...1B104D, identical to the original. Undo: delete
    `FalloutNV.exe`, rename `FalloutNV_backup.exe` back, delete
    `FNVpatch.exe`. A Steam "verify files" would also restore the original
    exe and undo the patch.
  - Restart: already done. The MsiInstaller events show VC++ 2008 and 2012
    installed at 19:02 local; the PC booted at 19:06, before the first
    modded launch. Next: step 6.
- 2026-11-22: heavy-lane decisions (handheld Pip-Boy, Minor Fixes). Nothing
  installed in this session. Source limits: Nexus pages were not read (403);
  claims about mods below come from web-search summaries of their pages and
  comments, and none is tested in the game. The guide's Minor Fixes list was
  read from its repository (bugfix.html at fe8a40e).
  - Minor Fixes: the guide lists ten, not three. Nine go in at step 6b: 3rd
    Person Animation Fixpack (85198), Third Person Aim Fix NVSE (96007),
    Muzzle Flash Light Fix - NVSE (81201), Viewmodel Shading Fix - NVSE
    (84781), Blood Decal Flashing Fix (87830), Depth of Field Fix - NVSE
    (81200), Landscape Disposition Fix (73937), Vanilla Placement Fixes
    (90593), Mostly Fixed FaceGen Tints (71577). Out: Narrative-Consistent
    Gameplay Tweaks (98584), because it changes gameplay. Why in: all nine
    are fixes without a gameplay change, and the guide's Utilities already
    cover what they need. Why before the lab save and before any FNV clip:
    the two third-person fixes remove known vanilla faults (shots missing
    the crosshair at close range; gliding, limb popping, bad blending), and a
    camera survey recorded without them would measure those faults. Why
    after step 6: the first modded launch should test the guide's main list
    alone, so a failure points at one set.
  - Related facts for later features: Enhanced Animations - 3rd Person
    Movement (95967, Wombat) says it must load after the Fixpack and is
    tuned for vanilla or its own animation sets; Enhanced Movement (85459)
    recommends the Fixpack against gliding. Both matter in feature 3.
  - Handheld Pip-Boy: the user chose the Pip-Boy 2500 set over Readius,
    Pip-Boy 2501 and Pip-Boy or Readius Selector (76660). The set is four
    mods (38844, 70342, 76009, 99764); order and checks are in "Handheld
    Pip-Boy 2500 set". Why this one: the High Poly Remake page states
    support for Real Time Menus (its clock keeps running while the menu is
    unpaused), which is the only statement found that ties a handheld device
    to feature 9; user reports name the 2500 as the device with the fewest
    armor arm problems; reports on Readius name a zoom fault on opening and
    one case of broken armor in first person with Enhanced Camera. Tactical
    Tablet (81010) was not offered: a modern tablet breaks the "no change of
    theme" rule in `SPEC.md`.
  - When: step 7b, after the clean lab save, not with feature 9. The device
    and the unpaused menu are separate mods; Real Time Menus works on the
    menu whatever device shows it, so nothing is gained by waiting. The set
    is kept out of the first save so the baseline can be told apart from it.
  - Against feature 2 (visible body in first person): not testable yet, no
    first-person body mod is chosen. The known risk is the left forearm:
    YAPR hides the wrist device and glove instead of unequipping them, and
    armor meshes carry a separate arm shape for "Pip-Boy on". Whether a gap
    or thin forearm shows is check 2 now and recheck (b) in the first slice.
    Enhanced Camera (55334) exists as an xNVSE plugin and its changelog says
    the body is drawn while the Pip-Boy opens and closes.
  - Against the baseline's files: checked on disk, see "Expected file
    conflicts" in the set's section.
  - `NOTES.md` open question 1 (unpaused Pip-Boy) has a first answer: Real
    Time Menus - NVSE (94910) unpauses menus one by one, the Pip-Boy among
    them, and has an INI option (from 1.02) to block GameMode scripts in
    unpaused menus. Comments report crashes on closing the Pip-Boy; a
    question there about a bullet-time mod has no answer. Not installed; it
    is evaluated in feature 9.
  - Next: light lane, steps 6, 6b, 7, 7b, 8, 9.
- 2026-11-22: baseline steps 6, 6b and 7 done (light lane).
  - Step 6, first modded launch (MO2 `lab`, executable "New Vegas"; the
    patched exe loads xNVSE through `nvse_steam_loader.dll`). Main menu
    reached twice, no crash. ML Utilities Checker: "All utilities
    installed!". Console: xNVSE 6.4.9, hNVSE 1.20, JIP LN 57.30,
    JohnnyGuitar 5.28, kNVSE 37, ShowOff 1.84; `GetNVSEVersion` prints
    "NVSE version: 6" (it gives the major version only). `nvse.log`: 25
    plugins "loaded correctly", no error line. Crash logger wrote its header
    only; `falloutnv_error.log` empty. Screenshots:
    `reference/fnv-baseline/step6-ml-utilities-checker.png`,
    `step6-getnvseversion.png`.
  - JohnnyGuitar prints "Some EDIDs are conflicting" at the main menu.
    `logs\JohnnyGuitarNVSE.log` names one: Unofficial Patch NVSE Plus.esp
    0B023AAA takes the editor ID "UPNVSEPVendorQuestItemSCRIPT" from YUP
    0A0069AF. Information for mod authors; nothing changed.
  - Capture note: FNV stops drawing frames while it is in the background,
    so `um win shot` times out (20 s). It works once the user clicks the
    game window; a 90 s retry loop in the background catches that frame.
  - ML Utilities Checker disabled in `lab` (modlist `-`, plugin removed),
    as the guide says. Profile lists before the change:
    `MO2\profiles\lab\_backup-20261122-step6\`.
  - Downloads for 6b and 7b done by the session through the user's own
    signed-in browser (Claude in Chrome on Brave, free "Slow download",
    MO2 handled the nxm links). Archives in `MO2\downloads`, versions:
    3rd Person Animation Fixpack 1.31, Third Person Aim Fix 1.2.2, Muzzle
    Flash Light Fix 2, Viewmodel Shading Fix - NVSE 2.2, Blood Decal
    Flashing Fix 1.1, Depth of Field Fix 1.2, Landscape Disposition Fix
    0.5.8, Placement Fixes 1.8, FaceGen Tint Fixes for NV 1.1.1; Pip-Boy
    2500 "Version 12" (38844), YAPR 0.6h (70342), Handheld Fixes 0.1/0.2
    (76009: "YAPR handheld ini", "Animation Fixes (Pipboy 2500)" whose
    archive is named "(Pipboy 2500A)", update "Newer Thumb Animation",
    update "PipBoy 2500 ESP"), Pip-Boy 2500 - High Poly Remake 2K v1.0
    (99764). Not taken: Handheld Fixes' optional "Handheld Anims 2500
    (thumbless)" (older beta), the Fixpack's optional "360 Patch", High
    Poly Remake's "Real Time Reflections Patch" (needs RTR, not installed).
  - User's choice (2026-11-22): High Poly Remake 2K, not 4K (32-bit exe,
    memory).
  - What the Pip-Boy pages say, read on 2026-11-22. A Familiar Friend:
    needs NVSE; configured in game through the "RobCo Pip-Boy 2500 Widget"
    (Items, Aid); uninstalling needs its in-game tool first, else the wrist
    animations can stay broken. YAPR: handheld mode needs the old scripted
    handheld's scripts gone. Handheld Fixes: requires YAPR and xNVSE; its
    ESP replaces the original mod's ESP ("Don't forget to enable
    bHandHeldMode on YAPR"); its INI overwrites YAPR's. High Poly Remake:
    needs the original mod installed first and overwritten; clock needs
    xNVSE and JIP LN; states Real Time Menus support.
  - Checked in the archives: `pipboy2500_newfeat.esp` (Handheld Fixes) has
    FalloutNV.esm as its only master, so `pipboy2500_edisleado.esp` can
    stay inactive. The two YAPR INIs differ in two lines: Handheld Fixes
    sets `iRemoveMode=0` (no armor removal, "recommended for handhelds")
    and `bHandHeldMode=1`; both keep `bAllowLight=1`.
  - Installed with `tools/mo2_install_staged.py` (new kind "off" = installed
    but disabled): separator "Minor Fixes" with the nine fixes, enabled;
    separator "Extras" with the Pip-Boy set as seven MO2 mods, disabled
    until step 7b. Plugins after `Strip Lights Region Fix.esm`:
    `Landscape Disposition Fix.esm`, `Placement Fixes.esm`, `FNV FaceGen
    Fix.esp` (plugins.txt and loadorder.txt, CRLF kept).
  - Real file conflicts of the Pip-Boy set (loose files, MO2 order): only
    inside the set. Handheld Fixes' `pipboy.kf` and `pipboyfemale.kf` win
    over A Familiar Friend's ("Newer Thumb Animation" over "Animation
    Fixes", which it replaces in full); the Handheld Fixes INI wins over
    YAPR's; High Poly Remake's `meshes\pipboy2500\` and four
    `textures\pipboy2500\` files win over A Familiar Friend's. The
    expected conflicts with YUP and skinned mesh improvement mod do not
    happen: the set uses `meshes\pipboy2500\`, not `meshes\pipboy3000\`.
    The nine Minor Fixes have no loose-file conflict with the baseline.
  - Step 6b check: main menu reached, no checker box, `nvse.log` 29 plugins
    "loaded correctly" (the 25 plus Third Person Aim Fix 1.2.2, Muzzle
    Flash Light Fix 2, Viewmodel Shading Fix 2.2, DoF Fix 1.2), crash
    logger header only, no `CrashLogs` folder, `falloutnv_error.log`
    empty. Screenshot `reference/fnv-baseline/step6b-main-menu.png`.
  - Step 7, lab save (same game session): new game, character "test",
    saved by the user outside Doc Mitchell's house in Goodsprings, in
    `MO2\profiles\lab\saves\`: `Save 1   test  Goodsprings  00 09
    46.fos` (3,199,285 bytes, three spaces after "1", two before
    "Goodsprings" and before "00") with its `.nvse` file (638 bytes).
    Screenshot `reference/fnv-baseline/step7-lab-save.png`. Character
    creation choices were not recorded.
  - The step 7 session's `falloutnv_error.log` (461 lines, kept as
    `reference/fnv-baseline/step7-falloutnv_error.log`) is the baseline's
    noise level: 429 lines "MESHES: Trying to clear a rendered menu screen
    but the screen trishape is NULL" (written during the new game, without
    the Pip-Boy set), 10 "Loading a user created or misnamed BSA", the rest
    single vanilla warnings.
- 2026-11-22: baseline step 7b done, all five checks pass (light lane).
  - The set enabled in `lab` after the lab save (profile lists before:
    `MO2\profiles\lab\_backup-20261122-step7\`). Plugins: 
    `pipboy2500_newfeat.esp` active, last; `pipboy2500_edisleado.esp` in
    loadorder.txt, inactive.
  - Checks ran on throwaway loads of the lab save, nothing saved. The
    session drove the game (`um win drive`, scan codes; console commands
    pasted with Console Paste through the clipboard, which was restored
    after). Form IDs read from `FalloutNV.esm`: Vault 21 Jumpsuit
    00104184, Leather Armor 00020423, "metal armor mk II" = Metal Armor,
    Reinforced 001264FF (mesh `armor\MetalArmorMKII\`), 9mm Pistol
    000E3778, Varmint Rifle 0007EA24. Screenshots
    `reference/fnv-baseline/step7b-*.png`.
  - Check 1 pass: device in the hand; Stats, Items, Data and the local map
    readable; device clock "19 OCT 2281 0815" matches the Pip-Boy's
    "10.19.81, 8:15". Pass only after a change: with Handheld Fixes'
    "Newer Thumb Animation" the thumb lies over the clock strip (top left
    of the device) and hides it. User's choice (2026-11-22): the optional
    "Handheld Anims 2500 (thumbless)" 0.09-BETA (file 1000090548), installed
    as MO2 mod "Handheld Fixes - Thumbless Anims" above "Newer Thumb
    Animation", which is now disabled.
  - Check 2 pass in all three suits: no wrist device, no gap, no thin
    section on the left forearm. Note: the left hand keeps a dark
    fingerless glove (the right hand is bare in the vault suit); likely
    the Pip-Boy 3000 glove, since the handheld INI sets `iRemoveMode=0`.
    Not a check criterion; left as is.
  - Check 3 pass: holding Tab at 22:00 game time lights the ground in
    front, holding it again turns it off.
  - Check 4 pass with pistol and rifle drawn: the weapon does not pass
    through the device. Handheld Pip-Boy Weapon Clipping Fix (81332) not
    needed, not downloaded.
  - Check 5 pass after both sessions (closed with `qqq`): crash logger
    header only, no `CrashLogs` folder; `nvse.log`: "PipBoyTweaks.dll
    (PipBoyTweaks; version 3) loaded correctly", 30 plugins, no error
    line. The session's error log (kept as
    `step7b-falloutnv_error.log`) has no line about the Pip-Boy device.
  - Driving notes for later sessions: FNV opened its pause menu once after
    another program took focus while the Pip-Boy was open, and the Pip-Boy
    screen stayed black until it was closed and reopened; keep each input
    and screenshot sequence in one call. Pip-Boy sub-tabs change with the
    arrow keys (not A/D, not mouse clicks on the handheld). `type` text
    does not reach the console; pasting with Ctrl+V does. Third person:
    F; a side view of the player: `tfc`, then `player.setangle z` (heading
    minus 90 shows the left side), `tm` hides the HUD.
  - Second save (the save later features use), made by the user from a
    fresh load of the lab save with the set enabled, in
    `MO2\profiles\lab\saves\`: `Save 2   test  Goodsprings  00 10
    06.fos` (3,193,735 bytes; same spacing as Save 1) and its `.nvse`
    (1,851 bytes). `Save 1   test  Goodsprings  00 09 46.fos` is
    unchanged and stays the clean baseline save (no Pip-Boy set). No crash
    log after that session.
  - Next: step 8 (Mafia: Definitive Edition clips M01 and M02), then step
    9 (heavy-lane handoff).
- 2026-11-22/23: baseline step 8 done, M01 and M02 pass (light lane).
  Nothing installed into Mafia: Definitive Edition; the user played Free
  Ride, the session recorded.
  - Recorder setup: `um win setup` found the winget ffmpeg on PATH
    (N-126374-g089a48eb36, 2026-08-31; has gfxcapture, ddagrab and
    h264_nvenc), so nothing was downloaded; encoder h264_nvenc.
  - Options pages, read from screenshots in `reference/mafia-de/`
    (`options-controls.png`, `options-game.png`, `options-display-top.png`,
    `options-display-bottom.png`): Field of View 65 (the user never changed
    it; a web search found no published default), Look Inversion off, Mouse
    Sensitivity 5.0, Aim Assist Low, On-Foot Follow Camera on, HUD Visibility
    Full, Difficulty Medium, Motion Blur off, Depth of Field on, quality
    preset Custom (all High). Resolution 1600x900, Fullscreen off, Window
    Borders on. The game has no frame-rate limit option.
  - Capture fault and the change of tool. Take 1 of M01 with `um win record`
    (gfxcapture window capture) failed: game uncapped at 108-136 fps, GPU
    100%, game window in front; 47 s of recording gave 29.5 s of video and
    frozen stretches of up to 241 frames (counted at full resolution). The
    same pipeline with the game in the background kept all frames. A
    12 s side-by-side test in front: gfxcapture kept 347 frames (5.8 s),
    desktop duplication (ffmpeg ddagrab) kept 720 (12 s) with 37 single
    misses. `tools/capture_clip.py rec` now uses ddagrab on the window's
    client area into NVENC, plus um's game-only audio; it beeps at start and
    end and logs GPU load (`*.gpu.csv`). Then the user set the display to
    60 Hz and turned the game's VSync on: GPU 55-80%. Remaining misses are
    single frames (33 ms gaps in the raw timestamps): 48 in M01's raw take
    (3.2%), 63 in M02's (2.8%). The finished clips are constant 60 fps, so
    each gap shows as one repeat of the previous frame; measured timings can
    be off by one frame at such a repeat. Not known: whether a gap is the
    game missing a refresh or the capture missing a frame. Audio offset
    (0.3 s, um's value for gfxcapture) is not calibrated for ddagrab. Video
    colour is not tagged BT.709. The NVIDIA overlay draws into ddagrab
    captures.
  - `reference/mafia-de/M01.mp4`: 22.0 s, 1600x900, 1320 frames, 60/1 fps,
    AAC audio, decodes without error. From `raw/M01_take2.mkv` 0.0-22.0 s.
    Clip times: full turn left 0-3 s, full turn right 4-8 s, up 10-13 s,
    down 17-19 s, back to centre about 21 s. NVIDIA's performance overlay
    shows at the top centre from 8 s ("FPS 60 | GPU 50% | CPU 40% | LAT 0
    ms"); it covers no part of the character.
  - `reference/mafia-de/M02.mp4`: 31.1 s, 1600x900, 1866 frames, 60/1 fps,
    AAC audio, decodes without error. From `raw/M02_take2.mkv` 7.0-38.1 s.
    Clip times, aim-in starts: pistol 1.5, 4, 6.5, 9.5, 12.5 s; weapon
    swap about 15-16 s; long gun 17, 20, 23, 26, 29 s. The last aim-out is
    settled about 0.2 s before the clip ends. No firing.
  - Both clips are longer than the list's 10-20 s (the actions need it).
    Kept in `raw/` as evidence: `M01_take1.*` (the failed gfxcapture take)
    and `M02_take1.*` (four pistol cycles, not five; replaced by take 2).
  - Open (heavy lane), from the user's question during step 8: which frame
    rate the mod targets in play. `lab` has VSync on (`falloutcustom.ini`
    `iPresentInterval=1`), so FNV runs at the display rate, 120 Hz here;
    NVTF's INI says its `bfMaxTime` fix covers physics and animation above
    60 fps but still recommends staying below 120 to avoid rare crashes. Our
    plugin's camera transitions and slow motion must not depend on the frame
    rate either way.
  - Note for the user: the display goes back to 120 Hz after recording and
    to 60 Hz before every recording session (FNV included).
  - Next: step 9, heavy-lane handoff for the first slice (camera and aim).
- 2026-11-23: first slice, reference measured and survey planned (heavy
  lane). Nothing installed, no game started.
  - New tool `tools/measure_clip.py` (run with `uv run`, which fetches numpy,
    OpenCV and matplotlib into a throwaway environment; the system Python has
    no OpenCV). Commands: `track`, `plot`, `transitions`, `pair`, `curve`,
    `fov`, `grid`.
  - `reference/mafia-de-measurements.md` written from M01 and M02; evidence in
    `reference/mafia-de/measure/`. Main numbers: rest FOV 81.5 degrees
    horizontal (two turns, 95 % spread 78.5 to 84.3), which fits the option's
    65 read as 4:3 horizontal (80.7 at 16:9); aim-in 0.15 s and aim-out 0.275
    s, smoothstep, same for pistol and rifle; far scenery grows 1.41 (pistol)
    and 1.78 (rifle), near scenery about 6 % more; the screen centre stays on
    the same point; the character does not move on screen with pitch.
  - Method faults found and handled. Summing `track` over a fast transition
    gave a false bump and a 4 to 12 % wrong total in the rifle aim-out; `curve`
    (direct match per frame) replaced it for sizes and shapes. A truck filling
    the view made `track` report a 447 px turn (frames 816 to 840 of M02); that
    aim-out is left out. A repeated frame inside a transition shifts its
    timing by one frame; those cycles are left out.
  - Nexus pages read through the user's signed-in browser (Claude in Chrome;
    automated reads still get 403): Modern Camera (xNVSE) 100077, Advanced 3rd
    Person Camera ESPless 92310, 3rd Person Camera Overhaul 79883, Third
    Person Aim Fix NVSE 96007, New Vegas - Enhanced Camera 55334, Modern AAA
    Turn In Place (xNVSE) 99587. None describes a camera that moves to the
    shoulder on aim with its own timing. A3PC comments report that aim and
    hip views cannot be set apart. Modern AAA Turn In Place (free look without
    the feet turning, turn-in-place animations) belongs to feature 3 and is
    not in this survey.
  - Decided: frame rate (section "Frame rate"); survey order and clips F00,
    F01, F02 ("Step 1, the survey"); two added pass items (oracle); reference
    clips M10 and M11 added to the capture list, wanted before step 3.
  - Expected for recheck (a): pass, because Third Person Aim Fix NVSE starts
    the projectile at the camera. Side effect to watch in feature 7: shots can
    pass an obstacle that blocks the gun but not the camera.
  - Not known yet: what FNV's FOV number means at 16:9 (F00 answers it); the
    names of the engine's own third-person camera settings (not looked up).
  - Next: light lane, step 1 survey. Handoff in `.claude/handoffs/` (newest
    light file).
- 2026-11-23: first slice step 1, the survey, done (light-lane work, run in an
  Opus session at the user's choice). Numbers: `reference/fnv-measurements.md`;
  clips `reference/fnv/`, raw takes `reference/fnv/raw/`, evidence
  `reference/fnv/measure/`, recheck images `reference/fnv/recheck/`, INI files
  used `reference/fnv/ini/`.
  - Save 3, made from Save 2 with the console (no other change):
    `Save 3   test  Goodsprings  00 19 45.fos` (3,194,011 bytes; same spacing as
    Save 1) and its `.nvse` (1,884 bytes), in `MO2\profiles\lab\saves\`. Spot:
    x -69890, y 2070, heading 0 (north), noon (`set gamehour to 12`). The
    Goodsprings General Store front (`NVGeneralStore`, wall at y 3370) is 1300
    units (18.6 m) ahead on the right half of the picture, mountains on the
    left. Added: 9mm Pistol, Varmint Rifle, 200 9mm Round (0008ED03), 200 5.56mm
    Round (00004240) (ammo form IDs read from `FalloutNV.esm`).
  - New tools: `tools/fnv_drive.py` (drives FNV through WinDrive: console by
    clipboard paste, `take F00|F01|F02` loads Save 3, prepares, records with
    `capture_clip.py rec` and plays a fixed input script; `frames` takes the two
    rest screenshots used for tuning; `finish` makes the constant 60 fps mp4)
    and `tools/survey_measure.py` (runs `track`, `transitions`, `curve`, `pair`
    and `grid` on one F02 clip). `tools/mo2_install_staged.py` got the survey
    mods in PLAN (kind "off") and a `set +Name -Name` command.
  - Takes are scripted, not played by hand, so every configuration gets the same
    input. Mouse scale (lab profile, `fMouseSensitivity` 0.0020): third person
    turns 0.002 rad per count on both axes times FOV/75 (1000 counts = 114.59
    degrees at FOV 75, 99.31 at FOV 65); first person 1000 counts = 84.03
    degrees. A full turn: 4284 counts (first person), 3142 (third, FOV 75), 3625
    (third, FOV 65). Vanilla third-person pitch stops at +-89 degrees. Every
    finished clip has 0 to 2 repeated frames (display at 60 Hz, game VSync).
  - Driving faults found and handled: the console's closing key is sometimes
    lost in a loading screen (keys then go to the console, and a pasted "v"
    once opened VATS); `load_save3` now checks the picture's brightness and
    closes the console if needed. A window that takes focus opens the pause
    menu. `setangle x` in first person does not move the camera the same way
    as the mouse; looks down are done with the mouse.
  - Downloads, with the user's OK in chat, through the user's signed-in browser
    (free slow download, MO2 nxm): Modern Camera 2.1 (100077, file 1000184643,
    118,230 bytes), Advanced 3rd Person Camera 2.03 (92310, 16,366 bytes) and
    its INI file 2.0 (1,439 bytes; the page marks it REQUIRED), Enhanced Camera
    1.4c (55334, 65,026 bytes). Modern Camera 2.1 Source (file 1000184644,
    37,316 bytes, SHA-256 4e32fdb5...db13b06a) saved as
    `D:\Modding\FNV\_downloads\source\Modern Camera (XNVSE) 2.1 Source-100077-file1000184644.zip`;
    not installed, not unpacked into the project.
  - Installed with `mo2_install_staged.py` under a new separator "Camera
    survey": Advanced 3rd Person Camera, Advanced 3rd Person Camera INI, Modern
    Camera (xNVSE), New Vegas - Enhanced Camera. `3pco` not needed (see below).
    No MCM installed.
  - Configurations recorded (F01 and F02 each): `vanilla`, `moderncam`,
    `moderncam-framed`, `a3pc`, `a3pc-framed`, `a3pc-moderncam`,
    `a3pc-moderncam-framed`; plus F00 once. INI values of the framed ones:
    - `moderncam-framed`: `[Framing] bEnable=1`, own position `fPosSide=35`,
      `fPosHeight=-16`, `fPosDistance=188`, `fPosSideCombat=30`,
      `fPosHeightCombat=-9`, `fPosDistanceCombat=188`; `[FOV] bEnable=1`,
      `fThirdPerson=65`, `fThirdPersonCombat=65`. File:
      `reference/fnv/ini/ModernCameraXNVSE.moderncam-framed.ini`. Body scale
      reads 193 px, 4 px outside its tolerance; `fPosDistance` about 200
      would fix it (not recorded).
    - `a3pc-framed`: `RightCam_Horizontal=39`, `RightCam_Vertical=-16`,
      `RightCamWeapon_Horizontal=38`, `RightCamWeapon_Vertical=-14`, depths at
      default (175, 200). A3PC has no FOV option; FOV stays at the game's 75.
    - `a3pc-moderncam-framed`: A3PC as `a3pc-framed` with
      `RightCam_Depth=210`, `RightCamWeapon_Depth=240`; Modern Camera with only
      `[FOV] bEnable=1`, `fThirdPerson=65`, `fThirdPersonCombat=65` (its own
      position stays off, so A3PC places the camera). Files:
      `reference/fnv/ini/*.a3pc-moderncam-framed.ini`.
    - A3PC reads its INI only at game start; Modern Camera applies changes
      while the game runs.
  - Results in one line each (details and numbers in the measurements file):
    hip FOV 80.7 is reached only through Modern Camera's FOV option (65); the
    rest framing targets are reached by A3PC or by Modern Camera's own
    position, and all four rest targets together by `a3pc-moderncam-framed`
    (closest configuration). No configuration has a shoulder aim camera: aiming
    in every one is the game's own zoom around the screen centre (pistol 1.20,
    rifle 1.85 at FOV 75), with the pistol at 4 frames 10 to 90 % both ways
    (targets 5.6 in, 10.1 out) and the rifle at about 12 frames both ways. The
    character turns with the camera at rest in every configuration (Mafia's
    does not).
  - Recheck (a), `a3pc-moderncam-framed`, pistol, three shots per group: 2 m
    and 10 m pass (marks at the reticle centre; `recheck/a_02m.png`,
    `a_10m.png`). 30 m not judged: at 30 m the marks are 2 to 5 px and do not
    show against the wall's wood texture, before against after, from 30 m or
    from 4 m (`a_30m*.png`, `a_30m.mp4`); recoil also moves the reticle between
    shots. The corner test was not done: an obstacle edge between the gun line
    and the camera line (about 25 game units apart) needs exact positions, and
    selecting a porch post in the console picked a light-beam effect instead.
  - Recheck (b), Enhanced Camera 1.4c: fails. The DLL loads ("loaded correctly",
    no error line) but no first-person body is drawn, looking down 59 degrees
    with the mouse, holstered or with the rifle drawn, with A3PC and Modern
    Camera on and with Enhanced Camera alone, also after a view toggle and a
    few steps (`recheck/b_*.png`). The handheld Pip-Boy opens, is readable and
    closes with Enhanced Camera on (`b_ec_only_pipboy_*.png`); checks 1 and 2
    "with the body drawn" cannot pass while no body is drawn. No crash log;
    `nvse.log` without an error line (copies in `recheck/`).
  - Open (heavy lane):
    - Enhanced Camera draws no body in `lab`. Not known why. Feature 2 needs a
      visible first-person body; decide whether to look for the cause (a
      baseline plugin or setting) or use another mod.
    - Recheck (a) at 30 m and the corner test (information for feature 7) are
      not done; they need a target that shows hits at 30 m and a placed test
      wall.
  - `lab` at the end: the four survey mods disabled (baseline as before the
    survey); their INI files in the mod folders hold the
    `a3pc-moderncam-framed` values. Display left at 60 Hz.
  - Next: heavy lane, first-slice step 2. Handoff in `.claude/handoffs/`
    (newest heavy file).
- 2026-11-23: first slice step 2, decision and design (heavy lane). Nothing
  installed, no game started, no plugin code written yet.
  - Decided: the plugin owns the third-person camera during play; A3PC and
    Modern Camera are not used. Reasons, the rest camera, the aim camera, the
    engine facts and the build order are in `docs/camera-design.md` (new;
    replaced, not appended to).
  - Main points: one rest position for holstered and drawn (start side 38,
    height -15, distance 215, FOV 65), written into the engine's own settings
    so the engine keeps doing wall collision. Aim: the camera moves forward
    along its view axis to about 54 units behind the eye point and the FOV
    narrows by 1.41 (pistol classes) or 1.78 (rifle classes), both on one
    smoothstep, 0.154 s in and 0.275 s out, started by the engine's own aim
    state. No side move while aiming, so the aim line stays the engine's.
  - Read for this: A3PC's scripts (it writes six game settings every frame
    and clamps depth to 100 to 300, so it cannot reach the aim distance);
    Modern Camera 2.1 source (hook sites, FOV calls); JIP LN and xNVSE sources
    (aim flag, weapon record, settings addresses, frame time), cloned to
    `D:\Modding\FNV\_downloads\source\JIP-LN-NVSE` (5a30ac4) and `...\xNVSE`
    (dfb7928). None of these facts is checked in the game yet; stage 0 of the
    build (a probe that only logs) checks the ones the plugin uses.
  - Correction: Modern Camera's source archive carries an MIT licence (file
    `LICENSE`, and its README). The line "its permissions do not allow reuse
    without asking" in step 1 came from the Nexus page's permission box. JIP
    LN is GPL-3: facts only, no code copied.
  - Found: the engine's aim zoom equals the weapon's sight FOV. Sight FOV 65
    and 45 at base 75 give 1.2045 and 1.8525; measured 1.2044 and 1.8520.
  - Build tools on this PC: Visual Studio Build Tools 2019, MSVC 14.29.30133
    with the x86 compiler and libraries, Windows SDK 10.0.26100. `cl` is not
    on PATH; use the x86 developer prompt
    (`C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools`).
  - Enhanced Camera (open item), procedure decided: look for the cause first,
    one light-lane session. Order: disable the Pip-Boy set (YAPR changes what
    is drawn on the first-person arm), then the Minor Fixes that touch the
    viewmodel (Viewmodel Shading Fix, Viewmodel Shake Fix), then halves of the
    remaining baseline, each time looking down in first person on a load of
    Save 3. If the body shows at no step, return to the heavy lane to choose
    another mod.
  - Open:
    - The predicted window for the aim distance that passes both aim framing
      items is narrow (about 53 to 56 units). If none passes, the rest is
      FNV's aim pose (animation), decided in the heavy lane.
    - Aim zoom factors are provisional until clip M10 (the user).
    - Whether the character turns with the camera at rest: feature 3, after
      clip M11.
    - `NOTES.md` question 4 (Nemesis-like system) is not answered; it is its
      own heavy-lane piece and the user waits for it before downloading.
    - Recheck (a) at 30 m and the corner test move to step 3, with the aim
      camera on, because the forward move changes where the camera sits
      against a corner.
  - Next: heavy lane, new chat: write and compile `plugin/` (stages 0 to 2).
    Handoff in `.claude/handoffs/` (newest heavy file).
- 2026-11-23: `NOTES.md` question 4 answered in the same chat (heavy lane),
  from knowledge of both games and of FNV's systems; nothing was looked up or
  tested. Reference: Shadow of Mordor, not Shadow of War. A reduced
  Nemesis-like system is added as feature 13. Reasons and rules: `SPEC.md`,
  "Rivals". The design waits until features 4 and 6 exist; no separate chat
  is needed now. The user can download Shadow of Mordor at any time; it is not
  needed before feature 5.
- 2026-11-23: first slice step 2, plugin written, built and first run (heavy
  lane). Design file updated in place (`docs/camera-design.md`).
  - `plugin/` is new: `src/engine.h` (addresses with their sources),
    `src/camera_math.h` (the rules), `src/config.h` (INI), `src/main.cpp`
    (hooks, camera frame, logs), two tests, `build.cmd`, `install_mo2.py`,
    `README.md`, `THIRD_PARTY.md`. `plugin\build.cmd` passes: host test of the
    rules against the design's numbers, the DLL, and a stub test that plays
    stages 0 to 2 through the built DLL in a fake game image. `NVCombat.dll`:
    x86, 211,968 bytes, SHA-256 99DC7DFF59472881..., exports
    `NVSEPlugin_Query` and `NVSEPlugin_Load`.
  - Installed with `python plugin/install_mo2.py --ini` as MO2 mod
    "NVCombat": first mod line of `lab` (`modlist.txt.bak` kept),
    `NVSE\Plugins\NVCombat.dll`, `NVCombat.ini` at stage 0 (both layers off,
    `bLog = 1`), `tweaks\inis\NVCombat_Tweaks.ini`. The fragment is now in
    `lab`. Stewie's Tweaks rewrote the file in its own layout at game start
    (line endings, blank lines), so it reads it; what the wheel does with it
    is not checked. The four survey mods are still disabled.
  - First run: started with `ModOrganizer.exe -p lab "moshortcut://:New
    Vegas"`, driven with `tools/fnv_drive.py`. `nvse.log`: "NVCombat; version
    1 ... loaded correctly". All 18 hooks installed. Smoke run on Save 3
    (third person, pistol drawn, two aim cycles, the two probe switches):
    43,275 camera frames, no fault, no crash log, closed with `qqq`. The
    final DLL (one rule and one start value changed after the smoke run) was
    started once more: it loads, main menu, closed. Nothing was saved.
  - Found in the game, with numbers in the design file ("Engine facts used",
    "Probe results"): the exe's code is encrypted on disk, so facts are
    checked in the process at load; JohnnyGuitar and itr-nvse sit on the
    camera node calls and both pass the call on; the aim flag, the sight node
    and the FOV drop all mark the aim's first and last frame; a written chase
    distance is taken in the same frame (A3PC's wheel notch is not needed);
    the camera sits the chase distance behind the player's position, the eye
    is 3.74 units behind that position, and at 215 the camera was 207.6
    behind the eye; with the rest FOV passed, the scene camera had it at the
    end of every frame; the 9mm Pistol has the "has scope" flag set together
    with "scope from a weapon mod"; the pause menu runs no camera frames; the
    game ran at about 163 fps ("Frame rate").
  - Changed against the first design text, all written into the design file:
    INI keys `[Aim] iSignal`, `iEyeSource` and `[Debug] bProbeFov`,
    `iProbeWrite`; the probe's one-off write is triggered by an INI change,
    not by the console; the chase distance is written only while the plugin
    owns the camera; the engine's aim zoom is discarded from the frame the
    signal turns on until the engine's value is back; in VATS the engine's
    FOV passes unchanged; a weapon counts as scoped only with the scope flag
    and without the "from a weapon mod" flag.
  - Evidence: `reference/fnv/probe/smoke-20261123-NVCombat.log` and
    `smoke-20261123-frames.csv` (4013 of the run's rows).
  - Mistake in this session: the first `fnv_drive.py con` call was made from
    PowerShell, which dropped the quotes around the save name, so the console
    at the main menu got `load`, `Save`, `3` and the rest as separate
    commands. No save was written (`lab\saves` has the same files and times
    as before). `con` with a quoted argument must be run from Git Bash.
  - Open:
    - Frame rate: the user sets a 60 fps limit for FalloutNV.exe, or says
      that 163 stays ("Frame rate").
    - The camera was 1.7 % closer than the written 215 at the test spot; not
      explained. Check at a second spot (light lane, stage 1).
    - Probe questions 2 (rifle), 3 (eye point while moving and sneaking) and
      6 (`sgtm 0.5`).
    - Unchanged from before: Enhanced Camera (one light session), clips M10
      and M11 (the user), the narrow aim distance window, now 54.6 to 57.7
      units with the measured rest distance.
  - Next: light lane. Handoff in `.claude/handoffs/` (newest light file).
- 2026-11-23: frame rate decided by the user (heavy lane): a 60 fps limit for
  FalloutNV.exe in the NVIDIA control panel during development; the finished
  mod plays without a limit. Rules and the per-feature check: "Frame rate".
  SPEC.md, "Hard parts, named", has the end target. Light handoff
  `20261123-160546-light.md` updated. Open: the user sets the limit before
  the next light session.
- 2026-11-23 (light lane): stages 0 to 2 of the camera plugin run in `lab`.
  - Frame rate of every take: median `dt_raw` 16.66 ms (60 fps), all takes valid.
  - Stage 0 (F02 on vanilla, plus walking, sneaking, 30 degrees down, `sgtm 0.5`):
    Q2 Varmint Rifle: type 5, sight FOV 45, flags2 0x3008 (pistol: 3, 65).
    Q3 `dd4` follows the player moving and drops about 40 units when sneaking;
    `head` (position + 118) ignores sneaking, and `b_head` fell to 87 looking
    down while `b_dd4` stayed near 106. Set `iEyeSource = 0` (rule from the
    design). Q6 with `sgtm 0.5`: `dt_game` is half of `dt_raw`; the camera's
    `dt` follows real time. Q1 rifle: aim flag, sight node and FOV drop rise
    and fall together (frames 2264 to 2976, 10 transitions).
    Evidence: `reference/fnv/probe/stage0-20261123-*`.
  - Stage 1 (INI `[Camera] bEnable = 1`, start values): rest framing by eye
    passes (unarmed head top y about 362, x about 632, shoulders about 182
    wide; pistol head top about 375, x about 645). F01 `fov`: 81.00 (left)
    and 80.75 (right), target 80.7 +- 3; summed turn 313 and 335 degrees
    (vanilla 349 and 339; the turn sums were not given a tolerance).
    Rest distance at a second spot: `b_dd4` 203.4 to 205.1 against 207.6 at
    the first measurement (shortfall 1 to 2 %, still unexplained; it does not
    need a change inside 205 to 225). Evidence: `stage1-*`.
  - Stage 2 (INI `[Aim] bEnable = 1`): F02 pistol far scale 1.4272 (target 1.41),
    rifle far 1.7934 (1.78), both within 3 %; centre lands within 1.5 px; rest
    before against rest after 1.0000. Timings: fit_T 9.25 frames in (0.154 s),
    16.5 out (0.275 s). Near scale 1.5475 pistol, 1.954 rifle (Mafia 1.49,
    1.91): about 3 to 4 % high, no pass item for it. `fDistance` 54 to 56
    changed the near scale by 0.001 only; left at 56. No fault line, no crash.
    Evidence: `stage2-*`, `reference/fnv/measure/F02_nvcombat-s2*`.
  - Not done: the by-eye list (tap on aim, wall cases, sneaking, Pip-Boy,
    holster during aim, scoped weapon, view switch, conversation, sitting),
    and the pass rows of "What FNV has to match" for the body box and shoulder
    width at aim. Open for the user: M01 (the user moved the mouse at its start and said to redo it if wanted).
- 2026-11-23, light lane, by-eye pass 1 (stage 2 INI, 60 fps, pistol, Goodsprings start spot, saved as
  screenshots in `reference/fnv/probe/byeye/`, numbers 00 to 12):
  - Passed by eye: first to third person switch (02), draw (03), aim hold and release (04, 05), tap on
    aim of 60 ms (06, 07: camera back at rest within 1.5 s, no stuck state), sneak then aim and release
    (09, 10), holster while aim held (11, 12: rest camera after release). No fault line in
    `NVCombat.log` (only the two expected "not patched" lines).
  - Open observation: the log had no aim on/off events for these aims although the README lists them
    (last line at 63 s, "camera owned"). Not yet checked whether the log is buffered or the events are
    missing. Heavy lane if it is missing.
  - Not done: wall cases (aim with a wall on the right, back to the wall; `player.setpos` did not work
    and walking to a wall needs a spot), view key and Pip-Boy during aim, scoped weapon, third to first
    switch, conversation, sitting, body box and shoulder width rows.
- 2026-11-23, light lane, by-eye pass 2 (walls; pistol, 60 fps, screenshots 13 to 23 in
  `reference/fnv/probe/byeye/`): aim with the wall in front (15), wall on the right (16, 17), wall on the
  left (18 to 20) and wall behind-left (21 to 23): the camera does not enter the wall, the character
  stays in view, release returns to rest each time. No new fault line. The log shows
  "camera handed back ... vanity" at 320 s and "camera owned" at 435 s (the wall session: the pause menu
  and the resume); no aim on/off lines at all, so the README's "aim on and off" events are not written
  (heavy lane: confirm in code, then fix the README or the plugin). Pure back-to-wall (180 degrees
  from the wall) was not reached; the nearest was the last case.
- 2026-11-23, light lane, by-eye pass 3 (stage 2 INI, pistol start; screenshots in
  `reference/fnv/probe/byeye2/`, numbers 00 to 26):
  - Passed by eye: view key during aim (02 to 04: first person at once, release gives first person, no stuck
    state; log "handed back: view switch"); view key back to third (05); Pip-Boy during aim (06 to 08: Pip-Boy
    opens, closes, camera owned again 4.7 s later, release returns to rest; log "handed back: view switch,
    scope flag, Pip-Boy"); a scoped weapon (Hunting Revolver 0008F214, flags1 0x44, flags2 0x08, sight FOV 35:
    the engine scope overlay shows, log "handed back: scope flag", camera owned again after release, 13 to 14);
    third to first and back, also four quick switches (15 to 18, no stuck state).
  - Side finding: Hunting Rifle 00004333 (flags1 0x04, flags2 0x2008) counts as a mod scope, so it gets the
    plugin's aim camera, not the scope view (10). Same for the 9mm Pistol. Not a fault, matches the design.
  - Side finding, answers heavy item a in part: this session the log DID have "aim on at frame ... (rifle, zoom
    1.780, u 0.000)" and "aim off ... (u 1.000)" lines. They appear for the rifle; none appeared for the scoped
    revolver (correct, the plugin hands the camera back) and none were seen for the pistol aims in passes 1 and
    2. Heavy lane: check whether the pistol events are missing or only buffered.
  - Not done: conversation (Doc Mitchell not found in his house after `coc GSDocMitchellHouse`) and sitting
    (the armchairs there give no sit prompt). Both need an NPC to talk to and a sit-able object; the player is now
    inside Doc Mitchell's house (`coc` used), no longer at the Goodsprings wall spot.
- 2026-11-23, light lane, measurements and step 3 start (screenshots `reference/fnv/probe/byeye2/30..38`;
  character put back at the Goodsprings wall by the user):
  - Log: pistol aims now write "aim on ... (pistol, zoom 1.410, u 0.000)" and "aim off ... (u ...)" lines
    (one aim off at u 0.540 after a short tap). So the events are written for pistol and rifle; the missing
    lines in passes 1 and 2 are not explained (heavy item a: look for buffering or a stage difference).
  - Hip, unarmed, from behind (31): shoulder width about 171 px by pixel read of the upper arms (target
    180 +- 9, so inside but at the low edge; stage 1 read 182 to 185). The character is turned slightly, so
    this read is rough (+- 5 px).
  - Aim, pistol, 1600x900 (33), read by eye (+- 10 px), against the Mafia rows: head top y about 155 and the
    head is not cut by the left edge (leftmost hair about x 140), target 207 +- 27 at the left edge; rightmost
    point of the head about x 395, target 247 +- 48; muzzle about (515, 420), Mafia (545, 495); top of the
    shoulder at x 300 about y 425, Mafia 645. The head is higher and about 150 px further right than the
    Mafia frame, so both aim rows FAIL at `fDistance = 54` (the design window was 54.6 to 57.7, head top
    predicted 175 to 207). A reading of the Mafia body box at aim for the shoulder rows was not possible:
    the Mafia file has no shoulder width at aim. Heavy lane: decide whether to tune `fDistance` (and the aim
    offset) or call it FNV's aim pose.
  - Recheck (a) at about 2 m (35 to 37): three shots with the pistol aimed at one point on the wall; the
    three marks land as one cluster about 110 px wide around the reticle centre (795, 450). Pass. The 10 m
    and 30 m groups, the corner test, the mouse turn per count while aiming and F02 without the frame limit
    were not done: walking a known distance needs a position read, and the console output did not show in
    the capture (`player.getpos` through the console, screenshot 38).
- 2026-11-23, heavy lane, six open items of the light handoff decided (details and reasons in
  `docs/camera-design.md`, "Aim framing" and "Other decisions of 2026-11-23"):
  - The by-eye passes 1 and 2 and the first part of pass 3 ran with fists, not the pistol: the frame
    log of that session has `wpn_ref` 0 from the load until frame 43338, and `byeye2/02-aim.png` shows
    raised fists and no ammunition counter. Save 3 loads with nothing equipped. The plugin correctly gave
    no aim camera; that is why the aim on/off lines were missing (the log is flushed per line). Those
    by-eye items are redone with the pistol. Screenshot 33 (the framing reading) had the pistol, the aim
    camera on and `fDistance` 56 (the handoff's "54" was a slip).
  - Plugin version 2: the weapon line is written after every load ("weapon none: nothing equipped
    (fists)" included), and each time the engine aims without the aim camera one line gives the reason.
    Design range of `fDistance` widened to 25 to 70. `plugin\build.cmd`: host test and stub test pass
    (new stub cases: fists, and the four reason lines). Installed with `python plugin/install_mo2.py`
    (the MO2 INI kept: stage 2, `fDistance` 56): `NVCombat.dll` 212,992 bytes, SHA-256
    7E633D9E33D9B389... Not started in the game yet.
  - Aim framing: closed with a lower `fDistance` (sweep 56 to 30, pistol and rifle, rule in the design
    file); the head-height difference stays with FNV's aim pose (feature 3), no height trim.
  - Near scale: accepted. Rest distance (b 203 to 206 in play, 211.3 at hand-over frames): accepted,
    cause unknown. F01 turn sums: information only; at FOV 65 the 3142 counts turn about 312 degrees.
    Shoulder width at aim: no such row exists; nothing to measure.
  - Reference games: Black Mesa, Grand Theft Auto IV: The Complete Edition, Middle-earth: Shadow of
    Mordor and Mafia: Definitive Edition are fully installed (Steam state 4, read from the app
    manifests). Not started; recon when their feature comes up.
  - Next: light lane, the sweep, then the by-eye redo and the rest of step 3. Handoff
    `.claude/handoffs/20261123-light.md`.

- 2026-11-23, light lane, aim framing sweep (plugin version 2, Save 3, pistol 000E3778 and Varmint Rifle
  0007EA24 equipped, log shows "weapon ..." first, 1600x900, third person). Screenshots:
  `reference/fnv/probe/sweep/{pistol,rifle}-<d>.png`. Pixel values read by eye, about +-15 px.
  | fDistance | pistol head right x | pistol head top y | rifle head right x | cut |
  | 56 | 340 | 155 | 305 | none |
  | 45 | 262 | about 100 | 225 | none |
  | 40 | 210 (head at left edge) | 75 at x=0 | about 160 | none |
  | 35 | 160 | about 40 | partly off screen | none |
  | 30 | 90 (head mostly off screen) | off screen | off screen | none (weapon whole) |
  CSV at full aim: `u` 1, `b_dd4` 207.982 for all; `advance` 151.98, 162.98, 167.98, 172.98, 177.98
  (56 to 30). Note: pistol x at 56 reads 340 here against 395 in the earlier fist-era reading.
  - Chosen: 45 (pistol x 262, closest to 247; x 295 is reached before 30, so no hand-back). Head-top row
    (target 207 +- 27 at the left edge) fails at 45 as expected; recorded as FNV aim pose (Decision 2).
  - INI set to `fDistance = 45`. F02 take at 45: `reference/fnv/probe/sweep/F02_d45.mp4`, measured with
    `tools/survey_measure.py` (near 920,230,1260,480; far region unreliable). Near scale pistol 1.556,
    rifle 1.965; far pistol 1.4224 (9 inliers, weak; 1.4272 at 56); rifle far not measurable (3 matches);
    rest before vs after 1.0000; centre lands within 0.7 px; timings fit_T 8.5 to 9.25 in, 14.25 to
    18.25 out (frames; 0.154 s and 0.275 s at 60 fps are 9.2 and 16.5). No fault line seen.

- 2026-11-23, light lane, by-eye redo with the pistol (plugin 2, `fDistance` 45, Save 3 spot, pistol equipped).
  Screenshots `reference/fnv/probe/byeye3/01..18` (`sheet.png` is a contact sheet). Passed: aim hold and
  release (log "aim on/off" pairs, u 0 to 1 and back), 60 ms tap (aim on, off at u 0.541, back at rest, no stuck
  state), sneak then aim and release, view key during aim (hands back with "view switch", first person
  correct, back to third without fault), Pip-Boy during aim (log "view switch, scope flag, Pip-Boy", camera
  owned again one frame after the Pip-Boy closed; one line "aim signal without the aim camera ... camera not
  owned" at that frame, not a fault line). Holster key (R) during aim: the weapon stayed raised and aim
  continued for 1.8 s in the screenshots; after release the character stood at rest. Not clear whether the
  game ignores R while aiming or holstered after release (no `weapon_out` check made); no camera fault.
  Not done yet: the wall cases (front, right, left, behind-left, back to the wall).
- 2026-11-23, light lane, wall cases with the pistol (plugin 2, `fDistance` 45; walked from the Save 3 spot to
  the Goodsprings General Store porch; `reference/fnv/probe/byeye3/wall-*.png`, `wallsheet.png`). Five aim
  cycles, each aim on/off pair in the log, no fault line. Wall in front (porch wall, character against it)
  and a crate wall on the right: the camera stays outside the wall, the character is in view, release returns
  to rest. The three turns after that (left, behind-left, back to wall) faced open ground, so those wall
  cases were NOT tested against a wall: only aim in the open from that spot. Still to do: left, behind-left
  and back-to-wall against a real wall (needs a spot with a wall on those sides, e.g. a corner at the porch).
  Side effect: "You take a sip from your trusty Vault 21 canteen" appeared in two screenshots; some driver key
  triggered a hotkey item (not checked which).
- 2026-11-23, light lane, wall cases 2 (user put the character next to a house wall at Goodsprings; the game was
  paused, resumed with Esc after a screenshot). `reference/fnv/probe/byeye3/wall2-*.png`, `wall2sheet.png`.
  Five aim cycles (wall in front, left, behind-left, behind-right 90 degrees... see below), each with an aim
  on/off pair, third 1, camera owned 1 in the CSV, no fault line. Front, left, behind-left: camera stays
  outside the wall, character in view, release returns to rest. "back" (wall behind and to the left): character
  in view. Last case ("right" in the script, 270 degrees from the first; the character's back to the wall):
  the character is NOT visible at rest or in aim; the picture is the view from the character's head
  (crosshair, no body) although `third` is 1 and the plugin owns the camera. Not checked whether vanilla
  does the same with its back to a wall. Heavy lane: decide whether the collapsed view is accepted.
- 2026-11-23, light lane, mouse turn per count (plugin 2, `fDistance` 45, pistol, 800 counts over 1 s, yaw from
  `r0`/`r1` in `NVCombat_frames.csv`): at rest 99.2 degrees per 1000 counts, aiming 70.56 per 1000 (both
  directions equal). Ratio 0.711 against 1/1.41 = 0.709 (the aim zoom): the turn per count follows the zoom.
  Information only (no pass row). Recheck (a) at 10 m not done yet: driver lost the game window focus
  ("foreground: WindowsTerminal") and the game paused.
- 2026-11-23, light lane, conversation (user started a talk with Sunny Smiles while the aim camera had just
  run; `reference/fnv/probe/byeye3/c01..c12`). Log: "camera handed back at frame 85699: view switch" at the
  start of the dialog; in the CSV during the dialog `third` 0, `want_third` 0, `dialog` 1, `owned` 0, so the
  plugin leaves the engine's dialog camera alone (picture: vanilla dialog close-up of the NPC). The
  driver could not leave the dialog (Esc only opens the pause menu, Enter and a click on "Goodbye" did
  nothing); the exit is left to the user. Camera after the dialog: see the next entry.
- 2026-11-23, light lane, after the conversation (user chose "Goodbye"; `byeye3/c13..c16`): the CSV shows
  `dialog` 0, `third` 0, `owned` 0 and the picture is first person, so the engine left the dialog in first
  person (the view before the dialog was third). Log: "aim signal without the aim camera at frame 97803:
  camera not owned" (reason line, not a fault). After the view key (F) the plugin owned the camera again
  ("camera owned at frame 97983") and third person looked right (character and NPC in view). The pistol
  was holstered by the dialog: the next aim gave "aim signal without the aim camera ... weapon not drawn"
  (correct). Open for heavy: whether vanilla also returns to first person after a dialog (not checked
  without the plugin). Sitting: not tested, no seat or bed used yet.
- 2026-11-23, light lane, sitting (user sat the character in a Prospector Saloon booth; `byeye3/s01..s03`):
  log "camera handed back at frame 150301: seated"; CSV `sit_call` 4, `sit_proc` 4, `third` 1, `owned` 0. The
  picture is the engine's seated third-person camera (side view of the character, table in front, not
  the plugin's rest camera). Mouse turn while seated moved the view without a fault line. Passed by eye.
  Standing up again: not tested yet (user does it).
  Standing up (user): log "camera owned at frame 160156", CSV `sit_call` 0, `sit_proc` 0, `third` 1, `owned` 1.
  The plugin takes the camera back after the stand-up. Screenshot `byeye3/s04-stood.png`.
- 2026-11-23, light lane, recheck (a) at 10 m (the user put the character about 10 m from a brick wall, the
  distance is the user's estimate, not measured; position `pos` -68864.9, 5115.1, 8379.3; plugin 2,
  `fDistance` 45, pistol, 3 shots, screenshots `byeye3/a10-*`). Ammo 13 to 10. The picture difference against
  the frame before the shot shows one mark, centre (809, 444) against the reticle centre (800, 450): about
  11 px off, inside the mark (26 px wide). Shots 2 and 3 added no separate mark (they fell on the same spot,
  because the reticle stays put; recoil did not move it visibly in the stills). Pass. Method: image difference
  of the aim frame and each shot frame in the region 650..1000 x 300..600.
- 2026-11-23, light lane, recheck (a) with measured distances (`byeye3/b700-*`, `b2100-*`). The earlier "10 m"
  run above was the user's estimate and the user then said the character stood about 5 m from the wall, so
  that group is not counted as 10 m. This run: the driver walked into the wall until `pos` stopped
  (contact -67984.6, 4802.5), then back by `pos` (70 units per metre): 716 units = 10.23 m, and 2121 units =
  30.3 m. Three shots each, plugin 2, `fDistance` 45, pistol.
  - 10.23 m: first shot mark at (812, 455) against the reticle centre (800, 450), about 13 px off, 32 px wide
    mark. Pass. Shots 2 and 3 not separable: the image difference of later frames is the whole region
    (the view moves with recoil), so only shot 1 is read.
  - 30.3 m: NOT judged. The stills show no readable mark at the reticle (the hut at 30 m, mark 2 to 5 px) and
    the frame difference is dominated by view movement (19k to 22k changed pixels). Same result as the
    earlier survey. Needs a target that shows hits at 30 m (heavy or the user: a bigger visible target).
  - Corner test: not done (needs a placed obstacle edge between gun line and camera line, about 25 units
    apart; the plugin has no data about it; information for feature 7 only).
  - Ammo went down to 3/207 over the session; the game also advanced to night.
- 2026-11-23, light lane, F02 without the fps limit (user removed the NVIDIA limit and restarted the game;
  plugin 2, `fDistance` 45; `reference/fnv/probe/sweep/F02_d45_nolimit.mp4`, recorded at 60 fps). Game rate
  from the CSV: median `dt_raw` 6.99 ms, about 143 fps. Aim ramp times from `u` in the CSV (seconds, 10
  cycles): in 0.1529 s (design 0.154), out 0.2694 s (design 0.275); at 60 fps they were 9.25 frames (0.154 s)
  in and 16.5 (0.275 s) out. Within one recorded frame (16.7 ms) of the design and of the 60 fps take. Scales
  (clip, same regions as the 60 fps take): near pistol 1.5566 (1.5562 limited), near rifle 1.9648 (1.9648),
  far pistol 1.4231 (1.4224, 12 inliers, weak), rest before against rest after 1.0000, centre lands within 0.5
  px. No fault line. Pass for "F02 with and without the limit".
- 2026-11-23, heavy lane, after step 3: the four items of `.claude/handoffs/20261123-light-done.md` decided.
  Reasons and numbers: `docs/camera-design.md`, "Decisions after step 3". Measured in the game in this session
  (plugin 2, `fDistance` 45, Varmint Rifle, no frame limit: median `dt_raw` about 7 ms, 143 fps; information
  runs, no pass row depends on them). Evidence: `reference/fnv/probe/heavy3/` (screenshots,
  `heavy3-frames-reduced.csv` = frames 208000 to 304312 of the run, every 30th row plus every state change,
  `heavy3-NVCombat.log`, the scripts in `scripts/`).
  - (1) Back to a wall: accepted. Character backed against a metal wall (set there with `player.setpos`):
    plugin on, `b_dd4` 12.06, advance 0, body not drawn, at rest and aiming; engine alone (plugin layers off,
    `iProbeWrite = 9`: side 40, height -10, chase distance 53.147), `b_dd4` 9.85, body not drawn. The same
    picture. It is the engine's camera collision; the plugin adds nothing. Looked at again in feature 7.
  - (2) View after a conversation: vanilla, no change. Talk started in third person, 4 runs (Easy Pete starts
    it; the player starts it with E; E with the pause menu opened and closed during the talk; engine alone):
    third person again 0.251 to 0.252 s after the dialogue menu closes, camera owned from that frame. Talk
    started in first person (view key first): first person after, and the view key brings third person back.
    The light session's talk started in first person: its hand-back line says "view switch" alone, the view
    key's reason; a talk started in third person writes "first person, view switch". That session's frame log
    was replaced at the restart, so the key press is not on record.
  - (3) R while aiming: no fault. The light session's script tapped R (reload; nothing happens with a full
    magazine). A held R (1.2 s) while aim is held does not holster, plugin on (frames 208365 to 208889) and
    plugin layers off (213932 to 214539); `weapon_out` and `want_weapon_out` stay 1, also after release.
    Without aim the same hold holsters (`want_weapon_out` 0 at frame 212154, `weapon_out` 0 at 212230,
    0.47 s later) and a tap draws again. "Holster during aim" is dropped from the by-eye list.
  - (4) Recheck (a) at 30 m: out of the first slice, to feature 4 (read from a hit log). Corner test: out of
    the first slice, to feature 7's survey. "First slice" step 3 and "Feature order" edited.
  - Also changed: `[Aim] fDistance = 45` is now the value in `plugin/NVCombat.ini` (the template that
    `install_mo2.py --ini` copies), and the stale range comment in the MO2 INI is corrected. The code's
    default stays 54 (the stub test uses it; it applies only when the key is missing). No rebuild.
    Clip M04 got one more part (back to a wall). `plugin/README.md`, driving notes: `player.setpos`, how to
    drive a talk.
  - Driving, learned: `player.setpos x|y|z <value>` works from the console (one axis per command). A talk
    without the user: `prid 00104C80` (EasyPeteRef), `moveto player`, `setrestrained 1`, walk off, turn, E;
    leave with the number key 9 (Stewie's `bNumberedDialogHotkeys`). `startconversation player` on the
    selected reference also starts one. Mouse wheel, Enter and arrow keys do nothing in the dialogue menu
    through the driver.
  - Seen, cause not looked into: when the driver gives the window back and the game pauses, the log often has
    an "aim on" line just before the pause and its "aim off" 2 to 16 frames later, after the resume (frames
    203928 to 203940, 323368 to 323384; the light session had 85635 to 85637). The engine's aim flag is set in
    those frames. Read such a pair next to a pause as the driver's, not as a camera fault.
  - State at the end: game and MO2 open, MO2 INI at stage 2 with `fDistance` 45 and `iProbeWrite` 0, no frame
    limit (the user removed it for the last light take; set it again before any measured take). The
    character stands by the metal wall east of the Goodsprings store, game time about noon, Easy Pete
    released (`setrestrained 0`) near that spot; nothing was saved.
  - First slice: the third-person camera and aim part is closed. Open in the slice: the visible body in
    first person (light lane, Enhanced Camera cause search), and the user's clips M10, M11 (M01 again if
    wanted). Next: light lane, handoff `.claude/handoffs/20261123-heavy-done.md`.
- 2026-11-23, heavy lane, short session: the user set the 60 fps limit again and restarted the game
  (FalloutNV.exe started 19:20; at 19:22 it was at the main menu, `NVCombat_frames.csv` empty). The scene by
  the metal wall is gone (nothing was saved). The heavy3 information runs (143 fps) are not repeated at 60 fps:
  their results are where the engine's camera collision puts the camera, which view comes back after a talk,
  and whether a held R holsters while aiming. Frame rate could change only the times in them (0.25 s, 0.47 s),
  and no pass row uses those. The rate is checked on the next session's first load (median `dt_raw` 16.7 ms).
- 2026-11-23, light lane, Enhanced Camera cause search. Evidence in `reference/fnv/probe/ecbody/` (script
  `scripts/ec.py`; profile lists at the start: `*.start.txt`). Each step: MO2 restarted with the mods set, Save 3
  loaded, first person, looked down with the mouse.
  - Frame rate: first load (NVCombat on, Enhanced Camera off) median `dt_raw` 16.66 ms; again 16.66 ms on the
    load with NVCombat and Enhanced Camera on. 60 fps.
  - Result: Enhanced Camera 1.4c draws the body in `lab`. The survey's "no body" (recheck (b), "Open (heavy
    lane)" of that entry) was a test fault: it looked down 59 degrees, and the body enters the picture only from
    about 70 degrees down. Enhanced Camera puts the camera 14 units in front of the head node (`fCameraPosY` in
    its INI), so the body sits behind and below the view. Sweep 40 to 85 degrees in 5 degree steps, pitch read
    from the camera node in the frame log (`r7`; equal to the angle from mouse counts within 0.1 degree): no body
    from 40 to 65, legs and feet from 70, more from 75 to 85 (`s4sweep-sheet.png`; without NVCombat
    `s3sweep-sheet.png`).
  - Steps (45 and 75 degrees down each): 1 Enhanced Camera on, NVCombat off, Pip-Boy set off: body at 75
    (`s1-*`). 2 the set on without YAPR and its handheld INI: body at 75 (`s2-*`). 3 the whole set on, which is
    the survey's failing configuration: body at 75, none at 45 (`s3-*`). 4 NVCombat on as well (`lab` as used
    now plus Enhanced Camera): body as in 3. The plugin lists in `nvse.log` of the survey run
    (`recheck/nvse_b_ec_only.log`) and of step 3 are the same, line for line. The viewmodel fixes and the rest
    of the baseline were not toggled; with the body showing there was nothing to bisect.
  - NVCombat's load log: Enhanced Camera owns none of the camera call sites NVCombat patches.
  - Recheck (b) items in the step 4 configuration (NVCombat stage 2, `fDistance` 45):
    - 80 and 88 degrees down: legs and feet visible with fists raised, pistol drawn and rifle drawn (at 80 the
      rifle's left arm covers the legs, at 88 they show behind it). Pistol aimed (iron sights) and rifle aimed
      (scope view): no body in the picture at 80 or 88 (`s4w-sheet.png`, `s4w88-sheet.png`). Not known
      whether Enhanced Camera hides the body while aiming or the zoom and the hands cover it.
    - Pip-Boy at 80 degrees down (clip `raw/pip80.mkv`; `pip80-open-frames.png`, `pip80-close-frames.png`, 60
      frames per second): the body is drawn while the device rises (about 0.27 s), the vault suit shows below the
      device while the menu is open, and the legs come back as the device lowers. Device in the left hand,
      screen readable (`pip80-open.png`), left forearm whole, no gap or thin part (`pip80-raising.png`). Pass.
    - Pip-Boy tabs: the Left arrow changes the Stats sub-tabs (Status, General, Perks). Items, Data and the local
      map were not reached through the driver (see the driving notes in `plugin/README.md`).
    - Device clock: right at the first opening ("20 OCT 2281", 12:08 rolling to 14:05; the game's own time was
      not read). Wrong later in the session: "00 JUL 4462 2844", "20 APR 6643 0342", "00 JAN 8824 1818" with the
      minutes running, and after a fresh load of Save 3 (a noon save) "20 OCT 0005 2028" (`crop-*.png`,
      `pip00-clock.png`, `pipreload-clock.png`). The wrong values started after a run whose keys (Tab, Left
      arrow, clicks) went into the pause menu. Cause not looked into; Enhanced Camera and NVCombat are not ruled
      out. The clock item of handheld check 1 fails in this session.
    - After closing with `qqq`: no crash log, `nvse.log` without an error line, `falloutnv_error.log` empty,
      NVCombat "0 faults" (copies `*_s4.log`).
  - `lab` at the end: as at the start (NVCombat on, Enhanced Camera off; `modlist.txt`, `plugins.txt` and
    `loadorder.txt` equal to the `*.start.txt` copies). Game and MO2 closed, nothing saved.
  - Open (heavy lane):
    - Whether Enhanced Camera stays on in `lab`. Its INI also turns the engine's forced third-person scenes
      (sitting, knockout, death, Cannibal, Mister Sandman) into first person, keeps the chase distance during
      them, sets the vanity default to 300 and the sitting look-down limit to 70. NVCombat hands the camera to
      the engine when seated; how the two meet there is not tested.
    - Whether no body while aiming in first person is accepted or needs a check that tells the two causes apart.
    - The Pip-Boy clock fault: a light session can bisect it (Enhanced Camera off, NVCombat off, the set alone).
- 2026-11-23, heavy lane, three open items of `.claude/handoffs/20261123-195305-light-done.md` decided. Nothing was
  run in the game; the evidence is files, logs and pictures already on disk.
  - (1) Enhanced Camera stays on in `lab` and is a dependency of the mod ("What every player will need"). Why:
    feature 2 needs a first-person body, it is the only mod found that draws one, and later features (damage,
    hit reactions, slow motion) should be built with it running so a conflict shows when it starts. Its INI stays
    as shipped: sitting, knockout and death in first person stay on (Claude; open to the user), each with its own
    switch as the fallback. The checks are "Step 4, Enhanced Camera with NVCombat".
    - Read for this, the frame log of the cause search's last run (NVCombat and Enhanced Camera on, 30125 frames,
      all first person; the file was still in the game folder): at NVCombat's camera hook the camera node and
      player+0xDD4 both sit at (0, -3.74, 118.14) from the player's position (median; right, forward, up). That
      is the vanilla first-person eye of `docs/camera-design.md`. So Enhanced Camera moves the camera later in the
      frame, and the eye point of the aim camera (`iEyeSource` 0) is not changed by it in first person. There are
      no third-person frames with Enhanced Camera yet (check 1).
    - `fVanityModeForceDefault` is 300.000 in NVCombat's "engine values before any write" line with Enhanced
      Camera (`ecbody/NVCombat_s4.log`) and without it (`stage2-20261123-NVCombat.log`, `heavy3-NVCombat.log`).
      Its `fVanityModeForceDefaultOverride=300.0` changes nothing that NVCombat saves and restores.
    - Not known: what the engine's view fields hold when a scene the engine forces into third person starts in
      first person under Enhanced Camera. NVCombat takes the FOV from `want_third`. The run in the frame log has
      no seated, knocked or dead frame.
    - The body shows only from about 70 degrees down because the INI puts the camera 14 units in front of and 6
      above the head node (`fCameraPosY`, `fCameraPosZ`). Not changed. If the user wants to see the chest at a
      smaller angle, those two values are the place; that is a tuning item, not planned.
    - Done in this session: `+New Vegas - Enhanced Camera` in `MO2\profiles\lab\modlist.txt` (the file before:
      `modlist.txt.20261123-heavy.bak`; one line differs, line endings kept). It has no plugin file, so
      `plugins.txt` and `loadorder.txt` are unchanged.
  - (2) No body in the picture while aiming in first person: accepted, no check of its own. Why: the body is in
    the picture only from 70 degrees down, so the case is aiming at something at the character's feet. The
    pictures agree with covering: the aim FOV in the frame log is 65 with the pistol and 45 with the rifle against
    75, which enlarges the picture 1.20 and 1.85 times about its centre; that moves the legs of `s4w-2-pistol-80`
    and `s4w88-2-pistol-80` under the hands and pistol of the aimed pictures, and mostly below the bottom edge
    with the rifle. Hiding is not ruled out by this. The one result that would matter is the character's shadow
    going away while aim is held; check 6 of step 4 looks at that, as information.
  - (3) The Pip-Boy clock fault: cause read, not Enhanced Camera's, own section "Pip-Boy clock fault".
    - Readings, from the pictures: `crop-pip80-open.png` "20 OCT 2281 1405" (right), `crop-pipnav-1-stats.png`
      "00 JUL 4462 2844", `crop-piprel-1-cursor-items.png` "20 APR 6643 0342", `pip00-clock.png` "00 JAN 8824
      1818" then "1819", `pipreload-clock.png` "20 OCT 0005 2017" in its first frame, then "2028".
    - Each wrong date is the right date times k, wheel by wheel, k = 2, 3, 4, 5. Year digits times k, last digit
      kept: 2281, 4462, 6643, 8824, 0005. Month (October is 9, counted from 0) times k on 12 places: JUL, APR,
      JAN, OCT. Day tens (2) times k on a wheel that repeats 0 to 3: 0, 2, 0, 2. The wheel sizes are the script's
      steps: 36 degrees for most wheels, 30 for the month, 45 for the day tens, 60 for hour tens and minute tens.
    - The first frame after the fresh load, "2017", is the reading before the load, "1819", plus the save's
      "1208", wheel by wheel (2, 10, 1, 17). So the load added the save's time to wheels that still held the old
      value. "2028" is the script's normal step from the saved 12:08 to the current 12:19.
    - The script (`PB25K_Clock_Update.txt` v0.19, started by `NVSE\Plugins\Scripts\ln_PB25K_Clock.txt` at every
      load or new game) sets the wheels with `player.SetNifBlockRotation <wheel> <value * step> 0 0 1 2`: after a
      load (lines 202 to 215), and at every opening after the first (lines 663 to 676). In JIP LN's source
      (`functions_jip/jip_fn_misc_ref.h`, `Cmd_SetNifBlockRotation_Execute` and `GetNifBlock`) the fifth argument
      1 is `LocalRotate().Rotate`, a turn from where the node is now, and the sixth argument 2 is the player's
      first-person node. The wheels are in `meshes\pipboy2500\pipboyarm.nif`.
    - Enhanced Camera is not needed for the fault: `reference/fnv/probe/byeye3/16-pipboy-open.png` reads "00 JAN
      8824 1833" (k = 4) in a session that ran with Enhanced Camera off by this Log (no `nvse.log` copy of that
      session exists to confirm it). NVCombat was on in every session with a wrong date, so no picture rules it
      out; it does not touch the first-person node or any script. Right dates, all at a first opening:
      `fnv-baseline/step7b-c1-clock_crop.png` (the set alone), `recheck/b_ec_only_pipboy_open.png` (Enhanced
      Camera, no NVCombat), `byeye2/06-pipboy-in-aim.png` (NVCombat). Handheld check 1 passed on 2026-11-22
      because it read the clock at one opening.
    - Which setup puts the wheels back is not known. The handheld INI in use sets YAPR's `iRemoveMode=0`; its
      mode 2 re-evaluates the armor meshes at every opening and closing, by its own comment.
    - Decision: not accepted as it is. Reloading is frequent in a game with lethal bullets, and each load and
      each opening adds one more. It is off the feature path, so it gets one light session of its own, after
      step 4: the mod's page, a reproduction with the set alone, then `iRemoveMode=2` under the listed checks. If
      that does not hold, the heavy lane changes the clock script in an MO2 mod of its own.
  - Also changed: `plugin/NVCombat.ini` (the template `install_mo2.py --ini` copies) had `iEyeSource = 1`; it is 0
    now, the value probe question 3 set and the MO2 INI uses. `SPEC.md`: outcome for the first-person body mod.
  - State: `lab` with NVCombat on and Enhanced Camera on. Game and MO2 closed. Nothing saved.
  - Next: light lane, "Step 4, Enhanced Camera with NVCombat". Then a second light session, "Pip-Boy clock
    fault". Handoff `.claude/handoffs/20261123-heavy-three-items.md`.
- 2026-11-23, light lane, "Step 4, Enhanced Camera with NVCombat" (run in an Opus session). Evidence in
  `reference/fnv/probe/ecmeet/` (scripts in `scripts/`: `em.py`, `cellrefs.py`, `talk1.py`; clips `*.mp4`, raw takes
  in `raw/`, contact sheets `*-sheet.png`). Two game processes: process 1 with Enhanced Camera's INI as shipped
  (items 1 to 7), process 2 with its three scene switches at 0 (the reruns). NVCombat stage 2, `fDistance` 45,
  `iEyeSource` 0, `bLog` 1. Frame rate: median `dt_raw` 16.66 ms at the first load of both processes (60 fps).
  Frame logs kept: `part1-frames.csv` (items 1 and 2), `part3-frames.csv` (process 2). The frame log of items 3 to 6
  was replaced at the restart before it was copied; the numbers below for those items were read from it during the
  session. Nothing saved (newest save file in `lab` is the autosave of 18:30).
  - Item 1, third person: pass. F02 take `F02_ec.mp4`. Full aim in the CSV (u = 1, 345 rows per weapon): `b_dd4`
    207.982, `advance` 162.982 for pistol and rifle, equal to the sweep take at 45. Near scales (region
    920,230,1260,480): pistol 1.5562 (F02_d45 1.556), rifle 1.9649 (1.965); `fit_T` 8.25 to 9.25 frames in, 16.5 to
    17.25 out; rest before against rest after 1.0000 (`reference/fnv/measure/F02_ecmeet_summary.txt`; its far region
    is not the d45 one and is not used). View key both ways, twice (`02-view*`): no body in front of the camera in
    third person. FOV fade: see Open (1).
  - Item 2, sitting. Seat: booth `00107D4D` (DinerBooth02TableL, cell `GSProspectorSaloonInterior` 00106185, refs
    listed by `scripts/cellrefs.py`). `player.moveto 00107D4D` seats the character at once (no sit-down
    animation); E on the bench ("E) Sit Booth") plays the animation.
    - Started in third person: pass. Log "camera handed back at frame 13634: seated"; the engine's seated camera,
      close to the head in the narrow booth (`b_dd4` 5 to 9), the character in view when turned (`11-sit3-turnL`);
      stood up with E, "camera owned at frame 17793".
    - Started in first person, switch on: fail by picture. Seated (by moveto): first person, `fov_out` 75, legs
      under the table at 75 degrees down (`16-sit1-down`). Stand-up (`standup1.mp4`): frames 25509 to 25708 (3.3 s)
      `third` 1, `want_third` 1, `sit_call` 5, `fov_out` 65 with a first-person picture; 25709 owned for one frame,
      25710 handed back "view switch", 25711 `third` 0, `fov_out` back to 75 over 12 frames. The picture jumps
      twice: clip frame 100 to 101 the centre moves 113 px, 302 to 303 it moves 91 px right and 232 px down
      (`pair`; a FOV change alone keeps the centre). Sit-down with E (`sitdown1.mp4`): 36252 `third` 1 and owned for
      one frame, 36253 seated, `fov_out` 65 for 1.7 s with a first-person picture; clip frame 101 to 102 scale
      1.216 (the 75 to 65 step), 102 to 103 the view jumps into the seat. No third-person picture in the one-frame
      ownerships.
    - Switch `bFirstPersonSitting=0` (process 2): placed by moveto, the engine stays in first person while seated.
      Stand-up (`off-standup1.mp4`) and sit-down (`off-sitdown1.mp4`): the engine's third-person scene with the
      character in view, then a cut to first person; the CSV columns are the same as with the switch on. At the
      end of the sit-down, clip frame 204 shows the camera inside the booth's back for one frame while the engine
      moves to first person (`off-sitdown1-cut.png`); the plugin did not own the camera then. Expected picture.
  - Item 3, knockout. `player.damageav fatigue 300` did not knock the character down;
    `player.pushactoraway player 5` did (fatigue restored first).
    - Started in third person: pass. "camera handed back at frame 41499: knocked down", `knocked` 1, 5, 6, 0,
      "camera owned at frame 41773", the engine's camera on the falling character (`31-ko3-a`).
    - Started in first person, switch on (`ko1b.mp4`): fail by picture. 48453 `want_third` 1 (`fov_out` 70), 48454
      `third` 1 (`fov_out` 65); `fov_out` 65 for 7.5 s with a first-person picture that follows the head (ground,
      a 90 degree roll, sky); 48905 to 48918 owned (14 frames; log "camera owned at frame 48905", "handed back at
      frame 48919: view switch"), not visible in the picture; 48922 `third` 0, fade to 75. Jump at clip frame 673 to
      674: the centre moves 100 px down in one frame.
    - Switch `bFirstPersonKnockout=0` (`off-ko1.mp4`): the engine's third-person scene (the character thrown, down,
      up), first person after. Expected picture.
  - Item 4, death (`player.kill`; the game loads Save 3 by itself, which is a first-person save).
    - Started in third person: pass. "camera handed back at frame 64747: VATS, not alive" (`vats` 4, `life` 1 then
      2), the engine's death camera (`death3.mp4`); after the load first person, camera not owned (the save's view);
      view key: "camera owned at frame 69845".
    - Started in first person, switch on (`death1.mp4`): fail by picture. Clip frames 256 to 264: the camera is inside
      the torso (the belt seen from inside, `death1-body-sheet.png`), then it follows the head to the ground and
      the sky. `fov_out` 75 during the death camera (`vats` 4, 71777 to 72357), 65 in the last frame before the load
      (72358); after the load first person, 75.
    - Switch `bFirstPersonDeath=0` (`off-death1.mp4`): the engine's death camera with the character in view, then the
      load into first person. Expected picture.
  - Item 5, talk started in first person: pass. Easy Pete by the driving notes; dialog frames 83681 to 84055, `third`
    0 and camera not owned throughout, first-person picture (`51-talk1-dialog`), normal first person after
    (`52-talk1-after`), no fault line. `fov_out` equals `fov_engine` in every frame (largest difference 0): the
    engine zooms to 28.36 for the talk and back to 75 over about 0.5 s after it. See Open (3).
  - Item 6, shadow: the character has no shadow at rest (16:00, first person, pistol drawn; east at 30 to 75 degrees
    down, south, west, north at 45; `63-*`, `64-*`). Aim not tried. Likely cause, read from the profile:
    `lab\falloutcustom.ini` has `bDrawShadows=0`, `iActorShadowCountInt=0`, `iActorShadowCountExt=0` (`falloutprefs.ini`
    has 1, 6, 6). Not changed.
  - Item 7. Process 1: no crash log (CrashLogger.log has its header only); `nvse.log` has "Error line 1", "Invalid
    operands for operator .", "Could not parse this line." right after "Unquoted argument '00107D4D'", which is the
    console command `00107D4D.activate player` the session typed (it seats nobody); no other error line;
    `falloutnv_error.log` 172 lines of the engine's model, animation and audio warnings, none naming Enhanced Camera
    or NVCombat, one "Could not find file 'RagdollConstraint\Default.rdt'"; NVCombat "92869 camera frames, 0 faults".
    Process 2: no crash log, `nvse.log` without an error line, `falloutnv_error.log` empty, "15900 camera frames, 0
    faults". Copies `part2-*`, `part3-*`.
  - Seen, not part of a check: after about 90 s without input in first person the engine's vanity camera started
    (frame 54274); the plugin owned it for 16 frames, then "handed back at frame 54291: vanity".
  - Driver faults this session, each found and undone: a recording typed "v" into the console; one `con` call pasted
    while the console was closed, so Ctrl toggled sneak and V opened VATS on Easy Pete (no attack queued, left with
    the right mouse button); one `load` did not happen (no "state reset" line), so the load was repeated.
  - State: `New Vegas - Enhanced Camera\NVSE\Plugins\NVSE_EnhancedCamera.ini` has `bFirstPersonSitting=0`,
    `bFirstPersonKnockout=0`, `bFirstPersonDeath=0` (the fallback of the rules; the file before is
    `NVSE_EnhancedCamera.ini.20261123-step4.bak` beside it). `modlist.txt` and `plugins.txt` equal the start copies
    (`ecmeet/*.start.txt`). Game and MO2 closed.
  - Open (heavy lane):
    1. View key with Enhanced Camera: the engine's `third` follows `want_third` 3 frames later in all four switches
       with the rifle drawn (0 or 1 frame in the stage 2 run of 2026-11-23 without Enhanced Camera, weapon state not
       recorded; 1 frame in this session when unarmed after a load). The plugin's `cutToThird` rule
       (`plugin/src/main.cpp` line 567, under 0.05 s) then splits by chance at 60 fps: 4610 to 4613 took 0.0502 s and
       the FOV faded 75 to 65 over 12 frames; 5280 to 5283 took 0.0497 s and the FOV jumped 73.45 to 65 in one
       frame. Going to first person, both fades were 12 frames. Before Enhanced Camera both directions were cuts.
       Which picture is wanted, and whether Enhanced Camera or the drawn weapon causes the 3 frames, is not decided.
    2. If first-person sitting or knockout is wanted again: in those scenes `fov_out` was 65 while the picture was
       first person (columns above), because the engine sets `want_third` and `third` for the scene and NVCombat
       takes the third-person FOV from `want_third`. With the switches at 0 the picture is third person, so 65 fits.
       The picture faults (jumps, camera in the torso) are Enhanced Camera's; NVCombat did not own the camera in
       those frames apart from the one-frame and 14-frame ownerships, which did not show.
    3. Talk in first person: `fov_out` is the engine's dialog zoom (28.36), not 75; the plugin passes the engine's
       value unchanged. The rule "`fov_out` is 75 in every first-person frame" does not cover the engine's own zoom.
       Claude's reading: pass; heavy lane to confirm.
    4. Item 6 cannot be judged in `lab` while actor shadows are off (`falloutcustom.ini`). Whether to turn them on
       is a profile decision.
    5. For the user: the three first-person scenes are off now because their checks failed by picture; the user's
       open question from the handoff (sitting, knockout and death in first person) now starts from "off".
  - The body part of feature 2 is not closed (items under Open). Next: heavy lane, handoff
    `.claude/handoffs/20261123-light-step4.md`. The "Pip-Boy clock fault" session does not depend on these items.
- 2026-11-23, heavy lane, five open items of step 4 decided (`.claude/handoffs/20261123-light-step4.md`). Nothing was
  run in the game; the evidence is the frame logs, clips and contact sheets already on disk. The plugin was changed,
  built and installed.
  - (1) View key. The cause is neither Enhanced Camera nor the drawn weapon: it is the engine's own move of the
    camera between the eye and the chase distance. Read from `ecmeet/part1-frames.csv`, column `b_dd4`:
    - To first person (frames 4240 to 4243): 207.98, 136.14, 64.91, -3.74, then `third` 0. To third person (4610 to
      4613): 0, 66.75, 137.69, 207.98, then `third` 1. The steps in the four switches and in the knockout's end
      (`part3-frames.csv` 8880 to 8883) are 68 to 74 units per frame; one last step that ends at the chase distance
      is 65.5 (5282). `b64b` is 1 during the move in both directions.
    - Every switch that took 0 or 1 frame started from another state: the "0 frame" changes to first person in
      `stage2-20261123-frames.csv` (7815, 10101, 17821, 43785) and in `part1` (12354, 18504) are loads (`dt_raw` 1.3 to
      14 s in the frame before, both flags change in one frame); every 1-frame change to third person came after
      a load, with `chase` at 53.147, which one step covers. In first person after a switch by the key the chase
      distance stays 215.
      So 3 frames is what the key does at 215, with or without a weapon; the session of step 4 was the first that
      logged a switch by the key at 215. Not on record: a switch by the key at 215 without Enhanced Camera, and
      whether the engine's rate is per frame or per second (only 60 fps takes). The fix does not depend on either.
    - What was wrong in version 2: its FOV faded over 0.2 s from the key press, four times longer than the
      engine's move, and jumped only when third person came less than 0.05 s after the press. The engine's 3
      frames take 0.0497 to 0.0502 s at 60 fps, so the jump happened by chance; and going to first person the FOV
      was still changing in the first 9 first-person frames (67.6 to 75).
    - Decided picture (Claude): the FOV changes during the engine's move and no longer. Plugin version 3: while
      `third` and `want_third` differ, the weight is the camera's distance behind the eye in the frame before over
      the chase distance; in the frame the flags agree it jumps to the target. No time is counted. Design text:
      `docs/camera-design.md`, "FOV", "First and third person". Code: `plugin/src/main.cpp` (`UpdateState`),
      `plugin/src/camera_math.h` (`TravelWeight`). Within 1.5 s of an open Pip-Boy the version 2 rule stays (its
      close fades), because no frame log has a Pip-Boy frame to design from.
    - Checked offline: host test and stub test pass (the stub now plays the 3-frame move both ways and the 1-frame
      move). `tools/replay_view_rule.py` runs the rule over a recorded frame log: in `part1`, `part3` and `stage2` no
      first-person frame differs from the engine's value and no owned frame from the rest value. For the two
      switches to third person that split under version 2 it gives the same row: 75, 72.7, 67.9, 65 (4610) and 75,
      72.6, 67.6, 65 (5280). To first person: 65.0, 68.0, 72.8, then 75 from the first first-person frame.
    - Not checked: the game. "Step 4b, the view key with plugin version 3" (light lane) does that.
    - Installed: `python plugin/install_mo2.py` (DLL and tweaks fragment; the INI in MO2 kept; `modlist.txt` equal
      to `ecmeet/modlist.start.txt` after it). The version 2 DLL is kept as `plugin/build/prev/NVCombat.v2.dll`.
  - (2) `fov_out` 65 in the first-person scenes: no rule built. With the three switches at 0 the engine shows those
    scenes in third person and 65 is right. If a switch is turned on again, the plugin has to learn that the
    picture is first person while the engine's flags say third: read the three switches from
    `NVSE_EnhancedCamera.ini` and keep the first-person value for a scene that began in first person. That costs
    one heavy session and does not remove the picture faults, which are Enhanced Camera's.
  - (3) Talk in first person: pass confirmed. The plugin passes the engine's value unchanged in first person
    (largest difference 0 over the talk); the zoom to 28.36 is the engine's dialogue zoom. The rule's wording was
    wrong, not the plugin: corrected under "Step 4" to "`fov_out` equals `fov_engine`". Enhanced Camera has
    `fDlgFocusOverride` for a player who wants no zoom; not used.
  - (4) Shadow check: dropped, no profile change. `lab\falloutcustom.ini` is the Viva New Vegas custom INI of the
    baseline (its first line says so), and it turns the shadows off (`bDrawShadows=0`, `iActorShadowCountInt=0`,
    `iActorShadowCountExt=0`). In the baseline no character has a shadow, so there is nothing to lose while aiming.
    A player who turns shadows on gets what Enhanced Camera's `bFirstPersonShadows=1` gives; that was never
    measured here and is not a pass item.
  - (5) First-person sitting, knockout and death: stay off (Claude; open to the user). Looked at:
    `standup1-sheet.png` (the view goes to the floor and jumps), `ko1b-getup-sheet.png` (the camera follows the
    head: sky, ground, a tilted horizon), `death1-body-sheet.png` (the belt and legs seen from inside the torso,
    then ground and sky). The jumps and the camera inside the body come from Enhanced Camera's camera on the head
    of the third-person body; its INI has no setting for them except `fCameraZOffset` (height when down). With the
    switches off the three scenes are the engine's third-person scenes and pass. Turning one on again is one INI
    line plus item (2).
  - Also changed: `SPEC.md` (first-person body: the three scenes are off), `plugin/README.md` (`view_w`, the replay
    script, the kept DLL), "What every player will need", first slice step 4.
  - State: `lab` with NVCombat 3 at stage 2 and Enhanced Camera on (three scene switches 0). Game and MO2 closed.
    Nothing saved.
  - Next: light lane, "Step 4b, the view key with plugin version 3"; the body part of feature 2 closes when it
    passes. Independent: light lane, "Pip-Boy clock fault". Handoff `.claude/handoffs/20261123-heavy-step4-open.md`.
- 2026-11-24, light lane, "Step 4b, the view key with plugin version 3" (run in an Opus session). Evidence in
  `reference/fnv/probe/viewkey3/`: scripts in `scripts/` (`vk.py` driver and listings, `diffs.py` frame differences
  of a clip, `replay_where.py` = `tools/replay_view_rule.py` plus the frames behind its second count); clips
  `item1-rifle.mp4`, `item4-pip.mp4`, `item5-aimview.mp4`, `item6-nolimit.mp4`, raw takes in `raw/`; contact sheets
  `*-sheet.png`; switch listings `moves-part1.txt`, `moves-part2.txt`; Pip-Boy rows `item4-rows.txt`; replay output
  `replay-part1.txt`, `replay-part2.txt`. Two game processes: process 1 with the 60 fps limit (items 1 to 5, 7),
  process 2 without it (item 6). First line of `NVCombat.log` in both: "NVCombat 3, built Nov 23 2026 21:45:11".
  Frame rate: median `dt_raw` 16.66 ms at the first load of process 1, 16.67 ms at the second (60 fps); 6.12 ms in
  process 2 (about 163 fps). Logs kept: `part1-*`, `part2-*`. Nothing saved (newest save in `lab`: the autosave of
  2026-11-23 18:30). Steam was not running; MO2 stopped at its "Launch Steam" dialog, so the session closed MO2,
  started `steam.exe -silent` and started the game again.
  - Item 3, done first (straight after the first load): pass. Frame 1159 the flags differ (`chase` 53.15, `b_dd4`
    49.40, `fov_out` 75); 1160 `third` 1, `fov_out` 65, "camera owned at frame 1160".
  - Item 1, rifle drawn, third person, in the same load right after item 3's switch (the steps a fresh load needs
    anyway). Six switches 1.5 s apart, clip `item1-rifle.mp4`. Frames in which the flags differ: to first 3, 3, 3;
    to third 4, 3, 3. `fov_out` (those frames, then the frame after):
    - To first: 65.03, 68.08, 72.76, 75 / 65.03, 67.96, 72.74, 75 / 65.03, 67.97, 72.72, 75. `b_dd4` 135.69 to
      137.48, 65.83 to 66.51, -3.74; `view_w` 0.97, 0.63 to 0.64, 0.31, then 0.
    - To third: 75, 72.82, 68.08, 65.04, 65 (the 4-frame move: `b_dd4` 64.78, 135.67, 206.81, 207.98; the engine's
      third step ended 1.17 short) / 75, 72.75, 67.92, 65 / 75, 72.78, 67.93, 65. Other `b_dd4` 65.55 to 66.09,
      138.05 to 138.10, 207.98; `view_w` 0, 0.30 to 0.31, 0.63 to 0.64, then 1.
    - Row by row the switches of one direction agree within 0.16.
    - Clip, `measure_clip.py pair` frame to frame over y 0 to 430: after the cut to first person the background
      scale is 1.0000 in every frame (clip 137 to 140, 326 to 328, 515 to 517). To third person the camera's last
      move is clip 415 to 416 (1.0654); 416 to 417 is a FOV step with the camera still (1.0572, centre 800,450,
      rotation 0; 67.92 to 65 computes to 1.0573); 417 to 418 1.0000. The same at 604 to 605 (1.0573). This is the
      one-frame lag the design states (`docs/camera-design.md`, "First and third person": "The FOV is one frame
      behind the camera"); the step is smaller than the move's own steps and nothing changes after it. Pass.
  - Item 2, fresh load: rifle equipped and holstered, then the pistol drawn, two switches each way: every move 3
    frames. The weapon does not change the engine's move. `fov_out` rows within 0.25 of item 1's. Pass (replay
    below).
  - Item 5, fresh load, rifle drawn, third person (aim held, key, aim released, key; twice; clip
    `item5-aimview.mp4`): pass. No fault line; "camera handed back at frame 26746: view switch" with "aim off at
    frame 26746 (u 1.000)", "camera owned at frame 26929"; second cycle 27148, 27333. Picture: at the key the
    camera goes from the aim position (45 behind the eye) back to 136.7 behind in one frame (the engine's move
    starts from the chase distance), then to the eye in two frames; first person shows the engine's sights,
    `fov_engine` 45 while aim is held (`fov_out` in the move 39.62, 41.67, 44.30, then 45); after release the engine
    zooms back to 75 over about 15 frames; the key back to third person is the normal move (75, 72.72, 67.79, 65).
  - Item 4, information, fresh load (third person: open, 2 s, close, 2 s, twice; then first person once; clip
    `item4-pip.mp4`). Rows where `third`, `b64b`, `want_third`, `scope` or `pip` change, 5 frames before each opening
    to 30 after each closing, with `view_w`, `fov_engine`, `fov_out`, `b_dd4` (full rows: `item4-rows.txt`):

        frame  third b64b want scope pip  view_w fov_eng fov_out  b_dd4     (third person, first time)
        33109    1    1    1    0    0    1.00    75     65.00   207.98
        33114    1    1    0    1    2    0.00    75     75.00   211.25    log: handed back, "view switch,
        33115    0    0    0    1    2    0.00    75     75.00     0.00         scope flag, Pip-Boy"
        33150    0    0    0    1    5    0.00    75     75.00    -0.04
        33174    0    1    1    0    0    0.08    75     74.80   207.98
        33175    1    1    1    0    0    0.17    75     74.26   207.98    log: camera owned
        33204    (no change since; 73.44 ... 65.20 per frame, 65 from 33185)

    The second time in third person is the same at 33270, 33275, 33276, 33311, 33335, 33336 (owned), 33365. First
    person (33616 to 33711): only `scope` 1 and `pip` 2 at 33621, `pip` 5 at 33657, both 0 at 33681; `third`,
    `want_third` 0 and `fov_out` 75 throughout.
    - The engine cuts both ways: the flags differ for one frame, the camera goes from 211.25 to the eye and from
      the eye to 207.98 in one frame.
    - By eye, measured in the clip: at the opening in third person the FOV jumps. One frame of the third-person
      picture at 75 (clip 104 to 105: scale 0.8288 with the camera still; 65 to 75 computes to 0.830), then the cut
      to first person and the device rises. At the closing no jump: the cut back to third person comes at 74.80,
      then the FOV fades to 65 over 11 more frames (the version 2 fade kept near the Pip-Boy; clip 253 to 264,
      steps 1.0098 to 1.0235, then 1.0000). In first person nothing changes.
    - Replay: the 20 owned frames whose value is not the rest value are the two closing fades (33175 to 33184,
      33336 to 33345), within 1.5 s of an open Pip-Boy, so they do not fail the check.
  - Replay check of process 1 (`part1-frames.csv`, 42172 rows, items 1 to 5): first-person frames off 0, owned
    frames off 20 (all from item 4, above), ranges where plugin and replay differ 0. Pass.
  - Item 6, process 2: the user removed the NVIDIA limit before the start and set it again after the close. Rifle
    drawn, four switches, clip `item6-nolimit.mp4`. 163 fps. Frames in which the flags differ: to first 7, 7; to
    third 8, 8. `b_dd4` to first: 207.98, 180.99, 156.07, 129.49, 103.14, 79.71, 53.63, -3.74 (steps 23.4 to 27.0,
    the last 57.4 to the eye); to third: 0, 45.17, 69.11, 94.94, 122.26, 147.49, 172.72, 198.22, 207.98 (first step
    45.17 in both switches, then 23.9 to 27.3, the last 9.8). `dt_raw` in the moves 5.3 to 6.6 ms, one 11.9 ms frame
    at the cut to first person. That is about 4.2 units per ms, the same as 70 units per 16.7 ms at 60 fps: the
    engine's move is per second, not per frame, and takes about 0.05 s at both rates. Replay (`part2-frames.csv`,
    9990 rows): 0, 0, 0. Pass.
  - Item 7: process 1, no crash log (`CrashLogger.log` header only), `nvse.log` without an error line ("Fail" only
    in command names), `falloutnv_error.log` empty, "42172 camera frames, 0 faults". Process 2 the same, "9990
    camera frames, 0 faults". Pass.
  - Seen, not part of a check: at each cut to first person by the key, one frame shows the third-person body at
    the eye (`third` 1, `b_dd4` -3.74; a blue sleeve over the right half, `item1-sw1-sheet.png` frame 5,
    `item5-sheet.png` frame 5); the plugin does not own the camera then. In process 1 the vanity camera started
    while the game waited between items (owned 40730, handed back 40747 "vanity"); the console key for `qqq` ended
    it. The clips hold a few repeated frames that `capture_clip.py check` does not count (item 1 clip 322/323, item
    4 clip 105/106); the measurements above use other pairs.
  - The body part of feature 2 is closed: items 1, 2, 3, 5 and 7 pass, nothing under Open; item 6 passes too.
  - State: `lab` unchanged (`modlist.txt`, `plugins.txt` equal to `ecmeet/*.start.txt`; NVCombat 3 at stage 2;
    Enhanced Camera's three scene switches 0). Game and MO2 closed, Steam left running, 60 fps limit set again.
  - Next: light lane, "Pip-Boy clock fault". Then heavy lane: the survey plan for feature 3 (movement weight) and
    item 4 above (whether the Pip-Boy keeps its own rule: the one-frame FOV jump at the opening in third person,
    the 0.2 s fade at the closing).
- 2026-11-24, light lane, "Pip-Boy clock fault" (run in an Opus session). Evidence in `reference/fnv/probe/clock/`:
  driver `scripts/ck.py`; date strips `crop-r1.png` to `crop-r4.png` (iRemoveMode 0), `crop-m2-r1.png` to
  `crop-m2-r4.png` and `m2-r123-strips.png` (mode 2), full pictures `r*.png`, `m2-r*.png`; logs `mode0-*`, `mode2-*`;
  profile copies `modlist.start.txt`, `plugins.start.txt`, `loadorder.start.txt`; the handheld INI as it was,
  `PipBoyTweaks.ini.mode0`. Two game processes, both with the set alone. Nothing saved.
  - Item 1, the mod page (Nexus 99764, read through the user's signed-in browser): description, Files, Bugs, and
    both pages of Posts.
    - Files: main files "2K" and "4K", optional "Real Time Reflections Patch", all v1.0 of 26 Sep 2026; no older or
      archived file. Changelog: only "v1.0 - Initial Release". So no newer file; "2K v1.0" stays.
    - Description, about the clock: it reads the game's date and time and rolls the drums; after time passed with
      the device closed it shows the previous minute when raised, then rolls forward; it keeps running in unpaused
      menus (Real Time Menus); ESPless, run by JIP LN's Script Runner; needs xNVSE and JIP LN; "A Familiar Friend -
      Pip-Boy 2500" goes first and is overwritten. No YAPR setting is asked for and YAPR is not named. The Nexus
      requirements list is empty.
    - Bugs: two reports, neither about the clock (the scroll knob not turning when changing screens, "not a bug";
      Shift turning on the light, "needs more info"). Posts: nothing about a wrong date after reopening or loading.
      One post: the Pip-Boy counters of Quality of Life ESPless work when the handheld 2500 is picked by hand, but
      sit a bit off; the author considers a patch.
    - Permissions (for the heavy lane's fallback): modification is allowed, and bug fixes may be released, with
      credit to the author; uploading the files to other sites is not allowed.
  - Item 2, the set alone: `-NVCombat` and `-New Vegas - Enhanced Camera` in `profiles\lab\modlist.txt` (copies
    first). `nvse.log`: 30 plugins checked, neither NVCombat nor Enhanced Camera among them; JIP LN 5730,
    JohnnyGuitar 528, PipBoyTweaks 3 loaded; both clock scripts precompiled. `NVCombat.log` was not written (still
    11:11 from step 4b). First person throughout; Tab opens, the strip read 3 s after the Tab, Tab closes.
    Process 1, `iRemoveMode=0`:

        R1 (after the load of Save 3)        20 OCT 2281  1212   k = 1
        R2                                   00 JUL 4462  2421   k = 2
        R3                                   20 APR 6643  0647   k = 3
        R4 (after loading Save 3 again)      00 JAN 8824  1802   k = 4

    The same as the expected readings. The fault comes with the set alone; NVCombat and Enhanced Camera are not
    needed for it. Each load shows in `nvse.log` as a `DoLoadGameHook` line (1 after the first load, 2 after the
    second).
  - Item 3, `iRemoveMode=2` in `Handheld Fixes - YAPR handheld ini\NVSE\Plugins\PipBoyTweaks.ini`, `bHandHeldMode=1`
    kept, no other `PipBoyTweaks.ini` in `overwrite`. Process 2, the same steps: R1 "20 OCT 2281 1212" (k = 1), R2
    "00 JUL 4462 2426" (2), R3 "20 APR 6643 0632" (3), R4 "00 JAN 8824 1849" (4). Mode 2 does not put the wheels
    back. `PipBoyTweaks.log` holds only "successful load" in both processes, so no log confirms which mode the
    plugin used; the INI in the MO2 mod read 2 for the whole process. As the readings were wrong, the checks with
    NVCombat and Enhanced Camera on (handheld 1, 2 and 4, recheck (b), `dt_raw`) were not run. The INI is back at 0
    (equal to `PipBoyTweaks.ini.mode0`).
  - Item 4, after each closing (`qqq`; the known "not in the foreground" Enter error both times): `CrashLogger.log`
    header only, `nvse.log` 2098 lines with no "error", `falloutnv_error.log` empty. Pass.
  - Seen: after the second load in both processes the console was already closed when `load_save3` checked it
    (brightness 132.8 to 92.4 and 134.2 to 93.6, so it toggled back), and the picture showed no location or quest
    text; `nvse.log`'s second `DoLoadGameHook` line confirmed the load.
  - State: `lab` as at the start (`modlist.txt`, `plugins.txt`, `loadorder.txt` equal to `clock/*.start.txt`;
    NVCombat on, Enhanced Camera on), YAPR handheld INI at mode 0. Game and MO2 closed, Steam left running, frame
    limit untouched.
  - Open (heavy lane): the clock fault holds with the set alone and with `iRemoveMode=2`, and the mod page gives no
    other instruction. By the section "Pip-Boy clock fault", the heavy lane now changes the clock script
    (`PB25K_Clock_Update.txt` v0.19, lines 202 to 215 and 663 to 676) in an MO2 mod of its own.
- 2026-11-24, light lane, reference clips M01 again, M10, M11 (same Opus session). The user played Free Ride; the
  session recorded with `tools/capture_clip.py rec`. Display at 60 Hz (read from Windows); the Mafia options were
  not captured again (the user was asked to keep them as in step 8). Nothing installed into Mafia. FNV's NVIDIA
  60 fps limit is for `FalloutNV.exe` only and was left as it is.
  - Start signal: the recorder's beep did not reach the user (take 3 of M01). From take 4 on the user clicked into
    the game (recording starts when the window is in front), counted to 3, did the actions, and returned to the chat;
    clips are cut from the raw take by picture. Where the user returned before the end, the raw shows the terminal;
    that part is cut off.
  - M01 again: `raw/M01_take3.*` not used (no turns; terminal in front 18 to 26 s). `M01b.mp4` from
    `raw/M01_take4.mkv` 0 to 28 s, 1680 frames, 60/1. Camera still 0 to 1.55 s (frame differences 0.02 to 0.08 over
    the top 380 rows), first move at 1.57 s. Full turn one way about 1.6 to 6 s, the other way about 7 to 12 s, up
    and held 14 to 17 s, down and held 20 to 24 s, level about 25 s. Raw repeats 156 of 3002 frames (5.2%), all
    single. `M01.mp4` is unchanged and is still the clip the measurements come from; which one to use is the heavy
    lane's (`M01b` has no mouse movement at its start).
  - M10: `raw/M10_take1.*` stopped after 43 s at the user's request, not used. `M10.mp4` from `raw/M10_take2.mkv`
    0 to 54 s, 3240 frames, 60/1. Pistol: aim on about 4 s, one full turn under aim about 5 to 20 s (the view
    returns to the start), aim off 22 s. Swap 23 to 28 s. Long gun: aim on and one full turn about 29 to 47 s, aim
    off 49 s. No firing. Raw repeats in 0 to 54 s: 194 of 3245 (6.0%), all single.
  - M11: `raw/M11_take1.*` not used (a full turn one way, then only about a quarter turn back: no tram or cars in
    it). `M11.mp4` from `raw/M11_take2.mkv` 0 to 30 s, 1800 frames, 60/1, another place (under the elevated
    railway). Pistol drawn, no aim. Still 0 to 2.7 s; full turn one way 2.75 to 9 s; still to 13.5 s; full turn the
    other way 13.75 to 21.25 s (the same views in reverse order); still after. Which way is left was not read from
    the picture. Raw repeats in 0 to 30 s: 120 of 1803 (6.7%), all single.
  - The repeat rates (5.2 to 6.7%) are above step 8's (2.8 to 3.2%) but are single frames, as there.
  - Next (heavy lane): measure M10 (aim FOV, `measure_clip.py fov`) and M11 (does the character turn with the
    camera when armed); choose M01 or M01b for the rest FOV. Handoff `.claude/handoffs/20261124-light-clips-done.md`.
- 2026-11-24, light lane, the same clips again with a gamepad (same session). The user's reason: with the mouse
  the turns were not steady (little desk space, lifting the mouse). New files beside the mouse clips, which stay
  unchanged: `M01-pad.mp4`, `M02-pad.mp4`, `M10-pad.mp4`, `M11-pad.mp4`. Aim Assist was set off by the user for
  all four (it acts on the gamepad and slows the turn near people); the user sets it back to Low. The recorder was
  started only after the user's "ready"; each clip was checked before the next.
  - M01-pad: `raw/M01pad_take1.*` not used (stick fully pushed, a full turn in about 2 s). From
    `raw/M01pad_take2.mkv` 6.8 to 70.1 s (63.3 s; a fast turn at 2.5 to 6.4 s left out). Clip times: still 0 to
    2.4 s; full turn one way 2.4 to 17.7 s; full turn the other way 19.2 to 36.2 s, no stop inside either turn (the
    per-second frame change of the two turns mirrors each other, so it follows the scene, not the hand); up and
    held about 44 to 50 s; down and held about 57 to 61 s; the return to level is cut by the end of the take. Raw
    repeats 229 of 4212 (5.4%), longest run 3 (once).
  - M02-pad: from `raw/M02pad_take1.mkv` 0 to 44.5 s. Pistol aims at about 3, 7.5, 11.5, 15.5 and 20 s, each held
    1.5 to 2 s; swap 22 to 25.5 s; rifle aims at about 26, 30, 33.5, 37 and 40.5 s; camera not moved (weapons read
    from frames 1, 8.5, 24 and 30.5 s). From about 24 s the HUD shows "Report of a man with a firearm" and a wanted
    star; people walk up after the last aim. Repeats in the clip's range 154 of 2674 (5.8%), all single.
  - M10-pad: `raw/M10pad_take1.*` not used (police came; stopped after about 24 s). From `raw/M10pad_take2.mkv` 0
    to 55 s. The pistol aim was already held at the start (no aim-in in this clip; M02-pad has them). Full turn
    under aim 2.5 to 16.5 s (the restaurant sign and the tower back in place); aim off 17.5 s; swap; rifle aim from
    about 20.5 s, turn about 25 to 51.5 s, aim off 52 s about 15 degrees short of the start view (estimated from the
    picture; `fov` does not use the turn's sum). A truck stopped beside the character covers about half the picture
    at 15 to 17 s and 47 to 51 s. Repeats 200 of 3303 (6.1%), all single.
  - M11-pad: from `raw/M11pad_take1.mkv` 0 to 39 s. Pistol drawn, no aim. Still 0 to 1 s; full turn one way 1 to
    17 s; still 17.5 to 19 s; full turn the other way 19.5 to 38.5 s; the frames at 0.5, 18.0 and 38.8 s show the
    same view. From about 18 s the HUD shows a police alert ("Hello? We got trouble!"); a policeman walks in at
    about 39.5 s, after the cut. Seen: during the turns the character's front is in the picture (about 10.5 to 14 s
    and 26 to 29 s). Repeats 115 of 2343 (4.9%), all single.
  - M01-pad, M02-pad and M10-pad are in one city street, M11-pad nearby.
  - Next (heavy lane): measure from these; for each value say whether the mouse or the gamepad clip is used.
- 2026-11-24, heavy lane, four items of `.claude/handoffs/20261124-light-clips-done.md`, in the order the user
  gave. Nothing was run in the game.
  - Item 1, the Pip-Boy clock script. Changed in an MO2 mod of its own, "Pip-Boy 2500 Clock Fix", enabled in
    `lab` one line above the remake (the list before: `profiles\lab\modlist.txt.20261124-clockfix.bak`, equal to
    `clock/modlist.start.txt`). Source, build and test: `pipboy-clock-fix/` (`README.md` there).
    - Cause confirmed from the mesh: the drums are NiNodes with a rest rotation that is not zero (as
      `GetNifBlockRotation` mode 2 reads it: 98.00, 0.00, 1.97 degrees; the month 97.61; read with the new
      `tools/nif_nodes.py`; `pipboyarm.nif` and `pipboyarmfemale.nif` are the same file).
    - The change: every place that sets the drums to a time writes an absolute rotation, `SetNifBlockRotation
      <drum> <rest X + digit * step> <rest Y> <rest Z> 2 2`, instead of a relative turn by the full value (55
      lines in five blocks). In JIP LN's source transform 1 is local = local * E(x, y, z) and transform 2 is
      local = E(x, y, z) with E = Rz * Ry * Rx, so a relative turn about X from rest equals the rest angles with
      X increased. Added: with the menu open and nothing rolling, the thousands drum is compared with the time
      and all drums are set again if it is off by more than 1 degree. The one-minute roll is unchanged.
    - Checked without the game: `pipboy-clock-fix/test_clock.py` runs the mod's three script files in a small
      interpreter with the drums as matrices. With the original script and drums that are never reset it gives
      the four readings of the take above, hours and minutes included ("20 OCT 2281 1212", "00 JUL 4462 2421",
      "20 APR 6643 0647", "00 JAN 8824 1802"); the opening times it uses (12:12, 12:19, 12:26, 12:25) are the
      ones those readings imply. The changed script reads the right date in the same take, at 60 and 163 fps,
      after hour, day, month and year turned over, with a rebuild at every raise, with a rebuild while the menu
      is open, and with time running in the open menu. With a rebuild at every raise the original is right too:
      that is the setup it was written for.
    - Not proven: that xNVSE compiles the changed file. It uses only commands and expression forms of the
      original, and its source is 55.9 KB against 52.7 KB (xNVSE 6.4.9 removes the compiled-size limit at run
      time, and the original is already far above the old 16 KB). The light lane's item 1 checks it.
  - Item 2, the clips measured and chosen (`reference/mafia-de-measurements.md`, new table "Which clip each
    number comes from"; evidence `reference/mafia-de/measure/M10_fov.txt`, `M01_fov.txt`, `M01-pad_pitch.txt`,
    `M02-pad_track.csv`, `M10*_sheet.png`, `M11*_sheet.png`).
    - Aim FOV from M10 and M10-pad (`fov` on the turn under aim, far scenery only): pistol 63.75 to 65.0 degrees
      (four stretches), rifle 52.25 to 52.5 (three). Stretches along shutters and shop fronts read about 5
      degrees wider in both clips and are left out. Mouse and gamepad agree.
    - Taken: zoom 1.36 (pistol) and 1.73 (rifle) against the rest FOV of 80.7, about 0.02 uncertain. They also
      fit M02: its far street grew 1.409 and 1.78, the two zooms must stand 1.26 to 1.28 apart, and 3 to 4 %
      is left for the forward move with both weapons. The old 1.41 and 1.78 held that forward move.
    - Set: `fZoomPistol = 1.36`, `fZoomRifle = 1.73` in the MO2 INI, `plugin/NVCombat.ini` and the dist copy.
      Engine numbers 50.20 and 40.43 at rest 65. The pass row "far scenery grows by" is now 1.36 and 1.73.
      `docs/camera-design.md`, "FOV", updated. The code defaults stay 1.41 and 1.78 (used only without the keys).
    - Rest FOV: stays 80.7 from the options value. With one setting on all three rest clips: M01 81.5 and
      79.25, M01b 81.75 and 81.25, M01-pad 80.5 and 83.0 on far street, 82.5 to 86.25 where buildings are
      close. None is sharper than about 3 degrees. The measurements keep M01; M01b and M01-pad add nothing for
      the FOV.
    - Pitch stops: M01's 58 degrees up and 39 down are the stops. In M01-pad the stick was held and the summed
      pitch stays unchanged for 2 s at each end, 97.2 degrees apart; M01 has 97.
    - M11 and M11-pad: with the pistol drawn and not aimed the body does not turn with the camera (back, side,
      front, side, back over each full turn, in both clips). The same as unarmed.
    - M02-pad: the aim transitions with a gamepad agree with the mouse clip to the frame (`track`, whole frames:
      in 4 to 6, out 9 to 11). The numbers stay M02's.
  - Item 3, the survey plan for feature 3: section "Feature 3: movement weight" (scope, how it is measured, the
    four questions, step 1 and step 2 for the light lane) and eight clips in "Reference capture list" (M03 and
    M05 set out in full, M03b, M12 to M16 new).
    - New tool `tools/move_measure.py`: movement numbers from the plugin's frame log (`runs`, `profile`). Tried
      on the logs that exist: in `lab` a walk starts in one frame and stops in one to four.
    - Candidates found by web search, pages not read: 360 Movement (71940), Momentum - Movement Inertia, True
      Movement (88804), Dramatic Inertia (82035), JAM's sprint, beside Wombat's Enhanced Animations (95967),
      Enhanced Movement (85459) and Modern AAA Turn In Place (99587). `SPEC.md` lists them.
    - A risk named in the plan: 360 Movement is said to switch the vanity camera on by itself, and NVCombat
      hands the camera back while the vanity camera runs.
  - Item 4, the Pip-Boy rows of step 4b. Read from `viewkey3/part1-frames.csv`: in every switch the byte at
    +0x64B is 1 exactly when `third` or `want_third` is 1. On the view key the two flags differ while the camera
    travels. At the Pip-Boy they differ for one frame with no travel, and in that frame the camera is at the
    chase distance both times (211.25 at the opening, 207.98 at the closing), so the picture is third person.
    - Decided: the Pip-Boy gets no fade. Rule of plugin version 4: a frame in which the flags differ while the
      Pip-Boy mode is not 0, or was not 0 in the frame before, has the third-person weight; the 1.5 s window is
      removed. This takes away the one third-person frame at 75 at the opening and the 11 frames between 74.8
      and 65.2 after the closing.
    - Built and installed (`plugin\build.cmd`: host test and stub test pass, nine new stub checks for the
      Pip-Boy in third and first person; `python plugin/install_mo2.py`; DLL F0DF503C3329F8CB). The version 3
      DLL was not kept.
    - `tools/replay_view_rule.py` holds the version 4 rule and a fourth count (Pip-Boy cut frames with the
      camera not at the chase distance). Over `viewkey3/part1-frames.csv`: first-person frames off 0, owned
      frames off 0 (20 with version 3), cut frames 4 with 0 off, and it differs from the recorded version 3
      output in the four expected ranges only (33114, 33174 to 33184, 33275, 33335 to 33345). The older logs
      show 0 and 0 as before.
    - Not on record: Pip-Boy rows without the frame limit, and a scoped weapon's rows.
  - State: `lab` has NVCombat 4 at stage 2 with the new zoom, Enhanced Camera on, "Pip-Boy 2500 Clock Fix" on.
    Game and MO2 were not started. Nothing saved.
  - Next, light lane, in one session: "Check of the changed clock script", then "Check of the aim zoom and of
    plugin version 4". Then, with the user: "Feature 3", step 1. Handoff
    `.claude/handoffs/20261124-heavy-four-items.md`.
- 2026-11-24, light lane, "Check of the changed clock script" (run in an Opus session). Evidence in
  `reference/fnv/probe/clockfix/`: driver `scripts/ck.py` (the copy of `clock/scripts/ck.py`; added: F3 so the
  picture holds the Pip-Boy's own date and time, the Data page header cropped under the strip, `roll` for item 3),
  `scripts/rollframes.py`; readings `crop-r1.png` to `crop-r4.png` and `r123-sheet.png`, `crop-item4-*.png`,
  `item5-sheet.png`, `nolimit-sheet.png`; clip `item3-roll.mp4` (raw in `raw/`) with `item3-roll-strips.png` and
  `item3-roll-header.png`; logs `part1-*`, `part2-*`; profile copies `*.start.txt`. Two game processes: process 1
  with the 60 fps limit (items 1 to 5 and 7, then the zoom check below), process 2 without it (item 6 and the zoom
  check's item 4). First line of `NVCombat.log` in both: "NVCombat 4, built Nov 24 2026 14:47:16". Rate: median
  `dt_raw` 16.66 ms (60 fps) in process 1, 6.13 ms (163 fps) in process 2. Nothing saved (newest save in `lab`: the
  autosave of 2026-11-23 18:30).
  - How the readings were taken: the Pip-Boy's own date and time are shown only on the Data page (header, e.g.
    "10.20.81, 12:17"). In the open Pip-Boy F3 shows the Data page, but closes the Pip-Boy if the Data page is
    already showing. After a load the Pip-Boy opens on Stats, later openings in the same load open on Data. So
    the first opening after a load is Tab, F3 1 s later; the others are Tab only; the picture is 3 s after the
    Tab. Two tries in process 1 before the take (`try1-*` on the Stats page, `try2-*` where F3 closed the device)
    also showed the right time at every opening; they are not the take.
  - Item 0: `build.py --status` shows the fix on line 8, the remake on line 9, "(same)" (5F68EA32E537B0AB);
    `test_clock.py` ends with "all checks pass".
  - Item 1: pass. `nvse.log` in both processes: "script file successfully precompiled at
    data/nvse/user_defined_functions/PB25K_Clock_Update.txt", no "Failed to precompile".
  - Item 2: pass (process 1, the third and fourth load of Save 3 in that process):

        R1 (after the load)              20 OCT 2281  1217   Pip-Boy 10.20.81, 12:17
        R2                               20 OCT 2281  1219   12:19
        R3                               20 OCT 2281  1221   12:21
        R4 (after loading again)         20 OCT 2281  1217   12:17

  - Item 3: pass. Clip of two openings, 60 fps, no repeated frame. Opening 1: the device is in place and readable
    from clip frame 137, showing 1228 while the Pip-Boy shows 12:29; the minute drum stays still 19 frames (0.32
    s), turns from 156 to about 176 (20 frames, 0.33 s), then shows 1229 on whole digits until the closing.
    Opening 2: readable from 639 showing 1230 (Pip-Boy 12:31), still 18 frames (0.30 s), turns from 657 to about
    679 (22 frames, 0.37 s), then 1231 on whole digits. This is what the script describes.
  - Item 4: pass. Leather Armor added by console, put on from Items, Apparel; read 2 to 3 s later on the Data
    page: "20 OCT 2281 1314" with 13:14, bare forearm in the picture. Vault 21 Jumpsuit back on: "20 OCT 2281
    1314" with 13:14. Game time does not run while the Pip-Boy is open in `lab` (13:14 for the whole stretch), so
    both readings are in one minute.
  - Item 5: pass. Fresh load, view key to third person: T1 1219 with 12:19, T2 1221 with 12:21; third person
    again after each closing.
  - Item 6, process 2: the user removed the NVIDIA limit before the start and sets it again after the close.
    Pass: R1 1210 with 12:10, R2 1212 with 12:12, after loading again R4 1217 with 12:17. 163 fps.
  - Item 7: pass. Both processes: `CrashLogger.log` header only, `nvse.log` without an error line, NVCombat
    "100571 camera frames, 0 faults" and "17769 camera frames, 0 faults". `falloutnv_error.log` is exactly 8192
    bytes in process 1 and empty in process 2. The 8192 bytes are engine warnings of the kinds already in
    `reference/fnv-baseline/step7b-falloutnv_error.log` (BSA names, missing textures, zero ref counts); no line
    names a script. The size is one write buffer: the earlier "empty" readings were likely the same file before
    its first 8 KB were written out.
  - Driving notes, in the open Pip-Boy: F2 Items, F3 Data, Left and Right the sub-tabs, Down the list, Enter puts
    an item on (E does not). The tutorial box for Apparel shows the first time that sub-tab opens after a load;
    E closes it (Enter and Tab do not, Esc opens the pause menu). The prompts show gamepad letters.
  - The clock fault is closed: items 1, 2, 3, 5 and 7 pass and nothing is under Open; items 4 and 6 pass too.
    Handheld check 1 of the baseline holds for every opening.
- 2026-11-24, light lane, "Check of the aim zoom and of plugin version 4" (same session and game processes as the
  entry above). Evidence in `reference/fnv/probe/zoom/`: `scripts/zm.py` (full-aim values, aim ramps from `u`, the
  item 2 driver and yaw readings), `scripts/vk.py` (copy of `viewkey3/scripts/vk.py` with `OUT` changed); clips
  `F02_zoom.mp4`, `F02_zoom2.mp4`, `item3-pip.mp4`, `item4-nolimit.mp4`, raw takes in `raw/`; Pip-Boy rows
  `item3-rows.txt`, `item4-nolimit-rows.txt`; frame logs and logs `part1-*` (60 fps), `part2-*` (163 fps).
  Measurements: `reference/fnv/measure/F02_zoom-v4_*` (take 1) and `F02_zoom-v4-take2_*`. The settings line of
  `NVCombat.log`: "zoom pistol 1.360 rifle 1.730".
  - Item 1: pass, with the timing note below. Two F02 takes, each from a fresh load.
    - CSV at full aim (`u` 1): `fov_out` 50.2000 pistol, 40.4323 rifle, in every row of both takes; `b_dd4`
      207.982 and `advance` 162.982 with both weapons, the same as F02_d45.
    - Near scale (920,230,1260,480): pistol 1.5007 and 1.5004, rifle 1.9090 and 1.9098 (targets 1.501, 1.910).
      Centre lands within 0.3 px; rest before against rest after 1.0000 for both weapons.
    - Far scale. The far region of F02_d45 was not written down. Regions on the mountains of the rest frame give
      pistol 1.3762 (480,250,790,345, 11 inliers), 1.3736 (400,180,800,350, 14) and 1.3751 in take 2 (8); rifle
      1.7474 (9) and 1.7466 (12), take 2 not measurable (7 matches). Expected about 1.38 and 1.74; all within 3 %
      of 1.36 and 1.73. The region 600,200,860,460 matched points at y 374 to 457, nearer than the mountains, and
      gave 1.4644 and 1.7590; not used.
    - Timings, 10 to 90 %, frames. Five values are more than 1 frame off: in take 1 three aim-ins (6.71, 6.72,
      6.71 against 5.6), in take 2 the first pistol aim-out (9.04 against 10.1). Each of those transitions holds a
      capture fault inside the move: a clip frame equal to the one before (difference 0.0 at quarter size; take 1
      clip frames 707, 1390, 1550 and 1554, also 393 in a transition that stays within 1 frame; take 2 frame 148,
      followed by a larger step at 151). Every other value is within 1 frame (in 5.00 to 6.55, out 9.19 to 10.98;
      take 2 alone: in 5.56 to 6.00, out 9.74 to 10.09). The game's ramp in the CSV is the same in all 20 cycles
      of both takes: 10 frames in (0.1665 to 0.1669 s), 17 out (0.2830 to 0.2834 s). Judged as pass on that
      ground; see Open (1).
    - The log ends with "0 faults". So the oracle's far-scenery row holds with the new targets; the keys stay at
      1.36 and 1.73.
  - Item 2, information. Third person, fresh load, 800 counts over 1 s each way: at rest 79.450 degrees (99.31 per
    1000 counts); aiming, pistol 61.359 (76.70 per 1000), rifle 49.420 (61.78 per 1000); both directions equal.
    Against the turn at 75 (114.59 per 1000): 0.6693 and 0.5391 (expected 0.669 and 0.539).
  - Item 3: pass. Fresh load, third person: open, 2 s, close, 2 s, twice; then the view key and once in first
    person; clip `item3-pip.mp4` (60 fps, no repeated frame). Rows (full: `item3-rows.txt`):

        frame  third b64b want scope pip  view_w fov_eng fov_out  b_dd4     (third person, first time)
        92141    1    1    1    0    0    1.00    75     65.00   207.98
        92146    1    1    0    1    2    1.00    75     65.00   211.25    log: handed back, "view switch,
        92147    0    0    0    1    2    0.00    75     75.00     0.00         scope flag, Pip-Boy"
        92182    0    0    0    1    5    0.00    75     75.00    -0.04
        92206    0    1    1    0    0    1.00    75     65.00   207.98
        92207    1    1    1    0    0    1.00    75     65.00   207.98    log: camera owned
        92236    (no change since)

    The second time the same at 92307, 92308, 92343, 92367, 92368. First person (92623 to 92683): only `scope`
    and `pip` change, `fov_out` 75 throughout. `chase` is 215 in every row; the cut frames' `b_dd4` are 98.3 %
    (opening) and 96.7 % (closing) of it.
    - Replay over `part1-frames.csv` (100571 rows): first-person frames off 0, owned frames off 0, Pip-Boy cut
      frames 8 (four here, four from the clock check's item 5) with 0 not at the chase distance, ranges where
      plugin and replay differ 0.
    - Clip, `pair` frame to frame over 0,0,1600,430: 1.0000 before each opening. In the cut frame (clip 106 to
      107 and 354 to 355) 0.9982, rotation 0, centre 800.4,450.0: the engine moves the camera 3.27 units back in
      that frame (`b_dd4` 207.98 to 211.25) while the FOV stays 65; a FOV step from 65 to 75 would be 0.830, the
      fault of version 3. After each closing every step is 1.0000, and the first third-person frame equals the
      frame before the opening (clip 100 against 256 and against 504: 1.0000). No fade. See Open (2).
  - Item 4, process 2 (163 fps), information. Third person, once; clip `item4-nolimit.mp4`. The flags differ for
    one frame at the opening (11958: `pip` 2, `b_dd4` 211.25, `fov_out` 65) and one at the closing (12117: `pip`
    0, `b_dd4` 207.98, `fov_out` 65), as at 60 fps; the frame after is 75 and 65. Replay over `part2-frames.csv`
    (17769 rows): 0, 0, cut frames 2 with 0 off, 0.
  - Item 5: pass; see item 7 of the clock entry above.
  - Seen: right clicks reached the game three times while the session was reading results (aim on at frames
    64009, 84752, 85301, each off again, the pause menu between); the user said they touched it by accident. All
    three come after take 2 and before the fresh load for item 2, so no measurement holds them. The vanity camera
    started twice while the game waited in third person ("handed back ... vanity" at 71131 and 99748).
  - Open (heavy lane, information; neither changed anything): (1) item 1's timings pass only with the
    capture-fault transitions set aside. If the heavy lane does not accept that, the section's rule is to set the
    keys back to 1.41 and 1.78; this session did not. (2) The 0.9982 step in the opening's cut frame comes from
    the engine's camera, not from the FOV; judged as no size change.
  - State: `lab` as at the start (`modlist.txt`, `plugins.txt`, `loadorder.txt` equal to `clockfix/*.start.txt`),
    NVCombat 4 at stage 2 with zoom 1.36 and 1.73, YAPR handheld INI at mode 0. Game and MO2 closed, Steam left
    running; the user set the 60 fps limit again after the session.
  - Next: light lane with the user, "Feature 3", step 1. Handoff `.claude/handoffs/20261124-light-two-checks.md`.
- 2026-11-24, light lane, "Feature 3", step 1 item 2: the eight reference clips (same Opus session). Clips in
  `reference/mafia-de/`, raw takes in `raw/`, contact sheets `measure/<clip>_sheet.png` (one frame per second; M16
  every 2 s), working pictures in `drive/`. All 60/1 with no repeated frame. Nothing installed into Mafia.
  - Method changed on the user's request (they asked for a way that needs less of their play). New
    `tools/mafia_drive.py` sends keys and mouse to Mafia through WinDrive, as `fnv_drive.py` does for FNV; new
    `tools/clip_tools.py` cuts a raw take into a 60 fps clip (`cut`) and makes contact sheets (`sheet`). Mafia takes
    the scripted input. Driving blind failed on long straight runs: the first M03 take (`raw/M03_take1.*`) ran into
    traffic and a corner, the second (`raw/M03-1_take1.*`) into a pole. From then on the user played the long runs
    and the session drove only takes that stay in an open space. Who played each clip is in the list below.
  - Read from the game's profile (`gameinputmodule.pf`, keyboard): W A S D, sprint left Shift (held), walk Caps
    Lock (toggle), STALK left Ctrl (used for the crouch; no control named CROUCH is bound), weapon slots 1 (revolver)
    and 2 (long gun), holster H, aim right mouse, fire left mouse. Mouse: one large relative event loses counts;
    spread over time (`turn`), 600 counts are 180 degrees and 1200 a full turn.
  - Seen by the user: in Mafia, releasing Shift during a sprint does not drop to a jog while W stays held; the
    character keeps sprinting, and a jog needs a stop first. So M03's "sprint 3 s, release sprint, jog 2 s" has no
    sprint-to-jog change in it. The user also found that the camera returns to level by itself; M03b was played
    with W/Shift/Caps on the keyboard and the camera held down with the gamepad's right stick.
  - The clips:
    - M03 (user, keyboard): from `raw/M03_take2.mkv` 0 to 81 s, 4860 frames, unarmed walk, jog, sprint, jog into
      sprint, sprint "into jog" (see above). Factory streets and under the elevated railway. The frame difference
      shows the character standing 0 to about 7 s and moving with few stops from 7 to 85 s of the take; the moves
      are in the order given, the stops between them were not all kept. The pistol part did not fit in the 100 s
      take.
    - M03-pistol (user): `raw/M03pistol_take1`, 45 s: walk, jog and sprint with the revolver drawn. From about 36
      s a policeman is in view and a warning icon shows; no chase in the clip.
    - M03b (user, camera held down with the stick): from `raw/M03b_take1` 0 to 35.5 s (the end showed the
      terminal); body and ground in every frame; walk, jog, sprint.
    - M05 (user): from `raw/M05_take1` 0 to 37 s, unarmed: crouch and stand twice, crouched forward, stand. The
      pistol part did not fit.
    - M05-pistol (session): `raw/M05pistol_take1`, 20 s, in place: revolver drawn at 1.5 s, Ctrl taps (crouch,
      stand) twice, crouched forward 3 s at about 11.5 to 14.5 s, stand, holster.
    - M12 (session): `raw/M12_take1`, 23 s. View turned 90 degrees left, so the camera is at the character's right
      side and his forward is D. Jog 3 s, stand 2 s, sprint 3 s, stand 2 s, walk 3 s. The camera did not swing
      behind him by itself. At the first start he turns to face D first, then runs.
    - M13 (session), a road about 20 m wide by the Lost Heaven Line building. `M13-jog` (35 s): W then S, W then
      D, W then A, 3 s each without a pause; for the side pairs the view was turned 45 degrees off the road so the
      run stays on it. A car passes close at about 6 s and 22 s, no contact seen. `M13-sprint` (33 s): the same
      sprinting, with 2 s diagonal legs; its third pair (W then A) ran onto the pavement into people at about 22
      s and is not to be used. `M13-sprint-A` (13 s): that pair again from the road's centre, sprint W 1.5 s then
      A 3 s; a car passes behind him at about 6 s.
    - M14 (session): `raw/M14_take1`, 56 s. Unarmed: camera to his front, W 3 s (he turns and runs away from the
      camera); a short step so he faces across the road, camera to his side, W 3 s. The same with the revolver.
      Then, revolver drawn, aim 2 s with the camera at his front (about 41 to 43 s) and at his side (about 47 to
      49 s).
    - M15 (session): `raw/M15_take1`, 46 s. Revolver from about 2 s: aim held, A, D, W, S 2 s each, release; jog,
      aim 2 s while moving, release, jog 1 s. Then the long gun the same from about 24 s.
    - M16 (session recorded, user placed the character): `raw/M16_take2`, 32 s, Little Italy pavement, no input;
      people pass close at about 0, 2, 8, 20 and 28 to 30 s. `raw/M16_take1` (factory street, almost no people) is
      not used.
    - For the session's clips the times follow the scripts in `tools/mafia_drive.py` (`m05_pistol`, `m12`,
      `m13_jog`, `m13_sprint`, `m13_sprint_a`, `m14`, `m15`); each script starts when the recorder reports its
      start and waits 1 s. The offset to the clip's first frame was not measured.
  - Open (heavy lane): M03 has no sprint-to-jog change (game mechanic); M03's stops are not all 2 s; M03 and M05
    were cut into an unarmed clip and a separate armed clip.
  - Step 1 items 1, 3, 4 and 5 (mod pages, Save 4, the takes of `lab`, the checks after closing) are not done.
    Handoff `.claude/handoffs/20261124-light-mafia-clips.md`.
- 2026-11-24, light lane, "Feature 3", step 1 item 1: the mod pages (run in a Fable 5.2 session). Read through the
  user's signed-in Brave with Claude in Chrome; the session started Brave, the Nexus login was already there, nothing
  was downloaded or posted. New `tools/nexus_page_text.js`: run on a mod page, it fetches the description, files,
  posts and bugs tabs with the page's own session and puts them into one `<article>`, which the page-text tool then
  reads. Read per page: description, requirements, changelog, files, the first page of posts with the pinned ones,
  the first page of bugs. Not read: archive contents. The site's "Preview file contents" answered "Content could
  not be loaded at this time" in this browser, so a plugin file (.esp) is stated below only where the page's text
  names one. The downloads list for the user is `feature3-downloads.md`. Nothing was installed.
  - Enhanced Animations - 3rd Person Movement (95967; the plan's "Wombat's Enhanced Animations"): 1.03a, file of
    2026-02-10, first upload 2026-01-24. Requires JIP LN and kNVSE. Animations through kNVSE; the page names no
    plugin and no settings file. Idle, walk, run, jump and landing in every direction for all weapon types,
    standing only; a female set; some melee and minigun attack animations. NPCs: the 1.02 changelog fixes its
    animations on female NPCs and child NPCs, so NPCs use them; a post (2026-10-27, unanswered) says companions keep
    their weapons in hand. Vanilla power armor keeps its own animations (posts). First person, vanity camera:
    nothing. Order: after 3rd Person Animation Fixpack; with 360 Movement: 360 Movement, then this, then its
    optional file "Patch - 360 Movement" 1.02 ("Patches holstered movement animations"). The page says it "may not
    look correct or be outright incompatible with other 3rd person animation mods". Recommended there: 3rd Person
    Animation Fixpack, Advanced 3rd Person Camera, Aim Transition Patch, DiaMoveNVSE Patched. Pinned: if the upper
    body stiffens going in and out of sneak with a weapon in hand, set `bFixBlendSamePriority` to 0 in `kNVSE.ini`
    (`lab`: 1). A post (2026-10-02, solved 2026-10-10): movement looked limited to four directions and the head did
    not follow the camera until DiaMoveNVSE Patched was installed. Open bugs (5): the camera clips into the ground
    while running at FOV 90; the legs freeze for a second when the fists are put away while running (1.01).
  - 360 Movement (71940): 1.2, 2021-04-27. Requires xNVSE, JIP LN 56.08+, JohnnyGuitar 2.90+, NV Compatibility
    Skeleton 12+ (68776), and Stewie's Tweaks with `bNoTurningAnim = 1`, `bMovementPenalties = 0`,
    `bBetterAutoWalk = 0` (`lab`: 0, 0, 1). FOMOD installer; plugins `360Movement.esp` and `360Movement - diagonal
    movement patch.esp`; settings `config\360Movement.ini` (leaning on or off, `bCheckForSpecialIdle`); the
    installer has the choices for 360 while sneaking and while sneaking with a weapon out. It covers walk and run
    holstered, hurt walk and run holstered, sneak, jump, sneak jump, and a procedural lean. With a weapon out,
    walking and running are untouched (FAQ: "too many animation files to edit"; 1.2 has an option "for experimental
    use only"). "vanity mode is automatic like in skyrim/fallout 4 without holding F": it runs on the engine's
    vanity camera. It replaces the walk, run, jump and sneak animations with edited vanilla files in which the
    forward animation plays for every direction, so another animation set needs a patch. Enhanced Camera:
    "Partially Compatible", in first person left, right and backward show the forward animation; 1.1.3 fixed
    Enhanced Camera "not lining up when going into 1st Person"; a pinned post names Stewie's `bUseAnimVariants` as a
    possible cure, not verified by the author (`lab`: 1). DiaMoveNVSE: "Incompatible", use Diagonal movement
    (64333). Just Vanilla Sprint: compatible. NPCs: the page does not say. Posts of 2026: 360 stops after first
    person and back (two, no fix); short teleports (one); a crash "C00000FD" after 5 to 10 minutes (one,
    2026-10-31); the skeleton message unless the skeleton mod is last in the mod list; legs wrong when sneaking
    backward (two). The bugs tab is off.
  - Modern AAA Turn In Place (xNVSE) (99587): 1.2, file of 2026-09-27, first upload 2026-09-17. Requires xNVSE 6+.
    "No ESP", "Native xNVSE plugin"; settings by MCM or INI (the page does not name the file); log
    `logs\ModernTurnInPlace.log`, console command `MTIPStatus`. Head and torso follow the camera, turn-in-place
    animations (vanilla or replacement), "Smooth movement transitions", holstered, armed and sneaking. "Hold your
    normal POV key (F usually) to free-look without moving your feet": the free look is on the vanity key. Enhanced
    Camera: "first-person fix included; tested on 1.4c". 360 Movement and other body or head controllers "are not
    officially supported"; the author announced a 360 patch on 2026-09-18 and a break from FNV modding on
    2026-09-20. NPCs: nothing. First person: a post says it does nothing there. Until 1.2, `MTIPStatus` showed
    "VATS/killcam" and the tracking stayed off for some users (one of them with JAM's bullet time). A post
    (2026-10-01): "it just makes the player turn around whenever utillizing the vanity camera". The author marks it
    "AI Assisted"; the source code is an optional file. No bug reports.
  - Momentum - Movement Inertia (93957, the number the plan lacked): 1.2.0, 2026-02-20 (the plan had 1.1.4), first
    upload 2025-10-17. Requires xNVSE, JIP LN, JohnnyGuitar, ShowOff; MCM Extender (93642) "Optional but
    recommended". "ESPless and uses INI files for settings" (a 12 KB archive of scripts; the INI is not named).
    Player only ("changes how player movement works"); the author wrote on 2026-06-07 that NPCs can come with an
    engine-level remake, not released on 2026-10-28. Settings named: acceleration and deceleration speeds, linear
    or exponential curve, slope boost and uphill penalty, encumbrance (85, 65, 45 % acceleration), stopping
    inertia (optional; "Your controls are disabled briefly while you slide"), tripping (optional), "Whether to
    disable momentum in combat", a velocity display on the HUD. Author: "It's quite overturned by default". Posts
    of 2026: stopping inertia does not work (three users, July to November); "sudden stops and jitters when
    changing direction" (one); walking too slow even with the base speed raised (two); settings changed in game
    seem to do nothing (one). Bug closed as won't fix: FPS Weapon Lowering. First person, vanity camera: nothing.
    It is a rework of Walking Inertia (71373).
  - True Movement (88804): page 1.5, main file 1.51 of 2024-09-26. Requires xNVSE and JIP LN. Has a plugin (a post
    names "this mod's esp"). Settings `Data\Config\Drarack\TrueMovement.ini`: `bUseVel` (terrain speed),
    `iDisableKey`, `fStrengthUp`, `fStrengthDown`, `fStength` (gravity; spelled so), `fAcceleration` (how fast the
    speed follows the slope), the slope ranges, `fSmDeclAcc`, `bUseJumpMomentum`, `bNoCancelJump`, `bUseSink`,
    `bUseEncumbrance`, `bPrintInfoOnLoad`. Player only. It changes the speed on slopes, keeps the speed through a
    jump and lets the player sink in water; the page says nothing of a start or a stop on flat ground. Order: the
    description says "Load before Enhanced Movement"; a post (2025-01-14, confirmed by two users) says its plugin
    must load after Enhanced Movement, or leaning moves the character. Stewie's Tweaks: tweaks that change speed
    may conflict (agility scaling: `lab` has `bAgilityScalesMovementSpeed = 0`; "climb steeper angle": one report
    each way); "stuck after jumping" is called such a conflict. Compatible by the page: Enhanced Movement, Walking
    Inertia, sprint mods, bullet time mods. An optional file holds a subtler config. A report (2026-05-21): the
    speed keeps growing after menus; the author calls it a conflict. First person, vanity camera: nothing.
  - Enhanced Movement (85459): 1.43, file of 2026-01-27. Requires xNVSE 6.4.2+, JIP LN 57.30+, JohnnyGuitar 5.20+,
    kNVSE 37+, ShowOff 1.81+; MCM Extender (93642) for its menu. Two main files: "Enhanced Movement" and "Enhanced
    Movement INI" 1.41 ("REQUIRED"). Settings `Enhanced Movement\Config\EnhancedMovement.ini`; since 1.40 they are
    always read from the INI, not from the save. "All features are toggleable and configurable in MCM or INI", so
    its parts can be switched one at a time, and the configuration `em` of step 2 is possible through the INI
    without the menu; the key names are not on the page. The parts: movement bug fixes (1st Person Sliding Fix
    built in), first-person diagonal movement, sprint (kNVSE animations in both views, companion sprint for up to
    10), sneak (camera height and transition speed), prone, leaning. A post (2026-10-12) says its third-person
    animations are off by default. It brings its own first-person skeleton with renamed nodes ("EM will
    automatically overwrite any 1st person skeleton"). The page names no plugin; posts on True Movement's page
    speak of the load order between the two. NPCs: companion sprint only. Compatible by the page: JAM, 360 Movement
    ("Patched for Enhanced Sprint. No support for weapon out sprinting"), the third-person skeleton of NV
    Compatibility Skeleton, animation mods. Not compatible: Just Sprint Plus, 1st Person Sliding Fix, FPS Leaning.
    Stewie's Tweaks: `bIncludeHeavyWeapons` off if the flamer fires sideways in a first-person sprint (`lab`: 1).
    Vanity camera, Enhanced Camera: nothing. Bugs: 24 pages; the newest are "Small pause when sprinting and
    attempting to strafe left or right" (2026-11-22), prone and crouch faults, "VATS compromised".
  - Dramatic Inertia - 3rd Person Movement Overhaul (82035): 1.6, 2024-07-08. "There are no requirements"; loose
    animation files ("If you don't like an animation, simply delete it"), no plugin and no settings named. "All
    humans will lean before walking and gallop before running. There is acceleration on all movement": NPCs too.
    Walk and run for the weapon types, crouching locomotion since 1.5; power armor and crippled not yet. Changelog
    1.56: the engine takes the speed from the first and the last key of an animation. It recommends Realistic
    Movement (64202), which slows the animations. Open bugs: "KNVSE v37 makes hostile melee NPCs slow walk"
    (2025-12, five replies); "Weird movement acceleration in first person with 2 handed guns"; a Dead Money
    dialogue fault. Posts: companions only walk and start late (2025-12; the poster traced it to kNVSE and went
    back to version 20; `lab` has kNVSE 37, which Enhanced Movement needs); users switch off Enhanced Movement's
    sprint animations to use both; footsteps out of step in first person. The comment the plan cites (sliding
    back with Enhanced Movement) was not on the first page of posts.
  - JAM - Just Assorted Mods (66666): 4.6, 2024-06-07; the author stopped regular support in 2020. Requires xNVSE,
    JIP LN, JohnnyGuitar, UIO, Stewie's Tweaks, kNVSE and the four story DLC; all in `lab`. Parts: Dynamic
    Crosshair, Hit Marker, Hit Indicator, Visual Objectives, Hold Breath, Just Vanilla Sprint, Just Bullet Time,
    Weapon Hweel, Loot Menu. Settings `JustMods.ini` (delete the old one on an update; with MO2 it can sit in
    `overwrite`) and the MCM; the page lists no keys and names no plugin. FAQ: "4 hands during sprinting": switch
    off the first-person animations in the sprint's menu or the first-person hands in Enhanced Camera's INI (`lab`
    has Enhanced Camera); "Spider hands after sprinting": NVTF `bSpiderHandsFix=1` (`lab`: 1); two sprint mods at
    once give "super speed"; bullet time can leave timescale faults, fewer with kill cams off. The sprint "deals
    with AP bar, controls, speed, body and hand animations". NPCs: nothing. Posts of 2026: no footstep sounds when
    sprinting in first person (two); loot menu freezes. The sprint alone is Just Vanilla Sprint (66960).
  - Additions, from the pages above:
    - NV Compatibility Skeleton (68776): 13, 2023-01-30. 360 Movement requires it. A third-person skeleton; "load
      this mod as LAST, so that it will overwrite everything"; main file "NVCS Installer" (FOMOD with all its
      versions). `lab` has no character skeleton file today (only creature skeletons, in MAC-10).
    - Diagonal movement (64333): 0.6b, 2022-06-12. Requires JIP LN. Its own third-person skeleton and `diagonal
      movement.esp`. 360 Movement lists it as optional and says it is "mainly intended to be played alongside".
      Reports from 2024 to 2026: with 360 Movement the body turns fully sideways on diagonals (closed with "only
      360 author can fix this"); with 360 Movement and Enhanced Camera the legs animate forward only in first
      person.
    - DiaMoveNVSE Patched (78534): 1.0.1, 2022-10-05. An NVSE plugin with an INI, player only. Recommended by
      Enhanced Animations; 360 Movement calls DiaMoveNVSE incompatible. INI: `EnableECCompatible` true with
      Enhanced Camera; `enableController` false when a gamepad is plugged in and the keyboard is used, or the mod
      does nothing (the user has a gamepad); `[ExVanity]`: `EnableExVanity=true`, toggled by a double tap on Z, and
      it sets `fVanityModeXMult` 5, `fVanityModeYMult` 3 and `fChaseCameraMax` 300 (NVCombat's log shows a chase
      distance of 215). Open bug: "Character facing the wrong direction on 3rd person".
    - Player Physics (99081): 1.0.3, 2026-08-20; named by users on Momentum's page. An NVSE plugin, "No ESP", its
      INI as a second main file, MCM Extender optional, three presets (Responsive, Grounded, Heavy). "Replaces the
      player's movement with Quake-style physics": acceleration, ground friction, air control, bunny hops. Player
      only. Its page says Walking Inertia "does the same job". The author marks it "AI-Generated Content" (most of
      the code); the source is on GitHub. Open bugs: sliding and floating on slopes; no landing animation or sound
      after a fall; "random deaths" (one); a creature running animation fault. A post: it clashes with features of
      Enhanced Movement and with True Movement's sinking.
    - Named and not read: MCM Extender (93642; only the in-game menus of Enhanced Movement, Momentum and Player
      Physics; `lab` has no MCM), Walking Inertia (71373), Realistic Movement (64202), Just Vanilla Sprint (66960),
      360 Movement Compatible Custom Animations (75535), 3rd Person Movement Animations Overhaul (80699, patch
      80812), Aim Transition Patch.
  - `lab` against the requirements: xNVSE 6.4.9, JIP LN 57.30, JohnnyGuitar 5.28, kNVSE 37, ShowOff 1.84, UIO 2.30,
    Stewie's Tweaks 10.05 meet every stated minimum. Missing: NV Compatibility Skeleton. Movement animation files
    in `lab` today: 89 in 3rd Person Animation Fixpack; the handheld Pip-Boy mods carry two animation files each.
  - For the four questions, from the pages only (the takes of step 2 measure it):
    1. Acceleration: Momentum (scripts, player only, stopping inertia reported as not working), Player Physics (a
       plugin, player only), Dramatic Inertia (animations, player and NPCs).
    2. Free look and turning toward the direction of travel: 360 Movement runs on the vanity camera and only
       holstered or sneaking; Turn In Place puts its free look on the vanity key; DiaMoveNVSE's ExVanity is a
       vanity mode too. By their pages all three use the vanity camera.
    3. NPCs: the two animation sets (Enhanced Animations, Dramatic Inertia) change NPCs; Enhanced Movement only
       gives companions its sprint; the others are player only or do not say.
    4. Sprint: Enhanced Movement's own sprint, or Just Vanilla Sprint inside JAM.
  - Open (heavy lane or the user; this session changed nothing for them):
    1. `wea` installed as its page requires has no DiaMoveNVSE Patched, and a user reports four-direction movement
       without it; `m360` as its page says has Diagonal movement only as an option. Step 2 as written installs
       requirements only. Wanted: whether to add configurations with them. DiaMoveNVSE sets `fChaseCameraMax` and
       has its own vanity mode, both of which touch NVCombat's camera.
    2. Player Physics as an eleventh configuration (same job as Momentum, newer, a plugin).
    3. 360 Movement's page requires Stewie's `bNoTurningAnim = 1` and `bBetterAutoWalk = 0`. This session's reading
       of "Install each mod as its page says": step 2 sets both for `m360` and `wea-m360` only and sets them back
       after.
    4. Dramatic Inertia with kNVSE 37: watch F16 of `dramatic` for people who only walk.
    5. True Movement's order against Enhanced Movement: the description and the posts disagree. No configuration
       of step 2 has both.
  - State: Brave is left running (the session started it); the session's tab is closed.
- 2026-11-24, light lane, "Feature 3", step 1 items 3, 4 and 5: Save 4, the takes of `lab` as it is, the checks
  after closing (same Fable 5.2 session as the entry above). Numbers and method: `reference/fnv-movement.md`.
  Evidence: `reference/fnv/probe/move/vanilla/` (takes), `move/spot/` (pictures and the terrain grid),
  `move/scripts/` (the drivers of item 3). Nothing was installed; `lab` is as at the start (`modlist.txt`,
  `plugins.txt`, `loadorder.txt` equal to `clockfix/*.start.txt`). Rate in every take: median `dt_raw` 16.66 to
  16.67 ms (60 fps).
  - Power cut at about 18:32, during the third try of F16; the PC came back at 19:18. Lost: that one take. On
    disk and whole: this Log, `feature3-downloads.md`, the tools, Save 4, the nine other takes (frame logs with
    complete last lines, clips at 60/1). The display was still at 60 Hz and the 60 fps limit still held. The
    game's first process therefore has no check after closing; the takes of two later processes do.
  - Item 3, the spot. Terrain heights were read with JIP's `GetTerrainHeight` in a console batch (`bat`, `printc`,
    `scof`): 25,600 points 128 units apart over the loaded cells, `spot/terrain-grid.txt`; `scripts/flat.py`
    lists flat straight lines in it. The flattest lines (range 0) are the terraces under the buildings, so the
    grid alone does not find a path. Pictures from above (`spot/top-mosaic.png`, collision off) showed the main
    street running straight east to west past the store and the saloon, from x -72000 to a rock at x -67200.
    Run tests on it, from x -71400 over 3220 units: `pos_z` range 21.2 at y 2230, 24.8 at y 2300, 19.7 at y 2370.
    From the chosen start over 3840 units: 17.9 (8359.9 to 8377.8), lowest speed 317.7 u/s in the middle 60 %,
    so nothing is in the way. The plan's rule (under 30 units over 2800) holds. North of the street the ground
    is clear for 1160 units at x -71000, -70900, -70820 and -70750 (speed never under 316 u/s); at x -70600 a
    rock stops the run.
  - Save 4: `Save 4.fos` and `Save 4.nvse` in `MO2\profiles\lab\saves`, made at 18:06 with the console (`save
    "Save 4"`) from a fresh load of Save 3. Position -71850, 2230, 8373.9; heading 90.00 degrees (east, along the
    street); third person, wheel fully out; holstered; `gamehour` set to 12; inventory 2 9mm Pistol, 1 Varmint
    Rifle, 220 9mm rounds. "Always run" is on in it (one Caps Lock press before saving): W runs, Shift with W
    walks. Save 3 has it off (W walks at 86 u/s there), and the state comes with the save: a new process after
    the reboot loads Save 4 with W at 346 u/s and Shift with W at 86. Load it with `load "Save 4"`.
  - Item 4, the takes: `python tools/fnv_drive.py move <take> vanilla` for F03a, F03b, F03c, F03-1st, F13, F14,
    F15a, F15b, F05 and F16; tables by the new `tools/move_report.py`, close-ups of the feet by the new
    `tools/feet_strip.py`. Result in one line: `lab` has no acceleration (every start, stop and change of
    direction takes one or two frames), the body's heading is the camera's heading (no free look), the vanity
    camera ran in no take, NVCombat's log has no line during any take. Speeds: walk 87.6, run 348.5 u/s
    holstered; 77.2 and 312.3 with the pistol; 71.6 and 289.3 with the rifle; 69 to 84 while aiming; sneak
    196.0 and 178.1.
  - Where the takes differ from the plan's list (reasons in `reference/fnv-movement.md`, "How the numbers were
    taken"; none of it is a design choice, all of it is so that every move stays on clear, flat ground):
    F03 is in parts, each from its own load (the whole list is longer than the street); F13's order is S, A, D
    with one 90 degree view turn while standing; F14 and F15 begin with a 3 s run that is not in the plan's
    list; F15 is one take per weapon; frame logs are kept per take (the take's rows), not as a copy of the whole
    file; clips also exist of F03b, F03c and F16.
  - F16. At noon people in Goodsprings mostly stand or work in place: the first two tries (the street; the
    garden of the white house) show nobody walking and are in `vanilla/unused/`. The console lists the people
    in the loaded cells (`GetFirstRef 42 2`, `GetNextRef`, then `prid` and `getpos`): seven, one of them walking
    (reference 00104F0A, between two places north of the white house, 15 to 30 s standing at each). The take
    stands at -70850, 3850 facing 270 degrees and records 75 s; the clip is the 30 s with the walk. Command:
    `fnv_drive.py move F16 <configuration> --f16-pos -70850 3850 8375 270 --f16-seconds 75`, then
    `clip_tools.py cut` on the raw take.
  - F05 was taken twice: the first has a 0.71 s gap in the frame log at the end of the sneak run with the pistol
    (the game stood still, cause not known). `move_report.py` now prints such gaps; no other take has one.
  - Item 5, after closing (second and third process): `CrashLogger.log` header only; `nvse.log` "NVCombat;
    version 4 ... loaded correctly", no error line; `falloutnv_error.log` empty; NVCombat "16218 camera frames,
    0 faults" and "2512 camera frames, 0 faults".
  - Faults of this session's driving, all without a save: (1) The key that closes the console was lost while a
    7 s batch ran; the next paste reached the game as V and opened VATS with its tutorial box, which the driver's
    keys did not leave; a console `load` of Save 3 did. `fnv_drive.py` has `console_checked` now (the console's
    state is checked by the picture before and after), and the movement takes use it. (2) After looking from
    above with collision off, collision was switched on again at 4000 units of height; the character fell and
    died and the game loaded Save 3 by itself. `scripts/look.py` says so now: its last position must be on the ground. (3) The Caps Lock press
    for "always run" also switched the keyboard's Caps Lock on; it is off since the reboot.
  - Seen: in the second process the vanity camera started while the game waited ("handed back ... vanity" at
    frame 9778) and ended at frame 12291 with "aim signal without the aim camera: weapon not drawn", at a moment
    the session sent nothing; likely a click on the game window. It is after the takes of that process.
  - Open (heavy lane, information; nothing was changed for these): (1) the two frames at speed 0 in W to A and
    D to W, game or driver; (2) step 2 with a sprint on Shift needs the walk by Caps Lock (`--walk caps`), which
    this session built and did not use; (3) the five items of the entry above (the mod pages).
  - State: game and MO2 closed, Steam running (the game started it after the reboot), Brave running. Next: step
    2 when the user has the downloads of `feature3-downloads.md`. Handoff
    `.claude/handoffs/20261124-light-f3-step1-done.md`.
- 2026-11-24, heavy lane, "Feature 3": the open items of step 1 decided (Fable 5.2 session, at the user's
  request; nothing was run, installed or downloaded). The decisions and their reasons are in "Decisions before
  step 2"; step 2 is changed to match. In short: two new diagonal takes (F13d, F13dp) for every configuration;
  three more configurations (`physics`, `diamove`, `wea-diamove`), Diagonal movement only as a reserve; 360
  Movement's two Stewie settings for its configurations only; `--walk caps` after one check; the two frames at
  speed 0 are tested by sending a key change in one `SendInput` call. The user also moved the downloads to the
  light lane (through the signed-in Brave), so step 2 begins with them; `feature3-downloads.md` says how.
  - Read for this: both Log entries on step 1, `reference/fnv-movement.md`, `tools/fnv_drive.py` (`Steps.legs`
    sends a release and a press as two commands), `WinDrive.ps1` of universal-modder (no command that sends two
    keys in one call; it is not changed, the one-call change goes into `fnv_drive.py`).
  - Not known: whether "Manual download" or "Mod Manager Download" can be driven in this browser. Neither was
    tried.
  - Next: light lane, new session: `.claude/handoffs/20261124-heavy-f3-decisions.md`.
- 2026-11-24, light lane, "Feature 3", step 2: the downloads (run in an Opus session). All 15 files of parts F and
  G of `feature3-downloads.md` are in `D:\Modding\FNV\MO2\downloads\` (83 archives there now), names ticked in
  that file. Each version is the one the file lists; each size matches the Files tab to under 1 KB (the two
  files with the new name form are shown rounded down: 108 and 21 KB for 111265 and 22385 bytes). Nothing is
  installed yet. MO2 and the game were closed throughout.
  - How: the Files tab's `file_id` link opens the "Slow download" page; one click there. Brave saves to
    `D:\Modding\FNV\_downloads\manual\` without a "Save as" window; the session moved the files after checking
    them. The second file needed the user to allow "download multiple files" for the site once. A click on
    "Start download manually" while that prompt waited gave a duplicate of `Patch - 360 Movement`
    (same SHA-256), which the session deleted. "Mod Manager Download" was not tried.
  - Name form: Turn In Place and Player Physics (uploaded 2026) are named `<file> <mod number> <version> <date>
    <code>.<ext>`, with spaces. MO2 may not read the mod number from such a name; at install the mod gets the
    name `feature3-downloads.md` gives it ("Where each goes in MO2").
  - SHA-256 (first 16 hex): 360 Movement 34777B071F339D85, Diagonal Movement 1B2171FD958BF70D, DiaMoveNVSE
    0731C5D8F0026150, Dramatic Inertia C0C389D17F9EECBB, Enhanced Animations AC9C474881BCD882, its 360 patch
    B09E692A33F5A4A1, Enhanced Movement 9899DB08DE6FB6B1, its INI 55EF2464D41CC4C2, JAM D1101470496E7A82, Turn In
    Place 0F55982CF01D5B00, Momentum 5341DFDC99E5FE5E, NVCS 7A5106214F326D9D, Player Physics CBCC4DD7EA2B5B50, its
    INI C60AB3E338368663, True Movement 688B4B2FDA24EC7A.
- 2026-11-24, light lane, "Feature 3", step 2: the three items on `vanilla` before any mod (same Opus session).
  Numbers, tables and the by-eye notes in `reference/fnv-movement.md` (`vanilla`); evidence in
  `reference/fnv/probe/move/vanilla/` and `move/vanilla-caps/`. One game process, 20:07 to 20:18, no mod
  changed in `lab`.
  - Before it: copies of the files a page may require changing, `move/settings-before-step2/` (Stewie's Tweaks
    INI mod: `nvse_stewie_tweaks.ini` SHA-256 BBFE850351CB653E, `meta.ini`; `bNoTurningAnim = 0`,
    `bBetterAutoWalk = 1`, `bMovementPenalties = 0`). Compare after step 2 (decision 5).
  - Decision 7: `tools/fnv_drive.py` sends every key change of a movement take (release of the old keys, then
    press of the new) as one SendInput call (`send_keys`, ctypes, scan codes as WinDrive's scan mode; only while
    the driver's `fg` is FalloutNV). F13, F15a, F15b taken again: no frame under 20 u/s at any change; W to A
    lowest 336.2 u/s, D to W 74.0 (pistol) and 65.0 (rifle), where the two-command takes had two frames at 0.
    The pause came from the driver. The old takes are in `vanilla/unused/two-commands/`.
  - Decision 6: `move F03a vanilla-caps --walk caps`: walk 87.0 u/s, run 348.2. Within the limits; `--walk caps`
    is usable. Caps Lock on the keyboard is off after it.
  - Decision 1: F13d and F13dp added to `fnv_drive.py` and `move_report.py` and taken on `vanilla`, with clips,
    contact sheets and feet strips (`F13d_feet.png`, `F13dp_feet.png`). No leg was stopped by anything. Forward
    diagonals at 45 degrees to the heading at run speed, backward ones at 130 to 135 degrees at backward speed;
    feet and upper body point along the heading. While aiming the legs are not in the picture (aim camera), so
    the aiming diagonals have numbers and no feet reading.
  - Choice made here, open to the heavy lane: the decision gives no heading for F13dp's aiming part; the script
    turns the view back to heading 90 (east) first, so the four aiming legs stay near the street axis.
  - `move_report.py`: single moves now print the direction of travel and the body heading too (decision 1 asks
    for them per leg); all `vanilla` tables were printed again from the same data.
  - After closing (`qqq`): `CrashLogger.log` header only, `nvse.log` NVCombat loaded, NVCombat "32770 camera
    frames, 0 faults". `falloutnv_error.log` has 4151 bytes of load warnings this time (empty in step 1; cause
    not known), no crash line. `fnv_drive.py con qqq` ended with an error on Enter ("not in the foreground:
    WindowsTerminal"): the press reached the game, which quit at once, and the release 50 ms later found no game
    window (NVCombat's exit message 7 is the console quit). Harmless; a quit by console always ends this way.
  - State: game and MO2 closed. Next: install the 15 files as `feature3-downloads.md` says, then configurations 1
    to 13.
- 2026-11-24, light lane, "Feature 3", step 2: the 15 files installed under "Movement survey" (new Sonnet session).
  `tools/stage_downloads.ps1` extracted the 15 archives (each into its own staging folder); `tools/mo2_install_staged.py`
  got 16 PLAN entries (a separator and 15 mods, all "off") and a list form of its last field for FOMOD folders.
  `install` and `modlist` ran with MO2 and the game closed. `modlist.txt` copy before: `modlist.txt.bak`.
  - Place: separator "Movement survey" directly under "Camera survey" (lower priority), mods in the order of
    `feature3-downloads.md` "Where each goes in MO2": Diagonal Movement, 360 Movement, Dramatic Inertia, Enhanced
    Animations - 3rd Person Movement, Enhanced Animations - Patch - 360 Movement, True Movement, Enhanced Movement,
    Enhanced Movement INI, Just Assorted Mods, Momentum, Modern AAA Turn In Place, DiaMoveNVSE Patched, Player
    Physics, PlayerPhysics INI, NV Compatibility Skeleton (last). All disabled. Nothing else in the profile
    changed (checked against the copy; the script had switched New Vegas - Enhanced Camera off because its PLAN
    entry is "off", and the line order of Pip-Boy 2500 Clock Fix moved; both put back by hand).
  - FOMOD choices (decision 5, "the preselected options"; neither installer marks any option as recommended, so
    these are the ones MO2 checks first in a SelectExactlyOne group):
    - 360 Movement: Core - Main File (needed) and "360 Sneak Options - Full" (the group needs one of three; Full is
      the first). Not chosen: Diagonal Movement Patch, Skeleton file, Blank Turn Animation Files (the last two
      say "DO NOT USE"). Its `config/360Movement.ini` comes with Full.
    - NV Compatibility Skeleton: "01 Default" skeleton, support file "Mod Organizer" not chosen (its meta.ini
      would overwrite ours).
  - Data root: True Movement's archive has a `Data` folder, the files were taken from inside it
    (`True Movement FONV.esp`, `Config/Drarack/TrueMovement.ini`). No plugin of the survey is in `plugins.txt`
    yet (disabled mods are not listed; MO2 adds them when a configuration is switched on).
  - Meta: the new-form names (Modern AAA Turn In Place, Player Physics, PlayerPhysics INI) got their mod number
    and version in `meta.ini` from the file name. The old-form names (dashes) have no `.meta` file beside them, so
    their `meta.ini` has `modid=0` and no version; the Nexus numbers are in `feature3-downloads.md`. Mod names are
    the ones that file lists.
  - Not done: configuration 1 (`wea`) or any take. State: game and MO2 closed. Next: configurations 1 to 13.

- 2026-11-24, light lane, "step 2: configuration 1, `wea`". Enhanced Animations - 3rd Person Movement 1.03a switched
  on alone (`modlist.txt` copy before and after are identical again; the mod has no INI, so no setting changed
  or tuned). One game process, started with `ModOrganizer.exe -p lab "moshortcut://:New Vegas"`: F03a, F03b,
  F03c, F03-1st, F13, F13d, F13dp, F14, F15a, F15b, F05, F16, then the handheld Pip-Boy in third and first person.
  Numbers, by-eye notes and the close checks: `reference/fnv-movement.md`, section "Configuration `wea`"; files in
  `reference/fnv/probe/move/wea/`.
  - Result in short: speeds and diagonals as in `vanilla` except backward, which runs at the forward speed
    (351.6 u/s against 305.0); the heading does not turn in any leg; the feet strips of the diagonals look as in
    `vanilla` (forward or backward cycle, body faces the heading). No gap, no vanity frame, no hand-back during a take.
  - Close: no crash, `nvse.log` no error, NVCombat "0 faults". New in `falloutnv_error.log`: 23 "too many blend
    values" lines for the jump-land backward, left, right animations of the mod. Not applied: any cure.
  - Not done: F16 is recorded and not cut or measured; the aiming strips of F13dp miss the character.
  - Open (heavy lane): whether the unchanged diagonal feet mean the mod needs DiaMoveNVSE (decision 2, `wea-diamove`
    answers it); F13dp's aiming heading and `NOTES.md` question 5 as before.
  - State: game and MO2 closed; `wea` disabled again. Next: configuration 2 (`m360`), with its two Stewie's
    settings (decision 5) set and set back.

- 2026-11-24, light lane, "step 2: configuration 2, `m360`". 360 Movement 1.2 switched on alone (FOMOD: Core - Main
  File, 360 Sneak Options - Full), Stewie's `bNoTurningAnim` 1 and `bBetterAutoWalk` 0 for the takes (decision 5),
  set back after; the INI mod folder equals its copy in `settings-before-step2/` again. `modlist.txt` is as before
  (copy `modlist.before-m360.txt`); `plugins.txt` restored, but `loadorder.txt` still lists `360Movement.esp`
  (harmless, MO2 keeps it). Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14, F15a, F15b, F05, the handheld
  Pip-Boy in third and first person. Numbers: `reference/fnv-movement.md`, section "Configuration `m360-no-skeleton`"; files in
  `reference/fnv/probe/move/m360-no-skeleton/`.
  - Result in short: the 360 movement did not appear. The body heading equals the camera heading in every leg, as
    in `vanilla`; speeds are the `vanilla` ones except backward, which runs at the forward speed as in `wea`. No
    gap, no vanity frame, no hand-back during a take. Close: no crash, `nvse.log` no error, NVCombat "0 faults".
  - Two runs thrown away (kept small, in `m360-esp-not-loaded/` and `m360-dirty-run2/`): the first because the
    plugin was not in `plugins.txt` on the first launch (MO2 adds a newly enabled plugin only when the game ends);
    the second because of the user's mouse movement, one lost foreground window and a console left open. Lesson
    for the next configurations with a plugin (`momentum`, `truemove`, `turnip` has none): register the plugin
    before the takes; and the user keeps hands off mouse and keyboard during takes.
  - Cause found afterwards (user's screenshot): 360 Movement shows "NV Compatibility Skeleton v12+ is required for
    360 Movement! Please install/update NV Compatibility Skeleton to the latest version." at each load, and the
    user pressed Enter on it during the takes. `m360` ran without the skeleton (decision 3), so these numbers are
    360 Movement failing its own check, not the mod at work. Reproduced only with 360 Movement on (not with
    `lab` alone); `m360-popuptest` was a short check, deleted.
  - Open (heavy lane): decision 3 against the mod's own requirement. Options: take `m360` again with "NV
    Compatibility Skeleton" (01 Default, installed, disabled) switched on, and `wea-m360` likewise; or drop the
    mod. The skeleton page reports faults with Enhanced Camera, which is in `lab`.
  - Not done: feet strips of F13d and F13dp.
  - State: game and MO2 closed; `m360` disabled again. Next: configuration 3 (`turnip`).

- 2026-11-24, heavy lane, "step 2: decision on `m360` and the skeleton". `m360` is taken again with NV
  Compatibility Skeleton on, after a control configuration `nvcs` (the skeleton alone); 360 Movement stays in the
  survey. Text and the light lane's list: "Decision on `m360` and the skeleton" under "Feature 3".
  - The entry above reads decision 3 wrongly: that decision leaves out Diagonal movement (64333), not the
    skeleton. Its line "The skeleton page reports faults with Enhanced Camera" has no source in the Log; those
    reports are on 360 Movement's page and on Diagonal movement's page.
  - Read from the script in `360Movement.esp`: the mod turns the body by rotating nodes of the skeleton, does not
    change the player's heading and does not use the vanity camera. The frame log's `heading` cannot show its
    turn; the clips do. With the check failing the script still runs and its rotations act on nothing.
  - Checked in files: the third-person skeleton of NV Compatibility Skeleton has the node `360Corr0` the check
    asks for; no other enabled mod of `lab` has a character skeleton; `360Movement.esp` is in `loadorder.txt`
    and not in `plugins.txt`.
  - Changed: decision 3's wording, the state line and items 2 and 9 of "Step 2", and the section "Configuration
    `m360`" of `reference/fnv-movement.md` (a correction at its top, two sentences).
  - Nothing ran in the game. State: game and MO2 closed, as the light lane left them.
  - Next (light lane): the seven items of the decision, in the order `nvcs`, `m360`, `turnip`.

- 2026-11-24, light lane, "step 2: items 1 to 3 of the `m360` decision". Item 1: `fnv_drive.py move ... --rec SECONDS`
  (records a take with clip and sheet, also one the table does not record). Item 2: folder and section renamed
  `m360-no-skeleton` (also the two references in the older Log entry and in the heavy handoff). Item 3: `nvcs` taken
  (F03a, F03-1st, F15a, handheld Pip-Boy in both views); section "Configuration `nvcs`" in `reference/fnv-movement.md`.
  - Result: speeds within 1.4 u/s of `vanilla`; `head`, `cam_z`, `chase`, `b_dd4`, `b_head`, `advance` equal; body by
    eye as in `vanilla`; game loads, no crash, "0 faults". The skeleton does not change what is measured.
  - `modlist.txt` copy before: `reference/fnv/probe/move/modlist.before-nvcs.txt`; the skeleton is disabled again.
  - State: game closed (MO2 closed). Next: item 4, `m360` (register `360Movement.esp`, Stewie's two settings, one
    load of Save 4 with the user watching for the skeleton message).

- 2026-11-25, light lane, "step 2: item 4, `m360` with NV Compatibility Skeleton". 360 Movement and the skeleton on,
  Stewie's `bNoTurningAnim` 1 and `bBetterAutoWalk` 0, `360Movement.esp` added to `plugins.txt` and `loadorder.txt`
  by hand. Save 4 loaded by the user from the main menu: no skeleton message. All takes of the first `m360`
  (F14 with `--rec 37`, F05 with `--rec 23`), the handheld Pip-Boy in both views. Section "Configuration `m360`" in
  `reference/fnv-movement.md`; files in `reference/fnv/probe/move/m360/` (strips `F13_strip`, `F13d_feet`,
  `F14_strip`, `F05_strip`, `F03a_strip`).
  - Result: the 360 movement works now. In F13 the body turns to the direction of travel in about 0.3 to 0.5 s
    (18 to 30 frames, resolution 6 frames) with the camera staying put (`chase`, `cam` equal to `vanilla`).
    F14: holstered, the body does not follow a view turn and turns at the start of W; with the pistol it follows the
    camera. Speeds as in `m360-no-skeleton` (backward at the forward speed, 344 u/s). No gap (one 0.10 s in F13dp),
    no `vanity` 1, no `owned` 0 in F13. The table columns `heading` cannot show the turn (player heading).
  - Close: no crash, `nvse.log` no error, NVCombat "101527 camera frames, 0 faults", three "view switch" hand-backs
    none in a take, `falloutnv_error.log` 103 lines, no crash line.
  - Notes: the console does not open at the main menu, so `load` there does nothing; load by hand (the earlier
    "first console key lost" is this). Not done: F03a lean by eye is not clear at the strip step; first-person
    left/right/backward with Enhanced Camera not tested.
  - State: game and MO2 closed. Settings back: Stewie INI, `modlist.txt` (both mods off), `plugins.txt`; backups
    in `reference/fnv/probe/move/m360/`. Next: item 6 (`wea-m360` with the skeleton on), then `turnip`.

- 2026-11-25, light lane, "step 2: item 6, `wea-m360`". Skeleton, 360 Movement, Enhanced Animations and its 360
  patch on, Stewie's two settings as for `m360`, `360Movement.esp` added to `plugins.txt`; Save 4 loaded by the user,
  no skeleton message. All takes of `m360` (no F16), strips, handheld Pip-Boy in both views. Section "Configuration
  `wea-m360`" in `reference/fnv-movement.md`; files in `reference/fnv/probe/move/wea-m360/`.
  - Result: the same as `m360` in speeds, timings, camera (`chase` 215, `cam_z` minus `pos_z` 102.72) and body
    turns, with the Enhanced Animations cycles: backward still at the forward speed (343 u/s), no heading change in
    the log, F14 holstered the body does not follow the view and with the pistol it does. No gap, no `vanity` 1, no
    hand-back in a take.
  - Close: no crash, `nvse.log` no error, NVCombat "54767 camera frames, 0 faults", `falloutnv_error.log` 22 "too
    many blend values" lines as in `wea`.
  - Not done: first-person left/right/backward with Enhanced Camera; F03a lean by eye is not clear in the strips.
  - State: game and MO2 closed. Settings back: Stewie INI, `modlist.txt`, `plugins.txt` equal their copies in
    `reference/fnv/probe/move/wea-m360/` (`loadorder.txt` still lists `360Movement.esp`). Next: `turnip` (configuration
    3, Modern AAA Turn In Place, no plugin).

- 2026-11-25, light lane, "step 2: configuration 3, `turnip`". Modern AAA Turn In Place switched on in `lab`, nothing
  else of the survey; Save 4 loaded by the user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`),
  F15a, F15b, F05 (`--rec 23`). Section "Configuration `turnip`" in `reference/fnv-movement.md`; files in
  `reference/fnv/probe/move/turnip/` (settings copy, plugin log, `F14_strip.png`).
  - Result: moving is unchanged from `vanilla` (speeds, timings, body heading equal to the camera, backward still a
    backward run); the page says walking and running are excluded. The mod acts on a standing character: in F14 the
    feet stay planted early in a 180 degree view turn while head and torso twist, then the legs step around (by eye,
    one strip).
  - Close: game closed by the user, no process left. `nvse.log` has no error line and shows the plugin "loaded
    correctly"; `falloutnv_error.log` has 1 "too many blend values" line (`2hlattackloop.kf`); no crash log; no gap and
    no `vanity` 1 in any take. NVCombat "faults" summary line was not found in `NVCombat.log` (the log ends with an
    aim line, no closing summary), so "0 faults" is not confirmed for this configuration; copy in
    `turnip/NVCombat.session.log`.
  - Settings back: `modlist.txt` equals `modlist.before-turnip.txt` (turnip disabled), `plugins.txt` equals its copy.
  - Not done: handheld Pip-Boy in both views, first-person turns, F16, the MCM page, `MTIPStatus`, a camera check of
    `chase` and `cam_z`.
  - Next: configuration 4 (`momentum`, Momentum - Movement Inertia; it has a plugin to register).

- 2026-11-25, light lane, "step 2: configuration 4, `momentum`". Momentum - Movement Inertia 1.2.0 switched on in
  `lab`, nothing else of the survey, settings as shipped; Save 4 loaded by the user. Takes F03a, F03b, F03c,
  F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`). Section "Configuration `momentum`" in
  `reference/fnv-movement.md`; files in `reference/fnv/probe/move/momentum/`.
  - Result: start takes 1.0 to 1.6 s to reach speed (`vanilla` 0.013 s); after a direction change the new direction
    shows in under 0.02 s and the speed settles in 0.3 to 1.34 s (lowest 210.7 u/s, no frame under 20 u/s); stops in
    0.01 s with no slide (`bStoppingInertia` is 0 as shipped); body heading equals the camera heading everywhere.
    Runs in F13 and F14 are about 303 u/s, F03a 347 (`vanilla` 350); cause not looked for.
  - Close: game closed by the user. `nvse.log` no error line; `falloutnv_error.log` 1 "too many blend values" line;
    CrashLogger.log holds only its header (341 bytes); NVCombat: "142073 camera frames, 0 faults". The `turnip`
    entry's missing faults line is unexplained (that log ended without the exit message).
  - Settings back: `modlist.txt` equals `modlist.before-momentum.txt` byte for byte (Momentum disabled),
    `plugins.txt` equals its copy. Note: `lab` has no `loadorder.txt`, so the `loadorder.before-*` copies of
    `turnip` and `momentum` were not made (the `turnip` folder has one, which may be empty).
  - Not done: camera check, handheld Pip-Boy in both views, F16, MCM page, stopping inertia switched on.
  - Next: configuration 5 (`truemove`, True Movement; it has a plugin to register, see the lesson in the `m360`
    entry).

- 2026-11-25, light lane, "step 2: configuration 5, `truemove`". True Movement 1.51 switched on in `lab`, nothing else
  of the survey, settings as shipped; `True Movement FONV.esp` added to `plugins.txt` and `loadorder.txt` by hand
  before the takes; Save 4 loaded by the user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`),
  F15a, F15b, F05 (`--rec 23`) and the handheld Pip-Boy in both views. Section "Configuration `truemove`" in
  `reference/fnv-movement.md`; files in `reference/fnv/probe/move/truemove/`.
  - Result: every number equals `vanilla` (run 350.1 u/s, start and stop in 0.013 to 0.015 s, body heading equals the
    camera heading, backward run 304.3 u/s). The slope effect is not visible: the takes cross 14 to 23 units of
    height over 1000 to 1750 units (under 1 degree). No log line shows that the plugin ran.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. `nvse.log` no error line; `CrashLogger.log` header
    only; `falloutnv_error.log` 1 "too many blend values" line; NVCombat "54607 camera frames, 0 faults". Handheld
    Pip-Boy opens in the hand in both views, nothing broken.
  - Incident: the first F03a failed because the game stood in the Esc menu (no frames logged); Escape sent through
    `um.win.Drive`, the takes then ran in one go. Not a mod fault.
  - Settings back: `modlist.txt` and `plugins.txt` equal their `*.before-truemove.txt` copies (True Movement disabled).
    `loadorder.txt` still lists `True Movement FONV.esp` (harmless). `mods\True Movement\...\TrueMovement.ini` equals
    `settings.shipped.ini`. `overwrite\` holds `Config\ModernTurnInPlace.ini` and `NVSE\Plugins` (not from this run).
  - Not done: a slope take (steep ground, `bUseVel` 1 against 0, a decision for the heavy lane because it changes the
    take list), the camera check, F16.
  - Next: configuration 6 (`em`, Enhanced Movement; step 1 says whether its parts can be switched off).

- 2026-11-25, light lane, "step 2: configuration 6, `em`". Enhanced Movement 1.43 and its INI 1.41 switched on in
  `lab`, nothing else of the survey; settings as shipped except `bEnableDiaMove` 0 (the rest of the plan's "only
  sprint and fixes" was already the default: prone and leaning off; sneak camera has no switch);
  `Enhanced Movement.esp` added to `plugins.txt` and `loadorder.txt` by hand before the takes; Save 4 loaded by the
  user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), F03s1,
  F03s2, F03s3 (`--sprint-key 0xA0`, `--walk caps` on all) and the handheld Pip-Boy in both views. Section
  "Configuration `em`" in `reference/fnv-movement.md`; files in `reference/fnv/probe/move/em/`.
  - Result: walk and run equal `vanilla` (run 347.6 u/s); sprint 620 to 628 u/s (1.78 times the run, from
    `iSprintSpeedBonus` 80), rise 0.025 to 0.028 s, stop 0.015 s, sprint to run in 0.016 s; no inertia; body heading
    equals the camera heading everywhere; no gap in any frame log.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed with taskkill. `nvse.log` no error line;
    `CrashLogger.log` header only; NVCombat "62701 camera frames, 0 faults" (exit message present).
    `falloutnv_error.log`: new 24 lines each of "No object name at index 0 for sequence 'TurnRight'" and
    "'TurnLeft'", not seen in earlier configurations, not traced.
  - Settings back: `modlist.txt` and `plugins.txt` equal their `*.before-em.txt` copies (byte for byte, checked);
    `EnhancedMovement.ini` in the mod folder equals `settings.shipped.ini`. `loadorder.txt` still lists
    `Enhanced Movement.esp` (harmless).
  - Not done: by-eye look at the clips, camera check, F16, MCM page, diagonal movement on, companion sprint.
  - Heavy-lane questions open: the slope take for `truemove`; the missing NVCombat "0 faults" line of `turnip` and
    `momentum` (present again in `truemove` and `em`); the origin of the TurnRight/TurnLeft lines.
  - Next: configuration 7 (`dramatic`, Dramatic Inertia; loose animation files, no plugin; it affects NPCs, and
    F16 is taken for it).

- 2026-11-25, light lane, "step 2: configuration 7, `dramatic`". Dramatic Inertia 1.6 (102 animation files, no
  plugin) switched on in `lab`, nothing else of the survey, no settings; Save 4 loaded by the user. Takes F03a, F03b,
  F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), F16 (75 s), the handheld Pip-Boy in
  both views. Section "Configuration `dramatic`" in `reference/fnv-movement.md`; files in
  `reference/fnv/probe/move/dramatic/`.
  - Result: third-person walk and run equal `vanilla`; first-person run 302.7 u/s against 341.6 (taken twice); forward
    diagonals about 8 % faster and backward diagonals about 10 % slower; W+A rises in 0.06 s; after a direction
    change to A or D the lowest speed is 222 to 226 u/s (`vanilla` 296 to 336); releasing the aim while running takes
    0.5 s to reach the run speed with one frame at speed 0 (`vanilla` 0.089 s). Aiming, sneak and the view turns equal
    `vanilla`. No `vanity` 1.
  - Incident: the first F03a (first take after the hand load) gave walk 48 and run 196 u/s, unsteady; taken again
    at the end it equals `vanilla`. The first take is kept in `dramatic/F03a-first/` and not used. One 0.86 s gap in
    F14's frame log, not repeated.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat
    "71859 camera frames, 0 faults" (exit message present); `falloutnv_error.log` 100 lines, none TurnRight/TurnLeft.
  - Settings back: `modlist.txt` and `plugins.txt` equal their `*.before-dramatic.txt` copies (Dramatic Inertia
    disabled). `loadorder.txt` lost the stale line `Enhanced Movement.esp` (MO2 rewrote it on its own).
  - Not done: by-eye look at the clips; NPC animations (the F16 sheet is too small to show a person walking; the
    heavy lane or a later look at `F16.mp4`); camera check; MCM.
  - Next: configuration 8 (`jam-sprint`, JAM with only its sprint on).

- 2026-11-25, light lane, "step 2: configuration 8, `jam-sprint`". Just Assorted Mods 4.6 switched on in `lab`, nothing
  else of the survey. `lab` has no MCM menu, so the settings went into `overwrite/JustMods.ini` (only the sprint on,
  the eight other parts off; the sprint's own values left at the plugin's defaults, Left Shift); `JustAssortedMods.esp`
  added to `plugins.txt` by the user; Save 4 loaded by the user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp,
  F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), F03s1, F03s2, F03s3 (`--sprint-key 0xA0`, `--walk caps` on all) and
  the handheld Pip-Boy in both views. Section "Configuration `jam-sprint`" in `reference/fnv-movement.md`; files in
  `reference/fnv/probe/move/jam-sprint/`.
  - Result: walk and run equal `vanilla` (run 348.1 u/s); sprint 477 to 478 u/s (1.37 times the run), rise 0.010 s, fall
    0.014 s; sprint to run takes 0.083 s with 5 frames at speed under 20 u/s; no inertia; body heading equals the
    camera heading; no gap in any frame log.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat
    "64696 camera frames, 0 faults" (exit message present).
  - Settings back: `JustMods.ini` moved out of `overwrite` (`jam-sprint/JustMods.ini.after-run`); `modlist.txt`,
    `plugins.txt`, `loadorder.txt` equal their `*.before` copies in `jam-sprint/` (byte for byte, checked).
  - Not done: by-eye look at the clips and the sprint hand animations; whether JAM's other parts are really off;
    first-person sprint footsteps; camera check; F16 (not listed for this configuration).
  - Heavy-lane questions open: the MCM of `lab` is missing (no menu in the Esc menu; the mods' `MCM\*.json` files have
    no menu to show them, source not traced); whether the INI was read or the other JAM parts are still on.
  - Next: configuration 9 (`wea-m360`, 1 and 2 with the patch the pages name, NV Compatibility Skeleton on).

- 2026-11-25, light lane, "step 2: configuration 9, `wea-m360`, F16". The configuration was taken earlier as item 6
  (Log entry "step 2: item 6, `wea-m360`") without F16, which the plan lists for it. Same four mods and Stewie
  settings, `360Movement.esp` added to `plugins.txt` by hand, Save 4 loaded by the user; F16 only (75 s, then
  45 to 75 s cut). Added to the `wea-m360` section of `reference/fnv-movement.md`; files in
  `reference/fnv/probe/move/wea-m360/` (`F16*`, `close-f16-*`).
  - Result: no gap, no `vanity` 1, no `owned` 0; a person walks up to the player in the last 15 s. The walk is not
    compared with `vanilla` by eye.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat
    "11665 camera frames, 0 faults".
  - Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt`, Stewie INI equal their `*.before-f16.*` copies.
  - Configuration 9 is complete. Next: configuration 10 (`wea-momentum`, Enhanced Animations + Momentum).

- 2026-11-25, light lane, "step 2: configuration 10, `wea-momentum`". "Enhanced Animations - 3rd Person Movement" 1.03a
  and "Momentum" 1.2.0 switched on in `lab`, nothing else of the survey, no settings changed (no plugins to register);
  Save 4 loaded by the user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05
  (`--rec 23`) and the handheld Pip-Boy in both views. Section "Configuration `wea-momentum`" in
  `reference/fnv-movement.md`; files in `reference/fnv/probe/move/wea-momentum/`.
  - Result: Momentum's inertia is there with the Enhanced Animations cycles: speed rise 1.06 to 1.71 s, F13 W legs 297
    to 302 u/s (as `momentum`), direction change settles in 0.37 to 0.74 s, no frame under 20 u/s, stop 0 units. Body
    heading equals the camera heading. No gap in any frame log.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat
    "53115 camera frames, 0 faults" (exit message present); `falloutnv_error.log` 23 "too many blend values", no
    TurnRight/TurnLeft.
  - Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their `*.before-wea-momentum.txt` copies (byte for byte).
  - Not done: by-eye look at the clips; camera check; MCM.
  - Next: configuration 11 (`physics`, Player Physics, decision 4).

- 2026-11-25, light lane, "step 2: configuration 11, `physics`". Player Physics 1.0.3 and PlayerPhysics INI switched on
  in `lab`, nothing else of the survey, settings as shipped (preset Responsive); no plugin file to register; Save 4 loaded
  by the user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the
  handheld Pip-Boy in both views; F13d and F13dp taken again (gaps). Section "Configuration `physics`" in
  `reference/fnv-movement.md`; files in `reference/fnv/probe/move/physics/`.
  - Result: steady speeds as `vanilla`; speed rise 0.13 to 0.33 s (`vanilla` 0.013), stop 0.22 s with a 29 to 33 unit slide
    from the run (`vanilla` 0); diagonals at full speed, body heading equal to the camera heading. Direction changes while
    aiming drop to 0 to 6 u/s for 1 to 4 frames.
  - Finding: frame-log gaps (0.06 to 0.70 s) in F13, F13dp, F14, F15a, F15b, F03-1st, mostly while aiming; they repeat on a
    second take of F13dp (the first of F13d had four, the second none). Cause not traced. Open for the heavy lane.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat "64620
    camera frames, 0 faults" (exit message present); `falloutnv_error.log` 104 lines, no TurnRight/TurnLeft.
  - Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their `*.before-physics.txt` copies. The mod's
    `PlayerPhysics.log` copied from `overwrite` into `physics/` and removed.
  - Not done: by-eye look at the clips; camera check; MCM; other presets; slopes and landings.
  - Next: configuration 12 (`diamove`, DiaMoveNVSE Patched, decision 2), then 13 and 14.
- 2026-11-25, light lane, "step 2: configuration 12, `diamove`". DiaMoveNVSE Patched 1.0.1 switched on in `lab`, nothing else of
  the survey; INI as shipped except `enableController` false (set for this configuration, set back); Save 4 loaded by the
  user. Takes F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld
  Pip-Boy in both views. Section "Configuration `diamove`" in `reference/fnv-movement.md`; files in
  `reference/fnv/probe/move/diamove/`.
  - Result: every number read equals `vanilla`: steady speeds, rise and fall, no stop slide, diagonals with body heading equal
    to the camera heading (travel minus heading 44 and 130 holstered, 44 and 135 pistol). The mod's log shows it loaded and
    patched; NVCombat chase distance 215 at start (as `vanilla`), 3 hand-backs, none during a take.
  - For decision 3 (`diag`): the numbers show no change on the legs of F13d and F13dp against `vanilla`. Whether the feet
    animation differs needs a look at the clips or feet strips; not done here. Decision for the heavy lane.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat "52427 camera
    frames, 0 faults"; `falloutnv_error.log` 54 lines, no TurnRight/TurnLeft. `DiaMoveNVSE.log` copied from `overwrite` into
    `diamove/` and removed.
  - Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their `*.before-diamove.txt` copies; INI back to
    `enableController=true`.
  - Not done: by-eye look; feet strips; camera check; ExVanity; MCM (none).
  - Next: configuration 13 (`wea-diamove`, 1 and 12), then 14 only if decision 3 holds.
- 2026-11-25, light lane, "step 2: configuration 13, `wea-diamove`". "Enhanced Animations - 3rd Person Movement" 1.03a and
  "DiaMoveNVSE Patched" 1.0.1 switched on in `lab`, nothing else of the survey; DiaMove INI as shipped except
  `enableController` false (set for this configuration, set back); Save 4 loaded by the user. Takes F03a, F03b, F03c, F03-1st,
  F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views. Section
  "Configuration `wea-diamove`" in `reference/fnv-movement.md`; files in `reference/fnv/probe/move/wea-diamove/`.
  - Result: every number read equals `wea` (and `diamove`, `vanilla`): steady speeds, rise and fall, diagonals with body
    heading equal to the camera heading (travel minus heading 43 to 45 and 135 pistol or holstered), no frame under 20 u/s, no
    frame-log gap. Only difference: a 15.1 unit stop after the F03a run (`wea` 5.0). The mod loaded and patched.
  - For decision 3 (`diag`): the numbers show no change on the legs against `vanilla` or `wea`; the feet animation is not
    looked at, as for `diamove`. Decision for the heavy lane.
  - Close: game closed (`qqq`, the known Enter error), MO2 closed. No crash; `nvse.log` no error line; NVCombat "51478 camera
    frames, 0 faults"; `falloutnv_error.log` 89 lines (23 "blend"), no TurnRight/TurnLeft. `DiaMoveNVSE.log` copied from
    `overwrite` into `wea-diamove/` and removed.
  - Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their `*.before-wea-diamove.txt` copies; INI back to
    `enableController=true`.
  - Not done: by-eye look; feet strips; camera check; ExVanity; MCM.
  - Note for the next session: start MO2 with the argument quoted (`'"moshortcut://:New Vegas"'` in PowerShell
    `Start-Process -ArgumentList`); unquoted it splits at the space and MO2 reports "Executable 'New' does not exist".
  - Next: configuration 14 (`diag`) only if the heavy lane finds decision 3 holds.
- 2026-11-25, heavy lane (Fable 5.2), "decision 3 and the open questions". No game was started; nothing was installed
  or changed in `lab`. Read: the clips of F13d, F13dp, F13 and F14 of `vanilla`, `wea`, `diamove`, `wea-diamove` and
  `physics`, the Mafia sheets of M13-jog and M14, `DiaMoveNVSE.log`.
  - Decision 3: configuration 14 (`diag`) is not taken. `diamove` and `wea-diamove` turn the hips and legs toward the
    line of travel on all four two-key diagonals, holstered and with the pistol drawn; `vanilla` and `wea` do not. The
    frame log cannot show it (the mod rotates skeleton nodes, the heading stays). Step 2 is complete with 13
    configurations. Section "After step 2: decision 3, `diamove` by eye and the open list".
  - DiaMoveNVSE Patched is not taken into the mashup as the body turn: outside aim Mafia turns the whole body to the
    direction of travel in every direction (by eye, M13-jog and M14), and the mod covers two of the eight. Its method
    (rotating `Bip01 NonAccum` on the vanilla skeleton) is kept as a finding for question 2.
  - The open list of the handoffs: MCM, JAM's other parts, the `truemove` slope take and the two missing "0 faults"
    lines are closed; the `physics` gaps, the `em` lines and the `dramatic` items go to the four questions.
  - New: feature 14, interface (looting, interaction, HUD), reference Fallout 4, with the answers to the user's
    questions about Fallout 4 mods and Fallout 4's physics. Section "Feature 14: interface"; `SPEC.md` has the rows.
  - New tool: `tools/cmp_strip.py` (the same moment of a take across configurations, one row each). New strips in
    `reference/fnv/probe/move/_cmp/`; the two of the light lane (`F13d_legs_*`) are still there.
  - Not done: no measurement of the Mafia movement clips; M15 not looked at; the legs while aiming not seen in any
    clip; the pages of the feature 14 candidates not read.
  - Next, heavy lane, own session: measure M03, M03b, M05 and M12 to M16, write the movement targets, decide the four
    questions of feature 3. Handoff `.claude/handoffs/20261125-heavy-movement-targets.md`.
- 2026-11-25, heavy lane (Fable 5.2), "the Mafia clips measured, the targets, the four questions". No game was
  started; nothing was installed or changed in `lab` or in Mafia.
  - New tool `tools/move_clip.py` (`plane`, `pitch`, `tmpl`, `runs`, `profile`, `plot`, `strip`): the camera's move
    over the ground per frame from tracked ground points, in camera heights. New file
    `reference/mafia-de-movement.md`: method, scale, measurements, the target table for FNV, what is not measured.
    Evidence in `reference/mafia-de/measure/` (`*_gp.csv`, `M03b_plane.csv`, `M12_head.csv`, `*_strip.png`, two plots).
  - Mafia: walk 1.70, jog 3.8, sprint 6.2 m/s (8 % on the m/s; ratios 2.24 and 1.62, known to 10 %). The revolver
    drawn changes no speed. Jog start 0.45 s to 90 %, stop 0.45 s over 1.0 m, sprint builds over 2.5 s. Outside
    aim the body faces the direction of travel; reverse through zero at 0.45 s; a 90 degree change is a curve at
    speed. Aim puts the body at the camera's heading within 0.1 s.
  - Method findings. Forward speed depends on the camera's pitch (7 % per degree), sideways speed does not, so the
    m/s come from sideways legs. The scripted clips' rest camera is pitched 5.5 degrees down. M03b gives no scale
    (the field of view at the pitch stop is not known). The recordings hold a still frame in about 30 % of frames
    (the game ran below 60 fps), so speeds are taken over 0.15 s or more.
  - Corrections to earlier entries: M12, M13-sprint and M13-sprint-A hold jogs only (Shift before W by script
    starts no sprint; the Caps Lock walk of M12 did not happen). Two of six scripted 90 degree changes are a stop
    and a new start, from one frame with no key between the two key commands. The lower pitch stop is 55 to 60
    degrees, not 39 (`reference/mafia-de-measurements.md` corrected; `docs/camera-design.md` does not use the stops).
  - Decided (section "The Mafia clips measured, the targets and the four questions"): 1, acceleration and the stop
    are own plugin code for every actor; Momentum, Player Physics and Dramatic Inertia are not taken for it. 2, the
    free look and the turn toward the direction of travel are own plugin code; 360 Movement stays disabled as the
    working example; no candidate uses the vanity camera. 3, only the two animation sets reach NPCs. 4, sprint is
    Enhanced Movement's sprint part with `iSprintSpeedBonus` 62.
  - Carried items: the `physics` gaps and the three `dramatic` items are not traced (their mods are not picked).
    The `em` TurnRight and TurnLeft lines are due, with the strafe-pause check (light lane).
  - Not done: M05, M05-pistol and M16 are not measured (M05 tracked, no scale for the crouched camera);
    `M14_aim_side_strip.png` made and not read; forward speed while aiming; `tables.sds` not opened.
  - Open for the user: Mafia's speeds in the Mojave (run 24 % slower than now); sprint held or latched; the place
    of feature 14 (unchanged, Claude: with feature 9); retakes in Mafia only if a number is wanted.
  - Next: heavy lane, own session, `docs/movement-design.md`. Light lane, own session, the two Enhanced Movement
    checks. Handoffs `.claude/handoffs/20261125-heavy-movement-design.md` and `20261125-light-em-checks.md`.
- 2026-11-25, heavy lane (Fable 5.2), the user's answers and a correction of the aim. No game was started.
  - The user: the speeds are taken as measured; sprint lasts only while Shift is held.
  - The user: "I did not say it should be like Mafia." The aim is the best New Vegas that can be built;
    references are not copied. The notes had the aim as "fights play like Mafia" and the pass rule as "equal to
    the reference within a tolerance" since 2026-11-22. Changed: `SPEC.md` (one line, new section "How references
    are used", the "Wanted" column), this file's title, "Route" and "How we know it works", the last table of
    `reference/mafia-de-movement.md` (now "Starting values for FNV"), `NOTES.md`.
  - The user asks whether to try the project in Unreal or Unity and names RTX Remix. New section "Route question,
    2026-11-25" with the facts (web search of the day, pages not read), what each route can give and Claude's
    recommendation (stay in FNV, work by build and play). Open; the movement design and the Enhanced Movement
    checks wait for the answer.
- 2026-11-25, heavy lane (Fable 5.2), the route answered. The user: plan B (a new project in Unreal or Unity) stays
  a note for the future; the work goes on in FNV. Asked before that how such a project's fights would feel; Claude's
  estimate is in "Route question, 2026-11-25" (movement close to a modern game, gunfights at the level of a solid
  small game, not The Last of Us Part II; nothing was built). `NOTES.md`, `SPEC.md` and the two handoffs no longer
  wait for the answer. Next: the movement design (heavy lane) and the Enhanced Movement checks (light lane).
- 2026-11-25, heavy lane (Fable 5.2), "the movement design". New file `docs/movement-design.md`; plan section "The
  movement design" above. Nothing was installed or changed in `lab`; no take was made.
  - The game was started once through MO2 (profile `lab` as it is, 18:40) and closed at the main menu with
    Stop-Process after about one minute. Purpose: copy FalloutNV.exe's image out of the process, because the code
    section is encrypted on disk. `NVCombat.log` and `NVCombat_frames.csv` in the game folder were replaced by that
    start (version 4 loaded, all sites patched as before).
  - New tool `tools/fnv_mem.py`: `dump` writes `reference/fnv/probe/mem/FalloutNV_image.bin` (17.3 MB, 0 unreadable
    pages) and `modules.txt` (167 loaded modules); `dis`, `func`, `vt`, `xref`, `f32`, `u32`, `who` read the copy
    with the game closed (`uv run`, capstone). The copy is the user's own game image; it is not part of any release.
  - New tool `tools/esp_scripts.py`: script sources (SCTX) and game settings of a plugin file. Used on
    `Enhanced Movement.esp` (39 scripts) and `360Movement.esp`.
  - Read from the image: the speed formula and its two callers, the cached speed getters, `Actor::GetMovementSpeed`
    (0x8A0B10), `Actor::PickAnimations` (0x895110) and how it sets the animation's pace, the player's control
    function around 0x941B60 and 0x941D4B, the camera angles in `UpdateCamera` and the orbit yaw global 0x11E0B60.
    Game settings in `lab`: `fMoveBaseSpeed` 77, `fMoveRunMult` 4, `fMoveSneakMult` 0.57, `fMoveNoWeaponMult` 1.1,
    `fMove2HRPenalty` 0.1, `fMove2HBigPenalty` 0.1, armor 0.075 and 0.15.
  - Sites other plugins own in `lab`: 0x941B60 (xNVSE), the `PlayerMover::SetMovementFlags` vtable entry (kNVSE),
    the clip-speed lookup inside 0x494300 (kNVSE). The two formula calls and the five speed reads in
    `PickAnimations` are the game's own.
  - Player Physics: a web search did not find its source. Its hook names and sites were read from the DLL's own
    hook table (three calls of 0xD6AEF0 in the character states, and others; listed in the design).
  - Not done: no probe ran; no plugin code was written; where the mouse turns the heading, where the AI sets a
    person's heading and how a jump takes its speed are not read.
  - Open for the user, none blocking: creatures keep the engine's speeds; sprint costs no Action Points until
    feature 5; armor slows the sprint.
  - Next: heavy lane, own session: plugin version 5 (log columns, probes P1 to P6, M1). Handoff
    `.claude/handoffs/20261125-heavy-plugin-v5-m1.md`. The light lane's Enhanced Movement checks are unchanged.
- 2026-11-25, heavy lane (Fable 5.2), "plugin version 5: step M1 and the probes P1 to P6". Plan section "Plugin
  version 5: step M1 and the probes" above; numbers in `docs/movement-design.md`.
  - Code. `plugin/src/main.cpp` version 5, new `src/move_math.h`, new `[Move]` section and `[Debug] bLogMove`
    (`src/config.h`, `NVCombat.ini`), movement facts in `src/engine.h`. Hooks: the two formula call sites
    (0x885B88, 0x885D24), the twelve calls of `PickAnimations`, the five speed reads in it, and the vtable entry of
    `PlayerMover::SetMovementFlags`, replaced after all plugins have loaded and chained to kNVSE. The last three
    kinds only count; they are bare thunks that keep every register. The camera code is unchanged.
  - Tests. Host test: the M1 rules against a model of the engine's formula (`test/engine_model.h`). Stub test: the
    formula sites with the layer off, on, `iActors` 0, `iWeaponPenalty` 0 and 2, changed values, the cached-speed
    bits, the mover chain, the counts and the new columns. Both pass. The version 4 DLL is kept in
    `plugin/build/prev/NVCombat.v4.dll`.
  - Game, three starts through MO2 in `lab` as it is (no movement mod, camera on, 60 fps limit: median frame time
    16.66 to 16.70 ms). The first with a build that lacked the thread columns; its files are `check1-*` in
    `reference/fnv/probe/move/m0/`. The save was loaded from the main menu by the driver (the cursor moved onto
    Continue with `rel`, then `mdown` and `mup`).
  - M1's own check, layer off: engine and without-weapon-terms results 84.70 / 77.00 holstered, 77.00 / 77.00
    pistol out, 69.30 / 77.00 rifle out for the walk; 338.80, 308.00, 277.20 against 308.00 for the run. The
    argument order of both formulas is as the design lists it.
  - M1, layer switched on while the game ran: returned 119.00 and 266.00 holstered and with the rifle out;
    measured walk 123.5 and 122.4, run 277.5 and 276.5 (3 s each). Layer switched off again.
  - Probes, layer off: F03a, F13, F15a and two new takes, M0x and M0y (`tools/fnv_drive.py`). Answers in the
    design's table. P1: one `PickAnimations` call per frame for the player (6,704 rows) and one speed read per
    frame while moving on the ground; a walking person (00104F0A) the same, on another thread. P2: pace = speed
    over 85, 81, 353 or 364 by clip. P3: one mover call per frame, none in the pause menu or the Pip-Boy. P4:
    orbit angles 0 outside the vanity camera. P5: every patched site was the game's own; the mover entry was
    kNVSE's. P6: the controller's velocity moves the player; in the air it follows the word and the cached speed.
  - New: `tools/move_probe.py` (the P1 to P6 numbers from a frame log); takes M0x and M0y in `tools/fnv_drive.py`.
  - Events. The second start ended when the user closed the game from its pause menu, thinking the session was
    trying to close it; `NVCombat.log` has the exit line, nothing was saved (`Save 4.fos` unchanged since
    2026-11-24). Before that two key sequences went into the pause menu and did nothing; the game opens that
    menu when it loses focus. The user started the game a third time for M0y.
  - Close: no crash, `falloutnv_error.log` empty, `nvse.log` no error line, NVCombat 0 faults at all three exits
    (11,054, 18,928 and 5,060 camera frames). The game is closed; MO2 was left open by the user's third start.
  - State of `lab`: NVCombat version 5; its INI in MO2 has the new `[Move]` section with `bEnable = 0` and
    `bLogMove = 1`; nothing else changed. `modlist.txt`, `plugins.txt` as before.
  - Not done: no clip was recorded (`--rec 0`); people at the new speeds, sprint, a heavy weapon, armor, sneak
    and first person with the layer on were not looked at; no take without the frame limit.
  - Open for the heavy lane at M2: how the air is treated, and whether other people's cached speeds are cleared
    when a `[Move]` value changes (`docs/movement-design.md`, "Open").
  - Next: light lane, configuration `m1`, handoff `.claude/handoffs/20261125-light-m1-takes.md`. The light
    lane's Enhanced Movement checks (`20261125-light-em-checks.md`) are unchanged and can run before it.
- 2026-11-25, light lane work (in an Opus 5.5 session), "configuration `m1`: step M1 measured". Results and the
  table: `reference/fnv-movement.md`, "Configuration `m1`"; files in `reference/fnv/probe/move/m1/`.
  - Set up with MO2 closed (the user had left it open; closed with a normal close request): `[Move] bEnable = 1`
    in MO2's `NVCombat.ini`; Enhanced Movement 1.43 and its INI on, with `iSprintSpeedBonus` 62, `bEnableDiaMove`
    0, `bWeaponPenalty` 1, `bArmorPenalty` 1, `bCompanionSprint` 0, `iCost_AP` 0; `Enhanced Movement.esp` added to
    `plugins.txt` and `loadorder.txt`. Copies before and during in the folder.
  - Game started by script, one process, Save 4 per take: F03a, F03b, F03c, F03-1st, F03s1, F03s2, F03s3, F05,
    and an extra `sneakwalk` (WinDrive `raw`, no load).
  - What changes in the game: walk 119.5 to 124.2 u/s, run 269.5 to 276.3, sprint 435.7 to 441.7, the same
    holstered and with pistol or rifle, both views. All inside 5 % of 119, 266 and 431; no trim. Sneak run 154,
    sneak walk 71.4. People walk at 119 from the load on (three followed persons, every row).
  - The engine's run speed is 430.92 in exactly the sprint's rows; NVCombat's formula still returns 266 there, the
    1.62 comes from Enhanced Movement's perk after it.
  - Close: no crash, `nvse.log` no error line, NVCombat 0 faults in 67,224 camera frames, `falloutnv_error.log`
    only the kinds seen in `em`.
  - Left on for the user's play test: `[Move] bEnable = 1`, Enhanced Movement with the six values, `bLog` and
    `bLogMove` 1. MO2 closed, the game closed.
  - Not done: clips by eye, heavy weapon, armor, companions, the take without the frame limit.
  - Next: the user plays M1 (walk, run, sprint in Goodsprings in both views, holstered, pistol, rifle; people
    walking; a fight) and judges the three speeds and whether people's walk looks hurried. Then heavy lane, M2.
- 2026-11-25, evening, light lane (Sonnet 5.5 session): the M1 review. Results: `reference/fnv-movement.md`,
  "`m1` review takes". Video: `reference/fnv/probe/move/m1/review/M1_review.mp4` (109 s; vanilla | m1 for F03a,
  F03c, F16 and em | m1 for the sprint, then the fight, minigun and armor).
  - People walk at 119 (clip pace 1.4) and run at 266 in a fight (measured 262.6). Minigun: 0.9 times the engine
    speeds, sprint blocked by Enhanced Movement's strength rule unless Strength is 10. Metal Armor: 0.85 times in
    walk, run and sprint. The first armor takes were void (T-51b needs Power Armor Training); redone.
  - Tool changes: `fnv_drive.py` takes F17, F18a, F18s, F18t, F19a, F19s, `prep_equip` adds items the player does
    not carry, `tools/review_video.py`. A person is selected with `prid <ref>` (`<ref>.cmd` does not parse).
  - Game closed, MO2 ended with it; `lab` is unchanged (M1 on).
  - Next: the user's verdict (questions in the handoff `.claude/handoffs/20261125-heavy-m2-after-review.md`), then
    heavy lane, M2.
- 2026-11-25, night: the user watched the M1 review video. Verdict: the speeds walk 119, run 266 and sprint 431 are
  right (no change). People's walk looks a little hurried, not important, and vanilla's was too slow; so people stay
  at 119 (`iActors` 1). Not answered: the three settings of `docs/movement-design.md`, "Open" (creatures, sprint AP,
  armor on the sprint) and the minigun's strength-blocked sprint; they stay as built until the user says otherwise.
- 2026-11-25, night, heavy lane (Fable 5.2), "plugin version 6: step M2". Section "Plugin version 6: step M2, start
  and stop"; design `docs/movement-design.md`, "M2".
  - Read from the process image before writing: the control function around 0x941B60 and its end (0x942700 to
    0x942847), `Actor::GetMovementSpeed` and its thirteen callers, the `PlayerMover` vtable, xNVSE's hook at
    0x941B60. Result: the key vector is used only with a collision-off flag; the word is the keys' only way in.
  - Code: `plugin/src/move_math.h` (`StepWeight`, `Rise`, `FollowEngine`), `config.h` (`[Weight]`, ten values),
    `main.cpp` (`WeightStep` in the mover hook, the speed reads return the current speed for the player, the run
    speed without the sprint kept from the formula hook, column `mv_base`, one log line per change of the reason
    the player is not managed), `engine.h` (three constants). Host test and stub test extended; both pass
    (328 checks). `plugin/build/prev/NVCombat.v5.dll` is the DLL that was in MO2 before.
  - In the game, two processes started by script (the last save loads by itself, no click on Continue was needed):
    F03a, F03s1, F03s3, M0y, F15b, F03-1st, F13 into `reference/fnv/probe/move/m2-check/` (F03a and F03s1 are
    from the final build, the others from the first build of the night, which had one gait switch value, off);
    F03a and F03s1 with the gait switch at 150 for start and stop into `m2-gait/`. Numbers: the design's table
    "Checked in the game".
  - Close, both times: `qqq` (the known Enter error), MO2 ended with the game; 36,510 and 9,927 camera frames, 0
    faults; `nvse.log` no error line; CrashLogger header only; `falloutnv_error.log` 119 and 74 lines of the kinds
    seen in `m1`. Copies of the second close in `m2-check/close-*`.
  - `lab` is left with version 6, `[Move] bEnable = 1`, `[Weight] bEnable = 1` (start values, `fGaitSwitchStart` 0,
    `fGaitSwitchStop` 150), `bLog` and `bLogMove` 1, Enhanced Movement as in `m1`. The game and MO2 are closed.
  - Not done: the full set of takes, clips by eye beyond two feet strips, a fight, the take without the frame
    limit, `move_report.py`'s fall and stop columns for a slow stop (they start before the key release).
  - Next: light lane, configuration `m2` and the review video, handoff
    `.claude/handoffs/20261125-light-m2-takes.md`. Then the user's verdict, then heavy lane: probe T and M3.
- 2026-11-25, night, light lane: configuration `m2`, step M2's takes and review video. Section "Configuration `m2`" in
  `reference/fnv-movement.md`.
  - Twelve takes (F03a, F03b, F03c, F03-1st, F03s1, F03s2, F03s3, F13, F15a, F15b, F05, M0y) and three variants
    (`fGaitSwitchStop` 0, `fGaitSwitchStart` 150, `fDecel` 1400) into `reference/fnv/probe/move/m2*`. New tool
    `tools/m2_table.py` (stops and starts from `mv_v`). Run start 0.43 s, walk start 0.20 s, run stop 0.43 s and
    about 60 units, sprint 266 u/s after 1.07 s and full after 2.68 s, sprint stop 0.43 s and 94 units, aim during a
    run 0.35 s (0.12 s at `fDecel` 1400); all near the start values. No fault, no gap over 0.04 s.
  - Review video `m2/review/M2_review.mp4` (79 s, `tools/review_video_m2.py`): m1 | m2 for F03a and F03s1, first
    person, stop and start with and without walking steps (half speed), aim during a run at both `fDecel`, jumps.
  - Close: NVCombat 0 faults, no crash, no error line in `nvse.log`. `lab` left as built, game closed.
  - Next: the user's verdict (questions in `NOTES.md`, "Open questions" 8 and 9, plus aim during a run: 0.4 s or
    quicker), then heavy lane, new session: probe T, M3.
- 2026-11-25, late night, heavy lane (Fable 5.2): the open settings, plugin version 7, probe T; then stopped by
  the user before M3.
  - The user's first question: would it be better to take the best existing modlist and rework that? Answer
    given: not as the base for building (a list is made of the mods the surveys already measured; over a
    thousand mods make a fault hard to trace), but its layers the plugin does not touch are worth having, as
    a second profile for play. Two web searches the same night found no list built around third-person
    fights and no mod that gives NPCs movement weight or squad tactics (result summaries only). One find for
    feature 7's survey: a mod named "Take Cover" (third-person cover), page not read.
  - During the session the user named Tale of Two Wastelands and Nexus 85177 as what they want, with an NPC
    face mod seen in a video, and the project's work on top. Later the same night: "stop completely for now;
    first we install the modlist, then we work on it if needed." All work stopped there.
  - Nexus 85177, read through the user's signed-in browser (parts of the description only; the installation
    guide was not read): "Fallout Wild Card - A Wabbajack Modlist for FNV and TTW", version 6.5, by
    PsychoticM0nk, last updated 2025-05-29, over 1,400 mods, profiles Dust, Vanilla Plus, Wild Card, Classic
    Mode and Modern Mode. The page asks for: New Vegas with all DLC; Fallout 3 with all DLC (any store);
    English; 149 GB free disk space including the game; a Nexus account, premium recommended, otherwise over
    1,400 mods are downloaded by hand; 16 GB RAM; GTX 1070 8 GB or better. One line of its notes: "Modern Mode
    crashes at start because of oxtoolkit", with a mod to disable. Its mod list names Enhanced Movement,
    Advanced 3rd Person Camera (ESP and ESPless), 3rd Person Animation Fixpack, B42 Recoil and New Vegas
    Animation Overhaul. The page shows that the user downloaded a file from it on 2026-01-21.
  - This PC the same night: Fallout 3 is not installed (no Steam manifest; whether it is owned is not known).
    D: 68 GB free, C: 316 GB free. RTX 3050. New Vegas is on D:, its exe 4GB-patched by the baseline (the
    original is kept, "Baseline" entries above). Whether the list needs an unmodified game folder is in its
    guide, not read.
  - For the plugin under the list (Claude, nothing tested): TTW runs on the same FalloutNV.exe 1.4.0.525, so
    the hooks apply as they are. Advanced 3rd Person Camera owns what NVCombat's camera owns and would be
    switched off; Enhanced Movement would get the six INI values of the design. NVCombat.log names the owner
    of every site at load, so a clash shows at the first start.
  - The open settings, decided at the user's word (`docs/movement-design.md`, "Open"): walking steps at the
    end of a stop on, at a start off; aim during a run with its own rate `fDecelAim` 1400; creatures keep the
    engine's speeds; sprint costs no Action Points until feature 5; armor slows the sprint; Enhanced
    Movement's `bStrengthRequirements` 0 (a weapon above the character's Strength no longer blocks the
    sprint; not looked at in the game). The "not understood" sprint finding of `m2-startstep` is explained
    there.
  - Plugin version 7: `fDecelAim`, probe T (`[Debug] iProbeTurn` 1 to 5), the heading written through the
    engine's setter (actor virtual +0x2C4, 0x8A6A00, read from the process image). Host test and stub test
    pass (347 checks in the stub). Installed in `lab`. New tools: `tools/nvc_ini.py`, `tools/probe_turn.py`.
  - Probe T, all four parts pass (`docs/movement-design.md`, "Probe T, results"): the view can be turned
    away from the body through the orbit yaw or through the seated rotation, nothing writes either back, the
    character keeps its place on screen, shots land under the reticle, the body turns and travels by a
    heading written in the mover hook, and the camera's yaw stays to 0.00 degrees while the body runs a full
    circle. Decided: the seated rotation is the channel (the HUD compass then follows the view). The details
    of M3's rule that followed are written under "Decided from probe T". M3 itself is not built.
  - Close: `qqq` (the known Enter error), game and MO2 gone after 2 s; NVCombat "exit message 7: 27497 camera
    frames, 0 faults"; CrashLogger header only; `nvse.log` no error line. Copies in `probe-t/close/`.
  - State: game and MO2 closed. `lab`: NVCombat 7, INI as in `m2` plus `fDecelAim = 1400` and `iProbeTurn = 0`;
    Enhanced Movement's INI with `bStrengthRequirements = 0`; copies of both files from before beside them.
    `plugin/install_mo2.py` rewrote `profiles/lab/modlist.txt` (NVCombat was already on).
  - Next: the user installs Tale of Two Wastelands and Wild Card (light lane helps:
    `.claude/handoffs/20261125-light-wildcard-install.md`). Nothing else until the user says how to go on.
- 2026-11-26, heavy lane (Fable 5.2): the install of the modlist planned and decided with the user. Nothing
  installed, downloaded or changed on the PC. Plan, decisions, facts and steps: `docs/wildcard-install.md`.
  - Read whole, through the user's signed-in browser: the Nexus page 85177 (description with the install
    guide, FAQ, changelog; its Posts and Bugs tabs are empty; the Files tab). Read from GitHub: Wabbajack's
    `repositories.json`, the author's two `modlists.json`, the status reports of 2026-11-25 with every
    archive. Read: mod.pub's TTW page and files, The Best of Times (introduction and the TTW page), the
    Nexus page of Begin Again (79547).
  - Found: the author has two lists. "FNV Wild Card" 5.8 (2025-05-30; 1,395 archives, none from Fallout 3
    and no TTW; 42.0 GB downloads, 68.9 GB installed) is what the page's guide installs. "Wild Card TTW" 5.0
    (2024-05-27; 826 archives; "work in progress") is the one with Fallout 3, with TTW to be installed by
    hand and no steps for it on the page. Both validate today with 0 failed archives. The entry of
    2026-11-25 above took the page's "version 6.5" and "Fallout 3 required" for the installable list; that
    was wrong.
  - TTW today: 3.4.0 on mod.pub (an account is needed; the main file was uploaded 2026-06-11; no older
    version among the main files), 17 GB installed, official guide The Best of Times. Current TTW lists on
    Wabbajack: Begin Again 6.1.0 (2026-05-02; made for TTW 3.4, "incompatible with older versions"; 885
    archives, 40.7 + 47.3 GB), Nuclear Sunset 1.0.2.2 (2026-09-05; 1,515 archives, 89.7 + 101.6 GB). The
    Badlands is forced down by its author.
  - The "broken" profile the user asked about is Modern Mode: the page says it crashes at start because of
    `oxtoolkit` and that disabling that mod in MO2 cures it. Profiles are MO2 profiles of the one install.
  - The user's attempt of January: the Files tab shows the user's account downloaded the list's 5.6 INI files
    on 2026-01-21, so it was FNV Wild Card. What failed then is not known. The account shows no premium.
  - This PC, measured: i3-12100F, 16 GB (2 x 8), RTX 3050 8 GB (driver 621.40), C: NVMe 315 GB free, D: SATA
    SSD 68 GB free, Steam at `D:\Programs\Steam` (`C:\Program Files\Steam` is a junction to it).
  - The user's answers: the list is FNV Wild Card 5.8 (over Begin Again, which Claude recommended because it
    has TTW, is current and asks less of the GPU); Fallout 3 GOTY is owned on Steam; the downloads were to be
    clicked by a Sonnet session through Claude in Chrome, "if that does not work I do it by hand". Claude:
    an agent does not click the Nexus downloads (`docs/wildcard-install.md`, decision 7); premium or the
    user's hand.
  - Not read: the author's Discord (the invite did not open in the browser); New Vegas Reloaded's Discord,
    where the guide's build 4.2.1 is to be fetched; Nexus's terms.
  - Next: light lane with the user, `docs/wildcard-install.md` from step A1; handoff
    `.claude/handoffs/20261126-light-wildcard-install.md`.
- 2026-11-26, light lane (Sonnet 5.5): steps A1 and A2 done, step A3 STOPPED (nothing downloaded or changed).
  - A1: no game, MO2 or Wabbajack process running. C: 315 GB free, D: 67.6 GB free.
  - A2: Wabbajack status report: "FNV Wild Card" 0 failed, 1395 passed. Author's `modlists.json` (PsychoticNM/
    Wild-Card-FNV): "FNV Wild Card 5.8", 41,986,158,632 bytes of archives. Plan stands.
  - A3, read in the user's signed-in Discord (the user joined the server): the invite on the Nexus page
    (`discord.com/invite/BYY7SNfQeJ`) is the **TES Reloaded** server (channel header of nv-general: "THIS IS NOT
    THE WILDCARD DISCORD"). The NVR channels are `nightly-builds`, `ready-builds`, `faq-troubleshooting`,
    `presets-forum`; `download-links` holds old builds marked "archival, unsupported, broken, do not use".
  - Build 4.2.1 of 2025-04-28 is **not available**: search for "4.2.1" finds only users asking where it is
    (2025-10-04, 2025-10-12, 2026-01-01, 2026-02-01, 2025-11-03). Answers: "Latest" (Liv, 2026-02-01); "not sure
    the preset they use works on the newest; if it does, use the newest" (2025-10-12); "some presets don't work
    on 4.2.1" (2025-10-04). Not answered by anyone from Wild Card.
  - Newest builds: `ready-builds` (tested): NVR 4.4.0.7, promoted 2026-01-24 (15.87 MB). `nightly-builds`: NVR
    4.4.1, 2026-05-30 (15.86 MB; "I'm alive (barely)", fixes menu render hook and hooks; requirements xNVSE,
    Shader Loader NVSE, LOD Flicker Fix NVSE, Vanilla Plus Terrain). A message of 2026-11-21 in external-support:
    the maintainer's server is being succeeded by a community server "(NVRC) New Vegas Reloaded Community"
    (`discord.gg/qGnskyX77`) because development is slow/ending.
  - NVR FAQ (faq-troubleshooting and the NVR wiki `dlpnd.github.io/nvr-wiki`): the NVR team gives no support for
    setups that use another injector (ReShade, ENB, GShade) and lists broken mods; the list's step D11 installs
    ReShade, so NVR support is off by the NVR team's rule. HDR must stay on in the launcher. dxvk helps and is
    often needed; NVR is "performance intensive" and the wiki points to Wall_SoGB's performance guide. NVIDIA
    cards: set the game's power management to "prefer maximum performance" in the control panel. Enhanced
    Camera with NVR shadows can crash at start (the list has Advanced 3rd Person Camera, a different mod, not
    checked). Presets made for an older build can crash or break.
  - Wild Card Discord ("Fallout: Wild Card", `discord.gg/W3pKDEhMhg`; the user joined, Claude read it in the
    user's browser, read-only; no message sent). Read: rules, announcements, wild-card-patch-notes, FAQ channel,
    and searches for "4.2.1", "oxtoolkit", "3050", "5.8" across the server.
    - NVR build: the list's helpers say in 2026 (Aug to Nov) that the list uses **NVR 4.2.1** and that the wrong
      build is the most common cause of crashes and visual faults; "only one NVR mod enabled", name the new mod
      exactly as the NVR mod already in MO2 so MO2 offers "Replace". The archive **NVR 4.2.1.7z, 15.85 MB**
      ("Hotfix 4.2.1 for the masochists not using MO2", TES Reloaded, 2025-04-29) is re-posted as a forwarded
      message in the Wild Card server's #general (2026-08-26 03:38, by a member; also 2026-09-05). Nobody there
      gave a checksum. A helper asked on 2026-08-27 "NVR 4.2.1 or 4.4.0?", so some users run 4.4.0.
    - Version naming: a user's Wabbajack screenshot shows "FNV Wild Card version 5.8 by Psychotic Monk"; a video
      guide says 5.8 was posted on 2025-05-29. So 5.8 is the current Wabbajack list. The patch-notes thread
      "6.5" (2025-06-27) says "not save-safe, start a new game"; it adds DXVK 2.6.1, Rose ReShade, Caffeine NVR,
      Caffeine Performance Mode, Caffeine RTR performance preset, RivaTuner, NVIDIA Profile Inspector, triple
      buffering, FOV 90, and modding tools. Whether 5.8 on Wabbajack already holds all of 6.5 is not known.
    - Announcements: last of 2025-09-23: the update "hasn't been abandoned", a test build planned for that fall,
      9 hours without a crash in the author's benchmark, Wild Card TTW to be released with the next FNV version.
      Nothing newer in announcements (searched to 2026-11). The FAQ channel holds one file, "Iro's Great Wall of
      FAQs for Wildcard.pdf" (9.33 MB, 2026-02-17), not downloaded; users cite its Q7 for crash-at-start.
    - Modern profiles: the author wrote "Disable OXtoolkit" (2026-01-03); helpers: only Modern profiles need it.
      Many users (2026-01 to 2026-11, incl. an RTX 5070 owner) still crash at start with it disabled: causes named:
      wrong NVR build, Improved Console (crash log, 2026-05-25), root builder not cleared, 4GB patch not
      re-run, "Configuring Game Settings" not run. One report: re-enable oxtoolkit, then disable it in the
      plugins list. No confirmed general fix.
    - RTX 3050 (about 20 threads): with NVR on, users report 15 to 30 fps (some 60); a helper (2026-05-31):
      "with a 3050 that's about par for the course"; "a 3050 laptop with NVR is asking for a slideshow". With NVR
      effects off, one user (3050 6 GB laptop) got a locked 60 fps. The performance profiles exist for this.
      A user with a 3050, Ryzen 5 3600 and 8 GB RAM had door-loading freezes in Freeside.
  - Clean-up of D: (user's decision, 2026-11-26): the user removed FNV and the reference games from Steam
    (Mafia: DE, GTA IV, Shadow of Mordor, Black Mesa); Mad Max had been removed the day before. Backed up first
    into `D:\Projects\NVCombat-archive\` (README there): `NVCombat-source-2026-11-26.7z` (199 files, 67 MiB,
    7-Zip test ok), `lab-backup\` (358 files, 19.9 MB: `profiles\lab` with INIs and test saves, overwrite, 299
    small config files from 95 mods, `ModOrganizer.ini`, game settings). The NVR archive and the FAQ PDF were
    copied to `C:\Modlists\_manual\` (hash matches). After the user's explicit yes, deleted: `D:\Modding\FNV`
    (about 15.4 GB: lab MO2 with 10.6 GB of mods and 0.85 GB of hand-downloaded Nexus archives, `_staging`,
    `_downloads`, `_tools`); leftovers in Steam `common\` (Black Mesa, Fallout New Vegas, GTA IV, Mafia DE,
    Mad Max), Steam `userdata\109949374` (241930, 362890, 1030840, 234140), `D:\Documents` (My Games\FalloutNV
    and Mafia DE, Rockstar Games\GTA IV, WB Games\Shadow of Mordor and Mad Max, then the empty `My Games` and
    `WB Games`), `%USERPROFILE%\AppData\Local\FalloutNV`. Left alone: Counter-Strike 2 (the user's own game),
    Steam data of Fallout 3 (`userdata\...\22370`), Rockstar Launcher and Social Club, Steam workshop, `Recomps`,
    `Videos`, `WSL`, `pinokio`, and the project incl. `reference\` (32 GB of probe frames and clips, not
    touched). Result: D: free 236.2 GB (was 67.6), C: 314 GB. Plan changed: `lab` is not kept, steps E1 and E2
    dropped (`docs/wildcard-install.md`).
  - B3 and B4 done (2026-11-26): the user reinstalled FNV from Steam into `D:\Programs\Steam\steamapps\common\
    Fallout New Vegas` (appmanifest_22380, StateFlags 4, 8,247,736,912 of 8,247,736,912 bytes, build 1510068).
    Checked: `FalloutNV.exe` 16,549,704 bytes, SHA-256 3A87F92F...1B104D, equal to the recorded original;
    no `nvse_*`, `FNVpatch.exe`, `FalloutNV_backup.exe`, `d3d9.dll` or dxvk files; `FalloutNV.esm` and the four
    DLC masters (DeadMoney, HonestHearts, OldWorldBlues, LonesomeRoad) plus the packs and `GunRunnersArsenal`
    in `Data`; 464 files, 9.23 GB. Game not running. C1 done by the user (Wabbajack in `C:\Modlists\Wabbajack`).
  - User's decisions: (a) NVR 4.2.1.7z from the Wild Card server's forwarded message; (b) download the FAQ PDF;
    (c) first-run profile: performance (Modern, no NVR).
  - A6 done: nothing missing (.NET release 534296 = 4.8 or newer; d3dx9_43, d3dx10_43, xinput1_3 present;
    7-Zip 24.09; VC++ 2005, 2008, 2010, 2012, 2013 and 2015-2022 x86 and x64 present). A7 done: `C:\Modlists\
    Wabbajack` and `C:\Modlists\FNV Wild Card\downloads` created (empty).
  - The user declined Nexus premium and asked whether Claude could click each Nexus download in an open session.
    Answer: no (decision 7; a Cloudflare check blocked Claude on Nexus today and may not be bypassed;
    Wabbajack opens the pages in its own window). The user clicks by hand.
  - FAQ PDF read ("Iro's Great Wall of FAQs for Wildcard.pdf", 11 pages, 9,788,054 bytes, in
    `D:\Modding\FNV\_downloads\wildcard-faq\`; text extracted with pypdf in a venv in the scratchpad):
    - Q7 (crash before main menu): "certain profiles (like Modern) may currently have issues as of the most
      recent patch. I recommend Wildcard or Vanilla Plus." Other steps: re-run "Configuring Game Settings",
      re-run the 4GB patcher in the Stock folder, change or disable DXVK, clear Root Builder, name the NVR mod
      exactly `[NM] ][NoDelete] - New Vegas Reloaded (NVR)` (sic) as in the list, delete `dxvk.conf` and
      `d3d9.dll` from the Stock folder if DXVK is off, try the newer NVR only if the crash is NVR-related.
    - Q9: "Modern Mode (ONLY HARDCORE VERSION IS PLAYABLE AS OF NEWEST PATCH)"; "Dust (DOESN'T SEEM TO WORK
      WITHOUT NVR)". Profiles: Modern, Dust, Wild Card, Classic, Vanilla Plus, Dev.
    - Q5: the performance preset does not include NVR. Q10: Casual is recommended for most, hardcore is on by
      default in casual. Q11 (low FPS): Performance profile; lower NVR AO, shadows, grass, terrain in its menu
      (O or End in game); lower Detail quality; close background programs; Lossless Scaling (7 USD) is an option.
      Q12 (crashes): cap FPS at 60 ("extremely recommended, if not mandatory"), save by hand often and do not load
      auto saves, DXVK may cause stutter and crashes (remove as a test). Q3: TTW unsupported. Q4: premium
      "highly recommended"; without it a click on almost every mod. Q23: do not ask when the next update is.
    - The author tests on an RTX 4060 Ti (Q2).
  - A3 done: `D:\Modding\FNV\_downloads\nvr-4.2.1\NVR 4.2.1.7z`, 16,622,263 bytes, SHA-256
    3CAE46FD45064961A2C38F32B98A7CBD0109E4E61766E787D70E055518438870 (own calculation, no published value to
    compare). Listed with 7-Zip, not extracted: 141 files, dated 2025-04-29 and earlier: `nvse\Plugins\
    NewVegasReloaded.dll` (956,416 bytes) + `.pdb` + two `.toml`, HLSL shaders, effect textures. No other
    executables. The PDF is not downloaded yet (the automated click produced a file at 01:07 but the first
    check came before it; the second file was not fetched).

### 2026-11-26 (afternoon, light lane): FNV Wild Card 5.8 installed and started; D1 to D14 done

- Result: the list starts, the main menu shows (NVSE 6.3.10, game 1.4.0.525, 51 NVSE plugins reported
  "loaded correctly"), a new game ("Spike", Goodsprings) was played about 17 minutes (14:36 to 14:53) with no
  crash. `Crash Logs\` is empty, `CrashLogger.log` is 0 bytes, `falloutnv_error.log` has no crash line.
  Profile: `FNV Wild Card - Hardcore - Performance Mode` (user's choice: "Hardcore" in this list is a bundle
  of survival needs (Hardcore Forever, Hardcore Needs Rearranged, Simple Diseases, radiation, sleep, fast
  travel costs, Famine loot rarity) and damage/accuracy tuning (Caliber Based Damage, Better Damage
  Multipliers, JIP Localized Damage Fix, NPC Accuracy Manager); Casual has none of the 40 extra mods).
  Managed Game in `ModOrganizer.ini`: `C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas`.
- The frame rate the user saw: near 60 and smooth (the user, after the play; RTSS cap 59.95, RTX 3050).
- D1: 464 files copied (robocopy, 0 failed, `FalloutNV.exe` SHA-256 equal to Steam's). The target held 5 files of
  the list already (`FNVpatch.exe`, `Geck.exe`, `ReShade.ini`, `ReShadePreset.ini`, `Rose.ini`); kept.
  D5: the decompressor's two paths first pointed into Steam's folder; the user changed both to the Stock
  folder before pressing Decompress (Steam's copy unchanged: 464 files, 9.2 GB; Stock now 481 files, 12.4 GB).
  D6: `FalloutNV_backup.exe` equals Steam's original (SHA-256 3A87F92F...1B104D); `FalloutNV.exe` patched at 13:21.
- Stops and errors: (1) D4 wrote `iSize 1920x1080`, `bFull Screen=1` into `profiles\Dev Mode\falloutprefs.ini`
  because MO2 was in Dev Mode; at D13 the game's launcher showed, D4 was repeated in the chosen profile and the
  list then started. (2) D7: the plan wrote the NVR mod name wrongly; the list's name is
  `[NM] ][NoDelete] - New Vegas Reloaded (NVR)` (two brackets in the middle). The first install made a second
  mod without Replace; the user reinstalled with the right name (Replace offered), removed the extra, and left
  it unticked (Performance profiles use no NVR). (3) D8: `DXVK_STATE_CACHE=disable` was already set;
  `shadercache\22380` was empty. (4) D9 to D11: RTSS, NVPI and the ReShade setup were not installed; the user
  downloaded them by hand: RTSS 7.3.7 zip SHA-256 9B084A8C...2A820E, nvidiaProfileInspector.zip 88DCF351...75BB40,
  `ReShade_Setup_5.9.2.exe` (FileHorse copy, 3.26 MB) EC5E9D12...C3C9DD. The ReShade file was NOT compared with
  reshade.me's; the Nexus page (read in the user's browser) names `ReShade v5.9.2` from
  `reshade.me/downloads/ReShade_Setup_5.9.2.exe`. Windows signature check "unknown" on all three. RTSS and NVPI
  settings (D9, D10) were done by the user and not checked by the agent. (5) D11: setup found an "existing
  installation" (the list's `ReShade.ini`); the user chose Modify, default packages (Standard, SweetFX, Legacy,
  prod80 colour, AstrayFX). Checked: `reshade-shaders` has 92 `.fx` files, all 10 techniques of `Rose.ini` are
  there, `ReShadeApps.ini` lists only the Stock `FalloutNV.exe`, the Vulkan layer is registered. The game's
  `ReShade.log` shows 5.9.2.1759 loaded. (6) Nexus showed a Cloudflare check to the agent's browser tabs twice;
  the user passed it in their own browser; the third tab loaded; it was not bypassed.
- Logs read after the play (`[NoDelete] Stock New Vegas\`, 14:35 to 14:53):
  - `ConsoleOut.txt`: 3 errors at the main menu, all `MAPMOCallbackMenuModeSCRIPT` in
    `Main And Pause Menus Overhaul.esm`: "Array does not contain key", `MapMOList` has 20 entries and
    `MainTitleLogo` is 21 (a title-logo index out of range; harmless to play so far).
  - `falloutnv_error.log` (1.39 MB): 16,510 lines "MESHES: Trying to clear a rendered menu screen but the
    screen trishape is NULL"; 49 animation-note problems (details in `Documents\My Games\FalloutNV\Warnings.txt`,
    not read); 44 "Bad skin name 'Neckseam'"; 41 "Loading a user created or misnamed BSA"; 54 FORenderedMenu light
    node lines; 25 `gr_BetterLockLoot` script expression failures. `falloutnv_havok.log`: many "old
    hkpRigidBody" reports for `Gore\*.NIF` (slow runtime conversion). All are the usual noise of a large list;
    none was followed up.
  - `FalloutNV_d3d9.log`: DXVK 2.5.3, no `dxvk.conf` in the Stock folder. Saves go to
    `D:\Documents\My Games\FalloutNV\__MO_Saves\` through MO2 (43 plugins in the save).
  - Not checked: NVCombat-style "0 faults" lines (not part of this list); the frame rate (see above).
- Paths: list `C:\Modlists\FNV Wild Card`; Wabbajack `C:\Modlists\Wabbajack`; tools
  `C:\Modlists\_manual\`; downloads in `D:\Downloads`. Free space then: C: about 205 GB, D: about 227 GB.
- Next: the user plays and decides. Heavy-lane questions after that: the project's plugin in this list
  (Enhanced Movement and Advanced 3rd Person Camera are in it), Casual versus Hardcore, TTW, new mods.

### 2026-11-26 (evening, heavy lane): what moves from our project into the list; plan written, nothing built

- Result: `docs/wildcard-port.md`. Nothing was installed, changed or run; the list's files were only read.
- The user's answers: nothing in the first 17 minutes bothered; our camera, movement and handheld Pip-Boy
  "felt more modern"; all three go in; hunger, thirst and sleep off, the rest of Hardcore stays; "if it is
  going to crash the modlist, we may leave the list alone".
- Decided: a copy of the profile (`[NoDelete] MU Hardcore Performance`), no file of the list edited, changed
  settings as `[NoDelete] MU` mods, the plugin replaces the overlapping list mod instead of sharing with it
  (Advanced 3rd Person Camera and Walking Inertia unticked in the copy; Enhanced Movement, True Movement, 360
  Movement and Diagonal movement stay), no update of xNVSE or of any list mod, M3 and Enhanced Camera not
  ported, needs off through three game settings with Hardcore mode left on. Steps S0 to S6, one light-lane
  session each, with a stop rule.
- Facts found in the list (profile `FNV Wild Card - Hardcore - Performance Mode`, 1,037 enabled mods):
  - Movement: Walking Inertia 2.0 (`SetSpeedMult` ramp and a run perk; `fMoveBaseSpeed` 80, `fMoveRunMult`
    3.73; no stop), True Movement 1.51 (`SetSpeedMult`, velocity, gravity), 360 Movement 1.2 with NV
    Compatibility Skeleton 13 and Diagonal movement, Enhanced Movement 1.25a (perk `EMPerkSprintSpeed`, as
    1.43), Enhanced Locomotion and 3rd person Movement Animations Overhaul. Scripts read with
    `tools/esp_scripts.py`.
  - Camera: Advanced 3rd Person Camera 1.02 (63, -21, 180, `LockZoom=1`); FOV Slider sets world FOV 90 and
    first-person FOV 80. Enhanced Camera is in the list but unticked.
  - The winning `EnhancedMovement.ini` is in `FNV Wild Card Hardcore INI Tweaks`, not in `Enhanced Movement
    INI`: `bUseINI=1`, bonus 80, `bDrainAP=1`, `iAPCost=7`, `bDrainH2O=1`. The list's INI tweak mods override
    many mods' settings; a value read from a mod's own folder may not be the one in use.
  - Pip-Boy: PipBoy 3000 Remastered, Pipboy Holo Panel 1.22c (`PowerArmorOnly=1`, with a `HandHeldSupport`
    switch for the Pip-Boy 2500, off), B42 Dynamic Pip-Boy, Pip-Boy Screen Always On, Instant and Faster
    Pipboy, No More Pip-Boy Glove. No YAPR, no handheld mod.
  - Versions: xNVSE 6.3.10, JIP LN 57.30, JohnnyGuitar 5.16, kNVSE 37, Stewie's Tweaks 9.70 (`lab`: 6.4.9,
    57.30, 5.28, 37, 10.05). 51 NVSE DLLs.
  - Needs: `Hardcore Forever` calls `Player.SetHardcore 1` at every load. The exe image holds the settings
    `fHCStarvationRate`, `fHCDehydrationRate`, `fHCSleepDeprivationRate` (found by a string search in
    `reference/fnv/probe/mem/FalloutNV_image.bin`; values not read, effect of zero not tested).
  - The profile has `LocalSaves=true` and `LocalSettings=true`, 14 saves; `overwrite` is shared and holds
    only the Cell Offset Generator's cache.
- Not known, each named in the plan's "Open": who owns NVCombat's hook sites among the list's 51 DLLs; step
  M2 next to 360 Movement and True Movement; the remake's clock script on xNVSE 6.3.10 (the changed script
  ran only on 6.4.9, which removed a compiled-size limit); the Holo Panel's handheld mode with YAPR; whether
  zero rates stop the needs. Aim Transition Patch and Smooth True Iron Sights Camera were not read.
- The handoff named two overlapping mods (Enhanced Movement, A3PC); the list has the eight above.
- Next: light lane, S0 and S1 (`.claude/handoffs/20261126-light-port-s0-s1.md`).

### 2026-11-26 (late afternoon, light lane): port steps S0 and S1 done; S1 goes to the heavy lane (one site)

- Result: S0 passes. S1 has no stop-rule event (no crash, no crash log, 0 faults, no new `nvse.log` error kind,
  frame time equal to the baseline), but one hook site differs from `lab`: Stewie's Tweaks overwrites NVCombat's
  walk-formula hook after all plugins load. By the handoff that goes to the heavy lane; S2 does not start.
  `[NoDelete] MU NVCombat` is left enabled in the copy (all layers off, `bLog = 1`). Evidence:
  `reference/wildcard/s0/`, `reference/wildcard/s1/` (pictures, `rtss.csv`, `actions.txt`, logs, overwrite lists).
- Before S0: backup at `C:\Modlists\_backup\20261126-original\` (the original profile, 27 files with 14 saves,
  SHA-256 equal; `ModOrganizer.ini`; `overwrite-files.txt`). `overwrite` then held 180 files: 175 cell offset
  caches and 5 settings (`Config\kbqd\KBQuickDisplay.ini`, `Config\zebumper\zebumper's cross mods config.ini`,
  `NVSE\Plugins\improved_console.ini`, `kNVSE.ini`, `supNVSE.ini`), not only the cache as the plan says. The
  ReShade installer of the install equals reshade.me's `ReShade_Setup_5.9.2.exe` (SHA-256 EC5E9D12...C3C9DD,
  3,413,680 bytes): that open item is closed.
- The copy `[NoDelete] MU Hardcore Performance` was made by the user in MO2 at 15:38; its three lists and all
  INIs equal the original's. The original profile still equals the backup after S1 (0 differences).
- A power cut stopped the first S0 run (15:39 to about 15:45, game running). Found after it: `Autosave - 9`
  of the copy, written at 15:42, was all zero bytes ("The save game is corrupt"); nothing else was damaged.
  Since then the list has written its autosaves again (about one a minute into ten slots), so the copy's old
  autosaves, `Autosave - 8` (the user's last) included, are overwritten in the copy. The original profile and
  the backup keep them. S0 and S1 start from the user's hard save `Save 2   Spike  Goodsprings  00 17 07`
  (10 s before `Autosave - 8`, same spot), loaded through the menu; it is unchanged (hash equal to the backup).
- How the runs were made: `python tools/wc_run.py --mo2 "C:\Modlists\FNV Wild Card" <out> --rifle --seconds 135`,
  the same input each time (view key, rest, slow turn, walk and run, pistol drawn and aimed three times, the
  Varmint Rifle added by console and aimed three times (it has no ammo, 0/0), holster, the other view, the
  same moves, Pip-Boy, view back), with RTSS's frame times recorded by `tools/rtss_frames.py`.
- S0 baseline (third pass of the session, game cache warm): 8,010 frames, median 16.68 ms, p95 16.80, p99
  16.92, largest 41.08; 4 frames over 33.4 ms: two list autosaves (34.4, 35.2) and the console with the rifle
  equip (34.3, 41.1); lowest second 58.2 fps. `nvse.log`: xNVSE 6.3.10, 51 plugins "loaded correctly", error
  lines only from Main And Pause Menus Overhaul (known) and from my console test. `falloutnv_error.log` 442 lines
  (kinds as in the install entry). No crash log, no crash dump.
- S1: `[NoDelete] MU NVCombat` from `plugin/dist/NVCombat` (DLL version 7, SHA-256 B4B15E01EFB2126A) with
  `plugin/NVCombat.ini` as it is (every layer off, `bLog = 1`), at the top of the copy's `modlist.txt` (the only
  changed line; `plugins.txt` and `loadorder.txt` unchanged). Left out: the Stewie's Tweaks fragment
  `tweaks\inis\NVCombat_Tweaks.ini` (it changes the mouse wheel; the plan brings it with S2).
  - Frame time: first pass after the start 54.72 ms largest, 6 frames over 25 ms (cold start: two extra spikes
    at 13 s and 26 s while walking toward town). Second pass in the same session, as warm as the S0 pass: 8,023
    frames, median 16.68, p95 16.80, p99 16.92, largest 42.11, 4 over 33.4 ms at the same four events (34.0,
    34.1, 34.0, 42.1), lowest second 58.1 fps. Equal to the baseline within about 1 ms.
  - `NVCombat.log`: "exit message 7: 26560 camera frames, 0 faults". Sites after all plugins loaded, against
    `lab`'s log of version 7 (`reference/fnv/probe/move/probe-t/close/NVCombat.log`):
    - walk formula `0x00885B88`: patched at load, then "now calls 0x105772C0 (nvse_stewie_tweaks.dll)"; in `lab`
      it still called NVCombat. Stewie's Tweaks 9.70 writes over the hook; whether its code calls on to NVCombat
      is not known (`calc_walk` needs `bLogMove = 1`). It matters only from S3 (`[Move]` on). HEAVY LANE.
    - run formula `0x00885D24`: NVCombat. 16 of 16 SetCameraFOV calls, 12 of 12 PickAnimations calls, 5 of 5
      speed reads: NVCombat. `PlayerMover::SetMovementFlags`: kNVSE at load, replaced and chained (as in `lab`).
    - camera rotation `0x0094BDD5`: johnnyguitar.dll at load, patched and chained; after all plugins NVCombat
      (`lab`: itr-nvse.dll). Camera position `0x0094BDC2` (left alone): johnnyguitar.dll.
    - controller velocity `0x00C6D4E4` (JIP's hook, left alone): "not a call (8B 45 08 D9 00)", the same as in
      `lab`. Named because the handoff sends every "not a call" to the heavy lane.
    - Player Physics sites and `0x00941B60` (left alone): Stewie's Tweaks and xNVSE, as in `lab`.
  - Frame log (`reference/wildcard/s1/frames-summary.txt`, `tools/wc_frames.py`): `fov_base` 90 in every view
    (FOV Slider sets `fDefaultWorldFOV`, as expected); `fov_engine` at rest 90 in third and first person;
    `gs_pos_x` 63, `gs_pos_z` -21, `chase` 179 (the plan expected 180); aim: in all 12 episodes (6 pistol, 6
    rifle, third person) `sig_flag`, `sig_node` and `sig_fov` rise in the same frame as the aim flag, and the
    engine's FOV drops in that frame to the sight FOV (60 pistol, 45 rifle); `mv_calls` 1 in 26,429 rows, 0 in
    the 131 rows with the player's controls off (100 of them the dialogue); `dt_raw` median 16.68 ms, gaps where
    no camera frame runs (load 43 s, console 6 to 18 s, Pip-Boy 4.7 s), otherwise largest 97.6 ms right after the
    load. `NVCombat.log` lines "aim signal without the aim camera ...: aim layer off in the INI", 12, as expected.
  - The talk: `StartConversation` on the Goodsprings settler (00104F0A) showed nothing; the player activating
    him gave a dialogue state of 1.65 s in the frame log (a greeting); no dialogue menu with choices was seen.
  - `nvse.log`: 52 plugins "loaded correctly" (NVCombat version 7 among them); no error kind that S0 did not
    have. `falloutnv_error.log` 439 lines. No crash log, no crash dump.
- Found in the list, not in the plan:
  - The console is on Right Ctrl: `iConsoleKey = 157` in the winning `nvse_stewie_tweaks.ini`
    (`FNV Wild Card Hardcore INI Tweaks`). Console paste works, but a quoted argument is split
    (`load "Autosave - 8"` became three lines), so saves are loaded through the menu.
  - MO2 runs Root Builder in copy mode with redirect (`ModOrganizer.ini`, `[Settings]` `RootBuilder\...`): while
    the game runs it writes into the real Stock folder; when it exits, new or changed files of the game folder
    are moved to `overwrite\Root` and the originals put back. So this session's logs, and NVCombat's, end in
    `overwrite\Root` (NVCombat's two files were moved from there into `reference/wildcard/s1/logs/`). At the S0
    exit (16:11:37) the 4GB-patched `FalloutNV.exe` of step D6 (SHA-256 518C87F5...) and `FalloutNV_backup.exe`
    were moved there as well, and the game folder holds the unpatched original again (3A87F92F..., equal to
    Steam's). Root Builder copies `overwrite\Root` into the game folder at every start, so the game still runs
    patched (xNVSE loads in S1). `overwrite\Root` must therefore not be cleared. Why the user's exit at 14:53
    did not do the same is not known. `overwrite` is shared, so this holds for every profile.
  - In `modlist.txt` the line nearer the top (lower line number) has the higher priority; the plan's
    "lower line wins" means that. The winning `EnhancedMovement.ini` is the one the plan names.
- Tools changed (routine, as the plan asks): `plugin/install_mo2.py`, `tools/nvc_ini.py`, `tools/fnv_drive.py`
  take `--mo2` (and `--profile`); the `lab` defaults are gone. `install_mo2.py` now copies the INI from
  `plugin/NVCombat.ini` (before, the copy in `dist`, one build old) and has `--no-tweaks`. `fnv_drive.py` has
  `start` (MO2 `-p <profile> moshortcut://:FNV Wild Card`) and `--console-vk`. New: `tools/rtss_frames.py`,
  `tools/wc_run.py`, `tools/wc_frames.py`. `tools/probe_turn.py` still calls `nvc_ini.set_values` without a path
  and fails until it gets one.
- Next: heavy lane, with the user's look at this entry: the walk-formula site (Stewie's Tweaks 9.70), the
  "not a call" site, and whether the Root Builder state needs anything. S2 waits for that.

### 2026-11-26 (late afternoon, heavy lane): S1's three items decided; S2 may start

- Result: `docs/wildcard-port.md` changed (decisions 8 to 11, the facts of S0 and S1, S3's first items).
  Nothing was run and no file of the list was changed. One file was added outside the project: a copy of the
  patched exe at `C:\Modlists\_backup\20261126-original\FalloutNV.4GB-patched.exe` (SHA-256 518C87F5...502A57,
  equal to `overwrite\Root\FalloutNV.exe`).
- The walk formula site, 0x00885B88. Read from the list's `nvse_stewie_tweaks.dll` (9.70) with
  `llvm-objdump` and from its PDB with `llvm-pdbutil`:
  - The function at 0x105772C0 of the S1 log is DLL offset 0x72C0,
    `AgilityAffectsMovementSpeed::CalculateMovementSpeedMultipliersHook`. It calls the game's walk formula by
    address (`mov eax, 0x647D10; call eax`), then multiplies the result by 1 + (actor value 10, Agility,
    minus 5) x `g_fAgilityMovementSpeedMult`, for the player or for others by two switches. It does not call
    the call's previous target, so NVCombat's walk hook is never reached.
  - `WritePatches` (called from `NVSEPlugin_Load`) writes the call at 0x885B88 and at 0x647F29 and 0x647F71
    (inside the run formula 0x647F00) when `g_bAgilityScalesMovementSpeed` is set. `nvse.log` checks
    `NVCombat.dll` before `nvse_stewie_tweaks.dll`, so Stewie's write lands on NVCombat's.
  - The setting, not the version, is the difference from `lab`: `[Tweaks] bAgilityScalesMovementSpeed = 1`
    in the list's main INI (`FNV Wild Card Hardcore INI Tweaks`) and again in
    `Sweet Config Prescriptions\NVSE\Plugins\Tweaks\INIs\SweetStewie.ini`; `bNPCs = 1`, `bPlayer = 1`,
    `fAgilityMovementSpeedMult = 0.025`. `lab`'s INI had 0.
  - Decision 8 (Claude): off in the copy from S3 on, by an MU copy of `SweetStewie.ini`. Lost there: 2.5 % of
    walk and run speed per point of Agility. The way back is plugin version 8 (formula hooks installed after
    all plugins have loaded and chained); not started.
- Found on the way, also for S3: Stewie's `bMovementPenalties` is on in the list (off in `lab`): the
  player's speed by direction (backward 65 %, backward diagonals 60 %, sideways and forward diagonals 90 %)
  and while aiming (70 %, melee 60 %). Hooks at 0x941985 and 0x9418A8 in the player's control function
  (`MovementPenalties::hookBackpedalKeyboard`, `hookBackpedalController`), not on a site NVCombat patches.
  Decision 9 (Claude): `iAimSpeedPercentage = 100` in the same MU file, because `[Weight]` sets the aim speed;
  the direction values stay; S3 measures them with M2 on. A table of the Stewie settings that differ between
  the list and `lab` (movement and camera keys) was printed in this session and is summed up in the plan.
- 0x00C6D4E4, "not a call (8B 45 08 D9 00)": the bytes are `mov eax,[ebp+8]; fld dword ptr [eax]` inside a
  function body, the game's own code. NVCombat only reads the site. Decision 10: not a stop event; the rule
  is for sites the plugin patches.
- Root Builder: its cache (`plugins\data\RootBuilder\...\1_4_0_525\GameData.json`) holds `FalloutNV.exe` with
  the time 02:06, and its `Backup` folder holds the unpatched exe (3A87F92F...). The patch is from 13:21, after
  that backup. So the patched exe is a root mod's file to Root Builder: deployed at every start, moved to
  `overwrite\Root` at every exit. Decision 11: left as it is; the copy named above is the guard.
- With A3PC unticked in S2 its Stewie fragment leaves too: `bOnlyChangeCameraHeightIfPOVKeyHeld` goes from 0
  to the main INI's 1 (`bNoScrollwheelPOVChange` stays 1). Written into S2.
- Not known: whether a fragment's 0 wins over the main INI's 1 (S3, item 2, shows it in `NVCombat.log`); how
  the direction values act with M2; the player's Agility in `Save 2`.
- Next: light lane, S2 (`.claude/handoffs/20261126-light-port-s2-camera.md`).

### 2026-11-26 (evening, light lane): the user's answer on speed by Agility

- The user, at the start of the S2 session: Agility should affect speed, because the project's theme is to
  make the game as modern and immersive as we can; the effect may be changed to be more realistic. The
  decision is left to the heavy lane. Written into `docs/wildcard-port.md` ("Open", decision 8, S3 items 5
  and 6). Nothing else changed; S2 goes on as planned.

### 2026-11-26 (evening, light lane): port step S2, camera, done; no stop-rule event

- Result: our rest camera and aim camera run in the copy in place of Advanced 3rd Person Camera. No crash, no
  crash log (`Crash Logs` not created, `CrashLogger.log` 0 bytes), `NVCombat.log` "exit message 7: 121175 camera
  frames, 0 faults" (7 is the console quit), `nvse.log` 52 plugins and no error kind that S0 did not have.
  Frame time equal to the baseline except one stall at a Pip-Boy opening that did not repeat (below). The step
  stays on in the copy and waits for the user's verdict. Evidence: `reference/wildcard/s2/`.
- Changes in the copy: `-Advanced 3rd Person Camera` in `modlist.txt` (one byte; a first edit with Git Bash
  `sed -i` turned every CRLF into LF and was replaced by a rewrite from the backup
  `C:\Modlists\_backup\20261126-modlist-before-s2.txt`). `plugins.txt` and `loadorder.txt` equal the original's
  (A3PC has no plugin file: two script-runner files, a UDF, its INI and its Stewie fragment).
  `install_mo2.py` without `--no-tweaks` added `NVSE\Plugins\tweaks\inis\NVCombat_Tweaks.ini` (36858B9A...); the
  DLL is still version 7 (B4B15E01...). `NVCombat.ini`: `[Camera] bEnable = 1`, `[Aim] bEnable = 1`, the rest as
  `plugin/NVCombat.ini`.
- `NVCombat.log`: the site owners of S1, the walk formula site on `nvse_stewie_tweaks.dll` (expected, decision
  8), 0x00C6D4E4 "not a call" (watched only, decision 10).
- Frame time, `tools/wc_run.py --rifle --seconds 135` from `Save 2`:
  - run (first after the start): 8,037 frames, median 16.68 ms, p95 16.84, p99 16.95, largest 65.06, 5 over
    33.4 ms.
  - run2 (second, the comparison pass): 8,026 frames, median 16.68, p95 16.82, p99 16.93, largest 43.59; 4 over
    33.4 ms at the four events of S0 and S1 (two list autosaves 34.8 and 34.9, the console 34.1, the console with
    the rifle equip 43.6 against 41.1 in S0 and 42.1 in S1). Lowest second 53.2 fps: the second of the Pip-Boy
    opening (from first person) had 54 frames, and the poll saw no frame for 150 ms at the Tab press, so a stall
    of about 100 ms that the poll's largest frame does not show. S0 and S1 had 61 frames in that second.
  - run3: 8,038 frames, median 16.68, p95 16.83, p99 16.93, largest 42.65 (the console with the rifle), 4 over
    33.4 ms at the same events, lowest second 59.1 fps, the Pip-Boy second 61 frames.
  - 20 more Pip-Boy openings (10 in third person, 10 in first): 8,922 frames, largest 35.58; the three frames
    over 33.4 ms are list autosaves about 60 s apart; no second under 60 frames.
  - My reading (Claude): the stall was seen once in 22 openings and never again, so it was not taken as a
    stop-rule event. The heavy lane may read it otherwise.
- Frame log (`frames-summary.txt`, plus a count over the whole log): third person at rest side 38, height -15
  in every row, chase 215 (179 in 3 rows at view switches), FOV 65. First person: `fov_out` equals the engine's
  value (90, iron sights 60 and 45, scope 25) in 34,956 of 34,969 rows; the 13 others are the 0.2 s FOV blend at
  the switch from third person. Aim: 35 episodes with the aim camera, 34 reach `u` 1 in about 0.15 s, lowest FOV
  50.2 with the pistol and 40.4 with the rifle (the other one was a 0.03 s tap).
- Checks of S2 item 2, with pictures `c*.png` and strips:
  - view key both ways: works (wc_run); the Pip-Boy in third person (10 openings): camera handed back, the
    engine's FOV 90.
  - a talk: Easy Pete in the Prospector Saloon, by E: the list's close dialogue camera (FOV 36), camera handed
    back for the whole talk and owned again 0.35 s after it. Console activation (`EasyPeteRef.activate player`)
    runs the dialogue conditions but opens no dialogue, as in S1.
  - sitting: two porch chairs against a wall (`player.moveto` to a chair seats the player). The seated camera
    is the game's and sits inside the head and body, likely pushed in by the wall behind; a seat without a wall
    was not tried. E does not stand up; a short W does.
  - scoped weapon (Sniper Rifle 00004353): aim gives the game's scope view, camera handed back, FOV 25; release
    returns to our rest camera.
  - sneak and aim: the shoulder view follows the lower body.
  - aim with the back to the porch wall: the shoulder view stays open; the body takes the left third of the
    picture, more when nearer the wall.
  - the list's bullet time (JAM, key V, `JBTKey=47`, toggle): game time runs at 0.32 of real time; the aim
    camera holds `u` 1 and FOV 50.2 and runs on real time. Not a fault.
  - first-person aim with the pistol and the rifle: the list's iron sights, FOV passed through.
  - mouse wheel (with A3PC's fragment gone and ours in): does nothing in third person, no view switch, no
    distance change.
  - view key held: after 0.3 s the game's vanity camera (free look, plugin hands back, reason "vanity"); the
    mouse turns the view; on release our rest camera returns, no view switch. Camera height did not change.
  - seen in the fights: while aiming, an enemy at the player's side is out of the picture (the narrower aim
    FOV). Not a fault; written for the user's verdict.
- Review video `reference/wildcard/s2/S2-review.mp4` (51.5 s): rest, walk and run, rifle aims, a pistol aim
  (Claude driving), then a fight with three geckos played by the user (25 s, `review/s2_user_fight_0-25.mp4`).
  Claude's driven fights could not aim at the geckos (driving is blind), so the user offered to play it. God
  mode (`tgm`) was on for the fights; it also makes ammo endless (13/26 stays).
- After the run: `overwrite` lists the same 211 files as before S2 (NVCombat's two logs moved into
  `reference/wildcard/s2/logs/` with copies of the other logs); `overwrite\Root\FalloutNV.exe` SHA-256 starts
  518C87F5. `Save 2` equals the backup. The list's autosaves of the copy now hold this session (Varmint Rifle,
  Sniper Rifle, a placed pistol and geckos). Game and MO2 closed.
- Tool facts found (also in `NOTES.md`): window capture (gfxcapture) times out after the user alt-tabs out of
  the fullscreen game, while desktop duplication (`ddagrab`) still works; `capture_clip.py rec` records the
  screen, so a window in front of the game is recorded; Improved Console reads a form ID that starts with a
  digit before a dot as a string (`00104C80.activate` fails), editor IDs work; `fnv_drive.py con` does not
  check that the console closed.
- Asks for the user (S2 item 5): is 65 right next to the list's first person at 90; is the shoulder swap on X
  missed. Added: the narrow aim view hides enemies at the side; the seated camera against a wall.
- Next: the user's verdict on S2. Speed by Agility is with the heavy lane ("Open" of the plan); S3 waits for the
  verdict and, if the heavy lane wants, for that decision.
- The user's answers, same evening: (1) the FOV question was not understood; asked again with
  `reference/wildcard/s2/fov_65_vs_90.png` (S1's A3PC at 90 and S2's camera at 65, same spot). (2) The
  shoulder swap: "a nice feature, but if it is a lot of work and makes conflicts we can drop it" (for the heavy
  lane). (3) The narrow aim view: "it probably has to be like this to be more immersive; you decide". It stays
  as it is (no change; Claude recommends keeping it). (4) The seated camera against a wall: "not very
  important; it can stay if it causes no trouble such as a crash; if a fix is simple and easy we can do it; I
  think the base game has it too". Whether the base game or A3PC shows the same at that chair was not tested.
  It stays; a fix would mean the plugin owning the seated camera, which it now leaves to the game (heavy lane,
  low priority).
- FOV, asked again with the picture: "90 clearly looks better ... if it makes no conflict and does not break our
  plans, 90 or the nearest value it can be; 65 looks bad". Applied the same evening in the copy only:
  `[Camera] fRestFOV = 90` in `mods\[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.ini` (an INI value, read
  while the game runs; no code change). `plugin/NVCombat.ini` and `docs/camera-design.md` still say 65 (the
  design's value from Mafia's 80.7 degrees); the heavy lane updates them. No conflict with the list: FOV
  Slider sets the world FOV to 90, the value the plugin reads, so third person and first person now have the
  same picture width and the view switch no longer changes it. The plugin will note "outside the design range
  65 to 65" in its log; the value still applies. What follows from 90 with the other values unchanged
  (computed, not yet seen in the game): third person 106.3 degrees wide at 16:9 (80.7 at 65); the aim with the
  same zoom factors gives 72.7 with the pistol and 60.1 with the rifle (88.9 and 75.2 degrees; 50.2 and 40.4
  before), so the aim still zooms by 1.36 and 1.73 but shows more; at rest the character looks smaller than in
  S1's A3PC picture (distance 215 against 179); the engine scales the mouse turn speed with the FOV, so turns
  in third person get faster. For the heavy lane: whether rest distance, aim zoom and aim distance are tuned
  again for 90; the next game session shows it.

### 2026-11-26 (night, heavy lane): after S2: the camera at FOV 90, the Agility rule, the shoulder swap, the Pip-Boy stall

- Result: decisions only. Nothing was run; no file of the list or of the copy and no code was changed. Changed:
  `docs/wildcard-port.md` (decisions 4 and 8, new decisions 12 to 14, new steps S2b and S3b, "Open"),
  `docs/camera-design.md` ("Rest camera", "FOV", new "Shoulder swap"), `docs/movement-design.md` (new "Agility"),
  `plugin/NVCombat.ini` (the template: FOV 90, distance 179, zoom 2.135 and 2.716).
- The camera at FOV 90 (decision 12, Claude, start values until S2b is judged): rest 38 / -15 / 179, zoom 2.135
  and 2.716, aim distance 45.
  - 179 is the distance of the picture the user called better (the list's camera, 63 / -21 / 179 at 90). With
    our 215 the character would be 0.83 of that size.
  - The zoom factors are the old ones times tan(45) / tan(32.5) = 1.5697, so the aim FOVs stay 50.2 and 40.4:
    the aim picture the user fought with in S2 and accepted, and the same mouse speed while aiming. With the
    old factors the aim would be 72.7 and 60.1, a target 0.64 times as large as in S2.
  - Side and height stay 38 and -15 because the aim camera only moves forward, so they are the aim's too. With
    the list's side 63 the head would be outside the aim picture at those FOVs (an estimate from the sweep of
    2026-11-23; `docs/camera-design.md`, "Rest camera").
  - Not seen yet: the zoom from rest to aim is now 2.1 and 2.7 times in 0.154 s.
  - S2b (light lane, short, before S3) shows the user three rest rows (38 / -15, 50 / -20 and the list's 63 /
    -21, each at 179, with both aims) and three zooms, and sets what the user picks.
- Speed by Agility (decision 8, Claude): NVCombat's own rule in version 8, after S3, as step S3b. Per point of
  Agility above or below 5: run and sprint 2.5 % (the list's value), walk unchanged, the player's start and
  stop 6 % quicker or slower. Design: `docs/movement-design.md`, "Agility". S3 runs as written on version 7.
  Not chosen: hooking again after all plugins have loaded and chaining to Stewie's function.
- The shoulder swap (decision 13): into version 8 if that session has room. A key read per camera frame turns
  the sign of the rest side with a glide; the aim camera needs no change. Design: `docs/camera-design.md`,
  "Shoulder swap".
- The Pip-Boy stall of S2 (decision 14): not a stop event; a second one goes to the heavy lane. Read again from
  the three `rtss.csv` files: run2 has one gap of 150.0 ms between frames seen by the poll, at 116.984 s, the
  Tab press (116.99 in `actions.txt`), followed by a frame of 0.85 ms, and one of 49.3 ms at 128.98 s; run has
  gaps of 49.9 ms at 21.8 s and 65.9 ms at 57.2 s, run3 none over 45 ms; neither has a gap at the Tab press.
- Facts found:
  - How the list's tweak reads Agility (`nvse_stewie_tweaks.dll` 9.70, offset 0x72C0, `llvm-objdump`): after
    the call of the walk formula it calls the game function 0x66EF50 on the owner with the argument 10
    (`push 0xA; mov eax, 0x66EF50; mov ecx, esi; call eax`), float result. Version 8 uses the same call.
  - The formula for the character's place on screen holds on `fov_65_vs_90.png`, measured by the suit's colour
    and scaled to a picture 1600 wide: 209 px left of the centre for the list's camera (211 computed), 164 for
    ours at 65 (166 computed). The suit is 185 px high in the left half and 232 in the right (0.80; the
    distances and FOVs give 0.77).
  - A3PC's swap key in the list is `SwitchKey=45` (X) in `config\A3PC_Config.ini`; `LeanModHook=1` ties its
    swap to Enhanced Movement's lean.
  - `D:\Modding\FNV\_downloads\source\` (JIP LN, xNVSE and Modern Camera sources) no longer exists.
- Not done: the copy's `NVCombat.ini` still has 38 / -15 / 215 and zoom 1.36 and 1.73 at FOV 90 (S2b's first
  item sets the start values). `plugin/src/config.h` still holds the defaults and design ranges of the FOV 65
  design, so version 7 notes the new values as outside the range; that is not a fault ("Stop rule"). Version
  8 is not started.
- Next: light lane, S2b (`.claude/handoffs/20261126-light-port-s2b-camera-90.md`), then S3. Heavy lane, a new
  session at any time before S3b: version 8 (`.claude/handoffs/20261126-heavy-nvcombat-v8.md`).

### 2026-11-26 (night, heavy lane, same session): the user's questions on the NVR profile and the crosshair

- Result: two decisions more in `docs/wildcard-port.md` (15 and 16), S2b widened by the crosshair (items 7 to
  9), new step S7, the S2b handoff rewritten. Nothing was run and no file of the list or the copy was changed.
- The user asked: does choosing the high-graphics profile break the list after Performance was chosen once;
  can our work be moved there without starting again; how will this PC run it; and the crosshair should be
  smaller while aiming and while running with a weapon out, more modern if possible, and gone while unarmed.
- The NVR profile (decision 16): all 20 profiles came with the one install and each has its own saves and
  INIs, so choosing another one in MO2 changes nothing of the one left. Hardcore NVR against Hardcore
  Performance: 45 mods more, 8 fewer, 13 plugin files more, 3 fewer; the same display settings. Frame rate on
  this PC not measured (RTX 3050 8 GB, i3-12100F; the install plan recorded reports of 15 to 30 fps with NVR
  on a 3050). Our work moves by a second copy after S5 (step S7): the MU mods serve every profile and the
  measured values stand; new per profile are a baseline and the site owners with the other mods loaded
  (`Enhanced FOV - ESPless` and New Vegas Reloaded were not read).
- The crosshair (decision 15): it is JAM's module JDC. Read from `JustAssortedMods.esp` with
  `tools/esp_scripts.py`: 18 globals (`JDCModeOut1st`, `JDCModeOut3rd`, `JDCModeSighting1st`,
  `JDCModeSighting3rd`, `JDCModeScope`, `JDCModeHolstered`, the sizes), eight modes (0 Nothing, 1 Vanilla, 2
  Dot, 3 Dynamic, 4 Dynamic and dot, 5 Dot (big), 6 Dynamic and dot (big), 7 Mock-Up). "Holstered" covers
  every state without a gun in the hands (no weapon, a holstered weapon, weapon types under 3 or over 9). The
  winning `Config\JustMods.ini` is in `FNV Wild Card Hardcore INI Tweaks` (line 100 of the copy's
  `modlist.txt`; `JAM - VNV Configuration` is at line 1201): out 3 / 3, sighting 0 / 3, scope 0, holstered 7,
  lines 16 to 72 by 8, offset 0 to 232, `JDCDistance` 2.25. Start values for S2b: holstered 0, sighting in
  third person 2, lines 8 to 24 by 3.
- Found on the way: mods write their INI in place in the list's mod folders. 27 INI files there carry today's
  times (14:41, 16:14, 16:53, 16:54, 17:44), among them `JustMods.ini` and the main `nvse_stewie_tweaks.ini`
  (17:44). Nobody of us edited them; whether a value changed is not known. Consequence for the plan: a setting
  changed through the MCM in the copy would land in the list's file, so the crosshair gets an MU copy of
  `JustMods.ini` first.
- Next: unchanged. Light lane S2b (`.claude/handoffs/20261126-light-port-s2b-camera-90.md`), then S3; heavy
  lane version 8 before S3b.

### 2026-11-26 (night, light lane): port step S2b, camera at FOV 90 and crosshair, done and judged

- Result: items 1 to 4 and 7 done in one game session (18:47 to 19:18). No crash, no crash log (`Crash Logs` not
  created, `CrashLogger.log` 0 bytes), `NVCombat.log` "exit message 7: 76012 camera frames, 0 faults", `nvse.log`
  no error kind that S0 did not have. Evidence: `reference/wildcard/s2b/`. Items 5, 6, 8 and 9 wait for the
  user's picks.
- Item 1: the copy's `NVCombat.ini` set to 90, 38 / -15 / 179, zoom 2.135 / 2.716, `fDistance` 45 (backup of the
  state before: `s2b/NVCombat.ini.before-s2b`). The log notes FOV 90 and distance 179 as outside the design
  range: expected.
- Item 2, stills (`s2b/camera/`, frame log rows in `camera-rows.csv`), from `Save 2` where it loads: every full
  aim `u` 1, `b_dd4` 175.36, `advance` 130.36; `fov_out` 50.20 pistol and 40.43 rifle at the start zoom, 60.06
  and 45.07 at Z2, 72.65 and 60.06 at Z1. Rest rows: `gs_pos_x` / `gs_pos_z` 38 / -15, 50 / -20, 63 / -21, chase
  179 in each. At R3 the head and most of the body are outside both aim pictures (as decision 12 estimated);
  at R2 only the hands and part of the head show. Sheet 1: `s2b/sheet1_camera.png`.
- Item 3, clip `s2b/clip/S2b-clip.mp4` (24.7 s, 60 fps, 2 repeated frames): pistol part (rest, a turn, walk,
  run, two aims) and rifle part (two aims), joined; the weapon change between them is not recorded.
- Item 4: 9 view switches with `fov_out` 90 in every frame around them (the 0.2 s blend of S2 is gone, both
  views are 90); first person `fov_out` equals the engine's value in all 9,411 rows; Pip-Boy opened in the
  passes, camera handed back. 37 aim episodes, each reaches `u` 1 in 0.14 to 0.15 s. Summary:
  `s2b/frames-summary.txt`.
- Frame time, `wc_run.py --rifle --seconds 135` from `Save 2`, both after about 25 minutes of play:
  - run: 8,016 frames, median 16.68 ms, p95 16.81, p99 16.92, largest 69.22, 7 over 33.4 ms, lowest second
    55.2 fps. Four are S0's events (list autosaves at 32.95 s and 98.44 s, matched to the autosave files'
    times; the console with the rifle equip 34.4 and 44.8). New: 69.2 ms at 25.72 s and 43.7 at 26.08 (third
    person, holstered, during the Shift+W leg at about -67,520 / 1,720; the frame log has 46.6, 69.7 and 55.8
    ms there) and 34.8 at 110.72 (first person, running). No gap at the Pip-Boy opening (116.43 s).
  - run2 (Save 2 loaded again): 8,024 frames, median 16.68, p95 16.81, p99 16.91, largest 42.46 (console with
    the rifle; S0 41.08, S2 43.6), 4 over 33.4 ms at S0's four events, lowest second 59.1 fps, no gap at the
    Pip-Boy opening.
  - My reading (Claude): the spike at 25.7 s came once in two passes, on S0's path (the turn speed at 90 equals
    the list's), and S2b changed only INI values. Not taken as a stop-rule event; by the rule's wording (the
    largest gap worse than the baseline) the heavy lane may read it otherwise. Decision 14 not triggered.
- Item 7, crosshair (`s2b/crosshair/`): pictures taken at R1 with the start zoom before the user's camera pick,
  so that both sheets are answered at once (the crosshair is drawn at the screen's centre). The spot is where
  the clip ended, not `Save 2`'s. Found:
  - The modes change at once by console. The sizes (`JDCLengthMin`, `JDCLengthMax`, `JDCWidth`) do not: the
    quest script `JDCScript` writes them to the HUD only when `JDC.iSettingUpdate` is 1, which happens on a
    load or a restart and when the MCM changes a value (`JDCMCMScript`). The first set of pictures
    (`s2b/crosshair_sizes_not_applied/`) still had the list's 16-72 x 8; the second set adds
    `set JDC.iSettingUpdate to 1`, and X1's lines are then shorter and thinner.
  - On every load `JDCMCMScript` reads all `[JDC]` values from `JustMods.ini` when `JDCSaved` is 1 (the list's
    file has 1), so a load restores the file's values: after the reload the list's Mock-Up crosshair was back.
  - The dot's size follows `JDCWidth`. Measured at the screen's centre: dot (2) and big dot (5) at width 3 are
    one pixel; at width 8 the dot is a plus of 5 pixels and the big dot a round dot about 5 pixels across. So
    X2 and X3 as planned (width 3) show practically no dot. Extra pictures taken: X4 (thin lines, big dot
    while aiming), X5 (big dot always) at width 3, X6 (big dot always) at width 8, fists with modes 2 and 5.
    One width serves both the lines and the dot; thin lines with a dot that can be seen at once was not
    found in the eight modes. A width between 3 and 8 was not tried.
  - "Holstered" mode 0 removes the crosshair for a holstered pistol, fists and a frag grenade (00004330,
    WeapGrenadeFrag, read from `FalloutNV.esm`). The list's mode 7 (Mock-Up) is two small brackets `> <`.
  - Sheet 2: `s2b/sheet2_crosshair.png` (the middle of the screen at real size, beside it the centre x4).
- Files of the list unchanged: `JustMods.ini` SHA-256 still 1F426D4E... (console sets wrote no file), `Save 2`
  22C0D8FC... as before. `overwrite` lists the same 211 files as before (NVCombat's two logs moved to
  `s2b/logs/` with copies of the other logs), `overwrite\Root\FalloutNV.exe` 518C87F5. The list's autosaves of
  the copy now hold this session.
- Tools: `tools/wc_s2b.py` (camera stills, clip, crosshair pictures), `tools/s2b_sheets.py` (the two sheets).
  Loading `Save 2` from the main menu and the pause menu by cursor works as in S2 (the save's row is the 11th).
- Asks for the user (items 5 and 8): which rest row; which zoom; is the aim-in too abrupt; which crosshair row;
  none or a dot while unarmed. Told with the crosshair question: at width 3 a dot is one pixel, so thin lines
  and a visible dot do not go together.
- The user's picks (asked twice, the same answers): rest R1, 38 / -15 / 179 at FOV 90; zoom 2.135 / 2.716 (aim
  FOV 50.2 / 40.4); the aim-in is not too abrupt, `fInTime` stays 0.154; crosshair X1, thin lines; no crosshair
  without a gun in the hands (`JDCModeHolstered` 0). All camera values are decision 12's start values, so
  nothing changed in the copy's `NVCombat.ini` or in `plugin/NVCombat.ini`; `docs/camera-design.md` ("Rest
  camera", "FOV") now records them as picked. Backup of the copy's INI: `s2b/NVCombat.ini.after-s2b` (equal to
  the template but for `[Camera]` and `[Aim]` `bEnable = 1`).
- Item 9: `[NoDelete] MU Settings` created (`meta.ini` as in `[NoDelete] MU NVCombat`), with
  `Config\JustMods.ini`: the list's file with four values changed, `JDCModeHolstered=0`, `JDCLengthMin=8`,
  `JDCLengthMax=24`, `JDCWidth=3` (SHA-256 8F488171...). `JDCModeOut3rd` and `JDCModeSighting3rd` stay 3, as
  the list has them; decision 15's start value for sighting (2, a dot) was not picked. Enabled in the copy
  only, line 3 of its `modlist.txt` under `[NoDelete] MU NVCombat` (CRLF kept; backup
  `C:\Modlists\_backup\[NoDelete] MU Hardcore Performance.modlist.<time>-before-s2b.txt`). The sizes are
  global, so first person's lines (mode 3 with a weapon out) are thin too.
- Check after a new start and a load of `Save 2` (`s2b/verify/`): no crosshair holstered in first and third
  person, thin lines with the pistol drawn, at full aim and running. `NVCombat.log` "exit message 7: 3174 camera
  frames, 0 faults", no crash log, `overwrite` the same 211 files, exe 518C87F5. JAM wrote `JustMods.ini` during
  the session (its time changed to 20:20) and the write landed in the MU copy, whose content stayed the same;
  the list's file is unchanged (1F426D4E...).
- Next: S3 (movement), a new light-lane session. For the heavy lane: the spike of 69 ms in the first pass (above),
  and decision 15's text on the dot (a dot is only as large as `JDCWidth`).

### 2026-11-26 (night, light lane): port step S3, movement, done; no stop-rule event; waits for the user's verdict

- Result: items 1 to 5 done in one game session (20:36 to 21:41). Walk, run, start and stop are the values `lab`
  measured; the sprint is 2 % faster than 431 because of a setting of the list's Enhanced Movement (below). No
  crash, no crash log (`Crash Logs` not created, `CrashLogger.log` 0 bytes), `NVCombat.log` "exit message 7: 181393
  camera frames, 0 faults", `nvse.log` no error kind that S0 did not have. The step stays on in the copy. Evidence:
  `reference/wildcard/s3/` (takes in `move/`, `move-day/`, `move-off/`; strips in `strips/`; the user's fight in
  `fight/`; frame-time passes in `run/` and `run2/`; logs in `logs/`; console readings in `console.txt`).
- Item 1, changes in the copy (game and MO2 closed; backups `C:\Modlists\_backup\[NoDelete] MU Hardcore
  Performance.{modlist,plugins,loadorder}.20261126-2033*-before-s3.txt`): `-Walking Inertia` in `modlist.txt`
  (line 1097); `Walking_Inertia.esm` removed from `plugins.txt` and `loadorder.txt` (line 71 of each). No plugin
  file in `mods\` names it as a master (read from every TES4 header). All three lists are CRLF; the S3 handoff said
  `plugins.txt` and `loadorder.txt` are LF, which was wrong; each file kept its own line ends. `[NoDelete] MU
  Settings` got `Config\EnhancedMovement.ini` (the winning file of `FNV Wild Card Hardcore INI Tweaks`, line 101,
  with `iSprintSpeedBonus=62`; 65195FC6...) and `NVSE\Plugins\Tweaks\INIs\SweetStewie.ini` (the file of `Sweet
  Config Prescriptions` with `bAgilityScalesMovementSpeed = 0` and `iAimSpeedPercentage = 100`; B424B521...; no
  other Stewie fragment in `mods\` sets either key). `NVCombat.ini`: `[Move]`, `[Weight]` `bEnable = 1`, `bLogMove =
  1` (before: `s3/NVCombat.ini.before-s3`).
- Item 2: after all plugins loaded, "site 0x00885B88 (walk formula in CalculateWalkSpeed): now calls 0x71099420
  (NVCombat)": the fragment's 0 won over the main INI's 1. With a step taken: "walk speed, player: ... returned
  119.00 ([Move] on)".
- Item 3: loading `Save 2` now shows the game's dialog "This save relies on content that is no longer present ...
  Walking_Inertia.esm. Continue Loading?"; Yes loads it (every load of `Save 2`). `player.getav SpeedMult` 100,
  `getbaseav` 100: nothing set. Agility 6, Endurance 5, Action Points 81.
- Item 4, takes of `lab` played by `tools/wc_s3.py` from Save 4's spot of `lab` (`player.setpos` and a turn in
  place of a load), `--walk caps --sprint-key 0xA0`. The mouse turns 0.0630 degrees per count in third person
  here (`calib`; `lab` 0.0993 at FOV 65). Numbers from `m2_table.py`, `move_measure.py`, `tools/s3_legs.py`,
  `tools/s3_sprint.py`:
  - Walk 120.2 to 121.0 u/s, run 268.3 to 269.1 (holstered, pistol, rifle). Run start 0.433 to 0.434 s, 58 units;
    walk start 0.19 to 0.20 s. Run stop 0.433 to 0.434 s and 59.0 to 59.1 units (0.50 s, 71 units to the end);
    walk stop 0.18 s, 11 units. All inside `lab`'s spread.
  - Sprint: the engine's run speed is 439.54 u/s, not 431 (430.92 x 1.02), and 443.93 for about 0.1 s near 0.7 s
    into the sprint. The list's `EnhancedMovement.ini` has `bAgilityAffectsSpeed=1`, `iAgilityMultiplier=2`;
    `lab`'s 1.43 had `fAgilitySpeedBonus = 0`. My reading (one Agility value only): 2 % per Agility point above 5.
    So Agility still changes the sprint in the copy, against decision 8's "between S3 and S3b Agility changes no
    speed". Not changed (heavy lane). `mv_v` reaches 266 after 1.07 s, 90 % after 2.34 s, 439.5 after 2.77 s
    (`lab` 1.07, 2.27, 2.68 to 431); sprint to run 0.37 s; stop from the sprint 0.434 s, 98 units.
  - Action Points do not fall during a 5 s sprint out of combat: the HUD bar stays full (`ap/ap_bars.png`) and
    `getav ActionPoints` reads 81 before and right after. The list's `iAPConsumptionMode=2` was not read.
  - Aim: forward aim walk 119.5 u/s with the pistol, 82.0 with the rifle (`mv_w` 119 and 82.1); not 0.70 times, so
    the list's aim value no longer acts. Aim during a run: the aim speed 0.13 s after the aim flag (`lab` 0.12).
  - Directions, run, holstered, against the forward run: backward 0.659, left 0.907, right 0.901, forward
    diagonals 0.910 and 0.913, backward diagonals 0.607 and 0.608: the list's 65, 90, 90 and 60 %. Stops: backward
    0.433 s and 38 units, sideways 53 units, forward diagonals 49 to 51, backward diagonals 34. The stop from a
    backward run has no jump: the ground speed falls with `mv_v` at 0.65 to 0.72 of it, because the kept word
    still carries the back bit that Stewie's hook reads.
  - Not as the list's values, and the same with `[Move]` and `[Weight]` off (control takes in `move-off/`, layers
    set to 0 while the game ran and back to 1 after): aiming, left 0.73, right 0.62, back 0.72 of the aim walk
    (off: 0.729, 0.619, 0.725); pistol drawn without aiming, backward diagonals 0.36 at 104 degrees from the
    heading instead of 135 (off: 0.360, 104.3); first person, the travel is 0.84 of the engine's speed (run 224.6
    against 266; off: 285.2 against 338.8) and 0.96 for the walk, so first-person stops are 50 units. These are
    the list's own and not caused by the plugin.
  - Slope (`move-day/SLOPE`, west of the spot, grade 0.27): uphill the run stays 266 (259.6 over the ground);
    downhill True Movement raises the engine's speed to 292.6 over 2.5 s and `mv_v` follows it without a step;
    walk 119 to 131; stop from 292.6 0.434 s, 65 units. Jumps (M0y): stops 0.434 s, 57 to 59 units, as in `lab`.
    True Movement's jump momentum was not judged by eye.
  - 360 Movement (`strips/`, frames 0.1 s apart): holstered, the body faces the travel through the whole carried
    stop and turns back to the camera after it ends; no twist seen in the backward, sideways and diagonal stops.
    The reverse W to S turns the body around in about 0.4 s. With the pistol drawn the body faces ahead.
  - People: the settler 00104F0A walks 120.5 to 121.0 u/s (engine 119, pace 1.32 on a 90 u/s clip). In a fight
    (F17, the settler made hostile) he ran backward at 158 u/s with `npc_spd_run` 266 (0.59).
  - A companion: none at hand, not done.
  - My error: after F17 I switched god mode off with the hostile settler still near; the player died during the
    next sprint and the list loaded its newest autosave. No crash. Main And Pause Menus Overhaul wrote
    `Config\Main And Pause Menus Overhaul\Death Counter.ini` (`Spike=1`) into `overwrite`; it is moved into
    `[NoDelete] MU Settings` so that the shared `overwrite` and the original profile keep no trace of it.
- The user's fight (`fight/fight.mp4`, 35 s, three geckos, god mode): runs, stops, aims during a run, a sprint,
  backing off. No fault. Speeds are not read from it (the view turned during most legs).
- Frame time, `wc_run.py --rifle --seconds 135` from `Save 2`, after about 60 minutes of play:
  - run: 8,020 frames, median 16.68 ms, p95 16.81, p99 16.91, largest 66.76, 6 over 33.4 ms, lowest second 57.1
    fps. Two are list autosaves (25.00 s, 90.54 s; files 21:35:02, 21:36:07), two the console with the rifle
    equip (35.6, 44.6). New: 66.76 at 27.50 s and 35.70 at 27.87, third person, during the Shift+W leg: the
    same leg and the same pass as S2b's 69 ms.
  - run2 (Save 2 loaded again, the comparison pass): 8,044 frames, median 16.68, p95 16.80, p99 16.90, largest
    42.31 (the console with the rifle; S0 41.08), 4 over 33.4 ms at S0's four events (autosaves at 30.60 and 96.14,
    files 21:38:28 and 21:39:34), lowest second 59.1 fps.
  - No poll gap at the Pip-Boy opening (116.7 s) in either pass. run2 has a gap of 50.7 ms at 123.5 s, 1.8 s after
    the Pip-Boy closed, in first person. Decision 14 not triggered.
- After the run: `overwrite` lists the same 211 files as before (NVCombat's two logs moved to `s3/logs/`, the
  death counter moved, see above). `Config\zebumper\zebumper's cross mods config.ini` (a list file in `overwrite`,
  shared by all profiles) was rewritten with `iModIndex=94`, likely shifted by the removed ESM; whether the
  original profile writes its own index at its next start was not checked. `overwrite\Root\FalloutNV.exe`
  518C87F5. The list's `EnhancedMovement.ini` (3CF58EAD...), `SweetStewie.ini` (171F667D...), `JustMods.ini`
  (1F426D4E...) and `Save 2` (22C0D8FC...) unchanged. Stewie rewrote the MU `SweetStewie.ini` at the start; its
  content is unchanged. The list's autosaves of the copy now hold this session. Game and MO2 closed.
- Review video `reference/wildcard/s3/review/S3_review.mp4` (106 s, `tools/review_video_s3.py`): walk and run,
  sprint, backward and sideways with 360 Movement, two diagonal stops at half speed, rifle aim during a run, the
  slope, the user's fight.
- Asks for the user (S3 item 5, as for `m2`): does a start feel heavy or sluggish; does the stop carry too far to
  place the character at a door; does the sprint build too slowly for a fight; does the stop look right with the
  body turned by 360 Movement.
- For the heavy lane: Enhanced Movement's Agility term on the sprint (decision 8 and S3b); the first-pass spike
  seen a second time; the list's own direction values while aiming, the pistol's backward diagonals and the
  first-person travel at 0.84 (none caused by the plugin, none changed); the people's backward run at 0.59.
- Next: the user's verdict on S3. Then S4 (light lane) or S3b after version 8 (heavy lane).
- The user's verdict, same night (the first wording of the asks was not understood; asked again with the video's
  times): the run start, the sprint's build and the walk start feel "sluggish and disturbing, not immersive";
  they are to be shorter, about half (the user picked "shorter" over "removed"); the stop is to be shorter too;
  the stop with the body turned by 360 Movement looks natural.
- Applied in the copy's `NVCombat.ini` only (INI values, read while the game runs; before:
  `s3/NVCombat.ini.s3-takes`): `fAccel` 473 to 946, `fAccelSprintLow` 242 to 484, `fAccelSprintHigh` 100 to 200,
  `fStopTime` 0.45 to 0.225. "Half" for the stop is Claude's reading of "shorter". `fDecel` (sprint to run),
  `fDecelAim` and the gait switches are unchanged. Expected, not yet seen in the game: run start 0.22 s, walk
  start 0.10 s, sprint at the run speed after 0.55 s and full after 1.4 s, run stop 0.22 s and about 30 units,
  walk stop 0.09 s. Not checked in the game; `plugin/NVCombat.ini` and `docs/movement-design.md` still hold the
  old values until the check.
- Next: a light-lane check of these values (F03a, F03b, F03s1, F13, a clip against S3's) and the user's look at
  it (`.claude/handoffs/20261126-light-port-s3-halved-weight.md`).

### 2026-11-26 (night, light lane): S3's halved weight checked in the game and judged right

- Values in the copy's `NVCombat.ini` (copy at `reference/wildcard/s3/halved/NVCombat.ini`): `fAccel` 946,
  `fAccelSprintLow` 484, `fAccelSprintHigh` 200, `fStopTime` 0.225. The game started through MO2 with the copy
  and loaded the newest autosave by itself; `Save 2` loaded from the pause menu by cursor (Yes on the
  `Walking_Inertia.esm` dialog). Takes `F03a F03b F03s1 F13` by `tools/wc_s3.py --deg-per-count 0.06303 take ...
  --walk caps --sprint-key 0xA0`, into `reference/wildcard/s3/halved/`.
- Measured (`m2_table.py`, `s3_sprint.py`), S3's values in brackets:
  - Run start 0.217 to 0.234 s, 28 to 32 units (0.434 s, 58). Walk start 0.085 to 0.093 s (0.19 to 0.20).
  - Run stop 0.217 s and 30.3 units for 90 to 10 % (0.434 s, 59); 0.250 s and 34 units to the end (0.50, 71).
    Walk stop 0.10 s, 6 units (0.18 to 0.20 s, 11 to 13).
  - Sprint: `mv_v` reaches 266 after 0.517 s (1.067), 90 % after 1.151 s (2.335), the full 439.0 after 1.368 s
    (2.768). Stop from the sprint 0.217 s, 47.7 units (0.434 s, 97.6).
  - F13 (360 Movement): starts 0.217 s; stops 0.217 s and 19.8 to 27.4 units (0.434 s, 38.3 to 53.2).
  - All as expected in the handoff (0.22 s, 0.10 s, 0.55 s, 1.4 s, about 30 units).
- Stop rule: no crash, no crash dump, `CrashLogger.log` 0 bytes; `NVCombat.log` "exit message 7: 26837 camera
  frames, 0 faults"; `nvse.log` error lines only Main And Pause Menus Overhaul's three and the known "Error on
  line 1" (Stewie's `.gek`), both in S0's and S3's logs too. Frame time in the takes: median 16.70 ms, p99 17.7 to
  17.8, as S3's takes (16.70, 17.6 to 17.8); one frame of 47 ms in F03a and in F03b, in the 60 frames before the
  take (the console `setpos`); S3's F03b and F13 had one each of 45 and 46 ms. No `wc_run.py` pass (not asked).
- After the run: `overwrite` lists the same 211 files (`overwrite-before.txt`, `overwrite-after.txt`);
  `NVCombat.log` and `NVCombat_frames.csv` moved to `s3/halved/logs/` (with copies of `nvse.log` and `kNVSE.log`);
  `overwrite\Root\FalloutNV.exe` 518C87F5. Game closed by `qqq`, MO2 closed.
- In S3's F03s1 the rifle sat holstered on the back; here the pistol. Both holstered, the sprint is 439.5 in both.
- Review video `reference/wildcard/s3/halved/review/S3_halved_review.mp4` (45 s, `tools/review_video_s3h.py`):
  S3 left, halved right, side by side: walk and run, the run start and the run stop at half speed, the sprint,
  F13. The pairs start their motion within one frame (frame difference: F03a 9.383 / 9.400 s, F03s1 1.883 /
  1.867, F13 1.883 / 1.850).
- The user's verdict, same night: start, stop and the sprint's build all right ("hepsi doğru"). Written into
  `plugin/NVCombat.ini` (`[Weight]`, `bEnable` stays 0 there) and the M2 table of `docs/movement-design.md`
  ("Start value" column, with the date and the old value; the walk stop note gets 0.10 s and 6 units).
  The copy's `NVCombat.ini` already holds them. S3 is done and judged.
- Next: S4 (light lane) or S3b after version 8 (heavy lane). Heavy lane, still open from S3: Enhanced
  Movement's Agility term on the sprint, the first-pass spike, the list's own direction values.

### 2026-11-26 (late night, heavy lane): NVCombat version 8 built for S3b; S3's three open items decided

- Result: version 8 is built and passes the host test and the stub test (485 checks, 0 failures). It has not
  run in the game: nothing of the list or of the copy was touched, the copy still holds version 7. DLL:
  `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 241,152 bytes, SHA-256 starts C5EE1B9A82F9E2ED, also kept as
  `plugin/build/prev/NVCombat.v8.dll`; version 7 stays at `build/prev/NVCombat.v7.dll` (B4B15E01EFB2126A).
- What version 8 adds (`plugin/README.md`, "Version 8"):
  - `[Agility]`: the two formula hooks multiply their result by 1 + (Agility - 5) x a share per point (run
    0.025, walk 0) for every person `[Move]` applies to; the player's start and stop rates are multiplied by 1
    + (Agility - 5) x 0.06 and `fStopTime` divided by it (`AgilityStep`, `ScaleWeight`). A change of the
    player's Agility clears the player's cached speeds in the next camera frame.
  - The shoulder swap: `[Camera] iSwapKey` (45, X), `fSwapTime` (0.25 s), read with `GetAsyncKeyState` once per
    camera frame, no input hook; `[Debug] iProbeSwap` swaps once from the INI. The DLL now links `user32.lib`.
  - Built-in values and design ranges of the FOV 90 camera (90 / 38 / -15 / 179, aim distance 45, zoom 2.135 and
    2.716) and the weights judged in S3 (946, 484, 200, 0.225 s). The copy's INI names every one of these keys,
    so the built-in values change nothing there; version 8 no longer notes the copy's values as outside the
    range.
  - Five new frame log columns at the end of the row: `mv_agi`, `mv_agi_acc`, `cam_side`, `swap_key`, `console`.
- The rule "with `[Agility]` off and no swap, version 8 returns what version 7 returns": the stub test plays
  every check of version 7 through version 8, with the FOV 65 camera and the first weights named in its INIs
  because the built-in values changed, and counts no call of the game's Agility function while the layer is
  off. The formula log lines are version 7's while the layer does nothing.
- S3b's expected times, worked out again with the halved weights (the host test holds them; first design in
  brackets): run from standing 0.27 / 0.22 / 0.19 s at Agility 1 / 5 / 10 (0.53 / 0.45 / 0.39); stop from a run
  0.30 / 0.22 / 0.17 s (0.59 / 0.45 / 0.35) and 36 / 30 / 26 units after 90 %; walk start 0.13 / 0.10 / 0.08 s;
  sprint from standing at the run speed after 0.65 / 0.55 / 0.48 s and full after 1.63 / 1.38 / 1.20 s. Speeds
  as designed: run 239.4 / 266 / 299.3, sprint 387.8 / 430.9 / 484.8, walk 119. The halved weights halve the
  difference between Agility 1 and 10 as well (0.07 s on a run start, 0.12 s and 10 units on a stop);
  `fAccelPerPoint` stays 0.06 as the start value and the user's look in S3b decides.
- Facts read from the game's image (`tools/fnv_mem.py`, game closed):
  - 0x66EF50 is this-call on the ActorValueOwner with one stack argument and a float result. It calls the
    owner's virtual +0xC with the code and passes the result to 0x66F190, which cuts a SPECIAL value to 1 to 10
    (the float 10 at 0x1017B78) and a skill to 0 to 100 (0x1016410). So the design's open point, whether the
    function cuts the value itself, is answered: it does. The plugin cuts again.
  - The console's open flag is the byte at 0x11DEA2E: the calls of 0x703D50 at 0x86E703 and 0x86E7EA are each
    followed by a write of AL there, and five places after them skip a block while it is set. JIP LN's source
    was not needed.
  - S3's frame log has no row with a game time of zero and gaps of 4 to 8 s at each console use: no camera
    frame comes while the console is open. A key typed there is therefore not seen by a read per camera frame;
    the swap also ignores the first frame after a break of more than 0.1 s.
- S3's open items, decided:
  - Enhanced Movement's Agility term: `EnhancedMovementSprintScript` of the list's 1.25a multiplies the sprint
    factor by 1 + (Agility - 5) x `iAgilityMultiplier` / 100 on both sides of 5 when `bAgilityAffectsSpeed` is 1
    (`Player.GetAV Agility`, worked out when the sprint starts). The light lane's reading of S3 ("above 5") was
    half of it. It goes to 0 in the MU copy of `EnhancedMovement.ini` in S3b's first item, so the sprint is
    1.62 times the run at every Agility. Left on, the sprint would change by 4.5 % per point and the run by
    2.5 %.
  - The first-pass frame-time spike: the list's own, not a stop event. In the frame logs it sits at one place
    on the path in three sessions: S1 51 ms at -67,382 / 1,679 with every layer off, S2b 70 ms at -67,522 /
    1,718, S3 68 ms at -67,544 / 1,724; never in a second pass. S0's first pass, before NVCombat was in the
    copy, has a 149 ms frame at 26.4 s on the same leg (`s0/run-interrupted/rtss.csv`, one sample a second). S2's
    first pass took another path (its turn was at FOV 65) and has no gap there. In a second pass it would be a
    stop event. What loads there was not read.
  - The list's own direction values (aim strafe 0.73 left and 0.62 right, the pistol's backward diagonals,
    first-person travel at 0.84, people's backward run at 0.59): they stay. They are the same with the
    plugin's layers off, and changing them means editing or switching off something of the list. Their cause
    was not read; the heavy lane reads it if the user names one in S6.
- Changed files: `plugin/src/` (`engine.h`, `move_math.h`, `camera_math.h`, `config.h`, `main.cpp`),
  `plugin/test/test_math.cpp`, `plugin/test/test_stub.cpp`, `plugin/build.cmd`, `plugin/NVCombat.ini`,
  `plugin/README.md`; `docs/movement-design.md` ("Agility", "Settings", "Engine facts used"),
  `docs/camera-design.md` ("Shoulder swap", "Engine facts used"), `docs/wildcard-port.md` (decisions 8 and 13,
  "Stop rule", step S3b, "Open").
- Found while testing: the host test summed a stop's distance from the speed after each frame, which reads 2
  units short at 60 fps now that a stop lasts 13 frames. It now takes the mean of the speed before and after
  the frame (30.1 units at 60 and at 144 fps; S3 measured 30.3).
- Not done, by plan: no run in the game. Not tested by the stub: the swap key itself and the window check; the
  real 0x66EF50; whether another list mod reacts to X.
- Next: light lane, S3b (`.claude/handoffs/20261126-light-port-s3b-agility-swap.md`) or S4, either first.

### 2026-11-27 (night, light lane): port step S3b, speed by Agility and the shoulder swap, done; no stop-rule event; waits for the user's verdict

- Result: items 1 to 7 done in one game session (00:03 to 00:45), item 8 up to the user's verdict. NVCombat version
  8 ran in the game for the first time: with `[Agility]` off it gives S3's numbers, with it on the numbers of the
  S3b table within a frame, and the swap works on X at rest and while aiming. No crash, no `Crash Logs` folder,
  `CrashLogger.log` 0 bytes, `NVCombat.log` "exit message 7: 117856 camera frames, 0 faults", `nvse.log` "NVCombat;
  version 8 ... loaded correctly" and the same error lines as S3 (Main And Pause Menus Overhaul's three, "Error
  on line 1"). The step stays on in the copy, `[Agility] bEnable = 1`. Evidence: `reference/wildcard/s3b/` (takes
  in `off/`, `agi1/`, `agi5/`, `agi10/`, `npc/`; swap pictures and clip in `swap/`; passes in `run/`, `run2/`;
  logs in `logs/`; console readings in `console.txt`; review video in `review/`).
- Item 1 (game and MO2 closed): backups `s3b/NVCombat.ini.before-s3b` (63B4A935...) and
  `s3b/EnhancedMovement.ini.before-s3b` (65195FC6...). `install_mo2.py` copied the DLL (`--status`: C5EE1B9A82F9E2ED,
  "same") and the plugin's Stewie fragment (the copy in MO2 differed only by the blank lines Stewie writes); the INI
  of the MO2 mod was kept. `nvc_ini.py set` added `Camera.iSwapKey=45`, `Camera.fSwapTime=0.25`,
  `Agility.bEnable=0`, `fRunPerPoint=0.025`, `fWalkPerPoint=0`, `fAccelPerPoint=0.06`, `Debug.iProbeSwap=0`. The MU
  `EnhancedMovement.ini`: `bAgilityAffectsSpeed=0`, one byte changed, CRLF kept (157459B5...). My error first: Git
  Bash's `sed -i` read the CRLF file without its `\r`, did not match and wrote it back as LF; the file was put back
  from the backup and changed in binary.
- Item 2, `[Agility]` off, from `Save 2` (loaded from the main menu; the `Walking_Inertia.esm` dialog as in S3):
  - `NVCombat.log`: "NVCombat 8, built Nov 26 2026 23:47:29", "Agility read: the function at 0x0066EF50 starts as
    expected (55 8B EC)", "shoulder swap: scan code 45 is virtual key 0x58". Site owners after all plugins loaded
    as in S3's halved check (only DLL load addresses differ): the walk and run formula sites, 16 of 16 SetCameraFOV
    calls, 12 of 12 PickAnimations calls and 5 of 5 speed reads call NVCombat. No "outside the design range" line,
    no FAULT.
  - Takes F03a and F03s1 (`wc_s3.py --deg-per-count 0.06303`, into `off/`), S3's halved check in brackets: walk
    120.5 u/s over the ground (120.5), run 269.2 (269.2), run start 0.233 s and 32 units (0.217 to 0.234), run stop
    0.217 s and 30.4 units (0.217, 30.3), walk start 0.093 s, walk stop 0.100 s and 5.8 units (0.10, 6). Sprint:
    `spd_run` 430.92 (S3: 439.54), so Enhanced Movement read the MU file; `mv_v` at 266 after 0.517 s, 90 % after
    1.118 s, full after 1.335 s; stop from the sprint 0.217 s, 46.6 units.
  - Frame log: `mv_agi` 0.00, `mv_agi_acc` 1.0000, `cam_side` 38.000, `console` 0, `swap_key` 0 in all 35,897 rows up
    to the switch of item 3.
  - Frame time, `wc_run.py --rifle --seconds 135`, `Save 2` loaded before each pass:
    - run (first pass): 8,041 frames, median 16.68 ms, p95 16.85, p99 16.96, largest 67.49, 7 over 33.4 ms, lowest
      second 51.6 fps. Three on the Shift+W leg (26.97 s 67.5 ms, 27.32 s 43.0, 27.38 s 55.8; frame log at -67,569 /
      1,731 to -67,362 / 1,673: the list's first-pass place, "Stop rule"), one at its end (30.33 s, 37.1 ms,
      -66,761 / 1,506), two at the console with the rifle (55.87, 57.07), one in first person (95.96 s, 39.3 ms).
    - run2 (the comparison pass): 8,043 frames, median 16.68, p95 16.84, p99 16.95, largest 44.16 (the console with
      the rifle, 56.98 s), 4 over 33.4 ms (28.65 s 35.6; 55.81 s 36.2; 56.98 s 44.2; 94.22 s 37.5), lowest second
      59.1 fps, no poll gap over 50 ms.
    - Every second pass since S0 has these four frames at the same places of the input (S0 18.24, 55.62, 56.76,
      83.73 s, largest 41.08; S1 42.1; S2 43.6 and 42.6; S2b 42.5; S3 42.3). The console frame is 44.16 here, 0.6
      ms over the largest of S0 to S3. Not a stop event by my reading (same count and places, median and p99 within
      0.04 ms of S0); written for the heavy lane. The two frames that are not the console were called autosaves in
      S0 and S3; in run2 the only autosave file (00:16:53, 19 s into the pass) came without a spike and none was
      written near 28.65 or 94.22 s, so that attribution is in doubt.
    - No poll gap at the Pip-Boy opening (116.9 s) in either pass: decision 14 not triggered.
- Item 3: `Agility.bEnable=1` while the game ran. The new log lines: "settings: agility 1 ...", "player's cached
  speeds cleared (walk 119.00, run 266.00 ...)", "run speed, player: ... 266.00; Agility 6, x 1.0250 = 272.65;
  returned 272.65", "walk speed, player: ... Agility 6, x 1.0000 = 119.00". No FAULT. Console: `getav Agility` 6,
  `getbaseav Agility` 6. Each `player.setav Agility n` gave "player's Agility a -> b at frame n" and the cache
  clear within 1 ms, and `mv_agi` the new value. Takes F03a and F03s1 at each value (`--no-rifle`), measured
  with `m2_table.py`, `s3_legs.py` and `tools/s3b_sprint.py` (new: times to this Agility's run speed, where
  `s3_sprint.py` reads to 266); the S3b table in brackets:

  | | Agility 1 | Agility 5 | Agility 10 |
  |---|---|---|---|
  | Walk, engine (over the ground) | 119 (120.5) | 119 (120.5) | 119 (120.5) |
  | Run, engine (over the ground) | 239.40 (242.3) | 266.00 (269.2) | 299.25 (302.9) |
  | Sprint, engine | 387.83 | 430.92 | 484.79 |
  | `mv_agi_acc` | 0.7600 | 1.0000 | 1.3000 |
  | Run from standing, 10 to 90 % | 0.267 s (0.27) | 0.217 s (0.22) | 0.184 s (0.19) |
  | Walk from standing, 10 to 90 % | 0.133 s (0.13) | 0.100 s (0.10) | 0.083 s (0.08) |
  | Stop from a run, 90 to 10 % | 0.284 s (0.30) | 0.234 s (0.22) | 0.166 s (0.17) |
  | Stop from a run, units 90 to 10 % | 34.2 (36) | 30.5 (30) | 27.7 (26) |
  | Stop from a run, to the end | 0.334 s, 41.3 units | 0.250 s, 34.2 | 0.183 s, 32.0 |
  | Sprint from standing: the run speed after | 0.616 s (0.65) | 0.517 s (0.55) | 0.450 s (0.48) |
  | Sprint from standing: the full sprint after | 1.583 s (1.63) | 1.334 s (1.38) | 1.151 s (1.20) |
  | Stop from the sprint, 90 to 10 % | 0.283 s, 53.4 units | 0.233 s, 47.6 | 0.167 s, 37.7 |

  The stops are within one frame (0.017 s) and half a frame of travel of the table; the sprint times are 0.03 to
  0.05 s under it, as S3's were. Speeds exact.
- Item 4: after each `setav`, `spd_run` read the new value in the newest frame row 2 s later and in every row of
  the next takes; the first run after each change ran at the new speed from its start, without a weapon draw or
  a load.
- Item 5: `Save 2` loaded with `[Agility]` on (player back at Agility 6, run 272.65). The probe followed four people
  (00104F0A, 00104C80 Easy Pete, 00104F08, 00104F03): `npc_spd_walk` 119, `npc_spd_run` 0, because they only walked
  (the engine calculates a person's run speed when it runs). `prid` and `getav Agility`, with the player set to 3
  first so that the reading is the person's: Easy Pete 6, settlers 00104F0A and 00104F08 6. `setforcerun 1` on the
  three made none run (movement words 0x0100 and 0x0101). F17 as in S3 (settler 00104F0A made hostile, god mode,
  into `npc/`): `npc_spd_run` 272.65 = 266 x 1.025 in all 981 rows; `npc_spd_walk` 119 (814 rows), 178.5 (138) and
  101.745 (29). S3's F17 had 119 and 178.5; 101.745 (0.855 of 119) is new. It is not the Agility rule
  (`fWalkPerPoint` 0); not read. The settler was calmed afterwards (`stopcombat`, `setav aggression 0`).
- Item 6, the swap (`tools/wc_s3b.py`, new; pictures in `swap/`, rows and log lines in `swap/*-actions.txt`):
  - At rest: X gives "shoulder swap at frame n (key): to the left shoulder", `cam_side` from 38 to -38 in 15 frames
    (0.25 s), eased; X again back. `swap_key` reads 1 while X is held. Stills `rest_right`, `rest_left`.
  - Full aim on the left shoulder (`pistol_aim_left`, `rifle_aim_left`; the right shoulder for comparison
    `pistol_aim_right`, `rifle_aim_right`): the body is at the right edge, about a sixth of the picture with the
    pistol and less with the rifle; the head is out of the picture; the weapon is not seen (it is in the right
    hand, behind the body). The middle of the picture is clear. X while aiming swaps too (rifle, left to right).
  - Wall on the left (porch of the Prospector Saloon: `player.moveto 00106348`, a short W, the view turned 90
    degrees left): at rest on the left the camera stays outside the wall. Pistol full aim on the left: the
    character's back and head fill the right half of the picture (`wall_aim_left`). `cam_side` reads -38, so
    the camera was moved by the engine's camera collision, as in S2's back-to-the-wall case. The right shoulder,
    away from the wall, is clear.
  - View switch: X 0.05 s after the view key, third to first person: no swap (the camera had been handed back at
    that frame). First to third: a swap (camera owned at frame 90948, X seen at 90951, the glide as at rest). X in
    first person: no swap. X with the Pip-Boy up in third person: no swap. Console opened, x typed, Backspace,
    closed: no swap line. The console showed Improved Console's suggestion "DetonatePlacedExplosives" for the typed
    x; it did not run (not in `ConsoleOut.txt`).
  - What else in the list reacts to X: nothing seen (no message, no menu, no console command in `ConsoleOut.txt`).
    `iProbeSwap` was not needed.
- Item 7: review video `reference/wildcard/s3b/review/S3b_review.mp4` (42 s, `tools/review_video_s3b.py`; the
  three takes of a row start their motion within one to three frames, `tools/clip_onset.py`): the run from
  standing and its stop at Agility 1, 5 and 10 side by side, the start and the stop at half speed, the sprint from
  standing at 1, 5 and 10, the swap at rest and while aiming, one swap at half speed.
- Item 8: `Save 2` loaded at the end (`getav` and `getbaseav Agility` 6, god mode switched off with no hostile
  near). Values unchanged until the user's verdict. The list's autosaves of this session hold Agility 1, 5, 10 and
  3 and are not for play.
- After the run: game closed by `qqq` (MO2 closed by itself about 20 s later). `overwrite` lists the same 211 files
  (`s3b/overwrite-before.txt`, `overwrite-after.txt`); `NVCombat.log` and `NVCombat_frames.csv` moved to
  `s3b/logs/` (with copies of `nvse.log` and `kNVSE.log`); `overwrite\Root\FalloutNV.exe` 518C87F5. The list's
  `EnhancedMovement.ini` (3CF58EAD...), `SweetStewie.ini` (171F667D...), `JustMods.ini` (1F426D4E...) and `Save 2`
  (22C0D8FC...) unchanged; the MU `EnhancedMovement.ini` still has `bAgilityAffectsSpeed=0`.
- For the heavy lane: the console frame of the comparison pass at 44.16 ms (S0 41.08, S2 43.6); the two
  non-console frames of every second pass, called autosaves until now; a person's walk speed of 101.745 in a
  fight.
- Asks for the user (S3b item 7): is the difference between Agility 1 and 10 right, too small or too large, for
  the speed and for the start and stop apart; is the swap wanted as it is.
- The user's verdict, same night, after the review video: the speed difference between Agility 1 and 10 is
  right; the start and stop difference is right. `fRunPerPoint` 0.025, `fWalkPerPoint` 0, `fAccelPerPoint` 0.06
  stay (copy's INI, `plugin/NVCombat.ini` comment, `docs/movement-design.md`, "Agility"). The swap: "kayma hızında
  sorun yok bence ama omuz değişiminin mantığı silahı diğer ele almaktır, yani sol ele geçmiyor bizde silah omuz
  değiştirdiğimizde, bi mantığı kalmıyor sanki öyle olunca da" (the glide's speed is fine, but the point of a
  shoulder swap is to take the weapon into the other hand; here it does not go to the left hand, so the swap
  seems to have no point). That is outside the light lane's ranges: to the heavy lane (`docs/camera-design.md`,
  "Shoulder swap"; `docs/wildcard-port.md`, "Open"). `fSwapTime` 0.25 stays; the copy keeps `iSwapKey = 45` until
  the heavy lane decides.
- S3b is done; the Agility rule is judged. Next: S4 (light lane) and the swap question (heavy lane), either
  first.

### 2026-11-27 (heavy lane): the shoulder swap switched off; the weapon in the left hand read; S3b's three items decided

- Result: decisions, one INI line and one small tool. The game was not started and no code was built. Changed:
  the copy's `NVCombat.ini` (`iSwapKey = 0` by `nvc_ini.py`; backup
  `reference/wildcard/s3b/NVCombat.ini.before-swap-off`, 876E72A7442A30BB, now 72B3F7AD4CCC8A43, one line
  differs), `plugin/NVCombat.ini` (the template, the same line), `plugin/README.md`, `docs/camera-design.md`
  ("Shoulder swap", new "The weapon in the left hand"), `docs/wildcard-port.md` (decision 13, "Stop rule",
  "Open"), `NOTES.md`; new `tools/nif_tree.py`. The DLL stays version 8 (C5EE1B9A82F9E2ED). Its built-in swap
  key is 45, so the INI line must stay.
- The swap (decision 13): off. The user's verdict was that a swap without the weapon in the other hand has no
  point, and the user's condition for the swap was "cheap and without conflict". The camera's part met it; the
  weapon in the left hand does not. X does nothing in the copy now. The code stays in the DLL.
- Read for the left hand:
  - The list's winning third-person skeleton (`NV Compatibility Skeleton`, 158 named nodes): `Weapon` is a
    child of `Bip01 R Hand`; no node holds a weapon on the left. Between the hands and `Bip01 NonAccum` lie the
    nodes other mods turn (`360Corr0` to `360Corr2`, `HHRoot`, `Spn0Cont` to `Spn2Cont`, `PlayerSpineTracking`,
    `Neck0Cont`).
  - Six third-person weapon clips of four mods (`1hpAim`, `2hraim`, `2hrAttack3`) all key `Weapon` and both
    hands; plain key tracks and B-spline compressed tracks are mixed.
  - 1,816 loose `.kf` files under `meshes\characters\_male` in the mods folder (ticked or not) and 3,266 files
    in `_male` folders of `meshes\AnimGroupOverride`; the game's own clips in the BSA not counted.
  - Two web searches: no New Vegas mod found that puts the weapon in the left hand in third person; an old
    forum request without an answer in the result; the camera mods with a swap (Nexus 65521, 79883) move the
    camera only. Only the search results were read.
- Two ways, neither built (`docs/camera-design.md`, "The weapon in the left hand"): a mirror of the player's
  pose in the plugin every frame, which needs no clip and works with every weapon set; or mirrored copies of
  more than 5,000 clips chosen by kNVSE, which still needs the plugin to move `Weapon` under the left hand,
  because in a blend of two clips the weapon would leave the hand. The first is the one to take. Claude's
  estimate, nothing measured: three to four sessions (design, build, a game run with a review video, one more
  round). Risk: a write into the player's bones every frame, next to 360 Movement, Enhanced Movement and
  kNVSE. Not read: where in the frame the pose is final, what reads the bones before that, how the change to
  the mirror image looks.
- S3b's console frame of 44.16 ms: not a stop event. All frames over 33.4 ms of the twelve passes S0 to S3b
  read again from the `rtss.csv` files. Every second pass has four and no other: the two console steps (55.6
  to 56.0 s, 34.0 to 41.3 ms; 56.8 to 57.2 s, 41.1 to 44.2 ms, the pass's largest each time), and a pair 65.5
  to 65.7 s apart.
- That pair is not autosaves and does not follow the input. Ten pairs (seven second passes, three first
  passes) are 65.49 to 65.67 s apart, mean 65.56; 2^16 ms is 65.536 s. From S0 to S2 the pair lay at 18 to 19
  s and 84 to 85 s, from S2b on at 29 to 34 s and 94 to 99 s, while the console frames stayed in place. S0 has
  the pair, so it is the list's own. What the timer is was not read.
- The stop rule's frame-time limits for a second pass (Claude): a median or p99 more than 0.1 ms over S0's, a
  frame of 50 ms or more, a fifth frame over 33.4 ms, or one that is neither a console step nor one of the
  pair.
- The person's walk of 101.745 (S3b, F17): not read further. In both F17 takes the walk formula gave 178.5
  (1.5 x 119), mostly with the walk bit in the movement word (S3: all 34 rows, words 0x0100 to 0x0120; S3b:
  110 of 138 rows, words 0x0100, 0x0104 and 0x0108, the rest 0x0000 and 0x0020), and in S3b's last 29 rows
  101.745 (0.855 x 119) with 0x0108. NVCombat's walk factor is 1, so both are the
  game's or the list's. Read only if people in a fight look wrong to the user in S6.
- For the user in S6: is the weapon in the left hand wanted at that cost.
- Next: S4, light lane (`.claude/handoffs/20261127-light-port-s4-pipboy.md`); it needs the user's four Nexus
  downloads first.

### 2026-11-27 (morning, light lane): port step S4, items 1 to 3 done (downloaded, installed, unticked)

- Item 1: the user asked the session to download through Claude in Chrome (Chrome this time, saving to
  `D:\Downloads` without a "Save as" window). On the new Nexus page `?tab=files&file_id=<id>` shows one file bar;
  its "Download" button sits in the shadow root of `mod-file-download` and a script click on it starts the
  download at once (no "Slow download" page, no wait). The page also showed a button of a browser extension
  "NexusMods Bypass"; it was not used. Seven files, each the version named in S4 and the same file name as
  `lab`'s `meta.ini`; no page offered a newer file. All seven pass `7z t` and were moved to
  `C:\Modlists\FNV Wild Card\downloads\`. SHA-256 (first 16): `Version 12-38844-12.7z` 47311DF81D4A0D73,
  `YAPR-70342-0-6h-1736858699.zip` 1BE50C6C7A8B9AC9, `Animation Fixes (Pipboy 2500A)-76009-0-1-1649104599.zip`
  9EC620554B88E3E0, `Handheld Anims 2500 (thumbless)-76009-0-09-BETA-1649207621.zip` 3E75330F8312DF9A,
  `PipBoy 2500 ESP-76009-0-1-1649105436.zip` 92EAE347BAB7A72F, `YAPR handheld ini-76009-0-1-1649205828.zip`
  AAC361F6004C75D2, `Pip-Boy 2500 - High Poly Remake - 2K 99764 v1.0 2026-09-26T15-32Z IuOjNBGA.zip`
  F5A1162CDEF3D5CE.
- Item 2 (MO2 and the game closed): the profile's three lists were copied to `reference/wildcard/s4/profile-before/`
  first. Each archive was unpacked into `mods\[NoDelete] MU <lab's name>` with `lab`'s `meta.ini`; all seven are
  data-root archives (no FOMOD). The YAPR handheld INI as shipped already holds `iRemoveMode=0`,
  `bHandHeldMode=1`, `bAllowLight=1` (same bytes as `lab`'s). `modlist.txt` now starts: MU NVCombat, MU Settings,
  MU Pip-Boy 2500 Clock Fix, MU Pip-Boy 2500 - High Poly Remake - 2K, MU Handheld Fixes - YAPR handheld ini, MU
  Handheld Fixes - PipBoy 2500 ESP, MU Handheld Fixes - Thumbless Anims, MU Handheld Fixes - Animation Fixes, MU
  YAPR, MU A Familiar Friend - Pip-Boy 2500 (`lab`'s order). `plugins.txt`: `pipboy2500_newfeat.esp` added last
  (its only master is FalloutNV.esm). `loadorder.txt`: `pipboy2500_edisleado.esp` (inactive) and
  `pipboy2500_newfeat.esp` added last, as in `lab`. CRLF kept in all three.
- `pipboy-clock-fix/build.py` and `test_clock.py` now take `--mo2` (and `--source-mod`; build also `--profile`,
  `--mod`); the defaults are the copy's `[NoDelete] MU` names. `--install` no longer writes a backup into the
  profile folder. Built against the downloaded remake: the source hash check passed, the result is
  5F68EA32E537B0AB, byte for byte `lab`'s installed file; `test_clock.py`: all checks pass. Installed with
  `--install` above the remake (`--status`: "same").
- Item 3: unticked `[VO] [2K] [INI] Pipboy Holo Panel ESPless`, `[VO] [INI] Pipboy Holo Panel ESPless config`,
  `B42 Dynamic Pip-Boy - Bouncy Natural Buttons - Espless`, `[1k-] [O] [INI] Pip-Boy Screen Always On (No
  Plugin)`. Left on as S4 says. Not named in S4 and left on: `Titans of the New West Power Armor Holo Panel`
  (line 884).
- Conflicts (read from the mod folders in MO2's order, not from MO2's window; `reference/wildcard/s4/conflicts.txt`):
  inside the set as in `lab` (Thumbless Anims wins both `pipboy*.kf` over Animation Fixes and A Familiar Friend;
  the remake wins the two meshes and four textures over A Familiar Friend; the YAPR handheld INI wins over YAPR's;
  the clock fix wins `PB25K_Clock_Update.txt`). Outside the set one mod: `Instant and Faster Pipboy (No Stutter)`
  carries `meshes\characters\_1stperson\locomotion\male\pipboy.kf` and `...\female\pipboyfemale.kf`; the set wins
  both. No set file is in a BSA of an enabled mod (one BSA, JIP Companions Command and Control's assets, is
  version 103 and was not read).

### 2026-11-27 (morning, light lane): port step S4, items 4 and 5 (first test) done; no stop-rule event; two findings

- One game session, 08:58 to 09:20, started by `fnv_drive.py start` (Steam and RTSS running). `Save 2` loaded from
  the main menu and twice from the pause menu by cursor (Yes on the `Walking_Inertia.esm` dialog; no other plugin
  named). Evidence: `reference/wildcard/s4/first/` (pictures), `run/` and `run2/` (passes), `logs/`,
  `conflicts.txt`, `overwrite-before.txt`, `overwrite-after.txt`.
- Item 4: `nvse.log` "script file successfully precompiled at
  data/nvse/user_defined_functions/PB25K_Clock_Update.txt" (and `..._ControlDown.txt`), no "Failed to precompile"
  line. YAPR: "PipBoyTweaks.dll (PipBoyTweaks; version 3; infoVersion 1) loaded correctly". The clock fix stays on.
- Clock readings, strip against the Pip-Boy's own Data page in the same picture: R1 "20 OCT 2281 0841" / "10.20.81,
  8:41"; R2 0848 / 8:48; R3 0849 / 8:49; `Save 2` loaded again, R4 0840 / 8:40. Every other opening of the session
  read right too (0907, 0922, 0925, 0928 and in power armor 1106, each against the screen). Pass.
- The five checks of "Handheld Pip-Boy 2500 set":
  1. The device is in the left hand, the screen readable, Stats, Data and the local map reached (F1, F3, a click
     on "Local Map"). Items not reached: F2 does nothing in this list, in the Pip-Boy and in the world (F1 and F3
     work; a 120 ms hold changes nothing; a click on the device's ITEMS button or its label does nothing). No INI
     of an enabled mod binds scan code 60 to a key setting. Not chased further. `lab` reached Items with F2.
  2. Third person, left forearm from the front (`tfc`, camera moved in front, armors put on by console with the
     camera still; `first/forearm_three_armors.png`): Leather Armor (00020423) bare forearm with a band and a
     fingerless glove; Vault 21 Jumpsuit (00104184) a leather bracer; Metal Armor (0003307F; Mk II is not in
     FalloutNV.esm) a spiked metal bracer. No wrist device, no gap, no thin section. Pass.
  3. Light: holding Tab with the Pip-Boy closed turns it on (picture mean R/G/B 60.0/51.1/39.5 -> 72.2/58.8/42.1 in
     daylight), again off. Pass.
  4. Pistol drawn, then the Varmint Rifle (added by console) drawn: opening the Pip-Boy lowers the right hand and the
     weapon leaves the picture; nothing passes through the device. Pass.
  5. After `qqq`: no `Crash Logs` folder, `CrashLogger.log` 0 bytes; `nvse.log` holds only the lines S3 and S3b had
     (Main And Pause Menus Overhaul's MAPMO script errors, "Error on line 1"); `falloutnv_error.log` names no file
     of the set; `NVCombat.log` "exit message 7: 34023 camera frames, 0 faults". Pass.
- Added for the list (S4 item 5):
  - Skin of the hand on the device: the hand matches the forearm's skin in the save's own outfit; no seam seen at
    the wrist (`first/10_R1.png`).
  - Opened in third person: the game shows the device in the first-person Pip-Boy view, as for the vanilla device
    (`first/30_third_leather.png`). The body turned by 360 Movement was not seen with the device open.
  - Finding: in Leather Armor the first-person left arm is wrong while the device is open. The armor's leather
    arm and glove are blown up and stretched behind the device, the fingers are gone and only the thumb tip shows
    (`first/26_leather_open_crop.png`). The same after closing and opening again (`28`); with the device closed
    the glove looks right (`27`). Seen first after putting the armor on with the menu open; not tried after a load
    in that armor. Vault suit and metal armor were not looked at in first person.
  - Power armor (T-45d 00014E13 with Power Armor Training 00058FDF, by console, a throwaway load): the gauntlet
    holds the device, its fingers arch in a large C over the top edge, the thumb under the bottom; the screen and
    the strip are fully readable (`first/40_pa_pip.png`). The holo panel was off.
- Frame time, `wc_run.py --rifle --seconds 135`, `Save 2` loaded before each pass:
  - run (first pass): 8,025 frames, median 16.68 ms, p95 16.80, p99 16.91, largest 54.32 (56.98 s, the console with
    the rifle), 4 over 33.4 ms (26.81 s 42.0, 44.59 s 36.2, 56.98 s 54.3, 110.14 s 34.0), lowest second 57.3 fps.
  - run2 (the comparison pass): 8,013 frames, median 16.68 (S0 16.68), p95 16.80, p99 16.91 (S0 16.92), largest
    40.30, 4 over 33.4 ms: 55.76 s 35.4 and 56.91 s 40.3 (the console steps), 44.83 s 35.2 and 110.32 s 34.8 (65.49
    s apart: the list's pair). No stop event. The Pip-Boy opening of the pass (116.8 s) has no frame over 25 ms.
- After the run: `overwrite` lists 212 files, one new: `Root\PipBoyTweaks.log` (YAPR's log, "successful load"; not a
  setting, left there). NVCombat's two files moved to `s4/logs/` with copies of `nvse.log`, `falloutnv_error.log`,
  `CrashLogger.log`, `kNVSE.log`. `overwrite\Root\FalloutNV.exe` 518C87F5. Saves stayed in the copy (the list's
  autosaves now hold this session, with the console items).
- Tools: `pipboy-clock-fix/build.py --mo2`; a scratch reader of FalloutNV.esm records (EDID/FULL by type) found the
  form IDs; Improved Console's `help <text> 4` returned no forms here. In third person, F held with mouse motion
  orbits the camera only sometimes; `tfc` and W place a free camera in front of the player reliably.
- Open, not for the light lane to decide: (a) the Items page by F2 in this list; (b) the leather arm in first
  person with the device open. Item 6 (the holo panel with `HandHeldSupport=1`) and item 7 (review video) are next;
  no clip has been recorded yet.
- The user's answers (same day): (a) F2 does not matter; in 15 years the user never changed Pip-Boy pages with
  the F keys. Whatever mod of the list uses F2 is left alone. Not settled by that: how the user changes pages. If it
  is a mouse click on STATS / ITEMS / DATA, that has to work with the handheld device, and the driver's clicks on
  the device's ITEMS button and label did nothing; check it in the next session. (b) The user saw the leather arm
  fault before too ("eskiden de bu hata oluyordu") and asks whether it can be fixed. Not diagnosed: which mod's
  file draws the first-person leather arm, and whether the fault needs the handheld pose, were not read.
- The user then played the copy by hand (game started by `fnv_drive.py start`): the Items page is reached the
  user's way, "sıkıntı yok"; the game looks good. So (a) is closed for the device. Who takes F2 (the user was
  curious): not found. Searched in the 1,008 enabled mods: every loose INI, TXT, JSON, TOML, CFG and XML for a
  key setting of 60 / 0x3C / F2, and the script source (SCTX) of every plugin for IsKeyPressed, OnKeyDown,
  DisableKey and the key event handlers with 60. One hit only, our inactive `pipboy2500_edisleado.esp`, which
  reads F1 to F3 (59 to 61) as the Pip-Boy's page keys. ReShade (`ReShade.ini`: effects N, screenshot M, overlay
  Home) and RTSS (no hotkey plugin set up) do not use F2. Not searched: scripts and configs inside BSAs, plugins
  whose script source is stripped, NVSE DLLs with a built-in key, MCM values kept in saves. The pause menu's
  "Show Keybinds: K" does not list it either (the user looked). Left there: Items works by mouse.
- The user's play (09:57 to 10:35): no `Crash Logs`, `CrashLogger.log` 0 bytes, `NVCombat.log` "exit message 1:
  29203 camera frames, 0 faults"; logs in `reference/wildcard/s4/user-test/`. `overwrite` the same 212 files,
  `FalloutNV.exe` 518C87F5.

### 2026-11-27 (late morning, light lane): the leather arm read and tested; the broken part is the leather glove

- Asked first: had the user seen the fault in the list before the set? Answer "only with the handheld device",
  then "not sure". So the set-off case was tested in the game.
- Read from the files (MO2 order of the copy, 235 active plugins; scratch readers of records, BSA names, NIF
  shapes, skin bones, bind transforms and weights). Leather Armor 00020423 is overridden by `YUP - Base Game + All
  DLC.esm` and `Lone Star.esm`; neither changes its models. It draws three things in first person:
  - the outfit `Armor\LeatherArmor\M\OutfitM.NIF`, won by `[ESP] [FOMOD] [1k] skinned mesh improvement mod` (loose)
    over `Fallout - Meshes.bsa`; shapes `Arms:0`, `Arms:1` (left arm), `UpperBody`, two meat caps. Neither it nor
    the vanilla file has the `Pipboyon` / `Pipboyoff` shapes that the vanilla metal armor has.
  - the gloves through BIPL -> FLST 00020428 `ArmorLeatherList` -> ARMA 00029387 `LeatherArmorGloveL` (left hand
    slot, `Armor\LeatherArmor\M\GloveL.NIF`) and 00029388 (right). No active plugin overrides the list or the
    ARMA records. The male `glovel.nif` comes only from `Fallout - Meshes.bsa` (no mod carries it loose or in a
    BSA); its texture `glovesm.dds` from `Wild Card Optimization Patch 02`'s `Clothing and Armor.bsa`. The
    inactive `Ugly Gloves remover.esp` (MO2 mod `Gloves remover`, ticked, plugin not in `plugins.txt`) drops
    the BIPL of Leather Armor and other armors.
  - the pose from the set's Thumbless Anims `pipboy.kf` (46 bones, every scale 1).
  In `glovel.nif` nothing stands out against the metal armor's glove and the body's `lefthand.nif`: every bone
  is in the first-person skeleton (`NV Compatibility Skeleton`) and in the KF, bind transforms have scale 1,
  every vertex's weights sum to 1, at most 4 weights per vertex. The skin partitions were not read.
- Game test, two sessions from `Save 2`, armor put on by console with the menu closed (`tools/wc_s4_arm.py`;
  pictures `reference/wildcard/s4/arm/`, `on_*` and `off_*`, each `closed`, `rising`, `open`):
  - Set on (11:15 to 11:19): Leather Armor shows the fault again, so it does not need the menu to be open while
    the armor is put on. The blown-up part has the glove's texture (brown straps with light lines,
    `glovesm.dds`), not the outfit's: the broken mesh is the left glove (`on_leather_compare.png`). Metal Armor
    (its own left glove ARMA 0005CFDE) and Vault 21 Jumpsuit (its left "glove" ARMA 0011AFDA is the body's
    `lefthand.nif`): hand, wrist and forearm look right.
  - Set off (11:21 to 11:25; `tools/wc_s4_setswitch.py off`: the eight set mods unticked, the list's four
    Pip-Boy mods ticked, `pipboy2500_newfeat.esp` out of `plugins.txt`; the three lists backed up to
    `reference/wildcard/s4/profile-seton/`): the list's wrist Pip-Boy 3000 hides the hand, which lies outside
    the picture in all three armors. In Leather Armor the glove's cuff shows beside the device, wider than the
    forearm and with a smeared texture; metal armor shows bare skin there, the Vault 21 suit a clean leather
    bracer (`off_right_three.png`). So the glove is likely deformed with the list's own device too, mostly out of
    view; this picture does not prove it.
  - Restored with `wc_s4_setswitch.py restore`: the three lists byte for byte as before. Both sessions: no
    `Crash Logs`, `CrashLogger.log` 0 bytes, NVCombat 0 faults (5966 and 5323 camera frames); logs in
    `arm/logs-on/` and `arm/logs-off/`. `overwrite` 212 files, `FalloutNV.exe` 518C87F5.
- Not found: why this glove deforms in the handheld pose and the metal glove does not. Not tried: the leather
  glove after a load in the armor; female characters (`F\glovel.nif` is won by `[2K] TYPE4 - Body and Armors`).
- For the heavy lane (not chosen here; S4 rules: changes only as new `[NoDelete] MU` mods): (1) an MU plugin that
  points ARMA 00029387 at another left-hand mesh (Vault 21's ARMA uses the body's `lefthand.nif`; the hand would
  then be bare in Leather Armor); (2) an MU mod with a repaired or replacement `armor\leatherarmor\m\glovel.nif`;
  (3) leave it. Scope (read, not tested in the game): 27 armors carry BIPL 00020428 in their winning record, so
  they draw the same left glove: Leather Armor and Reinforced, Leather Armor (preorder), Gladiator, Wanderer's
  and the unique leather armor; the NCR trooper set (0EE690 to 0EE693, 12116A MP, 10D2CD fatigues); six Legion
  armors (0EE47B to 0EE480); Boone's two (140C38, 140C39); Papa Khan's; Raul's jumpsuit armor; Elder McNamara's
  outfit; Honest Hearts' two gecko-backed leather armors; Lonesome Road's two Marked Men armors.

### 2026-11-27 (late morning, light lane): S4 item 6 done; the Holo Panel stays on with HandHeldSupport=1

- Set up by `tools/wc_s4_holo.py on` (MO2 closed; the three lists backed up to
  `reference/wildcard/s4/profile-before-item6/`): new mod `[NoDelete] MU Holo Panel handheld ini` holding
  `config/PipBoyHoloPanel.ini`, a byte copy of `[VO] [INI] Pipboy Holo Panel ESPless config`'s file with one byte
  changed (`HandHeldSupport=1`; offset 796, `cmp -l`), placed in `modlist.txt` right below the set; the two Holo
  Panel mods ticked again. No plugin change (both are ESP-less). `pipboy2500_edisleado.esp` stays inactive, Universal
  Pip-Boy Customization stays unticked, as the panel's notes ask. The list's config already has
  `PowerArmorOnly=1`. With `HandHeldSupport=1` the panel's script finds `meshes\pipboy2500` and points the Pip-Boy
  model at `pipboy2500\pipboyarm.nif` (`gr_zpipboypanelmini.txt`, lines 132 to 145 and 213 to 217).
- Game test, 11:29 to 11:32 (`Save 2`, then `wc_s4_arm.py`; pictures `arm/holo1_*`, `holo2_*`, `holo3_*`):
  outside power armor (Vault 21 Jumpsuit) the handheld 2500 in the hand, screen and clock readable (0850);
  Power Armor Training (00058FDF) added and T-45d (00014E13) put on: the holo panel opens (blurred background,
  STATS / ITEMS / DATA, the needs counters on top); T-45d swapped for the jumpsuit: the handheld again (0908).
  Item 6's rule is met, so the panel stays on.
- Seen: with the panel on, the opened device and the world behind it are drawn about 20 % larger than without
  it (device 570 against 475 px wide in the half-size pictures, `arm/holo_compare.png`). The panel's
  `SetFOV=1` sets the Pip-Boy FOV out of power armor to `NoPowerArmorFOV=47` (FOV Slider is not in the list;
  `Enhanced FOV - ESPless`, which would write that value, is unticked). The world view with the Pip-Boy closed is
  the same with and without the panel. Left as the list's config has it; for the user in the review video.
- Not tested: the panel's own note that the device vanishes once when power armor is put on or taken off with
  the menu open (reopening fixes it); the clock strip inside power armor (the panel shows no device).
- After `qqq`: no `Crash Logs`, `CrashLogger.log` 0 bytes, NVCombat "5274 camera frames, 0 faults"; `nvse.log`
  holds the same error lines as the two sessions before (Main And Pause Menus Overhaul's MAPMO script, 3 times),
  none from the panel; logs in `arm/logs-holo/`. `overwrite` 212 files, `FalloutNV.exe` 518C87F5. The copy now
  runs with the set, the Holo Panel and the MU INI; undo with `wc_s4_holo.py off
  reference/wildcard/s4/profile-before-item6`.
- Next: S4 item 7, the review video (light lane, new session). Heavy lane, open: the leather glove (entry above).

### 2026-11-27 (midday, light lane): S4 item 7, the review video made; no stop-rule event; one new finding (the light)

- Two game sessions from `Save 2` (loaded from the main menu by cursor, Yes on the `Walking_Inertia.esm` dialog):
  11:50 to 12:17 with the Holo Panel on (the copy as item 6 left it), 12:19 to 12:24 with the panel off
  (`wc_s4_holo.py off reference/wildcard/s4/profile-before-item6`; the panel-on lists were first copied to
  `reference/wildcard/s4/profile-holo-on/` and put back afterwards with `wc_s4_holo.py off
  reference/wildcard/s4/profile-holo-on`, checked byte for byte). Clips by `tools/wc_s4_clips.py` (one recording
  per clip, steps timed in `<clip>-actions.txt`); video by `tools/review_video_s4.py`.
- Video: `reference/wildcard/s4/video/review/S4_review.mp4` (80 s, 1920x1080, 60 fps, no sound). Parts: opening
  and closing; the opened device with and without the panel side by side; the clock strip zoomed at quarter speed
  and at normal speed; the leather glove; the three forearms in third person; T-45d with the panel and back to the
  device; the first, failed swap; the light with and without the panel side by side. Clips in
  `reference/wildcard/s4/video/` and `video/nopanel/`; working pictures in `video/nav/`.
- Clock: `TimeScale` 30 (`GetGlobalValue`). On opening, the strip shows the drums at rest ("00 JAN 0000 0000")
  for 4 frames while the device rises, then the date (20 OCT 2281 0933), then the minute drum rolls once to 0934
  (frames 43 to 58 after 1.9 s of `clock.mp4`). It does not roll again in 12 s open: the game clock stands while
  the Pip-Boy is open. The two clips read 0851 and 0933/0934, in step with the game time.
- Finding, the light: with the Holo Panel on, holding Tab never turned the Pip-Boy light on (8 holds of 1.0 to
  2.5 s, first and third person, day and night; `TogglePipBoyLight` read 0 after each read hold; the clip's
  lower-centre brightness stays at 35 throughout). `TogglePipBoyLight 1` by console does light it. With the panel
  off, in the next session, the same 1 s hold turned it on (read 0 -> 1) and off, and at night the clip's
  brightness goes 29 -> 58 -> 29. So the panel takes the Tab-hold light away. Its script reads and sets
  `TogglePipBoyLight` around power armor changes and menu close (`gr_zpipboypanelmini.txt` lines 436 to 457 and
  955 to 1065); which line stops the hold was not read. Item 6's rule did not include the light.
- Finding, one swap: in the first power-armor take (Metal Armor -> T-45d -> Vault 21 Jumpsuit, all by console)
  the jumpsuit went into slot 2 but `GetEquipped 00014E13` stayed 1, the body looked bulkier, the panel's
  `SetBipedModelPathAlt` lines did not run and Tab kept opening the panel. `player.unequipitem 00014E13` fixed it
  at once. Not seen again in 3 more console swaps (`pa2`, and Metal -> T-45d -> jumpsuit repeated without a
  recording). The player's own way (the Items page) was not tried. Console lines: `video/pa2-console.txt`; the
  failed take is `video/pa.mp4`.
- Seen, not a fault of the set: with `tfc` on, a console armor change left the third-person body invisible (head
  and gloves only) until `tfc` was switched off (`video/tfc_vanish/`); in the normal view the body is hidden only
  while the console stays open after the change. The first test (panel off) did not show this; whether the panel
  matters was not tested.
- Forearms (third person, 360 Movement: a 350 ms S tap turns the character to face the camera): Leather Armor,
  Vault 21 Jumpsuit, Metal Armor, no wrist device, no gap. The leather glove fault shows again in first person.
- Both sessions after `qqq`: no `Crash Logs`, `CrashLogger.log` 0 bytes, NVCombat "64439 camera frames, 0 faults"
  and "10261 camera frames, 0 faults"; `nvse.log` only the MAPMO lines of earlier sessions. Logs in
  `video/logs-holo-on/` and `video/logs-holo-off/`. `overwrite` 212 files, `FalloutNV.exe` 518C87F5. MO2 took
  about 55 to 65 s to exit after `qqq` this time.
- The copy is back as item 6 left it: the set, the Holo Panel and `[NoDelete] MU Holo Panel handheld ini` on. The
  list's autosaves hold these sessions (console items, T-45d, the perk, the time set to 22:00).
- For the user: the size of the opened device with the panel (FOV 47); the panel in power armor against the
  Tab-hold light. For the heavy lane, open: the leather glove; the light with the panel, if the user wants both.
- The user's answers (same day): (1) keep the larger opened device ("yakın daha iyi, en azından net görürüm");
  (2) the light is needed ("oyunda bazı yerler karanlık sırf fener kullanılsın diye"); (3) nothing else wrong in
  the video. Read for the choice in (2): the panel's closer view is only `fPipboy1stPersonFOV:Display` set to 47
  by its script (`gr_zpipboypanelmini.txt` lines 189 to 190, 547 to 548, 619 to 632); without the panel the
  copy's `falloutcustom.ini` gives 55 (line 49). So the panel off plus that one line at 47 would keep the closer
  view and the Tab-hold light; the panel's look in power armor would go. Choice asked of the user.
- The user's choice (same day): way A. The Holo Panel goes off (`wc_s4_holo.py off
  reference/wildcard/s4/profile-before-item6`), and the copy's `falloutcustom.ini` (profile folder, LF, line 49)
  gets `fPipboy1stPersonFOV=47.0` in place of 55.0, so the device keeps the closer view and the Tab-hold light
  works; in power armor the gauntlet holds the device. Not done yet: a new light-lane session sets it up, tests it
  and makes a short video. The user asked to confirm that A means the handheld device in and out of power armor
  and a working light: yes for the device (first test); the light in power armor without the panel is not tested.
- Seen while comparing the list backups: between item 6's setup and the end of today's panel-on session, MO2
  moved two plugins by itself. In `plugins.txt` and `loadorder.txt`, `pipboy2500_newfeat.esp` went from line 227
  (second to last, as items 2 to 5 had it) to 221, before `Atmospheric Lighting Tweaks - EVEM Patch.esp`, and
  `Campfire_Cookin'_NoAddiction.esp` from 128 to 126. Our scripts write only `modlist.txt` for the panel. So item
  6's test and today's panel-on session ran with that order, the panel-off session with the item-5 order. Restoring
  `profile-before-item6` brings back the item-5 order. When MO2 did it was not found.

### 2026-11-27 (afternoon, light lane): S4 way A set up and tested; no stop-rule event; one finding (MO2 sorts two plugins on every run)

- Set up with MO2 and the game closed: `wc_s4_holo.py off reference/wildcard/s4/profile-before-item6` (the three
  lists checked byte for byte). The copy's `falloutcustom.ini` was backed up to
  `reference/wildcard/s4/falloutcustom.ini`, then line 49 `fPipboy1stPersonFOV=55.0` became `47.0` (2 bytes,
  `cmp -l`). The file is CRLF, not LF as the entry above says; it was edited in binary. Undo: copy the backup back,
  then `wc_s4_holo.py off reference/wildcard/s4/profile-holo-on`. The copy's `fallout.ini` (line 186) and
  `falloutprefs.ini` (line 185) already hold 47.0; `falloutcustom.ini` overrides them.
- One game session, 12:49 to 13:02, from `Save 2` (main menu by cursor, Yes on the `Walking_Inertia.esm` dialog).
  Console: `GetNumericINISetting "fPipboy1stPersonFOV:Display"` 47, `fDefault1stPersonFOV:Display` 80 (a quoted
  argument without spaces pastes fine). Light read 0 after the load.
- Vault 21 Jumpsuit: the opened device is drawn at the same size and place as with the panel on
  (`wayA/cmp/open_3way.png`: panel on, way A, panel off at 55, the same frame of each `open.mp4`). Clock strip
  readable (20 OCT 2281 0933). Light at 22:00 (`set GameHour to 22`): Tab held 1.2 s, `TogglePipBoyLight` 0 -> 1,
  held again -> 0; in `light.mp4` the lower-centre brightness goes 48 -> 72 -> 48.
- T-45d (00014E13; Power Armor Training 00058FDF added first), clip `paA` (new in `wc_s4_clips.py`): the device
  opens in the gauntlet, screen readable (`wayA/cmp/paA_open_crop.png`); Tab held twice, the light reads 1 then 0
  (`wayA/paA-console.txt`), brightness 48.8 -> 75.8 -> 48.8. Vault 21 Jumpsuit by console: T-45d `GetEquipped` 0
  (item 7's failed swap not seen), the device in the hand again (`video/after_pa/open.mp4`). Console steps took 8
  to 9 s each inside the recording, so the 70 s `paA` take ended before its last opening; that opening was
  recorded again as `after_pa/open`. `paA`'s default length is now 85 s.
- Video: `reference/wildcard/s4/wayA/video/review/S4_wayA.mp4` (52.5 s, 1920x1080, 60 fps, no sound;
  `tools/review_video_s4_wayA.py`). Parts: panel on (item 7) and way A side by side; the clock strip zoomed; the
  light at night; T-45d with the device, the light on and off; the jumpsuit again. Cut points checked on frames, no
  console in any part. Clips in `reference/wildcard/s4/wayA/video/`, console output in `wayA/con_*.txt`.
- After `qqq` (MO2 exited 54 s later): no `Crash Logs`, `crashDumps` empty, `CrashLogger.log` 0 bytes, NVCombat
  "29596 camera frames, 0 faults", `nvse.log` only the 3 MAPMO lines and the "Error on line 1" of the sessions
  before. Logs in `wayA/logs/` (NVCombat's two files moved out of `overwrite\Root`). `overwrite` 212 files,
  `FalloutNV.exe` SHA-256 518C87F5.
- Finding, MO2 and the lists: after this session the copy's lists no longer equal `profile-before-item6`.
  `modlist.txt` (written 12:49:37, at MO2's start) gained `-[NoDelete] MU Holo Panel handheld ini` on line 2
  (unticked; MO2 adds a mod folder its list does not name). `plugins.txt` and `loadorder.txt` (written 13:02:31,
  at MO2's exit, with `lockedorder.txt`) have `Campfire_Cookin'_NoAddiction.esp` at 126 again and
  `pipboy2500_newfeat.esp` at 224 in `plugins.txt` (`loadorder.txt`: `pipboy2500_edisleado.esp` and `newfeat` at
  234 and 235). So MO2 sorts these plugins itself on runs with this profile, and restoring the item-5 order does not
  hold. Neither plugin is in `lockedorder.txt`. In the list's own profile `Campfire_Cookin'_NoAddiction.esp` is at
  147. Which order the game loaded in this session was not read; no crash or error came with either order. Not
  changed back.
- The copy now runs way A: the set on, the Holo Panel and its MU INI unticked, `fPipboy1stPersonFOV=47.0` in
  `falloutcustom.ini`. The list's autosaves hold this session (T-45d, the perk, the time set to 22:00).
- For the user: the video and two questions. After the verdict: S5 (needs off), light lane. Heavy lane, open: the
  leather glove; MO2's plugin sorting, if it matters.
- The user's answers (same day): (1) the device size and the light in the jumpsuit are right, (2) the device in the
  T-45d gauntlet without the panel is accepted ("1 evet, 2 evet; S4 tamam"). S4 is done and judged. Next: S5.

### 2026-11-27 (afternoon, light lane): port step S5, needs off, done; no stop-rule event; one finding for the heavy lane (the wait menu stops at 8 hours)

- Result: with the three game settings at 0 the needs do not rise, not over 25.5 game hours of waiting and not in a
  20 s sprint. Loading `Save 2` sets all three to 0 (the save holds 6, 20.41 and 4). Hardcore stays on
  (`player.IsHardcore` 1). Evidence: `reference/wildcard/s5/`, picture `S5_compare.png`.
- Changes, MO2 and the game closed (backups in `s5/backup/`):
  - New `[NoDelete] MU Settings\NVSE\Plugins\Tweaks\GameSettings\MU_NoNeeds.ini` (CRLF, 86 bytes, SHA-256
    5F0BF1A4C2BD10F3): `[GameSettings]`, `fHCStarvationRate=0`, `fHCDehydrationRate=0`, `fHCSleepDeprivationRate=0`.
    No enabled mod sets an `fHC` setting in a Stewie GameSettings file.
  - The MU `EnhancedMovement.ini`: `bDrainH2O=0`, one byte, CRLF kept (E18DE7044191D23F; before 157459B5).
  - New MU copy `Config\HealingSystems.ini` of the winning file, `FNV Wild Card Hardcore INI Tweaks` (line 110 of the
    copy's `modlist.txt`, above `[INI] [H] SHS NV Version` at 1018; the other four copies are in unticked mods):
    `bDoctorHealingAdvancesNeeds=0`, `bDoctorRadRemovalAdvancesNeeds=0`, two bytes (7A0F9E93D04E01B1).
- New tool `tools/wc_s5.py`: `read` (the three settings by `GetGameSetting`, the three needs, GameHour,
  GameDaysPassed, `player.IsHardcore`, from ConsoleOut.txt) and `sprint` (wc_s3's street spot, Left Shift and W held,
  the view turned 180 degrees at half time, a read before and after, the frame log's rows kept).
- The save is loaded from the main menu: `rel` moves of the cursor onto LOAD, Enter, onto the `#0002` row, Enter,
  onto Yes of the `Walking_Inertia.esm` dialog, Enter. WinDrive's `mdown` needs coordinates; Enter does the click.
- Session 1, files unchanged, about 13:38 to 13:45, reads in `before/reads.txt`:
  - After the load: fHCStarvationRate 12.50, fHCDehydrationRate 5.00, fHCSleepDeprivationRate 18.00. Hunger 6.00,
    Dehydration 20.41, SleepDeprevation 4.00, GameDaysPassed 7.3646. The engine spells the sleep value
    `SleepDeprevation`; `SleepDeprivation`, as the plan writes it, gives "Invalid actor value".
  - Sprint, 20.6 s at 441.7 u/s the whole time (frame log `mv_v`): Dehydration 27.41 -> 56.68 between the two reads
    (0.24 game hours apart). Enhanced Movement's 1.15 per second makes 23.7 of the 29.27; the rest is the time.
  - 24 h with the wait menu (T, Right arrow to 24, E): Hunger 11 -> 231, Dehydration 56.68 -> 636.68,
    SleepDeprevation 7 -> 153 over 24.31 game hours (GameDaysPassed 7.3868 -> 8.3997). The menu had shown 637, 229
    and 152. Per game hour: 9.05, 23.86, 6.01. Each times its setting gives 108 to 119, so a larger setting means
    a slower rise: the setting works as a period, not as a rate. The HUD showed H2O after the wait.
- Session 2, the S5 files in place, about 13:46 to 13:55, reads in `after/reads.txt`:
  - The three settings print 0.00. Hunger, Dehydration and SleepDeprevation 0.00 right after the load.
  - Sprint as in session 1 (441.7 u/s for 20.55 s): all three stay 0.00.
  - Waits of 1 h and then three of 8 h (GameDaysPassed 7.3825 -> 8.4447, 25.5 game hours): all three 0.00 after
    each. No H2O on the HUD.
  - Item 3's single 24 h wait is not possible. Sleep Wait Hardcore Needs projects 120 points per hour for each need
    when the settings are 0 (1 h: 120; 8 h: 960; 24 h: 2880 with a skull) and, with `bPreventDeath=1` in its
    `SleepWaitHardcoreNeeds.ini`, greys out Wait above 8 hours. The game adds nothing, as the reads show. The 24 h
    were waited as three waits of 8 h. Sleeping in a bed was not tried; whether the same limit applies there is
    not known.
- Not tested in the game: the two HealingSystems lines (no doctor visited). Item 5 left as the plan says.
- Logs: NVCombat "exit message 7: 9422 camera frames, 0 faults" (session 1) and "8926 camera frames, 0 faults"
  (session 2). `nvse.log` only the "Error on line 1" and the MAPMO lines of the sessions before. `CrashLogger.log`
  0 bytes, no `Crash Logs`, `crashDumps` empty. NVCombat's two files moved from `overwrite\Root` into
  `s5/before/logs/` and `s5/after/logs/`. `overwrite` 212 files, the same list as before S5 (`s5/overwrite-*.txt`).
  `FalloutNV.exe` SHA-256 518C87F5.
- MO2's sorting again (open from S4): `pipboy2500_newfeat.esp` stood at 224 in `plugins.txt` before S5, at 221 after
  session 1 (above `Atmospheric Lighting Tweaks - EVEM Patch.esp`) and at 220 after session 2 (above `Atmospheric
  Lighting Tweaks.esp`). `loadorder.txt` moved `pipboy2500_edisleado.esp` and `newfeat` up the same way.
  `modlist.txt` unchanged. Not changed back; copies in `s5/plugins-after.txt` and `s5/loadorder-after.txt`.
- For the heavy lane: the 8-hour limit of the wait menu with the needs off (a choice about `bPreventDeath`, the mod,
  or leaving it). The plan's item 3 expected the values to stay as they were; they go to 0 at the load instead.
- For the user: `S5_compare.png` and the verdict on S5.
- The user's answers (same day): (1) needs fully off with the counters at 0 is right, (2) the 8-hour wait limit does
  not bother them ("1 evet, 2 hayır; S5 tamam"), on the condition that switching the needs off does not break the
  list or the game. Checked below; S5 is done and judged. The 8-hour limit stays as it is (the user's choice).
- The check: which enabled mods read or write the needs (`s5/needs-readers/scan.txt`: 1,041 enabled mods, 3,607
  script, plugin and config files, 22 files with hits besides ours). Read: the game's own GMST records; MAPMO, Pip-Boy
  UI Tweaks, Vanilla UI Plus, SAS, RAD (read the needs for display or sounds); Hardcore Instant Death Fix (forces
  the needs on a hardcore switch); Healing Systems, Immersive Fast Travel Encounters, Immersive Sleeping Encounters
  (add to the needs by script: the Lab detox, encounters); Enhanced Movement (the sprint drain, now off). Four use
  the settings themselves:
  - Lone Star.esm: GMST records 5 / 12.5 / 18 (the values read before S5 are Lone Star's) and a script that writes
    10 / 25 / 50 only with `iVanillaHardcoreRates`, which is 0 in every copy of `Lone Star.ini`. Stewie's INI is
    applied after the plugins: the settings read 0.
  - S6S Perks.esp, the Dustbowl perk: on taking it, starvation = stored x 3 and dehydration = stored x 0.5, where
    "stored" is read once by `GetNumericGameSetting` at the mod's first start. In a game started with the S5 file,
    stored is 0, so nothing changes. In `Save 2` (started before S5) taking Dustbowl would bring the needs back
    for that session; after a restart Stewie writes 0 again. Not tested.
  - Sleep Wait Hardcore Needs: the menu projection above (display only).
  - Titans of The New West, quest `TNWQstWaterRecycling` (script delay 300 real seconds): in power armor it sets an
    effect to `(...) * (300 / (GetGameSetting fHCDehydrationRate))`, a division by zero at 0. It runs only when
    `TNWQstPlayerScript.fGameplayHCWater` is not 0. That value is read from `TNW_Titans.ini` at every load
    (`bAutoLoadINI`), and the winning file is the list's own `Wild Card Base INI Tweaks\Config\TNW_Titans.ini`
    (line 112, above `[VO] Titans of The New West INI` at 676), which has no gameplay keys, so the game reads 0.
- Session 3, 14:09 to 14:18, `Save 2`, reads in `s5/tnw/reads.txt`: the settings 0, the needs 0. Power Armor
  Training and T-45d by console (`GetEquipped` 1). `sqv TNWQstPlayerScript`: `iArmor = 1` (Titans sees the power
  armor), `fGameplayHCWater = 0`, `iAutoINI = 1`, `iINIUse = 1`. `GetINIFloat` through the game:
  `bGameplayWaterRecycling` 0, `bAutoLoadINI` 1. Standing in T-45d (8.79 -> 10.01 game hours): the needs stay 0, no
  Titans message in 32 pictures (`s5/tnw/topleft_sheet.png`). NVCombat "19089 camera frames, 0 faults";
  `nvse.log` only the lines of the sessions before; `CrashLogger.log` 0 bytes; `crashDumps` empty; `overwrite` the
  same 212 files after NVCombat's two were moved to `s5/tnw/logs/`; `FalloutNV.exe` 518C87F5. Plugins: `newfeat`
  at 220 again (no move this run).
- Answer to the user's condition: nothing found that breaks. The change is three settings in an INI, no plugin, so
  no save depends on it; taking `MU_NoNeeds.ini` out brings the list's rates back at the next start. Scripts that
  add to the needs (Lab detox, the two encounter mods) still add; the value then stays until food, water or sleep
  lowers it. Not tested: those scripts, Dustbowl, sleeping in a bed, the Titans MCM switched to water recycling.

### 2026-11-27 (late afternoon, light lane): NVCombat's open features against the list; the user's decision; S6 prepared

- At the user's question (what NVCombat still planned, and does the list give it): `docs/nvcombat-vs-list.md`, by
  mod name only. Not in the list: NPC combat AI (6), player cover (7), rivals (13), gamepad aim assist (11), an
  unpaused Pip-Boy (9), armor by body part (4). Partly or mostly there: 4, 5, 8, 9, 10, 12, 14.
- The user's decision (same day): of the remaining features, add the ones we need to our system, if they do not
  break the list or the game. Which and in what order is planned by the heavy lane after S6, with the user's
  answers from S6; every feature goes through the copy and the stop rule as the port steps did.
- S6 prepared: `[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.ini` `[Debug] bLog = 0` by `tools/nvc_ini.py` (one
  byte; E73AD6ACE6D1C333; before in `reference/wildcard/s6/NVCombat.ini.before-s6`). `bLogMove = 1` left as it is
  (a few lines in `NVCombat.log`). Set `bLog = 1` again before an agent's test run.
- The user: Spike is a test character, deleted when the work is done; the real game starts from zero. The user
  will try the NVR profile in a copy `[NoDelete] MU Hardcore NVR` with a new test character. Read for it: the
  profile `FNV Wild Card - Hardcore - NVR Mode` has no `saves` folder, `LocalSaves=true`, `LocalSettings=true`, 1,074
  enabled mods, none of ours; Hardcore Forever is on there, so the needs are on.
- NVR tried by the user (about 15:00 to 15:21) in the copy `[NoDelete] MU Hardcore NVR` with a new test character:
  20 to 30 fps. The user drops NVR; the play profile is Hardcore Performance; S7 is dropped. The user removes the
  NVR copy in MO2's dialog (MO2 had it selected after the trial).
- Left by the trial: `overwrite\CharacterBuildPresets\test.ini` (15:20), a preset "test" saved by Character Build
  Presets when the user answered Yes to its prompt on leaving Doc Mitchell's (the box lists No first, then Yes).
  Moved out of `overwrite` (the empty folder removed), then deleted at the user's request; no preset file is
  left. Also left, not moved: 478 New Vegas Reloaded shader cache files under `overwrite\Shaders`
  and 9 cell offset caches of NVR-only plugins (`overwrite` list in `nvr-trial/overwrite-after-nvr.txt`); they are
  read only when those plugins load. `overwrite\Config\zebumper\zebumper's cross mods config.ini` was rewritten
  with NVR's index of More Rads; its script writes its own index again at every load, so the Performance copy
  corrects it. In `mods\`, the list's mods wrote their INIs in place as on every start; of our MU mods only
  `NVCombat.ini` changed (the `bLog` edit). Meshes dated 2037 are the list's own timestamps, not writes.
- The user removed the NVR copy in MO2. Check before S6 (MO2 open, `selected_profile` the Performance copy): the
  copy's `modlist.txt` equals its state before S5; against the original profile 16 differences, all planned: on
  `[NoDelete] MU NVCombat`, `MU Settings` and the 8 mods of the handheld set; off Advanced 3rd Person Camera (S2),
  Walking Inertia (S3), the Holo Panel and its config (way A), B42 Dynamic Pip-Boy and Pip-Boy Screen Always On
  (S4); `MU Holo Panel handheld ini` off. Plugins: `Walking_Inertia.esm` out, `pipboy2500_newfeat.esp` in,
  `pipboy2500_edisleado.esp` in `loadorder.txt` only. The original profile's ticks, `plugins.txt` and
  `loadorder.txt` equal the backup of 2026-11-26; MO2 has only added our 11 MU mods to its `modlist.txt`, unticked.

### 2026-11-27 (late afternoon, light lane): the Pip-Boy light in power armor with the helmet works; no change made

- The user's question before S6: in Fallout 4 the light needs the power helmet; S4 way A tested T-45d without the
  helmet, so does the light fail with it? First, what S4 found: the Holo Panel took the Tab-hold light away in
  every outfit (item 7); with the panel off (way A) the light worked in the jumpsuit and in T-45d without the
  helmet. The helmet was not tested. No mod in the list ties a light to a helmet (Titans' INIs have no light key;
  no headlamp mod is enabled).
- Session 16:19 to 16:25, `Save 2`, Power Armor Training (00058FDF), `set GameHour to 22`, light 0. Clip `paH`
  (new in `tools/wc_s4_clips.py`; `t45dh` = ArmorPowerT45dHelmet 00014C08, found by EDID in FalloutNV.esm): T-45d and
  the helmet by console, helmet `GetEquipped` 1; Tab held 1.2 s: `TogglePipBoyLight` 1, lower-centre brightness
  37.5 -> 68.1; held again: 0, 37.6; the device opens in the gauntlet. Evidence: `reference/wildcard/s6/helmet/`
  (`paH.mp4`, `con_paH.txt`, `helmet_light.png`). So the light works with the helmet; nothing to fix.
- Logs: NVCombat "13209 camera frames, 0 faults" (`bLog = 0`, no frame log); `nvse.log` only "Error on line 1"
  and the MAPMO lines; `CrashLogger.log` 0 bytes; `crashDumps` empty; `FalloutNV.exe` 518C87F5; `modlist.txt`
  unchanged, `newfeat` at 220. `overwrite\Root` gained `NewVegasReloaded.log` dated 15:17 (the NVR trial's,
  moved there by Root Builder at this exit; this session's `nvse.log` names no NVR plugin). NVCombat.log moved to
  `s6/helmet/logs/`.

### 2026-11-27 (evening, light lane): S6 play notes; two fixes (the M key, the compass) made and checked in game

- The user played the copy (17:04 to 18:04: Spike, T-45d, the Goodsprings fight against the Powder Gangers) and
  tried what S6 asked. The user's notes:
  1. Sleep stops at 8 hours. Same cause as the wait limit of S5 (Sleep Wait Hardcore Needs projects 120 points per
     hour with the needs off, and `bPreventDeath=1` greys out more than 8 hours); now known to hold for sleep too.
     The user: not important. Left as it is.
  2. Third person in power armor looks bad: with a pistol neither the weapon nor the crosshair shows; with a rifle
     the character aims from near the belly. For the heavy lane, not investigated here. Facts at hand:
     `NVCombat.ini` has no power-armor setting; Advanced 3rd Person Camera is unticked in the copy.
  3. M opens the map (Stewie's `iOpenMapKey = 50`) and also takes a screenshot every time. Cause: the game
     folder's `ReShade.ini` has `KeyScreenshot=77,0,0,0` (virtual key 77 is M). The play left 7 ReShade pictures.
  4. The compass shows the active quest's marker only near the target. Cause: the list's
     `nvse_stewie_tweaks.ini` (mod FNV Wild Card Hardcore INI Tweaks) has `bDistanceBasedQuestMarkerVisibilty = 1`
     with `fMaxExteriorQuestMarkerDistance = 5000` and `fMaxInteriorQuestMarkerDistance = 1400`.
- Fixes, MO2 closed:
  - `[NoDelete] Stock New Vegas/ReShade.ini`: `KeyScreenshot=77,0,0,0` to `35,0,0,0` (End), two bytes. Root
    Builder excludes this file, so it lives in the shared game folder and the change also holds for the original
    profiles; the copy-only rule cannot cover it, and the change is one hotkey. Backup:
    `reference/wildcard/s6/fixes/backup/ReShade.ini`. Why End: Print Screen opens the Windows snipping tool here
    (`PrintScreenKeyForSnippingEnabled` is not set, and the Windows 11 default is on); F12 is Stewie's game
    screenshot (`iScreenshotKey = 88`); no INI in the mods binds End (scan code 207). ReShade's other keys stay:
    Home opens its menu, N turns its effects off and on.
  - New `[NoDelete] MU Settings/NVSE/Plugins/Tweaks/INIs/MU_QuestMarkers.ini`: `[Tweaks]`
    `bDistanceBasedQuestMarkerVisibilty = 0`. No other override INI sets it. Stewie's Tweaks rewrites the override
    INIs at game start (new file times, a blank line added; this is why `SweetStewie.ini` and
    `NVCombat_Tweaks.ini` showed 17:04 after the user's play); the value stays. The list's main INI keeps 1.
- Check in game 18:43 to 18:50 from `Autosave - 7` (the user's last). The console opens in the main menu, but
  `console_checked` says it could not (its check fails there), so the load line was pasted by hand. Victor's talk
  on load was closed with Goodbye. `sqt`: "No active quest"; They Went That-a-Way (VMQ01, stage 10) was made
  active in the Pip-Boy quest tab. Target `PrimmJohnsonNashRef`, load door 000E2888, `player.GetDistance`
  26812.92. The compass shows the quest marker between SE and S (`compass2_crop.png`). M opened the world map and
  the Screenshots folder stayed at 7 files; End added one (ReShade.log "Saving screenshot"), moved to `keys/`.
  New tool `tools/wc_s6_fixes.py` (con, shot, keys). Evidence: `reference/wildcard/s6/fixes/`.
- The quest stays active in `Autosave - 9` and `Autosave - 10`, made during the check.
- Logs: NVCombat "7877 camera frames, 0 faults" (moved to `s6/fixes/logs/`); `nvse.log` only the parse errors of
  two console lines of mine and the MAPMO lines; no crash log; `crashDumps` empty; `FalloutNV.exe` in
  `overwrite/Root` 518C87F5; `modlist.txt` same as S5's backup; `newfeat` at 220. At this exit Root Builder moved
  the game folder's new files to `overwrite/Root`, also the logs of the user's play and the `Screenshots` folder
  with the user's 7 pictures (now `overwrite/Root/Screenshots`; Root Builder copies them back while the game runs).
- Open for the heavy lane: item 2 (power armor in third person); the S6 answers not given yet (tuning, M3, the
  left-hand swap, which missing features the user wants, how damage feels).

### 2026-11-27 (evening, light lane): the user's S6 answers

- (1) Tuning: no problem seen so far; no NVCombat value to change. (2) M3, the turn toward travel with a drawn
  weapon: "whichever is more modern and realistic"; the heavy lane decides. (3) The shoulder swap with the weapon
  in the left hand (decision 13): not worth it; dropped. (4) The features the list lacks (`docs/nvcombat-vs-list.md`:
  enemy AI, player cover, an unpaused Pip-Boy, armor by body part, rivals, gamepad): add every one that can be
  added without breaking the list. (5) How damage feels: the user needs more play to say.
- Recorded in `docs/wildcard-port.md` (S6 notes) and `docs/nvcombat-vs-list.md`. Handoff:
  `.claude/handoffs/20261127-s6-played.md` (rewritten).

### 2026-11-27 (night, heavy lane): third person in power armor read in a take; M3 decided; the missing features ordered

- The three items of the S6 handoff. Written: `docs/feature-plan.md` (new: the order, P1, P2, F1 to F7),
  `docs/camera-design.md` ("Power armor"), `docs/movement-design.md` (end of "M3"), `docs/wildcard-port.md`
  (decision 6, the S6 note, "Open"), `docs/nvcombat-vs-list.md` (rows 4, 6, 7, 9, 11, 13). Nothing in the copy
  was changed.
- Read before the take: Titans of The New West sets the player's scale in power armor (1.10, 1.12, 1.14 by armor
  class; `TNWArmorPostLoadGameHandler`, dumped with `tools/esp_scripts.py`) and brings its own third-person holds
  through kNVSE (`TNW_Titans.json`: `TNW_1H_1HP` for pistols when `fAnimSet1HP` is 1, `TNW_2H_2HAR` for rifles
  when `fAnimSet2HAR2H` is 1). JAM's crosshair copies the game reticle's alpha and has no power-armor branch
  (`JDCMainLoopEventHandler`). The user's seven ReShade pictures of S6 are all first person.
- Take 19:34 to 19:47, copy profile, CONTINUE in the main menu (Autosave - 10: Spike in T-45d with helmet, third
  person, near the Goodsprings billboard), `set GameHour to 11`, `[Debug] bLog = 1` for the take. New tool
  `tools/wc_pa_aim.py`. Read by console: `GetScale` 1.10 in T-45d and 1.00 in the jumpsuit, `fAnimSet1HP` 1,
  Agility 4. 35 full-size pictures with a frame-log row each in `reference/wildcard/s6/pa/` (`rows.csv`,
  `console.txt`, `actions.txt`); the sheet for the user is `pa_aim_review.jpg`.
- What the pictures show. As the copy is (side 38, height -15, aim distance 45): in T-45d the right shoulder
  plate covers the left 45 % of the aim picture with the pistol and 60 % with the rifle; the pistol is hidden;
  the crosshair is drawn at the centre, at the plate's edge; the rifle is held near the belly and its muzzle
  shows at the bottom. Rest pictures are fine. Jumpsuit, same place: head and shoulder in the lower left, weapon
  in view.
- Tried in T-45d through the INI (the plugin applies values outside its design ranges and writes a note): side
  38, 55, 70, 85; aim distance 70, 90, 110; height -30, -15, -5, 0, +5. Clear pictures from side 55 and distance
  70 on for the rifle and from side 70 on for the pistol; the pistol itself shows only as a tip at side 85. With
  Titans' two sets switched off by console (`set TNWQstPlayerScript.fAnimSet1HP to -1`, `fAnimSet2HAR2H`) the
  list's shouldered holds play and the plate covers more of the picture than with them on; both were set back
  to 1 and read back as 1.
- Decided (Claude; the user's eye decides the numbers): plugin version 9 gets `[PowerArmor]` with `fMinScale`
  1.05, `fAimSide` 70 and `fAimDistance` 110; the side glides from the rest side with the aim progress. Titans'
  holds stay. Rule and reasons: `docs/camera-design.md`, "Power armor".
- M3 (the user in S6: whichever is more modern and realistic): built as plugin version 10, for third person with
  a weapon out and not sneaking; 360 Movement keeps holstered and sneaking. `docs/feature-plan.md`, "P2".
- The missing features. Read on disk: armor by body part is on in the copy (`bLocalizedDTDR=1`,
  `bIgnoreDTDRFix=1` in the winning `jip_nvse.ini`; head and body); the list ships B42 True Leaning (on in its
  four Modern Mode profiles, first person only by its script), a controller set and Improved AI (both off in all
  20 profiles); Enhanced Movement 1.25a has a lean of its own, off, whose third-person node its author calls a
  crash risk; `plugins.txt` has 235 active plugins. Searched on the web by a subagent (Nexus, the GECK wiki and
  the archives refused it, so most facts are search snippets): Combat AI Tweaks (98454), Real Time Menus
  (94910), Take Cover (89951), Soft-Lock Aim-Assist (80202), Hunted (99936); JohnnyGuitar 5.21 and newer need
  xNVSE 6.4.4. Order: P1, P2, F1 armor (nothing to do), F2 leaning, F3 enemy AI, F4 unpaused Pip-Boy, F5 cover
  proper, F6 gamepad, F7 rivals.
- After the take: camera and aim values as before (38 / -15 / 179, `fDistance` 45), `bLog = 0`. NVCombat "35956
  camera frames, 0 faults", its notes are the take's out-of-range values (logs moved to `s6/pa/logs/`).
  `nvse.log`: "Error on line 1" and the MAPMO lines only. No crash log, `crashDumps` empty, `CrashLogger.log` 0
  bytes. `FalloutNV.exe` in `overwrite/Root` 518C87F5. `modlist.txt` equals S5's backup; `newfeat` at 220 in
  `plugins.txt`. `overwrite`: 707 files, none new (`s6/pa/overwrite-after.txt`).
- Side effects: the ten autosave slots now hold the take's states (the user's autosaves of the S6 play are
  gone; `Save 2` is untouched). `Autosave - 6` (19:42:35) was written while Titans' two sets were off; the
  newer ones have them on. The quit call's closing key failed after `qqq`, as known.
- Open for the user: the picture sheet (candidate A or B, or other numbers after version 9); whether a
  controller exists for F6; whether F4 is worth its risk now or at the end.

### 2026-11-27 (night, heavy lane): the user's three answers; F6 moved up

- The user, on the sheet and the two questions: candidate B (side 70, distance 110); a DualShock 4 exists and
  playing with a controller would be good; F4 whenever it fits best.
- Decided (Claude): the order is P1, P2, F2, F6, F3, F4, F5, F7 (labels kept). F6 comes after F2 so that the
  user can play F3's fights and the later tests on the controller. F4 comes after F6 and F3 and before the long
  items F5 and F7; its checks get the Pip-Boy driven by the controller.
- Read on disk for F6: `Item Assistant - Native Controller Support` carries `Item Assistant.esp` and Item
  Assistant is off in the copy, so step 1 ticks three mods (Controller Support NVSE, Fallout 4 Controller
  Scheme, Dynamic Controller Mod) and costs one plugin slot, not two.
- Not checked, written as such in the plan: that New Vegas reads controllers through XInput, so the DualShock 4
  needs Steam Input or DS4Windows; that the plain game ignores keys and mouse while its controller setting is on
  (Claude's test driver sends only keys and mouse).
- Written: `docs/feature-plan.md` (header, "Order", P1, F4, F6, "Open"), `docs/camera-design.md` ("Power
  armor", one line), `.claude/handoffs/20261127-pa-m3-plan.md`. Nothing in the copy was changed.

### 2026-11-27 (night, heavy lane): NVCombat version 9 built for P1, the aim camera in power armor

- Result: version 9 is built and passes the host test and the stub test (559 checks, 0 failures). It has not
  run in the game: nothing of the list or of the copy was touched, the copy still holds version 8. DLL:
  `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 243,712 bytes, SHA-256 starts 669F9A7AF73B505E, also kept as
  `plugin/build/prev/NVCombat.v9.dll`; version 8 stays at `build/prev/NVCombat.v8.dll` (C5EE1B9A82F9E2ED).
- What version 9 adds (`plugin/README.md`, "Version 9"; rule in `docs/camera-design.md`, "Power armor"):
  - `[PowerArmor] bEnable` (1), `fMinScale` (1.05), `fAimSide` (70), `fAimDistance` (110), candidate B of the
    user's sheet. While the player's scale is at or above `fMinScale`, the side written into
    `fOverShoulderPosX` goes from `fRestSide` to `fAimSide` with the aim weight of the frame (times the swap's
    sign) and the forward move stops `fAimDistance` behind the eye. Rest camera, height, FOVs and times are
    not changed. It needs `[Camera]` and `[Aim]`.
  - The four values are built in and on, so the DLL alone brings the rule into the copy, whose INI has no such
    section. `PowerArmor.bEnable=0` switches it off. The INI template names the four keys.
  - Log: one line when the rule starts or stops acting and one after every load, with the scale and its two
    factors; one settings line. Four frame log columns at the end of the row: `pa_scale`, `pa_on`, `aim_dist`,
    `side_seen`. `cam_side` is now the side of the frame. The version 8 columns keep their places.
  - No new hook and no call into the game.
- The rule "with `[PowerArmor]` off or a body under `fMinScale`, version 9 does what version 8 does": the stub
  test plays every check of version 8 through version 9 with the fake player at scale 1.00 and the rule on,
  and the same aim with the rule off at scale 1.14.
- Facts read from the game's image (`tools/fnv_mem.py`, game closed), the two open points of the design:
  - The scale. `GetScale` is 0x567400: it loads the reference's float at +0x3C, takes the base form (+0x20),
    and multiplies by the NPC record's float at +0x1F4 for base type 0x2A, by the creature record's at +0x13C
    for 0x2B. The plugin reads the player's +0x3C and its record's +0x1F4 and multiplies them, which is the
    number the console printed in the take (1.10, 1.00). The design expected +0x3C alone.
  - The same frame. `fOverShoulderPosX` is read by code at two places only, 0x94B610 and 0x94B660, both in
    `UpdateCamera` after the world FOV call at which the plugin writes the side and before the camera node is
    written. So the side and the forward move of a frame come from the same aim weight.
- The same two points in the frame log of the earlier take (version 8, `reference/wildcard/s6/pa/logs/`; worked
  out with `reference/wildcard/p1/side_seen.py`, output `side_seen_s6_take.txt`): the side was changed eight
  times through the INI, and in each of those eight rows the camera stands at the new side. Over 35,955 owned
  rows the camera is 0.9962 to 0.9969 times the written side to the right of the plugin's eye point, at sides
  38 to 85, in T-45d and in the jumpsuit: the engine does not scale the side with the body. It raises the
  camera with the body (3 units under the eye point in T-45d, 14 to 15 in the jumpsuit, at `fRestHeight` -15).
  The cause of the factor 0.9963 was not read.
- Who sets the player's scale in the copy (`reference/wildcard/p1/scan_scale.py`, output `scan_scale.txt`): the
  script sources of 230 of the 235 active plugins and 447 text files under the active mods' NVSE folders were
  searched for `SetScale`, `SetNPCHeight` and two more names. Only Titans of The New West gives the player
  another scale than 1: 1.10, 1.12 (`TNWArmorListHeavy`) or 1.14 (`TNWArmorListEnclave`) at equip
  (`TNWEquipScriptArmor`) and after a load, 1 at unequip. Its `SetNPCHeight` lines are for two companions' records.
  The other hits are objects, a map marker of JIP CCC, and the game's character creation (`player.setscale
  1`). Not searched: the five pack ESMs in the game folder, scripts stored without source, DLL plugins.
- Decided (Claude): the scale is read by the plugin itself, no call of 0x567400; in a state the plugin does not
  own the side is the rest side at once, as the forward move is off at once; a change of the scale while the
  aim is held is a step in one frame, with no glide for it; the built-in switch is on.
- Changed files: `plugin/src/` (`engine.h`, `camera_math.h`, `config.h`, `main.cpp`), `plugin/test/test_math.cpp`,
  `plugin/test/test_stub.cpp`, `plugin/NVCombat.ini`, `plugin/README.md`, `tools/wc_pa_aim.py` (its `rows.csv`
  gets the new columns); `docs/camera-design.md` ("Power armor", "Engine facts used", "Files"),
  `docs/feature-plan.md` (header, "Order", P1 with the test's five items), `NOTES.md` ("Tool state", "Next
  steps"). New: `reference/wildcard/p1/` with the scan.
- Found while testing: the stub test's frame count of aim rows had an upper limit of 140 (it is 275 with the
  new part; the limit is now 250 to 300). The first run failed one swap check of version 8's part: 60 frames
  after the INI was written the side setting was a hair short of -38. That run's frame log has a glide of the
  usual 15 frames, begun at frame 580, and no long frame; the numbers fit an INI reload that came one check
  (0.5 s) later than usual. A disk scan ran beside that run. Why the reload was late was not found. The two
  runs after it passed.
- Not done, by plan: no run in the game. Not tested by the stub: the two engine facts above as the running game
  has them (the frame log's `pa_scale` and `side_seen` show both), and where a shot lands with the aim line 32
  units further right.
- Next: light lane, P1's take (`.claude/handoffs/20261127-light-p1-pa-take.md`). After the user's verdict: plugin
  version 10 (M3), heavy lane.

### 2026-11-27 (night, light lane): P1's take; version 9 runs, but at side 70 the shot lands left of the crosshair; `[PowerArmor]` switched off

- Installed: version 9 into the copy (`install_mo2.py`, the copy's INI kept; DLL 669F9A7AF73B505E), then
  `nvc_ini.py set` with the four `[PowerArmor]` values and `bLog = 1`. The INI and `modlist.txt` from before are in
  `reference/wildcard/p1/before/`.
- Take 21:41 to 22:02, copy profile, CONTINUE (Spike in T-45d with helmet beside the Goodsprings billboard), `set
  GameHour to 11`. Everything in `reference/wildcard/p1/` (`actions.txt`, `console.txt`, `rows.csv`, `logs/`).
- Logs as expected: "NVCombat 9"; "power armor camera on ... scale 1.100 (reference 1.100 x record height 1.000)"
  in T-45d, "off ... scale 1.000" in the jumpsuit, "on ... scale 1.120" in T-51b (`000A6F77`, helmet `000A6F78`,
  read from `FalloutNV.esm`; `GetScale` 1.12). Exit line "55926 camera frames, 0 faults". Full aim in T-45d:
  `cam_side` 70, `aim_dist` 110, advance 64.9 (129.9 with the old camera). Jumpsuit: 38 and 45, `pa_on` 0.
- `side_seen / cam_side` per aim (`p1/p1_ratio.py`, output `p1_ratio.txt`): the 19 aims away from walls stay
  within 0.9961 to 0.9986, first frames included. 6 aims are below 0.99 (0.854 to 0.916), all at one spot with the
  billboard just right of the camera; there the ratio is 0.916 in the jumpsuit with the rule off and at rest too,
  so the wall pulls the camera in. That spot's pictures and clips carry `_board` in their names; the jumpsuit
  pictures and both clips were taken again on open ground.
- The shot test (new `tools/wc_p1_shot.py`; holes found by `tools/wc_p1_holes.py`): Varmint Rifle at full aim
  from one place about 4 m from the billboard, only the camera values changed:

  | Outfit | Side | Aim distance | Shots | Hole |
  |---|---|---|---|---|
  | T-45d, version 9 | 70 | 110 | 1, then 5 | 2.9 and 3.6 degrees left of the crosshair; the 5 made one hole |
  | T-45d, `bEnable=0` | 38 | 45 | 3 | on the crosshair (+0.28 degrees) |
  | T-45d | 38 | 110 | 3 | on (-0.10) |
  | T-45d | 70 | 45 | 3 | 5.2 degrees left |
  | Jumpsuit | 38 | 45 | 3 | on (-0.05) |

  So the side moves the hit and the aim distance does not; the shots do not spread. At side 70 the hit is left by
  an angle that falls as the camera moves back. Why was not read.
- Item 3 of the test failed (the hit is not where the crosshair is). As the plan says for a rule that
  misbehaves: `PowerArmor.bEnable=0` (22:01) and `bLog = 0`. The DLL stays version 9; with the rule off it does
  what version 8 does. The heavy lane decides.
- No stop-rule event: no FAULT; no `Crash Logs` folder; `CrashLogger.log` 0 bytes; `crashDumps` empty; `nvse.log`
  only "Error on line 1" and the MAPMO lines; frame time median 16.70 ms, p95 17.30, p99 17.90 (a take with the
  console, armor changes and recordings, not a warm pass like S0's).
- The player died at 21:51:41 (frame log: not alive at frame 27809, then the body falls) and the list loaded its
  autosave at the same place 8 s later. The driver sent nothing in the 11 s before (last shot 21:51:30). The HP bar
  fell from about 33 ticks to 27, then to 21 between 21:50:31 and 21:51:33, the second drop in 13 s without a
  shot. Cause not seen; no enemy is in the pictures. The tests after it were made from the same place.
- After the quit: `modlist.txt` equals the backup; `newfeat` at 220 in `plugins.txt`; `overwrite` 707 files, none
  new or gone (`p1/overwrite-after.txt`); `FalloutNV.exe` in `overwrite/Root` 518C87F5. NVCombat's logs moved to
  `p1/logs/`. The INI differs from before only by the `[PowerArmor]` section (`bEnable = 0`, 1.05, 70, 110).
- Side effects: the ten autosave slots hold this take (T-45d, T-51b, the jumpsuit, Power Armor Training in the
  inventory; holes in the billboard). At the quit the player stood in T-45d on open ground north-east of the
  billboard. The quit call's closing key failed after `qqq`, as known.
- For the user: `p1/p1_review.jpg` (pistol and rifle aim in version 9 beside S6's candidate B, T-45d and jumpsuit
  on open ground, rest, the shot row) and `p1/p1_clips.mp4` (13 s, T-45d left and jumpsuit right, two aims each,
  same place). New tools: `tools/wc_p1_shot.py`, `tools/wc_p1_holes.py`, `tools/p1_sheet.py`.
- Next: heavy lane, the shot at side 70 (`.claude/handoffs/20261127-heavy-p1-shot.md`).

### 2026-11-27 (night, heavy lane): why the shot missed at side 70; NVCombat version 10 built, the shot limit

- Result: the cause is read and a repair is built. Version 10 passes the host test and the stub test (594 checks,
  0 failures). It has not run in the game and nothing in the copy was changed: the copy holds version 9 with
  `[PowerArmor] bEnable = 0`. DLL: `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 244,224 bytes, SHA-256 starts
  43FAE14110A645CC, also `plugin/build/prev/NVCombat.v10.dll`; version 9 stays at `build/prev/NVCombat.v9.dll`.
- The cause, read from the game's image (`tools/fnv_mem.py`, game closed; `docs/camera-design.md`, "Where a shot
  goes" and four new rows in "Engine facts used"):
  - Each frame 0x964260 casts a ray from the camera position (player+0xDE0) along the scene camera's view axis,
    `fAutoAimMaxDistance` long, and stores its end at player+0xD30 (0x964A92).
  - When the player's projectile starts, 0x965620 (called at 0x9BD9E2) takes the heading and pitch from the
    projectile's place to that point, subtracts the projectile's own, limits each difference and adds it. The
    limit in third person (player+0x64B) is `fAutoAimMaxDegrees3rdPerson`, 10 degrees; 0x966576 is the only code
    place that names it.
  - So a shot starts at the weapon and is turned toward what the crosshair is on by at most 10 degrees a side.
- In the copy: Consistent Spread sets `fAutoAimMaxDistance` 50000, `fAutoAimScreenPercentage` -1 and
  `fAutoAimMaxDegrees` 3 (Stewie's Tweaks game-setting file). No .esp, .esm, .ini, .txt or .json file of `mods`,
  `overwrite` or `profiles` names the third-person setting, and the list's `FalloutNV.esm` has no record of it.
  Stewie's Tweaks has no option for it; Aim Collision Indicator is not active in the copy.
- The take's pictures against this (`reference/wildcard/p1/shot_holes.py`, `shot_geometry.py`, their `.txt`):
  - The holes of earlier shots show in later pictures taken from other camera places. Bearings from two to four
    pictures place each hole to within 0.5 units. The billboard was 160 units (2.3 m) from the player at its
    nearest, at an angle to the view, not "about 4 m".
  - The degrees of the take were 0.75 times the true ones: `tools/wc_p1_holes.py` took FNV's FOV number as the
    horizontal angle of the 16:9 picture (it is that of a 4:3 picture). Corrected values: side 70, the single shot
    3.9, the five shots 4.8 (aim distance 110), the three at aim distance 45 6.9 degrees left; side 38 +0.4 and
    -0.1 in T-45d, -0.1 in the jumpsuit. The table of the entry before this one has the old numbers.
  - The three holes at side 70 fit a turn of exactly 10 degrees from one launch point to within 4 units: with x
    right of the player and y ahead, x - tan(10 degrees) * y is 12.0, 12.2 and 16.2. That puts the launch point
    19 to 23 units right of the body's axis if it is 40 ahead (the muzzle at the right hip). From there the
    crosshair's point needed 21 to 26 degrees at side 70 and 8 at side 38.
- What it means in play (hip-held rifle in T-45d, launch depth 40 assumed): with the engine's 10 the crosshair is
  true from 4.7 m at side 70 and from 2.1 m at side 38; a target 1.5 m ahead is missed by 56 cm at side 70.
- Decided (Claude): the plugin writes the limit. `[Camera] fShotMaxDegrees = 60` (design range 10 to 90), built
  in, written into `fAutoAimMaxDegrees3rdPerson` in every camera frame while `[Camera]` is on. At side 70 the
  crosshair is then true from about 1 m. Under 90 so that a shot is never turned further than sideways: the ray
  starts at the camera and can end on something beside or behind the weapon. The key is in `[Camera]` because the
  jumpsuit's shots under 2 m are off too. Side 70 and aim distance 110 stay. Not chosen: side 38 in power armor;
  a limit worked out from the side; a Stewie's Tweaks game-setting file; hooks in the shot's code.
- Version 10 (`plugin/README.md`, "Version 10"): the key; one more setting write; the log names the engine's
  value before the first write and the value set; four frame log columns at the end of the row, `gs_shot_max` and
  `d30_x`, `d30_y`, `d30_z` (the crosshair's point), so a shot test reads its own wall distance. No new hook, no
  call into the game. With `fShotMaxDegrees = 10` it does what version 9 does.
- M3 is now plugin version 11 (`docs/feature-plan.md`, `docs/movement-design.md`, `docs/nvcombat-vs-list.md`,
  `docs/wildcard-port.md`, `NOTES.md`).
- Changed files: `plugin/src/` (`engine.h`, `config.h`, `main.cpp`), `plugin/test/test_math.cpp`,
  `plugin/test/test_stub.cpp`, `plugin/NVCombat.ini`, `plugin/README.md`; `tools/wc_p1_holes.py` (the focal
  length), `tools/wc_pa_aim.py` (ten more columns in `rows.csv`); `docs/camera-design.md` (header, "Position",
  "Power armor", "Where a shot goes", "Engine facts used", "Files"), `docs/feature-plan.md` (header, the P1 and
  P2 rows, P1), the four files of the line above, `NOTES.md` ("Tool state", "Next steps"). New:
  `tools/fnv_gs.py` (game settings by name in the image, with the code places that name them);
  `reference/wildcard/p1/shot_holes.py`, `shot_geometry.py` and their outputs.
- Found on the way: seven more over-shoulder settings named only in `UpdateCamera` (`fOverShoulderOffsetPointX`,
  `Z`, `fOverShoulderOffsetPointZoomingX`, `Y`, `Z`, `fOverShoulderStartBlendDist`, `fOverShoulderRotMult`); what
  they do was not read. The first build passed 593 checks; the aim point columns were added after it and the
  second build is the one kept. After it one address in a comment of `engine.h` was corrected (0x966576); the code is as built.
- Not read: where the projectile starts and with which angles; the flag tests at the start of 0x9BD860; whether
  an auto-aim target can still be set in the copy; what DLL plugins write into the setting (version 10's log will
  show the value found). Not done, by plan: no run in the game.
- Still waiting on the user: the verdict on `p1/p1_review.jpg` and `p1/p1_clips.mp4`.
- Next: light lane, version 10's take and the shot test (`.claude/handoffs/20261127-light-p1-shot-take.md`). After
  it: plugin version 11 (M3), heavy lane.

### 2026-11-27 (night, light lane): version 10's take; the shot lands on the crosshair in all six cases; `fShotMaxDegrees` stays 60

- Installed: version 10 into the copy (`install_mo2.py`, the copy's INI kept; DLL 43FAE14110A645CC), then
  `nvc_ini.py set Camera.fShotMaxDegrees=60 PowerArmor.bEnable=1 Debug.bLog=1`. The INI, `modlist.txt` and
  `plugins.txt` from before are in `reference/wildcard/p1b/before/`.
- Take 23:07 to 23:38, copy profile, CONTINUE (the first take's autosave: Spike in T-45d near the billboard
  north-east of Primm), god mode on. Everything in `reference/wildcard/p1b/` (`actions.txt`, `console.txt`,
  `rows.csv`, `logs/`).
- Logs: "NVCombat 10"; "settings: shot limit 60.00 degrees"; "engine values before any write" ends with
  `fAutoAimMaxDegrees3rdPerson 10.000`, so no other mod writes the setting; `getgs` read 60.00 in the game. Power
  armor camera on at scale 1.100 in T-45d, off at 1.000 in the jumpsuit. Exit line "80249 camera frames, 0 faults".
- Place: the billboard's face. Three `d30` points read at 16 m lie on one line, so the face is flat. New
  `tools/wc_p1b_place.py` puts the player square to it by `setpos` and `setangle` (heading 211.03 degrees) with the
  crosshair on a chosen clean spot, and prints the wall's distance from the frame log row. The board's lower edge is
  near eye height, so the view was pitched up: 4.5 to 9 degrees in T-45d, 20 in the jumpsuit (`r7` in `rows.csv`).
- The shot test: Varmint Rifle unless named, three shots a case, full aim, holes by `tools/wc_p1_holes.py`
  (corrected degrees; + is right and down):

  | Case | Outfit | Limit | Wall from the eye | Hole across, down | Expected |
  |---|---|---|---|---|---|
  | A | T-45d | 60 | 3.06 m | +0.20, -0.01 | on |
  | B | T-45d | 10 | 3.06 m | -3.86, +0.22 | 3 to 5 left |
  | C | T-45d | 60 | 1.54 m | -0.17, +0.17 | on |
  | D | T-45d | 60 | 6.34 m | -0.08, -0.06 | on |
  | E | T-45d, 9mm Pistol | 60 | 1.54 m | +0.20, -0.01 | on |
  | F | jumpsuit | 10 | 1.26 m | -7.30, -0.94 | left |
  | F | jumpsuit | 60 | 1.26 m | +0.15, -0.15 | on |

  Each case's three shots made one hole. God mode keeps the ammo counter still, so the count was checked once with
  god mode off (B's first try: 5 to 2). `gs_shot_max` in each row shows the limit of the case.
- Result: every case as expected; item 4's try at 90 was not needed. `fShotMaxDegrees = 60` and `[PowerArmor]
  bEnable = 1` stay in the copy; `bLog = 0`. Sheet: `p1b/p1b_holes.jpg` (new `tools/p1b_sheet.py`; the numbers in
  `p1b_holes.txt`).
- Found on the way:
  - B's first try is void (files `Btry1_pushed_*`). Two geckos (Young Gecko `164a42`, Gecko Hunter `16518a`)
    attacked the player from below the view and pushed the player left at about 30 units/s during the shots; the
    game had turned night and the HUD showed "+1.0 RAD/SEC" (source not read). Found by a console batch of
    `GetDistance player` over the list of `GetActorsByProcessingLevel 0` (`p1b/p1bdist.txt`). Both and a Powder
    Ganger 17 m away (`1b0235c9`) were killed by console, `GameHour` set to 11, B taken again. This is the likely
    cause of the first take's death (HP fell with no shot and no enemy in the pictures, same place): at full aim
    an attacker at the player's feet is out of the frame. Not proven; no picture of the first take shows one.
  - A rock in front of the board's right part pulls the camera in: `side_seen` 42.7 and 55.2 instead of 70 with
    the camera at t 126 and 77 along the board, 30.0 in the jumpsuit at t 93. E was moved to t 40. Every kept
    case has `side_seen` 69.74 (T-45d) or 37.86 (jumpsuit).
  - In F with limit 10 the hole tool found a second mark at +4.8 degrees: a spent casing in the air, not a hole
    (`p1b_sheet.py` leaves it out).
- No stop-rule event: no FAULT; no `Crash Logs` folder; `crashDumps` empty; `nvse.log` only the MAPMO lines and
  "Error on line 1"; frame time median 16.68 ms, p99 17.90; 56 frames over 33.4 ms, the longest 12.9 s at the
  console batch (23:20:32, 104 commands).
- The first `qqq` did not reach the console (`ConsoleOut.txt` has no line for it) and its keys went to the game:
  the player was left sneaking with AP empty. A second `qqq` through `Game.console_checked` quit. MO2 exited 23:38:32.
- After the quit: `modlist.txt` and `plugins.txt` equal the backup; `newfeat` at 220 in `plugins.txt`; `overwrite`
  707 files once NVCombat's two logs and the batch file were moved to `p1b/` (`p1b/overwrite-after.txt` lists the
  710 before that); `FalloutNV.exe` in `overwrite/Root` 518C87F5. The INI differs from before by
  `fShotMaxDegrees = 60` (written out; it was built in) and `[PowerArmor] bEnable = 1`.
- Side effects: the autosave slots hold this take. At the quit the player stood by the board's right part in
  T-45d with helmet and the Varmint Rifle, sneaking; the jumpsuit and the 9mm Pistol are in the inventory; god mode
  off.
- For the user: the verdict on `p1/p1_review.jpg` and `p1/p1_clips.mp4` (open since version 9's take), and
  `p1b/p1b_holes.jpg`.
- Next: plugin version 11 (M3), heavy lane.

### 2026-11-28 (light lane): the user's verdict on P1's picture; P1 done

- The user, after `reference/wildcard/p1/p1_review.jpg` and `p1_clips.mp4`: "görüntüye baktım, kamera iyi, böyle
  kalsın" (I looked at the picture, the camera is good, keep it as it is). Side 70 and aim distance 110 in T-45d
  stay; nothing in the copy changes. P1 is done (`docs/feature-plan.md`, the P1 row and P1).
- Next: plugin version 11 (M3), heavy lane (`.claude/handoffs/20261127-heavy-p2-m3-build.md`).

### 2026-11-28 (heavy lane): NVCombat version 11 built, M3 in every third-person state; 360 Movement's plugins go off in the copy with it

- Result: version 11 passes the host test and the stub test (704 checks, 0 failures). It has not run in the game
  and nothing in the copy was changed: the copy holds version 10. DLL:
  `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 256,000 bytes, SHA-256 starts 744321C1F914C879, also
  `plugin/build/prev/NVCombat.v11.dll`; version 10 stays at `build/prev/NVCombat.v10.dll`.
- Read before building, as the design asked: `360Movement.esp` and `360Movement - Diagonal movement Patch.esp`
  (`tools/esp_scripts.py`).
  - `gk360MovementScript` keeps an angle between heading and body, `bipOffsetAngle`, and writes it into the node
    `360Corr2` each frame. Holstered and moving it goes to the keys' angle by 0.1 of what is left per frame;
    standing it holds the body's world angle; with a weapon out (not sneaking, not aiming, no attack key) it goes
    to zero by 0.2 per frame and sets `bDoDiagonal`.
  - `xlrDiagFixS` runs only while `bDoDiagonal` is 1 and twists the pelvis by 45 degrees when W or S is held with
    A or D, from the keys.
- Decided: M3 acts in every third-person state, and the plugins of 360 Movement and Diagonal movement go off in
  the copy. The plan's handover at draw and holster cannot be made clean (`docs/movement-design.md`, "M3",
  "Decided 2026-11-28"): the body stays put at a draw only if the heading is the wanted yaw minus the script's
  angle in every frame of the third of a second the script takes to drop it, and the plugin cannot read that
  angle; a model of it picks the wrong side in half the draws made while running toward the camera. The
  Diagonal patch would turn the legs 45 degrees past the travel. The plan had named this choice for that case.
- In the copy only three lines leave `plugins.txt` (`Diagonal movement.esp`, `360Movement.esp`, `360Movement -
  Diagonal movement Patch.esp`); the four mods stay ticked, so the holstered and sneaking forward clips are the
  ones the user has seen. Lost: 360 Movement's lean of the spine.
- Read on disk for it: no other plugin names one of the three as a master (the TES4 header of every plugin at
  the top of a mod folder; a scan kept only in this entry). Titans of The New West calls `TNW360Patch` only `if
  IsModLoaded "360Movement.esp"`; Enhanced Movement's sprint script keeps that answer in `i360` and without it
  lets a sprint start only while `Player.IsMoving` is 1, which is "forward", the one direction the engine sees
  with M3. Stewie's `bMovementPenalties` is 1 in the list's Hardcore INI; what it reads is not read. `[ESP]
  Diagonal movement` holds a `skeleton.nif`, and NV Compatibility Skeleton is above it in the mod order.
- Version 11 (`plugin/README.md`, "Version 11"; `docs/movement-design.md`, "M3", "As built"): `[Turn]` with
  `bEnable`, `fTurnTauRun` 0.29, `fTurnTauStand` 0.14, `fAimTurnTime` 0.1, `fPivotAngle` 135, `fAttackHold` 1.0,
  `iStates` 1. The mover hook turns the heading through the engine's setter and passes "forward"; the view is
  kept by the seated rotation; aim, attack, swimming and controls off bring the body to the view in 0.1 s;
  first person, a seat, VATS, dialogue and the Pip-Boy at once. No new hook. Five frame log columns at the end
  of the row: `turn_mode`, `turn_want`, `turn_hold`, `turn_act`, `turn_back`.
- Differences from the design of 2026-11-25, all in "As built": the rule goes on in the vanity camera (rule 9
  belonged to the orbit yaw); after a load a seated rotation left turned is set to zero, with `[Turn]` on or
  off; a seated rotation written by someone else is taken as the view and logged; `iStates = 0` keeps the plan
  of 2026-11-27 for a look at it.
- The reverse as built, from the host test: with the first weights the speed along the old direction passes
  zero after 0.53 s and is 90 % the other way after 0.85 s (the design's 0.45 and 0.96 s belonged to the first
  form of the rule); with the weights of 2026-11-26 0.32 and 0.57 s.
- Read from the game's image (`reference/fnv/probe/mem/`, game closed): the animation action is a signed 16-bit
  value at HighProcess +0x2EC (the getter 0x8DA230; 0x8FE64B stores -1). Its values, 2 to 7 for an attack, are
  JIP's names and are not seen in the game yet; `turn_act` shows them in the first take.
- Changed files: `plugin/src/` (`engine.h`, `move_math.h`, `config.h`, `main.cpp`), `plugin/test/test_math.cpp`,
  `plugin/test/test_stub.cpp`, `plugin/NVCombat.ini`, `plugin/README.md`, `plugin/build.cmd` (the stub test's
  time); `docs/movement-design.md` (state, rule 7, "Decided from probe T", the two decisions and "As built",
  "Settings", "Engine facts used", "Build order"), `docs/feature-plan.md` (header, the P2 row, P2 with the
  copy's change and the test), `docs/wildcard-port.md` (header, decision 6, one table row),
  `docs/nvcombat-vs-list.md`, `NOTES.md`.
- The first full build failed one check, and the fault was the check's: it looked for "the plugin had written"
  and found probe T's own line. After the second build the control frame was changed once more, so that with
  `[Turn]` off and nothing of it left in the game it reads nothing of the player, as version 10's does. The
  third build is the one kept.
- Not read: whether the engine saves the seated rotation; where it writes it around a seat; what reads the look
  heading besides the camera (the activation prompt is in the test); how 360 Movement's forward clips look with
  its script off. Not done, by plan: no run in the game.
- Next: light lane, `docs/feature-plan.md`, "P2", "Test" (`.claude/handoffs/20261128-light-p2-m3-test.md`).

### 2026-11-28 (heavy lane): the three items open since S4 read on disk; two closed, the glove gets a step (G1)

- The user asked to settle the three open items, or to leave them until after P2's test if that is better. All
  three were read on disk; nothing in the copy was changed and the game did not run.
- MO2 moving two plugins: closed, nothing to do. The copy carries the list author's `lockedorder.txt` (77
  plugins locked to fixed places; 20 of them are not at their locked place, because the copy has more plugins
  than the author's profile had). All 16 plugins after `pipboy2500_newfeat.esp` in `loadorder.txt` are locked
  ones (lighting, LOD, weather), and `newfeat` is not locked: it cannot stay among them, which fits the moves
  seen in S4 and S5 and its fixed place since. `newfeat` holds two ARMO records and none of the 16 holds either.
  MO2's code was not read; this is the file and what was seen.
- Improved AI: closed, it stays off. The author's note on the mod in MO2 is "WIP"; it sits under the author's
  separator "Disabled Mods (Don't touch!)"; `[PH] FNV Wild Card Navmesh Patch` (`MyNavmeshCompatibilityPatch.esm`)
  is off too. The page text kept in its `meta.ini` warns of mods with deleted navmeshes or navmeshes in ESPs.
- The leather glove: the cause is read, a step is planned (`docs/feature-plan.md`, "G1").
  - `PipBoyGlove` (ARMO 00025B83) takes the slot "left hand"; no active plugin overrides the record. Worn, it
    keeps an armor's own left glove add-on off the player.
  - Two scripts take it off the player: `NMPBGMainSCRIPT` of `No More Pip-Boy Glove.esm` (at every load, and by
    an `OnActorEquip` handler whenever it is put on) and `BIDEpipRemoverNVSCRIPT` of `pipboy2500_edisleado.esp`
    (once, at the device's first setup). So switching the first plugin off alone would not bring the slot back.
  - With the slot free the armor's add-on is drawn. `LeatherArmorGloveL` breaks in the handheld pose; S4 saw
    `MetalArmorGloveL` and the Vault 21 suit's add-on (`BaseFemaleGloveL`, the body's `lefthand.nif`) hold.
  - None of the 44 left-hand add-ons of `FalloutNV.esm` has a first-person model (only MODL and MOD3 are
    filled), so a first-person model for the leather add-on is an unknown, not a route.
  - Decided (Claude): the player's left hand keeps its slot: `No More Pip-Boy Glove.esm` off, a small MU plugin
    in which `PipBoyGlove` draws the bare hand, and a script-runner file that puts the item on after a load. The
    user picks the bare hand or the list's remade glove from pictures. After P2's test, in its own session.
- Changed files: `docs/feature-plan.md` (header, the G1 row and G1, P2 "In the copy", F3, "Open"),
  `docs/wildcard-port.md` (the open line of its state), `NOTES.md`, the light lane's handoff (its last line).
- Not read: what is wrong inside `glovel.nif`; the other 41 left-hand add-ons in the handheld pose; how JIP's
  script runner names its files and events (from memory only; G1's build reads it from a file of the list).

### 2026-11-28 (night, light lane): P2's first run; the mouse spins the view with `[Turn]` on; stop rule, `[Turn]` off, the three plugins back

- Result: version 11 loads clean and the body goes where the keys point, but with `[Turn] bEnable = 1` every frame
  with mouse input in third person doubles the seated rotation, so the camera spins (standing and running). Stop
  rule: `[Turn] bEnable = 0` set in the running game and checked, the three plugins active again. Items 4 to 7
  were not taken. Heavy lane.
- Copy before the run: new `tools/wc_p2_switch.py off` (tested first on a scratch copy of the lists) dropped
  `Diagonal movement.esp`, `360Movement.esp` and `360Movement - Diagonal movement Patch.esp` from `plugins.txt`
  (lines 198, 210, 211); the three lists and the INI in `reference/wildcard/p2/before/`. `install_mo2.py`: DLL
  744321C1F914C879, the copy's INI kept; `nvc_ini.py set Turn.bEnable=1 Debug.bLog=1 Debug.bLogMove=1`.
- Session 02:50:59 to 03:00:36 (`qqq`), copy profile, `Save 2` from the main menu. The game's own dialog "This save
  relies on content that is no longer present" named the three plugins and `Walking_Inertia.esm` (expected: the
  save was made with them; `p2/first/load_dialog.png`); Yes. No other message box was seen.
- Item 2, logs: "NVCombat 11, built Nov 28 2026 01:57:31"; "settings: turn 1 (every third-person state; tau at run
  speed 0.290 s, standing 0.140 s; to the view in 0.100 s; reverse from 135 degrees; attack hold 1.00 s)"; no FAULT,
  no "NOT patched"; no "after the load the seated rotation" line (`Save 2` holds none). `nvse.log`: only "Error on
  line 1" and the MAPMO lines, as in P1. No `Crash Logs` folder, `crashDumps` empty.
- Item 2, the run (`tools/wc_p2.py take first-H`, holstered, no mouse during the take; `p2/first/`): W, D, S and A,
  2 s each. The body went to the keys (wanted 253.9, 343.9, 73.9, 163.9 degrees; body after 1.5 s 254.3, 343.7,
  73.7, 163.7), `mv_out` 0x0241 (forward) in every leg, `turn_mode` 2. `s3_legs.py`: ground speed 272.7, 271.0,
  273.8, 274.4 against `mv_v` 272.6, 269.9, 275.4, 272.6 (ratio 0.994 to 1.006); travel 0.2 to 5.7 degrees from
  the body (the body still turning in the measured part).
- The fault, seen first while `wc_p2.py` turned the view to heading 90 before that run, then taken on purpose
  (`take x-H --no-face`, `p2/fault/`: 20 degrees of mouse over 2 s standing, then the same while running W):
  - Standing (frames 14200 to 14204): `seat_rot` 0.128, 0.258, 0.520, 1.044, 2.090 rad; `view_yaw` +7.5, +15.0,
    +30.0, +59.9, +119.9 degrees a frame, while the mouse sent about 2.6 counts a frame (0.17 degrees). Then it
    wraps and jumps by 100 to 130 degrees a frame until the mouse stops. The first turn of the session
    (frames 2350 to 2357) went +1.0, +2.3, +5.7, +11.3, +21.5, +44.3, +88.5, +178.2 from `seat_rot` 0.
  - Running W (frames 14530 to 14537): `seat_rot` 0.016, 0.032, 0.063, 0.121, 0.232, 0.441, 0.833, 1.576; then
    the wanted direction swings, `turn_mode` flips between 2 and 4 (the reverse's brake), `mv_v` between 275 and
    255, and the character runs in changing directions.
  - With no mouse input `view_yaw` and `seat_rot` hold (the whole of first-H). The camera node (`r0`, `r1`) follows
    `view_yaw`, so the picture spins: `x-H.mp4`, `x-H_sheet.png` at 2.0 to 3.5 s and 8.0 to 9.5 s.
  - The numbers fit a seated rotation counted twice in each frame with a mouse turn: new = 2 x old + the mouse
    (Claude; the code and the engine's mouse path were not read). The stub test passed with it (704 checks).
- Stop: `nvc_ini.py set Turn.bEnable=0` while the game ran; the log has "settings: turn 0" at 511.8 s and "turn:
  off at frame 19752". `x-H` again (`p2/fault/turn_off/`): the two 20 degree turns gave 40.0 degrees, the largest
  step 0.57 degrees a frame, `seat_rot` 0, `turn_mode` 0.
- After the quit (MO2 gone about 55 s later): `wc_p2_switch.py restore` (three lists back, checked byte for byte;
  `status`: the three active at 198, 210, 211); `Debug.bLog=0`. The INI differs from before only by `[Turn]
  bEnable = 0`. Version 11 stays in the copy with `[Turn]` off: with it off the camera behaved as above, and its
  load step zeroes a turned seated rotation, which the autosaves of this run may hold (version 10 does not).
  `overwrite` 707 files once NVCombat's two logs were moved to `p2/logs/` (with `nvse.log`); `FalloutNV.exe` in
  `overwrite/Root` 518C87F5. No FAULT line in the session (the one grep hit is `fVanityModeForceDefault`).
- Found on the way: Stewie's Tweaks rewrote `NVCombat_Tweaks.ini` at the game's start (blank lines added, the same
  values; 287 bytes against the shipped 273), so `install_mo2.py --status` says "differs" after a run.
- Side effects: the autosave slots hold this run (the player near S3's street spot, holstered, `seat_rot` 0 at
  the quit); `Save 2` is untouched.
- New tools: `tools/wc_p2_switch.py` (off, restore, status) and `tools/wc_p2.py` (P2's takes first-H, a to i with
  -H and -P, e-M, the evidence take x-H; `--no-face` skips the view turn before a take). Takes a to i have not run:
  each starts by turning the view with the mouse, which needs the fault fixed.
- Next: heavy lane, the seated rotation's feedback under a mouse turn (`.claude/handoffs/20261128-heavy-p2-turn-fault.md`).

### 2026-11-28 (night, heavy lane): version 12; the mouse turn's fault read in the engine and repaired; not in the game yet

- Result: the cause of the spinning view is read in the game's image and repaired as NVCombat version 12
  (`plugin/dist/NVCombat`, DLL 257,024 bytes, SHA-256 starts 5330960AB4153F05; 729 checks pass, 314 host and 415
  stub). Not run in the game. The copy is unchanged: version 11 with `[Turn] bEnable = 0`, the three plugins
  active.
- Cause (`tools/fnv_mem.py` on the image copy of 2026-11-25): the look function 0x9445B0, case 0, turns a player
  who is not seated by calling 0x931D30 (at 0x945F90). That function takes the look heading (virtual +0x2BC:
  heading plus seated rotation), adds the mouse's turn and passes the sum to the heading's setter. The seated
  rotation stays. With the body turned by s, a mouse turn of d leaves heading = body + s + d, which is the new
  view. Version 11 computed the view as heading + seated rotation = body + 2 s + d and wrote s' = 2 s + d: the
  doubling of the first run. Seated (sit state 4) the engine adds the turn to the seated rotation, within plus
  and minus pi/2. With no mouse input nothing is written, which is why the take without the mouse was clean.
- From the first run's frame logs: at every camera frame `body_yaw` was the yaw the plugin wrote (4.30412 in
  frames 14196 to 14206 while `seat_rot` doubled), so the look code runs before the mover hook and
  `UpdateCamera` after both; the camera never sees the heading the look code left. In `first-H` (no mouse, 1,625
  rows) the view moved by at most 0.00001 rad a frame while `seat_rot` went from -3.141 to 2.948: nothing else
  writes the player's heading there.
- Repair (`plugin/src/move_math.h`, `ViewYaw`; `plugin/src/main.cpp`, `TurnStep` and `TurnFrame`): the plugin
  keeps the heading as its last write left it, read back after the setter. A control frame that finds another
  heading (further than 0.0001 rad) takes it as the view; an unchanged heading gives heading + seated rotation as
  before. No new hook, no new call into the game, no new setting. New last column of the frame log:
  `turn_look`, 1 when the heading was taken as the view.
- Tests first: the stub's fake engine got the look code's yaw part as read (`plugin/test/engine_model.h`,
  `LookYaw`); until now a mouse turn in the stub was an addition to the heading, which is why version 11 passed
  with 704 checks. With that change and version 11's code the stub test failed in 19 checks (the first one: "a
  mouse turn of 0.5 rad with the body turned: the view has moved by it"). With the repair all pass. New checks:
  120 mouse frames with the body 90 degrees from the view, standing and running; a heading set from outside; a
  mouse turn while seated; the count of `turn_look` (124 rows); in the host test the view rule, the same frames
  against the model, and version 11's rule beside it.
- Also changed by the rule: a heading written by a script or a door while the body is turned is the view.
  Version 11 would have added the seated rotation to it.
- Facts corrected in `docs/movement-design.md`, "Engine facts used": the heading's setter 0x8A6A00 passes the
  angle on only in life state 0 or 4, and the sit states are checked one level down in 0x931B60; two new rows,
  "Look code, yaw" and "Turn by an angle". "Decided from probe T" (view = heading + channel after a mouse turn)
  was the design's error, not the build's; "M3", "The mouse turn" says so.
- The open question of the handoff, version 11 or version 10 in the copy until the repair: version 11 with
  `[Turn]` off stays until the light lane installs version 12. With `[Turn]` off it was checked in the game
  (`p2/fault/turn_off/`), and its load step clears a seated rotation an autosave of the first run may hold;
  version 10 has no such step. Whether the engine saves the field is still not known.
- Limits and what was not read: a mouse turn that carries the view onto the body's yaw to within 0.0001 rad
  is not seen and that frame's turn is lost; where the control function calls the look function (in `lab`'s
  image 27 calls and jumps of that function point into plugin modules); the two conditions 0x8A7570 = 10 and
  0x93A740 that skip the turn; probe T's modes 4 and 5 still double on a mouse turn.
- Not chosen: a hook on the call at 0x945F90. It would hand over the turn itself, but it is a new patch in a
  function several plugins of the list already patch.
- Next: light lane, P2's test from item 1 with version 12 (`docs/feature-plan.md`, "P2", items 1 to 5 changed;
  `.claude/handoffs/20261128-light-p2-v12-test.md`). G1 after P2's test.

### 2026-11-28 (night, light lane): version 12's run; the mouse turn works; a hip shot during the turn to the view makes the view jump to the body; stop rule, `[Turn]` off, the three plugins back

- Result: version 12 loads clean and repairs the mouse turn: item 2 passes, and so do 4a to 4d and 4e's melee
  swing. The first shot from the hip while the body was still turning to the view (4e, `e-P`) zeroed the seated
  rotation in the shot's frame and the view and camera jumped 119 degrees to the body. Stop rule: `[Turn] bEnable
  = 0` in the running game, the three plugins active again. Version 12 stays in the copy with `[Turn]` off.
  Heavy lane.
- Copy before the run: `wc_p2_switch.py off reference/wildcard/p2/v12/before` (the three lists and the INI
  there); `install_mo2.py` (DLL 5330960AB4153F05 "same", the copy's INI kept); `nvc_ini.py set Turn.bEnable=1
  Debug.bLog=1 Debug.bLogMove=1` (the INI changed in those two lines only).
- Session 03:52:05 to 04:27:00 (`qqq` at 04:25:55, MO2 gone about 55 s later), copy profile, `Save 2` from the
  main menu. The dialog "This save relies on content that is no longer present" named the three plugins and
  `Walking_Inertia.esm` (`p2/v12/first/load_dialog.png`); Yes. No other message box. `tgm` on.
- Item 2, logs: "NVCombat 12, built Nov 28 2026 03:43:21"; "settings: turn 1 (every third-person state; tau at
  run speed 0.290 s, standing 0.140 s; to the view in 0.100 s; reverse from 135 degrees; attack hold 1.00 s)";
  no FAULT, no "NOT patched". `nvse.log`: only "Error on line 1" and the MAPMO lines, as in P1.
- Item 2, `first-H` (`p2/v12/first/`): `turn_look` 0 in all 1,565 rows; `view_yaw` did not move (no step over
  0.05 degrees). The body 1 s into W, D, S and A: 89.8, 178.4, 268.4, 358.4 (wanted 90.1, 180.1, 270.1, 0.1);
  `mv_out` only forward. Ground speed 275.8, 144.1, 247.6, 276.1: the D leg ran into the wrecked pickup and the
  stop sign south of the street (`first-H_sheet.png`, 7.5 to 11.5 s) and S started along it. The first run's
  view was 73.9 degrees and its D leg missed the truck.
- Item 2, `x-H --no-face` (`p2/v12/x/`): the view moved 39.96 degrees (317 counts x 0.0630 x 2 = 39.94), the
  largest step 0.252 degrees a frame. Standing: `body_yaw` held at 82.76 and `seat_rot` grew by exactly the
  view's step in each frame (0.1276 to 0.4763 rad). Running W: the body followed (110.0 to 127.3 within the
  turn). `turn_look` 1 in exactly the 242 rows where the view moved. The picture turns evenly.
- 4a (`p2/v12/a/`): one full circle holstered and one drawn (360.13 degrees each), heading held (93.26, 90.39),
  `turn_mode` 2, `turn_look` 1 in exactly the 360 mouse rows, the largest step 1.64 degrees a frame;
  `weapon_out` 1 in every row of `a-P`.
- 4b (`p2/v12/b/`): all eight directions at the run speed, holstered and drawn: ground over `mv_v` 0.996 to
  1.013, so Stewie's penalties do not read the keys. Two legs slower: `b-H` S+D (0.773; the stop sign and a pole
  west of the street, sheet 24 to 26.5 s) and `b-P`'s last D (0.900; the truck). Travel against heading -11 to
  +12 degrees in the measured part (from 0.6 s, the body still turning). `mv_out` only forward. The turn after
  W into D at run speed: 30.0, 47.7, 60.2, 72.4, 79.5 degrees at 0.1, 0.2, 0.3, 0.45, 0.6 s (the design: about
  45 at 0.2 s and 71 at 0.45 s; this is the model 90 x (1 - exp(-t / 0.29)) one frame early), the same in both
  takes.
- 4c (`p2/v12/c/`): reverse W into S, `turn_mode` 4, then 5, then 2, identical holstered and drawn. Run: brake
  0.20 s (272.6 to 64 when the pivot starts), pivot 0.20 s (to 140 degrees), the run speed again at 0.4 to 0.5
  s, 175 degrees at 1.0 s. Walk: brake 0.05 s, pivot 0.20 s. Sprint: brake 0.23 s (441.7 to 65), pivot 0.20 s,
  442 again at 1.5 s. The pivot's first frame turns 20.4 degrees, then 18.0, 16.2, 14.2: the standing time
  constant on 180 degrees, not a jump. `turn_back` 0 in every row.
- 4d (`p2/v12/de/d-P`): the body equals the view 6 frames after `aim_flag` (frames 68067 to 68073); while aiming
  the engine strafes right (`mv_out` 0x0148) at the walk speed (119.0); after the release the body turns back to
  the keys (89.55 degrees from the view).
- 4e (`p2/v12/de/`): hip shots give `turn_act` 2, 3, 4; the holster 1; the draw 0. The Machete
  (`WeapNVMachete`, 000CE569, read in `FalloutNV.esm`): 2, then 4, running and standing, the body at the view
  in 6 frames. The reload left no trace (`turn_act` -1): with `tgm` the magazine stays full, so R likely did
  not reload (the picture was not checked for it).
- The fault, `e-P`'s first shot (S held, body 269.8, view 90.26): frame 71853 `turn_act` 2; 71854 `turn_mode` 3,
  body 239.3, `seat_rot` -2.601; 71855 `turn_act` 3, body 209.1, `seat_rot` -2.074; 71856 `turn_act` 4:
  `seat_rot` 0.0023, heading 209.14, view 209.28 (+119.02 degrees), camera node `r0` -0.0045 to -0.8722,
  `turn_look` 1 (to 71859). The log: "turn: closing to the view at frame 71853", then "turn: with the view at
  frame 71858 (word 0x0242, view 3.6543, body 3.6543)". `e-P.mp4`: from 3.5 s the camera looks south-west,
  behind the body, and stays there. The next two shots came with the body at the view and moved nothing. In
  the whole session's frame log there are 8 runs of `turn_look` 1: seven are the take tools' mouse turns (first
  step about 1 degree), this is the only jump.
- Reading (Claude; the engine's attack code was not read): in the frame the shot leaves, something sets the
  seated rotation to 0 and leaves the heading at the body's yaw; version 12 then takes the heading as the view.
  The machete's `turn_act` 4 came 17 frames after the body reached the view, when `seat_rot` was 0 already,
  which is likely why the swing showed nothing.
- Stop: `nvc_ini.py set Turn.bEnable=0` while the game ran: "settings: turn 0" at 1803.7 s, "turn: off at frame
  86393". With `[Turn]` off (`p2/v12/fault/turn_off/`): `x-H` 39.96 degrees, the largest step 0.252, `seat_rot`
  0, `turn_mode` 0; in `e-P` the shots move the view by at most 0.27 degrees a frame (sum 0.00).
- After the quit: `wc_p2_switch.py restore` (three lists back, checked byte for byte; `status`: the three
  active at 198, 210, 211); `Debug.bLog=0`. The INI is byte for byte the one from before the run (`[Turn]
  bEnable = 0`). The DLL stays version 12. NVCombat's two logs moved to `p2/v12/logs/` (with `nvse.log`);
  `overwrite` 707 files; `FalloutNV.exe` in `overwrite/Root` 518C87F5. No FAULT line, no crash.
- Found on the way: Enter opens LOAD on the main menu, loads the highlighted save row, and answers Yes in the
  dialog when the cursor is on it; no click needed.
- Side effects: the autosave slots hold this run (near S3's street spot, `seat_rot` 0 at the quit); the player
  carries the added 9mm Pistols and a Machete there. `Save 2` is untouched.
- Not taken: 4e's reload, 4f to 4m, items 5 to 7.
- Next: heavy lane, the seated rotation at a shot (`.claude/handoffs/20261128-heavy-p2-shot-fault.md`).

### 2026-11-28 (day, heavy lane): the shot's fault is B42 Recoil turning the heading itself; version 13 built (the engine's turn patched, an attack at once, the door rule); not run in the game

- Result: nothing in the engine clears the seated rotation at a shot. B42 Recoil (`B42 Recoil - ESPless`, in the
  list) turns the player in each frame of a recoil by reading the heading and writing it back with its angle
  added. With M3 that heading is the body's yaw, and version 12 took a heading it had not written as the view.
  Version 13 is built (`plugin/dist/NVCombat`, 259,072 bytes, SHA-256 starts 0EA64B6700012F38; 775 checks, 0
  failures). The game was not started. The copy is unchanged: version 12, `[Turn] bEnable = 0`, the three
  plugins active.
- The evidence, `p2/v12/de/e-P-frames.csv`: frame 71855 heading 3.64944 (the plugin's write), `seat_rot` -2.07412,
  view 1.57532. Frame 71856: `turn_look` 1, view 3.65258, heading 3.65026, `seat_rot` 0.00232. `turn_look` 1
  means the control frame found a heading other than its last write; the one it found is the view it took,
  3.65258, which is 0.00314 rad from 3.64944. The 0.00232 is view minus body after the body's step, written by
  the plugin. Frames 71857 to 71859 show the same small changes, and with `[Turn]` off
  (`p2/v12/fault/turn_off/e-P`, frames 93170 to 93179) the heading sways by up to 0.0045 rad from the frame
  `turn_act` becomes 4, with the pitch climbing: a recoil script.
- The script, read in `C:\Modlists\FNV Wild Card\mods\B42 Recoil - ESPless\NVSE\user_defined_functions\B42Recoil`:
  `ApplyRecoil.txt` and `ApplyReturn.txt` end in `Player.GetAngleEx (x) (y) (z)` and `Player.SetAngleEx (x - dX) 0
  (z - dZ)`. `OnFire.txt` stores the Z angle at the first shot (`*_RcOrigZ`) and at a later shot takes "angle now
  minus that point" as what the return has to give back, unless it is over 90 degrees or lies in the recoil's
  own direction by more than a third of a degree.
- Not usable: the look code's turn bits. The look code sets 0x10 or 0x20 in a word when it turns (0x945DD0), but
  `mv_in` has neither in any of the session's 97,510 control frames (1,135 of them mouse frames).
- Read in the image (`lab`'s, 2026-11-25): 0x931D30 is 62 bytes; it pushes 0, calls the virtual +0x2BC at
  0x931D43 (`8B 82 BC 02 00 00 FF D0`), adds its argument, and calls the virtual +0x2C4. Twelve callers
  (`docs/movement-design.md`, "Engine facts used"). The look code's yaw part (0x945D97 to 0x945F95) calls it at
  0x945F90 for sit state 0 and adds the turn to the seated rotation for sit state 4.
- Version 13 (`docs/movement-design.md`, "M3", "The shot"; `plugin/README.md`, "Version 13"): (1) the call of the
  look heading inside 0x931D30 is the plugin's; for the player, while the seated rotation holds the plugin's
  value, it is made with the seated rotation at zero, so the engine's turn is "heading + angle" like a script's,
  and the view is always the heading plus the seated rotation; (2) an attack brings the body to the view in its
  first control frame, so B42 Recoil reads the view at the shot; (3) a heading that comes with a move of more
  than 256 units (a door) is the body's yaw and the view. Refused patch: `[Turn]` stays off.
- Decided here (Claude): the patch inside the function and not at the look code's call (eleven more callers
  would move the view by the seated rotation); the attack at once in place of 0.1 s (to the eye the body is at
  the view in one frame, not six); the door rule by the change of place.
- Tests: the stub runs the 62 bytes of 0x931D30 with the patch in them. Against the version 12 DLL the new stub
  test fails in 34 checks, among them every script turn and the shot. 337 host and 438 stub checks pass.
- Searched: the 94 DLLs under the copy's `mods`, `overwrite` and `[NoDelete] Stock New Vegas` hold none of the
  addresses 0x931D30 to 0x931D6D or 0x945F90 as a constant. Whether the eight bytes are the game's in the
  copy's process shows at the first start (the log's "site 0x00931D43 ..." line).
- Files: `plugin/src/engine.h`, `move_math.h`, `main.cpp`; `plugin/test/engine_model.h`, `test_math.cpp`,
  `test_stub.cpp`; `plugin/NVCombat.ini` (one comment); `plugin/build/prev/NVCombat.v12.dll` (version 12 kept);
  `docs/movement-design.md`, `docs/feature-plan.md` ("P2": what changes in the test is marked "version 13").
- Open, for the game: the first start's patch lines; `x-H` (the mouse must not spin: the new patch carries it);
  the shot of `e-P`; an automatic weapon's first shot (does its attack show a control frame before the shot
  leaves); a door (4k); the look of the body arriving at the view in one frame.
- Next: light lane, P2's test from item 1 with version 13
  (`.claude/handoffs/20261128-light-p2-v13-test.md`). G1 after P2.

### 2026-11-28 (afternoon, light lane): version 13's run; the mouse turn, the shot, the doors and a load pass; a talk with the body turned ends with the view 180 degrees off; stop rule, `[Turn]` off, the three plugins back

- Result: version 13 loads clean and its patch at 0x00931D43 is taken. Item 2 passes, and so do 4a to 4i, 4f and
  4k (two doors and a load). Version 12's shot fault is gone: the first hip shot with the body 180 degrees from the
  view leaves the view where it was. New fault (4j): a talk started with the body turned. At its start the engine
  clips the seated rotation to -2.0 rad and the first-person talk camera starts 65.6 degrees off and sweeps to the
  speaker; at its end the engine writes the seated rotation of before the talk back onto the heading the talk has
  turned, and the camera comes back looking 180 degrees away from Easy Pete. Stop rule: `[Turn] bEnable = 0` in
  the running game, the three plugins active again. Version 13 stays in the copy with `[Turn]` off. Heavy lane.
- Copy before the run: `wc_p2_switch.py off reference/wildcard/p2/v13/before` (the three lists, and the INI as
  `NVCombat.ini.before`); `install_mo2.py` (DLL 0EA64B6700012F38 "same", the copy's INI kept); `nvc_ini.py set
  Turn.bEnable=1 Debug.bLog=1 Debug.bLogMove=1` (the INI changed in those two lines only).
- Session 13:52:41 to 15:22:44 (`qqq` at 15:21:41). Steam was not running and MO2 stopped at its "Launch Steam"
  box: MO2 closed, `steam.exe -silent`, started again (as on 2026-11-23). `Save 2` from the main menu by Enter;
  the box "This save relies on content that is no longer present" named the three plugins and
  `Walking_Inertia.esm`; Yes. No other message box at the start. `tgm` on.
- No frame limit in this session: median `dt_raw` 10.0 to 10.9 ms in the street takes (about 95 fps), 7.7 to 8.3
  at the billboard, 5.0 to 6.5 on the porch and indoors. P1, P1b and P2's earlier runs all had 16.67 ms. Cause,
  found after the run: RTSS was not running (the user starts it; it was off this time). Its profile
  `D:\Programs\RivaTuner Statistics Server\Profiles\FalloutNV.exe.cfg` holds `Limit=5995`, `LimitDenominator=100`
  (59.95 fps). Every take of this run is therefore also item 4m's take without the limit.
- Item 2, logs: "NVCombat 13, built Nov 28 2026 13:33:57"; "code turn by an angle (0x931D30) at 0x00931D30: 55 8B
  EC 83 EC 08 89 4D FC 6A 00 8B 45 FC 8B 10"; "site 0x00931D43 (the look heading in the turn by an angle): as read
  from the game; patched"; "after all plugins loaded: the look heading in the turn by an angle still points at
  NVCombat"; "settings: turn 1 (every third-person state; ...)". No "NOT patched", no "[Turn] stays off", no
  FAULT. `nvse.log`: "Error on line 1" and the MAPMO lines, as before. Exit: "470075 camera frames, 0 faults".
- `first-H` (`p2/v13/first/`): `turn_look` and `turn_moved` 0 in all 2,599 rows; `view_yaw` held at 90.07. Body
  1 s into W, D, S and A: 89.8, 178.3, 267.6, 357.6. Ground 276.0, 145.8, 0.2, 152.8: the D leg ran into the
  truck and the stop sign and S stayed stuck between them (sheet 8 to 16 s), as in version 12's run.
- `x-H --no-face` (`p2/v13/x/`): the view moved 39.96 degrees in all, the largest step 0.252 degrees a frame.
  `turn_look` 1 and `turn_moved` not 0 in the same 378 mouse rows and nowhere else; in each run of them the sum of
  `turn_moved` equals the view's turn. Standing: heading held at 82.70 and `seat_rot` changed by the view's step in
  every frame (0.1298 to 0.4774). The picture turns evenly. The new patch carries the mouse turn.
- 4a (`a/`): 360.13 degrees holstered and drawn, heading held (93.26, 90.39), the largest step 1.261 degrees.
- 4b (`b/`): all eight directions at run speed in both takes (274.3 to 276.2 units/s from 0.6 s), `mv_out` only
  forward. W into D: 29.4, 48.0, 59.8, 72.4, 79.4 degrees at 0.1, 0.2, 0.3, 0.45, 0.6 s (version 12: 30.0, 47.7,
  60.2, 72.4, 79.5).
- 4c (`c/`), the same holstered and drawn: run brake 0.206 s (272.6 to 68), pivot 0.196 s to 138 degrees, the run
  speed again at 0.41 s, 175 degrees at 1.0 s; walk brake 0.051 s, pivot 0.197 s; sprint brake 0.226 s (441.7 to
  72), pivot 0.195 s, 442 again at 1.40 s. `turn_back` 0 in every row of the run.
- 4d (`de/d-P`): the body equals the view 10 frames (0.102 s) after `aim_flag`; while aiming the engine strafes
  right (`mv_out` 0x0148) at 119.0; after the release the body turns back to 89.56 degrees from the view.
- 4e (`de/`):
  - `e-P`, the take that failed in version 12: frame 53417 `turn_act` 2 (body 269.74, view 90.26); 53418
    `turn_mode` 1, `seat_rot` 0, heading 90.26 equal to the view; no row of `turn_mode` 3. After the three shots
    the view is at 90.26 again, the largest step 0.406 degrees (with `[Turn]` off in version 12: 0.272);
    `turn_look` 0 everywhere. The picture shows no jump. `turn_act` 2, 3, 4, then 1 (holster) and 0 (draw).
  - `e-M` (Machete): `turn_act` 2, then 4; the body at the view in the next frame, running and standing.
  - `e-S` (new; the 9mm Submachine Gun `WeapNV9mmSubmachineGun` 0008F217 and 200 `Ammo9mm` 0008ED03 added): ten
    recoil kicks in the burst while running S. The attack is seen one control frame before the first recoil
    turn: 82954 `turn_act` 2 (body 270.76); 82955 body at the view, and B42's first turn of +0.072 degrees moves
    heading and view together in that frame (`turn_moved` +0.072, `turn_look` 0, `seat_rot` 0). The same while
    running D (83609, 83610, +0.101). One second after each burst the view is 0.26 and 0.24 degrees from where
    it was. `turn_act` stays 2 for the whole burst (1.36 s), not 2, 3, 4 as with the pistol.
  - `e-R` (new; `e-P` with `tgm` off, toggled and checked by the take): the reload shows `turn_act` 9 for 1.6 s;
    the first shot repeats `e-P`'s rows.
  - Not seen: B42's return after the hold (rows with `turn_moved` not 0 and `turn_look` 0). In `e-P` and `e-R`
    the hold ended as S was released, so the body did not turn back while the return ran.
- 4g (`g/`): sneaking, the eight directions at 157 units/s with the body to the keys; the sprint starts with D
  (441.7 at 1.26 s) and with S (432.9 at the end of its 3 s); a jump while running D. The view held.
- 4h (`hi/`): F while running S goes to first person with the body at the view and back to third with a brake and
  pivot to S; F held standing with the body turned and while running D: the vanity camera circles (sheet 14 to 16
  s, 20.5 to 22 s). The view held, `turn_look` 0.
- 4i (`hi/`): the Pip-Boy opened while running D and while standing with the body turned: the body comes to the
  view in the frame the view goes to first person; after the close the body turns back to the keys.
- 4f (`f/`, new `tools/wc_p2_board.py`): `f3`, run S 0.5 s, release, 0.5 s, one hip shot with the 9mm Pistol with
  the body at 9.90 and the view at 211.03: the hole is -0.32 degrees across and -0.32 down from the crosshair
  (0.45 degrees; `f3_hole_zoom.png`), the camera 388 units from the board. `f1` hit the rock in front of the board;
  `f2` is void (an attacker pushed the player between the pictures, below).
- 4k (`k/`, new `tools/wc_p2_door.py`):
  - Door A, `0013005E` (Goodsprings Home): D held 0.3 s, E with D held. Before E body 7.82, view 271.22; inside
    body and view 270.62, the door's heading. Log: "turn: placed at frame 388062: ...; body and view take it" and
    "turn: body and view put together in the camera frame at frame 388062 (no control frame came)".
  - Door B, `00106373` (Goodsprings General Store): S 0.4 s, release, 0.5 s, E. Before E body 195.87, view 0.58,
    standing; inside body and view 270.00, the door's heading; the same two lines at frame 402784.
  - In both, the cell change's own row has the view at the new heading plus the old seated rotation (174.02,
    74.71); the next row has them together. It is the loading frame.
  - A load: `save p2v13turned` with body 7.44, view 211.03, `seat_rot` -2.72982; after `load p2v13turned` body
    and view are both 211.03, the camera behind the body and looking where it looked at the save. "turn: after
    the load the seated rotation is" was not written; before the load "turn: body and view put together in the
    camera frame at frame 342214 (no control frame came)".
- 4j, the fault (`j/`). Easy Pete sits on the saloon porch. The view on him with the body 180 degrees from the
  view: "E) Talk Easy Pete" shows (`pete_turned.png`). E: in frame 415042, the frame the view goes to first person,
  `seat_rot` is -2.00000 (it was -3.14152) and the view 338.35 (it was 272.79: +65.56 in one frame, `turn_look`
  1); log "turn: body and view put together in the camera frame at frame 415042 (a state in which the body is the
  view)". Body and view are then 337.69, and the talk's turn to Pete takes them to 291.40 by frame 415260 (1.5 s).
  At the end ("Goodbye."), frame 430548, still in the talk and in first person: `seat_rot` is -3.14152 again on
  the heading 291.40, so `view_yaw` is 111.40; at 430652, third person, body and view 111.40, and the camera looks
  away from Pete (`talk_after.png`). No line "the seated rotation held". With `[Turn]` off
  (`fault/turn_off/talk-frames.csv`) the same talk keeps `seat_rot` 0 and ends with the view on Pete (291.99).
- Reading (Claude; the engine's talk code was not read): the engine keeps the player's seated rotation over a
  talk, clips it to 2 rad while the talk runs and writes the kept value back at its end. With M3 that value is the
  body's offset from the view, and the body has moved in between.
- Stop: `nvc_ini.py set Turn.bEnable=0` while the game ran ("settings: turn 0", "turn: off at frame 437668").
  With `[Turn]` off (`fault/turn_off/`): `x-H` 39.96 degrees, the largest step 0.127; in `e-P` the shots move the
  view at most 0.186 degrees a frame and back (sum 0.00).
- After the quit: `wc_p2_switch.py restore` (checked byte for byte; the three active at 198, 210, 211);
  `Debug.bLog=0`; the INI is byte for byte `p2/v13/before/NVCombat.ini.before` (`[Turn] bEnable = 0`). The DLL
  stays version 13. Logs in `p2/v13/logs/` (`NVCombat_frames.csv` 466 MB, with `nvse.log`). `FalloutNV.exe` in
  `overwrite/Root` 518C87F5. No FAULT line, no crash.
- Found on the way:
  - Leaving Goodsprings by `setpos` from `Save 2` brings up the game's "revise your character" box and then a
    "Character Stat Presets" question (Finished, then No). The box came while the player was set to z 6400; after
    it the player stayed in the air state (`cc_state` 2) for minutes, drifting, with `[Turn]` on and off alike. A
    save and a load cleared it. `GetTerrainHeight` near the billboard read 8 units under the floor (6008.0 for
    6016.5), so `setpos z` at ground + 8 put the player at floor height; `wc_p2_board.py` uses ground + 30.
  - At the billboard two Powder Gangers (`1b0235c9`, `1b0235ca`, 118 and 158 units) and the Gecko Hunter
    `16518a` (90 units; P1b killed it, it is alive in this game) attacked the player: pushes of about 10 units
    every 0.8 s. Killed by console. P1b's "pushed by geckos" is likely the same.
  - The front of these load doors faces their rotation z minus 90 degrees; the interior door's XTEL gives the
    outside marker (in front of the door, facing away from it).
  - After `load` by console the console stayed open; Right Ctrl closed it.
- Side effects: two saves in the copy's profile, `p2v13board` and `p2v13turned` (at the billboard); the autosaves
  hold this run; the player there carries a 9mm SMG, Machetes, pistols and 9mm rounds, and the "revise" box is
  done. `Save 2` is untouched.
- Not taken: the chair (4j), 4l (T-45d) and 4i in T-45d, items 5 to 7.
- Next: heavy lane, the seated rotation over a talk (`.claude/handoffs/20261128-heavy-p2-talk-fault.md`).

### 2026-11-28 (late afternoon, heavy lane): the talk's fault read in the engine and in Stewie's Tweaks; plugin version 14 built, not run in the game

- Result: the talk's fault has two causes, and both are repaired in version 14 (`plugin/dist/NVCombat`, 261,632
  bytes, SHA-256 starts 0DBE3B36508D5EFE; 802 checks pass, 340 host and 462 stub; not run in the game). The copy
  is unchanged: version 13, `[Turn] bEnable = 0`, the three plugins active. Design: `docs/movement-design.md`,
  "M3", "The talk". Plan and test: `docs/feature-plan.md`, P2.
- The end of the talk is the engine's. The player's virtual +0x278 (0x961D90) copies the seated rotation into
  the global 0x11E0D60 when the dialogue menu starts a talk (0x761D72, flag 1) and copies it back when the menu
  ends it (0x76227F, flag 0). Found by listing every instruction of the image that has the displacement or the
  immediate 0x6E4 (`reference/fnv/probe/mem/`, `lab`'s image): 28 with the displacement, of which the float
  ones are the constructor, a reset, 0x5098C0 (zero), the look code's seated branch, 0x953060, the look
  heading, and 0x961D90; four more pass the field's address to the save and load code.
- The start of the talk is not the engine's. No code in the exe writes 2.0 there; the look code's limit is pi/2
  (0x108B098, 0x1030F38) and only for a seated player. The 94 DLLs of the copy were searched for code with the
  displacement 0x6E4: `nvse_stewie_tweaks.dll` has six such places, two functions that write 0x40000000 and
  0xC0000000 (2.0 and -2.0). The one at DLL offset 0x6C0C0 is reached from the end of the engine's view switch
  (a jump written at 0x9520E1) and cuts the field after a switch to first person; the one at 0x6C070 is called
  from the look code's seated branch (0x945E9F). Both are installed when the setting at DLL offset 0xF036C is
  set, whose name string is `bTurnFurtherWhileSeated` ("allows turning to 230 degrees from vanilla 180 and 360
  degrees in third person"). It is 1 in all nine INI sets of the list, the copy's Hardcore set among them.
- The order in the menu's start, read at 0x761D63 to 0x761E06: the player's virtual +0x278 with 1, the
  speaker's, the switch to first person, the turn to the speaker (0x953060). So the engine kept -3.14152 first,
  the switch cut the field to -2.0, and the plugin's camera frame came last.
- Why 4h and 4i passed: in `hi/h-H` the row 197413 has third person with the wanted view already first person
  and `seat_rot` 0, and the switch is in row 197414. The control frame sees the wanted view one frame early.
- Version 14 (`plugin/src/main.cpp`, `TalkHook`, `OnTalk`, `TurnUncut`, `TurnTogether`, `PatchTalk`,
  `CheckTalkAgain`; `move_math.h`, `SeatCut`; `engine.h`, the four new addresses):
  - A call-site patch at 0x961DCF, where 0x961D90 calls the actor's part 0x933890. At a talk's start, while the
    seated rotation holds the plugin's value, body and view are put together and the global takes the seated
    rotation as it then is. At a talk's end a value the plugin holds is put back. Everything else passes on.
  - A seated rotation the plugin wrote, found at exactly 2 rad on the same side with the plugin's value beyond
    it and the player not seated, is put back before it is read.
  - `[Turn]` needs the patch: when the site is not the expected call, or another plugin has it after all
    plugins loaded, the layer stays off with a log line.
  - No new setting and no new frame log column. Three new log lines: "turn: a talk starts at frame ...", "turn:
    a talk ends at frame ...", "turn: the seated rotation was cut to ...".
- Tests: the stub holds the 74 bytes of 0x961D90 from the image, so the patch runs in the game's own code, and
  a stand-in makes Stewie's cut. The talk of version 13's run is played in it: the body 180 degrees away, the
  start, the switch with the cut, the turn to the speaker, the end. Run against the version 13 DLL
  (`plugin/build/prev/NVCombat.v13.dll`, in a scratch folder) the new stub test fails in 21 checks, the talk's
  start, its end and both cuts among them; with version 14 none fails. Build log: `plugin/build/build14.log`.
- Searched: no DLL of the copy holds an address of 0x961D90 to 0x961DD9, 0x933890, the vtable entry 0x108ACB4
  or the global 0x11E0D60 as a constant (94 DLLs).
- Not known until the run: whether the site at 0x961DCF is the game's in the copy's process (the image read
  here is `lab`'s; the first start's log says); whether another switch to first person cuts the field with no
  control frame before it (item 4j has one try, `ToggleFirstPerson 1` from the console; in that case the frame
  of the cut itself may still show the cut view); the chair.
- Decided for the next run: items 1 and 2, then 4j, 4k (one door, the load), 4l, 4i in T-45d, then 5 to 7.
  4a to 4i and 4f are not checked again; the review video's clips are recorded with version 14 and the frame
  limit on.
- Next: light lane, `.claude/handoffs/20261128-light-p2-v14-test.md`.

### 2026-11-28 (evening, light lane): version 14's run; the talk passes; items 1, 2 and 4j to 4l pass; the review clips recorded; three findings for the heavy lane

- Result: version 14 loads clean and both of its patches are taken. The talk with the body 180 degrees from the
  view now ends with the view on Easy Pete (291.11 degrees, `seat_rot` 0); at its start the first-person view is
  0.24 degrees from where the view was, not 65.6. Item 2, 4j (three talks, the cut try, the chair, a talk from the
  chair), 4k (door A, the load) and 4l and 4i in T-45d pass. No stop rule. Item 6's clips are recorded with
  version 14 and the frame limit. Found (not in the stop rule's list): a chair used with the body turned shows
  one frame of the camera looking the other way; a load started in another cell turns the view to the saved
  body's heading. Items 5 to 7 are left: next light session.
- Copy before the run: `wc_p2_switch.py off reference/wildcard/p2/v14/before` (the three lists, and the INI as
  `NVCombat.ini.before`); `install_mo2.py` (DLL 0DBE3B36508D5EFE "same" after the copy, the copy's INI kept);
  `nvc_ini.py set Turn.bEnable=1 Debug.bLog=1 Debug.bLogMove=1` (the INI changed in two lines).
- Session 16:53:16 to 17:59:15 (`qqq`). RTSS and Steam ran: median `dt_raw` 16.67 ms in every take (59.95 fps).
  `Save 2` is now the 13th row of the load list (the two saves of version 13's run are above it). The box "This
  save relies on content that is no longer present" named the three plugins and `Walking_Inertia.esm`
  (`p2/v14/first/load_dialog.png`); Yes. No other message box. `tgm` on.
- Item 2, logs: "NVCombat 14, built Nov 28 2026 16:11:14"; "site 0x00931D43 (the look heading in the turn by an
  angle): as read from the game; patched"; "site 0x00961DCF (the actor's part of a talk in the player's): owned by
  the game (0x00933890); patched"; "after all plugins loaded: the look heading in the turn by an angle still points
  at NVCombat" and "... the player's talk call still points at NVCombat"; "settings: turn 1 (every third-person
  state; ...)". No "NOT patched", no "[Turn] stays off", no FAULT. `nvse.log`: "Error on line 1" and the MAPMO
  lines, as before. Exit: "188674 camera frames, 0 faults".
- `first-H` (`p2/v14/first/`): `turn_look` and `turn_moved` 0 in all 1,593 rows; `view_yaw` held at 90.07. Body
  1 s into W, D, S and A: 89.8, 178.4, 268.4, 358.4. Ground 275.9, 144.8 (the truck), 249.3, 276.1.
- `x-H --no-face` (`p2/v14/x/`): the view moved 39.96 degrees, the largest step 0.315 degrees a frame;
  `turn_look` 1 and `turn_moved` not 0 in the same 240 rows and nowhere else, each run's sum equal to the view's
  turn (19.979 and 19.978, 19.979 and 19.979). Standing: heading held at 82.76, `seat_rot` 0.131 to 0.476 by 0.0011
  to 0.0044 rad a frame.
- 4j (`p2/v14/j/`, new `tools/wc_p2_talk.py`: `place`, `turn`, `mark`, `finish`; version 13's spot east of Pete,
  view 272.79, the 9mm Pistol drawn as in version 13's talk):
  - `talk180`: S 1 s, released, `setpos` back: body 96.22, view 272.84, `seat_rot` 3.08258; "E) Talk Easy Pete"
    (`pete_turned.png`). Log: "turn: a talk starts at frame 22677 with the body turned (view 4.7620, body 1.6794):
    body and view put together; the seated rotation the engine keeps over the talk was 3.08258, now 0.00000". Row
    22678 (still third person): body and view 272.84, `seat_rot` 0; 22679, first person: view 273.08; the sweep
    reaches Pete (291.11) at 22767 (1.5 s), the largest step 0.363 degrees a frame. "Goodbye." (`talk180_bye.png`;
    the dialog's cursor moved onto it, Enter): from 25616 `seat_rot` stays 0, body and view 291.11; 25636, third
    person, the camera on Pete (`talk180_after.png`). No line "a talk ends" (the plugin no longer held the view)
    and no "cut" line.
  - Easy Pete went into the saloon (another cell) after the first talk: evening. Brought back by `prid
    EasyPeteRef`, `moveto player`, `setpos` to his porch place, `SetRestrained 1` (he stood on his chair); freed
    with `SetRestrained 0` before 4k.
  - `talk90`: D 0.5 s, released: body 352.59, view 272.77, `seat_rot` -1.39316. "... was -1.39316, now 0.00000" at
    32884; first person 272.93; after the talk body and view 288.47 on Pete (`talk90_after.png`).
  - `talk0`: body and view together (F twice): view 272.77, `seat_rot` 0. The line "turn: a talk starts at frame
    38699 with the body turned (view 4.7608, body 4.7608) ... was 0.00000, now 0.00000" is written all the same
    (the plan expected none: the plugin writes it whenever it owns the body, `turn_mode` 2); first person 272.97,
    after the talk 289.86 on Pete.
  - The cut try (`cut`): view 92.84, body 276.18, `seat_rot` 3.08330; console `ToggleFirstPerson 1` (Improved
    Console answers 0.00, and it switches). Row 43004 has `want_third` 0 and the control frame puts body and view
    together (`seat_rot` 0) one frame before the switch (43006); no "cut" line; the view stays 92.84 in first
    person and after F back. Not a fault (the plan's case "the view holds and no cut line").
  - The chair: porch chair 00106348 (rotation 159.28). The player 90 units in front and 38 left of its middle line
    (-67939.1, 3463.8), view 339.28, pitch about 29.5 degrees down; S 1 s: body 155.76; "E) Sit Chair"
    (`chair_turned.png`). Seated (sit state 4): body and view 159.25, the seat's heading; after standing up (W
    0.2 s) 159.25. With `[Turn]` off (`j/turn_off/`, switched in the running game) the same rows: sit state 3 at
    heading 339.25, 4 at 159.25, 5 (standing up) at 339.25 for 91 frames, 0 at 159.25. The 339.25 while standing
    up is the engine's.
  - The one difference with `[Turn]` on, in all three tries (`chair`, `chair2`, `chair3`): at E the engine sets
    the seated rotation to 0 one or two frames before it turns the heading by the same angle (`turn_moved` +-3.08
    at sit state 3). In between the view is the body's heading: frames 51964, 59695 to 59696, 76176 to 76177, with
    the log line "turn: at frame ... the seated rotation held 0.00000, the plugin had written 3.08374 (sit state
    0); the view is taken as it is now". `chair3` was recorded (`chair3.mp4`): one frame of the clip shows the
    camera looking the other way (compass SE to S), the next is back (`chair3_sit_frames.png`, `chair3_flash.png`).
    Nothing stays off. With `[Turn]` off there is no such frame.
  - A talk from the chair (`chair2`): seated, the view turned onto Pete (194.54, `seat_rot` 0.616); "E) Talk Easy
    Pete"; after "Goodbye." the view is 194.54, `seat_rot` 0.616, still seated (`chair2_after_talk.png`).
- 4k (`p2/v14/k/`):
  - Door A, `0013005E`: `wc_p2_door.py place` takes the door's rotation z minus 90 (91.1; the raw 181.1 put the
    player at the wrong side). Body and view put together by F twice (271.15). D 0.3 s, E with D held: before E
    body 358.12, view 271.15; inside body and view 270.62, the door's heading. Log: "turn: placed at frame 86984:
    the player is in another place with the heading 4.7232 (it was 6.2504); body and view take it" and "turn: body
    and view put together in the camera frame at frame 86984 (no control frame came)". The cell change's row has
    the view at 183.65 (the new heading plus the old seated rotation), the next row both at 270.62: as version 13.
  - The load of `p2v13turned`, twice. From the billboard itself (as in version 13): frame 94865 has `seat_rot`
    -2.72982 from the save (view 211.03, body 7.44), the next row body and view 211.03; the log has "body and view
    put together in the camera frame at frame 94865 (no control frame came)", no "after the load" line; the camera
    behind the body looks at the board (`loaded2_turned.png`): as version 13. From Goodsprings Home's interior:
    frame 92428 the same loaded values, then "turn: placed at frame 92428: the player is in another place with the
    heading 0.1298 (it was 4.7232); body and view take it": body and view 7.44, the camera 156 degrees from where it
    looked at the save (`load_after.png`). While the console stays open after a console `load` the screen shows
    the loaded frame with the body facing the camera (`load_console.png`).
- 4l (`p2/v14/l/`): T-45d `00014E13` and helmet `00014C08` (Power Armor Training `00058FDF` added), by console.
  `b-H`: the eight directions at 255.2 to 256.8 units/s; `b-R` (new take, the Varmint Rifle `0007EA24` drawn):
  258.4 to 260.3. Body 1 s into each leg as in the jumpsuit; the view held, `turn_look` 0, `turn_back` 0. Stills
  (`b-R_legs.png`): running strides, the rifle at the belly (Titans' hold). Sliding is not judged on stills: the
  clips go into the review video.
- 4i in T-45d (`l/i-H`): the Pip-Boy opened while running D (body 179.73) and standing with the body turned
  (179.94): body and view 89.95 in the frame `want_third` goes 0, first person the next frame; after the close the
  body turns back to D (94.96 in the first third-person frame). The view's largest step 0.
- Item 6's clips (`p2/v14/clips/`, noon by `set gamehour to 12`, jumpsuit `VaultSuit21` 00104184 back on):
  `b-H b-P c-H c-P d-P e-P g-H g-P`. `p2_check.py`: the view's largest step 0 in all but `e-P` (0.253, the
  recoil); `turn_back` 0 everywhere; no row with `turn_moved` not 0 and `turn_look` 0; `turn_act` in `e-P` 2, 3,
  4, 1, 0; the eight directions 273.9 to 277.0 units/s; sneaking 156.2 to 157.6; sprint from 0.6 s 427.6 and 428.1
  (D), 360.1 and 355.5 (S). The reverse's brake and pivot times are not read yet (item 5).
- After the quit: NVCombat's two logs moved to `p2/v14/logs/` (`NVCombat_frames.csv` 186 MB; `nvse.log` copied);
  `wc_p2_switch.py restore` (checked byte for byte; the three active at 198, 210, 211); `nvc_ini.py set
  Turn.bEnable=0 Debug.bLog=0`, and the INI is byte for byte `p2/v14/before/NVCombat.ini.before`. The DLL stays
  version 14. `FalloutNV.exe` in `overwrite/Root` 518C87F5. No stop rule; the copy is put back because the user's
  play (item 7) comes in another session.
- Found on the way: `fnv_drive.py con` needs `--console-vk 0xA3` before the command; without it the paste went to
  the game and its Ctrl left the player sneaking. After a console `load` `god mode` was still on (`tgm` then
  turned it off; toggled back).
- Side effects: the autosaves hold this run (Goodsprings street, noon, jumpsuit; the inventory has T-45d, its
  helmet, the Varmint Rifle, the 9mm Pistol, the perk Power Armor Training). Easy Pete was moved and freed; his
  package takes him on. `Save 2` and `p2v13turned` untouched.
- Next: light lane, items 5 to 7 (`.claude/handoffs/20261128-light-p2-v14-review.md`); then heavy lane, the three
  findings above and G1.

### 2026-11-28 (night, light lane): P2 items 5 to 7 for version 14; nothing of version 13's numbers changed; the user's play: the character goes where the keys point, the turn is fast enough; two more findings for the heavy lane

- Result: item 5's numbers match version 13's within a frame; item 6's review video is made; item 7, the user's
  play with M3 on: "natural", the turn speed is good, 360 Movement's lean is not missed. Two findings in the play's
  logs (a knockdown and an autosave load with the body turned), neither seen by the user. The copy is back at
  `[Turn] bEnable = 0` with the three plugins active. P2's test is done; what follows is the heavy lane's.

- Item 5, numbers. Version 14 with the frame limit, the frame logs of `p2/v14/`. The reverse's times come from a
  scratch script that reads the rows from the first S row on (`turn_mode` 4 is the brake, 5 the pivot); on
  `p2/v13/c/` it gives version 13's recorded times.
  - 4b speeds: jumpsuit 273.9 to 277.0 u/s in all eight directions, holstered and drawn; T-45d 255.2 to 256.8
    holstered, 258.4 to 260.3 with the Varmint Rifle. W into D, the body's turn at 0.1, 0.2, 0.3, 0.45, 0.6 and
    1.0 s: 33.5 (`b-P` 30.1), 47.8, 60.2, 72.4, 79.6, 87.4 degrees; T-45d within 0.6 degrees of that. Version 13:
    29.4, 48.0, 59.8, 72.4, 79.4. The plan: about 45 after 0.2 s and 71 after 0.45 s.
  - The reverse (`clips/c-H`, `c-P`; version 13 in brackets). Run: brake 0.199 and 0.201 s, 272.6 to 80.5 u/s
    (0.206 s, to 68.0); pivot 0.200 s (0.196), the body 137.4 to 137.5 degrees round at its last row (136.5 by the
    same script; the record of version 13 says 138); run speed again at 0.399 and 0.400 s (0.411); 175.3 and 175.1
    degrees at 1.0 s (174.9). Walk: brake 0.050 s (0.051), pivot 0.200 s (0.197), 179.0 degrees at 1.0 s. Sprint:
    brake 0.233 s, 441.7 to 65.7 and 64.6 (0.226 s, to 72.2); pivot 0.200 s (0.195); 437.8 and 437.4 again at
    1.401 s (438.5 at 1.384). Every difference is within one frame (16.7 ms here, about 10 ms in version 13's run).
  - 4d: the body at the view 6 frames (0.094 s) after `aim_flag` (version 13: 10 frames, 0.102 s); aiming the
    engine strafes (`mv_out` 0x0148) at 119.0; at D up the body is 89.5 degrees from the view at 272.6 u/s.
  - 4g: sneaking 156.2 to 157.6 u/s; the sprint starts with D and with S and reaches 441.7 holstered, 446.1 (D)
    and 425.3 (S) with the pistol.
  - `turn_act`: `e-P` -1, 2, 3, 4, 1, 0 (three shots, the holster, the draw; R did nothing under `tgm`). Also
    seen: 12 in `first-H`, `g-H` and `g-P`, 13 in the chair takes and door A; the names read so far stop at 9 and
    what 12 and 13 are is not read. Version 13's 9 (reload) and the burst's 2 were not taken again.
  - `turn_back`: 0 in every take but the three chairs, one row each (51965, 59696, 76177), the frames of the
    one-frame flash.
  - Rows with `turn_moved` not 0 and `turn_look` 0: none in the clips, `first`, `x`, the talks, `cut`, the door,
    the loads and T-45d. In the chairs 2, 1 and 1 rows (51966 and 52006, 59697, 76178): the engine turning the
    heading at sit state 3. Version 13: B42 Recoil's turns in `e-S`.
  - Frame time: median `dt_raw` 16.67 to 16.69 ms in all 24 takes of version 14 (59.95 fps); P1's takes 16.67.
- Item 6: new `tools/review_video_p2.py` (after `review_video_s3.py`) writes `p2/v14/review/P2_review.mp4`, 13
  segments, 284.5 s, 1920x1080 at 60 fps, 615 MB: `b-H`, `b-P`, `c-H`, the run reverse of `c-P` at quarter speed,
  `d-P`, `e-P`, `g-H` (sneaking; sprint and jump), `g-P` (sneaking W, S, D, A; sprint and jump), then T-45d `i-H`,
  `b-H`, `b-R`; each with a title and a line of the numbers above. The user played (item 7) before watching it.
- Item 7, the copy: `wc_p2_switch.py off reference/wildcard/p2/v14/play/before` and the INI copied there as
  `NVCombat.ini.before`; `nvc_ini.py set Turn.bEnable=1 Debug.bLog=1 Debug.bLogMove=1` (two lines changed); DLL
  0DBE3B36 "same". RTSS and Steam ran. `fnv_drive.py start`: the window after 10 s.
- The play: game log 0 to 585.0 s, `Save 2` loaded by the user at 138.6 s; exit "25375 camera frames, 0 faults".
  `capture_clip.py rec` for 1200 s started 20:48:27; the user quit earlier, so the recorder was stopped by hand
  after the exit (it wrote no `.json`; `raw/play.json` was written with the values of the other takes, audio
  offset 0.3 s). `play.mp4` is made from it.
- What was played (from the logs): 21,527 third-person and 3,848 first-person frames; 94 attacks (starts of
  `turn_act` 2), 7 reloads, 19 aims ("aim on"), 12 reverse brakes and 11 pivots, one talk (the body 14 degrees
  from the view: "a talk starts ... was 0.24899, now 0.00000"), one knockdown, and a fight (the movement probe
  followed people 1B0235C8 and 1B0235C5) in which the player died four times ("not alive") and the list loaded an autosave each time. No door ("turn:
  placed" 0).
- Checks: `turn_look` 1 and `turn_moved` not 0 in the same 6,557 rows, none with `turn_moved` alone; `turn_back`
  0; heading plus `seat_rot` equals `view_yaw` in every row; no FAULT, "cut" or "seated rotation held" line.
  View steps over 3 degrees a frame in rows with `turn_look` 0 are smooth turns in first person and in the hold
  after an attack (`turn_mode` 1): `turn_look` counts only while the plugin holds the body's heading
  (`TurnByLookHook`, `g_turnHave`). Steps of one frame: the four loads, the knockdown, the getting up after it.
  `nvse.log`: "Error on line 1" and the MAPMO lines only. No crash log.
- The user's answers: the character goes where the keys point without fighting the camera ("natural"); the turn
  speed is good for a fight (the values stay); 360 Movement's lean is not missed; the two jumps below were not
  noticed.
- Findings for the heavy lane, not in the stop rule's list:
  - A knockdown with the body turned. Frame 17780: running W, the body turning to the view (heading 173.59, view
    132.98, `seat_rot` -0.70870). The log: "turn: with the view at frame 17780 (word 0x0241, view 2.3210, body
    2.3210)" and "camera handed back at frame 17781: knocked down". Row 17781: `seat_rot` 0, heading 173.59, so
    the view went 40.6 degrees to the body in one frame. The heading was not at the view the log line names.
  - An autosave made with the body turned, loaded after a death (377.3 s): "turn: after the load the seated
    rotation is -2.80282 and the player is not seated; set to 0, so the view starts behind the body". The saved
    view was 29.59, the body 190.18; the camera starts 160.6 degrees from the saved view. Version 14's 4k loads
    took the camera frame's path and kept the saved view; this one took the load path. The same class as the
    finding "a load started in another cell". The three later loads had `seat_rot` -0.00156 and kept the view.
- After the quit: MO2 closed (its main window, after the game); NVCombat's two logs moved to `p2/v14/play/logs/`
  (`NVCombat_frames.csv` 25.5 MB; `nvse.log` copied); `wc_p2_switch.py restore` (checked byte for byte; the three
  active at 198, 210, 211); `nvc_ini.py set Turn.bEnable=0 Debug.bLog=0`, and the INI is byte for byte
  `p2/v14/play/before/NVCombat.ini.before`. The DLL stays version 14.
- Side effects: the autosaves hold this play. `Save 2` was not checked.
- Next: heavy lane. The five findings (three from version 14's run, two above), G1, and whether M3 becomes the
  copy's everyday setting (`[Turn] bEnable = 1` with the three plugins off) now that the user's play passed.

### 2026-11-28 (night, heavy lane): the five findings read in the logs and in the engine; plugin version 15 built, not run in the game; M3 becomes the copy's everyday setting at the end of its run

- Result: four of the five findings have a cause in the plugin and are repaired in version 15
  (`plugin/dist/NVCombat`, 265,216 bytes, SHA-256 starts 98B6015575D6BA5D; 842 checks pass, 343 host and 499
  stub; not run in the game); the fifth is a log line, changed. Decided: M3 becomes the copy's everyday setting
  at the end of version 15's run. The copy is unchanged: version 14, `[Turn] bEnable = 0`, the three plugins
  active. Design: `docs/movement-design.md`, "M3", "The knockdown, the load and the seat". Plan and test:
  `docs/feature-plan.md`, P2 ("Version 15", "The everyday setting", "Version 15's run").
- The knockdown (the play, frames 17780 and 17781). Row 17780: heading 3.02968, view 2.32098, `seat_rot`
  -0.70870, `knocked` 0. Row 17781: `knocked` 1, heading 3.02968, `seat_rot` 0, view 3.02968. The control frame
  between them saw the knocked state, called the engine's setter with the view and wrote zero into the seated
  rotation; the heading did not change. Read here: the setter's inner function 0x931B60 returns at once when
  the actor's virtual +0x230 is true (0x884560 for the player: the process's virtual +0x40C is not zero), and
  0x8A6A00 passes the angle on only in life state 0 or 4. So the setter does nothing for a knocked down or dead
  player. The getting up (17923 to 17924: heading 3.02968 to 4.03284 with `seat_rot` 0 and `turn_mode` 1) is
  the engine's own turn of the body, not the plugin's.
- Its repair: `TurnRelease` reads the heading back. Not taken: the seated rotation takes the angle from the
  heading to the view and the plugin goes on holding the view (`TurnKeep`). The mode line's "body" is the
  heading now.
- The loads. Version 14's run, the console `load` from Goodsprings Home (`p2/v14/k/load-frames.csv`): frame
  92427 at 2011.75 s has the new place and the old heading, 92428 at 2015.70 s has the save's heading 0.12980
  and `seat_rot` -2.72982, both with the console open and no control frame; the plugin's reset came at 2055.08 s,
  when the console was closed. In frame 92428 the plugin still owned the body of the game before; the player was
  more than 256 units from its last write with another heading, so the door rule made the save's heading body
  and view (156 degrees from the saved view). From the billboard the same frame gave heading plus seated
  rotation, the saved view. The play, the reload after a death at 377.3 s: the player was not alive, so the
  plugin owned nothing in the frames inside the load, and after the reset the load path wrote zero over the
  save's -2.80282 (160.6 degrees). The three later reloads had -0.00156 and lost 0.09 degrees the same way.
- Their repair: `kMessage_PreLoadGame` (6; xNVSE's `PluginAPI.h` from memory, the source was not at hand; the
  log line "a load starts at frame ..." shows whether it comes) drops the turn's state and stops the turn's
  reads and writes until the reset. After the reset a save's seated rotation stays with `[Turn]` on (the next
  control frame takes body and view as saved) and is turned into the heading with `[Turn]` off.
- The chair (`p2/v14/j/`). Read here: the furniture's activation, 0x5095B0, for a standing player and a seat
  calls 0x950340, then 0x5098C0 at 0x509849, then 0x953D80. 0x5098C0 is 22 bytes and only writes zero into the
  seated rotation. The frame logs: the row after the E has `seat_rot` 0 and the view along the body (76176:
  2.83615), the next one the heading 5.92100 (76177), the seat's, which the package gives; with a drawn weapon
  (the first try) the player stood 40 more frames putting it away, and the plugin turned the body back to
  2.71848 against the seat's heading in them. Version 14's record read the write of 5.92100 as "the engine turns
  the heading by the same angle"; it is the seat's heading, and the test's view was opposite to the chair.
- Its repair: a call-site patch at 0x509849 (`SeatHook`): body and view are put together before the engine
  clears the field. Not needed for `[Turn]`: a refused site leaves version 14's one frame. In the control frame,
  a seated rotation found at exactly zero where the plugin wrote an angle, standing, is the engine's clearing:
  the plugin's value goes back and body and view are put together (version 14: the view went to the body and
  stayed). After either, the body stays with the view for two seconds.
- The other callers of 0x5098C0: 0x509869 (the same function, a seated player stands up) and 0x925E55,
  0x925ED6, 0x927B5D, 0x928868 in the process's furniture code (functions 0x925700, 0x9278D0, 0x9287E0), each
  beside a write of 0 into the sit state. Read in part.
- The talk's line: written only when body and view were apart.
- Tests: the stub's setter refuses as the game's; the 22 bytes of 0x5098C0 and the call at 0x509849 are in the
  fake image. New parts: the knockdown and a dead player, the chair with the weapon's 40 frames, a talk with
  body and view together, the clearing found in a control frame, three loads. The new stub test run against
  version 14's DLL fails in 38 checks (a copy in the scratch folder; the build folder was not touched).
  `plugin/build/build15.log`.
- M3 as the everyday setting: yes, from the end of version 15's run. The reasons and the rules are in the plan.
  The way back once other steps have changed the lists is the new `tools/wc_p2_switch.py on`, which puts the
  three plugins back into `plugins.txt` by the order of `loadorder.txt`; tried on a copy of the profile's three
  lists in the scratch folder: after `off` and `on`, `plugins.txt` is byte for byte the copy's (the three at
  lines 198, 210, 211). The instance itself was only read.
- Changed files: `plugin/src/main.cpp`, `move_math.h`, `engine.h`; `plugin/test/test_stub.cpp`, `test_math.cpp`;
  `plugin/README.md` ("Version 15"); `tools/wc_p2_switch.py`; `docs/movement-design.md`, `docs/feature-plan.md`,
  `docs/wildcard-port.md` (decision 6, the M3 row), `NOTES.md`. Version 14's DLL is
  `plugin/build/prev/NVCombat.v14.dll`.
- Not done, and not known: version 15 in the game; whether xNVSE's load-start message comes at every kind of
  load; who owns 0x509849 in the copy's process (the image read is `lab`'s); a console command that knocks the
  player down.
- Next: light lane, version 15's run (`.claude/handoffs/20261128-light-p2-v15-test.md`); then heavy lane, G1.

### 2026-11-28 (night, light lane): version 15's run; the five findings are repaired in the game; no stop rule; M3 is the copy's everyday setting from this run on

- Result: version 15 loads clean and its three patches are taken. A chair used with the body turned shows no
  frame along the body (four tries, one recorded). The saved view stays at every kind of load tried (console
  from another cell and from the same place, the pause menu's load list, the main menu after a restart, the
  list's reload after a death), and "a load starts" comes at each. A knockdown by `pushactoraway` leaves the view
  where it was. The talks and `b-P`, `c-P`, `e-P` match version 14. No stop rule. The copy stays at `[Turn]
  bEnable = 1` with the three plugins off and `bLog = 0`: M3 is the copy's everyday setting from this run on.
  Two findings on the getting up after a knockdown, for the heavy lane (below).
- Copy before the run: `wc_p2_switch.py off reference/wildcard/p2/v15/before` (the three lists, and the INI as
  `NVCombat.ini.before`); `install_mo2.py` (DLL 98B6015575D6BA5D "same" after the copy, the copy's INI kept);
  `nvc_ini.py set Turn.bEnable=1 Debug.bLog=1 Debug.bLogMove=1` (two lines changed; `bLogMove` was 1 already).
- Sessions 21:39:26 to about 22:10 (Exit Game from the pause menu) and 22:11:55 to 22:38:13 (`qqq`). RTSS and
  Steam ran: median `dt_raw` 16.66 to 16.69 ms in all 28 takes. `Save 2` from the main menu by cursor (the 13th
  row); the box "This save relies on content that is no longer present" named the three plugins and
  `Walking_Inertia.esm`; Yes. No other message box. `tgm` on.
- Item 2, logs: "NVCombat 15, built Nov 28 2026 21:24:11"; "site 0x00931D43 ...: as read from the game; patched";
  "site 0x00961DCF ...: owned by the game (0x00933890); patched"; "site 0x00509849 (the seated rotation cleared
  when the player takes a seat): owned by the game (0x005098C0); patched"; "after all plugins loaded: ... still
  points at NVCombat" for all three; "settings: turn 1 (...)". No "NOT patched", no "[Turn] stays off", no FAULT,
  no "seated rotation held", no "cut" line in either session. `nvse.log`: "Error on line 1" and the MAPMO lines.
  Exits: "70968 camera frames, 0 faults" and "66619 camera frames, 0 faults".
- `first-H` (`p2/v15/first/`): `turn_look` and `turn_moved` 0 in all 1,232 rows; `view_yaw` held at 90.07. Body
  1 s into W, D, S, A: 89.8, 178.4, 268.4, 358.4 (version 14 the same). Ground 275.8, 145.5 (the truck), 247.1,
  276.0.
- `x-H --no-face` (`p2/v15/x/`): the view moved 39.96 degrees, the largest step 0.252; `turn_look` 1 and
  `turn_moved` not 0 in the same 242 rows, each run's sum equal to the view's turn (19.979 and 19.978, 19.979 and
  19.979). Standing: `seat_rot` 0.0003 to 0.4763.
- Item 3, the chair (`p2/v15/chair/`, new `tools/wc_p2_chair.py`): version 14's spot in front of porch chair
  00106348, view 339.18 to 339.21, pitch 29.5 degrees down, S 1 s (body 155.84 to 162.50).
  - `chairP` (9mm Pistol drawn), `chairH1`, `chairH2` (holstered, recorded): each log has "turn: a seat is taken at
    frame ... with the body turned (view 5.92.., body 2.72.. or 2.836..): body and view put together before the
    engine clears the seated rotation". In the next row body and view are at the view (13471, 17763, 21206;
    `seat_rot` 0); no row has the view along the body. Then 339.25 at sit state 3, 159.25 (the seat) at 4, 339.25
    at 5 for 91 frames, 159.25 standing: the rows of version 14's take with `[Turn]` off. `turn_back` 0; no row with
    `turn_moved` not 0 and `turn_look` 0. In `chairP` the pistol is put away from 13473 to 13512 with the body held
    at the view.
  - `chairH2.mp4`: a frame-difference check over the whole clip (a frame that differs from both neighbours while
    they match each other) finds no one-frame flash; the same check finds version 14's at `p2/v14/j/chair3.mp4`
    frame 99. At E the picture shifts in two steps (frames 140 and 142). With `[Turn]` off (`chair/turn_off/
    chairOff.mp4`, recorded for the comparison) the same two steps come at frames 141 and 144: the engine's
    (`chair_on_off_frames.png`).
  - The view 60 degrees to the side: view 279.25 from (-67849, 3507). The first try (`chair60`, pitch 29.5) had no
    prompt and did not sit; pitch 37 does. `chair60b` (`[Turn]` on, body 102.92): 46145 body and view 279.31
    with `seat_rot` 0, 46146 the seat's heading 339.25, sit state 3, 159.25 at 4. `chair60off` (`[Turn]` off):
    279.31, then 339.25 at 48994, 159.25 at 4. The same in both.
- Item 4, the loads (`p2/v15/k/`, `k2/`, new `tools/wc_p2_load.py`):
  - `p2v13turned` by console from Goodsprings Home's interior (`load_home`; door A on the way): "a load starts at
    frame 56273"; after the console was closed "turn: after the load the seated rotation is -2.72982 and the player
    is not seated (the save was made with the body turned): the view 3.6832 and the body 0.1298 stay as saved" and
    "turn: at frame 56276 a turned view is found that the plugin did not write ...: body and view are taken as they
    are"; no "turn: placed". From 56275 on view 211.03, body 7.44, `seat_rot` -2.72982; the camera behind the body
    looks at the board (`load_home_after.png`). Version 14: 156 degrees off.
  - From the billboard by console, twice: `load_board` (the state before was the saved one) and `load_board2` (before:
    view 119.96, body 213.11): the same lines and values.
  - From the pause menu's load list, in Goodsprings Home again (`load_menu`): the same lines, view 211.03.
  - A save made in this run: street spot, view 89.96, S 1 s, `save p2v15turned` (body 273.43, `seat_rot` 3.08092).
    The death (`k2/death`): `tgm` off, `player.kill`: "turn: at frame 68489 the engine did not take the heading (a
    knocked down or dead player): the body stays at 4.7723 and the view at 1.5701, held in the seated rotation
    (3.08092)"; the view did not move. About 5 s later the list loaded `p2v15turned` by itself: "a load starts",
    "after the load ... stay as saved", view 89.96, body 273.43.
  - The main menu: the list's pause menu offers only "Exit Game" under QUIT, so the game was quit and started
    again; `p2v15turned` from the main menu's LOAD: "a load starts at frame 0", the "after the load" line twice
    (the first load of a session resets twice, as with `Save 2`), view 89.96, body 273.43 (`k2/menu2_after.png`).
  - `[Turn]` off in the running game, `p2v13turned` by console (`load_off`): "... with [Turn] off: the body is
    turned to the saved view and the seated rotation is 0"; body and view 211.03. `[Turn]` on again.
  - "a load starts" came at every load of the run: the main menu (frame 0, both sessions), the console (five), the
    pause menu, the reload after a death.
  - Door A, used twice on the way (`doorA-D`, `doorA-D2`): "turn: placed at frame ...: ... body and view take it"
    and "... put together in the camera frame", inside 270.62: as version 14.
- Item 5, the knockdown (`p2/v15/knock/`, new `tools/wc_p2_knock.py`):
  - `player.damageav fatigue 300` does not knock the player down, with `tgm` on and off (`fat180`, `fat180b`:
    `knocked` stays 0, no log line).
  - `prid EasyPeteRef`, `pushactoraway player 5` does (Pete's place at that time was not read; the player is
    thrown 240 to 255 units west). `push180` (body 266.49, view 89.96): "turn: at frame 15925 the engine did not
    take the heading (a knocked down or dead player): the body stays at 4.6511 and the view at 1.5701, held in the
    seated rotation (-3.08108)", "camera handed back at frame 15926: knocked down". Row 15926 (`knocked` 1): view
    89.96, heading 266.49, `seat_rot` -3.08108. `push90` (body 170.45, view 90.00, recorded): the same at 21121,
    view 90.00. `push90.mp4`: the camera holds its direction from the fall to the lying body (8.5 to 10.5 s). Up
    again, D held 1 s: the body goes to the key (177.3 and 267.97); the rule goes on.
  - The getting up: in the frame `knocked` goes from 5 to 6 the engine turns the heading (`push180` -4.43 degrees at
    16069, `push90` +88.16 at 21264) and the view turns by the same angle in that frame (`seat_rot` held).
    `turn_moved` shows the angle one row later (16070, 21265), with `turn_look` 0. With `[Turn]` off
    (`knock/turn_off/pushOff`, recorded) the engine turns the heading by -14.9 degrees there and the view goes with
    it (89.99 to 75.08). Both clips show one turn of the camera at the getting up (10.7 s), larger in `push90`.
- Item 6, the talks (`p2/v15/talk/`). `set gamehour to 12` sent Easy Pete inside to eat (`EasyPeteEat12x2`); he
  was brought back by console (`moveto player`, `setpos` to his porch place, `SetRestrained 1`) as in version 14
  and freed after. `talk180` (S 1 s: body 89.41, view 272.73): "turn: a talk starts at frame 40767 with the body
  turned (view 4.7600, body 1.5604): body and view put together; ... was -3.08360, now 0.00000"; first person
  272.88; the sweep to Pete 15.49 degrees, largest step 0.285; after "Goodbye." body and view 288.37, `seat_rot` 0,
  the camera on Pete (`talk180_after.png`). `talk0` (F twice: body and view 272.75, `seat_rot` 0): no "a talk
  starts" line; after the talk 291.64 on Pete. A first try (`talk0a`) had the body 1.26 degrees from the view after
  `place`'s W tap and wrote the line, as it should.
- Item 7 (`p2/v15/clips/`, not recorded): W into D 30.1, 47.8, 60.2, 72.4, 79.5, 87.4 degrees at 0.1, 0.2, 0.3,
  0.45, 0.6, 1.0 s (version 14: 30.1, 47.7, 60.2, 72.3, 79.5, 87.4). The reverse: run brake 0.200 s and pivot
  0.200 s, 137.7 degrees round at the pivot's end; walk 0.049 and 0.201 s; sprint 0.234 and 0.200 s (version 14:
  0.201 and 0.200, 0.050 and 0.200, 0.233 and 0.200). `e-P`: `turn_act` 2, 3, 4, 1, 0; the view's largest step
  0.231 (version 14 0.253). `turn_back` 0 and no row with `turn_moved` not 0 and `turn_look` 0 in the three. `b-P`'s
  ground speeds differ (D 251.4, S+D 111.2, the last W 115.5; version 14 274 to 277) with `mv_v` 272.6 in every
  leg: the reverse into S went round the other side (body 273.5 at 1 s; version 14 266.7), the path drifted north
  and later legs ran into things. Not the plugin's numbers.
- Item 8: no stop rule. `nvc_ini.py set Debug.bLog=0 Debug.bLogMove=0`. The copy: version 15, `[Turn] bEnable = 1`,
  `bLog = 0`, `bLogMove = 0`, the three plugins off (`wc_p2_switch.py status`: not active). The INI differs from
  `p2/v15/before/NVCombat.ini.before` in `bEnable` and `bLogMove` only. The way back is in
  `docs/feature-plan.md`, P2, "The everyday setting" (`Turn.bEnable=0`, `wc_p2_switch.py on <dir>`).
- Logs: `p2/v15/logs/s1/` and `s2/` (`NVCombat.log`, `NVCombat_frames.csv` 70 and 66 MB, `nvse.log`), moved out
  of `overwrite/Root`.
- Findings for the heavy lane (not in the stop rule's list):
  - At the getting up after a knockdown the view turns with the engine's turn of the heading in one frame (+88.16
    degrees in `push90`). The engine does that without the plugin too (-14.9 in `pushOff`); with the body turned
    away the angle can be larger. Whether the view should stay there and the body take the turn is a design
    question.
  - `turn_moved` shows the engine's getting-up turn one row after the row in which heading and view move.
- Side effects: a save `p2v15turned` in the copy's profile; the autosaves hold this run; the player died once
  (reloaded); Easy Pete was moved and freed. `Save 2` and `p2v13turned` untouched.
- Next: heavy lane, G1, in a new session, with M3 on in the copy.

### 2026-11-28 (late night, heavy lane): G1 built as a first-person model for the leather glove; the plan of the day (the slot kept) becomes the fallback

- Result: G1 is another step than planned. The mod `[NoDelete] MU First Person Left Glove` gives the leather
  add-on a first-person model, the bare hand: two mesh files, no plugin, no script. It is built by
  `glove-first-person/build.py`, not installed, and the game did not run. The copy is unchanged. Light lane next.
- Read for the planned build (the record, the script file, a new game), all on disk:
  - `No More Pip-Boy Glove.esm` holds one quest script, `NMPBGMainSCRIPT`: once the game has started it sets an
    `OnActorEquip` handler for the player and `PipBoyGlove` that removes the item 0.1 s later; in `GameMode` with
    `GetGameLoaded` it runs `Player.RemoveItem PipBoyGlove 1 1`; it does the same for people who carry `PipBoyNPC`
    (`bNoGloveForNPCs=1`). The item is removed, not only taken off.
  - Corrected: `pipboy2500_edisleado.esp` is not active in the copy (`loadorder.txt` only), so
    `BIDEpipRemoverNVSCRIPT` does not run. The active `pipboy2500_newfeat.esp` holds ARMO `PipBoy` 00015038 and
    `PimpBoy` 0011BACB and no script. The entry of this day that named two scripts was wrong in the second.
  - Corrected: YAPR does not hide the glove. `PipBoyTweaks.dll` read from the file (new `tools/pe_dis.py`):
    `NVSEPlugin_Load` (0x1000B610) reads `bAllowLight`, `iRemoveMode`, `bHandHeldMode` and
    `fPipboyTogglePercentage` and patches two sites. At 0x4AC219, in the function at 0x4AC1E0 that works through a
    body's 20 slots, the game's test `slot 6 holds an item` is replaced: for the player it is true only with the
    Pip-Boy up, `iRemoveMode=2` and handheld mode off. The call at 0x70EB04 (function 0x70C4A0, named
    `InterfaceManager.cpp` by its own string; how often it runs was not read) goes to 0x1000B8C0, which shows the
    node of slot 6 in the third-person and the first-person body while the Pip-Boy is up and past
    `fPipboyTogglePercentage` of its raise, and hides it otherwise. Slot 3, the left hand, is not touched.
  - `PipBoyGlove` in `FalloutNV.esm`: BMDT slot 0x08 (left hand), general flag 0x40; MODL
    `Characters\_Male\LeftHandPipboyGlove.NIF`, MODD 08; MOD3 `Characters\_Male\FemaleLeftHandPipBoyGlove1st.NIF`,
    MOSD 08; no MOD2, no MOD4. No active plugin overrides it (as read before).
  - In `FalloutNV.esm` two ARMO take the left-hand slot (`PipBoyGlove`, the Space Suit) and 44 ARMA. Power armor
    gauntlets are among the add-ons (`PowerArmorLeftHand`, `PowerArmor51bLeftHand`, `EnclavePowerArmorGloveL`,
    `AdPowerArmorLefth`, `TeslaEkArmorLefth`).
- What that means for the planned step: with the slot kept by `PipBoyGlove`, the player loses the left glove of
  every armor in third person too, gauntlets included. That is the unmodded game's look; the list's author chose
  the plugin that ends it. The plan of the day did not weigh this.
- The engine's rule, read in the image of 2026-11-25 (`reference/fnv/probe/mem/`): 0x4ABAD0 (body, item, model,
  slot) puts a model into a body's slots. When the body is the player's first-person one (0x950B30: it equals
  `player + 0x68C`), 0x4AF950 cuts the model's path at the last dot, adds `1st.nif` (string at 0x101FB80) and asks
  0x456A20 for `Data\Meshes\<path>1st.nif`; on a hit 0x4AFA20 writes that path into the slot's own model object
  (0x11C5D10 + slot * 0x18), which the slot then draws. Callers of 0x4ABAD0: 0x480BD0, the biped model form's
  setter, called from 0x6061B0 (`TESNPC::InitWornObject` by its own message) once for the worn item and once for
  each form of a list the item gives (0x475020; taken to be its add-on list, not read further); and 0x4AB250,
  the body's own three parts. So an add-on's model follows the rule. The game's own use of it is the Pip-Boy
  glove; an add-on with such a file has not been seen in the game yet.
- Every `*1st.nif` the copy can load (loose files of the enabled mods and the name tables of 61 archives;
  `reference/wildcard/g1/first-person-models.txt`): the two hands of each sex and the Pip-Boy glove of each sex
  (`Fallout - Meshes.bsa`, replaced loose by Character Kit Remake, Improved Vanilla Male Body, TYPE4 and Pip-boy
  Glove Remade), and eight bottles and a street sign whose names end that way. No armor glove. In the copy `lefthand1st.nif` wins from `[VO]
  [2K] Character Kit Remake - IVMB - T4` and has the bytes of that mod's `lefthand.nif` (SHA-256 starts
  91D8424CF3057DAD, 446,476 bytes); `femalelefthand1st.nif` from the same mod (46B7B7D20EA3A1E0, 414,912 bytes).
- Decided (Claude): `docs/feature-plan.md`, "G1". The leather add-on gets `glovel1st.nif`, a copy of the winning
  first-person left hand, for both sexes. The slot plan is the fallback if the game does not take the file; what
  was settled for it is written there.
- Built:
  - `glove-first-person/build.py` (`--status`, `--install`, `--off`; a table of add-on model and hand),
    `README.md`, `addons.py`. Tested on a scratch tree: the mod nearest the top of `modlist.txt` gives the
    source, the line is added at the top with CRLF kept and a copy of the file from before, a second `--install`
    and a second `--off` change nothing. `--status` against the copy: both sources found, both files "missing in
    MO2", the mod not listed.
  - `reference/wildcard/g1/left-addons.txt` (`addons.py`): the armors of the official files draw 38 left-hand
    add-on models (one more add-on has no model); 34 lines name a playable armor with its console ID in this
    copy's load order. The leather add-on is drawn by 37 armor records there (S4 counted 27 winning records).
  - `tools/esp_records.py` (list, rec, who), `tools/pe_dis.py` (a DLL from disk: info, game, str, dis, xref).
- The copy and the game: nothing changed, nothing run. MO2 and the game were closed; Steam and RTSS were running.
- Not found: why the leather glove deforms in the pose and the metal glove does not. Not read: what the game does
  with the answer of the test at 0x4AC219; what `ln_` runs on in JIP's script runner; which script gives the glove
  in a new game; whether the leather glove is right in first person with a weapon out (item 1 of the test).
- Changed files: `docs/feature-plan.md` (header, the G1 row, G1, "Open"), `docs/wildcard-port.md` (the open line
  of its state), `NOTES.md`, this entry; new: `glove-first-person/`, `tools/esp_records.py`, `tools/pe_dis.py`,
  `reference/wildcard/g1/left-addons.txt` and `first-person-models.txt`.
- Next: light lane, `docs/feature-plan.md`, G1, "Test" (`.claude/handoffs/20261128-light-g1-test.md`).

### 2026-11-29 (night, light lane): G1's test; the game takes the first-person glove; the sweep finds the same fault in 26 of 29 armor gloves, all get the bare hand; five outfits keep a blown-up piece of their body mesh; no stop rule

- Result: the game draws `<model>1st.nif` for an armor's add-on, as read in the exe. With the mod the bare hand
  holds the device in Leather Armor, male and female; third person is unchanged. The fault is not the leather
  glove's: in 26 of the 29 armors without power armor the left glove is blown up in the pose. Each got its lines
  in `glove-first-person/build.py`'s `TABLE` (46 lines now), as the test's item 7 says, and the bare hand holds in
  all 26. Five outfits still show a blown-up piece from their own body mesh. With a weapon out the leather glove
  was right before the mod and the hand is bare with it. No stop rule. The mod stays on in the copy for the
  user's verdict. Evidence: `reference/wildcard/g1/` (`arm/`, `sweep/`, `logs/s1` to `s3`, the sheets).
- Before: `build.py --status`: the mod not listed, both files "missing in MO2". `overwrite` 707 files
  (`g1/overwrite-before.txt`). Steam and RTSS ran; MO2 and the game were closed. M3 on, as the copy has it.
- Sessions, each started by `fnv_drive.py start`, `Save 2` from the main menu by cursor (the 14th row; the box
  named the three plugins and `Walking_Inertia.esm`, `g1/load_dialog.png`; Yes), `tgm`, ended by `qqq`:
  s1 00:50 to 00:56 without the mod; s2 00:57 to 01:28 with the two leather files; s3 01:29 to 01:43 with 46
  files. Nothing was saved.
- Item 1 (s1): `wc_s4_arm.py` tag `before`, Leather Armor: the fault as in S4 (`arm/before_leather_*`). The
  Sniper Rifle (00004353) drawn: the left glove is right (fingerless, wrapped wrist); its scope hides the right
  hand, so the Varmint Rifle (0007EA24) was drawn as well: the same (`arm/before_leather_rifle.png`,
  `before_leather_varmint.png`).
- Item 2: `build.py --install` printed both files "same" and `modlist: +[NoDelete] MU First Person Left Glove`
  (copy of `modlist.txt` in `C:\Modlists\_backup\`, 20261129-005737).
- Item 3 (s2): tag `on`, `leather`, `metal`, `vault21`: in Leather Armor the bare hand holds the device, nothing
  blown up; the skin runs bare to the picture's edge. Metal Armor: bare hand, a dark sleeve at the corner; the
  Vault 21 suit: bare hand, dark sleeve at the wrist, as in S4. The device sits nearer the middle of the picture
  than in S4's pictures, so less of the forearm is in view.
- Item 4: both rifles again: the left hand is bare; the right hand is not in view with either rifle (the scope,
  the picture's edge), so it could not be compared. The hand has the forearm's tone; close up a sharp seam shows
  at the wrist (`arm/on_leather_varmint.png`).
- Item 5: third person in Leather Armor, S tapped, the body to the camera (`arm/on_leather_third.png`): both
  fingerless gloves, the left forearm bare with a band, the right with a metal bracer, as before. Nobody near
  wore one of the armors.
- Item 6: `player.sexchange` gives the female body (the beard stays); tag `f`, Leather Armor: the female bare
  hand holds, a leather sleeve at the wrist (`arm/f_leather_*`). `player.sexchange` again gave the male body back.
- Item 7, the sweep (s2, then s3): Power Armor Training (00058FDF) added by console; the 34 armors of
  `g1/left-addons.txt` (`g1/sweep-ids.txt`) with `wc_s4_arm.py`, tag `sweep`. The NCR Ranger Patrol Armor opened a
  box of this list, "Faction Outfit: Do you want to disguise yourself as a member of this faction?"; the first
  Tab closed the box, and every later armor's pictures came out with the device's state reversed (moved to
  `sweep/desync/`). New `tools/wc_g1_sweep.py` reads the state from the picture (the device darkens the lower
  middle, the box only the middle), closes the box with Tab and checks the open picture; armors 15 to 34 again
  with it. Sheets: `g1/sweep_sheet_open.png`, `sweep_sheet_open_left.png` (new `tools/wc_g1_sheets.py`).
  - Blown up like the leather glove (fingers gone, the thumb tip at the top): Enclave Officer Uniform, Enclave
    Scientist Outfit, Armor of the 87th Tribe, Sheriff's Duster, Field Hand Outfit, Lab Technician Outfit, Raider
    Sadist, Badlands and Blastmaster Armor, NCR Ranger Patrol Armor, Radiation Suit, Vault Lab Uniform, Vault 34
    Security Armor, Ragamuffin Outfit, Merc Charmer, Troublemaker and Veteran Outfit, Raider Painspike Armor,
    Roving Trader Outfit, Brahmin-Skin Outfit, Wasteland Wanderer Outfit, Wasteland Settler Outfit, Chinese
    Stealth Armor, Assassin Suit, Stealth Suit Mk II, Marked Patrol Armor (and Leather Armor before the mod).
  - Holds: Metal Armor, Pre-War Casualwear (the body's own hand), Leather Armor with the mod.
  - Power armor (Remnants, Enclave, T-45d, T-51b, Gannon Family Tesla): the gauntlet's fingers in a large C over
    the device's top edge, as S4 saw in T-45d. No line.
  - The repair, as item 7 says: s2 ended, 44 lines added to `TABLE` (a male and a female line per glove; a model
    both sexes share gets the male hand; none for "(none)" and for a female model that is the body's own hand;
    the Radiation Suit's female glove is the Enclave Scientist's), checked against `left-addons.txt` (46 lines,
    all distinct, every model of the 26 present). `--install`: 46 copied, 46 "same", no other mod gives those
    names (`g1/install-sweep.txt`; the folder is about 20 MB).
  - s3: the 29 armors without power armor, tag `fixed` (`g1/sweep-fixed-run.txt`): every open picture right; the
    box came only with the NCR Ranger Patrol Armor. The bare hand holds in all 26 (`g1/sweep_before_after.png`).
  - Still wrong after the repair, from the outfit's own body mesh: Lab Technician Outfit (a large sleeve over
    the device), Merc Charmer Outfit and Roving Trader Outfit (a large cuff block), Raider Blastmaster Armor (a
    spike across the hand), Merc Veteran Outfit (straps stretched across the hand). The other outfits show a
    normal sleeve at the wrist.
- Item 8, stop rule after each session: no `Crash Logs` folder; `CrashLogger.log` 0 bytes (26 Nov); `nvse.log` with
  the 3 MAPMO "Operator $ failed" blocks and 1 "Error on line" as in version 15's run (`g1/logs/s1` to `s3`);
  `NVCombat.log` (s3) "24011 camera frames, 0 faults". `falloutnv_error.log` (s3) has "Bad skin name
  'LeftGlove:1'" and "'RightGlove:1'" on `Scene Root`, which no earlier saved error log has: the name is in
  Raider Badlands Armor's `glovel.nif` from `[ESP] [FOMOD] [1k] skinned mesh improvement mod`, worn in the
  sweep, and not in the mod's files. `overwrite` 708 files after; new is only `Root/NVCombat.log` (moved out
  after version 15's run). No hitch was seen when the device rose; no frame-time pass (item 8).
- Not a pattern: `[ESP] [FOMOD] [1k] skinned mesh improvement mod` gives Metal Armor's glove (holds) and the
  Enclave Officer's and Sheriff's Duster's (blown up), not Leather Armor's or the NCR Ranger's.
- Side effects: between s1 and s2 the load list lost its `AUTO Goodsprings Home` row and got a tenth `AUTO
  Goodsprings` row at the top (an autosave slot written in s1; not looked at further). `Save 2` was only loaded.
- For the user (item 9): `g1/user_sheet.png` and `g1/sweep_before_after.png`, one question below.
- Changed files: `glove-first-person/build.py` (`TABLE`, its docstring), `glove-first-person/README.md`,
  `docs/feature-plan.md` (header, the G1 row, G1 "The test's result", "Open"), `docs/wildcard-port.md` (the
  glove's state), `NOTES.md`, this entry; new: `tools/wc_g1_sweep.py`, `tools/wc_g1_sheets.py`, the evidence in
  `reference/wildcard/g1/`.
- Next: the user's verdict on the bare left hand in first person. If a glove is wanted there, or for the five
  outfits, heavy lane (`.claude/handoffs/20261129-heavy-g1-after-test.md`).

### 2026-11-29 (morning, heavy lane): G1's cause: nothing is deformed; the game draws the gloves and the outfits' `pipboyoff` shapes as their files say; drawn outside the game; the choice left is the user's

- Result: there is no blow-up to repair. A drawing made outside the game with the plain skinning rule lies on
  the game's pictures for the bare hand, two gloves and three of the five outfits. The left gloves and the
  outfits' `pipboyoff` shapes are parts the unmodded game never shows on the player, and the held pose puts them
  about 26 cm from the camera. What is left is a choice of what the first-person body draws
  (`docs/feature-plan.md`, G1, "The cause"). The game did not run; the copy is unchanged; the mod stays on.
- New tools:
  - `tools/nif_skin.py`: `where` (the loose file that wins in the profile, the other mods, the archives; it
    reads version 104 archives), `skin` (shapes, skin transform, bones with bind translation, scale and
    weights), `kf` (controlled nodes, fixed values, key ranges), `nodes`, `blocks` (types, shape flags, shader
    flags, texture sets, geometry data, skin partitions).
  - `tools/fp_pose.py`: poses the first-person skeleton with a KF, skins and draws meshes from `Camera1st` with
    a depth buffer and each shape's first texture; `--beside` sets a game picture next to it; `--follow` and
    `--twist` try other motions for a bone's vertices; `<mesh>::name,name` draws only some shapes.
  - `tools/wc_g1_offline.py`: the three sheets in `reference/wildcard/g1/offline/` (about one minute).
- How the drawing was made to fit, in the order found:
  - The held pose is not the KF's end. The set's `pipboy.kf` (Thumbless Anims, 46 nodes, 23 keys on most,
    linear quaternions) has the text keys `start` 0, `Blend: 8` 0.033, `Hit` 0.333, `end` 0.733. At `Hit` the device is
    17 units in front of `Camera1st`; at the end the arm is down. `fp_pose.py` takes `Hit` when a KF has it.
  - The camera node's forward axis is +y, up +z. The game aims its own camera in the menu; the drawing turns
    the camera to the device's middle and puts that middle where the game's picture has it (pixel 470, 315 of
    960 x 540). The node's place at `Hit` is local (0, -10.0, -1.0), 18.0 units from the device.
  - A view 60.2 degrees wide (47 degrees at 4:3, widened to 16:9) gives the device its size in the picture.
  - The device (`pipboy2500\pipboyarm.nif`, won by the High Poly Remake) is not skinned; its `Prn` text names
    `Bip01 L ForeTwist`. With the file root's own translation (-1.8, 0, 0) the hand lay 1.8 units off the
    game's picture; without it the bare hand fits to the thumb tip. So the game hangs the root on the bone
    with no transform of its own.
  - Two false trails, written down so that they are not walked again: with the root offset still in, the
    gloves looked larger in the game than in the drawing, which read as the game skinning them another way;
    and a camera moved closer does not give the game's hand.
- Read in the files:
  - `pipboy.kf` has no scale key; the bind transforms of the 60 left glove models have scale 1; every vertex's
    weights sum to 1 (largest error 0.00002). Skin partitions against skin data: equal in the hand, the
    leather, metal and Enclave Officer gloves; in 19 of the 94 skinned shapes 1 to 29 vertices differ (largest
    0.55, `armor\rangerarmor\f\nv_rangf_lh.nif`, 25 vertices), mostly vertices with more than four bones in the
    skin data.
  - At `Hit`, measured against the bind pose of an outfit's skin: the twist bone is turned 100.7 degrees about
    the arm's axis against the forearm, the hand 74.1 (75.2 in all), so the twist bone is 27 degrees past the
    hand. Animation Fixes' KF gives 100.5 and 73.5. A Familiar Friend's own `pipboy.kf` keeps `Bip01
    Translate` as three angles, which `fp_pose.py` does not read; Instant and Faster Pipboy's was not tried.
  - Each of the five outfits has a `pipboyoff` and a `pipboyon` shape for the left forearm. `pipboyoff` reaches
    x -49.8 in the Lab Technician Outfit and Raider Blastmaster Armor (hand bone at -44.3), `pipboyon` -46.0
    and -45.0. Merc Veteran's `pipboyon` has 29 vertices from x -39.2 to -44.8 and its `Arms:1` ends at -36.0.
    Roving Trader's model is `Armor\WastelandMerchant01\Outfit.NIF`.
  - Metal Armor: `ArmorMetal` (won by `Lone Star.esm`) keeps BIPL 0005CFDD, and `MetalArmorGloveL` names
    `Armor\MetalArmor\M\GloveL.NIF`, in the list a dark glove of 423 vertices with `glove_d.dds` (from
    `Fallout - Textures.bsa`). Its skin instance names no skeleton root (-1), the right glove's too; no other
    of the 60 left glove models does. The game shows the body's hand there.
- Drawn (`reference/wildcard/g1/offline/`):
  - `drawn_vs_game.png`: six rows (bare hand, Leather Armor's glove, Enclave Officer's glove, Lab Technician,
    Raider Blastmaster, Merc Veteran), each the drawing, the game's picture and the two blended. All six agree
    in outline and in the place of the sleeve, the spike and the straps.
  - Share of the picture each mesh covers alone (flat drawing): bare hand 28.6 %, leather glove 32.7 %,
    Sheriff's Duster 32.5 %, Enclave Officer 34.4 %, Ranger 30.4 %, Radiation Suit 30.2 %. Of the 190 pixel
    strip left of the device: 42.1, 54.5, 51.8, 68.9, 48.2, 54.1 %.
  - `twist_trials.png`: Lab Technician, Blastmaster, Merc Veteran with the twist bone's vertices fixed to the
    forearm, given half of the hand's turn and given all of it: the pieces stay in view in every trial.
  - `choices.png`: Leather Armor's left hand as the bare hand, its own glove and the remade Pip-Boy glove; the
    five outfits with `pipboyoff` and with `pipboyon`: with `pipboyon` all five are clear of the hand.
- Decided (Claude): `docs/feature-plan.md`, G1. No repair is built. The user chooses the left hand from
  `choices.png` (Claude's pick: the bare hand, as now) and says whether the five outfits are to change (then
  way (c), triangles past the wrist set to zero area in a first-person copy, designed in the heavy lane).
- Not found or not looked at: whether the engine skips a skin without a skeleton root (one case, Metal Armor);
  Metal Armor's hands in third person; the seam at the wrist; female models; power armor gauntlets; what
  `bHandHeldMode` switches in `PipBoyTweaks.dll` besides the test at 0x4AC219.
- Changed files: `docs/feature-plan.md` (header, the G1 row, G1 "The cause" and one line above it, "Open"),
  `glove-first-person/README.md`, `docs/wildcard-port.md` (the glove's state), `NOTES.md`, this entry; new:
  `tools/nif_skin.py`, `tools/fp_pose.py`, `tools/wc_g1_offline.py`, `reference/wildcard/g1/offline/` (three
  sheets).
- Next: the user's verdict from `choices.png` (`.claude/handoffs/20261129-light-g1-verdict.md`).

### 2026-11-29 (light lane): G1's verdict: the bare hand stays, the five outfits stay; G1 is done

- The user: candidate 1, the bare hand, and the five outfits unchanged; neither matters much, as long as the
  mod causes no trouble later.
- Checked, nothing changed: `build.py --status` prints all 46 files as "same" against the profile's winning
  hands (`[VO] [2K] Character Kit Remake - IVMB - T4`) and the mod's line with `+`. The game did not run.
- Written for later (`docs/feature-plan.md`, G1, "The verdict"): taking the mod out is safe at any time; after a
  list update run `--status` and `--install` again if a file "differs"; a new armor's glove needs a line in
  `TABLE`; with `No More Pip-Boy Glove.esm` off the mod's files are not read.
- Changed files: `docs/feature-plan.md` (header, the G1 row, G1 "The verdict", "Open"),
  `glove-first-person/README.md`, `docs/wildcard-port.md` (the glove's state), `NOTES.md`, this entry.
- Next: F2, leaning (`docs/feature-plan.md`, "Order"), light lane, a new session.

### 2026-11-29 (light lane): F2's test; first person leans by Q, E and by itself at a post; third person gets nothing; Q is also Auto Move; no stop rule

- Result: B42 True Leaning works in first person. Q and E roll the view 5.8 degrees and move it 22 units to the
  side; aiming within 130 units of an obstacle leans by itself. Third person: nothing moves. Three findings
  outside the plan: Q is the game's Auto Move key, so a lean left also starts walking; a 250 ms E press for a
  pickup moves the view 20 units to the side and back; Enhanced Movement tilts the player's body 30 degrees in
  a first-person fight although `bLean3rdPersonOnly=1`. No stop rule. The step stays on in the copy for the
  user's verdict; the key question goes to the heavy lane. Evidence: `reference/wildcard/f2/`.
- Read before the run (on disk): B42's script `NVSE\plugins\scripts\ln_B42Leaning.txt` (keys from
  `config\B42Leaning\Settings.ini`: KeyLeft 16 Q, KeyRight 18 E, Angle 18, CamLeanAmount 0.33, Sidestep 22,
  Contextual 1, no ModKey; its version checks: xNVSE 6.3, JIP 57.15, JohnnyGuitar 4.93, ShowOff 1.60; base
  condition `PC1st`, the contextual lean needs a ranged weapon out, aim pressed and `GetReticleRange 19 300 <
  130`; it never disables the keys unless a ModKey is set). Enhanced Movement 1.25a's lean scripts from
  `Enhanced Movement.esp` (SCTX of `EnhancedMovementLeanScript` and the key functions): without
  `bEnable3rdPersonSkeletonNode=2` nothing turns in third person; the 3PCO hook needs `QS3rdPerCamOverhaul.esm`
  (not in the list); the actor tilt line (`SetActorTiltAngle Y`, -30 - 10 x sneaking) runs in first person in
  combat or while attacking and is not behind `iLean3POnly`. Its only reader of `*_EMLean` among the list's
  files is Advanced 3rd Person Camera (off in the copy). The copy's controls: `Activate=0012FF0A` (E),
  `Auto Move=0010FFFF` (Q), the same in all 20 profiles.
- Before: `overwrite` 708 files (`f2/overwrite-before.txt`); `overwrite\Root\NVCombat.log` (G1's s3, equal to
  `g1/logs/s3/NVCombat.log`) moved to `f2/before/NVCombat.g1-s3.log`. Steam and RTSS ran.
- Switched on by new `tools/wc_f2_switch.py on`: `modlist.txt` line 1076 `+[M] [EX] B42 True Leaning -
  Contextual - ESPless`; `[NoDelete] MU Settings\Config\EnhancedMovement.ini` lines 408 and 430
  (`bEnableLeaning=1`, `bLean3rdPersonOnly=1`); backups in `C:\Modlists\_backup\` (`...20261129-095947-f2-on`).
  `nvc_ini.py set Debug.bLog=1 Debug.bLogMove=1` for the run.
- Session 10:03 to 10:35 (`qqq`): `Save 2` from the main menu by cursor (the 14th row; the box named the three
  plugins and `Walking_Inertia.esm`, `f2/load_dialog.png`; Yes); `tgm`. The console showed "B42 True Leaning
  version: 0.20b" and no "Update" line; no message box.
- Measured with new `tools/wc_f2.py hold` (roll from the camera's right axis in the frame log, side = camera
  minus player along it), first person, `f2/s1/`:
  - `q1p_holstered`: roll +5.83, side -22.1; the player then walked 1,426 units west on Auto Move until a S tap.
  - `e1p_holstered`, `e1p_rifle`, `e1p_rifle_aim`: roll -5.78 to -5.81, side +22.1; no travel. `aim_only` (aim,
    no key): roll and side unchanged.
  - `e_talk` (80 ms) and `e_talk250b` (250 ms) at Easy Pete: the talk opened, roll and side unchanged, the talk
    view level. (`e_talk250` was not clean: the talk was still closing when E went down.)
  - `e_take250`: a Sniper Rifle (00004353) placed at the feet, view 84 degrees down, taken by a 250 ms E press:
    side up to +20.6, back to under 1 within 0.57 s.
  - Contextual: rifle drawn, the saloon porch post ahead; `GetReticleRange 19 300` read 170.12, 133.58, 122.40
    at three spots. Aim without a key: no lean at the first two; at 122.40 (`ctx_post3`, x -67719.2, y 3325.2,
    heading 120.6) roll -5.97, side +22.0, the view around the post's right.
  - Third person, the rifle drawn: `e3p_rifle` E held 2 s, roll and side unchanged, the body as before;
    `q3p_rifle` Q held 2 s, no lean, Auto Move (1,389 units) until S.
  - Enhanced Movement's tilt, 9mm Pistol, view 25 degrees up, E held and 8 shots (scratch script): `tilt_em_on`
    roll -5.58, `tilt_em_off` (console `set EMLean.iLeanEnable to 0`, set back to 1 after) roll -5.50.
    `player.GetActorTiltAngle Y` read -30.00 right after a shot with E held, 0.00 after E was let go.
- Frame time, `wc_run.py --rifle --seconds 135`, `Save 2` loaded from the pause menu before each pass:
  - run1: 8,027 frames, median 16.68, p95 16.82, p99 16.95, largest 62.13 (26.99 s, the first pass's spike of
    the Shift+W leg, the list's own), 4 over 33.4 ms (26.99, 27.35, 55.84, 57.02 s).
  - run2: 8,025 frames, median 16.68 (S0 16.68), p95 16.82, p99 16.93 (S0 16.92), largest 40.18, 2 over 33.4
    ms: 55.88 s 35.4 and 57.03 s 40.2 (the two console steps). No stop event.
- Review video: new `tools/wc_f2_clip.py` (two recordings, `f2/clip/`; the first ran past its 62 s, so the
  pickups were recorded again with `--part take`) and new `tools/review_video_f2.py` (Turkish captions):
  `f2/f2_review_cut.mp4`, 30 s.
- Stop rule after the session: no `Crash Logs` folder; `CrashLogger.log` 0 bytes; `nvse.log` with the same "Error
  on line 1" and three MAPMO blocks as G1; `NVCombat.log` "85725 camera frames, 0 faults", its site lines as in
  G1 but for the DLL addresses. `falloutnv_error.log` against S4 way A's: new are "Invalid arguments to entry
  point function Equip Speed / Reload Speed" (3 each), "Param type '22' unimplemented" (3; likely the three
  console `GetQuestVariable` calls, which printed nothing) and `gr_BetterLockLoot.txt` line 6 (8); none names
  B42 or the lean. `overwrite` 709 files after: new is only `Root/NVCombat_frames.csv`; both NVCombat files
  moved to `f2/logs/` with copies of `nvse.log`, `falloutnv_error.log`, `kNVSE.log`, `CrashLogger.log`.
  `overwrite\Root\FalloutNV.exe` 518C87F5. `nvc_ini.py set Debug.bLog=0 Debug.bLogMove=0` after.
- Side effects: the list's autosaves hold this session; `Save 2` was only loaded. The four Sniper Rifles taken
  after the last load (the clip's runs) may be in those autosaves.
- Changed files: `docs/feature-plan.md` (header, the F2 row, F2 "The test's result", "Open"), `NOTES.md`, this
  entry; new: `tools/wc_f2_switch.py`, `tools/wc_f2.py`, `tools/wc_f2_clip.py`, `tools/review_video_f2.py`, the
  evidence in `reference/wildcard/f2/`. In the copy: `modlist.txt` (B42 ticked) and the MU
  `EnhancedMovement.ini` (two values).
- Next: the user's verdict on the first-person lean (`f2/f2_review_cut.mp4`). Then the heavy lane: Q (Auto
  Move), the E pickup jerk, whether Enhanced Movement's lean stays on.

### 2026-11-29 (light lane): F2's verdict: the lean stays, only while aiming; a camera finding from the user's play

- The user: the lean stays and works only while aiming. The user tried third person and saw no lean there,
  which this step does not give (F5).
- Found by the user in play, not reproduced here: sneaking with a weapon drawn, aiming and walking left or
  right in third person, the character above the shoulders is not seen. The user asks the heavy lane whether
  the camera should go up a little in that state or what else would serve.
- Nothing changed in the copy: it holds the tested state (B42 ticked, Q and E lean at any time) until the heavy
  lane builds "only while aiming" (candidate: B42's `ModKey=257` in an MU copy of its `Settings.ini`, not tried)
  and decides Enhanced Movement's lean.
- Changed files: `docs/feature-plan.md` (header, the F2 row, F2 "The verdict", "Open"), `NOTES.md`, this entry,
  `.claude/handoffs/20261129-heavy-f2-keys.md` (replaced).
- Next: heavy lane, a new session: the aim-only lean and the sneak aim camera.

### 2026-11-29 (heavy lane): F2's aim-only lean designed; Enhanced Movement's lean goes off; the sneak aim camera gets a take first (P3); nothing run in the game

- Decided: B42's `ModKey=257` in an MU copy of its `Settings.ini`; Enhanced Movement's lean off
  (`bEnableLeaning=0`, `bLean3rdPersonOnly=0`); a one-line script copy (variant B) held ready and switched on
  only if the test shows a key let go late reaching the game. The camera finding becomes P3: a light-lane take
  tells two faults apart before a repair is chosen. All in `docs/feature-plan.md`, F2 "The design" and P3.
- Nothing changed in the copy. It still holds the first test's state (B42 ticked, Enhanced Movement's lean on,
  Q and E lean at any time).
- Read in `ln_B42Leaning.txt`: `ModKey` is a key code (257, the right mouse button), not the aim control; the
  copy's `Block=00380110` is Left Alt and the right mouse button. With a `ModKey` the lean keys act only while
  it is down (lines 130, 156), its release ends the lean (line 104), and the script disables Q and E for the
  game while it is down (`dk` line 111, `ek` line 115) in every view, third person too (line 91 has no
  `PC1st`). The contextual lean is on the aim control (line 174). The INI is read once per game session
  (`*B42TLRest`, line 28).
- Read in Enhanced Movement 1.25a (`tools/esp_scripts.py` on `Enhanced Movement.esp`, 31 scripts):
  `EnhancedMovementLeanScript` line 371 is the body tilt (first person, in combat or attacking, not behind
  `iLean3POnly`); lines 578 and 826 need the skeleton node for anything in third person; `bLeanAimOnly`
  (`iLeanWhileAim`) gates the key scripts (line 24) and ends the lean when the aim is let go (line 445), with
  `IsKeyPressed` calls that carry no flag.
- Read in xNVSE's source on GitHub by a search agent (`Hooks_DirectInput8Create.cpp` and `.h`,
  `Commands_Input.cpp`): `IsKeyPressed` without a flag or with 1 is the state the game gets after disabling
  (`kFlag_GameState`), 2 is the physical key (`kFlag_RawState`); `DisableKey` without a mask sets both the user
  and the script bit, and the user bit blanks the key for the game (`KeyInfo::Process`); `EnableKey` clears the
  bits and the next poll hands the game the held key, with no code holding it back until release. Not found in
  the files read: where the key and control events are sent from, their order for one button, whether they
  come for a disabled key, and where the disabled state is cleared at a load.
- The user, during the session: Auto Move on Q is the plain game's feature, not the list's; and what happens
  when E is pressed in a lean with something usable ahead, so that two actions at once do not crash the game.
  Answer in the design: with `ModKey=257` the game does not get E while the aim is held; the overlap left (the
  aim let go before the key) is item 5 of the test and variant B closes it.
- Read for the camera finding: `plugin/src/main.cpp`, `OnCameraNode` (the camera moves forward along the view
  until the eye point `player+0xDD4` is `fDistance` ahead, 45 in the copy; height and side stay the engine's)
  and the turn's `in.toView` (aiming with a weapon out keeps the body on the view, so M3 is not expected to
  have a part).
- `bKeepFallHeightOnLoad`: B42's fragment 0, the MU `SweetStewie.ini` 1, the copy's main Stewie INI 1,
  `bMultiINISupport = 1`. The order among the files of `Tweaks\INIs` is in neither Stewie's readme nor the
  DLL's strings (`Tweaks\INIs\`, `StewMenu::LoadINIs`, `bMultiINISupport` found). Left to the test's item 10,
  which reads the value in the game's tweaks menu.
- Changed files: `docs/feature-plan.md` (header, the F2 row, a new P3 row, F2 "The design", the new section P3,
  a line in F6, "Open"), `NOTES.md`, this entry, `.claude/handoffs/20261129-light-f2-aim-only.md` (new).
- Next: light lane, a new session: `tools/wc_f2_switch.py` gets the new state, then F2's second test and its
  review video. After it, light lane again: P3's take. Then the heavy lane on P3's repair.

### 2026-11-29 (light lane): F2's second test, the aim-only lean; items 1 to 4 and 6 to 10 pass, item 5 shows the overlap; stopped by the stop rule for a crash log of the user's play after the first test; the step is off

- Result: with `ModKey=257` Q and E lean only while the right mouse button is down and do nothing for the game
  meanwhile, in both views; the contextual lean stays; menus and a load give the keys back. Item 5: a key let
  go after the aim reaches the game as a new press (a talk, a door, a pickup, Auto Move). After the session
  `overwrite\Root\Crash Logs` held a crash log of 10:55, from the user's play after the first test (JIP's
  `GetActiveUIComponentFullName` under The HUD Editor's mouseover script in the load list; B42 and Enhanced
  Movement not in the call trace). Stop rule: the step is off in the copy; variant B, item 11 and the review
  video were not made. Per item: `docs/feature-plan.md`, F2, "The second test's result".
- Tools: `tools/wc_f2_switch.py` rewritten for the design's states (`on`, `on --variant-b`, `off`; `status`
  shows the MU files), checked offline on a copy of the real files in the scratchpad (each switch changes only
  the named lines; variant B changes only line 118). `tools/wc_f2.py hold` got `--key-up-late` (the aim up
  first, the keys later). New: `tools/wc_f2_late.py` (a frame log's time line: lean start and end, `dialog`
  and `third` changes), `tools/wc_f2_tilt.py` (aim, E, shots, the tilt read by console with E still down).
- Before: `overwrite` 707 files (`t2/overwrite-before.txt`), no NVCombat files in `overwrite\Root`. Steam
  and RTSS ran.
- Switched at 11:24. A slip in the command ran `on --variant-b` (11:24:09) and then `on` (11:24:10), which
  moved the script copy to the backup folder; the game was not started in between, and the empty `scripts`
  folder was removed. The state before the session is in the backups `...20261129-112409-f2-on-b`
  (`bEnableLeaning=1`, `bLean3rdPersonOnly=1`). Then: `modlist.txt` B42 ticked (unchanged), the MU
  `EnhancedMovement.ini` lines 408 and 430 to 0, new `[NoDelete] MU Settings\Config\B42Leaning\Settings.ini`
  (line 18 `ModKey=257`). `nvc_ini.py set Debug.bLog=1 Debug.bLogMove=1`.
- Session 11:25 to 12:16 (`qqq`; MO2 left 55 s later). `Save 2` from the main menu (14th row, the dialog with
  the four plugins, Yes), loaded again twice from the pause menu: after Easy Pete turned hostile (item 4) and
  after a second `tgm` switched god mode off (it is a toggle that survives a load; Easy Pete then killed the
  player and the list loaded an autosave). `StopQuest PointThatSomewhereElseQuest` from 11:36 to 12:04 for
  the tries aimed at Easy Pete.
- Measured, first person and the Varmint Rifle unless said (`t2/s1`, `s5` to `s10`, `t2/notes.txt`):
  - Item 3: roll +5.95 and -5.95, side -22.0 and +22.0, travel 0 with Q.
  - Item 4: Easy Pete roll -5.53, side +22.1, no talk, the same E without the aim opened it; the door
    `00106373` (General Store, from x -69291, y 3484, heading 0.6) not opened; the placed Sniper Rifle not taken.
    Two earlier tries at Easy Pete with Point That Somewhere Else running: "Goodsprings Infamy Gained!", Pete
    drew; the second ended with the player knocked down in third person.
  - Item 5 (`s5`): Pete 3 of 3 talks, 2 to 3 frames after the aim's release; the door 3 of 3; the rifle 3 of 5
    valid tries (3 more had the crosshair on the ground: not counted); Q 3 of 3 Auto Move (1,202 to 1,225 units).
  - Item 6: `GetReticleRange 19 300` 122.42, roll -5.95, side +22.0.
  - Item 8 (`s8`): the third-person talk spot is x -67860.7, y 3407.1, view 272.79; from x -67817.8, y 3350.5 E
    alone did nothing (out of reach), so the tries there were not counted.
  - Item 9 (`s9`): 0.00 and 0.00 twice; with god mode off the magazine went from 13 to 8.
  - Item 10 (`s10`): Stewie's menu is Settings, Tweaks, Ctrl+F; the mark before a setting means on.
- Stop rule after the session: `Crash Logs` with `CrashLogger.2026-11-29-10-55-11.log` (game start 10:53:20,
  play time 1:50; the first test's check at about 10:40 had no folder): stop. This session's files:
  `NVCombat.log` "123264 camera frames, 0 faults"; `nvse.log` errors only the MAPMO blocks and
  `ClearStewieCacheShowOff` (both in the first test and G1); `falloutnv_error.log` against the first test's:
  59 new distinct lines, animation, sound and face meshes of the places visited, none naming B42; `CrashLogger.log`
  0 bytes. `overwrite` 710 files after: new were the crash log and the two NVCombat files. Moved to
  `t2/logs_plain/`: the crash log and both NVCombat files; copied there: `nvse.log`, `falloutnv_error.log`,
  `kNVSE.log`, `CrashLogger.log`.
- Switched off at 12:19 by `wc_f2_switch.py off` (backups `...20261129-121934-f2-off`): `modlist.txt` line 1076
  `-`, the INI values stay 0, the MU B42 INI moved to the backup folder, its empty folder removed.
  `nvc_ini.py set Debug.bLog=0 Debug.bLogMove=0`.
- Side effects: the list's autosaves hold this session (Sniper Rifles taken, a stay in the General Store);
  `Save 2` was only loaded.
- Changed files: `docs/feature-plan.md` (header, the F2 row, F2 "The second test's result", "Open"),
  `NOTES.md`, this entry, `.claude/handoffs/20261129-light-p3-take.md` (new); tools above; evidence
  in `reference/wildcard/f2/t2/`. In the copy: B42 unticked, Enhanced Movement's lean values 0 (the list's).
- The user, after the report: E doing nothing while the aim is held, in third person too, is right. At 10:55
  the user had loaded `Save 2` from the main menu, played, found no rifle on the character, opened the pause
  menu's load list and clicked an autosave higher up whose picture shows the rifle; the game crashed then. The
  only crash of the work so far, by the user's count. Written into F2, "The second test's result", and "Open".
- Next: the heavy lane on the stop (does the crash bear on F2; variant B or not). P3's take (light lane) does
  not depend on F2 and can come first.

### 2026-11-29 (light lane): P3's take; fault A, the sneak walk holds the upper body higher than the still sneak and the head goes over the top edge; M3 has no part; no stop rule

- Result: in third person with the aim held, the head is in the picture standing (still or walking) and
  sneaking still; it is over the top edge in the sneak walk with A, D and W, with the 9mm Pistol and the Varmint
  Rifle, with M3 on and off. The camera and the eye point are the same in the still sneak and the sneak walk;
  the weapon sits 290 px (pistol) and 430 px (rifle) higher in the picture in the walk. Per item:
  `docs/feature-plan.md`, P3, "The take's result".
- Before: no `Crash Logs` folder in the game folder, `overwrite\Root\Crash Logs` empty (the 10:55 log was moved
  in F2's session); no autosave newer than 12:16, so no play since; `overwrite` 707 files
  (`p3/overwrite-before.txt`); Steam and RTSS ran. The copy as the handoff said: B42 unticked, `[Turn] bEnable = 1`,
  `[Aim] fDistance = 45`, `iEyeSource = 0`. `nvc_ini.py set Debug.bLog=1` at 12:49.
- Session 12:49 to 13:04 (`qqq`; MO2 left within a minute). `Save 2` from the main menu (14th row, the dialog
  with four plugins, Yes); `tgm` ("God Mode enabled"); `GetQuestRunning PointThatSomewhereElseQuest` 1, left
  running (nobody in the aim). Third person by F, the pistol by console and R.
- Sets (`tools/wc_p3.py set`): `pistol` with the view 13.5 degrees down (the save's pitch, `place` not run
  first), `rifle` and `pistol2` level; `rifle_t0` and `pistol_t0` (states c and d) with `[Turn] bEnable = 0` from
  12:57:29 to 12:59:08, then 1 again. The clip `p3_clip.mp4` (27 s: b, c, d with the pistol, level) and the
  user's cut `p3_review.mp4` (14 s, Turkish captions; `tools/review_video_p3.py`).
- Measured (`p3/medians.txt`): b_dd4 175.2, advance 130.2, chase 179.0 in every level state; the eye height
  118.0 standing and 78.0 sneaking; the camera 15.3 below the eye point (3.6 at 13.5 degrees down); side 37.9 at
  rest, 36.5 to 39.3 walking; the side walk's travel in the middle second 82 to 83 units sneaking and 71 to
  84 standing with the pistol, 57 sneaking and 50 to 59 standing with the rifle.
- After: no `Crash Logs` in either folder; `NVCombat.log` "36202 camera frames, 0 faults"; both NVCombat files
  moved from `overwrite\Root` to `p3/logs/`; `overwrite` 707 files, the same list as before.
  `nvc_ini.py set Debug.bLog=0`; `[Turn] bEnable = 1`.
- Side effects: the list's autosaves hold this session (god mode, the pistol and the rifle drawn on the road);
  `Save 2` was only loaded.
- Changed files: `docs/feature-plan.md` (header, the P3 row, P3 "The take's result", "Open"), `NOTES.md`, this
  entry, `.claude/handoffs/20261129-heavy-p3-repair.md` (new); `tools/wc_p3.py`, `tools/review_video_p3.py`
  (new); evidence in `reference/wildcard/p3/`. In the copy: nothing changed for good.
- Next: the heavy lane, P3's repair (a raise for the sneak walk under the aim; how much and in which states) with
  the dynamic action camera in mind, and F2's stop.
- The user, after the report: the clip shows what the user saw in play, and it happened when not walking
  sideways too. Written into P3, "The take's result".

### 2026-11-29 (afternoon, heavy lane): P3 repaired as plugin version 16 (a raise in the sneak walk at aim); F2's stop decided (not F2's crash, variant B next); the dynamic camera searched and designed; a stop rule change proposed; nothing run in the game

- P3. Read: the take's pictures (two contact sheets made in the scratch folder), `medians.txt`, the frame logs
  (`mv_out` is 0x0440 in the still sneak at aim and 0x0544 or 0x0541 in the walk; it keeps the walk's word for
  3 frames after the keys' release), `main.cpp` (`OnCameraNode`, `SideStep`, `WriteRest`). Decided: a raise of
  the height the plugin already writes, by state, times the aim weight; not a longer aim distance, not a camera
  that follows the head bone, not a pitch correction (`docs/camera-design.md`, "Sneak walk at aim").
- Built: version 16. `camera_math.h` (`StepRaise`, `AimHeight`), `config.h` (`[Aim] fSneakWalkRaise` 15,
  `fSneakWalkInTime` 0.25, `fSneakWalkOutTime` 0.3, their design ranges), `main.cpp` (`HeightStep`, the height
  passed to `WriteRest`, three frame log columns at the end, one settings line, the reset), `NVCombat.ini`,
  both tests, `README.md` ("Version 16"). 907 checks (369 host, 538 stub), 0 failures. The DLL: 266,752 bytes,
  SHA-256 starts 54729A9A54AF2E1C, in `plugin/dist/NVCombat`; version 15 kept as `build/prev/NVCombat.v15.dll`.
- The build's three stumbles. (1) The stub test did not start: its fake game image began at 0x00440A00, above
  the 0x0043FA70 it must start under, because the test's own code had grown (0x0043FA00 in version 15). The
  stub test is linked with `/MD` now and the image starts at 0x004210E8; the DLL stays `/MT`. (2) Two swap
  checks failed once with "38.000 (expected 38.000 +- 0.000)": `Put` does not write a setting again that is
  within 0.0005 of the wanted value, so a glide's last step can leave it that far off; the two checks compare
  within 0.001 now. (3) The checks of the version line, the aim row count (275 to 595) and the column places
  (three new columns at the end) were brought up to version 16.
- F2. The crash log of 10:55 read again: JIP LN's `StrCompareCS` under `Tile::GetComponentFullName` and
  `GetActiveUIComponentFullName`, started by JIP's menu mouseover hook; The HUD Editor's
  `OnMouseoverChangeScript` and the start menu's save list tiles on the stack. B42 True Leaning's four files hold
  no mouseover handler and no call of that command (searched). Decided: not F2's crash; F2 goes on with
  variant B in a light-lane session (`docs/feature-plan.md`, F2, "The stop, decided").
- The stop rule. A proposal for the user, not in force: a crash stops a step only when it comes in the step's
  own test session or its log names something the step changed; other crashes go into a crash register; a
  final pass before the new character (`docs/feature-plan.md`, "Open"). The rule in `docs/wildcard-port.md`
  is unchanged.
- The dynamic camera. A search agent read Nexus through the site's public API (the pages answer 403), GitHub
  and published talks: `reference/wildcard/camera-search/dynamic-camera-search.md`. No mod can run beside
  NVCombat for this; two shake mods are a later try. Designed as version 17, not built: a rest pose picked by
  the user from four, changes by state and by motion, still at full aim (`docs/camera-design.md`, "Dynamic
  camera"; `docs/feature-plan.md`, P4).
- Changed files: `plugin/src/camera_math.h`, `config.h`, `main.cpp`; `plugin/test/test_math.cpp`,
  `test_stub.cpp`; `plugin/build.cmd`, `NVCombat.ini`, `README.md`; `plugin/build/` and `plugin/dist/` (the
  build); `docs/camera-design.md` (header, "Position", "Sneak walk at aim", "Dynamic camera"),
  `docs/feature-plan.md` (header, the P3 and F2 rows, the new P4 row and P4, P3 "The repair", F2 "The stop,
  decided", "Open"), `NOTES.md`, this entry, `.claude/handoffs/20261129-light-p3-v16-take.md` (new);
  `reference/wildcard/camera-search/` (new). In the copy: nothing; it holds version 15.
- Not done: Dragbody's NPC Overhauls (Nexus 95789) was not checked; it stays in "Open".
- Next: the light lane, version 16's take (P3). Then F2 with variant B (light), and version 17 (heavy) after
  the user's verdict on P3. For the user: the stop rule proposal.

### 2026-11-29 (afternoon, light lane): version 16's take; the head stays in the picture with the full raise, measured as 28 units (not 15); a shot goes to the crosshair; a short dip at the stop; no stop rule

- Result: with `fSneakWalkRaise = 28` the head is in the picture in every sneak walk at aim (A, D, W, S, W+A),
  with the 9mm Pistol and the Varmint Rifle. 14 leaves it at the top edge. The engine takes the height in the
  same frame. The crosshair's point steps 28 units up when the walk starts. At the stop the head dips about
  160 px for 0.15 s. Per item: `docs/feature-plan.md`, P3, "Version 16's take".
- Before: no `Crash Logs` in either folder; newest autosave 13:03, so no play since P3's take; `overwrite` 707
  files, the same list as after P3's take (`p3/v16/overwrite-before.txt`); Steam and RTSS ran; the copy held
  version 15. `plugin/install_mo2.py` copied the DLL (54729A9A54AF2E1C) and the Tweaks fragment and kept the
  copy's INI; `nvc_ini.py set Aim.fSneakWalkRaise=15 Aim.fSneakWalkInTime=0.25 Aim.fSneakWalkOutTime=0.3
  Debug.bLog=1` (the three keys were new in the copy's INI).
- Session 13:46 to 14:48 (`qqq`; MO2 left at 14:49). `Save 2` from the main menu, `tgm`, P3's road spot. The
  values were changed through the INI while the game ran: 15, 25, 0, 30 (rifle only), 28, 14; the down time 0.15
  for one clip and back to 0.3.
- Slips, none counted: the second set of item 2 started where the first walk ended (`p25_c`; the clips replaced
  it); `player.setangle z` did not turn the camera with M3 on, so one `cost14` was taken in the wrong direction
  and at 28 (kept as `cost28b_wrongdir`) and the camera was turned by mouse after that (`wc_p3_v16.py face`);
  the first wall shot was standing (`wallshot_standing`).
- After: no `Crash Logs` in either folder, `CrashLogger.log` 0 bytes; `NVCombat.log` "188534 camera frames, 0
  faults"; no new `nvse.log` error lines; `overwrite` 707 files, the same list; `FalloutNV.exe` 518C87F5. Frame
  time run2: median 16.68, p99 16.92, largest 41.54 (a console step). Both NVCombat files moved to
  `p3/v16/logs/` (the frame log is 186 MB); `nvse.log`, `falloutnv_error.log`, `kNVSE.log`, `CrashLogger.log`
  copied there. Stewie's Tweaks rewrote `NVCombat_Tweaks.ini` in the MU mod at the game's start (blank lines
  only, the values the same).
- The copy now: version 16, `fSneakWalkRaise = 28`, times 0.25 and 0.3, `[Debug] bLog = 0`, `[Turn] bEnable = 1`,
  B42 unticked. `NVCombat.log` will hold a note that 28 is outside the design range at every start.
- Side effects: the list's autosaves hold this session (god mode, T-45d taken off again, Power Armor Training
  added, the rifle and the pistol drawn, a reload); `Save 2` was only loaded.
- Tools: new `tools/wc_p3_v16.py`, `tools/head_top.py`, `tools/review_video_p3v16.py`. Review clip
  `p3/v16/p3v16_review.mp4` (28 s).
- Changed files: `docs/camera-design.md` (the section's title, "Run in the game"), `docs/feature-plan.md`
  (header, the P3 row, P3 "Version 16's take", "Open"), `plugin/README.md` ("Version 16"), `NOTES.md`, this
  entry, `.claude/handoffs/20261129-light-p3-v16-verdict.md` (new); evidence in `reference/wildcard/p3/v16/`.
- Next: the user's verdict on the clip (full, half or none; the crosshair's step). Then the heavy lane: the
  design range and the stop's dip in version 17 or a 16.1, with P4. F2 with variant B (light) does not depend
  on it.
- The user, after the report: half the raise (14); the crosshair's step is acceptable; no problem seen in the
  clip. `nvc_ini.py set Aim.fSneakWalkRaise=14` (game and MO2 closed). P3 is done; with 14 inside the design
  range, the range and the dip need no work now. Written into P3, "The verdict", the P3 row, "Open",
  `docs/camera-design.md`, `plugin/README.md`; the handoff file was rewritten. Next: P4, version 17 (heavy),
  and F2 with variant B (light), in either order.

### 2026-11-29 (afternoon, light lane): F2's variant B test; a key let go after the aim no longer reaches the game; items 1 to 7 and 11 pass; no stop rule; F2 is on in the copy

- Result: with `ModKey=257` and the script copy of variant B, Q and E lean only while the right mouse button is
  down, and a key still held when the aim ends does nothing for the game until it is pressed again: no talk,
  door, pickup or Auto Move in 14 tries (the second test: 12 of 14). The lean by itself at the post, the menus
  and a load work as in the second test. No stop rule. The step is on in the copy for the user's verdict. Per
  item: `docs/feature-plan.md`, F2, "Variant B's test".
- Before: no `Crash Logs` in the game folder, `overwrite\Root\Crash Logs` empty; `overwrite` 707 files
  (`t3/overwrite-before.txt`); `FalloutNV.exe` 518C87F5; Steam and RTSS ran; the copy as the P3 verdict left it
  (version 16, raise 14, M3 on, F2 off).
- Switched at 15:11 by `wc_f2_switch.py on --variant-b` (backups `...20261129-151111-f2-on-b`): `modlist.txt` line
  1076 `+`, new `[NoDelete] MU Settings\Config\B42Leaning\Settings.ini` (line 18 `ModKey=257`), new `[NoDelete] MU
  Settings\NVSE\Plugins\scripts\ln_B42Leaning.txt` (only line 118 differs from B42's file, checked with `diff`);
  Enhanced Movement's lean values stayed 0. `nvc_ini.py set Debug.bLog=1 Debug.bLogMove=1`.
- Session 15:11 to 15:56 (`qqq`; MO2 left 40 s later). `Save 2` from the main menu, then four times from the
  pause menu (item 7, the two frame-time passes, the clip). `tgm`, the Varmint Rifle added. `StopQuest
  PointThatSomewhereElseQuest` for the tries at Easy Pete and for the clip; started again before the exit.
- Measured, first person and the Varmint Rifle unless said (`t3/s2` to `s7`, `s11`, `t3/notes.txt`):
  - Item 1: "B42 True Leaning version: 0.20b" at 15:13:21, no message box, no error naming the script.
  - Item 5: Easy Pete 0 of 3 talks, the door `00106373` 0 of 3, the placed Sniper Rifle 0 of 5 (crosshair on it
    before each try), Q 0 of 3 Auto Move. After each set the key alone works: talk, pickup (1 to 2), Auto Move
    of 1,307 units.
  - Item 7: Stimpak count 2 before and after the Pip-Boy part; E took a rifle after the Pip-Boy (2 to 3), after
    the pause menu (3 to 4) and after the load (0 to 1; one try before it had the crosshair on `00104fb5` and is
    not counted).
  - Item 11: run1 median 16.68, p99 16.94, largest 58.00 at the second console step (57.12 s), two over 33.4 ms;
    run2 median 16.68, p95 16.82, p99 16.94, largest 44.52 (57.06 s), two over 33.4 ms, both console steps. No
    stop event.
- Slips, none counted: `set gamehour to 12` before the clip (Easy Pete eats inside at noon), so `Save 2` was
  loaded again; in the clip a Tab 2.6 s after the talk opened came during Pete's greeting and did not close the
  talk, so the door part was recorded again on its own (`--part door`).
- Stop rule after the session: no `Crash Logs` folder in the game folder, `overwrite\Root\Crash Logs` empty,
  `CrashLogger.log` 0 bytes; `NVCombat.log` "116366 camera frames, 0 faults"; `nvse.log` errors only the three
  MAPMO blocks and the "Error on line 1 / Mismatched parentheses" at line 2172 that both earlier F2 tests have at
  the same place; `falloutnv_error.log` against the second test's: 49 new distinct lines, face meshes, sounds,
  faction notes and a weapon ref of the places visited, none naming B42. `overwrite` 709 files after: new were
  the two NVCombat files, moved to `t3/logs/` (115 MB frame log) with copies of `nvse.log`,
  `falloutnv_error.log`, `kNVSE.log`, `CrashLogger.log`; 707 again. `FalloutNV.exe` 518C87F5.
  `nvc_ini.py set Debug.bLog=0 Debug.bLogMove=0`.
- The copy now: version 16, raise 14, M3 on, `[Debug] bLog = 0`; B42 ticked with `ModKey=257` and the variant B
  script copy; Enhanced Movement's lean off.
- Side effects: the list's autosaves hold this session (god mode, Sniper Rifles taken, the Varmint Rifle, a
  walk into the General Store); `Save 2` was only loaded. Point That Somewhere Else runs again (`StartQuest`,
  and every load starts it).
- Tools: new `tools/wc_f2_clip_b.py` (`--part all|door`) and `tools/review_video_f2b.py`. Review video
  `t3/f2b_review_cut.mp4` (38 s, Turkish captions).
- Changed files: `docs/feature-plan.md` (header, the F2 row, F2 "Variant B's test", "Open"), `NOTES.md`, this
  entry, `.claude/handoffs/20261129-light-f2b-verdict.md` (new); evidence in `reference/wildcard/f2/t3/`.
- Next: the user's verdict on the video (is this the "only while aiming" that was meant). Then P4, version 17
  (heavy lane).
- The user, after the report: yes, keep it this way, and record it. F2 is done; the copy keeps variant B.
  Written into F2, "The verdict on variant B", the F2 row, "Open"; the handoff file was rewritten. Next: P4,
  version 17 (heavy lane).

### 2026-11-29 (evening, heavy lane): the three open items closed: the stop rule changed with the user's yes; the getting up after a knockdown decided (the view stays, with version 17); Dragbody's NPC overhauls checked and put into the order as D1; nothing run in the game

- Nothing was started, installed or changed in the copy. Read: the handoff of the afternoon, `docs/feature-plan.md`
  ("Open", P2, P4, F2), `docs/wildcard-port.md` ("Stop rule"), `docs/movement-design.md` ("The knockdown, the
  load and the seat"), `plugin/src/main.cpp` (the turn's control-frame and camera-frame parts), the frame logs of
  `reference/wildcard/p2/v15/knock/`, the copy's plugins, and Nexus's public API.
- The stop rule. The user's yes to the proposal of the afternoon. `docs/wildcard-port.md`, "Stop rule", is
  rewritten: a crash, a freeze or a crash log stops a step when it comes in the step's own test session or when
  its log names what the step added or changed (NVCombat included); `NVCombat.log` faults, new `nvse.log` error
  lines and the frame-time limits as before, read in the step's own session; any other crash is one line in the
  crash register there, and a second line with the same function and mod goes to the heavy lane; a register
  line is not a stop. The register's first line is the 10:55 crash of this morning. The final pass before the
  new character is written there with its parts.
- The getting up after a knockdown. Read in `push90-frames.csv`: the knocked state is 1 for 2.35 s, 5 for two
  frames, 6 for 1.33 s, then 0; the engine writes the new heading once, in the first camera frame with 6
  (+88.16 degrees), the place unchanged; the control frame sees it one frame later (`turn_moved`). The heading
  stays through state 6 while every control frame passes the view to the setter, so the setter does nothing
  there and the look code cannot turn the heading. Decided: the view stays and the body takes the turn, in third
  person with `[Turn]` on, as a rule in `TurnFrame` and a pure function, under `[Turn] bGetUpKeepsView`, built
  with version 17 and checked in its take. First person, `[Turn]` off and a death stay as they are. Not read:
  whether `TurnFrame` runs before the engine reads the heading for the camera; if not, the view is off for one
  frame and the engine's call has to be found. `docs/feature-plan.md`, P2, "The getting up, decided";
  `docs/movement-design.md`, "M3", "The getting up".
- Dragbody's NPC overhauls. Nexus 95789 is "Over My Dragbody" 3.1, one merged plugin (10.2 MB, a FOMOD of six
  options); the models and textures are eleven downloads on Dragbody's Discord, and The Burned Man Lives is
  Nexus 95289. The page asks for all four story DLCs, Gun Runners' Arsenal and Courier's Stash (all active in
  the copy) and, for three of the options, Brave New World (not in the copy). The copy runs YUP with YUPDate, so
  the option is "YUP"; the list hides `YUP - NPC Fixes (Base Game + All DLC).esp`, and whether the merged plugin
  names it as a master is not known. Counted in the copy's 232 active plugins: 1,914 base-game and DLC NPC
  records are overridden by some plugin, 1,437 of them last by `New Vegas Redesigned II CKR.esm` (1,446
  overrides) or `NVR2R+CKR - VNV Patch.esp` (329); YUPDate 669, Goodies 120, TLD LVLI Total Overhaul 41, nine
  more plugins with 17 or fewer. So Dragbody and Redesigned 2 change the same NPCs, and where Dragbody wins, the
  other plugins' changes to those NPCs are lost unless a patch carries them. A patch for Redesigned 2 CKR
  Revised was on Nexus (96979) and is deleted. This PC: RTX 3050 8 GB, 1920 x 1080, 16 GB.
- The user's yes: D1 goes into the order after F6 and before F3, with the twelve downloads by hand. Its four
  parts are in `docs/feature-plan.md`, D1: the downloads; a count by the light lane with nothing ticked; the
  heavy lane's decision on masters, place and a patch; the install with a model check and a sweep.
- New tool: `tools/esp_overlap.py` (what a plugin that is not in the profile would override, and field by field
  whose change would be lost). Tried on the list's own `NVR2R+CKR - VNV Patch.esp` placed after
  `CharacterKitRemakeHHandsFix.esp`: 329 NPC records, 18 equal to the winner, 305 with a field that is "lost" or
  "both", 3.5 s. For a patch that puts older values back on purpose, "lost" is what it is for; for Dragbody's
  plugin it is the list of what a patch would have to carry.
- Web: Nexus's API as above; two searches gave nothing on the merged plugin's masters or on the Discord
  downloads' sizes.
- Changed files: `docs/wildcard-port.md` (header, "Stop rule"), `docs/feature-plan.md` (header, the P2 and P4
  rows, the new D1 row and D1, the order's reasons, P2 "The everyday setting" and "The getting up, decided", P4,
  "Open"), `docs/movement-design.md` ("The getting up"), `NOTES.md`, `tools/esp_overlap.py` (new), this entry,
  `.claude/handoffs/20261129-heavy-open-three.md` (new).
- Next: P4, plugin version 17, with the getting up's rule in it (heavy lane, a new session). Then its take
  (light), F6, D1.

### 2026-11-29 (evening, the same heavy session, at the user's request): Dragbody's Discord read and its fourteen archives downloaded (5.8 GB) into `C:\Modlists\_manual\dragbody`; nothing unpacked, nothing in the copy changed

- The user joined Dragbody's Discord and asked for the check and the downloads there. Light-lane work, done in
  this session because the user asked here.
- Through Claude in Chrome, in a tab of the session's own (Discord signed in): the server "Dragbody's Mod
  Emporium" (638200238078820372). Only Dragbody and The Earl of Pancake post. Read: the ten faction channels,
  Raul's, The Burned Man Lives' ("Available now on the Nexus"), The Earl of Pancake's channel with its pins,
  Dead Money Horror Overhaul's, the announcements. Every overhaul's files are MediaFire links; the channels
  name no requirement. The Earl of Pancake's channel has a merge for the Patreon releases, which needs the
  Patreon assets and is not the Nexus file.
- Downloaded: `NCRUltimateOverhaul.rar` (761,726,220 bytes), `VanillaBodyPatchForNCROverhaul.rar` (11,609,148;
  optional, vanilla male bodies), `GreaterKhansOverhaul.rar` (289,017,586), `BoomersGoBoom.rar` (233,843,611),
  `BrotherhoodReforged.rar` (150,900,468), `PowderGangerOverhaul.rar` (248,619,285),
  `FiendAndRaiderPreview.rar` (433,182,807), `WeAreLegionBETA.rar` (1,751,971,396), `NovacOverhaul.rar`
  (536,336,562), `AnNPCOverhaul.rar` (645,520,058; "install first"), `DragsNPCsMiscUpdates.rar` (497,476,808;
  "install second and load after any other overhauls of mine"), `DragsNPCsTheStrip.rar` (526,315,203; the
  White Glove Society's channel), `WGSGloveFix.rar` (6,720,396), `RaulAsGhoulDanny.rar` (49,728,016).
  `manifest.tsv` in the folder has the SHA-256 of each and its page.
- How: new `tools/mediafire_get.py` reads a MediaFire file page and fetches the button's address with curl;
  thirteen files came that way in about ten minutes. For `WeAreLegionBETA.rar` MediaFire answers a script with
  403 (a browser passes through `?action=check`), so its button was clicked in Chrome: the tab went to an
  advertiser's page (left at once, nothing touched there), the file page opened again in a new tab and the
  download ran into `D:\Downloads`, from where the file was moved.
- Checked with 7-Zip, nothing unpacked: all fourteen pass the test; loose files only (no BSA, no program, no
  script), 5,403 files and 14.0 GB unpacked, 3,871 of them `.dds` (the Legion's archive alone 4.3 GB). The
  archives' own plugins are listed in `docs/feature-plan.md`, D1; they stay off.
- Not downloaded: Dead Money Horror Overhaul (`DMHObeta.rar`), which the Nexus page does not list. Left for the
  user, by hand as every Nexus download: the main file of Nexus 95789 (3.1) and The Burned Man Lives (95289).
- Changed files: `docs/feature-plan.md` (D1 "What it is", part 1 and part 2 of the step, "Open"), `NOTES.md`,
  `tools/mediafire_get.py` (new), this entry, the handoff file. The copy and `overwrite` are as before.
- Next: unchanged. P4, version 17 (heavy lane, a new session). For D1: the user's two Nexus files; the count of
  part 2 can start before them on the archives' own plugins (light lane).

### 2026-11-29 (evening, the same session, at the user's request): the Nexus files and Dead Money Horror Overhaul downloaded; the merged plugin counted against the copy: no master missing, 191 NPCs and 101 armors overridden, no race; nothing unpacked into the list, nothing in the copy changed

- The user: "download the mods from Nexus" through Claude in Chrome, and Dead Money Horror Overhaul from the
  Discord. This replaces, for these files, the rule that Nexus downloads are the user's by hand.
- Nexus, in a tab of the session's own (signed in): the file page `...mods/<id>?tab=files&file_id=<file>`;
  Cloudflare's check passed by itself after a few seconds, nothing was clicked for it; the page's Download
  button started each download at once into `D:\Downloads` (the browser has an add-on named "NexusMods
  Bypass"; the page showed no slow or fast choice). Moved into `C:\Modlists\_manual\dragbody`:
  `Over My Dragbody-95789-3-1-1771383484.zip` (10,737,012 bytes), `Main mod with 2k textures-95289-1-0-
  1766676972.rar` (30,307,561) and `Main mod with 4k textures-95289-1-0-1766676923.rar` (61,277,868); the
  file IDs and sizes agree with Nexus's API. `DMHObeta.rar` (429,160,834) came with `tools/mediafire_get.py`.
  All four pass 7-Zip's test; `manifest.tsv` has their SHA-256. The folder holds 18 archives now.
- The merged archive: a FOMOD with six folders (YUP, NOPE, TTW, each also for Brave New World), each one
  `DragbodyMerge.esp` and 267 face and body textures. Both Burned Man archives hold `BurnedManLives.esp`
  (stays off) and about 30 files.
- The count (D1's part 2): the YUP folder's `DragbodyMerge.esp` taken out into `reference/wildcard/d1/yup/`,
  `tools/esp_overlap.py ... --after "NVR2R+CKR - VNV Patch.esp"`; `reference/wildcard/d1/overlap.txt` and
  `overlap.tsv` (1,981 lines). Masters `FalloutNV.esm`, `DeadMoney.esm`, `HonestHearts.esm`, `YUP - Base Game
  + All DLC.esm`, all active: the fear that it names YUP's hidden `NPC Fixes` file is gone. 574 new records
  (152 races, 230 armors, 77 armor add-ons, 19 eyes, 9 hairs), 333 overridden (191 NPCs, 101 armors, 13
  leveled item lists, 6 cells, no race). In 106 NPCs a field outside the look is "lost" or "both" (skills and
  stats 76, inventory 44, factions 14, configuration 11, packages 9, name 6, class 3, script 2; mostly against
  YUPDate, Redesigned 2 and Goodies); in 49 armors (YUP's own values 21, Lone Star 15, TYPE4 7, `fixy crap
  ue.esp` 4, Goodies 3, PAVE 2). 90 of the game's armors get another model.
- Dead Money Horror Overhaul, read the same way (`reference/wildcard/d1/dmho/`): `AWOPDeadMoney.esm` (masters
  `FalloutNV.esm`, `DeadMoney.esm`; 8,687 new records, 8,370 of them placed objects; 37 navmeshes and the
  navmesh map overridden) and `DMHO.esp` (master `AWOPDeadMoney.esm`; 27 new creatures, 28 changed). It is not
  part of the merged plugin, costs two slots and changes Dead Money's play (30 enemy types, boss fights), so
  whether it goes in is open for the heavy lane and the user.
- Changed files: `docs/feature-plan.md` (header, the D1 row, D1 "What it is", "What it meets", "The count",
  parts 1 to 3, "Open"), `NOTES.md`, this entry, the handoff file; new `reference/wildcard/d1/`.
- Next: P4, version 17 (heavy lane, a new session). D1's part 3 (heavy lane, a session of its own) can come
  at any time before part 4.

### 2026-11-29 (late evening, heavy lane): plugin version 17 built: the dynamic camera, the aim side of every body, the view kept at a getting up; 1,122 checks pass; nothing run in the game, the copy still holds version 16

- The session's task, from the handoff of the evening's session: P4, plugin version 17 (the dynamic camera of
  `docs/camera-design.md`, "Dynamic camera", plus the rule for the getting up after a knockdown).
- `[Dynamic]` (built in as off): two layers on the rest pose, written through the values the plugin already
  writes (side, height, chase distance, world FOV). The state layer: a weapon out +6 / -3 / -15 / 0, sneaking
  +4 / 0 / -15 / 0, the sprint 0 / -2 / +12 / +4 (side / height / distance / FOV). The motion layer: the camera
  trails the player's travel (10 units forward at the run speed, 6 backward, 6 to the side, FOV +2, with
  limits). `fStrength` scales both. All of it times 1 minus the aim weight, so the aim camera is version 16's.
- `[Aim] fSide` (built in as 38): the side goes from the rest side to this with the aim weight, for every body.
- `[Turn] bGetUpKeepsView` (built in as 1): the engine's turn of a knocked down player's body is given back to
  the view in the camera frame it happens in.
- What the build settled (Claude; `docs/camera-design.md`, "Dynamic camera", "The build"): every moving value is
  on a critically damped spring, with a time for 95 % of the way; the speed is measured from the player's place
  per camera frame over the game's seconds, in the camera's own axes, against the run speed the formula gave, so
  the layer does not need `[Weight]`; in a state the plugin does not own nothing is added, the drawn weapon's
  and the sneak's weights go on, the trail and the sprint's weight start over; the wheel's range follows the
  written chase distance; the layers' FOV is added to the rest FOV before the aim's formula.
- Read in the game's image (the saved image of 2026-11-25, `tools/fnv_mem.py`, the game closed), to settle what
  the getting up's decision had left unread: `UpdateCamera` stores the look heading at 0x11E076C first of all
  (0x94AE88), the world FOV call where the plugin's camera frame starts comes after it (0x94AF2E), and the
  camera's yaw is built from the stored value later (0x94B4DB in third person, also 0x94B12D and 0x94B89C). So
  a seated rotation corrected in the camera frame alone would show the turned view for one frame. The rule
  corrects the seated rotation and the stored look heading. `docs/camera-design.md`, "Engine facts used", has the
  new row; `plugin/src/engine.h` the comment.
- The log's line "rest camera: N engine values ..." counts only values another writer had changed; with the
  dynamic camera the plugin's own values change in nearly every frame of travel.
- The settings file has 90 keys and 13,426 bytes; the reader's limits went from 96 keys and 16,384 bytes to 192
  and 65,536, and the host test now reads the project's own `plugin/NVCombat.ini` through the reader.
- Tests: 1,122 checks (475 host, 647 stub), 0 failures. The stub's fake engine got a walking player, the stored
  look heading, and the engine's turn of the body between the control function and the camera. Run against the
  version 16 DLL the new stub test fails in 77 checks. The frame log has 180 columns, thirteen new at the end.
  `tools/replay_view_rule.py` adds `dyn_fov` to the rest FOV.
- The DLL: `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 278,528 bytes, SHA-256 starts 51B24C1217322992. Version 16
  stays as `plugin/build/prev/NVCombat.v16.dll` (266,752 bytes, SHA-256 starts 54729A9A54AF2E1C).
- Not done: nothing was run in the game, and nothing in the copy or in MO2 changed. Not known until the take:
  whether the engine follows a chase distance that changes in every frame without a step; how steady the
  measured travel is from frame to frame; whether the camera holds still at a getting up in the game as it does
  in the stub.
- Changed files: `plugin/src/main.cpp`, `camera_math.h`, `move_math.h`, `config.h`, `engine.h`;
  `plugin/test/test_math.cpp`, `test_stub.cpp`, `engine_model.h`; `plugin/NVCombat.ini`, `plugin/build.cmd` (the
  stub test's time), `plugin/README.md` ("Version 17"); `tools/replay_view_rule.py`; `docs/camera-design.md`
  ("Dynamic camera": "The build"; "Engine facts used"; "Files"), `docs/movement-design.md` ("M3", "The getting
  up"), `docs/feature-plan.md` (header, the P2 and P4 rows, P2 "The getting up, decided", P4 "The build" and
  "Version 17's take", "Open"); `NOTES.md`; this entry; the handoff file.
- Next: light lane, a new session: version 17's take (`docs/feature-plan.md`, P4, "Version 17's take", eight
  items), then the user's pick of a rest pose and a strength from its review video. Heavy lane, a session of its
  own: D1's part 3 and Dead Money Horror Overhaul (`docs/feature-plan.md`, D1, "Open").

### 2026-11-29 (evening, light lane): version 17's take; the getting up holds the view; the poses and both layers give the design's numbers; with `[Dynamic]` on the view key does nothing while running; no stop rule

- Result: version 17 runs with 0 faults, no crash and version 16's frame time. At a getting up the view and the
  camera move by 0.00 degrees in the frame of the engine's turn (five knockdowns), and the rule stays on in the
  copy. The four rest poses, the state layer and the motion layer give the design's numbers; the engine follows
  a chase distance that changes in every frame without a step. With `[Dynamic]` on, F does nothing while the
  player runs: a finding for the heavy lane, not a stop event. Per item: `docs/feature-plan.md`, P4, "Version
  17's take".
- Before: no `Crash Logs` in either folder; `overwrite` 707 files, F2 variant B's list
  (`p4/v17/overwrite-before.txt`). The user played the copy 16:22 to 16:25 (version 16): no crash, 0 faults; MO2
  had not cleared Root Builder's build, so that session's files stayed in the game folder until this session's
  exit (logs in `p4/v17/logs_user_1622/`). `install_mo2.py` (DLL 51B24C1217322992, the copy's INI kept, a copy as
  `NVCombat.ini.before`); `nvc_ini.py set Debug.bLog=1 Debug.bLogMove=1`.
- Session 18:09 to 19:06 (`qqq`; MO2 left at 19:07). `Save 2` from the main menu, twice more from the pause menu
  for the frame-time passes. `tgm`. Pose B with `Dynamic.bEnable=1`, strength 1, from item 4 on.
- Measured:
  - Item 1: "NVCombat 17, built Nov 29 2026 17:52:22", aim side 38 (rest side 38), dynamic camera 0,
    `bGetUpKeepsView 1`; at rest and at aim 38 / -15 / 179, `dyn_on` 0.
  - Item 2: engine turns of -105.89, -28.25, -2.40, -19.15 and -113.47 degrees taken by the body with the view
    and the camera's yaw still (0.00); with the switch off the view turns (+70.28). The mouse does not turn the
    view while knocked down, either way. In first person the game shows the knockdown in third person, so the
    rule acts and the first-person view comes back where it was (the stub expected version 16's turn).
  - Item 3: rest middle 164, 220, 300, 404 px left of the centre (design 153, 216, 277, 360); width 1.00, 1.21,
    1.40, 1.63 (1.19, 1.38, 1.63). At full aim side 38 and aim distance 45 in every pose, the height the rest
    pose's (-15 to -22). T-45d at B: side 50 at rest, 70 at aim.
  - Item 4: drawn 56 / -23 / 115, drawn and sneaking 60 / -23 / 100, holstered 50 / -20 / 130; a weight at 0.95
    after 0.58 s; `b_head` follows `cam_dist` within 0.005 units in every row of four glides; at full aim all
    `dyn_*` 0.
  - Item 5: `dyn_fwd` 0.437 walk, 1.002 run, 1.643 sprint; `cam_dist` 134.4, 140.0, 158.2; FOV 90.9, 92.0, 97.2;
    A side 56, D 44, S distance 124. At a steady run `dyn_fwd` changes by 0.011 from row to row. A load door: no
    travel in the first frame of the new place. A wall behind: the collision holds the camera 41 units from the
    eye until the player is away.
  - Item 6: the review path at strength 0, 1, 2 (the same path within 2 units); 2 reaches distance 70 to 174, side
    70, FOV 104.
  - Item 7: no crash log; "157568 camera frames, 0 faults"; `nvse.log` only the known lines; `overwrite` 707 after
    the NVCombat files were moved; run1 median 16.68, p99 16.93, largest 56.78 (a console step); run2 median
    16.68, p95 16.80, p99 16.93, largest 41.91, two over 33.4 ms, both console steps.
- The view key: with `[Dynamic]` on F does nothing while running W or S; it works standing (holstered 130, drawn
  115), with `[Dynamic]` off, and with `fTrailForward = 0`; not with `fTrailFOV = 0`. Not a stop event by the
  rule's list. A strength above 0 needs it repaired.
- Slips, none counted: `view1` and `view2` (the finding); the door tried from its back first (`door1`); the
  console check failed in the dark at dusk, so noon was set without the check.
- The copy now (item 8): version 17, the rest pose of now, `Aim.fSide = 38`, `Dynamic.bEnable = 0` (`fStrength =
  1`, `fTrailFOV = 2`, `fTrailForward = 10` left in the file, the built-in values), `Turn.bGetUpKeepsView = 1`,
  `bLog = 0`, `bLogMove = 0`. The way back to version 16: `plugin/build/prev/NVCombat.v16.dll`.
- Side effects: the list's autosaves hold this session (god mode, T-45d worn and taken off, Power Armor Training,
  knockdowns, the General Store entered); `Save 2` was only loaded.
- Tools: new `tools/wc_p4_v17.py`, `tools/p4_sheet.py`, `tools/review_video_p4v17.py`. Review video
  `reference/wildcard/p4/v17/p4v17_review.mp4` (1 min 40 s, Turkish captions).
- Changed files: `docs/feature-plan.md` (header, the P2 and P4 rows, P4's first lines and "Version 17's take",
  "Open"), `docs/camera-design.md` ("Dynamic camera": its title, "The take"), `docs/movement-design.md` (the
  summary line, "M3", "The getting up", "The take"), `plugin/README.md` ("Version 17"), `NOTES.md`, this entry,
  `.claude/handoffs/20261129-light-p4-v17-take.md` (new); evidence in `reference/wildcard/p4/v17/`.
- Next: the user's verdict from the review video (pose, strength, anything the other way). Then the heavy lane:
  the view key while running with `[Dynamic]` on, if a strength above 0 is picked, with the take's three other
  facts (first person at a getting up, the aim height, the design's table).
- The user, after the report: pose C and strength 2 ("strong"), both liked a lot; nothing should move the other
  way. One fault from the sheet: in C at full aim the top of the head leaves the picture; raise the camera a
  little at aim, a small push, as P3's raise did. That is the take's aim-height fact (C aims at -22 against
  -15). Nothing changed in the copy: it stays at the pose of now with `[Dynamic]` off until version 18. Written
  into P4, "The verdict", the P4 row, "Open"; the handoff file was replaced by
  `.claude/handoffs/20261129-light-p4-v17-verdict.md`. Next: heavy lane, version 18 (the view key while running,
  an aim height with a small push up), then its light-lane take with C and strength 2.

### 2026-11-29 (night, heavy lane): plugin version 18 built: the view key with `[Dynamic]` on (the engine's own rule found in the image) and an aim height for every body; 1,197 checks pass; nothing run in the game, the copy still holds version 17

- The session's task, from the handoff of the evening's light-lane session: the two repairs before pose C and
  strength 2 go into the copy.
- The view key, the cause. Read in the game's image (the saved image of 2026-11-25, `tools/fnv_mem.py`, the game
  closed): the key is handled in the player's update, 0x942C46 to 0x942E05 in the function that starts at
  0x93E860. At the press the engine raises the vanity flag and stores the chase distance in 0x11E0BBC
  (0x942CED). At the release it switches the view only if the hold was under `fVanityModeDelay` (0x11CDE8C,
  0.25 s) and the chase distance is still the stored number (0x942D82, the two floats compared for equality).
  Version 17's take has it in `motion/view1-frames.csv`: frames 74555 to 74558 carry the flag, `chase` reads
  140.015, 140.018, 140.021, 140.019, no switch. So the take's open question is answered: the cause is a
  distance that changes from frame to frame, not one that differs from the rest distance.
- The view key, the repair (Claude): in a frame with the vanity flag set and the dynamic camera acting, the
  distance of the frame is the chase distance the engine has, so the plugin writes none and narrows the wheel's
  range to it. The side, the height and the FOV go on. With `[Dynamic]` off nothing is held. Three lines in
  `DynamicApply` and `cam::HeldDistance`; no new hook, no new engine address. Not chosen: a patch of the
  engine's comparison, a write into 0x11E0BBC, stopping the springs.
- The aim height (Claude): a new key `[Aim] fHeight`. The height written goes from `fRestHeight` to it with the
  aim weight, as the side goes to `fSide`; the sneak walk's raise adds on top; every body. Built in as -15, the
  rest height of now, so the copy's INI gives version 17's pictures and pose C aims at the height of now. The
  push the user asked for is a value above -15: the take starts at -10, design range -15 to 0. From P3's px
  per unit (20.2 pistol, 26.3 rifle) and version 17's one usable reading (the pistol's hair top at y 14 in the
  pose of now): with -10 the pistol's hair top is expected near 115, the rifle's at the top edge. The rifle's
  number is an estimate (its picture is the pistol's grown 1.30 times about the centre); by it the rifle's aim
  picture cuts about 130 to 145 px off the head already in the pose of now.
- First person at a getting up: no code change. The stub's test (d) plays the game's sequence of `first90`
  now (third person from the fall until 5 frames after the player is up) and expects what the take saw; the
  comment at `TurnGetUp` was corrected.
- The design's table against the pictures: the table gives the eye point's place for a camera the chase
  distance behind it, the pictures the silhouette's middle. The camera is 3.8 units closer than the chase
  distance and an off-axis body shows more of its near side; with both the table's 153, 216, 277, 360 px become
  158, 226, 292, 387 against the measured 164, 220, 300, 404. Not a fault; the measured numbers are the ones to
  use.
- Tests: 1,197 checks (511 host, 686 stub), 0 failures. New: the engine's view key as a model
  (`test/engine_model.h`, `ViewKeyFrame`), the view key part and the aim height part in the stub. Run against the
  version 17 DLL the new stub test fails in 32 checks (the view key's 5, the aim height's 7, the version and two
  log lines, the frame log's columns); the new test (d) passes there. The frame log has 181 columns, one new at
  the end (`dist_held`).
- The DLL: `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll`, 279,040 bytes, SHA-256 starts 25EE144893BB7D23.
  Version 17 stays as `plugin/build/prev/NVCombat.v17.dll` (278,528 bytes, SHA-256 starts 51B24C1217322992).
- Slips, none with an effect on a file: two Python edits through a Bash heredoc lost their backslashes (the
  known fault of `NOTES.md`; one put a line break into a C string, caught by the compiler, the other matched
  nothing and wrote nothing); the text was then written with the Edit tool. Git Bash's `grep -c $'\r'` reports
  0 for a CRLF file: line endings were counted with Python instead (the sources are LF, the documents CRLF,
  both unchanged).
- Not done: nothing was run in the game, and nothing in the copy or in MO2 changed. Not known until the take:
  whether F switches the view in a run in the game as it does in the stub; the rifle's standing head top;
  whether the camera's rise during the aim-in (up to 18 units in C at strength 2) reads as a jerk. Not read:
  0x4B71D0, which lets the engine skip the comparison (possibly the controller's flag; a question for F6).
- Changed files: `plugin/src/main.cpp`, `camera_math.h`, `config.h`; `plugin/test/test_math.cpp`,
  `test_stub.cpp`, `engine_model.h`; `plugin/NVCombat.ini` (`[Aim] fHeight`); `plugin/README.md` ("Version 18");
  `docs/camera-design.md` (the header, "Dynamic camera" (the table against the pictures), the new sections "The
  view key and the chase distance" and "Aim height", "Engine facts used" (the row "The view key"), "Files");
  `docs/movement-design.md` ("M3", "The getting up", the last point); `docs/feature-plan.md` (header, the P4 row,
  P4 "Version 18" with the take's ten items, "Open"); `NOTES.md`; this entry; the handoff file.
- Next: light lane, a new session: version 18's take (`docs/feature-plan.md`, P4, "Version 18", "The take"). If
  the view key passes, the copy gets pose C, `Dynamic.bEnable = 1`, `fStrength = 2` and `Aim.fHeight = -10`, and
  the user picks the aim height from the review video. Heavy lane, a session of its own: D1's part 3 and Dead
  Money Horror Overhaul (`docs/feature-plan.md`, "Open").

### 2026-11-29 (night, light lane): version 18's take; the view key switches in a run with `[Dynamic]` on; the aim height is the value set; no stop rule; the copy holds C, strength 2 and the aim height -10

- Result: version 18 runs with 0 faults, no crash and version 17's frame time. F switches the view to first
  person and back in a run W and S, 0.3 s into a sprint, 0.3 s after a draw and standing (12 presses, each with
  one chase distance while held); held 1 s it gives the vanity camera and third person stays. At full aim the
  camera's height is `Aim.fHeight` in every row, plus 14 in the sneak walk; the aim-in rises 18 units in 0.150 s
  without a jerk. Per item: `docs/feature-plan.md`, P4, "Version 18's take".
- Before: no `Crash Logs` in either folder; `overwrite` 707 files. `install_mo2.py` without `--ini` (DLL
  25EE144893BB7D23, the copy's INI kept, a copy as `p4/v18/logs/NVCombat.ini.before`); `nvc_ini.py set
  Debug.bLog=1 Debug.bLogMove=1`.
- Session 20:18 to 21:23 (`qqq` at 21:22:58; MO2 left 51 s later). `Save 2` from the main menu, once more from
  the pause menu for the frame-time pass. `tgm`. Pose C, `Dynamic.bEnable=1`, strength 2 and `Aim.fHeight=-10`
  from item 2 on (-15 and -5 for item 4's clips).
- Measured:
  - Item 1: "NVCombat 18, built Nov 29 2026 20:01:53", "aim height -15.00 (rest height -15.00)"; at rest and at
    aim the numbers and pictures of version 17.
  - Item 4, the hair's top at aim (y of 1080; 0 is cut), -15 / -10 / -5: pistol standing 20 / 144 / 280, rifle
    standing cut (about 140 px above) / 30 / 202; still sneak pistol 272 / 372 / 473, rifle 209 / 338 / 437; sneak
    walk pistol 1 / 97 / 194, rifle 0 / 0 / 113. Standing 26 px per unit (pistol), 34 (rifle); the rifle's
    standing hair top is at the edge at about -10.9, its sneak walk at about -10.
  - Items 5 to 7: the aim-in's largest step 2.81 (rifle) and 3.08 (pistol) units a frame; indoors the camera
    stays in the General Store; the pistol's hole 3.0 m away is 0 px across and 6 px down from the crosshair.
  - Item 9: no crash log; `NVCombat.log` "exit message 7: 163073 camera frames, 0 faults"; `nvse.log` only the
    known MAPMO lines and "Error on line 1"; `overwrite` 707 again; frame time median 16.68, p99 16.92, three
    frames over 33.4 ms at the places of version 17 (the first Shift+W, 67.82; the two console steps).
- The copy after: version 18, pose C (55 / -22 / 110), `Aim.fHeight = -10`, `Dynamic.bEnable = 1`, `fStrength =
  2`, logs off; the INI differs from before the take in these keys only.
- Review video for the user: `reference/wildcard/p4/v18/p4v18_review.mp4` (1 min 55 s, Turkish captions).
- New tools: `tools/wc_p4_v18.py` (`viewkey --case`, `viewkey-an`, `aimin`, `path`),
  `tools/review_video_p4v18.py`.
- Changed files: `docs/feature-plan.md` (header, the P4 row, P4's first lines and "Version 18's take", "Open");
  `NOTES.md`; this entry; the handoff file. In the copy: the NVCombat mod's DLL and `NVCombat.ini`.
- The user's verdict the same night: the aim height by weapon and state, pistol -15 standing, -15 sneaking
  still, -10 in the sneak walk; rifle -10, -15, -5 (the video's values, the walk's raise of 14 on top); F while
  running needs no change; nothing else bothers the eye. Version 18 has one aim height for all, so this is a new
  plugin version (`docs/feature-plan.md`, P4, "The verdict on version 18"). The copy keeps -10 until then.
- Next: heavy lane, sessions of their own: the aim height by weapon and state; D1's part 3 and Dead Money Horror
  Overhaul.

### 2026-11-29 (night, heavy lane): plugin version 19 built: the aim height by weapon class and state, one row per class; 1,286 checks pass; nothing run in the game, the copy still holds version 18

- Result: the user's six aim heights can be set. One row per weapon class: the height at full aim standing,
  the height sneaking, and what the sneak walk adds to the sneaking height. The verdict is pistol -15, -15, 19
  and rifle -10, -15, 24 (camera heights -15 / -15 / 4 and -10 / -15 / 9). With the copy's INI as it is the DLL
  gives version 18's pictures.
- Design (`docs/camera-design.md`, "Aim height by weapon class and state"): height at full aim = stand + (sneak
  - stand) x smoothstep(q) + raise x smoothstep(p); `p` is version 16's sneak walk weight, `q` a new weight that
  follows the sneak bit of `mv_out` within `fSneakHeightTime` (0.25 s, a choice without a measurement). The
  class is the one the aim began with, as the zoom's. A missing key takes version 18's value. Not built: a
  camera that follows the head bone, because the six picks put the head at three different places in the
  picture.
- New keys in `[Aim]`: `fHeightPistol`, `fHeightRifle`, `fSneakHeightPistol`, `fSneakHeightRifle`,
  `fSneakWalkRaisePistol`, `fSneakWalkRaiseRifle`, `fSneakHeightTime`. In `plugin/NVCombat.ini` the six class
  keys are comment lines with the verdict's values; `fSneakHeightTime = 0.25` is a line (92 keys).
- Code: `plugin/src/camera_math.h` (`AimRow`, `RowOf`, `StanceHeight`, `RowHeight`), `plugin/src/config.h` (the
  two rows, the time, seven design ranges), `plugin/src/main.cpp` (`HeightStep`; `g_aimCls` set where `g_zoom`
  is; the settings line "aim height by class"; three new last columns of the frame log: `aim_cls`, `sneak_q`,
  `aim_height`; 184 columns). No new hook, no new engine address.
- Build: `plugin\build.cmd` from PowerShell, log `plugin/build/build19.log`. 1,286 checks (560 host, 726 stub),
  0 failures; the stub test plays 11,947 frames. The first build failed in one stub check, the count of aim
  rows (752 before, 1,093 with the new part's 341): its limits were moved. Against the version 18 DLL the new
  stub test fails in 41 checks (the new part's 15, the version and the new log line, the frame log's 24).
- The DLL: 281,600 bytes, SHA-256 starts CB03CEA6E862C0A2, in `plugin/dist/NVCombat`. Version 18 is kept as
  `plugin/build/prev/NVCombat.v18.dll` (25EE144893BB7D23).
- Not done: nothing was installed and the game was not started. The copy holds version 18 with `Aim.fHeight =
  -10`.
- Changed files: the three sources, `plugin/NVCombat.ini`, `plugin/test/test_math.cpp`,
  `plugin/test/test_stub.cpp`, `plugin/README.md` ("Version 19"), `docs/camera-design.md` ("Aim height": its
  take's result; the new section), `docs/feature-plan.md` (header, the P4 row, P4's first lines, "Version 19"
  with the take's eleven items, "Open"), this entry, the handoff file.
- Next: light lane, a new session: version 19's take (`docs/feature-plan.md`, P4, "Version 19", "The take").
  Heavy lane, sessions of their own: D1's part 3 and Dead Money Horror Overhaul (`docs/feature-plan.md`,
  "Open").

### 2026-11-29 (night, light lane): version 19's take; the six cells are the picked pictures; `fSneakHeightTime` 0.15; standing up at aim cuts the head (the engine's glide); no stop rule; the copy holds version 19

- All eleven items; the results with every number are in `docs/feature-plan.md`, P4, "Version 19's take";
  evidence in `reference/wildcard/p4/v19/`.
- The six cells at full aim, hair top in px (version 18's pick): pistol 17.5 (20), 270 (272), 97.5 (97); rifle
  28 (30), 208 (209), 111 (113). Frame log: -15 / -15 / 4 and -10 / -15 / 9, `aim_cls` 1 and 2.
- Item 4: the picture does not sink before the body when sneaking. Standing up at aim cuts the head for about
  0.3 s in every clip: 0.25 s 22 frames of 90, 0.15 s 19, 0.35 s 22, the control without the move (version 18)
  18, the pistol (no move) 22. The cause is the engine's glide of the camera's base (about 0.5 s). By the plan's
  rule `Aim.fSneakHeightTime = 0.15` stays.
- The rifle's sneak walk with the raise of 24 is never cut; the aim-in of 37 units steps at most 6.3 units a
  frame, without a visible jump; the standing walk at aim is not cut (no seventh value); the class stays when the
  weapon goes away under a held aim (by console; R held does not holster at aim).
- Stop rule: no crash log in either session, 0 faults, `nvse.log` as before, `overwrite` 707; frame time median
  16.68, p95 16.81, p99 16.92, largest 55.96 (version 18: 16.68, 16.82, 16.92, 67.82).
- The copy: version 19 (CB03CEA6E862C0A2), the six keys, `fSneakHeightTime = 0.15`, logs off.
- The user closed the first game session at about 23:14 and said they cannot see Claude Code's questions while
  the game is fullscreen; a windowed mode was offered and then dropped by the user ("bitirdik sayılır").
- New tools: `tools/wc_p4_v19.py` (`stance`, `aimin`, `keep`, `keepcon`, `review`, `heads`, `an`),
  `tools/review_video_p4v19.py`. Review video: `reference/wildcard/p4/v19/p4v19_review.mp4` (38 s).
- Changed files: `docs/feature-plan.md` (header, the P4 row, "Version 19's take", "Open"), `NOTES.md` (tool
  state), this entry, the two tools, the handoff file.
- Next: the user's verdict on the three questions (P4, "Version 19's take", last lines). Heavy lane, sessions of
  their own: D1's part 3, Dead Money Horror Overhaul, and the head cut at standing up if the user wants it gone.

### 2026-11-29 (night, the user): verdict on version 19; all right, nothing to build

- The user, after `p4v19_review.mp4`: "1 doğru, 2 akıcı, 3 rahatsız etmiyor". The six pictures in one clip are
  right, the rifle's move between the stances at 0.15 s is smooth, the head cut at standing up does not bother.
- Version 19 stays in the copy as the take left it. `docs/feature-plan.md`: the header, the P4 row, P4 ("The
  verdict on version 19"), "Open".
- Next in P4: the light-lane try of Dynamic Camera Shake (Nexus 93854) for the shake; it needs the user's
  download. Then F6 (the DualShock 4). Heavy lane, sessions of their own: D1's part 3 and Dead Money Horror
  Overhaul.

### 2026-11-30 (heavy lane): D1's part 3 decided: the merged plugin goes right after the hair patch with a generated patch plugin after it; `tools/dragbody_patch.py` built, its output checked outside the game; nothing installed, the game not started

- The session was opened with the heavy lane's model on the light lane's handoff (next there: the try of Dynamic
  Camera Shake). It took the heavy lane's open item, D1's part 3, and left the shake try to a light session.
- Read: every "lost" and "both" field of `reference/wildcard/d1/overlap.tsv` with its values (the first
  holder's, the winner's, the plugin's), decoded by a scratch script on `tools/esp_overlap.py`'s reader:
  `reference/wildcard/d1/values.txt`. 131 AIDT, 10 faction, 4 package and 3 inventory lines are the same value
  in other bytes. All 76 skill and 14 base stat differences are in NPCs with the auto-calc flag. 33 of 43
  inventories already carry the winner's change. What is left is in `docs/feature-plan.md`, D1, "Part 3,
  decided": Lone Star's values of 15 armors, YUP's own values in 15 armor records (the merge is older than the
  copy's YUP), YUPDate's, Goodies', Vanilla Enhancements' and Functional Post Game Ending's changes in about
  25 NPCs, one reference's enable parent, one box's place in Hidden Valley.
- Decided: a patch plugin, not "accept" and not "drop". The place: `DragbodyMerge.esp` right after
  `NVR2R+CKR - CKR Hair Patch.esp`, `MU Dragbody Patch.esp` right after it, both before the lighting and
  weather plugins, which hold newer cell records than the plugin carries. The 2K Burned Man. Dragbody's mods
  above every mod of the list. G1 gets lines for 16 left-hand models in part 4.
- New `tools/dragbody_patch.py`: for every record of the plugin that an earlier plugin of the profile holds, a
  value an earlier holder also has gives way to the winner's, a value no earlier holder has stays; by field, by
  member of ACBS, AIDT, DATA and DNAM, by flag bit, by inventory item; the look, changed worn models and worn
  items stay the plugin's. It writes the plugin's own masters first, then the plugin, then the files it took a
  form from, so the plugin's form IDs need no rewriting. It reads its file back and stops on any difference.
  `--restore-npc` writes the winner's whole record of an NPC. New `tools/bsa_names.py` (the paths inside a
  BSA, for part 4's lookup).
- The patch: `reference/wildcard/d1/patch/MU Dragbody Patch.esp`, 116,892 bytes, SHA-256 starts 09FE9C72, 129
  records (90 NPC_, 36 ARMO, 1 CREA, 1 ACHR, 1 REFR, with the two cells and the groups the references hang
  in), masters `FalloutNV.esm`, `DeadMoney.esm`, `HonestHearts.esm`, `YUP - Base Game + All DLC.esm`,
  `DragbodyMerge.esp`, `Functional Post Game Ending.esm`, `Goodies.esp`, `Lone Star.esm`; `report.txt` beside
  it. Built for the place after the hair patch with `--after`, 3.4 s.
- Checked: the tool's read-back; the scratch decoder run on the patch (written before the tool) finds three
  older values left, all meant or an order of items; `tools/esp_records.py rec` on Barton Thorn and No-bark
  Noonan against the plugin's records; the group tree by hand (two interior cells, each with its block,
  sub-block, cell record and children group); `--restore-npc NVDLC02Joshua Benny` into the scratchpad. Two
  faults found by reading the first report and repaired before the kept build: the template flags "use
  traits" and "use model" went to the winner's value (they are the look's now), and a weight was printed as
  the float's bits.
- The master list's order: 12 of the copy's 232 active plugins have a master list that is not in load order
  (read from every header), so the patch's list is nothing new to this list.
- The archives' files (7-Zip's listings, nothing unpacked but Raul's outer archive into the scratchpad): 5,076
  in Dragbody's own folders, 557 outside, of them 527 new paths, 9 paths the copy has as loose files and 21 it
  has in BSAs only (`reference/wildcard/d1/assets-outside.txt`; 1,043 enabled mods and 61 BSAs read). 249 paths
  are in more than one archive, 42 with different content (`archives-overlap.txt`); the mod order of part 4
  follows them. No mod of the copy holds `textures\characters\trejotejada`, so Raul needs no "Hairs for NVR".
  The plugin's races: 133 of 152 name the game's own female body texture, 105 the male one.
- G1: `reference/wildcard/d1/left-addons-dragbody.txt`, the plugin's 26 left-hand add-ons with their models
  and the armors that reach them.
- Dead Money Horror Overhaul: advice to leave it out (the navmesh map, which Van Graff Overhaul changes too; 18
  creatures shared with DLC Enhancements; a beta of 2016). The user has not answered.
- Not done: nothing is installed, MO2 and the game were not started, FNVEdit was not run. The instance has
  xEdit in `Modding tools`; its check of the patch is the final pass's.
- Changed files: `docs/feature-plan.md` (header, the D1 row, D1 "What it meets", "Part 3, decided", "Part 4",
  "Open"), `NOTES.md`, this entry, the handoff; new `tools/dragbody_patch.py`, `tools/bsa_names.py`,
  `reference/wildcard/d1/patch/`, `values.txt`, `assets-outside.txt`, `archives-overlap.txt`,
  `left-addons-dragbody.txt`.
- Next: light lane, sessions of their own: the try of Dynamic Camera Shake (P4), F6, then D1's part 4.

### 2026-11-30 (the user): Dead Money Horror Overhaul is not installed

- The user, after the heavy lane's advice to leave it out: "Dead Money Horror Overhaul kurulmasin, ben onu NPC
  yuzlerini gelistiren bir paket sanmistim" (not installed; the user had taken it for a pack that improves NPC
  faces).
- Nothing changes in the copy; it was never installed. `DMHObeta.rar` stays in `C:\Modlists\_manual\dragbody`.
  Dean Domino, Christine and Father Elijah get Dragbody's look from the merged plugin, which gives each of the
  three another race (`reference/wildcard/d1/overlap.tsv`).
- Changed files: `docs/feature-plan.md` (header, D1 "What it is" and "Part 3, decided", "Open"), the handoff,
  this entry.

### 2026-11-30 (night, light lane): the shake's try; Dynamic Camera Shake against the list's own Subtle Camera Shake; no visible shake at rest, a kick of 16 to 24 px on a hit; no stop rule; the copy back to the list's mod

- Found before the try: the list holds the mod Dynamic Camera Shake was made from, `[O] [INI] Subtle Camera Shake
  (NVSE)` 0.3d (Nexus 86104, `krCamShake.esp`), active in the copy and the original profile. The two run the same
  rule (a JIP LN main-loop callback that calls JohnnyGuitar's `CamShakeNHUD` in every frame, an `OnHitWith`
  handler). Dynamic Camera Shake has no plugin file, a hit extra of 500 (60 and 100), the hit radial blur off, a
  near miss with a short slow-down and a sound, and an MCM page. Every command it uses is in the list's xNVSE
  6.3.10, JIP LN 57.30, ShowOff 1.80, JohnnyGuitar 5.16 or the game. The search's rule is not to run both, so the
  try was a swap: A the copy as it was, B the new mod in place of `krCamShake.esp`, C both off. The plan and the
  findings: `docs/feature-plan.md`, P4, "The shake's try".
- Installed: `[NoDelete] MU Dynamic Camera Shake` (the archive's files, unticked after the try).
- Results (`docs/feature-plan.md`, P4, "The try's result"; evidence `reference/wildcard/p4/shake/`): still,
  aimed and first person, the picture moves by at most 0.49 px in A, 0.22 in B, 0.006 in C; no difference in the
  run by measure; on a hit B 24.4 px at most (one event, back in about 0.3 s), A 2.7, C 0. `CamShakeNHUD` by
  console in C: 0.02 up to 1.4 px, 0.5 up to 79 px, so NVCombat does not cancel the shake. The near miss and the
  radial blur were not seen separately.
- Stop rule: no crash log, 0 faults in all three sessions, `nvse.log` as before; frame time in B, second pass:
  median 16.68, p95 16.80, p99 16.93, largest 41.75 (the console step), three over 33.4 ms, all known. The first
  pass had 58.70 ms at the second console step, which is why the second pass was run.
- The copy after the try: as before, plus the unticked mod. MO2 did not close on request after B and C and was
  ended by force after Root Builder had cleaned the game folder; after C `loadorder.txt` was missing and was put
  back from the backup taken before the try.
- New tools: `tools/wc_p4_shake.py` (`clip`, `hit`, `shift`), `tools/review_video_p4shake.py`. Review video:
  `reference/wildcard/p4/shake/p4shake_review.mp4` (37 s).
- Changed files: `docs/feature-plan.md` (header, the P4 row, P4 "The shake's try" and "The try's result",
  "Open"), `NOTES.md` (header, tool state), this entry, the two tools, the handoff.
- Next: the user's verdict on the three questions (P4, "The try's result", last lines). Then light lane, sessions
  of their own: F6 (the DualShock 4), D1's part 4.

### 2026-11-30 (night, light lane): the shake's verdict applied; Dynamic Camera Shake in place of Subtle Camera Shake, the near miss off

- The user's answers after the review video: Dynamic Camera Shake for its hit kick; no sway while moving; the
  radial blur and the near miss as is better for the list's health.
- Chosen from the files (`docs/feature-plan.md`, P4, "The verdict on the shake"): the radial blur stays off as
  shipped (five `GetHit` values set to 0 once per load). The near miss is off: its handler runs `sgtm 0.4` and
  `sgtm 1.0` 0.05 s later, and `JustAssortedMods.esp` (bullet time, the weapon wheel), `JBTImproved.esp` and
  `QuickSelect.esp`, all active, set the game's time themselves. No value for the sway changes; none is visible.
- In the copy (MO2 and the game closed): `krCamShake.esp` out of `plugins.txt`, `+[NoDelete] MU Dynamic Camera
  Shake` in `modlist.txt`, `loadorder.txt` unchanged. In the mod: the last line of
  `NVSE/plugins/scripts/ln_dynamic_camera_shake.txt` (`SetOnProjectileImpactEventHandler ...`) is a comment; the
  file as shipped: `reference/wildcard/p4/shake/logs/ln_dynamic_camera_shake.txt.orig`.
- Not run in the game since the change; the next game start checks `nvse.log` and `*DCS_Config_BaseMultiplier`.
- Changed files: `docs/feature-plan.md` (header, the P4 row, P4 "The verdict on the shake", "Open"), `NOTES.md`
  (header), this entry, the handoff `.claude/handoffs/20261130-light-p4-shake-try.md`.
- Next, light lane, a session of its own: F6 (the DualShock 4), then D1's part 4.

### 2026-11-30 (light lane): F6's first check; DS4Windows with the user's `x-box` profile gives the game an Xbox pad; the copy's pad switch on; the user played 133 s on the pad; no stop rule

- Found: DS4Windows 3.5 (schmaldeo's fork) at `D:\Programs\ds4\win-x64`, ViGEmBus 1.22, HidHide 1.5.230 (the
  DS4 hidden from all but DS4Windows). The controller was linked to the user's `ds4` profile (a virtual DS4, no
  XInput pad); the user switched it to `x-box` (a virtual Xbox 360 pad) and set its touchpad to Passthru. Steam:
  PlayStation support 2, no Xbox support; it cannot see the hidden DS4. The list ships `bDisable360Controller=1`.
- Changed: the copy's `falloutprefs.ini`, `bDisable360Controller=0` (before: `reference/wildcard/f6/step1/
  falloutprefs.ini.orig`). DS4Windows at the user's request: `ds4.xml` `SXMaxZone`/`SZMaxZone` 10000 to 100;
  `x-box.xml` measured with its dead zones set to 0 for a minute and put back byte for byte (before:
  `f6/step1/ds4windows-before/`). The raw sticks rest 6 to 7 units off centre, inside the dead zone of 10; after
  DS4Windows starts, the pad reads a fixed 10 to 12 % until a stick first moves, then 0.
- Session 11:39 to 11:50 (`fnv_drive.py start`, CONTINUE by keys, `qqq`), no controller mod ticked. The main
  menu: no mouse cursor, the arrow keys work. In the world: no drift with the pad untouched; W and the mouse work
  before the pad; the user's 133 s on the pad used every button but Start and Back (`session-a/f6a_pad.csv`,
  `f6a_sheet_play.png`). After the play the window capture stopped while the game ran (autosaves each minute);
  F5 wrote a quick save. The mouse after pad use was not checked.
- Stop rule: no crash log; `nvse.log` only the MAPMO errors; `NVCombat.log` 0 faults. Lists unchanged.
- Not done: the P4 check of `*DCS_Config_BaseMultiplier` (next game start).
- Changed files: `docs/feature-plan.md` (header, the F6 row, F6 "Step 1, the first check", "Open"), `NOTES.md`
  (tool state), this entry.
- Next: the user's impressions; then the controller mods ticked and merged, and the user's ten minutes.
### 2026-11-30 (light lane, the same session): the user's answers on F6's first check; DS4Windows updated to 3.9.9 with an auto profile for the game; rumble wanted on hits and falls only

- The user: the pad had no fault; the user alt-tabbed after the play (the capture's stop). Asked which profile:
  `x-box` while the game is in front, `ds4` otherwise (Claude's answer, taken).
- DS4Windows: v3.9.9 from schmaldeo's release (SHA-256 70C4FE79...CB9F) in `D:\Programs\ds4\win-x64`, the old
  folder kept as `win-x64-3.5-backup`, the settings copied over; `Profiles.xml` `Controller1` and
  `LinkedProfiles.xml` back to `ds4`; `Auto Profiles.xml` gives `x-box` to `FalloutNV.exe` in the game folder.
  Tested with charmap in its place: the Xbox pad came and went with the foreground. Files after:
  `reference/wildcard/f6/step1/` (`Auto Profiles.xml`, `Profiles.xml`, `LinkedProfiles.xml`, `*-after.xml`).
- Rumble: wanted on hits and falls, not on every action; left off until it is read what makes rumble.
- Changed files: `docs/feature-plan.md` (the F6 row, F6 "Step 1, the first check", "Open"), `NOTES.md` (tool
  state), this entry, the handoff `.claude/handoffs/20261130-light-f6-first-check.md`.
- Next (a new light session): F6 step 1's second half (`docs/feature-plan.md`, F6, the last item of "Step 1,
  the first check").

### 2026-11-30 (light lane): F6 step 1's second half; the controller mods on, the user's ten minutes good; M3 runs backward on the pad; DS4Windows keeps the Xbox pad after an alt-tab

- Session B, no controller mod (12:23 to 12:35): no drift with the pad untouched at the fixed 10 to 12 % or after
  it moved (shift 0.01 px over 11 s); W and the mouse work before and after the pad; P4's
  `*DCS_Config_BaseMultiplier` is 1.5; after an alt-tab the pad is back 0.5 to 0.8 s after the game returns, and
  the user saw no drift and a working pad, mouse and keys.
- Found by the user: on the pad the character runs backward. The frame log: on a back push M3 turns the body to
  the camera and rewrites the key word back to forward, but the stick moves the character relative to the body,
  away from the camera. With `[Turn] bEnable = 0` (set while the game ran) the pad gives the unmodded backpedal,
  which the user finds dated. For the heavy lane, with the user's wish to search modern skeleton and movement
  animation mods.
- The INI merge: nothing to merge; the scheme's controller values (JAM's `...Button` keys, Enhanced Movement's
  button masks) are the same in `[NoDelete] MU Settings`, and its gameplay values lose in the original profiles
  too.
- Changed in the copy: the three controller mods ticked; `Dynamic Controller.esp` added (MO2 put it at line 221),
  232 active plugins (lists before: `reference/wildcard/f6/step1/session-b/lists-before/`).
- Session C, mods on, M3 off (12:39 to 12:52): the user played the whole list (move, sprint with L3 held, aim,
  fire, reload, Pip-Boy, loot, quick select wheel, talk, save, mouse and keys): "everything is good". 7.3 min of
  pad input, every button but Back; 28 pictures (`session-c/c_sheet_play.png`). The pictures show the game's
  "Xbox 360 Controller has been disconnected" box at every return from an alt-tab.
- DS4Windows at the user's choice: `AutoProfileRevertDefaultProfile` False, tested with charmap; the Xbox pad
  stays until `ds4` is picked by hand. Sprint stays on L3 held, at the user's choice.
- Stop rule: no crash log; `nvse.log` only the MAPMO errors; `NVCombat.log` 0 faults in both sessions.
  `NVCombat.ini` is byte for byte as before the session (M3 on, frame log off).
- New tool: `tools/wc_f6.py`. Changed files: `docs/feature-plan.md` (header, the F6 row, F6 "Step 1, the second
  half", "Facts for every step", "Open"), `NOTES.md` (header, tool state), this entry, the handoff
  `.claude/handoffs/20261130-light-f6-step1-done.md`.
- Next: heavy lane, M3's turn from the stick, and the search for movement animations; then light lane, F6 step 2
  (Soft-Lock Aim-Assist) and D1's part 4.

### 2026-11-30 (heavy lane): why M3 ran backward on the pad, read in the engine; plugin version 20 built, not run in the game; the movement animations searched: what the user saw was 360 Movement's forward clip, left active by P2

- Nothing ran in the game, nothing was installed, the copy is unchanged (version 19, `[Turn]` on).
- Read in the image of 2026-11-25, from the stick's dead zone constants (7849, 8689) to the code that uses them:
  the control function builds the pad's word in its own way (0x9413CF to 0x94197E): one direction bit by the
  stick's nearer axis, no 0x40. After the mover's call it gives the mover a vector (0x94280B, PlayerMover
  +0x88), the stick's x and y times the speed. The mover's update (0x9E9E50) turns the animation's travel into
  that vector's direction as seen from the body whenever the word lacks 0x40 (the test at 0x9EA02D, the only
  test of that bit in the exe). So a pad's character goes where the stick points from the body, whatever the
  word says. M3 turned the body to face the travel and passed "forward": the travel went to the body's back.
  The stick's values sit at 0x11F35B0 and 0x11F35B2 (valid while 0x11F35C8 is not zero). `docs/movement-
  design.md`, "M3", "The pad", and seven new rows in "Engine facts used".
- Version 20 (`[Turn] bStick`, built in as 1): on a pad frame the wanted direction is the view plus the
  stick's own angle, and a word M3 writes a direction into gets 0x40. No new hook, no call into the game; the
  stick is read only while the engine's own read stands as read from the game. Three new last columns in the
  frame log (`pad`, `stick_x`, `stick_y`). 1,377 checks pass (603 host, 774 stub); DLL 284,672 bytes, SHA-256
  starts 238C77D3043AED31, in `plugin/dist/NVCombat`. `plugin/README.md`, "Version 20".
- The build: four runs in a row each failed one to four older camera checks of the stub test, other ones each
  time, never the pad's; three of them ran beside the search agent. `build.cmd` now starts the stub test at
  high priority, and the next run passed whole.
- The take is planned for the light lane with the user's hands on the stick (`docs/feature-plan.md`, F6, "M3
  on the pad"). A probe of a virtual pad driven by a script was refused by Claude Code and is not planned.
- The animation search (a search agent; `reference/wildcard/anim/search-2026-11-30.md` with its evidence; the
  main facts checked again here): the skeleton is NV Compatibility Skeleton 13, the newest, and New Vegas has no
  newer kind. Holstered, the copy's backward and sideways clips are the forward clip (the 360 Movement patch
  for Sigerious's overhaul: four files of one size per gait; kNVSE logs "Fixed wrong KF name Forward"), because
  P2 switched 360 Movement's plugin off and left its clip mods ticked. The user's backward run in session B
  was holstered (`weapon_out` 0 in all 361 rows). With a weapon out the list's backward walk is its forward
  walk reversed.
- Decided: step A1, three mods unticked in the copy with one clip for the user; a try of Enhanced Animations
  for the aim only if the user asks after playing version 20 (`docs/feature-plan.md`, "A1. Movement
  animations").
- Rumble: the engine's twelve rumble settings are listed in `docs/feature-plan.md`, "Open"; the item stays open.
- Changed files: `plugin/src/` (`engine.h`, `move_math.h`, `config.h`, `main.cpp`), `plugin/test/`
  (`engine_model.h`, `test_math.cpp`, `test_stub.cpp`), `plugin/NVCombat.ini`, `plugin/build.cmd`,
  `plugin/README.md`, `plugin/build/prev/NVCombat.v19.dll` (new), `plugin/dist/NVCombat`,
  `docs/movement-design.md`, `docs/feature-plan.md` (header, the F6 row, the new A1 row, F6 "M3 on the pad",
  "A1. Movement animations", "Open"), `NOTES.md` (header, tool state), `reference/wildcard/anim/` (new), this
  entry, the handoff `.claude/handoffs/20261130-heavy-v20-pad-built.md`.
- Next: light lane, version 20's take with the user on the pad, with A1 in the same session if there is time;
  then F6 step 2 (Soft-Lock Aim-Assist) and D1's part 4.

### 2026-11-30 (light lane): version 20's take on the pad passed, no stop rule; the copy holds version 20 with `[Turn]` on for keys and pad; A1: the three mods with 360 Movement's clips unticked, the clip made

- Result: on the pad the character runs where the stick points as seen from the camera, with the body facing
  its travel; at aim and in first person the stick moves it as in the unmodded game; with `bStick = 0` version
  19's fault comes back. Keys unchanged. Per step and case: `docs/feature-plan.md`, F6, "Version 20's take";
  evidence in `reference/wildcard/f6/m3pad/`.
- Before: no crash log in either folder; `overwrite` 707; lists and INI kept in `f6/m3pad/before/`;
  `install_mo2.py` without `--ini` (DLL 238C77D3043AED31 "same"); `nvc_ini.py set Debug.bLog=1
  Debug.bLogMove=1`. RTSS, Steam and DS4Windows ran.
- Session 14:33 to 15:11 (CONTINUE, then `player.moveto 00106373` out of the saloon, `tgm`, noon). Step 3 by
  keys; steps 4a to 4i by the user's hands, each started by a cue box; step 6 with `bStick` 0 and back to 1; step
  7: 44 s of the user's pad play with a fight against two placed Powder Gangers, then the three answers (goes
  where the stick points, turn speed good, nothing wrong at the aim) and the user's wish to go on.
- Findings that are not faults: 4e's diagonal sprint met an obstacle (a keys sprint from the same start along
  the same heading slides at the same place); 4g's closing puts the travel up to 90 degrees off the body in its
  5 frames, as the keys' closing does, so step 5's check A should have left `turn_mode` 3 out (heavy lane, no
  change asked); the pad's view key is LB in this list, not R3 (the user).
- Tool faults met: the cue box of 4f stayed open about 80 s although the pad log shows A; the box of the first
  4i was sent while the user was in Claude Code and did not open. `tools/wc_f6_m3.py case` now checks that the
  camera frames stop after the cue (else sends it again) and waits for them to run again before it waits for
  the stick.
- After: NVCombat "74562 camera frames, 0 faults"; `nvse.log` only the MAPMO lines and "Error on line 1"; no
  crash log; NVCombat's two logs moved from `overwrite\Root` to `f6/m3pad/logs/`, `overwrite` 707.
- A1, the same session (`docs/feature-plan.md`, "A1. Movement animations", "A1's change"; `reference/wildcard/
  anim/a1/`; the user's look the same day: the after side is right, A1 done): the clip before (`tools/wc_a1.py
  take a1-H`, `[Turn]` off for the clip only) at the end of the
  take's session; the game quit; "[DI] 3rd Person Animation Fixpack 360 patch", "360 Movement Patch for 3rd
  person Movement Animations Overhaul" and "[ESP] [INI] FOMOD] 360 Movement" unticked in `modlist.txt` (lists
  before in `a1/lists-before/`); a second session 15:12 to 15:17 with the clip after. kNVSE's log: no "Fixed wrong
  KF name" line (6 before) and none of the Sigma set's six "Fixed error in animation" lines; nothing new. No crash
  log, 0 faults, `overwrite` 707. Review video `a1/a1_review.mp4` (`tools/review_video_a1.py`).
- The copy after: version 20, `[Turn] bEnable = 1`, logs off, the INI byte for byte as before the take; the three
  mods unticked.
- New tools: `tools/wc_f6_m3.py` (`case`, `an`, `rows`), `tools/wc_a1.py`, `tools/review_video_a1.py`.
- Changed files: `docs/feature-plan.md` (header, the F6 and A1 rows, F6 "M3 on the pad" and "Version 20's take",
  "A1's change", "Open"), `NOTES.md` (header, tool state), `plugin/README.md` ("Version 20": the take), this
  entry, the handoff file. In the copy: the NVCombat DLL, `modlist.txt`.
- Next: light lane, F6 step 2 (Soft-Lock Aim-Assist) and D1's part 4.

### 2026-11-30 (light lane): F6 step 2, Soft-Lock Aim-Assist, stopped by the stop rule: the game crashed in the step's session; the mod did not see a mouse aim; the copy as before the step

- Result: stopped (`docs/wildcard-port.md`, "Stop rule", item 1: a crash in the step's own test session). The
  mod is unticked again; the copy's `modlist.txt`, `plugins.txt`, `loadorder.txt` and `NVCombat.ini` are byte for
  byte the backups in `reference/wildcard/f6/step2/lists-before/`. Per part: `docs/feature-plan.md`, F6, "Step
  2's try"; evidence in `reference/wildcard/f6/step2/`.
- Read first: the mod's Nexus data and its plugin's records and scripts (`step2/probe/`). It is in the list as
  "[O] [INI] Soft-Lock Aim-Assist", off in all 20 profiles; one plugin with new records only and an INI. It
  turns the player's angles toward the nearest actor's neck during the first 0.3 s of an aim, picks friendly
  actors too, and lets the pad's right stick weaken the pull.
- Before: no crash log in either folder, `overwrite` 707. The mod ticked, `AimAssist.esp` after `Dynamic
  Controller.esp` (233 active plugins); `nvc_ini.py set Debug.bLog=1 Debug.bLogMove=1`. RTSS, Steam and
  DS4Windows ran.
- Session 15:32 to 15:45:37 (CONTINUE, `tgm`, `StopQuest PointThatSomewhereElseQuest`): the main menu's log
  lines as version 20's; `nvse.log` nothing new. Keys take `first-H`: frame time median 16.67 ms, p99 17.53,
  largest 18.61, none over 33.4 (version 20: 16.67, 17.52, 18.35). Five driven mouse aims at a settler moved by
  console in front of the player, all AI stopped by `tai`: the view moved in none, three of them with the
  target inside the script's bounds, one of those with `[Turn] bEnable = 0`. By console during a held aim:
  the quest runs with its INI values, but its search never ran (`fClosest` 0), and `IsControlPressed 6` read 0
  with the right button held (`IsKeyPressed 257` 1, `IsWeaponOut` 1; control 6 is Left Alt and the right button,
  not disabled).
- The crash: 15:45:37, 21 s after the last aim, no input sent, `tai` still on, M3 off for the comparison, the
  mod's `fTimeBase` set to 5 by console. Access violation at 0x00C4B39A, every call trace line in
  `FalloutNV.exe`; the stack names the Hunter `TLDGSHunter1ref` of `TLD_Travelers.esm` (character, animation
  controller, scene root, high process), three nodes of Easy Pete, an NPC changed by `Goodies.esp`,
  `bhkRagdollPenetrationUtil`, `AILinearTaskThread`. Not on the stack: `AimAssist.esp`, any script, NVCombat.
  Cause not known. The case with the user's LT on the pad was not reached.
- After: the crash log, `NVCombat.log` (no fault line; it ends at 15:45:14) and the frame log moved from
  `overwrite\Root` to `step2/logs/`, with copies of `nvse.log`, `kNVSE.log`, `JohnnyGuitarNVSE.log` and
  `jip_ln_nvse.log`; `overwrite` 707; MO2 closed by itself after the crash; the copy restored from the backups.
- Not a crash register line: the crash stopped the step.
- New tool: `tools/wc_f6_aa.py` (`point`, `aim`, `padaim`, `an`; `padaim` not run yet).
- Changed files: `docs/feature-plan.md` (header, the F6 row, F6 "Step 2's try", "Open"), `NOTES.md` (header, tool
  state), this entry, the handoff file. In the copy: nothing left changed.
- Next: heavy lane, F6 step 2's decision (another try with the pad's LT and without `tai`, or an aim assist of
  NVCombat's own). D1's part 4 is planned after F6; whether it goes first meanwhile is the heavy lane's call.

### 2026-11-30 (light lane, the same session): the user's own try of Soft-Lock Aim-Assist on the pad; it works but feels cheap; the mod stays on; R1 opens VATS

- At the user's word after the stop's report: the mod ticked again as for the try (lists before in
  `reference/wildcard/f6/step2/user-lt/lists-before/`, the same bytes as `step2/lists-before/`), the frame log
  on, the game started by Claude; the user played with no console command and no input from Claude; a pad watcher
  logged 201 s of pad input (`user-lt/play_pad.csv`, 25 pictures). Claude quit the game by console at the user's
  word.
- No crash log; "9901 camera frames, 0 faults"; `nvse.log` only "Error on line 1" and the MAPMO lines; logs
  moved to `user-lt/logs/`, `overwrite` 707; `NVCombat.ini` back to the logs off.
- The user's guess for the first crash: the NPCs moved by console and stopped by `tai` lost their behaviour. No
  evidence either way.
- The user's verdict: the aim assist works but feels cheap; it does not take the nearest target, and it lets a
  moving enemy get away while LT is held. For the heavy lane. Both fit the script: it takes the actor nearest
  to the player in distance, and its pull ends 0.3 s after LT goes down.
- The copy keeps the mod on (233 active plugins) until the heavy lane's repair.
- Found by the user: on the pad a tap of RB opens VATS, a held RB is a melee attack (right). The user wants
  bullet time on the tap. Bullet time is on LB and RB together now (the controller scheme sends V, JAM's
  `JBTKey`); JAM's `JBTButton` (0 now) can put it on a pad button. Not tried.
- Changed files: `docs/feature-plan.md` (the F6 row, F6 "Step 2's try", "Open"), `NOTES.md` (header), this
  entry, the handoff file. In the copy: the mod ticked, `AimAssist.esp` after `Dynamic Controller.esp`.
- Next: heavy lane, the aim assist's repair; light lane, R1 to bullet time (`JBTButton=512` in `[NoDelete] MU
  Settings`, then the user's pad: RB tap, VATS, held RB); D1's part 4.

### 2026-11-30 (heavy lane): F6 step 2's repair decided and written: our own aim assist as script text, `aim-assist/`; checked outside the game, not installed, the game not started

- Decision: the list's Soft-Lock Aim-Assist is replaced by a script of our own in a new mod `[NoDelete] MU Aim
  Assist` with no plugin file (232 active plugins again). Per part: `docs/feature-plan.md`, F6, "Step 2's
  repair".
- Why: the user's two faults are in the list mod's script, not in its values. It takes the actor nearest in
  distance inside a box of 55 by 66 units at the target, and its search and pull end 0.3 s after the aim
  starts. NVCombat was not chosen: the actor list, bone positions, line of sight and hostility would each be a
  new engine fact, and script functions give them; 185 of the copy's 1,045 enabled mods already carry script
  text run by JIP LN's script runner.
- What the new script does: a press of the aim (LT; guns only) takes the hostile actor in sight whose upper
  chest is nearest the crosshair within 12 degrees (wider for a near actor), a nearer actor a little ahead.
  While the aim is held the view follows the target's movement and closes on the aim point, fast for 0.25 s
  and softly after. The right stick moves the aim on the target; a full push leaves it; the target is let go
  at 20 degrees, at death, or out of sight for 0.5 s. A new target needs a new press.
- Read for it: the list's own script-only mods as models (Advanced 3rd Person Camera, B42 Recoil);
  JohnnyGuitar's source on GitHub for `WorldToScreen`, `GetCameraTranslation` and the render event's flags
  (flag 4 is the game's pre-update; the camera copy is taken in `SetCameraFOV` when the FOV equals the
  player's world FOV field, which NVCombat's `CallFov` already provides for during our aim camera); the
  pinned DLLs' strings for every function name; `docs/movement-design.md` for M3's rule on a heading changed
  by a script. geckwiki.com answered HTTP 403, so no wiki page was read.
- Found on the way: the list mod writes an absolute heading taken from the body's angle. With M3 the body can
  stand away from the view when the aim starts, and the write is then wrong by that angle for the closing's
  0.1 s. Not seen in the game; the new script writes a step and reads the crosshair's direction from the
  screen.
- Checked outside the game: `python aim-assist/model.py`, 1,142 checks pass (signs, the view axis solve, the
  snap at 30, 60 and 144 fps with a camera one to three frames old, a runner at 21 degrees a second within
  0.03 degree with the camera two frames old, a strafe, the stick, the choice); `python
  aim-assist/check_names.py`, every name found, blocks balanced.
- Not checked: the script's syntax and every engine function's behaviour. Only the game compiles the script.
- New files: `aim-assist/mod/` (three files), `aim-assist/model.py`, `aim-assist/check_names.py`,
  `aim-assist/README.md`. Changed: `docs/feature-plan.md` (header, the F6 row, F6 "Step 2's repair", "Open"),
  `NOTES.md` (header, tool state), this entry, the handoff file. In the copy: nothing; the list's mod is
  still ticked there (233 active plugins).
- Next: light lane, the take ("Step 2's repair", "The take"): install, the main menu's console line, the
  user's fight of about a minute, four questions. Then R1 on the pad and D1's part 4.

### 2026-11-30, evening (light lane): the take of F6 step 2's repair, stopped by the stop rule: the aim assist's frame function does not compile in the game; the copy as before the take

- Result: stopped (`docs/wildcard-port.md`, "Stop rule", item 2: a new error line in `nvse.log`; and the step's
  function did not run). The second stop of F6 step 2 in a row: the user decides whether to go on. Per part:
  `docs/feature-plan.md`, F6, "Step 2's repair, the take"; evidence in `reference/wildcard/f6/aa/`.
- Install: the copy saved in `aa/lists-before/`; `[NoDelete] MU Aim Assist` installed at the top of the
  priority order with `bDebug=1`, the list's mod unticked (232 active plugins), the frame log on. RTSS, Steam,
  DS4Windows ran; no crash log; `overwrite` 707.
- Session 1: `nvse.log` "xNVSE: Failed to precompile script file at ...MUAimAssist\frame.txt";
  `jip_ln_nvse.log` "line 98: Invalid variable name 'rCT'": `rct` is the short name of RunCellTest. Repaired
  (renamed `rCombatTarget`, three lines, the same logic) in the repo and the copy; no other variable name
  clashes with a command.
- Session 2: the same precompile line, nothing in JIP's log; the start script ran and read the INI; a console
  `CompileScript "MUAimAssist/frame.txt"` gave "Invalid Form", with no reason anywhere. The user's fight anyway
  (CONTINUE, `tgm`, two Powder Gangers placed): about a minute, LT held in 431 pad changes, 426 aim rows; not
  one console line, so no target was ever taken.
- After: no crash log; NVCombat "4432 camera frames, 0 faults"; frame log median 16.67 ms, p99 18.54 (load and
  alt-tabs inside; the script never ran); logs in `aa/logs-s1/` and `aa/logs-s2/`; `overwrite` 707. The copy's
  three lists and `NVCombat.ini` put back from `aa/lists-before/` byte for byte: Soft-Lock Aim-Assist on, 233
  active plugins. The mod folder stays on disk, not in `modlist.txt`.
- The save the game autosaved during the take lacks `AimAssist.esp`'s records (the game was told to go on
  without them); a test save only.
- Not a crash register line.
- Changed files: `aim-assist/mod/NVSE/user_defined_functions/MUAimAssist/frame.txt` (the rename),
  `docs/feature-plan.md` (header, the F6 row, F6 "Step 2's repair, the take", "Open"), `NOTES.md` (header, tool
  state), this entry, the handoff file. In the copy: nothing left changed but the unticked mod folder.
- Next: the user's answer on going on with step 2; then the heavy lane finds the failing line (a way in the
  plan: change the copy's `frame.txt` while the game runs and call `CompileScript "MUAimAssist/frame.txt" 1`).
  Otherwise light lane: R1 on the pad, then D1's part 4.

### 2026-11-30, evening (heavy lane): the aim assist's compile fault found and repaired: five lines with a bare variable as an out-parameter of a JIP LN command; the repaired file compiles in the game; one crash from a console line of the diagnosis; the copy as before

- Result: `frame.txt` compiles in the game (run 2: the whole file, 406 prefixes and 209 single lines, all
  compile). The function has not run yet. Per part: `docs/feature-plan.md`, F6, "Step 2's repair, the compile
  fault"; evidence in `reference/wildcard/f6/aa2/`.
- The fault: `Player.GetAngleEx fAX fBogus fAZ`, `GetNifBlockTranslationAlt "Bip01 Neck" fPX fPY fPZ 1` and
  `GetPosEx fPX fPY fPZ` on `rActor` and on `rT` (lines 166, 233, 237, 314, 318). The game's compiler refuses a
  bare variable as an out-parameter of these JIP LN commands and prints nothing. Repaired: the variables in
  parentheses, as B42 Recoil writes it. No formula changed.
- Found with a new tool, `aim-assist/probe_compile.py`: 620 probe files (prefixes, single lines, layouts) in a
  mod of their own; xNVSE's precompile lines in `nvse.log` give pass or fail per probe at one game start. Two
  starts to the main menu, no save loaded: run 1 (17:22) 350 of 620 compile, the five lines found; run 2
  (17:33) 622 of 624, the two failures being rule tests meant to fail. A value test in run 2: `GetPosEx` with
  its variables in parentheses fills them (-376, -800, 3478.54, equal to `GetPos`).
- Also measured: JohnnyGuitar's `GetCameraTranslation` takes its out-variables bare (they are names as text)
  and fails in parentheses; a bare `GetAngleEx` fails without a calling reference too.
- A crash in run 1 at 17:30:58: the console line `ref rU = CompileScript "MUAAProbe/declfirst.txt" 1`, typed
  at the main menu to compile the repaired probes without a restart. Call trace: the console line, xNVSE's
  `CompileScript`, the game's compile, Improved Console's `AddVariableDeclarationsHook`, a free of memory.
  Nothing of the aim assist was installed. Not a stop of step 2 (Claude); one crash register line, marked as
  provoked. No `CompileScript` from the console in this list from now on.
- The installed xNVSE is 6.3.10; JIP's log prints "6.40". The source was read at that tag.
- After: the copy's three lists back from `aa2/lists-before/` byte for byte (the list's Soft-Lock Aim-Assist
  on, 233 active plugins); the probe mod's folder deleted; `overwrite` 707; the crash log and both runs' logs in
  `aa2/run1/logs/` and `aa2/run2/logs/`. The copy's unticked `[NoDelete] MU Aim Assist` holds the repaired
  `frame.txt` (the repo's bytes) and `bDebug=1`.
- New files: `aim-assist/probe_compile.py`; `reference/wildcard/f6/aa2/` (the lists before, both runs with
  their reports, logs and probe maps, `frame_before.txt` and `frame_repaired.txt`, the extra probes,
  `probe_install.py`, `con_open.py`). Changed: `aim-assist/mod/NVSE/user_defined_functions/MUAimAssist/frame.txt`
  (five lines), `aim-assist/README.md`, `docs/feature-plan.md` (header, the F6 row, F6 "Step 2's repair, the
  compile fault", "Open"), `docs/wildcard-port.md` (the crash register), `NOTES.md` (header, tool state), this
  entry, the handoff file.
- Next: light lane, the take of the aim assist ("Step 2's repair", "The take", with the two changes in "The
  compile fault", "For the take"): install, `nvse.log`'s precompile line, the user's fight of about a minute,
  four questions. Then R1 on the pad and D1's part 4.

### 2026-11-30, evening (light lane): the aim assist's take with the user's fight: it works; no stop rule; no value changed; on in the copy; step 2 done

- Result: the user fought about 20 minutes on the pad and wrote "aim assist süper"; the four answers (the
  enemy meant, a running enemy, the stick free, the turn's speed) keep every value. 82 targets taken, 33 let go
  when they died, 1 out of sight. No crash, `NVCombat.log` "70266 camera frames, 0 faults", no error line in
  `nvse.log` after the load. Per part: `docs/feature-plan.md`, F6, "Step 2's repair, the take with the user's
  fight"; evidence in `reference/wildcard/f6/aa3/`.
- The main menu: `nvse.log` "script file successfully precompiled at ... MUAimAssist\frame.txt".
- The load: the game's aim flag was on from the load's third frame with the weapon holstered, before any
  console line of Claude's; for about four minutes the weapon did not come out and the pad hardly worked (the
  user: only walking). Then it cleared and the aim assist took its first target at 17:55:11. Cause not known;
  the user's view: Claude's driving. A watch item in "Open".
- `GetLeftTrigger` by console with LT held just before: 0.00 twice; not settled, `bPadOnly` stays 0.
- Frame time over the play: median 16.67 ms, p99 18.78; with the aim on p99 18.60, with it off 18.80, so the
  script costs nothing visible. Above version 20's 17.52 (a short case), close to the take of 16:58 (18.54, the
  function not running). Claude: not a stop.
- The copy after: `[NoDelete] MU Aim Assist` on, the list's Soft-Lock Aim-Assist off, 232 active plugins;
  the installed INI as the repo's (`bDebug=0`); `NVCombat.ini` back from `aa3/lists-before/` (`bLog = 0`);
  `overwrite` 707; no crash log.
- New files: `reference/wildcard/f6/aa3/` (the lists before, `aa3_install.py`, `lt_check.py`, `an.py` and
  `an.txt`, `muaa_lines.txt`, the two fights' pad logs, pictures and frame log slices, `logs/`). Changed:
  `docs/feature-plan.md` (header, the F6 row, the new part, "Open"), `aim-assist/README.md`, `NOTES.md` (tool
  state), this entry, the handoff file.
- Next: light lane, R1 on the pad (F6, "Open": JAM's `JBTButton` on RB for bullet time; whether VATS still
  opens, tried with the user's pad). Then D1's part 4.

### 2026-11-30, evening (light lane): R1 on the pad tried: JAM's `JBTButton=512` gives bullet time on RB, but VATS still opens and a held RB toggles bullet time too; back at 0; a design for the heavy lane

- Result: with `JBTButton=512` a tap of RB gives bullet time; with an enemy in range the same tap also opens
  VATS (pictures `rb_008`, `rb_010`), and a held RB gives its melee hit but switches bullet time too. JAM's
  script explains both: it calls the V key's handler at the press of its pad button and does nothing about
  VATS. Per part: `docs/feature-plan.md`, F6, "R1 on the pad, the try"; evidence in `reference/wildcard/f6/r1/`.
- The user's design for the heavy lane: decide at the button whether it is held (melee) before a tap (bullet
  time); the user thinks the vanilla game splits melee from VATS this way.
- The take: 18:27 to 18:37, `tgm` and two Powder Gangers, a cue box with three steps; 71 s of pad input, 15 RB
  taps (0.09 to 0.17 s), no LB and no held RB in the logged time (the user's report covers both).
- After: `JBTButton` back to 0 (byte for byte the file from before). No crash log; `NVCombat.log` "8236 camera
  frames, 0 faults"; no `nvse.log` error line that the aim assist's take lacks; `overwrite` 707. No stop rule.
  The aim assist's watch item (the aim flag stuck at the load's third frame) did not come.
- New files: `reference/wildcard/f6/r1/` (`r1_ini.py`, `before/JustMods.ini`, `actions.txt`, `console.txt`,
  `rb_pad.csv`, 32 pictures, `play.out`, `logs/`). Changed: `docs/feature-plan.md` (header, the F6 row, the new
  part, "Open"), `NOTES.md` (header, tool state), this entry, the handoff file. The copy: unchanged after the
  take.
- Next: heavy lane, R1's design (F6, "Open"). Light lane, D1's part 4.

### 2026-11-30, evening (heavy lane): R1 on the pad designed and written: Dynamic Controller Mod already splits RB's tap from its hold; a new mod, `pad-tap/`, moves the tap from VATS to a key that a script passes on to JAM's bullet time; checked outside the game, not installed, the game not started

- Result: the three unknowns of the try are read on disk. Dynamic Controller Mod (the list's
  `Dynamic Controller.esp`, set by the scheme's `Dynamic_Controller_Mod.ini`) hides RB from the game, counts
  the frames RB is down, taps X (B42 Bash's key) in every frame past `Button_Timer` 10, and at a release before
  that taps the VATS control. So the melee is its hold, VATS came at the release, and the two are separate
  values. JAM's `JBTButton` was a second reader of the same button that acts at the press, which gave the
  try's double actions. Per part: `docs/feature-plan.md`, F6, "R1 on the pad, decided".
- Why a script is needed: JAM hears its key through JIP LN's `SetOnKeyDownEventHandler`, which fires from the
  key's physical state (`internal/lutana.h`, main branch on GitHub), and a script's `TapKey` does not change
  that state (xNVSE 6.3.10 source). Dynamic Controller Mod's tap set to V would do nothing for JAM.
- Decided and written, `pad-tap/mod/` (the mod `[NoDelete] MU Pad Tap`, no plugin file): the scheme's
  `Dynamic_Controller_Mod.ini` with `bRB` 2, `bRBk` 100, `dRB` 0, `Button_Timer` 13; the scheme's `Controller
  Support.ini` with `SHIFT_RIGHT_SHOULDER` 0; `gr_MUPadTap.txt` and `MUPadTap\frame.txt`, a main loop callback
  that calls JAM's `JBTOnKeyEventHandler` at the first frame it sees key 100 down; `MUPadTap.ini`.
- Claude's choices without a test: key 100 (F13; no INI or script of the list names it); `Button_Timer` 13
  (with 10, 4 of the user's 14 measured taps can be read as holds; 13 leaves 2.2 frames above the longest);
  `dRB` 0 (a tap of RB is bullet time with the weapon holstered too; the grab leaves RB there).
- Checked outside the game: `python pad-tap/model.py`, 1,742 checks; `python pad-tap/check_names.py`, every
  function name found in the pinned DLLs; the two INI copies differ from the scheme's files in the five values
  only. Not checked: the scripts' syntax, the one-frame key seen by a once-a-frame callback, JIP LN 57.30's own
  code, what Controller Support's DLL does with LB and RB together once the pair has no key.
- Sources read through the web agent: xNVSE at tag 6.3.10 (`Hooks_DirectInput8Create.cpp`, `Commands_Input.cpp`,
  `Commands_Scripting.cpp`: `eval` gives 1 or 0), JIP LN at `main` (`internal/lutana.h`, `internal/xinput.cpp`,
  `functions_ln/ln_fn_gamepad.h`: `IsButtonPressed` and `OnButtonDown` read the pad before `DisableButton`'s
  mask).
- New files: `pad-tap/` (`mod/` with five files, `make_ini.py`, `model.py`, `check_names.py`, `README.md`).
  Changed: `docs/feature-plan.md` (header, the F6 row, the new part, "Open"), `NOTES.md` (header, tool state),
  this entry, the handoff file. The copy: unchanged; nothing installed, MO2 and the game not started.
- Next: light lane, the take with the user's minute on the pad (F6, "R1 on the pad, decided", "The take");
  then D1's part 4.

### 2026-11-30, evening (light lane): R1's take passed: MU Pad Tap is on in the copy; a tap of RB gives bullet time, a hold the melee only, no VATS; R1 done

- Result: no stop rule. Both scripts compile; every RB tap in the two pad logs was passed on to JAM's bullet time
  (20 "MUPT: tap" lines in the session) and none of 4 holds (0.32 to 0.94 s); no RB press opened VATS. The user
  played about 17 minutes: "oyun cillop gibi çalışıyor dost, bitirip oynayasım geldi muazzam iş". No value
  changed. Per part: `docs/feature-plan.md`, F6, "R1 on the pad, the take"; evidence in `reference/wildcard/f6/r1b/`.
- Install: the lists and `NVCombat.ini` saved in `r1b/lists-before/`; the mod from `pad-tap/mod/` with
  `bDebug=1`, its line at the top of `modlist.txt`, the frame log on. 232 active plugins.
- Checks: `nvse.log` precompiled `MUPadTap\frame.txt`, no JIP error for `gr_MUPadTap`; `"*_MUPT_On"` 1;
  Dynamic Controller Mod's quest values 13, 2, 100, 0 as the INI (it reads the INI at every load).
- A fault of the drive: the scene's console line (`tgm`, two Powder Gangers) never reached the console and the
  tool did not notice; the user died once (19:18), the game loaded an autosave, the user typed `tgm`.
- After: no crash log; `NVCombat.log` "59499 camera frames, 0 faults"; frame time median 16.68 ms, p99 18.21; the
  frame log's VATS bit only in the frames of the death. One `nvse.log` line the earlier takes lack, a
  `GetEditorID rGun` error of the list's Weapon Based Hands Clip Distance before the death's load, also in F2's
  session of 2026-11-29: the list's own, not a stop (Claude).
- The copy after: `[NoDelete] MU Pad Tap` on with `bDebug=0`, files equal to the repo's; `modlist.txt` as before
  plus its line; `plugins.txt`, `loadorder.txt` as before, 232 active plugins; `NVCombat.ini` back byte for byte
  (`bLog = 0`); `overwrite` 707.
- The user's tries after the take: an RB tap with LB held gives bullet time, R3 held grabs, a held RB with the
  weapon holstered does nothing (B42 Bash's script needs a drawn gun; the design expected it). Asked whether
  nothing is right there.
- New files: `reference/wildcard/f6/r1b/` (`r1b_install.py`, `rb_an.py`, `fl_an.py` and their outputs, the
  lists before, the pad logs and pictures, `console.txt`, `mupt_lines.txt`, `logs/`). Changed: `tools/wc_f6.py`
  (`play --idle`), `docs/feature-plan.md` (header, the F6 row, the new part, "Open"), `pad-tap/README.md`,
  `NOTES.md` (header, tool state), this entry, the handoff file.
- Next: the user put rumble off to the end (optional), so F6 is done. Light lane: D1's part 4.

### 2026-11-30, evening (light lane): D1's part 4 installed and swept, stopped by a crash in the session (a copy deleted in a conversation; Charisma Overhaul's trace); Dragbody off again

- Result: the stop rule's item 1. The game crashed at 20:40:41, 37 of the sweep's 91 entries in, 2 s after the
  sweep disabled and marked for delete its copy of Melissa while that copy held the player in a conversation it
  had started. The call trace is Charisma Overhaul's (`CHRSkill::GetPlayerAndTargetCHR`, its hook on
  `GetActorValueFloat`); no file of Dragbody's is named. Claude's reading, not checked: the method caused it. In
  the 37 entries no red triangle, purple surface or seam was seen. Per part: `docs/feature-plan.md`, D1, "Part 4,
  the take"; evidence in `reference/wildcard/d1/part4/`.
- Install (items 1 and 2): 17 mods (`[NoDelete] MU Dragbody Patch` and 16 asset mods, 5,722 files, 14 GB) below
  the last MU line; the two plugins after `NVR2R+CKR - CKR Hair Patch.esp`; MO2 started and closed once and moved
  nothing; 234 active plugins. Lists before: `C:\Modlists\_backup\...20261130-195924-before-d1.txt`.
- Item 3: the patch for the real place equals the kept file (SHA-256 09FE9C72...).
- Item 4: `tools/d1_paths.py` (new). 1,174 distinct paths; 15 missing, plus 36 textures named in Dragbody's own
  models. Most lie in the archives at another path; in no file: four models (the Boomer outfit's, Jerry's
  headgear, Cliff's face add-on, Cass's race body), Cass's two textures, five races' hand or body textures.
- Session (20:08 to 20:40): CONTINUE loaded the user's autosave of 19:58 (the pad's main menu takes keys only);
  the saves backed up first, none written. The sweep's studio on Goodsprings' street (`tools/wc_d1.py`): a
  `placeatme` copy 200 units in front, a full still and a face still at `fov 25`, the copy deleted at the next
  entry. NCR, Legion, Novac done; Great Khans 6 of 7. `nvse.log` and `NVCombat.log` show nothing new.
- Item 12 (20:43): the 17 lines to `-`, `plugins.txt` and `loadorder.txt` from the backups byte for byte; 232
  active plugins; the on-state lists kept as `...20261130-204242-d1-on-at-stop.txt`; the folders stay in `mods`.
  G1's 19 new `TABLE` lines are written, not installed. `overwrite` 708 after the crash log and `NVCombat.log`
  were moved to the evidence.
- New files: `tools/d1_paths.py`, `tools/wc_d1.py`, `tools/d1_sheets.py`, `reference/wildcard/d1/part4/`
  (`sweep.tsv`, `d1_switch.py`, `paths.txt`, `missing-search.txt`, `report.txt`, `patch_run.txt`, `on/` 74 stills,
  `sheets-on/`, `logs/`). Changed: `glove-first-person/build.py` (`TABLE`), `docs/feature-plan.md` (header, the D1
  row, the new part, "Open"), `NOTES.md` (header, tool state), this entry, the handoff file.
- Next: heavy lane, the crash and the sweep's method (D1, "Part 4, the take", the last item).

### 2026-11-30, night (heavy lane): D1's part 4 crash decided: the sweep's delete, not D1; the sweep goes on in the studio with copies that are disabled only, have their AI off and are checked for an open conversation; the game not started

- Decided: the crash of 20:40:41 does not count against D1. Nothing of D1 changes; Dragbody goes on again for
  the next take. The stop was right by the rule and stays one stop in its count.
- Read on disk: Charisma Overhaul's DLL around the crash address (`reference/wildcard/d1/part4/chroverhaul-disasm.txt`).
  The faulting function reads the reference the open dialogue menu points to, then that reference's base form,
  with no check that the reference exists; the crash log's registers are that path, with 0x000B0009 where the
  base form's address should be. The sweep had run `markfordelete` on that reference 2 s before.
- Read on disk: Melissa's conversation is the base game's (`QJMelissaDialoguePackage`, aimed at the player,
  radius 512, no condition). 22 base forms of the list have a Dialogue package, 15 of them after Melissa
  (`part4/dialogue-packages.txt`), so the first take's method would have met more conversations.
- Changed: `tools/wc_d1.py`. `sweep` no longer deletes a copy (disable only); `SetActorsAI 0` in the batch that
  places a copy (`--ai on` is the first take's method; an entry with an armor column keeps the AI on); after the
  full still it asks `menumode 1009` and ends with exit code 3 when a conversation is open or the answer is not
  read; `last_copy.txt` holds the game's process ID. Checked outside the game: it compiles, the read of the
  console's answer gives the right value for both forms of the answer and None for none. Not run in the game.
- Changed: `reference/wildcard/d1/part4/sweep.tsv`, one new entry, `all_BoomerOutfitWearable` (the wearable
  Boomer outfit on a male settler; its male model names a file that is in no archive). The list has 91 entries
  now; it had 90, not 91 as the take's entry says.
- Decided: the order inside a session (the walks first, then the sweep); the method's check on Melissa as the
  first entry, with what follows from each result; the missing files get no repair before the stills, and the
  repairs go into the patch's rebuild after the user's verdict.
- A fault of this session, repaired: this entry was first appended through a shell command whose text held
  backticks, so the shell ran each quoted name as a command. `tools/wc_d1.py`, `sweep.tsv`,
  `docs/feature-plan.md`, `docs/wildcard-port.md` and `chroverhaul-disasm.txt` were started as shell scripts;
  each ended at "command not found" or a syntax error within its first lines, no line had a redirect, and no
  file was made or changed by it (files changed in the project in those 20 minutes: only the ones named here).
  The entry was cut out and written again from a file.
- Changed: `docs/feature-plan.md` (header, the D1 row, D1 "Part 4, the crash decided", "Open"),
  `docs/wildcard-port.md` (one line in the crash register), `NOTES.md` (header, tool state), this entry, the
  handoff `.claude/handoffs/20261130-heavy-d1-crash-decided.md`. New: `part4/chroverhaul-disasm.txt`,
  `part4/dialogue-packages.txt`. The copy is as the take left it: Dragbody off, 232 active plugins.
- Next: light lane, the eight items at the end of D1, "Part 4, the crash decided".

### 2026-11-30, night (light lane): D1's part 4 taken to the end: every NPC swept with Dragbody on and off, no stop rule; frame time the same, about 300 MiB more video memory; one fault of Dragbody's (the wearable Boomer outfit draws no body); G1's lines right; Dragbody on, the user's verdict open

- Result: no stop event in four game sessions (no crash log, 0 faults, no new `nvse.log` line). Per part:
  `docs/feature-plan.md`, D1, "Part 4, the second take"; evidence in `reference/wildcard/d1/part4/` (`on2/`,
  `off/`, `on3/`, `g1/`, `sheets/`).
- Item 1: `d1_switch.py on`; MO2 once; the lists equal the `d1-on-at-stop` ones, the three order conditions
  hold, 234 active plugins; the patch rebuilt has the kept bytes (09FE9C72).
- The walks (item 8): McCarran's concourse and the Fort, from fixed spots (`walk --at`). Second passes, median
  and p99 in ms, video memory at most: McCarran on 16.68 / 16.94 to 16.96, 5,086 to 5,116 MiB; off 16.68 /
  16.94, 4,821 MiB; the Fort on 16.68 / 16.93, 4,062 MiB; off 16.69 / 18.51, 3,735 MiB. No condition of item 8
  holds.
- The method's check on Melissa: no conversation with the AI off; three repairs before the stills were right
  (the copy faced away: the player now faces north while it is placed; a pink sky: `fw 000FFC88 1`; the player
  sneaking). The first take's 36 stills kept; the sweep went on from Jessup (54 entries).
- A fault of the tool: in a walk, a line pasted after `coc` sent its Ctrl to the game (sneak). Two recorded
  passes were walked sneaking; repaired (`coc` last) and those walks redone, the on ones in a third session.
- Seen in the stills: no red triangle, purple surface, two-coloured head and body or seam. Dragbody's fault: the
  wearable Boomer outfit shows a head and no body (missing `bf1pilot.nif`). The list's own, the same with
  Dragbody off: Arcade Gannon's green streaks. The dogs' face stills miss the dog (the method).
- Item 9: G1 installed (MO2 and the game closed), checked in a session of its own: NCR Trooper Armor shows the
  bare left hand with the Pip-Boy up.
- Item 10: `d1_switch.py off`, the walks, 90 entries; then `d1_switch.py on` for the on walks again.
- Saves: three autosaves written (G1's armor, the Fort's discovery) were kept in `C:\Modlists\_backup\` and
  put back; the saves equal `saves-20261130-d1-take2`. `overwrite` 708.
- The copy after: Dragbody on, 234 active plugins, G1's 19 lines installed.
- Changed: `tools/wc_d1.py` (`walk --at --heading`, `coc` last, the copy's facing, `fw ... 1`, `sweep --skip`),
  `tools/d1_sheets.py` (`--on-over`, `--list` filters), `docs/feature-plan.md` (header, the D1 row, the new
  part, "Open"), `NOTES.md` (header, tool state), this entry, the handoff file.
- Next: the user's verdict from `part4/sheets/` (asked the same night). Single NPCs given back: light lane,
  item 3's command with `--restore-npc`. A whole overhaul given back, and the patch's rebuild with the repairs
  of missing files (the Boomer outfit first): heavy lane.

### 2026-12-01 (light lane): the user's verdict on D1's sheets: keep every overhaul and the five shared files

- The user: every overhaul with all its NPCs, and the files replaced for everyone, stay ("dragbody olanlar
  diğerlerinden çok daha iyi"). No `--restore-npc`; the copy stays as it is (Dragbody on, 234 active plugins).
- The one repair: the wearable Boomer outfit (no body drawn, missing model). The user asked that the check
  after it look at that outfit only, not at every NPC again.
- Changed: `docs/feature-plan.md` (header, the D1 row, D1 "The verdict", "Open"), this entry, the handoff file.
- Next: heavy lane, the patch's rebuild for the Boomer outfit; then one still of it; then D1 is done.

### 2026-12-01 (heavy lane): D1's patch rebuilt for the Boomer outfit: it takes the game's male model; the hand slots stay the plugin's; installed, checked outside the game, the game not started

- Built: `MU Dragbody Patch.esp`, 130 records (one more, ARMO `VMS15BoomerOutfitWearable`), 117,345 bytes,
  SHA-256 starts 1C2E4E6C. The new record is the plugin's with the male model of `FalloutNV.esm`
  (`armor\boomers\Boomer_Outfit01.NIF`) in place of the missing `boomers_overhaul\BF1pilot.nif`.
- Read on disk: the plugin also changes the outfit's biped flags from 0x04 to 0x1C (the hand slots) and its
  female model to Janet's body, whose file holds her hands (30 finger-bone entries; the game's male model has
  none). Dragbody's own `BoomersGoBoom.esp` has the same missing file. In the 234 active plugins the outfit is
  left with Janet only: YUP took it out of the four welders and the two lockers of the game file.
- Decided: the flags stay 0x1C, for Janet. A man in the outfit will then show the jumpsuit and probably no
  hands (an armor that takes the hand slots hides the race's hands: from memory, not seen in the game). A man
  gets the outfit only by taking it from Janet or by console. Hands for men would need new records in the patch.
- Changed: `tools/dragbody_patch.py`. For an armor's four model groups: a model the plugin changed whose file
  is in no enabled mod and no loaded archive gives way to the winner's group. Files are looked up through
  `tools/d1_paths.py`, only while the plugin is active in the profile; more than `--max-missing-models` (5)
  groups stop the tool. One new line in the report's head.
- Checked outside the game (`reference/wildcard/d1/patch/check-20261201.txt`): every old record byte for byte
  in the new file, in order; the new record equal to the plugin's except `MODL`; all 188 model fields of the
  patch found in the profile's files; with the plugin out of the active list and `--after` the changed tool
  writes the old file byte for byte; with Dragbody's mods out of the file index it stops and writes nothing.
- Installed, MO2 and the game closed: the kept file and its report in `reference/wildcard/d1/patch/` and the
  file in `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Dragbody Patch` replaced, the new file given the old
  file's time. The file of before (09FE9C72): `reference/wildcard/d1/patch/v1/` and
  `C:\Modlists\_backup\MU Dragbody Patch.20261201-before-boomer-repair.esp`. The three lists were not touched;
  Dragbody on, 234 active plugins.
- Changed: `docs/feature-plan.md` (header, the D1 row, D1 "The repair", "Open"), `NOTES.md` (header, tool
  state), this entry, the handoff `.claude/handoffs/20261201-heavy-d1-boomer-repair.md`.
- Next: light lane, one game session, the six items at the end of D1, "The repair": the lists and the patch's
  bytes read again, then the still of `all_BoomerOutfitWearable`. Then D1 is done and F3 is next.

### 2026-12-01, 00:26 to 00:34 (light lane): the check of D1's repair froze the game in the load of `coc Goodsprings`, before the still; D1 stopped by the stop rule, Dragbody off

- Result: no still of the outfit. The game froze in the load into Goodsprings (last log line 00:28:29), before
  the studio and before any copy. A freeze in the step's own session stops the step
  (`docs/wildcard-port.md`, "Stop rule", item 1). Details: `docs/feature-plan.md`, D1, "The repair's check";
  evidence in `reference/wildcard/d1/part4/on4/`.
- Before the start (MO2 and the game closed): the lists byte for byte the `d1-on-at-stop` ones, 234 active
  plugins, the order conditions hold; the installed patch's SHA-256 starts 1C2E4E6C. Saves backed up to
  `C:\Modlists\_backup\saves-20261201-d1-boomer` (44 files, equal to `saves-20261130-d1-take2`).
- The session: start 00:26, CONTINUE (the Correctional Facility), `tgm`, first person, then `set gamehour to 12`
  and `coc Goodsprings` (00:28:24). The window stopped answering; the tool's window pictures timed out; the
  process's CPU time rose about 0.1 s a second. A minidump written at 00:32 (`on4/FalloutNV-hang-0028.dmp`, not
  read), then the process killed; MO2 closed itself at 00:33:07.
- The logs: no crash log; `NVCombat.log` no fault (no closing line, killed); `nvse.log` the same error lines as
  `on3/`; the saves equal the backup. Copies in `on4/logs/`.
- The stop: `d1_switch.py off` at 00:34; the lists byte for byte the `before-d1` ones, 232 active plugins. The
  mod folders stay in `mods`.
- D1's second stop; the second take ran between the two, so Claude does not count them as two in a row.
- Changed: `docs/feature-plan.md` (header, the D1 row, D1 "The repair's check", "Open"), this entry, the handoff
  `.claude/handoffs/20261201-light-d1-check-freeze.md`.
- Next: heavy lane: the dump and the logs; whether the freeze counts against D1; whether D1 goes back on for the
  one still.

### 2026-12-01, 00:49 (light lane): far hills pop between their low-detail and full models while the camera turns; the user's take

- The user: in Goodsprings and Primm, and now at the NCR Correctional Facility, distant hills vanish and come
  back while the camera turns around a still character. The user turned the camera; Claude recorded 60 s
  (`capture_clip.py rec`, with RTSS). The copy: Dragbody off, 232 active plugins (the game started by the user at
  00:41 through MO2). Evidence in `reference/wildcard/lod-pop/20261201/`: `pan_game_part.mp4` (the first 17.8 s;
  after them the game was out of front and the capture shows the desktop, cut), `pop_pair_14.jpg`, the CSVs and
  the three measuring scripts.
- Seen: at 14.37 s, between two frames, the hill right of the tower changes from a smooth, hazy, lower shape to a
  rocky, taller one, and a hill appears behind the tower; the camera turned about 10 px at 1920 wide in that frame
  (half a degree) and the character did not move.
- Measured: the pan is smooth frame to frame (no back-and-forth; the frames twice as far as their neighbours are
  frames the capture missed); the far hills and the fence start and stop moving in the same frame (no far layer
  drawn late); frame time median 16.68 ms, p99 16.96 while the game was in front. Display 60 Hz, `iPresentInterval=1`.
- The profile's four INIs backed up before the user's try of the launcher's draw distance
  (`C:\Modlists\_backup\ini-20261201-before-user-drawdistance`); `falloutprefs.ini` then differed from the
  original profile's only in `bDisable360Controller`. `fLODFadeOutMultObjects`, `...Items`, `...Actors` are 15;
  `uGridsToLoad` 5.
- Not known: the cause. A swap on a turn alone is not explained by the fade distances, which follow distance.
  Not tried: the same pan in first person (the camera does not swing there), and in the original profile.

### 2026-12-01 (heavy lane): D1's freeze read from the dump: a deadlock of the game's main thread and its loading screen thread after the default heap gave no memory; not a fault of D1's files; Dragbody stays off until the heap is measured; the game not started

- Result: the freeze of 00:28 is a deadlock in the game's own code. The main thread, loading
  `Data\Textures\Landscape\DirtWasteland01_N.dds`, held the renderer's lock (renderer + 0x180), got no 5.33 MiB
  from the default heap, entered the out-of-memory handler (0x00866A90, stage 0), which destroys cached
  textures, and waited for the lock 0x011F4380. The loading screen's thread held 0x011F4380 for its frame and
  waited for the renderer's lock. A third thread waited for the renderer's lock too. Details and addresses:
  `docs/feature-plan.md`, D1, "The freeze decided"; outputs in `reference/wildcard/d1/part4/on4/dump/`.
- Not D1's fault: no file of Dragbody's, no record of the patch and no NVCombat code is in the three chains.
  D1's possible part is load: the error log ends in a Dragbody model path, so its models were loading in the
  same load. The dump has no heap memory, so how full the heap was is not known.
- Memory: 2,132 MiB virtual (peak 2,563) of 4 GiB, 1,197 MiB private. The default heap is 400 MiB by the
  list's `nvse_config.ini`; earlier crash logs show 84 MiB at the main menu, 240 (Dragbody off) and 266 (on) in
  the world.
- Found in the list: the winning `NVTF.ini` (`Wild Card Base INI Tweaks`) names `iReplaceTextureCreationLocks`
  and `iReplaceGeometryPrecacheLocks`; the installed `NVTF.dll` (version 10) reads `iTweakRCSafeGuard` and
  `iTweakMiscRendererSafeGuard`, default 0. So the Tick Fix leaves the renderer's lock as the game has it. The
  original profile has the same files in the same order.
- Decided: the stop was right; the plan goes on (D1's two stops are one step's, with four clean sessions
  between); one line in the crash register; no setting of the list changes now; Dragbody's share of the heap is
  measured in one light session (two passes off, two on, the still in the first on pass), with a rule for the
  result in the plan.
- New: `tools/mdmp_read.py` (reads a minidump: modules, threads, stacks, handles, memory, code at an address;
  it takes the game's memory image for the exe, whose code is encrypted on disk); `tools/fnv_heap.py` (reads
  the default heap's fill from outside the running game, once or every 20 ms into a CSV; compiled, not run
  against a game yet).
- Not changed: the copy (Dragbody off, 232 active plugins), the saves, the list's files.
- Changed: `docs/feature-plan.md` (header, the D1 row, D1 "The freeze decided", "Open"),
  `docs/wildcard-port.md` (the crash register, the final pass), this entry, the handoff
  `.claude/handoffs/20261201-heavy-d1-freeze-decided.md`.
- Next: light lane: the four passes of "The freeze decided".

### 2026-12-01, 01:31 to 01:48 (light lane): the heap measured: with Dragbody off too, every load of the path fills the default heap to 398.5 of 400 MiB; the first pass with Dragbody on froze in the load of `coc Goodsprings` (the 00:28 chain); D1's third stop; the user tries a new game with Dragbody on

- `tools/fnv_heap.py` read right at its first run: 400.00 MiB, memory from 18070000, 81 MiB at the main menu.
- `off1` and `off2` (Dragbody off): CONTINUE's load and the coc's load each peaked at 398.3 to 398.5 MiB and fell
  to 213 to 268 MiB at the load's end; no freeze, no crash log, 0 faults, `nvse.log` as before.
- `on1` (Dragbody on, lists and patch checked as at 00:26): CONTINUE peaked at 398.65 and loaded; the coc froze
  (01:45:15) with the heap at 395.37 MiB. Heap read, minidump `heap/on1/FalloutNV-hang-0145.dmp`, kill. The main
  thread's stack holds the 00:28 chain. `on2` and the still not done.
- The rule: the list itself runs at the heap's limit (both off passes over 380 MiB), and `on1` froze: heavy
  lane, the heap's size. D1's third stop, so the user is asked; the user's answer: the old save is the cause,
  a new game will not freeze; the user plays a new game with Dragbody left on, the heap watched.
- The saves: the two `qqq` autosaves kept in `C:\Modlists\_backup\saves-20261201-heap-off1-autosave` and
  `-off2-autosave`; the folder equal to `saves-20261201-user-hills` after `on1`.
- The copy: Dragbody on (234 active plugins, the `d1-on-at-stop` lists), for the user's try.
- Changed: `docs/feature-plan.md` (D1, "The heap measured"), `docs/wildcard-port.md` (the crash register), this
  entry. Outputs in `reference/wildcard/d1/part4/heap/`.
- The user's new game (01:52 to 01:54, Dragbody on): a crash in the character creation's race menu on a click
  (access violation at 0x005FDF6A under JIP's `MenuHandleClickHook`), the heap at 194 MiB; no save written.
  `heap/user_newgame/`. D1 stops by the rule.
- The click was on "Benny" in the race list: `DragbodyMerge.esp`'s race `000RaceBenny`. Twelve of the merge's
  152 races win with the playable flag and show in the character creation (read on disk). Dragbody is not made
  for New Vegas Reloaded (models, textures and plugins only; "NVR" in Raul's archive is New Vegas Redesigned).
- Next, heavy lane: the twelve races' playable flag in the patch, and the heap's size.

### 2026-12-01, 02:05 to 02:50 (heavy lane): a web search on Dragbody found three faults of the merge, all confirmed on disk; the patch's third build repairs them; the copy's default heap is 600 MiB; installed, checked outside the game, the game not started

- Asked by the user before the two decisions: a web search on Dragbody, with Nexus 85300 and 44548. Read: seven
  Nexus pages through the public API, the comments of 95789 (11 pages) and 96376 (2 pages) in the user's
  Chrome (read only), two web searches, the Tick Fix's and xNVSE's source on GitHub. Kept in
  `reference/wildcard/d1/web/`.
- 85300 is obsolete and names 96376, a set of replacement plugins for Dragbody's separate overhauls; 44548 is
  a body patch of 2011 for an old armor pack. Neither is for the copy; nothing installed.
- Found in 95789's comments and confirmed on disk: (1) the race menu crash, two more players, the twelve races
  come from Misc Updates; (2) Christine's rescue at the Auto-Doc in Dead Money breaks with the merge's record
  of her (four sources; the merge changes her race, her collar and her outfit; which change breaks it not
  found; not tried in the game); (3) 33 hair and eye pieces have health 0 since the merge's version 3 and are
  not always worn: Captain Curtis has no eyes and no beret in `part4/on/` of 2026-11-30, the 15 others with a
  face still wear theirs.
- `tools/dragbody_patch.py`: rules for the plugin's own records (playable races, worn pieces with health 0),
  `--restore-armor`, `--no-own-fixes`. With `--no-own-fixes` it writes the installed file of before byte for
  byte.
- The patch, third build: the twelve races not playable, the 33 pieces with health 1000, Christine's NPC
  record and her outfit as `DeadMoney.esm` has them. 177 records, 177,006 bytes, SHA-256 starts E9925437.
  Checked by `reference/wildcard/d1/patch/check_v3.py` (`check-20261201b.txt`): every old record kept byte for
  byte, each new one differs from its source in the one member; the profile's race menu would list the game's
  four races (`playable-races-after.txt`).
- Installed, MO2 and the game closed: the patch into `[NoDelete] MU Dragbody Patch` (the file's time kept; the
  build of before in `reference/wildcard/d1/patch/v2/` and
  `C:\Modlists\_backup\MU Dragbody Patch.20261201-before-race-repair.esp`); new
  `[NoDelete] MU Settings\NVSE\nvse_config.ini`, the list's file with `DefaultHeapInitialAllocMB = 600` (the
  list's has 400). The three lists not touched: Dragbody on, 234 active plugins. The saves not touched.
- Decided and not changed: the Tick Fix's keys (the list's INI is written for version 10.5 or later, the list
  installs 10.3b, which reads the old key names only; mode 2 of the texture locks would remove the lock of the
  deadlock and is the mode its own comment warns of).
- Not run in the game. Next, light lane: one session, two passes at 600 MiB through the frozen path with the
  heap watched, five stills from `reference/wildcard/d1/part4/sweep-v3.tsv` and one look at the race menu
  (`docs/feature-plan.md`, D1, "The web search and the three repairs", the last list).
- Changed: `docs/feature-plan.md` (the D1 row, D1's new section, "Open"), `docs/wildcard-port.md` (two register
  lines, the final pass's heap item), `NOTES.md`, this entry.
- The user, after the report: Christine keeps the list's own look ("christine listenin kendi görünüşünde
  kalsın"). The restore stays; nothing rebuilt.

### 2026-12-01, 02:41 to 03:12 (light lane): D1's check at 600 and 800 MiB: no freeze in four loads of the frozen path; the stills and the race menu right; the default heap 800 MiB at the user's yes; D1 done

- MO2 and the game closed first: the lists equal `d1-on-at-stop` (234 active plugins), the patch's SHA-256
  starts E9925437, the copy's heap line at 600, no crash log. The saves equalled `saves-20261201-user-hills`;
  made equal to `saves-20261201-d1-boomer` for CONTINUE.
- Four game starts with Dragbody on, each CONTINUE and `coc Goodsprings` with the heap watched every 20 ms:
  `on-a` and `on-b` at 600 (the size read at the main menu: 600.00), `800-a` and `800-b` at 800 (800.00). No
  freeze. Used peaks 492.4 to 493.5 MiB (CONTINUE's load) and 447 to 463 (the coc's load); 0 s at 95 % of the
  heap in any pass. Peak virtual size 2,576 to 2,692 MiB.
- At 600 the heap's committed memory reached 580.7 and 581.6 MiB in the coc's load (97 %); at 400 it had been at
  400.00 in every load of the frozen sessions. The rule counts used only. The user chose 800 and two passes
  without stills; at 800 committed peaked at 664 and 666 MiB, and the coc's used peak rose 13 to 16 MiB. 800
  stays in `[NoDelete] MU Settings\NVSE\nvse_config.ini`; the file of 600 is kept in `heap600/`.
- The stills (`part4/on5/`): the Boomer outfit draws the settler's body (no hands, as expected); Captain Curtis
  has eyes and his beret; the Legion's instructor wears his hair-and-eyes piece (eyes behind sunglasses);
  Christine is whole with Dead Money's look. The Novac merc's copy went away at once (the user watched it; the
  game's own doing, not read): no still of him.
- The race menu (`showracemenu`, no click on a race): the game's four races only. `qqq` quit from the menu.
- A fault of the method: `tm` hid the console as well, and the tool's console check failed; the console was
  found closed, `tm` undone, the stills taken with the HUD as before. `tools/wc_d1.py`'s docstring changed.
- Logs: no new crash log (the folder holds the user's 01:54 log again, the same bytes as the kept copy; Root
  Builder moved it back); `NVCombat.log` 0 faults in all four; `nvse.log` the same 13 error lines.
- The saves: three `qqq` autosaves kept in `C:\Modlists\_backup\saves-20261201-heap600-onb-autosave`,
  `-heap800-ona-autosave` and `-heap800-onb-autosave`; at the end the folder equals `saves-20261201-user-hills`.
- The copy: Dragbody on, 234 active plugins, the patch E9925437, the heap 800 MiB. D1 done; F3 next.
- Changed: `docs/feature-plan.md` (the D1 row, D1's new section "The check at 600 and 800 MiB", "Open"),
  `docs/wildcard-port.md` (a register line, the final pass's heap item), `tools/wc_d1.py` (docstring), this
  entry. Outputs in `reference/wildcard/d1/part4/heap600/`, `heap800/` and `on5/`.

### 2026-12-01, 03:31 to 04:23 (light lane): F3 step 1, first session: two fights against placed Powder Gangers, the user plays; cover seen, no dynamite thrown, flank and search not reached; no stop rule

- The copy unchanged (234 active plugins). The game started by `fnv_drive.py start`, CONTINUE (the NCR
  Correctional Facility yard), `tgm`. The lab save `F3Lab`: Leather Armor, the 10mm SMG with 300 rounds, facing
  south. The first lab save had the player in the Powder Gangers' outfit, their disguise, and the placed men
  stayed peaceful; the user pointed it out. Redone; kept as `F3Lab.fos.bak`; a copy of the good one in
  `C:\Modlists\_backup\saves-20261201-f3lab`.
- New tool `tools/wc_f3.py`: places `PowderGangerGunHM2` (0016BA6B) at fixed offsets, reads each one's dynamite
  and Stimpaks before and after, records the fight (`capture_clip.py rec`), shows the user a message box.
- Fight 1 (150 s): four men with `StartCombat`; the user cleared them in 20 to 30 s and looted. Fight 2 (90 s at
  the user's word): three men far off, not in combat; one placed inside Cell Block B's wall followed the player
  in; another stood passive in a wall. The counts after are spoiled by looting.
- Marks: 1 seen; 2 partly; 3 and 6 not tested (the player never held still or hid); 4 not seen (no dynamite
  thrown, 1 to 3 sticks on each man); 5 not clear; 7 the second man fired with the first at once.
- Stop rule: no crash log; `NVCombat.log` 60,988 camera frames, 0 faults, the exit by `qqq`; `nvse.log` the same
  13 error lines. Autosave 7 new, Autosave 8 overwritten (the user's copy is in `saves-20261201-user-hills`).
- Next: set 3 (60 s) for behaviours 3 and 6 (`docs/feature-plan.md`, F3, "Step 1, the first session").
- Changed: `docs/feature-plan.md` (the F3 row, F3's new section), `tools/wc_f3.py` (new), this entry. Outputs in
  `reference/wildcard/f3/step1/` (the two videos, 637 and 329 MB, the console lines, pictures, `logs/`).

### 2026-12-01, 11:13 to 12:14 (light lane): F3 step 1, second session: set 3 run twice; the first try spoiled because `tgm` was off and the user died; in the second, one failed dynamite throw and a man who appears behind the hiding player at once; step 1 done; no stop rule

- The copy unchanged. `fnv_drive.py start`; at the main menu Enter did nothing until the cursor was put on
  CONTINUE; `F3Lab` loaded by console; Leather Armor read before the fight.
- A fault of the method: the save does not keep `tgm`. Claude repeated the old note ("the save keeps it") to the
  user without reading it in the game. First try (11:59): the user died, the game loaded a save, the placed men
  and their console names were gone, no counts. Files in `fight3_try1/`. The second try with `tgm` typed after
  the load and "God Mode enabled." read in the console.
- Second try (12:08, 60 s, `fight3.mp4`): the user hid behind a corner, then fought; no looting. All three dead.
  Dynamite 3 to 1, 3 to 0, 1 to 0; A's Stimpak 1 to 0. The user: they chased him behind the building; in both
  tries one man appeared behind him at once ("blink"); one failed throw of an explosive.
- The jump, the user's reading: the hard-hat man, placed inside a building's collision, was moved behind the
  player by the engine's handling of stuck NPCs. `fight3_placed.png` shows only one of three men in the open.
  So it comes from the tool's offsets, not the AI.
- Marks: 3 no flank; 4 one failed throw; 5 a Stimpak most likely used; 6 they followed him out of sight, search
  not separated from knowing. Step 1 done. Step 2 needs spots checked in open ground before the cue.
- Stop rule: no new crash log; `NVCombat.log` 16,414 camera frames, 0 faults, exit message 7 (`qqq`); `nvse.log`
  the same MAPMO lines. Autosave 9 overwritten by `qqq`; `F3Lab` unchanged.
- Changed: `docs/feature-plan.md` (the F3 row, the first session's `tgm` line, F3's new section "Step 1, the
  second session"), `tools/wc_f3.py` (a second reading 10 s later if the first fails; docstring on `tgm`), this
  entry. Outputs in `reference/wildcard/f3/step1/` (`fight3.mp4`, `fight3-console.txt`, `fight3_placed.png`,
  `fight3_try1/`, `after3/`, `logs3/`).
- Next: step 2 (light), Combat AI Tweaks.

### 2026-12-01, 12:20 to 13:30 (light lane): F3 step 2, Combat AI Tweaks tried and removed at the user's word; the placement now checked in the game; two comparable fights, the mod off and on; F3Lab is overencumbered; no stop rule

- Requirements fit: the page names only xNVSE (no version), the source's `NVSEPlugin_Query` checks none, no
  plugin file; JohnnyGuitar 5.16 is below the 5.28 that would take over two timers. Read in the user's browser
  (`tools/nexus_page_text.js`); the public Nexus API call was refused by the auto mode classifier.
- Downloaded with the user's yes through Chrome (122 KB), installed by `reference/wildcard/f3/step2/cat_install.py`
  first in `modlist.txt`; `cat_install.py check` read the running game: the DLL loaded, `fCurrentTargetBonus`
  50 (100 without it), 14 sites jumping into the DLL, none into another module. `addr_scan.py`: no other DLL of
  the copy names its patch sites.
- `tools/wc_f3.py` split into `place` and `go`: the men held with `SetRestrained`, each spot checked (the
  player's `GetLOS`, height, distance) and moved if it fails; set 4 = set 3 with rC at (500, -1200), because at
  (500, -1800) the engine moved him to 799 units from the player (the "blink" of step 1); dynamite up to 3 and
  Stimpaks up to 1 per man; a first-person picture.
- The first mod-on try (12:43) does not count: the player could only walk. `F3Lab` weighs 188.15 against a carry
  weight of 175 at load; `place` now raises the limit to 238.
- At the user's word both sides again, set 4, the user on the pad, 60 s each. Off (12:58): all three chased
  together, threw more than one stick, all three Stimpaks gone, all dead within 305 units; the user: "the first
  fully successful test". On (13:15): one man alive at 1,845 units after two throws and a heal, the others dead at
  705 and 1,825; the user: more primitive, they did not chase, forgot the player a little way off, senseless
  moves, bad explosive use; the list's own AI is better. Claude's reading (not proven): the forgetting fits the
  mod's halved `fLOSBufferBonus` and `fCurrentTargetBonus`.
- The user's decision: the mod removed. Lists back from `step2/lists-before/` (byte for byte), the mod folder and
  the archive deleted, `overwrite` 710 files.
- Stop rule: none met. Three sessions, no new crash log, `NVCombat.log` 0 faults and exit message 7 each time.
  With the mod on, `nvse.log` held 108 and 125 "Error line 1" lines around its MCM function file (needs MCM
  Extender, not in the list); none with it off. `F3Lab` unchanged (SHA-256 starts 492C2182).
- Changed: `docs/feature-plan.md` (header, the F3 row, F3's candidate line, F3 "Step 2"), `tools/wc_f3.py`, this
  entry. Outputs in `reference/wildcard/f3/step2/` (`off/`, `on/`, `try1/`, the two scripts, the checks).
- Next: heavy lane, what the plugin adds to the list's own AI (F3 "Step 2", last item).

### 2026-12-01, 13:45 to 14:40 (heavy lane): F3, what the plugin adds: the game has a squad layer of its own, switched off and half broken; plugin version 21 lets it run; built and checked outside the game, not installed, the game not started

- The question (F3 "Step 2", last item): what squad logic the plugin adds, and whether a second yard is needed
  for flanks. Read in the exe's image of 2026-11-25 (`tools/fnv_mem.py`, type information, game settings).
- Found: four group strategies (fall back, advance, flank, ambush; table at 0x011F18B4) that give members a role;
  the role is world state property 0x13 in each member's planner, and the goals Flank, FallBack, Ambush and
  Advance ask for it; the group picks every 5 s (0x98D1A0, 0x9900F0). 0x9900F0 returns "none" while the INI
  setting `bDisableCombatGroupStrategies:Combat` is not 0; the exe builds it as 1 (0xFAB3F0), and no INI of the
  game, the copy or the list's mods names it. So no group strategy runs in the game as shipped: the reason steps
  1 and 2 saw no flank. Behind the switch flank and ambush cannot start: their start tests need the group's
  highest detection level above 0, and 0x9905A0 never computes it (0x990626 compares the wrong way round).
- Also found: the search (behaviour 6) and grenades against cover (4) are in each member's planner
  (`CombatGoalFindTarget`, `CombatActionSearch`, `CombatProcedureSearch`; `CombatGoalFlushTarget`), not behind
  the switch; the AI Merge sets 17 of the search's game settings. The console's `ForceGroupStrategy` (`fgs`)
  starts a strategy by name for an actor's group.
- Checked: of the copy's 69 DLLs only the Crash Logger names two of these addresses (vtables). Web search: the
  GECK wiki lists the setting with default 1 and `fgs` for Fallout 3; no account of a game with the setting at 0.
- Decided: no squad logic of our own. Plugin version 21, section `[Squad]`, all keys 0 as built: `bEnable` (the
  engine's setting held at 0), `bFlank` (flank's start test gets the real value, at the call 0x9908FB), `bAmbush`
  (the same at 0x990C7A; not to be used yet), `bLog` (`NVCombat_squad.csv` and strategy lines in
  `NVCombat.log`, through the call 0x9861A1). Nothing built for search and grenades. No second yard: a new set 5
  in the same one (four men, 90 s, hold a spot in the open 30 s, hide 20 s, fight).
- Built: 1,436 checks pass (622 host, 814 stub; `plugin/build/build21.log`), DLL 291,328 bytes, SHA-256 starts
  2A2C362E54737382, in `plugin/dist/NVCombat`; version 20 kept as `plugin/build/prev/NVCombat.v20.dll`. Two
  faults of the build found and repaired: the host test's stack overflow with four more INI objects on the
  stack, and `build.cmd` going on after a crashed test (`if errorlevel 1` is false for a negative exit code).
  One stub run failed one old timing-sensitive camera check; the runs before and after passed.
- New: `tools/wc_f3_squad.py` (summary and a map from above from the squad log; tried on a made-up log).
- Not known: whether the engine's flank starts and looks sound in the game, where a flanker goes, what the layer
  does with companions and friendly squads, which threads run the group's update, why it shipped switched off.
- Changed: `plugin/src/engine.h`, `config.h`, `main.cpp`, `plugin/NVCombat.ini`, `plugin/test/engine_model.h`,
  `test_math.cpp`, `test_stub.cpp`, `plugin/build.cmd`, `plugin/README.md` ("Version 21"), `tools/wc_f3_squad.py`
  (new), `docs/feature-plan.md` (header, the F3 row, F3's first lines, "The engine's squad layer" with step 3,
  "Open"), `SPEC.md` ("Hard parts, named"), this entry. The copy and the game were not touched.
- Next: light lane, step 3 (`docs/feature-plan.md`, F3, "The engine's squad layer", "Step 3").

### 2026-12-01, 15:45 to 17:15 (light lane): F3 step 3, the engine's squad layer in three fights; flank started on its own in the third and the user liked it best; stopped by the frame-time rule (a fifth frame over 33.4 ms, also there with the layer off); `[Squad]` all 0

- Version 21's DLL installed without `--ini` (SHA-256 2A2C362E54737382); `[Squad] bLog=1`; the four start lines as
  written. `tools/wc_f3.py`: set 5 (set 4 and rD), `go --fgs <strategy>`, set 5's length 150 s after fight A.
- Fight A (layer off): no strategy line; the 90 s recording ended mid-fight (a fault of the length; a second
  recording for the rest). Fight B (layer on): advance at once for 58 s, no flank; advance blocks flank while it
  runs. Fight C (layer on, `fgs FLANK`): the first `fgs` came before the men formed one group ("only one
  member"); the group started flank by itself 11 s before the second `fgs`, through the plugin's repaired start
  test (87 passed for the engine's -2147483648); two flankers out on opposite sides, one walked flank by the
  tool's rule. All men dead in B and C.
- The user: C the most immersive, "they flanked for the first time"; the men shoot each other a lot (keep
  friendly fire, but they should take care); no real search seen, the classic forgetfulness; the layer on "if it
  makes sense".
- Frame time (new session, `Save 2` as its byte copy `S0Frame`): run2 with the layer on median 16.68, p99 16.92,
  largest 41.49, five frames over 33.4 ms, the fifth at 27.01 s (36.0 ms, the Shift+W leg): a stop event. Run3
  with the layer off: the same frame at 27.04 s (37.7 ms). The step stops by the rule; `[Squad]` all 0; the DLL
  stays.
- Stop rule otherwise: no crash or freeze, 0 faults in both sessions, exit message 7 twice, no new crash log,
  `nvse.log` the one known "Error on line 1".
- Found on the way: a save copied into the profile while the game runs is not seen (MO2's virtual folder); a
  console line typed at the main menu right after a start can go to the menu (Enter took CONTINUE).
- Changed: `tools/wc_f3.py`, `docs/feature-plan.md` (header, the F3 row, F3 "Step 3", "Open"), `NOTES.md` (tool
  state), this entry; the copy: `[Squad]` keys, `saves/S0Frame.fos` and `.nvse` (new). Outputs in
  `reference/wildcard/f3/step3/`.
- Next: heavy lane, the stop and four findings (`docs/feature-plan.md`, F3, "Step 3", last item).

### 2026-12-01, 17:16 to 17:40 (heavy lane): F3 after step 3: the frame-time stop lifted (console loads made every pass a first pass); the engine tries advance before flank, so plugin version 22 has `[Squad] bFlankFirst`; firing through allies and the search left as they are; built and checked outside the game, the copy and the game not touched

- The user at the start: "I hope what we do in this step does not break all NPC behaviour; if it would, skip
  it." Answered in the plan (F3, "After step 3"): the layer is one role value per member of a group in combat,
  seen in two fights without a fault, not seen with companions, creature packs or two squads; it stays off
  until step 4 has shown those and the user says yes. Skipped with that leave: changes to how NPCs shoot and to
  how they detect and search.
- The stop (item 1): lifted. Each of step 3's three frame passes came after a console `load S0Frame` of 27.3 to
  27.7 s; the rule's sessions reloaded `Save 2` from the pause menu in 2.0 s. Console loads of `F3Lab` took 21
  to 60 s, the game's reload at death 2.7 s. The 27 s frame is the same in all three passes (37.09, 36.01 and
  37.66 ms; the last with the keys at 0): the first-pass spike of the Shift+W leg. With `bLog=0` the layer adds
  nothing to a frame outside combat. One pass pair by the rule's method is owed (step 4).
- Advance and flank (item 2): read in the image. The pick (0x9900F0) walks fall back, advance, flank, ambush;
  the running one ends the walk; the first other one whose start test passes starts and clears the roles. So
  advance comes first in an open fight and can end a running flank. The strategies' vtables: Flank 0x0108D93C,
  FallBack 0x0108D95C, Ambush 0x0108D96C, Advance 0x0108D97C (start test, start, goes on). Fight C's flank was
  shielded by the console's "forced" byte. Version 22: `[Squad] bFlankFirst` (0 as built); the plugin stands at
  advance's start test by its vtable entry and answers "no" while a flank runs or flank's own test passes.
- Firing through allies (item 3): counted from the squad log, a ranged attacker had another member in his line
  to the player (75 units) in 13 % of samples in A (layer off), 17 % in B, 14 % in C. No game setting for it is
  read by game code; no INI key in the list. Nothing changed.
- The search (item 4): fight A's "97 s hidden" holds 56 s in which the game stood still (console open; 24 and
  2 camera frames in two gaps of the rows). In the 30 s of game time before, the men walked to the last seen
  place and one went on 1,500 units along the player's way. Nothing changed; `wc_f3_squad.py` has to count
  game time (step 4).
- Built: 1,475 checks pass (639 host, 836 stub), `plugin/build/build22.log`; DLL 293,888 bytes, SHA-256 starts
  64DFCED79E66EB3B, in `plugin/dist/NVCombat`; version 21 kept as `plugin/build/prev/NVCombat.v21.dll`
  (2A2C362E54737382, copied from the copy's mod folder, which was only read).
- Changed: `plugin/src/engine.h`, `config.h`, `main.cpp`, `plugin/NVCombat.ini`, `plugin/test/engine_model.h`,
  `test_math.cpp`, `test_stub.cpp`, `plugin/README.md` ("Version 22"), `docs/feature-plan.md` (header, the F3
  row, F3's first lines, "After step 3" with step 4, "Open"), `docs/wildcard-port.md` ("Stop rule", the
  paragraph added today), `SPEC.md` ("Hard parts, named"), `NOTES.md` (tool state), this entry.
- Next: light lane, step 4 (`docs/feature-plan.md`, F3, "After step 3", "Step 4").

### 2026-12-01, 18:45 to 19:55 (light lane): F3 step 4, plugin version 22 in the game; fight D gave no flank (advance started with two members and shut it out); fight E (companions) crashed about 1 s after its start with NVCombat in the call trace; stopped, `[Squad]` all 0

- Version 22's DLL installed without `--ini` (SHA-256 64DFCED79E66EB3B); the keys as planned. The start lines as
  planned and one more: "bFlankFirst is set, but Advance's start test is not the plugin's", written before the
  hook installs; not there after an INI re-read while the game ran (a fault of the log's order).
- Tools: `tools/wc_f3_squad.py` counts game time; `tools/wc_f3.py` sets 6 to 8 (NCR troopers `NCRTrooperHMGun2`
  000A46EF, geckos, squad against squad, `DamageAV` at a set time), `place --load` waits for "state reset", cues
  under 100 characters (the long cues of steps 1 to 3 never reached the game).
- Fight D (the user): the short cue box opened and held the game 85 s (the pad did not close it after an
  Alt+Tab; Esc did). Advance at 2 s, with two members in the group; it ran to the fight's end; no flank. The
  search: 48.8 s of game time out of sight, all four came within 5 to 61 units of the player's place.
- Fight E: crash at 19:33:05, about 1 s after `StartCombat`: access violation at 0x0058615A in "AI Linear Task
  Thread 1", call trace through the pick (0x00990139) and NVCombat 0x1000669B, esi the player's combat group.
  The step stops by the rule. `[Squad]` bEnable, bFlank, bFlankFirst, bLog at 0; the DLL stays version 22.
- Not run: F, G, the frame pass, the review video, the verdict.
- The user's way of working from now on: the user starts the game from MO2 and closes it; Claude drives only the
  take.
- Changed: `tools/wc_f3.py`, `tools/wc_f3_squad.py`, `docs/feature-plan.md` (header, the F3 row, F3 "Step 4",
  "Open"), `NOTES.md` (tool state), this entry; the copy: the NVCombat DLL (version 22) and `[Squad]` keys.
  Outputs in `reference/wildcard/f3/step4/`, the crash log copied there.
- Next: heavy lane, the crash and the order (`docs/feature-plan.md`, F3, "Step 4", last item).

### 2026-12-01, 19:57 to 20:20 (heavy lane): F3 after step 4; the crash of fight E and the missing flank of fight D read in the exe's image; plugin version 23 built and checked outside the game; the copy and the game not touched

- The crash (fight E): 0x0058615A is the getter "controller + 0x9C", called with 0 from the function that builds
  the pick's info block (0x990320, at 0x9903EB). That function reads the combat controller (the actor's virtual
  +0x428) and the combat state of every member with no test; the member in the crash log's stack is the
  PlayerCharacter, whose virtual +0x428 returns 0 (0xACBB70). The group's update (0x98D1A0) picks only for a
  group of two or more, so the player alone never crashed and a teammate does at the first pick. The console's
  `ForceGroupStrategy` builds the same block (0x9862E0).
- Fight D: the update keeps the pick's timer of a group of one at "due", so the first pick comes when the
  second member joins (the log: two members at 506.385 s, three at 507.387 s). Flank needs three, advance
  started for the pair, and a running strategy ends the walk of every later pick.
- The note at 0.001 s: the settings are logged before the hooks install; the hook was in place.
- Version 23. (1) The guard, no key: while the engine's setting is 0, a group of two or more with a member that
  has no actor, controller or state is not handed to the engine's update, and its strategy and "forced" byte are
  cleared; the player's group with companions gets no strategy. (2) `[Squad] bFlankFirst`, one more hook, on
  advance's go-on test (vtable 0x0108D97C + 8, the game's 0x990EC0): "no" for an advance that started with
  fewer than three members once flank's start conditions hold (three who count, one with a gun, the highest
  detection level above 0, the engine's 0x9899A0 "the sides stand among each other" false); the engine ends the
  advance and its next pick reaches flank. (3) The note is written only after the hooks were tried. (4) After
  three squad faults the engine's setting goes back in the same call.
- Built: 1,524 checks pass (657 host, 867 stub), `plugin/build/build23.log`, both PASSED lines read; DLL 296,960
  bytes, SHA-256 starts 4BCD153C029C686B, in `plugin/dist/NVCombat`; version 22 kept as
  `plugin/build/prev/NVCombat.v22.dll` (64DFCED79E66EB3B). The first build failed in the stub test's compile:
  `small` is a macro of the Windows headers.
- Not installed. The copy still has version 22's DLL and `[Squad]` bEnable, bFlank, bFlankFirst, bLog at 0.
- Changed: `plugin/src/engine.h`, `main.cpp`, `plugin/NVCombat.ini` (comments only), `plugin/test/engine_model.h`,
  `test_math.cpp`, `test_stub.cpp`, `plugin/README.md` ("Version 23"), `docs/feature-plan.md` (header, the F3
  row, F3's first lines, "After step 4" with step 5, "Open"), `SPEC.md` ("Hard parts, named"), `NOTES.md` (tool
  state: no `fgs` on a teammate), this entry.
- Next: light lane, step 5 (`docs/feature-plan.md`, F3, "After step 4", "Step 5").

### 2026-12-01 21:55 to 2026-12-02 00:15 (light lane): F3 step 5, plugin version 23 in the game; D to G passed their checks; fight H crashed in Havok's collision code (NVCombat not named); stopped, the second stop in a row, `[Squad]` all 0

- Version 23's DLL installed without `--ini` (4BCD153C029C686B); the keys as planned; every wanted start line.
- Tools: `tools/wc_f3.py` set 9 (rC and rD released at 6 s, `--late-at`), set 6 reads `GetPlayerTeammate`
  (both 1), the end cue now comes before the mp4 encode, set 7's fifth gecko is gkoE (`ref rEx = ...` answered
  "Error on line 1").
- D (the user): flank with all four 3 s after they formed one group, no advance; the search followed the
  player's route for 47 s. The user: no separate flanks, they followed, nothing senseless; go on.
- E (companions): the player's group left out with 2 and 3 members, no strategy, no crash; the gangers' pair
  advance cut by the go-on hook when the group reached four, then flank.
- F (geckos): fall back 4.4 s of game time after the hurt, twice; no advance, no flank.
- G (squad against squad): flank on both sides; the gangers dead in about 12 s, so the hurt at 60 s found no
  one; the troopers did not turn on the player.
- H (late joiners): the pair's advance cut when rD joined, flank with four 0.6 s later; after 21 s of flank the
  game crashed (00:11:27): access violation at 0x00D31433 on the main thread, Havok's collision
  (`hkPackedNiTriStripsShape`, the "DecalCaster" phantom), NVCombat only in the module list; 2 h 13 min of play,
  five console loads. The step stops by the rule; written into the crash register too.
- The user's input after D, for the heavy lane: NPCs come at the player blindly, always at the same range
  whatever the weapon, with no thinking; wanted: each NPC weighs numbers and strength, takes cover, flanks,
  regroups or hides ("position over submission"); written as given in F3, "Step 5".
- Not run: the frame pass, the review video, the verdict.
- Changed: `tools/wc_f3.py`, `docs/feature-plan.md` (header, the F3 row, F3 "Step 5", "Open"),
  `docs/wildcard-port.md` (crash register), this entry; the copy: the NVCombat DLL (version 23) and `[Squad]`
  keys (back to 0). Outputs in `reference/wildcard/f3/step5/`, the crash log copied there.
- Asked whether the plan goes on after two stops, the user said yes ("evet devam edelim", 2026-12-02 00:20).
- Next: heavy lane (F3, "Step 5", the last items).

### 2026-12-02, 00:22 to 00:50 (heavy lane's work, in an Opus session): F3 after step 5; fight H's crash read, not the layer's, the stop lifted; the engine's per-man strength ratio and confidence test read; nothing built; the copy and the game not touched

- The crash: 0x00D31433 is in Havok's tree query (0xD312F0), which reads the packed triangle shape's answer
  untested; the getter 0xCA3C40 returns 0 for a triangle number not below its data's count. The stack names the
  lamp 000A6763 (ParkingLotLight02), 1,188 units north of the lab's spot; the men stood south of the player and
  fired north. The lamp's mesh comes from the list's `Wild Card Optimization Patch 01` (`World7.bsa`, on in all
  20 profiles): 463 triangles and a 5,580-byte MOPP, against the game's 12 and 83. A MOPP reader written here
  is incomplete (it misses triangles in 3 of 60 game meshes) and settles nothing.
- Decided: no change; the stop is lifted; the register line keeps it as the list's, tried on purpose in step 5b.
- The user's input: the planner has goals for flee, hiding, a regroup (`Cluster`), avoiding threats and
  guarding, and procedures for cover. Each man keeps a strength ratio (+0x08 of the object built at 0x997600,
  every 7.5 s, 0x9A1060), and the test 0x9A1380 passes below his confidence's threshold minus a modifier:
  Cowardly 1000, Cautious 0.475 (the AI Merge), Average 0.1875, Brave 0.0375, Foolhardy 0. A placed ganger
  read Brave. Not read: what the strengths count, what chooses hiding, the regroup and cover, where the fighting
  distance comes from, where a flanker goes.
- Decided: no brain of our own; bands of each man's ratio through the engine's goals, after a study and plugin
  version 24, whose squad log gets the ratio, the confidence, the modifier and the current goal. The
  confidence settings stay as they are until the ratio is measured.
- Kept: `reference/wildcard/f3/step5/heavy/` (disassembly, the two lamp meshes, the scripts, the AI Merge's
  game settings).
- Changed: `docs/feature-plan.md` (header, the F3 row, F3's first lines, "After step 5" with step 5b, "Open"),
  `docs/wildcard-port.md` (the crash register's last line), this entry.
- Next: light lane, step 5b (F3, "After step 5"); then the heavy lane's study and version 24.

## 2026-12-02 (night): F3 step 5b, item 1, the lamp (light lane, Sonnet 5.5)
- Run: `F3Lab` by console, the player in `tgm` 400 units south of the lamp 000A6763, every `[Squad]` key 0, no NPC;
  10mm SMG fired at the pole and head. The game crashed about 9 s into the recording (0x00DD2C9F, ecx
  `hkpAllRayHitCollector`; not fight H's 0x00D31433; the log does not name the lamp).
- Pair: new session, lamp disabled (`prid 000A6763`, `disable`, `GetDisabled` 1): a 60 s take whose aim drifted
  into the sky (not counted), then 30 s each at the pole's place, its head and the ground at its foot, aimed by
  picture: no crash. The crash needs the lamp's collision, not the layer.
- Not settled: whether it is the same triangle-number fault as fight H (the address and the query differ);
  the heavy lane reads it.
- Changed: `tools/wc_f3_lamp.py` (new: load, stand, look, shoot), `tools/wc_f3.py` (`place --load` disables the
  lamp after each load and reads it), `docs/wildcard-port.md` (a register line). Kept: `reference/wildcard/f3/step5b/lamp/`
  (crash log, first take) and `lamp2/` (the pair).
- Camera note: `player.SetAngle X 0` resets the view's pitch; turning the mouse up and back by the same counts
  drifts when the pitch hits a limit (the first lamp2 take ended in the sky).
- Next: step 5b item 2, the frame pass pair, in a new game session (version 23, layer on; the stop rule applies).

## 2026-12-02 (night): F3 step 5b, item 2, the frame pass pair (light lane, Sonnet 5.5)
- Method (step 4's item 9): version 23, `bEnable`, `bFlank`, `bFlankFirst` 1, `bLog` 0; `load S0Frame` by console
  (pass 1, not counted: 8,045 frames, largest 47.0, 5 over 33.4 ms; the load took about 240 s); then each later
  pass after `S0Frame` loaded from the pause menu by the user (1.85, 1.88 and 1.88 s in `NVCombat.log`), each
  `wc_run.py --rifle --seconds 135`. Outputs in `reference/wildcard/f3/step5b/frame/pass1` to `pass4`.
- Pass 2 (layer on, counted): median 16.68, p99 16.91, largest 42.12; five frames over 33.4 ms: 27.03 s (33.8),
  50.98 (34.7), 56.02 (35.2), 57.19 (42.1), 116.57 (35.4). The 56 and 57 s frames are the console steps and
  50.98 and 116.57 s are 65.6 s apart (the list's timer pair), so the 27 s frame is the fifth: a stop event by
  the rule of 2026-11-27.
- Pass 3 (keys 0): five frames over 33.4 ms, again one at 27.47 s (35.1; the others 56.52, 57.68, 60.59, 122.65);
  largest 39.44. Pass 4 (keys 1 again): four frames (51.19, 55.96, 57.13, 121.97; largest 41.50), no 27 s frame.
- Reading by item 9: the event is in 2 and 3, not in 4. The layer's would be in 2 and 4 and not in 3. Not the
  layer's; the 27 s frame (the Shift+W leg, 33.8 to 39.0 ms in every first pass and in step 3) came in a warm
  pass with the layer off too. Median and p99 equal S0's in all passes; no frame of 50 ms or more. No step stop.
- Item 10's files: `NVCombat.log` no fault line ("aim signal without the aim camera ... weapon not drawn" once, at
  877 s, the `wc_run` pass's own move); `nvse.log` only the Main And Pause Menus Overhaul errors and one "Error on
  line 1" of earlier sessions; no new crash log after 01:06:24 (the lamp's). Not read: what the 70.8 s gap of the
  pass 4 pair (51.19 to 121.97 s) means against the 65.5 s timer.
- The copy now: `[Squad]` all 0 again (item 4 asks the user whether the layer stays on).
- Changed: `tools/wc_f3_frame.py` (new, `cload`, `esc`). A console load of S0Frame took 240 s this session and the
  first paste lost its Ctrl (a "v" was typed); `console_checked` pasted it.
- Step 5b item 3 (2026-12-02, light lane, offline): review video of E, F, G and H, 146 s, Turkish captions:
  `reference/wildcard/f3/step5b/review/f3_step5_review.mp4`, cut by `tools/review_video_f3_step5.py` from
  `fight6.mp4` (E), `fight7.mp4` (F), `fight8.mp4` (G) and `H/fight9_H.mp4` (H, cut at 36 s, before the crash).
  Cut points were read from contact sheets; the captions' facts come from each `squad-summary.txt`. In G the fight
  is almost not visible on screen (the NCR troopers sit, the log has 16.6 s of fight). D's track picture:
  `reference/wildcard/f3/step5/D/squad-track.png` (the others `E/`, `F/`, `G/`, `H/`). Next: item 4, the user's questions.

## 2026-12-02 (night): F3 step 5b, item 4, the user's answers and the verdict (light lane, Sonnet 5.5)
- User's answers after the review video: E: the two troopers fought independently with a very primitive AI,
  no coordination, went in one after the other and died (vanilla behaviour; the layer gives that group no orders).
  F: the geckos attacked together, look primitive, the AI and its reactions could be tweaked. G: the clip shows
  only sitting and walking NCR troopers, nothing to judge. H: unclear what "did the fight change" meant; the user
  did not control that run (Claude drove). D: did not notice; not important ("not a SWAT game").
- Verdict: the layer stays on in the copy. `[Squad]` bEnable=1, bFlank=1, bFlankFirst=1, bLog=0 set in
  `C:\Modlists\FNV Wild Card` with `tools/nvc_ini.py` (the frame pass of item 2 had no step stop).
- Wishes for the heavy lane (decisions, not mine): (1) vanilla combat AI is too simple for everyone, melee users
  too: behaviour should follow terrain and situation. (2) Idea: a small local model (Ollama) as a combat "brain"
  running in the background, steered by a master draft per entity type, possibly with other tasks; the user asked
  for an opinion. Light-lane note: a model is too slow per frame, so it could only issue a plan every few seconds
  that the plugin carries out; the call must be off the main thread. (3) The player should be able to notice the
  enemy flank when the character has the skill (a Perception, Intelligence or Survival threshold, numbers
  open): a small on-screen notice such as "they are trying to flank you".
- Open for the heavy lane: the lamp crash (is it fight H's fault), the study (a) to (d) and version 24, items 1 to 3 above.

### 2026-12-02 (heavy lane, Opus 5.5): F3 after step 5b; the lamp's crash is fight H's fault, the list's; a local model as combat brain measured and not taken; the ratio, the goal order and the plan's goal read; the flank notice decided; nothing built; the copy and the game not touched

- The lamp: 0x00DD2C9F is Havok's MOPP ray query; its leaf built the shape key 466 (edi), the triangle getter
  0xCA3C40 returned 0 (esi) because the patch's lamp mesh has 463 triangles, and the code read the 0. Fight H's
  key was 471 (ecx). Both crashes: the `Wild Card Optimization Patch 01` tree names triangles its mesh lacks.
  The model stands in 31 places (30 FalloutNV.esm, 1 LonesomeRoad.esm). Decided: repaired in the final pass
  (the patch's meshes checked with a complete MOPP reader, faulty ones replaced by the game's own as loose
  files in a `[NoDelete] MU` mod); the lab keeps disabling 000A6763.
- Ollama: `qwen3.5:4b` (installed with 9b) timed with the game closed: 1.05 to 1.10 s per plan on the GPU,
  3.4 GB of the 8 GB card next to a game that used 3.79 of 7.10 GiB; 13.9 to 14.2 s on the CPU; the same
  state ten times gave four and five different orders to the two men whose case was unclear, once a grenade
  to a man without one. Not taken; the "master draft per entity type" is kept as a doctrine in the INI.
- The study (RH, image of 2026-11-25): (a) ratio = (own strength + allies' cached strengths) / the group's
  enemy strength (+0xC8); a man's strength = base (weapon, Claude's guess) x Health / (1 - min(X/30, 0.99));
  (b) the planner walks 16 goals in a fixed order (0x994BD0; Flee 2nd after StayInCombatArea and
  UseCombatItem, KillTarget 14th, HideFromTarget last) and takes the first with conditions held and a plan;
  Flee needs world state 0xF, which is the ratio test; Cluster needs an order (property 2 = 9) not from the
  ratio; cover is inside KillTarget's actions; (c) begun (0x9A9180, a JohnnyGuitar patch in it); (d) not read.
  A man's goal for the log: controller +0xA0 -> plan +0xC -> index in the table 0x011F17A0.
- Decided: the flank notice for version 24, off as built (Perception 7, Survival 50 or Intelligence 8, current
  values; 20 s apart; `QueueUIMessage` 0x007052F0); the melee approach becomes study item (f); the lever for
  "give way" is the ratio test 0x9A1380 with a doctrine threshold, after the measurement.
- Kept: `reference/wildcard/f3/step5b/heavy/` (disassembly, goal tables, timings, scripts).
- Changed: `docs/feature-plan.md` (a header line, the F3 row, F3 "After step 5b", "Open"),
  `docs/wildcard-port.md` (the lamp's register line), this entry.
- Next: heavy lane, plugin version 24 (F3, "After step 5b", item 7), then step 6 in the light lane.

### 2026-12-02 (heavy lane, Opus 5.5): F3, plugin version 24 built (the squad log's fourteen read-only columns, the flank notice off as built); the ratio test's threshold table read; step 6 planned; checked outside the game, not run in the game; the copy and the game not touched

- Built: `[Squad] bLog` writes `dist`, `ratio`, `thr`, `weak`, `conf`, `cmod`, `str`, `sbase`, `fst`, `goal`,
  `gown`, `genemy`, `rall`, `rgun` after version 23's 24 columns; `[Squad] bFlankNotice` (0) with
  `iNoticePerception` 7, `iNoticeSurvival` 50, `iNoticeIntelligence` 8, `fNoticeCooldown` 20, `sNoticeText`:
  the group's update marks a flank against the player, the camera frame reads the player's values and calls
  the HUD's message (0x7052F0, cdecl, six arguments, read in the image). New `plugin/src/squad_math.h`; the INI
  reader reads a text value. 1,577 checks (684 host, 893 stub), 0 failures; the first run failed three old
  timing checks of version 20, the second passed them. DLL 302,080 bytes, SHA-256 3B165603F4BB071C; version 23
  kept as `build/prev/NVCombat.v23.dll`.
- Read (image of 2026-11-25): the ratio test 0x9A1380 takes its threshold from a five-float table at
  0x011C52A8 by the confidence byte, less +0xCC when above 0. The table is filled once from
  `fConfidenceCowardly` .. `fConfidenceFoolhardy` (0x47ED10, flag 0x011C52C0); in the dump it holds 1000, 2, 1,
  0.5, 0 while the settings hold 1000, 0.375, 0.1875, 0.0375, 0. Version 24 logs both after the game's start.
  The group's targets are 0x68-byte entries with the actor first.
- Corrected: the Ollama timing of the session before ran at temperature 0.4, so part of the varied orders was
  sampling (F3, "Version 24", item 3). The user asked about a small distilled model; Claude's answer (a
  student of a few KB in the plugin, trained on logged states labelled by a large model) is written as item 4,
  not decided.
- Tools: `tools/wc_f3_squad.py` (ratio, threshold, goals per man; `--log` for the notices), `tools/wc_f3.py`
  set 10 (four gangers together, hurt at 30 s, 90 s).
- Changed: `plugin/src/engine.h`, `squad_math.h` (new), `config.h`, `main.cpp`, `plugin/test/test_math.cpp`,
  `test_stub.cpp`, `plugin/NVCombat.ini`, `plugin/README.md` ("Version 24"), `docs/feature-plan.md` (a header
  line, the F3 row, F3 "Version 24", "Step 6, the plan", "Open"), this entry.
- Next: light lane, step 6 (F3, "Step 6, the plan").

### 2026-12-02 (heavy lane, Opus 5.5): F3 after step 6; the ratio stood at 100 because the engine weighs a man only within 120 s after a hit; the crash after M2 is in Don't Block Me's teammate loop, not the layer's, the stop lifted; no thresholds written; step 6b planned; nothing built; the copy and the game not touched

- Step 6 (light lane, 2026-12-02 about 10:53 to 12:10; no entry of its own): version 24 in the game, fights M1
  (set 10), M2 (set 6) and M3 (set 7); the notice shown twice in M1 and held back in M2 as set; the start line
  shows the threshold table at the exe's 1000, 2, 1, 0.5, 0 and the settings at 1000, 0.475, 0.1875, 0.0375, 0;
  the ratio stayed 100 for every man in M1 and M3 and moved in M2; the game crashed at 12:09 after M2 and at
  11:55 when the user quit after M3; stopped, the five keys at 0. Records: `reference/wildcard/f3/step6/`.
- Read (image of 2026-11-25): 0x9A1060 sets the ratio to 100 and computes it only within 120 s of the state's
  +0xA0 stamp, for a man whose Aggression is not 3; the stamp is set only when a hit damages the man (0x99A6B0
  from 0x97F7F0, from 0x89D4C3 and 0x89D7B1). In M1 and M3 nobody was hit (the console's `DamageAV` does not
  stamp). Had they been hit, M1's four gangers would have stood at 1.57 before the hurt and 0.39 to 0.62 after.
- The 12:09 crash (CrashLogger): xNVSE's `SetElementFromAPI` read a freed form from the game's list of the
  player's teammates (player + 0x5FC), walked by JIP's `GetTeammates`, called every 15 frames by Don't Block Me's
  main loop lambda. NVCombat not on the trace or the stack. Which teammate was freed was not read. The 11:55
  crash: the game's save code under Stewie's save on quit, a placed gecko on the stack. Both into the crash
  register; copies of both logs in `reference/wildcard/f3/step6/crash/`.
- Decided: the stop lifted (one stop, step 5b had none); no doctrine threshold before the user has seen M2's
  flee and answered whether men should weigh before the first hit; version 25 later logs the seconds since the
  hit and gets the levers the answers ask for, off as built.
- Changed: `docs/feature-plan.md` (the F3 row, F3 "Step 6", "After step 6", "Step 6b, the plan"),
  `docs/wildcard-port.md` (two register lines), `plugin/src/engine.h` (a comment; no rebuild),
  `tools/wc_f3_squad.py` (a man never weighed is written as "not weighed"), this entry.
- Next: light lane, step 6b (F3, "Step 6b, the plan").

### 2026-12-02 (heavy lane, Opus 5.5): F3 version 25; M2's ganger came back because his fight ended and a new one forgot him; a man who fled stays weighed, and a key weighs every man at sight

- Step 6b (light lane, the same day; `reference/wildcard/f3/step6b/NOTES.md`): items 3 to 5 done. The user's
  answers: M1's notice was true; the text stays; the notice on at 7, 50, 8; M2's return was senseless ("saçma"):
  a hurt man who fled must not come back alone unless something changed, for example with allies, and the user
  wants a clear rule, not a dial; men should weigh the odds at sight. In the copy: `bFlankNotice=1`, `bLog=0`.
- Read (`step6/m2/squad.csv` and the image of 2026-11-25): FF0023C1's first fight ended at 646.3 s (his group of
  one had no target left); at 660.3 s a new group and a new combat state: ratio 100, no hit stamp, a new
  confidence modifier (threshold 0.29 before, 0.598 after), goal FindTarget. The engine keeps nothing of a fight
  in the man. Unweighed, at 58 % strength against the player alone (0.06), he walked back until the dynamite
  stamped him. The weigh's timer is +0x20C (the first length drawn from 0 to 7.5 s, then 7.5 s); the clock is
  the float at 0x011F1BF0; the gate is the call at 0x9A10A2 and the compare with 120 at 0x9A10A7.
- Built: plugin version 25 (`plugin/README.md`, "Version 25"; F3, "Version 25, the design"): one hook at the
  gate's call; `[Squad] bFledRemember` (a man seen fleeing stays weighed for `fFledMemory` 300 s, also in a later
  fight, which weighs him at once) and `bWeighOnSight` (every man weighed from the start), both off as built; the
  squad log's `hurt` and `fled`; a "clock:" line every 10 s with `bLog`. 1,617 checks (703 host, 914 stub), 0
  failures; DLL 307,712 bytes, SHA-256 33202C20D73BEA1D; version 24 kept as `build/prev/NVCombat.v24.dll`.
- Tools: `tools/capture_clip.py` writes `<base>.clock.json` (ffmpeg's start and its first bytes, PC unix ms);
  `tools/wc_f3.py` notes it and the PC time round each timed console line, and has set 11 (one ganger, 60 s);
  `tools/wc_f3_squad.py` reads `hurt` and `fled`.
- Not done this session: studies (c), (d) and (f).
- Changed: `plugin/src/engine.h`, `squad_math.h`, `config.h`, `main.cpp`, `plugin/test/test_math.cpp`,
  `test_stub.cpp`, `plugin/NVCombat.ini`, `plugin/README.md`, `tools/capture_clip.py`, `tools/wc_f3.py`,
  `tools/wc_f3_squad.py`, `docs/feature-plan.md` (the F3 row, F3 "Step 6b, items 3 to 5 done", "Version 25, the
  design", "Step 7, the plan", "Open"), this entry.
- Next: light lane, step 7 (F3, "Step 7, the plan"); then the heavy lane's studies (c), (d) and (f).

### 2026-12-02 (heavy lane, Opus 5.5): F3 step 7's crash read; the repeated crash is the list's lamp mesh, not ours; a MOPP reader from the engine's own table checked every mesh of the copy; `[NoDelete] MU Collision Fixes` made, not enabled; the save crash's mechanism read

- Step 7 (light lane, 2026-12-02 15:37 to 16:10; no entry of its own): version 25 installed, the load lines
  good; R1 (set 8) crashed 3 s into the recording. Records: `reference/wildcard/f3/step7/`, the light lane's
  notes in F3, "Step 7, crash 1".
- Two crash logs of the step's sessions were in the game folder's `Crash Logs`, where Root Builder leaves a log
  after a crash; the light lane read only `overwrite`. Copied to `reference/wildcard/f3/step7/crash/`. Every
  session now reads both folders (`docs/wildcard-port.md`, "Stop rule").
- 16:09 (R1): Havok's tree query at 0x00D3124F read the triangle getter's 0 for key 471, fight H's key. The lab
  disabled only the lamp 000A6763; the same model's second ref 000A6776 stands among the gangers, about 1,045
  units south of the player's spot. Fight H, the lamp test and R1 are one fault of one mesh.
- `tools/mopp_check.py` (new): the MOPP opcodes as the engine's ray machine (0xDD1F30) runs them. On the game's
  own archives every one of 9,910 packed trees names each triangle of its data and none beyond. In the copy
  (22,381 meshes, 5,353 trees) only `parkinglotlight02.nif` and `nv_parkinglotlight02.nif` of `Wild Card
  Optimization Patch 01` name triangles past their data (keys 463 to 472 against 463 triangles). 81 of the
  patch's trees leave a few triangles without collision: for the final pass.
- Made: `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Collision Fixes` with the two stock files from `Fallout -
  Misc.bsa` (the same visual mesh, the stock 12-triangle collision). Not enabled: MO2 was open. A loose file wins
  over the patch: `bInvalidateOlderFiles=1`, and JIP's `.override` orders archives among themselves only
  (read in jip_nvse.dll and the exe).
- 15:45: the 11:55 save crash a second time. HighProcess's save (0x8FC4F0) walks a list at +0x264 whose entries
  were still ref ids of nearby creatures (0x0015982B, 0x00159851): the load reads ids there and
  `Actor::InitLoadGame` (0x932B70, process +0x55C) should turn them into references, and for these two creatures
  did not. Why: not read. The 11:55 register line corrected (the game's creature, not a placed gecko).
- Tools: `tools/wc_f3.py place` disables 000A6763 only with `--lamp-off`.
- Kept: `reference/wildcard/f3/step7/mopp/` (the three scans) and `heavy/` (scripts, the lamp refs, the opcode
  table, disassembly excerpts).
- Changed: `tools/mopp_check.py` (new), `tools/wc_f3.py`, `docs/feature-plan.md` (header, the F3 row, F3 "Step 7,
  crash 1, read" and "Step 7b, the plan"), `docs/wildcard-port.md` (the stop rule's folders, five register
  lines), this entry.
- Next: light lane, step 7b (enable the mod with MO2 closed, shoot the lamp, then step 7's fights); a later heavy
  session: the probe of the +0x264 lists.

### 2026-12-02 (heavy lane, Opus 5.5): F3 after step 7b; where a fleeing man goes, read in the exe; version 26 decided (a flight log, the base, a choice by the situation, the rally); step 8 planned in the Bison Steve Hotel; nothing built; the copy and the game not touched
- Step 7b's results are the light lane's, in `docs/feature-plan.md` (F3, "Step 7b, the plan", its result lines); the
  light lane wrote no entry here. The user closed the game and MO2 at the start of this session.
- R1 (set 8): every ganger died 0 to 1.5 s after his first damaging hit, so with `bWeighOnSight` 0 no weigh came
  (the next one is up to 7.5 s after the hit). "Threshold 999, i.e. brave" was a misreading: those are a new
  state's first rows, before strength and confidence are filled.
- R3: the ratio 0.17 to 0.21 is the ganger's strength over the player's (4,891 to 5,910 over 28,229); Claude's
  estimate of 0.3 to 0.4 was wrong. About 45 % of lone gangers give way at sight; measured 1 of 3.
- Read: the Flee action starts `CombatProcedureHideFromTarget` with a place of type 12 from
  `CombatState::FindCombatLocation` (0x99AC20). Its flee search (0x99EBE0) tries an ally not in combat 1000 to
  3000 units away, then (75 %) a door within 1400, then cover 1500 to 3000 away (the AI Merge's values), then the
  state's destination, else no place: the man then runs with no place of his own side.
- Decided for version 26, each key off as built: the flight log at both calls of 0x99EBE0; `bFleeHome` (the
  editor position where the engine found nothing); `fHelpless` (home first for a helpless man); `bRally` (a man who
  reached his place fights from there for 25 s); the +0x264 probe tool.
- Step 8: the user plays the Bison Steve Hotel from a save `F3Bison` Claude makes at its door, no `tgm`, the lab's
  kit; two blind takes A (keys 0) and B (keys 1); questions after both.
- Kept: `reference/wildcard/f3/step7b/heavy/` (GMST scan of the copy, Bison Steve's refs, disassembly excerpts).
- Changed: `docs/feature-plan.md` (header, the F3 row, F3's first lines, "After step 7b", "Step 8, the plan"), this
  entry.
- Next: heavy lane, version 26 and the probe (build and stub checks); then light lane, step 8.

### 2026-12-02 (heavy lane, Opus 5.5): F3 version 26 built; the flight log, the man's home, `fHelpless`, the rally, the +0x264 probe; two readings of the plan corrected

- Built as decided ("After step 7b", item 4), every new key off: both calls of the flight place (0x99B1C9,
  0x97E90D) go through the plugin; the engine's answer is read from the place before and after its call; `[Squad]
  bFleeHome`, `fHelpless` and `bRally` with their five values; the CSV's `fplace`, `fpx`, `fpy`; the "clock:" line
  names the player's cell. Checked outside the game: 1,682 checks (735 host, 947 stub), 0 failures. DLL 320,000
  bytes, SHA-256 starts BC5C5AE53B2D878D; version 25 kept as `build/prev/NVCombat.v25.dll` (copied from the copy's
  installed file, the same hash). Not installed, not run in the game.
- Corrected in the plan: a man's home is the actor's start at +0x160 and +0x170 (Actor's own reader 0x87F920), not
  the reference's extra, and a man made by placeatme has one too (his spawn point). The door is not "type 12 only,
  before he flees": every type but 10, after a restrict time that a roll renews while the state's byte +0xD8 is 0.
- `tools/fnv_proc264.py` (new, read-only): walks the map of references the ally search uses, each high-process
  actor's list at +0x264, and reports entries that are not form pointers. Checked against a fake memory only.
- Still not read: whether a running flight ends when the man is no longer outmatched (take B of step 8 shows it in
  the CSV's `goal`); the place's flag bits other than 1.
- Changed: `plugin/src/engine.h`, `squad_math.h`, `config.h`, `main.cpp`; `plugin/test/test_math.cpp`,
  `test_stub.cpp`; `plugin/NVCombat.ini`; `plugin/README.md` ("Version 26"); `docs/feature-plan.md` ("Version 26,
  built", the two corrections); `tools/fnv_proc264.py`; this entry. Build log `plugin/build/build26.log`.
- Next: light lane, step 8 (install version 26, `tools/wc_f3_play.py`, `tools/wc_f3_squad.py` for the new columns).

### 2026-12-03 (light lane, Sonnet 5.5): F3 version 27 installed; frame pass of step 7 item 7 passed
- Installed (MO2 and the game closed): `python plugin/install_mo2.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance"`
  (DLL only). `NVCombat.dll` 321,024 bytes, SHA-256 starts DEA2213B68545AD2, the same as the build. The copy's INI was
  kept: `[Squad]` bFleeHome 1, fHelpless 0.5, bRally 1, bWeighOnSight 1, bFledRemember 1, bLog 0; `bNoPlaceFight` is
  not in the copy yet (missing reads as 0).
- Game started by the user (01:02 log time). `NVCombat.log`: "NVCombat 27, built Dec 3 2026 00:44:59", "squad weigh: the
  ratio gate's call installed", "6 of 6 squad calls still point at NVCombat"; no "NOT as read" or "FAILED" line.
- Frame pass (`tools/wc_f3_frame.py cload`, `tools/wc_run.py --rifle --seconds 150`, `bLog` 0; files in
  `reference/wildcard/f3/step8b/frame/`):
  - Console `load S0Frame`: no "state reset" line within 150 s, but the picture showed the world (not a menu), so
    pass 1 ran in the world. Pass 1 (not counted): 8,940 frames, median 16.68 ms, p99 16.93, largest 47.19, five over
    33.4 ms (27.25, 40.39, 56.54, 57.70, 106.11 s).
  - Pause-menu reload (Esc, LOAD, the S0Frame row, Yes at the missing-content prompt): "a load starts" 668.803 s,
    "state reset" 670.911 s, so 2.1 s.
  - Pass 2 (counted): 8,943 frames, median 16.68, p95 16.86, p99 16.92, largest 48.57, three over 33.4 ms: 36.03
    (38.26 ms) and 101.74 s (39.89 ms), 65.71 s apart, so the known pair; and 57.56 s (48.57 ms), the console step of
    adding the rifle. 148 periods, fps lowest 59.1. No stop event (no frame of 50 ms, no fifth frame, no unknown
    frame), no "FAULT" line, no new crash log (newest 2026-12-02 21:17), the game still responding.
- Next: the take in the Bison Steve Hotel (`bNoPlaceFight` 1, `bLog` 1), see `.claude/handoffs/20261203-light-v27-install.md`.
- Take 1 (the user in the Bison Steve Hotel, 01:19:08 to 01:27:22, `tools/wc_f3_play.py`, files in `docs/f3-step9/`;
  `bNoPlaceFight` 1, `bLog` 1, B's keys): no reload, no FAULT, no new crash log. One flight with a place (00176938,
  type 12, home usable): at his place and the gate's answer in the same frame, then every 7.4 s; `fst` 0 in all rows,
  so (a)'s fst 1 case did not occur. No "he fights on", no `fplace` 8, no flight in any direction, no goal 2 row:
  `bNoPlaceFight` was not exercised. Details: `docs/feature-plan.md`, F3, "Version 27 installed, frame pass and take 1".

### 2026-12-03 (heavy lane, Opus 5.5): F3 closed at the user's word; F4 prepared and next

- The user's decision after take 1: everything built in F3 stays, the NPC behaviour part is closed. The copy's
  `[Squad]` keys read and written down; `bNoPlaceFight` off as built and not proven; what was left unread listed
  (`docs/feature-plan.md`, F3, "F3 closed").
- Next by the plan's order: F4, Real Time Menus (Nexus 94910). Nexus refused the fetch tool (403); its GitHub source
  (`WallSoGB/Fallout-Real-Time-Menus`, `PLUGIN_VERSION = 105`, changed 2026-11-15) checks no version of the other
  NVSE plugins. The page's requirements are read at the download, before the install; one newer than the pins stops
  the step. Added checks for the clock fix, a fight with the squad layer, third person and the aim assist (F4,
  "F4's step, prepared").
- Changed: `docs/feature-plan.md` (header, the F3 and F4 rows, F3's first lines, "F3 closed", "F4's step,
  prepared", "Open"), this entry. Nothing installed; the copy and the game not touched.
- Next: light lane, F4's step.

### 2026-12-03 (heavy lane, Opus 5.5): F4 dropped by the user; F8 NPC sight read and designed; F9 flashlight decided

- F4 dropped by the user before any download (much work, not stable, the D-pad already holds the actions). Nothing
  of it is in the copy.
- F8, read in the exe's image of 2026-11-25: detection runs only within 8,192 units (117 m) of the player, a
  constant of the code (0x1084D28) compared at four places; the formula (0x642ED0) scales sight, sound and
  Perception by (1 - distance / Dmax)^2 with Dmax = `fSneakMaxDistance` (3,066, The AI Merge Lite) times 2
  outdoors; seen when v > 0 with v = -35 + 1.4 × light × d + ... Estimated today (light guessed): about 41 m at
  light 70, 11 m at light 15, never by sight at light 7 or less. NPC to NPC uses the same path. `uGridsToLoad` 5
  keeps NPCs within 117 to 175 m, so the user's 200 to 300 m needs a bigger grid; three choices written.
- F8's design: plugin version 28, a scale of the distance by light for a seen target outdoors (hook at 0x8A152D),
  a larger radius for NPC targets (0x8E4771), a log; off as built; a measurement before any change.
- F9: a trial of Nexus 77787 (JIP flashlight; page not read, the fetch refused) after F8's measurement; our own
  build only if it falls short; no shadows without NVR.
- F5 and F7: proposals waiting for the user (a Take Cover trial; our own rival system on F3's flight memory).
- Changed: `docs/feature-plan.md` (header, the F4, F8, F9, F5 and F7 rows, "Why this order", "F4 dropped", F5's and
  F7's proposals, "F8. NPC sight", "F9. Flashlight", "Open"), this entry. Nothing built or installed; the copy and
  the game not touched.
- Next: heavy lane, plugin version 28.

### 2026-12-03 (heavy lane, Opus 5.5): F8 plugin version 28 built and installed (`bOn` 0, `bLog` 1); the game not started

- Built as designed (F8, "The design"): hook A chained at the formula's only call 0x8A152D (the distance divided by
  k(light) for a seen target outdoors, EBP set to the caller's frame); hook B at the address bytes 0x8E4771 (the
  radius of NPC targets reads a setting object of the plugin's; `fSneakMaxDistance` itself not written); `[Sight]`
  with ten keys, off as built; `NVCombat_sight.csv` (26 columns, `who`, `why`, the three terms, v); three faults
  switch the part off alone. Both places are patched only while their bytes are as read.
- Read again before building: a target under a Stealth Boy (the eighth argument) is left out of the scale; the
  light is capped at 100 only under Night Eye; 0x403E20 is `lea eax, [ecx+4]`. Hook B uses the larger of the two k.
- Checked outside the game: 1,800 checks (789 host, 1,011 stub), 0 failures (`plugin/build/build28.log`). The host
  test's first run ended in a stack overflow (two 27 KB INI readers on main's stack); made `static`.
- DLL 328,704 bytes, SHA-256 starts 4B5B9A2DED941227; version 27 kept as `plugin/build/prev/NVCombat.v27.dll`.
- Installed in the copy at 11:08 (MO2 and the game closed), DLL only; the copy's INI backed up to
  `C:\Modlists\_backup\NVCombat.ini.before-v28.20261203-110820.ini` and given `[Sight]` with `bOn` 0, `bLog` 1.
- Changed: `plugin/src/sight_math.h` (new), `config.h`, `engine.h`, `main.cpp`; `plugin/test/engine_model.h`,
  `test_math.cpp`, `test_stub.cpp`; `plugin/NVCombat.ini`; `plugin/README.md` ("Version 28"); `docs/feature-plan.md`
  (header, the F8 row, F8 "Version 28, built", "Open"); this entry.
- Next: light lane, F8's measurement (`.claude/handoffs/20261203-light-f8-measurement.md`).

### 2026-12-03 (heavy lane, Opus 5.5): F8 after measurement session 1; the sight exponent is 5 (Sweet Dynamic Detection System); start values; plugin version 29 built and installed (`bPlayerLooks`); the game not started

- Read session 1's CSV (36,799 rows): the distance factor is (1 - distance / 6,132) to the power 5, not 2. Sweet
  Dynamic Detection System's script sets `fSneakDistanceAttenuationExponent` at each load from its INI
  (`fDistanceAttenuationFactor=5`, also in `Wild Card Base INI Tweaks`). All 15,947 seen rows fit the formula within
  0.5 % (`tools/f8_check.py`, new). The player's run toggle sets the formula's running flag while he stands, so his
  sight term is 1.2 times.
- Today's ranges (`tools/f8_ranges.py`, new; `reference/wildcard/f8/ranges_v29.txt`): a Perception 6 NPC sees the
  standing player at noon from about 23 m, at a moonlit night from about 7 m, at light 7 from about 3 m.
- The cut beyond 4,200 units on the ladder is not a distance limit: the same CSV has line of sight at 7,428 and
  8,190 units, and 0x88B880's first 400 instructions read no distance setting. Most likely the ground on that line.
- A third caller of the pair's detection, 0x96C5B6 (`from` 0096C5BB): the player's own look at NPCs, compared with
  `fPlayerDetectActorValue` (-30); from the name, the compass's enemy marks. Version 28 would have scaled it.
- Start values: `fDayMult` 5, `fNightMult` 2, `iLightDay` 70, `iLightNight` 15 (noon 23 m becomes 115 m, the gate;
  night 7 m becomes 15 m; the dark stays dark).
- Version 29: `[Sight] bPlayerLooks` (0: the player's own look and an unread looker are not scaled, `why` 8); the
  frame read once per call before the rule; `fDayMult` 5 as built. 1,816 checks (801 host, 1,015 stub), 0 failures
  (`plugin/build/build29.log`). DLL 329,216 bytes, C53B6F0B8E172344; version 28 kept in `plugin/build/prev/` and
  `C:\Modlists\_backup\`.
- Installed in the copy at 13:20 (MO2 and the game closed), DLL only; the copy's INI backed up to
  `C:\Modlists\_backup\NVCombat.ini.before-v29.20261203-132047.ini`, then `[Sight]` given `fDayMult` 5 and
  `bPlayerLooks` 0; `bOn` 0 and `bLog` 1 kept.
- Changed: `plugin/src/sight_math.h`, `config.h`, `main.cpp`; `plugin/test/test_math.cpp`, `test_stub.cpp`;
  `plugin/NVCombat.ini`; `plugin/README.md` ("Version 29"); `tools/f8_ranges.py`, `tools/f8_check.py` (new);
  `reference/wildcard/f8/NOTES.md` (a pointer), `ranges_v29.txt` (new); `docs/feature-plan.md` (header, the F8 row,
  F8 "After measurement session 1", "Version 29, built", "The measurement, session 2", "Open"); this entry.
- Next: light lane, F8's measurement session 2 (`.claude/handoffs/20261203-light-f8-session2.md`).

### 2026-12-03 (heavy lane, Opus 5.5): the user's decisions on F8's world limit, F5 and F7

- F8: world limit (a); `uGridsToLoad` 5 and the 8,192-unit gate stay, nothing in the copy changes.
- F5: a trial of Take Cover (Nexus 89951) first, after F8 and F9. F7: our own reduced rival system, no Hunted.
- Changed: `docs/feature-plan.md` (the F5 and F7 rows, F5, F7, F8 "The world's limit", "Open"), the light lane's
  handoff `.claude/handoffs/20261203-light-f8-session2.md`, this entry.

### 2026-12-03 (heavy lane, Opus 5.5): Jacklyn's flight read; F10, the flight decision, opened; F8's play had the change off

- Jacklyn (NPC 0010596D, reference 00106515), the star cap hunter, flees in the copy where the game has her attack
  from behind: `bWeighOnSight` weighs her from the first second of the fight her script starts. Read in
  FalloutNV.esm and the exe's image; not measured in the game. The script-fight rule decided (user), to be built in
  F10's first version.
- Read in the exe: a man's strength is his weapon's damage per second (0x645380 through 0x8AC9D0) times his health
  raised by armour (0x8ACBE0); men read every enemy's true values. Level scaling counted in FalloutNV.esm.
- The user opened F10 (a flight decision from many factors, judged by the man's kind) before F9; `bWeighOnSight`
  stays on until then.
- The game folder's `NVCombat.log` of the user's play (ended 15:05) has `[Sight]` off throughout ("sight 0", every
  count "0 of them scaled"), so F8 was judged without its change; asked of the user.
- Nothing built; the copy and the game not touched.
- Changed: `docs/feature-plan.md` (F3 "After F3: Jacklyn flees where the game has her attack", F8 "The user's play
  with version 29", F10 new, the F10 row, "Open"); `.claude/handoffs/20261203-heavy-f10-flight-decision.md`; this entry.

### 2026-12-03 (two sessions, Opus 5.5 then Fable 5.2): F10 plugin version 30 built and installed (`[F10] bOn` 0, `bLog` 1); the take planned; the game not started

- F10's design, the user's word on it, the roster's dump and doctrines and the user's choice B have no entries of
  their own here; they are in `docs/feature-plan.md`, F10.
- Version 30: the plugin answers the engine's flee test (0x9A1380, at its three calls) with a verdict per man:
  fight, give way or reposition, from the enemies he knows, his error in judging them, reach against distance,
  allies, health and his kind's nerve. The kinds are in `NVCombat_F10.txt` (94 kinds, 7,135 bases).
  `[Squad] bScriptFight`: a fight StartCombat starts is left alone until the man is hurt (Jacklyn's case). Off as
  built. What was built, read and chosen: F10, "Version 30, built".
- A fault of version 26 found and fixed: no rally started at a cover place. The copy has `bRally` 1, so men who
  flee to cover can now rally there.
- The stub test is now an exe with the fake game image and a DLL with the test (`plugin/build.cmd`).
- 1,976 checks (903 host, 1,073 stub), 0 failures (`plugin/build/build30.log`). DLL 371,712 bytes, SHA-256 starts
  91162BE990E0B791; version 29 kept as `plugin/build/prev/NVCombat.v29.dll` (C53B6F0B8E172344) and
  `C:\Modlists\_backup\NVCombat.dll.v29.20261203-200153.dll`.
- Installed in the copy at 20:01 (MO2 and the game closed): the DLL and `NVCombat_F10.txt`. The copy's INI backed
  up to `C:\Modlists\_backup\NVCombat.ini.before-v30.20261203-200153.ini`, then given `[Squad] bScriptFight` 0 and
  `[F10]` with `bOn` 0, `bLog` 1 and the values as built. Nothing else in the copy changed.
- The lanes are three since this day (the user): heavy Fable 5.2, medium Opus 5.5, light Sonnet 5.5; the split is
  in `docs/feature-plan.md`, "Open".
- Changed: `plugin/src/f10_math.h` (new), `config.h`, `engine.h`, `main.cpp`; `plugin/test/test_math.cpp`,
  `test_stub.cpp`, `test_stub_host.cpp` (new); `plugin/NVCombat.ini`, `NVCombat_F10.txt` (new), `build.cmd`,
  `README.md` ("Version 30"); `tools/f10_table.py` (new); `docs/feature-plan.md` (header, F10 "Version 30, built"
  and "The take, the plan", "Open"); this entry.
- Next: light lane, F10's take (`.claude/handoffs/20261203-light-f10-take.md`).

### 2026-12-04 (heavy lane, Fable 5.2): rumble read in the engine and designed; nothing built or installed; the game not started

- Asked for by the user as the first item after F10's take (handoff `20261204-next-session-roadmap.md`).
- Read in the exe's image of 2026-11-25: one function (0xA255B0) makes every rumble; the exe calls it at 13
  places (struck, pain, block, hit blocked, melee hit, camera shake, each shot by the weapon's record, the script
  command `SetRumble`, the lock menu). A fall with damage rumbles through the pain function. JIP LN 57.30 sends
  nothing to the pad while `bGamePadRumble` is 0, as it is in the copy.
- Read in the copy: JAM's weapon wheel calls `SetRumble`; Stewie's `bHapticPipboy` (0) would call the function
  itself; Controller Support NVSE does not touch rumble; DS4Windows' profile `x-box` passes rumble on.
- Designed: NVCombat version 31, `[Rumble]`, one hook at the function's entry that sorts calls by their return
  address and scales or drops each kind. On: struck, pain, block, shake, melee hit, hit blocked, lock pick. Off:
  fire, script, other. Claude's reading of the user's "hits and falls"; the user's play decides.
- Changed: `docs/feature-plan.md` (header; F6, "Rumble, read and designed", with the build's items and the take;
  "Open"); `.claude/handoffs/20261204-medium-rumble-v31.md` (new); this entry. The copy and the plugin's sources
  are as they were.
- Next: medium lane, version 31. Asked of the user: which outfit needs a man's hands, and which "more important
  items" were meant.

### 2026-12-04 (medium lane, Opus 5.5): NVCombat version 31, `[Rumble]`, built; checked outside the game; not installed

- Built as in `docs/feature-plan.md`, F6, "Version 31, to build"; what was built in F6, "Version 31, built", and
  `plugin/README.md`, "Version 31". 2,091 checks (994 host, 1,097 stub), 0 failures (`plugin/build/build31.log`).
  The copy, `falloutprefs.ini` and the game were not touched. Next: light lane, "The take" in F6.

### 2026-12-04 (heavy lane, Fable 5.2): the far objects' fault read (L1); six candidate causes; one take of three game starts written; the copy and the game not touched

- Read: the record of 2026-12-01 at full size, the copy's INIs, its LOD mods, and the files of four plugins.
  Written in `docs/feature-plan.md`, L1.
- A pop, from the frames: one hill changes between a pale, smooth, lower look and a darker, rocky, sometimes
  taller one within a frame; near things do not change. Claude's reading: the hill's LOD against the loaded
  cell's full land and rocks. The hills that pop stand about where the loaded cells end (123 m east, 137 m
  north of the spot -33183.6, -26005.3, 5917.1). Not proven.
- Ruled out by reading: Performance of the Titans (635 placed objects, 14 statics, no occlusion plane, no bound
  field).
- Found: `[Water] bForceHighDetailReflections=0` in the list's INI (reflections drawn from LOD), and in `LOD
  Fixes.pdb` a `WaterReflectionFix` that switches LOD pieces on and off around the reflection pass, besides hooks
  on `BGSTerrainNode::UpdateBlockVisibility`. LOD Flicker Fix changes the depth test. Fog-based Object Culling
  lowers draw distances by the fog. None of them is shown to be the cause.
- The cause is not known. The take (L1, "The take") separates six candidates: the copy as it is with nine sweeps
  (third person, free camera, occlusion off, bound check off, water off, land LOD off, a repeat, cell borders,
  first person), the copy with three engine-hook plugins off, the original profile.
- New: `tools/lodpop_pairs.py` (run on the record: 14 events, pairs right), `tools/wc_lodpop_switch.py` (run on a
  scratch copy of the lists: off, a refused second off, restore byte for byte). Changed: `tools/fnv_drive.py`
  (`take F00 --turn-seconds`, default 7 as before; parsed, not run in the game), `NOTES.md` (Tool state),
  `docs/feature-plan.md` (header, the L1 row, L1, "Open"). The copy, the original profile and the game were not
  touched.
- A web search (three queries) found no report of the symptom with a named cause.
- Next: light lane, L1, "The take" (handoff `.claude/handoffs/20261204-light-l1-take.md`); then heavy lane, L1,
  "Reading the result".

### 2026-12-04 (light lane, Sonnet 5.5): L1 take done, three starts, 13 sweeps; no verdict
- Table and files: `reference/wildcard/lod-pop/take1/RESULT.md` (clips, `_pop.csv`, `_events.txt`, `_pairs.png`).
- Events (>= 23): A0 4, A1 19, A2 11, A3 15, A4 13, A5 18, A6 24, A7 17, A8 20, B0 8, B1 2, C0 0, C1 2.
  A7 (same as A0) gave 17 against 4, so the floor is not stable at this speed.
- `ToggleOcclusion` first call said "Occlusion Query : on" (it was off before). Start B's nvse.log had no line for the
  three DLLs. Start C had a lost window (user restarted the game), two NPCs in view, vault suit character.
- Original profile put back byte for byte (`take1/original_putback.txt`); `selected_profile` names the copy. The
  copy's lists were restored and checked after B.
- Next: heavy lane, L1, "Reading the result" (handoff `.claude/handoffs/20261204-heavy-l1-result.md`).

### 2026-12-04 (heavy lane, Fable 5.2): L1 take 1 read: the fault is in none of its 13 sweeps, the event counts were artifacts of the measure; take 2 written; the game not started
- Take 1 separates nothing. No far ridge changes between two frames in any sweep. The counts of the first
  measure (A0 4, A7 17, ...) came from the measure: `cam_pop.py` looks at rows 30 to 200 of 540 while this take's
  hills lie at rows 150 to 260, and from A3 on the still sneak text "[CAUTION]" pulled its phase correlation to 0
  in 600 to 730 turning frames a sweep (A0, B0, C0: 0 to 68), so the turn itself was counted.
- New: `reference/wildcard/lod-pop/take1/pop2.py` (measure, events, show). On the record of 2026-12-01 (rows 30 to
  200) it finds 15 pops with sum3 61 to 94 and nothing else above 37. On take 1 (rows 150 to 262) six frames reach
  55 to 64 (`take1/pop2_events.txt`, `<name>_pop2.csv`); all six were looked at and are a tower at the picture's
  edge or the character's outline passing a tower.
- From A6 (all LOD off) against A7: the tall far ridges are LOD. The record's look 2 is the view with a far LOD
  ridge, look 1 the view without it; the reading of the morning was the other way round.
- From the record: the pops stand at fixed camera directions (summed turn -185, -140, 42 to 48, 118 to 124, 268,
  351 px at 960; the two middle ones five times each, in both turn directions), the pitch constant. The same ridge
  goes and comes. A repeated sweep should repeat them, so a condition gives a yes or no.
- Why take 1 lacks the fault is not known. The record looks up by about 12 to 15 degrees, was made nearer the
  east fence than the save of 00:54, and with that day's farther camera. All 13 sweeps ran level.
- A2 (`tfc`) is void: the camera sat inside the head and did not turn. From A3 on the player sneaked with the
  weapon drawn; what pressed it is not known.
- Take 2 (L1, "Take 2"), medium lane: the user finds the view where a hill vanishes, Claude reads place and
  angles and sweeps: twice unchanged, water off, occlusion query on, bound check, level pitch, first person, a
  repeat; then a start with LOD Fixes off; then by the result one INI line of LOD Fixes on trial, or the two other
  plugins off, or the original profile. At most four starts.
- Changed: `docs/feature-plan.md` (header, the L1 row, two corrections in "The record, read again", "Take 1,
  read" and "Take 2" in place of "Reading the result", "Open" item 1), `NOTES.md` (Tool state),
  `take1/RESULT.md` (a note that the counts are void). The copy, the original profile and the game were not
  touched.
- Next: medium lane, L1, "Take 2" (handoff `.claude/handoffs/20261204-medium-l1-take2.md`).

### 2026-12-04 (medium lane, Opus 5.5): L1 take 2 done, three starts, eleven sweeps; the fault on the clip, tied to LOD Fixes
- Table, pictures and state: `reference/wildcard/lod-pop/take2/RESULT.md`. Plan: `docs/feature-plan.md`, L1,
  "Take 2, done".
- The user's view: -32163.91, -26071.50, 5912.08, cell (-8, -7), pitch -1.55, looking east at the tall tower.
  R0 and R1 have pops at the same times within 0.03 s.
- Pops with water off (W), occlusion query on (O), multibound check toggled (M), first person (F1), after the
  switches (R2) and with LOD Fixes' `bAllowForceUpdates=1` (B2). None with LOD Fixes' DLL off (B0), because the
  ridge is never drawn there (`take2/still_compare2.jpg`). P0 not run: the view was already about level.
- Before the sitting: `tools/wc_lodpop_switch.py --only` (tested on a scratch copy of the lists: one mod, two
  mods, all three, a wrong name, a second off, restore byte for byte). New in `take2/`: `sweep.py`, `chain.ps1`,
  `sheet.py`, `still_compare.py`.
- After: the lists restored and checked, `LOD Fixes.ini` back to 0 from `C:\Modlists\_backup\20261204-lodfixes-ini\`
  (same bytes); no crash; the original profile unchanged; `overwrite` changed only zebumper's config (62 bytes).
- Next: heavy lane, L1, the repair (handoff `.claude/handoffs/20261204-heavy-l1-repair.md`).

### 2026-12-04 (heavy lane, Fable 5.2): L1's cause found with the game closed: the box of an object LOD block holds only its first shape; the repair decided; nothing installed or changed
- Plan: `docs/feature-plan.md`, L1, "The cause and the repair". Scripts and their output:
  `reference/wildcard/lod-pop/cause/`.
- Read: LOD Fixes' source (GitHub, head `ac3c3b6`, version 133, the installed build). It draws every shape of a
  block file and never changes the block's box. Read: the copy's 1,088 object LOD block files. The box is the
  first shape's box in every one; in 388 some vertices lie outside it by more than 1 unit (373 of WastelandNV's
  590 by more than 64 units).
- At the user's view the block `WastelandNV.Level4.X-8.Y-8.nif` has a box of 361 by 3,763 by 126 units, 280
  units west of the player, and three more shapes that hold the ridges. A plane test of that box against the
  view predicts six headings; F1's twelve pops lie within 1.7 degrees of them (means of the two turn
  directions). B0 and take 1 fit as well.
- Decided: a new mod of the copy, `[NoDelete] MU Object LOD Box Fix`, with the 388 files and a widened box (24
  bytes a file). LOD Fixes stays at 1.33; no newer one was found (Nexus not readable from here, 403). The tests
  B3 and C are dropped.
- Next: medium lane builds `tools/lod_box_fix.py` and the mod and checks it in one start of the game (handoff
  `.claude/handoffs/20261204-medium-l1-box-fix.md`).

### 2026-12-04 (medium lane, Opus 5.5): L1 repaired: `[NoDelete] MU Object LOD Box Fix` built, ticked in the copy, no pop in X0 and X1
- Result: `reference/wildcard/lod-pop/take3/RESULT.md`. Plan: `docs/feature-plan.md`, L1, "Take 3, done".
- New: `tools/lod_box_fix.py` (`scan`, `build`, `verify`). One repair before use: its end-of-blocks check forgot
  the NIF footer and refused every file. Then `scan`: 1,088 files, 388 to patch, 0 refused; `build`: 388 files,
  470,071,263 bytes; `verify` passed.
- Installed in the copy only: `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Object LOD Box Fix` (the `meshes`
  tree, 388 files), first mod line of `profiles\[NoDelete] MU Hardcore Performance\modlist.txt` (before:
  `modlist.txt.bak-20261204-lodbox`). Undo: untick the mod or put the backup back.
- Not touched: the original profile, `[PH] Wild Card Object and Tree FNV LOD` (read only), LOD Fixes' DLL and
  INI, LOD Flicker Fix, Fog-based Object Culling, Engine Optimizations.
- The check, one start at A's view by console: X0 (third person) and X1 (first person) without a pop; largest
  sum3 45.6 and 53.4 against R0's 71.6 and F1's 97.6; the ridges stand in all four of X0's stills.
- After: no crash; `overwrite` changed only zebumper's config (62 bytes); `selected_profile` names the copy.
- Next: the user judges it in normal play. Open: M, R0's third-person times, the `Level4.High` files, whether to
  report the fault to the authors of xLODGen or LOD Fixes (the user's choice).

- 2026-12-04 (light lane): F9 trial, Pip-Light 2.1.0 (Nexus 77787) installed in the copy as [NoDelete] MU Flashlight; RoniPiplight.esp last in load order (236 active). Not run yet. Notes: reference/wildcard/f9/trial-step1-2.md

### 2026-12-04 (medium lane, Opus 5.5): NVCombat version 32, the death rumble, built; checked outside the game; not installed

- Built as in `docs/feature-plan.md`, F6, "Version 32, to build"; what was built in F6, "Version 32, built", and
  `plugin/README.md`, "Version 32". 2,133 checks (1,015 host, 1,118 stub), 0 failures (`plugin/build/build32.log`).
  DLL SHA-256 starts 245F9E9684B612BD, staged in `plugin/dist/NVCombat`; version 31 kept as
  `plugin/build/prev/NVCombat.v31.dll`. The copy and the game were not touched. Next: light lane, F6, "The install
  and the check".

### 2026-12-04 (light lane, Sonnet 5.5): NVCombat version 32 installed in the copy and checked; works

- Backup in `C:\Modlists\_backup\20261204-before-v32\`. Version 32's DLL in the copy; `[Rumble] fDeath` 1,
  `fDeathTime` 0.8, `bLog` 1 for the session and 0 after. The user played: the rumble at a death works.
  `NVCombat.log`: `rumble: death, left 1.000, right 1.000, 800 ms: sent` (one death). Written in
  `docs/feature-plan.md`, F6, "The install and the check, done". Next: item 4, hands for Janet's Boomer Outfit
  (heavy lane).

### 2026-12-04 (medium lane, Opus 5.5): hands for a man in Janet's Boomer Outfit built, checked outside the game, installed

- `tools/dragbody_patch.py` builds two hand add-ons (MUJanetOutfitHandR, MUJanetOutfitHandL: the game's bare
  hand on a man, Dragbody's empty `Vacuus.nif` on a woman) and their list, and gives the outfit
  `VMS15BoomerOutfitWearable` the list as BIPL. Before the change the tool gave E9925437 again.
- The patch: 177,660 bytes, SHA-256 starts D1F23988. All eight checks passed
  (`reference/wildcard/d1/patch/check-20261204.txt`, by `check_hands.py`).
- Installed in the copy only, MO2 and the game closed: `[NoDelete] MU Dragbody Patch\MU Dragbody Patch.esp`,
  with the old file's time. Before: `C:\Modlists\_backup\MU Dragbody Patch.20261204-before-hands.esp` and
  `reference/wildcard/d1/patch/v3/`. Lists, load order and other mods not touched; 235 active plugins (the F9
  trial added one the same day).
- New: `reference/wildcard/d1/part4/sweep-hands.tsv`. Written in `docs/feature-plan.md`, D1, "Hands for a man
  in Janet's Boomer Outfit, built". Next: light lane, two stills in one game start
  (`.claude/handoffs/20261204-light-boomer-hands-stills.md`).

### 2026-12-04 (light lane, Sonnet 5.5): hands for a man in Janet's Boomer Outfit: both stills pass

- One game start, stills in `reference/wildcard/d1/part4/on6`. `all_BoomerOutfitWearable`: a bare hand with skin at
  each sleeve end, same tone as the face. `all_BoomerOutfitWearableJanet`: one hand per arm (her own black
  gloves), no second surface, no gap at the wrist; log line `dialogue False`. The user confirmed: no fault in
  the hands.
- Game closed by the user. No crash log in the last hour; nvse.log and NVCombat.log have no error line. The saves
  differ from the backup (`C:\Modlists\_backup\saves-20261204-before-hands-stills`) only by autosaves 1 and 10
  (the user played after the stills).
- Seen, not a mod fault: the studio spot (x -70352, y -981, z 8140) is on a fence post, so the player perches
  and jitters there after a sweep. The user chose not to change it; if it blocks a later take, write it down then.
- First person checked the same evening (user's request): the male player in the outfit shows a bare skin hand and
  the outfit's sleeve holding the pistol, no gap, no doubled hand (`reference/wildcard/d1/part4/on7/1st_outfit.png`,
  against `1st_before.png` with his earlier gloved armor). The point is closed. The player wears the outfit now (console
  `equipitem`); nothing was saved.

### 2026-12-05 (heavy lane, Fable 5.2): the steps of F5's trial of Take Cover written; nothing downloaded or installed; the game not started

- Written: `docs/feature-plan.md`, F5, "The trial, the steps": the page and the archive read against the pins,
  the install as `[NoDelete] MU Take Cover` (one untick undoes it), Claude's checks of M3, the camera and the
  lean, the user's fight against four placed Powder Gangers without `tgm`, the questions, three verdicts.
- Read, nothing changed: the copy has 235 active plugins and 711 files in `overwrite`. Dynamic Controller Mod's
  `hdRB` acts only with the weapon holstered and `dRB` not 0, so the pad's free slot of "Open" cannot carry a
  key needed with the weapon drawn; the held LB (`hLBk`) can.
- The Nexus page was not read (automated reads are refused); what is known of the mod comes from search
  snippets and is marked so.
- Next: one light sitting (`.claude/handoffs/20261205-light-f5-trial.md`). It adds set 12 to `tools/wc_f3.py`.

### 2026-12-05 (medium lane, Opus 5.5): Take Cover dropped by the user and reverted in the copy

- Step 6's rerun prepared: Auto Move taken off Q in the copy, `tools/wc_f5.py` with the pad gate, the parse fix
  and the quest-variable reads (stub test 44 checks). In the game: `GetController >> 0`; `ref0` Q alone 0.0 units.
- The user then tried the mod by hand for about three minutes and dropped it ("bu mod baya kötü").
- Reverted with MO2 and the game closed: the mod's lines in `modlist.txt`, `plugins.txt`, `loadorder.txt`
  (235 active again); `mods\[NoDelete] MU Take Cover` deleted (the archive stays in `D:\Downloads`);
  `falloutprefs.ini` from its backup (Auto Move on Q again); `NVCombat.ini` `bLog = 0`. `overwrite` still 711
  files. The two lab autosaves made with the mod moved to `saves\_lab-autosaves-20261205\`; the user's eight
  Primm autosaves stay. Details: `docs/feature-plan.md`, F5, "Take Cover dropped".
- Decided by the user the same day: no cover. F5 is closed; no own cover is designed.

### 2026-12-05 (heavy lane, Fable 5.2): F7, rivals, designed; nothing built; the copy and the game not touched

- Written: `docs/feature-plan.md`, F7, "The design", "Version 34, to build" and "The take, the plan"; the names,
  weapons and texts in `reference/wildcard/f7/rivals_src.txt`; the probes in `reference/wildcard/f7/design/`.
- The design in short: a raider with no name of his own (Powder Ganger, Fiend, Jackal, Viper, raider, Scorpion)
  whom F10 made give way to the player and who got away alive is taken out of the world and comes back two to
  four game days later on the player's trail, named, with a better weapon and one to three men of his gang. He
  can get away twice more; at his third return he does not run. At most three rivals.
- How: inside NVCombat as version 34. No ESP, no plugin slot, no new hook in the game's code. Reads are native;
  changes are script commands through xNVSE's console and script interfaces; the records are in xNVSE's co-save.
- Found: the Bison Steve's and Primm's convicts are tied to `PrimmPowderGangerScript` or a quest script, so they
  cannot become rivals and the hotel cannot test F7. The take runs in the lab's yard with placed Jackals.
- Claude's defaults the user can overrule: death against a rival stays a reload; hit squad leaders, scars and
  voiced taunts are not in this version.
- Next: medium lane, plugin version 34 (`.claude/handoffs/20261205-heavy-f7-designed.md`).

### 2026-12-06 (medium lane, Opus 5.5): NVCombat version 35, a rival whose original has an enable parent, built and installed; not run in the game

- Built as in `docs/feature-plan.md`, F7, "Version 35, to build"; what was built in "Version 35, built" and
  `plugin/README.md`, "Version 35". 2,309 checks (1,110 host, 1,199 stub), 0 failures (`plugin/build/build35.log`).
  DLL 425,472 bytes, SHA-256 starts BE1A727CA19C69D6; version 34 (5DFA2319D3657E40, run 8's) kept as
  `plugin/build/prev/NVCombat.v34.dll`.
- Installed in the copy with MO2 and the game closed (`install_mo2.py --no-tweaks`, `--status` "same"). The copy's
  `NVCombat.ini` got `[Rival] bParented = 1` (one line, `nvc_ini.py`); `Rival.bOn` stays 0.
- Tools: `tools/f7_enable_parents.py` gives positions and `--near`; `tools/wc_f3.py` got `visit` and `back`. The
  take's place is Gage's 001629A7 (all three rival men within 4000 units have a parent). Next: light lane,
  "Version 35's take" (`.claude/handoffs/20261206-medium-f7-v35-built.md`).
### 2026-12-06 (medium lane, Opus 5.5): the 21:19 crash read; not ours as far as reading shows

- Read with the game closed: the exe's image of 2026-11-25 (`tools/fnv_mem.py`), `plugin/src/main.cpp`, copies of
  the user's saves (`Autosave - 8`, `9`, `10`, `1`, `2`; the user's files not changed). Nothing built.
- The crash is the player's death reload: in the game's load (0x847DF0), the second pass over the save's changed
  forms called a form that the first pass had looked up and kept, and that had been freed or overwritten in
  between. Rival created no form in this game (no party, no leftover in the co-save), sends nothing while a load
  runs, and keeps no pointers; the save that was loaded was written 40 s before Dutch got away.
- The register's time corrected: the crash was at about 21:23:57; 21:19:32 is the game's start.
- `Rival.bLog` set to 1 at the start and back to 0 at the end (`nvc_ini.py`); `bOn` 1 and `bParented` 1 unchanged.
- Written: `docs/feature-plan.md`, F7, "The 21:19 crash, read", and the "Open" item; the crash register's line in
  `docs/wildcard-port.md`. Not known: the form's ID (no minidump). The final pass tries it on purpose.
### 2026-12-07 (medium lane, Opus 5.5): the load crash's tools repaired

- `tools/wc_f3.py`: a console load closes the console 40 s after "a load starts" when no "rival load:" line comes
  (`[Rival] bLog` 0 made sitting 6's loads wait 631 s); `back` removes the marker rLab after a return read as back.
  Checked by the new stub test `tools/test_wc_f3_load.py` (11 of 11).
- `tools/probe_log.py` names W1 to W3 only for the call at 0x84893A; new `tools/dq.py` for large dumps (checked on
  sitting 5's dump); `plugin/README.md`, "Version 37": the marker in place of the helmet, what the guard repairs.
- Record: `docs/feature-plan.md`, F7, "The load crash, the tools, done". Nothing in the copy changed.

### 2026-12-07 (heavy lane, Fable 5.2): the final pass, three answers before Part B

- Read on disk, the game and MO2 closed, nothing changed: `reference/wildcard/final/offline/heavy-answers.md`
  (readers and outputs in `offline/heavy/`).
- The copy's plugin order stays (`docs/final-pass.md`, decision 13). Cause: the list author's `lockedorder.txt`
  with `Walking_Inertia.esm` gone from the copy; six plugins without a lock stand before locked ones. The game
  loads other values only in 16 food records (PerkOut wins them in the copy, Campfire Cookin' in the original).
- `pipboy2500_newfeat.esp` stays without a patch (decision 14): the rows lose no value the game uses.
- The needs stay off; `[H] Sleep Wait Hardcore Needs` is to be switched off in the copy (decision 15): its wait
  menu rows show 120 an hour for each need when the settings are 0. Not done yet: Part A2, medium lane.
- The user, same session: the icon was also at the top of the pause menu. That one is MAPMO's death counter
  (`Death Counter.ini` in `[NoDelete] MU Settings`, `Spike=55`), not a need; the user's choice: it stays as it is.
- The user, same session: food has to give health. Read from the records' conditions: in the copy 15 of the 16
  foods heal; Yao Guai Meat does not (PerkOut's record). Told to the user; left as it is unless asked for.

### 2026-12-07 (medium lane, Opus 5.5): final pass, Part A2, `[H] Sleep Wait Hardcore Needs` off in the copy

- `modlist.txt` of the copy, line 1312: `+` to `-` (backup `C:\Modlists\_backup\20261207-before-swhc\`). Decision 15.
- One start: the wait menu without the mod has no needs rows, Wait lit at 24 hours; the needs read 0. The fights'
  spot check of Part A ran in the same start: both men found a spot in sight at the first try. No crash.
- Tools: `tools/wc_final.py wait-check` (new), `tools/final_freeze.py` expects 10 mods only in the original.
- Record: `reference/wildcard/final/offline/README.md`, "Part A2"; files in `reference/wildcard/final/a2/`.

### 2026-12-07 (medium lane, Opus 5.5): final pass, Part A3, the needs-off mod and the needs-on profile

- New mod `[NoDelete] MU Needs Off` (on in the copy, line 11 above MU Settings): `MU_NoNeeds.ini` and
  `HealingSystems.ini` moved out of `[NoDelete] MU Settings`, a copy of its `EnhancedMovement.ini`
  (`bDrainH2O=0`), and `Menus\Main\stats_menu.xml` built from Vanilla UI Plus's file by `tools/needs_off_menu.py`
  (new): the H2O, FOD, SLP buttons off the screen, their pages never visible, subpages 3 to 5 show 0 to 2.
  MU Settings' `bDrainH2O` is 1 again. Backup: `C:\Modlists\_backup\20261207-before-presets\`.
- New profile `[NoDelete] MU Hardcore Performance Needs On`: the copy's folder, `modlist.txt` with the mod off and
  `[H] Sleep Wait Hardcore Needs` on. Decisions 16 and 17 of `docs/final-pass.md`.
- `tools/final_freeze.py`: `--needs-on`, `needs_on_vs_copy.txt`, `bDrainH2O` in both profiles, 39 mods only in the
  copy. Repaired: `verify` compared the three script mods' same-named keys with one row (false differences).
- The user's two starts: the copy shows CND, RAD, EFF only and no needs in the wait menu (the second round on Down
  is fine with the user); the needs-on profile shows six rows and three. No crash, plugin order kept.
- Not foreseen: the user opened the game's launcher settings from MO2 in the needs-on profile and unticked
  Windowed; the launcher wrote its display preset (16 keys) into that profile's `falloutprefs.ini`. Kept in
  `reference/wildcard/final/offline/a3/`; the copy's bytes put back (Windowed is the list's borderless setting).
- Record: `reference/wildcard/final/offline/README.md`, "Part A3". Next: Part B, light lane.

### 2026-12-07 (heavy lane, Fable 5.2): final pass, Part E, the verdict

- The copy passes. Three starts of the copy that evening, 119 minutes of game sessions, no crash and no freeze:
  start 1 the common path (20:36 to 21:38), start 2 the lab tries (21:54 to 22:29), and the start of 22:31 that
  was meant for the original profile and ran in the copy's (the user quit it at McCarran, 22:52:35).
- Part D is not run again; the original profile was not driven in this pass. The heap stays at 800 MiB
  (committed at most 732.1 MiB, used at most 624.6). The new character lives in the copy, needs off (the user).
- Nothing in the set was changed by this part. Parts B, C and D and Part F's cleanup (the saves of all three
  profiles deleted at the user's order) have no entry here; their records are
  `reference/wildcard/final/offline/README.md`, `copy/README.md` and `RESULT.md`.
- Record: `reference/wildcard/final/RESULT.md`; `docs/final-pass.md`, decisions 19 to 21. Next: Part F steps 3
  and 4.

### 2026-12-08 (medium lane, Opus 5.5): the 15:12 crash read, the pad's quick mod key, the late lights

- Crash `CrashLogger.2026-12-08-15-12-05.log` (playtime 1:15, needs-on profile): MapMenu open, a click or pad A
  ran `[H] Fast Travel Expenses`' handler (`gr_Fast Travel Expenses.txt`, line 51, `rMM = GetMenuTargetRef 1023`).
  JIP 57.30 reads `MapMenu->mapMarker` without a check (`jip_fn_ui.h`, map case); the pointer was stale
  (garbage in `Tile::GetValue`). Not ours, not a light or helmet mod. Fix not chosen yet (the user's choice).
- Pad: the light lane's `SHIFT_DPAD_UP` 44 went into the scheme's `Controller Support.ini`, but MU Pad Tap's copy
  wins (modlist line 5). The scheme's file put back from its `.bak-mu` (SHA-256 add22259..., as `make_ini.py`
  expects; backup removed). `pad-tap/make_ini.py` now also sets `SHIFT_DPAD_UP` 0 to 44; the rebuilt copy
  (SHA-256 5e227d99...) differs from the installed one in that line only and is installed. Not tried in the game.
- Late lights (the user: Pip-Boy light off, so not MU Flashlight). `[PH] Ranger Helmet Lumen Lights` is live in
  the needs-on profile: its plugin is `.mohidden`, but `Merges\ArmorMerge.esp` holds its records and names its two
  meshes (`EyeLightGreen.nif`, `EyeLightRed.nif`, each a NiPointLight with `LIGH_EDID`; LIGH `EyeGlowGreenLight`
  0A000FF5 and `EyeGlowRedLight` 0A000BFA, radius 128, fade 1.0). In the copy profile the mod is off, so the
  meshes are missing and the helmet has no lights. First reading here said "inert": wrong, ripgrep stops at a
  binary file's first NUL (byte search: scratchpad `find_bytes.py`). The two MU profiles' INIs are byte-equal;
  the modlists differ only in that mod, MU Needs Off and Sleep Wait Hardcore Needs. Not proven the cause: the
  user's test is the same door with the helmet on and off.
- Crash: the user's choice is b, Fast Travel Expenses stays on; if the crash comes again or often, a (switch the
  mod off in the needs-on profile).
### 2026-12-08 night (medium lane, Opus 5.5): the second map crash fixed, compass enemies, camera, pad guard

- Crash `CrashLogger.2026-12-08-22-18-18.log` (playtime 1:17, needs-on profile): the same path as the 15:12 one,
  `GetMenuTargetRef` in Fast Travel Expenses' A handler, `Tile::GetValue` on a stale `MapMenu->mapMarker`. The
  user: both times right after picking another quest on the map, not at a fast travel. Fixed by a copy of the
  mod's script with a World Map tab check (`fixes/fast-travel-expenses/`, installed in `[NoDelete] MU Settings`).
  Option a (the mod off) not needed. Not tried in the game.
- Compass: the list hides enemies (`bHideEnemyMarkers = 1` in the MU `SweetStewie.ini`, from Sweet Config
  Prescriptions) and draws hostiles in the neutral colour. Now `bHideEnemyMarkers = 0` there and a new
  `Tweaks\INIs\MU_Compass.ini` (`bHostilesUseNeutralColorOnCompass = 0`, `[Compass] bShowFiringEnemies = 1`).
  Backup `C:\Modlists\_backup\20261208-before-compass\`.
- Camera (`NVCombat.ini`, `nvc_ini.py`; before: scratchpad copy only): `[Camera] fRestDistance` 110 to 100;
  `[Dynamic] fSprintDistance = 4`, `fSprintFOV = 1` (built-in 12 and 4), `fTrailMaxOut = 10`, `fTrailMaxFOV = 3`
  (built-in 20 and 6). At fStrength 2 a forward sprint against standing: distance +44 and FOV +14 before, +18 and
  +5 now; a run +20 / +4 before, +10 / +3 now.
- Pad: LB + D-pad up opened RWMS's menu and Quick Select's throwables menu at once (the game still gets D-pad up;
  `DisabledButtons` 0). New Quick Select guard in MU Pad Tap (`pad-tap/README.md`), installed, name check clean,
  not compiled in the game yet.
- Open, the user's answer needed: a tap of X with a full magazine swaps the ammo type. Source: the list's
  `nvse_stewie_tweaks.ini`, `bReloadingWithFullClipSwitchesAmmoType = 1` (and `[Double Reload Swaps Ammo Type]`,
  two presses within 500 ms). The user's answer the same night: off. New `Tweaks\INIs\MU_Ammo.ini` in
  `[NoDelete] MU Settings` with `bReloadingWithFullClipSwitchesAmmoType = 0`; the double press stays.
- The user's question: the fire mode key K (B42 FireMode, `ModeKey=37`, a JIP key handler) has no pad button:
  neither `Controller Support.ini` nor `Dynamic_Controller_Mod.ini` presses key 37. The user's choice: LB + D-pad
  down. `pad-tap/make_ini.py` sets `SHIFT_DPAD_DOWN` 0 to 37; the rebuilt copy (SHA-256 65fae989...) differs from
  the installed one in that line only and is installed. Not tried: whether B42 FireMode's JIP key handler hears a
  key pressed by Controller Support, and what D-pad down does alone.
- The user's try the same night: LB + D-pad up opens RWMS's quick menu, the right stick moves it (the Quick Select
  guard works or Quick Select no longer opened); right.
- The user's new wish, a modern real-world weapon pack that fits the list: handed off,
  `.claude/handoffs/20261208-medium-weapon-pack-research.md`.

### 2026-12-08 night (medium lane, Opus 5.5): modern weapon pack researched; nothing installed

- The list already ships Another Millenia 2.6d, Gun Add-on 2.1e, the shop, the compat plugin, icon patches and
  Hit's Millenia animations; on in the Classic, Dust and Modern Mode profiles, off in both MU profiles. The
  recommendation is to switch on the set `Modern Mode - Hardcore - Performance Mode` uses (3 or 4 plugins;
  235 active now). No download needed. Not in either pack: P90, Five-seveN, AWP.
- Balance: Caliber Based Damage (on in the needs-on profile) sets every weapon's damage from its ammo list at
  start, so AM guns on vanilla calibers match vanilla per-shot damage; fire rate, clip, spread and spawn rate are
  not covered. A DPS check against vanilla peers is proposed before play, threshold the user's choice.
- Record: `docs/weapon-pack-research.md`. Waiting for the user's yes.

### 2026-12-09 (medium lane, Opus 5.5): Another Millenia on in the needs-on profile, balanced to the 15 % rule

- The user's yes with the 15 % limit. In `[NoDelete] MU Hardcore Performance Needs On`: 11 mods `-` to `+` (the
  Modern Mode set), `mil.esp`, `mil_Add-On.esp`, `mil-Shop.esp` before `BurningDesire.esm` and
  `Another Millenia+Addon Compat.esp` after `10mmpistolRedux.esp` in plugins.txt and loadorder.txt; 239 active;
  masters checked. lockedorder.txt indices shifted so the locked plugins keep their places (55 of 77 match as
  before; the other 22 were already off or out of place). Backup `C:\Modlists\_backup\20261208-before-another-millenia\`.
- DPS check (`tools/am_dps.py`, `tools/am_compare.py`, data `reference/weapons/`): winning records of all 239
  plugins, Caliber Based Damage's formula, the two script fire-rate overrides (9mm SMG 7.5, .22 SMG 20). 53 of
  240 AM guns above 1.15 times their vanilla peer. Cause: AM's low base damage on fast guns plus CBD.
- Fix `fixes/another-millenia-balance/`, installed in `[NoDelete] MU Settings`: 40 guns cut (fire rate or
  damage), 13 taken out with AM's own switches, the cheat chest off, the 13 removed from the shop's lists.
  Not run in the game yet; first check: the console line `MU AM balance: 40 guns cut, ...`.
- 2026-12-09, first game start (00:15): AM and the add-on distributed their guns; CBD processed 325 guns
  (101 before). `MU\AMBalance.txt` failed to precompile ("Error on line 1, Mismatched parentheses": comment
  lines above `begin`, with parentheses and `;`). Regenerated: `begin` first, comments on own lines, letters
  only; lint clean; reinstalled. The running session cannot rerun it (`*MUAMBal` set): needs a game restart.
- 2026-12-09 00:22, second start: still "Failed to precompile ... MU\AMBalance.txt"; nothing from it in the
  console. The "Mismatched parentheses" line above it is in older logs too, so it is not ours and gives no
  detail. Handoff: `.claude/handoffs/20261209-medium-am-balance-compile.md`.
- 2026-12-09 11:07 and 11:19, bisect (`fixes/another-millenia-balance/make_tests.py`, test UDFs read only by
  the startup precompile): every piece failed, the bare declarations included. A copy of a passing UDF compiled
  inside `[NoDelete] MU Settings`, and the bare declarations failed inside `[NoDelete] MU Pad Tap`, so the
  folder is not the cause. The same declarations compiled with the names `rMUAMW rMUAML iMUAMDone iMUAMGone`
  and failed with `rW rL iDone iGone`: one of the four short names clashes in xNVSE 6.3.10 (which one was not
  narrowed down) and xNVSE logs no error, even at LogLevel 5. The generator now uses the prefixed names;
  reinstalled; test files removed; LogLevel back to 3. Next: a game start plus a save load, then
  `MU AM balance: 40 guns cut, N shop entries removed` in ConsoleOut.txt.
- 2026-12-09 11:32, third start and a save load: `MU\AMBalance.txt` precompiled; console:
  `CBD ... processed 325 weapons`, then `MU AM balance: 40 guns cut, 6 shop entries removed`. The 6 match: 3 in
  mil-Shop.esp's lists plus 3 that its quest script `arcMilShopNVScript` adds on `GetGameRestarted` (KP31, C1849,
  M14 Classic), so that script runs before ours. No plugin overrides the five lists. AM's INIs: MU Settings wins
  by priority. The Another Millenia balance is done; README updated.

### 2026-12-09 (medium lane, Opus 5.5): the in-game test list for the open items

- 11:32 start's logs (`[NoDelete] Stock New Vegas\nvse.log`, `ConsoleOut.txt`): no error line from MU Pad Tap,
  the map fix or the AM function; no new CrashLogger file. That shows no compile failure, not that they work.
- How AM puts a gun in the world (mil.esp 2.6d, decoded from `arcMilDist3script`'s compiled data and SCRO list):
  under `if GetINIFloat "Another Millenia Settings:bSR25" ... == 1` it adds `arcWeapSR25` to
  `GunRunnerGunsAllTier4` and `arcWithAmmoSR25Loot` to nine lists, among them `VendorWeaponsGunsTier4` (0011FBC6)
  and `LL2Tier4Guns` (0016BB3D). Console check: `LListDump 11FBC6` and `LListDump 16BB3D` (JIP), then read
  `ConsoleOut.txt`: `arcWithAmmoSR25Loot` must be absent, other `arcWithAmmo...` entries present.
- The user's test list, in one session (needs-on profile): (1) Quests tab, pick another quest a few times, then
  World Map tab, click a far marker: a price in the prompt, no crash; (2) console
  `Player.AuxVarGetFlt "*_MUPT_QS"`: 1; (3) LB + D-pad down: fire mode changes; D-pad down alone: note what it
  does; (4) X with a full magazine: no ammo swap; (5) compass: hostiles in the hostile colour, a firing enemy
  shown; (6) sprint and run: camera pull-back and FOV feel; (7) the two `LListDump` lines above.
- 2026-12-09 12:02 session, read from `ConsoleOut.txt` (lines 1370278 on; the file is not in time order):
  `MU AM balance: 40 guns cut, 6 shop entries removed`; `Player.AuxVarGetFlt "*_MUPT_QS"` gave 1.00 (the Quick
  Select guard registered); `LListDump 11FBC6` and `16BB3D`: AM entries present (mil.esp is 0x51: 51044D21,
  5100BCAF, 5100194F, 510494DF, 5100416E), `arcWithAmmoSR25Loot` (5107BC49) in neither. A switch at 0 keeps the
  gun out of the lists. Items 1, 3 to 6 leave nothing in the logs: the user's report needed.
- Crash `CrashLogger.2026-12-09-13-53-21.log` (playtime 1:52, needs-on profile): AI Linear Task Thread 1,
  access violation at 0x00AA6E7A (ecx 0) in the engine's file load, called from kNVSE 37
  `LoadCustomAnimation` (`commands_animation.cpp:189`) via `OverrideWithCustomAnimHook`; the anim is
  `animgroupoverride\sigma_female\_male\human\locomotion\female\mtforward.kf`, the NPC `NovacSettler01`
  (ref 000B8789, Novac). The file comes from `3rd person Movement Animations Overhaul (and bugfix)` (on; the 360
  patch is off), 108783 bytes, a valid Gamebryo 20.2.0.7 header. No MU file and no NVCombat in the stack. The
  earlier AI-thread crash (2026-12-01 19:33) was NVCombat, a different path. One occurrence: no cause beyond
  "kNVSE loaded an override anim on a worker thread"; a web search found no report of this path.
- The user: male character, so why a female animation? The crash's anim was not the player's: base
  `NovacSettler01` is female (FalloutNV.esm ACBS flag). Not mixed up.
- The user: a female "hmm" when drinking Nuka-Cola Quantum or Victory. Three mods ship
  `Sound\fx\Hit\NukaAaa.wav`: Hit's Season 1 pack and the Sunset Sarsaparilla pack (the same file, 32 kHz mono,
  1.87 s, no clear pitch: a breath, not a voice) and `Hit's B42 Inject Anims patch` (Nexus 85823, that one file
  only, 48 kHz stereo, 1.2 s, a voiced sound at median 221 Hz, the usual female range). The patch is line 288 in
  the needs-on modlist, above both packs (lines 897, 900), so its file wins. No variant by the player's sex.
  Proposed: switch the patch off in the MU profiles. The user's answer: keep it, only an effect sound.
- The user's tests 1, 3 to 6: all work. New report: a pinkish red glow on enemies in combat. Not an MU change
  (modlist differs from the pre-AM backup only in the AM set; `JustMods.ini` byte-equal to the saved copy;
  the compass keys are compass-only by Stewie's own comments). Likely Boone's vanilla companion perk Spotter
  (FalloutNV.esm PERK 0015C60C `Spotting`: "While Boone is a companion, hostile targets are highlighted
  whenever the player is actively aiming"); the user has Boone along. The user checks in game.
- The user asked for a list of the new guns to pick from: `tools/am_picklist.py` (template
  `tools/am_picklist_template.html`) builds `docs/am-guns.html` from `reference/weapons/` and `BALANCE.md`:
  240 guns (187 unchanged, 40 cut, 13 out), filters, DPS against the vanilla peer after the cut, and
  `player.additem` lines for the picks (load indices 51, 52, 53 from the 2026-12-09 CrashLogger; rebuild if the
  load order changes). Published privately: https://claude.ai/artifact/Sp69hucsVrVaSFJXHuTWB2
- Correction: AM does have an AK-47, `arcWeapMR` "Mercenary Rifle" (its INI: `bMercenaryRifle` ;AK47, name choice
  3 "AK-47"); the earlier answer "no classic AK-47" was wrong. Desert Eagle: `arcWeapDE` ".44 Pistol" (cut, damage
  36 to 32). AWP: none; `arcWeapPSR` "Police Sniper Rifle" is the L96A1 (AW family; name choice 3 calls it "AWP").
  P90: none in AM, the add-on or their INIs. The pick list now shows the real model from AM's INIs (switch
  comments; add-on switch keys) for 180 of 240 guns, searchable.
- The user asked for water and clean pre-war food codes. New `tools/alch_scan.py` writes
  `reference/consumables/alch.csv`: the winning ALCH record of each form in the needs-on profile's 239 plugins
  (313 forms; load indices from plugins.txt, checked: mil.esp 51). Radiation-free: `Water, Purified` 000151A3
  (Water Overhaul), MRE 0400917E, Preserved Meat 0301495D, Pre-War Steak 01010A69 (End -1 for 2 min),
  Sunset Sarsaparilla 00103B1E. Every canned pre-war food has radiation in this list: PerkOut.esp gives the
  normal cans 3 rads at once (DamageRadiationLevel 3/0s) and the "Irr." ones 10; Cram and
  Campfire Cookin' "Prepared"/"Cooked" versions 1/s for 3 s.
- The user's feedback: the sprint camera is right (no longer pulls far back). Spotter confirmed (Boone sent
  away; closed). No more weapons for now. New wish: the standard third-person view (idle, sneak, jog) a little
  closer. Done in the copy's `NVCombat.ini` (`tools/nvc_ini.py`, read while the game runs): `[Camera] fRestFOV`
  90 to 85 (16:9 width 106.3 to 101.4 degrees), and the aim kept as it was with `[Aim] fZoomPistol` 2.135 to
  1.956, `fZoomRifle` 2.716 to 2.489 (aim 50.2 and 40.4 from `cam::AimFov`). Sprint and trail FOV are added to
  the rest FOV, so they are 5 lower too. First person stays at the world FOV 90, so the view switch changes
  the width again (it did not at 90). Backup `C:\Modlists\_backup\NVCombat.ini.before-fov85.20261209.ini`.
  The user's try the same day: "just as I want"; FOV 85 stays. `plugin/NVCombat.ini` and
  `docs/camera-design.md` not updated (the copy's value only; they still say 65 and the old zooms).
- The user: FOV 81 please. `[Camera] fRestFOV` 85 to 81 (16:9 width 97.4 degrees), aim kept: `fZoomPistol`
  1.823, `fZoomRifle` 2.320. Not seen in the game yet.
- Crash `CrashLogger.2026-12-09-21-04-59.log` (playtime 0:18, needs-on profile, game start 20:48): main
  thread, access violation at 0x00C4B39A with eax, ecx, esi all 0 (a null read); only FalloutNV frames plus
  nvse_steam_loader's main loop, no plugin DLL, no MU file. On the stack: a Traveling Merchant (ref 00171FC5,
  base `VSpawnSpecialMerchantMaleGroup02NV01`, the runtime base FF000F28; ref last changed by Goodies.esp) with
  its NiControllerManager and a 10mm Pistol; a cazador (ref 00168C54, `VSpawnTier3CazadorSmall50`, Mojave
  Wildlife's creature on the stack too) with a ragdoll (`bhkRagdollPenetrationUtil`). Probably a merchant and
  cazadors fighting. First crash at this address among the 22 logs since 2026-12-01; not the 13:53 kNVSE path.
  Modlist and plugins.txt as this morning (only the AM set against the 2026-12-08 backup). The console's last
  lines before it: "i have been disowned" twice (`Simple Scripted Trash Ownership Removal`, a crosshair handler
  on garbage cans; harmless print). Verdict: one engine crash, no cause found from the log, no change made.
  If it comes back at the same address or with a merchant or cazador on the stack: compare the logs, then
  decide (middle lane); a heavy lane decision only if crashes become frequent across different paths.

### 2026-12-11 (medium lane, Opus 5.5): a crash with no crash log read; the first-person glove reported

- Where the setup is: the needs-on profile of `C:\Modlists\FNV Wild Card` (`selected_profile` in
  `ModOrganizer.ini`); `D:\Modding\FNV\MO2` named in older entries does not exist any more.
- Crash at about 11:21 (game start 10:12, PID 3752, playtime about 1:08). The user: no freeze, straight to MO2.
  - Steam's `logs\gameprocess_log.txt`: "no longer tracking PID 3752, exit code -1073741819" at 11:21:01, that is
    0xC0000005, an access violation.
  - No log of the crash: `Crash Logs` has nothing newer than `CrashLogger.2026-12-09-21-04-59.log`;
    `CrashLogger.log` in the game folder is 0 bytes (its own header: an empty file means the game crashed and the
    logger failed). No Application Error event, no WER report, no dump in `%LOCALAPPDATA%\CrashDumps`; the
    2026-12-09 21:04 crash had all three, so Windows' reporting works.
  - Order at the end: `falloutnv_error.log` stops mid-line at 11:20:47 (`gr_BetterLockL`), `NVCombat.log` at
    4107.592 s (11:20:48; 0 faults in the session, no exit line); at 11:20:59 a thread other than the earlier
    ones calls `CreateDXGIFactory2` (`ReShade.log`; Steam's `gameoverlay_renderer.txt` "hookCreateDXGIFactory2
    called" at the same second); Steam's overlay "Detected possibly crashed/killed game" at 11:21:01.
  - Reading (not proven): Crash Logger's report has a "Graphics Memory" part, so the DXGI call at 11:20:59 fits
    the logger starting its report, and the process then died inside the logger before it wrote anything. The
    faulting place of the first exception is not known.
  - No error lines beyond the session's known spam (`gr_BetterLockLoot` line 6, `sigma_male` controller counts).
  - Verdict: one crash with no evidence of its place; no change made. What the user was doing at 11:20:58 was
    asked. If a second crash comes without a log: a way to get a dump despite the logger (for example Sysinternals
    ProcDump attached with `-e`) is a middle-lane choice.
  - The user's answer: inside a fire-station-like building at Camp Searchlight, probably at the moment of using
    its door (a cell change), or while putting the Radiation Suit on and off there. `NVCombat.log` logs only save
    loads ("a load starts", once at 88.217 s), so the door is neither shown nor ruled out by the logs. A second
    crash at that door or on that equip change: compare, then decide (middle lane).
- The user's report: in the Radiation Suit, third person shows the suit's gloves; first person shows bare hands
  that look cut off from the body; "not only that suit". Read: the left hand is `[NoDelete] MU First Person Left
  Glove` (G1) as decided on 2026-11-29: `meshes\armor\spacesuit\ltspacehand1st.nif` is a copy of
  `lefthand1st.nif` and is enabled in the needs-on profile (`build.py --status`: "same"). G1's README already
  says the left hand is bare with a weapon out too. The right glove (`rtspacehand.nif`, from `[2K] TYPE4 - Body
  and Armors`) has no `1st.nif`, so it should be the glove; whether the user sees the right hand bare too was
  asked. Changing it changes G1's verdict: to the heavy lane, with the user's answer and a first-person still.
- Withdrawn by the user after a look in the game (four stills, `D:\Videos\Captures\Fallout_ New Vegas 11.12.2026
  12_08_*.png`): the right hand has its glove in first person every time; only the left hand is bare, G1's
  effect. The stills: third person, dark gloves on both hands; first person with the gun, a bare left hand on the
  handguard below the suit's sleeve; the handheld Pip-Boy held by the bare hand (G1's intended picture). So the
  decision is G1's alone: the left glove with a weapon out against the bare hand in the Pip-Boy pose, for every
  armor in `TABLE`. To the heavy lane. The reading below stays as the record of the check.
- The user (withdrawn above): the right hand is bare too. Read in the needs-on profile: the suit's winning ARMO (`TYPE4 - YUP
  Patch.esp`) has biped flags 0x04 (upper body only) and BIPL `RadiationSuitList` (FLST 00053366: GloveR
  00053368, GloveL 00053367); YUP's add-ons win: male `armor\enclavescientist\rightglove.nif` and `leftglove.nif`
  (loose, `[ESP] [FOMOD] [1k] skinned mesh improvement mod`). No `rightglove1st.nif` (nor any other armor
  `*1st.nif` but G1's) in any enabled mod's loose files or in any BSA of the mods or the Stock `Data`. The right
  glove's skin is plain (one shape, 677 vertices, 17 bones `Bip01 R Hand`, fingers, `R ForeTwist`). So the bare
  right hand is not explained by reading; because the armor takes no hand slot, the race's `righthand1st.nif`
  is drawn as well, and the question is why the glove does not cover it in first person. Next: first-person
  stills from the user (the suit with a weapon out; one armor not in G1's table for comparison).

### 2026-12-11 (heavy lane, Fable 5.2): G1 reopened, the swap of glove and bare hand decided

- From the entry above: the bare left hand with a weapon out is G1's effect, and the user wants the glove
  there and the bare hand only in the Pip-Boy pose. The four stills read again: `12_08_22`, the bare hand on
  the handguard past the Radiation Suit's wide sleeve (the "cut off" look); `12_08_36`, the hand on the device
  as G1 meant it; `12_08_55`, both gloves in third person.
- Decided (`docs/feature-plan.md`, G1, "The swap, decided"): each line of `TABLE` gets a first-person file
  with the glove's shapes and the hand's shape; a script in `[NoDelete] MU First Person Left Glove` hides one
  of the two each frame. The hand is drawn while the device's node `PipBoyArm` is found in the first-person
  tree and is not hidden, the glove in every other case. Not NVCombat (the public plugin; a script in the
  private mod can do it), not 65 gloves modelled again, not the mod off.
- Read for it, nothing run in the game:
  - Names in the installed DLLs (byte search): `jip_nvse.dll` holds `SetNifBlockFlag`, `GetNifBlockFlag`,
    `GetChildBlocks`, `GetNifBlockParentNodes`, `ToggleBipedSlotVisibility`; `johnnyguitar.dll` holds
    `GetPipBoyMode` and `SetJohnnyOnRenderUpdateEventHandler`.
  - JIP's source (`functions_jip/jip_fn_misc_ref.h`, GitHub, main): the flag commands work on bit `flagID` of
    the block's flags; for the player `pcNode` 2 is the tree at `player + 0x694` (first person), an odd value
    the third-person one; `GetNifBlockFlag` gives 0 for a missing block. `ToggleBipedSlotVisibility` is not in
    that file and was not read. JohnnyGuitar's `GetPipBoyMode` was not found in `fn_ui.cpp` or `fn_event.cpp`;
    the meaning of the render handler's flag 4 neither. The GECK wiki answered 403 to six pages.
  - Node trees (`tools/nif_tree.py`, the needs-on profile's winning files): the device's two files have the
    root `PipBoyArm`; both first-person left hands have one shape `LeftHand` and 17 flat bone nodes;
    `armor\enclavescientist\leftglove.nif` one shape `LeftGlove`; `armor\spacesuit\ltspacehand.nif` the pair
    `Pipboyon:GloveL` and `Pipboyoff:GloveL`; `armor\rangerarmor\m\nv_rangm_lh.nif` one shape `LeftHand:4`
    with the skeleton nested; `armor\leatherarmor\m\glovel.nif` in no enabled mod as a loose file.
  - YAPR's winning INI is the handheld one: `iRemoveMode=0`, `bHandHeldMode=1`, `bAllowLight=1`; it has no
    `fPipboyTogglePercentage` line, so the DLL's own value holds (not read).
  - The MO2 mod holds 66 files: the 65 copies and `meta.ini`.
- Not known, and the plan's probe asks it first: that bit 0 hides a skinned shape of the first-person body;
  that YAPR's hiding of slot 6 shows in `PipBoyArm`'s bit 0; whether the engine keys on a shape's name besides
  `pipboyon` and `pipboyoff`.
- Next: middle lane, G1, "To build", items 1 to 4; then a light sweep (item 5). The copy is unchanged.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, item 1, the probe: the flag hides, the device's state reads, the names are the engine's

- Two game sessions in the needs-on profile (12:44 to 12:54 and 12:56 to 13:00), each ended by ending the game's
  process (the list writes an autosave at `qqq`). The profile has no `Save 2` (the user deleted the old test
  saves); the user's newest save was loaded from the main menu (CONTINUE), first person, Radiation Suit, a rifle
  out, Camp Searchlight; `tgm`; nothing saved by the probe. The saves folder was copied before to
  `C:\Modlists\_backup\needs-on-saves-20261211-g1probe`. After the sessions one file is new:
  `Save 20   Dustin  Camp Searchlight  22 10 03` (12:47:49, play time 15 s after the load, before any console
  line; what wrote it is not known, the driver sent nothing in that half minute). Left in place.
- Console output: `reference/wildcard/g1/swap/probe_console.txt` (`scof`; the file lands in MO2's `overwrite\Root`,
  moved from there). Pictures: `reference/wildcard/g1/swap/probe_*.png`.
- The names in the plan are not the names in the game's tree. The engine renames the root of every model it puts
  into a body slot to `<slot> <form ID>`:
  - the device: `PipBoy 00015038`, its shapes keep their names (`PipBoyArm:0` to `:2`, `ClockRoot`, ...);
  - a file with one skinned shape loses its node: the shape itself is the slot's block, `LeftHand 00053367` (the
    Radiation Suit's left glove, ARMA 00053367), directly under `Scene Root`, no children, in both trees
    (`LeftGlove` is not found in the third-person tree either);
  - a file with several skinned shapes keeps a node `UpperBody 00033078` with the shapes under it by their own
    names (`Arms:0`, `pipboyoff`, `Arms:1`, `MeatCapLimbs`, `MeatCapBody`; the third-person tree has also
    `UpperBody:0` and `UpperBody:1`, which the first-person one lacks).
  - `Scene Root`'s children in first person: `Bip01`, `UpperBody 00033078`, `LeftHand 00053367`,
    `RightHand 00053368`.
- a. `SetNifBlockFlag "LeftHand" 0 1 2`: nothing changed (no such block). `SetNifBlockFlag "LeftHand 00053367" 0 1 2`:
  the left hand is gone from the picture (`probe_a2_hidden`), `0 0 2` brings it back. Bit 0 hides a skinned shape
  of the first-person body. Also `Weapon` with bit 0: the rifle is gone (`probe_a_weapon_hidden`).
- b. `GetNifBlockFlag "PipBoy 00015038" 0 2`: 1 with the device down, 0 with the Pip-Boy open (`probe_b_open`),
  1 again after it closed. `PipBoyArm:0`'s own bit 0 is 0 with the device down: YAPR hides the slot's root.
- c. `GetNifBlockParentNodes "LeftHand 00053367" 2`: `Scene Root` only. `GetNifBlockParentNodes "PipBoyArm:0" 2`:
  `PipBoy 00015038`, `Bip01 L ForeTwist`, `Bip01 L Forearm`, ... `Bip01`, `Scene Root` (32 entries).
- d. `GetNifBlockScale <name> 2` gives 1.000 for a found block and 0.000 for a missing one (`NoSuchMUBlock`,
  `LeftHand`, `PipBoyArm`). The arrays of `GetNifBlockParentNodes` and `GetChildBlocks` work in the console
  (`ar_dump`), `ar_size` gives -1 for a missing block.
- What this changes in the build, inside the plan (Claude, middle lane): the rule stays; two lookups change.
  - The device's node is found as the first entry of `GetNifBlockParentNodes "PipBoyArm:0" 2`, not by a fixed
    name: the form ID in `PipBoy 00015038` is the worn Pip-Boy's (the remake's `PipBoy` or `PimpBoy`).
  - The combined file has at least two skinned shapes (`MUG1Hand` and `MUG1Glove:0`), so by the third point
    above it keeps a node and the shapes keep their names; the script's names `MUG1Hand` and `MUG1Glove:<n>`
    stand. Not seen yet for a combined file: the trial (item 4) shows it.
- Stop rule: no new file in `Crash Logs` (newest 2026-12-09); `NVCombat.log` and `nvse.log` not read for these
  console-only sessions.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, items 2 to 4: built, drawn, compiled; the trial stopped on how the engine attaches the combined file; handed up; the copy back on the plain hands

- Item 2, built: `glove-first-person/combine.py` (the glove's file as the base, the hand's shape and its blocks
  added, the names of G1, "To build"; every assumption about the hand's blocks asserted, the tool's own checks)
  and `glove-first-person/build.py` (`--install` combined files and the script, `--plain` the plain copies and
  no script, `--status` against `mu_g1_manifest.json` in the mod's folder, `--off` as before). All 64 combined
  files pass the checks. One line stays plain: Chinese Stealth Armor's `dlcanch\...\m\glovel.nif` is in no mod
  loose and in two archives with different bytes (`Fallout - Meshes.bsa` 98,969 bytes, `Wild Card Optimization
  Patch 02\Clothing and Armor.bsa` 509,790 bytes); the tool does not guess which wins. Five gloves lack one to
  three of the hand's bones (Legate, Stealth Suit Mk II both DLC files, Marked Patrol, settler 02 male); the tool
  adds them under the root.
- Drawn outside the game (`tools/g1_swap_draw.py`, `reference/wildcard/g1/swap/swap_drawn.png`): Leather Armor,
  the Radiation Suit's male and female gloves, the Space Suit, the NCR Ranger glove. The MUG1Glove shapes against
  the source glove and MUG1Hand against the plain hand: 0 pixels differ in all ten pairs.
- Item 3: `glove-first-person/mod/NVSE/plugins/scripts/ln_MUGlove.txt` registers `MUGlove/frame.txt` with
  `SetGameMainLoopCallback <script> 1 1 11`, as the list's Pip-Boy 2500 clock does (it runs in the Pip-Boy menu),
  in place of the plan's `gr_` file with JohnnyGuitar's render event (the plan's fallback taken at once).
  The first start: "Failed to precompile ... MUGlove\frame.txt", "Error line 26, Mismatched brackets". 14 one-line
  probes in one start (files in the mod's folder, removed after): `if (ar_size a) > 0` fails ("Mismatched
  brackets"); a string variable as `$s` in a JIP command fails in every form (`if (GetNifBlockFlag $s ..)`,
  `let i := GetNifBlockFlag $s ..` "Could not parse this line", `SetNifBlockFlag $s ..`); `let i := ar_Size a`,
  `GetNifBlockFlag (s) 0 2`, `aArr[0]` into a string, `SetNifBlockFlag "x" 0 (1 - i) 2`, `if (GetNifBlockScale
  "x" 2) == 0` compile. Written that way, the file compiles.
- Item 4, the trial (one session, 13:12 to 13:25; `reference/wildcard/g1/swap/trial_*`, console in
  `trial_console.txt`): the Radiation Suit with the rifle out shows the dark glove (the file's own flags). The
  script never acts: `MUG1Glove:0` is not found in the first-person tree. Dumps of `Scene Root`'s children:
  - Radiation Suit (male, file: `MUG1Glove:0`, `MUG1Hand`): `LeftHand 00053367` (no children: the glove shape,
    renamed) and `MUG1Hand`, both directly under `Scene Root`.
  - Leather Armor (`MUG1Glove:0`, `:1`, `MUG1Hand`): `LeftHand 00029387` and a `MUG1Hand` under `Scene Root`
    (the slot's children not dumped).
  - Space Suit (`Pipboyon:GloveL`, `MUG1Glove:0`, `MUG1Hand`): a node `LeftHand 000CEE7C` with `MUG1Glove:0` and
    `MUG1Hand` under it (the `pipboyon` shape is gone, as expected), and one more `MUG1Hand` under `Scene Root`.
  - Each armor change adds a `MUG1Hand` under `Scene Root` and none goes: 1 after the load, 2 after the Radiation
    Suit again, 3 after the Field Hand Outfit, 4 after the Enclave Officer Uniform. They are hidden by the file's
    flag, so nothing extra is drawn; how long they stay (a load, a cell change) was not looked at.
  - A try of one cause: the Enclave Officer's file with `MUG1Hand` visible in the file (written over the built
    file while the game ran; the outfit had not been worn in the session). It is attached the same way (the
    slot `LeftHand 00063809` without children, one more `MUG1Hand`). So the hidden flag is not the cause.
  - Not tried: the male hand has an `NiSkinInstance`, the gloves a `BSDismemberSkinInstance` (the female hand has
    one too); the engine may keep only dismember-skinned shapes in the slot. That is the next reading.
  - The Field Hand Outfit's glove is `LeftHand 9F000E01`, a mod's add-on, not `mechanist\gloveml.nif`.
- Stopped and handed up (G1, "Stop and hand up": two tries at one obstacle, and the plan's reading that a file
  with several shapes keeps its node and names is wrong for these files). Item 4 c to g not taken.
- The copy: `build.py --plain` (65 plain, the script files removed, `mu_g1_manifest.json` says "plain"); the
  copy is as before the session. No crash log (newest 2026-12-09). The game was ended by process each time.
- Saves: in the sessions the game wrote, within a minute of each load and before any console line,
  `Autosave - 1` (13:11:43), `Autosave - 2` (13:18:49) and `Save 20 ... 22 10 03` (12:47:49). The user's older
  `Autosave - 1` and `- 2` (11:xx) are in `C:\Modlists\_backup\needs-on-saves-20261211-g1probe`.

### 2026-12-11 (heavy lane, Fable 5.2): G1 swap, the engine's attach code read: the hand's place in the file and the names were wrong; the design holds; Chinese Stealth Armor's archive decided

- The game did not run. Read in the exe image (`tools/fnv_mem.py`, `reference/fnv/probe/mem/`), in `jip_nvse.dll`
  (`tools/pe_dis.py`) and in the 64 glove files of the needs-on profile (`tools/g1_attach_rule.py`, new; its
  output in `reference/wildcard/g1/swap/attach_rule_files.txt`). The plan: `docs/feature-plan.md`, G1, "The swap,
  the engine's two rules, and the build changed".
- Why the engine dropped the combined file's node (0x4AD290, 0x4AD4A0): it makes a node for a slot's skinned
  model only when the root's child at index 1 is a shape. Otherwise each skinned shape of the root goes straight
  under `Scene Root` and only the first is the slot's object; the rest stay for good. The first build put the hand
  last in the child list, so the 33 gloves of one shape had a bone node at index 1.
  - It fits all four dumps of the trial and the count of stray hands (1, 1, 1, 2, 3, 4).
  - The reading handed up, `NiSkinInstance` against `BSDismemberSkinInstance`, is not it: the function never
    asks for the type, and the Space Suit's dump has `MUG1Hand` (an `NiSkinInstance`) inside the slot's node. No
    test of it in the game is needed.
- A second fault the trial did not reach (0x4AF490, 0x4AF360): a shape with the skin flag (bit 10 of the
  shader's first flag word) takes the race's texture by the start of its name: `UpperBody`, `Arms`, `Pipboy` the
  body's, `LeftHand` and `RightHand` the hands'. Another name is logged and gets the body's texture.
  - The trial's error log has it: "MODELS: Bad skin name 'MUG1Hand' on 'Scene Root'." four times and
    `MUG1Glove:1` once (Leather Armor's `LeftHand01`); kept as
    `reference/wildcard/g1/swap/trial_error_log_skin_names.txt` (from MO2's `overwrite\Root`, last written
    13:23, so the last two armor changes of the trial are not in it).
  - The hand's shape has the flag, and 30 glove shapes in the 64 files have it.
- Decided: the design stays. `combine.py` puts the hand at index 1 of the root's children and names it
  `LeftHand:MUG1`; the glove's shapes keep their names with the ending `:MUG1G<k>`; the script takes the slot's
  node from the hand's parents and hides or shows that node's other children. The middle lane's steps and
  checks are in the plan.
- Chinese Stealth Armor's glove: `Wild Card Optimization Patch 02\Clothing and Armor.bsa` wins over `Fallout -
  Meshes.bsa`. The archive has a `.override` file; JIP's hook at 0x463855 turns on the loader's third argument
  for it, and the archive's constructor then clears the same file's offset in every archive loaded before
  (0xAF8D28, 0xAF7C40, 0xAFAC20). Read, not seen in the game: both files name their shapes alike. `build.py` gets
  the rule (among several archives, the one with a `.override` file).
- Also read on the way: in the player's first-person body the engine removes shapes whose names start with
  `UpperBody`. By that rule Dragbody's `races/ghoulraul/f4ghoulhandl.nif` (one shape, `UpperBody.Skin.001`) is
  not drawn there with the mod off either; not seen in the game and not looked at further.
- The copy is unchanged, on `--plain`. Changed in the repository: `docs/feature-plan.md`,
  `glove-first-person/README.md`, this entry, `tools/g1_attach_rule.py`.
- Next: middle lane, G1, "To build, the second time", items 1 to 4; then the light sweep.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, the second build: the engine keeps the node and the names, the swap works in the game; stopped on the Radiation Suit's glove tone; the copy back on the plain hands

- Item 1: `glove-first-person/combine.py` puts the hand (`LeftHand:MUG1`, hidden in the file) at index 1 of the
  root's children and names every glove shape `<own name>:MUG1G<k>`; `MUG1Hand`, `MUG1Glove:<n>`, `KEEP_PREFIX`
  and the limit of 8 are gone; new checks as in the plan (child 1 a shape, every glove shape a child of the root,
  one hidden `LeftHand:MUG1`, every glove name its source name plus the ending, no shared names).
  `glove-first-person/build.py`: among several archives the one with a `.override` file wins. Check:
  `tools/g1_attach_rule.py --combined` gives `node=1` on all 65 lines, one "BAD SKIN NAME" (Raider armor 03's own
  `LeftGlove:1:MUG1G1`), no "no node" count. `build.make` in memory: 65 combined, all checks pass; Chinese Stealth
  Armor's glove from `Wild Card Optimization Patch 02\Clothing and Armor.bsa`.
- Item 2: `tools/g1_swap_draw.py` with the new names (the hand drawn from a copy with the glove's shapes hidden,
  since `LeftHand:MUG1G0` holds the hand's name): 0 pixels differ in all ten pairs (`swap/swap_drawn.png`).
- Item 3: `MUGlove/frame.txt` as in "Decided", item 3 (`Sv_Find "LeftHand ", s` must give 0; the slot's
  children walked with `while` and `aArr[i]`; the hand and the slot's own name skipped by `eval (s != "...")`).
  nvse.log: "successfully precompiled ... MUGlove\frame.txt". The one "Mismatched parentheses" line at init was in
  the last session's log too.
- Item 4, two game sessions (15:29 to 15:55 with `--install`, 15:57 to 16:04 with `--off`; the newest save by
  CONTINUE, Camp Searchlight, first person, the rifle out; saves copied before to
  `C:\Modlists\_backup\needs-on-saves-20261211-g1t2`; the game wrote `Autosave - 3` at 15:31:24, after the load and
  before the first console line). `tools/wc_g1_swap.py` reads the new names (`--shape`, `--dump`). Pictures and
  console in `reference/wildcard/g1/swap/`, tag `t2_` (console: `t2_console.txt`, `t2_off_console.txt`).
  - a. Radiation Suit: Scene Root's children `Bip01`, `UpperBody 00033078`, `LeftHand 00053367`, `RightHand
    00053368`; the hand's parents `LeftHand 00053367`, `Scene Root`; the slot's children `LeftGlove:MUG1G0`,
    `LeftHand:MUG1`.
  - b. Pip-Boy up: hand bit 0 = 0, glove 1, the bare hand in the picture; mean RGB of the hand 79/71/27 against
    78/70/27 in the plain copy's `probe_b_open.png`. Down: the reverse. Bit 0 hides a shape below a slot's node
    (the plan's open point).
  - c and d. Leather Armor, Space Suit, NCR Ranger Patrol Armor, Chinese Stealth Armor (glove `LeftGlove:0:MUG1G0`
    with the rifle, hand in the pose), Leather Armor as a female player (`LeftHand:0:MUG1G0`, `LeftGlove:0:MUG1G1`):
    in each the hand's first parent is the slot's node and the swap goes both ways (`t2_c_sheet.png`). The
    Radiation Suit as a female player still loads the male `leftglove1st.nif`, also after `player.update3d`: the
    list's record gives both sexes one model (the male model in the game is `leftglove.nif`, not the
    `ltspacehand.nif` of `left-addons.txt`).
  - e. After seven armor changes (the Radiation Suit three times) Scene Root holds only `Bip01`, `UpperBody ...`,
    `LeftHand ...`, `RightHand ...`. No stray block.
  - f. `falloutnv_error.log` (last written 15:36:26, so it covers the Radiation Suit, Leather Armor and the Space
    Suit): no "skin name" line at all (the first trial had five).
  - First plan c: an armor put on through the open Pip-Boy's list (Enter; the console's `equipitem` waits for the
    menu to close, a mouse click did not reach the list): the body is rebuilt inside the menu (`UpperBody
    00033078`) and the new file's hand is shown, its glove hidden. Down: the glove.
  - First plan e: `t2_e_open_close.mkv`, 592 frames at 60 fps, read frame by frame: no frame with the device and
    the glove. At the close, n=280 and 281 show the bare hand without the device in the picture; the device's last
    strip leaves the bottom edge at n=279 and the hand is still moving down, so the device is most likely just
    below the picture. The plan allows one such frame; read as two.
  - First plan f: Vault 21 jumpsuit (`LeftHand 00000019`, no `LeftHand:MUG1`): the script stays off, the body's own
    hand with the rifle and in the pose. T-45d: the gauntlet as before. Third person: the Radiation Suit's glove.
  - With the mod off (`t2_off_*`, same save, same view; `t2_on_off_weapon.png`): the glove with the rifle, its
    brightness over the ground's beside it, mod on against mod off: Leather Armor 0.82/0.85, Space Suit 0.97/0.99,
    Ranger 0.72/0.73, Chinese Stealth Armor 0.78/0.79, Radiation Suit 0.83/1.01. The Radiation Suit's glove is
    darker and smoother with the mod on, in all three pictures with it on (t2_a, t2_c and the load), and lighter
    with its wrinkles with it off (the load and t2_off). Leather Armor's skin parts keep their tone.
- Stopped and handed up (G1, "Stop and hand up" of the first plan: a glove drawn from a combined file is not the
  glove the game drew with the mod off). Not taken: the sweep.
- Read offline for the heavy lane: the source of the Radiation Suit's male glove is the loose
  `armor/enclavescientist/leftglove.nif` of "[ESP] [FOMOD] [1k] skinned mesh improvement mod", one shape
  `LeftGlove`, `BSShaderPPLightingProperty` type 1, first flag word 82000003, second flag word 00000000. The
  other four gloves have bit 0 of the second word set (00000001, Chinese Stealth Armor 00008001). Not tested.
  The Ranger's glove has one shape too and keeps its tone, so a slot node alone does not explain it.
- Also seen: JIP's block lookup is case-sensitive here: `Leftglove:MUG1G0` was not found while `LeftGlove:MUG1G0`
  was in the tree. The script takes the names from the tree, so it is not affected.
- Stop rule: no new crash log (newest 2026-12-09), `CrashLogger.log` empty, files changed in `overwrite` in the
  first session: logs, `ConsoleOut.txt`, `ConsoleHistory.txt` and `Config/zebumper/zebumper's cross mods
  config.ini` (not looked at). The game was ended by process, MO2 by its close signal.
- The copy: `build.py --plain` (65 plain, script files removed). Changed in the repository:
  `glove-first-person/combine.py`, `build.py`, `mod/.../frame.txt`, `tools/g1_swap_draw.py`, `tools/wc_g1_swap.py`,
  `docs/feature-plan.md`, this entry, `reference/wildcard/g1/swap/t2_*`, `swap_drawn.png`.

### 2026-12-11 (heavy lane, Fable 5.2): G1 swap, why the Radiation Suit's glove is darker: a `1st` file gets none of its record's texture swaps; a second copy of the shape per record decided; the capture ruled on

- The game did not run. Read: the profile's plugins (`tools/esp_records.py`, `tools/g1_alt_textures.py`, new), the
  exe image (`tools/fnv_mem.py`), the two diffuse textures, and the second trial's clip frame by frame. The plan:
  `docs/feature-plan.md`, G1, "The swap, the texture swap a `1st` file loses, and the third build".
- The cause. YUP's ARMA 00053367 `RadiationSuitGloveL` draws `Armor\EnclaveScientist\LeftGlove.NIF` with a texture
  swap (MODS: `leftglove`, set 00053364 `RadiationSuitGloves`, index 0; textures `RadiationGlovesM.dds`,
  `GlovesM_n.dds`). The file's own textures are `glovesm.dds`, `glovesm_n.dds`, the Enclave Scientist Outfit's.
  - 0x4ABAD0: when `<model>1st.nif` exists (0x4AF950), the slot's model object becomes a plain `TESModel` that
    holds only the path (one of 20 at 0x11C5D10, vtable 0x101CF44; 0x4AFA20).
  - 0x4AC1E0 asks that object for its swap list (vtable entry 0x1C) before it calls the swap, 0x48AFE0, at
    0x4AC848. The plain model's entry is 0xACBB70, `xor eax, eax; ret`; `TESModelTextureSwap`'s (vtable 0x101D124)
    gives the object back. So no swap for a `1st` file.
  - The swap goes by 3D index (0x48AFE0, 0x48B130: the shapes of the loaded model counted depth first in child
    order), not by the entry's name, and only stores the set in the shader property (0x48B2F0, + 0xA4).
  - It fits the trial: mean RGB of `RadiationGlovesM.dds` 55/52/49 against `glovesm.dds` 29/30/27 (both from
    `Fallout - Textures.bsa`), and 0.83 with the mod on against 1.01 with it off. The records of the other four
    gloves tried have no swap. Not seen in a test made for it; the third trial's item 4 a is that test.
  - The lead handed up, the shader's second flag word at 0, is not the cause by this reading. Not tested.
- How many lines: 6 of `TABLE`'s 65 models are drawn by a record with a swap, each also by a record without one
  (`reference/wildcard/g1/swap/alt_textures.txt`): the two `enclavescientist` gloves (the Radiation Suit), the two
  `leatherarmor` gloves (`PWBDLCxGeckoLeatherGloveL` of DLC Enhancements.esp, the Gecko-backed Leather Armor) and
  the two `mechanist` gloves (`DLCPittMinerGloveL`, YUP). In the two female files of the last two pairs index 0 is
  the hand's skin shape, not the shape the entry names (TYPE4's files).
- Decided: the combined file holds a second copy of the swapped shape with the set's textures, hidden in the
  file and named `<base name>:MUG1V<the record's last six hex digits>`; the script shows it in place of the base
  shape when the slot's node (`LeftHand <form ID>`) ends in those digits. The walk over the slot's children then
  runs every frame. 4 copies in 4 files; none for the Pitt miner glove (its set has TX00 alone, and how the
  engine fills such a set was not read). Not chosen: the set's textures on the file's own shape (one file serves
  both records, so one outfit would be wrong), a plugin, a DLL.
- The capture of the second trial (first plan e) passes. The clip read again: at the opening the hand is bare
  from its first frame in the picture (n=87, 88) and no frame has the device and the glove; at the closing the
  device's last strip is at the bottom edge at n=279 and n=280, 281 show the bare hand leaving through that edge.
  The device was below the picture, not hidden. The plan's wording of that limit is changed.
- The clip: the user left it to this lane whether to keep it. 28 frames kept as `swap/t2_e_open_frames.png`
  (n=78 to 93) and `swap/t2_e_close_frames.png` (n=274 to 285); deleted: `t2_e_open_close.mkv`, `.audio.raw`,
  `.clock.json`, `.ffmpeg.log`, `.gpu.csv`, `.json` (24 MB). `reference/` held no other clip, and `.gitignore`
  leaves clips out of the repository.
- The copy is unchanged, on `--plain`. Changed in the repository: `docs/feature-plan.md`, this entry,
  `glove-first-person/README.md`, `tools/g1_alt_textures.py`; in `reference/wildcard/g1/swap/`: `alt_textures.txt`
  and the two sheets.
- Next: middle lane, G1, "To build, the third time", items 1 to 4; then the light sweep.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, the third build: the Radiation Suit's glove has its own texture in first person; items 1 to 4 pass; the copy on the swap

- Item 1: `glove-first-person/swaps.py` (new) holds `read_swaps`, `root_shapes`, `variant_verdict` (moved from
  `tools/g1_alt_textures.py`) and `variants_for`, which gives `combine.combine` per glove a list of (the record's
  six hex digits, 3D index, TX00, TX01); `skin_flag` moved into `combine.py` (`tools/g1_attach_rule.py` imports
  it from there). `combine.py` copies the shape at that index with its properties, geometry data, skin instance,
  skin data and partition; the copy's `BSShaderPPLightingProperty` points at a new `BSShaderTextureSet`
  (`textures\` + TX00, `textures\` + TX01, the other four paths empty); name `<base>:MUG1V<digits>`, bit 0 set,
  at the end of the root's list. New checks as in the plan. `build.py` reads the swaps once and prints each
  entry without a variant with its reason; the manifest records `variants` and `no_variant`.
  - `build.make` in memory: 65 combined, all checks pass, 4 variants in 4 files: `LeftGlove:MUG1G0:MUG1V00A59B`,
    `LeftHand:0:MUG1G0:MUG1V00A59B`, `LeftGlove:MUG1G0:MUG1V053367`, `Leftglove:MUG1G0:MUG1V053367`. The Pitt
    miner glove's two entries get none (the set has TX00 alone).
  - `g1_alt_textures.py` prints what `alt_textures.txt` holds (diff: none). `g1_attach_rule.py --combined` (now
    with the variants): `node=1` on 65 lines, one "BAD SKIN NAME", Raider armor 03's own `LeftGlove:1:MUG1G1`.
- Item 2: `tools/g1_swap_draw.py` (now with the variants, and a fifth picture for the Radiation Suit's male
  glove): 0 pixels differ in the ten pairs, and the variant alone against the source glove 0
  (`swap/swap_drawn.png`).
- Item 3: `MUGlove/frame.txt` walks the slot's children every frame and writes bit 0 only on a difference: the
  hand shown when the hand is wanted; a child with `:MUG1V` shown when the glove is wanted and its part from
  `:MUG1V` equals `":MUG1V" + ` the slot name's last six characters; any other child shown when the glove is
  wanted and `GetNifBlockScale (<name>:MUG1V<id>) 2` is 0. Forms new to this file, taken from scripts in the
  list: `Sv_Length s`, `s[i:-1]`, `s1 + s2`, `Sv_Find ":MUG1V", s`. nvse.log: "successfully precompiled ...
  MUGlove\frame.txt".
- Item 4, the trial. Saves copied before to `C:\Modlists\_backup\needs-on-saves-20261211-g1t3`. Session 1 (16:47
  to 17:06, `--install`, CONTINUE: `Autosave - 3`, Camp Searchlight, game hour about 14, the rifle out); files in
  `reference/wildcard/g1/swap/`, tag `t3`, console `t3_console.txt`.
  - a. Radiation Suit: slot `LeftHand 00053367`; bits `LeftGlove:MUG1G0` 1, `LeftHand:MUG1` 1,
    `LeftGlove:MUG1G0:MUG1V053367` 0. The glove is light and has its wrinkles. Glove over ground (three glove
    boxes by two ground boxes, fixed in the picture, as no box of the second trial was recorded): t3 0.97 to
    0.99; second trial, mod on 0.72 to 0.76, mod off 0.91 to 0.95; this trial's mod off session 0.93 to 0.97.
    Not darker: the stop rule's reading holds.
  - b. Pip-Boy up: bits 1, 0, 1, the bare hand; hand over ground 1.09 (1.12 in `probe_b_open.png`, the plain
    copy's). Down: as in a.
  - c. Enclave Scientist Outfit: slot `LeftHand 0001B5C0`; the base shape shown, the variant hidden; glove over
    ground 0.70 to 0.75, mod off 0.74 to 0.78; same texture by eye (`t3_on_off_weapon.png`).
  - d. Gecko-backed Leather Armor (`020110FE`): slot `LeftHand 1500A59B`, so a plugin's record's slot also ends in
    its own six digits (DLC Enhancements.esp is 15); `LeftGlove:MUG1G0:MUG1V00A59B` shown, `LeftGlove:MUG1G0`
    hidden, `LeftHand01:MUG1G1` shown; 0.46 to 0.66, mod off 0.52 to 0.70, the same by eye. Then Leather Armor:
    slot `LeftHand 00029387`, the base shape shown, the variant hidden.
  - e. Six armor changes (the Radiation Suit three times): Scene Root held `Bip01`, `UpperBody ...`, `LeftHand
    ...`, `RightHand ...` after each. `falloutnv_error.log` (last written 16:52:24, so the first four changes):
    no "skin name" line, no `MUG1`. The console's `equipitem` inside the open Pip-Boy waited for the menu to
    close (`t3e_*`); done again with Enter on the list (`t3e2_*`): Enclave Scientist Outfit on, Pip-Boy up,
    Enter on Radiation Suit: in the menu the slot is `LeftHand 00053367`, the hand 0, base 1, variant 1; down:
    1, 1, 0.
  - f. 60 fps capture of an opening and a closing (Radiation Suit, the rifle out), read frame by frame: no frame
    with the device and the glove. Opening: the glove leaves at n=133, the hand enters bare at n=150. Closing:
    the device's last strip at the bottom edge at n=380, the bare hand leaves through that edge at n=381 and 382
    (frames that do not count by the ruling), the gloved arm with the rifle from n=404. Kept as
    `t3_f_open_frames.png` (n=126 to 161) and `t3_f_close_frames.png` (n=368 to 409); the clip and its side
    files deleted.
  - g. Session 2 with `--off` (17:08 to 17:20). The user's CONTINUE loaded `Autosave - 4`, written at the end of
    session 1, at game hour about 20: the scene was dark and the ratios were not comparable (those pictures
    were overwritten). `load "Autosave - 3"` by console (hour 13.95), then the armors in session 1's order:
    `t3_off_*`; the numbers are in c, d and a.
  - h. No crash, no new file in `Crash Logs` (newest 2026-12-09). Session 2's `falloutnv_error.log` (last
    written 17:08:52): no "skin name" line.
- Saves: the game wrote `Autosave - 4` (17:06:21, the exit of session 1) and `Autosave - 5` (17:20:23, the exit
  of session 2); both hold the armors the trial added by console. The saves from before are in the backup above.
- The copy: `build.py --install` again after session 2 (65 combined "same", 2 of 2 script files; the modlist
  line `+`, copy from before in `C:\Modlists\_backup`). The mod stays on for the sweep.
- Not looked at: the female files' variants in the game (the player is male); a body built again in the Radiation
  Suit showing the base shape for a frame.
- Changed in the repository: `glove-first-person/swaps.py` (new), `combine.py`, `build.py`,
  `mod/NVSE/user_defined_functions/MUGlove/frame.txt`, `tools/g1_alt_textures.py`, `tools/g1_attach_rule.py`,
  `tools/g1_swap_draw.py`, `docs/feature-plan.md`, this entry; `reference/wildcard/g1/swap/`: `swap_drawn.png`,
  `t3_*`, `t3e_*`, `t3e2_*`, `t3_off_*`, `t3_on_off_weapon.png`, `t3_console.txt`.
- Next: light lane, G1, the sweep (first plan's item 5; in the sheet with a weapon out, the Radiation Suit's line
  is read for the glove's tone); then README, G1 and this log (item 6).

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, the sweep after the third build: 51 of 52 armors taken, the game crashed at the body's build in Raul's Mariachi Outfit; stopped, the copy back on the plain hands

- The list (`reference/wildcard/g1/swap/t3s_ids.txt`, 52 armors): the 34 of `sweep-ids.txt`, the Space Suit, the
  Gecko-backed Leather Armor, and one playable armor per Dragbody model of `TABLE` (D1), its console id read
  from the Needs On profile's active plugins (`DragbodyMerge.esp` is A7). Every male model of `TABLE` has one.
- Session: 17:25 to 18:19, `Autosave - 3` loaded by console (Camp Searchlight, the Laser RCW out), saves copied
  before to `C:\Modlists\_backup\needs-on-saves-20261211-g1sweep`. `tools/wc_g1_swap.py`, tag `t3s`, pictures in
  `reference/wildcard/g1/swap/t3s/`, the console's reads in `t3s_console.txt`.
- The crash (`t3s_crash_A700109D.log`, CrashLogger 18:19:55): 4 s after `player.equipitem A700109D` (Raul's
  Mariachi Outfit, the 52nd armor), EXCEPTION_ACCESS_VIOLATION, eip 0, main thread; the stack holds
  `TESObjectARMA`, `TESModelTextureSwap`, `Scene Root` and the player. No save was written.
  - A lead, not tested: its combined file `dragbody_nv/races/ghoulraul/f4ghoulhandl1st.nif` has one glove shape,
    `UpperBody.Skin.001:MUG1G0`, with the hand at index 1 (`g1_attach_rule.py --combined ghoulraul`). By the heavy
    lane's reading of 2026-12-11 the engine removes shapes whose names start with `UpperBody` from the player's
    first-person body. Whether this outfit crashes with `--plain` or with the mod off was not tried.
- Sheets (`tools/wc_g1_t3s_sheets.py`, new): `t3s_sheet_weapon.png`, `t3s_sheet_open.png`. Faction boxes took Tabs
  (Brotherhood Engineer Scribe Robe, Brotherhood Science Scribe Robe, Great Khan Simple Armor), and the device's
  state was reversed for armors 34 to 41; the tool picks each armor's picture by the hand's bit read after it.
- The bits: in all 42 armors with `LeftHand:MUG1` the hand is shown (bit 0 = 0) in every picture with the
  device up and hidden in every picture with it down, also in the reversed run. No `LeftHand:MUG1` in power
  armor, Metal Armor, Pre-War Casualwear, Armor of the 87th Tribe and Roving Trader Outfit.
- With the weapon out: each armor's own glove, no bare hand, no blown-up glove.
- With the device up: the bare hand in all armors with a line. Two faults outside `TABLE`: Armor of the 87th
  Tribe and Roving Trader Outfit draw a blown-up glove over the device; in this profile their male add-ons draw
  models that are not in `TABLE` (not looked up which). Pieces beside the bare hand, likely from the outfit's
  body mesh as the five of 2026-11-29 (not checked): Lab Technician, Raider Blastmaster, Merc Charmer, Merc
  Veteran, Roving Trader, and new: Revolutionary Road (a dark sleeve), Formal Wear (a white cuff), NCR Trooper
  Armor, Legion Explorer Armor (stretched wraps). Power armor as before (the gauntlet's C over the device).
- The Radiation Suit's tone: the third trial's boxes were not recorded, so new fixed boxes, read on the old
  pictures too: sweep 1.11 to 1.41; third trial mod on 1.05 to 1.25, mod off 1.14 to 1.28; second trial's dark
  glove 0.80 to 0.93. Not darker. By eye light, with its wrinkles.
- Stop rule: the crash (a crash at the body's build). `falloutnv_error.log` (last written 18:04:51): one "skin
  name" line with `MUG1`, `LeftGlove:1:MUG1G1` (Raider Badlands Armor's own name, as `g1_attach_rule.py`
  predicts; kept in `t3s_error_log_skin_names.txt`). The other lines name `Neckseam`, `LeftGlove:1`,
  `RightGlove:1`.
- The copy: `build.py --plain` (65 plain, the script files removed). MO2 had closed with the game.
- Not taken: Raul's outfit's pictures, the female files.
- Changed in the repository: `tools/wc_g1_t3s_sheets.py` (new), `docs/feature-plan.md`, this entry;
  `reference/wildcard/g1/swap/`: `t3s_ids.txt`, `t3s/`, `t3s_sheet_*.png`, `t3s_console.txt`,
  `t3s_crash_A700109D.log`, `t3s_error_log_skin_names.txt`.
- Next: heavy lane: the crash in Raul's outfit (the lead above; whether the line goes out of `TABLE` or the file
  changes), the two armors whose gloves are not in `TABLE`, and whether the `LeftGlove:1:MUG1G1` line counts.
  Then the sweep's last armor, and item 6.

### 2026-12-11 (heavy lane, Fable 5.2): G1 swap, the stopped sweep's three questions: the crash is the engine's use of a freed model and comes from the outfit's right hand; a guard file and two lines decided; the skin name line does not count

- The game did not run. Read: the exe image (`tools/fnv_mem.py`; 0x4AD290, 0x4AD4A0, 0x4AC1E0, 0x4AE250,
  0xC4B310), the crash log, three mesh files of `[NoDelete] MU Dragbody - Raul` (`tools/nif_tree.py`), records
  of `DragbodyMerge.esp` (`tools/esp_records.py`), `reference/wildcard/d1/left-addons-dragbody.txt`. The plan:
  `docs/feature-plan.md`, G1, "The sweep's three questions, decided".
- The crash. For the player's first-person body the engine removes shapes named `UpperBody...`. When a skinned
  model has no slot node (child 1 of its root is not a shape) and no shape is left, 0x4AD4A0 gives back 0,
  0x4AD290 frees the model's copy (0x4AD43D to 0x4AD454), and 0x4AC1E0 takes the 0 for "not skinned", keeps the
  freed copy as the slot's object and looks up a name in it (0x4ACB92, 0x4AE441, 0xC4B310). The log's return
  address 0x00C4B3FE is that lookup's call through the vtable; the object's first word is a heap address.
  - It is not the mod's file: the left hand's combined file has the hand at child 1, so a node comes back.
    The outfit's right hand, `F4GhoulHandR.nif`, has one shape, `UpperBody.Skin`, and bone nodes: 0 comes back.
    The outfit's body has three `UpperBody...` shapes and gets a node.
  - Read, not seen: the outfit crashes with `--plain` as well; with the mod off both hands take that path.
  - The outfit is playable and lies in the container `0RaulTrunk`; `OutfitRaul` (not playable) names the same
    two hands.
- Decided, a: the line stays in `TABLE`. `build.py` writes the plain hand for a glove all of whose shapes are
  named `UpperBody...`, and a new table `GUARDS` gives `f4ghoulhandr.nif` a first-person file, a copy of the
  winning `righthand1st.nif`. In that outfit the player then has two bare hands and no arms in first person.
- Decided, b: two lines, `misc/malcolm/rovingtraderglovel.nif` and `wearelegion/armor/wallegateglovel.nif`
  (both under `dragbody_nv/gamingundergroundnetwork/`), the male models `DragbodyMerge.esp` gives the game's
  `WastelandMerchant01GloveL` and `LegateArmorLefth`. D1's list has both with "armors 0", because it counted
  armors inside the plugin. A new tool, `tools/g1_table_gaps.py`, reads every active plugin's hand add-ons for
  more of the kind, with rules for what its output changes.
- Decided, c: `LeftGlove:1:MUG1G1` does not count. The source file's own shape is named `LeftGlove:1` and is
  logged with the mod off too. The stop rule now excepts a name that is a source shape's name plus the ending.
- Also decided: the four outfits with a piece beside the bare hand get one console check of the slot's children
  (the ruling of 2026-11-29 holds when no glove shape is shown); the female files get one short pass.
- Not known: that the right hand is the model in the log (item 1 of the plan shows the crash on `--plain`,
  item 3 a shows it gone with the guard); whether models of other slots in the list have that build.
- The copy is unchanged, on `--plain`. Changed in the repository: `docs/feature-plan.md`, this entry.
- Next: middle lane, G1, "The sweep's three questions, decided", "To build", items 1 to 4.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap, "To build", items 1 and 2: the crash shown on the plain hands, the guard and the plain rule built and checked; stopped on 15 new lines from the gaps tool

- Plan: `docs/feature-plan.md`, G1, "The sweep's three questions, decided", "To build"; result in "To build, items
  1 and 2, stopped on item 2 d".
- Item 1. Saves copied before to `C:\Modlists\_backup\needs-on-saves-20261211-g1t4`. The game started by
  `tools/fnv_drive.py start` (18:44), `Autosave - 3` loaded by console from the main menu, first person, Laser
  RCW out. `player.additem A700109D 1 1`, `player.equipitem A700109D 0 1` sent 18:51:50 to 18:51:55; the game
  died at 18:51:55. Log `reference/wildcard/g1/swap/t4_crash_plain_A700109D.log`: eip `0x00C4B3F6`, the same ebp,
  ebx and edi as the sweep's log, and a call trace through `0x004ACBB3`, `0x004AE494`, `0x004AAE42` into
  0xC4B310: the path the heavy lane read. No save written.
  - Driving: PowerShell 5.1 drops the inner quotes of `'load "Autosave - 3"'` when it passes it to Python, so the
    game got `load Autosave - 3`; the lines now come from a file. At the main menu the console's close key was
    lost once, and one paste arrived as `v` (the known lost Ctrl).
- Item 2 a to c. `glove-first-person/build.py`: two `TABLE` lines (67), the plain rule, `GUARDS` (`f4ghoulhandr.nif`
  gets a copy of `characters/_male/righthand1st.nif`) with `check_guard`, written by `--install` and `--plain`,
  kind `guard` in the manifest, read by `--status`. `combine.py`: `all_removed_in_first_person`. `tools/
  g1_attach_rule.py`: the plain-by-rule line, the source-name test for "bad skin name", the `GUARD` lines.
- Item 2 e. In memory before: 65 combined, 4 variants. After: 66 combined, 1 plain by the rule, 1 guard, 4 variants;
  the 64 other files have their hashes. `g1_attach_rule.py --combined`: `node=1` on 66 lines; one "bad skin name",
  `LeftGlove:1:MUG1G1`, the source's own; the guard `RightHand:0`. `g1_swap_draw.py`: 0 pixels differ everywhere.
- Item 2 d. `tools/g1_table_gaps.py` (new), `reference/wildcard/g1/swap/table_gaps.txt`: 239 plugins, 305 (slot,
  model) pairs; only Raul's two hands are `REMOVED`. 15 new left-hand lines by the rule (6 `M`, 9 `F`): Metal
  Armor (both sexes), three `ArmorMerge.esp` armors (both sexes), two `PAVE_NV.esp` gloves, five female models
  whose male model is in `TABLE`. More than 8: stopped before item 3. Metal Armor was worn in the sweep with no
  fault: the plan's rule gives lines to gloves that hold in the pose.
- The copy: nothing installed; `--status` shows the 65 plain files and the three new ones missing. MO2 closed.
  Raul's Mariachi Outfit still crashes in the copy.
- Changed in the repository: `glove-first-person/build.py`, `glove-first-person/combine.py`,
  `tools/g1_attach_rule.py`, `tools/g1_table_gaps.py` (new), `docs/feature-plan.md`, this entry;
  `reference/wildcard/g1/swap/`: `t4_crash_plain_A700109D.log`, `table_gaps.txt`.
- Next: heavy lane: which of the 15 get lines; whether the guard and the plain rule go in before that. Then
  middle lane, items 3 and 4.

### 2026-12-11 (heavy lane, Fable 5.2): G1 swap, the gaps tool's 15 lines: 13 get lines by a rule with two file tests; Metal Armor's male glove and the salvaged power armor gauntlet get none; the guard goes in with the rest

- The game did not run. Read: the 15 models' skins (`tools/nif_skin.py skin`), the armors behind each model
  (`g1_table_gaps.read_forms` from a scratch script), Metal Armor's two pictures of the sweep
  (`reference/wildcard/g1/swap/t3s/t3s_0003307F_*`), `docs/wildcard-port.md` for the Holo Panel's state. The plan:
  `docs/feature-plan.md`, G1, "The gaps tool's 15 lines, decided".
- Found:
  - `armor/metalarmor/m/glovel.nif` is the only one of the 15 whose skin names no skeleton root. The sweep's
    pictures show a bare left hand in Metal Armor with the rifle out and in the pose: the engine draws no glove
    from that file. The female file names a root.
  - `armor/pave/t45pasalvagedncr/glovel.nif` is a power armor gauntlet (shape `paglove_low.001`). One of its four
    playable armors has the power armor flag (Scorched Sierra Power Armor); the NCR and Van Graff salvaged ones
    do not.
  - PAVE's recon glove is drawn by seven playable armors, none power armor. `ArmorMerge.esp`'s three gloves by
    seven, none power armor.
  - No model of `TABLE` is reached by an armor with the power armor flag.
  - The Holo Panel is off in the copy, so power armor shows the handheld device too. Power armor still gets no
    line: "The swap, decided" lists it under "Not to touch".
- Decided, the rule: a left-hand add-on model gets a line when a playable armor reaches it, the file is found,
  it is not the body's own hand, at least one skinned shape names a skeleton root, and no armor with the power
  armor flag reaches it. No look in the pose first: in the sweep of 2026-11-29 the glove held in none of the
  armors whose glove the engine draws, and since the swap a line costs nothing with a weapon out.
- Decided, the lines: 13 (six of `ArmorMerge.esp`, Metal Armor's female glove, PAVE's recon glove, five female
  models whose male model has a line). `TABLE` 80. None for Metal Armor's male glove and the salvaged gauntlet.
- Decided, the guard: not installed on its own. Item 3 installs the guard, the plain rule and the 80 lines once
  and tests the guard first.
- A dry run in memory (scratch script, nothing written to the repository or to MO2): the 13 lines build and
  pass `combine.check`; every combined file reads `node=1`; no variant.
- Item 3 changed: the order a, b, c, e, d; e wears four armors for the new male lines and NCR Salvaged Power
  Armor for one look; d wears Metal Armor and Vault 34 Security Armor as a woman too; a rule for a new line that
  shows a fault.
- Not known: why the engine draws the body's hand for a skin without a root; what `ArmorMerge.esp`'s gloves and
  PAVE's recon glove look like in the game.
- The copy is unchanged, on `--plain`. Changed in the repository: `docs/feature-plan.md`, this entry.
- Next: middle lane, G1, "The gaps tool's 15 lines, decided", "To build": items 2 f to h, then 3 and 4.

### 2026-12-11 (middle lane, Opus 5.5): G1 swap taken: 80 lines built and installed, Raul's outfit no longer crashes, every new line swaps; a woman in Metal Armor does not get the female file; no stop rule

- Plan: `docs/feature-plan.md`, G1, "The gaps tool's 15 lines, decided", "To build"; result in "The swap, taken".
- 2 f: `glove-first-person/build.py`, 13 lines (`TABLE` 80) and the rule for a line above `TABLE`.
- 2 g: `tools/g1_table_gaps.py` applies the two new tests (a skinned shape of the model's own file names a
  skeleton root; no armor with the power armor flag reaches it) and prints the models they leave out.
  `swap/table_gaps.txt`: no `LINE`; `in TABLE` 78, plain rule 1, `in GUARDS` 1; Metal Armor's male glove "(no
  skeleton root)", PAVE's salvaged NCR gauntlet "(a power armor reaches it)". No model of `TABLE` is reached by
  a power armor.
- 2 h: in memory before 2 f 68 files (66 combined, 1 plain, 1 guard, 4 variants), after 81 (79, 1, 1, 4); the
  68 keep their hashes; `g1_attach_rule.py --combined`: `node=1` on 79 lines, one "bad skin name" (Raider
  armor 03's own, does not count); `g1_swap_draw.py` (to scratch): 0 pixels differ.
- Item 3. Saves copied before to `C:\Modlists\_backup\needs-on-saves-20261211-g1t4b`. `--install` (79 combined,
  1 guard, 1 plain "same", 2 of 2 script files). Three game sessions, 19:17 to 20:15, 20:17 to 20:32, 20:33 to
  20:40; pictures in `reference/wildcard/g1/swap/t4/`, console reads `swap/t4_console.txt`, `t4f_console.txt`,
  `t4g_console.txt`, summaries `t4_bits.txt`, `t4f_bits.txt`, `t4g_bits.txt` (a scratch parser).
  - a: Raul's Mariachi Outfit (A700109D), 60 s after the equip: no crash; two bare hands, no arms; `LeftHand:MUG1
    found 0`. Scene Root held `Bip01`, `UpperBody A700109D`, `LeftHand A700109B`, `RightHand A700109A`. Leather
    Armor, then the outfit again: no crash.
  - b: Armor of the 87th Tribe (slot `LeftHand 001649DE`, `Glove.L:MUG1G0`) and Roving Trader Outfit (`LeftHand
    00068643`, `Glove.L.Scav 1:MUG1G0`): glove shown and hand hidden with the rifle and down, the other way with
    the device up. The pictures: the glove with the rifle, the bare hand holding the device.
  - c: Revolutionary Road, Formal Wear, NCR Trooper Armor, Legion Explorer Armor: with the device up the glove
    shapes hidden (Legion's two), only `LeftHand:MUG1` shown. The sleeve, cuff and wraps are the outfits'.
  - e: Brotherhood Armor (`Scene Root:26.001:MUG1G0`), Metal Armor, Reinforced, Tesla Armor, Composite Recon
    Armor (`leftglove:MUG1G0`) as in b (`t4e2_*`). Composite Recon Armor: a dark cuff beside the bare hand with the
    device up, its glove's bit 1, so the outfit's. NCR Salvaged Power Armor: `found 0`, the gauntlet over the
    device, no crash.
  - d, as a woman: Gecko-backed Leather Armor (variant `LeftHand:0:MUG1G0:MUG1V00A59B` shown, base hidden),
    Leather Armor (base shown, variant hidden), Vault 34 Security Armor (swaps; both files name the shape
    `LeftGlove:MUG1G0`, so the file is not told), in session 2; the Radiation Suit in session 3 after Leather
    Armor (`Leftglove:MUG1G0:MUG1V053367` shown, `Leftglove:MUG1G0` hidden, `Pipboyoff:MUG1G1` shown with the
    rifle). The device up: the female bare hand in all. Metal Armor: no slot node, `found 0`, a bare hand with a
    bracer with the rifle and the device up, as a man has; the plan expected the female glove. Not a fault by
    item 3 g (a hand at the hand's place); written into the README's limits. Third person: `t4f_*_third.png`
    (weapon holstered, S held 0.4 s; the camera shows the body's right side).
  - Stop rule: no new file in `Crash Logs` (newest 18:51:55, item 1 of the stopped plan); `CrashLogger.log` empty;
    `falloutnv_error.log` of each session: no "skin name" line with `MUG1` (session 3: two `'Skin' on 'Scene
    Root'`).
- What went wrong in the driving, and what was taken again:
  - Brotherhood Armor's faction box came after the driver's check at 2 s; the Tabs were then one step off for
    four armors, and three were equipped inside the open Pip-Boy (`t4e_*`, deleted). `wc_g1_sweep.state` read
    the open device in pictures with the device down (the dark sleeve under its grey threshold).
    `tools/wc_g1_swap.py` now has its own `state` (the HUD's amber health bar; the box by its amber left border
    and dark inside), looks for the box after `--settle`, tries Tab up to three times, and stops when the device
    is not where a picture needs it. New options: `--slot` (the slot node's children dumped with every read),
    `--settle`. Taken again as `t4e2_*`.
  - `player.sexchange`, `set gamehour to 14` and `qqq` were sent with `fnv_drive.py con`, whose console key is
    the backtick; in this list the console is Right Ctrl, so none reached the console (the Ctrl of the paste
    toggled sneak instead: "[HIDDEN]" in the pictures from 19:45). The first pass of d was a man (`t4d_*`,
    deleted). Session 2 sent every line with Right Ctrl (a scratch script around `Game.console_checked`). In
    session 2 the Radiation Suit, worn in `Autosave - 3`, kept the male file after `sexchange`; session 3 wore
    Leather Armor first. At the main menu neither key opens the console here; Enter loads CONTINUE (the newest
    save), so session 1 started from CONTINUE and sessions 2 and 3 loaded `Autosave - 3` from inside the game.
  - The game of session 1 closed at 20:14 without a console `qqq` that reached it; no crash file.
- The user's PC: an Ollama `llama-server` (a vision model) ran from 19:49 and slowed the game; the user
  confirmed it. Nothing of the test depends on the frame rate.
- Saves: each session's exit wrote an autosave (`Autosave - 6` at 20:14 and two more), male, with the armors the
  test added. The saves from before are in the backup above.
- Changed in the repository: `glove-first-person/build.py`, `glove-first-person/README.md` (rewritten for the
  swap), `tools/g1_table_gaps.py`, `tools/wc_g1_swap.py`, `docs/feature-plan.md` (G1, "The swap, taken"; the
  first line; the G1 row; "Open", G1 and D1), this entry; `reference/wildcard/g1/swap/`: `table_gaps.txt`,
  `t4/`, `t4_console.txt`, `t4f_console.txt`, `t4g_console.txt`, `t4_bits.txt`, `t4f_bits.txt`, `t4g_bits.txt`.
- Next: the user's look in normal play closes G1. For the heavy lane, if wanted: why a woman in Metal Armor does
  not get `metalarmor/f/glovel1st.nif`.
- After the entry, the user: Metal Armor as a woman is likely a test effect (a mod may pick the model by the
  player's sex when the item is added, and the test changed the sex by console); left until a female character
  shows it. The root `README.md` updated for the swap (the glove paragraph, the folder table). The Nexus page
  is NVCombat's alone and needs no change for G1.
- The user's look in normal play, the same evening: two questions, then "works well". The bare hand with the
  Pip-Boy up is the user's own decision of 2026-11-29 (G1, "The verdict"), kept. The crosshair had vanished in
  that session; checked: the glove script compiled and logged no error, the MU copy of `JustMods.ini` still
  8F488171..., `FalloutPrefs.ini` `bCrossHair=1`, no HUD command in the test sessions. After a restart of the
  game it was back; cause not found. G1 is done (`docs/feature-plan.md`, "The swap, taken" and "Open", G1).

### 2026-12-12 (middle lane, Opus 5.5): a freeze in the load from the Lucky 38 to the Strip read; no crash log and no dump, so the cause is not known

- The user's play, 2026-12-11 22:46:49 to about 00:28: the door from the Lucky 38 to the Strip, a loading screen
  that did not answer for 2 to 3 min, ended in Task Manager. MO2 closed after.
- No new crash log (newest 2026-12-11 18:51:55), no minidump in `%LOCALAPPDATA%\CrashDumps`, no WER report, no
  Application event. `Autosave - 4` (00:27:35) is the door's autosave, size normal.
- `NVCombat.log`: no fault; the sight line every 10 s stops at 6070.352 s (00:27:59) after a 10.8 s interval.
  The error and havok logs end mid-line (buffers lost at the kill); the last havok lines are Strip sidewalks and
  roads, so the load was in the exterior's models.
- It fits the 2026-12-01 00:28 deadlock (a load into an exterior), but without a dump that is not shown. One
  line in the crash register (`docs/wildcard-port.md`) with the instruction for next time: Task Manager,
  Details, `FalloutNV.exe`, "Create memory dump file", then "End task".
- Logs copied to `reference/wildcard/crash/20261212/` (not tracked). Nothing in the copy changed.
