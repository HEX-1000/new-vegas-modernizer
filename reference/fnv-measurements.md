# Fallout: New Vegas, camera survey measurements

Measured on 2026-11-23 from `reference/fnv/F00.mp4`, `F01_<config>.mp4` (camera turns) and
`F02_<config>.mp4` (aim in and out), all 1600x900 at 60 fps, with `tools/measure_clip.py` (the F02
runs through `tools/survey_measure.py`). Frame numbers are 0-based frames of those files. Pixel
positions are x from the left, y from the top. Targets come from `reference/mafia-de-measurements.md`,
table "What FNV has to match".

Every number here is a measurement of the picture, not a value read from the game, except where a
line says "console" (read with `getangle`/`getpos`). Evidence (curve tables, tracks, gridded frames,
per-clip summaries `F02_<config>_summary.txt`, `fov` outputs) is in `reference/fnv/measure/`.

Replace this file when numbers change; do not append.

## How the takes were made

- Every take starts from a fresh console load of Save 3 (MODLOG Log, 2026-11-23). The input is a
  script (`tools/fnv_drive.py take`), the same for every configuration: F00 first person, 2 s still,
  360 degrees left in 7 s, 1 s, 360 right in 7 s. F01 third person holstered, wheel 30 notches out
  first: 360 left in 4 s, 360 right in 4 s, up past the stop in 1.5 s and hold 2 s, down past the
  stop in 3 s and hold 2 s, back to level in 1.5 s. F02: pistol drawn, 5 x (aim 1.3 s, release, 1.3 s),
  holster, rifle by console, draw, 5 x the same.
- Mouse counts per full turn were measured with the console before the takes (MODLOG Log). At FOV 65
  the third-person scale changes with the FOV; the 65 takes use 3625 counts. All F01 turns close to
  within 1 px (`pair` first frame against the frame after each turn), except where noted.
- Clips have 0 to 2 repeated frames each. No transition used below has a repeat inside.
- Configurations: `vanilla` (baseline), `moderncam` (Modern Camera 2.1 defaults), `moderncam-framed`,
  `a3pc` (Advanced 3rd Person Camera 2.03 with its INI 2.0, defaults), `a3pc-framed`,
  `a3pc-moderncam` (both, defaults), `a3pc-moderncam-framed`. INI values: MODLOG Log 2026-11-23 and
  `reference/fnv/ini/`.

## Field of view

F00 (first person, a turn in place, the tool test): `fov` gives 91.50 degrees horizontal (bootstrap
spread 91.50 to 91.50, all points within 3 px) on both turns, and the summed turn at that FOV is 359.0
(left) and 358.9 (right) degrees. Pass: the sum is within 5 of 360.

Reading: FNV's FOV number is the horizontal angle of a 4:3 picture, the same reading as for Mafia's
option. 75 at 4:3 gives 91.3 degrees at 16:9 (measured 91.5); 65 gives 80.7, Mafia's hip FOV. This
mapping fits both games' measurements; it is an inference, not read from either game.

F01 (third person), `fov` with points from the sky and mountain tops (`--band 0,300 --exclude
0,0,200,900`, leaving out the near pole on the left). The camera orbits the character, so the summed
turn is short of 360 (Mafia's: 8 to 9 % short).

| Configuration | FOV setting | Turn left: FOV, spread, summed turn | Turn right: FOV, spread, summed turn |
|---|---|---|---|
| vanilla | 75 | 91.25 (91.20 to 92.50), 349.0 | 91.25 (89.25 to 92.50), 339.0 |
| moderncam | 75 | 91.50 (91.25 to 92.00), 343.0 | 91.25 (90.75 to 93.25), 348.4 |
| moderncam-framed | 65 (Modern Camera) | 82.00 (78.50 to 84.75), 328.7 | 80.75 (77.00 to 85.25), 338.6 |
| a3pc | 75 | 91.50 (88.50 to 91.75), 335.9 | 90.50 (90.25 to 94.75), 340.1 |
| a3pc-framed | 75 | 91.25 (89.25 to 94.00), 332.8 | 91.25 (91.00 to 94.50), 341.6 |
| a3pc-moderncam | 75 | 92.00 (87.00 to 94.25), 338.3 | 91.25 (90.00 to 95.00), 342.5 |
| a3pc-moderncam-framed | 65 (Modern Camera) | 80.50 (78.75 to 83.50), 339.2 | 80.50 (78.75 to 85.26), 335.7 |

Target 80.7, tolerance about 3: only the configurations with Modern Camera's FOV option at 65 reach it.
A3PC has no FOV option.

## Camera at rest ("hip")

Read by eye from gridded frames (`*_grid.png`; sharp edges about 5 px). Unarmed: F01 frame 30; pistol
drawn: F02 frame 30 to 47 (the rest frame before the first aim). For the framed configurations the
frames come from `fnv_drive.py frames` screenshots; `pair` against the clip's frame 30 gives size
1.000 and centre within 2 px, so the readings hold for the clips.

| Configuration | Unarmed head top y | Unarmed head centre x | Unarmed shoulders x (width) | Pistol head top y | Pistol head centre x |
|---|---|---|---|---|---|
| Target (Mafia) | 354 (info) | 625 (info) | 180 +- 9 | 382 +- 27 | 659 +- 48 |
| vanilla | 350 | 540 | 390 to 672 (282) | 370 | 570 |
| moderncam | as vanilla (`pair` f30: size 1.0002, centre within 1 px) | | | | |
| moderncam-framed | 358 | 630 | 530 to 723 (193) | 384 | 665 |
| a3pc | 330 | 585 | 484 to 672 (188) | 362 | 532 |
| a3pc-moderncam | as a3pc (`pair` f30: size 0.997, centre within 3 px) | | | | |
| a3pc-framed | 355 | 626 | 531 to 718 (187) | 386 | 664 |
| a3pc-moderncam-framed | 360 | 625 | 531 to 716 (185) | 390 | 663 |

- The framed configurations were tuned to these targets (MODLOG Log). `moderncam-framed` is 4 px wide
  of the body-scale tolerance.
- In every configuration the character turns with the camera at rest: the back stays in view through
  both turns (F01 contact sheets). In Mafia the camera orbits and the character does not turn.
- A3PC moves the camera when a weapon is drawn or holstered (its separate "Weapon" position): a size
  change of 0.7 to 2.4 % over 10 to 20 frames at F02 frames about 902 and 1256 to 1311.
- Mouse wheel: vanilla and `moderncam` change the camera distance (30 notches out from the save's
  distance gives the frames above). `moderncam-framed` locks it (`bLockZoom=1`). With A3PC the wheel
  gave no visible change (A3PC's tweaks INI sets `bNoScrollwheelPOVChange=1`). Not checked separately
  for `a3pc-moderncam`.
- Pitch: vanilla third person stops at +-89 degrees (console); F01 takes end within 0.05 degrees of
  level (console) in `vanilla` and `moderncam-framed`.

## Aim camera (F02)

Size of the background, rest frame against the settled aim frame (`pair`); near = the store front
(about 19 m), far = mountains and far houses. Point under the screen centre: where the rest frame's
centre lands in the aim frame.

| Configuration | Pistol near / far | Rifle near / far | Centre lands at (pistol, rifle) | Rest before against rest after (pistol, rifle) |
|---|---|---|---|---|
| vanilla | 1.2044 / 1.2047 | 1.8520 / 1.8515 | (800.0, 450.0), (799.9, 449.7) | 1.0000, 1.0000 |
| moderncam | 1.2041 / 1.2033 | 1.8532 / 1.8540 | (800.0, 448.9), (799.5, 452.4) | 1.0003, not run |
| moderncam-framed | 1.1891 / 1.1898 | 1.7993 / 1.7997 | (801.0, 449.8), (799.8, 450.8) | 0.9998, 1.0000 |
| a3pc | 1.2044 / 1.2054 | 1.8520 / 1.8526 | (800.0, 449.9), (799.9, 449.9) | 1.0000, 1.0000 |
| a3pc-framed | 1.2045 / 1.2043 | 1.8531 / 1.8521 | (799.9, 450.0), (799.6, 449.9) | 1.0000, 1.0000 |
| a3pc-moderncam | 1.2047 / 1.2031 | 1.8518 / 1.8549 | (799.7, 450.6), (800.1, 449.2) | 0.9981, 1.0005 |
| a3pc-moderncam-framed | 1.1886 / 1.1920 | 1.7990 / 1.7979 | (801.2, 449.2), (799.0, 449.7) | 1.0000, 0.9998 |
| Target (Mafia) | 1.49 / 1.41 | 1.91 / 1.78 | within 10 px | 1.00, within 7 px |

- In every configuration the aim is the game's own zoom: near and far scenery grow by the same factor
  (no forward move of the camera; Mafia's near scenery grows 1.06 times more), the centre stays put,
  and the camera returns to rest (all centres within 4.4 px). The factor is relative to the base FOV:
  1.204 (pistol) and 1.852 (rifle) at 75, 1.189 and 1.799 at 65. Pistol at 65 misses the 1.41 target
  by 16 %; rifle at 65 is 1 % from 1.78.
- Far values of `vanilla` and `moderncam` are from a second `pair` with the region 520,200,810,460
  (the first far region held 3 to 12 matches).
- No configuration moves the camera to the shoulder. Where the character is while aiming with the
  pistol (by eye, about 10 to 20 px; `F02_<config>_f<frame>_aim_pistol_grid.png` and
  `F02_aim_pistol_composite.png`, half size with a 50 px grid):

| Configuration | Head top y | Rightmost point of the head x |
|---|---|---|
| Target (Mafia) | 207 at the left edge | 247 |
| vanilla | 370 | 610 |
| moderncam-framed | 400 | 700 |
| a3pc | 350 | 550 |
| a3pc-framed | 380 | 690 |
| a3pc-moderncam-framed | 390 | 680 |

## Aim transitions (F02)

10 to 90 % time from `curve` on the near region, median of the five cycles per weapon (range in
brackets), in frames at 60 fps. Curve tables: `reference/fnv/measure/F02_<config>_curve_*.tsv`.

| Configuration | Pistol in | Pistol out | Rifle in | Rifle out | Fit error (rms), max |
|---|---|---|---|---|---|
| Target (Mafia) | 5.6 | 10.1 | 5.6 | 10.1 | under 0.02 |
| vanilla | 4.44 (3.37 to 4.47) | 3.93 (3.35 to 4.38) | 12.03 (11.60 to 12.44) | 12.01 (11.41 to 12.21) | 0.036 |
| moderncam | 3.44 (3.16 to 4.37) | 4.32 (3.34 to 4.39) | 11.69 (11.24 to 11.79) | 11.59 (10.82 to 11.89) | 0.044 |
| moderncam-framed | 4.25 (3.47 to 4.46) | 4.26 (3.40 to 4.51) | 12.13 (11.49 to 12.16) | 12.07 (11.49 to 12.44) | 0.030 |
| a3pc | 4.20 (3.52 to 4.41) | 4.06 (3.12 to 4.18) | 11.48 (11.43 to 11.69) | 11.88 (11.53 to 12.19) | 0.030 |
| a3pc-framed | 4.13 (3.50 to 4.39) | 4.13 (3.14 to 4.63) | 11.65 (11.49 to 11.77) | 11.77 (11.46 to 11.79) | 0.030 |
| a3pc-moderncam | 3.94 (3.11 to 4.39) | 3.87 (3.37 to 4.41) | 12.00 (11.22 to 12.67) | 12.43 (11.79 to 12.59) | 0.039 |
| a3pc-moderncam-framed | 4.14 (3.36 to 4.43) | 3.88 (3.43 to 4.39) | 11.69 (10.82 to 12.19) | 11.53 (11.43 to 12.45) | 0.032 |

- No camera mod changes the aim timing: it is the game's. Pistol about 4 frames both ways (0.07 s),
  rifle about 12 frames both ways (0.2 s). Mafia: 0.15 s in, 0.275 s out for both weapons. The
  pistol's zoom lasts 5 to 6 frames, so a phase offset between game and capture moves its 10 to 90 %
  time by up to a frame (range 3.1 to 4.5).
- Shape: the fitted ease exponent is about 1 (plain smoothstep) for the rifle in and out; the fits
  are worse than Mafia's (rms up to 0.044 against under 0.02), most for the short pistol curves.

## Against "What FNV has to match"

Best configuration: `a3pc-moderncam-framed` (all rest items pass).

| Item | Target | a3pc-moderncam-framed | Pass |
|---|---|---|---|
| Hip FOV | 80.7 +- 3 | 80.5, 80.5 | yes |
| Hip, pistol: head top y | 382 +- 27 | 390 | yes |
| Hip, pistol: head centre x | 659 +- 48 | 663 | yes |
| Hip, unarmed: shoulder width | 180 +- 9 | 185 | yes |
| Aim, pistol: head top at the left edge y | 207 +- 27 | 390, head not at the edge | no |
| Aim, pistol: rightmost point of the head x | 247 +- 48 | 680 | no |
| Aim: far scenery grows by | 1.41 / 1.78 (3 %) | 1.192 / 1.798 | pistol no, rifle yes |
| Aim: near grows more than far | 1.06 (info) | 1.00 | |
| Aim: point under the centre stays | within 10 px | within 1.2 px | yes |
| Aim-in 10 to 90 % | 5.6 +- 1 | 4.14 / 11.69 | no |
| Aim-out 10 to 90 % | 10.1 +- 1 | 3.88 / 11.53 | no |
| Shape | smoothstep, rms under 0.02 | rms up to 0.032 | no |
| Returns to rest | size 1.00, centre within 7 px | 1.0000, 4.4 px | yes |

`3pco` (3rd Person Camera Overhaul) was not needed: configurations 2 to 4 reach the rest targets.

## Not measured

- Aim FOV of FNV directly (a turn while aiming); the zoom factors above give it under the 4:3 reading.
- Camera behaviour while moving, against walls, and in interiors.
- Recheck (a) at 30 m and the corner test (MODLOG Log, Open).
- A first-person body: Enhanced Camera draws none in `lab` (MODLOG Log, Open).
