# Mafia: Definitive Edition, camera and aim measurements

Measured on 2026-11-23 from `reference/mafia-de/M01.mp4` (camera turns) and `M02.mp4` (aim in and
out), both 1600x900 at 60 fps, with `tools/measure_clip.py`. Frame numbers are 0-based frames of
those files (frame = seconds x 60). Pixel positions are x from the left, y from the top.

Every number here is a measurement of the picture, not a value read from the game. Lines marked
"derived" are computed from measured numbers with a stated assumption. Evidence (tracks, curve
tables, gridded frames) is in `reference/mafia-de/measure/`.

Added on 2026-11-24 from `M10.mp4` (a turn while aiming), `M11.mp4` (a turn with the pistol drawn),
`M01b.mp4` (M01 again) and the same four scenes played with a gamepad (`M01-pad`, `M02-pad`,
`M10-pad`, `M11-pad`). The clip is named at each number. Evidence: `measure/M10_fov.txt`,
`M01_fov.txt`, `M01-pad_pitch.txt`, `M02-pad_track.csv`, `*_sheet.png` (one frame every 2 s).

Replace this file when numbers change; do not append.

Movement (speeds, starts, stops, turns) is in `reference/mafia-de-movement.md`.

## Which clip each number comes from (decided 2026-11-24)

| Number | Clip | Why |
|---|---|---|
| Rest FOV | the options value (65), supported by `M01`, `M01b` and `M01-pad` | no clip narrows it below about 3 degrees |
| Rest landmarks, pitch behaviour | `M01` | unchanged; `M01b` adds nothing (the same scene with a still start) |
| Pitch stops | `M01` for the angles, `M01-pad` as the proof that they are stops | a held stick stays at the stop |
| Aim sizes, aim timings | `M02` (mouse) | `M02-pad` agrees to the frame; the mod is built for the mouse first |
| Aim FOV | `M10` and `M10-pad`, stretches of far scenery only | both clips agree; near walls spoil the method |
| Does the body follow the camera when armed | `M11-pad`, confirmed by `M11` | steady turns, both directions |

## How the numbers were taken

- `track`: per frame, the background's change against the previous frame (size, shift of the screen
  centre), from tracked corner points. Good for finding where a transition starts and ends. Not
  good for its size or shape: summed over a fast transition it was 4 to 12 % off.
- `curve` and `pair`: each frame matched directly against one settled frame (SIFT points). Used for
  every size ratio and every transition shape below.
- `fov`: field of view from a camera turn, from how tracked points speed up toward the screen edges.
  It does not use the turn angle.
- `grid`: a frame with a pixel grid, read by eye. Sharp edges are good to about 5 px, soft or dark
  edges to about 10 px.
- The recordings repeat a frame now and then (3 % of frames, MODLOG step 8). Curves with a repeat
  inside the transition were left out of the timing table.
- Passing vehicles can take over the tracker: in M02 frames 816 to 840 a truck fills the view and
  `track` reports a 447 px turn that did not happen (`pair` 225 against 1540 shows the same view).

## Field of view at rest (M01)

| Stretch | Horizontal FOV | 95 % spread | Turn summed at that FOV |
|---|---|---|---|
| Full turn left, frames 30 to 230 | 81.50° | 79.75 to 84.25 | 328.6° |
| Full turn right, frames 270 to 510 | 81.50° | 78.50 to 83.25 | 331.0° |

The options screen shows Field of View 65. A reading that fits: 65° is the horizontal angle of a
4:3 picture, and the vertical angle is kept on wider screens. At 16:9 that gives 80.7° horizontal
and 51.1° vertical (focal length 942 px at 1600 wide), inside both spreads. 65° taken as horizontal
or as vertical at 16:9 (97° horizontal) is outside them. This mapping is an inference.

The same command with one setting on all three rest clips (2026-11-24: `--band 0,520`, the character
and the HUD boxes excluded; step 6 for the mouse clips, 12 for the gamepad clip):

| Clip, frames | Horizontal FOV | 95 % spread | Points within 3 px |
|---|---|---|---|
| `M01` 30 to 230 | 81.50° | 77.00 to 84.75 | 38 % |
| `M01` 270 to 510 | 79.25° | 78.25 to 84.50 | 44 % |
| `M01b` 96 to 360 | 81.75° | 80.75 to 85.00 | 40 % |
| `M01b` 420 to 720 | 81.25° | 80.00 to 85.50 | 55 % |
| `M01-pad` 144 to 444 (far street) | 80.50° | 79.00 to 83.75 | 80 % |
| `M01-pad` 1152 to 1452 (far street) | 83.00° | 81.75 to 83.75 | 89 % |
| `M01-pad`, four other stretches (buildings close by) | 82.50° to 86.25° | 78.50 to 88.00 | 40 to 62 % |

All of them hold 80.7°; none is sharper than about 3°. The rest FOV stays 80.7° from the options
value. The gamepad clip does not help here: its street has buildings close to the camera, and at
rest the camera circles the character at about 2.4 m, so near scenery shifts sideways.

The summed turn is 8 to 9 % short of 360°. Expected: the camera circles the character, so scenery
shifts less than under a pure turn. It means the 81.5° is not biased by more than that, and the
`fov` method does not depend on the sum.

## Camera at rest ("hip")

Where the character is on screen. Feet are below the frame in all three states.

| Landmark | Unarmed (M01 f540, f582) | Pistol drawn (M02 f60) | Rifle drawn (M02 f1540) |
|---|---|---|---|
| Head top y | 354 (39.4 %) | 382 (42.4 %) | 371 (41.2 %) |
| Head x, left to right | 584 to 666 | 621 to 697 | 601 to 679 |
| Head centre x | 625 (39.1 %) | 659 (41.2 %) | 640 (40.0 %) |
| Head width | 82 | 76 | 78 |
| Shoulders x | 515 to 695 | 551 to 699 (body turned) | 535 to 700 |
| Jacket hem y | 740 (82.2 %) | 735 (81.7 %) | 737 (81.9 %) |

- The hem is at the same height in all three, so the camera distance is the same. The head sits 17
  to 28 px lower and 15 to 34 px further right with a weapon drawn. Likely the armed stance, not a
  second camera position; the clips cannot separate the two.
- No reticle at rest. A circle reticle (about 20 px across) is at the screen centre while aiming.
- Pitch does not move the character on screen near level: at 3.3° below level (f540) and 0.8° below
  (f582) head top, head centre and hem are the same within 2 px; at 7.7° above level (f596) the head
  top is 6 px lower and the body slightly larger. The camera orbits a point on the character.
- Unarmed, the camera turns around the character and the character does not turn with it (M01
  frames 30 to 510: his side and front come into view).
- The same with the pistol drawn and not aimed (`M11-pad`, standing still, two full turns, read
  from `measure/M11-pad_sheet.png`): his back at 0 s, his right side at 8 s, his front at 10 to
  12 s, his back again at 16 to 18 s; the second turn shows the same in reverse, front at 26 s.
  `M11` (mouse, another street) shows the same: front at 6 s and at 16 s. The body keeps its
  heading; only aiming (M02, M10) puts it behind the gun. Not recorded: how fast the body turns to
  the camera's heading when aim starts from the front or the side, and what it does when the
  character starts to walk.
- Corrected 2026-11-25: the lower stop is 55° to 60° below level, not 39°. `M03b`, recorded with
  the camera held at that stop, puts the horizon 1632 px above the screen centre (60° at a field of
  view of 80.7°, 55° at 70°). The sums below run short looking down, because the camera circles the
  character and the ground is close. `reference/mafia-de-movement.md`, "Correction to the camera file".
  The upper stop is not affected.
- Pitch range (summed rotations at 80.7°, each within about 10 %): 58° above level (held at frames
  680 to 800) and 39° below level (frames 1040 to 1180) in `M01`. These are the stops: in
  `M01-pad` the stick was held and the summed pitch is 59.9° up from the start, unchanged for 2 s
  (46 to 48 s), then 97.2° down to the lower stop, unchanged for 2 s (59 to 61 s). `M01` gives the
  same 97° from stop to stop. At the top the camera is low and close: head top at (480, 480),
  head 136 px wide, body running off the left and bottom edges (f740). At the bottom the body is
  seen from above, x 496 to 736, y 432 to 768 (f1100).
- Derived, rough (assumes a 1.80 m character with the hem at 55 % of body height below the head
  top): the camera is about 2.4 m from the character, the view axis passes about 0.45 m to the right
  of the body's midline and about 0.2 m below the top of the head.

## Aim camera (M02)

What changes between rest and aim, from direct matches of settled frames:

| | Pistol | Rifle |
|---|---|---|
| Near facade grows by (x 620 to 1600, y 0 to 430) | 1.4925, 1.4890 | 1.9063, 1.9061 |
| Far street grows by (x 0 to 560, y 60 to 470) | 1.409, 1.406 | 1.779, 1.785 (62 and 71 points) |
| Point under the screen centre at rest lands at | (796, 440), (796, 451) | (799, 450), (799, 451) |
| Rest before against rest after | size 1.002, centre within 7 px | size 1.000, centre within 1 px |

- The point under the screen centre stays there (centre is (800, 450)). The camera does not turn and
  does not move sideways by a measurable amount: 4 px is about 0.2° or about 8 cm at the facade.
- Near scenery grows more than far scenery, by about the same factor for both weapons (1.059 pistol,
  1.07 rifle; the rifle's far value rests on few points). This fits a camera that moves forward
  along its view axis by the same distance for both weapons, with the field of view narrowing by a
  different amount per weapon.
- After aiming, the camera returns to the same rest position.
- With a gamepad the transitions are the same (`M02-pad`, five cycles per weapon, from `track` in
  whole frames): aim-in 10 to 90 % in 4 to 6 frames, aim-out in 9 to 11, for pistol and rifle. The
  numbers in this file stay the mouse clip's.

## Aim field of view (M10, M10-pad)

`fov` on the turn made while aim is held, `--band 0,520`, the character and the HUD boxes
excluded, in stretches of 2 to 7 s.

| Weapon | Clip, frames | Scenery | Horizontal FOV | 95 % spread | Points within 3 px |
|---|---|---|---|---|---|
| Pistol | `M10` 300 to 600 | street and corner | 63.75° | 63.25 to 64.25 | 98 % |
| Pistol | `M10` 900 to 1200 | far street | 65.00° | 64.50 to 65.26 | 99 % |
| Pistol | `M10-pad` 150 to 450 | far street | 64.00° | 62.50 to 66.25 | 92 % |
| Pistol | `M10-pad` 750 to 900 | far street | 64.50° | 63.75 to 65.00 | 93 % |
| Pistol | `M10` 600 to 900, `M10-pad` 450 to 750 | shutters and shop fronts close by | 69.75°, 69.50° | | 94 %, 80 %; left out |
| Rifle | `M10` 1740 to 2100 | far street | 52.25° | 52.00 to 52.75 | 100 % |
| Rifle | `M10` 2460 to 2820 | street | 52.25° | 51.50 to 53.00 | 97 % |
| Rifle | `M10-pad` 1500 to 1900 | far street | 52.50° | 52.25 to 53.00 | 96 % |
| Rifle | `M10-pad` 2700 to 2820 | street, 24° of turn only | 50.50° | 49.75 to 51.50 | 95 %; left out, too short |
| Rifle | `M10` 2100 to 2460, `M10-pad` 1900 to 2700 | the same shutters and shop fronts | 58.25°, 58.00°, 55.75° | | left out |

- Pistol: 63.75° to 65.0°, mean 64.3°. Rifle: 52.25° to 52.5°. Mouse and gamepad agree.
- Why the wall stretches are left out: while aiming the camera still circles the character, so a
  wall close by shifts sideways as well, by an amount that changes across the picture. Both clips
  read about 5° too wide there, with a third as many points. The far stretches may carry a smaller
  error of the same sign, so the true angles are more likely at the low end.
- As zoom against the rest FOV of 80.7° (zoom = tan(rest / 2) / tan(aim / 2)): pistol 1.33 to 1.37,
  rifle 1.72 to 1.73.
- Cross-check with M02. There the far street grew 1.409 (pistol) and 1.78 (rifle), which is zoom
  times the growth from the forward move. The forward move is the same for both weapons, so the
  two zooms must stand 1.26 to 1.28 apart (far ratio 1.263, near ratio 1.277). 1.36 and 1.73 do
  (1.272), and they leave 3.6 % and 2.9 % for the forward move on the far street, 9.7 % and 10.2 %
  on the near facade.
- Taken: zoom 1.36 for the pistol (64.0° horizontal, 38.7° vertical) and 1.73 for the rifle (52.3°,
  30.9°). Uncertainty about 0.02 each.
- On the options scale (horizontal angle of a 4:3 picture) these are 50.2 and 40.4. The pistol
  fits a round 50; the rifle is closer to 40.5 than to 40. Not established, and not needed.

Where the character is on screen while aiming (by eye, about 10 px):

| Landmark | Pistol (f300) | Rifle (f1620) |
|---|---|---|
| Cap top where it meets the left screen edge, y | 207 (23 %) | 170 (19 %) |
| Rightmost point of the head (cap brim) | (247, 430) | (235, 430) |
| Top edge of the shoulder at x = 300, y | 645 | not read |
| Front of the gun | muzzle (545, 495) | front sight (575, 507) |
| Rightmost point of the body | hand, x 568 | barrel end, x 585 |

The head is cut by the left screen edge. Head, shoulder and gun arm fill the lower left; the right
65 % of the screen is clear. The character's pose changes when aiming: the head's height on screen
says the camera is 2.6 times closer, its sideways position says 3.9 times, so the head moved
relative to the camera axis and head positions do not give the forward move exactly. Derived,
rough: the camera closes from about 2.4 m to about 0.6 to 0.95 m.

## Aim transitions (M02)

Progress is measured on the logarithm of the near facade's size, 0 at the start state and 1 at the
end state. f10, f50, f90 are the frame positions where progress passes 10, 50 and 90 %,
interpolated between frames. The fit is smoothstep(u), u = (frame - t0) / T.

| Transition | Cycles (first moving frame) | 10 to 90 % | 10 to 50 % | 50 to 90 % | Fitted T | Fit error (rms) |
|---|---|---|---|---|---|---|
| Pistol aim-in | 232, 391, 557 | 5.64, 5.55, 5.60 frames | 2.8 | 2.8 | 9.0 to 9.5 frames | 0.005 to 0.006 |
| Rifle aim-in | 1193, 1547, 1737 | 5.57, 5.68, 5.65 | 2.8 to 2.9 | 2.8 | 9.25 | 0.003 to 0.005 |
| Pistol aim-out | 314 | 10.08 | 4.96 | 5.13 | 16.25 | 0.006 |
| Rifle aim-out | 1465, 1642, 1830 | 10.12, 10.08, 10.13 | 4.9 to 5.0 | 5.1 to 5.2 | 16.25 to 16.5 | 0.006 |

- Aim-in takes 0.15 s and aim-out 0.275 s, the same for pistol and rifle. Both follow a plain
  smoothstep: slow start, fastest in the middle, slow end. Example, pistol aim-in from frame 232,
  growth per frame in %: 1.24, 3.83, 4.99, 6.34, 6.74, 6.18, 5.34, 4.01, 1.49.
- On the recording the picture moves for 9 frames on the way in and 18 to 19 on the way out (the
  first and last steps of the 16.5-frame curve are under 1 %).
- The picture changes in the same frame in which the camera starts (frame diff rises at 74 to 75 and
  1016 to 1017). The character's own raise animation was not timed.
- At aim-out the screen centre jumps once by 1 to 5 px in the first frame (frames 156, 1112). Cause
  not known: the mouse button release, or the game dropping an aim offset.

Curve tables: `reference/mafia-de/measure/M02_curve_*.tsv`. Left out: pistol aim-out 474 (a
repeated frame inside, 10 to 90 % reads 11.08) and the pistol aim-out at 816 (the truck).

## What FNV has to match (first slice)

Read since 2026-11-25 as the values the camera was built from, not as a goal in itself (`SPEC.md`, "How
references are used").

Tolerances from MODLOG: 1 frame at 60 fps for timings, 3 % of the screen for positions (48 px
across, 27 px down at 1600x900). Record FNV at the same size and rate and run the same commands.

| Item | Target | Tolerance |
|---|---|---|
| Hip FOV (`fov` on a full turn) | 80.7° horizontal | the method's spread, about 3° |
| Hip, pistol drawn: head top y | 382 | 27 px |
| Hip, pistol drawn: head centre x | 659 | 48 px |
| Hip, unarmed, seen from behind: shoulder width (body scale) | 180 px | 9 px (5 %; tighter than MODLOG's box rule, proposed here because 48 px would allow a 27 % size error) |
| Aim, pistol: top of head at the left edge, y | 207 | 27 px |
| Aim, pistol: rightmost point of the head, x | 247 | 48 px |
| Aim FOV: scenery too far for the forward move to enlarge (mountains) grows by | 1.36 pistol, 1.73 rifle (changed 2026-11-24 from 1.41 and 1.78, which held Mafia's forward move on a street that was not far enough) | 3 % |
| Aim FOV from a turn while aiming (`fov`, far scenery) | 64.0° pistol, 52.3° rifle | 1.5°; information until an FNV clip like M10 exists |
| Aim: near scenery (about 20 m) grows by more than far scenery | factor 1.10 (M02's facade against the zoom; was 1.06 against the far street) | not a pass item, information |
| Aim: point under the screen centre stays | within 10 px | |
| Aim-in, 10 to 90 % | 5.6 frames | 1 frame |
| Aim-out, 10 to 90 % | 10.1 frames | 1 frame |
| Shape | smoothstep, fit error under 0.02 | |
| Camera returns to the rest position after aiming | size 1.00, centre within 7 px | |

The gun and arm positions are information only: they depend on the animation, not on the camera.

## Not measured

- How the body turns to the camera's heading when aim starts while the camera looks at the
  character's front or side (M11 shows only that it has not turned before aim).
- Camera behaviour against walls. The camera's lag and distance while the character moves were
  measured on 2026-11-25: `reference/mafia-de-movement.md`, "The camera while he moves".
- Turn speed per mouse count (Mouse Sensitivity 5.0). M01's turn speed is the user's hand.
- Timing of the character's raise and lower animation, and of the reticle appearing.
