# Modern Mode's mods into the needs-on profile: decisions and plan

Written 2026-12-13 (evening), heavy lane (Fable 5.2), for the middle lane (Opus 5.5); changed late the same evening
by the heavy lane (D15, D16, start A2's reload test, start R, the walk) and at night (D17, facts 20 to 24, the
probe of Part 1b, start A3 in place of start A2, start R as the control) and later that night (D18, facts 25 to
29, Part 1c, the split legs) and on 2026-12-14 (D19, facts 30 to 34, Part 1d, leg K judged, the legs from K2 on)
and that night (D20, facts 35 to 37, fact 33 corrected, Part 1e, leg K2 judged, leg G1 in place of leg O) and on
2026-12-14 late morning (D21, facts 38 to 41, Part 1f, legs G1 and G2 judged, the split by paths ended, legs M and
C) and on 2026-12-14 afternoon (D22, facts 42 and 43, leg M's crash judged, leg M2) and at 14:00 that day (D23,
facts 44 to 48, Part 1g, leg C judged, leg M struck, legs P1 to P3) and late that afternoon (D24, facts 49 to 56,
Parts 1h and 1i, legs P1 and P3 judged, leg H) and that evening (D25, facts 57 to 62, Part 1j, leg H judged, the
series by script) and that night (D26, facts 65 to 68, Part 1k, the series judged, series K1 and K2) and late
that night (D27, facts 70 and 71, Part 1l, K1 and K1b judged, the store of animation file lists, the cure's plugin
and series L1) and after L1 the same night (D28, fact 73, facts 71 and 72 corrected, Part 1m, L1 judged, the
plugin's second form, series M1 and L2) and on 2026-12-15 late afternoon (D29, fact 75, Part 1n, M1, L2 and M2
judged, the fix at `0x8256D0` in place of the cure, series N1 and L3) and that evening (D30, fact 77, Part 1n
items 5a and 5b, the moment of the fix, the order start).
Replace this file when the plan changes; do not append. Lines marked (Claude) are choices without a test. The method, the tools and the rules this
plan borrows are in `docs/final-pass-needs-on.md` (the needs-on pass, Parts N-B to N-D), `docs/modern-mode-repair.md`
("Around every start of the copy") and the stop rule of `docs/wildcard-port.md`; this file names what differs. Read
for it, the game and MO2 closed, nothing under `C:\Modlists` changed: the handoff
`.claude/handoffs/20261213-medium-to-heavy-modern-into-needs-on.md`, `MODLOG.md` of 2026-12-13, the list files of
needs-on, of the Modern copy and of the stock profile, the folders and scripts of the 22 mods and of the needs-on
mods they meet, NVCombat's source and `docs/camera-design.md`. For the change: the handoff
`.claude/handoffs/20261213-medium-to-heavy-b42-text.md`, the nine `nvse.log` files under `reference/wildcard`, B42
Core's script, B42 Recoil's script (lines 1 to 200 and 440 to 470, the rest searched) and four of its six
functions, and a search of the 64 script texts of the two M.U.X. plugins. For the night's change: the handoff
`.claude/handoffs/20261213-medium-to-heavy-a2-pad-movement.md`, the logs and saves of start A2's two sessions, and
the script texts of the trial profile's 239 plugins and 342 script runner files (`tools/script_dump.py`): those of
OX Toolkit, M.U.X.'s controller and setup scripts, Dynamic Controller, Quick Select, Realtime Weapon Modding
System and MU Pad Tap read, the rest searched for calls that stop the player. For the later night's change: the
handoff `.claude/handoffs/20261213-medium-to-heavy-a3-weapon-draw.md`, start A3's console text and logs, the four
`MODLOG.md` entries of the night, and the script texts again (the dump made again from start A3's list files): of
M.U.X. the controller scripts, the equip handler and the weapon block's script, of Dynamic Controller the X and menu
scripts, the main loops of JAM's sprint and loot list and MU Pad Tap read, the rest searched for weapon, equip,
animation and key calls; NVCombat's turn step (`main.cpp` 2569 to 2740). For the change of 2026-12-14: the handoff
`.claude/handoffs/20261213-medium-to-heavy-leg-k.md`, leg K's console text, pad log, `NVCombat.log` and 40 pictures
set beside start A's and start A3's, the file lists of t1's five mods, the 554 conditions in the 500 kNVSE override
files the trial loads, and the script texts again (the dump made from leg K's list files): JAM's sprint, Hip
Control, the key test of Realtime Weapon Modding System and M.U.X.'s controller script read, the rest searched for
calls that disable a key or a control. For the change of 2026-12-14 night: the handoff
`.claude/handoffs/20261214-medium-to-heavy-leg-k2.md`, the last three entries of `MODLOG.md`, leg K2's console text
(its `MUPT` and `MUPR` lines) and two of its pictures, the two `globals.xml` files side by side, Vanilla UI
Extension's `settings.xml`, and a count of the `_VUIE` names in M.U.X.'s 42 files that hold one. For the change of
2026-12-14 late morning: the handoff `.claude/handoffs/20261214-medium-to-heavy-g2-hand-up.md`, the `MODLOG.md`
entries from D18 on, the `modlist.txt` of the trial, of needs-on and of the Modern copy set against each other,
`bDisable360Controller` in all 23 profiles, the INI files of the trial and of the Modern copy key by key, the file
lists of the four controller mods, their settings files and the readable strings of `Controller Support.dll`. For
the change of 2026-12-14 afternoon: the handoff `.claude/handoffs/20261214-medium-to-heavy-leg-m-crash.md`, leg M's
crash log, its dump (the exception record, the registers, the crashed thread's stack), the instruction at the crash
address in `nvse_1_4.dll`, xNVSE's source at 6.3.10 (`Hooks_Editor.cpp`, `ScriptUtils.cpp`), `gr_EFOV.txt`, the
list's 25 crash logs, and leg M's list files set against start 2's. For the change of 2026-12-14 14:00: the handoff
`.claude/handoffs/20261214-medium-to-heavy-leg-c-clean.md`, the last four `MODLOG.md` entries, leg C's two winners
lists, the trial's `modlist.txt`, the eight files of `[NoDelete] MU Pad Tap` with `pad-tap/README.md`, F6 ("R1 on
the pad", the try and the decision) in `docs/feature-plan.md`, the three `Controller Support.ini` files and the two
`Dynamic_Controller_Mod.ini` files side by side, and from a script dump of leg G2's list files: Dynamic
Controller's start, update, menu, RB, LS, circle and square scripts and its D-pad hold script, M.U.X.'s
`ACTxScript` in full, and a search of the two M.U.X. plugins for pad and key calls. For the change of 2026-12-14
night (D26): the handoff `.claude/handoffs/20261214-medium-to-heavy-series-by-script.md`, the last `MODLOG.md`
entry, `$R\auto\starts.csv`, the four diff files, and of all 27 starts the snapshots, `poll.csv` and
`falloutnv_error.log`; `nvse/GameProcess.h` and `nvse/GameObjects.h` of JIP LN's source (`main`). For the change
of 2026-12-14 late night (D27): the handoff `.claude/handoffs/20261214-medium-to-heavy-k1-maps.md`, the last
`MODLOG.md` entry, `starts.csv`, `diff_maps_sets.txt` and every `maps.csv` of K1 and K1b, the `falloutnv_error.log`
of all 45 starts by script, the group table in xNVSE's `nvse/nvse/NiNodes.h`, the trial's three INI files for the
keys of loading, the folder records of the game's two mesh archives and the loose KF files of the trial's enabled
mods (counts only), and the image copy of the exe along the chain of fact 71 (a subagent, about 30 reads). For
the change after L1 (D28): the handoff `.claude/handoffs/20261214-medium-to-heavy-l1-cure.md`, the last
`MODLOG.md` entry, `auto\L1\lists_as_found.txt`, the nine `MUAnimList.log` (the lines that are no path, and the
order of the paths in a slot), `plugin\src\animlist.cpp`, `tools/l1_lists.py`, and the image copy read by the heavy
lane itself, about 20 reads: `0x447330`, `0x447300`, `0x447850`, `0xAFE420`, `0xB01930`, `0xAF6BA0`, `0xAF7060`,
`0x5AE3D0`, `0x5FF950`, `0x5F38D0`, `0x600170`, `0x6003C0`, `0x6004F0`, `0x5FEDB0`, the calls of `0x95EE80`, the
list's small functions, the map's two walkers and the two entries of the heap. For the change of 2026-12-15 late
afternoon (D29): the handoff `.claude/handoffs/20261215-medium-to-heavy-m1-stewie-inline.md`, the last two
`MODLOG.md` entries, facts 73 and 74, the two `starts.csv` of M2, M2 02's `NVCombat.log`, NVCombat's rival check
(`main.cpp`, `engine.h`, `rival_math.h`), the `[Inlines]` section of the instance's ten `nvse_stewie_tweaks.ini`,
the file dates of the list's Stewie DLL, the head of Nexus page 66347 in the browser, `docs/video-plan.md` and
`docs/handoff-publish.md`. For the change of 2026-12-15 evening (D30): the handoff
`.claude/handoffs/20261215-medium-to-heavy-d29-moment.md`, the last `MODLOG.md` entry, fact 76 with
`part1n-item1\result.md`, M1-full 01's `nvse.log`, the names of the DLLs in the `NVSE\Plugins` folders of the
instance's mods, `plugin\src\animlist.cpp` (the fix's moments and the load), `plugin\build_animlist.cmd`, and the
plugin's file names in `build.py` and `pad_robot.py`.

State: Part 1 and Part 1b done 2026-12-13 night (`MODLOG.md`). Start A driven that evening: its items hold (needs
icons at 450 and 600, Wild Card's thresholds being 400 and 550), crosshair 8 / 24 / 6 built into `$X` by the user's
pick; the JAM loot list was not seen. Start A2 stopped on a lock with t1 and the pad. Start A3 read the lock with the
probe and start R ran the same sitting without t1 (both that night, `MODLOG.md`): with t1 a press of square or R2
starts a draw that never ends, without t1 the draw works, and the probe reads no lock of any kind (fact 25). Reading
again does not name the cause (facts 26 to 29). Part 1c done and leg K driven 2026-12-13 late night, judged
2026-12-14 (D19, facts 30 to 34): no lock with the four groups back, but the state could not stay (M.U.X. ran
without Vanilla UI Extension's `globals.xml`) and the leg's reads and reloads were not made. Part 1d done and leg
K2 driven 2026-12-14 night, judged the same night (D20, facts 35 to 37): the lock at the first press, so the lock
follows Vanilla UI Extension's 30 files. Part 1e done and legs G1 and G2 driven 2026-12-14 morning, judged the
same morning (D21, facts 38 to 41): both locked; the split by paths ends, because leg K, the state with all 30
paths back, was faulty too. Part 1f done 2026-12-14 noon; leg M crashed before the main menu (playtime 18 s, in
JIP LN's script runner compile), so by D21's last row "Hand up" and leg C not run (`MODLOG.md`, that entry; the
legs' folders `$R\split\M\` and `$R\split\C\build\`). Steps `c` of both tools stay built for a later leg C. The
crash judged 2026-12-14 afternoon (D22, facts 42 and 43): a read one byte past a lambda's text in xNVSE, which every
start makes and which faults only at a page's end; leg M is started once more as leg M2, and D22's table gives what
follows. The sitting of D22 driven 2026-12-14 early afternoon (`MODLOG.md`, that entry): leg M2 crashed the same way
(`ParseNextLine` under `ParseLambda`, playtime 19 s), so leg M's question stays open; leg C ran in the same sitting
and was clean (the draw and the holster end in both views, through three loads), so by D22's row "C after such a
crash: clean" (D21's "C: clean") the fault needs the controller set: "Hand up" with `$R\split\C\` and its
`build\winners.txt`. Leg C judged 2026-12-14 14:00 (D23, facts 44 to 48): t1 stays and the cure is made in the
controller set. The user's wish from leg C, RB (R1) for bullet time in place of VATS, is what needs-on has had
since 2026-11-30 through that set; leg C had it off. Leg M is struck. Two legs in one sitting name the part: leg
P1, then leg P2 or leg P3, with RB's bullet time on in each, so a clean leg is the cure. Legs P1 and P3 driven that
afternoon: both locked (D24, facts 49 to 52). Leg H driven that evening in leg C's state, twice: the first start
clean, the second locked with no button hidden (`MODLOG.md`). Judged that evening (D25, facts 57 to 62): one state
gave both results, so the single starts of D19 to D24 name no part; either the lock comes by chance at a game start
or it follows the moment of the session's first draw; a script with its own pad makes the starts and counts both
readings in three states. Part 1j done and the series run that evening (`MODLOG.md`, its entry; `$R\auto\`):
S-c 5 clean 4 locked, S-full 4 clean 5 locked, S-0 8 clean 1 locked, locked and clean inside every press time; a
pointer at process + 0x250 is lower in every locked start than in every clean one of its state from 2.5 s on.
Judged that night (D26, facts 65 to 68): the press time decides nothing and the controller set has no part, so the
set comes back as needs-on has it, RB's bullet time with it; needs-on itself locked once in nine; in every locked
start the player's 3D was built before the third-person animation files were read, by the error log and by five
pointers. Part 1k done and K1 run 2026-12-14 night, then K1 once more with the second candidate (`MODLOG.md`, its
entry; `$R\auto\K1\`, `$R\auto\K1b\`; fact 69): neither candidate cured a locked start; in all 18 starts every locked
start's third-person sequence map is smaller than every clean one's (102 to 646 keys against 778 to 1081), lacks
the equip groups 0x0411 and 0x0412, and does not change in the session, the player's rebuild included. "Hand up" by
D26's second row; K2 not run. Judged late that night (D27, facts 70 and 71): the 18 maps are nested, so each is
the first part of one fixed order; the game makes the list of a skeleton folder's animation files once at its
start, keeps it for the whole run and copies it at every build of an actor; the list comes out short (with t1 in
35 of 36 starts, without t1 in 1 of 9); six of the starts that were clean with the pistol lack a rifle's groups.
K2 is struck. The cure is the engine's own call that makes the lists again, run once at the main menu by a small
plugin of this project; Part 1l builds it and series L1 tests it. Part 1l done and L1 run 2026-12-14 late night
(`MODLOG.md`, its entry; `$R\auto\L1\`; fact 72): the player's list was short as found in 9 of 9 and whole after
the call in 9 of 9, the pistol came out in all nine; but in one start the call's own passes came out short twice
and the last left the first-person list at 258 of 512 (first-person map 223 keys), so D27's third and last rows
were met: "Hand up", the cure taken out of `$X`. In every start the list as found is the tail of the walk in time
(no loose file of the player's folder, each archive's last records), not its head. Judged after L1 the same night
(D28, fact 73): a list is built newest first, so what the game keeps is the part of a finished list that it took
first; no walk stopped, and no line of the engine's own code on this path can lose the rest. The player's own list
is made while the data loads, by the first idle record of its folder, and not by `0x95EE80`; the call at the main
menu makes every entry of the store again, creatures included, and the plugin counted two. The cure stays out.
Part 1m builds the plugin's second form (every entry read, a pass taken only when whole) and a probe mode; series
M1 (12 starts by script, no load) names the kind of fault, and L2 (nine starts) tests the second form in the same
sitting when M1 shows no fault of the heap. Part 1m done, M1 and L2 run 2026-12-15 afternoon, and an extra series
M2 (`MODLOG.md`, its entry; fact 74): no fault of the heap in twelve starts, L2 clean in nine of nine, and M2
names the cause: the empty test that Stewie's Tweaks 9.70 writes at `0x8256D0` under `[Inlines] bMisc` reads a
NaN as empty. Judged the same day (D29, fact 75): the remedy is the right test written at that address by the
plugin's third form. Part 1n builds it; series N1 (six starts) asks whether the one function is the cause and
L3 (nine) whether the fix alone brings the pistol out; the cure by calls goes out after L3; NVCombat's rival
check changes in version 38, and what is published in which order is in `docs/publish-order.md`.
Part 1n items 2 to 5 done 2026-12-15 evening (`MODLOG.md`, its entry); item 1 met its stop (fact 76): Stewie
writes the test in its PostPostLoad handler, and the plugin's listener of that message ran before Stewie's.
Judged the same evening (D30, fact 77): the plugin's code stays as it is; its DLL is installed as
`zMUAnimList.dll`, so that its listener comes after Stewie's, and one start with the key at 0 (the order start)
shows the order before N1. Part 1n item 5a done the same evening (`MODLOG.md`, its entry); item 5b done the
same evening, one order start, D30's first row (`MODLOG.md`, its entry); items 6 and 7 and the series of D29
done the same evening: N1's first row (six of six born whole with the fix written at PostPostLoad), L3's first
row (nine of nine "clean", lists and maps whole); the fix is the remedy (`MODLOG.md`, its entry).
Start A3's rest driven by hand the same evening (`MODLOG.md`, its entry; `$R\a3rest`): the pistol draws on the
pad, no lock, four loads with no `Division by zero` line; T1 passes.
Start B's Before done the same evening (`MODLOG.md`, its entry): `wc_final.py` knows the load list, `--pad`;
the trial in t3's state (the lists with steps `t1` and `t3`, `$X` the build of `t1,t2,t3,cure --mode 1 --fix 1
--jdc 8 24 6`); the weapons are named there; item 4 reads `fov_out` with `tools/fov_watch.py` and
`wpn_sight_fov` with `GetWeaponSightFOV`. Start B driven the same evening and its After done that night
(`MODLOG.md`, both entries; `$R\t3`): items 1 to 7 hold, T3 passes. The walk's one 10.6 s frame is the user's
Alt-Tab; the walk stuck on a rock and passed no door, so it holds no door load. Start C driven the same night
(`MODLOG.md`, its entry; `$R\t4`): items 1 to 3 hold (walk p99 16.94); its After done the same night (`MODLOG.md`, its entry): T4 passes. Next: Part 3, with
steps t1, t3, t4 passed (the user's choice, 2026-12-15). NVCombat 38 built the same night (`MODLOG.md`, its entry;
`plugin/README.md`, "Version 38"): host and stub tests pass, not installed; an `NVCombat.dll` in `$X` would lose to
`[NoDelete] MU NVCombat`, so the start in M2's state is left out, and Part 3 item 2 puts 38 in, its short start
showing "rival: ready". The probe's keys are Scroll Lock, F8 and F7.
Part 3 done the same night (`MODLOG.md`, its entry; `$R\RESULT.md`): steps t1, t3, t4 and NVCombat 38 in
needs-on, `final_freeze.py` knows them, N-B's checks and xEdit as expected, the short start with "rival: ready",
the fix at PostPostLoad and both lists whole; the pass rule met. needs-on is frozen in `$R\freeze`. Next: Part 4.
needs-on's files as frozen
(freeze made again). No console teleports in any start (D16).

## The decision (the user, 2026-12-13)

The mods `[NoDelete] Modern Hardcore Performance` has on and needs-on has off go into `[NoDelete] MU Hardcore
Performance Needs On`, all groups but the Pip-Boy group (the handheld 2500 stays), only where they cause no conflict
and no fault. The camera and movement group must not replace NVCombat: only what NVCombat lacks is taken from it.
The needs-on crosshair becomes thicker and easier to see. Then the freeze and the xEdit checks again, then the
playthrough. Trials run in a profile copied from needs-on, never in the played one. Which mods pass, and how, was
left to this lane.

## What was read (facts)

The scripts and their output: `reference/wildcard/modern-into-needs-on/read/` (`winners_if_on.txt` is the file winner
of each of the 2,260 files of 18 candidate folders if all were on in needs-on; `b42_gun_ini_coverage.txt`,
`scoped_all.txt`, `scoped_millenia.txt`; the crosshair textures as a picture).

1. **Where the 22 stand in the list's own profiles.** `FNV Wild Card - Hardcore - Performance Mode` (the profile
   needs-on was copied from) has Advanced 3rd Person Camera, 360 Movement, its patch for the animation overhaul,
   the Fixpack's 360 patch and Walking Inertia on. They are off in needs-on because this project switched them off
   for NVCombat (`docs/wildcard-port.md`, "Per feature"; `docs/feature-plan.md`, step A1 of 2026-11-30). The other
   17 are off in the stock profile and on only in the Modern profiles.
2. **The two M.U.X. plugins override nothing.** `OX Toolkit.esm` (ESM flag, no master, 23 new records) and
   `M.U.X. Series - Interface Overhaul.esp` (master `FalloutNV.esm`, 49 new records): 0 overridden records against
   the 239 active plugins of needs-on (`tools/esp_overlap.py`). Neither script set changes a game setting or an INI
   setting of the game; they write only their own INI files.
3. **M.U.X. and The HUD Editor both replace `menus\main\hud_main_menu.xml` and `menus\vats_menu.xml`.** In needs-on's
   order M.U.X. would win both (line 168 against 1258). M.U.X.'s own page text names The HUD Editor as not
   compatible. The HUD Editor's script writes every frame to an element only its own file has. M.U.X.'s file keeps
   the vanilla elements as shells (`HitPoints`, `ActionPoints`, `HardcoreMode`, `ReticleCenter`, `Info` and others)
   and draws its own blocks (`MUX_Compass`, `MUX_Weapon`, `MUX_Status` and others). M.U.X. also restyles JAM's loot
   list and two B42 prefabs, as in Modern.
4. **How needs-on shows the needs today.** The winning MAPMO settings file (`Wild Card Base INI Tweaks`, the list's
   bytes again since the morning) has `bShowHardcoreNeeds=0`: MAPMO's four bars are off. What the HUD shows is the
   game's own labels. `[H] [MI] Hardcore Needs Rearranged` holds three HUD Editor edits (compass, breath meter,
   sneak indicator), a MAPMO settings file that loses to the list's, and a script that places MAPMO's hidden icons.
5. **How M.U.X. shows the needs.** No bars. `MUX_Status` draws an icon for thirst, hunger, sleep and radiation
   once the value reaches its first stage, faint at stages 1 and 3, solid at 2 and 4 (`MUXSetupScript` 702 to 737,
   option `bStatus`, on in the winning `MUX.ini`). Nothing fades them. The numbers stay on the Pip-Boy's Stats page.
   `Modern Mode - Hardcore` runs the needs this way. The vanilla `HardcoreMode` block is kept in M.U.X.'s file with
   empty x and y; where its labels land was not seen.
6. **M.U.X.'s compass is its own.** The engine's compass window is hidden (`HUD_Template.xml` 240 to 251). A script
   builds the strip from `GetCompassTargets` (colour by `IsCompassHostile`, within 10,000 units and 45 degrees
   either side of the view) and from the active quest's targets through `GetCurrentQuestObjectiveTeleportLinks`,
   with no distance limit; other quests' targets within `bDistance` + 1000 (5,000 units). So by reading, the MU rule
   "quest markers at any distance" holds for the active quest without Stewie's key, and hostile ticks are drawn.
   Whether Stewie's `bShowFiringEnemies` and `bHideEnemyMarkers` reach the list `GetCompassTargets` returns is not
   known. `[MI] [O] Two-Way Compass Fade` is one texture for the engine's compass, which M.U.X. hides.
7. **`[MI] Condition Meter Icons` writes into `ActionPoints/Meter:0` and `justify_right_text:0`**, which M.U.X.'s
   file does not have at those places. The Modern INI mod sets Stewie's `bArmorConditionLabel = 0` (needs-on: 1).
8. **Vanilla UI Extension replaces 30 menu files of Vanilla UI Plus** (Stats, Items, Map, container, barter, wait,
   dialogue and others). No MU mod holds one of them in needs-on, no MU script writes a HUD element, and
   NVCombat's source names none. One MU script reads a menu element: `gr_Fast Travel Expenses.txt` reads
   `MapMenu/GLOW_BRANCH/MM_Tabline/_CurrentTab`; the Extension's `map_menu.xml` has `GLOW_BRANCH` and `MM_Tabline`
   (line 1304). `[MI] Vanilla UI Plus - Max Carry Weight Patch` is one script record over `Vanilla UI Plus.esp`;
   Modern runs without it.
9. **M.U.X.'s gamepad code ("Controller Tweaks", quest `ACT`) is off in the winning `MUX.ini`** (`[Preset4]` values
   1 to 8 are 0). What still runs: in every menu frame `EnableButton 12303`, `EnableButton 33728`, `EnableTrigger
   1`, and at load `EnableButton 14`. The controller set (Dynamic Controller Mod, Controller Support NVSE, Fallout 4
   Controller Scheme) shares no file path with the five interface mods. Dynamic Controller disables buttons only
   while its own wheel is held. MU Pad Tap only reads buttons. The list never runs the two sets together.
10. **The crosshair is JAM's Just Dynamic Crosshair in both profiles.** M.U.X.'s `Reticle.xml` is the label of the
    activation prompt, not a crosshair, and M.U.X. has no size option for one. M.U.X. ships its own seven JDC
    textures: a white core with a black outline (`jdc_textures_mux_left_cleanjam_right.png`); needs-on's winner
    today, Clean JAM, is a plain white line that fills 6 of 16 texture pixels. The size is `[JDC]` in
    `Config\JustMods.ini`: needs-on `JDCLengthMin=8`, `JDCLengthMax=24`, `JDCWidth=3`, `JDCModeHolstered=0` (the
    user's choice X1 of 2026-11-26); Modern 16, 72, 8 and 7. At width 3 the white line is about 1 screen pixel wide.
    JDC's visibility copies `AmmoTypeLabel`, which M.U.X.'s file lacks; whether that hides anything is seen in T1.
11. **B42 Optics and PSRO exclude each other.** The list author's notes say so on both sides ("Not compatible with
    NVR or PSRO", "Not compatiable with b42 optics"), and both use the vanilla reticle texture names. B42 Optics is
    one script: a weapon gets a lens scope when `Config\B42Optics\Guns\<EditorID>.ini` exists; any other scoped
    weapon keeps the game's full-screen overlay. With the four sight mods on, 84 of the 182 scoped weapon records
    of needs-on's load order (overrides counted again) have such a file and 98 have none: 34 of the 37 scoped guns
    of `mil.esp` have none, the Gun Add-on's 13 all have one. The lens is a second render of the scene at 512
    pixels while aiming.
12. **B42 Optics and NVCombat.** The lens is first person only. In third person the engine cuts to its scope view
    as it does today, and at release B42 Optics taps the view key to go back (`tc 13`); while aiming it disables
    the view key and the Pip-Boy key. It calls `fov` every frame of the aim. NVCombat passes the engine's FOV
    unchanged in first person and while the scope flag is up (`main.cpp` 2029, 2064), and a weapon with a built-in
    scope has no aim camera (1974 to 1978), so by reading the two do not write the same thing. A weapon whose scope
    comes from a weapon mod and has none attached is left alone by B42 Optics (`B42OW0`, "scope from mod"): the
    plain 9mm Pistol and Varmint Rifle, NVCombat's test weapons, both have a B42 file.
13. **`[INI] Scope Aim Tweaks (Plugin)`** adds a blur and a fade from black when a scoped weapon aims; the list's
    note on it reads "B42 Scopes off". Its plugin `Scope Aim Tweaks.esm` is master of nothing.
14. **`[M] Iron Sights Aligned - Mod Support`** is the same installer as the `[FOMOD]` one that is on, with more
    chosen: 251 sight files, 212 of them for weapons that have none today (211 match a weapon of the load order,
    mostly Another Millenia guns). It would win over 40 files of `Wild Card Base INI Tweaks` (15 differ), 24 of the
    two Another Millenia mods (all differ) and 4 of the `[FOMOD]` one. Read by ISControl Enabler, which is on.
15. **Enhanced FOV** sets the first-person, third-person, viewmodel and Pip-Boy FOV at every start and view change
    (the list's file: 90, 90, 90, 57; needs-on has 90, 90, 80, 47 from `falloutcustom.ini`), raises each weapon's
    sight FOV with the world FOV (`ISAdjust`), and adds one thing nothing else has: with a scoped weapon in third
    person, holding Activate switches the scope off, by clearing the weapon's scope flag. That flag is what
    NVCombat's aim camera rule reads. B42 Optics does not need Enhanced FOV.
16. **Real Time Reflections** is one DLL and four shaders. Its settings file comes from `Rose FNV INI Tweaks`, on in
    both profiles: reflections on every environment-mapped material, the low quality mode (sky only, no LOD), two
    cube faces a frame, a screen-space fake indoors. Shader Loader is on in needs-on. The cost on the RTX 3050 was
    never measured; the Modern copy ran ten minutes with it and the user named no slowdown.
17. **The two INI mods** hold the same files but four (`ItemAssistant.ini` and the two encounter files only in the
    Wild Card one, `CraftingXP.ini` only in the Modern one, whose mod is off) and differ in two: Stewie's
    `bArmorConditionLabel` (1 and 0) and JIP CCC's `AntiOverlap` (0 and 1; it moves the sneak meter, the enemy bar
    and the quest text when the companion bar shows). Both hold the same `MUX.ini`.
18. **MO2's lock.** `lockedorder.txt` pins 77 plugins to their index among the active plugins. A plugin taken out or
    put in moves every later index, MO2 puts the locked ones back, and neighbours change places (decision 13 of
    `docs/final-pass.md`: 39 pairs after one removal). In needs-on `TheHUDEditor.esm` is active plugin 38 (ESM
    flag), `Vanilla UI Plus - Max Carry Weight Patch.esp` 118, `Scope Aim Tweaks.esm` 71. A mod switched on in
    `modlist.txt` by hand does not get its plugin ticked by MO2 (Claude: MO2's behaviour as known, not tested
    here), so the tool writes the plugin lines itself and each start asks the game whether both are loaded.
19. **The Modern copy's start 2** (ten minutes, 2026-12-13): `nvse.log` holds MAPMO's known error text and no line
    of OX Toolkit, M.U.X. or B42 Optics.
20. **Start A2's two sessions, from the logs and the saves.** Session 1 (18:43:50 to 18:47:36): the load ends at 93.1 s
    of `NVCombat.log` and the stick moves the player at 94.2 s. At 150.3 s the weapon leaves the hands ("weapon none").
    At 206.3 s the 9mm Pistol is back, at the end of a sight interval of 13.7 s in place of 10.0 (Claude: a menu open
    for about 3.7 s; the earlier entry calls it a stall). The view is switched at 174.4, 176.5, 189.0 and 196.8 s, so
    the view key worked between. Exit at 226.0 s. None of the three autosaves holds a new created reference, so the
    pistol was unequipped, not dropped. Session 2 (18:52:39 to 18:55:04): no weapon change; one sight interval (112 to
    122 s) has 2,025 formula calls where the others have 4,500 to 5,400. The two `nvse.log` files hold the same lines
    but the two autosaves (one load each, no `Division by zero`). When the lock began, whether it came in session 2 and
    how it ended are not on record.
21. **What stops the stick and WASD at once.** Three kinds of lock, by reading: the game's own movement flag
    (`DisablePlayerControls` with its first argument), xNVSE's flags kept per mod (`DisablePlayerControlsAlt`,
    `DisablePlayerControlsAltEx`), and a speed of 0 (`SpeedMult`). `DisableControl` and `DisableKey` act on keys and
    mouse buttons and `DisableButton` on pad buttons, so none of these alone stops both devices (Claude: as xNVSE and
    JIP LN are known, not tested here). Among the 6,302 plugin scripts and 342 script runner texts the trial loads,
    outside the game's own quests, these set one of the three: B42 Interact (`ln_b42interact.txt` 1039 to 1045:
    `SpeedMult` damaged by 299 and looking disabled while an interaction's animation plays, given back by its event
    `B42Rab`); the reload fix of Unofficial Patch NVSE Plus (`UPNVSEP1by1ReloadFixQuestSCRIPT`: with a pad connected the
    movement flag for one frame, started only by a loop reload, which the 9mm Pistol does not have); B42 Bash (the
    movement flag set and cleared in one call, on a bashed lock); Enhanced Movement (`AltEx` bits 6 and 7); Simple
    Death; OX Toolkit (fact 22). Reading ties none of them to the reload button with a 9mm Pistol.
22. **OX Toolkit's handlers** (`OXMain` 50 to 52, registered at every load). F11 runs `OXActivator`: opening the bar
    sets OX's own `AltEx` flags (bits 1, 2 and 5 to 11; not bit 0, movement) and calls `DisableControl` for all 28
    controls; closing it with F11 enables them all. `OXMenuOpen` runs at every menu that opens: it hides the bar, calls
    `FreezeTime 0` and `SetGlobalTimeMultiplier 1 1`, clears OX's flags and enables only controls 13 and 15. So a menu
    opened while the bar is open leaves 26 controls disabled for keys and mouse (forward, back, attack and ready weapon
    among them) until F11 is pressed twice, and every menu the user opens sets the time multiplier to 1, whatever JAM's
    bullet time or Quick Select had set. Start A opened and closed the bar with F11. Whether F11 was pressed in start A2
    is not on record.
23. **M.U.X.'s pad calls, read again.** `EnableButton 12303` is the D-pad, A and B; `EnableButton 33728` is Y, LB, RB
    and both stick clicks. They and `EnableTrigger 1` run in `ACTxScript`'s MenuMode block; Dynamic Controller's own
    `DCMuMenuUp` enables its buttons in menus too (LB, RB and B by MU Pad Tap's file). `EnableButton 14` (D-pad down,
    left, right) runs after the OX bar is closed (`MUXSetupScript` 440 to 475), not at load. Quick Select disables D-pad
    left and right at load (`DisableButton 12`) and enables them itself in menus. At every load `ACTxScript` also
    registers `TNVS` on control 6 (aim), whatever the options; it changes only the night scope's image space. With
    `[Preset4]` at 0 no line of M.U.X.'s 43 scripts disables a button, a control or the player's controls.
24. **Quick Select and Realtime Weapon Modding System on the pad.** Quick Select opens on D-pad left (weapons), right
    (aid) and up (throwables). While open it slows time (`sgtm`), stops the mouse and the right stick and disables A, B,
    X, Y, the triggers and controls 4, 5, 6, 13, 25 and 26. Letting X go drops the selected item, letting the D-pad go
    equips it, and the empty first square unequips the weapon (`QuickSelectCloseMenu` 22 to 26). Realtime Weapon Modding
    System (LB with D-pad up) disables control 4 and the mouse while its key is held. Both leave the left stick and WASD
    alone and both stop the camera, which the user saw turning. M.U.X. replaces Realtime Weapon Modding System's prefab
    file, JAM's `JLM.xml` and B42 Descriptions' `B42DWorld.xml` (`read/winners_if_on.txt`).
25. **Start A3 and start R** (2026-12-13 night; `$R\a3`, `$R\r`). With t1 and the DS4, a press of square (the
    game's ready weapon) or of R2 with the pistol holstered starts a draw that never ends: the pistol never reaches
    the hands and the player stops; with nothing equipped square frees the player (the user's words). The first
    square came 2.1 s into play, in third person, with the stick forward. Four probe reads, one at rest in first
    person and three at the lock in third person: every value at the lock is as at rest, `animaction` -1 and
    `weaponout` 0 with the 9mm Pistol equipped; the one difference is the D-pad's left and right, disabled at rest
    and enabled at the lock. No release was tried: key 2 (Pause) never reached the game. Start R (t1 off, `$X` the
    probe alone, the same pad and save): the draw works through the whole sequence; the user pressed no probe key,
    so needs-on has no read to set beside A3's. Start A (t1, no pad, `$X` without `JustMods.ini`) had the pistol
    out in both views. So the lock was seen only with t1, the pad and t2's file together, and these starts do not
    show whether it needs the pad or t2's file.
26. **Square, R2, L2 and cross are the game's own on the pad.** The winning `Dynamic_Controller_Mod.ini`
    (`[NoDelete] MU Pad Tap`) has `bX`, `bRT`, `bLT` and `bA` at 0, so Dynamic Controller neither disables nor taps
    them (`DCMxX` 6 to 8); it emulates LB, RB and B. Controller Support's file maps the left stick's click (key 42)
    and eight buttons with LB held; plain square has no key there. JAM's loot list takes cross and square
    (`JLMButton1=4096`, `JLMButton2=16384`) only while its list is up (`JLMMainLoopEventHandler` 24 to 27 and 185
    to 199).
27. **No script of t1 names a draw.** In `OX Toolkit.esm` and the M.U.X. plugin no line calls `SetWeaponOut` or
    plays an idle or a group, and the lines that tap or hold a key or a control or that equip a weapon are all in
    Controller Tweaks, whose options are 0. The three calls of `ReloadEquippedModels` (`TPDSRestorer`, `TPDSScopeRemove`, `TPDSScopeRestore`) run
    only after that menu took a scope off. M.U.X.'s equip handler (`MUXOnReloadEquip`) and its weapon block
    (`MUXWeaponInformation`) read the weapon and write HUD values. With `[Preset4]` at 0 the game-mode half of
    `ACTxScript` (139 to 317) does nothing. Among all scripts of the trial `SetWeaponOut` is called only by JAM's
    sprint (`JVSAnimEffectScript`, `JVSOnKeyDownEventHandler`, `JVSMainLoopEventHandler` 307), whose settings are
    needs-on's. NVCombat's turn step (`main.cpp` 2569 to 2740) reads the weapon-out byte, the aim byte, the sit
    state, the dialogue menu and the Pip-Boy mode, none of which a file of t1 holds; it changes the movement word,
    and whether it stops the player while a draw is pending is not read.
28. **The files t1 changes under scripts that stay.** M.U.X. takes the place of 12 files other mods hold in
    needs-on: `hud_main_menu.xml` and `vats_menu.xml` (The HUD Editor's), three prefabs (`JLM\JLM.xml` of JAM, `B42
    RWMS\B42_RWMS.xml` of Realtime Weapon Modding System, `B42Descriptions\B42DWorld.xml`) and the seven JDC
    textures; 880 of its files are new. Vanilla UI Extension takes 30 menus of Vanilla UI Plus and adds 59 files.
    `$X`'s `JustMods.ini` differs from needs-on's winner in `JDCWidth` alone. JAM's loot list and Realtime Weapon
    Modding System are scripts with pad code that read and write the prefabs M.U.X. replaces; the first acts on
    square, the second on the equipped weapon (its script unequips and equips it, `B42RWMSs` 310 to 406; by its
    lines 109 to 119 it is active only while its key is held).
29. **The six controls the probe read as disabled for keys** (5, 7, 8, 12, 15 and 27, at rest and at the lock) are
    not Dynamic Controller's, as `MODLOG.md` has it: no script of `Dynamic Controller.esp` calls `DisableControl`.
    By the default keys 5, 7 and 15 are E, R and T (Claude: the bindings were not read from the profile). Among all
    scripts only JAM's loot list disables those three (`JLMKey1` to `3` = 18, 19, 20; `JLMCrosshairEventHandler`
    216 to 218), and only while its list is up, together with cross, square and the D-pad's up and down, which the
    probe read as enabled. 8 and 12 are Enhanced Movement's. Whether needs-on reads the same six is not known
    (fact 25).
30. **Leg K by its logs and pictures** (2026-12-13, 23:29 to 23:34; `$R\split\K`). One load: `NVCombat.log` has one
    "a load starts" line, `nvse.log` one `DoLoadGameHook`, and the pad log ends with circle, Start twice and cross
    twice (the pause menu and QUIT). The two reloads of that night's sitting and its last Scroll Lock were not made;
    the one probe read is the read at rest, before the first press. Square was pressed 47 times, 14 of them held
    0.8 s or longer. Third person: NVCombat's aim camera came on four times and two shots were fired there, so the
    draw ends in third person. First person: the user's capture before the first press shows no arms; from 4 s
    after the first press the pistol is in the hand in every first-person picture, in the pose start A's
    first-person pictures have with the weapon out (`t1\compass_gs_00`, `compass_gs2_02`). JDC shows the crosshair
    for a weapon out in both views and hides it for a holstered one (`JDCModeOut1st=3`, `JDCModeOut3rd=3`,
    `JDCModeHolstered=0`): the crosshair is missing in first-person pictures 02 and 12, where the pistol is in the
    hand, and present in 20 and 29 and in third-person pictures 10, 17, 18 and 33. Unarmed (from 367.2 s of
    `NVCombat.log`, through Quick Select's empty square): picture 21 has both hands in the pistol grip with no
    pistol and "Unarmed Fist" in the weapon block; pictures 23, 25 and 26 have raised fists.
31. **What leg K and start A3 share.** In start A3's third-person pictures at the lock the pistol is in the hand,
    the arm hangs down, and the probe reads `weaponout` 0. In leg K's first-person pictures the pistol is in the
    hand while the crosshair is the holstered one. Both are the same disagreement: the body holds the weapon and
    the engine's weapon-out flag says holstered. So leg K's faults read as the lock's cause in a weaker form, not
    as a second fault (Claude: read from pictures; no probe value was taken in leg K after the first press).
    Start R has no picture and no read to set beside it (fact 25). The user's word of 2026-12-14: before
    2026-12-13 needs-on worked in full with the pad, so none of it is needs-on's.
32. **t1 holds no animation.** The five mods are 104 menu files, DDS textures, 4 WAV files, one INI, two UIO text
    files and the two plugins (`read/winners_if_on.txt`): no KF, no NIF, no DLL, no kNVSE folder. Every animation
    mod of the trial is needs-on's own and was on in start R. Of the 554 conditions in the 500 kNVSE override files
    the trial loads, none reads a HUD element, the pad or a plugin of t1. So "a broken first-person animation mod"
    (the user's guess after leg K) can only mean needs-on's own set, and only a start without t1 can show that.
33. **What M.U.X. asks of Vanilla UI Extension** (corrected 2026-12-14 night: the earlier text had `_VUIE` read in
    43 files and 78 times in the HUD file; that count took the names `_VUIE+...` of fact 37 for the flag). The flag
    `_VUIE` (107) is set in Vanilla UI Extension's `Menus\globals.xml` and read by one file of M.U.X.,
    `menus\prefabs\MUX\Addon.xml`, in two places: the text "Vanilla UI Extension Not Detected. Please Install
    Version 1.07 or later.", which M.U.X.'s HUD prints for the whole session without the flag, and its "Outdated"
    twin. The flag switches nothing else. What 42 of M.U.X.'s files read, 539 times in all and 78 times in
    `hud_main_menu.xml`, are the setting values of fact 37. Of group `vui`'s 30 files the HUD can reach
    `globals.xml` and the prefabs `VUI+\background.xml`, `fonts.xml`, `settings.xml`, `text_box.xml`,
    `card_info.xml` and `item_stats_display.xml`; the other 23 are menus that load when opened (Claude: by the
    files' names, not traced through the includes). So leg K changed M.U.X.'s own HUD (the warning text showed and
    every setting value read 0) and was not "M.U.X. whole".
34. **Scripts that stop forward and back with `DisableControl`, and the six controls again.** JAM's sprint calls
    `DisableControl` 0, 1, 2 and 3 for one frame after a sprint ends in first person (`JVSMainLoopEventHandler` 138
    to 144, set by `JVSAnimEffectScript` 52 to 57), and while a sprint runs it disables 10, 9, 6, 4 and 7
    (`JVSOnKeyDownEventHandler` 97 to 127). Its button is the left stick's click (`JVSButton=64`), not square, and
    its settings are needs-on's (`JVSAnims=1`, `JVSForcedHolster=0`). Its sprint is a special idle
    (`SpecialIdleSprint`); a special idle left playing holds the player in place with the camera free (Claude: as
    the engine is known, not tested here), and the probe did not read `IsIdlePlaying`. The six controls of fact 29
    are, by the game's control codes, activate, ready weapon, sneak, jump, wait and grab: on the default pad layout
    the six buttons Dynamic Controller does not emulate (cross, square, the left stick's click, triangle, Back, the
    right stick's click). Leg K read the same six at rest with JAM's own `JLM.xml` in place, so M.U.X.'s `JLM.xml`
    does not set them. Realtime Weapon Modding System starts on a held key alone (`B42RWMSs` 109), not on a value
    of its prefab.
35. **Leg K2 by its trace** (2026-12-14, 01:05 to 01:12, two game sessions; `$R\split\K2`). `out` 0 and `act` -1
    on all 284 lines, through 47 presses of square in both views and four loads: no draw started. `idle` 0, `jvs`
    0, `clip` 13 and the 9mm Pistol on every line; the masks at rest are start A3's and leg K's. `mv` (`IsMoving`)
    follows the stick, not the player: in load 3 of the second session it reads 1 or 2 for 28 s in all between
    releases 1 and 7, and the seven release lines hold one position (x -69316.6, y 2218.8, `FinalStart`'s spot).
    So D19's test of the lock ("`mv` 0 while the stick is forward") can never be met. That the player stood held
    is on record for load 3 alone, by the release lines; for the other loads it is the user's word. In load 3 the
    stick was not moved before the first press (`mv` 0 from 0.22 s to 57.14 s); in the first session `mv` reads 1
    before the first press (from 1.50 s and from 3.11 s), without a position.
36. **Releases 1 to 7 lift nothing** (leg K2, load 3, 01:11:42 to 01:12:39). The time multiplier, `SpeedMult`, the
    game's player controls, the 28 controls with W, S, A and D, the pad's buttons, triggers and sticks, and the
    restraint were given back in turn; the position and `out` 0 stayed, and the four presses of square after
    releases 5, 6 and 7 started no draw. Release 8, the draw by script, was not run. For one frame after release
    5 and after release 6 the masks read as on a load frame: `ctl` 134345120, which adds controls 13, 14 and 16
    (the view, the Pip-Boy and VATS, by the game's control codes), and `btn` 1036, then 0. After release 6 `btn`
    stays 8960: LB, RB and B are disabled again at once (Dynamic Controller's), the D-pad's left and right stay
    enabled. The same one-frame values come four times in the second session's first load (8.09, 11.61, 35.99 and
    47.44 s), each leaving `btn` at 9984 (Claude: the frame after a menu closes; not set against the pad log).
37. **The two `globals.xml` files differ in three places** (side by side, 2026-12-14 night; the middle lane's read
    of that night names the same three). Vanilla UI Extension's sets the flag `_VUIE` 107 (fact 33). It includes
    `Menus\Prefabs\VUIE\settings.xml`, a file of its own that no other mod holds. It fixes `_VUI+InsideButton` at
    35, where Vanilla UI Plus has 15, plus 10 without `_Has360Controller`. The settings file sets 29 values:
    `_VUIE+FontShadow` 1, `_VUIE+FontOutline` 3 and `_VUIE+ImageOutline` 1 (by its own comment 0 switches them
    off); twelve colour parts; nine alpha caps (`_VUIE+Alpha50` to `Alpha255`) and `_VUIE+PowerArmor` 255; four
    switches that are 0 (`SubColor`, `PromptColor`, `LowMeter`, `SkinOverride`). M.U.X.'s files read the font
    shadow and the font outline 108 times each, the caps 98 times (`PowerArmor` 42, `Alpha100` 28, `Alpha150` 24),
    the colours 213 times and the switches 12 times. Vanilla UI Extension's own files read them in
    `VUI+\Image_Outline.xml` (which its message box includes), the quantity menu and three VATS text boxes. With
    Vanilla UI Plus's `globals.xml` all 29 read 0: no outline, no shadow, and whatever is drawn under a cap is not
    seen. No path from one of these values, or from any menu file, to the draw is known.
38. **Legs G1 and G2 by their traces** (2026-12-14 morning; `$R\split\G1`, `$R\split\G2`; one load each, no
    reloads). `out` 0 and `act` -1 on every line of both, through six presses of square in each, in both views: G1
    with Vanilla UI Plus's `globals.xml` back, G2 with Vanilla UI Extension's `globals.xml` live and the five paths
    back that the include lines reach before the first press (`message_menu.xml`, `Prefabs\text_box.xml`,
    `Prefabs\VUI+\background.xml`, `fonts.xml`, `settings.xml`). F8's `SetWeaponOut 1` left `out` 0 in both (three
    presses in all): the game does not carry out a draw, whoever asks for it. The masks do not change after the
    load frame. "Held", by the positions: after the first press in first person in both legs. In third person the
    player walked after two presses and stood after a later one (G1), or stood for 34 s from an R2 with the pistol
    holstered, 12.6 s after the last press of square (G2). R lifted the hold twice in G2 and not in G1. The user's
    word after G2: with the pad on, the draw key and fire on the keyboard stop the player the same way.
39. **What legs K, K2, G1 and G2 say together.** Locked: K2 (all 30 paths Vanilla UI Extension's), G1 (29), G2
    (25: `globals.xml` and the 24 the include lines do not reach). Not locked: K (none), and K had faults of its
    own (facts 30 and 31: the pistol in the hand in first person without the weapon-out state, no holster on a held
    square, the pistol grip when unarmed). Two readings fit all four legs. One: a path among the 24 is loaded
    before the first press in a way the include lines do not show. Two: there are two carriers, one in
    `globals.xml` and one among the five, and each is enough; G1 took the first away, G2 the second, only K both.
    Neither reading leads to a cure: the best state the paths can give is leg K's, and leg K's was faulty. So the
    30 paths change how strong the fault is, not whether it is there. Its root is in what leg K still had of t1
    (the two plugins, M.U.X.'s HUD pair and 880 files, Vanilla UI Extension's 59 new files) with the pad on.
40. **The engine's controller switch.** `falloutprefs.ini`, `[Interface]`, `bDisable360Controller`: 1 in all 19
    profiles the list ships and in the Modern copy; 0 in the three MU profiles (the copy, needs-on, the trial).
    The trial's and the Modern copy's INI files differ in four keys: that one, `bGamePadRumble` (1 and 0),
    `b30GrassVS` (1 and 0) and `fPipboy1stPersonFOV` (47 and 55). So the user's long Modern session of 2026-12-13
    ran with the engine's controller off (the user's word of 2026-12-14: keyboard and mouse only, the pad does not
    work there). Start A (t1, the pad not connected) drew in both views. Every start with t1 and the pad on had
    the fault. No profile but the trial has run M.U.X. and Vanilla UI Extension with a controller the game reads.
41. **The mods on in the trial and off in the Modern copy: 49** (the two `modlist.txt`). The controller set is
    four of them. `[O] [INI] Controller Support NVSE`: one DLL of 2021 that passes pad buttons on as keys by its
    settings file (XInput 1.3; `GameModeOnly=1`; the left stick's click is key 42, eight more keys with LB held);
    its strings name no menu, weapon or animation. `[O] [INI] Fallout 4 Controller Scheme`: four settings files,
    each also held by an MU mod. `[NoDelete] MU Pad Tap`: two script runner files, two functions, three settings
    files. `[1k] [O] Dynamic Controller Mod`: `Dynamic Controller.esp` and textures; its settings file
    `Config\Dynamic_Controller_Mod.ini` is held only by the two mods before, and the winning one (MU Pad Tap's) has
    these values not 0: `bLB` 1, `hLB` 2, `dLB` 1, `bRB` 2, `hRB` 2, `hLS` 3, `hRS` 1, `bB` 1, `Hold_Active` 1. The
    other 45, by their names (which of them hold a script or a DLL is not read here): `$X`; NVCombat, MU Aim
    Assist, MU Dynamic Camera Shake, MU Flashlight, MU First Person Left Glove, MU Collision Fixes, MU Settings, MU
    YAPR; the handheld Pip-Boy set (seven mods); the Wild Card INI mod; Scope Aim Tweaks; the two encounter mods;
    17 Dragbody mods; the three PSRO mods, the Bozar scope, Christine's Sniper; the Ranger helmet lights, the LOD
    box fix and the Millenia shop fix. On in the Modern copy and off in the trial: 19 (the 17 of D1's 22 that t1
    does not bring, and the two Modern repair mods).
42. **Leg M's crash is xNVSE's lambda compile reading one byte past its text.** From the dump
    (`$R\split\M\FalloutNV.exe.14168.dmp`): a read at 0x47014000 failed, `esi` is 0x47013FFF, and the instruction at
    `nvse_1_4.dll`+0x6F6A0 is `movzx ecx, word ptr [esi]` (bytes `0F B7 0E`, the same in the dump and in the DLL on
    disk). So a two-byte read began at the last byte of a page, and the page after it was not readable. From
    xNVSE's source at 6.3.10, the version `nvse.log` names (the call trace's line numbers fit it): `ParseNextLine`
    reads two characters at every position of a text to look for a comment mark (`Hooks_Editor.cpp` 699);
    `ParseLambda` copies a lambda's text into a buffer of exactly its length plus one byte and compiles that buffer
    (`ScriptUtils.cpp` 2982 to 2985 and 3041). At the buffer's last byte the read takes one byte from past the
    buffer. Every lambda compile does this, in every start of every profile whose scripts hold a lambda. It faults
    only when the buffer's last byte is the last byte of a page and the next page is not readable. The line was the
    lambda's `End` (the line's start on the stack is 0x47013FFC, three bytes before). The file being compiled was
    `gr_EFOV.txt` of `Enhanced FOV - ESPless`: its name stands in `JIPScriptRunner::Init`'s frame on the stack and
    its text in the parser's buffers there. The file is of 2025-05-26 (10417 bytes, SHA-256 618D3661...); the mod
    was on in the copy in both starts of 2026-12-13 and is on in 16 of the list's 19 profiles. Leg M's `modlist.txt`
    differs from start 2's in one line, `-[NoDelete] MU Modern Settings` (off); `plugins.txt` is the same. Not
    read: the lambda's text itself and which of the file's lambdas it was, because the dump holds stacks and data
    segments and no heap.
43. **Whether the byte put the buffer at that place is not known by reading.** Script compile reads no controller
    setting. `bDisable360Controller=0` can act on this crash only by changing which memory the game has taken
    before the first frames, as the time, the threads and any other difference between two starts do. The crash is
    rare: the list's 25 crash logs of 2026-12-01 to 2026-12-11 hold no other one with `ParseNextLine` or
    `ParseLambda`, and the copy passed this point in start 2 of 2026-12-13 (start 1 ended at the launcher, before
    it). The trial has the byte at 0 in every start and has not crashed there. One more start of the copy with the
    byte at 0 tells chance from repeat. A start with the byte at 1 would tell nothing that start 2 did not.
44. **RB on the pad was bullet time in needs-on before leg C, through the controller set.** F6 of
    `docs/feature-plan.md` ("R1 on the pad, decided", 2026-11-30) and `pad-tap/README.md`: Dynamic Controller hides
    RB from the game and counts the frames it is down. A release within `Button_Timer` (13) frames taps key 100 for
    one frame (`bRB` 2, `bRBk` 100); a longer hold taps X in every frame (`hRB` 2, `hRBk` 45, B42 Bash's key).
    `gr_MUPadTap.txt` with `frame.txt` passes key 100 on to JAM's `JBTOnKeyEventHandler`. No button opens VATS.
    Leg C switched all of it off (step `c`), so RB was the game's own VATS control there; with `bRB` not 2 the
    bridge does not register (`*_MUPT_On` -4). JAM's own `JBTButton` was tried on 2026-11-30 and failed: it acts
    at the press and leaves VATS on RB.
45. **What each mod of the set holds in the trial with t1** (the files; `split\C\build\winners_before.txt`).
    - `[O] [INI] Controller Support NVSE`: the DLL. Its settings file is won by `[NoDelete] MU Pad Tap`'s copy: the
      left stick's click is Left Shift (42); LB is the shift button, and with LB held D-pad up is Z (44), down K
      (37), left Q (16), right E (18), the left stick's click B (48), the right stick's click X (45), square O
      (24), triangle P (25). `GameModeOnly` 1. Plain square, LB, RB and circle send no key.
    - `[O] [INI] Fallout 4 Controller Scheme`: four settings files and nothing else, and all four lose
      (`Dynamic_Controller_Mod.ini` and `Controller Support.ini` to MU Pad Tap, `EnhancedMovement.ini` to
      `[NoDelete] MU Settings`, `JustMods.ini` to `$X`). It is no part of the fault: on or off, no file of it is
      read.
    - `[NoDelete] MU Pad Tap`: the two settings files above, `MUPadTap.ini`, and two main-loop callbacks in game
      mode. `frame.txt` returns while key 100 is up; `qs_frame.txt` returns while LB or D-pad up is up.
    - In `modlist.txt` MU Pad Tap stands above `$X` (lines 8 and 15 of the trial's; the first line is the
      highest). So a `Dynamic_Controller_Mod.ini` in `$X` wins only while MU Pad Tap is off, as it was in leg C.
46. **What Dynamic Controller does with MU Pad Tap's file** (script dump of leg G2's lists).
    `DCMsBeforeGameStart` registers `DCMuMenuDown` for every frame of game mode; it calls `DisableButton` with the
    mask `DCMuUpdateButtons` builds from the `b` values: LB 256, RB 512 and circle 8192, together 8960, the three
    bits the locked legs' `btn` holds and leg C's lacks. `DCMuMenuUp` enables them when a menu opens. Each button's
    handler (`DCMx<button>`) returns on its first line when its `b` value is 0, so `hLS` 3 and `hRS` 1 are never
    read (`bLS` and `bRS` are 0): of fact 41's nine values seven act, `bLB`, `hLB`, `dLB`, `bRB`, `hRB`, `bB` and
    `Hold_Active`. LB: with a weapon out a release within 13 frames taps the view control (13) and a longer hold
    taps V (47) in every frame; with the weapon holstered the view control is tapped in every frame LB is down.
    Circle: the Pip-Boy control (14) is tapped in every frame it is down. RB: fact 44. `Hold_Active` 1 runs the
    quest `DCMH`, which polls the D-pad in every game-mode frame and acts once a direction is held 5 frames, for
    the one item switched on (`H_Key` 1, key 35; a search of the trial's scripts finds no key call that reads 35).
    At the lock neither LB, RB, circle nor the D-pad is down. What runs of the set then: the hide of the three
    buttons, `DCMH`'s poll, the DLL's poll and MU Pad Tap's two callbacks.
47. **For LB and circle the game does the same by itself.** On the game's own layout LB is the view control and
    circle the Pip-Boy control (fact 34's codes); in leg C both were the game's and the user named nothing
    missing but RB. So Dynamic Controller's circle pair changes nothing the player sees. Its LB values matter
    only beside the DLL: LB is the DLL's shift button, and with LB the game's own the view changes at every press
    of LB, whether a second button follows or not.
48. **M.U.X.'s own pad code, read in full** (`ACTxScript`, 82 to 317). Its eight options are `[Preset4]` values 1
    to 8, all 0 in the winning `MUX.ini`. With them at 0 the game-mode block calls no `DisableButton`,
    `TapButton`, `HoldKey` or `TapControl`: every such line stands behind one of the eight or behind a counter
    only its D-pad menu sets. Value 5 is a bullet time of its own, on LB: LB held 0.25 s calls
    `JBTOnKeyEventHandler`, a shorter press passes LB on. No line of the two M.U.X. plugins reads a key the set
    sends (42, 44, 37, 16, 18, 48, 45, 24, 25, 47, 100) but `OXFilter` 85, Left Shift for capitals in OX
    Toolkit's text box. No path from a hidden button, a sent key or the DLL to the draw was found.
49. **With RB up the hide changes nothing the game reads from the pad.** JIP LN's source (`main` branch, read
    2026-12-14: `functions_ln/ln_fn_gamepad.h`, `internal/xinput.cpp`; the installed build was not read).
    `DisableButton` clears the button's bit in one mask. The hook on the game's pad read gives the game the
    buttons that are down or held by a script, cut by that mask, plus the buttons a script tapped.
    `IsButtonPressed` reads the pad before the mask; `IsButtonDisabled` answers from the mask. Bit 1024 (Guide)
    is off in the mask from the start: that is the 1024 in every `btn` of the traces. So while RB is up the game
    gets the same pad state with RB hidden and with RB not hidden. At the lock RB is up (fact 46), and in leg P3
    RB was not pressed before the lock at all, so `DCMxRB`, which runs on RB down alone, had not run. The hide
    can then reach the draw only through something that reads the mask or follows it.
50. **`ctl` is xNVSE's flag for each control, and three of its bits follow the hide.** xNVSE's source (`master`,
    `Commands_Input.cpp`): `IsControlDisabled` reads one flag byte for each control, which `DisableControl` and
    `EnableControl` write; the two act on the key and the mouse button bound to the control, not on the pad. The
    nine controls flagged in the traces (5, 7, 8, 12, 13, 14, 15, 16, 27) are the nine the game's pad layout puts
    on a button (facts 34 and 47). Flags 13, 14 and 16 are down exactly where LB, circle and RB are hidden: all
    three in the locked leg G2 (`ctl` 134255008 with `btn` 9996), 16 alone in legs P1 and P3 (134279584 with
    1548), none in leg C (134345120 with 1036) and on every load frame. In legs P1 and P3 the flag and the hide
    change in the same trace line, 0.3 s after the load. Who writes the flags is not known. In the script dump of
    leg G2's lists no line with `DisableControl`, `EnableControl` or the short names `dc` and `ec` sets these
    nine. Outside Dynamic Controller the mask, Dynamic Controller's values or its file are named by `QuickSelectS`
    (both Quick Select plugins), `MAPMOCallbackConfigSCRIPT` and `gr_MUPadTap.txt`; the first two were found by
    search and not read. Whether xNVSE 6.3.10 differs from `master` here is not read. This writer is the one
    thing on record that changes with the hide while RB is up.
51. **Scripts use short command names, and the earlier searches did not.** `dc`, `ec` and `tc` stand for
    `DisableControl`, `EnableControl` and `TapControl`. In the dump of leg G2's lists, lines that begin with `dc`
    or `ec` are in B42 Bash (25), Quick Select and Quick Select Throwables (12 each), the knockdown callback of
    Unofficial Patch NVSE Plus (6), Realtime Weapon Modding System (2) and five script runner texts (B42 Recoil's
    pattern editor 8, B42 FireMode 4, B42 Inject 1, B42 Interact 1, a trench gun fix 1). The searches behind
    facts 21, 27, 29 and 34 used the long names. B42 Bash, read in full (`B42BashS`): while key 45 is down with a
    weapon out it starts a bash and disables controls 13, 18, 4, 6 and 7 (7 is ready weapon), LB and both
    triggers until its idle ends, or 0.4 s after the idle is found not playing. Its line 266 stops it while no
    weapon is out, so it does not start at the lock, where no draw has ended. RB's hold taps key 45 (fact 44).
    The other files were not read.
52. **JAM takes VATS off the keyboard by unbinding it and has nothing of the kind for the pad.** `JBTScript` 123
    to 127 (Bullet Time Improved's text): when `JBTKey` is the key of control 16 it keeps that key and calls
    `SetControl 16 -1`, and it binds the key again when `JBTKey` changes. `JBTKey` is 47 (V) in the winning
    `JustMods.ini`, so in needs-on the VATS control has no key. For the pad there is `JBTButton` alone:
    `JBTMainLoopEventHandler` 87 to 92 reads it with `IsButtonPressed` in every frame and acts at the press. The
    pad's VATS button stays bound, which is what the try of 2026-11-30 saw (fact 44). xNVSE's `master` has a
    gamepad type in `GetControl` and `SetControl`: it reads and writes the game's own pad bind table and refuses
    the D-pad, Start, Back and Guide as a button. Whether 6.3.10 has the type, what its number is and whether -1
    unbinds a pad control there is not read. (Answered by fact 53.)
53. **xNVSE 6.3.10 cannot read or write a pad bind.** Its source at the tag `6.3.10` (commit 9c44421; read
    2026-12-14 through a web agent, `Commands_Input.h` and `.cpp`): `GetControl` is declared with `kParams_OneInt`
    and `SetControl` with `kParams_TwoInts`; both commands always pass `kControlType_Keyboard`. The inner helper
    `SetControl` writes `mouseBinds` or `keyBinds` and nothing else; the inner `GetControl` has a joystick case
    that no command reaches. So under 6.3.10 a script cannot read, unbind or rebind the pad's control 16, and
    `GetControl 16 3` does not compile. The device argument (keyboard 0, mouse 1, joystick 2, gamepad 3) comes
    first in tag 6.4.6 (5 April 2026); 6.3.11 and 6.4.0 to 6.4.5 have one argument. Even there no value unbinds a
    pad control: the gamepad path converts the value with `DX2BS`, whose `default` stores 30 for 0xFF, -1 or 0,
    and refuses the D-pad, Start, Back and Guide without a word; whether 30 is the game's "unbound" for the pad is
    not shown. RB is the game's pad index 14 (`DX2BS`: `XINPUT_GAMEPAD_RIGHT_SHOULDER` gives 14, LB 15, A to Y 10
    to 13). JIP LN's DLL has no pad bind command either (its name table has no `SetControl`, `GetControl` or
    another bind command). Consequence: D24's row "d not run" holds; MU Pad Tap's own RB of Part 1i, which needs
    the unbind, cannot be built on the installed xNVSE.
54. **`ctl` is JIP LN's answer from the pad mask, upside down; nothing else writes it.** xNVSE 6.3.10's flags
    (`static Bitfield8 s_disabledControls`) are written only by `DisableControl` and `EnableControl` and cleared by
    `Commands_Input_Init` (its caller was not found in the files read; no load or new-game hook clears them). But
    JIP LN replaces the three commands (`internal/patches_cmd.h`, `InitCmdPatches`: opcodes 0x1462
    `DisableControl`, 0x1463 `EnableControl`, 0x1464 `TapControl`, 0x146A `IsControlDisabled`, 0x146B
    `IsControlPressed`; `main` branch, the installed build was not read). With a pad connected
    (`s_controllerReady`) JIP's `DisableControl` and `EnableControl` change only the pad mask that `DisableButton`
    writes (`SetXIControlDisabled`), not the key or the mouse button, and its `IsControlDisabled` answers from
    that mask (`GetXIControlDisabled`, `s_XIStateMods.buttonSkip`, for the triggers `triggerMods`, for the left
    stick's four directions `stickSkip`). As written, `GetXIControlDisabled` returns 1 when the button's bit is set,
    which is the state of a button that is not hidden, the opposite of `IsButtonDisabled`. The traces agree: in
    leg C (no hide) `ctl` 134345120 has exactly bits 5, 7, 8, 12, 13, 14, 15, 16 and 27, the nine controls on a
    pad button; in legs P1 and P3 bit 16 is 0 (RB hidden); in leg G2 bits 13, 14 and 16 are 0 (LB, circle and
    RB hidden). So `ctl` is the hide read back, not a second thing that follows it: fact 50's writer does not
    exist. Facts 29 and 34 read the same answer: their six "controls disabled for keys" are six pad controls whose
    buttons were not hidden. Two more consequences, by reading: with a pad connected every `DisableControl` in the
    trial hides a pad button (and `EnableControl` shows it again, also one a `DisableButton` hid), and every
    script that asks `IsControlDisabled` of a pad control gets the opposite answer (Enhanced Movement's
    `EnhancedMovementControlDown` 30 for control 4, Titans of the New West's `TNWAudioEffectsSprintJump` 21; neither
    touches a draw). Not tested in the game beyond the traces.
55. **Fact 51's search again, with the short names.** The short names, read from the strings beside each name in
    the installed DLLs: xNVSE `dc`, `ec`, `tc`, `dk`, `ek`, `tk`, `hk`, `rk`, `DPCAlt`, `DPCEx`, `EPCAlt`, `EPCEx`;
    `IsControlDisabled`, `GetControl` and `SetControl` have none. JIP LN keeps its names in a table without help
    texts, so its short names were not read; scripts call `ReloadModels` with the arguments of
    `ReloadEquippedModels`. The dump of leg G2's lists (184 script runner texts and the scripts of 130 plugins),
    long and short names: 331 lines. What changes the four facts: fact 29 and fact 34 by fact 54. Facts 21 and 27
    keep their text; with fact 54, the `DisableControl` 0 to 3 of JAM's sprint, True Movement (`0TrueMovement` 821
    to 863) and the reload fix of Unofficial Patch NVSE Plus stop the left stick, not the keys, while a pad is
    connected. `SetWeaponOut` is still JAM's sprint alone. Lines that write one of the nine pad controls: B42 Bash
    (`dc`/`ec` 13 and 7, around its bash), Quick Select and Quick Select Throwables (`DC`/`EC` 5 and 13, while
    their menu is up), JAM's weapon wheel (`JWHMainLoopEventHandler` 313: `EnableControl 5`), Unofficial Patch
    NVSE Plus's knockdown fix (7, while knocked down), Enhanced Movement (8 and 12, sneak, prone and sprint), B42
    Recoil's pattern editor (12, 13, 14, in its editor), and OX Toolkit: `OXActivator` 51 to 55 and 76 to 80
    disable all 28 controls while its menu is open and enable all 28 when it closes, and `OXMenuOpen` 28 and 29
    enable 13 and 15. Each is the mod's own short action; none runs at rest. By fact 54 an `EnableControl` of 13,
    14 or 16 shows a hidden LB, circle or RB until the next frame's hide. `QuickSelectS` names the pad mask only
    for the D-pad (`DisableButton 12`, `EnableButton 12` or 13) and `MAPMOCallbackConfigSCRIPT` only for circle
    in a menu (101: `EnableButton 8192`); neither names Dynamic Controller's values.
56. **The pad's binds stand in the profile's `falloutprefs.ini`.** `[Controls]` of the trial's file (read
    2026-12-14): each control is one hex word `00KKMMPP`, key, mouse button and pad button. The pad bytes are the
    game's indices of fact 53: `Ready Item=0013FF0C` (R, no mouse, 12 = square), `Toggle POV=0021020F` (F, mouse 2,
    15 = LB), `Menu Mode=000FFF0B` (Tab, 11 = circle), `Vats=0000FF0E` (no key, 14 = RB). A control with no pad
    button has `FF` there (`Run=002AFFFF`, `Hotkey1=0002FFFF`). The key byte of `Vats` is 00, not V, which fits
    JAM's unbind of fact 52 written back by the game. So the pad's VATS bind could be taken off without a script,
    by `Vats=0000FFFF` in the profile's file before a start (Claude: by the file's own pattern; whether the game
    reads `FF` as "no button", and when it writes the file back, was not tested). The plan's "Not to be touched"
    names `falloutprefs.ini`; using this is the heavy lane's choice.
57. **Leg H's two starts were one state by every record** (`$R\split\H\` and `$R\split\H2\` set side by side,
    2026-12-14 evening). The four list files are equal byte for byte. `nvse.log` is equal line for line up to the
    load, its start stamp aside. `jip_ln_nvse.log`, `FalloutNV_d3d9.log`, `ImprovedConsole.log` and
    `ShowOffNVSE.log` are equal. JohnnyGuitar's log differs only in the order of the system modules, which differs
    in every leg and follows no result. `NVCombat.log` is equal up to the load but for its times. The console text
    up to the load line holds the same lines. The save's hash and `$X`'s build are the same. DS4Windows ran without
    a break from 14:22:16 (USB; `D:\Programs\ds4\win-x64\Logs\ds4windows_log.txt` has no disconnect line after
    that), so legs P1, P3 and both starts of leg H had one and the same virtual pad; before 14:21 the DS4 was on
    Bluetooth, and both kinds of link have a locked and a clean session. The first difference on record is the
    first press of square: in the first start `act` is 0 in the next trace line (0.02 s later) and `out` is 1 after
    0.30 s; in the second `act` stays -1. The one thing known to differ before it is the time of that press
    (fact 59).
58. **Every session with t1 and a pad the game reads, counted.** A session is one run of the game from its start to
    its quit. Locked: A3, K2 (two sessions, four loads), G1, G2, P1, P3 and H2, eight sessions. Not locked: K (with
    faults of its own, fact 30), C (three loads) and H1 (two loads), three sessions. Start A2's two sessions have no
    trace (the user's word: a lock; in which of the two is not on record). In every session all loads agree: the four of K2 locked, the three of C and the
    two of H1 clean. So what decides is fixed once in a session and not at each load. By state: with the controller
    set on, whole or RB's part of it, seven of eight sessions locked; with it off (leg C's state) one of three.
    These counts do not show that the set has a part (Fisher's exact test, one-sided: p = 0.15). Without t1 and
    with the pad: start R, one session, clean, and the user's word for the weeks before 2026-12-13. With t1 and no
    pad the game reads: start A and the Modern copy's sessions.
59. **The first draw against the session's first seconds.** Two scripts run once in a session and print when they
    end, at fixed game times after the session's first load: CBD Redux at 5.7 s ("Caliber based damage processed
    323 weapons") and this project's `ln_MU_AMBalance.txt` at 8.8 s (`CallAfterSeconds 9`; "MU AM balance: 40 guns
    cut, 6 shop entries removed"). An open menu stops both clocks. The first press that asks for a draw, in seconds
    after the first load line (game time in brackets where a menu was open):

    | session | controller set | first press | against the two lines | result |
    |---|---|---|---|---|
    | P3 | RB's part | 4.37 | before both | locked |
    | K2, second session | on | 5.29 | before both | locked |
    | C | off | 30.07 (about 6.0) | 0.30 s after the first, 2.8 s before the second | clean |
    | K2, first session | on | 7.20 | between | locked |
    | H1 | off | 7.84 | between; `out` 1 at 8.14, 0.66 s before the second | clean |
    | P1 | RB's part | 9.40 | 0.6 s after the second | locked |
    | H2 | off | 10.45 | 1.65 s after the second | locked |
    | G2 | on | 53.68 (about 11.4) | 2.6 s after the second | locked |
    | G1 | on | 22.46 | after both | locked |

    Start A3's first square came 2.1 s into play and locked (fact 25); legs K and R have no trace lines. With the
    set off, the two clean sessions drew before the 8.8 s line and the locked one after it. With the set on every
    session locked wherever the press fell. Later loads of a clean session draw at once (C: 0.95 s after load 2;
    H1: 1.57 s), though the pistol is holstered at each load. Three sessions with the set off do not make a rule.
    The time on the main menu (83 to 862 s) and the length of the load (9.3 to 18.8 s) follow no result.
60. **What runs at the 8.8 s line.** `fixes/another-millenia-balance`: the runner compiles `MU\AMBalance.txt` at
    run time (`CompileScript`) 9 s after the session's first load, once in a session. The function (438 lines,
    generated) holds 22 `SetDamage` and 18 `SetWeaponFireRate` calls on Another Millenia guns named by form, list
    edits and one print; no line names the player, an equip or the 9mm Pistol (searched). It has run in needs-on
    since 2026-12-09. So its line is a time mark in fact 59; that it acts on a draw is not shown. Not read: CBD
    Redux's script, and which other scripts of the trial start on a timer in a session's first 12 s (Part 1j item
    1).
61. **The engine's side of a draw can be read from outside the game.** `plugin/src/engine.h` holds the addresses
    NVCombat reads: the player pointer (0x011DEA3C), the process (+0x68), and in the process the wish for the
    weapon out (byte 0x134), the weapon out (byte 0x135), the anim action (0x2EC) and the AnimData pointer (0x1C0).
    `tools/fnv_mem.py` and `tools/fnv_proc264.py` read the running game's memory from another process. NVCombat's
    own frame log (`[Debug] bLog`, `NVCombat_frames.csv`, with `want_weapon_out` and the movement word) was off in
    every start. `$X` cannot switch it on: `[NoDelete] MU NVCombat` stands above `$X` in the trial's `modlist.txt`
    (lines 13 and 15) and its `NVCombat.ini` is not to be touched. `NVCombat.log` of H2 has "pad: the stick made
    the movement word" at the first push of the stick after the lock began, while the position stayed: the word is
    made and the player does not move.
62. **A start needs no hand.** `tools/fnv_drive.py start` launches the game through MO2 (`ModOrganizer.exe -p
    <profile> "moshortcut://:<entry>"`). ViGEmBus 1.21.442 is installed and running (DS4Windows uses it); the
    Python package `vgamepad` is not installed (Python 3.14.7). With a pad connected the game's menus take the pad
    and not the mouse (decision 11 of `docs/final-pass.md`), so a script that owns the only pad can pass the main
    menu as the user does. `ModOrganizer.ini` has `selected_profile` on needs-on (2026-12-14 evening). Not tested:
    that CONTINUE and the "content no longer present" box answer to such a pad; whether MO2 writes
    `selected_profile` when it is started with `-p`.
    Answered 2026-12-14 evening (Part 1j, the series): two presses of the pad's A pass both in every start; MO2
    writes `selected_profile` = the trial.
63. **What starts on a timer in a session's first 12 s** (Part 1j item 1, `$R\auto\timers.txt`, from a dump of leg
    G2's lists). Beside the two lines of fact 59, by themselves after a load: Dynamic Controller's
    `DCMuStartGame` (`DCMuUpdateButtons` after 0.01 s at every load: the pad button mask its per-frame callback
    disables), B42 Core, B42 Fire Mode, Hip Control and IS Control (a CallWhile of 2 to 15 frames that can call
    `ReloadModels` on the weapon), fNearDistance, `gl_fixamtrenchgun` (`ec 4`, only with three AM guns), two M.U.X.
    quest timers (HUD messages at 1 s and 4 s) and HUD-only ones. Armed by an equip or a menu: Hip Control, IS
    Control, fNearDistance, B42 Fire Mode, `gr_autoequipweap`, OX Toolkit's and M.U.X.'s menu handlers.
64. **What a start by script does to MO2's files** (the series, 2026-12-14 evening; `tools/pad_robot.py` handles
    each). MO2 started with `moshortcut` waits for the game, so Root Builder's autobuild `clear` runs at the game's
    exit: the game folder's own files (ConsoleOut.txt, Crash Logs, the logs) go into `overwrite\Root`. MO2 does not
    close on WM_CLOSE and is ended by force; the trial's `loadorder.txt` is then missing (MO2 writes it at its
    close). A start by hand closes MO2 itself and showed neither.
65. **The series' counts, read again** (`$R\auto\starts.csv` and each start's `poll.csv`, 2026-12-14 night). 10
    starts locked and 17 were clean (S-c 4 and 5, S-full 5 and 4, S-0 1 and 8); the "13 locked starts" of the
    `MODLOG.md` entry is a slip, its table is right. In all 10 the wish byte is 1 within 0.02 s of the press, the
    weapon-out byte stays 0 and the anim action is -1 from the load line to the end. In all 17 the action goes to
    0 and the weapon-out byte to 1 at 0.28 to 0.30 s after the press. S-full against S-c, 5 of 9 against 4 of 9
    locked: no difference (Fisher's exact test, two-sided: p = 1.0). With t1 (S-c and S-full) 9 of 18 locked,
    without it 1 of 9: p = 0.057 one-sided, so the counts alone do not show t1's part at the 5 % line. By press
    time over the three states 2, 6 and 3 of 9 locked (chi-square, 2 degrees of freedom: p = 0.11), and the split
    of fact 66 is in memory at 2.5 s, before any press.
66. **The lower pointer is one of six, and all six are parts of the player made when its 3D is built.** JIP LN's
    headers (`nvse/GameProcess.h`, `nvse/GameObjects.h`, `main`, read 2026-12-14 night) name them: process + 0x220
    `BSShaderLightingProperty*`, + 0x248 and + 0x24C `BSFaceGenNiNode*`, + 0x250 `NiTriShape*`, player + 0xD3C
    `NiObject*`, and in the AnimData (process + 0x1C0, 0x13C bytes) + 0xE0 `animSequence[0]`, the idle sequence.
    Each lies in a region of blocks of one size (steps of 0xD0 at + 0x250, of 0xF0 at + 0x248, inside 4 KB pages),
    so its address counts the objects of that size the session had made before. In the 18 starts with t1 every
    locked start lies below every clean one in all six:

    | field | highest locked | lowest clean |
    |---|---|---|
    | process + 0x220 | 2F1C4990 | 2F1C5440 |
    | process + 0x248 | 2D0C8E10 | 2D0C90F0 |
    | process + 0x24C | 2D0C8F00 | 2D0C9000 |
    | process + 0x250 | 2C23FDD0 | 2C240340 |
    | player + 0xD3C | 2D04EF00 | 2D04F000 (S-c 05 aside, where it is zero) |
    | AnimData + 0xE0 | 2718FE88 | 27191438 |

    The bounding box (process + 0x224) does not split them (two locked starts above the lowest clean one). At
    + 0x24C, player + 0xD3C and + 0x250 the lowest clean start is the first block, or one of the first, of a 4 KB
    page (2D0C9000, 2D04F000, 2C240340) and the highest locked start lies at the end of the page before. Whether
    the page line means something (a part of the allocator that another thread owns) or is chance in 18 starts is
    not known; the two starts that meet at that line in one region (S-c 08 and S-c 06) lie three pages apart at
    + 0x250, so the regions are no exact counters. No one address decides: S-0's clean starts lie below
    0x2C240000. In S-0 the eight clean
    starts are equal or nearly so (+ 0x220 is 2F1D5770 in all eight, + 0x250 is 2C215D00 in seven) and the locked
    one lies far below in all six (+ 0x220 by 0x25CD0, + 0x250 by 0x281A0, about 790 blocks). So in a locked start
    the player's 3D was built earlier in the session's order of work: fewer objects existed before it. S-c 05
    alone has the byte at player + 0x64A (`is3rdPerson`) set and player + 0xD3C zero; it was clean; not read
    further.
67. **The error log shows that order.** Each start's `falloutnv_error.log` holds the first 36864 bytes the game
    wrote (nine buffers of 4096; the game is ended by its process ID and the rest is lost; S-0 09 has thirteen).
    Lines 235 to 347 are the same in all 27: notes on animation files of `Characters\_1stPerson\`. What follows:

    | starts | from line 348 | locked |
    |---|---|---|
    | S-0 01 to 07 and 09 | notes on animation files of `Characters\_Male\` (`2hlreloadm.kf`; in 09 `sneak2hareloadm.kf`, `2hlreloadm.kf`, `2hareloadm.kf`, and only at line 368 the player's body) | 0 of 8 |
    | S-0 08 | the player's body: `textures\characters\bodymods\falloutnv.esm\00000007modbodymale.dds`, `facemods\falloutnv.esm\00000007_0.dds`, the eyelashes | 1 of 1 |
    | all 18 of S-c and S-full | the same three body lines, no `_Male` line before them | 9 of 18 |

    So the third-person animation files were read before the player's body was built in 8 starts, all clean; the
    body came first in 19 starts, and all 10 locked starts are among them. With t1 the body came first every time.
    Among those 18 the pointers of fact 66 still split locked from clean, so the same order decides on a finer
    scale than the log's lines show (Claude: how far the reading of the `_Male` files had come when the body was
    built). What in t1 moves the build forward was not read.
68. **The animation data in the snapshots, and two commands at hand.** By JIP's header the AnimData holds
    `animGroupIDs[8]` at + 0x4C, `sequenceState1[8]` at + 0x5C, the map of its sequences `sequenceBaseMap` at
    + 0xDC, `animSequence[8]` at + 0xE0 and the list `loadingAnims` at + 0x104; the first-person AnimData is at
    player + 0x690. In all 27 starts, at every snapshot time, `loadingAnims` is empty and the map pointer is set.
    In the clean starts the press brings groups 0x411, 0x412 and 0x413 into slots 4 to 6 and sequences into
    `animSequence[4]` and `[5]`; in the locked starts no slot changes. The maps' contents are not in the
    snapshots (0x200 bytes at the AnimData), so which group a locked start lacks is not known. The installed JIP
    LN holds the command name `RefreshAnimData` (a string of its DLL); kNVSE 37 registers `kNVSEReset`
    (`nvse.log`). What either does was not read.
69. **The refresh's candidates, read** (Part 1k item 1, 2026-12-14 night, the middle lane). Sources: JIP LN's
    `main` at 5a30ac4 ("Update 57.30", the installed 57.30); kNVSE at 5630d5b (the commit that set version 37,
    2024-11-12; the installed `kNVSE.dll` is of 2024-11-13); xNVSE's `CommandTable.cpp` at tag 6.3.10; the image
    copy of FalloutNV.exe (`tools/fnv_mem.py func 0x499240`).
    - a. `RefreshAnimData` (opcode 0x290C) needs a calling reference that is an actor: `PlayerRef.RefreshAnimData`.
      It acts only with a process at the high level (process + 0x28 = 0) and an AnimData at process + 0x1C0; no
      weapon or menu condition. It calls the engine's 0x499240 (`AnimData::Refresh(0)` in JIP's header) on the
      third-person AnimData and, for the player (refID 0x14), on the first-person one at player + 0x690; when the
      weapon is out (process + 0x135) and `animSequence[4]` is set, it first blends that sequence (0x4994F0).
      From the image: 0x499240 works on the controller manager (AnimData + 0xD8) and the scene root (+ 0x08): it
      takes the controller's sequences off, binds them again and starts the eight of `animSequence[]` again. It
      does not touch the sequence map (+ 0xDC) and reads no file. So it can mend a fault in the controller's
      binding, not a group missing from the map. JIP's `ReloadEquippedModels` ends with the same call.
      `NiTPtrMap` (`internal/Ni_types.h`): + 0x00 vtable, + 0x04 bucket count, + 0x08 the bucket array (one entry
      pointer per bucket), + 0x0C item count; an entry is next (+ 0x0), key (+ 0x4, 32 bits), value (+ 0x8).
    - b. `kNVSEReset` empties kNVSE's own maps (the override paths by group and by mod, first and third person,
      the script, sound and line keys, the cache of loaded sequences `g_cachedAnimMap`, the timed groups) and
      reads the override folders again. It touches no actor's AnimData and not the engine's map; it is a debug
      command. kNVSE keeps for a session only sequences it did load: `LoadCustomAnimation` keeps one after the
      engine's load (0x490500) and the map lookup succeed; a failure is written to its log ("Failed to load ...")
      and not kept; its other caches last one frame. kNVSE itself changes the map: before it loads an override it
      takes the group's key out (`NiTPointerMap_RemoveKey`) and loads its own file in its place. Not a candidate.
    - c. Not read: a and b answer what K1 needs; item 1c stays for K1's third row (D26).
    - The candidates, in this order. 1: `PlayerRef.RefreshAnimData` (the controller bound again, the map as it
      is). 2: `UpdatePlayer3D` (JIP LN, opcode 0x28C7, no reference): `TESObjectREFR::Update3D` on the player
      sets its queued bit (+ 0x5F bit 0) and hands the player to the model loader (0x444850), so its 3D is built
      again (Claude: and with it the AnimData and its map; not read in the exe). The order is D26's (Claude: the
      first is the lighter call 12 s into a session; if K1's maps show groups the locked starts lack, the second
      is the one that can bring them).
    - For item 3's `--reload`: xNVSE 6.3.10 makes the console's `LoadGame` a script command, `con_LoadGame`
      (`ImportConsoleCommand`); it holds no `con_Load`.
70. **K1's and K1b's maps, read again** (the heavy lane, 2026-12-14 late night; each start's `maps.csv` at 2.5 s
    and `falloutnv_error.log`; the group numbers from xNVSE's `nvse/nvse/NiNodes.h`).
    - The 18 third-person key sets are nested. Put in the order of their size (102, 161, 275, 317, 327, 327, 448,
      536, 585, 639, 646, 778, 792, 873, 946, 969, 970, 1081), each is a subset of every larger one: 0 of 153
      pairs break it. So every map is the first part of one fixed order, cut at another place in each start. The
      order runs in blocks of groups that belong together (the jam groups of one weapon type come in one block),
      and it is neither the alphabet of the file names nor the group numbers.
    - The largest map (K1b 07, 1081 keys) is the union of all 18. K1b 07 is also the only one of the 18 whose error
      log has the order of needs-on's clean starts: the notes on `Characters\_Male\2hlreloadm.kf`,
      `sneak2hareloadm.kf` and `2hareloadm.kf` stand at lines 361 to 380 and the body's three lines at 381 to 383,
      line for line as in S-0 09. In the other 17 the body's lines stand at 361. So 1081 keys is the whole set as
      far as this record shows (Claude: S-0's maps were not read), and of 18 starts with t1 one had a whole map.
    - The names. Low byte: 0x11 Aim, 0x12 AimUp, 0x13 AimDown, 0x17 Holster, 0x18 Equip, 0x19 Unequip, 0xB1 to
      0xC7 the reloads, 0xC8 to 0xDE the jams. High byte: 4 the one-hand pistol, 5 the two-hand rifle, 6 the
      two-hand automatic, 7 the two-hand handle type, 8 the two-hand launcher (Claude: the weapon's animation type
      plus 1, and 0x10 more for sneaking, by the keys' pattern; not read). So 0x0411 and 0x0412, which fact 68 and
      the `MODLOG.md` entry call the equip groups, are the pistol's Aim and AimUp. The pistol's Equip is 0x0418.
    - What a locked start lacks. 0x0418, 0x0411 and 0x0412 come at one place of the order, between the 646th and
      the 778th key: the seven maps that hold them are the seven clean starts. Which of the three stops the draw
      is not shown. The pistol's Unequip (0x0419) comes only from 946 keys on: K1b 05, K1 03 and K1b 08 lacked it
      and the held square still holstered within 3 s. A missing Unequip does not lock.
    - "Clean" is not whole. The rifle's Equip, Unequip and Holster (0x0518, 0x0519, 0x0517), the automatic's Aim,
      AimUp and AimDown, the handle type's Equip, Unequip and three aim groups, and the launcher's Equip, Aim and
      Holster stand only in the whole map. The six starts that were clean with the 9mm Pistol and not whole lack those.
      No start drew such a weapon, so what a rifle does there is not on record (Claude: the pistol's lock, by the
      pistol's case).
    - The first-person map holds the same 449 keys in all 18.
    - The trial's `fallout.ini` holds, under `[BackgroundLoad]`: `iAnimationClonePerLoop=5` (and the misspelt
      `iAnimaitonClonePerLoop=5`), `fBackgroundLoadClonedPerLoop=5.0000`, `bCloneModelsInBackground=0`,
      `bUseBackgroundFileLoader=0`, `bBackgroundCellLoads=1`. The NVSE plugins of the list that change the engine's
      loading by their names: `EngineOptimizations.dll` (lStewieAl's), `NVTF.dll`, `nvse_stewie_tweaks.dll`,
      `zlibUpdate.dll`, `mlf.dll`. Their settings were not read.
71. **Where the list of animation files lives** (the heavy lane with a subagent, 2026-12-14 late night; the image
    copy read with `tools/fnv_mem.py`, no game). "Read" is what the code shows; "Claude" is concluded from it.
    - Read. `0x48FFD0` fills an AnimData's map. It takes a list of KF paths and, for each, calls `0x4471C0` (load
      the KF, at once if the model loader does not hold it yet) and `0x490500` (add it), until the list is empty.
      Nothing leaves that loop early. Its callers: `0x5659F0` for a creature (at 0x5660BB) and for an NPC or the
      player (0x56629E), `0x94E1D0` for the first person (0x94E8C7), `0x887D00` and `0x950C20`.
    - Read. The list comes from `0x566970`, which asks the model loader's `0x447330`. For the player the type
      argument is 0xC (`0x8A1760`): all 12 slots. Another actor gets slot 0 and the slot of its weapon type.
    - Read. `0x447330` answers from a store that lasts for the whole run of the game: the global at `0x11CB6A0`,
      written once (0x45D898) and cleared at the game's end (0x45DA75). It is a map keyed by the skeleton's path
      with the file name replaced by `IdleAnims` (`Characters\_Male\IdleAnims`). An entry (0x68 bytes) holds 12
      lists of paths at + 0x38, one for each animation type; `0x5FF950` puts each path into its slot by its file
      name; `0x600700(store, path, slot)` returns a slot's list. An entry is made once (corrected after
      L1, fact 73): the first-person folder's entry and the Locomotion entries of both skeletons by `0x95EE80`,
      called once from `0x86A850`; the entry of a folder that has idle records, the player's own folder among
      them, while the data loads, by `0x5FEDB0`; any other folder's at the first actor that needs it. Every later build copies the
      slots. So the rebuild in K1b read the same lists, all loads of a session agree (fact 58), and a new game
      process makes the lists again.
    - Read. The lists are made in `0xAFE420`: the loose files by `0xB01930` (`FindFirstFileA`, then
      `FindNextFileA` until its first failure, the error not asked for), the archives by `0xAF6BA0` (each archive
      under its own critical section; the function that adds a match, `0xAF7060`, not read). A second walk takes
      `<folder>\Locomotion\*.KF`. The store has no lock, only a busy byte at `0x11CB71C`. An entry enters the map
      after its slots are filled.
    - Read. The engine holds a call that makes the lists of every entry again in place: `0x6003C0(store)`. Its one
      caller is `0x7D69F0`, reached from `0x7D5830` when a menu object's flag 0x400 is set, after `0xAF59F0`. In
      the image the 10 bytes after that call (0x7D6AA3) are no-operation bytes: a plugin's patch; whose, not read.
    - Counted (the heavy lane). `Fallout - Meshes.bsa` holds 991 files in `meshes\characters\_male`, 70 in its
      `locomotion` and 29 in `locomotion\hurt`; `Update.bsa` holds 14. The trial's enabled mods hold 198 loose KF
      names in that folder (130 from `Anniversary Anim Packmod`) and 33 in `locomotion`. The smallest map (102
      keys) is mostly the movement groups 0x03 to 0x0A and the turns of every weapon type.
    - Claude. The list was short when the entry was made, and nothing later shortens or fills it. Where the
      making stops is not shown. The loose walk alone cannot be the place: the archive's 991 files would all be
      in the list, and the smallest map would not hold 102 keys. The movement groups in every map fit a whole
      walk of `Locomotion` after a walk of the folder itself that stopped. (Corrected after L1, fact 73: no walk
      stopped. The folder's walk was whole, and the list lost its older part before the slots were filled.)
    - Claude. Facts 66 and 67 are consequences of the short list and show no race at the load. A short list makes
      fewer sequences before the body is built: the lower addresses. The three notes that stand before the body's
      lines in S-0's clean starts are notes of three files (the reloads M of the launcher, the automatic and the
      sneaking automatic: 0x08BD, 0x06BD, 0x16BD) whose groups stand only in the last 111 keys of the order: a
      start has those notes when its list reached that part. By those notes the lists of S-0's eight clean starts
      reached the last part and the lists of all 18 starts of S-c and S-full did not. With K1 and K1b: with t1
      one list of 36 reached it, without t1 eight of nine (Fisher's exact test, one-sided: p < 0.000001).
    - Not read: which thread runs `0x86A850` and whether it ends before the main menu; `0xAF7060`; the other
      users of `0x11CB6A0`; whether a plugin patches one of these functions (the instructions read show none);
      what sets the flag of `0x7D5830`.
72. **The call, the moment, the walks and the sources, read** (Part 1l item 1, 2026-12-14 late night, the middle
    lane; items a and b by itself, c to e by a subagent on a lighter model, its notes in the session's scratch file;
    the image copy of 2026-11-25, profile `lab`, read with `tools/fnv_mem.py`, no game).
    - a. `0x86A850` is WinMain: it holds `FalloutNVGameMutex`, `Main.cpp`, "Initializing Renderer...", and the
      jump into `nvse_1_4.dll` at 0x86B386 (xNVSE's main loop hook). It calls `0x95EE80` once, at 0x86B1CA, with
      the player (`[0x11DEA3C]`), before "Initializing Actor Locations...", "Loading initial area..." and "Begin
      Idle loop...". So the entries it makes are made on the main thread before the main loop, and `0x600170` makes an
      entry's lists synchronously (busy byte set, `0x447330(key, 1, 0, 0)`, `0x5FF950`, busy byte cleared, the
      entry put into the map). `0x95EE80` makes these keys in this order: the first-person folder (from
      `sFirstPersonSkeleton`, `Characters\_1stPerson\Skeleton.NIF`), its `Locomotion`, `Locomotion\Hurt`,
      `Locomotion\Male`, `Locomotion\Female`, `Locomotion\Toddler`, then for the player's own skeleton five keys
      only: `Locomotion`, `Locomotion\Hurt`, `Locomotion\Male`, `Locomotion\Female`, `Locomotion\Child` (corrected
      after L1, fact 73: it makes no entry for the player's own folder; that entry exists before it runs).
      Every xNVSE message to a plugin after WinMain's init comes later (Claude: `DeferredInit` and every
      `MainGameLoop` from the main loop hook, by xNVSE's source as remembered, not read). The plugin's moment: the
      first `MainGameLoop` in which the start menu's visible byte (`[0x11F308F + 1013]`, read by `0x7027B0` for ids
      0x3E9 to 0x43C) is set and the store's busy byte `[0x11CB71C]` is 0; a `PreLoadGame` before it means the
      moment is missed (logged, no call). Second choice: `DeferredInit`.
    - b. `0x6003C0` is `__thiscall` with the store in ECX and no stack argument (`ret`). For every entry of the map
      it empties each of the 12 lists (frees every path string and node), deletes the list, sets the slot to 0,
      then calls the model loader's `0x447330(key, 1, 0, 0)` (ECX `[0x11C3B3C]`), which finds slot 0 empty, walks
      `Data\Meshes\<folder>\*.KF`, `\Locomotion\*.KF` and `\Locomotion\Hurt\*.KF` again and returns a new list,
      and `0x5FF950(entry, list)` puts the paths into the slots. Inside, `0x447330` calls `0x600170(store, key,
      list, 0)`, which finds the entry already there and returns it unchanged, so no entry is made twice. It does
      not set the busy byte. `0x600700` is `__thiscall(store, path, slot)` (`ret 8`): the path copied into 0x80
      bytes, its last part replaced by `IdleAnims`, the entry looked up with a case-free hash (vtable `0x104A040`),
      `entry + 0x38 + slot * 4` returned, 0 without entry. A list is 8 bytes with the first node in place: the item
      (a path) at + 0, the next node at + 4; empty when both are 0 (`0x8256D0`, `0x726070`, `0x63F7B0`). The first
      8 bytes: `0x6003C0` `55 8B EC 83 EC 28 89 4D`, `0x600700` `55 8B EC 81 EC 98 00 00` (the guard's).
    - c. `0xAFE420` walks the loose files first (`0xB01930`, skipped only when `bUseArchives` is 1 and
      `bInvalidateOlderFiles` is 0; the trial has 1 and 1), then the archives (`0xAF6BA0`, in the order of the
      archive list at `0x11F8160`, each archive's records in its own order). A list holds them newest first
      (corrected after L1, fact 73: every add puts the path at the list's head). The loose walk
      ends only at a failed `FindFirstFileA` or the first failed `FindNextFileA`. The archive walk skips an archive by
      a flag mask (no KF archive of the list is skipped), a missing folder, a record of size 0 or of another
      compression bit, and a record whose name is already among the loose files; its critical sections block and
      never skip. No count limit, no buffer limit and no try-lock was found in either walk. The busy byte is read
      only in `0x600170`: set, and with its last argument 0, that call makes no entry; it cannot shorten a list.
      Where a list is cut is not shown by the code.
    - d. The 10 bytes at 0x7D6AA3 (`0F 1F 44 00 00` twice) are no plugin's: no DLL the trial can load holds an
      address from 0x7D69F0 to 0x7D6B00, and the same pattern is compiler padding at 50 places in the image
      (Claude: the release's own padding; the exe on disk is encrypted, so not compared). No function of the chain
      (`0x600170`, `0x447330`, `0xAFE420`, `0xB01930`, `0xAF6BA0`, `0xAF7060`, `0x5FF950`, `0x6003C0`, `0x600700`,
      `0x95EE80`, `0x86A850`) starts with a jump or call into a DLL. Two DLLs of the trial hold addresses of the walk
      as callers (`mov eax, imm32; call eax`), not as patches: `kNVSE.dll` calls `0xAFE420` and `0xAF6BA0`,
      `jip_nvse.dll` calls `0xAFE420`. When and on which thread they call them was not read (Claude: a walk of their
      own during the game's start can meet the engine's on shared state; open, L1's logs and the read of kNVSE's
      call site would show it).
    - e. `$R\auto\kf_sources.csv` (1479 rows; columns folder, file, source_kind, source, archive_index, note with
      `shadowed_by_loose`). `_male`: 198 loose names (130 Anniversary Anim Packmod, 36 3rd Person Animation
      Fixpack, 32 others); `Fallout - Meshes.bsa` 938 KF of 991 records, `Update.bsa` 14, the five DLC archives 197
      (Dead Money 55, Old World Blues 57, Lonesome Road 42, Honest Hearts 31, Gun Runners 12); 102 archive rows
      shadowed by loose files. `locomotion`: 33 loose (all 3rd Person Animation Fixpack), 70 in `Fallout -
      Meshes.bsa`, 31 of them shadowed. `locomotion\hurt`: 29 in `Fallout - Meshes.bsa`. Claude: with every walk
      whole the `_male` list holds 1245 paths, `locomotion` 72, `hurt` 29 (its own entry).
    - The checks of item 1 hold: the call takes one argument, the store, and no plugin patches it or `0x600700`.
73. **The making of a list, read again after L1** (the heavy lane itself, the night of 2026-12-14 to 15; the image copy of
    profile `lab` with `tools/fnv_mem.py`, about 20 reads, no game; L1's nine logs). "Read" is what the code shows;
    "Claude" is concluded from it.
    - Read. A list grows at its head. `0x5AE3D0(list, &item)` copies the head's item into a new node behind the
      head and writes the new item into the head. Both walks add with it (`0xB01930` at 0xB01AA9, `0xAF7060` at
      0xAF73BB), and the Locomotion walk adds to the folder's own list (`0x447330` at 0x44769D). So the list that
      `0x447330` returns holds the files newest first: Locomotion, then the archives from the last walked back to
      the first, each from its last record back, then the loose files at the far end.
    - Read. `0x5FF950(entry, list)` takes from the head until the list is empty (`0x8256D0`: item and next both
      0). It reads the head's path, names the slot (`0x5F38D0`: 0 to 11, never more), adds the path to the slot's
      list with the same `0x5AE3D0`, and removes the head (`0x63F7B0`: the next node is copied into the head and
      freed). The path strings move; nothing is copied. A slot's list therefore has the oldest file at its head
      and Locomotion at its far end. L1's `path` lines have that order: slot 1 of L1 05 holds records 812, 813,
      826, 865, 907, 936, 945, 952 and 953 of `Fallout - Meshes.bsa`, then Locomotion.
    - So the list as found is the part that `0x5FF950` took first. The taking ended at a head whose item and next
      were both 0 while the older part (the loose files, the first archives) was not yet taken. "The tail of the
      walk in time" in the `MODLOG.md` entry of L1 is the same observation. Its reading "what was added before
      the cut is gone, as if the list were emptied during the walk" is one of two that fit; the other is a node
      that reads as two zeros when `0x5FF950` reaches it. The record does not tell them apart.
    - The walk found everything. `0xAF7060` skips an archive record whose name is among the loose files. It
      knows them from an array of hashes that it makes of the list's items when it meets the first archive that
      holds the folder (0xAF70B4 to 0xAF7192; sorted by `0xAF6E50`; searched from 0xAF7213). Counted from
      `kf_sources.csv` and the logs: in L1 06 and 07 all 852 records of `Fallout - Meshes.bsa` that no loose
      file shadows are in the list as found, and none of the 86 shadowed ones is. So the 198 loose files were in
      the list when the archives were walked, and out of reach when the slots were filled. The call's times
      agree: the four passes of L1 03 took 152.4, 147.9, 148.6 and 150.6 ms, the two short ones among them, so a
      short pass did the whole walk.
    - Read. No early way out. The walk (`0xAFE420`, `0xB01930`, `0xAF6BA0`, `0xAF7060`), the Locomotion and Hurt
      steps of `0x447330`, `0x600170` and `0x5FF950` hold no count, no time limit and no exit but the list's
      end. The list is a local of one thread from its allocation in `0xAFE420` to its delete in `0x5FF950`, and
      in `0x600170`'s making branch the entry enters the map only after `0x5FF950`. The Hurt step runs between
      the walks and `0x5FF950`: it walks `Locomotion\Hurt` into a list of its own, makes that folder's entry from
      a copy (`0x447850`, a deep copy that turns the order), frees the paths and nodes one by one and deletes the
      list. (Claude: the first-person folder has no Hurt files; by the archives' counts, not read in a log.)
    - Read. Who makes which entry. `0x95EE80` calls `0x600170` eleven times: for the first-person skeleton's
      folder and its five Locomotion keys, and for the player's own skeleton the five Locomotion keys only.
      The entry of the player's own folder is made by `0x6004F0(store, idle record)`, which takes the key from
      the record's path and calls `0x600170(store, key, 0, 0)`. Its two callers are in `0x5FEDB0`, the function
      that puts an idle record into its folder's array ("Failed to find loose idle array for '%s' (%08X)",
      "MASTERFILE: Could not find parent array for %s."). So the entry is made when the first idle record of the
      folder is set up (Claude: while the data loads, before WinMain reaches `0x95EE80`; the moment and the
      thread were not read). Every folder that has idle records gets its entry this way, creatures' folders
      included. So the store at the main menu holds more than the player's twelve entries, and `0x6003C0` makes
      all of them again. This fits the record: the first-person list, made at another moment, was whole in all
      27 starts that read it (the 18 maps of K1 and K1b, the nine lists of L1), and the player's own was short in
      44 of 45 starts with t1 (35 of 36 by fact 71's notes, 9 of 9 in L1).
    - Read. The store's map: + 0x04 the bucket count, + 0x08 the bucket array; an item is next (+ 0), key
      (+ 4, the path's text), entry (+ 8). `0x4B9BA0(store)` returns the first item. `0x6B7F20(store, &position,
      &key, &entry)` (`ret 0xC`) gives an item's key and entry and moves the position on; position 0 ends.
      `0x6003C0` walks the map with these two.
    - Read. Seven small functions on this path are overwritten in place with short hand-written code in the
      image copy, the old code's remains behind each: `0x63F7B0`, `0x8256D0`, `0x6815C0`, `0x470440`, `0x401000`,
      `0x401030`, `0x6B7F20`. Each does what its place needs (the head removed and its node freed with
      `0xAA4060`; the empty test; a block taken with `0xAA3E40`). Whose they are was not read (Claude:
      `EngineOptimizations.dll`, by its name). Fact 72 d looked for a jump at a function's start and could not
      see them. The image is of profile `lab`, 2026-11-25; the trial's patches may differ.
    - Read. Nodes and list heads are blocks of 8 bytes from `0x401000`; the paths are blocks from `0xAA3E40` on
      the heap object `0x11F6238`. `0xAA3E40` and `0xAA4060` begin with the game's own code in the image.
    - Claude, by exclusion. This code cannot lose the older part of a list it has just made. What can: the
      block of one node is zeroed, or given out a second time, while the list lives (a new list's head is two
      zeros: `0xAFE420` for the Hurt list, `0x96A2D0` for a slot); or a patch that the `lab` image does not hold.
      A block freed twice on this path would keep the fault going from one making to the next, because
      `0x63F7B0` frees the node at which the taking ended. None of this was seen; Part 1m's probe asks.
    - Not read: `0xAF6E50`, `0xAFD390`, `0xAF96D0`; where `0x5FEDB0` is called from and on which thread; what
      `0xAA3E40` does with a block of 8 bytes.
74. **The reads of Part 1m item 1, and the trial's image** (2026-12-15, the middle lane; a to c by a subagent on a
    lighter model, its notes and clones in the session's scratch folder; d by the middle lane on the trial's image,
    `reference\fnv\probe\mem-trial`, taken by `pad_robot.py image` at the main menu of 2026-12-15 12:2x).
    - a. kNVSE (5630d5b). `0xAFE420` is called once, in `FileFinder::FindFiles` (`game_types.cpp:212`), from the
      script commands `SetWeaponAnimationPath`, `SetActorAnimationPath` and `GetDirectoryFiles` (main thread): the
      head is freed once with `0x401030`, the items with `0xAA4060` on the game's heap. `0xAF6BA0` is called once,
      in `ArchiveManager::GetDirectoryPaths` (`bethesda_types.h:280`), for `<path>*.kf` in the meshes archives,
      from `LoadFileAnimPaths`, which kNVSE starts on a thread of its own at `DeferredInit` (`main.cpp:713`,
      `std::thread`); the thread is joined only in `GetActorAnimation`, and kNVSE never takes the archives' lock
      (`0x11F8170`). Its list frees each item once (`0xAA4060`) and each node but the head once (`0x401030`).
      JIP LN (5a30ac4): `0xAFE420` twice, in `PickSoundFileFromFolderHook` (`patches_game.h:2422`, `:2431`; `*.wav`,
      `*.ogg`; hook set at `DeferredInit`); every node and item freed once with `0xAA4060`. `0xAF6BA0`: not called.
      No node or path freed twice, and none with another allocator than the game's heap, in either.
    - b. The seven overwritten functions are `nvse_stewie_tweaks.dll`'s (`[1k-] lStewieAl's Tweaks and Engine
      Fixes`; its PDB names them `Inlines::tList__RemoveHead` and so on), written by one code region when
      `bInlineVanillaFunctions` is 1, as `FNV Wild Card Hardcore INI Tweaks`' `nvse_stewie_tweaks.ini` sets it.
      The run of `0x63F7B0` is found in it; the run of `0x8256D0` of the `lab` image is in no DLL of the trial (see
      d). It does not replace the heap: `0x401000` and `0x401030` call `0xAA3E40` and `0xAA4060` on `0x11F6238`
      directly. Its source is not public.
    - c. xNVSE 6.3.10 sends `DeferredInit` in the first run of its main loop hook (`Hooks_Gameplay.cpp:841`, the
      jump at 0x86B386), on the main thread, and `MainGameLoop` right after it in the same run and in every later
      run (`:848`).
    - d. The trial's image against `lab`'s over every range of item 1 d: one run differs, at `0x8256D0` (the empty
      test of a list). `lab`: `8B 41 04 0B 01 0F 94 C0 C3` (`item | next == 0`). The trial: `0F 57 C0 66 0F 2F 01
      0F 94 C0 C3`, `xorps xmm0, xmm0; comisd xmm0, [ecx]; sete al; ret`: the 8 bytes of item and next read as one
      double and compared with 0.0. `sete` is 1 when they are equal and also when the double is a NaN (comisd
      sets ZF for an unordered result). So a head is called empty when its next pointer lies from 0x7FF00000 to
      0x7FFFFFFF or from 0xFFF00000 up (the exponent's bits all 1; the item makes the mantissa non-zero), and as
      before when item and next are 0 (and when item is 0 and next 0x80000000). `0x5FF950` ends its taking at the
      first such head (fact 73). Every other range is byte for byte `lab`'s, so the seven functions of fact 73 and
      the whole path but `0x8256D0` are the same code.
    - Claude. This is kind c of D28, and it fits all of fact 73: the walk is whole, the list loses its older part
      at a node whose next pointer is in the window, the time of a short pass is a whole pass's. It is not proven
      by d alone: the probe's lines `walkempty`, `walkwindow`, `heapblocks` and `nodes` (added in M1, read only)
      ask where the game's 8-byte blocks lie when a list is made and cut.
    - e. M1 and the series M2 (2026-12-15 afternoon, the middle lane, outside D28's plan; MODLOG's entry).
      - The `nodes` lines of M1-full 05: after pass 8, two nodes of the first-person list had their next pointer in
        the window (`lo 7FFF0BA8`, `nan 2`), and the same pass cut seven creature entries (`passshort 8`). The
        game's 8-byte blocks at the main menu lie from 0x80D4xxxx to 0x85Axxxxx (`heapblocks`); the player's list
        made at the data load lies from 0x8000564C up, so the heap crossed 0x7FFxxxxx while the data loaded.
      - b corrected. `bInlineVanillaFunctions = 0` alone leaves the inline of `0x8256D0` in place (M2's first form,
        six starts: `guard ok`, the player's list born short in 6 of 6: 647 to 1106 of 1317). The code that writes
        it (`nvse_stewie_tweaks.dll` 9.70 at 0x10038A60, which also writes `0x6B7F20`, `0x401000`, `0x401030` and
        `0x63F7B0`) runs when `[Inlines] bMisc` is not 0 (the test at 0x1006B4DC reads the value that the key
        `bMisc` fills).
      - M2 (`[Inlines] bMisc = 0` through a copy of the list's `nvse_stewie_tweaks.ini` in `$X`, one byte
        changed; M1-full's lists; `iMode` 3): the engine's own bytes stand at the five addresses, and the player's
        list was born whole in 6 of 6 (1317 at 17.7 to 18.9 s), the first-person list 512. With the inline in
        place the same lists were born short in 12 of 12 (M1-full and M2's first form).
      - Claude. The cause of the short list is the inline of `0x8256D0` in Stewie's Tweaks 9.70 under `bMisc`:
        d's mechanism, and M2 turns it off with nothing else changed. M2 changes the other four inlines of
        `bMisc` too, so the proof is for the group; d names the one of the five that can end a taking.
75. **Read for D29** (2026-12-15 late afternoon, the heavy lane; no game started).
    - a. Stewie's versions. The list holds 9.70 (`[1k-] lStewieAl's Tweaks and Engine Fixes`; DLL and PDB written
      2025-05-26). `lab` held 10.05 (`MODLOG.md`, the entry of 2026-11-26, "Versions"). Nexus page 66347, read in
      the browser on 2026-12-15, not logged in: version 10.05, last updated 2026-10-19. So the `lab` image's run
      at `0x8256D0` (`mov eax,[ecx+4]; or eax,[ecx]; sete al; ret`, right for every pointer) stood in a game with
      Stewie's current version. Not proven that 10.05 wrote it: no 10.05 DLL is on disk (the `lab` instance is
      gone), and `lab` also ran Engine Optimizations 1.0. The page's changelog was not read (the site refused the
      fetch; the browser's text tools returned the page's frame only).
    - b. `[Inlines] bMisc = 1` in all ten `nvse_stewie_tweaks.ini` of the instance: the list's nine INI mods and
      `[NoDelete] Modern Output` (line 1085 in needs-on's winner). A second key `bMisc` stands in `[Weightless
      Items]` (line 4342) and is another setting. Stewie reads further INI files from
      `NVSE\Plugins\Tweaks\INIs\`; at least ten mods of the list use that folder, and so does NVCombat's release
      (`NVCombat_Tweaks.ini`).
    - c. M2's rows (`auto\M2\starts.csv`, `auto\M2-inline0\starts.csv`). With `bMisc = 0` the plugin's guard did
      not pass (the engine's own bytes stood at five of its addresses; `0x8256D0` starts `55 8B EC 83 EC 08 89
      4D`), so it made no walk and no call: M2 shows the `birth` totals only (1317 and 512 in 6 of 6).
      `passshort` with the inline standing, M2's first form: 9, 2, 30, 4, 21 and 0 of 30. Whether a call cuts an
      entry with the inline off was not measured.
    - d. NVCombat's check (`main.cpp` 6929 to 6934, `engine.h` 647 to 653, `rival_math.h` 874). The rival part is
      off unless the first 16 bytes at `0x4839C0` are `3E 8B 0D C0 54 1C 01 8B 44 24 04 33 D2 F7 71 04`. Those are
      the bytes of the `lab` image and they are Stewie's inline (gone with `bMisc = 0`: M2). The engine's own
      function starts `55 8B EC 51 C7 45 FC 00 00 00 00 83 3D C0 54 1C` (M2 02's `NVCombat.log`). NVCombat does
      not call `0x4839C0`; it walks the form map itself, and in M2 that walk passed ("form 0x14 is the player")
      while the rival was off for the bytes alone. So NVCombat 0.37.0's rival part is off in every game without
      Stewie's inline at `0x4839C0`. The release's README names Stewie's Tweaks for the mouse wheel only.
    - Claude, on the fault's reach. `0x8256D0` is the empty test of the engine's list type, not of the animation
      lists alone. A list whose head's next pointer lies in the window reads as empty to every caller of that
      function for as long as the node lives there, and a freed block of 8 bytes in the window is given out
      again. Which other lists were cut in play was not measured. Not read: how many callers `0x8256D0` has
      (Part 1n item 1); whether any thread of the game runs with denormals read as zero (MXCSR bit 6), where
      9.70's test would call a list of one item empty too.
76. **The reads of Part 1n item 1** (2026-12-15 evening, the middle lane; a to c by a subagent on a lighter model,
    its notes in `reference\wildcard\modern-into-needs-on\part1n-item1\`; no game started).
    - a. `nvse_stewie_tweaks.dll` 9.70 with its PDB (base 0x10000000). `NVSEPlugin_Load` (0x10077720) registers
      `MessageHandler` (0x1006AF90) for sender "NVSE", runs `HandleINIs` and `WritePatches`, and does not call
      `Inlines::WriteHooks` (0x10038A60). The only call of `WriteHooks` is in `MessageHandler`'s branch for message 9
      (PostPostLoad), at 0x1006B4E5, behind three gates: `[Tweaks] bInlineVanillaFunctions` (or Engine
      Optimizations loaded), the byte at `0x6FA89E` being `E8` (else "Inlines Conflict ... NVTF.ini" and no write;
      `E8` in the trial's image), and `[Inlines] bMisc` not 0. `WriteHooks` writes `0x8256D0` (12 bytes: 9.70's
      run and a `CC`), `0x4839C0`, `0x6B7F20`, `0x63F7B0`, `0x401030` and `0x401000`, all in that one call, with no
      branch that skips a write. No second write of `0x8256D0` in the DLL (one hit for any dword in
      0x8256B0..0x8256F0; addresses computed at run time and other plugins not covered).
    - b. xNVSE 6.3.10 (commit 9c44421). The loader rewrites the call to the game's WinMain at `0xECC46B` and loads
      `nvse_1_4.dll` there; its DllMain runs every plugin's Query and Load and then sends PostQueryPlugins (23),
      PostLoad (0) and PostPostLoad (9) (`PluginManager.cpp` 609, 611 to 633, 667, 669), all before the WinMain
      body. PostLoad and PostPostLoad reach every plugin only after all Load calls have returned. The listeners of
      one message run in the order they registered (`:908`), which is the order the plugins loaded, the order of
      the folder's `*.dll` files (`:655`). DeferredInit (18) comes in the first pass of the main loop hook
      (`Hooks_Gameplay.cpp:841`), after the game's start.
    - The order in the trial: `nvse.log` of M1-full 01 checks and loads `MUAnimList.dll` (line 40) before
      `nvse_stewie_tweaks.dll` (line 45), alphabetically without case. So `MUAnimList`'s PostPostLoad listener runs
      before Stewie's write, and its next moment is DeferredInit (about 20 s; M1's player's lists were born at 7 to
      18 s, fact 74 e). The plugin as Part 1n item 2 has it has no moment between Stewie's write and the data load:
      the stop of item 1. Version 3 is built and tested but has not run in the game.
    - c. `0x8256D0` is called from 939 sites in the trial's image, all `call` (list:
      `part1n-item1\xref8256.txt`). Ten read: `0x405A00` (compares two lists), `0x47D740` (walks a list and checks
      each item), `0x4D0490`, `0x56A1E0` (walks a list), `0x66DF40` and `0x775920` (free every item of a list),
      `0x7F6A20` (the global list at `0x11DB150`: returns early when empty, else looks for an item), `0x83E230`
      (drains a list), `0x923E40`, `0x9B8900` (reads the first item when not empty). No game names.
    - Claude, on moments the heavy lane could name (not decided here): the DLL under a name that sorts after
      `nvse_stewie_tweaks.dll`, so its PostPostLoad listener comes after Stewie's (the order under MO2's virtual
      folder is the alphabetical one in every `nvse.log` read; one start would show it); a hook at the data load,
      which D28 and D29 keep out; or D29's fallback `bMisc = 0`.
77. **Read for D30** (2026-12-15 evening, the heavy lane; no game started).
    - a. The load order in `auto\M1\full\01\nvse.log`: 55 `checking plugin` lines, and the same 55 in the same
      order as `loaded correctly`. The order equals the ordinal order of the lower-cased file names. It is not the
      order of the upper-cased names, which NTFS's own listing would give (`improved_console.dll` stands before
      `ImprovedLightingShaders.dll`), and it equals the linguistic order without case. `MUAnimList.dll` is the
      35th, `nvse_stewie_tweaks.dll` the 40th. Compared in this one log; fact 76 has the same order by eye in
      every `nvse.log` read.
    - b. Where the 55 come from. `$G\Data\NVSE\Plugins` does not exist on disk, so all 55 reach the game through
      MO2's file system. Their names stand in 58 folders `mods\*\NVSE\Plugins` of the instance (which of those
      folders are on in the trial was not read); Stewie's mod, `$X` and `[NoDelete] MU NVCombat` are three of
      them. So the one sorted order is the order MO2's file system gives the merged folder, not the order of one
      folder on disk. Not read: MO2's source, for whether that order is meant.
    - c. `zMUAnimList.dll` in that order: after `zlibUpdate.dll`, the last of 56. The instance holds one more DLL
      name in z, `ZeGaryHax.dll`, not loaded in the trial; it would stand before both.
    - d. The plugin's moments (`plugin\src\animlist.cpp`). `FixAt` runs at the load (line 1119), at PostLoad
      (1037), PostPostLoad (1040), DeferredInit (1043), the main menu (878) and at a load before the menu (1067).
      Each time it reads the 11 bytes, writes the `fix <when>` line and, with the key at 1 and 9.70's run there,
      writes the right run and reads it back (339 to 367). The listener is registered in `NVSEPlugin_Load`
      (1123), so its place among a message's listeners is the DLL's place in the load order. The code does not
      name the DLL's own file; the INI and the log are opened by fixed names (1106, 1114).
    - e. The DLL's name in the tools: `plugin\build_animlist.cmd` 27 to 35; `build.py` 132 (`P_CURE_DLL`) and its
      uses at 564, 688, 774 and 824; `pad_robot.py` 163 and 164, where `CURE_INI` is made from the DLL's path
      with another suffix, so a new DLL name moves the INI's name with it unless the INI is named by itself;
      `pad_robot.py` 1307 to 1325 asks for the key per state before a start (N1 and L3: 1, the others 0).

## Decisions

D1. **The verdict for each of the 22.** In, each after its trial step: OX Toolkit, M.U.X. Interface Overhaul, M.U.X.
    Weapon Icons, Vanilla UI Extension, Transparent Power Armor Interface (T1); B42 Optics, B42 Optics NV Patches,
    B42 Optics - Laser Rifle Rebirth Patch, `[M] Iron Sights Aligned - Mod Support` (T3); Real Time Reflections,
    Feminine Sound Variants (T4). In only if the user wants its one gain, in a reduced form: Enhanced FOV (T5).
    Out: Advanced 3rd Person Camera, 360 Movement, its two animation patches, Walking Inertia (D7); Modern Mode
    Hardcore INI Tweaks (D9); the four Pip-Boy mods (the user).
D2. **M.U.X. holds the HUD, as Modern has it.** Off in needs-on with it: The HUD Editor (fact 3), Hardcore Needs
    Rearranged (its edits belong to The HUD Editor, fact 4), Condition Meter Icons (fact 7), Two-Way Compass Fade
    (fact 6), VUI+ Max Carry Weight Patch (Modern's state, and D10 needs its plugin slot). The needs are shown by
    M.U.X.'s status icons and by the Stats page; MAPMO's bars stay off, which is the list's setting and what the
    user asked back on 2026-12-13. The controller set stays on.
D3. **The MU compass and quest marker files stay as they are.** `MU_Compass.ini`, `MU_QuestMarkers.ini` and
    `SweetStewie.ini` keep their keys; under M.U.X. they may do nothing (fact 6), and T1 checks the two things the
    user asked for: an attacker's tick and the active quest's marker far away.
D4. **Settings for the new mods go into one new mod, `[NoDelete] MU Modern Settings`**, on only where M.U.X. is, its
    line directly above `+[NoDelete] MU Settings`. `[NoDelete] MU Settings` is not changed, so the copy profile and
    the frozen needs-on set stay as they are during the trial. Built by `fixes/modern-settings/build.py` (reads the
    winning file, checks its SHA-256, writes the changed copy; `--status`; a stub test), never edited by hand:
    - `Config\OX Toolkit\Mod Configuration\MUX.ini`: the winning file's bytes, so that the settings menu writes
      here and not into the list's mod.
    - `NVSE\Plugins\Tweaks\INIs\MU_MUX.ini`: `[Tweaks]`, `bArmorConditionLabel = 0` (Modern's value; M.U.X. draws
      the weapon block itself), with a comment in the manner of `MU_Compass.ini`.
    - `Config\ccc_prefs.ini`: the winning file's bytes with `AntiOverlap=1` (Modern's value for this HUD; not
      testable without a companion; Claude).
    - With T2: `Config\JustMods.ini`, `[NoDelete] MU Settings`' bytes with the three `[JDC]` values of D5.
    - With T3: `Config\Scope Aim Tweaks.ini` with `bRadialBlur=0` and `bFadeInFromBlack=0`.
    - With T5: `Config\EFOV_Config.ini`, the file of `Wild Card Base INI Tweaks` with `Viewmodel=80`, `Pipboy=47`,
      `ISAdjust=0`, `Notifications=1` (needs-on's numbers kept; only the scope switch is new).
    - With D23's cure, if its table makes one: `[NoDelete] MU Pad Tap`'s seven files, six byte for byte and
      `Config\Dynamic_Controller_Mod.ini` with the keys D23's row names at 0 (build step `pad`); MU Pad Tap's
      line is then off in the profile (list step `p`).
D5. **The crosshair stays JDC and gets M.U.X.'s outlined textures and larger sizes.** `JDCLengthMin`,
    `JDCLengthMax`, `JDCWidth`: the user's word of 2026-12-13 night: needs-on's lengths, Modern's thickness, so
    KU 8 / 24 / 8 (`--jdc 8 24 8`). Start A's sheet shows K0 8 / 24 / 3, KU and 8 / 24 / 6 (one step thinner, in
    case width 8 reads as blocks at length 8); the user confirms KU or names the other. (The earlier sheet of K1 12 /
    36 / 6, K2 16 / 48 / 8 and K3 16 / 72 / 8 is dropped.) The user's pick on start A's sheet (2026-12-13 evening):
    8 / 24 / 6 (`--jdc 8 24 6`); at width 8 the lines read as squares. The middle lane sets any value inside width
    4 to 8, minimum 8 to 16, maximum 24 to 72; `JDCModeHolstered` stays 0 and the modes stay the user's of
    2026-11-26. The dot shown while sighting in third person is as large as the width (one pixel at 3, five at
    8), so it grows with the lines. If T1 fails, the sheet is made on Clean JAM's textures with widths 6, 8 and
    10 and the same lengths, and `$X` holds only `JustMods.ini`.
D6. **The sights: B42 Optics in place of PSRO, as Modern has it, if T3 passes.** Off with it: the three PSRO mods,
    `[O] WAP Bozar and LMG - Bozar overlay scope` and `DKS and Friends Christine's Sniper` (PSRO's overlays for two
    guns). Scope Aim Tweaks stays on with its two effects off (D4), because its plugin's slot must not move (D10).
    What the user gets: a real lens on 84 scoped weapon records, and the game's plain overlay on the other 98, where
    PSRO's cleaner overlay is lost. What it costs: a second render while aiming. If T3 fails, the sights stay as
    needs-on has them and the rest goes on.
D7. **Camera and movement: nothing of the five replaces or joins NVCombat.** Advanced 3rd Person Camera writes the
    engine settings NVCombat's `[Camera]` writes every frame. Walking Inertia is a second ramp on the speed
    NVCombat's `[Weight]` owns and sets the base speeds for creatures too. 360 Movement is what NVCombat's `[Turn]`
    replaced, and its animation patches without its plugin give the wrong backpedal of 2026-11-30. What they have
    and NVCombat lacks: A3PC's glide between first and third person, and its shoulder swap, which NVCombat has
    built and the user switched off on 2026-11-27 (`[Camera] iSwapKey`). Neither can be taken from A3PC without the
    rest. Enhanced FOV has one such piece, the scope switch in third person (fact 15): T5, last, optional, with the
    FOV numbers of D4. The user's word of 2026-12-13 night: Modern's camera and FOV are not wanted, NVCombat's stay,
    and only functions needs-on lacks are taken. By that rule T5 stays for the scope switch alone; any change of
    framing, FOV or aim camera in start D is a fail (start D, item 4). The user can still strike T5 with a word.
D8. **Real Time Reflections goes in if it costs no frames that show** (T4), with the list's settings file as it is.
D9. **The INI mod is not swapped.** `FNV Wild Card Hardcore INI Tweaks` stays; it holds the controller and
    encounter settings needs-on uses. The two values Modern changes come in through D4.
D10. **No plugin index moves.** In `plugins.txt` and `loadorder.txt` the line `TheHUDEditor.esm` becomes `OX
    Toolkit.esm` and the line `Vanilla UI Plus - Max Carry Weight Patch.esp` becomes `M.U.X. Series - Interface
    Overhaul.esp`, each in place. Both new plugins override nothing, so their place decides nothing. `Scope Aim
    Tweaks.esm` stays. The plugin count stays 239. `lockedorder.txt` is not written: its line for the Max Carry
    Weight Patch then names an absent plugin, as 18 of its 77 lines already do, and every other locked plugin
    keeps the index it is locked to.
D11. **The trial profile is `[NoDelete] MU Needs On Trial`** (Claude: the name), a copy of needs-on's files without
    `saves` and the `.bak-` files. needs-on stays byte for byte until Part 3: a snapshot before every trial start,
    and after it every file under `mods` and `overwrite` is put back; what the session wrote is kept as evidence
    under the step's folder and is not carried to the next start.
D12. **needs-on gets exactly the edits that were tested.** One tool holds each step's edits as data and applies them
    to the trial profile in Part 2 and to needs-on in Part 3. A step that failed is not applied.
D13. **The copy profile `[NoDelete] MU Hardcore Performance` is not changed.** Whether it follows is the user's
    word later.
D14. **The heap stays needs-on's 800 MiB** (N7 of `docs/final-pass-needs-on.md`), the INI values stay the list's, and
    each session begins with the version check of M10 in `docs/modern-mode-repair.md`.
D15. **The B42 Recoil text of start A: T1 is neither passed nor failed on it. Its reload count rides on the split
    legs (D18); it gets no sitting of its own.** (Start A2 and start A3 were to carry the reload test and both
    stopped before it.) Read with the game closed:
    - The text. `B42RecM` (`ln_B42Recoil.txt` 445 to 450) divides 1 by `*_CrSPS`. Only `CoreSPS` writes that value
      (`ln_B42Core.txt` 566 to 570: JIP's `CalculateShotsPerSec` times the attachment and perk factors), and every
      `CoreSPS` call reaches `B42RecM` through `CoreOnSPS`. So each line means the shots-per-second value was 0
      when read. Line 577 of `ln_B42Recoil.txt` guards the same value with `GetMaxOf 3`, so its author met a 0
      there. Why it was 0 after start A's two in-session loads is not read.
    - The effect, by reading, not seen in the game: at every load `Nuker.txt` erases the fire delay `*_RcFD`; a
      failed `B42RecM` leaves it erased; `OnFire.txt` 274 to 281 then starts the recoil timer with a time below 0.
      The gun would have no recoil curve until `CoreSPS` runs again with a value: the Pip-Boy closed, the view key
      (0.25 s later), a perk or attachment change, the weapon equipped again. In start A the Pip-Boy was opened
      after the first reload and no line followed.
    - The count. With t1: 2 of 2 in-session loads, five lines each (start A, both by the user's hand); start A3 had
      one load, the first, and no line. Without t1: 0 of 4 in N-C 1 (needs-on; the frame leg's reloads after pass 1
      of `wc_run.py`, as start A's second one was), 0 of 3 in the play session of 2026-12-12
      (`reference/wildcard/crash/20261212/nvse.log`) and 0 of 3 in start R up to 20:31 (the log after that moment
      was overwritten by a Modern session). None of the 10 first loads on record has it. Leg K (t1's lists) added
      one first load without a line and no reload (fact 30).
    - The five mods of t1. Vanilla UI Extension, Weapon Icons and the power armor mod hold no script. A search
      of the 64 script texts of `OX Toolkit.esm` and the M.U.X. plugin finds no `Goo1`, no `*_Cr` variable, no
      `Core` event, no `CalculateShotsPerSec`, and no equip, unequip or weapon write outside Controller Tweaks
      and its scope code (off, fact 9). M.U.X. adds an `OnActorEquip` handler and main-loop callbacks that read
      the weapon.

    So the count points at t1 or at start A's session (console lines, the yard, the fight), and reading finds no
    link. If t1 is the cause, the effect comes back at every reload in play, so the text is not waved through.
    Every split leg ends with two reloads from the pause menu (the sitting's item 4), and the lines are counted per
    load in each leg. Leg K has t1's lists and stands where start A3 stood; the arm without t1 is the 0 of 10
    above.

    | the first leg with t1's lists whose two reloads are in `nvse.log` (leg K had none; leg K2 by D19) | verdict (the middle lane's) |
    |---|---|
    | no `Division by zero` line after its two reloads | T1 passes on this text. Register line: seen once, in start A. Such a line in a later start: "Hand up". |
    | at least one line | t1's set brings it. T1 stays open and start B waits. The lines are counted in every later leg, which names the part as the legs name the lock's: "Hand up" with the counts and the user's answers about the recoil. |

    The kick after a reload can be asked only where the pistol draws (the sitting's item 4, start A3's rest). From
    leg K on this table judges the text, in place of the `nvse.log` line of Part 2's pass rule. A leg whose reloads
    are missing keeps its verdict on the lock; the count waits for the next leg and no leg is run again for it.
D16. **No console teleport of the player in any start** (the user, 2026-12-13 evening, after start A's half-loaded
    yard): no `coc`, no `player.setpos` or `moveto`, no leg `travel`, no fight leg. A place is reached on foot or
    through a door from `FinalStart`'s spot, or by a reload. `placeatme`, `additem` and `equipitem` stay. Where
    this plan had the leg `travel` (starts B and C) the walk takes its place: by the user's hand at a cue, RTSS
    recording (`tools/rtss_frames.py`; about three minutes, the length is the middle lane's and the same in both
    starts): from `FinalStart`'s spot on foot to the Prospector Saloon, in through its door, once around the room,
    out again. It is read by median and p99 only; its largest frames are the two door loads.
D17. **The lock of start A2 was read where it happens (start A3) and set against a start without t1 (start R).**
    By the user's words in start A2 a press of square left the player unable to move forward or back, by the stick
    and by WASD, with the camera and the jump working and no draw or fire. Reading (facts 20 to 24) did not name the
    cause, so one sitting with a probe (Part 1b) came before any split of t1. What came out is fact 25: the lock is
    in t1's set, it is a draw that never ends, and the probe reads no lock of any kind. D18 follows.
    - M.U.X. stays in T1. It is the interface the user asked for ("it stays if it causes no trouble, it looks
      better", 2026-12-13 night) and it goes out only by the user's word, after the cause is known. What would be
      left of T1 then is Vanilla UI Extension alone (Weapon Icons and the Transparent Power Armor Interface are
      textures for M.U.X.'s blocks): the HUD and the five mods of D2 stay as needs-on has them, D10's two plugin
      lines are not written, and T2 falls back as D5 says. Whether Vanilla UI Extension runs without OX Toolkit is
      not read.
    - Outside D18's legs and its table the middle lane does not cure the lock, does not switch a mod of t1 off and
      changes no setting of M.U.X., OX Toolkit, Quick Select or Dynamic Controller.
D18. **The part of t1 that stops the draw is named by a split, in legs of one short sitting each. The first leg
    keeps M.U.X. whole and puts its edges back.** Reading names no cause (facts 26 to 29) and the probe reads no
    lock, so parts are taken away in turn. The order puts first the outcome the user asked for (M.U.X. stays) and
    the one lead reading gives (fact 28: two pad scripts that act on square or on the equipped weapon work on
    prefabs M.U.X. replaces).
    - The edges are four groups. `prefabs`: the three prefabs of fact 28. `jdc`: the seven textures. `vui`: the 30
      menus. `set`: `MU_MUX.ini`, `ccc_prefs.ini` and `JustMods.ini` of `$X`. `$X` wins every path, so it can put a
      group back: for `prefabs`, `jdc` and `vui` it holds needs-on's winning bytes of those paths (build step
      `back`, Part 1c); for `set` it leaves its three files out and needs-on's settings win. The list files stay
      t1's. M.U.X.'s HUD pair, its 880 new files, both plugins and the five mods that are off stay as t1 has them.
    - Leg K: all four groups back, the probe in `$X`. It is a state that could go into needs-on as it is: M.U.X.'s
      HUD with JAM's own loot list, the two other mods' own prefabs, Clean JAM's crosshair and Vanilla UI Plus's
      menus.
    - Leg O, only if leg K locks: OX Toolkit alone on needs-on's lists (list step `o`, Part 1c): `+` OX Toolkit, `-`
      The HUD Editor and Hardcore Needs Rearranged, the `$X` line, and `TheHUDEditor.esm` replaced in place by `OX
      Toolkit.esm` (239 plugins, no index moves); `$X` holds the probe alone. M.U.X. does not run without OX
      Toolkit, so this is the one clean cut between the two plugins.
    - Not set now: a leg with M.U.X.'s scripts on another HUD file, or with its plugin off and its files on. The
      first runs 43 scripts against elements that are not there; the second leaves an inactive plugin for MO2 to
      place. Either is the heavy lane's to set after legs K and O, with the 112 values of `MUX.ini` as the other
      way in.
    - Every leg is the same sitting (Part 2, "The split legs"). Beside the lock it reads: the probe at rest and at
      the end, so needs-on's side of fact 29 is known from the first leg without a lock; the R key where square
      fails, which shows whether the pad is needed; both views; two reloads for D15; and once, in the first leg
      that locks, the releases, with a draw by script as the last one.
    - The verdict (the middle lane's):

    | the leg shows | what follows |
    |---|---|
    | leg K: the pistol draws in both views and after both reloads | An edge is the cause. Halve the groups: a leg with `prefabs` and `set` back and `vui` and `jdc` as t1 has them. A lock there puts the cause in `vui` or `jdc`, no lock in `prefabs` or `set`; one more leg names the group, and inside `prefabs` or `set` up to two more name the file (`JLM.xml` first). At most four legs after K. A named prefab or setting: `$X` keeps that file back, or that setting at needs-on's value, for good (D4 gets the line and `build.py` the step); the user is told what keeps its old look; the next start is start A3's rest with that build. `vui` or `jdc` named: "Hand up" (D1 or D5 changes, the user's word). |
    | leg K: the lock | The edges are cleared and all four return. Leg O. |
    | leg O: the lock | "Hand up": OX Toolkit alone, or the absence of The HUD Editor and Hardcore Needs Rearranged, stops the draw. |
    | leg O: no lock | "Hand up": the cause needs M.U.X.'s own plugin or files. |
    | a leg does not reach its sitting (no start, a crash, no HUD), or its views or its reloads do not agree, or two legs do not fit together | "Hand up" with the legs' folders. |

    After the last leg `$X` is the build of `t1,t2` again unless the table made a cure, and the trial's lists are
    t1's.

    Changed by D19 (2026-12-14): group `vui` is no edge, leg K's row is judged there, the legs after K are D19's,
    and every leg is read from the probe's trace. Leg O and the "Not set now" lines stand.

    Changed by D20 (2026-12-14 night): group `vui` is split by path after all, and leg O does not follow a locked
    K2. It stays a tool the heavy lane can call.
D19. **Leg K is judged; Vanilla UI Extension stays with M.U.X.; the probe traces by itself; leg K2 is next.**
    - Leg K's verdict (the heavy lane's). It fits no row of D18's table as a leg: its state could not stay (fact
      33) and its reads and reloads were not made (fact 30). What it shows stands: with the four groups back there
      was no lock in 47 presses of square, where starts A2 and A3 locked at the first one, and the draw ended in
      third person. The scripts of the two plugins were the same in both. So the lock needs at least one of the
      four groups as t1 has it, and `$X` can reach the cause. Leg O is not next.
    - `vui` is struck from the edges. M.U.X. asks for Vanilla UI Extension in its own HUD, so the two stay or go
      together: no state that is to stay has M.U.X. on Vanilla UI Plus's `globals.xml`. `build.py` keeps the group
      for the record; no leg uses it. The edges are `prefabs`, `jdc` and `set`.
    - The legs are read from a trace the probe writes by itself (Part 1d). Leg K's questions (did the draw end in
      first person, did a held square holster, what played when the fists came up) had only the user's words and
      pictures, and the Scroll Lock reads the sitting asked for were not pressed. The user's words stay a second
      source; where they and the trace differ, both are written down and the trace decides the row.
    - A draw "ends" when the trace has `out` 1 within 3 s of a press of square, with a weapon equipped. A holster
      "ends" when `out` goes to 0 within 3 s of a square held 1 s and the next first-person picture has no weapon
      in the hand. The lock is `out` 0 for 3 s after a press, with `mv` 0 while the stick is forward. (D20 changes
      the lock's test: `mv` follows the stick, fact 35.)
    - Leg K2: t1's lists; `$X` = `probe,back --back prefabs,jdc` (the three settings out, as in leg K). It is leg K
      with Vanilla UI Extension's 30 files live again: one change from leg K, M.U.X. whole, and a state that could
      go into needs-on as it is (M.U.X.'s HUD and Vanilla UI Extension, with JAM's own loot list, the two other
      mods' own prefabs, Clean JAM's crosshair and needs-on's three settings).
    - The verdict (the middle lane's), by the trace:

    | the leg shows | what follows |
    |---|---|
    | K2: the draw and the holster end in both views, before and after both reloads | The cause is in `prefabs`, `jdc` or `set`. Leg K3: `build.py --steps t1,t2,probe,back --back prefabs --jdc 8 24 6` (only the three prefabs back). |
    | K3: as clean as K2 | The cure: the three prefabs stay back for good (D4 gets the line, `build.py` the step in the build that stays). The user is told that the loot list, the weapon modding panel and the item descriptions keep needs-on's look. The file among the three is not named (Claude: two more sittings for a look the user has not asked for). Next: start A3's rest with `t1,t2,back --back prefabs`. |
    | K3: the lock, or a fault K2 did not have | The cause is in `jdc` or `set`. Leg K4: `prefabs` and `jdc` back, the three settings as t1 and t2 have them. Clean: the seven textures are the cause: "Hand up" (D5 changes). Not clean: a setting; legs with one of the three files left out name it, `MU_MUX.ini` first, then `JustMods.ini`, then `ccc_prefs.ini`. `MU_MUX.ini` or `ccc_prefs.ini` named: that file stays out of `$X` for good (D4 gets the line) and start A3's rest follows. `JustMods.ini` named: "Hand up" (D5 changes). |
    | K2: the lock as in start A3 | What leg K2 showed. This row named the releases and then leg O; D20 replaces it. |
    | K2: no lock, but the draw or the holster does not end in first person, or the fists do not come up | The fault is t1's (the user's word of 2026-12-14: needs-on had none of it) and sits in what K2 still has of t1: M.U.X. and Vanilla UI Extension whole or the two plugins. Leg O. Leg R2 is not run on this row. |
    | a leg does not reach its sitting, its trace is missing, or two legs do not fit together | "Hand up" with the legs' folders. |

    - At most five legs after K (K2, K3, K4 and two for a setting). Two legs can follow each other in one chat.
      After the last leg `$X` is the build the table made, or `t1,t2` again.
    - Leg R2, the control without t1 (`undo t1`, `step x`, `build.py --steps probe`, the same sitting), is in no
      row: the user's word of 2026-12-14 is that needs-on drew, holstered and raised the fists with the pad before
      2026-12-13. The records hold no picture or read of it (the driven starts ran with the pad off, start R left
      none), so R2 stays a tool the heavy lane can call if legs do not fit together.
    - Not decided here: a cure inside M.U.X.'s own files (its HUD pair, its 880 files, `MUX.ini`'s 112 values).
      That is the heavy lane's, after D20's legs.
D20. **Leg K2 is judged; the split goes on inside Vanilla UI Extension's 30 files; leg G1 is next; leg O is not
    run.**
    - Leg K2's verdict (the heavy lane's): the lock as in start A3 (fact 35). Legs K and K2 had the same lists,
      plugins, scripts, settings and probe and differ in the 30 paths of group `vui` alone. With Vanilla UI Plus's
      bytes on those paths the pistol drew in third person; with Vanilla UI Extension's it never drew. So neither
      plugin locks by itself, and `$X` reaches the cause through those 30 paths.
    - D19's row for a locked K2 is replaced. It put the cause in "M.U.X. and Vanilla UI Extension whole or in the
      two plugins" and named leg O, because D19 took group `vui` for a part that cannot be split. Both halves of
      that were wrong: `$X` can hold any one of the 30 paths back, and what M.U.X. asks of Vanilla UI Extension is
      two warning texts and 29 setting values, not the 30 files (facts 33 and 37).
    - Leg O is not run. It holds no file of M.U.X. or of Vanilla UI Extension, so it can lock only through
      something leg K did not have, and leg K ran the same `OX Toolkit.esm` without a lock. Its likely answer ("no
      lock: the cause needs M.U.X.'s own plugin or files") is what legs K and K2 say already, and it costs the
      unread loader of OX Toolkit, a plugin swap in the lists and a sitting. It stays a tool beside leg R2: the
      heavy lane calls it when legs do not fit together, or when a fault is left in a state that is to stay.
    - What the 30 paths change for M.U.X.'s HUD (fact 37): `globals.xml` brings the 29 setting values, the flag
      and one button inset; the 29 other files are menus and prefabs. One leg splits `globals.xml` from the 29.
    - Leg G1: t1's lists; `$X` = `build.py --steps probe,back --back prefabs,jdc,Menus\globals.xml`. It is leg K2
      with one path of leg K. The state cannot stay and is not meant to: M.U.X.'s HUD prints the red "Not
      Detected" line and draws without outline, shadow and what the caps hold, as in leg K, and Vanilla UI
      Extension's message box and quantity box may lose their outline. The user is told so before the sitting.
    - The tests, by the trace (D19's, with the lock's test changed). A leg is "locked" when no press of square
      brings `out` 1 within 3 s, in either view, in any load. It is "clean" when the draw and the holster end
      (D19's two tests) in both views, before and after both reloads. Anything between is "part", as leg K was by
      its pictures. "Held" is read from the positions Part 1e adds: `mv` not 0 for 1 s or longer between two trace
      lines whose positions differ by less than 50 units.
    - The draw by script (release 8, not run in leg K2) is the one release left: F8 once in every leg that locks.
      `out` 1 after it means square's request does not reach the game's draw; `out` 0 means the game does not
      carry a draw out. It goes into the leg's record and changes no row.
    - The verdict (the middle lane's), by the trace:

    | the leg shows | what follows |
    |---|---|
    | G1: clean or part | The lock needs Vanilla UI Extension's `globals.xml`: its 29 setting values, the flag or the inset (fact 37). Leg S1: leg K2's build with one made file, `Menus\Prefabs\VUIE\settings.xml` with `_VUIE+FontShadow`, `_VUIE+FontOutline` and `_VUIE+ImageOutline` at 0 (Part 1e item 3); `globals.xml` is Vanilla UI Extension's own again. By the file's own comment 0 switches the three off, so this state can stay. |
    | S1: clean | The cure: the three values stay 0 in `$X` for good (D4 gets the line, `build.py` the step in the build that stays). The user is told that M.U.X.'s texts and icons have no outline and no shadow, and looks at them in that sitting. Which of the three it is, is not named (Claude: up to two more sittings for a look the user has not asked for; by the user's word, one leg for each value). Next: start A3's rest with `t1,t2` and that file. |
    | S1: locked | Leg S2: the made file with the three values as Vanilla UI Extension has them and the ten opacity values (`Alpha50` to `Alpha255`, `PowerArmor`) at 0. Not locked: something M.U.X. draws under a cap is the cause; "Hand up" with a list, from the files that load in game mode, of the elements that read each cap. Locked: the colours, the flag or the inset; "Hand up". |
    | S1 or S2: part | "Hand up" with the legs' folders. |
    | G1: locked | The cause is in the 29 other files and needs nothing of `globals.xml`. The middle lane lists which of the 29 are loaded before the first press of the sitting: the main menu, the Continue box, the loading screen, the HUD and the prefabs these include, by their `include` lines; the list goes into the leg's folder. Leg G2: leg K2's build with those paths back; `globals.xml` is Vanilla UI Extension's own, so M.U.X. is whole. |
    | G2: clean | The cure is among those paths. With more than two of them, one more leg halves them (the prefabs the HUD includes back, the others live). The paths that stay back for good get D4's line and `build.py`'s step; the user is told which boxes keep Vanilla UI Plus's look. A fault of M.U.X.'s HUD with them back (a text or a frame missing): "Hand up". Next: start A3's rest. |
    | G2: locked or part | "Hand up": a file that is not loaded cannot act, so the legs do not fit together. |
    | a leg does not reach its sitting, its trace is missing, or two legs do not fit together | "Hand up" with the legs' folders. |

    - At most four legs under D20 (G1; then S1 and S2, or G2 and the leg that halves). Two legs can follow each
      other in one chat. After the last leg `$X` is the build the table made, or `t1,t2` again. A fourth leg
      without a cure: "Hand up", and the user is asked whether M.U.X. stays in the plan (D17).
    - Not decided here: a cure inside M.U.X.'s own files, and what follows a "part" result in a state that is to
      stay (leg O or leg R2). Both are the heavy lane's.

    Changed by D21 (2026-12-14 late morning): legs G1 and G2 ran and locked; legs S1, S2 and the halving leg are
    not run; the split by paths ends.
D21. **Legs G1 and G2 are judged; the split by paths ends; the user's lead is tested by two short starts in one
    sitting: leg M, the Modern copy with the engine's controller on, and leg C, the trial with the controller set
    as Modern has it.**
    - The verdict on G1 and G2 (the heavy lane's): both locked (fact 38). D20's last row calls them legs that do
      not fit together. They do fit, in two ways (fact 39), and neither way is followed. D20 read leg K as "no
      lock" and split its 30 paths; D19 had already read leg K's faults as the lock's cause in a weaker form. Leg K
      is the best state any choice of paths can reach, and it was faulty. So no path is a cure, and three legs
      (K2, G1, G2) went into a part that only makes the fault stronger. `build.py`'s step `back` and its groups
      stay for the record; no leg uses them.
    - The user's lead (2026-12-14, after leg G2): Modern alone works, needs-on alone works, the two together fail.
      Fact 40 narrows it: Modern worked with the engine's controller off, and the list ships no profile with it
      on. Between the Modern copy as played and the trial two things differ at once: a controller the game reads,
      and 49 mods (fact 41). Leg M takes the first alone. Leg C takes the part of the second that reads the pad.
    - Leg M: the Modern copy as it is, with `bDisable360Controller=0` for this one start and the DS4 on from before
      MO2's start. No build, no list line, no probe: the user's eyes decide. It asks whether the list's own Modern
      set draws a weapon with a controller on, with nothing of needs-on beside it.
    - Leg C, only if leg M is clean: the trial with t1; list step `c` (Part 1f) switches off `[O] [INI] Controller
      Support NVSE`, `[O] [INI] Fallout 4 Controller Scheme` and `[NoDelete] MU Pad Tap`; `$X` = `build.py --steps
      t1,t2,probe,c --jdc 8 24 6`. `Dynamic Controller.esp` stays active, because a plugin taken out moves every
      later index (D10, fact 18); the mod is made idle by its own settings file, which `$X` then holds with every
      action value at 0 (fact 26: at 0 a button is neither disabled nor tapped). The pad stays on: square, the
      triggers, the sticks and cross are the game's own (fact 26); LB, RB and circle are the game's own in this leg.
    - The short sitting (Part 2) is these legs' sitting: about 40 s at the game, no reload, no unarmed item, no
      heap watch, no pad watch, no "hazır". D15's count waits (D15: a leg without reloads keeps its verdict).
    - The tests. Leg C by the trace, D20's words without the reloads: "locked" when no press of square brings
      `out` 1 within 3 s in either view; "clean" when the draw and the holster end (D19's two tests) in both views;
      anything between is "part". Leg M by the user's four answers: did the stick move the player; did the pistol
      come out on square and go away on a held square in first person; the same in third person; did the player
      ever stand stuck. Clean is yes, yes, yes, no.
    - The verdict (the middle lane's):

    | the leg shows | what follows |
    |---|---|
    | M: the stick does not move the player (the game does not read the pad in Modern) | The leg is void and is written down as that. Leg C runs. |
    | M: clean | The list's Modern set draws with a controller on. The fault needs something of the 49 mods of fact 41. Leg C. |
    | M: locked or part | The fault is the Modern set's own once a controller is on; nothing of needs-on is needed, and leg C is not run. "Hand up", and the user is asked whether t1 stays in the plan (D17). The heavy lane's advice, written here so that the question can be put at once: t1 goes out whole, Vanilla UI Extension with it (its files make the fault stronger, fact 39), and the plan goes on with T2 as D5's fallback has it, T3 and T4. |
    | C: clean | The fault needs the controller set. "Hand up" with the leg's folder and the winners list of Part 1f item 3. The heavy lane sets the legs that name the part (Claude: at most two, one sitting) and the cure; the set is the list's three optional mods and this project's own MU Pad Tap, so a cure can be built here. |
    | C: locked or part | The three mods and Dynamic Controller's actions are cleared; what is left of the set is Dynamic Controller's scripts running idle. The fault needs one of the other 45 mods of fact 41, NVCombat among them. "Hand up": the user is asked whether one more sitting may halve that list or t1 goes out. |
    | a leg does not reach its sitting, leg C's trace is missing, or leg C shows the HUD of another leg | "Hand up" with the legs' folders. |

    - The cap: these two starts, in one sitting. No third leg follows in the same chat, whatever they show. After
      leg C the trial is at t1 again (`undo c`), `$X` is the build of `t1,t2 --jdc 8 24 6`, and the Modern copy's
      `falloutprefs.ini` has its bytes of before (Part 1f item 5).
    - Not run, and why. A leg with `globals.xml` and the five paths back together would tell fact 39's two
      readings apart; it cannot give a clean state (leg K). Leg O (OX Toolkit alone) and a leg with Vanilla UI
      Extension alone on needs-on's lists would cut t1's side; they come after legs M and C if the user wants to go
      on, because M and C can clear needs-on or name its part without a list change of t1.
    - Not decided here: the cure. Every row ends at the heavy lane or the user.

    Changed by D22 (2026-12-14 afternoon): leg M crashed before the main menu; it is started once more as leg M2,
    and D22's table stands before this one.

    Changed by D23 (2026-12-14 14:00): leg C ran clean after leg M2's crash; the row "C: clean" is carried out by
    D23's legs, and leg M is not started again.
D22. **Leg M's crash is a chance fault of xNVSE, by reading; leg M is started once more (leg M2). A second crash of
    the same kind sends the sitting on to leg C without M's verdict.**
    - The verdict on the crash (the heavy lane's): facts 42 and 43. Nothing of the copy is faulty and nothing is
      repaired. `gr_EFOV.txt` is not changed: the read past the text is made for every lambda of every file, and
      this file's lambda only happened to lie at a page's end. xNVSE's newest source (its `master`, read
      2026-12-14) has the same two lines, so an update would not remove the read, and no mod is updated (Not to be
      touched).
    - Leg M2 is leg M again, as Part 1f item 5 and Part 2 have it, with the folder `$R\split\M2\` (the copy of the
      INI file, the snap, the logs, `written`). `$R\split\M\` stays as it is. No control start with the byte at 1
      (fact 43).
    - The user is told before the sitting, in Turkish: the crash at noon was a rare fault of the script extender
      while the game starts, not a fault of the test or of the profile; the same start is made once more; if the
      game closes again before the main menu, the user says "çöktü" and waits for the next line.
    - The verdict (the middle lane's):

    | leg M2 shows | what follows |
    |---|---|
    | the main menu | The crash of 11:14 was chance (fact 42). The short sitting goes on in this start, and D21's table gives what follows, from its first row. |
    | a crash before the main menu whose call trace again holds `ParseNextLine` and `ParseLambda` | Two in a row at a point the copy passed with the byte at 1: with the byte at 0 the copy's start puts a lambda's buffer at a page's end again and again. Leg M is not started a third time. Leg C runs in the same sitting without M's verdict, and the next two rows stand in place of D21's two rows for C. |
    | C after such a crash: clean | As D21's row "C: clean": the fault needs the controller set. That verdict does not need leg M. |
    | C after such a crash: locked or part | "Hand up". Leg M's question is open, so the fault is either the Modern set's own once a controller is on, or needs one of the other 45 mods. The user is asked whether t1 goes out or one more sitting is spent; for that sitting the heavy lane first has to find a way to start the Modern set with a controller on. |
    | any other crash, a freeze, or a start that ends before the sitting in another way | "Hand up" with the folders `$R\split\M\` and `$R\split\M2\`; leg C is not run. |

    - "The same kind" is read from the crash log's call trace alone: both names stand in it. The file's name and
      the dump are not needed for the verdict; the dump goes into the folder all the same.
    - After a crashed leg M2: the steps of 2026-12-14 noon again (`MODLOG.md`, that entry): the byte back with the
      write time and the SHA-256 of before, `mm_guard.py restore --keep $R\split\M2\written`, `mm_copy check --d4`,
      the crash log, the dump and the logs into `$R\split\M2\`. Then leg C's "before" as Part 2 has it.
    - The cap is D21's: two starts that reach a sitting, M2 and C, and no third leg in the same chat. A crashed leg
      M2 adds one start of about 20 s.
    - What fact 42 means outside this leg: needs-on and the trial can crash this way at any start, as rarely as the
      list's own profiles do. A crash log with `ParseNextLine` under `ParseLambda` before the main menu is this
      fault; the remedy is to start again, and it is not a "Hand up" by itself in any later start (two such
      crashes in a row are).
    - Not decided here: whether the read is reported to xNVSE's authors (the user's choice; it is no part of this
      plan).
D23. **Leg C is judged; leg M is struck; two legs in one sitting name the part of the controller set (leg P1, then
    leg P2 or leg P3). RB's bullet time is on in every one of them, so a clean leg is a cure and not only a
    finding.**
    - Leg C's verdict (the heavy lane's): clean, as the middle lane read it. With t1 whole and the game reading
      the pad, the pistol draws and holsters in both views through three loads once the DLL is out, MU Pad Tap is
      out and Dynamic Controller acts on no button. So t1 stays: D17's question is not put to the user, nothing of
      M.U.X. or Vanilla UI Extension is changed, and the cure is made in the controller set.
    - Leg M is struck. It asked whether the list's Modern set locks by itself with a controller on. Leg C answers
      that for the part of the set that goes into needs-on: t1's five mods ran with a controller on and did not
      lock. The Modern copy's 17 other mods stay out (D1) and the copy is not changed (D13), so no step of this
      plan needs the copy with a controller. No third start (D22). The exception for its one byte ends.
    - The user's wish (2026-12-14, after leg C): RB brings bullet time in place of VATS. That is needs-on's own
      state since 2026-11-30 (fact 44), which leg C had switched off with the set. It is not a new feature: it is
      the part of the set that has to come back. Every leg below has it on (`bRB` 2, `hRB` 2, MU Pad Tap's two
      scripts), and the user tries it in each sitting.
    - The parts (facts 45 to 47). Fallout 4 Controller Scheme is none. What runs of the set at the lock: the DLL,
      Dynamic Controller's hide of LB, RB and circle, its D-pad hold, and MU Pad Tap's two callbacks. Reading names
      none of them (fact 48). The legs take them away in the order of what the player loses without them: nothing
      for circle; a view change on every LB combination for LB; an item held on the D-pad; nine keys for the DLL;
      the wish itself for RB.
    - Where the made file lives. MU Pad Tap stands above `$X` and holds `Config\Dynamic_Controller_Mod.ini` (fact
      45), so `$X` wins that path only while MU Pad Tap's line is off. In legs P1 to P3 it is off (list step `p`)
      and `$X` holds MU Pad Tap's six other files byte for byte beside the made file (build step `pad`, Part 1g).
      The game then sees the locked state's files with one file changed. No file of MU Pad Tap is edited and no
      mod line moves (D10); the copy profile and the frozen needs-on set keep MU Pad Tap as it is.
    - The legs. All three: t1's lists with step `p`, the probe in `$X`, the pad on.
      - Leg P1: `--pad rb`, the made file with `bLB`, `hLB`, `dLB` and `bB` at 0. LB and circle are the game's
        own. The DLL, RB's pair, the D-pad hold and MU Pad Tap's scripts are as in the locked state.
      - Leg P2, after a clean P1: `--pad b`, `bB` at 0 alone. The locked state with circle the game's own.
      - Leg P3, after a locked P1: `--pad rbh` (leg P1's four and `Hold_Active` at 0) and list step `d` (the DLL's
        mod off). What is left of the set is RB's pair and MU Pad Tap's scripts.
    - The tests. The lock by the trace, D21's words for leg C, no reloads: "locked" when no press of square
      brings `out` 1 within 3 s in either view; "clean" when the draw and the holster end (D19's two tests) in
      both views; anything between is "part". RB by the user's word (the trace has no field for it): time slows
      at a tap and returns at the next; no VATS screen at any press; a held RB swings the weapon.
    - The verdict (the middle lane's):

    | the leg shows | what follows |
    |---|---|
    | P1: clean | The lock needs Dynamic Controller's hold on LB or on circle. Leg P2 in the same sitting. |
    | P1: locked or part | It needs neither ("part" is written down as that and counts as locked for this row). Leg P3 in the same sitting. |
    | P2: clean | The part is Dynamic Controller's circle pair. The cure: step `p` and `build.py --steps t1,t2,pad --pad b --jdc 8 24 6` stay (D4 has the line; Part 3 applies `p` to needs-on). The player loses nothing (fact 47). Next: start A3's rest with that build. |
    | P2: locked or part | The part is Dynamic Controller's LB values. The trial goes back to leg P1's state (`--pad rb`, built without `probe`), the fullest state that was clean. The user is told its price: a press of L1 changes the view also when L1 is held for a combination. "Hand up": the heavy lane sets LB (its three values one at a time, or another shift button for the DLL). Start A3's rest may run with leg P1's build before that word. |
    | P3: clean | The part is the DLL (less likely the D-pad hold; both are out in this state). The cure for now: steps `p` and `d` and `build.py --steps t1,t2,pad --pad rbh --jdc 8 24 6` stay (Part 3 applies both steps). The user is told what is gone: L3 as Left Shift; the eight L1 combinations, the weapon modding menu on L1 with D-pad up and the fire mode on L1 with D-pad down among them; an item held on the D-pad. Next: start A3's rest with that state. "Hand up" only if the user wants the keys back: the heavy lane then sets a script route in MU Pad Tap. |
    | P3: locked or part | The lock needs RB's pair or MU Pad Tap's scripts and nothing else of the set, so the wish cannot come through Dynamic Controller. The trial goes back to leg C's state (`undo d`, `undo p`, `step c`, `build.py --steps t1,t2,c --jdc 8 24 6`), the one clean state left. "Hand up": the heavy lane sets another route for RB. |
    | a clean leg in which RB opens VATS, brings no bullet time or gives no swing | The leg's verdict on the lock stands and the table goes on. "Hand up" for RB after the sitting, with the user's words. |
    | a leg does not reach its sitting, its trace is missing, it shows the HUD of another leg, or no line after its load line holds the leg's `btn` value (Part 2) | "Hand up" with the legs' folders. |

    - The cap: two starts that reach a sitting, and no third leg in that chat. A crash before the main menu with
      both names of D22 in its call trace is started again once and is not counted.
    - After the sitting the trial holds the state its row names, built without `probe`, with `--status`, the
      `check` for the steps that are on, and `verify`. Legs P1 and P2 leave `d` off; a row that goes back to leg
      C's state leaves `p` and `d` off and `c` on.
    - If a row makes a cure, D2's line "the controller set stays on" holds but for that row's part, and `$X`
      carries the pad's files where M.U.X. is. The copy profile, which has no M.U.X., keeps the whole set.
    - D15: legs K2 and C added four in-session loads with t1 and no `Division by zero` line (`MODLOG.md`, those
      entries), so the first row of D15's table holds. The kick after a reload is still asked in start A3's rest.
    - Not run, and why. A leg with the DLL alone on and Dynamic Controller idle: leg P3 asks the same from the
      other side and keeps the wish on. A leg that tells the DLL from the D-pad hold: both are out in the one
      state where it would matter; it is run only if the user wants one of them back. Leg O, leg R2 and the leg
      with Vanilla UI Extension alone: leg C cleared t1's side.
    - Not decided here: LB's values if leg P2 locks; a script route for the nine keys if leg P3 is clean and the
      user wants them; another route for RB if leg P3 locks. Whether the read of fact 42 is reported to xNVSE's
      authors stays the user's choice; the heavy lane's advice is yes, once the profile works (two crashes in a
      row were seen, and xNVSE's `master` still has the two lines).

    Changed by D24 (2026-12-14 late afternoon): legs P1 and P3 ran and both locked; leg P2 is not run; the row
    "P3: locked" is carried out by D24.
D24. **Legs P1 and P3 are judged; by reading the lock follows the hide of RB; RB's bullet time gets a route
    without a hide (the pad's VATS control unbound, MU Pad Tap counting RB itself); one start with the probe
    tests the route and the hide (leg H).**
    - The verdict on P1 and P3 (the heavy lane's): both locked, as the middle lane read them. D23's row "P3:
      locked" holds: of the set, the lock needs RB's pair or MU Pad Tap's scripts.
    - What reading adds (facts 49 to 52). MU Pad Tap's two callbacks at rest call `IsKeyPressed`,
      `IsButtonPressed` and `AuxVarGetFlt` and return; the probe's trace calls the same three in every frame of
      the clean leg C and is registered the same way. Dynamic Controller's RB handler runs on RB down alone, and
      in leg P3 RB was not pressed. What is left at leg P3's lock is one call: `DisableButton 512` in every
      game-mode frame. Reading does not say how that call stops a draw (fact 49: the game's pad state is the
      same). Fact 50 names what follows it: xNVSE's flag of control 16.
    - No leg is spent on telling the pair from the scripts first. Leg H asks the stronger question in one start:
      is the hide alone enough, begun in a state that has just drawn. Only if it is not does leg P4 follow.
    - The route. RB is not hidden. The pad's VATS control is unbound, as JAM does for the keyboard (fact 52), and
      MU Pad Tap counts RB's frames itself from `IsButtonPressed 512`, which reads the pad before any mask.
      Dynamic Controller does nothing with RB (`bRB` 0, `hRB` 0). The player gets what F6 gave: a tap is bullet
      time, a hold taps B42 Bash's key in every frame, nothing opens VATS.
    - Not taken, and why. A hide only while RB is down: the game has read the press before a script can hide it
      (Claude: by the hook's order, fact 49; not tested). JAM's `JBTButton`: tried 2026-11-30, it acts at the
      press and cannot tell a tap from a hold. Another button for bullet time: the user's wish names RB; it is
      asked only if the route fails.
    - Leg H. Leg C's state (the lists with step `c`; `$X` = `build.py --steps t1,t2,probe,c --jdc 8 24 6`), the
      probe with two new keys and four new fields (Part 1h). One start, two loads of `FinalStart`. Each load
      begins with phase a, so that a state the phase before left behind is seen.
      - Load 1. Phase a: square, then square held: the draw and the holster end, as in leg C. Phase d: the
        unbind key; the probe unbinds the pad's control 16. R1 tapped twice and held once: no VATS screen.
        Square, then square held. The unbind key again: the bind is back.
      - Load 2 (the save loaded again from the pause menu). Phase a. Phase b: the hide key; the probe calls
        `DisableButton 512` in every game-mode frame, as `DCMuMenuDown` does. Square three times, 3 s apart.
        Phase c: the hide key again (`EnableButton 512` once); square once.
      - Phase d comes first: it is the question that leads to a cure, and it is asked on the cleanest state.
    - The tests, by the trace, for each phase: "locked" when no press of square in it brings `out` 1 within 3
      s; "clean" when the draw ends and, in phases a and d, the holster ends too; anything between is "part".
      VATS by the new field `vm` and by the user's word. First person is enough; no view change is asked.
    - The verdict (the middle lane's):

    | leg H shows | what follows |
    |---|---|
    | phase a of load 1 not clean | The start is not leg C's state. "Hand up" with the folder; no other phase is judged. |
    | d: clean, and no VATS at any press of R1 | The route holds. After the sitting: Part 1i, then legs V1 and V2 in the next sitting. |
    | d: VATS opens at a press of R1 | The unbind does not reach the game. "Hand up" with the trace's `p16` values. |
    | d: locked or part, with no VATS | The lock follows the pad's VATS control, however RB is taken from the game. "Hand up": the heavy lane chooses between VATS left on RB and closed as it opens, and another button (the user's word). |
    | d not run (Part 1h item 1: xNVSE 6.3.10 has no pad type or cannot unbind) | Leg H runs with load 2 alone. "Hand up" after the sitting. |
    | b: locked | The hide of RB alone, by the probe, makes the lock with t1. MU Pad Tap's scripts and Dynamic Controller's handlers are cleared. Leg P4 is not run. |
    | b: clean or part | The hide alone, begun in play, is not enough ("part" is written down as that). Leg P4 as the second start: leg P3's state without MU Pad Tap's four script files. P4 locked: the pair as Dynamic Controller applies it. P4 clean: MU Pad Tap's scripts. Either way "Hand up" after the sitting; the row for phase d stands beside it. |
    | c | Written down and changes no row: `out` 1 after the hide ends means the lock ends with the hide, `out` 0 that it outlasts it. |
    | phase a of load 2 not clean after a clean load 1 | Phase d left something behind. Phases b and c are not judged. "Hand up". |
    | the start does not reach its sitting, the trace is missing, or it shows another leg's HUD or `btn` value | "Hand up" with the folder. |

    - The cap: two starts that reach a sitting (leg H, and leg P4 only on its row). A crash before the main menu
      with both names of D22 in its call trace is started again once and is not counted.
    - After the sitting the trial is in leg C's state again, built without `probe`, with `--status`, `check
      --steps t1,c` and `verify`. The after-read names every file the session wrote (`mm_guard.py`): if one of
      them holds the pad's binds, that is written down for Part 1i.
    - Part 1i and legs V1 and V2 are set here so that a clean phase d needs no second word from the heavy lane.
      - MU Pad Tap's own RB (Part 1i): at every game-mode frame the pad's control 16 is unbound if it is bound;
        RB down counts frames; past `iTapFrames` (13) the hold key (45) is tapped in every frame; RB up after 1
        to 13 frames calls JAM's `JBTOnKeyEventHandler` with `JBTKey`, as `frame.txt` does today; a count that
        a menu interrupted is dropped. The new files live in the repository beside `pad-tap/mod` and reach the
        game only through `$X` (build step `pad`): no installed file of `[NoDelete] MU Pad Tap` changes, so the
        frozen needs-on set and the copy profile keep today's bridge.
      - Leg V1: the lists with step `p`; `$X` = `build.py --steps t1,t2,probe,pad --pad own --jdc 8 24 6`: the
        made file with `bLB`, `hLB`, `dLB`, `bB`, `bRB` and `hRB` at 0 and `Hold_Active` as it is, MU Pad Tap's
        two settings files, its Quick Select guard and the own RB. The DLL is on. LB and circle stay the game's
        own: their hides are the same call as RB's and flags 13 and 14 follow them the same way (fact 50).
      - Leg V2, only after a V1 that is locked or part: step `d` and `--pad ownh` (`Hold_Active` 0 as well):
        leg C's state with the own RB.
      - The sitting is legs P's (Part 2), with one line more in V1: L1 with D-pad down once (the DLL's fire mode
        key). The tests are D23's.

    | legs V show | what follows |
    |---|---|
    | V1: clean, RB right | The cure. Step `p` and `build.py --steps t1,t2,pad --pad own --jdc 8 24 6` stay; D4 gets the line; Part 3 applies `p`. The user is told the price: a press of L1 changes the view also when L1 is held for a combination. Next: start A3's rest with that build. "Hand up" only if the user wants LB's hide back. |
    | V1: locked or part | A second part is in the DLL or the D-pad hold. Leg V2 in the same sitting. |
    | V2: clean, RB right | The state stays: steps `p` and `d`, `--pad ownh`. The user is told what is gone, in the words of D23's row "P3: clean". Next: start A3's rest. The DLL is told from the D-pad hold only if the user wants one of them back. |
    | V2: locked or part | It does not fit leg H's phase d. "Hand up" with the three folders. |
    | a clean leg in which RB opens VATS, gives no bullet time, gives no swing, or swings at a tap | The verdict on the lock stands. The middle lane may change `iTapFrames` once, between 11 and 15; anything else of the own RB: "Hand up" with the user's words. |

    - Not decided here: what the heavy lane sets if phase d fails (VATS closed as it opens, or another button);
      LB's and circle's hides; who writes xNVSE's control flags (fact 50; Part 1h item 1 looks for it offline and
      no leg waits for it). Reporting fact 42's read to xNVSE's authors stays as D23 has it.

    Changed by D25 (2026-12-14 evening): leg H ran twice in one state and gave both results; the first table's
    first row was wrong; Part 1i, leg P4 and legs V1 and V2 are not carried out.
D25. **Leg H is judged: one state gave both results, so the single starts of D19 to D24 name no part. Two readings
    fit the record: the lock comes by chance at a game start, or it follows the moment of the session's first
    draw. From now on a script with its own pad makes the starts; its first series counts both readings in three
    states, nine starts each.**
    - The verdict on leg H (the heavy lane's). D24's row "phase a of load 1 not clean" reads the second start as
      "not leg C's state". It was leg C's state (fact 57). The row was wrong: the table had no place for a state
      that gives two results. Phases b and c are not judged, because the probe's hide was switched on in a
      session that was locked already.
    - What falls. Each of these rested on one start for each leg and is withdrawn as a finding: "the lock follows
      Vanilla UI Extension's 30 files" (D20), "the fault needs the controller set" (D21's and D22's row for a clean
      leg C), "RB's pair or MU Pad Tap's scripts" (D23's row for a locked P3), "the lock follows the hide of RB"
      (D24). None of them is shown false either (fact 58).
    - What stands. In a locked session no draw starts, whoever asks (square, R2, R, `SetWeaponOut`); the player
      stands while the wish is open; a held square frees the player (facts 36 and 38, leg H2). All loads of one
      session agree (fact 58). Facts 53 to 56 are reads and stand. D15's count stands.
    - The two readings.
      - Chance. Something inside the game differs from start to start and no file decides it. Then a clean leg
        comes about one time in four with nothing changed (three of eleven sessions), and only counts can name a
        part.
      - The moment of the first draw (fact 59). With the controller set off the session stays clean when the
        pistol is drawn in the first seconds after the session's first load, before the 8.8 s line, and locks
        when the first draw is asked later; with the set on it locks at any moment. Leg H is then no puzzle: the
        user pressed at 7.84 s in the first start and at 10.45 s in the second, and the sitting's line "five
        seconds with no key" left that to chance. It rests on three sessions.
    - RB's hide is not the suspect any more, and no route for RB is built now. Part 1i, fact 56's file, leg P4 and
      legs V1 and V2 are not carried out. The user's wish for RB's bullet time stands and waits for the series:
      if the set's part falls, the set comes back as needs-on has it, and RB's bullet time with it.
    - Why a script makes the starts. A count needs many starts in one state. The user made eleven starts on
      2026-12-14 and had to guess what the steps asked. The script (Part 1j) starts the game, passes the menus
      with a pad of its own, presses, reads and ends the game, with no hand on the machine. It also takes the DS4,
      its link and DS4Windows out of the test: a lock under the script's pad clears all three.
    - The series (Part 2, "The series by script"). Three states, nine starts each, in this order:
      - S-c, leg C's state. It asks: in the state that gave both results, does the moment of the first draw
        decide?
      - S-full, t1 with the controller set as needs-on has it (the lists with step t1 alone, as in leg K2). It
        asks: with the set on, does every start lock, at any moment?
      - S-0, needs-on's own state in the trial profile, without t1 (leg R2's lists). It asks: does needs-on by
        itself ever lock? Everything since D17 rests on "no", and that rests on one traced session.
      In each state the starts take three press times in turn: 3.5 s after the load line (before both lines of
      fact 59), 7.0 s (between them) and 12.0 s (after both), three starts each.
    - The memory read. Beside the trace the script reads the engine's side of the draw from outside the game
      (fact 61): the wish, the weapon-out byte and the anim action 100 times a second, and at seven fixed times
      the raw bytes of the player, of its process and of its AnimData. The bytes that change across a moment, or
      that differ between locked and clean starts before any press, are what the next read needs. Nothing under
      `C:\Modlists` changes for it.
    - The tests, for each start, from the trace: "locked" when `out` does not reach 1 within 3 s of the first
      press; "clean" when it does and the held square brings `out` 0 within 3 s; "part" anything else; "void" when
      no `MUPT load 1` line came (not counted; the start is made again). Beside the word: whether the position
      changed during the stick's push after the press, and where the press fell against the two lines of fact 59,
      read from the console's own time stamps.
    - What follows is the heavy lane's. The middle lane runs all three series whatever they show and reports the
      table; it stops early only on Part 2's technical stops. How the heavy lane will read it:

    | the series show | reading |
    |---|---|
    | S-0 has a locked start | needs-on itself locks under the script. The ground of D17 falls, and the user is told the same day, because needs-on is the played profile. |
    | no locked start in S-c and S-full | The script does not make the lock the hand made: its pad, the DS4's chain or the hand's timing differs. One short start by the user in S-full's state shows whether the lock is still there that day. |
    | S-c: the starts at 12.0 s lock and the starts at 7.0 s are clean, three of three each | The moment decides. The next series moves the press in small steps around the edge, and the snapshots on both sides of it name what changes there. |
    | S-c: locked and clean starts inside one press time | Chance has a part. Counts by state decide, and the snapshots of locked against clean starts are read first. |
    | S-full: every start locks while S-c has clean starts | The set adds a lock of its own, as D23 and D24 read it; the split of the set goes on by script. |
    | S-full follows S-c's pattern | The set has no part. It comes back as needs-on has it, and RB's bullet time with it. |

    - The cap: 27 counted starts and at most four rehearsal starts. A void start is made again, at most three in
      a row.
    - Telling the user. Before any start or series that needs something from the user, the user is told in
      Turkish, in plain sentences: what they do, what each step asks, and what each answer would mean. No letter
      or code name of a step, a phase or a key (a, b, c, d; U, H; S-c) stands in what the user reads. This holds
      for every later sitting of this plan ("Around every trial start").
    - Not decided here: the cure. Reporting fact 42's read to xNVSE's authors stays as D23 has it.

    Changed by D26 (2026-12-14 night): the series is judged; of the two readings the moment of the first draw
    falls; the controller set has no part.
D26. **The series is judged: the lock is decided at the session's first load, before any press, and no part of the
    controller set makes it. In every locked start the player's 3D was built before the third-person animation
    files were read. Two short series by script ask whether the player's animation data lacks what a draw needs
    and whether reading it again cures a locked session.**
    - The verdict by D25's table (the heavy lane's; facts 65 to 67).
      - "S-0 has a locked start": met (S-0 08). needs-on itself locks under the script, about one start in nine
        on this count; the ground of D17 falls. The user was told the same evening.
      - "S-c: locked and clean starts inside one press time": met at all three press times, in S-c and in
        S-full. The reading "the moment of the first draw" falls: the press time decides nothing, and the split
        is in memory at 2.5 s. Fact 59's table was three sessions and chance.
      - "S-full follows S-c's pattern": met, 5 of 9 against 4 of 9. The controller set has no part. It comes
        back as needs-on has it, and RB's bullet time with it. Steps `p` and `d`, the `pad` build and every leg
        of D23 and D24 are struck.
      - The script's own pad locked as the user's did: the DS4, its link and DS4Windows are cleared.
    - t1. With t1 half of the starts lock, without it one in nine (p = 0.057, fact 65). Fact 67 gives the
      reason the counts alone do not: with t1 the player's body is built before the third-person animation
      files every time, without t1 once in nine. So t1 is not the cause; it makes the bad order the usual one.
      The user's decision of 2026-12-13 stands, and t1 goes into needs-on only with a cure that holds.
    - The reading (Claude; facts 66 to 68 fit it, none proves it). At a session's first load two pieces of work
      run side by side: the reading of the player's third-person animation files and the build of the player's
      3D. When the build comes too early, the player's animation data is made without something a draw needs.
      The wish for the weapon then stays open, the equip action never starts, and the state stays for the
      session (fact 58). Not known: which group is missing and in which of the two AnimData; whether the fault
      is the engine's own or a plugin's (kNVSE, JIP LN); what in t1 moves the build forward.
    - What is not tried. No INI key of the game's background loading is changed (the list's settings stay to
      the letter). No mod of t1 is split again: the series showed that single starts and halves of a mod set
      name nothing while the order is chance.
    - The next read and the two series (Part 1k; Part 2, "The series of D26"). Both run by script in S-full's
      state, with no hand.
      - K1, nine starts. The memory read lists the groups in both sequence maps of the player. X at 3.5 s gives
        the word as before. At 12.0 s the probe calls the refresh (the first candidate of Part 1k item 1; by
        fact 68 JIP LN's `RefreshAnimData` on the player). X at 15.0 s asks: does a locked session draw now?
      - K2, nine starts, only after K1's first row. The refresh comes 1.0 s after every load line, before any
        press. It asks: with the refresh in place, does any start lock? Starts 7 to 9 load the save a second
        time in the session.
    - How the heavy lane will read K1 (a locked start is "cured" when `out` reaches 1 within 3 s of the press
      at 15.0 s and the stick's push after it moves the player):

    | K1 shows | reading |
    |---|---|
    | at least three locked starts, every one cured, every clean start draws again after the refresh | The refresh is the cure's call. K2 follows in the same sitting. If the maps of the locked starts lack groups the clean ones hold, the reading above is shown as well. |
    | locked starts not cured, and their maps lack groups the clean ones hold | The lack is shown and the call is the wrong one. K1 once more with the second candidate of Part 1k item 1; not cured again: "Hand up". |
    | locked starts not cured, and the maps of locked and clean starts hold the same groups | The lack is not in the maps. "Hand up" with the maps and the snapshots; the engine's path from the wish to the equip is read next (Part 1k item 1c). |
    | fewer than three locked starts in nine | Nine more starts (the chance of that with half locking is 0.09). The cap is 18. |
    | a clean start that does not draw after the refresh, a crash, or a start the reader calls "part" | The refresh does harm. "Hand up". |

    - How the heavy lane will read K2:

    | K2 shows | reading |
    |---|---|
    | no locked start in nine, the three second loads clean, the walk and the holster as in the clean starts of D25 | The refresh holds (0 of 9 against 9 of 18 without it: p = 0.010, Fisher's exact test, one-sided). "Hand up" with both tables: the heavy lane names the cure's final form (step `cure` of `$X`'s build, without the probe) and the order of T1's rest. |
    | a locked start | The early refresh does not do what the late one did. "Hand up" with that start's maps. |
    | a second load that locks after a clean first load | The state does not hold over a load. "Hand up". |

    - The caps: K1 at most 18 counted starts and three rehearsal starts; K2 nine counted starts; one more K1 of
      nine for a second candidate. A void start is made again, at most three in a row.
    - For the user until the cure is in. needs-on as it is played today can lock at a game start. The sign: the
      pistol does not come out and the character stands until square is held. A reload does not lift it
      (fact 58); quitting to the desktop and starting the game again does.
    - Not decided here: the cure's final form (after K2); whether the fault is reported to kNVSE's or JIP LN's
      authors (after the read of Part 1k item 1 shows whose it is; the user's choice). Reporting fact 42's read
      to xNVSE's authors stays as D23 has it.

    Changed by D27 (2026-12-14 late night): K1 and K1b are judged; the reading of a race at the first load falls;
    K2 and both candidates are struck.
D27. **K1 and K1b are judged: the game makes the list of a skeleton folder's animation files once at its start,
    the list comes out short, and every build of the player copies it. Neither call of D26 could mend that. The
    cure is the engine's own call that makes the lists again, run once at the main menu by a small plugin of this
    project. One series by script tests it (L1).**
    - The verdict by D26's first table (the heavy lane's). Its second row was met twice: K1 had 8 locked starts
      and none cured, K1b had 3 and none cured. "Hand up" was the right step. K2 is struck. By fact 71 neither
      candidate could work: `RefreshAnimData` binds the sequences again and reads no list, and `UpdatePlayer3D`
      builds the player from the same short lists.
    - What the maps show (fact 70). The 18 maps are nested, so each is the first part of one fixed order. A start
      is locked when its part ends before the pistol's Equip and Aim. Six of the seven clean starts were not
      whole: they lack a rifle's Equip and the aim groups of the automatic and heavy types. One start of 18 was
      whole. From here on a start is judged by its map ("whole" or "short"), and the pistol's draw is a second
      test beside it.
    - The reading, in place of D26's. D26 read a race at the session's first load between the build of the body
      and the reading of the animation files. That falls. The lists are made once when the game starts and are
      kept in a store for the whole run (fact 71). A list that came out short stays short: every load, every
      rebuild and every actor on that skeleton copy from it. What D26 took for the order of two pieces of work
      (facts 66 and 67) follows from the short list.
    - What stands of D26. The fault comes by chance at a game start and is fixed for that run. needs-on has it
      too (1 of 9). The controller set has no part. t1 is not the cause and makes the fault the usual case: by
      the notes of fact 71, 35 of 36 lists were short with t1 and 1 of 9 without it. No mod of t1 is split and
      no INI key of the game's loading is changed.
    - Not known, and not needed for the cure: where the making of the list stops (the walk of the archives, the
      walk of the loose files under MO2's file system, or a plugin's patch), and what t1 does at the game's start
      that makes it stop. The plugin's log holds the list as it was found, file by file, so L1 answers the first.
    - The user's question of 21:30, JAM's crosshair module (`JDCModeHolstered=0`). It is not the cause. The list
      is short before any press and before any HUD script has run in play, the same setting stands in needs-on,
      where eight of nine starts were clean, and a HUD setting has no way to the store of fact 71. No test is
      spent on it.
    - The cure's form: a small NVSE plugin of this project, `MUAnimList.dll`, with its own source beside
      NVCombat's and its own log `MUAnimList.log` (Claude: the names). It is not a part of `NVCombat.dll`: that
      file stays untouched, and the fault is no subject of NVCombat. It writes no byte of the game's code and
      installs no hook; it calls two functions of the engine.
      - Once in a game run, on the main thread, when the main menu is up: it writes the lists as found for the
        player's folder (`Characters\_Male\IdleAnims`) and for the first-person folder into its log, for each of
        the 12 slots the count and every path (`0x600700`).
      - Then it calls `0x6003C0` on the store and counts again. It repeats the call until two passes in a row
        give the same total and that total is the highest seen, at most 4 passes. It writes every total.
      - After every load it writes the two totals again and the key count of the player's third-person map.
      - `MUAnimList.ini`: `iMode` 0 (off), 1 (the log only) or 2 (the log and the call; the default). Before its
        first call it compares the first bytes of both functions with the image copy's; if they differ it makes
        no call and says so in the log.
    - Why this call. It is the engine's own, and the engine runs it at a menu. It mends the source, so the
      player, every load, every rebuild and every NPC on the skeleton get the whole list, and no 3D is built
      again.
    - Not taken, and why. Adding the lacking files to the player's AnimData: the lists stay short for every NPC
      and for the next rebuild. A hook that makes the first making wait or run twice: it needs the cause. A
      script: no script command reaches the store. An INI key of the game's loading: D26's rule stands.
    - The series L1 (Part 1l; Part 2, "The series of D27"). S-full's lists, `$X` built with the new step `cure`
      beside `probe`, no refresh of D26. Nine starts by script, one load each, the schedule of S-full's starts (X
      at 3.5 s, the stick at 6.5, X held at 9.0), the maps at 2.5 and 11.5 s. A start's map is "whole" when it
      holds every key of K1b 07's map (1081 keys, kept as the reference file). "Short as found" means the
      plugin's total before its first call is below its last total.

    | L1 shows | reading |
    |---|---|
    | in all nine: the map whole, the word "clean", the plugin's last total one and the same number; and the list short as found in at least three of them | The cure holds: without it one start of 36 had a whole map. `cure` stays in `$X`'s build. Next: start A3's rest by hand with `--steps t1,t2,cure`, then T1's verdict. The logs' lists as found go into `MODLOG.md` (where the list stops, in files). |
    | all nine whole and clean, and the list short as found in fewer than three | The plugin's presence moved the fault, so the call is not shown to be the cure. Nine more starts with `iMode` 1. Then "Hand up" with both tables. |
    | a start whose last total is below the highest total of the nine, or whose passes never agree | The second making stops too. "Hand up": the passes and the lists as found name where. |
    | the last total as in the other starts and the map at 2.5 s short | The player's map was made before the call, or does not come from the store. Three more starts with D26's rebuild after the load line (`--refresh 1.0 --candidate 2`). Then "Hand up" with what they show; the final form is the heavy lane's. |
    | the log has no entry for the player's folder at the main menu | The plugin runs before the engine made the entry. The middle lane may move its moment once (fact 72 names the choices). Then "Hand up". |
    | a crash, a start that does not reach the main menu twice in a row, a start the reader calls "part", the first-person map not at 449 keys | The call does harm. `iMode` 0, "Hand up". |

    - The caps: nine counted starts and three rehearsal starts; nine more for the second row; three for the
      fourth. A void start is made again, at most three in a row.
    - After a pass. The cure goes into needs-on in Part 3 as a part of `$X`, with every other passed step; it is
      not put into the played profile ahead of that (the playthrough waits for Part 4). In needs-on the plugin's
      log then answers in every run whether the list was short as found.
    - For the user until the cure is in. As D26 has it, and one line more: a run in which the pistol comes out
      can still lack a rifle's or a heavy weapon's draw. The sign and the way out are the same (the weapon does
      not come out; quit to the desktop and start again).
    - Not decided here: whether the fault is reported, and to whom (the engine's own walk cannot be reported; a
      plugin's patch or MO2's file system can; the user's choice once L1's logs show where the list stops).
      Entries of other skeleton folders (creatures) are made later in play and can be short the same way; the
      plugin's one call at the main menu does not reach them, and nothing on record shows such a case. Reporting
      fact 42's read to xNVSE's authors stays as D23 has it.
D28. **L1 is judged: the call mends the list, and the fault that shortens the first list shortens the call's
    lists too. No walk stops. A finished list loses its older part before the game sorts it into the slots, and
    no line of the engine's own code on that path can do it. The cure stays out of `$X` until one series by
    script (M1) names the kind of fault. The plugin gets a second form that reads every entry of the store and
    takes a pass only when it is whole; M1 runs it as a probe, and L2 tests it as the cure in the same sitting
    when M1 shows no fault of the heap.**
    - The verdict by D27's table (the heavy lane's). Its third and last rows were met in L1 03; "Hand up" and
      the cure out of `$X` were the right steps. What L1 shows and what stands: the player's list was short as
      found in 9 of 9; with a whole list the map is whole and the pistol comes out (9 of 9), so the short list
      is the lock's cause; one call made a whole list in 38 of the 40 makings of the two folders it counted.
      What L1 does not show: the other entries. The call makes every entry of the store again (fact 73), the
      plugin counted two, and a call can cut an entry that was whole (the first-person list in L1 03).
    - The reading, in place of D27's "the making of the list stops" (fact 73). The walk finds every file and
      the list is whole when the walk ends its work. The list is built newest first and sorted into the slots
      from its head, and the sorting ends early at a head that reads as two zeros. The list is one thread's
      local from its first block to its last, and nothing in the engine's code between changes it. So a block of
      the list is changed from outside that code. Three kinds fit (Claude: by exclusion, none seen):
      - a. The heap gives a block out twice. Some code frees a block of 8 bytes twice, and from then on two
        owners hold one block. A list's head begins as two zeros, so a node that is also another list's new
        head ends the sorting cleanly, with no wrong path, as L1's logs have it. The sorting frees the node it
        ended at, which frees a block in use again and keeps the fault alive from one making to the next.
      - b. A writer on another thread zeroes blocks it no longer owns.
      - c. A patch of the trial that the image copy does not hold changes this path (the copy is profile
        `lab`'s; seven small functions of the path are overwritten in it already).
    - Why the kind is asked before the cure goes back. Every list of the engine is made of the same blocks
      (Claude: an inventory, a list of effects, a script's list). If kind a or b holds, the animation lists are
      where the fault was seen and not the only place it can strike, and making the lists again cures the
      symptom that locks the draw and nothing else. needs-on has the short list in one start of nine, so the
      question is about the played profile too.
    - The player's own list is made while the data loads, not at 0x86B1CA (fact 73). What t1 changes at that
      time is not known; D27's "t1 is not the cause and makes the fault the usual case" stands.
    - The plugin's second form (`MUAnimList` version 2; Part 1m item 3). As the first form, and:
      - It reads every entry of the store, not two: the map walked with the engine's own `0x4B9BA0` and
        `0x6B7F20`, the 12 counts of each entry.
      - The rule for the passes. `best` of an entry is its highest total in any reading of the session, the
        reading as found included. A pass is whole when every entry's total equals its `best`. The cure ends
        at the first whole pass in which every entry's `best` has been read at least twice. At `iMaxPasses`
        (12) it ends anyway and writes `whole 0` for every entry below its `best` or whose `best` was read
        once. In the usual case that is two calls, as in L1.
      - Why the first rule failed in L1 03. Pass 3 was whole for both folders (1317 and 512, each read
        before). The rule asked for two equal passes in a row, called again, and pass 4 cut the first-person
        list at the cap. A whole state must not be called away.
      - After every load it reads every entry again and writes each one below its `best` and each new one.
        An entry made later in play (a folder without idle records) has no `best`; it is written and not
        mended.
      - `iMode` 0 off, 1 the log only, 2 the cure, 3 the probe and then the cure.
    - The probe (`iMode` 3; Part 1m item 3). In a start it does, one piece of work in each run of the main
      loop so that the game keeps drawing:
      - From the plugin's load a thread of its own reads the store's map every 10 ms, with guarded reads and
        no call of the engine, and writes when the entries of the two main folders are first seen and with
        which totals (`birth`), and each later change (`change`). It ends before the plugin's first call. It
        answers whether the player's list is short from its first moment and when that moment is.
      - Every entry read at `DeferredInit` and at the main menu.
      - 100 walks of the player's folder alone and 50 of the first-person folder, with the engine's `0xAFE420`
        as `0x447330` calls it, each list counted at its return and then freed as `0x447330` frees its Hurt
        list. A short one is written with its newest and oldest path (`walkshort`). This asks whether the list
        is short when the walk returns.
      - 10 calls of `0x6003C0`, every entry read after each (`pass`, `passshort`): how often a call cuts an
        entry, and which entries.
      - 20 more calls, each followed by the heap test: 4096 blocks of 8 bytes taken with `0x401000`, filled
        with a pattern and kept. Two of them at one address, or one at the address of a node or head that a
        list of the store holds, is kind a seen directly (`dup`). A kept block that no longer holds its
        pattern is kind b (`canary`).
      - The cure by the rule, then the kept blocks freed, but not one named in a `dup` or `canary` line.
    - The series M1 (Part 2, "The series of D28"). Two states, six starts each, by script, no load and no pad:
      S-full's lists (t1), then S-0's (needs-on's own state). A start ends when the log holds `done`.

    | M1 shows | reading | then |
    |---|---|---|
    | a `dup` line in any start | Kind a: the heap gives out a block that is in use. The fault is not the animation lists'. | No L2. "Hand up" with the logs: the heavy lane plans the search for the code that frees twice, with the `dup` test as the measure. |
    | a `canary` line and no `dup` line | Kind b: something writes into blocks it does not own. | No L2. "Hand up". |
    | neither, and `walkshort` lines | The list is short when the walk returns: the loss falls inside the walk's own time. | L2 in the same sitting, then "Hand up" with both. |
    | neither, no `walkshort` in a state's 900 walks, and `passshort` lines | The loss falls after the folder's walk: in the Locomotion or Hurt step of `0x447330` or in `0x5FF950`. | L2, then "Hand up". |
    | neither, no `walkshort` and no `passshort` in a state whose lists were short as found | In that state the fault acts while the data loads and not at the main menu; the `birth` lines say whether the list was short from its first moment. | L2, then "Hand up". |
    | a crash, a start without `done` twice in a row, a `guard` line that is not `ok` | The probe does harm or does not fit the trial's image. | `--mode 0`, "Hand up". |

    - Every row ends at the heavy lane, because the cause is still open after any of them. The rows differ in
      whether the trial may go on meanwhile.
    - The series L2, only by M1's third to fifth rows. As L1 (S-full's lists, nine starts, one load each, L1's
      schedule and maps), with `--mode 2` and the second form.

    | L2 shows | reading |
    |---|---|
    | in all nine: every entry whole at the end, the map whole (the 1081 reference keys), the first-person map at 449 keys, the word "clean" | The second form holds. `cure` stays in `$X` at mode 2. Next: start A3's rest by hand with `--steps t1,t2,cure`, then T1's verdict, while the heavy lane judges M1. |
    | a start with an entry not whole at the end, or that ended at the cap | The rule does not reach a whole state. `--mode 0`, "Hand up". |
    | every entry whole and the map at 2.5 s short, or the word "locked" | The map does not follow the store. "Hand up" (D27's fourth row is not run again). |
    | a crash, a start that does not reach the main menu twice in a row, a start the reader calls "part" | `--mode 0`, "Hand up". |

    - The caps: M1 twelve counted starts and three rehearsal starts; L2 nine. A void start is made again, at
      most three in a row.
    - After L2's first row the cure is in the trial only. It goes into needs-on in Part 3, and Part 3 waits for
      the heavy lane's word on M1.
    - Not taken, and why. More passes under the first rule: L1 03 shows the rule calls a whole state away, and
      two counted folders do not cover what a call changes. A hook that guards the making, or lists that the
      plugin builds itself and writes into the store: both write the game's memory, and neither helps if the
      heap is at fault. A read of kNVSE's and JIP LN's call sites as a step of its own: they walk into lists of
      their own, so only the way they free them could matter; that is one item of Part 1m's read and nothing
      waits for it. A series on the stock profile (does the list's own setup have the fault, without NVCombat
      and the MU mods): it needs a copy of the stock profile with the plugin as its one added mod, and M1's
      kind tells what such a series would have to measure; decided after M1.
    - Not decided here: reporting the fault, and to whom. After M1: kind a or b names a plugin or the engine's
      heap, kind c names a patch.
    - For the user until the cure is in: as D27 has it (the weapon does not come out; quit to the desktop and
      start again).

D29. **M1, L2 and M2 are judged: the cause is the empty test that Stewie's Tweaks 9.70 writes at `0x8256D0`, kind c
    of D28. The remedy is the right test at that address, written by this project's plugin over 9.70's run. The
    cure by calls goes out when two series by script (N1, L3) have shown the fix alone. `bMisc = 0` is the
    fallback, not the first choice. NVCombat's rival stops depending on another mod's bytes (version 38). The
    finding is reported after N1 and a read of Stewie's 10.05, and does not wait for the freeze or the
    episode.**
    - The verdict by D28's tables (the heavy lane's). The fourth row of the first table and the first row of the
      second were met and rightly followed. M2 was outside the plan, the user had allowed extra starts, and it
      is what named the cause. What stands: with the inline at `0x8256D0` standing the player's list was born
      short in 12 of 12 starts of t1's state (M1-full, M2's first form); with `bMisc = 0` it was born whole in 6
      of 6; the mechanism is read (fact 74 d), and a node in the window was seen in a start whose calls cut
      entries (fact 74 e). Kinds a and b are out: no `dup` and no `canary` line in twelve starts. What M2 does
      not show: which function of `bMisc` (it turns the five of one routine off, and the inline of `0x4839C0`
      with them), and whether a call still cuts an entry with the inline off (fact 75 c).
    - Why the cure is not the remedy. It makes the animation lists again and nothing else. The test at
      `0x8256D0` is the list type's own (fact 75), so with the cure in place every other list of the game stays
      open to the same cut for the whole session. The cure's own calls are cut by the fault too (L1 03, M1-full
      05, and M1-0 03, where a call cut the player's whole list to 887 in needs-on's own state). The cure was
      the tool that found the fault. D28's sentence "it goes into needs-on in Part 3" is struck.
    - The fix. `MUAnimList` version 3 (Part 1n) gets the key `bFixEmptyTest`. Where the 11 bytes at `0x8256D0`
      are 9.70's run (`0F 57 C0 66 0F 2F 01 0F 94 C0 C3`) it writes `8B 41 04 0B 01 0F 94 C0 C3 CC CC`: the test
      `item | next == 0`, the run the `lab` image held through the project's first weeks. Any other bytes
      there: no write, and a log line with the bytes. It writes before the data loads (the player's list is
      made there, fact 73), at the first moment after Stewie's own write that xNVSE gives a plugin; Part 1n
      item 1 reads which moment that is (D30: the plugin's PostPostLoad listener, after Stewie's by the DLL's
      file name). It reads the bytes again at every later moment up to the main menu and writes again if 9.70's
      run is back.
    - Why a write to the game's memory now, against D27 and D28. Those kept writes out while the cause was not
      known: a write could have hidden the fault or added one. The cause is now a wrong write of 11 bytes by
      another plugin, and the remedy is those 11 bytes written right, only where exactly that run stands. No
      code that the list's setup left as the engine shipped it is changed. `bFixEmptyTest=0` takes the fix out.
    - Why not `bMisc = 0` first. It is the author's own switch and M2 tested it. But it turns off at least
      five more inlines that no reading faults, it needs an INI file of ours in a folder whose files Stewie
      rewrites during play (M2 01's stop), it changes a value the list sets in every profile, and it turns
      NVCombat's rival off until version 38 is in. It is the fallback if N1 shows that the one function is not
      enough.
    - Why not Stewie's 10.05 in the instance. It would move a core plugin of the list over 17 months of
      versions; the list's INI files are of 9.70's days and the list was tested with 9.70. "No mod is installed
      or updated" stands. An update is the remedy of the list's makers.
    - Series N1 (Part 2, "The series of D29"): six starts by script in M1-full's state, `iMode` 3 as in M1,
      `bFixEmptyTest=1`. It asks whether the one function is the cause. Its control is M1-full without the fix:
      born short in 6 of 6, the same lists, the same build but for the key.

    | N1 shows | reading | then |
    |---|---|---|
    | in all six: `fix postpostload` with `stewie` and `fix written postpostload` (D30), before the first `birth` line, `fix end written`, the player's list born at 1317 and the first-person list at 512, no `passshort` line, `finalall` whole | The one function is the cause and the fix holds. A `nodes` or `walkwindow` line that names a node in the window in such a start shows the fault's place passed without harm; it goes into the report. | L3 in the same sitting. |
    | the fix written in time, and a list born short or a `passshort` line in any start | Another function of `bMisc` has a part, or another cause stands beside this one. | No L3. The build back to `--steps t1,t2,cure --mode 2 --fix 1 --jdc 8 24 6`. "Hand up" with the logs. |
    | the first `fix written` line after a `birth` line or at `DeferredInit` or later, or a `fix again` line | The plugin's listener did not come after Stewie's in that start (D30), or Stewie writes again later. | As the row above. |
    | `fix end other` or `fix end not needed` | The image is not the one that was read. | `--fix 0`, the build back to mode 2. "Hand up". |
    | a crash, a start without `done` twice in a row, a `guard` line that is not `ok` | The plugin does harm or does not fit the trial's image. | As the row above. |

    - Series L3, only by N1's first row: nine starts as L2 (one load each, L2's schedule and maps), with
      `iMode` 1 (the log only: no call that makes a list) and `bFixEmptyTest=1`. It asks whether the fix alone
      brings the pistol out.

    | L3 shows | reading |
    |---|---|
    | in all nine: `fix written postpostload` (D30), both lists whole as found (1317 and 512) at the main menu and after the load, the map whole (the 1081 reference keys), the first-person map at 449 keys, the word "clean" | The fix is the remedy. The build stays `--steps t1,t2,cure --mode 1 --fix 1 --jdc 8 24 6`. Next: start A3's rest by hand, then T1's verdict; Part 3 takes the plugin in this form. No word of the heavy lane is needed. |
    | a list short as found, a short map or the word "locked" in any start | The fix does not cover what the cure covered. The build back to mode 2 with the fix on. "Hand up". |
    | a crash, a start that does not reach the main menu twice in a row, a start the reader calls "part" | `--fix 0`, mode 2. "Hand up". |

    - The caps: N1 six counted starts and two rehearsal starts; L3 nine. A void start is made again, at most
      three in a row.
    - Mode 1 stays through Parts 2 to 4 as the watch: every start's log says whether the fix was written and
      whether both lists were whole. Whether it stays after the first sitting is decided with that sitting's
      read.
    - NVCombat, version 38 (decided here; built outside this plan's parts, after L3 and before Part 3, so that
      the freeze holds the DLL that is released; `docs/publish-order.md`). The rival's readiness no longer asks
      for the bytes at `0x4839C0`. The compare stays as a log line that names what stands there (the bytes as
      read in `lab`, the engine's own, or other). The condition that stays is the walk's own test, form 0x14
      giving the player, which M2 shows passing on the engine's own code. Reason: the plugin never calls that
      function, so its bytes say nothing that the walk's test does not; a fixed run of another mod's code turns
      the part off for every player without that mod (fact 75 d), and would for every player on the day that
      mod changes the run.
    - Reporting. Not before N1: the report should name one function, shown by a patch of that function alone.
      Not before Stewie's 10.05 is read as bytes: by fact 75 a the fault is most likely gone there, and then
      the report is for the list's makers, whose 5.8 ships 9.70 with `bMisc = 1` in every profile. It does not
      wait for the freeze, the page or the episode: the list's players have the fault now, the report's worth
      is its content, and the episode can tell the story after a fix as well as before one. What it needs is
      one public page to point at, a note in the repository. The steps, and the order of everything that is
      published, are in `docs/publish-order.md`. Nothing is posted, pushed or uploaded without the user's yes.
    - kNVSE's thread that walks the archives without their lock (fact 74 a) is not reported. No fault was seen
      from it, and the short list is explained without it.
    - Start A3's rest by hand waits for L3: the series is one sitting with no hand on the machine, and a hand
      test in a state that is replaced the same day would be made twice.
    - For the user until Part 3: needs-on as it stands still has the fault (one start in nine by D26's count).
      If the weapon does not come out: quit to the desktop and start again.

D30. **The moment of the fix is the plugin's own PostPostLoad listener, and the DLL's file name puts that
    listener after Stewie's: the plugin is installed as `zMUAnimList.dll`. Its code does not change. One start
    with the key at 0, the order start, comes before N1: it shows the order with no write made, and that the new
    name leaves the fault as it was.**
    - The verdict (the heavy lane's). The stop of Part 1n item 1 was met and rightly followed, and fact 76
      stands. What it leaves open is smaller than "no moment": the plugin already reads and writes at
      PostPostLoad (fact 77 d), and PostPostLoad is the right message, the last before the data load and the
      one in which Stewie writes. Missing is only the plugin's place among that message's listeners.
    - The order is the names'. xNVSE calls a message's listeners in the order the plugins loaded (fact 76 b).
      In M1-full 01 that order is the order of the lower-cased file names for all 55 DLLs, and all 55 come
      through MO2's file system from the mods' folders (fact 77 a, b). `MUAnimList.dll` loads 35th, Stewie's
      40th.
    - The name: `zMUAnimList.dll`. Against `nvse_stewie_tweaks.dll` the first character decides, a letter
      against a letter, so the result is the same in lower case, in upper case (NTFS's own order, a game folder
      without MO2) and in the linguistic order; no sign or digit stands where the compare is decided. The DLL
      loads last of all, after `zlibUpdate.dll` (fact 77 c), so every other plugin's PostPostLoad handler has
      run when the plugin reads the 11 bytes. Changed: the DLL's file name and nothing else. The plugin's NVSE
      name (`MUAnimList`), `MUAnimList.ini`, `MUAnimList.log`, the version (3) and every line of the log stay.
    - "In time", from here on: the `fix postpostload` line holds the state `stewie`, and the first write is
      `fix written postpostload`. In a start with the watch thread that line also lies before the first `birth`
      line. A first write at `deferredinit` or later is late, whatever the lists show. D29's tables are read
      so; their cells are marked (D30).
    - Why the name and not another way.
      - A hook at the data load. A second kind of write to the game's code, at an address that must first be
        found and that other plugins may patch too. The line of D28 and D29, no hook, stands.
      - `bMisc = 0`. D29's reasons stand. It is the fallback for N1's second row (the one function is not
        enough), not the answer to a question of order.
      - Stewie's own copy of the run changed in its loaded image at PostLoad (the 12 bytes at
        `nvse_stewie_tweaks.dll` + 0xC24E4, fact 76 a), so that Stewie writes the right run itself. It needs no
        order: PostLoad reaches every plugin before any PostPostLoad. Not chosen: a write into another plugin's
        image at an offset of one build is harder to guard and harder to defend in the report than a compare
        and a write at one address of the game, and D29's fix, its log lines and its tables would be made
        again. It is the first candidate if the name fails (the order start's third row). Not read for it:
        whether the copy at 0x10038F18 reads those 12 bytes when it runs, and whether anything else reads them.
      - A write from the plugin's thread once the loader lock is free. It would change code that the main
        thread may be running. Out.
    - What the name costs.
      - The fix depends on a file name: a copy under another name writes late. Every start says so in one
        line (`fix postpostload`), and "Hand up" holds that line.
      - N1's build now differs from its control M1-full in the key and in the DLL's place in the load order.
        The fault needs a node at an address in the window (fact 74 d), and what loads when can move the
        heap. So the control is made once more under the new name: the order start.
    - The order start (Part 1n item 5b; Part 2, "The series of D29"). N1's state with `--fix 0`, by script, no
      load and no pad, before the rehearsal. The plugin writes nothing to the game's memory in it. Read from
      the top, the first row that is met:

    | the order start shows | reading | then |
    |---|---|---|
    | `nvse.log` loads `zMUAnimList.dll` after `nvse_stewie_tweaks.dll` and names no `MUAnimList.dll`; `fix postpostload` with `stewie`; `fix end off`; `guard ok`; `done`; the player's list born below 1317 | The order holds under MO2, and the name leaves the fault as it was. M1-full stays N1's control. | `--fix 1`, the rehearsal (item 6), N1. |
    | the same, but the player's list born at 1317 | Chance, or the name moved the fault. | The order start again, at most three in all. One of them born short: the row above. All three whole: no N1; the build back to `--steps t1,t2,cure --mode 2 --jdc 8 24 6`; "Hand up" with the three logs. |
    | `fix postpostload` with `engine`, or `zMUAnimList.dll` before Stewie's in `nvse.log` | The order is not the names' in this start. | No N1; the build back as above; "Hand up" with the `nvse.log`. |
    | `fix postpostload` with `right` or `other`, or an `nvse.log` that names `MUAnimList.dll` | Something else wrote the address first, or two copies of the plugin ran. The start is not the one that was planned. | As the row above. |
    | a crash, a start without `done` twice in a row, a `guard` line that is not `ok` | The plugin does harm or does not fit the trial's image. | As the row above. |

    - The caps: at most three order starts, a void start made again as D29 has it; N1's and L3's caps stand.
    - What stays of D29: everything else. The 11 bytes, the key, the questions and rows of N1 and L3, mode 1
      as the watch, NVCombat 38, the report and its order. For the report's note (`docs/publish-order.md`,
      A 3): it names the DLL's file name and why it has it. Whether the fix is published as a file of its own,
      under which name and with which moment, is decided with C 2 of that file and not here.
    - Not decided here, and not needed for the trial: whether MO2 gives a merged folder in the order of the
      lower-cased names by design. It is read from this instance's logs (fact 77 a, b); the plugin's own line
      checks it in every start.

## Part 1. The tools, the mod and the trial profile (middle lane; the game and MO2 closed)

Variables for every command, PowerShell from the repository's folder:

```
$M = "C:\Modlists\FNV Wild Card"; $R = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\modern-into-needs-on"
$N = "[NoDelete] MU Hardcore Performance Needs On"; $T = "[NoDelete] MU Needs On Trial"
$X = "[NoDelete] MU Modern Settings"
$F = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\final-needs-on\freeze"
$G = "$M\[NoDelete] Stock New Vegas"; $K = "$env:LOCALAPPDATA\CrashDumps"; $D = (Get-Date -Format yyyyMMdd)
$env:PYTHONPATH = "D:\Projects\universal-modder;D:\Projects\New Vegas Mods\mash-ups\tools"
```

0. M10's version check. `python tools/final_freeze.py verify --mo2 $M --against $F`: "frozen set unchanged".
   `Get-ChildItem -LiteralPath "$M\profiles\$N\saves"` prints nothing; if it holds files the user has started the
   character: stop and ask.
1. `tools/trial_profile.py` and `tools/test_trial_profile.py`, new. The steps are a table in the tool:
   - `t1`: `+` for `[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit`, `[FOMOD] [1k-] [O] [M] [INI] M.U.X.
     Series - Interface Overhaul`, `[1k-] [O] [M] [FOMOD] M.U.X. Series - Weapon Icons`, `[M] [O] Vanilla UI
     Extension`, `[1k] [M] [O] Transparent Power Armor Interface`; `-` for `[MI] The HUD Editor (v2.7.2)`, `[H] [MI]
     Hardcore Needs Rearranged`, `[MI] Condition Meter Icons`, `[MI] [O] Two-Way Compass Fade`, `[MI] Vanilla UI Plus
     - Max Carry Weight Patch`; a new line `+[NoDelete] MU Modern Settings` directly above `+[NoDelete] MU Settings`
     (if MO2 already wrote the name as a `-` line elsewhere, that line is moved there and switched); the two plugin
     lines of D10 in `plugins.txt` and in `loadorder.txt`.
   - `t3`: `+` for `[M] [1k] [INI] [O] B42 Optics`, `[M] [1k-] [O] INI] [FOMOD] B42 Optics NV Patches`, `[M] [1k]
     [INI] [O] B42 Optics - Laser Rifle Rebirth Patch`, `[M] Iron Sights Aligned - Mod Support`; `-` for `PSRO -
     Gesundheit Edition`, `[1k] [O] PSRO - Mod Compatibility Compendium`, `[O] [1k] [FOMOD] PSRO - Peripheral Scope
     Reticle Overhaul`, `[O] WAP Bozar and LMG - Bozar overlay scope`, `DKS and Friends Christine's Sniper`.
   - `t4`: `+` for `Real Time Reflections - NVSE` and `[O] Feminine Sound Variants`. `t5`: `+` for `Enhanced FOV -
     ESPless`. (T2 is a file of `$X`, no list line.)

   Commands: `make` (copies needs-on's profile files but `saves\` and `*.bak-*` into `$M\profiles\$T`, with their
   attributes, and an empty `saves`; refuses when the folder exists), `step <name> --profile <P>`, `undo <name>
   --profile <P>`, `check --profile <P> --base <backup or profile> --steps <names>`. A step keeps the file's line
   ends and encoding, moves no other line, prints every changed line with its number, and writes nothing when a
   line it expects is missing or already in the other state. `check` passes when the three list files equal the
   base's with exactly the named steps' edits and the other profile files have the base's bytes (`archives.txt`,
   `lockedorder.txt` and `initweaks.ini` hashed and not compared, as `mm_copy.py` does; `falloutprefs.ini` by the
   keys of N9).
   Check: the stub test passes (each step applied and undone gives the first bytes back; a missing line stops it;
   `check` names an extra switched line and a moved plugin).
2. `fixes/modern-settings/build.py` with a stub test, in the manner of `fixes/millenia-shop-vendor/`: the files of
   D4 for the steps named (`--steps t1,t2,...`, `--jdc <min> <max> <width>`), into `$M\mods\$X`. Each source's path
   and SHA-256 are written into the tool at the first build; another hash later stops the build. `--status`
   compares the installed files with a fresh build. First build: `--steps t1`.
3. `tools/mm_guard.py`: `restore` gets a way to keep the session's files in a folder instead of a mod (`--keep
   <folder>`), with a stub case. `tools/final_freeze.py` and its stub test: `[NoDelete] MU Modern Settings` joins
   the names whose disabled line MO2 may add to a profile's `modlist.txt` (as the two Modern mods are treated); the
   freeze of today must still read equal.
4. `python tools/trial_profile.py make`, then `step t1 --profile $T`, then `check --profile $T --base $N --steps
   t1`: passed. `python tools/esp_overlap.py --mo2 $M --profile $T --check-masters`: "239 active plugins", "no
   master fault". `python tools/vfs_winners.py --mo2 $M --profile $T --against-profile $N` for `$X` and the five
   interface mods: `$X` wins its three paths; M.U.X. loses only `MUX.ini` (to `$X`) and the two power armor
   textures (to the Transparent mod); nothing of the set loses to another mod.
5. The start save: `C:\Modlists\_backup\20261207-original-before-final\saves\Save 2   Spike  Goodsprings  00 17
   07.fos` and `.nvse` copied to `$M\profiles\$T\saves\FinalStart.fos` and `.nvse`; the `.fos` hash begins
   22C0D8FC6A383E8A.
6. `verify`: "frozen set unchanged". Backup: `C:\Modlists\_backup\$D-trial\profile` (the trial's files).

Not to be touched in Part 1: needs-on's profile folder, `[NoDelete] MU Settings`, any list mod folder.

## Part 1b. The probe (middle lane; the game and MO2 closed)

For D17. `fixes/modern-settings/build.py` gets a step `probe` with a stub case: `NVSE\plugins\scripts\gr_MUProbe.txt`
and its functions under `NVSE\user_defined_functions\MUProbe\` into `$X`, in the manner of `[NoDelete] MU Pad Tap`.
Every variable name carries a prefix (`iMUPR`, `fMUPR`, `rMUPR`): short names made a function fail to compile without a
message in this project before. At every game start the script registers two key handlers, on Scroll Lock (70) and Pause
(197); the middle lane may take two other keys that no control and no mod of the list uses (after start A3 key 2
is F8, 66: Pause never reached the game). Neither handler opens a
menu.

- Key 1 reads. One console line for each value, `MUPR <name> <number>`, and nothing is changed: the seven flags of
  `GetPlayerControlsDisabled`, one call for each (movement, Pip-Boy, fighting, POV, looking, rollover text, sneaking);
  xNVSE's per-mod flags if one of its functions reads them for all mods; `IsControlDisabled` 0, 1, 2, 3, 4, 7 and 12;
  `IsKeyDisabled` 17 and 31; `IsButtonDisabled` 16384 and 4096, and the triggers and the left stick if JIP LN reads
  them; `GetGlobalTimeMultiplier`; `SpeedMult`, `InventoryWeight` and `CarryWeight` of the player; `GetAnimAction`,
  `IsWeaponOut`, the equipped weapon's form, `GetRestrained`, `GetKnockedState`, `GetSitting`, `IsPC1stPerson`,
  `GetController`; the aux variables `*_QSOPN`, `IntDSB`, `*LC` and `*InB` of `Goo1` (Quick Select open; B42 Interact's
  lock and its activation stop; B42 Inject busy) and `_JAMInfoDisable` of the player (JAM's loot list); `GetUIFloat` of
  `HUDMainMenu\visible`, `HUDMainMenu\OX_Toolkit\visible`, `HUDMainMenu\JLM\visible` and `HUDMainMenu\_ACT+Alpha`; the
  player's X and Y.
- Key 2 lifts, one step for each press, and prints `MUPR release <n>` with the player's X and Y: 1 nothing (the position
  alone); 2 `SetGlobalTimeMultiplier 1`; 3 `Player.RestoreAV SpeedMult 999` and `Player.SetSpeedMult`; 4
  `EnablePlayerControls`; 5 `EnableControl` 0 to 27 and `EnableKey` 17, 31, 30, 32; 6 `EnableButton 65535`, both
  triggers, both sticks; 7 `Player.SetRestrained 0`; then it prints `MUPR end`. A step that lifts a lock which is not
  set changes nothing.

A function name the middle lane cannot confirm in xNVSE's or JIP LN's command lists is left out and noted; the read at
rest (start A3, item 1) shows which lines print. Checks: the stub test; `build.py --steps t1,t2,probe --jdc 8 24 6`,
then `--status`: the build; `vfs_winners.py`: `$X` wins its paths and the two new ones are no other mod's;
`trial_profile.py check --steps t1`: passed; `verify`: "frozen set unchanged". `tools/trial_profile.py` gets a step `x`
with a stub case, for start R: only the line `+[NoDelete] MU Modern Settings` directly above `+[NoDelete] MU Settings`,
with `build.py --steps probe` (then `$X` holds the probe alone). `x` and `t1` are never on together.

`tools/script_dump.py <instance> <folder of list files> <out>` writes every script text a profile loads (written for
D17's read, no stub test, reads only): the search for the script that sets a lock runs over its output for the trial's
four list files.

Not to be touched in Part 1b: as in Part 1, and no file of OX Toolkit, M.U.X., Quick Select, Dynamic Controller or MU
Pad Tap.

## Part 1c. The split's tools (middle lane; the game and MO2 closed)

For D18.

1. `fixes/modern-settings/build.py`: step `back` with `--back <groups or paths>` and stub cases. The groups are
   `prefabs` (3 paths), `jdc` (7) and `vui` (30), as `read/winners_if_on.txt` names them (the "DISPLACES" lines of
   M.U.X. Interface Overhaul and of Vanilla UI Extension, without the HUD pair). For each path the source is
   needs-on's winner, found again with `tools/vfs_winners.py` over needs-on's list files; its path and SHA-256 are
   written into the tool at the first build, as for the other sources, and `--status` knows the step. A leg that
   needs one file of t1 or t2 alone (to name a setting) gets a build option for it.
   Check: for the trial with t1, `vfs_winners.py`: `$X` wins every `back` path and each installed file has the hash
   of needs-on's winner; `trial_profile.py check --steps t1`: passed.
2. `tools/trial_profile.py`: step `o` with a stub case (leg O's lines in D18). It stops while t1 or x is on, t1 and
   x stop while it is on, and it refuses needs-on's profile. Check, with `o` applied once and undone again:
   `check --steps o` passed; `esp_overlap.py --check-masters`: "239 active plugins", "no master fault";
   `vfs_winners.py`: the mod that wins `menus\main\hud_main_menu.xml` in that state is written down. Before leg O
   the middle lane reads how OX Toolkit's loader (`OXMain`, `OXINIManager`) treats `MUX.ini`, which the list's INI
   mod holds while M.U.X.'s quests are not loaded; if the loader stops there: "Hand up" before the leg.
3. The probe: a release 8, a draw by script (`Player.SetWeaponOut 1`, the call JAM's sprint makes), and `MUPR end`
   at the ninth press. `check_probe.py` must find the name; if it does not, the release is left out and noted. The
   stub test again.
4. `verify`: "frozen set unchanged".

Not to be touched in Part 1c: as in Part 1b. Steps `back` and `o` are for the legs: Part 3 applies neither, unless
D18's table made a `back` path a cure.

## Part 1d. The probe's trace (middle lane; the game and MO2 closed)

For D19. The probe keeps its two keys and gets a trace that needs no key. Every variable name carries the probe's
prefix, as in Part 1b.

1. At the first game-mode frame after each load, one line: `MUPT load <n>` with the two masks (`controls`,
   `buttons`), `GetController` and the fields below. `<n>` counts the loads of the session from 1.
2. A main-loop callback, game mode only, compares these fields with the last line it printed and prints one line
   when any of them changed: `MUPT <seconds since the load, two decimals> fp <IsPC1stPerson> out <IsWeaponOut> act
   <GetAnimAction> idle <IsIdlePlaying> wpn <the equipped weapon's form, 0 for none> sq <IsButtonPressed 16384> lt
   <the left trigger over half> rt <the right trigger over half> ls <IsButtonPressed 64> mv <IsMoving> clip <the
   rounds in the weapon> jvs <JAM's `JVS.iSprint`> ctl <controls mask> btn <buttons mask>`. The pause between two
   compares is the middle lane's (Claude: every frame is fine, the line prints on a change only).
3. A cap of 3,000 lines for each load (Claude: the number), then one line `MUPT cap`.
4. A function name that cannot be confirmed in xNVSE's or JIP LN's command lists is left out and noted;
   `check_probe.py` gets the new names; the stub test again.
5. Leg K2's build: `build.py --steps probe,back --back prefabs,jdc`, `--status`: the build; `vfs_winners.py`: `$X`
   wins its 10 back paths with needs-on's winners' hashes and holds no file of group `vui`; `trial_profile.py check
   --steps t1`: passed; `verify`: "frozen set unchanged".

Not to be touched in Part 1d: as in Part 1b.

## Part 1e. The probe's two changes and leg G1's build (middle lane; the game and MO2 closed)

For D20. Variable names carry the probe's prefix, as in Part 1b.

1. The trace: every `MUPT` line, the load line too, ends with `x <the player's X, whole units> y <the player's Y>`.
   The two take no part in the test for a change, so a walk prints no line by itself. One field joins the test,
   after `ls`: `kr <IsKeyPressed 19>`, the R key.
2. Key 2 (F8): every press runs the draw by script (`PlayerRef.SetWeaponOut 1`) and prints `MUPR release 8 <x> <y>
   <out>`. Releases 1 to 7, the counter and `MUPR end` go (fact 36).
3. Only when D20's table calls leg S1: `build.py` gets an option that puts a made `Menus\Prefabs\VUIE\settings.xml`
   into `$X`. The source is Vanilla UI Extension's file (its path, size and SHA-256 written into the tool); the
   made file has the numbers of the named values replaced by 0 and no other byte changed. The names come in two
   groups: `outline` (`_VUIE+FontShadow`, `_VUIE+FontOutline`, `_VUIE+ImageOutline`) and `alpha` (`_VUIE+Alpha50`,
   `Alpha100`, `Alpha120`, `Alpha150`, `Alpha180`, `Alpha200`, `Alpha230`, `Alpha240`, `Alpha255`, `PowerArmor`).
   A stub case; `--status` knows the option. Check for a leg that uses it: `vfs_winners.py`: `$X` wins the path.
4. `check_probe.py` (the names of items 1 and 2): all found. `test_build.py`: all passed.
5. Leg G1's build: `build.py --steps probe,back --back prefabs,jdc,Menus\globals.xml`; `--status`: the build;
   `vfs_winners.py`: `$X` wins its 11 back paths with needs-on's winners' hashes, and the 29 other paths of group
   `vui` are Vanilla UI Extension's own; `trial_profile.py check --steps t1`: passed; `verify`: "frozen set
   unchanged".

Not to be touched in Part 1e: as in Part 1b.

## Part 1f. Legs M and C made ready (middle lane; the game and MO2 closed)

For D21. Everything here is done before the user sits down, so that the two starts follow each other.

1. `tools/trial_profile.py`: step `c` with a stub case: `-` for `[O] [INI] Controller Support NVSE`, `[O] [INI]
   Fallout 4 Controller Scheme` and `[NoDelete] MU Pad Tap`. No plugin line. It goes on top of t1 only: it stops
   when t1 is not on, `undo t1` stops while it is on, and it refuses needs-on's profile.
   Check: the stub test passes (applied and undone gives the first bytes back; without t1 it stops).
2. `fixes/modern-settings/build.py`: step `c` with a stub case: a made `Config\Dynamic_Controller_Mod.ini` in `$X`.
   The source is `[NoDelete] MU Pad Tap`'s file (its path, size and SHA-256 written into the tool). In the made
   file `Hold_Active` and every key of `[Buttons]` whose name does not end in `c` or `k` are 0; no other byte
   changes. `--status` knows the step.
   Check: the stub test; a line-by-line compare of the made file with the source shows 9 changed lines (`bLB`,
   `hLB`, `dLB`, `bRB`, `hRB`, `hLS`, `hRS`, `bB`, `Hold_Active`) and nothing else.
   Read once, from the script dump (`tools/script_dump.py`): Dynamic Controller's scripts for LB, RB, circle and
   the two stick clicks call no `DisableButton`, tap or hold when the button's four values and `Hold_Active` are
   0, as `DCMxX` 6 to 8 does for square. A button whose script still acts at 0 is named in the leg's record; the
   leg runs all the same.
3. Leg C's state, applied before the sitting: `step c --profile $T`; `build.py --steps t1,t2,probe,c --jdc 8 24 6`,
   `--status`: the build; `trial_profile.py check --profile $T --base $N --steps t1,c`: passed; `esp_overlap.py
   --check-masters`: "239 active plugins", "no master fault"; `check_probe.py`: all found. `vfs_winners.py` for
   `$X` and for every path the three mods hold, written into `$R\split\C\build\winners.txt`: `$X` wins
   `Config\Dynamic_Controller_Mod.ini`; `NVSE\Plugins\Controller Support.dll` and `.ini`, `Config\MUPadTap.ini`, the
   two `gr_MUPadTap*.txt` and the two functions have no holder; for `Config\EnhancedMovement.ini` and
   `Config\JustMods.ini` the winner before and after the step is written down (a changed winner is a note, not a
   hand-up).
4. `verify`: "frozen set unchanged". `FinalStart`'s write time is set to now directly before leg C's start, not
   here.
5. Leg M's one byte, directly before its start and with MO2 closed: `$M\profiles\[NoDelete] Modern Hardcore
   Performance\falloutprefs.ini` is copied to `$R\split\M\falloutprefs.before.ini` and its SHA-256 and write time
   are written down; then `bDisable360Controller=1` becomes `=0`. Check: the file has the size of before and
   differs from the copy in one byte. After the start, when the user has said "kapattım": the copy goes back over
   the file with its write time, and the SHA-256 is the one written down. This comes before `mm_guard.py restore`
   and is checked again after it.

Not to be touched in Part 1f: as in Part 1b; `Dynamic Controller.esp`'s line in any list file; `lockedorder.txt`;
any file of the Modern copy but the one byte of item 5; the Modern copy's list files and its saves (the start's
new autosaves go to `$R\split\M\written` through the restore).

## Part 1g. Legs P1 to P3 made ready (middle lane; the game and MO2 closed)

For D23. Everything here is done before the user sits down, so that the two starts follow each other.

1. `tools/trial_profile.py`: two steps with stub cases. `p`: `-` for `[NoDelete] MU Pad Tap`, no plugin line. `d`:
   `-` for `[O] [INI] Controller Support NVSE`, no plugin line. `p` goes on top of t1 only and `d` on top of `p`
   only; neither goes with `c` and `c` goes with neither; `undo t1` stops while `p` is on and `undo p` while `d`
   is on. Unlike `c` they are not refused on needs-on's profile: Part 3 applies them when D23's table made a
   cure.
   Check: the stub test passes (each applied and undone gives the first bytes back; `p` without t1 stops, `d`
   without `p` stops, either with `c` on stops).
2. `fixes/modern-settings/build.py`: step `pad` with `--pad <rb|b|rbh>` and stub cases. It puts seven files into
   `$X`. Six are `[NoDelete] MU Pad Tap`'s installed files byte for byte: `Config\MUPadTap.ini`,
   `NVSE\plugins\Controller Support.ini`, `NVSE\plugins\scripts\gr_MUPadTap.txt` and `gr_MUPadTapQS.txt`,
   `NVSE\user_defined_functions\MUPadTap\frame.txt` and `qs_frame.txt` (each source's path, size and SHA-256
   written into the tool at the first build, as for the other sources). The seventh is a made
   `Config\Dynamic_Controller_Mod.ini` from step `c`'s source (MU Pad Tap's file, 1349 bytes, SHA-256
   5E8205CB...) with the named keys at 0 and no other byte changed: `rb`: `bLB`, `hLB`, `dLB`, `bB`; `b`: `bB`;
   `rbh`: `rb`'s four and `Hold_Active`. `--pad` goes with step `pad` and the reverse; `pad` and `c` are never
   built together; `--status` knows the step.
   Check: the stub test; a line-by-line compare of each made file with the source shows 4, 1 and 5 changed lines,
   the ones named; in all three `bRB=2`, `bRBk=100`, `hRB=2`, `hRBk=45` and `Button_Timer=13` stand; the six
   copies have their sources' hashes.
3. Leg P1's state, applied before the sitting: `step p --profile $T`; `build.py --steps t1,t2,probe,pad --pad rb
   --jdc 8 24 6`, `--status`: the build; `trial_profile.py check --profile $T --base $N --steps t1,p`: passed;
   `esp_overlap.py --check-masters`: "239 active plugins", "no master fault"; `check_probe.py`: all found.
   `vfs_winners.py` for `$X` and the three mods of the set, written into `$R\split\P1\build\winners.txt`: `$X`
   wins its seven pad paths; `[O] [INI] Controller Support NVSE` wins `NVSE\plugins\Controller Support.dll`; the
   four files of Fallout 4 Controller Scheme all lose. Another winner on one of these paths: "Hand up" before
   the sitting.
4. The second leg's commands, made ready and not applied. Leg P2: `build.py --steps t1,t2,probe,pad --pad b
   --jdc 8 24 6`. Leg P3: `step d --profile $T`, then `build.py --steps t1,t2,probe,pad --pad rbh --jdc 8 24 6`.
   Both builds are run once now with `--check`, so that a fault shows before the sitting. After the build of the
   leg that runs: `--status`; `check --steps t1,p` (P2) or `--steps t1,p,d` (P3); `vfs_winners.py` into the
   leg's `build\winners.txt` (P3: the DLL has no holder).
5. `verify`: "frozen set unchanged". `FinalStart`'s write time is set to now directly before each start, not
   here.

Not to be touched in Part 1g: as in Part 1b; any file of `[NoDelete] MU Pad Tap`, of Dynamic Controller, of the
DLL's mod and of Fallout 4 Controller Scheme (every change is a file of `$X` or a list line of steps `p` and
`d`); `Dynamic Controller.esp`'s line in any list file; `lockedorder.txt`; the Modern copy.

## Part 1h. Leg H made ready (middle lane; the game and MO2 closed)

For D24. Everything here is done before the user sits down.

1. Two reads, no game. They may go to a subagent on a lighter model; their results are written into this plan as
   facts.
   - xNVSE's source at the tag of 6.3.10 (`nvse/nvse/Commands_Input.cpp`, `GameOSDepend.h`): whether `GetControl`
     and `SetControl` take a gamepad type, its number, the value that unbinds a pad control, and the code
     `GetControl` gives for RB; every place that writes the control flags `IsControlDisabled` reads.
     Check: the two call lines phase d needs are written down with their source lines, or the plan says that
     6.3.10 cannot unbind a pad control. In the second case item 2 leaves the unbind key out and D24's row "d
     not run" holds.
   - The search of fact 51 again. From the command tables of the installed DLLs (as `pad-tap/check_names.py`
     reads them) the short names of the commands facts 21, 27, 29 and 34 searched for; then the dump of the
     trial's lists searched with long and short names. `QuickSelectS` and `MAPMOCallbackConfigSCRIPT` are read
     where they name the mask or Dynamic Controller's values.
     Check: a list of the hits that change one of the four facts, or "none"; any line that writes control 5,
     7, 8, 12, 13, 14, 15, 16 or 27 outside a mod's own short action is named (fact 50's writer). A found
     writer is written down and changes nothing in leg H.
2. The probe (`fixes/modern-settings/probe`), with `check_probe.py` and the checks Part 1d used. Variable names
   keep the `MUPR` prefix (short names fail without a message).
   - The unbind key: at a press, if the probe's unbind is off, it keeps the pad's bind of control 16, unbinds
     it and prints "MUPR unbind on <old> <new>"; if it is on, it binds the kept value and prints "MUPR unbind
     off <value>". `gl_MUProbe.txt` binds a kept value back at every load and switches both keys' states off.
   - The hide key: it switches a state; while the state is on, the trace's frame function calls `DisableButton
     512` in every game-mode frame; switching off calls `EnableButton 512` once. One "MUPR hide on" or "MUPR
     hide off" line at each press.
   - Two keys of the F row that no control and no mod of the trial uses (searched as on 2026-12-13; F8 and
     Scroll Lock stay as they are, F11 is OX Toolkit's).
   - Four trace fields, each printed on change like the others: `hid` and `ubd` (the two states), `p16` (the
     pad's bind of control 16), `vm` (`GetVATSMode`). A field whose command the installed DLLs do not have is
     left out and named in `MODLOG.md`.
   Check: `check_probe.py` finds every file and name; the stub or compile check Part 1d used passes.
3. `fixes/modern-settings/build.py`: `--pad-scripts off`, with a stub case. With step `pad` it leaves MU Pad
   Tap's two `gr_` files and its two function files out of `$X` and keeps the two settings files and the made
   file. Check: the stub test; the built folder has three pad files.
4. Leg H's state, applied before the sitting: the lists are in leg C's state already (`check --steps t1,c`);
   `build.py --steps t1,t2,probe,c --jdc 8 24 6`, `--status`: the build; `esp_overlap.py --check-masters`: "239
   active plugins", "no master fault"; `check_probe.py`: all found; `vfs_winners.py` into
   `$R\split\H\build\winners.txt`, equal to leg C's `winners.txt` but for the probe's files.
5. Leg P4's commands, made ready and not applied: `undo c`, `step p`, `step d`, then `build.py --steps
   t1,t2,probe,pad --pad rbh --pad-scripts off --jdc 8 24 6`, run once now with `--check`. After the build, if
   the leg runs: `--status`; `check --steps t1,p,d`; `vfs_winners.py` into `$R\split\P4\build\winners.txt`.
6. `verify`: "frozen set unchanged".

Done 2026-12-14 evening (middle lane), all checks as named:
- Item 1: xNVSE 6.3.10 cannot unbind a pad control (fact 53), so D24's row "d not run" holds: leg H runs with
  load 2 alone. The search (facts 54 and 55) found no writer of the flags: `ctl` is JIP LN's upside-down read of
  the pad mask. Fact 56 is a find of the same read.
- Item 2: one new key, F7 (65), the hide of RB (`key_hide.txt`; searched free in the dump and in the INI files of
  the 1,077 enabled mods, as F10). No unbind key. Fields `hid` and `vm` (`GetVATSMode`, the base game's); `ubd`
  and `p16` left out (no command). The load line keeps its 19 values (a format string takes at most 20) and is
  followed by `MUPT load <n> hid <h> vm <v>`. `gl_MUProbe.txt` switches the hide off at every load (`MUPR hide off
  at the load` if it was on). `check_probe.py`: all found.
- Item 3: `--pad-scripts on|off`, `PAD_SCRIPTS`; the stub test passes (101 checks); the built folder has three pad
  files.
- Item 4: `$X` = `build.py --steps t1,t2,probe,c --jdc 8 24 6`, `--status` the build; `check --steps t1,c` passed;
  239 active plugins, no master fault; `$R\split\H\build\winners.txt` is leg C's but for one line more,
  `key_hide.txt`, won by `$X`.
- Item 5: leg P4's build with `--check`: the made file (5 changed lines), `MUPadTap.ini`, `Controller
  Support.ini`, no script of MU Pad Tap. Not applied.
- Item 6: "frozen set unchanged".

Not to be touched in Part 1h: as in Part 1g; every file under `pad-tap/`.

## Part 1i. MU Pad Tap's own RB and legs V1 and V2 made ready (middle lane; only after a clean phase d of leg H)

For D24, in a chat of its own after leg H's sitting.

Cannot be built as written (2026-12-14, fact 53): `rb_frame.txt`'s unbind needs `SetControl` with a pad type,
which comes in xNVSE 6.4.6; the installed 6.3.10 has none. Another way to the same unbind is fact 56's file. The
heavy lane chooses after leg H, whatever phase b shows.

Not carried out (D25, 2026-12-14 evening): the hide of RB is not the suspect any more. This part and its two legs
stay written for the case that the series by script puts the set's part back.

1. The own RB, in a new folder `pad-tap/rb/` (the files `$X` gets; `pad-tap/mod` stays the installed mod byte for
   byte): `NVSE\plugins\scripts\gr_MUPadTapRB.txt`, `NVSE\user_defined_functions\MUPadTap\rb_frame.txt`, and a
   `Config\MUPadTap.ini` that is the installed one with a section `[RB]` added (`bOwn` 1, `iTapFrames` 13,
   `iHoldKey` 45). CRLF line ends, as the other scripts.
   - `gr_MUPadTapRB.txt`, at every game start: state in `*_MUPT_RB`: 1 registered; -1 `bOwn` 0; -2
     `JustAssortedMods.esp` not loaded; -3 `bRB` or `hRB` of the winning `Dynamic_Controller_Mod.ini` is not 0
     (two owners of RB); -4 JAM's function (form 00A802) not found; -5 the pad type of item 1 of Part 1h not
     there. It registers `rb_frame.txt` for every game-mode frame, as `gr_MUPadTap.txt` registers `frame.txt`.
   - `rb_frame.txt`: D24's rule. The unbind is one read in every frame and a write only when the control is
     bound. The count is kept in an aux variable; a frame that does not follow the last counted game frame
     drops the count.
   - `pad-tap/model.py` gets the own rule and its checks; `check_names.py` reads the two new texts; both texts
     go through `aim-assist/probe_compile.py`, as `pad-tap/README.md` asks; the README gets the own RB, its
     states, and how the pad's VATS bind is put back by hand when the mod is off (from leg H's after-read:
     whether the bind is kept in a file).
   Check: the model's checks and the name check pass; both texts compile in `probe_compile.py`.
2. `build.py`: `--pad own` and `--pad ownh` with stub cases. Both: the made `Dynamic_Controller_Mod.ini` with
   `bLB`, `hLB`, `dLB`, `bB`, `bRB` and `hRB` at 0 (`ownh`: `Hold_Active` too); `Controller Support.ini` and the
   Quick Select guard's two files byte for byte; the three files of `pad-tap/rb/`; MU Pad Tap's `gr_MUPadTap.txt`
   and `frame.txt` left out. The stop for `bRB` 2 of Part 1g item 2 does not apply to these two values; a made
   file whose `bRB` or `hRB` is not 0 stops the build.
   Check: the stub test; the line compare with the source shows 6 and 7 changed lines, the ones named.
3. Leg V1's state applied (`undo c`, `step p`, the build of D24, `--status`, `check --steps t1,p`, masters,
   `check_probe.py`, winners into `$R\split\V1\build\winners.txt`: `$X` wins its pad paths, the DLL's mod the
   DLL); leg V2's commands made ready and run with `--check`. `verify`.

Not to be touched in Part 1i: as in Part 1g; `pad-tap/mod`.

## Part 1j. The script that makes the starts (middle lane; the game runs only in item 6)

For D25. Folder for everything the script writes: `$R\auto\`.

1. One read, no game. It may go to a subagent on a lighter model; its result is written into this plan as a fact.
   From a script dump of the trial's lists (`tools/script_dump.py`; the dump of leg G2's lists will do): every
   call that starts something later (`CallAfterSeconds`, `CallAfterFrames`, `CallForSeconds`, `CallWhile`,
   `CallWhen`, and a quest's own timer on `GetSecondsPassed`) in `OX Toolkit.esm`, the M.U.X. plugin, CBD Redux,
   Dynamic Controller, both Quick Select plugins and the script runner files of the trial, with its delay, whether
   it runs once in a session or at every load, and what the called function does to the player's weapon,
   controls, animations or event handlers. Long and short command names (fact 55).
   Check: the list in `$R\auto\timers.txt`, with the entries that fall in a session's first 12 s marked; "none" is
   an answer. It changes nothing in the series.
2. The pad. `python -m pip install vgamepad` into the Python the tools run with. With DS4Windows closed and the
   DS4 off (the user's hand; told as "Around every trial start" has it): a script makes one Xbox 360 pad;
   `python -I tools/pad_watch.py rest` reads it at rest; a press of X made by the script is read as button 16384,
   the button the probe's `sq` reads.
   Check: both reads. The package cannot be installed, or XInput does not show the pad as the only one: stop,
   "Hand up".
3. `tools/pad_robot.py` with `tools/test_pad_robot.py` (a stub test, no game). One start, in this order:
   - Before: no `FalloutNV.exe` and no `ModOrganizer.exe`; no `DS4Windows.exe`; one XInput pad, the script's,
     made before MO2 starts and kept to the end of the series; `FinalStart`'s write time set to now; the sizes of
     `ConsoleOut.txt` and of the logs written down.
   - The start: `fnv_drive.py`'s `start` with `$T`.
   - The menus: once the main menu is up, the pad's A until `NVCombat.log` has a new "a load starts" line, at
     most ten presses four seconds apart; then no input. The keys that pass the main menu and the "content no
     longer present" box are found in item 6.
   - The load line: the console's `MUPT load 1` line, or the moment item 6 finds to stand for it. The press time
     of the start (3.5, 7.0 or 12.0 s after it): X for 0.12 s. Three seconds later the left stick forward for
     1.5 s. No earlier than 16 s after the load line: X held for 1.5 s; three seconds later the stick forward
     for 1.5 s; then X once more and three seconds.
   - The memory read (item 4) runs from the load line to the end.
   - The end: the game the script started is ended by its process ID, MO2 is closed, the logs, the new part of
     `ConsoleOut.txt`, the poll and the snapshots go to `$R\auto\<state>\<nn>\`, then `mm_guard.py restore
     --keep` into that folder's `written`.
   - One row in `$R\auto\starts.csv`: state, number, the press time asked and the one made, where the press fell
     against the two lines of fact 59 (from the console's own time stamps), `out` within 3 s, the position
     change in each stick push, `out` after the held X, `out` after the last press, the word (clean, locked,
     part, void).
   Check: the stub test feeds the tool's reader the four traces on record and gets H1 clean with a press between
   the two lines, H2 locked after both, C clean between, P3 locked before both; the row's fields for each.
4. The memory read, in the same tool, with addresses from `plugin/src/engine.h` alone (fact 61) and
   `ReadProcessMemory` as `tools/fnv_mem.py` uses it. A poll 100 times a second into `poll.csv`: the wish byte,
   the weapon-out byte, the anim action, the player's X and Y. Seven snapshots, at 2.5, 5.0, 6.4, 8.2, 9.6, 11.5
   and 15.0 s after the load line: 0x1000 bytes at the player pointer, 0x600 at its process, 0x200 at the
   process's AnimData pointer, each as a file with the three base addresses in its name or beside it.
   A second command, `diff`: for one start, the offsets whose bytes are equal in the snapshots before a given
   time, equal in those after it, and not the same on both sides; for a set of starts, the offsets that are equal
   in all locked starts, equal in all clean starts and not the same in both, for each snapshot time.
   Check: the stub test with made bytes; in item 6 the poll's weapon-out byte follows the trace's `out` within
   0.1 s and every start leaves seven snapshots.
5. The three states' commands, the two that are not applied run with `--check` now:
   - S-c: the lists as they are (`check --steps t1,c`); `build.py --steps t1,t2,probe,c --jdc 8 24 6`.
   - S-full: `undo c`; `build.py --steps t1,t2,probe --jdc 8 24 6`; `check --steps t1`.
   - S-0: `undo t1`, `step x`; `build.py --steps probe`; `check --steps x`.
   Each with `--status`: the build; `check_probe.py`: all found; `esp_overlap.py --check-masters` where plugin
   lines changed: "239 active plugins", "no master fault".
6. The rehearsal, in S-c's state: at most four starts, looked at through `fnv_drive.py`'s pictures. It finds the
   keys that pass the two menus, how late a line reaches `ConsoleOut.txt` (if later than 0.3 s, the load line
   is taken from `NVCombat.log`'s "state reset" line or from the memory read, with the offset measured here),
   and it shows the press landing within 0.7 s of the time asked. A rehearsal start that ran its whole sequence
   with the press inside its window counts as a start of S-c.
   Check: one start runs from MO2's start to the row in `starts.csv` with no hand. Not reached in four starts:
   stop, "Hand up" with the pictures.
7. `verify`: "frozen set unchanged".

Not to be touched in Part 1j: as in Part 1g; `NVCombat.ini` and every file of `[NoDelete] MU NVCombat`;
DS4Windows and its files (the user closes it and starts it again); nothing is installed or changed under
`C:\Modlists` but through the tools of Parts 1 to 1h.

## Part 1k. The maps, the refresh and the two series' tools (middle lane; the game runs only in item 6)

For D26. Folders: `$R\auto\K1\` and `$R\auto\K2\`. "The refresh" is the call that makes the game read the
player's animations again; "the maps" are the two sequence maps of the player (AnimData + 0xDC of the AnimData at
process + 0x1C0 and of the one at player + 0x690).

1. One read, no game. It may go to a subagent on a lighter model; its result is written into this plan as fact
   69.
   - a. JIP LN's source (`main`): the command `RefreshAnimData`: what it calls in the engine, whether it takes
     the player, whether it acts on the first-person AnimData as well as on the third-person one, what it needs
     (a weapon out or not, a menu closed). The layout of `NiTPtrMap` / `NiTMapBase` as that source has it (bucket
     count, bucket array, item count, an item's key and value), for item 2.
   - b. kNVSE's source at the installed version (37, `nvse.log`): what `kNVSEReset` does; whether kNVSE keeps for
     a session the result of an animation it did not find or could not load.
   - c. Only if a and b leave it open, from the exe with the anchors of `plugin/src/engine.h` (the wish byte, the
     store of -1 at 0x8FE64B, the getter at 0x8DA230): the conditions between wish 1 and the start of the equip
     action, and which group of which AnimData each asks for.
   Check: fact 69 holds each answer or "not found", and the candidates for the refresh in an order, at most two.
   No candidate that takes the player: stop, "Hand up".
2. The memory read gets the maps (`tools/pad_robot.py`, `tools/test_pad_robot.py`). At each snapshot time, for
   both AnimData: the map's item count and every key, into `maps.csv` (time, which AnimData, count, the keys in
   hex, sorted). The snapshot times become a list the state names. `diff` gets `--maps`: for two sets of starts
   and each snapshot time, the keys every clean start holds and no locked start holds, and the reverse.
   Check: the stub test with made bytes (a map of three buckets, one of them a chain of two).
3. The probe gets the refresh (`fixes/modern-settings/probe`, `build.py`, `test_build.py`, `check_probe.py`).
   `build.py --refresh <seconds>`: after every load line the probe calls the first candidate of fact 69 on the
   player, that many seconds of game time later, and prints `MUPR refresh <load number> <result>`. `--reload
   <seconds>`: once in a session, that many seconds after the first load line, the probe loads the save
   `FinalStart` again (`con_LoadGame`, fact 69; if the installed xNVSE has no such call the item says so, K2's starts 7 to 9
   run as starts 1 to 6, and the second load is left to Part 3 item 6). `--candidate 2` takes fact 69's second
   call. Without these options the probe's files are byte for byte as before. `--status` names the values.
   Check: `test_build.py`; `check_probe.py`: all found.
4. `pad_robot.py`: the states `K1` and `K2`, each with its schedule and its row; the reader learns the `MUPR
   refresh` line and a second load line.
   - K1, from the load line: X 0.12 s at 3.5; the stick forward 1.5 s at 6.5; X held 1.5 s at 9.0; the probe's
     refresh at 12.0; X 0.12 s at 15.0; the stick 1.5 s at 18.0; X held 1.5 s at 21.0; the end at 24.0. Snapshots
     with the maps at 2.5, 11.5, 13.5 and 19.5 s. The row: the word from the first press as in D25; the time of
     the refresh line; `out` after the press at 15.0 (seconds, empty if none in 3 s); the move in the push at
     18.0; the second word: "cured" (locked, then `out` in 3 s and a move), "not cured" (locked, no `out`),
     "still clean" (clean, then `out` in 3 s), "harmed" (clean, then no `out`).
   - K2, from each load line: the probe's refresh at 1.0; X at 3.5; the stick at 6.5; X held at 9.0; the stick
     at 12.5; X at 14.5; the end at 17.5. In starts 7 to 9 the probe's load at 18.0 after the first load line,
     then the same sequence from the second load line. Snapshots with the maps at 0.5, 2.5 and 11.5 s after each
     load line. The row: the word of each load; the times of the refresh lines.
   Check: the stub test reads made traces of a cured start, a start not cured, a clean start, a harmed start
   and a start with two loads, and gives each its row.
5. K1's state: `trial_profile.py undo c` (the controller set back, D26); `build.py --steps t1,t2,probe --jdc 8 24
   6 --refresh 12.0`; `--status`: the build; `check --steps t1`; `check_probe.py`: all found; `esp_overlap.py
   --check-masters`: "239 active plugins", "no master fault". K2's state: the same lists; `--refresh 1.0` for
   starts 1 to 6, `--refresh 1.0 --reload 18.0` for starts 7 to 9, each with `--status` and `check_probe.py`.
6. The rehearsal in K1's state, at most three starts: the `MUPR refresh` line comes 12.0 s after the load line,
   0.2 s either way; `maps.csv` holds a count above 0 for both AnimData at 2.5 s and keys that are group IDs
   (0x0000 among them, as `animGroupIDs[0]` has it); the press at 15.0 s lands within 0.1 s. A rehearsal start
   that ran whole counts as a start of K1.
   Check: one whole start with no hand. A count of 0, keys that are no group IDs, or no refresh line in three
   starts: stop, "Hand up" with the start's folder.
7. `verify`: "frozen set unchanged".

Not to be touched in Part 1k: as in Part 1j; every file of JIP LN and of kNVSE; the three INI files of any
profile; the refresh stands only in the probe's files of `$X`.

## Part 1l. The cure's plugin and series L1's tools (middle lane; the game runs only in item 6)

For D27. Folder: `$R\auto\L1\`. "The store" is the map at `0x11CB6A0` (fact 71); "the call" is `0x6003C0`; "the
plugin" is `MUAnimList.dll`.

1. One read, no game. It may go to a subagent on a lighter model; its result is written into this plan as fact
   72.
   - a. `0x86A850` and `0x95EE80`: do they run before the main menu, and on which thread. Which message of xNVSE
     reaches a plugin after them and before any save is loaded (`DeferredInit`, the first `MainGameLoop` with the
     start menu open, or another): the plugin's moment, with one second choice.
   - b. `0x6003C0` and `0x600700` from the image: the arguments, the way each returns, and the first 8 bytes of
     each (the plugin's guard). The layout of a slot's list (a node's item and next) as `0x447850` reads it.
   - c. `0xAF7060` and the rest of `0x5AE3D0`: in which order the loose files and the archives' files enter a
     list, and whether either walk can end early.
   - d. Whose patch the 10 no-operation bytes at 0x7D6AA3 are (a search of the list's DLLs for that address),
     and whether a loaded DLL patches the start of `0x600170`, `0x447330`, `0xAFE420`, `0xB01930`, `0xAF6BA0`,
     `0x5FF950` or `0x6003C0` (a jump at a function's start in the image; `fnv_mem.py who` names the module).
   - e. A table for laying the logs against, `$R\auto\kf_sources.csv`: every KF file the game can see in
     `meshes\characters\_male` and in its `locomotion` and `locomotion\hurt`, with its source (loose: the winning
     mod of the trial's `modlist.txt`; archive: the archive's name and the file's place in the folder's records).
   Check: fact 72 holds each answer or "not found". Stop, "Hand up": the call takes an argument the read cannot
   name, or a plugin patches the call or `0x600700`.
2. The plugin (source beside NVCombat's under `plugin\`, its own build target; `NVCombat.dll`'s sources and build
   output are not changed). What it does is D27's; what it must hold:
   - It loads only in the game's 1.4.0.525 runtime and not in the editor, as NVCombat does.
   - The guard of D27 before the first call. No write to the game's memory and no hook.
   - The log lines, one kind each: `found <key> <total> <the 12 counts>`, `path <key> <slot> <path>` for every
     path as found, `pass <n> <key> <total>`, `final <key> <total> <whole 1 or 0>` (`whole` 1 when two passes in
     a row agreed on the highest total), `load <n> <key> <total> map3 <count>`, `guard <ok or the bytes found>`.
   - The rule for the passes is a pure function with a unit test (a row of totals in, "go on", "done" or "gave
     up" out): `plugin\test`.
   Check: the unit test; the build; `nvse.log` of item 6 names the plugin.
3. `fixes/modern-settings/build.py`, `test_build.py`: the step `cure` puts `NVSE\plugins\MUAnimList.dll` and
   `MUAnimList.ini` (`iMode=2`, `iMaxPasses=4`) into `$X`; `--mode <0, 1 or 2>` writes the key. Without the step
   `$X` is byte for byte as before. `--status` names the step and the mode.
   Check: `test_build.py`.
4. `tools/pad_robot.py`, `tools/test_pad_robot.py`: the state `L1`. S-full's schedule and marks; the maps at 2.5
   and 11.5 s; `MUAnimList.log` kept in the start's folder with the other logs. The reference file
   `$R\auto\ref_keys_3rd.txt` (K1b 07's third-person keys at 2.5 s, 1081) and `ref_keys_1st.txt` (449). The row:
   the word as in D25; `keys3` and `keys1`; `whole` (every reference key held); the plugin's `found`, the `pass`
   totals, `final` and its `whole`, and `map3` of the load line; `short_as_found` (`found` below `final`).
   `diff --maps` as it is.
   Check: the stub test reads made logs of a start short as found and mended, of a start whole as found, of a
   start whose passes do not agree, and of a start without the plugin's lines, and gives each its row.
5. L1's state: the lists with step `t1` alone (S-full's, byte for byte); `build.py --steps t1,t2,probe,cure --jdc 8
   24 6`; `--status`: the build, mode 2, "installed refresh: none"; `check --steps t1`; `check_probe.py`: all
   found; `esp_overlap.py --check-masters`: "239 active plugins", "no master fault".
6. The rehearsal, at most three starts: `nvse.log` names the plugin and no message box comes; `MUAnimList.log`
   holds a `guard ok` line, a `found` line with a total above 0 for both keys, at least two `pass` lines, a
   `final` line and one `load` line; the first-person map holds 449 keys. A rehearsal start that ran whole counts
   as a start of L1.
   Check: one whole start with no hand. No `found` line in three starts, or a `guard` line that is not `ok`:
   stop, "Hand up" with the start's folder.
7. `verify`: "frozen set unchanged".

Not to be touched in Part 1l: as in Part 1k; `NVCombat.dll` and every file of `[NoDelete] MU NVCombat`; every file
of JIP LN, kNVSE and xNVSE; the game's code (the plugin writes none); MO2's and its file system's settings. The
plugin stands only in `$X`.

## Part 1m. The plugin's second form, the probe and the tools of M1 and L2 (middle lane; the game runs in items 2 and 7)

For D28. Folders: `$R\auto\M1\`, `$R\auto\L2\`. "The store", "the call" and "the plugin" as in Part 1l; "the
walk" is `0xAFE420`.

1. Reads, no game. They may go to a subagent on a lighter model; the result is written into this plan as fact
   74.
   - a. kNVSE at 5630d5b and JIP LN at 5a30ac4: every call of `0xAFE420` and of `0xAF6BA0`: when it runs (which
     xNVSE message or hook), on which thread, with which list, and how the list and its paths are freed
     afterwards, each free named. A node or a path freed twice, or freed with another allocator than the
     game's, is the finding.
   - b. Whose the seven overwritten functions of fact 73 are: the byte runs `8B 51 04 85 D2 74 18 8B 02 89 01`
     (`0x63F7B0`) and `8B 41 04 0B 01 0F 94 C0 C3` (`0x8256D0`) searched in the DLL files the trial loads; the
     DLL named; from its source or its strings, whether it changes other functions of lists or of the heap.
   - c. xNVSE 6.3.10's source: where `DeferredInit` is sent (the first run of the main loop hook, or earlier).
   - d. After item 2's image: the bytes of these functions in the trial's image against the `lab` image, every
     differing run with the module its new target lies in (`who`): `0x447330` to `0x447943`, `0xAFE420` to
     `0xAFE588`, `0xB01930` to `0xB01AE4`, `0xAF6BA0` to `0xAF6E40`, `0xAF7060` to `0xAF73F0`, `0x5AE3D0` to
     `0x5AE48A`, `0x5FF950` to `0x5FFAE9`, `0x5F38D0` to `0x5F3A10`, `0x600170` to `0x6004EC`, `0x6004F0` to
     `0x60055D`, `0x5FEDB0` to `0x5FEF91`, the first 0x200 bytes of `0xAA3E40` and of `0xAA4060`, and the seven
     of fact 73.
   Check: fact 74 holds each answer or "not found". No stop here: a finding in a or d goes into the report
   beside M1's.
2. The trial's image. `tools/fnv_mem.py dump` learns a folder argument; the `lab` image stays where it is. One
   start by script in t1's state as the trial stands (no plugin), the dump taken at the main menu, the game
   ended by its process ID as the series end it. Around it: as "The series of D28" has it.
   Check: `fnv_mem.py func 0x6003C0` on the new image prints the function.
3. The plugin, version 2 (`plugin\src\animlist.cpp`, `plugin\src\animlist_rule.h`, `plugin\test\test_animlist.cpp`,
   its own build target; `NVCombat.dll`'s sources and build output are not changed). D28 says what it does;
   what it must hold:
   - The guard, before the first call, for every engine function it calls: the first 8 bytes as item 2's image
     has them. Modes 1 and 2: `0x6003C0`, `0x600700`, `0x4B9BA0`, `0x6B7F20`. Mode 3 also: `0xAFE420`,
     `0x401000`, `0x401030`, `0x63F7B0`, `0x4702F0`. A mismatch: no call, the `guard` line with the bytes.
   - The calls: `0x4B9BA0` `__thiscall(store)`, returns the first position or 0; `0x6B7F20`
     `__thiscall(store, &position, &key, &entry)`; `0xAFE420` `__cdecl(pattern, key, 1, 0)` with the pattern
     `Data\Meshes\<folder>\*.KF` and the key `<folder>\IdleAnims`, returns a list or 0; a list is freed as at
     0x447763: while item or next is set, `0x401030(item)` (`__cdecl`) and `0x63F7B0` (`__thiscall(list)`),
     then `0x4702F0` (`__thiscall(list, 1)`); `0x401000` `__cdecl(8)`.
   - The rule of D28 as a pure function with a unit test. Cases at least: L1 03's totals (968 and 512 as
     found; 1317 512, 1292 512, 1317 512) give "done" after pass 3; a start whole as found gives "done" after
     pass 1 only if pass 1 equals the reading as found in every entry, else it goes on; twelve passes that
     never agree give "gave up" with the entries named.
   - The log lines of the first form, and: `entries <where> <count>`, `entry <where> <key> <total>` (`where`:
     `init`, `menu`, `load <n>`; after a load only the entries below their `best` and the new ones),
     `passshort <n> <key> <total> <best>`, `final <key> <total> <whole>` for every entry that is not whole and
     for the two main folders always, `finalall <entries> <whole>`, and in mode 3 `birth <key> <seconds>
     <total>`, `change <key> <seconds> <total>`, `walk <i> <key> <count> <ms>`, `walkshort <i> <key> <count>
     newest <path> oldest <path>`, `dup <n> self <address>`, `dup <n> list <address> <key> <slot>`, `canary <n>
     <address> <the 8 bytes>`, `kept <address>`, `done`.
   - The thread of mode 3: started at the plugin's load, only in mode 3; guarded raw reads of the map (fact
     73's layout) and of the two entries' slot lists; no call of the engine and no block of the game's heap;
     the log written under a lock; it has ended before the plugin's first call at the main menu. `bWatch=0`
     in the INI file switches it off.
   - Mode 3 does one piece of work (one walk, one call with its reading and test) in each `MainGameLoop`
     message. Mode 2 does its passes in one message, as the first form.
   - For the `dup` test the store's lists are read after the 4096 blocks are taken. For the `canary` test
     each kept block holds its own address and index.
   - No hook. No write to the game's memory but what the called functions do and the pattern in the plugin's
     own blocks.
   Check: the unit test; the build clean at /W4.
4. `fixes/modern-settings/build.py`, `test_build.py`: `--mode` takes 0 to 3; `MUAnimList.ini` gets
   `iMaxPasses=12` and `bWatch=1`. Without the step `cure`, `$X` is byte for byte as before.
   Check: `test_build.py`.
5. `tools/pad_robot.py`, `tools/test_pad_robot.py`:
   - The states `M1-full` and `M1-0`: no load and no pad. A start ends when `MUAnimList.log` holds `done`, or
     240 s after the main menu, and is ended by its process ID. The row: the counts of `dup`, `canary`,
     `walkshort` and `passshort` lines; for the two main folders the `birth` time and total, the total at
     `init` and as found, and how many of the 30 passes were below `best`; the entry count; `finalall`; the
     seconds from the main menu to `done`. A start without `done` is "part".
   - The state `L2`: L1's schedule, marks, maps and row, with `finalall` and the pass count in place of the
     first form's fields; `whole` as in L1.
   Check: the stub test reads made logs of a start with a `dup` line, of one with `walkshort` lines, of one
   with only `passshort` lines, of one without `done`, and of an L2 start that ended at the cap, and gives
   each its row.
6. The states. M1-full: the lists with step `t1` alone (S-full's, byte for byte); `build.py --steps
   t1,t2,probe,cure --mode 3 --jdc 8 24 6`. M1-0: `undo t1`, `step x` (S-0's lists, Part 1j item 5);
   `build.py --steps probe,cure --mode 3`. L2: M1-full's lists; `build.py --steps t1,t2,probe,cure --mode 2
   --jdc 8 24 6`. For each: `--status` names the build and the mode; `check` with the state's steps;
   `check_probe.py`: all found; `esp_overlap.py --check-masters`: "239 active plugins", "no master fault".
7. The rehearsal in M1-full, at most three starts: `nvse.log` names the plugin and no message box comes; the
   log holds `guard ok`, a `birth` line for both main folders (or the note that the entry stood before the
   thread's first reading), `entries` at `init` and `menu`, 150 `walk` lines, 30 `pass` lines, `finalall`
   and `done`; the seconds from the main menu to `done` written down. A rehearsal start that ran whole counts
   as a start of M1.
   Check: one whole start with no hand. A crash in the plugin's thread: `bWatch=0` once, and M1 runs without
   `birth` lines. No `done` in three starts, or a `guard` line that is not `ok`: stop, "Hand up" with the
   start's folder.
8. `verify`: "frozen set unchanged".

Not to be touched in Part 1m: as in Part 1l. The plugin's thread reads only. The `lab` image is not written
over.

## Part 1n. The fix, the plugin's third form and the tools of N1 and L3 (middle lane; the game runs in item 6)

For D29. Folders: `$R\auto\N1\`, `$R\auto\L3\`. "The fix" is the write at `0x8256D0`; "9.70's run" and "the right
run" are the two runs of 11 bytes that D29 names.

1. Reads, no game. They may go to a subagent on a lighter model; the result is written into this plan as fact
   76.
   - a. The list's `nvse_stewie_tweaks.dll` with its PDB: the chain of calls from the DLL's entries
     (`NVSEPlugin_Load`, its message handler with the message numbers it acts on, any hook it sets on the
     game's start) down to the routine at 0x10038A60, and the same for the code that writes `0x4839C0`.
     Wanted: at which moment 9.70's run is written, and whether anything writes it a second time.
   - b. xNVSE 6.3.10's source: the messages a plugin gets before the data loads, in their order, and whether
     `PostLoad` and `PostPostLoad` reach every plugin after all `NVSEPlugin_Load` calls.
   - c. The callers of `0x8256D0` in the trial's image, counted, ten of them named by their function
     (`fnv_mem.py` on `mem-trial`). For the report, not for the build.
   Check: fact 76 holds each answer or "not found". Stop, "Hand up": a shows that the write comes after the
   last message of b and before the data loads. Then the plugin has no moment, and the heavy lane names one.
   Done 2026-12-15 evening; the stop was met and D30 names the moment (items 5a and 5b).
2. The plugin, version 3 (`plugin\src\animlist.cpp`, `plugin\src\animlist_rule.h`, `plugin\test\test_animlist.cpp`,
   its own build target; `NVCombat.dll`'s sources and build output are not changed):
   - The key `bFixEmptyTest` (0 or 1) in `MUAnimList.ini`, read at the plugin's load, apart from `iMode`: the
     fix works in every mode, mode 0 included.
   - At the plugin's load, at `PostLoad`, at `PostPostLoad`, at `DeferredInit` and at the main menu it reads
     the 11 bytes and writes one line with the log's seconds: `fix <when> <state> <the 11 bytes>`. `<state>`:
     `stewie` (9.70's run), `right` (the right run), `engine` (the first 8 bytes are `55 8B EC 83 EC 08 89
     4D`), `other`.
   - With the key at 1 and the state `stewie` it writes the right run (the page made writable, the 11 bytes,
     the instruction cache flushed, the page's protection back), reads it back and writes `fix written
     <when>`. A second write in one start is `fix again <when>`.
   - At the main menu one line ends it: `fix end written` (a write was made and the right run stands), `fix
     end not needed` (no write, and `right` or `engine` stands), `fix end off` (the key is 0), `fix end other`
     (anything else; nothing is written over bytes that are not 9.70's run).
   - The choice is a pure function over a buffer, with host cases: 9.70's run gives the right run; the right
     run, the engine's own bytes and a run that differs from 9.70's in one byte stay as they are.
   - The guard takes both 9.70's run and the right run at `0x8256D0`; the rest as version 2.
   - Everything else as version 2. No hook. No other write to the game's memory.
   Check: the unit tests; the build clean at /W4.
3. `fixes/modern-settings/build.py`, `test_build.py`: `--fix 0|1` writes `bFixEmptyTest`; without the flag the
   INI holds 0. `--status` names the key's value. Without the step `cure`, `$X` is byte for byte as before.
   Check: `test_build.py`.
4. `tools/pad_robot.py`, `tools/test_pad_robot.py`:
   - The state `N1`: as `M1-full`. The row also holds: the `fix` state at each of the five moments, the
     seconds of `fix written`, the counts of `fix again` lines, the `fix end` word, whether `fix written` lies
     before the first `birth` line, and the counts of `nodes` and `walkwindow` lines that name a node in the
     window, with the lowest address.
   - The state `L3`: as `L2` with `iMode` 1. The row: the `fix` fields, both lists' totals at the main menu
     and after the load, the two maps' key counts, the word.
   Check: the stub test reads made logs of a start with the fix in time and whole lists, of one with a list
   born short, of one whose `fix written` comes after a `birth` line, of one with `fix end other`, and gives
   each its row.
5. The states. N1: M1-full's lists; `build.py --steps t1,t2,probe,cure --mode 3 --fix 1 --jdc 8 24 6`. L3: the
   same lists; `build.py --steps t1,t2,probe,cure --mode 1 --fix 1 --jdc 8 24 6`. For each: `--status` names
   the build, the mode and the key; `check` with the state's steps; `check_probe.py`: all found;
   `esp_overlap.py --check-masters`: "239 active plugins", "no master fault".
5a. The name (D30; no game). The plugin's code is not changed but for the comments that name the DLL's file.
   - `plugin\build_animlist.cmd`: the DLL is linked and staged as `zMUAnimList.dll`
     (`plugin\dist\MUAnimList\NVSE\Plugins\zMUAnimList.dll`); the script deletes the staged `MUAnimList.dll` of
     before. One comment line gives the reason: xNVSE calls a message's listeners in load order, and the name
     sorts after `nvse_stewie_tweaks.dll` (D30).
   - `fixes/modern-settings/build.py`, `test_build.py`: the step `cure` installs
     `NVSE\Plugins\zMUAnimList.dll` and `NVSE\Plugins\MUAnimList.ini`. A `NVSE\Plugins\MUAnimList.dll` in `$X`
     is not of the build: `--status` names it and an install removes it. The build's lines and `--status` name
     the new file.
   - `tools/pad_robot.py`, `tools/test_pad_robot.py`: `CURE_DLL` is the new name, and `CURE_INI` is named by
     itself, `MUAnimList.ini` (fact 77 e). Before a start of a state with the plugin: stop when a
     `MUAnimList.dll` stands in `$X`. The state `N1-order`: as `N1` with `bFixEmptyTest` 0, its folders under
     `$R\auto\N1\order\`, and `off` in place of `written` as the `fix end` word that lets the script go on. The
     rows of `N1`, `N1-order` and `L3` get the field `nvse_order`: 1 when the start's `nvse.log` loads
     `zMUAnimList.dll` after `nvse_stewie_tweaks.dll` and names no `MUAnimList.dll`, else 0.
   Check: `build_animlist.cmd` runs clean, its host test passes and `dumpbin` names the two exports;
   `test_build.py` and `test_pad_robot.py` pass, with a case each for the old name in `$X` (`--status` 1 with
   the name, gone after an install; the stop before a start), for `nvse_order` 1 and 0 from two made `nvse.log`
   files, and for a row of `N1-order`. Then the trial's build again (`build.py --steps t1,t2,cure --mode 2
   --jdc 8 24 6`): `--status` names `zMUAnimList.dll` and no file that is not of the build, and no
   `MUAnimList.dll` stands in an `NVSE\Plugins` folder under `$M\mods` or `$M\overwrite`.
   Done 2026-12-15 evening; every check met (`MODLOG.md`, its entry). The tools stop on the old name in every
   state, not only in a state with the plugin: in a state without it the old file would be a plugin where none
   belongs.
5b. Done 2026-12-15 evening: one order start, D30's first row (`MODLOG.md`, its entry). The order start (D30;
   the game runs, by script, no hand). The state `N1-order`: N1's lists, `build.py
   --steps t1,t2,probe,cure --mode 3 --fix 0 --jdc 8 24 6`, item 5's checks for it. One start, as a start of
   N1, around it as "The series of D28" has it. Then D30's table, the first row that is met from the top;
   at most three such starts. After its first row: `build.py --steps t1,t2,probe,cure --mode 3 --fix 1 --jdc
   8 24 6`, item 5's checks for N1 again, then item 6.
   Check: the row of D30's table that was met, written into `MODLOG.md` with the start's `fix` lines in full,
   the `birth` lines' totals and the two lines of `nvse.log` that load `nvse_stewie_tweaks.dll` and
   `zMUAnimList.dll`. Every row but the first: stop as the row says.
6. Done 2026-12-15 evening: one rehearsal start, whole, counted as N1 01; item 7 met after the series
   (`MODLOG.md`, its entry). The rehearsal in N1's state, at most two starts: `nvse.log` names the plugin and no message box comes; the
   log holds the five `fix` lines, `fix postpostload` with `stewie` and `fix written postpostload` before the
   first `birth` line (D30), `fix end written`, `guard ok`, the `birth` lines, 150 `walk`
   lines, 30 `pass` lines, `finalall` and `done`. A rehearsal start that ran whole counts as a start of N1.
   Check: one whole start with no hand. `fix end other`, a `guard` line that is not `ok`, or no `done` in two
   starts: stop, `--fix 0`, "Hand up" with the start's folder.
7. `verify`: "frozen set unchanged".

Not to be touched in Part 1n: as in Part 1m. The fix writes the 11 bytes at `0x8256D0` and nothing else. No
file of Stewie's Tweaks and no `nvse_stewie_tweaks.ini` is changed, and none is copied into `$X`. For D30: the
plugin's code, its NVSE name, the names `MUAnimList.ini` and `MUAnimList.log`, and the file name of every other
plugin's DLL.

## Around every trial start

Before, with the game and MO2 closed: the "Before" list of Part N-C in `docs/final-pass-needs-on.md` with `$T` in
place of the needs-on profile (no ollama, RTSS and Steam running, the pad off by decision 11 of
`docs/final-pass.md`, `FinalStart`'s write time set to now, `verify`: "frozen set unchanged"), then `python
tools/mm_guard.py snap --mo2 $M --profile $T --out $R\<step>\snap`, and the newest three files of the three crash
folders written down. The user is told in Turkish: MO2's profile box on `[NoDelete] MU Needs On Trial`; CONTINUE,
Yes on the "content no longer present" dialog; "hazır"; no window switch until a cue; no setting changed in an
in-game settings menu; quit from the pause menu at the cue; then the box back on needs-on, MO2 closed, "kapattım".
At "hazır" the heap watch runs as in N-C. (In `docs/modern-mode-repair.md` the name `$X` is the Modern profile; here
it is the new mod, and the profile of every command is `$T`.)

After "kapattım": items 1, 3, 4 and 6 of "Around every start of the copy" in `docs/modern-mode-repair.md`, with
these changes. The logs, `NVCombat.log` and the trial's four list files go to `$R\<step>\`. The restore is
`mm_guard.py restore --keep $R\<step>\written`. In place of item 5: `trial_profile.py check --profile $T --base $N
--steps <the steps on>`. At the first return to needs-on MO2 may write `-[NoDelete] MU Modern Settings` into the
needs-on `modlist.txt`: handled as item 6 handles the two Modern lines. MO2 may also fill the needs-on
`archives.txt` at that switch, as on 2026-12-13 at 15:22: it is put back empty with its old write time from
`C:\Modlists\_backup\20261213-needs-on-frozen`. `tools/rtss_frames.py sum` over every recording. Another order of
mods or plugins after MO2's start: "Hand up".

What the user is told (D25, for every start and series from 2026-12-14 evening on). Before anything the user has
to do, in Turkish and in plain sentences: what they do, step by step; for each step the question it asks; what
each answer would mean; how long it takes; how they can stop it. No letter or code name of a step, a phase, a leg
or a key (a, b, c, d; U, H; P3; S-c) stands in what the user reads: "the second start", "the F7 key", "the state
that worked at noon". A step whose reason cannot be said in one plain sentence is not asked of the user.

## Part 2. The trial starts (middle lane; the user starts and quits the game for each)

Each driven start begins as N-C steps 1 to 3 with `$T` (`wc_final.py --profile $T`, leg `start`), and step 1 also
asks `IsModLoaded "OX Toolkit.esm"` and `IsModLoaded "M.U.X. Series - Interface Overhaul.esp"`: both answer 1, which
shows the session is the trial's and both plugins are active.

A step passes when every line below holds, no stop-rule event of `docs/wildcard-port.md` happened, `NVCombat.log`
ends with "0 faults", `nvse.log` holds no error text beyond `reference/wildcard/final-needs-on/RESULT.md`, rule 4,
and N7's heap lines are not reached. B42 Recoil's `Division by zero` text is judged by D15's table and not by
this line; the lines are counted per load in every start (`Select-String -Pattern 'DoLoadGameHook','Division by
zero'` over `nvse.log`). A failed step is undone (`undo`, and `build.py` without it) and the next one runs; two
failed steps in a row stop the plan for the user. Pictures and logs go to `$R\<step>\`.

**Start A: T1, the interface, and T2, the crosshair.** Driven 2026-12-13 evening (`MODLOG.md`): the items hold.
Left open: the loot list of item 4 (start A3's rest) and D15. T1 passes when the pistol draws on the pad with
the build that stays (D18), the loot
list shows and D15's table says so.

1. The HUD, third person, weapon out: M.U.X.'s health and action point bars, its compass strip and its weapon
   block; no second compass, no label at a screen corner (fact 5), a crosshair (fact 10). Holstered: no crosshair.
2. The needs. `player.setav dehydration 250`, the same for `hunger`, `sleepdeprivation` and `radiationrads`: four
   status icons, faint. The same with 450: solid. One picture each. The Pip-Boy: the handheld 2500, its Stats page
   with six rows and the numbers set, Items and Data pages readable inside the screen, the clock running. Then all
   four back to 0: the icons go. A need without an icon at 250: "Hand up" (the candidate there is MAPMO's bars
   through one key).
3. The compass. An attacker in front of the player has a tick in the hostile colour. The active quest's marker
   shows when the player faces its target, turning once around in eight steps. (The fight leg and the far marker
   after `coc Novac` are dropped by D16.) Not as written: "Hand up" with the pictures.
4. The menus: a container (the weight line is there), the JAM loot list on a body, barter, the wait menu, the pause
   menu, the world map with one click on a found marker (the Fast Travel Expenses prompt as before), M.U.X.'s own
   settings menu opened with F11 and closed again.
5. Frame time: leg `frame` with pass 2, by the stop rule's four tests against S0, and written beside needs-on's
   N-C numbers.
6. T2. With the pistol out: for K0, KU and 8 / 24 / 6 (D5) the console sets `JDCLengthMin`, `JDCLengthMax`,
   `JDCWidth` and `set JDC.iSettingUpdate to 1`; a still standing, a still at full aim and a frame of a run for
   each. One sheet of 9 pictures for the user after the start. The confirmed size goes into `build.py --steps
   t1,t2 --jdc`.
7. Leg `end`, the cue, the user quits from the pause menu.

**Start A3 and start R: driven 2026-12-13 night** (`MODLOG.md`, fact 25). Start A3's rest (items 3 to 5) driven
2026-12-15 evening by the user's hand: all three hold, T1 passes (`MODLOG.md`, its entry). Start A3 reached its items 1 and 2 and
start R ran the same sitting without t1. Start A3's rest waits for the first start in which the pistol draws with
the build that is to stay (a leg of D18 that ends as a cure, or the start after the heavy lane's word):

3. The crosshair in third person, at rest and aiming: confirmed, or another size inside D5's ranges is named. Any
   pad button that acts differently than in needs-on is said.
4. The loot list: the user looks at a container in the world that holds something (a crate or a mailbox in
   Goodsprings) and takes one item from JAM's list; the list is readable and inside its frame. (Claude: JAM lists
   containers as it lists bodies. If no list shows on a container, the user says so and the check moves to start
   B: `player.placeatme 0016BA6B 1`, `kill` on that reference, the list on the body, a picture.)
5. D15's two answers: after each of two reloads from the pause menu, three shots at the ground; did the gun kick?

**The split legs (D18, D19, D20): one sitting each, the user with the pad, about three minutes at the game.** Before
and after as around every trial start, with the pad on from before MO2's start and `pad_watch` as in start A3. Each
leg has its own folder `$R\split\<leg>\` (snap, logs, list files, `written`, the size of `ConsoleOut.txt` before
the start). The driver opens no console during a leg: a console is a menu, and the legs differ in menu files. The
session was the leg's when the user saw the HUD the leg should have (M.U.X.'s without the red "Not Detected" line
in the legs with t1's lists, with that line in leg G1 as in leg K, needs-on's in legs O and R2), `$G\NVCombat.log`
has a new write time, `nvse.log`
shows the probe's functions precompiled and `ConsoleOut.txt` has a `MUPT load 1` line.

Leg K (driven, D19): `build.py --steps probe,back --back prefabs,jdc,vui`. Leg K2 (driven, D20): Part 1d item 5.
Leg G1: Part 1e item 5. Legs S1, S2 and G2: the builds D20's table names, each with `--status`, the
`vfs_winners.py` check of its paths and `check --steps t1`. Legs K3 and K4 of D19 are not run (leg K2 locked).
Legs G1 and G2 are driven and legs S1 and S2 are not run (D21); legs M and C have their own lines below.
Leg O: `undo t1`, `step o`, `build.py --steps probe`, `check --steps o`; after it `undo o`, `step t1`,
`check --steps t1`. Leg R2: `undo t1`, `step x`, `build.py --steps probe`, `check --steps x`; after it `undo x`,
`step t1`, `check --steps t1`.

The sitting, told to the user in Turkish before each leg, as five short lines. No Scroll Lock: the trace reads.

1. CONTINUE, Yes. Five seconds with no key and no button; the stick forward for two seconds.
2. In the view the save loads in (first person): square once, three seconds; the stick forward for two seconds;
   one shot at the ground; square held for two seconds, three seconds.
3. The view button to third person, the stick forward: square once while walking, three seconds; L2 and one shot;
   square held for two seconds, three seconds.
4. Twice: pause menu, LOAD, the row `FinalStart`, Yes; ten seconds with no key; the stick forward for two
   seconds; square once; the stick forward for two seconds; one shot at the ground.
5. D-pad left, the empty square; R2 twice; the view button and R2 twice again; D-pad left, the pistol.
6. Quit from the pause menu.

If the player is stuck at any point: hands off the pad, R on the keyboard once, three seconds; then, in every leg
that locks, F8 once, three seconds with no key, the stick forward for three seconds, square once; then items 4
and 6. A leg is one game session. If the game has to be started a second time in a leg, the user says so first and
`FinalStart`'s write time is set to now again before that start: CONTINUE loads the newest save, and leg K2's
second session began on an autosave of its first.

The user's answers after each leg, as a second source: in which view the pistol did not come out or did not go
away; whether the player ever stood stuck; where the gun fired after a reload, did it kick.

The read, into `MODLOG.md` for each leg, from the `MUPT` lines: for each press of square the view, `out` and `act`
before it and 3 s after it, and `mv` with the positions before and after it; D19's two tests (the draw ends, the
holster ends) and D20's (locked, clean or part; held) in each view, before and after each reload; `kr` where R was
pressed; `idle` and `jvs` wherever `out` stays 0 with a weapon equipped; the two masks at each
load and every later change of them, with fact 29's six controls named; the number of `MUPT load` lines (three
when item 4 was done); the `Division by zero` lines after each load; what `out`, `act` and the position did in the
3 s after F8; the last line of `NVCombat.log`. D20's table and D15's table give what follows. Any other new error text is judged by Part 2's pass rule.

**Legs M and C (D21): one sitting, two starts, the short sitting in each.** The pad is on from before MO2's first
start. No heap watch, no pad watch, no "hazır": the user starts, plays the lines below and quits. The driver opens
no console. Folders `$R\split\M\` and `$R\split\C\`.

Leg M first. Before and after as "Around every start of the copy" in `docs/modern-mode-repair.md` (the profile is
`[NoDelete] Modern Hardcore Performance`; its item 2 shows the session was the copy's), with Part 1f item 5 around
it and `mm_guard.py restore --keep $R\split\M\written`. CONTINUE loads the user's newest Modern save; the user is
told to have a gun equipped there and to say which. With the controller on the game's menus take the pad, as in
needs-on.

Leg M2 (D22): leg M again after its crash of 2026-12-14 11:14, every line above as it stands, the folder
`$R\split\M2\` in place of `$R\split\M\` (Part 1f item 5's copy and SHA-256 are taken again, into the new folder; the
SHA-256 must be 7C13DD08..., the one in `$R\split\M\before.txt`). Before the start the user is told D22's line about
the crash. A crash before the main menu: D22's table; the steps after it as D22 names them.

Leg C only by D21's table. Before and after as around every trial start, with `FinalStart`'s write time set to now,
the checks `check --steps t1,c` and, after the leg, `undo c`, `build.py --steps t1,t2 --jdc 8 24 6`, `--status`,
`check --steps t1`, `verify`. The session was the leg's when the user saw M.U.X.'s HUD without the red line,
`NVCombat.log` is new, `nvse.log` does not name `Controller Support.dll`, and `ConsoleOut.txt` has a `MUPT load 1`
line with `controller` 1.

The short sitting, told to the user in Turkish before the sitting, as five lines:

1. CONTINUE (Yes if a box asks). Five seconds with no key; the stick forward for two seconds.
2. First person: square once, three seconds. Square held for two seconds, three seconds.
3. The view button; the stick forward; square once, three seconds. Square held for two seconds, three seconds.
4. Only if the pistol never came out: R on the keyboard once, three seconds; in leg C also F8 once, three seconds.
5. Quit from the pause menu.

The user's four answers after each start (D21's tests for leg M; a second source for leg C). The read of leg C,
from the `MUPT` lines: for each press of square the view and `out` before it and 3 s after it; the draw and the
holster in each view; "held" by the positions; `kr` and F8 where pressed; the masks at the load and every later
change, set beside leg G2's values (`btn` no longer has LB, RB and circle disabled if Dynamic Controller is idle);
the `Division by zero` lines; the last line of `NVCombat.log`. D21's table gives what follows.

**Legs P1, and P2 or P3 (D23): one sitting, two starts.** The pad is on from before MO2's first start; the user
looks that DS4Windows runs before each start (leg M2 began four seconds after a DS4Windows dump). No heap watch, no
pad watch, no "hazır"; the driver opens no console. Folders `$R\split\P1\`, then `P2\` or `P3\`. Before and after
each start as around every trial start, as for leg C, with `FinalStart`'s write time set to now. If `mm_guard.py
restore` refuses a file under a `[NoDelete] MU` folder (a death moves `Death Counter.ini`): as after leg C
(`MODLOG.md`, that entry), the session's bytes into the leg's `written`, the snap's bytes and write time back.

Before the sitting the user is told, in Turkish: R1's bullet time was needs-on's own and was off in the last test;
it is on in both starts today; there are two short starts, and what the second one changes depends on the first.

Between the two starts: the first leg's restore, its read for D23's test alone (locked, clean or part, from the
`MUPT` lines), then the second leg's commands and checks (Part 1g item 4). The full read of both legs comes after
the sitting.

The session was the leg's when the user saw M.U.X.'s HUD without the red line, `NVCombat.log` is new, `nvse.log`
names `Controller Support.dll` in legs P1 and P2 and does not in leg P3, `ConsoleOut.txt` has a `MUPT load 1` line
with `controller` 1, and the lines after the load line hold the leg's `btn` value: 1548 in legs P1 and P3 (leg
C's 1036 and RB's 512), 1804 in leg P2 (LB's 256 more). The locked legs' 9996 or 9984 in any leg: "Hand up".

The sitting, told to the user in Turkish before each start, as six lines:

1. CONTINUE (Yes if a box asks). Five seconds with no key; the stick forward for two seconds.
2. First person: square once, three seconds. Square held for two seconds, three seconds.
3. The view button (L1); the stick forward; square once, three seconds. Square held for two seconds, three seconds.
4. Only if the pistol came out: square once, then a short tap of R1, two seconds, a short tap of R1 again; then R1
   held for one second.
5. Only if the pistol never came out: R on the keyboard once, three seconds; F8 once, three seconds.
6. Quit from the pause menu.

The user may play on after line 4, as in leg C; the verdict is read from the lines above.

The user's answers after each start: leg C's four (did the stick move the player; did the pistol come out on
square and go away on a held square in first person; the same in third person; did the player ever stand stuck)
and three for R1: did time slow at the first tap and return at the second; did the VATS screen open at any press;
did the held R1 swing the weapon.

The read, into `MODLOG.md` for each leg, as for leg C: for each press of square the view and `out` before it and
3 s after it; the draw and the holster in each view; "held" by the positions; `kr` and F8 where pressed; the masks
at the load and every later change, set beside leg C's and leg G2's values; the `Division by zero` lines; the last
line of `NVCombat.log`; the user's seven answers. D23's table gives what follows, and after the sitting the trial
holds the state that table's row names.

**Leg H, and leg P4 only on its row (D24): one sitting, one or two starts.** As for legs P: the pad on from before
MO2's start, DS4Windows looked at, no heap watch, no pad watch, no "hazır", no console. Folders `$R\split\H\` and
`P4\`. Before and after each start as around every trial start, with `FinalStart`'s write time set to now.

Before the sitting the user is told, in Turkish: this start is the state that worked at noon, so R1 is VATS until
the first key; two keyboard keys are pressed at cues, each of them twice; the save is loaded once more from the
pause menu; if the pistol stops coming out after a key, that is the test's answer and the next line still follows.

The session was the leg's when the user saw M.U.X.'s HUD without the red line, `NVCombat.log` is new, `nvse.log`
does not name `Controller Support.dll`, and `ConsoleOut.txt` has two `MUPT load` lines with `controller` 1 and
`btn` 1036 after each until the hide key. The locked legs' `btn` values before the hide key: "Hand up".

The sitting, told to the user in Turkish, as eight lines (U and H stand for the two keys of Part 1h item 2):

1. CONTINUE (Yes if a box asks). Five seconds with no key. Square once, three seconds. Square held for two
   seconds, three seconds.
2. U once. A short tap of R1, two seconds, a short tap of R1 again; R1 held for one second.
3. Square once, three seconds. Square held for two seconds, three seconds. U once more.
4. The pause menu, LOAD, the same save (Yes if a box asks). Five seconds with no key.
5. Square once, three seconds. Square held for two seconds, three seconds.
6. H once. Square once, three seconds; again, three seconds; again, three seconds.
7. H once more. Square once, three seconds. Only if the pistol did not come out: F8 once, three seconds.
8. Quit from the pause menu.

Without the unbind key (D24's row "d not run") lines 2 to 4 fall away and line 3's two presses of square too.
This is the case since Part 1h item 1 (fact 53); H is F7. The sitting as it runs, five lines:

1. CONTINUE (Yes if a box asks). Five seconds with no key. Square once, three seconds. Square held for two
   seconds, three seconds.
2. Square once, three seconds. Square held for two seconds, three seconds.
3. F7 once. Square once, three seconds; again, three seconds; again, three seconds.
4. F7 once more. Square once, three seconds. Only if the pistol did not come out: F8 once, three seconds.
5. Quit from the pause menu.

Told before: one keyboard key, F7, pressed twice at its cues; no second load. The session is the leg's with one
`MUPT load` line (`controller` 1, `btn` 1036) and its `MUPT load 1 hid 0 vm 0` line. Lines 1 and 2 are phase a
(the table's "phase a of load 1"), line 3 phase b, line 4 phase c. The answers: did the pistol come out and go
away in lines 1 and 2; did it come out in line 3; in line 4. By fact 54, `ctl` is expected to lose bit 16 at
the first F7 and get it back at the second.

The user's answers: did the VATS screen open at any press of R1 after U; did the pistol come out and go away in
lines 1, 3 and 5; did it come out in line 6; in line 7.

The read, into `MODLOG.md`: for each line of the sitting the presses of square with `out` before and 3 s after;
each phase's word (clean, locked, part); every change of `hid`, `ubd`, `p16`, `vm`, `ctl` and `btn` with its time,
`ctl` set beside the three values of fact 50 (whether flag 16 drops at the unbind, and at the probe's hide as it
did at Dynamic Controller's); the "MUPR unbind" and "MUPR hide" lines; `Division by zero` lines; the last line of
`NVCombat.log`; the files `mm_guard.py` names as written, and which of them could hold the pad's binds. D24's
first table gives what follows. Leg P4, if its row calls it, runs the six lines of legs P.

**Legs V1, and V2 only on its row (D24, after Part 1i): one sitting, one or two starts.** Everything as for legs P,
with their six lines, their seven answers and their read; in leg V1 one line more after line 4: L1 with D-pad down
once (the fire mode changes). `btn` after the load line is leg C's 1036 in both legs. D24's second table gives
what follows. Not run (D25).

**The series by script (D25, after Part 1j): 27 starts with no hand, in three states.** The user's part, told as
"Around every trial start" has it: the DS4 switched off and DS4Windows closed before the series; keyboard, mouse
and pad left alone until the middle lane says it is over (about an hour and a half); a word from the user stops
it, and the script then ends only the game and the MO2 it started. What the user is told the series asks, in
plain sentences: the game is started 27 times by a script that holds a pad of its own; in each start it loads
the save, presses square once and looks whether the pistol comes out, pushes the stick and looks whether the
character walks, holds square and looks whether the pistol goes away; nine starts with the controller mods off
(the state that worked at 16:31 and locked at 16:53), nine with them on, nine without Modern's interface; in each
group the first press comes early, in the middle or late, because the two clean starts on record drew early and
the locked one drew late.

Before each state: the state's commands and checks (Part 1j item 5); `mm_guard.py snap` into
`$R\auto\<state>\snap`; the newest three files of the three crash folders written down. The states in D25's
order: S-c, S-full, S-0. In each, starts 1, 4 and 7 press at 3.5 s, starts 2, 5 and 8 at 7.0 s, starts 3, 6 and
9 at 12.0 s. Each start as Part 1j item 3 has it. The session was the state's when `NVCombat.log` is new,
`ConsoleOut.txt` has a `MUPT load 1` line with `controller` 1, `nvse.log` names `Controller Support.dll` in
S-full and S-0 and not in S-c, and `btn` after the load line is 1036 in S-c and one of the locked legs' values
(9996 or 9984) in S-full; S-0's value is written down.

After each state: `trial_profile.py check` for the steps that are on; `verify`: "frozen set unchanged". After
the series: `undo x`, `step t1`, `step c`; `build.py --steps t1,t2,c --jdc 8 24 6` (no probe), `--status`: the
build; `check --steps t1,c`; `verify`; `selected_profile` in `ModOrganizer.ini` as it was before the series (if
MO2 changed it, the user is told to set MO2's profile box back to needs-on); needs-on's `archives.txt` and
`modlist.txt` looked at as around every trial start; the user is told that DS4Windows can be started again.

The technical stops (the series ends there and the report says so): three void starts in a row; a crash that is
not D22's kind (D22's is started again once and not counted); `DS4Windows.exe` or a second pad found; a `check`
or a `verify` that does not pass; a start in which the game's window is not in front; a press that falls more
than 1.5 s from the time asked in two starts in a row.

The report, into `MODLOG.md`: the table of the 27 starts (state, press time made, where the press fell against
the two lines of fact 59, the word); the counts by state and by press time; for each locked start the poll's
three values in the 3 s after the press (does the wish byte go to 1, does it stay); the `diff` command's output
for one locked and one clean start of the same state around 5.7 s and 8.8 s, and for the locked against the
clean starts of each state at each snapshot time; `$R\auto\timers.txt`'s marked entries; the `Division by zero`
lines; the last line of each `NVCombat.log`. Then "Hand up": D25's table is the heavy lane's. Run 2026-12-14
evening and judged that night (D26).

**The series of D26 (after Part 1k): K1 and K2, nine starts each, by script, in t1's state with the controller
set on.** The user's part is as in the series by script: the DS4 off and DS4Windows closed, keyboard, mouse and
pad left alone until the middle lane says it is over (K1 about 35 minutes, K2 about 35 more), a word stops it.
What the user is told K1 asks, in plain sentences: the game is started nine times by the script; in each start
it presses square and looks whether the pistol comes out, as on the evening of 2026-12-14; twelve seconds after
the load a small script tells the game to read the character's animations again, and square is pressed once
more; the question is whether a start that could not draw can draw after that; if it can, the cause is found
and the same call becomes the fix. What K2 asks: the same call now comes one second after every load, before any
press; the question is whether any of nine starts still locks; three of them load the save a second time.

Before each series: Part 1k item 5's commands and checks for its state; `mm_guard.py snap` into `$R\auto\<series>
\snap`; the newest three files of the three crash folders written down. Each start as Part 1j item 3 has it,
with Part 1k item 4's schedule. The session was the state's as in the series by script (S-full's marks), and its
console text holds a `MUPR refresh` line for every load line.

K1: nine starts. Fewer than three locked: nine more. Then `pad_robot.py diff --maps` for the locked against the
clean starts at each snapshot time, and for each locked start its own maps before and after the refresh. D26's
first table: its first row lets K2 follow in the same sitting; its second row lets one more K1 follow with
`--candidate 2`; every other row is "Hand up". K2: starts 1 to 6, the second build, starts 7 to 9.

After each series: `trial_profile.py check --steps t1`; `verify`: "frozen set unchanged". After the last one:
`build.py --steps t1,t2 --jdc 8 24 6` (no probe; step `c` stays off), `--status`: the build; `check --steps t1`;
`--check-masters`; `verify`; `selected_profile` in `ModOrganizer.ini`, needs-on's `archives.txt` and `modlist.txt`
and DS4Windows as after the series by script. The technical stops are those of the series by script.

The report, into `MODLOG.md`: K1's table (the first word, the time of the refresh line, `out` after the second
press, the second word), the counts, the `--maps` output (the keys the locked starts lack, by AnimData, and what
the refresh changed in them); K2's table with the word of every load; the `Division by zero` lines; the last
line of each `NVCombat.log`; fact 69. Then "Hand up": D26's tables are the heavy lane's.

**The series of D27: L1 (middle lane; no hand on the machine; about 40 minutes).** After Part 1l. K2 is not run
(D27). The user is told before it, by D25's rule, in plain Turkish: the script starts the game nine times by
itself with a small new file of ours that makes the game read its list of animation files a second time at the
main menu; each start asks whether the list is whole after that and whether the pistol comes out; the user's
controller stays off, DS4Windows closed, and nothing on the machine is touched until the script says it is done;
it can be stopped at any time by saying so.

Before, around and after: as "The series of D26" has it (the game and MO2 closed, the DS4 off, DS4Windows closed,
`verify`, `mm_guard.py snap` into `$R\auto\L1\snap`, the crash folders written down), with Part 1l item 5's build.
Each start as Part 1j item 3 has it, with Part 1l item 4's row. The session was the state's (S-full's marks) and
its folder holds `MUAnimList.log`.

L1: nine starts. Then `pad_robot.py diff --maps` for the nine against the reference, and for every start that was
short as found the `path` lines laid against `$R\auto\kf_sources.csv`: the last file of the list as found, its
source, and whether the files that lack are one run of the archive's records, one run of the loose files, or
neither. D27's table: its first row ends the series; its second and fourth rows let the starts they name follow in
the same sitting; every other row is "Hand up".

After the series: `trial_profile.py check --steps t1`; `verify`: "frozen set unchanged"; `build.py --steps
t1,t2,cure --jdc 8 24 6` after the first row (no probe), `build.py --steps t1,t2 --jdc 8 24 6` after any other;
`--status`; `--check-masters`; `selected_profile` in `ModOrganizer.ini`, needs-on's `archives.txt` and `modlist.txt`
and DS4Windows as after the series by script. The technical stops are those of the series by script.

The report, into `MODLOG.md`: L1's table (the word, `keys3`, `whole`, `found`, the `pass` totals, `final`,
`short_as_found`), the row of D27's table that was met, where the list as found stops (in files and sources),
fact 72, the `Division by zero` lines, the last line of each `NVCombat.log`. After the first row the next step is
start A3's rest by hand; the user is told what the plugin does and that its log is read after each start.

**The series of D28: M1, then L2 (middle lane; no hand on the machine; M1 about 35 minutes, L2 about 40).** After
Part 1m. The user is told before it, by D25's rule, in plain Turkish: the script starts the game twelve times by
itself and each start stays at the main menu for about a minute; there our small file makes the game read its
lists of animation files many times and checks the game's memory blocks, to learn why a list comes out short;
each start asks whether a list is short as soon as it is read, whether the game's memory gives one block to two
owners, and whether something else writes into a block; no save is loaded in these twelve. If these find no
fault in the memory itself, nine more starts follow as last night's, with the improved cure, and each of them
asks whether every list is whole after the cure and whether the pistol comes out. The controller stays off,
DS4Windows closed, and nothing on the machine is touched until the script says it is done; it can be stopped at
any time by saying so.

Before, around and after: as "The series of D27" has it (the game and MO2 closed, the DS4 off, DS4Windows closed,
`verify`, `mm_guard.py snap` into the series' `snap` folder, the crash folders written down), with Part 1m item
6's builds. A start of M1 as Part 1j item 3 has it up to the main menu, then Part 1m item 5's end; its folder
holds `MUAnimList.log`, `nvse.log`, `falloutnv_error.log` and `NVCombat.log`. A start of L2 as a start of L1.

M1: six starts in `M1-full`, then six in `M1-0`. Then D28's first table, read over all twelve: the first row
that is met, from the top. Its first, second and last rows end the sitting with "Hand up". Its third to fifth
rows let L2 follow.

L2: nine starts. Then `pad_robot.py diff --maps` for the nine against the reference, and D28's second table.

After the sitting: `trial_profile.py check --steps t1` (the lists back in t1's state after `M1-0`); `verify`:
"frozen set unchanged"; `build.py --steps t1,t2,cure --mode 2 --jdc 8 24 6` after the first row of L2's table (no
probe), `build.py --steps t1,t2 --jdc 8 24 6` after anything else; `--status`; `--check-masters`;
`selected_profile` in `ModOrganizer.ini`, needs-on's `archives.txt` and `modlist.txt` and DS4Windows as after the
series by script. The technical stops are those of the series by script.

The report, into `MODLOG.md`: M1's table (per start the row of Part 1m item 5), the row of D28's first table
that was met, every `dup`, `canary` and `walkshort` line in full, the entries that a call cut and how often, the
`birth` lines beside the totals as found, fact 74; then L2's table and the row of D28's second table that was
met; the `Division by zero` lines and the last line of each `NVCombat.log`. Whatever M1 shows, its report goes
to the heavy lane. After the first row of L2's table the next step is start A3's rest by hand, with the plugin's
log read after each start; Part 3 waits for the heavy lane's word on M1.

**The series of D29: N1, then L3 (middle lane; no hand on the machine; N1 about 20 minutes, L3 about 40).** After
Part 1n. The user is told before it, by D25's rule, in plain Turkish: the script first starts the game one to
three times with nothing corrected, only to see that our small file gets its turn right after the older tweak
plugin has put its faulty check into the game, and that the lists are still short as before; then it starts
the game six times by itself and each start stays at the main menu for about a minute; this time our small file
first corrects the
one faulty check that an older tweak plugin of the list puts into the game, and then counts the animation lists
as in the afternoon; each start asks whether the lists are whole from their first moment now. If all six are
whole, nine more starts follow that each load the test save and draw the pistol, with the correction on and the
old repair off, and each of them asks whether the pistol comes out. The controller stays off, DS4Windows closed,
and nothing on the machine is touched until the script says it is done; it can be stopped at any time by
saying so.

Before, around and after: as "The series of D28" has it, with Part 1n item 5's builds. A start of N1 as a start
of M1; a start of L3 as a start of L2.

First (D30): the order start of Part 1n item 5b, one to three starts, and D30's table. Only its first row lets
the rehearsal (item 6) and N1 follow.

N1: six starts. Then D29's first table, read over all six: the first row that is met, from the top. Only its
first row lets L3 follow.

L3: nine starts. Then `pad_robot.py diff --maps` for the nine against the reference, and D29's second table.

After the sitting: `trial_profile.py check --steps t1`; `verify`: "frozen set unchanged"; the build that the met
row names (`build.py --steps t1,t2,cure --mode 1 --fix 1 --jdc 8 24 6` after the first row of L3's table);
`--status`; `--check-masters`; `selected_profile` in `ModOrganizer.ini`, needs-on's `archives.txt` and
`modlist.txt` and DS4Windows as after the series by script. The technical stops are those of the series by
script.

The report, into `MODLOG.md`: the order start's rows and the row of D30's table that was met (Part 1n item
5b); N1's table (per start the row of Part 1n item 4), the row of D29's first table
that was met, the `fix` lines of one start in full, every `nodes` and `walkwindow` line that names a node in the
window, fact 76; then L3's table and the row of D29's second table that was met; the `Division by zero` lines
and the last line of each `NVCombat.log`. After the first row of L3's table the next step is start A3's rest by
hand, with the plugin's log read after each start, and the report goes to the heavy lane only by a row that says
"Hand up".

**Start B: T3, the sights.** Before: `step t3`, `build.py --steps t1,t2,t3`, `check`, `--check-masters` (239, no
fault), and `vfs_winners.py` for the four sight mods (the result written down; a file of them that loses to a mod
other than one of the four: "Hand up"). The weapons come from the console: the Anti-Materiel Rifle (built-in scope,
B42 file), one Gun Add-on rifle with a B42 file and one scoped `mil.esp` rifle without (both named from
`read/scoped_millenia.txt`), the save's 9mm Pistol, a Varmint Rifle without a scope mod.

Before start B, `tools/wc_final.py` learns Vanilla UI Extension's load list, which t1 brings (titled "Characters",
rows `AUTO` and `#0002 FinalStart`): `menu_seen` and the row's place from start A's `load_enter.png` and
`load_final.png` (the row was clicked at (1012, 144), Yes at (962, 694)), with a case on those two pictures in
`tools/test_wc_final.py`; needs-on's list must still be known. If start A3 left the loot list open, it is item 0
here (start A3, item 4).

1. The crosshair is the picked one.
2. First person, Anti-Materiel Rifle and the Gun Add-on rifle: aiming shows the scene inside the lens with the
   reticle in the middle, no full-screen overlay and no black lens; after release the view is as before the aim (a
   picture before and after at the same spot). RTSS for 10 s aiming and 10 s not, same spot: both medians written
   down; over 33.4 ms while aiming is a fail.
3. Third person, the same two: aim goes to the lens, release comes back to third person with NVCombat's rest
   camera; five quick aims in a row; then the view key and the Pip-Boy key work and the player walks and runs.
4. Third person, the plain 9mm Pistol and the plain Varmint Rifle: NVCombat's aim camera as before (frame log: `u`
   reaches 1, `fov_out` 50.2 and 40.4; `wpn_sight_fov` 65 and 45).
5. The `mil.esp` rifle without a file: aiming shows a full-screen overlay scope that is centred and whole. The
   picture goes on a sheet for the user, who knows PSRO's look from play.
6. Iron sights in first person for three Another Millenia guns whose files `[M] Iron Sights Aligned - Mod Support`
   changes (one each from the groups of fact 14): the front sight sits on the screen's middle. Off by more than
   the sight's own width: that one mod goes off again, the rest of T3 stays, and item 2 is run once more.
7. Leg `frame`; the walk (D16), its median and p99 written down; `end`.

**Start C: T4, Real Time Reflections and Feminine Sound Variants.** Before: `step t4`, `check`.

1. `nvse.log` names `DynamicReflections.dll`; no message box at the start.
2. Leg `frame` and the walk (D16): no stop event in the leg; the walk's p99 not more than 3.0 ms over start B's
   walk (Claude: the line
   the needs-on pass used for a note is the fail line here, because this mod is only looks). A fail: Real Time
   Reflections alone goes off again; Feminine Sound Variants stays (three sounds for a female character).
3. Looks: the player in the save's armor and in one MU Dragbody outfit from the console, outdoors by day and
   inside the saloon (through its door, on the walk), close in third person, and a first-person picture of a metal
   weapon. A sheet for the user: no black,
   white or mirror-bright surface. The user's no is a fail.

**Start D: T5, Enhanced FOV, only if the user wants the scope switch.** Before: `step t5`, `build.py` with `t5`,
`check`, `vfs_winners.py` for the mod (its `EFOV_Config.ini` loses to `$X`).

1. First person at start C's spot: the same framing as start C's picture; the handheld Pip-Boy opens with T1's
   framing.
2. The view key three times both ways, then a sprint: `fov_out` never leaves the range it had in start C at the
   same actions. The pistol's and the rifle's third-person aim as T3 item 4, with the same `wpn_sight_fov`.
3. A scoped rifle in third person: Activate held one second while looking at nothing: the icon shows the scope
   off; aiming gives NVCombat's aim camera (`u` reaches 1, `fov_out` 40.4) and a shot lands where the crosshair
   is (the user's eye). Held again: the scope is back.
4. No aim camera in item 3, or anything of items 1 and 2 not as written: the mod goes off again. There is no
   second attempt in this plan.

After the last start the middle lane writes `$R\RESULT.md`: each step, passed or failed, with its numbers and
pictures, and the list of steps that go into needs-on.

## Part 3. Into needs-on, the freeze and the checks (middle lane; MO2 closed; xEdit by the user's hand)

1. Backup: `robocopy "$M\profiles\$N" "C:\Modlists\_backup\$D-needs-on-before-modern\profile" /E /XD saves /NFL
   /NDL` (exit code under 8). `Get-ChildItem -LiteralPath "$M\profiles\$N\saves"` prints nothing.
2. `python tools/trial_profile.py step <name> --profile $N` for every passed step, in order (D26: steps `p` and
   `d` and the `pad` build of D23 are struck; D29: the plugin is the step `cure` of `$X`'s build, `MUAnimList`
   version 3 under the file name `zMUAnimList.dll` (D30) with `iMode=1` and `bFixEmptyTest=1`, only after the
   first row of L3's table; `NVCombat.dll`
   version 38 goes into `[NoDelete] MU NVCombat` here if its acceptance in `docs/publish-order.md` was met, and
   the `MODLOG.md` entry names which version went in); `check --profile $N
   --base C:\Modlists\_backup\$D-needs-on-before-modern\profile --steps <those>`: passed; needs-on's `modlist.txt`,
   `plugins.txt` and `loadorder.txt` hold the same lines in the same order as the trial's. `build.py --status`: the
   installed `$X` is the build for those steps.
3. `tools/final_freeze.py` and its stub test: needs-on's expected difference from the copy becomes the 15 mod
   lines and 4 plugins of today plus the passed steps' lines; in the plugin lists that is `OX Toolkit.esm` and
   `M.U.X. Series - Interface Overhaul.esp` only in needs-on and the two plugins they replace only in the copy,
   on the same two indices. The manifest takes `$X`'s folder as it takes the MU folders.
4. N-B's checks on needs-on, each with its expected output: step 1 ("239 active plugins", "no master fault");
   step 2 (the same line counts as on 2026-12-13, which shows that none of the four changed place);
   `esp_overlap.py --in-place` for `OX Toolkit.esm` and `M.U.X. Series - Interface Overhaul.esp` (0 overridden
   records each); step 3 for the mods now on only in needs-on, written new into `$R\offline\winners.md`; step 4 (the
   last line as on 2026-12-13, the count of nifs written down); step 5 (`needs_off_menu.py --check` now names
   Vanilla UI Extension above Vanilla UI Plus for the Stats file: expected, written down); step 6; step 9 (`make`
   into `$R\freeze`, no line `needs-on differs:`; `verify --against $R\freeze`: "frozen set unchanged").
5. xEdit as N-B step 10, with six plugins ticked: `OX Toolkit.esm`, `M.U.X. Series - Interface Overhaul.esp` and
   the four Another Millenia plugins. The lines after each "Checking for Errors in" go to `$R\offline\xedit.txt` and
   are judged by step 10's rules. The three hashes before and after; then `verify`.
6. The short start in needs-on, ten minutes: N-C steps 1 to 3 and 7, with `FinalStart` copied in as in Part 1
   item 5 and moved out again after; the HUD picture of T1 item 1 and one aim with the pistol. After the exit:
   `verify`, and `make` again if only write times moved.
7. The trial profile and its backup stay on disk until the first sitting is read; nothing else is removed.

## Part 4. The first sitting (the user; then one light session)

As Part N-D of `docs/final-pass-needs-on.md`, with two changes: the user's own check in Doc Mitchell's house is
M.U.X.'s HUD, the handheld Pip-Boy and a Stats page of six rows; and step 6's `verify` runs against `$R\freeze`.
The user is told once: M.U.X.'s and OX Toolkit's settings menus write into `$X` (`MUX.ini`) and, for a few options,
into OX Toolkit's own folder; a wanted change is fine, the light session lists the files it finds changed.
If the probe is still in `$X` at Part 3 (the heavy lane's word after the legs), Part 3 names `probe` among `$X`'s
steps, the user is also told its two keys (key 1 at
a lock, then key 2 until the player walks), the light session takes the `MUPR` lines from the console if a lock came,
and the probe goes out after that read: `build.py` without `probe`, then `make` and `verify` against the new freeze.

## The pass rule

1. Every step that went into needs-on passed its lines in Part 2; `$R\RESULT.md` names the failed ones and they are
   off in needs-on.
2. Part 3 item 4 gave its expected output and xEdit's lines are judged.
3. The short start: no crash, the HUD as in the trial, `NVCombat.log` with "0 faults" and "rival: ready",
   `MUAnimList.log` with `fix written postpostload` (D30), `fix end written` and both lists whole at the main
   menu and after the load (D29).
4. The last `verify` prints "frozen set unchanged".

All four met: one `MODLOG.md` entry, and Part 4 follows.

## Not to be touched

- The stock profile, the copy's profile, the Modern copy, and every mod folder of the list. `[NoDelete] MU Settings`.
  The exception for legs M and M2 (the one byte of Part 1f item 5 in the Modern copy's `falloutprefs.ini`) ended
  with D23: the copy is not started again. `gr_EFOV.txt` and xNVSE's files are not changed (D22).
- Every file of `[NoDelete] MU Pad Tap`, of Dynamic Controller, of the DLL's mod and of Fallout 4 Controller
  Scheme (D23): the pad's changes are files of `$X` and the list lines of steps `p` and `d`.
- needs-on's profile folder before Part 3; in Part 3 only the three list files, through the tool.
- `lockedorder.txt` of any profile; the order of any mod or plugin line (D10).
- `NVCombat.dll`, `NVCombat.ini`, the heap's size, `falloutcustom.ini`, `falloutprefs.ini`, `fallout.ini`.
- The five camera and movement mods of D7 and the four Pip-Boy mods stay off. No mod is installed or updated;
  xEdit saves nothing.
- In the series by script (D25): DS4Windows, its files and its process (the user closes and starts it); any
  process the script did not start; every file of `[NoDelete] MU NVCombat`. The memory read only reads.
- For D26: every file of JIP LN and of kNVSE; the keys of the game's background loading in any INI file; step
  `c` stays off and steps `p` and `d` are not applied. The refresh stands only in the probe's files of `$X`
  until the heavy lane names the cure's final form.
- For D27: `NVCombat.dll` and its sources' build output; the game's code and every byte of its memory but what
  the call itself changes; MO2's and its file system's settings; `iMode` at 2 outside the trial profile before
  Part 3. The plugin's two files stand only in `$X`.
- For D28: as for D27. `iMode` 3 stands only in the starts of M1 and its rehearsal. The stock profile is not
  copied and not started (decided after M1). No plugin of the list is switched off to look for the cause.
- For D29: D27's line on the game's memory now reads "but what the call itself changes and the 11 bytes at
  `0x8256D0`". Every file of Stewie's Tweaks and every `nvse_stewie_tweaks.ini`; no INI file for Stewie in `$X`
  (the one exception is the start of NVCombat 38's acceptance in `docs/publish-order.md`, made and removed as
  M2 made it). Stewie's Tweaks is not updated in the instance. `iMode` 2 and 3 stand only where D29's tables
  put them. `NVCombat.dll` in `[NoDelete] MU NVCombat` until Part 3.
- For D30: the plugin's code, its NVSE name and the names `MUAnimList.ini` and `MUAnimList.log`. One copy of
  the plugin, `zMUAnimList.dll` in `$X`, and no `MUAnimList.dll` in any folder the game reads. The file name of
  every other plugin's DLL. No write into another plugin's image, no hook, no write from a thread.

## Hand up to the heavy lane

- A crash, a freeze or a stop-rule event in a trial start whose trace or log names NVCombat or an MU file; two
  failed steps in a row (then the user is asked).
- T1: a need without an icon; no hostile tick or no quest marker; a menu of item 4 that does not open or shows
  text outside its frame; a stop event in the frame leg; `IsModLoaded` answering 0 for one of the two plugins.
- D15: leg K with a `Division by zero` line; such a line in a later start after leg K had none; the user's word
  that the gun did not kick after a reload in a start whose log has no such line.
- D18, D19 and D20: the rows of their tables that say so; legs whose results do not fit together; a leg without a
  trace; a lock of the player in any later start; a pad button other than the lock that acts differently than in
  needs-on; the user's wish to go on without M.U.X.
- D21: every row of its table but the first two; the Modern copy's `falloutprefs.ini` not at its SHA-256 of before
  after leg M; a path whose winner step `c` changes other than the ones Part 1f item 3 names, if it is a script or
  a DLL.
- D22: the rows of its table that say so; a crash of leg M2 whose call trace does not hold both names; the Modern
  copy's `falloutprefs.ini` not at its SHA-256 of before after leg M2. Not a hand-up: a later start of any profile
  that crashes before the main menu with both names in its call trace (start again; a second such crash in a row
  is a hand-up).
- D23: the rows of its table that say so; a winner Part 1g item 3 does not name on one of the pad's paths; a
  `btn` value of the locked legs in a leg P; a pad button that acts differently than the leg's made file says; the
  user's wish for the nine keys, for the D-pad hold or for another button for bullet time.
- D24: the rows of its two tables that say so; a read of Part 1h item 1 that shows a script or a DLL writing the
  control flags in a way this plan does not name, if it changes what leg H tests; a file the session wrote that
  holds the pad's binds and is not put back by the restore; the user's wish for LB's hide.
- D25: the stops of Part 1j items 2 and 6; the technical stops of the series; the series' report, whatever it
  shows; a locked start in S-0 is reported the moment it is read, and the series still runs to its end.
- D26: the stops of Part 1k items 1 and 6; every row of K1's table but the first two; K2's report, whatever it
  shows; a refresh line missing after a load line; a locked start in any later start of any profile is written
  down with its `falloutnv_error.log` and is no hand-up by itself until the cure is in.
- D27: the stops of Part 1l items 1 and 6; every row of L1's table but the first; a build of the plugin that
  needs a hook or a write to the game's memory; a `final` line with `whole 0`, a `guard` line that is not `ok`,
  or a locked start in any later start that has the plugin at `iMode` 2 (with that start's `MUAnimList.log`).
- D28: the stops of Part 1m item 7; M1's report, whatever it shows; every row of L2's table but the
  first; a build of the plugin that needs a hook or a write to the game's memory; in any later start with the
  plugin at `iMode` 2: a `finalall` line with an entry not whole, a `guard` line that is not `ok`, an entry
  below its `best` after a load, or a locked start (with that start's `MUAnimList.log`).
- D29: the stop of Part 1n item 1 and of item 6; every row of N1's table but the first; every row of L3's
  table but the first; in any later start with the plugin: no `fix end written` line, a `fix again` line, the
  player's list below 1317 or the first-person list below 512 at the main menu or after a load, or a locked
  start (with that start's `MUAnimList.log`). When a later step changes the animation files, the middle lane
  writes the two new totals down once, from a start with `fix end written`, and they take the place of 1317
  and 512.
- D30: every row of the order start's table but the first, the second only when three starts were whole; in
  any later start with the plugin and the key at 1: a `fix postpostload` line whose state is not `stewie`, a
  first `fix written` line that is not `fix written postpostload`, or an `nvse.log` that names
  `MUAnimList.dll` (with that start's `MUAnimList.log` and `nvse.log`).
- T3 item 4: NVCombat's aim camera differs with B42 Optics on.
- Another order of mods or plugins after an MO2 start; a `check` that does not pass; a master fault; a `verify`
  line this plan does not name; an installed file of `$X` that is not the build.
- A file of the new mods that loses to a mod where the plan says it wins.
- Any wish to switch on one of the mods of D7, or to change a value outside the ranges of D5.

## Not known when this was written

- Where the vanilla `HardcoreMode` labels land under M.U.X.'s file (fact 5), and how the four status icons read at
  a glance in play. The user played Modern ten minutes from a new game, with every need at 0.
- Whether Stewie's compass keys act on M.U.X.'s strip (fact 6).
- What M.U.X.'s button calls do to Dynamic Controller in a menu (fact 9); by reading they enable what Dynamic
  Controller enables itself there (fact 23).
- Which part of t1 stops the draw on the pad, and whether the lock needs the pad. After leg K2: it needs Vanilla
  UI Extension's 30 files with M.U.X. on and does not need t2's file (leg K2 had needs-on's settings); releases 1
  to 7 do not lift it (facts 35 and 36, D20). A draw by script does not work at the lock (fact 38). After legs G1
  and G2: the 30 files make the fault stronger and are not its root (fact 39); by start A it needs a connected pad,
  and by the user's word the keyboard's draw key locks too while the pad is on.
- Answered 2026-12-14 early afternoon (leg C): the fault needs the controller set of needs-on. Not asked again
  (D23): whether the list's whole Modern copy draws with the engine's controller on (leg M).
- Which part of the controller set the lock needs: the DLL, Dynamic Controller's hold on LB, RB or circle, its
  D-pad hold, or MU Pad Tap's scripts (D23's legs name it), and how any of them stops a draw together with
  M.U.X.'s interface (fact 48). After legs P1 and P3 (D24): RB's pair or MU Pad Tap's scripts, and by reading the
  hide of RB alone. Not known: whether the hide alone is enough (leg H, phase b); who writes xNVSE's control
  flags and whether flag 16 is the link to the draw (fact 50); whether hiding LB or circle alone locks (no leg
  had them hidden with RB not hidden).
- After leg H (D25): none of the parts named above is shown, because one state gave both results. Not known:
  whether the lock comes by chance at a game start or follows the moment of the session's first draw (fact 59);
  what in the game is fixed once in a session and decides it (fact 58); whether the controller set has any part;
  whether needs-on without t1 ever locks (one traced session says no); whether the lock needs the user's own
  pad, its link or DS4Windows; whether the wish byte goes up at a press in a locked session (fact 61); what
  starts on a timer in a session's first 12 s beside the two scripts of fact 59.
- After Part 1n item 1 (D30). Answered: Stewie writes `0x8256D0` once, in its PostPostLoad handler, and a
  plugin's place among that message's listeners is its DLL's place in the load order (fact 76). Not known:
  whether the plugin's listener comes after Stewie's under the new name, and whether the player's list is still
  born short under that name with the key at 0 (the order start); whether MO2 orders a merged folder by
  lower-cased name by design (read from this instance's logs only, fact 77); whether Stewie's copy of the run
  is read when it writes, which the candidate after the name would need (D30).
- After M1, L2 and M2 (D29). Answered: the heap gives no block out twice and nothing writes into kept blocks;
  the player's list is short from its first moment; the trial's image differs from `lab`'s in one run on this
  path, the empty test at `0x8256D0`, which Stewie's Tweaks 9.70 writes under `[Inlines] bMisc`; with that key
  at 0 the list is born whole. Not known: whether the one function alone is the cause (N1); at which moment
  Stewie writes it (fact 76); whether Stewie's 10.05 holds the right test (`docs/publish-order.md`); which other
  lists of the game the fault cut in play; why needs-on's own state meets the window less often than t1's
  (Claude: with fewer files the heap passes it at another moment; not read); whether the stock profile shows
  the fault (not asked: the cause is in a file every profile of the list loads with the same key).
- After L1 (D28). Answered: one call at the main menu makes the player's list whole in most starts and not in
  every one; a whole list brings the pistol out; no walk stops, the list loses its older part after the walk
  found every file; the player's own entry is made by the first idle record of its folder and not by
  `0x95EE80`. Not known: what changes a block of the list (the heap giving a block out twice, another writer,
  or a patch of the trial; M1); when and on which thread the player's entry is made, and whether it is short
  from its first moment (M1's `birth` lines); what t1 changes at that moment; whose the seven overwritten
  functions are and whether the trial's image differs from `lab`'s on this path (fact 74); whether creatures'
  lists are short as found and whether a call cuts them (M1's entries); whether the stock profile has the
  fault; whether other lists of the game are hit by the same fault.
- After K1 and K1b (D27). Answered: a locked session lacks the pistol's Equip (0x0418), Aim and AimUp in the
  third-person map, the first-person map is whole; reading the animations again by either call of D26 does not
  cure; the short list is the engine's own store, made at the game's start (fact 71), and kNVSE's and JIP LN's
  calls are not its source by what was read. Not known: where the making of the list stops and why (the archives'
  walk, the loose files' walk under MO2's file system, a plugin's patch); what t1 does at the game's start that
  makes it stop in 35 of 36 starts; which of the three groups stops the draw; what a rifle does in a run whose
  list lacks its Equip; whether the lists of other skeleton folders, made later in play, come out short too;
  whether 1081 keys is the whole set (S-0's maps were not read); whether the call at the main menu gives a whole
  list every time (L1). D26's questions about the order of the body and the files and about the page lines of
  fact 66 fall with D26's reading.
- After the series by script (D26). Answered: the lock comes by chance at a game start and the press time has no
  part; the controller set has no part; needs-on without t1 locks too (1 of 9); the script's pad locks as the
  user's did; the wish byte goes up at a press in a locked session and stays up. Not known: which animation
  group a locked session lacks and in which of the player's two AnimData (K1's maps); whether reading the
  animations again cures a locked session (K1) and prevents one (K2); whether the fault is the engine's own,
  kNVSE's or JIP LN's (Part 1k item 1); what in t1 puts the build of the player's body before the third-person
  animation files in every start; whether the page lines of fact 66 mean something; why S-c 05 had the
  third-person byte set; how often needs-on locks in a start by hand (the user's weeks of play had no lock on
  record, the script's nine starts had one).
- Which of fact 39's two readings holds; no leg asks.
- Answered 2026-12-14 noon (Part 1f item 2): at every action value 0 Dynamic Controller's scripts act on no button
  (`MODLOG.md`). Answered 2026-12-14 afternoon (fact 42): the Modern copy crashed before the main menu in leg M
  because xNVSE read one byte past a lambda's text at a page's end. Leg M2 crashed the same way, two in a row with
  the byte at 0 (D22's second row); why that byte puts the buffer there is not read, and the copy is not started
  again (D23).
- Which lambda of `gr_EFOV.txt` was being compiled in leg M's crash, and where its buffer lay in the game's memory
  (the dump holds no heap). Nothing depends on it.
- How a menu file or a setting value of the HUD can stop a draw: no script and no engine path is known (fact 37).
- needs-on itself, with the pad, in first person and unarmed: the user's word of 2026-12-14 is that it worked;
  no picture or read of it is on record (facts 30 and 31).
- What `IsControlDisabled` reads with a controller on. Leg C against the locked legs: it answers 1 for the nine
  controls the pad's buttons hold while their button is not hidden, and 0 for 13, 14 and 16 while Dynamic
  Controller hides LB, circle and RB; fact 34's six are the other buttons' controls. So no script need disable
  them, which is why fact 34 found none. xNVSE's code for it was not read, and the keyboard's R still acted in
  leg G2 while control 7 read 1.
- Whether a special idle is playing at the lock (fact 34); the trace's `idle` reads it.
- Whether needs-on reads the same six controls as disabled for keys (fact 29).
- Whether NVCombat's turn step stops the player while a draw is pending (fact 27).
- How OX Toolkit's loader treats `MUX.ini` while M.U.X. is not loaded (Part 1c); needed only if leg O is called
  (D20).
- Whether the lock and the B42 Recoil text share a cause. Both come after a load with t1 and both concern the
  weapon's state: a shots-per-second value of 0 and a draw that does not start (Claude: a guess, nothing read
  ties them).
- Whether `DisableControl` reaches the pad's buttons and whether the game's movement flag stops the jump
  (fact 21 takes both as no).
- Whether Vanilla UI Extension runs without OX Toolkit (D17).
- The lens's cost on the RTX 3050 and Real Time Reflections' cost.
- Whether `[M] Iron Sights Aligned - Mod Support`'s numbers, used in Modern beside Enhanced FOV's viewmodel FOV 90,
  sit right at needs-on's 80 (T3 item 6 looks at three guns, not at 212).
- Whether Vanilla UI Extension's container and barter menus miss anything of the Max Carry Weight Patch.
- MO2's rule for `lockedorder.txt`; D10 is made so that the rule has nothing to do.
- The list's 6.6: not out on 2026-12-13.
- Why B42 Core's shots-per-second value read 0 after start A's two in-session loads, and whether the recoil
  stops after such a load (D15).
- Whether two walks by hand give the same p99 within 3.0 ms (D16); start B's walk is the first number.
