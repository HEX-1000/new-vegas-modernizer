# F8 measurement, session 1 (light lane, Sonnet 5.5, 2026-12-03 12:10 to 12:45)

State: NVCombat 28, `[Sight]` bOn 0, bLog 1. Load lines as in "Version 28, built" item 7 all present, no "NOT as read",
"FAILED" or "SIGHT FAULT". `NVCombat.log` "sight:" counts: about 1,650 formula calls per 10 s, about 290 player rows
and 70 NPC-to-NPC rows per 10 s (CSV 36,800 rows after 24 min).

## What was done
- Place: Primm, "Wilderness -12 -14" side, player at x -50500, y -60500 (terrain z about 6290, flat to the south,
  terrain 6260 to 6296 at y -61000..-63000), facing south (angle 180). Found with `GetTerrainHeight` (JIP, works in
  the console); the first plan (x -50500 y -61000 in one jump from the coaster platform) crashed the game
  (crash register line 2026-12-03 12:16, Stewie's Tweaks low-actor update, not NVCombat); two hops of about 3,000
  units did not.
- NPCs: NCR troopers (`000A46EF`, `SetRestrained 1`, `SetGhost 1`, z from `GetTerrainHeight + 5`) at 700, 1400, 2800,
  4200, 5600, 7000, 8050 units, fanned within +-35 degrees of south. Ids in the CSV: FF002420 (700), FF001128 (1400,
  the replacement after two lost ones), FF00242A, FF00242B, FF00242C, FF00242D, FF00242E. Two of them were lost:
  a first one at 1400 fell from z 6900 and died; a second one vanished 17 s after being placed (cause not found).
- Conditions (30 s each, `tools/f8_cond.py`, windows in `conditions.json`): 12:00 clear stand and sneak, 19:30,
  00:00, 00:00 with the Pip-Boy light. The standing and sneaking states and the Pip-Boy light were not always what
  the label said (key toggles landed late), so the real table is grouped by the rows' own `light` and `sneaking`
  columns: `table1.txt` (`tools/f8_table.py`). Use that, not the condition names.
- NPC to NPC at 30 m (2,100 units, NCR trooper and Powder Ganger, day): rows both ways, seen 1, los 1, v -13 and
  -14, combat 0. The 60 m and 85 m pairs gave no rows (the CSV logs one NPC row in 20; also they may sit outside
  the cells that run AI). `GetCombatTarget` could not be asked: Improved Console variables (`ref rA1 = ...`) are empty
  again after a few minutes, so a pair must be queried in the same console session it was made in.

## Readings (table1.txt; Perception about 6 troopers, player not moving)
- los/seen is 1 up to 4,200 units and 0 from 5,612 units, at every light, day and night, outdoors. So something
  cuts the line of sight between 4,200 and 5,612 units (not the 8,192 gate); not read.
- v above 0 (detected) only close: 700 units needs light 31 or more standing (v 12 at light 31-50, 38 at 51-70,
  46 at 71+; -7 at light 15; -18 at light 0-7); 1,400 units only at light 51 or more (2 to 6); 2,800 units never
  (-27 at noon). Sneaking lowers v by about 15 at 700 (31 against 46 at noon); at 1,400 noon -8 against 6.
- Light seen: noon 71 to 78, 19:30 transition 12 to 35 then 20 to 40, 00:00 clear 15 (27 on one retake),
  Pip-Boy light on 69, NPC-looker rows outdoors by day 100. Under 8 only after 19:30 sneaking (0 to 8).
- So with k 3 at noon the range with v above 0 would reach only about 3 x 1,400 = 4,200 units, but the cut between
  4,200 and 5,612 units then decides, not k.
- HUD word: `[CAUTION]` showed while sneaking at noon in the grass (cause not isolated; Primm NPCs are near).

## Not done (and why)
- Item 1, the frame pass with `bLog` 0: not run (needs a game session with the key at 0).
- The darkest weather at 00:00: weather ids not known; `fw` on ids 000FFC80 to 000FFC8A (except 88) changed nothing
  (light stayed 27). Needs the list's weather ids (xEdit or a probe); not guessed.
- The interior (lit room, dark corridor, NPCs at 5, 10, 20 m): not run (a cell change with NPCs placed risked
  another crash, and the refs would be lost).
- Item 5 stills of the NPC row at `fLODFadeOutMultActors` 6: one still only (`still_noon_south.png`), taken in tall
  grass while sneaking, shows nothing of the row. Not useful.
- The 60 m and 85 m NPC-to-NPC pairs' rows, and whether combat starts.
- Pip-Boy light condition is mixed: light 15 to 69 within one window.

## For the heavy lane
Start values cannot be set from the table without these: the cut between 4,200 and 5,612 units, light under the
darkest weather, indoor numbers. The data shows detection ends at about 1,400 to 2,000 units today, far below the
estimate of 41 m (2,860 units) in the plan; NPC Perception, the cone or `fSneakMaxDistance` (3,066) may explain it.

## Read by the heavy lane (2026-12-03, Opus session)
`docs/feature-plan.md`, F8, "After measurement session 1": the distance factor is (1 - distance / 6,132) to the
power 5 (Sweet Dynamic Detection System sets the exponent at each load), every seen row fits the formula
(`tools/f8_check.py`), the cut beyond 4,200 units is not a distance limit (line of sight 1 at 7,428 and 8,190 units
earlier in this CSV; most likely the ground on that line), and the third caller 0096C5BB is the player's own look.
Start values and version 29 there; session 2's plan in F8, "The measurement, session 2"; expected ranges in
`ranges_v29.txt`.
