# The final pass: the copy against the original (made by tools/final_compare.py)

Copy: `D:\Projects\mash-ups\reference\wildcard\final\copy\start1`. Original: `D:\Projects\mash-ups\reference\wildcard\final\original\start1`. LIMIT marks a number over a limit of docs/final-pass.md, Part E. No verdict here.

## Per leg

| leg | copy | original | heap at the end, copy (used / committed MiB) | original |
|---|---|---|---|---|
| start | ok | ok | 253.6 / 448.3 | 249.6 / 448.2 |
| frame | ok | ok | 267.3 / 448.3 | 281.1 / 448.2 |
| travel | failed (LegFailed: places not reached or not put on the spot: primm) | crashed (the game process is gone) | 278.7 / 638.2 |  /  |
| pipboy | ok | - | 288.5 / 638.2 | - |
| fight1 | ok | - | 300.2 / 638.2 | - |
| saves | ok | - | 302.0 / 653.4 | - |
| fight2 | ok | - | 305.2 / 653.4 | - |
| end | ok | - |  /  | - |

## Frame times

- frame frame_pass1: copy median 16.68, p95 16.79, p99 16.92, largest 135.72, over 33.4 ms 7 (8007 frames); original median 16.68, p95 16.80, p99 16.91, largest 77.36, over 33.4 ms 5 (8018 frames)
- frame frame_pass2: copy median 16.68, p95 16.78, p99 16.90, largest 31.79, over 33.4 ms 0 (8032 frames); original median 16.68, p95 16.79, p99 16.90, largest 70.38, over 33.4 ms 4 (8032 frames)
- travel rtss_p00_primm.csv: copy no recording; original median 16.68, p95 16.84, p99 16.94, largest 462.87, over 33.4 ms 1 (2359 frames)
- travel rtss_p01_bisonsteve.csv: copy median 16.68, p95 16.79, p99 16.88, largest 17.16, over 33.4 ms 0 (2388 frames); original median 16.68, p95 16.80, p99 16.88, largest 17.03, over 33.4 ms 0 (2379 frames)
- travel rtss_p02_yard.csv: copy median 16.68, p95 16.79, p99 16.90, largest 17.00, over 33.4 ms 0 (2384 frames); original median 16.68, p95 16.84, p99 16.92, largest 65.83, over 33.4 ms 1 (2386 frames)
- travel rtss_p03_goodsprings.csv: copy median 16.68, p95 16.80, p99 16.87, largest 17.05, over 33.4 ms 0 (2382 frames); original median 16.68, p95 16.80, p99 16.88, largest 17.07, over 33.4 ms 0 (2379 frames)
- travel rtss_p04_prospector.csv: copy median 16.68, p95 16.80, p99 16.89, largest 17.01, over 33.4 ms 0 (2360 frames); original median 16.68, p95 16.79, p99 16.89, largest 17.05, over 33.4 ms 0 (2384 frames)
- travel rtss_p05_nipton.csv: copy median 16.68, p95 16.84, p99 16.95, largest 86.37, over 33.4 ms 3 (2369 frames); original median 16.68, p95 16.79, p99 16.89, largest 17.12, over 33.4 ms 0 (2391 frames)
- travel rtss_p06_novac.csv: copy median 16.68, p95 16.82, p99 16.94, largest 17.06, over 33.4 ms 0 (2382 frames); original median 16.68, p95 16.82, p99 16.90, largest 17.07, over 33.4 ms 0 (2383 frames)
- travel rtss_p07_bouldercity.csv: copy median 16.68, p95 16.79, p99 16.88, largest 73.81, over 33.4 ms 2 (2369 frames); original median 16.68, p95 16.79, p99 16.88, largest 17.03, over 33.4 ms 0 (2377 frames)
- travel rtss_p08_mccarran.csv: copy median 16.68, p95 16.80, p99 16.88, largest 17.94, over 33.4 ms 0 (2383 frames); original median 16.68, p95 16.82, p99 16.93, largest 458.41, over 33.4 ms 2 (2346 frames)
- travel rtss_p09_freeside.csv: copy median 16.70, p95 19.38, p99 20.60, largest 22.00, over 33.4 ms 0 (2336 frames); original no recording
- travel rtss_p10_strip.csv: copy median 16.68, p95 16.83, p99 16.91, largest 17.17, over 33.4 ms 0 (2387 frames); original no recording
- travel rtss_p11_tops.csv: copy median 16.68, p95 16.93, p99 18.03, largest 44.60, over 33.4 ms 1 (2384 frames); original no recording
- travel rtss_p12_fort.csv: copy median 16.68, p95 16.82, p99 16.91, largest 21.19, over 33.4 ms 0 (2384 frames); original no recording
- travel rtss_p13_yard2.csv: copy median 16.68, p95 16.82, p99 16.88, largest 17.01, over 33.4 ms 0 (2378 frames); original no recording
- pipboy rtss_pipboy.csv: copy median 16.68, p95 16.80, p99 16.87, largest 17.08, over 33.4 ms 0 (8042 frames); original no recording
- fight1 rtss_fight1.csv: copy median 16.68, p95 16.85, p99 16.94, largest 52.48, over 33.4 ms 1 (4569 frames); original no recording
- fight2 rtss_fight2.csv: copy median 16.68, p95 16.80, p99 16.92, largest 20.59, over 33.4 ms 0 (4574 frames); original no recording
- the reload from the pause menu, copy: largest frame 380 ms; frames over 33.4 ms [101.87, 380.01]
- the reload from the pause menu, original: largest frame 922 ms; frames over 33.4 ms [123.87, 195.97, 375.66, 907.04, 922.24]

## Pass 2 of leg 1, the stop rule's four tests

- copy: median 16.68, p95 16.78, p99 16.90, largest 31.79, over 33.4 ms 0 (8032 frames); frames over 33.4 ms at []
  - against S0: no stop event
- original: median 16.68, p95 16.79, p99 16.90, largest 70.38, over 33.4 ms 4 (8032 frames); frames over 33.4 ms at [(23.83, 37.7), (23.92, 45.06), (56.52, 35.23), (57.81, 70.38)]
  - against S0: LIMIT frames of 50 ms or more: [(57.81, 70.38)]; frames over 33.4 ms neither a console step nor the pair: [(23.83, 37.7), (23.92, 45.06), (57.81, 70.38)]
- the copy against the original: no stop event

## Per start

- copy: heap peak used 624.6 MiB, committed 732.1 MiB LIMIT (over 720 MiB)
- copy: crash logs: none
- copy: probe passes with entries that are not forms: none
- original: heap peak used 623.7 MiB, committed 730.5 MiB
- original: crash logs: none
- original: probe passes with entries that are not forms: none
- error lines of the copy's nvse.log the original's lacks: 7 LIMIT
  - `Error in script 2701C9A6 (MAPMOCallbackMenuModeSCRIPT) in mod Main And Pause Menus Overhaul.esm`
  - `Error on line 1`
  - `Operator $ failed to evaluate to a valid result`
  - `RegisterCommand  [2903]  FailQuest`
  - `RegisterCommand  [3165]  GetQuestFailed (GetQF)`
  - `RegisterCommand  [317D]  SetJohnnyOnFailQuestEventHandler (SetOnFailQuestEventHandler)`
  - `Script line approximation:  ("mapmo\logos\" + ##$MAPMOList[MAPMOMainQUEST.MainTitleLogo]##) (error wrapped in ##'s)`
- error lines of the original's nvse.log the copy's lacks: 0
- copy NVCombat.log: fault lines 3 LIMIT; guard 'installed' lines 1; guard lines for a reference 3, for one other than FF0023E5 0
  - `[   52.330] f10 (after all plugins loaded): the table C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\Data\NVSE\Plugins\NVCombat_F10.txt (265884 bytes) is read: 94 kinds, 7135 bases, 48 classes, `
  - `[   91.958] engine values before any write: fOverShoulderPosX 40.000, fOverShoulderPosZ -10.000, fVanityModeWheelMin 30.000, fVanityModeWheelMax 250.000, fVanityModeForceDefault 300.000, fChaseCameraM`
  - `[ 3827.916] exit message 1: 106370 camera frames, 0 faults, player FOV field left to a downstream value 0 times`
