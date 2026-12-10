# FNV movement measurements (feature 3, the survey)

Written 2026-11-24 by the light lane (`MODLOG.md`, "Feature 3: movement weight", step 1 item 4). One section per
configuration; step 2 adds a section for each candidate mod. The heavy lane reads this file to set the movement
targets against the Mafia clips.

## How the numbers were taken

- Every number in the tables is the game's own value from NVCombat's frame log (`NVCombat_frames.csv`: the
  player's position and heading in every camera frame), not a reading of a picture. Speeds are horizontal, in
  game units per second and in m/s (1 unit = 1.4288 cm). Rise is the time from 10 to 90 % of the steady speed,
  fall from 90 to 10 %; one frame at 60 fps is 0.0167 s, so a change within one frame reads as 0.011 to 0.019 s.
- Takes: `python tools/fnv_drive.py move <take> <configuration>` (PYTHONPATH with `D:\Projects\universal-modder`).
  Each take loads Save 4 fresh, plays a fixed key script and writes into
  `reference/fnv/probe/move/<configuration>/`: the take's rows of the frame log, `NVCombat.log`, the times of
  the script's steps (`<take>-actions.txt`), and for F03a, F03b, F03c, F13, F13d, F13dp and F16 a 60 fps clip with a contact
  sheet (one frame per 0.5 s). Tables: `python tools/move_report.py <configuration>`. The plan's tool gives the
  same single-move rows: `python tools/move_measure.py runs <take>-frames.csv`.
- Save 4 (`Save 4.fos`, profile `lab`): Goodsprings main street at x -71850, y 2230, z 8373.9, heading 90
  degrees (east), third person with the camera fully out, weapons holstered, noon, "always run" on (W runs,
  Shift with W walks). The street east of it was run once for 3840 units: `pos_z` 8359.9 to 8377.8 (17.9 units),
  no speed drop. A rock closes the street at x -67200. North of the street, between x -71000 and -70750, the
  ground is clear for 1160 units; a 3 s run from the start ends there (x -70820), and the sideways legs of F13,
  F14 and F15 use it.
- The takes and what the plan's list became. A move list that would leave the street is split into parts, each
  from its own load. Between two moves the character stands 2 s.
  - F03a, F03b, F03c: walk 5 s, run 5 s; holstered, pistol drawn, rifle drawn. F03s1, F03s2, F03s3: sprint 5 s;
    run 2 s into sprint 3 s; sprint 3 s into run 2 s. Only where the configuration has a sprint
    (`--sprint-key`).
  - F03-1st: F03a in first person.
  - F13: W 3 s then S 3 s; W 3 s then A 3 s (north, into the clear ground); the view turned 90 degrees right
    while standing; W 3 s (south, back to the street) then D 3 s (west, along it). The plan's order was S, D, A.
  - F13d (added 2026-11-24, `MODLOG.md`, "Decisions before step 2", item 1): four diagonal legs of 2 s, each
    after a view turn by mouse counts while standing (rest camera counts, 90 degrees per second), so that in
    `vanilla` each leg runs east along the street: heading 135 then W+A, 45 then W+D, 225 then S+A, 315 then
    S+D. 1 s standing after each turn, 2 s after each leg. Each leg is its own row (direction of travel, body
    heading).
  - F13dp: the four legs of F13d with the pistol drawn; then the view turned back to heading 90 (the decision
    names no heading for this part; east keeps the legs on the street), aim held, W+A, W+D, S+A, S+D 2 s each
    without a pause.
  - F14: a run of 3 s for room, then standing: view turned 180 degrees over 3 s, 1 s, W 3 s; the same with the
    pistol drawn; then view turned 180 degrees and aim held 2 s.
  - F15a (pistol), F15b (rifle): a run of 3 s to the clear ground; aim held with A 2 s, D 2 s, W 2 s, S 2 s; then
    W 5 s with aim held from 2 s to 4 s.
  - F05: sneak key, W 3 s, sneak key; holstered, then pistol drawn.
  - F16: no input, a person walking in view; recorded 75 s and cut to the 30 s with the walk.
- Limits of the method. The frame log holds no keys. The script's times are tied to the log by the take's first
  movement, so the delay between a key and the first movement is not measured. Since 2026-11-24 a key change
  (old keys released, new keys pressed) is one SendInput call; before, it was two driver commands a few ms
  apart, and that gap gave two frames at speed 0 in W to A and D to W (`vanilla`, below). The walk is Shift with
  W; a configuration whose sprint is on Shift uses `--walk caps` ("always run" switched off for the walk). That
  was checked on `vanilla` (`vanilla-caps/F03a`, 2026-11-24): walk 87.0 u/s against 87.6 with Shift, run 348.2
  against 348.5; within the limits of 2 u/s and 2 %.
- The feet are judged by eye from the clips: `python tools/feet_strip.py <clip> <out.png> <label>:<clip time>`
  makes close-up strips, one frame per 0.05 s.

## Configuration `vanilla`: `lab` as it is

`lab` on 2026-11-24: the baseline, the handheld Pip-Boy set, Enhanced Camera, NVCombat 4 at stage 2 (rest camera
and aim camera), the 60 fps limit, `bLog = 1`. No movement mod; 3rd Person Animation Fixpack is the only mod with
movement animations. No sprint exists, so F03s1 to F03s3 were not taken. Three game processes: the first ended
with a power cut after all takes but F16 (its takes were complete on disk), the second took F16, the third took
F05 again (below). A fourth process (2026-11-24, 20:07 to 20:18, step 2) took F13, F15a and F15b again with the
one-call key change, the Caps Lock check and the new F13d and F13dp. The earlier F13, F15a and F15b are in
`vanilla/unused/two-commands/`; the tables below are the new takes.

Summary, steady speeds (third person unless stated):

| move | u/s | m/s |
|---|---|---|
| walk, holstered | 87.6 | 1.25 |
| run, holstered | 348.5 | 4.98 |
| walk, pistol drawn | 77.2 | 1.10 |
| run, pistol drawn | 312.3 | 4.46 |
| walk, rifle drawn | 71.6 | 1.02 |
| run, rifle drawn | 289.3 | 4.13 |
| walk, first person, holstered | 86.1 | 1.23 |
| run, first person, holstered | 341.6 | 4.88 |
| run backward (S), holstered | 305.0 | 4.36 |
| run sideways (A, D), holstered | 341.3, 342.8 | 4.88, 4.90 |
| run diagonal forward (W+A, W+D), holstered | 349.2, 340.7 | 4.99, 4.87 |
| run diagonal backward (S+A, S+D), holstered | 302.7, 300.8 | 4.32, 4.30 |
| run diagonal, pistol drawn (forward, backward) | 311.6 to 317.8, 308.3 to 308.8 | 4.45 to 4.54, 4.40 to 4.41 |
| diagonal while aiming, pistol | 76.9 to 85.5 | 1.10 to 1.22 |
| any direction while aiming, pistol | 76.7 to 83.7 | 1.10 to 1.20 |
| any direction while aiming, rifle | 69.1 to 73.0 | 0.99 to 1.04 |
| sneak (W), holstered | 196.0 | 2.80 |
| sneak (W), pistol drawn | 178.1 | 2.54 |

What the takes show:

- Every start and every stop takes one frame, sometimes two (rise 0.013 to 0.014 s, fall 0.011 to 0.038 s; at
  most 10 units travelled after the fall begins). There is no acceleration and no deceleration in `lab`.
- A change of direction takes one or two frames (0.016 to 0.033 s) and no change has a frame under 20 u/s.
  With two key commands, W to A (F13) and D to W (both F15 takes) held two frames at speed 0; with one
  SendInput call they hold none (lowest speed 336.2, 74.0 and 65.0 u/s). Those two frames came from the driver,
  not the game.
- Diagonals (F13d, F13dp): two keys move the body at 45 degrees to its heading forward (travel minus heading
  43.5 to 44.9 degrees) and at 130 to 135 degrees backward (holstered S+A and S+D 129.9, pistol 135.1); the
  heading does not turn during a leg (0.0 degrees). Forward diagonals run at the forward speed, backward
  diagonals at the backward speed. Start and stop take one frame, as in the straight moves. Aiming, the
  diagonals are a walk of 77 to 86 u/s at 45 and 136 to 139 degrees to the heading.
- The body's heading is the camera's heading in every row: in the view turns of F13 and F14 the camera and the
  heading turn by the same angle (90.0 and 180.1 degrees) and are never apart (0.0 degrees), holstered and with
  the pistol drawn. There is no free look. Moving backward or sideways the body keeps facing the camera's way
  (travel minus heading 180 and 90 degrees).
- Aiming forces a walk: 77 to 84 u/s with the pistol, 69 to 73 with the rifle, in every direction. Aiming while
  running drops the speed from 315 to 77 u/s within 0.05 s and releasing brings it back within 0.09 s (rifle:
  0.08 s both ways).
- The speed swings within a step, as the frame log of 2026-11-23 showed (84 to 92 u/s in a walk): the engine
  takes the distance from the animation.
- The vanity camera did not run in any take (`vanity` 0 in every row). NVCombat owned the camera in every
  third-person row; in first person (F03-1st) it does not own it, as built (`not_owned` 0x3). The plugin log has
  no line during any take and ends with "0 faults".

### F03a: third person, holstered: walk 5 s, run 5 s

2026-11-24 18:11:28; frames 67132 to 68419; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| walk | Shift+W | 3rd | 0 | 0 | 87.6 | 1.25 | 90.1 | 90.0 | 0.014 | 0.019 | 1.3 | 0.1, 7.5 | 0.0 |
| run | W | 3rd | 0 | 0 | 348.5 | 4.98 | 90.0 | 90.0 | 0.014 | 0.013 | 0.0 | 0.0, 3.5 | 0.0 |

### F03b: third person, pistol drawn: walk 5 s, run 5 s

2026-11-24 18:12:59; frames 72234 to 73518; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| walk | Shift+W | 3rd | 1 | 0 | 77.2 | 1.10 | 90.1 | 90.0 | 0.014 | 0.014 | 0.0 | 0.1, 7.9 | 0.0 |
| run | W | 3rd | 1 | 0 | 312.3 | 4.46 | 90.0 | 90.0 | 0.013 | 0.018 | 4.7 | 0.0, 3.6 | 0.0 |

### F03c: third person, rifle drawn: walk 5 s, run 5 s

2026-11-24 18:14:15; frames 76399 to 77686; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| walk | Shift+W | 3rd | 1 | 0 | 71.6 | 1.02 | 90.1 | 90.0 | 0.014 | 0.011 | 0.0 | 0.1, 7.4 | 0.0 |
| run | W | 3rd | 1 | 0 | 289.3 | 4.13 | 90.0 | 90.0 | 0.014 | 0.013 | 0.0 | 0.0, 2.8 | 0.0 |

### F03-1st: first person, holstered: walk 5 s, run 5 s

2026-11-24 18:15:19; frames 80291 to 81330; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 1040 (`not_owned` 0x3).
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| walk | Shift+W | 1st | 0 | 0 | 86.1 | 1.23 | 90.1 | 90.0 | 0.013 | 0.013 | 0.0 | 0.1, 8.3 | 0.0 |
| run | W | 1st | 0 | 0 | 341.6 | 4.88 | 90.0 | 90.0 | 0.013 | 0.013 | 0.0 | 0.0, 1.8 | 0.0 |

### F13: third person, holstered: direction changes without a pause

2026-11-24 20:08:43; frames 233 to 2283; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

W then S:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W 3 s | 3rd | 0 | 0 | 352.7 | 5.04 | 90.0 | 90.0 | 0.0 |
| S 3 s | 3rd | 0 | 0 | 306.2 | 4.37 | 270.0 | 90.0 | 180.0 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W | - | rise 0.014 | - | - |
| W to S | 0.016 | 0.016 | 221.1 | 0 |
| stop from S | - | fall 0.014, 0.0 units travelled | - | - |

W then A:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W 3 s | 3rd | 0 | 0 | 353.5 | 5.05 | 90.0 | 90.0 | 0.0 |
| A 3 s | 3rd | 0 | 0 | 343.1 | 4.90 | 0.1 | 90.0 | -89.9 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W | - | rise 0.014 | - | - |
| W to A | 0.023 | 0.023 | 336.2 | 0 |
| stop from A | - | fall 0.013, 0.0 units travelled | - | - |

W then D:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W 3 s | 3rd | 0 | 0 | 349.6 | 5.00 | 180.1 | 180.0 | 0.1 |
| D 3 s | 3rd | 0 | 0 | 343.0 | 4.90 | 269.9 | 180.0 | 89.9 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W | - | rise 0.014 | - | - |
| W to D | 0.023 | 0.023 | 296.3 | 0 |
| stop from D | - | fall 0.014, 0.0 units travelled | - | - |

| view turn | camera turned, deg | body heading turned, deg | largest camera - heading, deg | at the end, deg |
|---|---|---|---|---|
| view 90 degrees right | 90.0 | 90.0 | 0.0 | 0.0 |

### F13d: third person, holstered: four diagonal legs, each after a view turn

2026-11-24 20:13:48; frames 17425 to 19413; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| heading 135 | W+A | 3rd | 0 | 0 | 349.2 | 4.99 | 89.8 | 135.0 | 0.014 | 0.013 | 0.0 | 43.7, 52.0 | 0.0 |
| heading 45 | W+D | 3rd | 0 | 0 | 340.7 | 4.87 | 90.5 | 45.0 | 0.013 | 0.013 | 0.0 | 44.9, 52.1 | 0.0 |
| heading 225 | S+A | 3rd | 0 | 0 | 302.7 | 4.32 | 96.0 | 225.0 | 0.013 | 0.013 | 0.0 | 129.9, 141.5 | 0.0 |
| heading 315 | S+D | 3rd | 0 | 0 | 300.8 | 4.30 | 83.7 | 314.9 | 0.013 | 0.013 | 0.0 | 129.9, 141.5 | 0.0 |

| view turn | camera turned, deg | body heading turned, deg | largest camera - heading, deg | at the end, deg |
|---|---|---|---|---|
| view to heading 135 | 45.0 | 45.0 | 0.0 | 0.0 |
| view to heading 45 | -90.0 | -90.0 | 0.0 | 0.0 |
| view to heading 225 | 180.0 | 180.0 | 0.0 | 0.0 |
| view to heading 315 | 90.0 | 90.0 | 0.0 | 0.0 |

### F13dp: third person, pistol drawn: the four diagonal legs, then the four diagonals while aiming

2026-11-24 20:15:50; frames 23267 to 26048; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pistol: heading 135 | W+A | 3rd | 1 | 0 | 317.8 | 4.54 | 89.9 | 135.0 | 0.014 | 0.013 | 0.0 | 43.5, 52.4 | 0.0 |
| pistol: heading 45 | W+D | 3rd | 1 | 0 | 311.6 | 4.45 | 90.5 | 45.0 | 0.013 | 0.013 | 0.0 | 44.4, 52.4 | 0.0 |
| pistol: heading 225 | S+A | 3rd | 1 | 0 | 308.8 | 4.41 | 90.4 | 225.0 | 0.013 | 0.014 | 0.0 | 135.1, 143.4 | 0.0 |
| pistol: heading 315 | S+D | 3rd | 1 | 0 | 308.3 | 4.40 | 89.5 | 314.9 | 0.013 | 0.014 | 0.0 | 135.1, 143.5 | 0.0 |

aiming: W+A, W+D, S+A, S+D:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W+A 2 s | 3rd | 1 | 1 | 76.9 | 1.10 | 44.5 | 89.9 | -45.4 |
| W+D 2 s | 3rd | 1 | 1 | 78.5 | 1.12 | 134.5 | 89.9 | 44.6 |
| S+A 2 s | 3rd | 1 | 1 | 80.3 | 1.15 | 313.7 | 89.9 | -136.2 |
| S+D 2 s | 3rd | 1 | 1 | 85.5 | 1.22 | 228.5 | 89.9 | 138.6 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W+A | - | rise 0.013 | - | - |
| W+A to W+D | -0.001 | -0.001 | 71.6 | 0 |
| W+D to S+A | 0.032 | 0.032 | 61.8 | 0 |
| S+A to S+D | 0.015 | 0.015 | 54.4 | 0 |
| stop from S+D | - | fall 0.018, 1.3 units travelled | - | - |

| view turn | camera turned, deg | body heading turned, deg | largest camera - heading, deg | at the end, deg |
|---|---|---|---|---|
| pistol: view to heading 135 | 45.0 | 45.0 | 0.0 | 0.0 |
| pistol: view to heading 45 | -90.0 | -90.0 | 0.0 | 0.0 |
| pistol: view to heading 225 | 180.0 | 180.0 | 0.0 | 0.0 |
| pistol: view to heading 315 | 90.0 | 90.0 | 0.0 | 0.0 |
| pistol: view back to heading 90 | 135.0 | 135.0 | 0.0 | 0.0 |

### F14: third person: view turned 180 degrees while standing, then W

2026-11-24 18:18:11; frames 88923 to 91038; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| positioning run | W | 3rd | 0 | 0 | 352.3 | 5.03 | 90.0 | 90.0 | 0.014 | 0.013 | 0.0 | 0.1, 3.9 | 0.0 |
| holstered: W after the turn | W | 3rd | 0 | 0 | 351.5 | 5.02 | 270.0 | 270.1 | 0.014 | 0.038 | 10.1 | 0.1, 13.4 | 0.0 |
| pistol: W after the turn | W | 3rd | 1 | 0 | 317.2 | 4.53 | 90.2 | 90.1 | 0.014 | 0.013 | 0.0 | 0.1, 8.4 | 0.0 |

| view turn | camera turned, deg | body heading turned, deg | largest camera - heading, deg | at the end, deg |
|---|---|---|---|---|
| holstered: view 180 degrees | 180.1 | 180.1 | 0.0 | 0.0 |
| pistol: view 180 degrees | 180.1 | 180.1 | 0.0 | 0.0 |
| pistol: view 180 degrees, then aim | 180.1 | 180.1 | 0.0 | 0.0 |

### F15a: third person, pistol: moving while aiming, aiming while running

2026-11-24 20:10:35; frames 7022 to 8587; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| positioning run | W | 3rd | 1 | 0 | 318.4 | 4.55 | 90.0 | 90.0 | 0.014 | 0.013 | 0.0 | 0.1, 7.1 | 0.0 |

aiming: A, D, W, S:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| A 2 s | 3rd | 1 | 1 | 79.8 | 1.14 | 0.0 | 90.0 | -90.0 |
| D 2 s | 3rd | 1 | 1 | 84.1 | 1.20 | 180.0 | 90.0 | 90.0 |
| W 2 s | 3rd | 1 | 1 | 76.7 | 1.10 | 90.0 | 90.0 | 0.0 |
| S 2 s | 3rd | 1 | 1 | 80.2 | 1.15 | 270.0 | 90.0 | 180.0 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into A | - | rise 0.014 | - | - |
| A to D | 0.016 | 0.016 | 73.6 | 0 |
| D to W | 0.033 | 0.033 | 74.0 | 0 |
| W to S | 0.033 | 0.033 | 63.2 | 0 |
| stop from S | - | fall 0.014, 0.0 units travelled | - | - |

run, aim while running:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W 2 s | 3rd | 1 | 0 | 315.1 | 4.50 | 90.0 | 90.0 | -0.0 |
| W+aim 2 s | 3rd | 1 | 1 | 77.0 | 1.10 | 90.1 | 90.0 | 0.1 |
| W 1 s | 3rd | 1 | 0 | 318.6 | 4.55 | 90.1 | 90.0 | 0.1 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W | - | rise 0.013 | - | - |
| W to W+aim | - | 0.073 | 75.3 | 0 |
| W+aim to W | - | 0.089 | 74.5 | 0 |
| stop from W | - | fall 0.013, 0.0 units travelled | - | - |

### F15b: third person, rifle: moving while aiming, aiming while running

2026-11-24 20:11:32; frames 10042 to 11634; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| positioning run | W | 3rd | 1 | 0 | 284.8 | 4.07 | 90.0 | 90.0 | 0.014 | 0.013 | 0.0 | 0.1, 4.1 | 0.0 |

aiming: A, D, W, S:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| A 2 s | 3rd | 1 | 1 | 71.7 | 1.02 | 0.0 | 90.0 | -90.0 |
| D 2 s | 3rd | 1 | 1 | 73.1 | 1.05 | 180.0 | 90.0 | 90.0 |
| W 2 s | 3rd | 1 | 1 | 70.4 | 1.01 | 90.0 | 90.0 | 0.0 |
| S 2 s | 3rd | 1 | 1 | 68.7 | 0.98 | 270.0 | 90.0 | 180.0 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into A | - | rise 0.013 | - | - |
| A to D | 0.023 | 0.023 | 67.3 | 0 |
| D to W | 0.023 | 0.023 | 65.0 | 0 |
| W to S | 0.023 | 0.023 | 54.8 | 0 |
| stop from S | - | fall 0.012, 0.0 units travelled | - | - |

run, aim while running:

| leg | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | travel - heading, deg |
|---|---|---|---|---|---|---|---|---|
| W 2 s | 3rd | 1 | 0 | 284.7 | 4.07 | 90.0 | 90.0 | 0.0 |
| W+aim 2 s | 3rd | 1 | 1 | 71.1 | 1.02 | 90.0 | 90.0 | -0.0 |
| W 1 s | 3rd | 1 | 0 | 287.8 | 4.11 | 90.1 | 90.0 | 0.1 |

| change | new direction after, s | 90 % of the change in speed after, s | lowest speed u/s | frames under 20 u/s |
|---|---|---|---|---|
| start into W | - | rise 0.013 | - | - |
| W to W+aim | - | 0.086 | 65.0 | 0 |
| W+aim to W | - | 0.086 | 65.4 | 0 |
| stop from W | - | fall 0.015, 0.0 units travelled | - | - |

### F05: third person: sneak, holstered and with the pistol drawn

2026-11-24 19:38:18; frames 408 to 1698; median frame time 16.66 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

| move | keys | view | weapon out | aim | steady u/s | m/s | direction of travel, deg | body heading, deg | rise s | fall s | stop units | travel - heading, deg (median, max) | heading turn, deg |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| holstered: sneak W | W | 3rd | 0 | 0 | 196.0 | 2.80 | 90.1 | 90.0 | 0.014 | 0.014 | 0.0 | 0.1, 4.6 | 0.0 |
| pistol: sneak W | W | 3rd | 1 | 0 | 178.1 | 2.54 | 90.0 | 90.0 | 0.013 | 0.014 | 0.0 | 0.0, 0.4 | 0.0 |

### F16: people in Goodsprings, no input

2026-11-24 19:27:38; frames 2845 to 7777; median frame time 16.67 ms (60.0 fps). Frames with `vanity` 1: 0. Frames with `owned` 0: 0.
Plugin log during the take: no line.
Gaps in the frame log (the game stood still; a move across one is not measured): none.

No movement by the player in this take.

### By eye, `vanilla`

From `F03a_feet.png` and `F13_feet.png` (close-ups, one frame per 0.05 s) and the contact sheets. These are
readings of a picture.

- Walk start: the body moves at full speed from the first frame; the legs leave the standing pose over about
  0.3 s. The feet slide for that time.
- Run start: the standing pose holds for about 0.1 s after the body has started, the full stride is there after
  about 0.3 s. At 348 u/s the body covers about 35 units before the legs move.
- Walk stop and run stop: the body stands still at once; the legs come back to the standing pose over about
  0.2 s, in place. No stopping step.
- W to S: the body keeps facing forward and the legs change to the backward run within about 0.15 s. W to A and
  W to D: the legs change to the sideways run within about 0.15 to 0.25 s; the upper body turns partly into the
  direction of travel, the heading in the log does not.
- Stop from the sideways run: back to the standing pose facing forward in about 0.2 s.
- F03b and F03c (pistol, rifle) were recorded and have contact sheets; no close-up was made of them.
- Diagonals (`F13d_feet.png`: W+A start, middle, stop and S+A start, middle, stop; `F13dp_feet.png`: W+A and
  S+A start and middle, pistol drawn; clip times). In every leg the back of the character faces the camera:
  the feet and the upper body point along the heading, not along the direction of travel, and the legs run the
  forward cycle (W+A) or the backward cycle (S+A) while the body moves 45 degrees to the side. The picture
  shows no lean and no turn of the hips toward the direction of travel. Start: the standing pose holds for some
  frames, then the stride begins about 0.25 s after the key (the clip time of the key is only known to about
  0.1 s, from the script starting about 0.7 s after the recording). Stop: upright with the legs together within
  about 0.25 s, in place. With the pistol drawn the same.
- While aiming (F13dp, last part) the aim camera sits close behind the shoulder and the legs are not in the
  picture, so the feet of the aiming diagonals cannot be judged from this clip.

F16 (`F16.mp4`, 30 s cut from 27 to 57 s of `F16_long.mp4`; close-ups `F16_stop_strip.png`,
`F16_start_strip.png`, times of the long clip). The player stands at x -70850, y 3850 looking west; a settler
(reference 00104F0A) walks between two places north of the white house and stands 15 to 30 s at each.

- Stop (32.3 to 32.5 s): he is in full stride at 32.3 s and upright with the legs together at 32.4 s, a snap of
  about 0.1 s with no stopping step. In the same 0.2 s he turns about 90 degrees on the spot without moving the
  feet.
- Start and turn (47.8 to 48.3 s): the body turns about 90 degrees over about 0.3 s while the first step
  begins; no turn-in-place step. After that he walks at a steady pace and changes direction in a curve.
- At noon most people in Goodsprings stand or work in place. Two takes that showed nobody walking are in
  `vanilla/unused/` (the street in front of the store; the garden of the white house). Found with the console:
  seven people are in the loaded cells and one was walking.

### After closing, `vanilla`

Second and third process (the first ended with the power cut and cannot be checked): `CrashLogger.log` holds
its header only, `nvse.log` has "NVCombat; version 4 ... loaded correctly" and no error line,
`falloutnv_error.log` is empty, NVCombat ends with "16218 camera frames, 0 faults" and "2512 camera frames, 0
faults". Copies of the last process: `vanilla/close-NVCombat.log`, `vanilla/close-CrashLogger.log`.

Fourth process (2026-11-24, step 2, closed with `qqq`; NVCombat "exit message 7"): `CrashLogger.log` header
only, `nvse.log` "NVCombat; version 4 ... loaded correctly", NVCombat "32770 camera frames, 0 faults". This time
`falloutnv_error.log` is not empty: 4151 bytes of the engine's load warnings (unnamed BSA files, missing
`RagdollConstraint\Default.rdt`, textures and parent nodes not found, "zero ref count" lines, a controller count
mismatch between `1hpleft.kf` and `1hpright.kf`), no crash line. Why it was empty in the processes before is
not known. Copies: `vanilla/close4-NVCombat.log`, `vanilla/close4-falloutnv_error.log`.

One take was repeated: the first F05 has a gap of 0.71 s in the frame log at the end of the sneak run with the
pistol (the game stood still for that time, cause not known), which read as a fall of 0.56 s. It is in
`vanilla/unused/F05-stall/`. `move_report.py` now lists such gaps for every take; no other take has one.

## Configuration `wea`: `vanilla` plus Wombat's Enhanced Animations - 3rd Person Movement 1.03a

2026-11-24, step 2, configuration 1 (light lane). `lab` as in `vanilla` with one mod switched on:
"Enhanced Animations - 3rd Person Movement" (Nexus 95967, main file 1.03a). The mod has no settings file: 225
`.kf` animations, `meshes/AnimGroupOverride/3rdPersonEnhancedAnimations.json` (kNVSE override list) and the NVSE
script `gr_EnhancedAnimations.txt`. Nothing was changed or tuned. One game process (20:32 to 20:57): F03a, F03b,
F03c, F03-1st, F13, F13d, F13dp, F14, F15a, F15b, F05 and F16 (`--f16-pos -70850 3850 8375 270 --f16-seconds 75`,
taken, not measured here), all with the one-call key change. The mod has no sprint, so no F03s takes. Walk with
Shift (no `--walk caps`). Tables: `python tools/move_report.py wea`. No take has a gap in the frame log, no
frame with `vanity` 1, no frame with `owned` 0 in third person (F03-1st as in `vanilla`: `not_owned` 0x3).

Summary against `vanilla`, steady speeds (u/s):

| move | `wea` | `vanilla` |
|---|---|---|
| walk, holstered | 86.0 | 87.6 |
| run, holstered | 343.8 | 348.5 |
| walk, pistol | 78.1 | 77.2 |
| run, pistol | 319.5 | 312.3 |
| walk, rifle | 70.2 | 71.6 |
| run, rifle | 286.0 | 289.3 |
| walk, first person | 86.0 | 86.1 |
| run, first person | 337.4 | 341.6 |
| run backward (S), holstered | 351.6 | 305.0 |
| run sideways (A) after W, holstered | 348.9 | 341.3 |
| run diagonal forward (W+A, W+D), holstered | 347.7, 338.0 | 349.2, 340.7 |
| run diagonal backward (S+A, S+D), holstered | 343.2, 338.8 | 302.7, 300.8 |
| run diagonal, pistol (forward, backward) | 308.1 to 312.3, 308.8 to 313.5 | 311.6 to 317.8, 308.3 to 308.8 |
| diagonal while aiming, pistol (forward, backward) | 78.0 to 78.2, 72.6 | 76.9 to 85.5 |
| sneak (W), holstered, pistol | 196.0, 178.7 | 196.0, 178.1 |

What the takes show:

- Forward speeds, the pistol and rifle penalties and sneak are the `vanilla` values within 2 %. The one clear
  change is backward: running backward (S) and the backward diagonals (S+A, S+D) run at 339 to 352 u/s, the
  forward speed, where `vanilla` has about 305 and 301 to 303. The speed comes from the animation, so the mod's
  backward run animation is as fast as the forward one.
- The body does what it did in `vanilla`: the heading is the camera's heading and does not turn during a leg
  (heading turn 0.0 degrees in every row). Travel minus heading is 43 to 51 degrees in W+A and W+D and 135 to 138
  in S+A and S+D (`vanilla`: 44 to 45 and 130 to 135), so the physics of the diagonals is the same. Starts and
  stops take one or two frames, as in `vanilla`; no change of direction has a frame under 20 u/s.
- One value differs: after the 180 degree turn in F14 the pistol's W has a rise of 0.040 s where the other
  starts take 0.013 to 0.016 s. One take, not repeated, cause not known.

By eye (`wea/F13d_feet.png`: W+A and S+A start, middle, stop, holstered; `wea/F13dp_feet.png`: the same with
the pistol drawn, then two aiming moments; clip times of the script plus 0.7 s):

- Every leg is seen from behind. In W+A and W+D the legs run the forward cycle and the upper body faces the
  heading, not the direction of travel; in S+A the legs run a backward cycle. No lean toward the direction of
  travel and no turn of the hips shows in these crops. That is what `vanilla` showed; the strips were not laid
  next to the `vanilla` ones frame by frame, so a difference in the leg pose is not excluded. The mod's own
  description is that it adds four-direction movement animations; at the defaults, with the heading locked to
  the camera and no diagonal mod, a diagonal travels on the forward or backward cycle in these strips.
- The two aiming strips (`aimWA`, `aimSA`) miss the character: the aim camera is over the shoulder and the
  character stands at the frame edge. Nothing is judged from them.
- Not looked at in the clips: the contact sheets of F03a, F03b, F03c, F13, F13d and F13dp exist beside them; F16
  is recorded (`F16.mp4`) and not cut or measured.

Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`, Tab with Save 4 loaded, 3 s open, Tab to close): in third
person and in first person the device opens in the hand with the Stats page and the date and time on it (21 OCT
2281, 12:20 and 12:14); it closes again with the view as before; nothing broken.  The device view is the same in both.

After closing (`qqq`, the known Enter "not in the foreground" error): `CrashLogger.log` header only, `nvse.log`
has "NVCombat; version 4 ... loaded correctly" and no error line, NVCombat ends with "exit message 7: 77450 camera
frames, 0 faults". Hand-backs in `NVCombat.log` (none in the `vanilla` close copy): "view switch" at frame
12428 (F03-1st's `F` key) and frames 76521 (first person check of the Pip-Boy), "vanity" at frame 53631 and "view
switch, scope flag, Pip-Boy" at frame 75715. The "vanity" one comes after F16 ended (frames 46775 to 51550),
while the game stood without input waiting for the next script, so it is likely the game's idle vanity view (cause not checked), not
a take; the Pip-Boy one is the handheld check. No hand-back during a take. `falloutnv_error.log` (12,425 bytes,
copies `wea/close-*`) has 23 new lines of the form "ANIMATION: (JumpLandBackward) too many blend values in
Characters\_Male\1hmjumplandbackward.kf. Blend 3, BlendIn 0, BlendOut 9" for the jump-land backward, left and
right animations of eight weapon groups; no crash line. These are load warnings of the mod's files; no take
jumps, so what they do in play is not known. Not changed (the page's cures are not applied in this step).

## Configuration `m360-no-skeleton`: `vanilla` plus 360 Movement 1.2 without NV Compatibility Skeleton

Correction, 2026-11-24, heavy lane (`MODLOG.md`, "Decision on `m360` and the skeleton"). This section is 360
Movement without NV Compatibility Skeleton, which the mod requires. No decision excluded the skeleton: decision 3
is about Diagonal movement (64333). The configuration is taken again with the skeleton on as `m360`; this section and its
folder were renamed `m360-no-skeleton` (item 2 of that decision, done 2026-11-24). Read from the mod's script: it turns the body by rotating nodes of
that skeleton and never changes the player's heading, so the `heading` columns below cannot show a 360 turn even
when the mod works. With the check failing the script still runs, and its rotations act on nodes the vanilla
skeleton does not have. What is measured here is the mod's animation files (the forward cycle for every
direction) on the vanilla skeleton.

2026-11-24, step 2, configuration 2 (light lane). `lab` as in `vanilla` with one mod switched on: "360 Movement" (Nexus
71940, file 1.2; installer choices "Core - Main File" and "360 Sneak Options - Full"). Plugin `360Movement.esp`, its
settings file `config/360Movement.ini` as shipped (copy: `m360-no-skeleton/360Movement.ini`), and animation files. Settings of
other mods, decision 5: Stewie's Tweaks `bNoTurningAnim` 0 to 1 and `bBetterAutoWalk` 1 to 0 for the takes, then set
back; the INI mod folder equals its copy in `settings-before-step2/` again. Takes F03a, F03b, F03c, F03-1st, F13,
F13d, F13dp, F14, F15a, F15b, F05 from one game process, all with the one-call key change, walk with Shift. The mod
has no sprint, so no F03s takes. Tables: `python tools/move_report.py m360`.

Two earlier runs are not used. `m360-esp-not-loaded/`: on the first launch `360Movement.esp` was not in
`plugins.txt` (MO2 writes a newly enabled plugin into it only when the game ends), so the mod's plugin did not
load. `m360-dirty-run2/`: the user moved the mouse during it, the foreground window was lost once (F13d failed),
and a pause menu with the console open was left over, which spoiled the next takes (F03a with a 72 s gap, F13 with
start heading 72 degrees). Only csv, log and picture files of those two are kept. For every later configuration
with a plugin: start the game once and close it after enabling the mod, or add the plugin line by hand, before the
takes.

Steady speeds (u/s), against `vanilla`:

| move | `m360` | `vanilla` |
|---|---|---|
| walk, run, holstered | 85.6, 342.7 | 87.6, 348.5 |
| walk, run, pistol | 77.2, 315.1 | 77.2, 312.3 |
| walk, run, rifle | 70.8, 289.2 | 71.6, 289.3 |
| walk, run, first person | 86.0, 342.9 | 86.1, 341.6 |
| run backward (S) | 343.4 | 305.0 |
| run sideways (A, D) after W | 343.3, 343.8 | 341.3 |
| diagonals, holstered (W+A, W+D, S+A, S+D) | 343.8, 342.9, 344.3, 343.3 | 349.2, 340.7, 302.7, 300.8 |
| diagonals, pistol | 318.4, 313.9, 307.1, 309.0 | 311.6 to 317.8, 308.3 to 308.8 |
| aiming, pistol (A, D, W, S) | 79.6, 84.4, 76.7, 78.6 | not compared row by row |
| sneak (W), holstered, pistol | 195.1, 177.3 | 196.0, 178.1 |

What the takes show:

- The 360 movement did not appear. In every leg the body heading equals the camera heading and does not turn
  (heading turn 0.0 degrees in every row): travel minus heading is 180 in S, 90 in A and D, 44.8 to 49.0 in W+A and
  W+D, 135.1 to 135.5 in S+A and S+D. The page says the character runs toward the key's direction; here it keeps
  facing the camera as in `vanilla`. The likely cause, found afterwards: at every load the game showed a
  message box "NV Compatibility Skeleton v12+ is required for 360 Movement! Please install/update NV Compatibility
  Skeleton to the latest version." (the user's screenshot, 2026-11-24 22:2x). NV Compatibility Skeleton is in
  the survey folder, disabled, and `m360` ran without it (a misreading of decision 3, see the correction above).
  So `m360` as measured here is 360 Movement with its own check failing; the script still runs then, and its
  node rotations have no effect (read from the script). The user pressed Enter on the box during the takes of the last two runs, so the takes may
  hold a stray Enter; the last run's tables show nothing odd. Not tested: `m360` with NV Compatibility Skeleton
  on. Decided 2026-11-24: it is taken (the correction above). The Log holds no report of the skeleton's page
  about Enhanced Camera; those reports are on 360 Movement's page and on Diagonal movement's page.
- One speed changes as in `wea`: backward and the backward diagonals run at the forward speed (S 343.4 against
  305.0). The other values are the `vanilla` ones within 2 %.
- No gap in the frame log, no frame with `vanity` 1, no frame with `owned` 0 in third person; no change of
  direction has a frame under 20 u/s. F03b's run has a fall of 0.036 s with 9.4 units travelled (the other stops
  take 0.011 to 0.015 s); not compared with `vanilla`, not repeated.
- Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in the hand in third and first person with the Stats
  page and the date and time (21 OCT 2281, 12:43 and 12:46); closes with the view as before; nothing broken.
- Not done: feet strips of F13d and F13dp, and a look at the contact sheets; with no turning, the strips would
  only show the forward or backward cycle as in `vanilla`, which is not checked here. F16 is not in this
  configuration's list.

After closing (`qqq`): `CrashLogger.log` header only; `nvse.log` no error line; NVCombat "exit message 7: 45316
camera frames, 0 faults". Hand-backs in `NVCombat.log`: "view switch" at frames 11484 (F03-1st's `F` key) and
44440 (first person check of the Pip-Boy), "view switch, scope flag, Pip-Boy" at 44090; none during another take.
`falloutnv_error.log` (copies `m360-no-skeleton/close-*`): 53 lines, MODELS load warnings, BSA warnings and two "too many
blend values" ANIMATION lines; no crash line. Not changed.

## Configuration `nvcs`: `vanilla` plus NV Compatibility Skeleton (control)

2026-11-24, step 2 (light lane), item 3 of "Decision on `m360` and the skeleton". `lab` with one mod switched on:
"NV Compatibility Skeleton" (68776, "01 Default"). No plugin, no INI. Stewie's settings as in `vanilla`. One game
process, takes F03a, F03-1st, F15a, the handheld Pip-Boy in both views, then `qqq`. Files: `reference/fnv/probe/move/nvcs/`.
The first launch attempt loaded nothing (the first console key after the start was lost; the game stayed at the main
menu, nothing was taken); the take was started again in the same process.

Against the same take of `vanilla`:

| value | `nvcs` | `vanilla` |
|---|---|---|
| F03a walk, run (u/s) | 87.2, 349.9 | 87.6, 348.5 |
| F03-1st walk, run (u/s) | 85.7, 343.0 | 86.1, 341.6 |
| F15a positioning run (u/s) | 318.3 | 318.4 |
| F15a aiming A, D, W, S (u/s) | 79.7, 83.5, 76.8, 79.8 | 79.8, 84.1, 76.7, 80.2 |
| F03-1st standing: `head` minus `pos` (x, y, z) | -3.74, 0.00, 118.00 | -3.74, 0.00, 118.00 |
| F03-1st standing: `cam_z` minus `pos_z` | 118.00 | 118.00 |
| F03a standing: `chase`, `cam_z` minus `pos_z` | 215.000, 102.72 | 215.000, 102.72 |
| F15a (`aim_on` 1, `a` >= 0.999, 630 and 631 frames): median `b_dd4`, `b_head`, `advance` | 207.976, 207.977, 162.976 | 207.976, 207.977, 162.976 |

Speed differences are at most 1.4 u/s (walk 0.4, run 1.4, first person run 1.4); the camera, eye and
aim values are equal to the digit. By eye, the sheet of F03a: the body, the run cycle and the framing look as in
`vanilla`. Handheld Pip-Boy: opens in the hand with the Stats page in third and first person, closes again, as in
`vanilla`. No frame with `vanity` 1 and none with `owned` 0 in F03a.

After closing: `CrashLogger.log` header only; `nvse.log` no error line; NVCombat "0 faults" (11858 camera frames),
three hand-backs, all "view switch" (F03-1st's `F`, and the two first person checks, one with scope flag and Pip-Boy),
none during a take; `falloutnv_error.log` is 0 bytes. The skeleton alone changes nothing that these takes measure.

## Configuration `m360`: 360 Movement with NV Compatibility Skeleton

2026-11-25, step 2 (light lane), item 4 of "Decision on `m360` and the skeleton". `lab` with two mods switched on:
"360 Movement" 1.2 (as in `m360-no-skeleton`) and "NV Compatibility Skeleton" (as in `nvcs`). Stewie's Tweaks
`bNoTurningAnim` 1 and `bBetterAutoWalk` 0 for the takes, set back after (the INI equals its copy
`m360/stewie.before-m360-skel.ini` again; `modlist.txt` and `plugins.txt` restored). `360Movement.esp` was written
into `plugins.txt` and `loadorder.txt` by hand before the launch. Save 4 was loaded once from the main menu by the
user (the console does not open at the main menu; `load 4` sent there did nothing, twice): the skeleton message
"NV Compatibility Skeleton v12+ is required" did not show. Takes from one game process: F03a, F03b, F03c, F03-1st,
F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views.
Files: `reference/fnv/probe/move/m360/`. Tables: `python tools/move_report.py m360`.

Tables against `m360-no-skeleton`: equal in kind. Steady speeds: walk 85.7, run 343.6 (holstered); 77.2, 311.8
(pistol); 71.1, 288.7 (rifle); first person 86.0, 343.4; backward run 344.0. The `heading` columns still show the
body heading equal to the camera heading and no turn in any leg: they read the player's heading, which the mod
never changes. They cannot show the 360 turn. No gap in any frame log but one 0.10 s gap in F13dp (t 1268.98),
no frame with `vanity` 1, none with `owned` 0 in F13.

Camera, F13 S leg (frames from 1.0 to 2.5 s into the leg): `chase` 215.000, `cam` minus `pos` horizontal 215.0,
`cam_z` minus `pos_z` 102.72; identical to `vanilla`. The camera does not move while the body turns.

From the clips (strips `F13_strip.png`, `F13d_feet.png`, `F14_strip.png`, `F05_strip.png`, `F03a_strip.png`,
frames 0.1 s apart, so the counts below have a resolution of about 6 frames at 60 fps):

- The 360 movement now works. In F13 the body turns to face the direction of travel, with the camera staying
  behind: W to S, the character runs toward the camera, turned by about 0.4 s (24 frames) after the key
  change; W to A, in profile to the left after about 0.4 s to 0.5 s (24 to 30 frames); W to D, in profile to the
  right after about 0.3 s to 0.4 s (18 to 24 frames). In `m360-no-skeleton` the body kept facing away from the
  camera in every leg.
- F13d: the body leans into the diagonal and has turned about 0.3 s (18 frames) after the start of the W+A leg and
  of the S+A leg; it then runs at 45 and 135 degrees to the camera.
- F14, holstered: during the 180 degree view turn the body does not follow the camera; it keeps its direction
  and ends facing the camera. At the start of W it turns to run away from the camera in about 0.4 s (24 frames).
  With the pistol drawn: the body follows the camera during the same turn and stays back to the camera; W starts
  with no turn.
- F05, sneak W holstered and with the pistol: the body faces away from the camera, no turn is needed; the crouch
  cycle starts about 0.3 s after the key (start) and runs steady in the middle. Nothing broken.
- F03a: the start of the run and the stop show the run cycle starting and ending, with no clear lean in the
  strips at this step. Not measured further.
- Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in the hand with the Stats page and the date and time
  (21 OCT 2281, 12:19 and 12:23), closes again; the device view is the same in both, as in `nvcs`.
- Not tested: left, right and backward in first person with Enhanced Camera (the page says they show the forward
  animation); the take scripts do not cover it.

After closing (`qqq`, the known Enter "not in the foreground" error; the game closed): `CrashLogger.log` header
only (367 bytes); `nvse.log` no error line; NVCombat "exit message 7: 101527 camera frames, 0 faults"; hand-backs in
`NVCombat.log`: "view switch" at frames 13252 (F03-1st's `F`), 100383 ("view switch, scope flag, Pip-Boy") and
100651, none during a take. `falloutnv_error.log` (copy `close-falloutnv_error.log`): 103 lines, MODELS load warnings
and BSA warnings, no crash line.


## Configuration `wea-m360`: 360 Movement and NV Compatibility Skeleton with Wombat's Enhanced Animations

2026-11-25, step 2 (light lane), item 6 of "Decision on `m360` and the skeleton". `lab` with four mods switched on:
"NV Compatibility Skeleton", "360 Movement" 1.2, "Enhanced Animations - 3rd Person Movement" 1.03a and
"Enhanced Animations - Patch - 360 Movement" (1.02; it has meshes only, no plugin). Stewie's `bNoTurningAnim` 1 and
`bBetterAutoWalk` 0 for the takes, set back after (copies in `wea-m360/`: `stewie.before-wea-m360.ini`,
`modlist.before-wea-m360.txt`, `plugins.before-wea-m360.txt`, `loadorder.before-wea-m360.txt`; all three live files
equal their copies again). `360Movement.esp` was appended to `plugins.txt` before the launch. Save 4 was loaded once
from the main menu by the user: the skeleton message did not show. Takes from one game process: F03a, F03b, F03c,
F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views. No F16.
Files: `reference/fnv/probe/move/wea-m360/`. Tables: `python tools/move_report.py wea-m360`.

Tables: steady speeds walk 86.0, run 345.6 (holstered); 78.1, 318.1 (pistol). F13: W 351.5, backward run 343.2 (the
forward cycle plays for every direction, as in `wea` and `m360`). Direction change W to S, A, D: new direction within
0.016 to 0.023 s, no frame under 20 u/s, lowest speeds 287, 336, 278 u/s. Stops: 0 to 10 units. The `heading` columns
show the body heading equal to the camera heading in every leg (the mod turns skeleton nodes, not the player's
heading). No gap in any frame log. No frame with `vanity` 1. F03-1st has 1038 frames with `owned` 0 (`not_owned`
0x3), as `m360` has 1043: first person, the view switch by `F`.

Camera, F13 S leg (1.0 to 2.5 s into the leg): `chase` 215.0, `cam` minus `pos` horizontal 215.0, `cam_z` minus
`pos_z` 102.72; identical to `vanilla` and `m360`.

From the clips (strips `F13_strip.png`, `F13d_feet.png`, `F14_strip.png`, `F05_strip.png`, `F03a_strip.png`, frames
0.05 to 0.3 s apart; the counts have a resolution of about 6 frames at 60 fps):

- F13, W to S: the body turns to face the camera and the run cycle is the one of the animation set; frontal by about
  0.4 s (24 frames) after the key change. W to D: in profile to the right by about 0.3 s (18 frames). Same
  look and timing as `m360`.
- F13d: at the start of W+A and of S+A the body is at rest for about 0.3 s, then turns into the diagonal and runs
  by about 0.4 s (24 frames) after the key; the legs are the Enhanced Animations run cycles.
- F14, holstered: during the 180 degree view turn the body does not follow the camera (it faces the camera at the end);
  at the start of W it turns to run away from the camera in about 0.4 s. With the pistol: the body follows the
  camera during the view turn and stays back to the camera. As in `m360`.
- F05, sneak W holstered: the crouch walk starts about 0.3 s after the key and runs steady; the body faces away from the
  camera. Nothing broken.
- F03a: the run starts with a short step cycle over about 0.5 s and ends with a stop in about 0.5 s; no clear lean
  in the strips (as `m360`; not measured further).
- Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in the hand with the Stats page (21 OCT 2281, 12:59 and
  13:06), closes again; the device view is the same in both, as in `m360`.
- Not tested: left, right and backward in first person with Enhanced Camera.

After closing (`qqq`, the known Enter "not in the foreground" error; the game closed): `CrashLogger.log` header only
(366 bytes); `nvse.log` no error line (three "Fail" hits are command names); NVCombat "exit message 7: 54767 camera
frames, 0 faults"; hand-backs: "view switch" at frames 13000 and 52451, "view switch, scope flag, Pip-Boy" at
51783, none during a take. `falloutnv_error.log` (copy `close-falloutnv_error.log`): 89 lines, 22 "too many blend
values" lines (the mod's jump-land animations, as in `wea`), no crash line. No cure applied.

F16 (added 2026-11-25 in a second process, step 2 item 9 as the plan lists it; same four mods and settings as above,
`--f16-pos -70850 3850 8375 270 --f16-seconds 75`): 4877 frames, longest frame time 34.7 ms (no gap), no `vanity` 1,
no `owned` 0. `F16_long.mp4` is the full 77 s; `F16.mp4` is 45 to 75 s of it (a person walks up to the player in
the last 15 s; a second one walks in the distance at 5 to 15 s). Contact sheet `F16_sheet.png`. Not looked at close
up: the NPC walk with Enhanced Animations is not compared with `vanilla`. After closing: `CrashLogger.log` 362 bytes
(header only), `nvse.log` no error line, NVCombat "exit message 7: 11665 camera frames, 0 faults",
`falloutnv_error.log` 44 lines (no TurnRight/TurnLeft), copies `close-f16-*`. Settings back: `modlist.txt`,
`plugins.txt`, `loadorder.txt`, Stewie INI equal `*.before-f16.*` in `wea-m360/` (byte for byte).


## Configuration `turnip`: Modern AAA Turn In Place

2026-11-25, step 2 (light lane), configuration 3. `lab` with one survey mod switched on: "Modern AAA Turn In Place"
(xNVSE plugin `ModernTurnInPlace.dll`, log version "0.1.12 prototype", no ESP, so `plugins.txt` is unchanged). No
Stewie settings were changed. Settings as shipped: `turnip/ModernTurnInPlace.settings.ini` (copy of
`MO2\overwrite\Config\ModernTurnInPlace.ini`; Enabled 1, TrackDuringFreeLook 1, DrawnWeapons 1, PitchTracking 1,
SmoothMovement 1, SneakTracking 1, HeadYawLimit 55, TorsoYawLimit 25, TurnStart 65, TurnStop 10, BodyTurnSpeed 0).
Log: `turnip/ModernTurnInPlace.log` ("READY: body-facing, post-evaluation, movement setter, animation-flags and
turn-rate hooks installed"). Copies before: `turnip/modlist.before-turnip.txt`, `plugins.before-turnip.txt`,
`loadorder.before-turnip.txt`. Save 4 loaded once by the user. Takes from one game process: F03a, F03b, F03c,
F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`). Files: `reference/fnv/probe/move/turnip/`.
Tables: `python tools/move_report.py turnip`.

Result by the tables: the mod does not touch moving. Steady speeds equal `vanilla` (F03a walk 87.1, run 350.0
holstered; pistol 77.7, 315.3; F13 W 355.9, S 305.3 u/s; sneak 195.6 and 178.0). The body heading equals the camera
heading in every leg, backward included (travel minus heading 180 in the S leg), so the character still runs
backward. No gap in any frame log, no frame with `vanity` 1, F03-1st 1041 frames with `owned` 0 as in the other
configurations. The mod's page says walking and running are excluded; the tables agree. The `heading` column of the
frame log is the player's heading and is not the head or torso, so it cannot show the mod's work.

F14 (standing view turn of 180 degrees over 3 s, holstered, pistol, pistol then aim): camera and heading turn 180.1
in all three. By eye (`turnip/F14_strip.png`, rows at 6.0, 7.5, 8.6 and 10.2 s): the feet stay planted early in the
turn while head and torso twist; the legs then step around (visible at 8.6 to 8.8 s, a stepping pose with the feet
apart); at the end the body faces the camera direction again, and W after the turn starts straight. Not judged
by frame count; the strip resolution is 6 frames. Pistol and aim turns were not stripped.

Camera: not compared in this entry beyond the tables (no `chase` or `cam_z` check was made for `turnip`).

Close: the game is still open when this is written; `nvse.log` loads the plugin "correctly" (version 268); the close
checks (crash log, `nvse.log` errors, NVCombat faults, `falloutnv_error.log`) are in the Log entry.

Not done: the handheld Pip-Boy in both views; first-person turns; F16; the in-game MCM page; `MTIPStatus`.


## Configuration `momentum`: Momentum - Movement Inertia

2026-11-25, step 2 (light lane), configuration 4. `lab` with one survey mod switched on: "Momentum" (1.2.0, scripts
and INI only, no ESP, so `plugins.txt` is unchanged; requirements JIP LN, JohnnyGuitar and ShowOff are on in `lab`).
Settings as shipped: `momentum/settings.shipped.ini` (linear acceleration 50 u/s per second, exponential
deceleration 1.2, `bStoppingInertia` 0, `bEncumbranceSystem` 1, `bSlopeBoost` 1, `bDisableInCombat` 1,
`bEnableTripping` 1). No Stewie settings changed. Copies before: `momentum/modlist.before-momentum.txt`,
`plugins.before-momentum.txt`. Save 4 loaded once by the user. Takes from one game process: F03a, F03b, F03c,
F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`). Files: `reference/fnv/probe/move/momentum/`.
Tables: `python tools/move_report.py momentum`. `nvse.log` precompiled the six scripts of the mod; the mod writes
no log of its own.

Result by the tables:

- Start: speed rises over about 1.0 to 1.6 s (90 % rise time 1.45 s holstered run, 1.22 s pistol run, 1.48 s
  holstered walk, 1.63 s pistol walk, 1.29 s first-person run); `vanilla` and the other configurations rise in
  0.013 s. F13: start into W 1.07 to 1.11 s.
- Direction change without a pause (F13): the new direction appears in 0.006 to 0.016 s, but the speed takes 0.4 s
  (W to S, lowest 210.7 u/s), 1.34 s (W to A, lowest 251.1) and 0.30 s (W to D, lowest 253.7) to settle; no frame
  under 20 u/s.
- Stop: fall time 0.011 to 0.014 s, 0 units travelled. With `bStoppingInertia` 0 there is no slide, as shipped.
- Steady speeds are not the `vanilla` ones: F03a run 347.2 (`vanilla` 350), pistol run 308.3 and 275.1, but F13 W
  303.2, 278.9, 303.3 and F14 run 303.1, 301.8, 275.2. Walk 86.8 holstered, 80.0 pistol. The mod scales speed by
  slope and carried weight; the cause of the 303 u/s runs was not looked for here.
- Body heading equals the camera heading in every leg, backward and sideways included (travel minus heading 180 for
  S, minus 90 for A). The mod does not turn the body or the camera.
- No gap in any frame log. Frames with `vanity` 1: none flagged by the report.

Not done: the camera check (`chase`, `cam_z`), the handheld Pip-Boy in both views, F16, the MCM page, the stopping
inertia switched on (not a default), a cause for the 303 u/s runs.

## Configuration `truemove`: True Movement

2026-11-25, step 2 (light lane), configuration 5. `lab` with one survey mod switched on: "True Movement" (1.51 of
2024-09-26; plugin `True Movement FONV.esp`, INI `Config\Drarack\TrueMovement.ini`). Settings as shipped:
`truemove/settings.shipped.ini` (`bUseVel` 1, `iDisableKey` 0, `fStrengthUp` 1.0, `fStrengthDown` 1.0, `fStrength`
1.0, `fAccel` 1.0; the INI in the mod folder is unchanged after the takes). The plugin was added to `plugins.txt`
and `loadorder.txt` by hand before the first take (lesson of `m360`); copies before: `truemove/modlist.before-truemove.txt`,
`plugins.before-truemove.txt`, `loadorder.before-truemove.txt`; the state during the takes:
`modlist.during-truemove.txt`, `plugins.during-truemove.txt`. No Stewie settings changed. Save 4 loaded once by the
user. First attempt of F03a failed: the game sat in the Esc menu (no frames logged); Escape was pressed through
`um.win.Drive` and all takes ran afterwards from one game process: F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14
(`--rec 37`), F15a, F15b, F05 (`--rec 23`). Files: `reference/fnv/probe/move/truemove/`. Tables:
`python tools/move_report.py truemove`. The plugin log column says "no line" in every take; the mod writes no log
of its own.

Result by the tables:

- Everything measured equals `vanilla`: run 350.1 u/s (F03a), pistol run 316.0, rifle run 288.7, first-person run
  343.4; walk 87.5, 77.2, 71.6; start and stop in 0.013 to 0.015 s (no inertia); direction changes in 0.016 to
  0.023 s with no frame under 20 u/s; backward runs at 304.3 u/s as in `vanilla`.
- Body heading equals the camera heading in every leg (F13, F13d, F13dp, F14); diagonal legs travel 44 to 45 and
  130 to 135 degrees from the heading; no turn of the body without the camera.
- Slopes: the effect the page describes (speed changes with the slope) is not visible. In F03a `pos_z` spans 8362.7
  to 8376.8 (14 units) and in F13 8355.7 to 8378.7 (23 units) over legs of 1000 to 1750 units, a slope of under 1
  degree; the run speed is the `vanilla` one. Whether the mod ran at all is not confirmed by any log line, and the
  takes hold no slope steep enough to show it.
- No gap in any frame log. Frames with `vanity` 1: none. F03-1st: `owned` 0 in all rows as in the other first-person takes.

Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`, Tab, 3 s open, Tab to close, `F` for the view): opens in the hand
in third and first person with the Stats page (21 OCT 2281, 13:00 and 13:03); it closes again with the view as
before; nothing broken. `*_closed2.png` are the shots after closing.

After closing (`qqq`, the known Enter "not in the foreground" error; game exited, MO2 closed with taskkill):
`CrashLogger.log` 372 bytes, last written 08:17 before the takes, no crash line; `nvse.log` no error line;
`falloutnv_error.log` 53 lines, 1 "too many blend values" line, no crash line; NVCombat "54607 camera frames, 0
faults". Copies: `truemove/close-*.log`.

Not done: a slope test (a take on steep ground, with `bUseVel` 1 against 0), the camera check (`chase`, `cam_z`),
F16, the MCM page (the mod has none), a log line that proves the plugin ran.

## Configuration `em`: Enhanced Movement

2026-11-25, step 2 (light lane), configuration 6. `lab` with two survey mods switched on: "Enhanced Movement" 1.43
(plugin `Enhanced Movement.esp`) and "Enhanced Movement INI" 1.41. Settings as shipped except one: `bEnableDiaMove`
1 changed to 0 (first-person diagonal movement off), so that only sprint, the movement fixes (1st Person Sliding Fix
is built in, `iSlidingFixBlendTime` 2) and the sneak camera values remain. `bEnableProne` and `bEnableLeaning` are 0
as shipped; the sneak camera values (`iSneakCameraHeight` -40, `iSneakTransitionSpeed` 3) have no off switch and
stayed at their defaults; companion sprint (`bCompanionSprint` 1) was not switched off and not tested. Sprint key
Shift (`iSprintKey` 42), so every take used `--walk caps` and the sprint takes `--sprint-key 0xA0`. Files:
`em/settings.shipped.ini` (the INI as shipped), `em/settings.during-em.ini` (as used). The plugin was added to
`plugins.txt` and `loadorder.txt` by hand before the takes; copies before: `em/modlist.before-em.txt`,
`plugins.before-em.txt`, `loadorder.before-em.txt`; state during the takes: `modlist.during-em.txt`,
`plugins.during-em.txt`. Save 4 loaded once by the user. All takes ran from one game process: F03a, F03b, F03c,
F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), F03s1, F03s2, F03s3, then the handheld
Pip-Boy in both views. Files: `reference/fnv/probe/move/em/`. Tables: `python tools/move_report.py em`
(`em/_report.txt` is a copy). No take has a gap in the frame log.

Result by the tables:

- Walk and run equal `vanilla`: run 347.6 u/s (F03a), pistol run 313.0, rifle run 289.2, first-person run 342.9;
  walk 87.0, 77.6, 71.3; start in 0.013 to 0.014 s, stop in 0.011 to 0.035 s (F03a walk 0.229 s fall, one take);
  body heading equals the camera heading in every leg; backward run 305.5 u/s.
- Direction changes: new direction in 0.017 to 0.031 s, lowest speed 218.8 u/s (W to S), no frame under 20 u/s.
- Sprint (Shift, F03s1 to F03s3): steady 619.9 to 627.6 u/s (run 344.7 to 351.3, a factor of 1.78, matching
  `iSprintSpeedBonus` 80); rise 0.025 to 0.028 s from standing, 0.017 s from a run; sprint to run in 0.016 s with a
  lowest speed of 289.1 u/s; stop from sprint in 0.014 to 0.015 s with 0 units travelled. No inertia.
- F05: sneak W 196.0 u/s holstered, 178.0 with the pistol.
- NPCs and companions were not looked at.

Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in the hand in both views with the Stats page; closes with
the view as before; nothing broken.

New in the logs against `vanilla`: `falloutnv_error.log` holds 24 lines each of "No object name at index 0 for
sequence 'TurnRight'" and "... 'TurnLeft'" (not in any earlier configuration; likely from the mod's animations, not
traced). `nvse.log` has no error line (three "Fail" hits are command names). `CrashLogger.log` header only.
NVCombat: "62701 camera frames, 0 faults".

After closing (`qqq`, the known Enter error; MO2 closed with taskkill): copies `em/close-*.log`.

Not done: by-eye look at the clips, the camera check (`chase`, `cam_z`), F16, the MCM page (MCM Extender is not in
`lab`), first-person diagonal movement switched on, companion sprint, prone and leaning.

## Configuration `dramatic`: Dramatic Inertia - 3rd Person Movement Overhaul 1.6

2026-11-25, step 2 (light lane), configuration 7. `lab` with one survey mod switched on: "Dramatic Inertia" (102 loose
animation files under `meshes\characters\_male\locomotion`, no plugin, no settings file). Nothing was registered or
changed in the settings. Copies before: `dramatic/modlist.before-dramatic.txt`, `plugins.before-dramatic.txt`,
`loadorder.before-dramatic.txt`; during: `modlist.during-dramatic.txt`. Save 4 loaded once by the user. One game
process: F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), F16
(`--f16-pos -70850 3850 8375 270 --f16-seconds 75`), then F03a and F03-1st again, then the handheld Pip-Boy in both
views. No sprint key, so no sprint takes and no `--walk caps`. Files: `reference/fnv/probe/move/dramatic/`. Tables:
`python tools/move_report.py dramatic` (`dramatic/_report.txt`).

First F03a, set aside: the first take after the load gave walk 48 and run 196 u/s with the speed changing from
second to second (run 179 to 225), unlike every other holstered third-person run of this configuration (F13, F14:
345). It was taken again at the end: walk 87.5, run 342.9, as `vanilla`. The first take is in `dramatic/F03a-first/`
and is not used. Cause not looked for (the first take after a hand load; the same did not happen in earlier
configurations).

Result by the tables (against `vanilla`):

- Third person walk and run are `vanilla`'s: run 342.9 (F03a), pistol 311.6, rifle 280.5 (`em`: 289.2), walk 87.5,
  77.7, 70.1; start and stop in 0.012 to 0.014 s; body heading equals the camera heading; no inertia in the speed.
- First person is slower: run 302.7 u/s against 341.6, walk 81.9 against 86.1 (F03-1st, taken twice with the same
  result).
- Diagonals (F13d): forward diagonals faster, backward diagonals slower: W+A 376.3 and W+D 371.4 u/s against 349.2 and
  340.7; S+A 272.4 and S+D 273.0 against 302.7 and 300.8. W+A rise 0.059 s (`vanilla` 0.014) in F13d, 0.062 in F13dp.
- Direction changes (F13): W to S 0.017 s, lowest speed 223.2; W to A 0.023 s, lowest 225.5 (`vanilla` 336.2); W to D
  0.018 s, lowest 221.6 (296.3). No frame under 20 u/s.
- Aiming (F15a, F15b): moving while aiming is as `vanilla` (78 u/s pistol, 70 rifle; changes 0.005 to 0.023 s,
  lowest speed 64.6 to 75.2). Releasing the aim while running is not: W+aim to W takes 0.49 s (pistol) and 0.51 s
  (rifle) to reach 90 % of the run, with one frame at speed 0 (`vanilla` 0.089 s, lowest 74.5, no such frame).
- F15b: the positioning run has rise 0.080 s, fall 0.019 s and 4.7 units of stop (the first leg of the take, one
  take); the later W start rise is 0.061 s.
- F14: view turn and W as `vanilla` (body follows the camera, 180 degrees, 0 difference). One gap of 0.86 s in the
  frame log at t 721.09 (the game stood still once); not repeated.
- F05: sneak W 195.8 u/s, 179.9 with the pistol (`vanilla` 196.0, 178.1).
- F16: the take has no player movement; the contact sheet at this size shows no person walking in view, so the NPC
  animations were not judged. Not looked at by eye: the clips (all takes) and NPCs.

Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`, Tab, 3 s open, Tab to close, `F` for the view): opens in the hand
in both views with the Stats page and the date 21 OCT 2281; closes with the view as before; nothing broken.

After closing (`qqq`, the known Enter error): no crash, `CrashLogger.log` header only (363 bytes), `nvse.log` no error
line, NVCombat "71859 camera frames, 0 faults" (exit message present), `falloutnv_error.log` 100 lines (zero-ref-count
and parent-node lines, no TurnRight/TurnLeft). Copies `dramatic/close-*.log`.

Not done: by-eye look at the clips and NPCs, the camera check, MCM.

## Configuration `jam-sprint`: Just Assorted Mods, only its sprint

2026-11-25, step 2 (light lane). `lab` with one mod switched on: Just Assorted Mods 4.6 (66666), `JustAssortedMods.esp`
added to `plugins.txt` by hand. No MCM menu exists in `lab` (the Esc menu has none; "Tweaks Settings" is Stewie's
Tweaks), so the settings were written as `JustMods.ini` in `overwrite` (copy `jam-sprint/JustMods.ini.written`): `iAutoINI` 1,
the eight other parts `...Enabled` 0, each with `...Saved` 1, `JVSEnabled` 1; no `JVS:` key written, so the sprint
keeps the values in the plugin's script: key 42 (Left Shift, virtual key 0xA0), `JVSEnabled` 1, `JVSToggle` 0. The
game did not rewrite the file (copy `JustMods.ini.after-run`). The user confirmed that Shift sprints; whether the
eight other parts are off was not looked at. Takes with `--sprint-key 0xA0 --walk caps`; one game process. Tables:
`jam-sprint/tables.md`; files in `reference/fnv/probe/move/jam-sprint/`.

| value | `jam-sprint` | `vanilla` |
|---|---|---|
| F03a walk, run (u/s) | 86.6, 348.1 | 87.6, 348.5 |
| F03-1st walk, run (u/s) | 86.0, 343.4 | 86.1, 341.6 |
| sprint, third person (u/s) | 477 to 478 (1.37 times the run) | none |

- Sprint (F03s1 to F03s3): rise 0.010 s, fall 0.014 s, 0 units after the stop; run to sprint 90 % in 0.016 s with one
  frame under 20 u/s (lowest speed 0); sprint to run in 0.083 s with 5 frames under 20 u/s (lowest 0). Body heading
  equals the direction of travel (0.0 deg). Sprint speed is the 1.37 times of the run; no inertia anywhere.
- Walk and run equal `vanilla`; body heading equals the camera heading in the F13 and F13d legs as in `vanilla`.
  Direction changes of F13: W to S lowest 220.7 u/s, W to A 326.6, W to D 293.9 (compare `vanilla` in its section).
  Aiming moves (F15a, F15b) and sneak (F05) are in `tables.md`, not compared here.
- No gap in any frame log. The first-person F03-1st has `owned` 0 on 1069 frames (`not_owned` 0x3), seen before.
- Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`, Tab, 3 s open, Tab to close, `F` for the view): opens in the hand
  in both views with the Stats page and the date and time (21 OCT 2281, 12:47 and 12:51); closes with the view as before.
- Not done: by-eye look at the clips and at the sprint's hand animations (JAM's FAQ names "4 hands during sprinting"
  with Enhanced Camera, not checked), footsteps while sprinting in first person (two 2026 posts say none), the other
  parts of JAM, the camera check, F16 (not in this configuration's list).

After closing (`qqq`, the known Enter error): no crash, `CrashLogger.log` header only (389 bytes), `nvse.log` no error
line, NVCombat "64696 camera frames, 0 faults" (exit message present); hand-backs only "view switch" (frames 523,
14825, 63869) and "view switch, scope flag, Pip-Boy" (63576), none during another take. `falloutnv_error.log` 187
lines, not read line by line. Copies `jam-sprint/close-*.log`.


## Configuration `wea-momentum`: Enhanced Animations with Momentum

2026-11-25, step 2 (light lane), configuration 10. `lab` with two survey mods switched on: "Enhanced Animations - 3rd
Person Movement" 1.03a and "Momentum" 1.2.0 (neither has a plugin, so `plugins.txt` is unchanged; no settings
changed, Momentum's INI as shipped, see `momentum/settings.shipped.ini`). Copies before: `wea-momentum/*.before-wea-momentum.txt`.
Save 4 loaded once by the user. Takes from one game process: F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14
(`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views (Tab, 3 s open, Tab, `F` for the
view). No sprint, no F16. Files: `reference/fnv/probe/move/wea-momentum/`. Tables: `python tools/move_report.py wea-momentum`.
No take has a gap in the frame log; no frame with `vanity` 1; `owned` 0 only in F03-1st (1039 frames, as in every
configuration).

Result by the tables, against `momentum` alone (Enhanced Animations changes the cycles, not the speed model):

- Start: speed rises over 1.06 to 1.71 s (90 % rise time walk 1.71 s, run 1.41 s holstered; 1.63 and 1.23 s pistol;
  1.59 and 1.25 s rifle; first person 1.75 and 1.32 s). `momentum` alone: 1.48 and 1.45 s holstered. F13: start into
  W 1.06 s.
- Steady speeds: walk 88.8, run 340.1 (holstered); 80.9, 310.2 (pistol); 72.6, 276.1 (rifle); first person 88.9,
  335.1. F13 W legs 297 to 302 u/s, as the 303 u/s of `momentum`. F14 run (pistol) 278.4.
- Direction change without a pause (F13): new direction after 0.017 to 0.023 s; speed settles in 0.40 s (W to S,
  lowest 246.8 u/s), 0.74 s (W to A, 244.0) and 0.37 s (W to D, 244.7); no frame under 20 u/s. Backward 338 u/s,
  sideways 357 (A) and 341 (D).
- Stop: fall 0.012 to 0.014 s, 0.0 units travelled (`bStoppingInertia` 0 as shipped).
- Diagonals (F13d): 235 to 247 u/s, rise 0.68 to 0.94 s; pistol 208 to 213 u/s. Body heading equals the camera heading
  in every leg; travel minus heading 43 to 52 degrees forward, 135 to 138 backward.
- Aiming (F15a, F15b, F13dp aiming part): 56 to 89 u/s; W to W+aim and back take 0.08 to 0.10 s, no frame under 20 u/s.
- Sneak: pistol sneak W 163.7 u/s, rise 1.25 s.

By eye: not done (clips and contact sheets exist; no strips made). Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in
the hand with the Stats page (21 OCT 2281, 12:58 and 13:01), closes again; the device view is the same in both views.

After closing (`qqq`, the known Enter "not in the foreground" error; the game closed, MO2 closed): `CrashLogger.log`
328 bytes (header only); `nvse.log` no error line; NVCombat "exit message 7: 53115 camera frames, 0 faults"; hand-backs:
"view switch" at frames 12415 (F03-1st's `F`) and 52247, "view switch, scope flag, Pip-Boy" at 52021, none during a
take. `falloutnv_error.log` 88 lines (23 "too many blend values", none TurnRight/TurnLeft), copies `close-*`.
Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their `*.before-wea-momentum.txt` copies (byte for byte).

Not done: by-eye look at the clips; the camera check (`chase`, `cam_z`); the MCM page (`lab` has none); the stopping
inertia switched on.


## Configuration `physics`: Player Physics

2026-11-25, step 2 (light lane), configuration 11 (decision 4). `lab` with two survey mods switched on: "Player Physics"
1.0.3 (NVSE plugin `PlayerPhysics.dll`, no ESP, so `plugins.txt` is unchanged) and "PlayerPhysics INI" 1.0.3. Settings as
shipped (`physics/settings.shipped.ini`; `iPreset=1`, Responsive: "full speed at once, stops at once"); nothing tuned.
`nvse.log`: "Player Physics (version 4) loaded correctly". `PlayerPhysics.log` (copy `physics/PlayerPhysics.log`):
preset Responsive applied, 7 script commands registered, hooks installed ("GetFallDistance ... chaining onto 6dae050,
already hooked by another plugin"), then one line per 10 s "blocked N/10 s wanted ... moved ...". Save 4 loaded once by
the user. Takes from one game process: F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05
(`--rec 23`), the handheld Pip-Boy in both views; F13d and F13dp were taken a second time because of gaps (first takes in
`physics/first-run/`; the tables use the second). No sprint, no F16. Files: `reference/fnv/probe/move/physics/`. Tables:
`python tools/move_report.py physics`.

Result by the tables:

- Steady speeds as `vanilla`: walk 86.9, run 346.4 (holstered); 77.7, 307.1 (pistol); 69.2, 283.9 (rifle); first person
  85.6, 342.9. Backward run 304.9 (F13), sideways 341 to 344.
- Start: rise 0.13 to 0.33 s (`vanilla` 0.013 s): run 0.138 s, walk 0.326 s, W in F13 0.14 to 0.15 s. Direction change:
  new direction after 0.07 to 0.17 s, lowest speed 274 to 283 u/s (W to A, W to D), 28.8 u/s (W to S); no frame under 20 u/s
  in F13.
- Stop: fall 0.22 to 0.23 s with a slide of 29 to 33 units from the run (`vanilla` 0 units, 0.013 s); walk 4 to 18 units.
  Stopping inertia is there.
- Diagonals: forward 344 u/s (travel minus heading 44 to 45 degrees), backward 300 u/s (134 to 136); pistol 306 to 313 u/s.
  Body heading equals the camera heading in every leg. While aiming: 77 to 83 u/s.
- Aiming changes of direction (F13dp aiming part, F15a, F15b): the speed goes to 0.0 to 6 u/s with 1 to 4 frames under 20
  u/s at W+D to S+A (second take of F13dp: 5.6 u/s, 3 frames), A to D (6.0, 3 frames; rifle 4.3, 4 frames), W to S (4.2, 3
  frames; rifle 0.2, 4 frames). Aiming W to W+aim and back: 0.19 to 0.22 s, lowest 64 to 75 u/s.
- Sneak, pistol, W: 177.7 u/s (`vanilla` 178.1).
- Frame-log gaps (the game stood still): F03-1st one of 0.11 s; F13 two (0.06, 0.15 s); F14 one (0.22 s); F15a two (0.18,
  0.06 s); F15b four (0.07 to 0.32 s); F13d none in the second take (four in the first, up to 0.21 s); F13dp eight in the
  second take (0.09 to 0.46 s, all in the aiming part) and more in the first (up to 0.70 s). The legs across a gap are not
  measured. The cause is not traced (the plugin, the aim camera, or both); `vanilla` and the configurations before this one
  have none in these takes. `PlayerPhysics.log` shows "blocked 0 to 2 / 10 s" lines, not read further.
- No frame with `vanity` 1; `owned` 0 only in F03-1st (1036 frames).

By eye: not done. Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): opens in the hand with the Stats page, closes again; same
in both views.

After closing (`qqq`, the known Enter "not in the foreground" error; the game closed, MO2 closed): `CrashLogger.log` 360 bytes
(header only); `nvse.log` no error line; NVCombat "exit message 7: 64620 camera frames, 0 faults"; hand-backs: "view switch"
at frames 12484 and 51081, "view switch, scope flag, Pip-Boy" at 50855, none during a take. `falloutnv_error.log` 104 lines,
none TurnRight/TurnLeft. Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal `physics/*.before-physics.txt`
(byte for byte). The mod wrote `PlayerPhysics.log` into `overwrite\Config\PlayerMovement\`; copied, then removed.

Not done: by-eye look at the clips; the camera check (`chase`, `cam_z`); the MCM page (`lab` has none); the other presets;
slopes and landings; the cause of the gaps.

## Configuration `diamove`: DiaMoveNVSE Patched

2026-11-25, step 2 (light lane), configuration 12 (decision 2). `lab` with one survey mod switched on: "DiaMoveNVSE Patched"
1.0.1 (NVSE plugin `DiaMoveNVSE.dll` and INI, no ESP, so `plugins.txt` is unchanged). INI as shipped except
`enableController` true to false (the takes use the keyboard); `EnableECCompatible` is true as shipped; `[ExVanity]`
as shipped, no take double taps Z. The INI was set back to the shipped value after the takes. `DiaMoveNVSE.log` (copy
`diamove/DiaMoveNVSE.log`): all hooks patched, "enableECCompatible set to: 1", "EnableController set to: 0", "hook switch pov
done!", "xinput1_3GetState found!". NVCombat chase distance 215 at start (as `vanilla`, from the log line "engine values
before any write"). Save 4 loaded by the user. Takes from one game process: F03a, F03b, F03c, F03-1st, F13, F13d, F13dp, F14
(`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views. No sprint, no F16. Files:
`reference/fnv/probe/move/diamove/`. Tables: `python tools/move_report.py diamove`.

Result by the tables: the same as `vanilla` in every number read.

- Steady speeds: walk 86.8, run 348.0 (holstered); 77.2, 315.8 (pistol); 71.3, 288.5 (rifle); first person 86.0, 343.4.
  Rise and fall 0.011 to 0.014 s, no stop slide (one 9.4 and one 10.2 unit stop after a pistol run and the F14 turn).
- Diagonals (F13d, F13dp): body heading equals the camera heading in every leg (135.0, 45.0, 225.0, 314.9); travel minus
  heading 43.7 to 44.9 (forward) and 129.9 (backward) holstered, 43.4 to 44.4 and 135.1 pistol; the same values as `vanilla`
  to 0.5 degree. The body does not turn toward the direction of travel. Aiming diagonals 77 to 86 u/s, as `vanilla`.
- Direction changes (F13, F15a, F15b, F13dp aiming): lowest speed 219 (W to S), 334 (W to A), 310 (W to D); aiming 54 to 75
  u/s; no frame under 20 u/s anywhere.
- No frame-log gap in any take except one of 0.74 s in F05 (at t 901.04); no frame with `vanity` 1; `owned` 0 only in
  F03-1st (1043 frames).

By eye (heavy lane, 2026-11-25; strips in `_cmp/`, made with `tools/cmp_strip.py`, rows `vanilla`, `wea`, `diamove`,
`wea-diamove`): on all four legs of F13d and on the four pistol legs of F13dp the hips and legs are turned toward the line of
travel and the shoulders go part of the way; in `vanilla` the back stays square to the camera and the forward or backward run
plays along the camera's heading. The mod has no animation files: it is the same run cycle with `Bip01 NonAccum` turned
(`DiaMoveNVSE.log`). The turn builds up in about 0.1 to 0.15 s (`F13d_WA_start_4cfg.png`). With one key (F13, W to A) the
strafe is as in `vanilla`. F14, holstered view turn while standing: the body follows the camera as in `physics`, no free look.
While aiming the legs are outside the picture. Files: `F13d_*_body_4cfg.png`, `F13dp_pistol_*_body_4cfg.png`,
`F13dp_aim_*_4cfg.png`, `F13_W-to-A_van-dia.png`, `F14_holstered_viewturn_physics-dia.png`. Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`): taken in
both views, not looked at.

After closing (`qqq`, the known Enter "not in the foreground" error; game closed, MO2 closed by the driver of this
session): `CrashLogger.log` header only; `nvse.log` no error line; NVCombat "exit message 7: 52427 camera frames, 0 faults";
hand-backs: "view switch" at frames 12380 and 51562, "view switch, scope flag, Pip-Boy" at 51273, none during a take.
`falloutnv_error.log` 54 lines, none TurnRight/TurnLeft. Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal
their `*.before-diamove.txt` copies; the INI equals its shipped copy.

Not done: the legs while aiming (no clip shows them); the camera check (`chase`, `cam_z`); ExVanity (Z double tap); the
over-shoulder and head-turn parts of the mod; gamepad.

## Configuration `wea-diamove`: Enhanced Animations with DiaMoveNVSE Patched

2026-11-25, step 2 (light lane), configuration 13 (decision 2). `lab` with two survey mods switched on: "Enhanced Animations -
3rd Person Movement" 1.03a (as in `wea`) and "DiaMoveNVSE Patched" 1.0.1 (as in `diamove`; INI as shipped except
`enableController` false, set back after). "Enhanced Animations - Patch - 360 Movement" stays off. No plugins to register.
`DiaMoveNVSE.log` (copy `wea-diamove/DiaMoveNVSE.log`): patched, "enableECCompatible set to: 1", "EnableController set to: 0".
NVCombat chase distance 215 at start (as `vanilla`). Save 4 loaded by the user. Takes from one game process: F03a, F03b, F03c,
F03-1st, F13, F13d, F13dp, F14 (`--rec 37`), F15a, F15b, F05 (`--rec 23`), the handheld Pip-Boy in both views. No sprint, no
F16. Files: `reference/fnv/probe/move/wea-diamove/`. Tables: `python tools/move_report.py wea-diamove`.

Result by the tables: the same as `wea` in every number read.

- Steady speeds: walk 86.0, run 344.9 (holstered); 78.1, 320.2 (pistol); 70.2, 286.6 (rifle); first person 86.1, 337.4.
  Rise and fall 0.012 to 0.014 s, no stop slide except 15.1 units after the holstered run in F03a (`wea` run F03a: 5.0).
- Diagonals (F13d, F13dp): body heading equals the camera heading in every leg (135.0, 45.0, 225.0, 314.9); travel minus
  heading 42.9 to 44.9 forward and 135.2 to 135.4 backward (holstered), 43.4 to 44.9 and 135.0 to 135.1 (pistol); `wea` gives
  42.9 to 44.8 and 135.2 to 135.3. The body does not turn toward the direction of travel. Aiming diagonals 72.6 to 78.2 u/s.
- Direction changes (F13, F15a, F15b, F13dp aiming): lowest speed 281 (W to S), 299 (W to A), 300 (W to D); aiming 56 to 77
  u/s; no frame under 20 u/s anywhere.
- No frame with `vanity` 1; `owned` 0 only in F03-1st (1039 frames).

By eye (heavy lane, 2026-11-25; the fourth row of the same strips as in `diamove`): the same turn of hips and legs on all four
legs of F13d and the four pistol legs of F13dp, here with the Enhanced Animations run cycle; `wea` alone (second row) keeps the
back square to the camera as `vanilla` does. Handheld Pip-Boy (`pipboy_3rd_*`, `pipboy_1st_*`):
taken in both views, not looked at.

After closing (`qqq`, the known Enter "not in the foreground" error; game closed, MO2 closed): `CrashLogger.log` header only
(347 bytes); `nvse.log` no error line; NVCombat "exit message 7: 51478 camera frames, 0 faults"; hand-backs: "view switch" at
frames 12148 and 50368, "view switch, scope flag, Pip-Boy" at 50080, none during a take. `falloutnv_error.log` 89 lines, 23
"blend" lines, none TurnRight/TurnLeft. Settings back: `modlist.txt`, `plugins.txt`, `loadorder.txt` equal their
`*.before-wea-diamove.txt` copies (hash); the INI is back to `enableController=true`.

Not done: the legs while aiming; the camera check; ExVanity.

## Configuration `m0`: `vanilla` with NVCombat version 5, movement layer off (the probe run)

Heavy lane, 2026-11-25. `lab` as it is (the same mods as `vanilla`), NVCombat version 5 with `[Move] bEnable = 0`
and `[Debug] bLogMove = 1`, the 60 fps limit (median frame time 16.66 ms). Purpose: the probes P1 to P6 of
`docs/movement-design.md`; the answers are in its section "Probes of stage M0". No clip was recorded.

Files in `reference/fnv/probe/move/m0/`: `F03a`, `F13`, `F15a`, `M0x`, `M0y` (frames, actions, log, picture
before); `person-frames.csv` (the first 2,400 frames of the second start, with the walking person 00104F0A);
`check1-*` (the first start: the formula lines with pistol and rifle, and 40 s with `[Move] bEnable = 1`);
`session-NVCombat.log`, `session3-NVCombat.log` (the whole logs of the second and third start).
`python tools/move_probe.py <file>` prints the numbers.

Steady speeds, from `tools/move_probe.py` (median of the frame-to-frame speed, first and last 0.35 s left out):

| take | move | view | weapon | engine speed | pace | clip speed | measured u/s | measured / engine |
|---|---|---|---|---|---|---|---|---|
| F03a | walk forward | 3rd | holstered | 84.70 | 0.9965 | 85 | 88.4 | 1.043 |
| F03a | run forward | 3rd | holstered | 338.80 | 0.9598 | 353 | 352.5 | 1.040 |
| F13 | run backward | 3rd | holstered | 338.80 | 0.9598 | 353 | 303.5 | 0.896 |
| F13 | run left, right | 3rd | holstered | 338.80 | 0.9598 | 353 | 342.4, 343.0 | 1.011, 1.012 |
| F15a | run forward | 3rd | pistol out | 308.00 | 0.8725 | 353 | 319.0 | 1.036 |
| F15a | aim walk left, right, forward, backward | 3rd | pistol out | 77.00 | 0.9506 | 81 | 79.9, 84.0, 77.4, 83.0 | 1.038, 1.091, 1.006, 1.078 |
| M0x | run forward, left | 1st | holstered | 338.80 | 0.9598 | 353 | 343.4, 343.5 | 1.014 |
| check1, layer on | walk, run | 3rd | holstered | 119.00, 266.00 | 1.4000, 0.7535 | 85, 353 | 123.5, 277.5 | 1.038, 1.043 |
| check1, layer on | walk, run | 3rd | rifle out | 119.00, 266.00 | 1.4000, 0.7308 | 85, 364 | 122.4, 276.5 | 1.028, 1.039 |

The numbers of `vanilla` in the tables above stay the reference for the unchanged game; this run did not repeat
its rise, fall and stop columns.

After closing (three starts; the second was closed by the user from the pause menu, exit message 1): no crash,
`falloutnv_error.log` empty, `nvse.log` no error line, NVCombat 0 faults (11,054, 18,928 and 5,060 camera frames).
`lab` keeps version 5 with the layer off and `bLogMove = 1`.

## Configuration `m1`: `[Move]` on, Enhanced Movement at the design's values (step M1 measured)

2026-11-25, light lane (in an Opus 5.5 session), step 2 of the build order in `docs/movement-design.md`. `lab` as in
`m0` (NVCombat version 5, its camera on, 60 fps limit) with three changes, made while MO2 was closed:

- MO2's `NVCombat.ini`: `[Move] bEnable = 1` (`iActors` 1, `fWalkSpeed` 119, `fRunSpeed` 266, `iWeaponPenalty` 1
  unchanged), `[Debug] bLogMove = 1`.
- "Enhanced Movement" 1.43 and "Enhanced Movement INI" 1.41 switched on; `Enhanced Movement.esp` added at the end
  of `plugins.txt` and `loadorder.txt`.
- Six values of Enhanced Movement's INI changed from shipped: `iSprintSpeedBonus` 62, `bEnableDiaMove` 0,
  `bWeaponPenalty` 1, `bArmorPenalty` 1, `bCompanionSprint` 0, `iCost_AP` 0.

Copies of the files before and during: `m1/*.before-m1.*` and `m1/*.during-m1.*` (profile lists, Enhanced
Movement's INI as `settings.*`, `NVCombat.*.ini`). The game was started by script (`ModOrganizer.exe -p lab`,
Continue clicked by the driver); all takes ran in that one process, each from a fresh load of Save 4, with
`--walk caps --sprint-key 0xA0`: F03a, F03b, F03c, F03-1st, F03s1, F03s2, F03s3, F05. One extra take,
`sneakwalk`, is not in `MOVE_TAKES`: from where F05 ended, no load, WinDrive `raw` (sneak key, Caps Lock, W held
4 s), pistol out. `person-frames.csv` is the frame log from the load to the first take (2,363 rows), with a
walking person. Files: `reference/fnv/probe/move/m1/`. Tables: `python tools/move_report.py m1` (copy in
`m1/_report.txt`); engine speed, pace and the followed person: `python tools/move_probe.py <take>-frames.csv`.

Steady speeds against the engine's speed (`move_report.py`; the sneak walk by `move_probe.py`, median of 239
rows):

| move | take | view | weapon | engine speed | measured u/s | measured / engine |
|---|---|---|---|---|---|---|
| walk | F03a | 3rd | holstered | 119.00 | 124.2 | 1.044 |
| walk | F03b | 3rd | pistol out | 119.00 | 119.5 | 1.004 |
| walk | F03c | 3rd | rifle out | 119.00 | 123.7 | 1.039 |
| walk | F03-1st | 1st | holstered | 119.00 | 120.7 | 1.014 |
| run | F03a | 3rd | holstered | 266.00 | 276.3 | 1.039 |
| run | F03b | 3rd | pistol out | 266.00 | 274.2 | 1.031 |
| run | F03c | 3rd | rifle out | 266.00 | 276.1 | 1.038 |
| run | F03-1st | 1st | holstered | 266.00 | 269.5 | 1.013 |
| run before, after the sprint | F03s2, F03s3 | 3rd | holstered | 266.00 | 273.8, 272.6 | 1.029, 1.025 |
| sprint | F03s1 | 3rd | holstered | 430.92 | 441.7 | 1.025 |
| sprint after, before the run | F03s2, F03s3 | 3rd | holstered | 430.92 | 438.7, 435.7 | 1.018, 1.011 |
| sneak run | F05 | 3rd | holstered, pistol out | 151.62 | 153.9, 154.3 | 1.015, 1.018 |
| sneak walk | sneakwalk | 3rd | pistol out | 67.83 | 71.4 | 1.053 |

Result:

- Walk, run and sprint are inside 5 % of the starting values 119, 266 and 431 in every take: walk 119.5 to 124.2,
  run 269.5 to 276.3, sprint 435.7 to 441.7 u/s. A drawn pistol or rifle changes no speed. Sprint over run is
  1.60 (F03s1 against F03a). By the design's rule no INI value needs a trim.
- The engine's numbers in the frame log: `spd_walk` 119.000 and `spd_run` 266.000 in every row, standing too;
  `spd_run` 430.920 in exactly the sprint's rows (300 in F03s1, 181 in F03s2, 179 in F03s3) and 151.620 while
  sneaking; `spd_walk` 67.830 in the sneak walk. NVCombat's formula lines return 266.00 (151.62 sneaking) for
  weapon types -1, 3 and 5, holstered or drawn; no line has 430.92. The factor 1.62 is applied after the formula,
  by Enhanced Movement's perk, as the design reads it.
- Pace (`anim_mult`) and clip speed: walk 1.4000 (85), pistol walk 1.4691 (81), run 0.7535 (353), rifle run
  0.7308 (364), sprint 1.2418 (sprint clip 347), sneak run 0.9782 (155), sneak walk 1.1497 (59).
- Starts and stops as in `em`: rise 0.013 to 0.028 s, stop in one frame. Run to sprint in 0.017 s without a dip
  (lowest 275.5 u/s); sprint to run in 0.016 s, lowest 223.0 u/s (`em` at 80: 289.1). F03c's run row shows a
  fall of 0.084 s and 20.1 units: the speed went from 295 to 233 u/s over the last ten frames before the key
  release (still the run word: the rifle run's stride), then 0 in the first frame after it. Not a slow stop.
- People: the followed persons 00104F0A, 00104F03 and 00104C80 had `npc_spd_walk` 119.000 in every row in which
  they were followed (22,339 rows in the whole session), from the load on; their run speed was never calculated
  (0). 00104F0A walked at 119.8 u/s over a straight stretch after the load (`person-frames.csv`). How their walk
  looks is for the user's play test.
- Frame log: median frame time 16.66 to 16.67 ms. One gap: F05, 0.78 s at t 579.77 (frame 29211), inside the
  pistol's sneak leg; that leg's steady speed still came out. Cause not traced.

After closing (`qqq`, the known Enter error after the game had ended; MO2 ended with the game): CrashLogger
header only; `nvse.log` no error line (three "Fail" hits are command names); NVCombat "exit message 7: 67224
camera frames, 0 faults"; `falloutnv_error.log` 120 lines of the same kinds as in `em` (24 each of "No object
name at index 0 for sequence 'TurnRight'" and "'TurnLeft'"), no new kind. Copies: `m1/close-*.log`.

`lab` is left as during the takes, for the user's play test: `[Move] bEnable = 1`, `bLogMove = 1`, `bLog = 1`
(the frame log grows about 2.2 MB a minute), Enhanced Movement and its INI on with the six values above. To go
back: with MO2 closed, copy the `*.before-m1.*` files over the three profile lists, Enhanced Movement's INI and
NVCombat's INI.

Not done: a by-eye look at the clips (F03a, F03b, F03c, F03s1 to F03s3 have a clip and a contact sheet); a heavy
weapon, armor, a crippled leg; companions; F13 and the strafe pause (the check `em62`); the take without the
frame limit that ends each step (`MODLOG.md`, "Frame rate").

### `m1` review takes: people, a fight, minigun, armor (light lane, 2026-11-25, evening)

Same `lab` and process settings as `m1` above (`--walk caps --sprint-key 0xA0`, each take from a fresh load of Save 4,
nothing saved). New takes in `fnv_drive.py`: F17 (fight), F18a, F18s, F18t (minigun), F19a, F19s (armor). Files:
`reference/fnv/probe/move/m1/`; the review video `m1/review/M1_review.mp4` (109 s, 1920x1080, built by
`tools/review_video.py`). Numbers from `move_probe.py <take>-frames.csv`.

| take | what | engine speed | measured u/s | measured / engine |
|---|---|---|---|---|
| F16 (75 s, `--f16-pos -70850 3850 8375 270`) | settler 00104F0A walks | 119.00 | 119.0, 120.5 | 1.000, 1.013 |
| F17 | the same settler hostile (`startcombat player`), his run | 266.00 | 262.6 | 0.987 |
| F18a | minigun drawn, walk, run | 107.10, 239.40 | 104.6, 244.2 | 0.977, 1.020 |
| F18s | minigun drawn, sprint key held, Strength as in Save 4 | run only, 239.40 | 244.2 | 1.020 |
| F18t | minigun drawn, Strength 10, sprint | 387.83 | 399.5 | 1.030 |
| F19a | Metal Armor worn, walk, run | 101.15, 226.10 | 105.3, 233.7 | 1.041, 1.034 |
| F19s | Metal Armor worn, sprint | 366.28 | 373.9 | 1.021 |

- People: the settler's `npc_spd_walk` is 119.000 and `npc_spd_run` 266.000 in every row of F16 and F17 (F17 also has
  178.500 and 101.745 while he strafes and backs up, and 67.830 sneaking). His walk plays at pace 1.4000 on the 85 u/s
  clip, 1.4 times as fast as vanilla's 77 to 85 u/s walk. Whether it looks hurried is for the user.
- Fight: he ran, backed and strafed; run 262.6 u/s (pace 0.7308, rifle-run clip). The player stood.
- Minigun: engine speeds are 0.9 times the unarmed ones in walk, run and sprint (119, 266, 430.9 times 0.9). The
  engine's big-gun penalty (`iWeaponPenalty` 1) is kept as expected. With Strength as in Save 4 the sprint does not
  start at all: Enhanced Movement's `bStrengthRequirements` 1 (the minigun needs more Strength). With Strength 10
  it sprints at 0.9 times 430.9.
- Armor: the first F19 takes were void. `ArmorPowerT51b` (000A6F77) needs Power Armor Training ("Power armor training
  is required to equip this item"), nothing was worn, speeds were unchanged (275.0, 441.4); `_pre` pictures
  showed it. Redone with `ArmorMetal` (0003307F, heavy, no perk): walk, run and sprint are all 0.85 times the
  unarmored values (101.15, 226.10, 366.28). `bArmorPenalty` 1 works and slows the sprint like the run. Power
  armor itself is not measured.
- Feet (`F03a_feet.png`, `F03s1_feet.png`, close-ups from behind, 0.1 s apart): no visible sliding at walk pace
  1.40 or sprint pace 1.24; the strides look even. From behind this is a weak test of sliding, so it stays for the
  user's eye.
- Console: `<ref>.command` does not parse under Improved Console; use `prid <ref>`, then the command.
- Close: exit message 7, 69,772 camera frames, 0 faults. The last `qqq` Enter failed because the window was not in
  front (the known error). `lab` is unchanged.

## Configuration `m2-check`: `[Weight]` on, the heavy lane's first look at step M2

2026-11-25, night, heavy lane, right after plugin version 6 was built. `lab` as in `m1` with NVCombat version 6
and `[Weight] bEnable = 1` at the start values of `docs/movement-design.md`, "M2". Not the measured
configuration: the light lane takes the full set as `m2`. Two game processes, each take from a load of Save 4,
`--walk caps --sprint-key 0xA0`.

- Folder `reference/fnv/probe/move/m2-check/`: F03a and F03s1 (recorded, with a sheet; from the final build,
  `fGaitSwitchStart` 0, `fGaitSwitchStop` 150); F03s3, M0y, F15b, F03-1st, F13 (`--rec 0`, from the first build
  of the night, which had one gait switch value, off). `_report.txt` is `move_report.py m2-check`. Close logs
  of the second process: `close-*`.
- Folder `m2-gait/`: F03a and F03s1 recorded with the first build's gait switch at 150 (start and stop).
- `F03a_feet.png` in both folders: the run's start and stop, one frame every 0.1 s.

Stops, from `mv_v` and the position (first row with `mv_state` 5 to the row the stop ends):

| take | from u/s | kept direction for s | units after the key release | `mv_v` 90 to 10 % in s | units after 90 % | word passed on |
|---|---|---|---|---|---|---|
| F03a walk | 119 | 0.216 | 16.5 | 0.183 | 12.4 | 0x0141 |
| F03a run | 266 | 0.516 | 76.8 | 0.450 | 60.9 | 0x0241, then 0x0141 under 150 u/s |
| F03s1 sprint | 431 | 0.533 | 124.9 | 0.433 | 96.6 | 0x0241, then 0x0141 |
| F03-1st walk | 119 | 0.216 | 15.2 | 0.183 | 11.4 | 0x0141 |
| F03-1st run | 266 | 0.516 | 76.3 | 0.433 | 59.1 | 0x0241 |
| F15b run, twice | 266 | 0.516 | 79.1, 78.3 | 0.450, 0.433 | 61.9, 61.5 | 0x0241 |
| F15b aim walk (S) | 82 | 0.133 | 6.9 | 0.100 | 4.1 | 0x0142 |
| F13 run backward | 266 | 0.516 | 65.0 | 0.450 | 50.6 | 0x0242 |
| F13 run left, right | 266 | 0.516 | 76.3, 76.3 | 0.433 | 59.0, 59.0 | 0x0244, 0x0248 |

Starts and the rest, from `move_report.py` (rise is 10 to 90 % of the measured speed):

- Run from standing: rise 0.403 to 0.459 s in eight starts; walk 0.208 to 0.254 s. `mv_v` goes from 0 to 266 in
  0.55 s. Steady speeds as in `m1`: walk 120.7 to 123.5, run 266.0 to 277.4.
- Sprint from standing (F03s1, F03s3): Enhanced Movement's 430.92 arrives one frame after the keys; `mv_v`
  passes 266 after 1.05 s and reaches 430.92 after 2.68 s. Sprint key released: back at 266 in 0.35 s.
- Rifle aim (F15b): aim walk 84.2 to 91.1 u/s in the four directions (`mv_w` 82.1). Aim during a run: 90 % of
  the change after 0.386 s, with the walk clip at pace 3.04 falling to 0.97; aim released: 0.469 s.
- Jumps (M0y): `mv_state` 6 from the take-off frame to the landing. W pressed in the air after a standing jump:
  no travel in the air, then the run at 266 from the landing frame, no start. W released in the air: the
  travel stops in the air, the character lands standing. S for W in the air: the reverse in the air, then a
  backward run at 266 and a stop that keeps 0x0242.
- F13: every change of direction without a pause is one frame, at the full speed, as in `m1`.
- Single frames with the controller's state 2 (bumps) during a start, a stop and a sprint start changed
  nothing. One air of four frames in F13 gave one row with `mv_state` 6 while running steady.
- The measured speed over `mv_v`: 0.85 to 1.2 through starts and stops, 1.3 to 1.4 in the last two frames of
  a stop.
- With the gait switch at 150 for the start (`m2-gait`): the walk word until `mv_v` passes 150, pace 0.10 to
  1.50, then the run clip at 0.43. Enhanced Movement's 430.92 came 0.3 s after the keys, with the run word.
- `move_report.py` gives the run's stop as fall 0.548 to 0.562 s and 88.6 to 93.0 units, and the sprint's rise
  as 1.9 s: it follows the measured speed, which swings with the stride. Use the table above for stops.
- Close: 36,510 and 9,927 camera frames, 0 faults, no crash, `nvse.log` no error line.

Not done: a fight, people, the minigun and armor, sneaking, the pistol's aim, the take without the frame limit.

## Configuration `m2`: `[Weight]` on, the full set of takes and the review video

2026-11-25, night, light lane. `lab` as left by the heavy lane (NVCombat version 6, `[Weight] bEnable = 1` at the
start values, `fGaitSwitchStart` 0, `fGaitSwitchStop` 150, Enhanced Movement as in `m1`). One game process, started
by script (the last save loaded by itself), every take from a fresh load of Save 4, `--walk caps --sprint-key 0xA0`.
Files: `reference/fnv/probe/move/m2/` (F03a, F03b, F03c, F03-1st, F03s1, F03s2, F03s3, F13, F15a, F15b, F05, M0y;
all but F05 have a clip), variants `m2-nostep/`, `m2-startstep/`, `m2-decel/`, review video
`m2/review/M2_review.mp4` (79 s, 1920x1080, no sound, built by `tools/review_video_m2.py`). Tables: `python
tools/m2_table.py <take>-frames.csv` (new: stops from the first row with `mv_state` 5, starts from `mv_w`, both read
from `mv_v` and the position); `move_report.py m2` is in `m2/_report.txt` (its fall and stop columns start before the
key release; use `m2_table.py`).

| Item | Start value | Measured (this set) |
|---|---|---|
| Run from standing, 10 to 90 % | 0.45 s | 0.433 s, 58 to 61 units (twelve starts, 0.433 to 0.434) |
| Walk from standing | | 0.200 s, 11.5 to 12.4 units |
| Stop from a run, 90 to 10 % | 0.45 s | 0.433 to 0.450 s; 57 to 62 units; 0.50 s and 69 to 74 units to the end of the kept direction |
| Stop from a walk | | 0.183 s, 11 to 12 units; 0.20 s and 13 to 14 units to the end |
| Stop from a sprint | 0.45 s | 0.433 s, 94 units; 0.517 s and 117 units to the end |
| Sprint from standing | 1.1 s, 2.5 s | 266 u/s after 1.07 s, 90 % after 2.27 s, full 430.9 after 2.68 s |
| Sprint to run (`fDecel` 473) | | 0.33 s to 270 u/s |
| Sneak run (F05) | | start 0.267 s, 20 units; stop 0.417 s, 37 to 38 units |
| Rifle aim, walk start and stop | 82 u/s | start 0.15 s, stop 0.10 s and 4 units |
| Aim during a run (`fDecel` 473) | | 0.35 s to 90 u/s |
| First person | the same | run 0.434 s; stop 0.433 s and 57 units |
| Run, stop, with pistol or rifle drawn | | the same within 0.02 s (rifle stop 57 units, pistol 61) |
| Direction changes without a pause (F13) | one frame | as before; the three stops 0.433 s, 50 (backward), 60, 60 units |

- Variants (INI read while the game runs, set back after; the INI is as before the variants):
  - `fGaitSwitchStop` 0 (`m2-nostep`): the numbers of the stop do not change (run 0.433 s, 61 units; sprint 0.450 s,
    93 units). It changes which clip plays at the end; for the user's eye.
  - `fGaitSwitchStart` 150 (`m2-startstep`): the run's start is the same (0.433 to 0.450 s); the sprint reaches
    266 u/s after 0.78 s against 1.07 s, 90 % after 1.98 s against 2.27 s, full after 2.40 s against 2.68 s.
    The heavy lane's first look had Enhanced Movement start its sprint 0.3 s late at 150; here the sprint is earlier
    in the frame log. Not understood, see the clip.
  - `fDecel` 1400 (`m2-decel`): aim during a run reaches 90 u/s in 0.12 s (473: 0.35 s); sprint to run reaches 270
    u/s in 0.10 s (0.33 s). Stops and starts unchanged.
- Jumps (M0y): as in `m2-check`: a jump skips the start; stops after a run with jumps 0.43 to 0.45 s (50 to 62 units).
- Frame log: median frame time 16.7 ms, largest gap 0.040 s (M0y, F13), none over it. No take has a hole.
- Close: `qqq` (the known Enter error, the window was not in front), game and MO2 gone after 12 s. NVCombat "exit
  message 7: 90817 camera frames, 0 faults"; CrashLogger header only; `nvse.log` no error line (three "Fail" hits are
  command names); `falloutnv_error.log` 168 lines. Copies: `m2/close-*.log`.
- `lab` is left as built (INI as before the variants, version 6, `[Weight]` on). Not done: the take without the
  frame limit; a fight, people and armor with `[Weight]`; the feet and the clips by Claude's own eye (the review video
  is for the user).
