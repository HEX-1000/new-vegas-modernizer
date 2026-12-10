# Item 7 play test, state when the usage limit hit (2026-12-03, 23:47)

Save used: F3Bison (made 23:24 from the user's #0018 Primm, the user's own kit, tgm off, health 132/132; not the lab kit).
Order drawn: A (F10.bOn 0) then B (F10.bOn 1), Squad.bScriptFight=1 in both. The user was not told which is which.

- Take A: 23:26 to 23:35 (571 s), BisonSteve01 then 02, out the front. The user looted ammo (no dynamite) by his own word.
  Files: PA/takeA.mkv, PA/NVCombat.log, PA/NVCombat_squad.csv, PA/takeA-cells.txt.
  Counts: 3 "squad flight" lines, 2 rally/made-due lines, F10's verdict given 0 (bOn 0), give way verdicts logged 17.
- Take B: 23:41 to 23:47 (388 s), one reload in the middle (state reset at 23:46:20, log 1652.8 s), the watcher went on.
  Files: PB/takeB.mkv, PB/NVCombat.log, PB/NVCombat_squad.csv, PB/takeB-cells.txt.
  Counts (cumulative log, includes A's lines): F10's verdict given 207 of 441 answers, 2 unlike the engine's, repositions 0,
  4 "squad flight" lines in total, 3 rally/made-due lines in total.
- No new crash log in the game folder (newest 20:20); overwrite\Root\Crash Logs newest 12-01.
- NOT done: reading each take's flight and rally lines against the video clock, tools/wc_f3_squad.py on both CSVs,
  the questions to the user (item 7's list), keys back (`F10.bLog=0 Squad.bLog=0`), item 8 handoff to the heavy lane.
- Keys now: F10.bOn=1 F10.bLog=1 Squad.bLog=1 Squad.bScriptFight=1.

## Read on 2026-12-04 (log split by hand: A = lines 350 to 516, B = lines 517 on of PB/NVCombat.log)
- Neither take shows an F10 "give way" verdict: every "f10 test" line says give way 0, repositions 0 (refused 0).
  Early verdicts are "fight (no enemy known)" (A 10, B 18), kinds powder_ganger (confidence 3) and one leader (confidence 4,
  reposition kind).
- Engine flight: A has 1 "squad flight" line (000D7F3D, 677.9 s, cover 2207 away) and 1 rally line; B has none after its load.
- B: F10's verdict was given for 75+ answers by 1512 s, none unlike the engine's, so bOn 1 changed nothing visible here.
- Not tabulated: per-man fown/fest/ftrue, the video clock match of the one A flight.
- Heavy lane: F10's give way never triggered with these odds (user's strong kit); the lab kit or a weaker player may be needed
  to test it. The user's wish (rare flight, hold fire for position) is in J1-jacklyn-results.md.

## The user's verdict (2026-12-04)
- Take A was F10.bOn 0, take B was F10.bOn 1 (told to the user after his answer).
- The user remembers hardly any difference. In B he died once and nearly died once; A felt easier. He says this is mostly
  his own aim and luck in the moment, not F10, and the test is not worth more time ("pace up, do the roadmap").
- One take each, different length and loot: no evidence either way. Decision: F10.bOn stays 1 at the user's word (2026-12-04)
  until the heavy lane decides; Squad.bScriptFight stays 1 (the user liked Jacklyn's behaviour). Logs off.
- For the heavy lane: F10 never produced a give way or reposition in these takes (strong player kit). The user's wish: flight rare,
  fight to the death at equal strength, flee or sneak when clearly outmatched, hold fire and take position before shooting.
