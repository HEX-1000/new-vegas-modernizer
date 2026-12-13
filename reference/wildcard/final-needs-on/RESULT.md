# The needs-on profile's pass: result

Written 2026-12-13 (afternoon) by the middle lane (Opus 5.5), by `docs/final-pass-needs-on.md`, "The pass rule".
No line of "Hand up to the heavy lane" was met in N-C2, so the verdict is the middle lane's (N10). Sources:
`N-C-handup.md` and `start1/` (N-C, 09:19 to 10:39), `start2/` (N-C2, 12:00 to 12:07), `offline/`, `freeze/`,
`MODLOG.md` of 2026-12-13.

## Verdict

The needs-on profile, `[NoDelete] MU Hardcore Performance Needs On`, passes. All seven rules are met. The heap
stays at 800 MiB. The set is frozen in `freeze/` (made 2026-12-13 after N-C2's exit). Next: N-D, the new
character's first sitting.

What this pass does not show:

- A session longer than N-C's 80 minutes in three processes.
- The game's opening and the set with rising needs (N-D).
- What the game reads for the nine display keys of N9 (below, rule 7).
- What made the Freeside load fault (register line 1) and why Crash Logger's handler failed there.

## The runs

| run | pid | what | end |
|---|---|---|---|
| N-C 1, 09:17 | 9784 | start, frame, travel p00 to p08 | crash at `coc FreesideCentral`, 09:58:29 |
| N-C 2, 10:00 | 2084 | start, travel (all 14), clinic, shop | crash at `coc aaaMilleniaShopNV`, 10:35:14 |
| N-C 3, 10:37 | 2104 | the shop | the same crash, 10:39:22 |
| N-C2, 11:56 | 16064 | start, the first check, the shop twice, end | the user's quit at the cue, 12:07:00 (23 s after it) |

Every process loaded `FinalStart` (SHA-256 22C0D8FC6A383E8A...); leg 0 read the start spot (-69316.59, 2218.77)
each time. The pad read 0.

## Rule 1, crashes and freezes: met

- N-C's three crashes, read in `N-C-handup.md`: the Freeside load (not ours, not again on leg 2's second run)
  and the shop twice (the list's record, decision N12). Both go into the register (below).
- N-C2: no crash and no freeze. No file newer than N-C's in `overwrite\Root\Crash Logs`, `[NoDelete] Stock New
  Vegas\Crash Logs` or `%LOCALAPPDATA%\CrashDumps` (newest: `CrashLogger.2026-12-13-10-39-22.log`,
  `FalloutNV.exe.2104.dmp`).
- The shop with the repair (`fixes/millenia-shop-vendor/`, installed as `[NoDelete] MU Millenia Shop Fix`,
  SHA-256 3F1B57CB60D395FA...): `coc aaaMilleniaShopNV` twice, `coc Goodsprings` between, no fault. Rule 6 has the
  pictures.

## Rule 2, frame time: met

Leg 1's pass 2 (N-C 1, `start1/frame_pass2/rtss.csv`, 8027 frames): median 16.68, p99 16.91, largest 41.96 ms,
three frames over 33.4 ms. S0: 16.68, 16.92, 41.08, four. The 36.81 ms frame at 27.02 s is the Shift+W frame of
the stop rule (N11); the two others (33.91 and 41.96 ms at 55.97 and 57.23 s) are the console step before the
rifle. No stop event.

Leg 2, second run (N-C 2), p99 / largest ms against the copy's start 1 p99: Primm 16.95 / 52.16 (no recording in
the copy), Bison Steve 16.90 / 17.20 (16.88), yard 16.90 / 17.02 (16.90), Goodsprings 16.88 / 17.02 (16.87),
Prospector 16.88 / 17.04 (16.89), Nipton 16.95 / 82.42 (16.95), Novac 16.91 / 17.07 (16.94), Boulder City
16.89 / 17.31 (16.88), McCarran 16.91 / 17.06 (16.88), Freeside 22.19 / 24.60 (20.60), Strip 16.91 / 17.10
(16.91), Tops 19.60 / 21.50 (18.03), Fort 16.90 / 17.12 (16.91), yard again 16.92 / 17.11 (16.88). No place is
3.0 ms over the copy's p99. Freeside is 1.59 ms over, the Tops 1.57 ms. Medians 16.68 everywhere but Freeside
16.72 and the Tops 16.69. All in `start1/rtss_sum.txt`. N-C2 recorded no frames.

## Rule 3, the heap: met

| | needs-on | copy start 1 |
|---|---|---|
| committed after legs 0 and 1 | 457.1 (N-C 1) | 448.3 |
| committed after leg 2, all 14 places | 658.8 (N-C 2, legs 0 and 2 only) | 638.2 |
| peak used | 645.5 (N-C 1, the load of Novac from Nipton) | 624.6 |
| peak committed | 755.9 (N-C 2); 755.6 (N-C 1, four readings over 710) | 723.5 |
| N-C2: peak used / committed | 371.9 / 474.4 (12:04:12, the second `coc aaaMilleniaShopNV`) | |
| N-C2: in the shop (`fnv_heap.py once`) | 278.5 / 457.0, then 285.6 / 457.0 | |

N7's lines are not reached: no reading of 780 MiB or more, and 658.8 after leg 2 is under 680. The 658.8 has no
leg 1 before it; the copy's 638.2 had. `fnv_heap.py vm` after leg 2: 1399.0 MiB free below 4 GiB, largest free
block 1109.3 MiB, committed 2040.1, reserved 656.9.

## Rule 4, logs: met

- `NVCombat.log`: every process has "NVCombat 37, built Dec  7 2026 12:59:38" and "set3d guard: installed". N-C2's
  exit line: "exit message 1: 10427 camera frames, 0 faults" (N-C's three processes crashed and have no exit
  line). Three matches of "fault", the same three texts as `RESULT.md` of 2026-12-07, rule 5: F10's table line
  (`npc_default`, `creature_default`), the engine values line (`fVanityModeForceDefault`) and the exit line. No
  guard line for a reference.
- `nvse.log` (`start2/nvse.log`; N-C's in `start1/crash*/`): 13 lines matching `error|fail|cannot|unable`, the
  same 7 texts as on 2026-12-07: Main And Pause Menus Overhaul's `MAPMOCallbackMenuModeSCRIPT` error with its
  three follow-up lines, and three `RegisterCommand` lines whose command names hold "Fail". No new text, so the
  list for N-D's read is these 7 and no other.
- `FalloutNV.exe` in `overwrite\Root`: SHA-256 begins 518C87F5.
- `overwrite` after N-C2: `CellOffsets\mil-Shop.esp\WastelandNVmini.fco` rewritten at 11:56:37, the game's start
  (16924 bytes; the folder is of 2026-12-09). By reading it is the cell-offset cache of the changed plugin. Also
  `Config\zebumper\zebumper's cross mods config.ini` at 12:00:01, as at N-C 2's start. Both outside the freeze.

## Rule 5, N-B and N-C2's checks: met

- N-B, steps 0 to 10 (`MODLOG.md`, 2026-12-13 morning): every step its expected output; xEdit "Errors found: 0"
  in `mil.esp`, `mil_Add-On.esp`, `mil-Shop.esp` and `Another Millenia+Addon Compat.esp`.
- N-C2 step 1: `fixes/millenia-shop-vendor/build.py`. The input is the list's file (62,830 bytes, SHA-256
  18DA1338...). In NPC_ 0700BFE2 `FGGS` and `FGTS` go from 84 to 200 bytes (116 zeros each), the record's data
  751 to 983, the group `NPC_` 6666 to 6898, the file 63,062 bytes. Its own checks pass; all seven NPC_ records
  have `FGGS` 200, `FGGA` 120, `FGTS` 200. `test_build.py`: ALL PASSED.
- Step 3: one new line 2 in the needs-on `modlist.txt`, `+[NoDelete] MU Millenia Shop Fix`; against the backup
  of N-B step 8 that is the one change.
- Step 4: `tools/final_freeze.py` takes a line whose mod the copy's file does not name as a row of its own;
  `tools/test_final_freeze.py`: ALL PASSED.
- Step 5: `build.py --status` "the installed file is the build"; `no master fault`; the overlap of the MU file
  the same 7 lines as the list's (`offline/overlap_mil-Shop.esp_fix.txt`); `vfs_winners.py` `7365 files, 131
  LOSES, 30 DIFFERS`, one more `DIFFERS` row, `mil-Shop.esp` (`offline/winners.md`); `make` with 15 lines and 4
  plugins, no `needs-on differs:` line, decision 13's line only under "not as expected"; `verify` "frozen set
  unchanged".

## Rule 6, the clinic and the shop: met

- The clinic (N-C 2, `start1/clinic_00.png` to `_11.png`, `clinic_sheet.png`): `NVMedicalStudentAM` 000ED4DF in
  one outfit in all 12 pictures, the light coat; `GetEquipped 0010C876` 1 before and after. Taken from 300 units
  behind him (he faces the blackboard). The changing outfits were not met without Dustin's save, as N8 foresaw.
- The shop (N-C2, `start2/shop_1.png`, `shop_2.png`): the vendor "Century" 5300C5DB behind the counter, with a
  bald head, a beard and a body, his name under the crosshair, no missing-model mark, in both pictures.
  `GetDisabled` 0, `GetDead` 0, in the cell both times. How the face's values 22 to 50 look was not judged
  beyond this: the face shows.

## Rule 7, the last `verify`: met

After N-C2's exit, the saves moved (below): `verify` "frozen set unchanged" (`start2/verify_after.txt`); then
`make` again into `freeze/` (the 11:51 freeze kept as `freeze-20261213-1151`, the 09:08 one as
`freeze-20261213-0908`) and `verify` "frozen set unchanged". After the user closed MO2 (12:13), `verify` once
more (`start2/verify_after_mo2_close.txt`): "frozen set unchanged", with notes that MO2 rewrote `initweaks.ini`
and `lockedorder.txt` with the same bytes.

N9 did not happen as written. The game's exit did not write `falloutprefs.ini`: the file is still the one of
2026-12-12 22:52:45 (SHA-256 DF7B1395D7EA1B92...), the same bytes as before the start
(`start2/falloutprefs_before.ini`), so no `DIFFERENCE` line came and there was nothing to take into the freeze.
Its nine keys keep the reset's values (`bFull Screen=1`, `bDrawShadows=1`, `iActorShadowCountInt=6`,
`iActorShadowCountExt=6`, `fSpecularLODStartFade=2000`, `fLightLODStartFade=3500`, `iMaxDecalsPerFrame=10`,
`bForceHighDetailReflections=1`, `fBlockLoadDistanceLow=50000`); `falloutcustom.ini` holds the list's. By reading,
the list's NVTF ends the process at the quit without the game's own write (`bFastExit = 1` in `Wild Card Base INI
Tweaks\NVSE\plugins\NVTF.ini` and three more NVTF INIs of the list); not tried. So the 22:52:45 file is the
launcher's reset, never a write of the game, and the exit tells nothing about which file the game reads for
these keys. The window: the user has seen the game full screen since the install, which is OneTweak's borderless
window (`BorderlessWindow = true`, MODLOG 2026-12-13). Whether shadows were drawn was not looked at. The line of
"Hand up" ("the game opens in exclusive full screen or with shadows") was not seen; if the user sees shadows or
an exclusive full screen in N-D, it goes to the heavy lane. Read in the game with `GetINISetting` if needed.

## Saves

Every file of the needs-on `saves` folder (26: Pete's, N-C's autosaves, `FinalStart`) was moved to
`C:\Modlists\_backup\20261213-needs-on-saves\`, each SHA-256 the same after the move; the folder is empty. N-C2
wrote no save.

## Observed by the user in N-C (N15)

- The Goodsprings exit message ("edit your character one last time / travel onward") came up several times in leg
  2; the Spike save is from before Goodsprings' exit. The user clicked "Travel onward".
- At McCarran, the yard and the saloon the player stood inside geometry or near the ceiling for a while.
- Both came with travel by `coc` from that save, which the new character does not do. Why was not read. If either
  shows in N-D with doors or fast travel, the user says so and it goes to the heavy lane.

## The crash register

Two lines (N13):

- 2026-12-13 09:58:29, `coc FreesideCentral` from McCarran, needs-on: an access violation reading 0x60 at
  `FalloutNV.exe` 0x00CC0E29 in the engine's cell load (Windows' dump `start1/crash/FalloutNV.exe.9784.dmp`; Crash
  Logger's handler failed in its own `vsprintf_s`, so no log). Not ours; not again on leg 2's second run.
- 2026-12-13 10:35:14 and 10:39:22, `coc aaaMilleniaShopNV`, needs-on: C0000417 in the race's FaceGen loop at
  0x00652AF0, the vendor's 84-byte `FGGS`/`FGTS` in the list's `mil-Shop.esp`. Repaired by N12
  (`[NoDelete] MU Millenia Shop Fix`); twice without a fault in N-C2.

## N-D, the first sitting (added the same afternoon)

The user's new game, about 12:21 to 12:27, through Doc Mitchell's house to Goodsprings: the user's checks met;
no new crash file; `NVCombat.log` 0 faults at the exit, no guard line for a reference; `nvse.log` the 7 texts
and no other; `verify` "frozen set unchanged" (`sitting1/`). The heap watch was not run, so N7's sitting lines
were not read. Clean: the pass is done.
