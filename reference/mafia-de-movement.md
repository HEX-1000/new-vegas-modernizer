# Mafia: Definitive Edition, movement measurements and starting values for FNV

Measured on 2026-11-25 (heavy lane) from the clips M03, M03-pistol, M03b, M12, M13-jog, M13-sprint,
M13-sprint-A, M14 and M15 in `reference/mafia-de/` (1600x900, 60 fps), with `tools/move_clip.py`. Camera
and aim numbers are in `reference/mafia-de-measurements.md`; the FNV side is in `reference/fnv-movement.md`.

Every number is a measurement of the picture, not a value read from the game. Lines marked "by eye" were
read from strips of frames. Evidence is in `reference/mafia-de/measure/`: `<clip>_gp.csv` (camera move per
frame), `M03b_plane.csv`, `M12_head.csv`, `*_strip.png`, `M03b_plane_plot.png`, `M12_gp_plot.png`.

Replace this file when numbers change; do not append.

## How the numbers were taken

- `plane`: corner points on the ground are tracked from frame to frame. With the field of view and the
  camera's pitch, each point is a place on a flat ground under the camera, and a fit gives the camera's move
  over the ground per frame: sideways, ahead, and its turn. Walls, cars, people, the character and his shadow
  do not fit a flat ground and lose their weight. The unit is the camera's own height above the ground
  ("camera heights", h). Residuals are 0.02 to 0.4 px in the scripted clips.
- The camera follows the character, so in a steady run the camera's speed is the character's. At a start,
  a stop and a turn the camera lags (below), so those times are the camera's unless the line says otherwise.
- `pitch`: the camera's pitch is found from a stretch of forward running. A wrong pitch puts the horizon in
  the wrong row and near and far ground cannot both fit. Sideways running does not fix the pitch (a turn of
  the camera and a shifted horizon give the same picture), so a sideways leg is never used for it.
- Pitch matters for forward speed: one degree changes it by about 7 %. Sideways speed does not depend on the
  pitch or on the field of view. That is why absolute speeds come from sideways legs only.
- `tmpl`: the head's place on screen per frame, by matching a patch. Used in M12 to see how far the
  character moves against the camera.
- `runs`, `profile`: speed curves from a `plane` file, smoothed over 9 frames (0.15 s). A step in speed
  reads as a rise of 0.12 s, so times under about 0.15 s are not resolved.
- `strip`: crops of every N-th frame side by side, for reading poses by eye.
- Frame pacing. In about 30 % of the recorded frames the camera did not move, and the next frame holds a
  double step: the game ran below 60 fps while it was recorded. Positions are right to about one game frame
  (0.02 s). Speeds are taken over 0.15 s or longer; a single-frame speed means nothing.

Commands (from the project folder; frames are 0-based, frame = seconds x 60):

    uv run tools/move_clip.py pitch reference/mafia-de/M13-jog.mp4 --fov 80.7 --start 120 --end 230 --step 3 --lo 0 --hi 7 --inc 1 <masks>
    uv run tools/move_clip.py plane reference/mafia-de/M13-jog.mp4 reference/mafia-de/measure/M13-jog_gp.csv --fov 80.7 --pitch 5.5 <masks>
    uv run tools/move_clip.py runs reference/mafia-de/measure/M12_gp.csv --axis x --min-speed 0.25 --settle 75
    uv run tools/move_clip.py profile reference/mafia-de/measure/M13-jog_gp.csv --from 240 --to 348

`<masks>` for the rest camera: `--region 0,470,1600,900 --exclude 1380,690,1600,900 --exclude 440,330,800,900
--exclude 0,790,340,900` (ground only; minimap, character and weapon box left out). M03b: no region,
`--exclude 1380,690,1600,900 --exclude 440,330,800,860`. Aim parts of M15: `--exclude 0,150,640,900` in place
of the character box, `--fov 64.0` (pistol) or `52.3` (rifle).

| Clip | Pitch used, degrees below level | From |
|---|---|---|
| M12, M13-jog, M13-sprint, M13-sprint-A, M14, M15 (scripted, the view never pitched) | 5.5 | `pitch` on M13-jog's first forward leg: lowest residual between 5 and 6. At 5.5 the six legs of M13-jog (forward, back, right, left) give the same speed within 3 %; at 8 forward and sideways differ by 10 %, at 11 by 20 % |
| M03 (user) | -0.5 | `pitch` on the jog, lowest residual between -1 and 0 |
| M03-pistol (user) | 2 | `pitch` over the whole clip, flat between 0 and 3 |
| M03b (user, camera held down) | 60 at a field of view of 80.7 | `pitch` on the jog and on the sprint, sharp minimum in both (residual 0.15 px) |

## Scale: how a camera height becomes metres

- Rest camera, pitch 5.5: the horizon is at row 359. The top of the standing character's cap is at row 357
  in M13-jog and 373 in M12 (by eye, about 10 px). A point on the horizon is at the camera's height, so the
  camera is as high as the top of his cap in M13-jog and about 4 cm higher in M12.
- Assumed: the top of his cap is 1.80 m above the ground. The game gives no length; this is the same
  assumption as in the camera file. So h = 1.80 m (M13-jog, M13-sprint, M14) and 1.84 m (M12).
- M12 has no forward leg, so its pitch is taken from M13-jog (the same script setup). If its pitch were 10
  instead, the camera would be 2.04 m high and its jog 3.9 m/s in place of 3.6 to 3.8. Both are inside the
  range given below.
- Uncertainty of every speed in m/s: about 8 % (his height 4 %, the cap row and the pitch 3 %, the legs 3 %).
  Ratios between gaits and all times do not depend on the scale.
- M03b gives no scale. Its ground fit fixes only the horizon row (focal length times the tangent of the
  pitch, 1632 px). With the rest field of view of 80.7 the pitch is 60 and the jog comes to 1.86 body heights
  per second; with 70 it is 55 and 2.17. The fit is equally good for both. The sideways legs give 2.0 to 2.2.
  A narrower field of view at the pitch stop would explain it; that is an inference, no clip tests it. M03b
  is used for ratios and times only.
- 1 m is 70.0 FNV units (1 unit = 1.4288 cm).

## What the clips hold (corrections to the Log entry "the eight reference clips")

- M12 holds three jogs. The script's second run (Shift with D) and third run (Caps Lock, then D) move at the
  jog's speed: 1.98, 2.04 and 2.08 h/s. The scripted sprint and the scripted walk did not happen.
- M13-sprint and M13-sprint-A are jogs too. The legs of M13-sprint run at 2.02 to 2.28 h/s against 2.10 to
  2.24 in M13-jog. The A leg of M13-sprint-A reads 1.2 to 2.8 in half-second means (a car passes), about 1.9
  on average; a sprint would read 3.5. Shift held before W from standing does not start a sprint when the script sends it. The user's
  clips (M03, M03b, M03-pistol) do sprint. A sprint with a change of direction is therefore not recorded.
- A change of direction sent as two key commands (release, then press) sometimes leaves one game frame with
  no key. Mafia then stops the character and starts him again. Two of the six 90 degree changes show that
  (M13-jog W to D, M13-sprint-A W to A); the other four are turns without a stop. FNV's takes had the same
  fault and were repeated with a one-call key change; Mafia's were not.
- M14, timings from the picture: W with the camera at his front starts at 3.85 s (unarmed) and 23.40 s
  (revolver); with the camera at his side at 13.78 s and 33.33 s; aim from the front starts at 40.58 s, aim
  from the side at 46.15 s.

## Speeds

| Move | Measured | m/s | FNV units/s | `lab` now (u/s) |
|---|---|---|---|---|
| Jog (W), unarmed | 2.10 to 2.24 h/s in six legs of M13-jog (mean 2.17), 2.22 and 2.24 in M14, 1.98 to 2.08 in M12 | 3.8 (3.6 to 4.0) | 266 | run 348.5 |
| Walk (Caps Lock), unarmed | jog / 2.24 (M03b: 0.459 against 1.025 h/s over 5.5 s and 6.3 s); M03 reads jog / 2.55 | 1.70 (1.5 to 1.7) | 119 | walk 87.6 |
| Sprint (Shift), unarmed | jog x 1.62 (M03b: 1.663 h/s over 6 s); M03 reads jog x 1.77 | 6.2 (6.2 to 6.8) | 431 | none |
| Jog, revolver drawn, not aiming | 2.22 h/s in M14 against 2.22 and 2.24 unarmed, same camera | 3.8 | 266 | 312.3 |
| Walk, revolver drawn | jog / 2.24 (M03-pistol: 0.96 against 2.15 h/s) | 1.70 | 119 | 77.2 |
| Sprint, revolver drawn | jog x 1.8 in M03-pistol, where the estimate drifts during the run; not told apart from 1.62 | 6.2 | 431 | none |
| Moving sideways while aiming, revolver | 0.89 (right) and 1.18 (left) aim-camera heights/s, camera about 1.7 m high | 1.75 (1.5 to 2.0) | 122 | 77 to 84 |
| Moving sideways while aiming, long gun | 0.67 (left) and 0.70 (right) | 1.2 | 82 | 69 to 73 |

- Outside aim there is one speed per gait in every direction: the character turns and runs forward (below).
  FNV's backward run (305 u/s) and strafe have no counterpart.
- Drawing the revolver does not slow the jog. FNV slows the run by 10 % with a pistol and 17 % with a rifle.
  Mafia's long gun, not aiming, is not recorded.
- Not measured: moving forward and backward while aiming. The aim camera's pitch cannot be fitted (the
  residual is flat from 2 to 14 degrees), and forward speed depends on it. The readings at pitch 5.5 are
  1.4 to 1.8 aim-camera heights/s, which would be faster than sideways; they are not used.
- The ratios are taken from M03b: its pitch fit is sharp (0.15 px) and gives the same horizon for the jog and
  the sprint. M03 and M03-pistol are forward views with one pitch fitted per clip (residual 0.4 px); a camera
  that tilts by 1.3 degrees between two gaits would explain their higher sprint ratio, and the clips cannot
  show whether it does. M03 at pitch -0.5: walk 0.985, jog 2.51, sprint 4.45 of its own camera heights per
  second.

## Starts

| Start | Measured | Clip |
|---|---|---|
| Jog from standing, already facing the way: camera's speed from 10 to 90 % | 0.42 and 0.43 s (runs 2 and 3) | M12 |
| The same, 10 to 50 % | 0.20 to 0.23 s (all three runs) | M12 |
| The same with the head's shift on screen added | 10 to 90 % in 0.48 and 0.51 s; 10 to 50 % in about 0.1 s | M12 |
| After 90 % the speed creeps up by a few % over about one second | by the curve | M12, `M12_gp_plot.png` |
| Jog from standing with a turn of 180 degrees (camera at his front) | body turned after 0.4 s (by eye, `M14_front_start_unarmed_strip.png`); camera at 50 % after 0.35 s and at 90 % after 0.93 s from the first movement | M14 |
| Jog from standing with a turn of 90 degrees (camera at his side) | camera at 50 % after 0.32 s, at 90 % after 0.95 s | M14 |
| The same two with the revolver drawn | 50 % after 0.32 and 0.22 s; 90 % after 0.70 and 0.42 s (noisier; not slower than unarmed) | M14 |
| Sprint from standing (user's keys) | jog speed after 1.0 to 1.2 s, 90 % of sprint after 2.2 to 2.8 s; the speed rises in a straight line | M03b, M03-pistol |
| Walk to jog without stopping (Caps Lock while W is held) | 10 to 90 % of the step in about 0.3 s | M03b |
| Jog to sprint without stopping (Shift while W is held) | 90 % of the step after 1.2 to 1.3 s (two changes, read from half-second means) | M03 |

By eye (`M12_start2_strip.png`): he leans forward from 0.1 s, is deep in the lean with the first push at 0.2
to 0.4 s and in full stride at about 0.5 s. His head is 80 px lower in the lean than standing (about 0.2 m).
The first run of M12 took 0.79 s to 90 %: he turned to face the way first.

## Stops

| Stop | Measured | Clip |
|---|---|---|
| From a jog: camera's speed from 90 to 10 % | 0.41, 0.41 and 0.46 s | M12 |
| The same with the head's shift added | 0.55 to 0.58 s | M12 |
| Travelled after the speed passes 90 % | camera 0.46 to 0.60 h (0.85 to 1.1 m); with the head 0.55 to 0.58 h (1.0 to 1.1 m) | M12 |
| From a sprint (user's key): 90 to 10 % | 0.45 s, travelled 0.24 sprint-seconds (about 1.5 m) | M03b |

By eye (`M12_stop2_strip.png`): two or three shortening steps over about 0.4 s, upright at 0.5 s. Then the
head drifts back by about 60 px (0.15 m) over one second while he settles. No slide: the feet step.

## Changes of direction at jog speed

Times count from the moment the old speed begins to fall. Camera's velocity, `profile`.

| Change | Measured | Clips |
|---|---|---|
| Reverse (W to S) | speed down to a quarter within 0.2 s, held there, through zero at 0.45 s (M13-sprint: at zero from 0.2 to 0.4 s); half the jog's speed the other way at 0.6 to 0.7 s, 90 % at 0.9 to 1.1 s. No arc: he turns on the spot. By eye (`M13-jog_WtoS_strip.png`): a low plant and pivot from 0.15 s, facing the new way at 0.55 s | M13-jog, M13-sprint |
| 90 degrees, both keys changed within one game frame | a curve without a stop. Direction of travel turned by 45 degrees after 0.15 to 0.25 s, by 75 after 0.45 to 0.5 s, by 85 after about 0.9 s. Speed stays above about 75 % of the jog's. By eye (`M13-jog_WtoA_strip.png`): he keeps running and is in profile at 0.5 s | M13-jog W to A; M13-sprint W to D and W to A |
| 90 degrees with a frame of no key | speed to zero within 0.15 to 0.2 s, he stands upright (by eye, `M13-jog_WtoD_strip.png`), then a standing start the new way: 90 % about 0.9 to 1.0 s after the change | M13-jog W to D; M13-sprint-A |

The stop in the last row is three times as quick as a stop by releasing the key (0.15 against 0.45 s).

## Body and camera

- Standing: the camera turns around him and the body keeps its direction, unarmed and with the revolver
  drawn (`M01`, `M11`, camera file).
- Moving, not aiming: the whole body faces the direction of travel in all directions, unarmed and with the
  revolver drawn. With S he runs toward the camera; with A and D he runs in profile (by eye, `M13-jog_sheet.png`,
  `M14_sheet.png`, the three strips of M13-jog). There is no backward run and no strafe.
- Aim: the body is at the camera's heading within 0.1 s. From the front it is his front in one frame of the
  strip and his back in the next, 0.07 s later; the camera's own move takes 0.15 s and the arm is up at about
  0.15 s (by eye, `M14_aim_front_strip.png`). The strip from the side (`M14_aim_side_strip.png`) was made and
  not read.
- While aiming he keeps his back to the camera in all four legs (by eye, `M15_sheet.png`): he strafes.

## The camera while he moves

- Lag at a start. The head moves ahead of its standing place on screen by 130 to 150 px within 0.25 to
  0.5 s (0.35 to 0.4 m at 2.5 m), then comes back to 105 px ahead in a steady jog (`M12_head.csv`: rest at
  x 607, peak 738 to 763, steady 712). Part of the steady 105 px is his lean.
- Distance. While he jogs the camera is 0.06 to 0.08 h (0.11 to 0.15 m) further from him, and it moves
  0.14 h (0.25 m) toward him in the second after a stop (M12, the camera's move ahead, summed).
- The camera does not swing behind him in 3 s of sideways running: in M13-jog its yaw rate is 0.1 degrees/s
  in the D leg and 2.2 in the A leg. M12 cannot show it: a sideways leg does not separate a turn of the
  camera from its pitch (at pitch 5.5 the fit reads 4 to 7 degrees/s, at pitch 11 it reads 1 to 2).
- No change of the field of view between jog and sprint: the pitch fit of M03b gives the same horizon row
  for both stretches.

## Correction to the camera file

`reference/mafia-de-measurements.md` gives the lower pitch stop as 39 degrees below level, from summed
rotations. M03b, recorded with the camera held at that stop, puts the horizon 1632 px above the screen centre:
60 degrees at a field of view of 80.7, 55 at 70. The sum ran short because the camera circles the character
and the ground is close. The lower stop is 55 to 60 degrees. The upper stop (58 degrees, scenery far away)
is not affected by this.

## Starting values for FNV (feature 3)

These are where FNV's values start, not a goal in themselves (`SPEC.md`, "How references are used", the user,
2026-11-25). A value changes when New Vegas plays better with another one. Decided by the user the same day:
the three speeds are taken as measured, and sprint lasts only while Shift is held.

Measured in FNV with `python tools/move_report.py <configuration>` on the frame log, which holds the game's
own values. The tolerances check that the code does what was set. Tolerances are Claude's proposal: 5 % for speeds, 0.07 s for times, 15 % for distances. Mafia's
own m/s carry 8 %, so a later change of the scale moves all speeds together.

| Item | Target | Tolerance |
|---|---|---|
| Walk | 119 u/s (1.70 m/s) | 5 % |
| Run (Mafia's jog) | 266 u/s (3.8 m/s) | 5 % |
| Sprint | 431 u/s (6.2 m/s); 1.62 times the run (Mafia's ratio is known to 10 %: 1.62 to 1.8) | 5 % |
| Ratio run to walk | 2.24 (Mafia's is known to 10 %: 2.24 to 2.55) | 5 % |
| Weapon drawn, not aiming | the same three speeds (pistol measured; rifle not) | 5 % |
| Moving while aiming, pistol | 122 u/s | 20 % |
| Moving while aiming, rifle | 82 u/s | 20 % |
| Outside aim, any direction | the forward speed of the gait; the body faces the direction of travel (by the picture; by the frame log too if the design turns the player's own heading) | 10 degrees |
| Run from standing, rise 10 to 90 % | 0.45 s | 0.07 s |
| Run from standing with a turn of 90 or 180 degrees: 90 % after | 0.9 s; body turned after 0.4 s | 0.15 s |
| Sprint from standing | run speed after 1.1 s, 90 % of sprint after 2.5 s | 0.3 s |
| Walk to run | 0.3 s | 0.07 s |
| Run to sprint | 1.3 s | 0.3 s |
| Stop from a run, fall 90 to 10 % | 0.45 s | 0.07 s |
| Stop from a run, distance after 90 % | 70 units (1.0 m) | 15 % |
| Stop from a sprint | 0.45 s, 105 units (1.5 m) | 0.07 s, 20 % |
| Reverse at a run | through zero at 0.45 s; 90 % the other way at 1.0 s | 0.1 s, 0.15 s |
| 90 degree change at a run, one-call key change | no frame under 75 % of the run's speed; direction of travel turned 45 degrees after 0.2 s and 75 after 0.45 s | 0.07 s |
| Standing, holstered or drawn: view turned 180 degrees | body heading unchanged | 5 degrees |
| Aim from any view angle | body at the camera's heading within 0.1 s | |
| While aiming | body heading is the camera's; movement as now (strafe) | |
| First person | the same speeds and times (`SPEC.md`) | |

Information, not pass items: the lean and the steps at a start and a stop; the camera's lag (head 0.35 to
0.4 m ahead at a start) and its extra distance while running (0.11 to 0.15 m).

## Not measured

- Whether the rest camera tilts between jog and sprint. It decides between the sprint ratios of M03b (1.62)
  and of M03 (1.77).
- M05 and M05-pistol (crouch). The camera's height while crouched is not known, so a speed needs its own
  scale.
- M16 (people in the street) was not looked at.
- A sprint with a change of direction, a sprint seen from the side, and a walk seen from the side: the
  scripted takes did not sprint or walk.
- Forward and backward speed while aiming; how fast the speed changes when aim starts during a jog.
- The long gun drawn and not aimed.
- The delay between a key and the first movement: the scripts' times are not tied to the clips.
- Mafia's own values: `sds_retail\tables\tables.sds` was not opened.
