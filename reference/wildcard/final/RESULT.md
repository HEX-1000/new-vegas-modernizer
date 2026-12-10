# The final pass: result

Verdict written 2026-12-07 (late night) by the heavy lane (Fable 5.2), Part E of `docs/final-pass.md`. The facts
under each rule are the medium lane's draft of the same day (Opus 5.5). What the heavy lane read itself for the
verdict is marked "(read at the verdict)". Sources: `copy/start1/`, `copy/start2/` (`copy/README.md`),
`original/start1/`, `compare.md`, `verify_after_cleanup.txt`, `../s0/logs/nvse.log`.

## Verdict

The copy passes.

- No crash and no freeze in three starts of the copy, 119 minutes of game sessions: the whole common path once,
  the lab tries, and the first nine places of the path a second time.
- Part D is not run again. The start meant for the original profile ran in the copy; the original profile stays
  undriven (`docs/final-pass.md`, decision 19).
- The heap stays at 800 MiB (decision 20).
- The needs-on profile passes with the copy (rule 8).
- The new character lives in the copy, `[NoDelete] MU Hardcore Performance`, needs off (the user, 2026-12-07;
  decision 21).
- Left of the pass: Part F steps 3 and 4, the new character's first sitting and the log read after it.

What this pass does not show:

- How the original profile behaves on the path: its crashes, its heap at 400 MiB, its frame times. Every
  "the list's own" in the register still rests on reading.
- A session longer than 62 minutes (the heap's standing level rose through start 1; rule 4).
- The game's opening with the set, and the set with rising needs (Part F; decision 18).
- What makes Freeside the one place under 60 fps (rule 3).
- What the game does with the faction entry of Malcolm Holmes that does not resolve (rule 7).

## The start meant for the original ran in the copy

The start recorded as "original start 1" (22:31 to 22:52:35) was not run in `FNV Wild Card - Hardcore - Performance
Mode`. Read on 2026-12-07 from files kept after it:

- `[NoDelete] Stock New Vegas\nvse.log` (22:40:36) and `NVCombat.log` (22:52:35) are that session's. `nvse.log`
  reads "plugin ...\NVCombat.dll (NVCombat; version 37; infoVersion 1) loaded correctly", and `NVCombat.log` has
  "NVCombat 37, built ..." and "set3d guard: installed". In the original profile's `modlist.txt` the mod is off
  (`-[NoDelete] MU NVCombat`), and no `NVCombat.dll` lies in the game folder's `Data\NVSE\Plugins` outside MO2's
  virtual folder.
- MO2's virtual-folder log of that session (`logs\usvfs-2026-12-07_19-31-36.log`, UTC; MO2 started 22:31:36
  local) maps the saves to `profiles\[NoDelete] MU Hardcore Performance\saves\` (seven lines, `Autosave - 2`) and
  names the original profile's folder in none. That log names a profile only where a save is written.
- `nvse.log`: loaded `Save 2   Spike  Goodsprings  00 17 07.fos`, then `Autosave - 10.fos`, then saved
  `Autosave - 2`. The copy's saves folder held the Spike saves too, so leg 0 read the start save's spot.
- `profile_restore.py restore` found the original profile's 27 files as before.
- Copies in `original/start1/`: `nvse.log`, `NVCombat.from-game-folder.log`, `falloutnv_error.log`,
  `usvfs-2026-12-07_19-31-36.log`.
- Not known: how MO2 came to run the copy's profile at that launch (`mo_interface.log` holds only MO2's later
  session of 22:58:59).

So that start is a third start of the copy. Below it is "start 3"; its folder keeps the name `original/start1/`,
and `compare.md` and `legs.csv` keep the column name "original". `--original`'s lamp lines were not reached.

## The runs

| run | profile | legs | end |
|---|---|---|---|
| start 1, 20:36 to 21:38 | copy | all 8; `travel` `failed` at Primm, the other 13 places reached | the user's quit at the cue, "exit message 1" at 3827.9 s |
| start 2, 21:54 to about 22:29 | copy | `F3Lab` by console twice, set 6 a and b | the user's quit, "exit message 1" at 2067.3 s |
| start 3 (`original/start1/`), 22:31 to 22:52:35 | copy | `start`, `frame`; `travel` p00 to p08 (Primm to McCarran) | the user's quit during p08, "exit message 1" at 1240.9 s |

## Rule 1, crashes and freezes: passed

- No new file in `overwrite\Root\Crash Logs`, `[NoDelete] Stock New Vegas\Crash Logs` or `%LOCALAPPDATA%\CrashDumps`
  after any of the three starts. The newest are the rehearsal's of 16:20 (`CrashLogger.2026-12-07-16-20-25.log`,
  `FalloutNV.exe.8956.dmp`; read again at the verdict, 23:19). No freeze.
- The 22:52:35 end of start 3 is the user's quit from the pause menu, not a crash (read at the verdict). The
  user, asked: "evet ben kapattım çok sıkıldım". The files agree: `NVCombat.log` ends with "exit message 1: 49165
  camera frames, 0 faults" and the summary lines, as both other starts' logs do (message 1 is xNVSE's
  `kMessage_ExitGame`, `plugin/src/main.cpp` lines 466 and 7053); p08's recording has frames of 458.4 ms at
  34.33 s and 278.0 ms at 37.91 s (22:52:29 and 22:52:33), and `heap.csv`'s last row is 22:52:35.9.
  `crash_note.md`, `legs.csv` and `compare.md` say "crashed (the game process is gone)": that is the driver's word
  for a process that ended, written before the user was asked.
- Start 1's `travel` is `failed` for Primm only (read at the verdict): the console took neither `set gamehour to
  12` nor `coc PrimmCentral` (`travel-console.txt` has no answer to either; the next line, 11 s later, was
  answered), the player stood at the start spot for 150 s and the tool went on. A typed line that was lost, not a
  fault of the game. Start 3 reached Primm by the same line in 11 s.
- The pass rule fails the copy where it crashes and the original does not. The copy did not crash, so no result
  of the original could change this rule.

## Rule 2, the lab tries: passed

Set 6 twice in start 2, no crash. a: raiders rA and rC dead, rB and rD alive in combat at 134 health; both troopers
alive in combat. b: all four raiders dead, both troopers alive out of combat. Probe after each: `bad` empty.
Details in `copy/README.md`. The 12:09 line is closed as not met again. Set 6 is also the fight of the crash
without a register line that version 23 repaired (F3 step 4's fight E, `offline/unlisted-crashes.md`): two
teammates in the player's group, twice, no crash.

## Rule 3, frame time: passed

Leg 1, pass 2, start 1 (the counted pass): median 16.68, p99 16.90, largest 31.79 ms, 0 frames over 33.4 ms
(8032 frames). Against S0 (median 16.68, p99 16.92, largest 41.08, four frames over 33.4 ms): no stop event by
the stop rule's four tests. S0 was measured on 2026-11-26 in the copy before any change, from the same save
bytes, so it is the list's own set; it stands in for the original's pass 2.

Start 3's pass 2 is not counted (median 16.68, p99 16.90, largest 70.38 ms, 4 over 33.4 ms). It ran in another
place: the driver named the load list's rows from the original profile's folder while the game listed the copy's,
so the click on row 1 loaded `Autosave - 10` (the yard, X -33165.68), and `wc_run.py` walked its Goodsprings path
there. Its 70.38 ms frame is at the console step before the rifle (57.81 s).

Pass 1: start 1 largest 135.72 ms, 7 over 33.4 ms; start 3 largest 77.36 ms, 5 over. The reload: start 1 largest
380 ms (2 frames over 33.4), start 3 922 ms (5 over).

Leg 2 per place (median / p99 / largest ms):

| place | start 1 | start 3 |
|---|---|---|
| p00 Primm | no recording | 16.68 / 16.94 / 462.87 |
| p01 Bison Steve | 16.68 / 16.88 / 17.16 | 16.68 / 16.88 / 17.03 |
| p02 yard | 16.68 / 16.90 / 17.00 | 16.68 / 16.92 / 65.83 |
| p03 Goodsprings | 16.68 / 16.87 / 17.05 | 16.68 / 16.88 / 17.07 |
| p04 Prospector | 16.68 / 16.89 / 17.01 | 16.68 / 16.89 / 17.05 |
| p05 Nipton | 16.68 / 16.95 / 86.37 (3 over 33.4) | 16.68 / 16.89 / 17.12 |
| p06 Novac | 16.68 / 16.94 / 17.06 | 16.68 / 16.90 / 17.07 |
| p07 Boulder City | 16.68 / 16.88 / 73.81 (2 over) | 16.68 / 16.88 / 17.03 |
| p08 McCarran | 16.68 / 16.88 / 17.94 | 16.68 / 16.93 / 458.41 (2 over; the user's quit) |
| p09 Freeside | 16.70 / 20.60 / 22.00 | none |
| p10 Strip | 16.68 / 16.91 / 17.17 | none |
| p11 Tops | 16.68 / 18.03 / 44.60 (1 over) | none |
| p12 Fort | 16.68 / 16.91 / 21.19 | none |
| p13 yard again | 16.68 / 16.88 / 17.01 | none |

Start 1 only: Pip-Boy 20 openings largest 17.08 ms, 0 over; fight 1 largest 52.48 ms, 1 over; fight 2 largest
20.59 ms.

Read at the verdict:

- The list caps the game at 60 fps, and every place's median is 16.68 to 16.70 ms. No median of the original
  could be 1.0 ms lower, so the rule's median test cannot be met at any place.
- The rule's p99 test (3.0 ms over the original's) can only be met at Freeside, p99 20.60 ms, and only if the
  original's is under 17.60. Freeside's p95 is 19.38 ms and its largest frame 22.00 ms: about 50 fps in parts of
  the turn, no frame over 33.4 ms. Whether F8's sight layer, Dragbody's NPCs or the list itself costs those
  frames is not known. It is not a stop event, and it is left to the user's play (the user's rule of 2026-12-04:
  no extra A/B unless the heavy lane asks). The measurement that would separate the layer: two recordings at
  Freeside with `Sight.bOn` 1 and 0.
- McCarran and the Strip, decision 10's other two crowded places, are at the cap in start 1 (largest 17.94 and
  17.17 ms). No measure with `Sight.bOn` 0 was taken, and none is asked for.
- Single long frames that did not come again in the other start: Nipton 86.37 ms and Boulder City 73.81 ms in
  start 1 (17.12 and 17.03 in start 3), the yard 65.83 ms in start 3 (17.00 in start 1). One sample only: Primm
  462.87 ms at 15.0 s of start 3's recording, the Tops 44.60 ms. None was read further.

## Rule 4, the heap: 800 MiB stays (decision 20)

`heap.csv`, one row each 0.1 s (read at the verdict):

| run | peak used MiB | peak committed MiB | committed over 720 MiB |
|---|---|---|---|
| start 1 | 624.6 (20:52:57) | 732.1 (21:28:52, leg 5) | 2.0 s in all, 12 spikes of 0.1 to 0.3 s |
| start 2 | 367.8 (21:56:46) | 494.6 (22:11:38) | never |
| start 3 | 623.7 (22:48:46.9) | 730.5 (22:48:45.6) | 0.2 s, one spike |

- The rule's line is 720 MiB, 90 % of 800, a number without a test behind it. Start 1 is 12.1 MiB over it,
  start 3 10.5 MiB.
- Each spike comes in a load and adds 73 to 90 MiB to the standing level for 0.1 to 0.3 s: 723.5 MiB three
  times in leg 2, then 728.7, 726.9 and 732.1 MiB in leg 5. Used memory at those moments was 338 to 445 MiB.
- The largest used memory is the same event in both starts: the load of `coc Novac` from Nipton, 624.6 and
  623.7 MiB, 78 % of 800.
- The standing committed level rose through start 1: 448 MiB at the start, 638.2 after leg 2, 653.4 after leg
  5's fifty loads. A spike reaches 800 MiB when the standing level is about 70 MiB above leg 5's.
- No freeze in any start. The original profile's own numbers (its 400 MiB heap) were not measured.
- Not measured: a session longer than 62 minutes; how much address space the process has left at 800 MiB, so a
  larger heap is not known to be safe.

Decided: 800 MiB stays and the Tick Fix's two unread lock keys stay unread. A larger heap would change the
frozen set and need the path again, for a line that was crossed for 2.0 s without a fault. A freeze in play with
the 00:28 line's chain (the main thread in the out-of-memory handler) reopens it.

## Rule 5, logs: passed

- `NVCombat.log`: each of the three starts has "NVCombat 37, built ..." and one "set3d guard: installed" line,
  and each exit line reads "0 faults". `compare.md`'s "fault lines 3 LIMIT" for start 1 are three text matches,
  not faults: `npc_default`/`creature_default` (F10's table line), `fVanityModeForceDefault` (the engine values
  line) and "0 faults" (the exit line).
- Guard lines for a reference: start 1 three, all FF0023E5 (inside leg 5's load-list loads); start 2 none; start
  3 none. None for another reference.
- `nvse.log` lines matching `error|fail|cannot|unable`: 13 in each of the three starts, the same 7 distinct
  texts: Main And Pause Menus Overhaul's `MAPMOCallbackMenuModeSCRIPT` error with its three follow-up lines, and
  three `RegisterCommand` lines whose command names contain "Fail". All 7 are in S0's `nvse.log` of 2026-11-26
  (`../s0/logs/nvse.log`; read at the verdict), which has no NVCombat line. So they are the list's own, and the
  copy has no error line that the list's set lacks.
- `compare.md` prints "LIMIT marks: 4"; that count includes the word LIMIT in its header line, so 3 marks: start
  3's 70.38 ms frame (not a counted pass, rule 3), the copy's 732.1 MiB (rule 4), the 3 text matches (above).
  `tools/final_compare.py` is left as it is; the pass is over.

## Rule 6, the probe: passed

`fnv_proc264.py`: start 1 19 passes, start 2 2 passes (set6a, set6b), start 3 9 passes; no bad entry in any. The
11:55 and 15:45 lines were not met again; their cause stays unread.

## Rule 7, Part B: passed

Steps 0 to 7 gave their expected output; step 8's first `verify` had two `DIFFERENCE` lines from MO2's
`fallout.ini` write at xEdit's launch, the file put back, then "frozen set unchanged" (`offline/README.md`,
"Part B"). xEdit found no error in `MU Dragbody Patch.esp`, `pipboy2500_newfeat.esp`, `Dynamic Controller.esp`
and `RoniPiplight.esp`.

The authors' three errors in `DragbodyMerge.esp`, read record by record at the verdict with
`tools/esp_records.py` (in the copy `DragbodyMerge.esp` holds the winning record of all three; no later plugin
holds them):

- `VULNCRBatherRandom` (0011B15A) and `VULNCRBatherRandomSandbox` (0011B15C), class NULL: Dragbody's records
  have CNAM 00000000 where the game's have 00000801 (the class `VaultDweller`). Both take their stats from the
  template 00116831 (the leveled list `VarStreetGambler`): the template flag Use Stats is set in ACBS (0x028B),
  as in the game's records (0x02CB). By the records the class comes from the template, so the empty field is not
  used. Not seen in the game.
- `SSHQMalcolmHolmes` (0010596B), a faction that does not resolve: Dragbody's record adds a third faction entry,
  0300696E in the plugin's own numbering (its master 03 is `YUP - Base Game + All DLC.esm`), rank 0. The list's
  YUP has no such form. What the game does with such an entry was not read in the exe. The record has been
  loaded at every start since D1 (2026-11-30) without a fault at the load; the entry matters only when Malcolm
  Holmes is in the world, and he comes to the player after the first star bottle cap is picked up. A crash log
  that names him goes to the heavy lane; the repair would be his record in `MU Dragbody Patch.esp` without that
  entry. Nothing is changed now: the fault is not shown, and the set is frozen.

## Rule 8, the new profile: passed

- Start 1's closing `verify` (`copy/start1/verify_after.txt`, `verify_after_close.txt`) printed two `DIFFERENCE`
  lines, both from MO2's write of the copy's `fallout.ini` at the game's launch (20:34:23). The medium lane took
  MO2's bytes into the freeze for both profiles; `verify` then printed "frozen set unchanged"
  (`copy/start1/verify_after_ini_accept.txt`; `offline/README.md`, "Part C start 1"). The rule's wording (both
  closing runs print "frozen set unchanged") is not met to the letter for start 1; what it guards is met: the two
  profiles differ in decision 16's two lines only.
- Start 2's closing `verify`: "frozen set unchanged" by the handoff; its output is not kept. The last `verify`
  (below) covers it: it has no `DIFFERENCE` line for the needs-on profile.
- The user's look of Part A3 found the needs rows in the needs-on profile (`offline/README.md`, A3).
- The original profile did not run, so no crash of its own with a needs script, the wait menu mod or
  `HealingSystems` on a stack was looked for.

## The last `verify` (after start 3 and Part F's cleanup)

`verify_after_cleanup.txt`: exit 1, 14 `DIFFERENCE` lines, all "original profile saves/<file>: was in both, now
only in the backup" for the 14 files of the original profile's `saves` (`0xC0_Init_Save`, `Autosave - 4` to `- 8`,
`Save 2   Spike  Goodsprings  00 17 07`, each `.fos` and `.nvse`), deleted in Part F by the user's order. No other
`DIFFERENCE`; the `note:` lines are the game's INI writes and MO2's list files with the same bytes, and
`nvse_stewie_tweaks.ini`'s `_iAutoSaveIndex` 6 -> 2. The user said go on (2026-12-07).

Read at the verdict (23:19): the `saves` folders of all three profiles are empty, and `C:\Modlists\_backup` has no
folder named `-spike-saves`. The original's 14 files are in `C:\Modlists\_backup\20261126-original\profiles\FNV
Wild Card - Hardcore - Performance Mode\saves`; lab saves of earlier days are in the `saves-2026...` folders
there (`saves-20261201-f3lab` among them). From now on `verify` prints these 14 lines; any other `DIFFERENCE`
line is a stop.

## The crash register

No new crash in the final pass's starts, so no new line. Each line's result is in the register's last column
(`docs/wildcard-port.md`, "Stop rule"). In short, all in the copy: 10:55 (thirty load-list clicks, `Autosave -
1` to `- 10` three times each: no crash); 00:28 and 01:45 (heap watch through three starts: no freeze, rule 4);
00:11, 01:06, 16:09 (legs 4 and 6 in the yard with the lamps: no crash); 11:55 and 15:45 (30 probe passes, no bad
entry; three quits from the pause menu); 12:09 (set 6 twice: no crash, closed); the load crash (guard installed
in every start, only FF0023E5). The rehearsal's 16:20:25 line is the 10:55 line's fault a second time; read at
the verdict, nothing changed. None of the lines was tried in the original profile.

## The original profile, for the user

The pass showed nothing about the original profile, because no start ran in it. What is known about its own
faults comes from earlier reading and from the copy's history:

- The lamp's collision mesh in the list's `World7.bsa` (31 places in the game): a fight or a shot whose query
  meets it can crash. The copy has the repair; the original does not (decision 5).
- Its heap is 400 MiB. With the list's own set it reached 398.5 MiB in every load of two passes and did not
  freeze (D1, 2026-12-01).
- The load list's fault (the 10:55 and 16:20:25 lines) and the save code's fault (11:55, 15:45) are in mods and
  code both profiles share.
- It has no saves now. A new game there writes `0xC0_Init_Save` again; the 14 old files are in the backup.
