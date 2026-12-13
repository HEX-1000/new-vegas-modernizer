# The final pass: plan

Written 2026-12-07, heavy lane (Fable 5.2). Read for it: `docs/wildcard-port.md` ("Stop rule" with the crash
register, "Rules for every step", decisions 1, 2 and 5), `docs/feature-plan.md` (the Order table, F7 "The load
crash, closed", L1 "The take", "Open"), `tools/wc_run.py`, `tools/fnv_heap.py`, `tools/wc_f3.py` (its text and
sets), `tools/wc_f3_frame.py`, `tools/fnv_proc264.py`, `tools/esp_overlap.py` (its text), the two profiles'
`modlist.txt`, `plugins.txt` and saves folders, the copy's `NVCombat.ini`, `docs/f3-step8/proc264.jsonl`.
The game and MO2 were closed. Nothing in the copy, the original profile or the list was changed.
Replace this file when the plan changes; do not append. Lines marked (Claude) are choices without a test.

Since 2026-12-12 the needs-on profile has a pass of its own, `docs/final-pass-needs-on.md`: the user plays the new
character there, and the profile got Another Millenia on 2026-12-09. That file replaces decision 21 and, for that
profile, rule 8. Nothing else here changes; the copy's verdict of 2026-12-07 stands for the set of that day.

State (2026-12-07, heavy lane; Part A3's result added by the medium lane, Part E's verdict by the heavy lane that night): Part A is done, the rehearsal included (two starts; the first crashed in a list
mod's menu script while the user switched windows, the second ran every leg of `--short` without a crash). The
tools are checked outside the game and in it; the commands of Parts B, C, D and F are written; results in
`reference/wildcard/final/offline/README.md`. The three questions Part A left are answered (decisions 13, 14 and
15; what was read: `reference/wildcard/final/offline/heavy-answers.md`): the copy's plugin order stays,
`pipboy2500_newfeat.esp` stays, the needs stay off and `[H] Sleep Wait Hardcore Needs` is switched off in the
copy. Part A2 is done (2026-12-07, medium lane; `offline/README.md`, "Part A2"): the mod is off, the wait menu has
no needs rows and lets Wait run at 24 hours, the needs read 0, no crash; the fights' spot check ran in the same
start and both men found a spot in sight at the first try. After A2 the user asked for two MO2 profiles: the copy
as "needs off" with the Pip-Boy's H2O, FOD and SLP removed, and a new one as "needs on" (the needs and the wait
menu's rows back); no driven test of each step, the user looks at the Pip-Boy in play. Decided the same evening
(heavy lane; decisions 15 to 18; what was read: `offline/heavy-answers.md`, 4): everything that switches the needs
off moves into one new mod, `[NoDelete] MU Needs Off`, with a copy of the Stats menu file that shows no needs
rows; the new profile `[NoDelete] MU Hardcore Performance Needs On` is the copy with that mod off and `[H] Sleep
Wait Hardcore Needs` on; the pass freezes both profiles and drives the copy and the original as planned. Part A3
is done (2026-12-07, medium lane; `offline/README.md`, "Part A3"): the mod, the menu file and the new profile are
on disk, `final_freeze.py` reads three profiles, and the user's look found the copy without needs rows (the
second round on Down is fine with the user) and the new profile with six rows and the wait menu's three. One
thing not foreseen: the user's look at the game's launcher settings rewrote the new profile's `falloutprefs.ini`
(put back; "Not known"). Part B is done (2026-12-07; `offline/README.md`, "Part B"): every check as expected;
MO2 rewrote the copy's `fallout.ini` at xEdit's launch, the frozen file was put back and `verify` printed "frozen
set unchanged". Part C start 1 ran every leg without a crash (2026-12-07 20:34 to 21:38); MO2 wrote the copy's
`fallout.ini` again, this time at the game's launch, and the medium lane took MO2's bytes into the freeze for the copy
and the needs-on profile (`offline/README.md`, "Part C start 1, the fallout.ini write"). Part C start 2 ran
set 6 twice without a crash (21:54 to 22:29). The start of 22:31 that was to be Part D ran in the copy's profile,
and the user quit it at McCarran after 21 minutes; the original profile has no data in this pass. Part F's steps
1 and 2 are done: the saves of all three profiles are deleted (the user's order). Part E is decided (2026-12-07,
heavy lane; `reference/wildcard/final/RESULT.md`): the copy passes, Part D is not run again (decision 19), the
heap stays at 800 MiB (decision 20), the new character lives in the copy (decision 21). Next: Part F steps 3 and
4, the user's first sitting with the new character and one light session after it.
Seen in A2: `coc GSProspectorSaloonInterior` (leg 2's place 5) puts the player on a wall top above
the room; leg 2 only checks `GetInCell`, and both profiles get the same spot, so the leg stays as written.

## What the final pass is

The last check before the new character. The set of changes is frozen, checked on disk, and played by a driver
on one path in the copy and in the original profile. The copy passes when it does not crash where the original
does not. After the pass nothing is added, removed or changed.

Parts and lanes:

| Part | What | Lane | The game |
|---|---|---|---|
| 0 | The user says whether the set is complete (answered 2026-12-07: complete) | the user | closed |
| A | The tools are built and rehearsed; the exact commands are written into B, C, D and F | medium | closed, then one rehearsal start of about 10 minutes |
| A2 | One mod switched off in the copy and checked in the wait menu (decision 15); done 2026-12-07 | medium | closed, then one start of about 5 minutes |
| A3 | The needs-off mod with the Stats menu file, the needs-on profile, the freeze tool for two profiles (decisions 16 to 18); then the user looks at both profiles; done 2026-12-07 | medium, the user | closed, then the user's two short starts |
| B | The freeze and the checks on disk | light, the user for xEdit | closed |
| C | The copy: start 1 the common path, start 2 the lab tries | light | two starts, about 55 and 15 minutes |
| D | The original profile: the common path. Not run there (decision 19) | light | one start, about 55 minutes |
| E | The verdict | heavy | closed |
| F | The cleanup, then the new character; its first sitting is the pass's last check | light, the user | the user's play |

C and D can be one sitting of about two and a half hours or two sittings; the commands are the same.
Results go to `reference/wildcard/final/` (`freeze/`, `offline/`, `copy/start1/`, `copy/start2/`,
`original/start1/`, `compare.md`, `RESULT.md`).

## The set as it stands (read 2026-12-07)

- Enabled mods: 1,037 in the original profile, 1,066 in the copy. On only in the copy: 38 (the 35 folders
  `[NoDelete] MU *` except `MU Holo Panel handheld ini`, which is off, and four of the list's own:
  `[O] [INI] Fallout 4 Controller Scheme`, `[O] [INI] Controller Support NVSE`, `[1k] [O] Dynamic Controller Mod`,
  `[M] [EX] B42 True Leaning - Contextual - ESPless`). On only in the original: 9 (`Advanced 3rd Person Camera`,
  `[1k-] [O] [INI] Pip-Boy Screen Always On (No Plugin)`, `[DI] 3rd Person Animation Fixpack 360 patch`,
  `360 Movement Patch for 3rd person Movement Animations Overhaul`,
  `B42 Dynamic Pip-Boy - Bouncy Natural Buttons - Espless`, `[VO] [INI] Pipboy Holo Panel ESPless config`,
  `[VO] [2K] [INI] Pipboy Holo Panel ESPless`, `Walking Inertia`, `[ESP] [INI] FOMOD] 360 Movement`).
  From Part A2 on: 1,065 in the copy, and `[H] Sleep Wait Hardcore Needs` is the tenth mod on only in the
  original (decision 15).
  From Part A3 on (read by `final_freeze.py make`, 2026-12-07 19:11, which counts without separators: 1,033 in
  the copy, 1,004 in the original): 1,066 in the copy with `[NoDelete] MU Needs Off`, the 39th mod on only in the
  copy. A third profile, `[NoDelete] MU Hardcore Performance Needs On`, has the copy's lists with two lines of
  `modlist.txt` the other way round, lines 11 and 1313: `[NoDelete] MU Needs Off` off and `[H] Sleep Wait
  Hardcore Needs` on (decision 16); its other files are the copy's bytes (`archives.txt`, MO2's own, aside).
  `[NoDelete] MU Settings` no longer holds `MU_NoNeeds.ini` and `HealingSystems.ini`, and its
  `EnhancedMovement.ini` has `bDrainH2O=1`; `[NoDelete] MU Needs Off` holds those two, a copy of the INI with
  `bDrainH2O=0` and `Menus\Main\stats_menu.xml` (SHA-256 0A392F3A89487971).
- `plugins.txt`: 235 lines in each profile. Only in the copy: `DragbodyMerge.esp`, `MU Dragbody Patch.esp`,
  `pipboy2500_newfeat.esp`, `Dynamic Controller.esp`, `RoniPiplight.esp`. Only in the original:
  `Walking_Inertia.esm`, `krCamShake.esp`, `Diagonal movement.esp`, `360Movement.esp`,
  `360Movement - Diagonal movement Patch.esp`.
- The plugins both profiles share do not stand in the same order (decision 13). Six plugins without a lock
  stand one free place earlier in the copy and before locked plugins they follow in the original: `More Rads In
  The Ass.esp` (94; original 96), `Supplemental Ammo Crafting.esp` (96; 104), `DynamicWeaponSpread.esp` (108;
  111), `Faster Terminals.esp` (112; 121), `Food Effect Tweaks.esp` (122; 124) and
  `Campfire_Cookin'_NoAddiction.esp` (124; 145). What the game loads differs in 16 food records, which
  `PerkOut.esp` (127 in both) wins in the copy and Campfire Cookin' wins in the original.
- NVCombat version 37 (`NVCombat.dll`, 454,144 bytes, written 2026-12-07 12:59:39). In its INI every log key is 0
  (`Debug.bLog`, `Debug.bLogMove`, `Squad.bLog`, `Sight.bLog`, `F10.bLog`, `Rumble.bLog`, `Rival.bLog`), every
  probe key is 0 (`Debug.bProbeFov`, `iProbeWrite`, `iProbeTurn`, `iProbeSwap`, `Rival.iDebugMake`,
  `Rival.fDebugReturnSeconds`, `Probe.bLoadWatch`), `Fix.bSet3DGuard` is 1, `Fix.iSet3DGuardLog` is 32, and
  `Probe.sForm` still holds `FF0023E5`.
- The heap is 800 MiB in the copy and 400 in the original profile.
- The start save. The original's `Save 2   Spike  Goodsprings  00 17 07` and the copy's `S0Frame` are the same
  bytes (`.fos` SHA-256 begins 22C0D8FC6A383E8A; the `.nvse` files are equal too). The original profile holds
  seven saves, the newest `Autosave - 8` of 2026-11-26 14:53:17. The copy's newest is `Autosave - 6` of
  2026-12-07 14:51:00, the lab state with our marker.
- xEdit is in the list: `C:\Modlists\FNV Wild Card\Modding tools\xEdit\xFOEdit.exe`, MO2 entries "xEdit (Basic)",
  "xEdit (Conflict)" and "xEdit (Clean)".

## Decisions

1. **This file is the final pass's plan.** `docs/wildcard-port.md`, "Stop rule", keeps the parts in short and
   points here. Where the register's last column and the table below differ, the table holds.
2. **The original profile is run as it is, by L1's method** (`docs/feature-plan.md`, L1, "The take", "Before the
   sitting" and step 16): its folder is copied and hashed before the start, and put back after it, with every
   save the start made deleted. That method ran twice on 2026-12-04 and put the folder back both times. Not
   chosen: a second copy of the original profile for the test. It would keep the folder untouched, but it costs
   the user a dialog, and the game writes into the shared `overwrite` and game folder whichever profile runs.
3. **One common path, the same in both profiles, from the same save bytes.** The path needs nothing of ours: no
   leg reads `NVCombat.log`. The start is `Save 2` in the original (the user picks it in the main menu's LOAD
   list) and a copy of `S0Frame` named `FinalStart` in the copy (made at the freeze with a new write time, so
   CONTINUE loads it). The driver's first check reads the player's place and stops if it is not the save's spot.
   Why this save: it is the only one both profiles hold, S0's baseline was measured from it, and a save of the
   copy may not be loaded in the original. Its cost: in the copy it is an old save under changed plugins, the
   state the frame passes since S3 ran in, not the new game's state. Part F covers the new game.
4. **A try in the original is made only where it can change the verdict.** The pass rule compares crashes, so the
   original has to run what the copy runs, and no more. The common path holds every try that works without our
   tools. The lab tries (start 2 of the copy) are run in the original only if they crash in the copy; the heavy
   lane orders that in Part E.
5. **The lamp is not shot at again, and its repair is not carried into the original profile.** The fault is shown
   by the mesh files: the tree of `parkinglotlight02.nif` and `nv_parkinglotlight02.nif` in the list's
   `World7.bsa` names keys 463 to 472 and the data has 463 triangles (F3, "Step 7, crash 1, read"). Both profiles
   load that archive. The copy's repair was checked by fire in step 7b and every fight in the yard since ran with
   it; Part B checks that the two stock files are still the ones that win. This replaces "the final pass tries it
   in the original profile" (F3, "After step 5") and "the final pass carries the mod there" (F3, "Step 7, crash 1,
   read", item 4): decision 1 of the port plan keeps the original as the author shipped it. In the original's
   start the driver disables the two lamps near the yard before the fights, so that a known fault does not end the
   start. The user can overrule this and ask for `[NoDelete] MU Collision Fixes` in the original profile.
6. **The lab tries run on the frozen set as it is.** The register's 12:09 line asked for set 6 "with the layer
   off". The layer is part of the set now, so the try runs with the copy's INI unchanged.
7. **Not tried:** the 17:30 and 20:40 lines (decided on their days), the 12:16 line (a `setpos` jump of 6,000
   units by console into cells that were not loaded; the path travels by `coc` and `cow`, which load the place),
   the three load crash lines (F7, "The load crash, closed", item 4).
8. **The pins stay.** kNVSE stays at 37 (A1's question about kNVSE 40 and 41), by decision 5 of the port plan.
9. **The 81 collision trees of the list's optimization patch that leave triangles out stay** (F3, "Step 7, crash
   1, read", item 3). They cannot crash, the original has them too, and replacing them would change the list's
   meshes for a fault nobody has seen in play.
10. **F8's comparison with `Sight.bOn` 0 is made only if it is needed.** The path's three crowded places are
    compared between the copy and the original first. If the copy is not worse there, no pass with `bOn` 0 is run
    (the user's rule of 2026-12-04: no extra A/B unless the heavy lane asks for it).
11. **The pad is off in both profiles' starts.** The driver uses keys and the mouse; with a pad connected JIP's
    `IsControlPressed` reads only the pad, and the aim assist is pad-only. The user plugs the DualShock 4 in again
    for Part F.
12. **Spike's saves are moved out, not deleted** (Claude), to `C:\Modlists\_backup\<date>-spike-saves\`, in Part
    F at the user's yes. The saves folder is then empty for the new character, and the lab saves stay usable if
    a fault of the new game needs them. Changed in Part F (2026-12-07): at the user's order the saves were
    deleted, not moved, in all three profiles, the original's 14 files among them. No `-spike-saves` folder
    exists. Still on disk: the original's 14 files in `C:\Modlists\_backup\20261126-original` (`Save 2`, whose
    bytes are `S0Frame`'s, among them) and the lab saves of earlier days in the `saves-2026...` folders beside it
    (`saves-20261201-f3lab` among them).
13. **The copy's plugin order stays as it is. It is written down, not put back** (2026-12-07). MO2 makes this
    order itself. Both profiles hold the list author's `lockedorder.txt`, the same bytes. When S3 took
    `Walking_Inertia.esm` out of the copy, every plugin after it moved one place earlier, MO2 put the locked
    plugins back on their indices, and six plugins without a lock ended before locked plugins they follow in the
    original (39 pairs; `offline/heavy-answers.md`, 1). Part A read all six at their places: the game loads
    other values only in 16 food records. Read record by record: in the copy those foods have the base game's
    effects, and eight of them PerkOut's own second heal; they lose Campfire Cookin's slower rads, its lower
    Hunger numbers (nothing with the needs off) and its Yao Guai Meat (a heal, -1 Intelligence instead of -1
    Strength). No record is broken, and Campfire Cookin's own foods and recipes are not touched.
    The user (2026-12-07): food has to give health. In the copy it does: 15 of the 16 heal 1 a second for 5 s
    as in the base game, the eight packaged foods for 10 s with the perk Old World Gourmet (the conditions:
    `offline/heavy/food_cond.txt`). The exception is Yao Guai Meat: PerkOut's record has no heal, the original's
    winner gives 2 a second for 5 s. It stays so unless the user asks for it (told 2026-12-07): the repair is a
    patch plugin of one record after `PerkOut.esp`, a step of its own before the freeze.
    Not chosen: the original's order put back. An order written by hand does not hold (S4, way A: MO2 wrote its
    own again at the next exit), so the copy's `lockedorder.txt` would have to change. Four locked plugins stand
    off their index in the copy, so MO2's rule cannot be read from that file, and its code is not read. On
    2026-11-27 the order moved over three runs before it stood. An order that moves between the freeze and the
    starts stops the pass; 16 food records the user would not notice in play are not worth that. Also not
    chosen: a patch plugin for the 16 records (a 236th plugin).
    The order has stood since 2026-11-30 and through both rehearsal starts. `final_freeze.py verify` guards it:
    a `DIFFERENCE:` line that names `plugins.txt` or `loadorder.txt` is a stop for the heavy lane. This corrects
    the reading of 2026-11-28 (`docs/feature-plan.md`, P2, "In the copy"), which looked at
    `pipboy2500_newfeat.esp` only. The user can overrule this and ask for Campfire Cookin's foods; that is a step
    of its own, with a test of MO2's sorting, before the freeze.
14. **`pipboy2500_newfeat.esp` stays as it is; no patch** (2026-12-07). The rows Part A listed lose no value
    that the game uses (`offline/heavy-answers.md`, 2). BNAM and DNAM: YUP's records carry the same zero values
    in a later editor's form (DNAM 12 bytes, BNAM 0); `newfeat` carries the form `FalloutNV.esm` has. ETYP of
    `PimpBoy`: fixy crap ue's 7 goes back to the base game's 0, which `PipBoy` has in every plugin; the item is
    non-playable and the inventory does not list it. MOD3 of `PimpBoy`: YUP and fixy crap ue each name a
    repaired Pimp-Boy mesh; `newfeat` names its own meshes on all four model fields of both records, which is
    what the mod is for, and both mesh files exist in two enabled MU mods. Not seen in the game: the female mesh
    on a character. If the new character is a woman, Part F's first sitting is the first look at it.
15. **In the copy the needs stay off, and `[H] Sleep Wait Hardcore Needs` is switched off there** (2026-12-07,
    the user's question of that day; Part A2; since that evening the copy is one of two profiles, decision 16,
    and the mod is on in the other). What the user saw is the wait and sleep menu: that mod adds a row
    for water, food and sleep with the need the chosen hours would give. It takes the rate as 120 divided by
    the game setting, and the setting as at least 1; with our settings at 0 it shows 120 an hour for each need,
    red numbers, a skull, and Wait switched off above 8 hours (S5's and S6's limit). The game adds nothing:
    the needs read 0 after 25.5 game hours (S5) and 0 on 2026-12-07. In play the HUD shows no needs
    (`rehearsal/r2/p00_bisonsteve.png`). All of it: `offline/heavy-answers.md`, 3.
    The list is not built on the needs in a way that breaks without them: S5 read every mod that uses the
    three settings, Hardcore stays on, and what goes is the survival loop that decision 7 of the port plan
    dropped on purpose. So the needs are not switched back on in the copy; the user's second profile has them
    (decision 16).
    The mod has no plugin and no other mod holds a file of it. With it off the menu is the list's without the
    three rows, and the 8-hour limit is gone. Not chosen: `bPreventDeath=0` alone (the rows stay); an MU copy of
    the mod's menu file that shows 0 (a file of ours for rows nobody needs). This is the first change to the
    set after Part 0's answer, and the user asked for it; decisions 16 and 17 are the second.
    The small Vault Boy with X eyes at the top left of the pause menu is not a need. It is MAPMO's death
    counter (`bShowDeathCounter=1` in the winning INI): the number beside it is the character's deaths, 55 for
    Spike (`Config\Main And Pause Menus Overhaul\Death Counter.ini` in `[NoDelete] MU Settings`, last written
    2026-12-06 22:19:49). The user, 2026-12-07, after being told what it is: it stays as it is, the 55 too. That
    file is in the freeze's manifest and MAPMO writes it; when it writes was not read, by its content at a
    death. A `DIFFERENCE:` line of `verify` that names only this file is MAPMO's write, not a change of the
    set. The pass's starts run in `tgm`, so no death is expected in them.
16. **Two profiles: the copy is "needs off", `[NoDelete] MU Hardcore Performance Needs On` is new** (2026-12-07,
    the user after A2: the list we have becomes the needs-off list, a new one the needs-on list). Both hold the
    whole set. They differ in two lines of `modlist.txt` and in nothing else:
    - `[NoDelete] MU Needs Off`, a new mod, on in the copy and off in the new profile, directly above
      `[NoDelete] MU Settings`. It holds everything that switches the needs off:
      `NVSE\Plugins\Tweaks\GameSettings\MU_NoNeeds.ini` and `Config\HealingSystems.ini`, both moved out of
      `[NoDelete] MU Settings` with their bytes; `Config\EnhancedMovement.ini`, a copy of MU Settings' file as it
      is today (`bDrainH2O=0`); `Menus\Main\stats_menu.xml` (decision 17).
    - `[H] Sleep Wait Hardcore Needs`, the list's mod: off in the copy (decision 15), on in the new profile.
    `[NoDelete] MU Settings` keeps `Config\EnhancedMovement.ini` with one line put back to the list's value,
    `bDrainH2O=1`. Its two other changes (`iSprintSpeedBonus=62`, `bAgilityAffectsSpeed=0`) are S3's and S3b's and
    hold in both profiles. So the copy loads the bytes it loads today for all three INI files, from another
    folder, and the new profile has the list's own rates, the list's `HealingSystems.ini`, the sprint's water
    drain, VUI+'s Stats menu file and the wait menu's three rows. The HUD shows no needs in either profile: that
    is the list's own setting (`bShowHardcoreNeeds=0`, decision 15), the same in the original.
    The new profile is a copy of the copy's folder, made on disk with MO2 closed: no file in the folder names
    the profile (`offline/heavy-answers.md`, 4). Each profile keeps its own saves (`LocalSaves=true`). A
    character belongs to the profile it was started in; moving it is a copy of its save files, and both
    profiles can load them because the plugins and their order are the same.
    The names (Claude): the copy keeps its name, because every tool, backup and document names it; the new name
    says what differs. The user can ask for other names before Part A3 starts; after the freeze a name is part
    of the set.
    Not chosen: a second mod "needs on" that overrides MU Settings (two switches instead of one, and
    `MU_NoNeeds.ini` could only be undone by a file of the same name); Hardcore off, as the list's Casual
    profiles have it (decision 7 of the port plan: ammo weight, healing over time and companion death go too).
17. **The Pip-Boy's three rows go by a copy of the Stats menu file, in `[NoDelete] MU Needs Off`** (2026-12-07;
    read: `offline/heavy-answers.md`, 4). The file the game loads is Vanilla UI Plus's
    `Menus\Main\stats_menu.xml`. The engine is part of the list of rows: in Hardcore it counts six Status
    subpages and moves between them itself on Up and Down (keyboard and pad), it finds the three buttons by
    their ids (53, 55, 57), writes their label text, and writes `visible` and `target` on them when the Hardcore
    state changes. So the file cannot drop the three tiles, cannot hide them by `visible`, and has to show
    something for the subpages 3, 4 and 5.
    The change, in a copy of VUI+'s file: the three buttons stay as they are and stand off the screen; the three
    needs pages are never visible; the subpages 3, 4 and 5 show what 0, 1 and 2 show. What the user sees: CND,
    RAD and EFF only. With the mouse nothing else differs. With the arrow keys or the pad, Down on EFF shows CND
    again, and the list ends at the second EFF (a second round, because the engine still counts six).
    Every tile, id and path of the list's file stays, so the engine and Pip-Boy UI Tweaks (which injects a text
    into the three buttons at the game's start) find what they look for.
    Not chosen: NVCombat version 38 with the player's Hardcore test replaced at the five places of the Stats
    menu that are about the needs rows (0x007DC615, 0x007DC648, 0x007DC714, 0x007DC7C7, 0x007E0073). It would
    give the base game's list of three without the second round, but it changes the DLL of both profiles on the
    day of the freeze, for one key press at the end of a list. It is the next candidate if the user dislikes the
    second round in play; the menu's other seven Hardcore tests are about healing and stay as they are. Also not
    chosen: a script that sets `visible` at each opening (the engine writes it back at a change of the Hardcore
    state, and Up and Down would still count six); empty tiles in place of the buttons (Pip-Boy UI Tweaks' path
    into them would be gone); Hardcore off (decision 16).
    Not removed: needs lines on the item cards of food and water, if the game shows them with the needs off
    (not read; told to the user).
18. **The pass freezes both profiles and drives the copy and the original; the user's look replaces a driven
    check of Part A3** (2026-12-07; the user: no test of each step, the Pip-Boy is the user's to check).
    - The freeze (Part B) holds both profiles' folders, `[NoDelete] MU Needs Off` and `[H] Sleep Wait Hardcore
      Needs`. `final_freeze.py` gets the second profile in Part A3: it stops when the two profiles differ in
      more than the two lines of decision 16.
    - The common path is driven in the copy (Part C) and in the original (Part D), as written. The new profile
      is not driven. Its difference from the copy is made of the list's own files only (the rates, the list's
      `HealingSystems.ini`, the drain line, VUI+'s menu file, the wait menu mod), and the original profile runs
      all of them in Part D. Everything of ours is on in the copy and runs in Part C, the new menu file in leg
      3's twenty openings of the Pip-Boy. No file of ours is on only in the new profile. What no driver runs:
      our set together with rising needs. Nothing of ours reads the needs (grep over our sources,
      `offline/heavy-answers.md`, 4), so the first sitting in the new profile is that check (Part F).
    - The user's look, before the freeze (Part A3, step 7): one short start of each profile. It replaces what
      Part A2 did with a driver and pictures. Its answer starts Part B. The lane still reads the crash log
      folders after each of these starts, as after any start.
    - Part F: the user picks the profile of the new character. The first sitting in either profile gets step
      4's read, whenever it happens.

19. **Part D is not run again; the original profile stays undriven** (2026-12-07, heavy lane, Part E). The
    start of 22:31 that was to be Part D ran in the copy's profile (`reference/wildcard/final/RESULT.md`), and
    the user quit it after 21 minutes ("çok sıkıldım"). Why there is no second try:
    - The pass rule fails the copy where it crashes and the original does not. The copy did not crash in three
      starts, so no result of the original can change rule 1. This is decision 4's rule, applied to Part D as a
      whole.
    - What else the original's numbers were for is covered or cannot change the verdict. Rule 3's four tests
      are defined against S0, the list's own set on the same save, and the copy's pass 2 has no stop event
      against it. Leg 2's places are at the list's 60 fps cap except Freeside, where a difference would be a
      reading, not a fail. S0's `nvse.log` holds all seven error texts of the copy's starts. Rules 4, 6 and 8
      only write the original's numbers down.
    - Its cost: about 55 minutes that the user has to sit through, the original's saves put back from the
      backup and deleted again, and a profile pick that went wrong once for a reason that is not known.
    What is lost: the pass shows nothing about the original profile on the path, and every "the list's own" in
    the register still rests on reading. Where "The register's lines" and "The common path" say "in both
    profiles", only the copy ran. The user can overrule this and ask for the run; Part D says what it needs.
20. **The heap stays at 800 MiB; the Tick Fix's two unread lock keys stay unread** (2026-12-07, heavy lane,
    Part E; the numbers: `RESULT.md`, rule 4). Committed memory crossed rule 4's line of 720 MiB for 2.0 s in
    start 1 (12 spikes inside loads, at most 732.1 MiB) and for 0.2 s in start 3 (730.5 MiB). Used memory peaked
    at 624.6 MiB, 78 %, in the load of `coc Novac` from Nipton, in both starts. No start froze. The 720 line was
    90 % of 800 with no test behind it. Not chosen: a larger heap now. It would change the frozen set and need
    the path again, and how much address space the process has left at 800 MiB was never measured. Not shown:
    a session longer than 62 minutes; the standing committed level rose from 448 to 653 MiB through start 1. A
    freeze in play with the 00:28 line's chain reopens this: first the process's virtual size at 800 MiB is
    measured, then a larger heap or the Tick Fix's keys are decided.
21. **The new character lives in the copy, needs off** (the user, 2026-12-07, at Part E). `[NoDelete] MU
    Hardcore Performance Needs On` stays frozen and unplayed; a character can be moved there later by a copy
    of its save files (decision 16).

## The register's lines

| Line | Whose, as read | The final pass's try |
|---|---|---|
| 2026-11-29 10:55, JIP `StrCompareCS` under the HUD Editor's mouseover script, a click in the pause menu's load list | the list's by reading; the original not tried yet | Leg 5 of the common path in both profiles: thirty loads by a mouse click on a row of the pause menu's load list, autosave rows where the list has them on its first screen. Each click's row name is noted. |
| 2026-11-30 17:30, `CompileScript` typed in the console | provoked by our method, which is dropped | none |
| 2026-11-30 20:40, Charisma Overhaul, a deleted speaker | provoked by the sweep's delete | none |
| 2026-12-01 00:28 and 01:45, the deadlock at the heap's limit | the game's own code at 400 MiB | `fnv_heap.py watch` through the whole path in both profiles. Leg 2 holds the path of those nights (`coc Goodsprings` from the Correctional Facility). A freeze in the original at its 400 MiB is this line in the list's own state. |
| 2026-12-01 01:54, the click on "Benny" in the race menu | D1's, repaired in the patch | Part B reads the twelve races' playable flag in `MU Dragbody Patch.esp`. The user sees the race menu when the new character is made (Part F). |
| 2026-12-02 00:11, 01:06 and 16:09, the lamp's collision | the list's mesh, repaired by `[NoDelete] MU Collision Fixes` | Part B: the mod is on and its two files are the stock ones; the MOPP reader over the frozen set. Legs 4 and 6 fight in the yard with the lamps of play in the copy (decision 5). |
| 2026-12-02 11:55 and 15:45, the save code at 0x00865DFB, an unresolved entry in a creature's list | the list's or the game's; cause not read; the probe's one pass of 2026-12-02 found no bad entry | In both profiles: `fnv_proc264.py once` after every place of leg 2 and after every ten loads of leg 5, with the path's saves following; leg 6's fight with five placed geckos and the user's quit from the pause menu after it in leg 7 (the 11:55 path). A bad entry is noted with the next save's result. |
| 2026-12-02 12:09, JIP's `GetTeammates` under Don't Block Me's loop | not the layer's; what freed the teammate is not read | The copy's start 2: set 6 twice, each with `go`'s readings after the fight, a wait of 60 s and one pass of the probe. |
| 2026-12-03 12:16, Stewie's low-actor update after a `setpos` jump | provoked by the console | none (decision 7) |
| 2026-12-06 21:23:57 and 22:19:58, 2026-12-07 00:45:46, the load crash | the engine's, set off by our marker; closed | none while the plugin is version 37. Every start of the copy reads `set3d guard: installed, a plain node is skipped; bSet3DGuard 1`. A guard line for a reference other than FF0023E5 is copied into the result. |

Two crashes stopped a step and have no line: F6 step 2's try of 2026-11-30 (its log names an NPC of TLD Travelers
and Easy Pete) and F3 step 4's fight E (repaired in version 23). Part A lists them from `MODLOG.md` with each
one's faulting function and what was decided, for Part E.

## The common path

One driver, `tools/wc_final.py`, runs it. The user starts and closes the game. Every console word the driver
types is explained in the light lane's report (`coc` and `cow` move the player to a named place or a cell of the
open world, `tgm` is god mode, `fw` sets the weather at once, `prid` picks a reference by its ID).

Requirements for the tool (Part A):

- No leg reads `NVCombat.log` or needs our plugin. What a leg knows comes from the console's answers, pictures,
  RTSS, `fnv_heap.py` and `fnv_proc264.py`. The command lines are the same in both profiles apart from the output
  folder and one switch, `--original`, which adds the lamp lines of leg 4.
- Each leg is a subcommand. It writes its notes (times, console answers), its pictures and one row of `legs.csv`:
  the leg, start and end time, the result (`ok`, `failed`, `crashed`), the heap's used and committed bytes at its
  end. `run --from <leg>` goes through the legs in order. A leg whose own check fails is marked `failed` and the
  run goes on with the next. A game process that is gone is `crashed` and ends the run.
- The tool never starts or closes the game and types no `load` in the console.
- After a `coc` or `cow` the wait ends when a checked console call answers with the player inside the target; the
  console that a load leaves open is closed by the tool (L1's take did this by a picture and one key tap).
- Console key Right Ctrl (`--console-vk 0xA3`); a reference ID that starts with a digit is picked by `prid`.
- A cue to the user is a message box under 100 characters, as `wc_f3.py` has it. No question is asked in the
  terminal while the game is in front.
- Checked outside the game by `tools/test_wc_final.py` on a stub of the game, as `tools/test_wc_f5.py` does: each
  leg's command order, the stop at a dead process, `--from`, the load list's row choice, `--original`'s lines.

The legs:

0. `start`. The game process is there. `tgm`, read "God Mode enabled." (typed once more if it says disabled).
   The player's place is the start save's spot, within 50 units (the spot from S0's run logs or
   `tools/fos_records.py`); if not, stop. The pad reads as not connected; if it is connected, the cue asks the
   user to switch it off. `set gamehour to 12`. One heap reading, one picture.
1. `frame`. `tools/wc_run.py --rifle --seconds 135` twice: pass 1 (not counted), the start save loaded again from
   the pause menu by keys with a picture before Enter (F3, "After step 3", item 9), pass 2 (counted). The reload
   takes under 5 s, read from the RTSS recording's gap, so that the measure is the same in both profiles. If the
   keys cannot drive the menu, the cue asks the user to load the row.
2. `travel`. Fourteen places, in this order: Primm; the Bison Steve Hotel's lobby; the NCR Correctional Facility's
   yard (the lab spot of `F3Lab`); Goodsprings by `coc Goodsprings` from the yard; the Prospector Saloon; Nipton;
   Novac; Boulder City; Camp McCarran's concourse front; Freeside; the Strip; the Tops' casino floor; the Fort;
   the yard again. At each: `set gamehour to 12`, the travel line, the wait, `fw 000FFC88` outdoors, one heap
   reading, one pass of `fnv_proc264.py once --out <folder>/proc264.jsonl --label <place>`, then 40 s under RTSS
   (3 s still, a full slow turn in 14 s, 6 s forward, the turn back, still) and a picture. Part A turns each
   place into a `coc <editor ID>` or `cow <worldspace> <x> <y>` read from `FalloutNV.esm` and writes the table
   here. A place that cannot be resolved without doubt is dropped and named. No DLC place: a console jump into
   a DLC skips its start scripts, a state no play reaches. McCarran, Freeside and the Strip are the crowded
   places of decision 10.

   The table (Part A, read from `FalloutNV.esm` on 2026-12-07; records, rejected candidates and doubts:
   `reference/wildcard/final/offline/places.md`; the same list is `PLACES` in `tools/wc_final.py`). An exterior
   place is reached when `GetInWorldspace` reads 1 and the player's cell is within one of the grid; an interior
   when `GetInCell` reads 1. No place was dropped.

   | # | Place | Line | Check |
   |---|---|---|---|
   | 1 | Primm | `coc PrimmCentral` | WastelandNV -14, -13 |
   | 2 | Bison Steve Hotel, lobby | `coc BisonSteve01` | in BisonSteve01 |
   | 3 | NCR Correctional Facility, the yard | `cow WastelandNV -9 -7`, then the lab spot by `SetPos` (x -33183.6, y -26005.3, z 5917.1 + 20, facing 180) | WastelandNV -9, -7 |
   | 4 | Goodsprings | `coc Goodsprings` | WastelandNV -18, 0 |
   | 5 | Prospector Saloon | `coc GSProspectorSaloonInterior` | in it |
   | 6 | Nipton | `coc Nipton` | WastelandNV -8, -23 |
   | 7 | Novac | `coc Novac` | WastelandNV 5, -9 |
   | 8 | Boulder City | `coc BoulderCity` | WastelandNV 12, 5 |
   | 9 | Camp McCarran, in front of the terminal | `cow WastelandNVmini 1 -6` | WastelandNVmini 1, -6 |
   | 10 | Freeside | `coc FreesideCentral` | FreesideWorld -1, 0 |
   | 11 | The Strip | `coc StripStation` | TheStripWorldNew 0, 0 |
   | 12 | The Tops, casino floor | `coc TOPSCasino` | in it |
   | 13 | The Fort | `coc TheFort` | WastelandNV 22, 11 |
   | 14 | The yard again | as 3 | as 3 |

   Doubts named in `places.md`: McCarran's cell comes from where the terminal's doors arrive (the cell has no
   editor ID); Freeside has two worldspaces and `FreesideCentral` is the one with Silver Rush, the Atomic
   Wrangler and the King's school; `PrimmCentral` is where Vikki and Vance's door arrives, `Primm` is the south
   part of the town. The lab spot is the player's place before set 8 moved him aside
   (`reference/wildcard/f3/step7b/r1/fight8-place.json`).
3. `pipboy`. In the yard: twenty openings of the Pip-Boy (Tab, 3.5 s, Tab, 3 s) under RTSS (decision 14 of the
   port plan: a gap over 50 ms at an opening).
4. `fight1`. With `--original` first: `prid 000A6763`, `disable`, `GetDisabled` read 1, and the same for
   000A6776. Then four Powder Gangers (0016BA6B) at set 5's spots as `wc_f3.py place` puts and checks them,
   released with `StartCombat player`. The player stands in `tgm`, faces them and holds fire. 75 s: 15 s for the
   start and 60 s of fighting. The readings `go` takes after a fight; survivors killed; one pass of the probe.
5. `saves`. In the yard: one named save `FinalYard` by console; ten pairs of quicksave and quickload; then thirty
   loads from the pause menu's load list by the mouse (Esc, Load, the game's cursor moved by relative mouse steps
   onto a row, a picture, a click). The row is an autosave row where the first screen has one, taken in turn; the
   row's name is noted before the click. The list's order is the saves folder's order by write time, so the tool
   reads the folder before each click. One pass of the probe after every ten loads. The leg ends with the pause
   menu's load of `FinalYard`, so the player stands in the yard again.
6. `fight2`. Set 7's five geckos (0010CD73), `StartCombat player`, 75 s, no hurt line, the player in `tgm`
   holding fire. Nothing is killed or removed after it.
7. `end`. One heap reading, one pass of the probe, a picture. The cue: "Done. Quit from the pause menu." The tool
   waits up to ten minutes for the process to end and notes the time.

Around the path, by the light lane, in every start: before "hazır", `Get-Process FalloutNV, ModOrganizer`; both
crash log folders and `%LOCALAPPDATA%\CrashDumps` listed; RTSS running; `tools/fnv_heap.py watch <folder>/heap.csv
--ms 100` started in the background once the game runs. After the exit: the three folders listed again,
`nvse.log` copied, in the copy `NVCombat.log` copied and moved as "Rules for every step" says, `overwrite` listed,
the exe's hash checked (518C87F5), `tools/rtss_frames.py sum` for each recording.

The path takes about 55 minutes: leg 1 six, leg 2 twenty-five, leg 3 three, leg 4 four, leg 5 twelve, leg 6
three, the rest two.

## Crashes and freezes inside the final pass

- A freeze is handled as the notes say (a capture timeout and "Responding False": `fnv_heap.py once`, the 32-bit
  minidump by `tools/fnv_dump32.ps1`, then kill; a capture timeout with the heap still changing is not a freeze).
- In every case the light lane copies the crash log from both folders, the newest dump of
  `%LOCALAPPDATA%\CrashDumps`, and the save a `BSFile` line names with its `.nvse`, into the start's folder.
- In the copy: one line in the crash register. If the call trace or the stack names NVCombat, a file of a
  `[NoDelete] MU` mod or one of our scripts: stop the sitting, heavy lane. Otherwise the user starts the game
  again (CONTINUE), and the driver goes on with `run --from` the leg after the one that crashed. The crashed leg
  is run once more before leg 6. A second crash on the same leg, or a third crash in the sitting: stop, heavy
  lane.
- In the original: no register line; the crash is written into the start's result as the original's. The user
  starts again (LOAD, the newest row), the driver goes on from the next leg. Three crashes: the start ends there
  and what ran is reported.
- A leg marked `failed` is not repeated by the light lane. More than three failed legs in a start: stop, medium
  lane (the tool).

## Part 0. The user's answer

Answered 2026-12-07, after this plan and the list below were shown: "set tamam, eklemek istediğim bir şey yok"
(the set is complete, nothing to add). So none of the wishes below is built, each stays as it stands, and the
freeze of Part B starts when Part A is done. The user raised no objection to decisions 5, 11 and 12, which were
named as open to overrule; they hold as written. After that answer, on the same day, the user asked about the
needs shown in the wait menu; decision 15 answers it with one mod switched off (Part A2), before the freeze.
After A2 the user asked for two profiles and for the Pip-Boy's needs rows to go in the needs-off one (decisions 16
to 18, Part A3), also before the freeze.

The freeze cuts off everything that is not built. Open wishes on record, as they were put to the user:

- The backward walk while aiming (the list's reversed walk), or a try of Enhanced Animations (A1).
- Sight at night: `iLightNight` 15 as it is, and the world's limit (a) (F8).
- Death against a rival stays a reload (F7's design, item 15).
- "Stay hidden and never start the fight" for NPCs, outlined and not built (F10).
- How damage feels; the user wanted more play before judging (S6, answer 5).
- The held RB with the weapon holstered, a free slot on the pad (F6).
- The far objects' repair, to be judged in normal play (L1).

Had the user added something, it would have been built and judged as a step of its own first. Part B's step 3
still stops if the set's counts or keys differ from "The set as it stands".

## Part A. The tools (medium lane, Opus 5.5)

Files to make or change, all under `D:\Projects\New Vegas Mods\mash-ups`:

1. `tools/final_freeze.py`, new.
   - `make --mo2 <instance> --out <folder>` writes: the mods on only in the copy and only in the original; the
     plugins only in each; whether the mods and plugins both profiles share stand in the same order in both
     (the list's own order is kept); `manifest.csv` with SHA-256, size and write time of every file in the
     copy's profile folder except `saves`, in every mod folder that is on only in the copy,
     `overwrite\Root\FalloutNV.exe` and `C:\ProgramData\ReShade\ReShade32.dll`; `ini_keys.txt` with the keys of
     "The set as it stands" and their values; `list_touched.txt` with every file under `mods\` outside the
     `[NoDelete] MU` folders that was written after the install ended (the time from `docs/wildcard-install.md`
     or `MODLOG.md`); `original_vs_backup.txt`, the original profile's folder against
     `C:\Modlists\_backup\20261126-original`.
   - `verify --mo2 <instance> --against <folder>` computes the same again and prints "frozen set unchanged" or
     each difference.
   - Check: `make` into a scratch folder gives 38 and 9 mods, 5 and 5 plugins; `verify` right after it prints
     "frozen set unchanged"; with one byte changed in a scratch copy of a listed file it names that file.
2. `tools/esp_overlap.py`: a way to count a plugin that is already in the profile at its own place. Run for the
   five plugins that are only in the copy. Expected for `DragbodyMerge.esp` with `MU Dragbody Patch.esp` after
   it: no lost value beyond the ones D1's part 3 decided to leave (`reference/wildcard/d1/`); a row outside that
   list goes to the heavy lane before Part C. For `pipboy2500_newfeat.esp`, `Dynamic Controller.esp` and
   `RoniPiplight.esp`: every "lost" and "both" row is listed for the heavy lane. Also: no active plugin of the
   copy names a master that is not active before it.
3. A reader for the twelve races of `DragbodyMerge.esp` in the winning record (`tools/dragbody_patch.py` if it
   has one): each one's playable flag. Expected: 12 of 12 not playable; the patch's SHA-256 begins D1F23988.
4. `tools/mopp_check.py` over the copy as on 2026-12-02 (F3, "Step 7, crash 1, read", `copy.csv`). Expected: the
   only files with keys beyond their data are the two lamp files in `World7.bsa`, and the loose files of
   `[NoDelete] MU Collision Fixes` (SHA-256 begin a47522dd83ce9890 and d3452e49d6215b1e) stand above them.
5. `tools/wc_final.py` and `tools/test_wc_final.py`, as "The common path" says, with `run --short` for the
   rehearsal: leg 0, leg 1's first pass only, two places of leg 2, two openings in leg 3, one ganger in leg 4,
   two quick pairs and three list clicks in leg 5, one gecko in leg 6, leg 7.
6. `tools/final_compare.py`, new: from the two starts' folders it writes `reference/wildcard/final/compare.md`.
   Per leg: both results, the RTSS numbers (median, p95, p99, largest, frames over 33.4 ms), the heap at the
   leg's end, the probe's bad entries. Per start: the heap's peaks used and committed, the crash logs, the error
   lines of `nvse.log` that the other start lacks, and for the copy the fault lines and guard lines of
   `NVCombat.log`. For pass 2 of leg 1 the stop rule's four tests, the copy against the original and against
   S0's numbers. It marks each number that crosses a limit of "The pass rule" and writes no verdict.
7. The unit tests of version 37's source run without a new build of the DLL (both PASSED lines), and the
   installed DLL's hash is the one recorded at version 37's build. If the tests cannot run without building, the
   build goes to a scratch folder and the installed file is not replaced.
8. Read on disk: what writes `0xC0_Init_Save.fos` (both profiles hold it, written 2026-11-26 14:51:28), for Part
   F's move of the saves. Each script mod's own debug switches (`MU Aim Assist`, `MU Pad Tap`, `MU Flashlight`)
   and the values that mean off, for `ini_keys.txt`. The AuxVar each of the three start scripts writes, for Part
   C's first check (the precompile line in `nvse.log` is no proof that a script ran).
9. The two crashes without a register line ("The register's lines"), listed in
   `reference/wildcard/final/offline/unlisted-crashes.md`.
10. The rehearsal: one start of the copy (the user starts with CONTINUE and closes the game from the pause menu),
    `load S0Frame` by `tools/wc_f3_frame.py cload`, then `wc_final.py run --short`. It shows what the stub cannot:
    the wait after a `coc`, the mouse in the pause menu's load list, the readings without `NVCombat.log`. The
    rehearsal's saves stay in the copy's folder (Part F moves the whole folder). A crash in it is handled by the
    stop rule as in any session. After it CONTINUE is on a line without the marker.
11. The exact commands, the expected output of each and the line "stop and report if the output differs" are
    written into Parts B, C, D and F of this file, and leg 2's table of places. `NOTES.md`, "Tool state", gets
    the new tools.

Not to be touched in Part A: the copy's lists, INIs and mod folders; the original profile; any file of the
list. No game start other than the rehearsal.

Hand up to the heavy lane: a place of leg 2 that would need a quest state; a leg that cannot be made to run
without `NVCombat.log`; a row of item 2 outside D1's list; a debug switch of item 8 that is on.

## Part A2. One mod off, checked in the wait menu (medium lane, Opus 5.5; before Part B)

Decision 15. The lines of Part B's head; `$P = "$M\profiles\$C"`.

1. The game and MO2 closed (`Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` prints nothing).
   `modlist.txt`, `plugins.txt` and `loadorder.txt` of `$P` are copied to `C:\Modlists\_backup\$D-before-swhc\`
   and their SHA-256 written down. In `$P\modlist.txt` the line `+[H] Sleep Wait Hardcore Needs` (line 1312 on
   2026-12-07) becomes `-[H] Sleep Wait Hardcore Needs`; encoding and line endings are kept. Check: the file and
   its backup have the same number of lines and differ in that one line.
2. `python tools/final_freeze.py make --mo2 $M --out <a scratchpad folder>`: `mods_enabled_copy 1032` and
   `mods_only_original 10`, the new name being `[H] Sleep Wait Hardcore Needs`; every other count as in Part A's
   item 1; the plugin-order line of Part B's step 3. The counts the tool expects are set to these, so that Part
   B's printout names nothing but that line.
3. One start of the copy. The user: MO2 with the copy's profile, CONTINUE, "hazır", no window switch until the
   cue. The driver opens the wait menu (T), takes a picture, moves the hours to 24, takes a picture, and closes
   the menu without waiting. Expected in both pictures: under the hours no row with a water, food or sleep icon
   or the letters H2O, FOD, SLP; the Wait button lit at 24 hours; no message box. Then `player.getav Hunger`,
   `Dehydration` and `SleepDeprevation` read 0.00. The user quits from the pause menu. How the menu is driven is
   the medium lane's choice; a new subcommand gets its case in the stub test.
   In the same start the medium lane may run the fights' spot check that Part A left unrun (its choice).
4. After the exit: no new file in either crash log folder or in `%LOCALAPPDATA%\CrashDumps`; `nvse.log` has no
   error line that the rehearsal's (`rehearsal/r2/`) lacks; `plugins.txt` and `loadorder.txt` have the SHA-256
   of step 1 (MO2 writes its lists at the exit; another order is decision 13's stop); `modlist.txt` still has
   the `-` line.
5. Written by this part: Part B step 3's printout and "The set as it stands" in this file, where step 2 gave
   another number than they name; one item in `reference/wildcard/final/offline/README.md` with the two
   pictures; `NOTES.md`, "Tool state", if a tool changed; one entry in `MODLOG.md`.

Not to be touched: the original profile, the mod's own folder, any other line of the lists.

Hand up to the heavy lane: the wait menu shows a fault without the mod (a part missing, an error box, a button
that does nothing). Then the `+` line is put back first; the next candidate is an MU copy of the mod's
`SleepWaitMenu\_Root.xml` that takes the rate as 0 when the setting is 0, with `bPreventDeath=0`. Also: needs
icons that the user still sees somewhere else, with a picture of them.

## Part A3. The needs-off mod, the Stats menu file and the needs-on profile (medium lane, Opus 5.5; before Part B)

Decisions 16, 17 and 18. The game and MO2 are closed for steps 1 to 6. The lines of Part B's head, and:

```
$N = "[NoDelete] MU Hardcore Performance Needs On"; $P = "$M\profiles\$C"; $Q = "$M\profiles\$N"
$MS = "$M\mods\[NoDelete] MU Settings"; $X = "$M\mods\[NoDelete] MU Needs Off"
$V = "$M\mods\[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)\Menus\Main\stats_menu.xml"
```

1. `Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` prints nothing. Backup to
   `C:\Modlists\_backup\$D-before-presets\`: `modlist.txt`, `plugins.txt` and `loadorder.txt` of `$P`, and the
   whole folder `$MS`. Written down: the SHA-256 of those three lists, of `$MS\Config\EnhancedMovement.ini`,
   `$MS\Config\HealingSystems.ini`, `$MS\NVSE\Plugins\Tweaks\GameSettings\MU_NoNeeds.ini` and of `$V`.
2. The mod folder `$X`, made as the other MU mods were (a `meta.ini` like `$MS`'s):
   - `MU_NoNeeds.ini` and `HealingSystems.ini` are moved from `$MS` to the same paths under `$X`;
     `EnhancedMovement.ini` is copied to `$X\Config\`. Check: the three files under `$X` have step 1's SHA-256;
     `$MS` no longer holds the two moved files.
   - In `$MS\Config\EnhancedMovement.ini` the line `bDrainH2O=0` becomes `bDrainH2O=1`; encoding and line endings
     are kept. Check: against `$X`'s copy one line differs; against `$M\mods\FNV Wild Card Hardcore INI
     Tweaks\Config\EnhancedMovement.ini` two lines differ (`iSprintSpeedBonus`, `bAgilityAffectsSpeed`).
3. The menu file `$X\Menus\Main\stats_menu.xml`, made from `$V` by a script, `tools/needs_off_menu.py` (new):
   exact text replacements, each anchor found the stated number of times or the script stops and writes
   nothing; encoding and line endings of `$V` kept; `--check` builds again and compares with the installed
   file. `$V` itself is not changed. The replacements (line numbers are `$V`'s on 2026-12-07):
   - One comment line before `<menu name="StatsMenu">`: a copy of Vanilla UI Plus's file for `[NoDelete] MU
     Needs Off`, what is changed, `docs/final-pass.md` decision 17. No `--` inside the comment.
   - After line 191 (`<user0> 0 </user0>` of `stats_status_container`) one new line:
     `<_MUPage> <copy src="me" trait="user0"/> <mod> 3 </mod> </_MUPage>` (the file uses `<mod>` at line 2781).
   - `<copy src="parent" trait="user0"/>` becomes `<copy src="parent" trait="_MUPage"/>` in six lines: 201, 274
     and 302 (`_selected` of the CND, RAD and EFF buttons) and 482, 1042 and 2117 (`visible` of
     `stats_player_head`, `stats_radiation_container` and `stats_effects_container`). The other `user0` lines
     stay: `io` is the menu's tab, `me` is a meter's own value, lines 338, 366 and 394 are the three needs
     buttons' own, and the lines after 2181 belong to other containers (`stats_status_container` is lines 173
     to 2181).
   - `<_x> <copy src="sibling" trait="_x"/> </_x>` becomes `<_x> -5000 </_x>` in the three needs buttons (lines
     336, 364, 392). Nothing else in the three buttons changes.
   - The `<visible>` block of `stats_dehydration_container` (lines 1345 to 1355), of `stats_hunger_container`
     (1599 to 1609) and of `stats_sleep_container` (1855 to 1865) becomes `<visible> 0 </visible>`. Nothing
     inside the three containers changes.
   Checks: `$V` has step 1's SHA-256. A line compare of the new file with `$V` shows the changes above and no
   other line: 2 lines added, 9 lines changed, three blocks of 11 lines each replaced by one line. The `<id>`
   lines of both files are the same list in the same order. `needs_off_menu.py --check` prints that the
   installed file equals a rebuild. No enabled mod of the copy above Vanilla UI Plus holds a
   `Menus\Main\stats_menu.xml` other than `$X`.
4. `$P\modlist.txt`: one new line `+[NoDelete] MU Needs Off` directly above `+[NoDelete] MU Settings`; encoding
   and line endings kept. Check: the file and its backup differ in that one added line.
5. The new profile: `robocopy $P $Q /E /XD saves /XF *.bak-*` (exit code under 8), an empty folder `$Q\saves`,
   and `S0Frame.fos` with `S0Frame.nvse` copied into it from `$S` (`.fos` SHA-256 begins 22C0D8FC6A383E8A), so
   that CONTINUE has a save there. In `$Q\modlist.txt`: `+[NoDelete] MU Needs Off` becomes `-[NoDelete] MU Needs
   Off`, and `-[H] Sleep Wait Hardcore Needs` becomes `+[H] Sleep Wait Hardcore Needs`. Check: the two
   `modlist.txt` files differ in exactly those two lines; every other file of `$Q` outside `saves` has the bytes
   of its file in `$P`. `Select-String -LiteralPath "$M\ModOrganizer.ini" -Pattern '^selected_profile'` still
   names the copy.
6. `tools/final_freeze.py` and `tools/test_final_freeze.py`: a third profile, `--needs-on` (default `$N`).
   `make` writes `needs_on_vs_copy.txt` (the `modlist.txt` lines that differ; whether every other file outside
   `saves` is equal) and adds to `manifest.csv` the files of `$Q` outside `saves` and of `$M\mods\[H] Sleep Wait
   Hardcore Needs`; `verify` covers them. `make` exits 1 with a line that starts `needs-on differs:` when the
   two profiles differ in more than decision 16's two lines. `EXPECT_COUNTS` gets the new numbers. Then `python
   tools/final_freeze.py make --mo2 $M --out <a scratchpad folder>`: expected `mods_enabled_copy 1033`,
   `mods_only_copy 39`, every other count as Part B's step 3 names it, the plugin-order line of decision 13,
   `Probe.sForm = 'FF0023E5'` (Part B's step 2 empties it), and for the new profile two lines and nothing else.
   What it prints is written into Part B's step 3 and into "The set as it stands".
7. The user's look (decision 18): two short starts, the user's own, no driver and no pictures by the lane.
   Before them the lane lists `$S` by write time and says which save CONTINUE loads in the copy. Said to the
   user in Turkish, in the terminal, before the first start:
   - The copy: MO2 with `[NoDelete] MU Hardcore Performance`, CONTINUE. Pip-Boy, Stats: the list on the left
     shows CND, RAD and EFF and no H2O, FOD, SLP. Down three times (arrow key or pad): CND shows again; that
     second round is known (decision 17). T: the wait menu has no rows for water, food or sleep. Quit from the
     pause menu.
   - The new profile: MO2 with `[NoDelete] MU Hardcore Performance Needs On`, CONTINUE (Yes on the "content no
     longer present" dialog). Pip-Boy, Stats: six rows, H2O, FOD and SLP among them. T: three rows under the
     hours. Quit from the pause menu, pick the copy's profile again in MO2, close MO2.
   After each start the lane lists both crash log folders and `%LOCALAPPDATA%\CrashDumps` (nothing new
   expected; a crash is handled by the stop rule as in any session). After the second: `plugins.txt` and
   `loadorder.txt` of both profiles have step 1's SHA-256 (another order is decision 13's stop); the two
   `modlist.txt` files still differ in exactly the two lines; `selected_profile` names the copy;
   `final_freeze.py make` into a scratchpad folder prints what step 6 wrote down.
   The user's answer for each profile is written into the README's item in the user's words.
8. Written by this part: one item in `reference/wildcard/final/offline/README.md`; Part B's step 3, the last
   line of its step 6 and "The set as it stands" in this file; `NOTES.md`, "Tool state" (the new tool, the new
   option); one entry in `MODLOG.md`; in `docs/wildcard-port.md`, S5's item 1, where the three files are now.

Not to be touched: the original profile; Vanilla UI Plus's folder; `[H] Sleep Wait Hardcore Needs`' folder;
NVCombat; any other line of the lists; any other file of `[NoDelete] MU Settings`.

Hand up to the heavy lane: the user dislikes the second round of CND, RAD, EFF (the candidate is decision 17's
version 38); the Stats page shows a fault after a second try at the file (a row that is still there, a page that
stays empty, a part missing), the file being taken out of `$X` first so that the list's page is back; needs rows
or icons the user still sees somewhere else in the copy, with where; another plugin order in either profile
after a start.

## Part B. The freeze and the checks on disk (light lane; the game and MO2 closed)

Written by the medium lane on 2026-12-07 (Part A item 11). Every command runs in PowerShell from
`D:\Projects\New Vegas Mods\mash-ups`, after these lines (the date is the freeze's day, `yyyyMMdd`):

```
$M = "C:\Modlists\FNV Wild Card"; $F = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\final"
$C = "[NoDelete] MU Hardcore Performance"; $S = "$M\profiles\$C\saves"; $D = (Get-Date -Format yyyyMMdd)
$N = "[NoDelete] MU Hardcore Performance Needs On"
$env:PYTHONPATH = "D:\Projects\universal-modder;D:\Projects\New Vegas Mods\mash-ups\tools"
```

0. Answered 2026-12-07: the copy's plugin order stays (decision 13), `pipboy2500_newfeat.esp` stays (decision
   14), one mod is switched off (decision 15), two profiles (decisions 16 to 18). Part B starts when Part A3 is
   done and the user has answered the look at both profiles: its item, with the user's words, is in
   `reference/wildcard/final/offline/README.md`. If that item is missing, the light lane does not start Part B.
1. `Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` prints nothing.
   `Get-ChildItem -LiteralPath "$M\overwrite\Root\Crash Logs", "$M\[NoDelete] Stock New Vegas\Crash Logs" |
   Sort-Object LastWriteTime | Select-Object -Last 3 Name, LastWriteTime`: the newest log names are written into
   the report (none newer than the last session's).
2. `python tools/nvc_ini.py --mo2 $M set Probe.sForm=`, then `python tools/nvc_ini.py --mo2 $M show Probe`:
   expected `sForm =` with nothing after it. This is the freeze's only change.
3. `python tools/final_freeze.py make --mo2 $M --out $F\freeze` (about 60 s). Expected in its printout: `counts:
   mods_enabled_copy 1033, mods_enabled_original 1004, mods_only_copy 39, mods_only_original 10, separators_copy
   33, separators_original 33, plugins_lines_copy 235, plugins_lines_original 235, plugins_only_copy 5,
   plugins_only_original 5, list_files_dated_in_the_future 357` (10 is decision 15's, 1033 and 39 decision 16's;
   Part A3's run of 2026-12-07 19:11 printed exactly these, `offline/a3/make.txt`), then `needs-on vs copy:
   modlist.txt lines differ: 11 +[NoDelete] MU Needs Off -> -[NoDelete] MU Needs Off, 1313 -[H] Sleep Wait
   Hardcore Needs -> +[H] Sleep Wait Hardcore Needs; other files 11 equal, 0 not, 1 not compared` (the one not
   compared is `archives.txt`, MO2's own), then under "not as expected" the one line `shared plugins not in the
   same order: {'index': 94, 'copy': 'more rads in the ass.esp', 'original': 'tfrp - l38 control room
   overhaul.esp'}` (exit 1; decision 13 keeps that order), and nothing else: no line starting `needs-on
   differs:`. `freeze\original_vs_backup.txt` has `modlist.txt: equal but 11 disabled MU lines MO2 added` and
   `equal` for every other file but `saves/...` lines (12 if MO2 has meanwhile added `-[NoDelete] MU Needs Off`
   to the original's list, as it added the other 11 when that profile was opened; any other count is a stop).
   `freeze\ini_keys.txt` has `Sprint.bDrainH2O` `'0'` ok for the copy (from `[NoDelete] MU Needs Off`) and `'1'`
   ok for `needs_on` (from `[NoDelete] MU Settings`).
4. The backup:
   `robocopy "$M\profiles\$C" "C:\Modlists\_backup\$D-frozen\profile" /E /XD saves /NFL /NDL` and
   `robocopy "$M\profiles\$N" "C:\Modlists\_backup\$D-frozen\profile-needs-on" /E /XD saves /NFL /NDL` (exit
   codes under 8), then for each MU folder under 200 MiB:
   `Get-ChildItem -LiteralPath "$M\mods" -Directory | Where-Object { $_.Name -like '`[NoDelete`] MU*' } |
   ForEach-Object { $s = (Get-ChildItem -LiteralPath $_.FullName -Recurse -File | Measure-Object Length -Sum).Sum;
   if ($s -lt 200MB) { robocopy $_.FullName "C:\Modlists\_backup\$D-frozen\mods\$($_.Name)" /E /NFL /NDL | Out-Null;
   $_.Name } }`. The names it prints go into the report.
5. `Copy-Item -LiteralPath "$S\S0Frame.fos" "$S\FinalStart.fos"; Copy-Item -LiteralPath "$S\S0Frame.nvse"
   "$S\FinalStart.nvse"; foreach ($e in "fos","nvse") { (Get-Item -LiteralPath "$S\FinalStart.$e").LastWriteTime =
   Get-Date }` (Copy-Item keeps the old write time; the new one makes CONTINUE take it). Then
   `Get-ChildItem -LiteralPath $S -Filter *.fos | Sort-Object LastWriteTime -Descending | Select-Object -First 3
   Name, LastWriteTime`: `FinalStart.fos` first. `(Get-FileHash -LiteralPath "$S\FinalStart.fos").Hash` begins
   22C0D8FC6A383E8A.
6. The checks of Part A again on the frozen files (results of Part A: `reference/wildcard/final/offline/README.md`):
   - `python tools/esp_overlap.py --mo2 $M --profile $C --check-masters`: last line `no master fault`.
   - `python tools/race_playable.py --mo2 $M --profile $C "$M\mods\[NoDelete] MU Dragbody - Over My
     Dragbody\DragbodyMerge.esp"`: `152 races in DragbodyMerge.esp: 152 not playable, 0 playable, 0 unknown` and
     `MU Dragbody Patch.esp SHA-256 D1F2398868E0251A...`.
   - `python tools/dragbody_patch.py --mo2 $M --profile $C --plugin "$M\mods\[NoDelete] MU Dragbody - Over My
     Dragbody\DragbodyMerge.esp" --out <scratchpad>\MU Dragbody Patch.esp --report <scratchpad>\report.txt
     --restore-npc NVDLC01Christine --restore-armor NVDLC01ChristineOutfit`: the new file's SHA-256 equals the
     installed one's (D1F2398868E0251A...).
   - `uv run tools/mopp_check.py mo2 <scratchpad>\copy.csv $M $C` (about 25 s): its last line `nifs 22774 trees
     5355 packed 5328 over 2 problems 0 errors 0`; the two rows with `over` above 0 are `parkinglotlight02.nif` and
     `nv_parkinglotlight02.nif` of `World7.bsa`.
   - `powershell -NoProfile -File tools\final_unit_tests.ps1 -Scratch <an empty scratchpad folder>` (about 4
     minutes): `ALL TESTS PASSED`, `STUB TEST PASSED`, `exit 0`, `installed NVCombat.dll SHA-256
     6A05D62293321923...`.
   - `python tools/needs_off_menu.py --mo2 $M --check` (Part A3, step 3): `installed stats_menu.xml equals a
     rebuild from Vanilla UI Plus's file, SHA-256 0A392F3A89487971; [NoDelete] MU Hardcore Performance: above
     Vanilla UI Plus ['[NoDelete] MU Needs Off']`, exit 0. Then the same with `--profile $N`: the same line with
     `[NoDelete] MU Hardcore Performance Needs On: above Vanilla UI Plus none`.
7. xEdit, by the user's hand at the light lane's word: MO2 with the copy's profile, "xEdit (Basic)", only the
   five plugins of the copy ticked (`DragbodyMerge.esp`, `MU Dragbody Patch.esp`, `pipboy2500_newfeat.esp`,
   `Dynamic Controller.esp`, `RoniPiplight.esp`; xEdit loads their masters by itself), then "Check for Errors"
   on each of the five, then xEdit closed without saving anything. The light lane reads
   `C:\Modlists\FNV Wild Card\Modding tools\xEdit\FNVEdit_log.txt` (its write time must be the session's; if it
   is not, the newest `*log*.txt` under `$M\overwrite`): the lines after each "Checking for Errors in" line.
   Expected: no error line for `MU Dragbody Patch.esp`. Error lines of the other four are the authors' and are
   listed for Part E. An error in our patch: medium lane (`tools/dragbody_patch.py`), and the freeze is made
   again after the repair.
8. `python tools/final_freeze.py verify --mo2 $M --against $F\freeze`: last line `frozen set unchanged` (exit 0).
   Lines starting `note:` are allowed (the game's own INI writes, MO2's list files written again with the same
   bytes); a line starting `DIFFERENCE:` is not.

Stop and report: any output that differs from the expected one. No repair in this lane.

## Part C. The copy (light lane; the commands are written here by the medium lane)

The lines of Part B's head, and `$G = "$M\[NoDelete] Stock New Vegas"`, `$O = "FNV Wild Card - Hardcore -
Performance Mode"`, `$K = "$env:LOCALAPPDATA\CrashDumps"`. `<start>` below is the start's folder
(`$F\copy\start1`, `$F\copy\start2`, `$F\original\start1`).

Around every start (C and D), by the light lane:
- Before "hazır": `Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` (nothing before the user
  starts MO2); `Get-Process RTSS, steam` (both run); the newest three files of `"$M\overwrite\Root\Crash
  Logs"`, `"$G\Crash Logs"` and `$K` written into the report; the user has switched the pad off.
- At "hazır": `Get-Process FalloutNV` runs; then in the background `python tools/fnv_heap.py watch <start>\heap.csv
  --ms 100` (it ends with the game).
- After the game's exit: the three folders listed again; a new crash log copied into `<start>\crash\`, the newest
  dump of `$K` too if it is new, and the save a `BSFile` line names, with its `.nvse`, into `<start>\saves\`.
  `Copy-Item -LiteralPath "$G\nvse.log" <start>\nvse.log` (the game writes its logs into `$G` and starts them
  anew at each start; `$M\overwrite\Root\nvse.log` is a file of 2026-12-01, Root Builder has not moved one since).
  In the copy `NVCombat.log` is copied from `$G` to `<start>\NVCombat.log` and moved as
  `docs/wildcard-port.md`, "Rules for every step", says. `Get-ChildItem -LiteralPath "$M\overwrite" -Recurse -File
  | Sort-Object LastWriteTime | Select-Object -Last 20 FullName, LastWriteTime` into the report.
  `(Get-FileHash -LiteralPath "$M\overwrite\Root\FalloutNV.exe").Hash` begins 518C87F5. `python
  tools/rtss_frames.py sum` with every `<start>\rtss_*.csv` and `<start>\frame_pass*\rtss.csv`.
- A crash or a freeze: "Crashes and freezes inside the final pass" above. After the user's new start, the
  driver goes on with `python tools/wc_final.py --mo2 $M --out <start> [--original] run --from <the next leg>`;
  the crashed leg once more, alone, before leg 6: `python tools/wc_final.py --mo2 $M --out <start> [--original]
  <leg>`. `legs.csv` keeps both rows.

Before: `python tools/final_freeze.py verify --mo2 $M --against $F\freeze` (last line `frozen set unchanged`).

Start 1, the common path. The user: MO2 with the copy's profile, CONTINUE (Yes on the "content no longer
present" dialog: the save comes from the original's plugins), "hazır".
1. `python tools/wc_final.py --mo2 $M --out $F\copy\start1 start`. Exit 3 ("not on the start save's spot"):
   CONTINUE did not load `FinalStart`; `python tools/wc_f3_frame.py --mo2 $M cload` (it loads `S0Frame` by console;
   in the rehearsal the load took 152 s both times and the tool printed "no new 'state reset' within 150 s"
   though the load ended: read `Select-String -LiteralPath "$G\NVCombat.log" -Pattern 'state reset' | Select-Object
   -Last 1` after it), then the same `start` again.
2. The first check: `python tools/wc_f3.py --mo2 $M console $F\copy\start1 'player.AuxVarGetFlt \"*_MUAA_On\"'
   'player.AuxVarGetFlt \"*_MUPT_On\"' 'player.AuxVarGetFlt \"*_MUFL_On\"'` (the backslashes keep the quotes
   through Windows PowerShell 5.1; without them the console answers "Missing parameter"): the tool prints three
   `(Float) >> 1.00` lines (seen in the rehearsal).
   `Select-String -LiteralPath "$G\NVCombat.log" -Pattern 'NVCombat 37,','set3d guard: installed'`: both found
   (the line reads "NVCombat 37, built ...").
3. `python tools/wc_final.py --mo2 $M --out $F\copy\start1 run --from frame` (about 55 minutes). It prints one
   line per leg (`leg <name>: ok`); the user quits from the pause menu at the cue "Done. Quit from the pause
   menu." and the tool ends.

Start 2, the lab tries. The user: MO2, CONTINUE, "hazır". `<start>` is `$F\copy\start2`.
1. `python tools/wc_f3.py --mo2 $M load $F\copy\start2 F3Lab`. This is the check of F7, "The load crash,
   closed", item 5: `Rival.bLog` stays 0, the tool's notes name the signal "no 'rival load:' line 40 s after 'a
   load starts'", and "state reset" comes within 120 s of "a load starts". Passed: one line under F7, "The load
   crash, the tools, done". Not passed: item 5's other branch, and the INI key is back at 0 before the sitting
   ends.
2. Set 6 twice (a, then b): `python tools/wc_f3.py --mo2 $M place $F\copy\start2\a 6`; the light lane reads
   `fight6_placed.png` (all men seen in open ground); `python tools/wc_f3.py --mo2 $M go $F\copy\start2\a 6`; a
   wait of 60 s; `python tools/fnv_proc264.py once --out $F\copy\start2\proc264.jsonl --label set6a`. Between a
   and b: `python tools/wc_f3.py --mo2 $M load $F\copy\start2 F3Lab`. Then b the same with `\b` and `set6b`.
3. `Select-String -LiteralPath "$G\NVCombat.log" -Pattern 'set3d guard: ref'`: each line for a reference other
   than FF0023E5 is copied into the result.
4. The user quits from the pause menu.

After: a save that a crash log names is copied to `reference/wildcard/final/copy/saves/`. No save is deleted;
Part F moves the whole folder. `python tools/final_freeze.py verify --mo2 $M --against $F\freeze`.

## Part D. The original profile (light lane; the commands are written here by the medium lane)

Not run in the original profile, and not run again (decision 19). The start of 2026-12-07 22:31 by these lines
ran in the copy's profile; its files are in `$F\original\start1` and are read as the copy's third start
(`RESULT.md`). The text below stays as the method, in case the user asks for the run. It then needs three things
that this text lacks:

- Before `snap`, the original's 14 save files are copied back from `C:\Modlists\_backup\20261126-original\profiles\$O\saves`
  into `$M\profiles\$O\saves`. After `restore` they are deleted again (the user's order of Part F), and `verify`
  prints its 14 lines for them and nothing else.
- Right after "hazır", before the driver starts: `Select-String -LiteralPath "$G\nvse.log" -Pattern 'NVCombat'`
  prints nothing. A line there means the copy's profile runs: the user quits and nothing is driven.
- The user is told the length before the start: about 55 minutes with the game in front. `run --from <leg>`
  splits the path over two sittings if that is too long.

The lines of Part B's and Part C's heads; `<start>` is `$F\original\start1`.

Before, with the game and MO2 closed (L1's "Before the sitting", by a tool now):
`python tools/profile_restore.py snap "$M\profiles\$O" "C:\Modlists\_backup\$D-original-before-final"
$F\original\original_before.txt`: it prints "<n> files hashed into ...".

The start. The user: MO2, the profile `FNV Wild Card - Hardcore - Performance Mode`, LOAD, the row
`Save 2   Spike  Goodsprings  00 17 07`, "hazır". The driver: `python tools/wc_final.py --mo2 $M --out
$F\original\start1 --original run` (leg 0 checks the spot; leg 4 disables the two lamps first). The user quits
from the pause menu at leg 7's cue, picks the copy's profile again in MO2 and closes MO2.

After: the saves a crash log names are copied to `reference/wildcard/final/original/saves/`. Then L1's step 16:
`python tools/profile_restore.py restore "$M\profiles\$O" "C:\Modlists\_backup\$D-original-before-final"
$F\original\original_before.txt`: it prints each file copied back or deleted and ends with "folder as before"
(exit 0); "CANNOT PUT BACK" or "STILL DIFFERENT" is the stop below. `Select-String -LiteralPath
"$M\ModOrganizer.ini" -Pattern '^selected_profile'` names the copy. `overwrite` is listed. `tools/wc_f3.py visit`
is not used in this profile, and no save of the copy is loaded in it.

Then, with both starts done: `python tools/final_compare.py --copy $F\copy\start1 --original $F\original\start1`
writes `$F\compare.md` and prints its count of LIMIT marks.

Stop and hand up: a file of the original profile that cannot be put back.

## Part E. The verdict (heavy lane)

Decided 2026-12-07 (heavy lane): the copy passes. The verdict, rule by rule with its numbers, is
`reference/wildcard/final/RESULT.md`. Rules 1, 2, 3, 5, 6, 7 and 8 are passed. Rule 4's line was crossed and 800
MiB stays (decision 20). Part D is not run again (decision 19). The new character lives in the copy (decision
21). The rules below stay as they were written; where one names the original's start, `RESULT.md` says what
stood in for it.

Inputs: `final_compare.py`'s `compare.md`, the starts' folders, Part B's outputs, the crash register.

The pass rule:

1. Crashes and freezes. A crash of the copy on a leg where the original crashed with the same faulting function
   is the list's. Any other crash of the copy is read from its log and dump. Ours (NVCombat, an MU mod, a site
   the plugin patches, a record our plugins changed): the pass fails, the fault is repaired as a step, and the
   parts it touches are run again. Not ours and not met again on the leg's second run: a register line, no fail.
2. The lab tries. A crash in set 6 with the 12:09 line's trace: the try is run once in the original by a way
   that needs no `NVCombat.log`, and the line is decided from the pair. No crash: the line is closed as not met
   again.
3. Frame time. Pass 2 of leg 1 in the copy against the original's, by the stop rule's four tests (median or p99
   more than 0.1 ms over, a frame of 50 ms or more, a fifth frame over 33.4 ms, a frame over 33.4 ms that is
   neither a console step nor one of the 65.5 s pair). Per place of leg 2: a median more than 1.0 ms over the
   original's or a p99 more than 3.0 ms over it is read (Claude; no test behind these two numbers). At McCarran,
   Freeside or the Strip the first comparison is one more measurement with `Sight.bOn` 0 (decision 10).
4. The heap. The copy's peak committed memory at or under 720 MiB (90 % of 800): 800 MiB holds and the Tick
   Fix's unread keys stay unread. Above it: decided here, with the numbers. The original's numbers are written
   down; a freeze at its 400 MiB is the 00:28 line.
5. Logs. `NVCombat.log` has no fault line and every start has the guard's "installed" line. Guard lines for
   references other than FF0023E5 are counted: each means the original takes that write in play. Error lines of
   the copy's `nvse.log` that the original's lacks are each traced to a mod of the set or read. The line of
   Weapon Based Hands Clip Distance at a load is the list's (`docs/feature-plan.md`, "Open").
6. The probe. A bad entry in either profile is set beside the next save's result, for the 11:55 and 15:45 lines.
7. Part B's checks all gave their expected output.
8. The new profile is not driven (decision 18). It passes with the copy when both `verify` runs of Part C
   print "frozen set unchanged" (so the two profiles still differ in decision 16's two lines only) and the
   user's look of Part A3 found the needs rows there. A crash of the original in Part D with a needs script, the
   wait menu mod or `HealingSystems` on its stack is named in the result as one the new profile can meet too.

Written by this part: `reference/wildcard/final/RESULT.md`; the register's last column, one sentence per line
with its result; `docs/wildcard-port.md` and `docs/feature-plan.md`, the state and "Open"; what the user is told
about the original profile's own faults that the pass showed.

## Part F. The cleanup and the new character (light lane, then the user)

Steps 1 and 2 are done (2026-12-07). Left: steps 3 and 4.

1. Done. `verify` printed 14 `DIFFERENCE` lines, all for the original profile's saves that step 2 deleted, and
   nothing else (`reference/wildcard/final/verify_after_cleanup.txt`). From now on `python tools/final_freeze.py
   verify --mo2 $M --against $F\freeze` prints those 14 lines and exits 1; any other `DIFFERENCE` line is a stop.
2. Done another way: at the user's order the saves of all three profiles were deleted, not moved (decision 12).
   All three `saves` folders are empty and `selected_profile` names the copy (read 2026-12-07 23:19). The step as
   it was written: at the user's yes, with the game and MO2 closed: `robocopy $S "C:\Modlists\_backup\$D-spike-saves" /E /MOVE
   /NFL /NDL` (exit code under 8), then `Get-ChildItem -LiteralPath $S` prints nothing and the backup folder holds
   as many files as `$S` held (count both before the move). `0xC0_Init_Save` goes with the rest: the list's "New
   Game Initialization Script" (`gn_Init.txt`) writes it again at the start of a new game
   (`reference/wildcard/final/offline/reads-item8.md`). `Select-String -LiteralPath "$M\ModOrganizer.ini" -Pattern
   '^selected_profile'` names the copy. The new profile's `saves` folder (Part A3's `S0Frame` and the user's
   look's `Autosave - 6`) is moved the same way, to `C:\Modlists\_backup\$D-spike-saves\needs-on`, and is then
   empty too.
3. The new character lives in the copy, `[NoDelete] MU Hardcore Performance`, needs off (the user, 2026-12-07;
   decision 21; a character stays in its profile unless its save files are copied over). The user plugs the pad
   in, starts MO2, reads the profile box (it names the copy; the game's launcher settings are not opened), starts
   a new game and plays through Doc Mitchell's house to Goodsprings. The user's own check of the profile, in Doc
   Mitchell's house: the Pip-Boy he hands over is the handheld one, and its Stats page lists CND, RAD and EFF
   only. A Pip-Boy on the wrist means the original profile runs, six rows mean the needs-on profile: the user
   quits and says so, and nothing is played further in that game (the start of 22:31 on 2026-12-07 ran in
   another profile than the one meant, cause not known).
   This first sitting is the pass's last check, because no recorded test ran the game's opening with the set (the
   one new game with our mods, on 2026-12-01, crashed in the race menu after 1 min 51 s, before the repair): the
   race menu (the game's four races), the Pip-Boy handed over with the handheld set (on a woman the female mesh,
   decision 14), the needs settings from the first minute, and in the copy the wait menu and the Pip-Boy's Stats
   page without needs rows (decisions 15 and 17). The needs-on profile stays unplayed; its first sitting,
   whenever it comes, is the first play of our set with rising needs (decision 18).
4. After that sitting one light session reads, first, which profile ran: `Get-ChildItem -LiteralPath
   "$M\profiles\$C\saves"` lists the new saves, the `saves` folders of `$N` and `$O` are still empty (all three
   were empty before the sitting), and `Select-String -LiteralPath "$G\nvse.log" -Pattern 'NVCombat; version 37'`
   finds its line. Saves in another profile's folder: stop, heavy lane. Then both crash log folders and
   `%LOCALAPPDATA%\CrashDumps` (the commands of Part C's "Around every start"), `Select-String -LiteralPath
   "$G\NVCombat.log" -Pattern 'fault','set3d guard'` (expected: the guard's "installed" line and three lines
   that only hold the letters "fault", F10's table line with `npc_default`, the engine values line with
   `fVanityModeForceDefault` and the exit line's "0 faults"; any other line is a fault, and a guard line for a
   reference is copied into the report) and the error lines of `$G\nvse.log`
   (expected: the seven texts of `RESULT.md`, rule 5, and no other). Clean: the final pass is done and the
   character goes on as the real game. A fault: heavy lane, before the character goes further. A crash log that
   names `SSHQMalcolmHolmes` (0010596B), in this sitting or any later one: heavy lane (`RESULT.md`, rule 7). The first sitting in the other profile, whenever the user plays
   it, gets the same read. After the first sitting in the needs-on profile also: `(Get-FileHash -LiteralPath
   "$M\profiles\$N\falloutprefs.ini").Hash` equals the copy's file's hash, unless the user changed a setting in
   the game's options (asked); a launcher rewrite as in Part A3 (`offline/README.md`, "Step 7, not foreseen") is
   put back from the copy's file at the user's yes.

From then on the stop rule's register goes on for the user's play. A change to the set is a new decision of the
user's, not a step.

## Not known when this was written

- How MO2 came to run the copy's profile at the start of 22:31 on 2026-12-07 that was meant for the original
  (`RESULT.md`; `mo_interface.log` holds only MO2's later session). Part F's steps 3 and 4 check the profile of
  the new character's sitting.
- Whether the game's CONTINUE picks the save by write time. Leg 0's check and the fallback in Part C cover it.
- Whether relative mouse steps can put the game's cursor on a chosen row of the pause menu's load list. The
  rehearsal shows it. If not, the thirty clicks of leg 5 are the user's, by the cue.
- Whether `coc` and `cow` write an autosave in this list. If the first screen of the load list has no autosave
  row, leg 5 clicks the rows it has, and the result says so.
- MO2's rule for `lockedorder.txt`. Its code is not read; four locked plugins stand off their index in the copy
  (decision 13). `verify` before and after each start shows whether the order moved.
- Whether a rad effect with a duration gives its magnitude each second (decision 13's reading of Campfire
  Cookin's foods). It changes no decision.
- Answered in Part A3 (the user's look, 2026-12-07): the copy's Stats page shows CND, RAD and EFF, the second
  round on Down does not bother the user, the wait menu has no needs rows, no needs seen anywhere else; the
  needs-on profile shows six rows and the wait menu's three. MO2 kept the plugin order in both profiles (the
  lists have step 1's SHA-256 after both starts). Still not read: whether a tile far off the screen can take the
  pad's focus (none was seen to).
- Answered in Part A3: the needs-on profile's `falloutprefs.ini` was rewritten by the game's launcher, which the
  user opened from MO2 to untick Windowed (16 display keys to the launcher's preset). The copy's bytes were put
  back; Windowed is the list's setting (OneTweak's borderless window). Part B's `needs_on_vs_copy.txt` and Part F
  step 4 show such a write if it comes again.
- Why MO2 wrote the copy's `fallout.ini` at xEdit's launch in Part B and at the game's launch of Part C start 1
  (its Gamebryo plugin's save path and archive invalidation keys, the read-only flag cleared by the list's
  remembered choice) but at no launch or profile pick before 2026-12-07 19:46. Since Part C start 1 both profiles
  hold MO2's bytes (`offline/README.md`, "Part C start 1, the fallout.ini write"), and with the keys there MO2
  writes nothing (the original's file has kept its 2026-11-26 write time). Until Part F no MO2 tool but the game
  is started; `verify` before each start shows any other write.
- Answered in Part A: `0xC0_Init_Save` is written by the list's "New Game Initialization Script"; `mopp_check.py`
  takes about 25 s over the copy.
- Answered in the rehearsal: the start spot, the load list's rows, `GetInCell` and `GetInWorldspace`, the AuxVar
  quotes (see `offline/README.md`, item 10). Still open: the original's load list (whether `Save 2` is on its
  first screen; if not, the driver's cue asks the user to load it) and the dialog-free reload there.
