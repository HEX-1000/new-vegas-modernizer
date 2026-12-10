# L1 take 2, 2026-12-04 (medium lane, Opus 5.5): result

Three starts of the game (A, B, B2), eleven sweeps. The fault is on the clip and repeats by direction. It stays
with the water system off, the occlusion query on, the multibound check toggled, in first person, and with LOD
Fixes' `bAllowForceUpdates=1`. With LOD Fixes' DLL off there is no pop, because the far ridge is never drawn.

## The view

The user walked east from take 1's spot and found the fault by turning the camera. `A_view.txt`: position
-32163.91, -26071.50, 5912.08 (cell (-8, -7), 604 units into it; take 1 stood in cell (-9, -7), 1020 units
west), `player.getangle x` -1.55, `z` 79.55. Third person, weapon in its thigh holster, no sneak text
(`A_view.png`, `R1_pre.png`). The camera looks east at the tall tower; the ridges behind the fence on both sides
of the tower are the ones that go and come.

The view is about level (-1.55 degrees), so the record's upward pitch is not needed for the fault. P0 (the same
sweep at pitch 0) was not run: it would have differed by about 9 mouse counts. Take 1 most likely lacked the
fault because of its place: one cell further west, so the loaded cells end one cell (4096 units) further west
and different LOD blocks lie at their edge. Not tested.

## Sweeps

Sweep: 34 s, a full turn left over 14 s and back over 14 s (`fnv_drive.py take F00 --no-load`), 5714 counts a
turn in third person, 6800 in first. Measure: `take1/pop2.py`, rows 150 to 262 (the ridges against the sky; R0
was measured with rows 30 to 200 as well and gave smaller values, largest sum3 59.9 against 71.6), F1 with rows
100 to 220. Each verdict is read from the pictures: `<name>_sheet.jpg` (every event with sum3 >= 40: before,
after, difference x5) and `<name>_key.jpg` (the same at R0's pop times). A pop is a filled band along a far ridge
in the difference.

| Sweep | Start | Condition | Verdict | Pop times seen (s) | Largest sum3 | Events >= 40 |
|-------|-------|-----------|---------|--------------------|--------------|--------------|
| R0 | A | the copy as it is | pops | 2.150, 2.600, 3.500, 4.083, 14.733, 15.150, 18.100, 18.517, 29.167, 29.767, 30.633, 31.133 | 71.6 | 21 |
| R1 | A | the same, again | pops | 2.150, 2.583, 14.733, 15.133, 18.100, 29.183, 30.650, 31.117 | 68.7 | 18 |
| W | A | `ToggleWaterSystem` ("Water System Off") | pops | 2.150, 2.600, 18.100, 29.167, 30.633 | 69.1 | 13 |
| O | A | `ToggleOcclusion` ("Occlusion Query : on") | pops | 2.150, 15.150, 18.100, 30.633 | 66.5 | 14 |
| M | A | `ToggleMultiboundCheck` (no text) | pops | 2.167, 2.617, 14.750, 15.183, 18.117, 18.533, 29.183, 30.667, 31.133 | 73.8 | 15 |
| F1 | A | first person | pops | 2.683, 3.350, 13.850, 14.550, 15.200, 15.917, 17.383, 18.083, 18.750, 19.433, 29.933, 30.600 | 97.6 | 12 |
| R2 | A | the same as R0, after the switches (game time now night) | pops | 2.150, 2.600, 3.500, 4.083, 14.717, 15.167, 18.117, 18.517 | 61.8 | 8 |
| B0 | B | LOD Fixes' DLL off (`[INI] LOD Fixes and Improvements - NVSE` unticked) | none; the ridge is never drawn | none | 47.2 | 3 (a tower, the character, fences) |
| B2 | B2 | LOD Fixes on, `bAllowForceUpdates=1` | pops | 2.417, 3.883, 14.550, 14.967, 15.933, 17.283, 18.267, 18.683, 29.333, 29.917, 30.817 | 62.8 | 14 |

"Pop times seen" lists the times whose pictures were looked at and show a pop; W and O have more events in their
sheets than the key times. R1 repeats R0 within 0.03 s at every time it shares with it, so the fault is tied to
the camera's direction. The pops sit near the start direction of the sweep, the same direction after one full
turn (14.5 to 15.9 s and 17.3 to 18.7 s) and back at the end: the ridges east of the tower.

B0 and B2 were set to A's view with `cow wastelandnv -8 -7`, A's position, `player.setangle z 79.55` and `x
-1.55` (`B_view.txt`, `B2_view.txt` read the angles back), then `raw "rel 1825 0"` because `setangle` turned the
character and not the camera (`B_view.png`). `B_view2.png`, `B2_view2.png`: the compass, the tower and the
horizon as in `A_view.png`. B2's pops come 0.25 s later than R0's, so its start direction is a few degrees off A's.

## What B0 shows

`still_compare2.jpg`: R0, B0 and B2 at 3.0 s and 15.4 s, moments between B2's pops. R0 and B2 show the tall
rocky ridges behind the fence; B0 shows only low hazy hills there. `still_compare.jpg` (1.0 s and 16.5 s, the
sweep's still moments): R0, R1 and R2 with the ridges, B0 and B2 without them (B2 starts a few degrees off,
on the other side of a pop direction). So with LOD Fixes' DLL off the ridge is absent for the whole sweep; with
it on, with either INI value, the ridge is drawn and drops out for a moment at fixed directions.

## For the heavy lane

- By "How the heavy lane reads it": W with pops and B0 without, so "another hook of LOD Fixes"; B2 with pops, so
  its INI line is not enough. B3 and C were not run (the plan ends the sitting after B2).
- B0's "no pop" is not a repair: the ridge is missing throughout, which looks like the engine's own LOD without
  LOD Fixes. LOD Fixes draws the ridge and loses it at some directions.
- Not tested: LOD Flicker Fix (depth, candidate 4) and Fog-based Object Culling and Engine Optimizations with
  the ridge visible (B3), a newer LOD Fixes than 1.33, the original profile at this view.
- Also seen: game time runs (R2 at night, about 20 minutes after hour 12 was set); B2's sky was pink and violet
  for the whole start (`B2_view.png`), likely the weather change from `fw`. Neither changed the verdict.

## State after the sitting

- The copy's lists restored and checked after B (`wc_lodpop_switch.py restore`, "restored and checked"); the
  three mods ticked again. `LOD Fixes.ini` put back from `C:\Modlists\_backup\20261204-lodfixes-ini\` (same
  bytes, `bAllowForceUpdates=0`).
- nvse.log: start A loaded all three DLLs; start B loaded FogCulling and EngineOptimizations and not LOD Fixes;
  start B2 all three.
- No crash log in either crash folder since 2026-12-03.
- The original profile: no file changed (hash list `original_before.txt`; backup
  `C:\Modlists\_backup\20261204-original-before-lodpop2`). `selected_profile` names the copy.
- `overwrite`: only `Config\zebumper\zebumper's cross mods config.ini` rewritten (62 bytes, same size), as in
  take 1 (`overwrite_before.txt` is the list before).

## Files

`<name>.mkv` (clip), `<name>_pre.png` (still before the sweep), `<name>_pop2.csv`, `<name>_sweep.txt` (what the
commands printed), `<name>_<t>.jpg` (top four events), `<name>_sheet.jpg`, `<name>_key.jpg`; R0 and F1 with
`_r30`/`_r100` and `_r150` for the two bands. `A_view.txt`, `*_prep.txt`, `*_view.txt`, `Wa.txt` to `Mb.txt`
(console answers). Tools: `sweep.py` (one sweep with its measure), `chain.ps1` (toggle, sweep, toggle, sheets),
`sheet.py` (all events or given times of one sweep), `still_compare.py` (several sweeps at the same times).
