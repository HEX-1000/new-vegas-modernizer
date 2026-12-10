# Final pass, Part A: the offline checks (2026-12-07, medium lane, Opus 5.5)

The game and MO2 were closed. Nothing in the copy, the original profile or the list was changed. Part B runs
items 2, 3, 4 and 7 again on the frozen files and expects the results below.

## Item 1, `tools/final_freeze.py`

`make` into the scratchpad (15:40): mods only in the copy 38, only in the original 9; plugins only in each 5 and
5; 235 lines in each `plugins.txt`. Enabled mods without separators: 1,033 and 1,004 (33 separators each; the
plan's 1,066 and 1,037 count them). Manifest 6,366 files. The shared mods stand in the same order; the shared
plugins do not (`plugins.md`, the last section). Keys: all at the plan's values except `Probe.sForm`, still
`FF0023E5` (Part B step 2 empties it). `original_vs_backup.txt`: `modlist.txt` equal but for 11 disabled
`[NoDelete] MU` lines MO2 added; `plugins.txt`, `loadorder.txt` and every other file equal. `verify` right after:
"frozen set unchanged". `make` takes about 60 s.
Stub test `tools/test_final_freeze.py`: all passed (a byte changed in a manifest file is named; a new list file
and a moved shared plugin are differences; a list INI the game rewrote is a note).
The game rewrites 25 of the list's INIs at each start (Stewie's Tweaks and others, written 15:28 to 15:31 at the
copy's last start). `verify` prints them as notes with their changed lines, not as differences. 357 files of
TYPE4 and More Modest T4 carry the date 2037-12-31 from their archive; they are counted apart.

## Item 2, the plugins only in the copy: `plugins.md`

No master fault. The Dragbody patch built again from today's copy equals the installed file byte for byte, so no
value is lost beyond D1's decided ones. `pipboy2500_newfeat.esp`'s rows are listed there for the heavy lane.
Found: six shared plugins moved in the copy between 2026-11-26 and 11-30; for `Campfire_Cookin'_NoAddiction.esp`
it changes 16 food records' winner (PerkOut.esp in the copy, Campfire Cookin' in the original). For the heavy lane
before Part B.

## Item 3, the races: `races.txt`

152 of 152 races of `DragbodyMerge.esp` not playable in their winning record; the twelve the patch overrides are
won by `MU Dragbody Patch.esp` (SHA-256 D1F23988...).

## Item 4, MOPP: `mopp/copy.csv`, `mopp/run.log`

`uv run tools/mopp_check.py mo2 <csv> "C:\Modlists\FNV Wild Card" "[NoDelete] MU Hardcore Performance"`, 25 s:
22,774 NIFs, 5,355 trees, 2 with keys beyond their data, 0 problems, 0 errors. The two are
`parkinglotlight02.nif` and `nv_parkinglotlight02.nif` in `World7.bsa` (Wild Card Optimization Patch 01: 463
triangles, keys to 472). `[NoDelete] MU Collision Fixes` holds both as loose files (12 triangles, 12 keys;
SHA-256 begins A47522DD83CE9890 and D3452E49D6215B1E), which win over any archive.

## Item 7, version 37's tests

In the scratchpad (`t37\run_tests.cmd`): the host test built from `plugin/test` and run, then the stub test built
and run on the installed `NVCombat.dll` itself (copied beside it; the stub loads `..\NVCombat.dll`). No DLL was
built. Both lines: "ALL TESTS PASSED", "STUB TEST PASSED". The installed DLL's SHA-256 6A05D62293321923... equals
version 37's build (`docs/feature-plan.md` line 10040), `plugin/build` and `plugin/dist`.

Kept as `tools/final_unit_tests.ps1 -Scratch <empty folder>` for Part B's step 6.

## Items 5 and 6, `tools/wc_final.py` and `tools/final_compare.py`

`tools/test_wc_final.py` runs every leg against a simulated game (console answers as ConsoleOut.txt shows them,
the pause menu's cursor, load list and dialog, the saves folder): ALL PASSED. Checked: the row choice of the load
list; a `--short` run in the copy and a full run in the original with each leg's commands in order; the lamps of
`--original` before the gangers; `--from`; a process that dies in leg 2 (crashed, exit 2); a wrong start spot (exit
3); the reload of `S0Frame` when `FinalStart` does not exist yet (the rehearsal). Leg 2's places are in
`places.md` and in `PLACES`. `final_compare.py` was run on S0's `rtss.csv` given as both starts' pass 2: no stop
event, and the heap LIMIT mark fires on a made-up peak of 763 MiB committed.

## Item 10, the rehearsal: `../rehearsal/`

Two starts of the copy on 2026-12-07, the user starting with CONTINUE.

- Start 1 (16:11) crashed at 16:20:25 while the driver closed the load list with Esc and the user switched windows
  at the same moment: JIP's mouseover event ran a list mod's UI function (`GetActiveUIComponentFullName` in a
  `Let`), access violation in `StrCompareCS`; nothing of ours on the trace. One line in the crash register
  (`docs/wildcard-port.md`); files in `rehearsal/crash/`. Before it: the start spot (-69316.6, 2218.8, heading
  276.5) after `load S0Frame`; Hunger, Dehydration and SleepDeprevation 0 and `fHCStarvationRate` 0; the three
  AuxVars 1.00; `GetController` 0; the list's geometry and the cursor's scale measured.
- Start 2 (16:29): `wc_final.py --short run` in `rehearsal/r2/`, every leg `ok`, no crash, the game closed by the
  user. Heap at most 312 MiB used, 546 committed. RTSS: no frame over 33.4 ms in any place, the Pip-Boy or the two
  fights; the reload from the pause menu had its loading frames (largest 973 ms) and was in the world 20.9 s after
  the click, the dialog's Yes worked. `coc BisonSteve01` and `cow WastelandNV -9 -7` arrived as checked. Two quick
  pairs; three list loads of autosave rows, 16 to 22 s each; back to FinalYard from row 1.
- Found and repaired in the tool: menu steps lost without a wait, a picture of the unfocused game, Esc in the
  list, rows and scale (all in `NOTES.md`). Both fights found no spot in sight for their man: leg 2's walk had
  left the player 1500 units from the lab spot facing a wall, and the legs still read `ok`. Now each fight puts
  the player back on the lab spot and the leg is `failed` when a man has no spot in sight. Not rerun in the game.
- `FinalStart` was made from `S0Frame` for the rehearsal (Part B step 5's command; Part B makes it again).
- `final_freeze.py verify` after both starts, against a freeze made at 15:40 before the script mods' keys were
  added: no file of the list changed (only those seven new keys, and notes for files rewritten with the same
  bytes).

## Item 8, the reads: `reads-item8.md`

- `0xC0_Init_Save.fos` is written by the list's "New Game Initialization Script"
  (`NVSE\Plugins\Scripts\gn_Init.txt`, `Con_Save 0xC0_Init_Save` then `Con_LoadGame`), enabled in both profiles:
  it saves and loads at the start of a new game, and writes the file again at the next new game. So Part F can
  move it with Spike's saves; the new character's start writes a new one.
- The three script mods' switches: `bDebug=0` in `MUAimAssist.ini`, `MUPadTap.ini`, `MUFlashlight.ini`,
  `Debug_Mode=0` in `Dynamic_Controller_Mod.ini`; none is on. They are now keys of `ini_keys.txt`.
- The AuxVars the start scripts write, all on the player and temporary (`*`): `*_MUAA_On` (1 = the INI's bEnable
  read), `*_MUPT_On` (1 = registered; -1 to -6 a failure's code), `*_MUFL_On` (1). Console:
  `player.AuxVarGetFlt "*_MUAA_On"` and the same for the other two.

## Part A2, one mod off and the wait menu (2026-12-07, medium lane, Opus 5.5): `../a2/`

Done. Part B waits: after A2 the user asked for two profiles (needs off without the Pip-Boy's H2O, FOD, SLP;
needs on), heavy lane first (`docs/final-pass.md`, State).

- Step 1: the three lists of the copy backed up to `C:\Modlists\_backup\20261207-before-swhc\` (SHA-256 modlist
  377cbd8d..., plugins.txt 0ae62f5e..., loadorder.txt 6cfcaaaa...). `modlist.txt` line 1312 is now
  `-[H] Sleep Wait Hardcore Needs` (CRLF kept, 1,417 lines in both, that one line differs; new SHA-256 089c1c90...).
- Step 2: `final_freeze.py make` into the scratchpad printed `mods_enabled_copy 1032, mods_only_original 10` (the
  tenth is this mod) and every other count as Part B step 3 names them; besides those, only the plugin-order line
  (decision 13) and `Probe.sForm = 'FF0023E5'` (Part B step 2 empties it). `EXPECT_COUNTS` is now 10.
- Step 3, one start of the copy (CONTINUE loaded `Autosave - 1`, 17:44 to 18:03). `tools/wc_final.py wait-check`
  (new; stub test case added, ALL PASSED). Try 1 in the Prospector Saloon: `coc` left the player on a wall top,
  "You cannot wait in the air.", the Tab meant to close the menu opened the Pip-Boy (`a2/try1-saloon/`); the place
  is now Goodsprings outdoors. Try 2 reached 23 hours (one Right press lost; `a2/try2-23h/`); now 30 presses.
  Try 3: `a2/wait_1h.png` and `a2/wait_24h.png`: "How long would you like to wait?", the slider, the hours, the date,
  Wait E) and Cancel X); no row with water, food or sleep, no H2O, FOD, SLP, no message box; at 24 hours Wait is
  lit as at 1 hour. `a2/wait_closed.png`: the menu closed without waiting (the date in the picture is unchanged).
  Hunger, Dehydration and SleepDeprevation read 0.00 before and after (`a2/wait-needs.json`).
- The fights' spot check, same start (`a2/fights/`, `--short` legs after `tgm`): travel ok, fight1 ok (the player
  8 units from the lab spot; rB at (0, -2100) in sight, 2139 units, first try), fight2 ok (gkoE at (0, -1500) in
  sight, 1488 units, first try; RTSS 4569 frames, p99 16.93 ms, none over 25 ms; probe 0 NOT forms), end ok (the
  game ended 69 s after the cue; the user fought a little before quitting).
- Step 4: no new file in either crash log folder or in `%LOCALAPPDATA%\CrashDumps`. `nvse.log` (`a2/logs/`) has no
  error-like line that an earlier copy lacks; the rehearsal's own `nvse.log` was never copied, so the compare is
  against `f3/step5/logs_fights/nvse.log` (8 lines against 9, none new). After MO2 closed: `plugins.txt` and
  `loadorder.txt` have step 1's SHA-256, `modlist.txt` has the `-` line and 089c1c90.... New in `overwrite` since
  the start: only `Config\zebumper\zebumper's cross mods config.ini` (62 bytes, a list mod's write).
- Seen, not asked about: the Pip-Boy's Stats page lists H2O, FOD and SLP beside CND, RAD and EFF
  (`a2/try1-saloon/wait_closed.png`). That is the base game's Hardcore page; this mod did not add it. Put to the
  user on 2026-12-07 (Part A2's hand-up rule names needs icons seen elsewhere).

## Part A3, the needs-off mod, the Stats menu file, the needs-on profile (2026-12-07, medium lane, Opus 5.5): `a3/`

Done. The user's look at both profiles is answered; Part B can start.

- Step 1: backup in `C:\Modlists\_backup\20261207-before-presets\` (the copy's three lists, the whole
  `[NoDelete] MU Settings`, `sha256.txt`). SHA-256: modlist 089c1c90..., plugins.txt 0ae62f5e..., loadorder.txt
  6cfcaaaa..., `EnhancedMovement.ini` e18de704..., `HealingSystems.ini` 7a0f9e93..., `MU_NoNeeds.ini` 5f0bf1a4...,
  VUI+'s `stats_menu.xml` 1f92012f....
- Step 2: `[NoDelete] MU Needs Off` made (`meta.ini` copied from MU Settings). `MU_NoNeeds.ini` and
  `HealingSystems.ini` moved, `EnhancedMovement.ini` copied; all three with step 1's SHA-256. MU Settings'
  `bDrainH2O=1` (CRLF kept): one line against the Needs Off copy, two against the list's file
  (`iSprintSpeedBonus`, `bAgilityAffectsSpeed`). MU Settings keeps an empty `NVSE\Plugins\Tweaks\GameSettings\`.
- Step 3: `tools/needs_off_menu.py` (new). Its own checks: each anchor counted and its owning element named, the
  line compare's shape (2 inserts, 9 one-line changes, three 11-to-1 blocks), the `<id>` list, VUI+'s SHA-256. Three
  broken sources made it stop (a second `_x` in the H2O button, a 12-line visible block, a missing anchor). Installed
  file 107,267 bytes, SHA-256 0a392f3a89487971, CRLF; `--check` output in `a3/needs_off_menu_check.txt` (the copy:
  only MU Needs Off above VUI+ holds the file; the needs-on profile: none).
- Step 4: `+[NoDelete] MU Needs Off` above `+[NoDelete] MU Settings` (line 11); the file differs from its backup by
  that line.
- Step 5: `[NoDelete] MU Hardcore Performance Needs On` by robocopy (`*.bak-*` left out), `saves\` with `S0Frame`
  (22c0d8fc...). Its `modlist.txt` differs from the copy's in lines 11 and 1313 only; the other 12 files equal.
- Step 6: `final_freeze.py` with `--needs-on`; `EXPECT_COUNTS` `mods_only_copy` 39; two `ini_keys` rows
  (`Sprint.bDrainH2O` 0 in the copy from MU Needs Off, 1 in the needs-on profile from MU Settings). Found while
  testing and repaired: `verify` matched `ini_keys` rows by profile and key, so the three script mods' `Main.bEnable`
  and `Main.bDebug` were each compared with MUFlashlight.ini's row (four false differences); rows now carry the
  file. Stub test ALL PASSED (21 checks). Printout: `a3/make.txt` (written into Part B step 3).
- Step 7, the user's look. The copy (CONTINUE loaded `Autosave - 5` of 18:03): the user, asked whether Stats showed
  only CND, RAD, EFF, whether the second round after Down bothered them, whether the wait menu or anything else
  showed needs: "yok yok temizdi herşey", then "ilk sorulara cevap verdim bi sıkıntı yoktu diye". The needs-on
  profile (CONTINUE loaded `S0Frame`): "altı satır ve üç satır vardı". No new file in either crash log folder or in
  `%LOCALAPPDATA%\CrashDumps` after either start. `plugins.txt` and `loadorder.txt` of both profiles have step 1's
  SHA-256; `selected_profile` names the copy. The game wrote `Autosave - 6` (19:05) into the needs-on profile.
- Step 7, not foreseen: after the needs-on start two files of that profile differed from the copy's.
  `falloutprefs.ini` was written at 19:01:33, between two game launches MO2 logged at 19:01:09 and 19:01:44 (UTC
  in `logs\mo_interface.log`); 16 display keys went back to the list's values in the launcher's number format
  (`bDrawShadows=1`, `bFull Screen=1`, `iActorShadowCount*=6`, `fLightLODStartFade=3500`, ...), the same as the
  original profile's; `bDisable360Controller=0` and `Auto Move` stayed. Kept as
  `a3/falloutprefs.needs-on.written-19-01-33.ini`; the copy's bytes (f868c318...) put back. The cause, from the
  user afterwards: before the start the user opened MO2's "configure game settings" (the game's launcher, the
  launch of 19:01:09) and unticked Windowed; the launcher wrote its own display preset with it. Windowed is the
  list's setting (OneTweak's `BorderlessWindow = true` in `Wild Card Base INI Tweaks`), so the put-back file is
  right. The user is told not to use the launcher's settings in these profiles.
  `archives.txt` was written by MO2 at the profile selection (19:00:47, before the game): 57 lines, the copy's is
  0 bytes; kept as `a3/archives.needs-on.written-19-00-47.txt`. The game does not read it (the copy runs with it
  empty); `final_freeze.py` no longer compares it ("MO2's own file, not compared").
- After the restore: `make` printed step 6's numbers and lines (`a3/make.txt`, 19:11), `verify` "frozen set
  unchanged".

## Part B, the freeze and the checks on disk (2026-12-07, light lane, then medium lane for step 8): `b/`

Done. Steps 0 to 7 gave their expected output (light lane): freeze made 19:27 (`../freeze/`), backups in
`C:\Modlists\_backup\20261207-frozen\`, `FinalStart.fos` 22C0D8FC..., every step 6 check. Step 7, xEdit by the
user's hand (`FNVEdit_log.txt`, 20:01:59): no error in `MU Dragbody Patch.esp`, `pipboy2500_newfeat.esp`,
`Dynamic Controller.esp`, `RoniPiplight.esp`. `DragbodyMerge.esp`, the authors' errors, for Part E: NPC 0010596B
names faction 0A00696E, which does not resolve; NPCs 0011B15A and 0011B15C have class NULL.

- Step 8, first run: two `DIFFERENCE` lines. The copy's `fallout.ini` was rewritten at 19:46:21, the second MO2
  logged the launch of xEdit (`logs\mo_interface.log`, UTC): `sLocalSavePath` `Saves\` to `__MO_Saves\`,
  `bUseMyGamesDirectory=1` added, `SInvalidationFile` emptied, `Fallout - Invalidation.bsa` first in
  `SArchiveList`, `[Launcher] bEnableFileSelection=1` added, the read-only flag cleared. The written file
  (`b/fallout.copy.mo2-written-19-46-21.ini`, 7ca82259...) equals the original profile's `fallout.ini` byte for
  byte. The second line was `needs_on_vs_copy` following from the first.
- What wrote it: MO2's Gamebryo plugin. Its `prepareProfile` (modorganizer-game_gamebryo,
  `gamebryolocalsavegames.cpp` and `gamebryobsainvalidation.cpp`, read on GitHub) writes exactly these keys when
  `LocalSaves` and `AutomaticArchiveInvalidation` are on and the file does not have them yet; MO2's
  `WriteRegistryValue` clears a read-only flag without asking when `[DialogChoices] clearReadOnly=16384` is
  remembered, and the list's `ModOrganizer.ini` has had that line since before 2026-11-26 (the backup of that day).
  Once the keys are there, a later call writes nothing (the original profile's file has kept its 2026-11-26 14:35
  write time).
- Not known: why only this launch wrote the file. The game launches since 2026-11-26, the launcher's of A3
  (19:01:09) and the profile pick of A3 step 7 (19:24:42) left it at its 2026-11-26 bytes, though the game saved
  into `__MO_Saves` in every start (nvse.log lines) and MO2 wrote `savepath.ini` at some of those launches
  (needs-on 19:01:44, the copy 2026-12-02 15:56:33). The ML1.5 build's code is not read.
- Done (medium lane): the frozen file put back from `C:\Modlists\_backup\20261207-frozen\profile\fallout.ini`
  (a701c3a9..., read-only again), then `verify`: eight `note:` lines (MO2's list files and `savepath.ini` with the
  same bytes) and `frozen set unchanged`, exit 0 (`b/verify-after-restore.txt`). Put back, not accepted, because
  every start of the copy so far ran with those bytes. The needs-on profile's file was not touched (a701c3a9...).
- For the parts after B: no xEdit and no other MO2 tool but the game before Part F. If one is needed, `verify`
  right after it.

## Part C start 1, the fallout.ini write (2026-12-07, light lane, then medium lane): `../copy/start1/`

- The start ran every leg (`run --from frame`, exit 0, no new crash file); results for Part E in the folder.
- The closing `verify` (`verify_after.txt`, and `verify_after_close.txt` after MO2 closed): two `DIFFERENCE`
  lines, the copy's `fallout.ini` a701c3a9 -> 7ca82259 and `needs_on_vs_copy` following from it. The file was
  written at 20:34:23, the game's launch: MO2 started at 20:34:11 (`logs\mo_interface.log`, 17:34:11 UTC, a new
  MO2 session) and Root Builder built at 20:34:23; `savepath.ini`, `archives.txt`, `initweaks.ini` and
  `lockedorder.txt` were written in the same second with the same bytes. So start 1 ran with MO2's bytes.
- The written file is the same as Part B's (`b/fallout.copy.mo2-written-19-46-21.ini`) and the original
  profile's, byte for byte (7ca82259..., 20028 bytes). Against the frozen file: `SLocalSavePath` `Saves\` ->
  `__MO_Saves\`, `bUseMyGamesDirectory=1` added, `SInvalidationFile` emptied, `Fallout - Invalidation.bsa`
  (83 bytes, in `$G\Data`) first in `SArchiveList`, `[Launcher] bEnableFileSelection=1` added. Kept as
  `../copy/start1/fallout.copy.mo2-written-20-34-23.ini`.
- What the game did with each: the saves went to `__MO_Saves` with the frozen bytes too (`nvse.log` of
  2026-12-01 and of start 1). Whether the invalidation BSA is loaded is not read; `falloutprefs.ini` holds the
  older `SArchiveList` and `SInvalidationFile`, and which of the two files wins for a key is not read either.
- Both writes since the freeze came at the first launch of a new MO2 session (19:45:54 and 20:34:11). Every
  `savepath.ini` write (MO2 stores the old `Saves\` there before it switches the path) shows MO2's save code ran at
  earlier launches as well and left the read-only file alone; why it wrote on these two is still not known.
- Decided (medium lane): MO2's bytes are taken into the freeze, not put back. Putting back does not decide what
  the next start runs with, because MO2 can write them again at its next launch; with the keys present MO2 writes
  nothing (the original profile's file has kept its 2026-11-26 14:35 write time through every launch since); the
  copy then has the original's `fallout.ini`, and start 1 already ran with it. This changes Part B's choice
  ("put back, not accepted") for this file only.
- Done, with the game and MO2 closed: the needs-on profile's `fallout.ini` replaced by the copy's (its old
  file kept as `../copy/start1/fallout.needs-on.before-c1.ini`, a701c3a9...), both files read-only. The two
  rows of `../freeze/freeze.json` and `manifest.csv` changed to 7ca82259..., 20028 bytes, 2026-12-07 20:34:23,
  nothing else (the files before: `../freeze/freeze.before-c1-ini.json`, `manifest.before-c1-ini.csv`).
  `verify` then: notes only and "frozen set unchanged", exit 0 (`../copy/start1/verify_after_ini_accept.txt`).
- For Part E, rule 8: start 1's closing `verify` printed the two lines above, both from this write. The
  needs-on profile now differs from the copy in decision 16's two lines only.
- Plan text fixed: the version line reads "NVCombat 37, built ...", so the pattern is `'NVCombat 37,'`; the logs
  are copied from `$G` (the game folder), `overwrite\Root\nvse.log` is a file of 2026-12-01. `PYTHONPATH` for
  `wc_f3.py` and `wc_final.py` is in Part B's head, which Part C uses.

## Item 9, the two crashes without a register line: `unlisted-crashes.md`

F6 step 2 (2026-11-30 15:45:37, 0x00C4B39A, the stack names TLD's hunter and Easy Pete, no plugin of ours, cause
not known, open) and F3 step 4's fight E (2026-12-01 19:33:05, 0x0058615A with NVCombat's strategy hook on the
call trace, repaired in version 23 and checked in step 5).
