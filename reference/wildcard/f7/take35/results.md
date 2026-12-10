# F7 version 35's take: results

Step 1 (2026-12-06, before the game):
- FalloutNV and ModOrganizer not running.
- install_mo2 --status: NVCombat.dll 425472 bytes BE1A727CA19C69D6 same; NVCombat_F10.txt same; NVCombat_Rivals.txt 26245 bytes 56E59046FF7FF2AB same. (NVCombat.ini "differs" as expected, keys set below.)
- Newest crash log: overwrite\Root\Crash Logs: CrashLogger.2026-12-01-01-54-28.log; game folder Crash Logs: CrashLogger.2026-12-03-20-20-46.log.
- Keys set: Rival.bOn=1 bLog=1 bParented=1 fDebugReturnSeconds=20 fSpawnMin=1500 fSpawnMax=4000 fClearRadius=0 iDebugMake=0.

Step 2 (CONTINUE): `NVCombat 35, built Dec  6 2026 18:16:24`; rival ready line present; settings line ends "a man with an enable parent can be one 1; debug: due after 20 real s, make 0)". `rival load: 2 rivals, 0 leftovers; 0 references did not resolve; 1 originals stay in the world`. No "rival: OFF" or "rival FAILED". Extra line 0.5 s after: `rival: Gage's original 001629A7, which stayed in the world, was found dead before his return (life state 2); the record ends` (the save's Gage was already dead at load; not a stop rule).

Step 3 (STOP, freeze): `wc_f3.py visit ... --load` typed the F3Lab load at 18:33:38; "a load starts" 3.4 s later; NVCombat.log then shows `rival load: no record in this save` at 123.681 s and nothing after (last write 18:33:44; ConsoleOut.txt last write 18:33:57). At 18:40 FalloutNV used one core (0.95 s CPU per s), `Responding True`, working set 1494 MB, no log movement for about 7 min; the tool printed nothing. I killed the tool's python processes, ran `fnv_heap.py once` (default heap 03978FE8: used 255.45 MiB, committed 537.25 MiB, size 800 MiB, 31.9 % used), took a 32-bit minidump (316,140 bytes) and killed FalloutNV. No crash log written (CrashLogger writes none at a freeze). MO2 (pid 1600) did not close itself within 3.5 min; left for the user. Files: reference/wildcard/f7/take35/freeze/ (heap.txt, FalloutNV_freeze.dmp, NVCombat.log copy, ConsoleHistory_tail.txt). Steps 4 to 8 not run. Keys still set for the take (Rival.bOn=1 etc.); step 8's reset not yet done.

Step 3's stop, read (2026-12-06, medium lane, Opus 5.5; the game closed): not a freeze. The game had finished the load
and stood paused with the console open; `load_save` would have closed the console at its own timeout (630 s), and the
game was killed at about 437 s.
- The dump: the main thread ("[FNV] Main") runs the main loop and draws a frame (0x86B34C -> 0x86E650 -> 0x86FF70 ->
  ... -> the renderer at 0xB6B8D0 and down), not the loader; no thread waits on a lock; the LoadingMenu thread, the
  task threads and the AI threads wait idle. Default heap 31.9 % used. A main loop that keeps turning fits `Responding
  True` and the steady CPU (the dxvk threads drew too).
- The game folder's ConsoleOut.txt: the scripts after the load wrote lines up to 18:33:57 (19 s after the load line),
  then nothing: the game's scripts stood still from then on.
- NVCombat.log: PostLoadGame only marks the reset; "state reset (game loaded)" is written at the next camera frame,
  and an open console pauses the world, so no camera frame comes.
- Take 1's logs, every console load of F3Lab (runs 1 to 3, 6, 7, 8): "rival load:" 2 to 3 s after "a load starts",
  then nothing until "state reset" 152, 152, 152, 632, 633, 633, 633 and 633 s after it, each time 3 s after
  `load_save`'s late console key (its wait was 150 s, then 300 s in run 5, then 600 s). The "sight: N formula calls in
  633.9 s" lines show the game nearly idle meanwhile. A load from the menu (CONTINUE) has no console open and resets
  in 6 to 12 s.
- The tool's fix (`tools/wc_f3.py`, `load_save`): after "rival load:" and 8 s without growth of ConsoleOut.txt (90 s
  at most), the console key is pressed, up to 3 times 30 s apart, until "state reset"; the late key is pressed only
  when no reset came. Checked offline with a fake game (key works at once: reset after 1 press; first key lost: after
  2; no "rival load:" line: the old wait and the old late key).
- Decision: the take is repeated from step 1 with the same keys (they are still set); step 3 should now take about
  30 s after "a load starts".

## Second sitting, step 3 (2026-12-06, light lane, Sonnet 5.5): stopped, plan did not foresee it

Steps 1 and 2 passed (NVCombat 35, settings line with "a man with an enable parent can be one 1; debug: due after 20 real s, make 0", then the load line).
Step 3 (`wc_f3.py visit ... --load --parent 16020914 --fight 001629A7 0010A72B`):
- Load try 1 failed: the console got only "v" (ConsoleOut.txt 18:54:41), no "a load starts" within 30 s. Try 2 at 18:55:13 worked: "a load starts" 4.2 s after the line; console key 1 of 3 pressed 28.2 s after the line; "state reset" 30.7 s after the line; "rival load: no record in this save". The console-key fix works.
- "God Mode enabled." read.
- Every console line of the form `<hexid>.GetDisabled`, `.GetDead`, `.StartCombat player`, `.IsInCombat` (IDs 001629A7, 0010A72B, 16020914) failed: "Unquoted argument '001629A7' will be treated as string by default" / "Invalid operands for operator ." / "Could not parse this line." The Improved Console parses a bare hex ID as an NVSE expression, not as a reference. So "before the move" read None (the tool printed it as NOT 0), IsInCombat None, no StartCombat was sent.
- "at 001629A7: 4008.98 units from him" (plan wants under 1500), GetInWorldspace WastelandNV 1.0. "a position was not read; the player was NOT turned".
- Screenshots: "the window picture got no frame in 8 s" for every shot; visit_there.png is the screen picture, not read.
- Not run: steps 4 to 8. Game still open at the stop, not killed, Responding True.
Question for the medium lane: how take 1 wrote references for the console (take 1 used the same tool; check whether a prefix such as a form-ID call or `ref x = ...` is needed) and why the first load line sent "v" again.

## Step 3's console references, read and fixed (2026-12-06, medium lane, Opus 5.5; the game closed)

- visit-console.txt holds two runs of step 3 (18:54 and 19:09). In both, every `<id>.<command>` line with an ID
  that starts with a digit failed in Improved Console ("(NVSE expression) ... Invalid operands for operator .");
  `16020914.GetDisabled` was read as one string. The same IDs as arguments worked: `player.moveto 001629A7`,
  `player.GetDistance 001629A7` (4008.98 in run 1, 979.21 in run 2, so run 2 met the plan's "under 1500").
- Take 1 named only console names (rA) and IDs that start with a letter (FF000C01) before the dot, so it never met
  this. F3 step 6 and 7 reached the lamp 000A6763 with `prid 000A6763`, then bare `disable` and `GetDisabled`
  (answer `GetDisabled >> 1`), then `prid player`.
- The fix (`tools/wc_f3.py`): `ref_read` and `ref_do`. A digit-leading ID goes `prid <id>`, `GetIsReference <id>`
  (must read 1, else the values are None and a command is not sent, so a failed pick never acts on the player), the
  bare commands, `prid player`. Used by `visit` (before the move, StartCombat, IsInCombat; visit.json gains
  "start_combat_sent"), `face` (the reference's GetPos X/Y) and `kill`. Other IDs keep `<ref>.<command>`.
  Checked offline with a fake console (scratch test, 15 checks): reads, a failed pick, StartCombat sent to the right
  reference, the selection back on the player, visit.json, face's heading, kill.
- The "v": the line's Ctrl was not seen with V (ConsoleHistory got "v"); seen on the first console line of a fresh
  tool run (take 1 run 4, this sitting's 18:54 try 1), not on 19:09's. The cause was not found. `fnv_drive.Game.console`
  and `console_checked` now hold Ctrl 0.1 s before V, and `console` waits 0.6 s (was 0.4) after opening the console.
  `load_save`'s second try stays as the guard.
- Not fixed: "the window picture got no frame in 8 s" for every still (fd.shot then took the screen picture).
- Open in the game: whether `GetIsReference <id>` reads 1 after `prid` (expected, not yet seen), and whether `prid`
  picks 0010A72B and 16020914 before the move, when their cells are not loaded (a failed pick shows as "not 1" and
  "NOT 0", and the command goes on).

## Second sitting, step 3: "could not close the console" after the move (2026-12-06, read by the medium lane, Opus 5.5)

- Steps 1 and 2 as before; step 3 (visit-console.txt from 19:21): the load started 3.7 s after the line, "rival
  load: no record in this save", "God Mode enabled.", the three `prid` picks read `GetIsRef >> 1.00`, and "before
  the move: ... all 0". So the `prid` fix works, and all three references were picked before the move.
- Then `wc_f3.py` exited with "could not close the console". ConsoleOut.txt: `player.moveto 001629A7 600 600 200` at
  19:22:52, answered (MoveToMarker). NVCombat.log: `rival trail: emptied at frame 2682 (a jump, another space or an
  interior)` at 231.1 s (about 19:22:56), then no line, though "sight:" lines had come every 10 to 14 s. At 19:31 the
  game was open and Responding True. So the move ran, its loading screen began within 4 s, `console_checked`'s close
  key and brightness check fell into it (three tries, no change), and the console stayed open and paused the game,
  as after a console `load` of F3Lab. Run 2 of the first sitting (979 units) got through by timing.
- Fix (`tools/wc_f3.py`, `move_player`, used by `visit` and `back`): the move line goes with `Game.console` (the close
  key at once); the sign of a running game is a new "sight:" line in NVCombat.log. One must come within 15 s before
  the move, else the old way (20 s, one console key, brightness). After the move the count is taken 8 s after the
  line; no new "sight:" line within 35 s: the console key, at most 3 times 15 s apart, each noted; none after the
  third: stop ("the game stands paused after the move"). Offline test (fake log and game, 4 cases): running at once
  (0 keys), close key lost (1 key), no "sight:" lines (brightness way), a key that does nothing (stop after 3).
- Decision: the game of this sitting is closed by the user (it stands paused with the console open at the men's
  place); the take runs again from step 1 with the same commands. Step 3's checks after the move (distance under
  1500, IsInCombat, StartCombat lines) have not been seen yet.

## Third sitting, step 3 (19:42), read by the medium lane (Opus 5.5; the game closed, MO2 open)

The light lane stopped after `visit` with three questions. visit-console.txt line 290 on, visit.json, NVCombat.log
(copied at 19:48:32, 318 lines; log time 295.786 = 19:44:53, the move's line).
- The move and the console fix worked: the load 3.7 s after the line, 1 console key, "state reset" 29.9 s after;
  "God Mode enabled."; all three picks `GetIsRef >> 1.00`; "before the move ... all 0"; a "sight:" line before the
  move and 10.0 s after it with 0 console keys; `StartCombat player` sent to both men.
- 3584 units: not a wrong offset. NVCombat.log: `rival trail: emptied at frame 6566` at 295.786 (the move), then
  `rival: candidate 001629A7 ... gave way to the player at frame 6711` at 298.181, 2.4 s after the move. He ran
  (F10 gave way; run speed 266 units/s), and `player.GetDistance 001629A7` came 22 s after the move (the "sight:"
  wait and the console lines). The first sitting's 4008.98 fits the same; 979.21 (run 2) was read before he ran
  far. The offset's own length is 872 units.
- " is in combat": IsInCombat prints the exe's own text, `%s is in combat` or `%s is not in combat`
  (FalloutNV.exe 0xC34750 and 0xC3473C), with no ">>" number; after `prid` the name was empty. So both men read
  IsInCombat 1, and `values` gave None because it took only ">>" answers.
- No "script fight:" line: `StartCombatHook` (plugin/src/main.cpp 4817) writes it only when `[Squad] bLog` or
  `[F10] bLog` is 1, and both are 0 (settings lines "squad log 0", "F10 log 0"). The hook ran: the exit line
  `f10: ... 2 StartCombat orders kept` (511.186). The plan's expected line was wrong, not the plugin.
- Also in the log, before `visit`: after CONTINUE (91 s) the player was in a fight at the Powder Gangers' place;
  `rival: 000F104D got away (farther than fAwayFar): slot 0, Harlan ...` and `rival: Harlan's original 000F104D has
  the enable parent 16020914; it is not put away and stays in the world` (103.101, iDebugMake 0, a real escape), no
  `Disable` line, "waits for the fight not quiet" every 10 s; `rival save: 1 rivals` at 166.783 = Autosave 5
  (19:42:48). Autosave 6 was written at 19:48:32 (the game's end), so the next CONTINUE loads that one. 001629A7
  "is dead" at 503.750 (19:48:21, after the stop; who killed him was not read).
- Fix (`tools/wc_f3.py`): `values` reads "... is not in combat" as 0 and "... is in combat" as 1; `visit` reads
  the man's `GetPos X/Y/Z` (by `prid`) before the move, and `moved` then gives the player's distance from that spot
  ("spot" in visit.json) besides GetDistance to him now. The note reads "at <ref>: S units from his spot before
  the move (the offset is 872), D units from him now, GetInWorldspace WastelandNV 1.0". Offline test (9 checks,
  the real 19:46 lines among them): pass.
- Decision: step 3's "under 1500" is taken on S, not D; the "script fight:" lines are dropped from step 3, and the
  exit line `N StartCombat orders kept` (N 2 or more) is read at the game's end instead. The take runs again from
  step 1 with the same commands.

## Fourth sitting, steps 1 to 5 (2026-12-06, light lane; stopped at step 5)

- Step 1: install status: DLL 425472 BE1A727CA19C69D6, F10 table, Rivals table 26245 56E59046FF7FF2AB "same"
  (the tool exits 255 only because of the tweaks-ini note). Crash logs: overwrite\Root newest 2026-12-01 01:54:28;
  game folder newest 2026-12-03 20:20:46; none new. Keys set as in step 1.
- Step 2: `NVCombat 35, built`, `rival: ready`, `settings:` with "a man with an enable parent can be one 1; debug: due
  after 20 real s, make 0)", then `rival load: no record in this save` (95.111). No FAILED, no OFF.
- Step 3 passed (visit run 20:00): S 848.82 units from his spot before the move (offset 872), D 3579.64 from him now,
  WastelandNV 1.0; "IsInCombat: 001629A7 1.0, 0010A72B 1.0". visit_there_small.png: open ground, no man in view.
- Step 4 passed with A = 001629A7 (Gage): at 428.868 to 428.869 the debug line, "candidate 001629A7, 3580 units
  away, gets away now", the message, "Gage (band pg, male, guns), due on day 19.38 (now 15.63)", "Gage's original
  001629A7 has the enable parent 16020914; it is not put away and stays in the world". No `Disable` line.
  GetDisabled 0, GetDead 0. After `kill`: "GetDead: 001629A7 1.0"; at 470.868 "Gage's original 001629A7, which
  stayed in the world, was found dead before his return (life state 1); the record ends". 120 s watch: no line
  with "rival" or "Gage".
- Step 5 stopped: iDebugMake 0, 2 s, 2 gave at 617.341 "rival debug: iDebugMake 2: no man F10 judged in the last 5
  s stands within 4000 units"; the same again at 627.366 after the one repeat the plan allows. iDebugMake is 0 now.
  Not read: whether 0010A72B (the other man set to fight) still fights or is near; the game is still open at the
  spot. The plan's stop rule applies, so the lane stops here.

## Fourth sitting's step 5, read (2026-12-06, medium lane, Opus 5.5; the game closed at 1548.6 s of the log)

- NVCombat.log: the only candidate line of the whole sitting is 001629A7's ("gave way to the player at frame 5059",
  281.314). At step 4's change (428.868) the nearest man judged in the last 5 s was 001629A7 at 3580 units, so
  0010A72B (about 1300 units from the player after the move) was not judged then; at 617 and 627 nobody was. The
  exit line: 840 verdicts, 2 StartCombat orders kept; "rival: 1 candidates, 1 escapes, 0 returns, 0 deaths".
- Most likely 0010A72B left the fight or died between `visit`'s StartCombat (about 280 s) and 428 s; not read, the
  game was closed before this reading.
- Decision with the user: step 5 the hybrid way (docs/feature-plan.md, F7, "Version 35's take, fourth sitting"):
  `rouse` reads and rouses the men, the user fights one, `make` turns `iDebugMake` while the game is in front.
  `tools/wc_f3.py` gained `rouse` and `make`; offline test 12 of 12 (fake window, INI and log).
- Next: the take again from step 1 (the game closed; F3Lab's load clears the records).

## Fifth sitting (2026-12-06, light lane)
- Step 1: install status same (DLL BE1A727CA19C69D6, F10 same, Rivals 56E59046FF7FF2AB); keys set; newest crash log in overwrite 2026-12-01 01:54:28, game folder Crash Logs empty. Live NVCombat.log: C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\NVCombat.log.
- Step 2: NVCombat 35 built; rival ready; settings line ends "make 0)"; "rival load: no record in this save" (no OFF, no FAILED).
- Step 3 (visit ... --load --parent 16020914 --fight 001629A7 0010A72B): load F3Lab ok (a load starts 3.7 s, state reset, "rival load: no record in this save"), God Mode enabled., before the move all 0, a new sight: line before the move, the game runs (0 console key presses), move offset 848.82 (S under 1500), 2919.87 from 001629A7 now, GetInWorldspace WastelandNV 1.0.
- IsInCombat: 001629A7 1.0, 0010A72B 0.0. The one retry (prid 0010A72B, StartCombat player, IsInCombat) printed " is not in combat". STOP per plan; 0010A72B not in combat after 2 StartCombat orders (alive/dead not read). Game still open, step 4 not run.
- Cause of the step 3 stop read (20:41): 0010A72B GetDead 1.00, GetDisabled 0. The user killed him in the game while trying to only hurt him so he would get away. So "is not in combat" was the dead man, not a fault of the take. Alive men left for step 5: 1B0235C7, 1B0235C5 (parent 1B01FE77). Game open, player in F3Lab, tgm on. Step 4 not run.

## Fifth sitting, read (2026-12-06, medium lane, Opus 5.5; the game closed at 688.8 s of the log, 20:42)

The log's clock is about local time minus 20:30:50 ("a load starts" 129.0 = 20:32:59).
- 0010A72B: `GetDisabled` 0 and `GetDead` 0.00 at 20:34:24 (before the move); "is not in combat" at 20:37:22 and
  20:37:52; `GetDead` 1.00 at 20:41:08. He died between 20:34:24 and 20:37:22. NVCombat.log has "aim on" with the
  pistol at 314.6 to 319.8 and 321.8 to 324.1 (20:36:05 to 20:36:14), so the user's shots fit. His distance was not
  read; dead, it does not matter.
- `rouse` on 0010A72B, 1B0235C7 and 1B0235C5: not run, the game was closed before this reading. 0010A72B would be
  skipped as dead. Nothing in this sitting or the fourth shows the TLD men in the fight or near: no log line names
  them, and their spots are 1869 and 2017 units from Gage's (`../enable_parents_near_gage.txt`); whether their parent
  1B01FE77 is enabled in F3Lab was never read.
- Gage (001629A7) once more: "gave way to the player" at 270.0, 13 s after the move and before `visit`'s StartCombat
  (third sitting 2.4 s, fourth 281.3 s); then, with no `iDebugMake`, at 464.8 the escape on his own: `rival: 001629A7
  got away (farther than fAwayFar): slot 0, Gage (band pg, male, guns), due on day 19.39 (now 15.65,
  fDebugReturnSeconds); his worldspace 000DA726`, the message, and `Gage's original 001629A7 has the enable parent
  16020914; it is not put away and stays in the world`. No `Disable` line, no FAILED (exit line: 0 lines sent, 0
  FAILED). The list's item 2 is shown by the real escape, not only by the debug one.
- Then `Gage is due ... and waits for` "no trail point" and "the fight not quiet" until the exit (the player stayed
  at Gage's place; `back` was not run).
- Exit line: `f10: 491 verdicts ... 3 StartCombat orders kept`; `rival: 1 candidates, 1 escapes, 0 returns`.
- Decision (medium lane): the second man is dropped. Gage is the only man who enters the fight every sitting;
  0010A72B left it in the fourth and died in the fifth. Item 5 passed in the fourth sitting (step 4, Gage, "found dead
  before his return (life state 1)"); items 2 to 4 are done with Gage in a new sitting. The plan: docs/feature-plan.md,
  F7, "Version 35's take, fifth sitting".

## Sixth sitting (light lane, Sonnet 5.5, 2026-12-06)
- Step 1: install status same (DLL BE1A727CA19C69D6, F10 txt, Rivals txt 56E59046FF7FF2AB); newest crash log in overwrite\Root\Crash Logs and in the game folder's Crash Logs: 2026-12-03 (none new). Keys set.
- Step 2: `NVCombat 35, built`, `rival: ready ...`, settings line with debug 20 s / make 0, `rival load: no record in this save`. No OFF/FAILED.
- Step 3': visit passed: all 0 before the move, 848.82 units from his spot, 3554.28 from him after, GetInWorldspace WastelandNV 1.0, "001629A7 is in combat".
- Step 4' STOP: no "001629A7 got away" line. At 238.505 s another man got away on his own: `rival: 000F104D got away (farther than fAwayFar): slot 0, Harlan (band pg, male, guns), due on day 17.61 (now 15.61); his worldspace 000DA726`, then `rival: Harlan's original 000F104D has the enable parent 16020914; it is not put away and stays in the world`. No `rival line: ... Disable`. At 340-350 s: `rival: Harlan is due (day 17.61, now 15.62) and waits for the fight not quiet`.
- Not done: iDebugMake=2, the GetDisabled/GetDead console read, steps 6 to 8. Slot 0 is Harlan's, so the plan's "slot 0" for Gage no longer holds. Game still open, nothing killed.
- User's note (2026-12-06, after step 4' stop): an NCR patrol unit stands a little farther on at the same place and kills the gangers. This likely explains why 0010A72B died in the fifth sitting and left the fight in the fourth, why the TLD men were never seen in it, and why a fight does not stay up for minutes. Not yet checked in the logs.
- Sixth sitting, read: Pike (001629A7) got away too and his original was "found dead before his return (life state 1); the record ends" at 491.681 s (item 5 again). Harlan returned at 651.680 s (slot 0, rank 1, FF0023FA, escort FF0023FF, 1687 units from the player), message "Harlan, the Powder Ganger who ran from you not long ago, has found you. And not alone."; "Harlan is dead" at 681.638 s (killed by the NCR patrol, per the user), record ends, escorts left over. Step 7 rest: kill FF0023FF -> "the leftover FF0023FF is dead; dropped" (683.640 s); kill 000F104D (original) -> GetDead 1.0 at 21:00:08, no "rival" line naming Harlan after it (checked from 780 s on). GetDead/GetDisabled of the original before the return was not read (console gave no answer at 20:57).
- Step 8: game closed by the user; keys back (bOn 0, bLog 0, fDebugReturnSeconds 0, iDebugMake 0, fSpawnMin 3500, fSpawnMax 7000, fClearRadius 3000). No new crash logs (newest overwrite: 2026-12-01, game folder: 2026-12-03). Exit line: f10: 1702 verdicts, 2 StartCombat orders kept (928.824 s). Open: the user's answer on Rival.bOn and bParented.

## Sixth sitting, closed (2026-12-06, medium lane, Opus 5.5; the game and MO2 closed)

- The list's items, from the sitting's lines above. Item 2: Harlan (000F104D, parent 16020914) got away on his own
  with the "stays" line and no `Disable` line. Item 3: the console read before the return gave no answer, so
  `GetDead` 0 was not read; the plugin's own watch of a staying original ends the record when he is found with life
  state 1 or 2 (it did so for 001629A7 at 491.681 s), and Harlan's record did not end, so the plugin read him alive
  until the return at 651.680 s. Item 4: the returned rival died (by the NCR patrol), "the record ends", the leftover
  escort dropped, and after the original's kill no "rival" line named Harlan. Item 5: 001629A7 again. No FAILED, no
  OFF, no crash log.
- The NCR patrol at Gage's place kills the gangers (the user's note) is not checked in the logs; not needed now, as
  no further take is planned there.
- The user's answer (2026-12-06, asked once in Turkish with the plan's sentence and the counts 515 of 772 placed
  men, 311 of 404 Fiends, 156 of 224 Powder Gangers): `Rival.bOn` 1, `Rival.bParented` 1. Set with
  `nvc_ini.py ... set Rival.bOn=1 Rival.bParented=1`; `show Rival` reads the design's values with `bLog` 0,
  `fDebugReturnSeconds` 0, `iDebugMake` 0, `fSpawnMin` 3500, `fSpawnMax` 7000, `fClearRadius` 3000.
