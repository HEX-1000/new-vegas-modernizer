# L1 take, 2026-12-04 (light lane): table of sweeps

Spot: NCR Correctional Facility yard, cell (-9,-7), pos -33183.6 / -26005.3 / 5917.1, hour 12, clear weather,
`tgm` and `tdetect` on. Sweep: 34 s, a full turn left over 14 s and back over 14 s. Event = residual >= 23
(`cam_pop.py`, `lodpop_pairs.py`). N = 5714 counts in third person and free camera, 6800 in first person.

| Sweep | Condition | Events | Median | First three event times (s) |
|-------|-----------|--------|--------|-----------------------------|
| A0 | copy as it is, third person | 4 | 11.59 | 12.950, 21.200, 27.767 |
| A1 | copy, first person | 19 | 10.27 | 2.833, 4.950, 5.933 |
| A2 | copy, `tfc` free camera | 11 | 9.21 | 0.017, 1.033, 4.600 |
| A3 | copy, `ToggleOcclusion` (answer: "Occlusion Query : on", so it was off before) | 15 | 10.83 | 3.067, 4.883, 5.667 |
| A4 | copy, `ToggleMultiboundCheck` (no text answer) | 13 | 10.66 | 3.050, 5.600, 8.950 |
| A5 | copy, `ToggleWaterSystem` ("Water System Off") | 18 | 10.65 | 2.983, 5.633, 6.250 |
| A6 | copy, `ToggleLODLand` ("Toggling all LOD.") | 24 | 10.24 | 3.067, 4.650, 5.550 |
| A7 | copy, nothing switched (same as A0) | 17 | 10.30 | 3.067, 4.650, 5.333 |
| A8 | copy, `ToggleBorders` on | 20 | 10.38 | 3.067, 5.617, 6.583 |
| B0 | copy, LOD Fixes / Fog Culling / Engine Optimizations off, third person | 8 | 11.75 | 3.033, 4.817, 5.433 |
| B1 | same, first person | 2 | 9.10 | 18.400, 23.567 |
| C0 | original profile, third person | 0 | 8.71 | none |
| C1 | original profile, first person | 2 | 8.91 | 5.400, 18.383 |

Notes for the heavy lane:

- A7 (same condition as A0) gave 17 events against A0's 4. The floor of 23 is not stable at this turn speed;
  A0 to A8 cannot be told apart by event count alone. Look at the `_pairs.png` files.
- Many events sit at 3 to 6 s in A1 to A8 and B0 (the first leg of the turn); A0 has none there.
- Start B: `nvse.log` had no line for the three DLLs, so the switch reached the game. Lists restored and checked.
- Start C: the first attempt lost the window (Alt+Tab did not work for the user); the game was restarted by the
  user. In C the yard has two NPCs standing in view (A and B did not). C's character wears a vault suit (the
  original profile's own save), A and B wear the copy's armor.
- Original profile put back byte for byte (`original_putback.txt`): 9 files restored, 6 deleted (autosaves,
  `modlist.txt`). `selected_profile` names the copy.
- `overwrite` changed only `Config\zebumper\zebumper's cross mods config.ini` (62 bytes) during the sitting.
- C0 has no `_pairs.png` (0 events). Files: `<name>.mkv`, `_pop.csv`, `_events.txt`, `_pairs.png`, `_pre.png`.

## Read by the heavy lane, 2026-12-04: the counts above are void

No sweep of this take has a pop. The events of the table come from the measure, not from the hills:
`cam_pop.py` looks at rows 30 to 200 (this take's hills lie at rows 150 to 260), and from A3 on the still text
"[CAUTION]" pulled its shift to 0 in 600 to 730 turning frames a sweep. A2 did not turn at all (`tfc`: the
camera inside the head). The reading: `docs/feature-plan.md`, L1, "Take 1, read".

The second measure, `pop2.py` in this folder (rows 150 to 262): `<name>_pop2.csv`, `pop2_events.txt`.

| Sweep | Summed turn of the first leg (px at 960) | Largest sum3 | Frames with sum3 >= 55 |
|-------|------------------------------------------|--------------|------------------------|
| A0 | 2425 | 46.6 | 0 |
| A1 | 2644 | 52.3 | 0 |
| A2 | -14 | 34.7 | 0 |
| A3 | 2492 | 50.9 | 0 |
| A4 | 2490 | 48.7 | 0 |
| A5 | 2474 | 58.5 | 1 (23.25: a tower at the edge) |
| A6 | 2464 | 64.3 | 4 (4.88, 28.30: the character against a tower; 25.38, 27.67: a tower at the edge) |
| A7 | 2468 | 58.6 | 1 (25.30: a tower at the edge) |
| A8 | 2466 | 52.7 | 0 |
| B0 | 2406 | 45.8 | 0 |
| B1 | 2702 | 47.8 | 0 |
| C0 | 2396 | 42.2 | 0 |
| C1 | 2701 | 48.8 | 0 |

For scale: the record of 2026-12-01, measured the same way with rows 30 to 200, has 15 pops with sum3 61 to 94
and no other frame above 37. All six frames of this take with sum3 of 55 or more were looked at with `pop2.py
show`; none shows a hill changing.
