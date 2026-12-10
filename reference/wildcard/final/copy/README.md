# The copy's starts in the final pass (Part C, 2026-12-07)

Facts only; the verdict is Part E's (`docs/final-pass.md`). Written 2026-12-07 by the medium lane from the files in
`start1/` and `start2/`. Numbers for Part E are collected in `../RESULT.md`.

## Start 1, the common path: `start1/`

- `run --from frame`, 20:36:14 to 21:38:19, no new crash log or dump. `legs.csv`: every leg `ok` but `travel`,
  marked `failed` ("places not reached or not put on the spot: primm"). At Primm, `coc PrimmCentral` was typed at
  20:43:05; for 150 s the player stood at X -69316.59, Y 2218.77 (the start save's spot, `start_spot.json`) and the
  tool went on with Bison Steve. So Primm has no recording, heap reading or probe pass in the copy; the other 13
  places have all three.
- Leg 5: one named save `FinalYard`, ten quicksave and quickload pairs, thirty loads from the pause menu's load list
  by mouse click, each of `Autosave - 1` to `Autosave - 10` three times (`saves-console.txt`), then `FinalYard`.
- The closing `verify` printed two `DIFFERENCE` lines, both from MO2's write of the copy's `fallout.ini` at the
  game's launch (20:34:23); taken into the freeze by the medium lane (`../offline/README.md`, "Part C start 1, the
  fallout.ini write"); `verify_after_ini_accept.txt` then printed "frozen set unchanged".
- `NVCombat.log`: "NVCombat 37, built ..." and one "set3d guard: installed" line; three `set3d guard: ref` lines,
  all for FF0023E5 (at 2788, 3052 and 3317 s of the log, inside leg 5).

## Start 2, the lab tries: `start2/`

The start by CONTINUE, which loaded `Autosave - 10` (`nvse.log`), then two console loads of `F3Lab`; the game's
session ran 21:54 to about 22:29 (`NVCombat.log`'s exit message at
2067 s). No new file in either crash log folder or in `%LOCALAPPDATA%\CrashDumps` (newest are still 2026-12-07
16:20, read again on 2026-12-07 at the medium lane's session).

1. The F7 check ("The load crash, closed", item 5), the first console load of the sitting (`load-console.txt`,
   21:56:44): the settings line reads "rival 1, rival log 0"; "a load starts" 3.8 s after the load line; the console
   key pressed once, 51.8 s after the line, with the note "no 'rival load:' line 40 s after 'a load starts'";
   "state reset" 53.0 s after the line, after 1 key press. In `NVCombat.log`: "a load starts" at 130.317 s,
   "state reset" at 180.488 s, 50.2 s apart. The second load of `F3Lab` (22:11:36) gave the same notes (1022.588 s
   to 1072.762 s, 50.2 s). No "rival load:" line in the log.
2. Set 6, twice (`a/`, `b/`): every placed man passed his check (`los 1.0`, distance within the set's spot), both
   troopers read `GetPlayerTeammate` 1, released at 22:04:15 (a) and 22:18:53 (b), recording 123.6 s and 123.4 s,
   no frozen picture of 3 s or more in either video. Readings after the fight (`fight6-console.txt`, "after"):

   | | a | b |
   |---|---|---|
   | raiders dead | rA, rC (2 of 4); rB and rD alive at 134 health, in combat, 1812 and 2361 units off | all four |
   | troopers | both alive (ncrA 59.22, ncrB 138.00), both in combat, 2730 units off | both alive (133.34, 138.00), out of combat, 427 and 236 units off |

   The probe after the 60 s wait (`proc264.jsonl`): set6a 90 refs, 16025 entries, `bad` empty; set6b 90 refs,
   17332 entries, `bad` empty.
3. `Select-String ... 'set3d guard: ref'`: no line in this start (only the "installed" line).
4. Heap (`heap.csv`, 0.1 s): peak used 367.8 MiB (21:56:46, during the first load), peak committed 494.6 MiB
   (22:11:38).
5. `nvse.log`: 13 lines that match `error|fail|cannot|unable`, 7 distinct texts, the same 7 as start 1's.

`docs/handoff-final-pass.md` says start 2's closing `verify` printed "frozen set unchanged"; its output is not kept
in this folder. The next kept `verify` ran after Part D and Part F's cleanup (`../verify_after_cleanup.txt`, see
`../RESULT.md`).
