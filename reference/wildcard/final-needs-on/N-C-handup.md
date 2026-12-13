# N-C, the driven start of the needs-on profile: hand up (2026-12-13, middle lane, Opus 5.5)

The plan is `docs/final-pass-needs-on.md`. The start was driven 09:19 to 10:39 in three game processes. Two lines of
"Hand up to the heavy lane" are met: a stop event in leg 1's pass 2, and a crash that came again on its second run
(the Another Millenia shop). The pass is not passed; `RESULT.md` is not written. Files: `start1/`.

## What ran

| process | pid | legs | end |
|---|---|---|---|
| 1 (the user's start, 09:17) | 9784 | start, frame, travel p00 to p08 | crash at `coc FreesideCentral`, 09:58:29 |
| 2 (started by the lane through the running MO2, 10:00) | 2084 | start, travel (all 14), clinic, shop | crash at `coc aaaMilleniaShopNV`, 10:35:14 |
| 3 (the same way, 10:37) | 2104 | the shop once more | the same crash, 10:39:22 |

Each process loaded `FinalStart` (SHA-256 22C0D8FC6A383E8A...) and leg 0 read the start spot within 0.1 units.
The pad read 0. The first check (step 3): the four AuxVars 1.00, "NVCombat 37," and "set3d guard: installed",
`MU AM balance: 40 guns cut, 6 shop entries removed`. HUD amber, no MAPMO needs bars (`start_small.png`).
Steps 7 (`end`) and the user's quit did not run: the game never exited by the pause menu, so `falloutprefs.ini`
was not written and N9's reading of `falloutcustom.ini` is still not tried.

## Hand up 1: a frame over 33.4 ms in pass 2 that the stop rule does not excuse

Leg 1, pass 2 (`start1/frame_pass2/rtss.csv`, 8027 frames): median 16.68, p99 16.91, largest 41.96 ms, three frames
over 33.4 ms. S0: 16.68, 16.92, 41.08, four. The copy's pass 2 (2026-12-07): largest 31.79 ms, none over 33.4.

| t (s of the recording) | ms | what |
|---|---|---|
| 27.02 | 36.81 | view 1, Shift+W run (24.77 to 28.77 s of the script) |
| 55.97 | 33.91 | the console step before the rifle |
| 57.23 | 41.96 | the console step before the rifle |

The 27.0 s frame is in every recording of this start at the same place: pass 1 36.60 ms (27.00 s), the second try's
pass 1 35.58 (27.09), the first try's pass 1 50.93 (26.80; that try ended in the tool fault below). It is not one
of the 65.5 s pair: no frame over 25 ms stands 65.5 s after it. By the rule of `docs/wildcard-port.md` ("a frame over
33.4 ms that is neither a console step nor one of the pair") it is a stop event. Medians and p99 are S0's.

## Hand up 2: the Another Millenia shop crashes the game on entry, twice

`coc aaaMilleniaShopNV`, about 1 s after the line, both times the same (`start1/crash2/`, `start1/crash3/`):

- Crash Logger: exception C0000417 (the CRT's invalid parameter), main thread, eip `FalloutNV.exe` 0x00EC7C62; esi the
  cell `aaaMilleniaShopNV` 5300186D (`mil-Shop.esp`); on the stack the vendor's NPC `aaaMilleniaShopNVVendor`
  5300BFE2 (`mil-Shop.esp`), race Caucasian last changed by `CharacterKitRemake-Hair.esp`, and a `QueuedTexture`
  `textures\characters\bodymods\mil-shop.esp\0000bfe2modbodymale.dds`. Call trace: engine only, through Stewie's
  `CenterOnCellHook` and Improved Console's `ScriptExecuteHook` (the `coc` line). No NVCombat, no MU file.
- The texture is the mod's own file (`[Classic] [O] [DUST] Another Millenia Shop Add-on NV\textures\Characters\
  BodyMods\mil-Shop.esp\0000BFE2ModBodyMale.dds`): 824 bytes, DXT1 32x32 with 6 mips, a header that matches its
  size. Its face texture `FaceMods\mil-Shop.esp\0000BFE2_0.dds` is DXT1 256x256. All 14 of the mod's NPCs have
  such a pair. Why the load fails was not read.
- Not known: whether Modern Mode (same four plugins) or the stock profile crashes there too; whether another of the
  mod's 14 NPCs does it outside the cell. The user's play since 2026-12-09 never entered the shop by any record.
- Until this is decided: the user does not enter Millenia Arms.

N-B's xEdit check found 0 errors in `mil-Shop.esp`; the fault is at run time.

## The first crash (Freeside), the rule's "not ours, not again"

09:58:29, `coc FreesideCentral` from McCarran, 34:36 into the process. No Crash Logger file; Windows' dump
`start1/crash/FalloutNV.exe.9784.dmp`. Read from the dump: the first exception is an access violation reading
0x00000060 at `FalloutNV.exe` 0x00CC0E29 (esi 0; ebx 8049F680, eax 8F499280, ecx/edx 8EE56860), on the main thread,
under engine frames 0x00CC110B, 0x00D10889, 0x00CF711D, 0x00CB5CA6, 0x00C9166C ... 0x005766C8, 0x005537CD,
0x00552C71, 0x004BA6E0, 0x0093D603, 0x0093DC38 and Stewie's 0x70874 (`CenterOnCellHook`): the cell load. Then Crash
Logger's handler itself ended in `vsprintf_s`'s invalid-parameter path (C0000409, `_invoke_watson`), which is why
no log was written. The crash of 2026-12-11 11:21 with an empty `CrashLogger.log` fits the same way (no dump then).
Not ours: nothing of NVCombat or the MU mods on the stack. Leg 2's second run (process 2) loaded Freeside and all
14 places without a fault, so by the pass rule's line 1 this crash alone would not stop the pass. Register line:
not written yet (the heavy lane decides it with the shop).

## Numbers beside the copy's

Heap (800 MiB; N7's lines 780 any reading, 680 after leg 2):

| | needs-on | copy start 1 |
|---|---|---|
| after legs 0 and 1 (committed) | 457.1 (process 1) | 448.3 |
| after leg 2, all 14 places (committed) | 658.8 (process 2, legs 0 and 2 only) | 638.2 |
| peak used | 645.5 (process 1, 09:53:21, the load of Novac from Nipton); 640.5 (process 2) | 624.6 |
| peak committed | 755.6 (process 1, 4 readings over 710); 755.9 (process 2) | 723.5 |
| at the Freeside crash | used 416, committed 565 | |

Process 2's level after leg 2 has no leg 1 before it; the copy's had. `fnv_heap.py vm` after leg 2: 1399.0 MiB
free below 4 GiB, largest free block 1109.3 MiB, committed 2040.1, reserved 656.9.

Leg 2 per place, second run (p99 / largest ms; the median 16.68 everywhere but Freeside 16.72 and Tops 16.69; the
copy's start 1 p99 in brackets): Primm 16.95 / 52.16, 1 over 33.4 (no recording), Bison Steve 16.90 / 17.20 (16.88), yard 16.90 / 17.02 (16.90), Goodsprings 16.88 / 17.02 (16.87),
Prospector 16.88 / 17.04 (16.89), Nipton 16.95 / 82.42, 3 over 33.4 (16.95, largest 86.37), Novac 16.91 / 17.07
(16.94), Boulder City 16.89 / 17.31 (16.88), McCarran 16.91 / 17.06 (16.88), Freeside 22.19 / 24.60 (20.60), Strip
16.91 / 17.10 (16.91), Tops 19.60 / 21.50 (18.03), Fort 16.90 / 17.12 (16.91), yard again 16.92 / 17.11
(16.88). No p99 is 3.0 ms over the copy's. First run p00 to p08 in `start1/travel_run1/`, the same level (Nipton
85.77 ms). All in `start1/rtss_sum.txt`.

Logs: `NVCombat.log` of each process: "NVCombat 37,", the guard's "installed", no fault line but the text matches
(no exit line: no clean exit). `nvse.log` of each process: 13 lines, the same 7 texts as rule 5 of 2026-12-07, no new
text. Exe SHA-256 begins 518C87F5. `verify` after process 2: "frozen set unchanged" (note: `ySITabExit.ini` rewritten
with the same bytes). New in `overwrite`: `Config\zebumper\zebumper's cross mods config.ini` (10:03:14, process 2's
start; `bMoreRads=1`, `iModIndex=97`), outside the freeze.

## The clinic (N8)

`NVMedicalStudentAM` 000ED4DF stands at (1884.45, -9.68) facing the blackboard (269.98 degrees), so "300 units in
front" is behind the board; the engine put the player back in the waiting room, and the first 12 pictures show the
waiting room. The counted 12 (`clinic_00.png` to `_11.png`, `clinic_sheet.png`, 10:33:23 to 10:34:32) are taken from
300 units behind him: one outfit in all 12, the light coat; `GetEquipped 0010C876` 1 before and after. Not met
without Dustin's save, as N8 foresaw.

## Observed by the user while the run went on

- The "edit your character one last time / travel onward" message of Goodsprings' exit came up several times in
  leg 2 (the Spike save is from before it); the user clicked "Travel onward". 2026-12-07's records do not name it.
- At the airport (McCarran), the prison (the yard) and the saloon the player stood inside geometry or near the
  ceiling for a while. The arrival pictures show the player in the open; the places' lines are the copy's.

## Changes made during the start (tools only; nothing under `C:\Modlists` changed)

- `tools/wc_final.py`: `menu_seen` takes the pause menu only with its dark see-through box as well (Goodsprings'
  sand at the end of pass 1 counted as the menu, so Esc was never sent and the mouse turned the view); `--yes-dialog
  X Y` for the "content no longer present" dialog (needs-on lists five plugins and its Yes stands at 962 694).
  Stub case added; `test_wc_final.py` ALL PASSED.
- `tools/fnv_drive.py` `set_console`: a 15 % brightness change also counts (facing the clinic's blackboard the
  console changed it 9.28 to 7.17, under the fixed 3).

## Left as it is

- `$S` (the hand-up rule of the handoff): Pete's files and the pass's 16 autosave files and `FinalStart`. Pete's
  `Autosave - 7` and `- 8` were overwritten by the pass (their `.fos.bak` are Pete's).
- MO2 is open (the user's); the game is closed (crashed).
