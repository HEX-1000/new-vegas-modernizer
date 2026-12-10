# F7 take 1, run 8 (light lane, Sonnet 5.5, 2026-12-06): part A passed, part B played, one "rival FAILED" line (Gage)

DLL 5DFA2319D3657E40 installed (it differed before), F10 table and Rivals table (26245 bytes 56E59046FF7FF2AB) same.
Crash log folders: overwrite\Root\Crash Logs holds only CrashLogger.2026-12-01-01-54-28.log; the game folder's
Crash Logs only up to 2026-12-03-20-20-46.log. No new crash. Keys set as step 1 says.

## Passed
- Step 2: all six lines (34 built 15:07:59; opcode base; form lookup; table 354 bases / 505 lines; ready; settings
  "rival 1, rival log 1 ... due after 20 real s, make 0"). No "rival: OFF".
- 3.1: F3Lab load took about 10.5 min (15:27:37 to 15:38:06); "a load starts" 3.4 s after the line, "rival load: no
  record in this save", tgm True. Four men placed (rA 1868, rB 2100, rC 1300, rD 2277 units, los 1.0 each).
  `fight12_placed.png` and `_fp.png` show one small figure and a corpse, not four men; placement rests on the los
  and distance reads. `fight12_ini.png` (taken in 3.2) shows three men and the player close by.
- 3.2: candidate FF0023D6, 81 units away, slot 0, Mutt (band jackal, male, melee), due day 19.12 (now 15.63);
  message, Disable, MarkForDelete one second later, "put away ... 1 tick(s) after Disable; at 333BE000". Message in
  the corner of `fight12_ini.png`.
- 3.3 done. 3.4: rD is FF0023D6 (`GetIsRef` 1): "left alone". rA, rB, rC GetDead 1; rD GetDead 0. The original still
  existed in the console this time (run 7: gone within 41 s).
- 3.5: "back on place's spot: moved 128 units, now 0 from the spot, facing 180". The walk: 2364 units.
  Return at log 1250.793: `Mutt returns (slot 0, rank 1) at the trail point 4 (-33184, -26005, 5917), 1762 units
  from the player: FF0023DF; escorts 1 of 1: FF0023E0; weapon 0011A8B9 (rank 1, melee)`. The new ID is FF0023DF, not
  the original's FF0023D6 (so the ID was not reused this time). Lines AddItem, EquipItem, SetRefName "Mutt".
  A tick after the spawn: FF0023DF at 3334F960 life state 0, a combat controller, 96 units from the point asked;
  FF0023E0 at 33351000 life state 0, a combat controller, 52 units. "Mutt holds 0011A8B9 a tick after EquipItem".
  No "is dead" after the return; he fought. Trail point was at ground height (z 5917).
  Messages: "Mutt, the Jackal who ran from you not long ago, has found you. And not alone." and "Mutt: "You should
  have finished it when you had the chance."", both on stills (`msg_1*`, `msg_2*`). Hunt lines every 10 s: Mutt
  "in memory, fights", 2094, then 133, 145, 141, 173, 222, 83, 86, 73, 145, 203, 168, 116, 118 units (he stayed close).
  Orders: none sent to Mutt (he had a combat controller from his first tick: no TravelToRef, no StartCombat); same
  for his escort. `face_FF0023DF.png` shows a man in a white shirt with a bat and a second figure behind him.
  `FF0023DF.LNGetName` printed "Mutt".
- 3.6: `save F7Take`: `rival save: 1 rivals, 0 leftovers (984 bytes)` (1425.843). Load (took about 10 min):
  `rival load: 1 rivals, 0 leftovers; 0 references did not resolve` (1436.197), tgm True.
  Deviation: `rival line: FF0023DF: SetRefName "Mutt"` stands at 2066.097, about 630 s of log time after the load
  line and not within a second (the load's own wait ended 16:00:11). Also at 2066.099 "candidate FF0023DF ... gave way
  to the player at frame 28208" and at 2078.624 "went back to the fight at frame 28644".
- 3.7: kill FF0023DF: `rival message: "Mutt is dead."`, `rival: Mutt (slot 0) is dead; the record ends, his escorts
  are left over`, `rival: Mutt's death as read: FF0023DF at 3334F960, life state 1, no combat controller, 165 units
  from the player, the spawn point not known (a load since)`. Kill of FF0023E0: `rival: the leftover FF0023E0 is
  dead; dropped`. `dead.png` taken (not read).
- Game and MO2 still open, responding.

## Read in the results
- Run 7's "Is dead" after the return did not recur: life state 0 at the first tick, no death until the kill. The
  difference: the new ID this time, and ground-height trail point. Cause of run 7's stop stays unread; no value logged
  there.
- The load took about 10 min in 3.1 and 3.6 (runs 1 to 5: 2 to 5 min).

## Part B (step 4, the user played; keys fDebugReturnSeconds 90, fSpawnMin 3500, fSpawnMax 7000, fClearRadius 3000, iApproach 1)
Log copy: `b/NVCombat-run8-partB.log`; video `b/fight12.mp4` (7 min, 188 MB), raw in `b/raw`. No new crash log in either folder.
- Load: "rival load: no record in this save", tgm "God Mode disabled." Recording 16:54:25 to 17:01:26; `iDebugMake=2` at 20 s.
- Grit (slot 0, FF001B7E, band jackal, male, melee, hurt; health 0.30; 316 units away) got away by debug at log
  5337.474: message, Disable, MarkForDelete ("put away ... 1 tick(s) after Disable; at 332CF5A0"). Due day 19.16.
  Waited "for no trail point" until 5532.815. Return at 5538.874 (200 s after the escape): trail point 14 (-31643,
  -25447, 5915), 3803 units from the player: FF002413; escort FF002414. A tick after the spawn: FF002413 life state 0, a
  combat controller; FF002414 life state 0, no combat controller. Order lines: FF002414 `TravelToRef player 1` (the
  first sight of an order line); none for Grit (combat controller from the first tick). Messages "has found you" and
  Grit: "You left me bleeding. I came to return it." Hunt lines: 3841, 1204, 1089 units, "fights". New ID, not the
  original's.
- Saves and loads with the party out: "rival load: 1 rivals, 0 leftovers; 0 references did not resolve" (5571.698);
  "rival save: 1 rivals" at 5340, 5399, 5634, 5718.
- 5688.056 "rival trail: emptied at frame 182983 (a jump, another space or an interior)".
- **rival FAILED** at 5739.107: Gage (slot 1, 001629A7, band pg, male, guns; got away "farther than fAwayFar", message
  "A Powder Ganger got away from you. This is not over." at 5736.105): `Gage's original 001629A7 could not be put away
  (its disabled bit is not set 3 ticks after Disable)`. After it "rival save: 2 rivals" (5801.564) and Gage "is due
  (day 19.48, now 15.76) and waits for the fight not quiet" to the log's end (5846). 001629A7 has an 8-digit ID without
  the FF prefix: a base-game or plugin reference, not a spawned one (Grit's FF... was placed by the lab).
- The user's verdict (Turkish, free words, not item by item): "bence her sey cok iyiydi, baya begendim bu yeni
  ozelligi" (all very good, liked the feature a lot). Questions 1 to 6 were not answered one by one; whether the name
  showed on his body ("Search Grit") is not known.

## Read by the medium lane (2026-12-06)
Gage's failure and the 630 s gap are read in `docs/feature-plan.md`, F7, "Take 1, run 8's Gage put-away, read":
the engine ignores `Disable` on a reference with an enable state parent (FPGE gives 001629A7 one); the 630 s was
the load itself. Step 6's keys are set (`bOn`, `bLog`, `fDebugReturnSeconds`, `iDebugMake` all 0).

## Stop, to the medium lane
The "rival FAILED" line for Gage (put-away failed on a reference with a plugin ID, 3 ticks after Disable). Not read
further. Step 4's step 6 (keys back: bLog=0, fDebugReturnSeconds=0, iDebugMake=0, distances and fClearRadius at the
design's values) is NOT done: the keys stay as part B left them (and iDebugMake is 2) until the medium lane decides.
Game and MO2: open.
