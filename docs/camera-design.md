# Camera plugin design (first slice, step 2)

Decided 2026-11-23, heavy lane; aim framing and five smaller items decided the same day in a second
heavy session ("Aim framing", "Other decisions"); four items left by the light lane's step 3 decided in
a third heavy session ("Decisions after step 3"). Replace this file when the design changes; do not
append.
Updated the same day after the plugin was written and first run in the game (stage 0): what that
run checked is under "Probe results" and marked "checked here" in "Engine facts used".
Changed 2026-11-26 (heavy lane, after port step S2 in the FNV Wild Card list and the user's verdict
on it): the third-person FOV is 90, the rest distance 179, and the zoom factors are raised so the aim
FOVs stay as they were ("Rest camera", "FOV"); "Shoulder swap" is new, built that night in plugin
version 8 and not yet run in the game. Version 8's built-in values and design ranges are the FOV 90
camera's. Mafia's framing
is no longer a target: the user's eye decides (`docs/wildcard-port.md`, decision 12, step S2b). In
the sections not changed that day (the first and third person rule, the probes, the sweep, the
decisions after step 3) "65" is the rest FOV of that time and the measured numbers are `lab`'s.
Changed 2026-11-27 (heavy lane, two sessions): "Power armor" is new (plugin version 9, run in the game
that night), and "Where a shot goes" is new (how the engine aims a shot, the fault of version 9's take,
plugin version 10, run in the game that night: every shot on the crosshair with the limit at 60).
Changed 2026-11-29 (heavy lane): "Sneak walk at aim" is new (P3's repair, plugin version 16, run in the
game that afternoon), and "Dynamic camera" is new (designed that afternoon; built late that evening as
plugin version 17, with an aim side for every body, and not yet run in the game: "The build" at the
section's end). "Engine facts used" has a new row, "The look heading of a frame".
Changed 2026-11-29 (night, heavy lane, after version 17's take and the user's verdict): "The view key and the
chase distance" and "Aim height" are new (the two repairs of plugin version 18, built that night, not yet run
in the game); "Dynamic camera" ends with the table against the pictures; "Engine facts used" has a new row,
"The view key".
Inputs: `reference/mafia-de-measurements.md` (targets), `reference/fnv-measurements.md` (survey),
`MODLOG.md` ("First slice", "Frame rate", "How we know it works"), and the sources listed under
"Sources read". Lines marked (Claude) are choices without a reference measurement and are open to
change. Numbers marked "start" are tuned by the light lane inside the given range.

## Decision

The plugin owns the third-person camera during play. Advanced 3rd Person Camera (A3PC) and Modern
Camera are not used and are not dependencies.

"Owns" means: the plugin sets where the camera rests (side, height, distance), the third-person
field of view, and the whole aim camera (forward move, FOV, timing). The engine's own chase camera
stays underneath and keeps what it already does: wall collision of the rest camera, camera
rotation from the mouse, the switch between first and third person, the vanity camera, dialogue,
VATS and the kill camera, sitting, knockout and death, the Pip-Boy, scopes. In those states the
plugin does nothing.

Why, from the evidence:

1. The aim camera is the missing part and no mod has it (survey). It needs position, FOV and
   timing on one curve. The FOV has to replace the engine's own aim zoom. Modern Camera edits the
   same value at the same call (it multiplies whatever passes by its own FOV / the player's FOV),
   so two plugins would rewrite one number in an order set by load order.
2. What the two mods give is small. A3PC, read from its scripts, writes six game settings every
   frame from a script (`fOverShoulderPosX`, `fOverShoulderPosZ`, `fChaseCameraMax`,
   `fVanityModeWheelMin`, `fVanityModeWheelMax`, `fVanityModeForceDefault`) and scrolls the wheel
   one notch so the engine takes the new distance. Modern Camera's part in the passing
   configuration is one FOV number. The plugin can write the same settings itself.
3. A3PC cannot do the aim position: its INI clamps the depth to 100 to 300 units and the aim
   camera sits about 55 units behind the head. It reads its INI only at game start. It moves the
   camera on draw and holster (measured: 0.7 to 2.4 % size change over 10 to 20 frames); Mafia's
   camera keeps one distance in all three states (the jacket hem stays at the same height).
4. Later features need the camera: free look and movement (3), slow motion (5, which clock the
   camera follows), cover (7), recoil and hit reactions (8). Each would otherwise be negotiated
   with two other mods, one of them updated on 2026-11-09.
5. Players need one plugin and one INI instead of three mods with three INIs that must agree.

What is lost: Modern Camera's eased first/third switch, dialogue and Pip-Boy glides, inertia,
breathing and drift. None is in `SPEC.md`. Mafia's camera lag while moving is not measured yet
(clip M03); if it is wanted, it is built in feature 3 from that measurement. Running Modern Camera
or A3PC next to the plugin is unsupported.

Not decided here: whether the character turns with the camera at rest (in FNV it does, in Mafia it
does not when unarmed). That is movement, feature 3, after clip M11 and a look at Modern AAA Turn
In Place. The plugin reads the camera node's rotation, never the player's heading, so a later free
look does not break the aim camera.

## Rest camera

One rest position for holstered and drawn. Reason: Mafia's camera distance is the same unarmed,
with the pistol and with the rifle; the head sits lower with a weapon because of the stance. The
survey's passing configuration used a second, farther position for a drawn weapon to stand in for
that stance; the single position below is predicted to pass the same items.

| Setting | Value | Range | Engine value written |
|---|---|---|---|
| Side (+ right) | 38 | 34 to 66 | `fOverShoulderPosX` |
| Height | -15 | -23 to -11 | `fOverShoulderPosZ` |
| Distance | 179 | 160 to 215 | chase distance, see below |
| Third-person FOV | 90 | fixed (the user, 2026-11-26) | world FOV at the camera calls, see "FOV" |

Until 2026-11-26 the values were 38 / -15 / 215 at FOV 65, Mafia's framing (shoulders 181 px in a
1600x900 picture, the head 167 px left of the centre). The user saw that picture next to the Wild
Card list's own camera (A3PC at 63 / -21 / 179, FOV 90; `reference/wildcard/s2/fov_65_vs_90.png`)
and chose 90: "90 clearly looks better", "65 looks bad". In port step S2b (2026-11-26) the user
saw stills of 38 / -15, 50 / -20 and 63 / -21, each at 179 with both aims, and a clip, and picked
38 / -15 / 179 (`MODLOG.md`, Log; `reference/wildcard/s2b/sheet1_camera.png`). At 63 / -21 the
stills showed the head outside both aim pictures, as estimated below. Why these values were
proposed (Claude):

- 179 is the distance of the picture the user chose. The character's size on screen is in
  proportion to 1 / (distance x tan(FOV / 2)): 0.77 of the 65 design's at 179, 0.64 at 215. (The
  suit's height in the two pictures gives 0.80 for 179: 185 px against 232 in halves 540 high.)
- Side and height stay because the aim camera only moves forward: they are the aim's side and
  height too, and the aim picture the user accepted in S2 was made with 38 and -15 ("FOV").
- The character's place left of the centre, in a picture 1600 wide, is 800 x side / (distance x
  tan(FOV / 2) x 4 / 3) px. Checked on the two pictures by the suit's colour: 166 computed for 38 /
  215 / 65 and 164 measured, 211 for 63 / 179 / 90 and 209 measured. For 38 / 179 / 90 it gives 127,
  for 50 / 179 / 90 168.
- The largest side at which the head still shows at full aim is tied to the aim FOV. Estimate from
  the sweep of 2026-11-23 (head about 65 units ahead of the camera at `fDistance` 45, its right edge
  7 degrees from its centre): the right edge is 23 degrees off the view axis at side 38, 31 at 50,
  37 at 63. Half the picture is 32 degrees with the pistol's aim FOV 50.2 and 26 with the rifle's
  40.4. So at side 63 the head is outside the aim picture with both weapons.

Distance: write the chase distance global and narrow the wheel range to it, the way A3PC does:
`fVanityModeWheelMax` = D, `fVanityModeWheelMin` = D - 1, `fVanityModeForceDefault` = D,
`fChaseCameraMax` >= D. Never set min equal to max: Modern Camera's notes record that this made the
engine's camera a non-number. Checked in the game (probe question 4): the engine takes a written
chase distance in the same frame and keeps it, so A3PC's wheel notch is not needed.

Where the engine puts the camera (checked in the game): chase distance behind the player's
position (not behind the eye), `fOverShoulderPosX` to the right, eye height plus
`fOverShoulderPosZ` up. The first-person eye is 3.74 units behind the position, so b, the distance
behind the eye, is the chase distance minus 3.74. Measured at the test spot: at chase distance
53.15 the camera sat 53.15 behind the position; at 215 it sat 211.4 behind (b 207.6) and 39.1
instead of 40 to the side. The 1.7 % shortfall at 215 is not explained (something behind the
player, or the engine's own margin); check it at a second spot.

The plugin writes the settings in every camera frame in which it finds another value. The chase
distance itself is written only while the plugin owns the camera, so the view switch, the vanity
camera and the seated camera keep the engine's own distance (the idle vanity camera sets the chase
distance to `fVanityModeForceDefault`). It restores nothing on exit: game settings changed in
memory are not stored in saves.

Mouse wheel: the distance is fixed, so the wheel must not change it or switch the view. Ship a
Stewie's Tweaks fragment (`nvse\plugins\tweaks\inis\NVCombat_Tweaks.ini`) with
`bNoScrollwheelPOVChange = 1` and, under `[Scrollwheel POV]`, `bDisableFirstToThird = 1`,
`bDisableThirdToFirst = 1`. This is the fragment A3PC ships; the survey saw no wheel effect with
it. The view key (F) keeps switching views.

Because the engine places the rest camera from these settings, its own collision keeps the rest
camera out of walls, and the engine's view switch starts and ends at the right place.

## Aim camera

### Signal

Aim is on from the frame the engine starts aiming to the frame it stops, in third person, with a
drawn weapon of a gun class (table below). Source: the engine's own aim state, chosen by probe
question 1 from two candidates: the high process flag at +0x228 (`isAiming`), or JIP's test
(`ironSightNode` at player+0xE34 set and weapon out). Fallback, proven in Modern Camera: the world
FOV the engine passes drops below `fDefaultWorldFOV` (on), then rises again (off).

Checked in the game (probe question 1, pistol, two aim cycles): both candidates and the fallback
turn on in the frame the engine's FOV first leaves 75 and off in the frame it first turns back.
The plugin uses the process flag (`[Aim] iSignal = 0`; 1 and 2 select the other two). The process
virtual `GetIsAiming` reads that same byte.

Scoped weapons: a built-in scope is weapon flag 0x4 without flags2 0x2000; such a weapon has no aim
camera. With 0x2000 the scope comes from a weapon mod (the 9mm Pistol carries both flags with no
scope attached) and the weapon keeps its aim camera; when the mod is attached the engine cuts to
its scope view (player+0x64F), and that state is handed back to the engine whole. Melee and thrown
weapons have no aim camera.

### Transition

One state variable u in [0, 1]. While aim is on, u rises at 1 / `fInTime`; while off, it falls at
1 / `fOutTime`. The aim weight is a = smoothstep(u) = u * u * (3 - 2u). Position and FOV both
depend only on a.

| Setting | Value | From |
|---|---|---|
| `fInTime` | 0.154 s | Mafia fitted length 9.0 to 9.5 frames; gives 5.63 frames 10 to 90 % (target 5.6 +- 1) |
| `fOutTime` | 0.275 s | Mafia fitted length 16.25 to 16.5 frames; gives 10.04 frames (target 10.1 +- 1) |

- A full aim-in or aim-out is an exact smoothstep. The same times for every weapon, as in Mafia.
- Released halfway, u turns back from where it is; the way back takes u * `fOutTime`. (Claude)
  Mafia's behaviour on an interrupted aim is not measured.
- The transition starts in the frame the signal changes (Mafia: the picture changes in the frame
  the camera starts).
- Clock: real time. Each camera frame adds the time since the last camera frame, capped at 0.1 s,
  and adds nothing while the game's own frame time is zero (pause, menus). Game time is read too
  and logged, not used: which clock the camera follows under slow motion is feature 5's decision
  (`MODLOG.md`, "Frame rate").

### Position

The camera moves forward along its own view axis and nowhere else. After the engine's last write
of the camera node in the frame:

    b = how far the engine's camera is behind the eye point, measured along the view axis
    advance = a * max(0, b - fAimDistance)
    camera position += view direction * advance

- `fAimDistance` (`[Aim] fDistance`): 45 units (0.64 m) behind the eye point, chosen by the sweep of
  2026-11-23 (`MODLOG.md`, light-lane entry "aim framing sweep"). Range 25 to 70; the first design
  had a start of 54 and a range of 45 to 70 (see "Aim framing" below). The code's own default was
  54 until version 7 and is 45 since version 8; it applies only when the key is missing from the
  INI. The stub test still plays 54 and names it in its INI. Derived
  from Mafia: the camera closes from about 2.4 m to 0.6 to 0.95 m (42 to 66 units).
- No side or height change while aiming. Mafia's camera does not move sideways by a measurable
  amount (4 px, about 8 cm at the facade). It also keeps the aim line: the moved camera looks down
  the same line as the engine's camera, so the reticle, the crosshair target and the bullet's path
  do not depend on which of the two positions other code reads. A side trim would shift that line
  and is not allowed until the bullet's start is known to follow the camera node. Since version 9 the
  side does change at aim for a large body ("Power armor"), and since version 16 the height changes at
  aim in the sneak walk ("Sneak walk at aim"); both go through the engine's own settings, so the engine's
  camera and the moved camera still share one line. What is known since 2026-11-27 ("Where a
  shot goes"): the bullet does not start at the camera. It starts at the weapon and the engine turns
  it toward the point the camera's line ends on, within a limit; version 10 raises that limit.
- Walls: the engine has already pulled its rest camera in where a wall is behind the player; b is
  then smaller, the advance shrinks with it, and it is zero once the engine's camera is closer
  than `fAimDistance`. The camera never passes the eye point. The engine's chase distance is not
  changed while aiming, so the engine's own reactions to a close camera do not start, and the
  camera returns to exactly the rest position. Checked in the game with the back against a wall
  (2026-11-23): b was 12.1, the advance 0, and the engine did not draw the player's body, so the
  picture is the view from the head, at rest and aiming. The engine alone does the same. Accepted;
  see "Decisions after step 3".
- Eye point: chosen by probe question 3 (player+0xDD4 if it is kept current in third person;
  otherwise the player's position plus the first-person eye offset, turned by the heading). An
  error in the eye point shifts the aim distance by the same amount; level, that is a few units.
  Checked so far: the first-person camera sits at (0, -3.74, 118.0) from the player's position
  (right, forward, up; standing), and in third person, standing still, player+0xDD4 held that same
  point. Whether it follows while moving and sneaking is not checked. Until it is, the plugin uses
  the position plus the offset it reads whenever first person is shown (`[Aim] iEyeSource = 1`,
  start value (0, -3.74, 118); 0 selects player+0xDD4).

### Aim framing (decided 2026-11-23, second heavy session)

The first prediction (both framing rows pass at 54.6 to 57.7 units) failed. Measured at
`fAimDistance` 56, pistol, full aim (`reference/fnv/probe/byeye2/33-aim.png`, read by eye to about
10 px; the INI and the log say 56, the light handoff's "54" is a slip): head top y 155 with the
whole head on screen (left edge of the hair x 140), rightmost point of the head x 395, muzzle
(515, 420). Targets: 207 +- 27 where the cap meets the left edge, 247 +- 48. Hunting Rifle at 56
(`10-rifle-aim.png`): head top about 76, rightmost about 360 (Mafia rifle: 170 at the edge, 235).

What the readings say (estimates from one frame each, not measured in the game): the camera layer
does what the design says (b_dd4 206.1, forward move 148.5, camera 56 behind `dd4` in the CSV).
The head is about 250 px wide, which puts it about 75 to 95 units from the camera, so in FNV's aim
pose the third-person head sits well in front of the first-person eye point (`dd4`); the design
assumed the two coincide. Seen from the camera, the head keeps about the side and height offset it
has at rest; only the distance changes. In Mafia the head also drops toward the camera axis while
aiming (its height says 2.6 times closer, its side position 3.9 times).

Decision:

1. The side and size difference is closed with `fAimDistance`, below the old range. Rough estimate:
   the pistol's head reaches x 295 at about 39 units and x 247 at about 31 to 37. Range now 25 to
   70; the light lane picks the value with the sweep in "Build order".
2. The height difference is not closed with the camera. Mafia's camera keeps the aim line (no
   measurable side or height move), and a height trim in FNV would shift the bullet's path unless
   the bullet starts from the moved camera node, which is not known. If the head-top row fails at
   the chosen distance, the remainder is recorded as FNV's aim pose (head held higher than Mafia's)
   and goes to feature 3 (the aim animation). No height or side trim is added.
3. One distance for both weapon classes, as in Mafia. The rifle readings are information, unless
   the rifle's head or weapon is cut by the near plane at the pistol's value; then the light lane
   stops and hands back.

### FOV

    zoom(a) = Z ^ a                      Z = the weapon class's zoom factor
    FOV(a)  = 2 * atan(tan(restFOV / 2) / zoom(a))

The zoom grows geometrically with a, because the oracle measures progress on the logarithm of
picture size; a full transition then measures as a plain smoothstep. Against a FOV that changes
linearly in degrees the difference is at most 3 % of the way at mid-transition, below what Mafia's
curves can tell apart.

| Weapon type (`eWeaponType`) | Class | Z | Aim FOV (engine number, rest 90) |
|---|---|---|---|
| 3 one-hand pistol, 4 one-hand energy pistol | pistol | 2.135 | 50.20 |
| 5 rifle, 6 automatic, 7 energy rifle | rifle | 2.716 | 40.43 |
| 8 two-hand handle, 9 launcher | rifle (Claude: not measured in Mafia) | 2.716 | 40.43 |
| 0 to 2 melee, 10 to 13 thrown and mines | none | | |

- Z since 2026-11-26 (proposed by Claude, picked by the user in port step S2b from stills of
  2.135 / 2.716, 1.73 / 2.41 and 1.36 / 1.73 at rest 90): the aim FOVs stay 50.20 and 40.43, the
  ones the user played and accepted in S2, so Z is the old factor times tan(45) / tan(32.5) =
  1.5697. With the old factors the aim would be 72.65 and 60.06 from 90: a target 0.64 times as
  large as in S2, and smaller than in first person, where the two test weapons' sights give 60 and
  45. The picture now grows 2.1 and 2.7 times in `fInTime` where it grew 1.36 and 1.73; the user
  saw it in S2b's clip and kept `fInTime` 0.154. Measured in S2b: every aim reaches `u` 1 in 0.14
  to 0.15 s, `fov_out` 50.20 and 40.43.
- At rest 65 the factors were 1.36 and 1.73, Mafia's (below).
- The weapon's own sight FOV is ignored in third person. Mafia has one value per class; per-weapon
  values would each need a reference measurement. (Claude)
- The engine's aim zoom is the weapon's sight FOV: the measured factors 1.2044 and 1.8520 at 75
  equal sight FOV 65 (9mm Pistol) and 45 (Varmint Rifle) to four digits (computed 1.2045, 1.8525).
  The plugin discards that zoom while it owns the camera: from the frame the aim signal turns on
  until the engine's value is back at `fDefaultWorldFOV` (or one second after the signal went
  off). A tap on aim therefore does not show the rest of the engine's zoom once the plugin's own
  way back has ended. (Claude) The engine's zoom is linear: 75 to 65 in 0.08 s with the pistol, the
  same time back (checked in the game).
- Z comes from clip M10, a turn made while aiming (2026-11-24; `reference/mafia-de-measurements.md`,
  "Aim field of view"): 64.0 degrees horizontal with the pistol and 52.3 with the rifle, against
  80.7 at rest. Uncertainty about 0.02 in Z. Until then Z was 1.41 and 1.78, the growth of M02's
  far street, which also held 3 to 4 % from Mafia's forward move. At the test spot the far scenery
  is mountains, which the forward move does not enlarge, so there the FOV alone gives the factor
  and the pass item is "far scenery grows by 1.36 / 1.73". The INI in `lab` and the template hold
  the new values; the defaults in `src/config.h` are still 1.41 and 1.78 and apply only when the
  keys are missing. Not run in the game yet (`MODLOG.md`, "Check of the aim zoom").
- Near scenery will grow about 1.11 times more than far scenery at the test spot (store front
  1300 units ahead of the player, forward move about 150). Mafia's 1.06 is information, not a
  pass item; the two scenes' distances differ.

Outside aim, in third person, the engine's value passes with its ratio kept: out = engine value *
restFOV / `fDefaultWorldFOV`. So zooms the plugin does not own keep working around the rest FOV.

First and third person (rule of plugin version 3, 2026-11-23, with the Pip-Boy part changed in
version 4 on 2026-11-24; Claude; Mafia has no first person).
In first person the engine's value passes unchanged: 75, or the engine's own zoom (a talk, the
sights). In third person the rest FOV applies. Between the two:

- The view key. The engine moves its camera between the eye and the chase distance, about 70
  units per frame at 60 fps (68 to 74 measured), and its two view flags (+0x64A, +0x64C) differ
  for exactly the frames of that move: 3 frames at chase distance 215, 1 frame at 53, the value a
  load leaves. The FOV weight in those frames is the camera's distance behind the eye in the
  frame before, divided by the chase distance (`cam::TravelWeight`), through the same smoothstep.
  In the frame the flags agree again the weight jumps to its target. So the FOV changes during
  the engine's move and no longer: every first-person frame has the engine's value, every
  third-person frame at rest has 65, and the result does not depend on the frame rate. The FOV is
  one frame behind the camera, because the camera's position is known only after the frame's FOV
  call.
- Where the engine cuts, the weight jumps: the scope flag, the dialogue menu, both flags changed
  in one frame (a load, a talk's start), the end of VATS.
- The Pip-Boy (rule of plugin version 4, 2026-11-24). It raises the scope flag too, and the engine
  cuts both ways: at the opening and at the closing the two view flags differ for one frame, and
  in that frame the picture is third person (the camera was 211.25 behind the eye in the opening
  frame and 207.98 in the closing frame; `reference/fnv/probe/viewkey3/item4-rows.txt`). So a
  frame in which the flags differ while the Pip-Boy mode is not 0, or was not 0 in the frame
  before, has the third-person weight; the frames between have the engine's value. Version 3
  jumped to the engine's value one frame early at the opening (one third-person frame at 75, the
  picture 0.83 times its size) and faded for 0.2 s after the closing (11 third-person frames
  between 74.8 and 65.2). `fSwitchFovTime` no longer acts near the Pip-Boy. Replayed over the
  recorded log: the four cut frames get 65 and no owned frame differs from the rest value. Not
  run in the game; not on record without the frame limit.
- In VATS the engine's value passes unchanged whichever view flag is set.

Version 2 faded over 0.2 s from the key press and jumped when third person came less than 0.05 s
after it. At 60 fps the engine's 3 frames take 0.0497 to 0.0502 s, so the jump happened by
chance, and after a switch to first person the FOV kept changing for 9 first-person frames.
`tools/replay_view_rule.py` runs the rule (version 4 since 2026-11-24) over a recorded frame log; over the three
logs with view switches (`ecmeet/part1`, `ecmeet/part3`, `stage2-20261123`) no first-person frame
differs from the engine's value and no owned frame differs from the rest value.

The value is replaced at the engine's call in `UpdateCamera` and at every later call in the frame
that passes the same engine value to the world scene graph (the engine sets the world FOV again
later in the frame). During each passed-on call the plugin puts its value into player+0x670 and
restores it after, because JohnnyGuitar accepts a camera projection only when its FOV equals that
field (Modern Camera 2.0.2's fix). Checked in the game (probe question 5, rest FOV passed, 5486
frames with one aim cycle): the scene camera's FOV at the end of the frame was the plugin's value
in every frame; the calls at 0x86EB8B and 0x872B6B pass the engine's value to the world scene
graph in every frame and got the plugin's value; no call passed another value; player+0x670 held
the engine's value in every frame.

Mouse: the engine scales third-person turn speed with the FOV (measured: per count times FOV /
75). With the aim FOV the mouse will turn 0.67 (pistol) and 0.54 (rifle) times as fast as at 75.
Measure it after the build and record it; Mafia's value is not measured. At rest 90 the mouse turns
1.2 times as fast as at 75 and 1.38 times as fast as at 65; the Wild Card list's own third person
(A3PC at FOV 90) had the same speed.

## Shoulder swap (designed 2026-11-26, built the same night in plugin version 8, run in port step S3b on 2026-11-27, switched off that day)

State: off. The copy's INI and the INI template hold `iSwapKey = 0` since 2026-11-27 (the user's verdict
and the decision are at the end of this section). The code stays in the DLL.

The user wants it only if it is cheap and makes no conflict (port step S2). A3PC had it on X.

- `[Camera] iSwapKey`: a DirectInput scan code as the list's INIs use them, start 45 (X); 0 switches
  the key off. Codes from 0x80 up are the extended keys; mouse buttons are not read. `fSwapTime` 0.25
  s (Claude).
- The key is read once per camera frame (`GetAsyncKeyState`, after `MapVirtualKey` from the scan
  code, so it is the same place on the keyboard in every layout). The plugin gets no input hook. A
  press counts when the plugin owns the camera, the game's time runs, the console byte is 0 and the
  game's window is in front. It turns the sign of the side the plugin writes.
- The console and menus: no camera frame comes while the console is open (S3's frame log: gaps of 4
  to 8 s at every console use and no row with a game time of zero), as with the pause menu and the
  Pip-Boy. So a key typed there is not seen while it is typed. The first frame after a break of more
  than 0.1 s only takes the key's state, so a key still held when the console closes does not swap
  either. The console byte is a second guard (0x11DEA2E, "Engine facts used").
- The side glides between +`fRestSide` and -`fRestSide` by smoothstep over `fSwapTime`; a press
  during the glide turns it back from where it is. Half way the camera is straight behind the head.
  The engine places the camera from `fOverShoulderPosX` and does the wall collision, as for the
  right shoulder. A3PC wrote negative values into the same setting.
- The aim camera needs no change: it moves forward along the view axis from wherever the engine put
  the camera, so the aim line is kept on both shoulders. The stub test aims on the left shoulder:
  side -38, 54 units behind the eye, the pistol's FOV.
- The side is the right shoulder after a game start and is kept through loads (Claude). A swap
  asked for while `[Camera]` is off does nothing.
- `[Debug] iProbeSwap`: a change to another number than 0 while the game runs swaps once, as the
  key does. The stub test swaps this way (it presses no key), and in the game it tells a key that
  is not read apart from a swap that does not work.
- Frame log: `cam_side` (the side written), `swap_key` (the key is held), `console` (the byte). The
  log has one line per swap, with "key" or "iProbeSwap".
- Not tested by the stub: the key itself and the window check. To check in the game (port step
  S3b): X at rest and at full aim, a wall on the left, a view switch and the Pip-Boy during the
  glide, X typed into the console, `console` 0 in play, and whether another list mod reacts to X
  (A3PC's `LeanModHook=1` tied its swap to Enhanced Movement's lean; A3PC is unticked).
- In the game (S3b, 2026-11-27; `MODLOG.md`, Log): X swaps at rest and at full aim, the glide is 15
  frames (0.25 s). On the left shoulder at full aim the body is at the right edge and the weapon is
  not seen (it stays in the right hand, behind the body). With a wall on the left the engine's
  collision pushes the camera in and the back fills half the picture. X during the switch to first
  person, in first person, with the Pip-Boy up and typed into the console does not swap; X during the
  switch back to third person does. No other list mod was seen to react to X.
- The user's verdict (2026-11-27): the glide's speed is right, but a shoulder swap means the weapon
  goes to the other hand; without that it "has no point".
- Decided 2026-11-27 (heavy lane): the swap is switched off, `iSwapKey = 0` in the copy's INI and in
  `plugin/NVCombat.ini`. The DLL is not rebuilt; its built-in value is still 45, so the INI line must
  stay. The weapon in the left hand is possible but not cheap (below), and the user's condition for
  the swap was "cheap and without conflict". It is not planned. The user says in port step S6, after
  playing the copy, whether it is worth its cost.

### The weapon in the left hand (read 2026-11-27; not designed, not built)

Facts:

- The skeleton has no place for it. In the list's winning third-person skeleton (`NV Compatibility
  Skeleton`, `meshes\characters\_male\skeleton.nif`, 158 named nodes) `Weapon` is a child of `Bip01 R
  Hand`. Between the hands and `Bip01 NonAccum` lie nodes that other mods of the list turn: `360Corr0`
  to `360Corr2`, `HHRoot`, `Spn0Cont` to `Spn2Cont`, `PlayerSpineTracking`, `Neck0Cont`; on the way to
  the head `SC Neck1`, `Neck1Cont`, `SC Head`, `HeadCont`, `PlayerHeadTracking`. 55 nodes are named
  `Bip01 L ...` or `Bip01 R ...`. (`tools/nif_tree.py`)
- The clips are made for the right hand. Six third-person weapon clips of four mods (`1hpAim`,
  `2hraim`, `2hrAttack3`) all key `Weapon` and both hands; plain key tracks and B-spline compressed
  tracks are mixed in one file (header strings and block types, read with `nif_nodes.read_header`).
- There are many clips: 1,816 loose `.kf` files under `meshes\characters\_male` in the list's mods
  folder (every mod, ticked or not) and 3,266 files in `_male` folders of `meshes\AnimGroupOverride`
  (kNVSE's sets per weapon), besides the game's own in the BSA (not counted).
- No mod found that does it. Two web searches found no New Vegas mod that puts the weapon in the left
  hand in third person, and an old forum request for it without an answer in the result. The camera
  mods with a shoulder swap (Nexus 65521 and 79883, and A3PC in the list) move the camera only. Only
  the search results were read, not the pages.

Two ways to do it:

1. Mirror the pose in the plugin, every frame. Once the game and the other plugins have posed the
   player's third-person skeleton, each left bone takes its right partner's pose mirrored across the
   body's middle plane and the other way round, and `Weapon` (still a child of the right hand) is put
   where the mirror puts it. The constants come from the skeleton's rest pose, so no bone axis
   convention has to be known, and every matrix stays a rotation. No clip changes, so every weapon
   and animation set of the list works. The weapon model is not mirrored: it is the same weapon held
   in the left hand. Also needed: the left and right strafe and turn clips exchanged while mirrored
   (the plugin already hooks the clip choice); the nodes other mods turn left as they are, or a body
   turn to the left shows as a turn to the right; the mirror only while the plugin owns the camera.
   Not read: the point of the frame at which the pose is final and not yet drawn; what reads the
   bones before that point (the projectile's start, the hit bodies that follow the bones); whether
   the engine's own aim rotation of the spine sits on the Biped bones; how the change from a pose to
   its mirror image looks (a blend passes through a symmetric pose with the weapon in front of the
   chest).
2. Mirrored copies of the clips, chosen by kNVSE while the camera is on the left. A tool would mirror
   each `.kf`. Because `Weapon` hangs on the right hand, a mirrored clip has to key the weapon from
   the right hand across to the left one, and that holds only while one clip plays alone: in a blend
   of two clips (the aim up and down blend runs all the time while aiming) the weapon would leave
   the hand. So the plugin would have to move `Weapon` under the left hand as well. Every weapon set
   needs its mirrored copy: more than 5,000 files now, and again for every animation mod added.

Way 1 is the one to take if this is built. Cost (Claude's estimate, nothing measured): one heavy
session to read the frame order and write the design, one to build it with the stub test, one light
session in the game with a review video, and likely one more round for what the game shows. Risk: the
plugin would write the player's bones every frame in a list where 360 Movement, Enhanced Movement and
kNVSE write the same skeleton. The stop rule would apply as for every step.

Not chosen: one mirror matrix on the character's root node. It mirrors the armour and the weapon
model too, turns every triangle's drawn side around, and gives the physics a matrix that is not a
rotation (Claude; not tested).

## Power armor (found 2026-11-27 in the FNV Wild Card copy; built the same night as plugin version 9; run in P1's take that night)

P1's take (light lane; `MODLOG.md`, "P1's take"): scale, side, aim distance and the ratio of `side_seen` to
`cam_side` are as designed, with no fault. At side 70 the shot landed left of the crosshair, so
`[PowerArmor] bEnable` was set to 0 in the copy. Cause and repair: "Where a shot goes". Version 10's take the
same night put every shot on the crosshair, and `bEnable` is 1 in the copy again.

The fault (the user, S6): in third person in T-45d the pistol and the crosshair cannot be seen at aim, and the
rifle is aimed from near the belly. Evidence: `reference/wildcard/s6/pa/` (`pa_aim_review.jpg`, 35 full-size
pictures, `rows.csv`, `console.txt`), taken with `tools/wc_pa_aim.py`. Facts and what was tried:
`docs/feature-plan.md`, "P1".

Cause: Titans of The New West gives a player in power armor the scale 1.10 to 1.14 and large shoulder plates,
and the aim camera's place (45 behind the eye, 38 to the side, 15 below) was chosen for scale 1. The camera is
behind the right shoulder plate. The crosshair is drawn; the plate hides the pistol and half of the picture. The
low rifle is Titans' own hold and stays (with the list's shouldered hold the plate covers more).

Rule for version 9 (Claude; start values from the take; the user chose them on the sheet as candidate B on
2026-11-27 and judges them again from version 9's pictures):

- `[PowerArmor] bEnable = 1`, `fMinScale = 1.05`, `fAimSide = 70`, `fAimDistance = 110`.
- The player counts as in power armor when its reference scale is at or above `fMinScale`.
- Then the side is `fRestSide + a x (fAimSide - fRestSide)` with the aim progress `a`, times the swap sign as
  now, and the forward move uses `fAimDistance` in place of `[Aim] fDistance`. Nothing else changes: the rest
  camera, the height, both FOVs and the times stay.
- Design ranges for the log's note: `fAimSide` 38 to 90, `fAimDistance` 45 to 130.
- The frame log gets the scale, the side written and the aim distance used.

Built as version 9 (2026-11-27, heavy lane; `plugin/README.md`, "Version 9"). What the build session read and
decided:

- The scale. The game's `GetScale` (0x567400) loads the reference's float at +0x3C and multiplies it by the
  height of the base record: the NPC record's float at +0x1F4 for base type 0x2A, the creature record's at
  +0x13C for 0x2B (read from the game's image). The plugin reads the same two numbers of the player in every
  camera frame and multiplies them, so its scale is the number the console printed in the take (1.10 and
  1.00). It calls no game function for it (Claude).
- The same frame. The image holds two code reads of `fOverShoulderPosX`, at 0x94B610 and 0x94B660, both inside
  `UpdateCamera` after the world FOV call (0x94AF2E) at which the plugin's camera frame starts and writes the
  side, and before the camera node is written (0x94BDC2). So the side and the forward move of one frame come
  from the same aim weight. Seen in the game too, in the frame log of the take of 2026-11-27 (version 8; the
  side was changed eight times through the INI): in each of the eight rows the camera stood at the new side
  in the row in which it was written (`reference/wildcard/p1/side_seen_s6_take.txt`).
- What the engine does with the side. In that frame log the camera is 0.9963 times the written side to the
  right of the plugin's eye point, at every side from 38 to 85, in T-45d and in the jumpsuit (0.9962 to 0.9969
  over 35,955 rows). So the engine does not scale the side with the body. It does raise the camera with the
  body: at `fRestHeight` -15 the camera is 14 to 15 units under the eye point in the jumpsuit and 3 under it in
  T-45d (that log has no scale column; the outfit of a row is told from the take's order: the other sides and
  heights were tried in T-45d only, and all of them sit 12 units higher than the height written). Where the
  factor 0.9963 comes from was not read. Version 9's `side_seen` column is this offset.
- Who sets the player's scale. In the script sources of 230 of the copy's 235 active plugins and in 447 text
  files under the active mods' NVSE folders, only Titans of The New West sets the player's scale to another
  value than 1: 1.10, 1.12 (its heavy list) or 1.14 (its Enclave list) when a power armor is put on and after
  a load, 1 when it is taken off. The game's own character creation sets 1. Not read: the five pack ESMs in
  the game folder (Caravan, Classic, Mercenary and Tribal Pack, Gun Runners' Arsenal), scripts stored without
  source, and what DLL plugins do. `fMinScale` 1.05 lies between 1 and 1.10.
- Not owned. In a state the plugin does not own, the side is `fRestSide` at once, as the forward move is off
  at once (Claude). The aim weight still falls unseen, so a camera that comes back within the aim-out time
  shows the side and the distance of that weight.
- A change of the scale while the aim is held shows as one step of side and distance. Power armor is put on in
  the Pip-Boy, where the plugin does not own the camera; an armor hotkey could show the step. No glide was
  built for it (Claude).
- The built-in values are the four above, with `bEnable` 1: an INI without the section, as the copy's is,
  gets the rule from the DLL alone. The other layers still start off.
- Frame log, the last four columns: `pa_scale`, `pa_on`, `aim_dist`, `side_seen` (the engine's camera to the
  right of the eye point before the forward move). `cam_side` is the side written.
- Tests: the host test has the side at `a` 0, 0.5 and 1 on both shoulders and the scales 1.04 and 1.05; the
  stub test plays scale 1.04 and 1.10 through the DLL (the first aim frame, a wall, a seated frame, the left
  shoulder, the record's height, other INI values with the rifle, the INI switch). 559 checks, 0 failures.
- For the game take (light lane): `pa_scale` 1.10 in T-45d and 1.00 in the jumpsuit; `side_seen` 0.996 times
  `cam_side` in every row of an aim, the first frames included (a side that came one frame late would show as
  a ratio several percent off while the side moves); the jumpsuit pictures equal to S2b's; the crosshair on
  the point the shot lands on with side 70 (the aim line is 32 units further right than at rest).

Pictures at the other values tried (all with Titans' holds on unless named): side 38 with distance 70 and 90;
side 55 with 70 and 90, also at height 0 and +5; side 70 with 70, 90 and 110, also at height -30 and -5; side 85
with 70 and 90; Titans' pistol and rifle sets off at side 55 and distance 90.

## Where a shot goes (read 2026-11-27 after P1's take; repaired in plugin version 10, run in the game that night)

The fault (P1's take, version 9; `reference/wildcard/p1/`): in T-45d at full aim, Varmint Rifle, the hole lay
left of the crosshair with the camera 70 to the side, and on the crosshair with 38, in T-45d and in the
jumpsuit. The aim distance (45 or 110) did not move the hole on the wall. Five shots made one hole.

What the engine does (read from the process image with `tools/fnv_mem.py`, game closed):

- Once per frame the player's function 0x964260 casts a ray. It starts at the camera position (player+0xDE0),
  runs along the scene camera's view axis and is `fAutoAimMaxDistance` long. The place where it ends, on the
  first thing it meets or at full length, is stored at player+0xD30 (0x964A92). In VATS playback and in the
  vanity camera the ray starts at the player's eye height and follows the player's own angles. The same
  function looks for auto-aim targets among the actors within that distance and inside a box around the
  screen's centre (`fAutoAimScreenPercentage`).
- When a projectile of the player starts, the projectile's function 0x9BD860 calls the player's 0x965620 with
  the projectile, the projectile's place and its two angles (0x9BD9E2). With a gun and outside VATS, 0x965620
  takes the vector from the projectile's place to the target 0x963730 returns (from player+0xD2C) when there
  is one, and otherwise to the point at player+0xD30. It turns the vector into a heading and a pitch,
  subtracts the projectile's own two angles, limits each difference to plus or minus a number of degrees, and
  adds it to the projectile's angles.
- The number: `fAutoAimMaxDegreesMelee` without a gun, `fAutoAimMaxDegreesVATS` in VATS,
  `fAutoAimMaxDegrees3rdPerson` when player+0x64B is set (third person), `fAutoAimMaxDegrees` otherwise. The
  exe's values are 90, 15, 10 and 3. The image names `fAutoAimMaxDegrees3rdPerson` at one code place, 0x966576.
- The weapon's spread and sway are added after the limit. While the player aims through a built-in scope or
  an attached scope, 0x965620 returns before any of this.

So a shot starts at the weapon, pointing where the weapon points, and the engine turns it toward what the
crosshair is on: by at most 10 degrees to the side and 10 up or down in third person. A target that is close,
seen from a camera far to the side, needs more than 10.

In the copy: Consistent Spread sets `fAutoAimMaxDistance` 50000, `fAutoAimScreenPercentage` -1 and
`fAutoAimMaxDegrees` 3 through Stewie's Tweaks (`NVSE/plugins/Tweaks/GameSettings/Johnsonn_ConsistentSpread.ini`).
No .esp, .esm, .ini, .txt or .json file under `mods`, `overwrite` or `profiles` names
`fAutoAimMaxDegrees3rdPerson`, and the list's `FalloutNV.esm` has no record of it, so the exe's 10 applies.
What DLL plugins write was not read; version 10's log names the value it finds before its first write. A
screen percentage of -1 should leave that box empty, so that a shot is only ever turned toward the crosshair's
point; whether a target can still be set in the copy was not checked.

The take's pictures against this (`reference/wildcard/p1/shot_holes.py`, `shot_geometry.py` and their `.txt`):

- The holes of earlier shots show in the later pictures, which were taken from other camera places. Bearings
  from two to four pictures place each hole to within 0.5 units. The billboard was 160 units (2.3 m) from the
  player at its nearest, at an angle to the view; the crosshair's point was 145 to 175 units ahead of the
  player. The take's "about 4 m" was a guess.
- `tools/wc_p1_holes.py` printed degrees that were 0.75 times the true ones: it took FNV's FOV number as the
  horizontal angle of the 16:9 picture, and it is that of a 4:3 picture. Corrected: the holes at side 70 lie
  3.9 and 4.8 degrees left of the crosshair at aim distance 110 and 6.9 at aim distance 45; the holes at side
  38 lie +0.4, -0.1 and -0.1 degrees from it. The tool is corrected.
- With x to the right of the player and y ahead, the three holes at side 70 give x - tan(10 degrees) * y = 12.0,
  12.2 and 16.2 units. A shot turned by exactly 10 degrees keeps that number equal to its launch point's, so
  the three shots agree on one launch point to within 4 units: 19 to 23 units right of the body's axis if it
  is 40 ahead of it, which is where the rifle's muzzle is at the right hip. The depth 40 is assumed (Claude);
  the launch point was not read from the code.
- From that launch point the crosshair's point needed a turn of 21 to 26 degrees at side 70 and of 8 degrees
  at side 38. 8 is inside the limit, so those shots hit the crosshair.
- Up and down the holes are level with the crosshair (within 0.4 degrees).

What the limit means in play. The crosshair is true from the depth at which the turn needed equals the limit:
launch depth + (camera side - launch side) / tan(limit). With the launch point above (19.2 right, 40 ahead):

| Limit | Camera side 38 (every body at rest, the jumpsuit at aim) | Camera side 70 (power armor at aim) |
|---|---|---|
| 10, the engine's | 146 units (2.1 m) | 327 units (4.7 m) |
| 30 | 72 units (1.0 m) | 128 units (1.8 m) |
| 45 | 59 units (0.8 m) | 91 units (1.3 m) |
| 60 | 51 units (0.7 m) | 69 units (1.0 m) |

Nearer than that the shot passes left of what the crosshair is on. With the engine's 10, a target 105 units
(1.5 m) ahead is missed by 39 units (56 cm) at side 70 and by 7 units (10 cm) at side 38. Other weapons and
holds have other launch points, so these numbers are for the hip-held rifle in T-45d.

Decision (Claude): the plugin sets the limit.

- `[Camera] fShotMaxDegrees = 60`. Design range 10 to 90. While `[Camera]` is on the plugin writes the value
  into `fAutoAimMaxDegrees3rdPerson` in every camera frame, with the rest camera's settings. The engine reads
  the setting when a shot starts, in third person only.
- The key is in `[Camera]`, not in `[PowerArmor]`: the camera is to the side for every body, and the jumpsuit's
  shots under 2 m are off too.
- Why 60: at side 70 the crosshair is then true from about 1 m, the distance of an enemy in melee. Why not
  more than 90: the ray starts at the camera, behind and beside the player, and can end on something beside
  or behind the weapon (a wall's edge, a person at the player's shoulder). With a limit under 90 a shot is
  never turned further than sideways.
- 10 is the engine's own value; with it version 10 does what version 9 does.
- The value is built in, so the DLL alone brings it; the copy's INI gets the key so the light lane can tune it.
- Not changed: the ray, the aim point, the first-person, VATS and melee limits.
- Not chosen: side 38 for power armor (the shoulder plate covers the picture; that is the fault P1 repairs);
  a limit worked out from the side (it needs the launch point, which differs by weapon and hold and was not
  read); a Stewie's Tweaks game-setting file in the MO2 mod (no build, but read once at the game's start, not
  tied to `[Camera]`, and not in the frame log); moving the launch point or the ray (hooks in the shot's code).

Built as version 10 (2026-11-27, heavy lane; `plugin/README.md`, "Version 10"): one more setting write, no new
hook, no call into the game. The log names the engine's value before the first write and the value set. The
frame log's last four columns are `gs_shot_max` (the setting as found at the start of the frame) and `d30_x`,
`d30_y`, `d30_z` (player+0xD30). The distance from the camera (`out_x`, `out_y`, `out_z`) to that point is how
far the thing under the crosshair is, so a shot test measures its own wall distance.

Not read: where the projectile starts and which angles it starts with (the fit above stands in for both);
what the flag tests at the start of 0x9BD860 let through; whether an auto-aim target can still be picked in the
copy. For the game take (light lane; `docs/feature-plan.md`, P1): the hole on the crosshair at side 70 from
1.5 m, 3 m and 6 m with the limit at 60, and left of it at 3 m with the limit at 10.

Run in the game (2026-11-27, light lane; `MODLOG.md`, "version 10's take"; `reference/wildcard/p1b/`): the
engine's value before the first write was 10, so no other mod of the copy sets it. With 60 every hole lay within
0.20 degrees of the crosshair: T-45d at side 70 from 1.54, 3.06 and 6.34 m (Varmint Rifle) and from 1.54 m (9mm
Pistol), the jumpsuit at side 38 from 1.26 m. With 10 the holes lay 3.86 degrees left at 3.06 m in T-45d and
7.30 degrees left at 1.26 m in the jumpsuit, as the fit above predicts. The view was pitched up 4.5 to 20 degrees
(the board's lower edge is near eye height); no hole lay more than 0.94 degrees off the crosshair vertically,
that one with the limit at 10.

## Sneak walk at aim (P3; found by the user 2026-11-29; built the same day as plugin version 16; run in the game that afternoon)

The fault (P3's take, light lane; `docs/feature-plan.md`, P3, "The take's result"; `reference/wildcard/p3/`):
in third person with the aim held, the head is in the picture standing and in the still sneak, and over the
top edge while the player sneaks and walks (A, D and W, the 9mm Pistol and the Varmint Rifle, M3 on and off).

Cause: the sneak walk holds the upper body higher than the still sneak pose. Two older camera mods describe
the same for the plain game and raise the camera while the player sneaks and moves: Really OTS (Nexus 38482,
2010: "so it matches with the raised body") and Definitive Camera Hotkeys (Nexus 65521: `fOverShoulderPosZ`
moved by a script, default 20); read from their pages by the search of 2026-11-29
(`reference/wildcard/camera-search/dynamic-camera-search.md`). The eye point
(player+0xDD4), from which the engine places its camera and behind which the aim camera stops, is 78 units
over the feet in both. In the pictures the weapon sits 290 px (pistol) and 430 px (rifle) higher in the walk
than in the still sneak; at an assumed depth of 65 to 75 units that is a rise of 12 to 17 units (17 to 24 cm).
The camera is 45 units behind the eye point, so a rise of that size takes the head over the top edge. First
person does not show it: its camera is the eye point.

Rule for version 16 (Claude; start values, the take decides):

- `[Aim] fSneakWalkRaise = 15`, `fSneakWalkInTime = 0.25`, `fSneakWalkOutTime = 0.3`. Design ranges 0 to 25
  and 0.1 to 0.6 s; a raise of 0 switches the rule off and version 16 then does what version 15 does.
- A sneak walk is: the plugin owns the camera, and the movement word the engine was given at the last control
  frame (`mv_out`) has the sneak bit (0x400) and a direction bit (1, 2, 4, 8), without the swim and fly bits.
  `mv_out` is the word after M3 and M2, so M2's stop, which keeps the last direction while the speed falls,
  counts as walking for as long as the body walks.
- A weight p goes from 0 to 1 in `fSneakWalkInTime` while that holds and back in `fSneakWalkOutTime` when it
  ends; a walk that starts again turns p back from where it is. The height the plugin writes into
  `fOverShoulderPosZ` is `fRestHeight + fSneakWalkRaise x a x smoothstep(p)`, with the aim weight `a`. Without
  the aim nothing moves: the rest camera is 179 units behind and shows the head in every pose.
- In a state the plugin does not own, the height is `fRestHeight` at once and p starts from 0 afterwards, as
  the side does for a large body.
- The engine places the camera, as it does for the side: its wall and ceiling collision apply, and the ray to
  the crosshair's point starts at the raised camera ("Where a shot goes"), so a shot still goes to what the
  crosshair is on. The forward move is unchanged: 45 units behind the eye point along the view.
- Why 15: the middle of the estimate. The take measures the gap at the head and sets the value.
- Why by state and not by the body: one state shows the fault. The rule gets a second row if the take finds
  another pose with the head out (see "Not known"). At a third row the camera should follow the body (the
  head bone's height, smoothed) and the rows go.

The cost, for the user to judge. The crosshair's point moves with the camera: up by the raise when the walk
starts and down when it ends, by the same number of units at every distance. 15 units are 21 cm: 0.6 degrees
at 20 m and 4 degrees at 3 m. Without the raise the crosshair stays still at a start and a stop, as it does in
first person and with the engine's own camera. The review clip shows the full raise, about half of it and
none, with the crosshair on a far mark.

Not chosen:

- A longer aim distance in the sneak walk in place of a raise. It keeps the aim line. For the head to show
  with a margin the camera would have to stop about 70 units behind the eye with the pistol and about 95 with
  the rifle (estimates from the pictures; 45 now), which gives up the close aim picture.
- Following the head bone in every state. It needs the player's skeleton read by name in every frame (new
  engine facts) and a smoothing against the head's bob. Kept for the case above.
- Another sneak walk animation. The animation is the list's; the eye point would then fit the body, also for
  what enemies can see. Not looked at.
- Turning the view down as the camera goes up, so the crosshair stays on its point. The right angle depends on
  the target's distance, and the plugin would write the player's pitch while the mouse moves it.

Not known, for the take:

- Where `UpdateCamera` reads `fOverShoulderPosZ`. The side is read after the world FOV call of the same frame
  ("Power armor"); for the height the frame log shows it: `cam_height` against `out_z - dd4_z` in the frames
  of a glide. A height that comes one frame late does not show in a glide of 0.25 s.
- Whether the body also rises in the still sneak at aim during a turn in place, a shot or a reload.
- Power armor (aim distance 110, side 70): whether the head is out in the sneak walk there, and what the
  raise does to that picture. The engine already places the camera higher for a larger body.
- The times. 0.25 and 0.3 s are guesses at the animation's blend. If the head leaves the picture during a
  start, or the picture sinks before the body does at a stop, the take tunes them inside the range.

Built as version 16 (2026-11-29, heavy lane; `plugin/README.md`, "Version 16"): `cam::StepRaise` and
`cam::AimHeight` in `camera_math.h`, `HeightStep` in `main.cpp` after `SideStep`, the height passed to
`WriteRest`. One changed setting write; no new hook, no call into the game. The frame log's last three columns
are `cam_height` (the height written), `raise_p` (p) and `sneak_walk` (the rule's state). The built-in values
are the three above, so the DLL alone brings the rule; the copy's INI gets the keys so the light lane can tune
them. Tests: 907 checks, 0 failures (842 in version 15). The stub test is linked with `/MD` now: its own code
had grown up to the address the fake game image must start under (`plugin/build.cmd`).

The take (light lane, one session; `tools/wc_p3.py`, P3's spot, the frame log on):

1. Install version 16 into the copy; `NVCombat.log` says "NVCombat 16, built" and "settings: sneak walk at
   aim: height +15.00".
2. The gap. Pistol, view level, the still sneak at aim (b) and the sneak walk with A (c), with
   `fSneakWalkRaise` 15 and then 25: the head top's y in the three pictures. (c) at 15 and at 25 give the
   pixels per unit; the full raise is the value at which (c)'s head top is at (b)'s. The same with the rifle.
   One value for both weapons, the mean, rounded to a whole unit: R. Half of it, rounded: R/2.
3. Pictures at R and at R/2: (b), (c), (d), (e), the walk back (S) and one diagonal, both weapons.
4. The glide. A clip at 60 fps of (b), 2 s of A, (b), with R: does the head leave the picture at the start,
   does the picture sink before the body at the stop. Tune the two times only if one of the two is seen.
5. The cost. The crosshair on a far mark (a pole or a sign about 20 m away), the walk started and stopped,
   with 0, R/2 and R. From the frame log: `d30_z` before and during the walk.
6. Other poses in the still sneak at aim, one picture each: during a mouse turn of 90 degrees, during a
   shot, during a reload. Head in the picture or not.
7. Under a low roof (a porch): the sneak walk at aim with R; the camera stays under the roof.
8. T-45d: (b) and (c) at aim with 0 and with R.
9. A shot from the sneak walk at aim at a wall about 3 m away: the hole against the crosshair.
10. The stop rule's files and one frame-time pass.

The review clip (about 20 s, Turkish captions): (b), the walk, (b) with 0, R/2 and R, then item 5. Questions
for the user: the full raise, the half or none; and whether the crosshair's step at a start and a stop is
acceptable.

Run in the game (2026-11-29, light lane; per item: `docs/feature-plan.md`, P3, "Version 16's take"; evidence:
`reference/wildcard/p3/v16/`). No stop rule event. The rule works in every walking direction, and the engine
takes the written height in the same frame (the "Not known" item on `UpdateCamera`: no frame of lag). The full
raise is R = 28 (pistol 27.7, rifle 27.4, from the head top in 60 fps clips at two values each), above the
design range: the plugin applies 28 and writes a note line at every start. At 28 the head is in the picture in
every sneak walk with both weapons; at 14 it is at the top edge and cut in some directions. The crosshair's
point rises 27.9 units with 28 at a pole 30.5 m away (0.79 degrees). A shot from the raised camera goes where
the crosshair is. A turn, a shot and a reload in the still sneak keep the head in the picture; the reload ends
the aim. Under a porch roof the full raise is kept. In T-45d the head is not in the aim picture in the still
sneak either, and with 28 the walk's picture looks like the still one. Found, for the heavy lane: at the stop
the body comes down faster than the camera's 0.3 s, so the head drops about 160 px under its still place for
about 0.15 s; with 0.15 s it rises 180 px over it instead.

The user's verdict the same day (`docs/feature-plan.md`, P3, "The verdict"): half the raise, 14, now in the
copy; the crosshair's step is acceptable; no other problem seen in the clip. 14 is inside the design range.

## Dynamic camera (P4; asked for by the user 2026-11-29; designed the same day; built that evening as plugin version 17; taken the same evening)

The user's wish: a camera closer to the character, a little lower and more from the side, as in The Last of Us
Part II and GTA VI, with small smooth pans and zooms by action and movement; the last touch on NVCombat's work.

What exists (a web search of 2026-11-29 by a search agent; the full list with sources is
`reference/wildcard/camera-search/dynamic-camera-search.md`; Nexus pages were read through the site's public
API, which gives descriptions and requirements, not files or comments):

- No mod can be put into the list for this. Thirteen mods move the third-person camera by state (3rd Person
  Camera Overhaul, One More Dynamic Camera, Dynamic Third Person Camera, DynamiCamera, Really OTS and others);
  each writes the side, height and distance settings NVCombat writes in every frame, or the FOV, so two owners
  would write one value. Modern Camera has no version after 2.1.
- Two shake mods do not write those settings and could run as a layer of their own: Dynamic Camera Shake
  (Nexus 93854: shake by walk, run, sneak, attack and hit, less while aiming, a third-person factor) and Simple
  Subtle Camera Shake (86104, an idle tremble). Not known: whether the first runs on JohnnyGuitar 5.16 (its
  page gives no minimum), and how either applies its shake. That is a light-lane try after this design is in
  the game ("Shake" below).
- Reference games: no source gives distances, FOVs or times by state. What is published are option lists. The
  Last of Us Part II: field of view and camera distance each -5 to +5, a camera shake slider, a dolly zoom
  switch. GTA VI (out since 2026-11-19): on-foot camera height low, medium or high, follow speeds, camera bob 1
  to 10, camera shake on or off. So both ship one rest pose with separate, switchable layers on it.
- The only published numbers for a camera of this kind on a Bethesda engine are SmoothCam's defaults (Skyrim;
  read from its source by the agent): a sprinting, sneaking or fighting player gets the camera 15 units further
  to the side and 10 lower with a small zoom, against the standing pose; a change between poses takes 1.0 s
  with an eased curve; the follow lag is clamped so the character stays in the picture; no lag while a bow is
  aimed.
- Rules from John Nesky's "50 Game Camera Mistakes" (GDC 2014, read through a translation): a state adds a
  relative change and does not replace the pose; no abrupt FOV change; a setting for shake and a switch for
  walking shake; the camera is not tied rigidly to a jump.

What the plugin can move with what is known: the side, the height, the distance and the FOV. All four go
through values the engine reads (`fOverShoulderPosX`, `fOverShoulderPosZ`, the chase distance, the world FOV
call), so the engine places the camera, its collision applies, and the crosshair's ray starts at the camera the
player sees. Versions 9 and 16 already change the side and the height by state. A pan in the sense of turning
the camera off the view axis, a roll and a shake are rotations; whether the crosshair's ray follows a camera
node the plugin has turned is not read, so version 17 has none of them.

The design (Claude; every number is a start value for the take). Three layers on the rest pose, one section
`[Dynamic]` with one switch, built together as version 17:

1. The rest pose: closer, lower, more to the side. The user picks from stills, as in S2b. FOV 90 stays (the
   user, 2026-11-26). Candidates, as side / height / distance, with the character's size against now and its
   place left of the centre in a picture 1920 wide:

   | | Side | Height | Distance | Size | Left of centre |
   |---|---|---|---|---|---|
   | now | 38 | -15 | 179 | 1.00 | 153 px |
   | A | 45 | -18 | 150 | 1.19 | 216 px |
   | B | 50 | -20 | 130 | 1.38 | 277 px |
   | C | 55 | -22 | 110 | 1.63 | 360 px |

   The design range of `fRestDistance` becomes 100 to 215. The aim keeps side 38: at a larger side the head
   leaves the aim picture ("Rest camera": at side 50 its right edge is 31 degrees off the axis, and half the
   rifle's aim picture is 26). So every body gets what a large body has since version 9: a new key `[Aim] fSide
   = 38`, and the side goes from the rest side to the aim side with the aim weight. Power armor keeps its own
   70.
2. The state layer: slow changes added to the rest pose. Each row has a weight that moves between 0 and 1 in
   its time with a smoothstep, like the sneak walk's.

   | Row | Side | Height | Distance | FOV | Time |
   |---|---|---|---|---|---|
   | weapon drawn | +6 | -3 | -15 | 0 | 0.6 s |
   | sneaking | +4 | 0 | -15 | 0 | 0.6 s |
   | sprint | 0 | -2 | +12 | +4 | 0.8 s |

   The sprint is read from the speed, not from a key: its weight is 0 up to 1.05 times the run speed the
   formula gives and 1 from 1.30 times (the list's sprint is Enhanced Movement's perk on the run speed; the
   plugin has both speeds since version 6). Whether the sprint pulls the camera back and widens the FOV, as
   here and in Modern Camera, or pushes in, as SmoothCam does, has no source behind it; the clip shows it and
   a negative number reverses it.
3. The motion layer: fast and small, from the player's velocity in the camera's frame (the place of this frame
   against the last, smoothed over 0.25 s). The camera trails: at run speed forward the distance grows by 10
   units, backward it shrinks by 6; at a full side step the side moves 6 units against the travel, so the
   character slides toward where it goes and the camera catches up; the FOV widens by 2 at run speed. Limits,
   so that the character cannot leave the picture: 10 units to either side, -10 to +20 in distance, +6 in FOV.
   The height does not follow a jump in this version.
4. The aim. All of layers 2 and 3 is multiplied by 1 minus the aim weight: at full aim the camera is the aim
   camera of now (45 behind the eye, side 38, the zoom, the sneak walk's raise) and holds still.
5. Smoothing: each of the four values goes to its target through a critically damped spring (no overshoot, the
   same at every frame rate), with the times above. The aim transition stays the exact smoothstep it is.
6. Three strengths for the clip: off (the rest pose only), subtle (the numbers above) and strong (twice the
   numbers of layers 2 and 3). `[Dynamic] fStrength` scales both layers, so the user's pick is one number.

Not in version 17:

- Shake. After version 17 is judged, a light-lane try of Dynamic Camera Shake in the copy: does it load with
  the pinned plugins, does the shake show at rest and at aim, the stop rule. If it does not fit, Simple Subtle
  Camera Shake for the idle tremble.
- A landing dip, a kick on a hit or a shot (B42 Recoil turns the view on a shot already), a camera that turns
  toward the travel, an automatic shoulder change. Each is a later row or rotation if the user misses it.
- A closer camera indoors. The engine's collision pulls the camera in at a wall; a rule by cell is not needed
  for a first version.

Engine facts needed: none new. Not known, for the take: whether a chase distance that changes in every frame
is followed without a step (it was written as one value so far; probe question 4 showed one write taken in the
same frame); how the wide angle shows the character 360 px left of the centre (candidate C); the frame time.

The work after P3's verdict: the heavy lane builds version 17 (the aim side for every body, `[Dynamic]`, the
host and stub tests); a light-lane take makes the sheet of the four rest poses with their aim pictures, and one
clip per strength on one path (walk, run, sprint, stop, side steps, sneak, draw, aim) at the pose the user
picked or, before the pick, at B. Questions for the user: which pose; which strength; anything that should move
the other way.

The build (version 17, 2026-11-29 evening, heavy lane; `plugin/README.md`, "Version 17"; the take's steps are in
`docs/feature-plan.md`, P4, "Version 17's take"). What the build settled where the design above left room
(Claude; each is a number or a rule the take can show wrong):

- One mechanism for every moving value: the critically damped spring of item 5 (`camera_math.h`, `StepSpring`).
  A row's weight goes to 0 or 1 on a spring with the row's time, and the motion layer's three values (side,
  distance, FOV) go to their targets on springs with the trail's time, 0.25 s. Item 2's smoothstep and item 3's
  smoothing over 0.25 s are these springs; there is no second smoothing on top. A time is the seconds for 95 %
  of a step. Why not the sneak walk's ramp with a smoothstep: a ramp that turns back halfway reverses its rate
  in one frame (a state that flickers, a sprint that starts and stops), and a spring does not.
- The speed is measured, not taken from `[Weight]`: the player's place in this camera frame against the last,
  over the game's seconds of the frame, in the camera's horizontal axes (the node's right column as the engine
  last set it), divided by the run speed the formula gave (`mv_base`). The sprint's weight and the trail read the
  same two numbers. A player who runs against a wall has no speed and gets no sprint pose. `[Dynamic]` therefore
  works with `[Weight]` and `[Move]` on or off.
- "Weapon drawn" is the process's weapon-out flag (the one the aim signal and M3 use), fists included. The
  sneak is the sneak bit of the word the engine was last given, as in "Sneak walk at aim".
- The trail's side keeps its direction on either shoulder (it is the camera's own right); the rows' side turns
  its sign with the shoulder swap.
- The limits of item 3 do not scale with the strength, so at strength 2 the trail stops at 20 units and 6
  degrees.
- A state the plugin does not own: nothing of the layers is used, at once (the rule the side and the height
  always had). The drawn weapon's and the sneak's weights go on in such a state, so after a Pip-Boy or a view
  switch their pose is there in the first frame. The trail and the sprint's weight start over there and build
  up again within their times: carried over, the FOV and the distance would step in the first owned frame
  (up to 7 degrees after a view switch at a sprint).
- The chase distance: written in every owned frame as `fRestDistance` plus the layers', never under 30 units.
  The wheel's range follows it (`fVanityModeWheelMax` the distance, `fVanityModeWheelMin` one under it), so the
  chase distance stays the range's upper end, the state every version since stage 1 ran in.
  `fVanityModeForceDefault` stays the rest distance, and `fChaseCameraMax` is raised when the distance passes
  it. In a state the plugin does not own the range is the rest distance's again.
- The FOV: the layers' degrees are added to the rest FOV before the aim's formula and before the rest scale,
  so at full aim the aim FOV is the one of now to the digit.
- `[Aim] fSide` is built in as 38, so an INI without the key keeps the aim picture of now at any rest side.
  Design range 34 to 50 (Claude: 34 is the low end of the rest side's range; at 50 the head's right edge is
  already outside the rifle's aim picture by item 1's numbers, so a larger value is not one to tune toward).
- `[Dynamic]` is built in as off. In the copy the light lane switches it on for the take.
- Keys: `[Dynamic] bEnable, fStrength`; per row `fDrawn...`, `fSneak...`, `fSprint...` with `Side, Height,
  Distance, FOV, Time`; `fSprintFrom, fSprintFull`; `fTrailForward, fTrailBackward, fTrailSide, fTrailFOV,
  fTrailTime, fTrailMaxSide, fTrailMaxIn, fTrailMaxOut, fTrailMaxFOV`. Design ranges are set for `fStrength` (0
  to 2), the rows' times (0.2 to 1.5 s) and `fTrailTime` (0.1 to 0.6 s); the other numbers are open.
- Frame log: thirteen columns at the end (`dyn_on` to `cam_dist`, then `turn_getup` of the getting up's rule).

Still not known, for the take: whether the engine follows a chase distance that changes in every frame without
a step; how even the player's place and the game's seconds are from frame to frame at 60 and at 160 frames a
second (uneven ones show as a trembling `dyn_fwd`, which the springs smooth; the frame log shows both);
candidate C's 360 px.

The take (2026-11-29 evening, light lane; `docs/feature-plan.md`, P4, "Version 17's take", items 3 to 7): the
engine follows the chase distance in every frame (`b_head` moves with `cam_dist` within 0.005 units, no step).
At 60 frames a second `dt_game` is 0.017 in every row and `dyn_fwd` changes by 0.011 from row to row at a
steady run. The states and the motion give the numbers above (drawn 56 / -23 / 115, drawn and sneaking 60 / -23
/ 100; run 140 and FOV 92, sprint 158.2 and 97.2, A side 56, D 44, S distance 124); the engine's collision holds
the camera at a wall behind. The rest pictures: the middle 164, 220, 300 and 404 px left of the centre, the
width 1.00, 1.21, 1.40 and 1.63; C's legs leave the picture. At full aim the side is 38 in every pose, the
height stays the rest pose's. Frame time as version 16's. A fault: with `[Dynamic]` on the view key does
nothing while the player runs; it comes with the trail's distance, not its FOV.

The table of item 1 against the pictures (read 2026-11-29, night, heavy lane). "Left of centre" in the table is
side / distance x 720 px, the eye point's place when the camera is the chase distance behind it (720 px is the
focal length of FOV 90 on a 1080-line picture). The pictures give the middle between the suit's left and right
edge. Two things move that middle further left: the camera is 3.8 units closer to the head than the chase
distance (`b_head` against `cam_dist` in the take's frame logs), which gives 156, 222, 285 and 373 px; and a
body off the view axis shows more of its near side, 1 % in the pose of now and about 4 % at C's angle (for a
body taken as 40 units wide), which gives 158, 226, 292 and 387 px. What is left (-6 to +17 px) is the idle pose
and the guess at the width. The measured numbers are the ones to use; the table stays as the design's estimate.
Not a fault.

The user's verdict (2026-11-29; `docs/feature-plan.md`, P4, "The verdict"): pose C and strength 2, with the
camera raised a little at aim. The two repairs it needs are the next two sections, built as plugin version 18.

## The view key and the chase distance (found in version 17's take; repaired in plugin version 18, 2026-11-29 night; not run in the game yet)

The fault (`docs/feature-plan.md`, P4, "Version 17's take", "For the heavy lane"): with `[Dynamic]` on, a tap
of the view key does nothing while the player runs. It works standing, with `[Dynamic]` off and with
`fTrailForward = 0`.

The cause, read in the game's image (2026-11-29, `tools/fnv_mem.py`, the image of 2026-11-25). The view key
(control 0xD) is handled in the player's update, 0x942C46 to 0x942E05 in the function that starts at 0x93E860:

- The first frame the key is down (the vanity flag 0x11E07B8 is clear): the engine asks for third person
  (0x950110 with 0), raises the flag, and stores the chase distance in 0x11E0BBC (0x942CED).
- Every frame the key is down: the frame's seconds are added to a hold time (0x11E07C8).
- The first frame without the key: the flag is cleared. The view switches (0x950110) only if the hold time is
  under `fVanityModeDelay` (0x11CDE8C; 0.25 s in the image) and the chase distance is still the stored number
  (0x942D82, a comparison of the two floats for equality). That is how the engine tells a tap from a hold in
  which the wheel zoomed.

The dynamic camera writes a new chase distance in every frame of a run: the measured travel changes by about
0.01 of the run speed from frame to frame, so the trail's distance changes by thousandths of a unit. In
`reference/wildcard/p4/v17/motion/view1-frames.csv` the flag is set in frames 74555 to 74558 and `chase` reads
140.015, 140.018, 140.021, 140.019: the engine stored 140.015 and found 140.019 at the release. The three
observations follow: standing, the distance is one number; with `fTrailForward = 0` it stays 130; the FOV is
not compared, so `fTrailFOV = 0` changes nothing. A tap during a row's glide (the 0.6 s after a draw or a
sneak) would have failed standing too; the take did not try it.

The rule (Claude): while the vanity flag is set and the dynamic camera acts in the frame (`[Dynamic]` and
`[Camera]` on, the camera owned), the distance of the frame is the chase distance the engine has. The plugin
writes none, and the wheel's range is narrowed to that number. The side, the height and the FOV go on, and the
springs run underneath. From 0.3 s on the plugin's own count hands the camera to the vanity camera, as before.
With `[Dynamic]` off nothing is held: the distance is one number there, and a chase distance the wheel changed
during a tap is written again, as in every version before.

The cost: after a press that did not switch the view (one of 0.25 to 0.3 s, or a wheel notch during a tap),
the distance steps to the dynamic camera's in the frame after the release, by what the layers moved meanwhile.
In a steady run that is under 0.01 units; in the stub test's case (a press of 0.27 s right after a stop) it is
about 7 units.

Not chosen:

- Taking the comparison out of the engine's code (a jump at 0x942D80). It is a code patch in a function other
  plugins patch, and a wheel zoom during a hold would then switch the view.
- Writing the plugin's distance into 0x11E0BBC as well. The same loss, and one more engine value written.
- Stopping all springs while the key is down. The drawn weapon's and the sneak's rows are meant to go on in
  every state.

Not read: 0x4B71D0, which the engine calls before the comparison and which skips it when it returns true (its
first test is the byte 0x11D8A84, 0 in the image). If that is the controller's flag, a pad's view button
never had the fault; that matters for F6. And the 8 units the camera comes closer in the frames with the flag
(`b_dd4` 131.6 to 123.3 in `view1`): it is the engine's camera with the flag set, in every version.

Built as version 18 (`plugin/README.md`, "Version 18"): `cam::HeldDistance` in `camera_math.h`, three lines in
`DynamicApply`. No new hook, no new engine address. A log line per press ("view key down at frame N: the chase
distance stays ... while the key is held"), and a new last column in the frame log, `dist_held`.

For the take: F tapped while running W, running S, in the first half second of a sprint and in the 0.6 s
after a draw, each from third person and back; `third` goes to 0 after each tap; in the rows with `vanity` 1,
`dist_held` is 1 and `chase` is one number.

## Aim height (P4's verdict; built as plugin version 18, 2026-11-29 night; run in the game the same night)

The fault (`docs/feature-plan.md`, P4, "The verdict"): at full aim the side goes back to 38 but the height
stays the rest pose's, so pose C (rest height -22) aims 7 units lower than the pose of now (-15), and the top of
the head leaves the aim picture. The user wants the camera raised a little at aim.

What is measured (1080-line pictures):

- The head's top moves down 20.2 px (pistol) and 26.3 px (rifle) for each unit the camera goes up (P3,
  "Version 16's take", item 2).
- Standing at aim in the pose of now the hair's top is at y 14 with the pistol (version 17's take). The rifle's
  standing readings were not usable.
- In the still sneak at aim: 270 to 274 (pistol), 204 to 208 (rifle).

An estimate for the rifle, standing: the camera stands in the same place for both weapons and the rifle's zoom
is larger, so the picture grows about its centre by 26.3 / 20.2 = 1.30. The pistol's 526 px over the centre
become 685, which is 145 px over the top edge. The same sum on the still sneak gives 191 for the rifle against
the measured 204 to 208, so the estimate is about 15 px too high. So the rifle's aim picture already cuts
about 130 to 145 px off the head in the pose of now, and C takes another 141 px (pistol) and 184 px (rifle).

The rule (Claude): every body gets an aim height, as it got an aim side in version 17. A new key `[Aim]
fHeight`; the height the plugin writes is

    fRestHeight + a x (fHeight - fRestHeight) + fSneakWalkRaise x a x smoothstep(p) + the dynamic camera's height

with the aim weight `a` and the sneak walk's weight `p`. The dynamic camera's height already carries 1 - a. In
a state the plugin does not own it is the rest height at once. A large body uses the same key: at its aim
distance of 110, five units are about 45 px.

- Built in as -15, the rest height of now. An INI without the key keeps the aim height of now at any rest
  height, and with the copy's INI as it is the DLL shows version 17's pictures.
- Start value for the take: -10, which is 5 units over the aim height of now and 12 over C's rest height.
  Expected head top, standing: 115 (pistol), about -10 (rifle, at the edge). Design range -15 to 0. At 0 the
  camera is at the eye point's height: 317 (pistol), about 255 (rifle).
- Why -10 and not more: the user asked for a small push, and chose the half raise in P3, where the head is at
  the top edge. The take shows three values, -15 (the aim picture of now, in C), -10 and -5 (216, about 123),
  and the user picks.
- The sneak walk's raise (14 in the copy) adds on top. With -10 the still sneak at aim has the head's top near
  373 (pistol) and 338 (rifle), and the sneak walk, which had it at the top edge, about 100 and 130 px lower.

The cost: the crosshair's point moves with the camera, by the same number of units at every distance (P3). In
C with -10 it rises 12 units during the aim-in (0.32 degrees at 30 m, 3.3 degrees at 3 m), together with the
side's 17 units and the forward move, within `fInTime`. At strength 2 a drawn weapon lowers the rest pose by 6
more, so the rise is 18 units there. A shot goes where the crosshair is: the ray starts at the camera.

Not chosen: a push added to the rest height (a lower rest pose would still aim lower); the head bone followed
(P3, "Not chosen"); a longer aim distance.

Not known, for the take: the rifle's standing head top (estimated above); whether the rise at the aim-in reads
as a jerk at strength 2; the picture under a low ceiling (the engine places the camera, so its collision
applies).

Built as version 18: `cam::AimHeight` takes the aim height, `HeightStep` passes it; the settings line "aim
height ... (rest height ...)". The take: C and strength 2, both weapons, standing, the still sneak and the
sneak walk, with `Aim.fHeight` -15, -10 and -5; the hair's top by `tools/head_top.py` from 60 fps clips, as in
P3. From the pistol's and the rifle's readings at two values each comes the px per unit standing, and the value
at which the rifle's hair top is at the edge.

Run in the game (2026-11-29, night, light lane; `docs/feature-plan.md`, P4, "Version 18's take"; evidence
`reference/wildcard/p4/v18/`): the height at full aim is the value set, the sneak walk adds its 14, the aim-in
glides without a step. The hair's top with -15, -10 and -5 (y of 1080, 0 is cut): pistol standing 20, 144, 280;
rifle standing cut, 30, 202; still sneak 272, 372, 473 (pistol) and 209, 338, 437 (rifle); sneak walk 1, 97, 194
(pistol) and 0, 0, 113 (rifle). Standing, 26 px per unit (pistol) and 34 (rifle). The user's verdict: not one
value but one per weapon class and state, the next section.

## Aim height by weapon class and state (P4's verdict on version 18; built as plugin version 19, 2026-11-29 night; not run in the game yet)

The verdict (`docs/feature-plan.md`, P4, "The verdict on version 18"): from version 18's review video the user
picked an aim height for each weapon class in three states. As the camera's height at full aim:

| At full aim | Pistol | Rifle | Hair top in version 18's take (pistol / rifle) |
|---|---|---|---|
| Standing | -15 | -10 | 20 / 30 |
| Sneaking, still | -15 | -15 | 272 / 209 |
| Sneaking and walking | 4 | 9 | 97 / 113 |

Version 18 cannot give this: it has one `[Aim] fHeight` and one `fSneakWalkRaise` for every weapon and state,
and the rifle's still sneak is lower than its standing aim.

What the six values have in common (Claude's reading of the picks): standing and in the sneak walk the user took
the lowest of the three cameras shown that keeps the hair in the picture; in the still sneak the head was well
inside the picture at -15 and the user left it there.

The rule: one row of three numbers per weapon class.

- `stand`: the height at full aim, standing.
- `sneak`: the height at full aim, sneaking.
- `raise`: what the sneak walk adds to the sneaking height.

      height at full aim = stand + (sneak - stand) x smoothstep(q) + raise x smoothstep(p)
      height written     = fRestHeight + a x (height at full aim - fRestHeight) + the dynamic camera's height

`a` is the aim weight and `p` the sneak walk's weight of version 16, with its two times unchanged. `q` is new:
the sneak's weight, 0 standing and 1 sneaking. The verdict as rows: pistol -15, -15, 19; rifle -10, -15, 24. The
two raises are 68 % and 86 % of the body's full raise of 28 (version 16's take); P3's verdict for both weapons
was 14.

The keys, all in `[Aim]`:

| Key | Row's number | Design range | Without the key |
|---|---|---|---|
| `fHeightPistol`, `fHeightRifle` | `stand` | -15 to 0 | `fHeight` |
| `fSneakHeightPistol`, `fSneakHeightRifle` | `sneak` | -15 to 0 | the class's `stand` |
| `fSneakWalkRaisePistol`, `fSneakWalkRaiseRifle` | `raise` | 0 to 28 | `fSneakWalkRaise` |
| `fSneakHeightTime` | the time of `q` | 0.1 to 0.6 s | 0.25 |

- An INI of version 18 has none of the seven keys, so both rows are `fHeight`, `fHeight`, `fSneakWalkRaise`,
  and the DLL shows version 18's pictures. With the copy's INI as it is that is -10, -10, 14 for both classes.
  `fHeight` and `fSneakWalkRaise` stay as the value for both classes; with all six class keys set they no
  longer act.
- The class is the one the aim began with, as the zoom's is since version 2 (`ClassOf`: weapon types 3 and 4
  are the pistol's row, 5 to 9 the rifle's). So when a weapon is put away under a held aim, the height leaves
  along the row it came in on. The row can only change at the start of an aim.
- `q` follows the sneak bit of the movement word the engine was given (`mv_out`, bit 0x400, without the swim
  and fly bits), the bit the sneak walk's rule and the dynamic camera's sneak row read. It moves at 1 /
  `fSneakHeightTime`, the same both ways. In a state the plugin does not own, and in the first frame after a
  load, it is the state's at once, so the height is in its place when the camera comes back.
- `fSneakHeightTime = 0.25` (Claude; nothing is measured). Only the rifle's row uses it now: 5 units between
  -10 and -15, at most 0.5 units a frame at 60 fps. Why not longer: when the player stands up, the camera's 5
  units up are what keeps the rifle's head in the picture (at -15 standing it is cut by about 140 px), so a
  camera slower than the body cuts the head for a moment. A camera faster than the body shows the head lower
  for a moment, which cuts nothing.
- The sneak walk's rule is on while one of the two raises is above 0. A large body takes the same rows (Claude):
  its aim side and aim distance are its own, and no take has looked at its aim height.
- Unchanged: the side, the forward move, the zoom, the dynamic camera, the sneak walk's two times, and when the
  plugin owns the camera.

The cost is the one of "Sneak walk at aim" and "Aim height", with larger numbers for the rifle. The
crosshair's point moves with the camera by the same number of units at every distance: 24 units (34 cm) up
when the rifle's sneak walk starts and down when it ends, 1.0 degree at 20 m and 6.4 degrees at 3 m; 19 units
for the pistol (0.8 and 5.1 degrees); 5 units when the player sneaks or stands up at aim with the rifle (0.2
and 1.3 degrees). With 14 the user called the step acceptable (P3, "The verdict"). The largest rise at an
aim-in is now 37 units within `fInTime`: pose C at strength 2 with a drawn weapon rests at -28, and the rifle's
sneak walk aims at 9. Version 18's take saw the standing aim-in's 18 units glide without a jerk.

Not chosen:

- The camera follows the head bone. "Sneak walk at aim" kept that for the case that the state rule gets a third
  row. The six values do not put the head at one place in the picture: the hair's top is 20 to 30 px under the
  edge standing, about 100 in the sneak walk and 209 to 272 in the still sneak. A follow rule with one margin
  gives other pictures than the ones the user picked, and a margin per state is this table again with the
  skeleton read on top of it. It stays the answer if more states with a cut head turn up.
- Six cells with a spring to the cell's value. The user judged the sneak walk's glide in P3 as it is, with its
  two times; the row keeps version 16's rule and adds one weight.
- A weight that glides between the pistol's row and the rifle's. A change of weapon takes longer than the
  aim-out (0.275 s), so the aim weight is zero when the class changes.
- The verdict's values as the built-in ones. A DLL that changes the pictures without a key cannot be told from
  a faulty one in the take's first item.

Not known, for the take:

- The time of `q`. Read from a 60 fps clip of the rifle at aim, sneaking and standing up: on the way up, whether
  the head is cut for more than two frames; on the way down, whether the picture sinks before the body. Tuned
  inside the range if one of the two is seen.
- The aim-in in the rifle's sneak walk (37 units): whether it reads as a jerk.
- The standing walk at aim. P3's take saw the head in the picture there in one still per weapon, at height -15.
  With the pistol standing still the hair's top is 20 px under the edge. A clip tells whether the walk's bob
  cuts it; if it does, that is a seventh value and a question for the user.
- A large body's aim pictures with the rows.

Built as version 19 (2026-11-29, night, heavy lane; `plugin/README.md`, "Version 19"): `cam::AimRow`, `RowOf`,
`StanceHeight` and `RowHeight` in `camera_math.h`; the two rows and the time in `config.h`; `HeightStep` in
`main.cpp`, with the class kept where the zoom is set. No new hook, no new engine address, no call into the
game. The frame log's last three columns are `aim_cls` (the class the height is taken for), `sneak_q` (`q`) and
`aim_height` (the height at full aim of the frame). Tests: 1,286 checks, 0 failures (1,197 in version 18).

## When the plugin owns the camera

Owned: third person (player+0x64A set and +0x64C set), no VATS, no dialogue menu, vanity flag not
held, not seated, scope flag clear, Pip-Boy closed, alive, not knocked down. The vanity flag counts
once it has been set for 0.3 s: a tap of the view key raises it for a few frames (seen in the
probe).

In any other state the position layer is off at once (the engine's camera is shown as it is), u
falls at the aim-out rate without being shown, and the FOV follows the first/third rule above. In
third-person states the plugin does not own (vanity, seated), an aim weight that is still falling
keeps shaping the FOV until it is zero, so the FOV does not jump. (Claude)
On a loaded game all state starts over and the rest settings are written again.

## Engine facts used

FNV 1.4.0.525. "Checked here" means seen in this project's own measurements. Everything else is
taken from the named source. MC = Modern Camera 2.1 source; JIP = JIP LN source; xN = xNVSE
source; A3PC = its scripts.

The exe's code section is encrypted on disk (Steam stub: entropy 8.00, entry point in `.bind`),
so no code fact can be checked against the file. The plugin checks in the running process at
load and writes the result to `NVCombat.log`: every call site must be a call, and a site that
calls another game function than expected is not patched.

Used by the plugin's first run without a fault (43,275 camera frames, 2026-11-23): the player
pointer, both `UpdateCamera` call sites, the camera node layout, the 16 other FOV call sites, the
world scene graph fields, the player view flags and FOV fields, the process fields, the weapon
record offsets, the six game settings, the chase distance, the vanity flag, the frame time, and the
xNVSE messages for a loaded game, the end of plugin loading and the exit. Read in every frame but
not yet seen in their other state: VATS mode, the dialogue menu byte, the Pip-Boy mode, the scope
flag, the sit state, life state and knocked state.

| Fact | Value | Source |
|---|---|---|
| Player | pointer at 0x11DEA3C | MC, JIP |
| `PlayerCharacter::UpdateCamera` | 0x94AE40 | xN |
| World FOV call in it | 0x94AF2E calls `BSSceneGraph::SetCameraFOV` (0xC52020) with player+0x670, every frame, both views | MC |
| Camera node writes in it | position call 0x94BDC2 (to 0x440460), rotation call 0x94BDD5 (to 0x43FA80); the rotation call is the last write of the frame | MC |
| Camera node layout | local rotation +0x34 (3x3; column 0 right, column 1 view direction, column 2 up), local position +0x58 | MC |
| Other world FOV calls | 17 more call sites of 0xC52020 (list `kOtherFovSites` in MC); 0x86EB8B repeats the world FOV every frame | MC |
| World scene graph | pointer at 0x11DEB7C; its camera +0xAC, the camera's FOV +0xBC | MC |
| Player fields | heading +0x2C, position +0x30, third person +0x64A, wants third person +0x64C, scope (also Pip-Boy) +0x64F, world FOV +0x670, first-person FOV +0x674, disabled controls +0x680 | MC, JIP |
| Player camera fields | camera collision phantoms +0x21C, third-person camera position +0xD58, first-person camera position +0xDD4, camera position +0xDE0, iron sight node +0xE34 | JIP |
| Aim state | high process +0x228 `isAiming`, +0x135 `isWeaponOut`; process virtuals `GetIsAiming` +0x404, `IsWeaponOut` +0x454, `GetWeaponInfo` +0x148 | JIP, xN |
| Weapon drawn | `Actor::IsWeaponDrawn` 0x8A16D0 | MC |
| Weapon record | `eWeaponType` +0xF4, flags1 +0x100 (0x4 has scope), sight FOV +0x110, flags2 +0x12C (0x2000 scope from a mod) | JIP |
| Game settings (value at address + 4) | `fOverShoulderPosX` 0x11CDC5C, `fOverShoulderPosZ` 0x11CDC44, `fVanityModeWheelMin` 0x11CDA94, `fVanityModeWheelMax` 0x11CDE14, `fChaseCameraMax` 0x11CD568, `fDefaultWorldFOV` 0x120315C, `fIronSightsFOVTimeChange` 0x11CE870; the rest in JIP `internal/settings_enum.h`. Since version 10 also `fAutoAimMaxDegrees3rdPerson` 0x11CE780 (found by its name in the game's image) | MC, JIP |
| Chase distance | global 0x11E0B5C; wheel handling in 0x9445B0, skipped when the check called at 0x945A34 returns true | MC |
| Other states | vanity flag 0x11E07B8; VATS mode at 0x11F2250 + 8; menu shown bytes at 0x11F308F (dialogue 0x3F1); Pip-Boy mode at interface manager (pointer 0x11D8A80) +0x4BC; sit/sleep state virtual +0x214 | MC |
| Frame time | `TimeGlobal` 0x11F6394, seconds passed +0x0C | JIP |
| Scale | `TESObjectREFR::GetScale` is 0x567400 (thiscall, float result): the reference's float at +0x3C, times the base record's height when the base form (+0x20; 0x7AF430 returns it) has type 0x2A (NPC record +0x1F4, through 0x944300) or 0x2B (creature record +0x13C, through 0x567470); the type byte is the form's +4 (0x401170). 0x567490 after it is the setter (JIP LN patches it at 0x5674D5 in `lab`) | read from the game's image 2026-11-27 (`tools/fnv_mem.py`); the console's `GetScale` gave 1.10 in T-45d and 1.00 in the jumpsuit in the take of that day; the plugin's own read is first seen in version 9's frame log (`pa_scale`) |
| Where the side setting is read | `fOverShoulderPosX` (0x11CDC5C) is named at four places in the image: code at 0x94B610 and 0x94B660, both in `UpdateCamera` between the world FOV call (0x94AF2E) and the camera node writes (0x94BDC2), and two data words (0xF5B8C3, 0xFCCBF4) | read from the game's image 2026-11-27 |
| The look heading of a frame | `UpdateCamera` stores it first of all: 0x94AE80 calls the player's virtual +0x2BC (the heading plus the seated rotation) and 0x94AE88 writes the result to the global 0x11E076C; the pitch follows at 0x94AE99 (0x931D70, to 0x11E0764). The world FOV call, where the plugin's camera frame starts, comes after that (0x94AF2E). Everything later reads the global and not the player: 0x94B12D (first person), 0x94B4DB (third person: the global plus the orbit yaw 0x11E0B60 is the camera's yaw) and 0x94B89C. So a seated rotation the plugin writes in its camera frame reaches the camera one frame late, and a value it writes into the global reaches the camera of the same frame. Two more places store the global the same way: 0x9468EE (in the function that starts at 0x9466D0, not read) and 0x953AA8 (in 0x953060, the turn of the view to a talk's speaker). The image names the global at one more place, 0x945CCF in the control function 0x9445B0, not read | read from the game's image 2026-11-29 (`tools/fnv_mem.py`, the image of 2026-11-25); used by version 17's rule for the getting up; not seen in the game yet |
| The view key | control 0xD, handled in the player's update (0x942C46 to 0x942E05, in the function that starts at 0x93E860). The first frame it is down with the vanity flag clear: 0x950110 with 0 (third person wanted), the flag 0x11E07B8 set, the chase distance stored in 0x11E0BBC (0x942CED), player+0x64B kept in 0x11E0BC0. Every frame it is down: the frame's seconds added to 0x11E07C8. The first frame without it: the flag cleared; if 0x11E07C8 is under `fVanityModeDelay` (0x11CDE8C, 0.25) and the chase distance equals 0x11E0BBC (0x942D82; skipped when 0x4B71D0 returns true, not read: its first test is the byte 0x11D8A84, 0 in the image) and 0x11E0BC0 is set, 0x950110 switches the view. 0x950110 writes player+0x64C. The wheel's part of 0x9445B0 (0x945A17 to 0x945C04) changes the chase distance by `fVanityModeWheelInMult` and `OutMult` (0x11CDC98, 0x11CD2AC) and limits it only in a frame with a wheel step | read from the game's image 2026-11-29 (night); it fits version 17's frame log (`reference/wildcard/p4/v17/motion/view1-frames.csv`: `chase` 140.015 at the press, 140.019 at the release, no switch); version 18's rule rests on it; not seen in the game yet |
| The crosshair's point | each frame 0x964260 casts a ray from player+0xDE0 (0x5DF5B0 returns it) along the scene camera's view axis, `fAutoAimMaxDistance` (0x11CED64) long, and stores its end at player+0xD30 (0x964A92); in VATS playback and in the vanity camera the ray follows the player's own angles from eye height | read from the game's image 2026-11-27 |
| Where a shot is turned | 0x965620 (thiscall on the player; seven stack arguments: the projectile, a reference, pointers to the projectile's heading and pitch, a pointer to its place, two floats), called at 0x9BD9E2 in the projectile's 0x9BD860, also at 0x962F31 and 0x9A6C16: target angles from the projectile's place to the point at player+0xD30 (or to the target of 0x963730, player+0xD2C), minus the projectile's own, each limited and added | read from the game's image 2026-11-27 |
| The limit of that turn | `fAutoAimMaxDegreesMelee` (0x11CE90C) without a gun, `fAutoAimMaxDegreesVATS` (0x11CFC20) in VATS, `fAutoAimMaxDegrees3rdPerson` (0x11CE780) when 0x524D10 returns player+0x64B set, else `fAutoAimMaxDegrees` (0x11CFAF8); degrees, per axis; `lab`'s values 90, 15, 10, 3. No turn while aiming with a scope (weapon tests 0x4AD010, 0x4AD030 and weapon mod effect 0xE). 0x966576 is the only code place that names the third-person setting | read from the game's image 2026-11-27; the limit of 10 fits the holes of P1's take (`reference/wildcard/p1/shot_geometry.txt`); version 10's frame log shows the setting (`gs_shot_max`) and the point (`d30_x` to `d30_z`) |
| Other over-shoulder settings | `fOverShoulderOffsetPointX` (0x11CDA34, 98.4 in `lab`), `fOverShoulderOffsetPointZ` (0x11CD31C, -24.8), `fOverShoulderOffsetPointZoomingX`, `Y`, `Z` (0x11CD780, 0x11CDF50, 0x11CD174; 0, 10000, -10), `fOverShoulderStartBlendDist` (0x11CD844, 40000), `fOverShoulderRotMult` (0x11CDDFC, 0.6), all named only inside `UpdateCamera` (0x94B59A to 0x94BB24). What they do was not read | found in the game's image 2026-11-27 |
| A written side in the same frame | the camera stands at the new side in the frame in which the side was written at the world FOV call (eight changes through the INI) | checked here (frame log of the take of 2026-11-27, `reference/wildcard/p1/side_seen_s6_take.txt`) |
| Side and height with a scaled body | the camera is 0.9963 times `fOverShoulderPosX` to the right of the eye point (first-person eye offset from the player's position), the same at scale 1.00 and 1.10; the body's scale raises the camera (about 12 units at 1.10). The factor's cause was not read | checked here (the same frame log) |
| Console open | byte at 0x11DEA2E. The main loop stores it: the calls of 0x703D50 at 0x86E703 and 0x86E7EA are each followed by a write of AL there; 0x703D50 asks the object 0x71B160 returns (the console, by xNVSE's name for that function, from memory) through 0x4A4020. The byte is tested at five places after them (0x86EA24, 0x86EA70, 0x86EC33, 0x86EE22, 0x86F8C6), each skipping a block while it is set. The image holds no other reference to the address | read from the game's image 2026-11-26 (`tools/fnv_mem.py`); not seen in the game: version 8's frame log column `console` shows it in port step S3b |
| xNVSE messages | `kMessage_PostLoadGame`, `kMessage_MainGameLoop`, `kMessage_DeferredInit` | xN |
| What A3PC writes | the six settings named under "Decision", every frame, then one wheel notch | A3PC |
| Wheel min equal to max | the engine's camera becomes a non-number | MC notes |
| Engine aim zoom | world FOV goes to the weapon's sight FOV; no camera move; pistol about 4 frames, rifle about 12 | checked here |
| FNV's FOV number | horizontal angle of a 4:3 picture; 65 is 80.7 degrees at 16:9 | checked here |
| Third-person turn speed | 0.002 rad per count times FOV / 75 | checked here |
| Call sites at load in `lab` | all 18 call the expected game function, except the camera position and rotation calls, which JohnnyGuitar owns at load and itr-nvse takes after all plugins have loaded. Both chain: the plugin's rotation hook ran in every frame | checked here |
| Process virtuals | `GetIsAiming` reads +0x228, `IsWeaponOut` +0x135, `GetWeaponInfo` +0x114 (first bytes of the three functions in the process) | checked here |
| Chase camera | camera = player position + (`fOverShoulderPosX` right, chase distance back, eye height + `fOverShoulderPosZ` up) in view axes; first-person eye at (0, -3.74, 118.0) from the position | checked here |
| player+0xD58 | holds the over-shoulder offset (PosX, 0, PosZ), not a position | checked here |
| Written chase distance | taken in the same frame and kept | checked here |
| View switch by the key | the engine moves the camera between the eye and the chase distance, 68 to 74 units per frame at 60 fps, both ways; +0x64C changes first, +0x64B is set during the move, +0x64A changes in the frame after the move ends. 3 frames at chase distance 215, 1 frame at 53. In first person the chase distance stays what it was (215); a load sets 53.147. Whether the rate is per frame or per second is not known (only 60 fps takes) | checked here |
| Idle vanity camera | sets the chase distance to `fVanityModeForceDefault` | checked here |
| Pause menu | no camera frames (`UpdateCamera` is not called) | checked here |
| 9mm Pistol record | type 3, sight FOV 65, flags1 0x04, flags2 0x2008 | checked here |
| Values in `lab` before any write | `fOverShoulderPosX` 40, `fOverShoulderPosZ` -10, wheel 30 to 250, `fVanityModeForceDefault` 300, `fChaseCameraMax` 120, `fDefaultWorldFOV` 75 | checked here |
| Game frame rate in `lab` | about 163 fps with the display at 60 Hz and `iPresentInterval=1` (frame time 6.1 ms; game time equals real time) | checked here |
| Back to a wall | the engine pulls the chase camera to 10 to 12 units behind the eye point and stops drawing the player's body; +0x64A and +0x64C stay set | checked here |
| Conversation, start in third person | +0x64B clears, one frame later +0x64A and +0x64C clear together, the dialogue menu byte is set two frames after that (at 143 fps); the engine's FOV goes to about 52 | checked here |
| Conversation, end | 0.25 s after the dialogue menu byte clears, +0x64B and +0x64C are set and +0x64A one frame later, if the talk started in third person; a talk started in first person ends in first person | checked here |
| View key to first person | +0x64C clears first, while +0x64A is still set (log reason "view switch" alone) | checked here |
| Held R | holsters without aim; ignored while aim is held; a tap is reload when a weapon is out | checked here |

## Files

- Source: `plugin/` in this project. Working name NVCombat (`NVCombat.dll`); the same DLL later
  holds cover, dodge and hit reactions (`MODLOG.md`, "Where the rebuilt mechanics run").
- The plugin declares the small xNVSE interface it needs itself and calls the game by address, as
  Modern Camera does; no SDK headers are copied in.
- Compiler: Visual Studio Build Tools 2019 on this PC (MSVC 14.29.30133, x86 compiler and libraries
  present, Windows SDK 10.0.26100 with x86 libraries). `cl /nologo /O2 /MT /EHsc /W3 /LD`, x86.
- Installed as MO2 mod "NVCombat": `NVSE\Plugins\NVCombat.dll`, `NVSE\Plugins\NVCombat.ini`, the
  tweaks fragment.
- `NVCombat.ini`, read again when the file changes, so numbers are tuned without a restart:
  `[Camera] bEnable, fRestFOV, fRestSide, fRestHeight, fRestDistance, fSwitchFovTime, iSwapKey,
  fSwapTime, fShotMaxDegrees` (the last since version 10; built in as 60);
  `[Aim] bEnable, fInTime, fOutTime, fDistance, fZoomPistol, fZoomRifle, iSignal, iEyeSource`, since version
  16 `fSneakWalkRaise, fSneakWalkInTime, fSneakWalkOutTime`, since version 17 `fSide` (built in as 38), since
  version 18 `fHeight` (built in as -15);
  `[Dynamic]` (version 17; built in as off; the keys are listed under "Dynamic camera", "The build");
  `[PowerArmor] bEnable, fMinScale, fAimSide, fAimDistance` (version 9; built in as on);
  `[Debug] bLog` (one CSV row per camera frame in the game folder), `bProbeFov`, `iProbeWrite`,
  `iProbeSwap` (probe switches). A missing file leaves both layers off. A value outside its range above still
  applies and is reported in the log.
- Every hook is a call-site patch that keeps and calls the previous target (the game or another
  plugin). At load the plugin logs who owned each site, and again after all plugins have loaded.
- Game memory is read under one exception handler per camera frame; after five faults the plugin
  passes every call through unchanged and says so in the log.
- Build, tests, install, stages and log columns: `plugin/README.md`. `plugin\build.cmd` runs a
  host test of the rules against this file's numbers and a stub test that plays stages 0 to 2
  through the built DLL in a fake game image; `python plugin/install_mo2.py` installs into MO2.
  Sources and licences: `plugin/THIRD_PARTY.md`.

## Build order

One source, three stages switched in the INI. Heavy lane writes and compiles; light lane records
and measures with the survey's scripts (`tools/fnv_drive.py`, `tools/survey_measure.py`) and tunes
numbers inside the ranges above. Anything outside a range, or a failing item that tuning does not
fix, goes back to the heavy lane. The four survey mods stay disabled in `lab`.

Stage 0, probe (`[Camera] bEnable=0`, `[Aim] bEnable=0`, `bLog=1`): changes nothing, logs per
frame: the flags and fields above, the engine's FOV at each call site, the node's position and
rotation, both aim candidates, the weapon's type, flags and sight FOV, the three camera position
fields, the chase distance, both clocks. One F02 take on the vanilla camera plus a few seconds
sneaking and looking 30 degrees down. It answers:

1. Which aim candidate rises on the first frame the engine's FOV leaves 75 and falls on the first
   frame it turns back, in third person.
2. Sight FOV and type of the 9mm Pistol and the Varmint Rifle (expected 65 and 45, 3 and 5).
3. Which source gives the eye point in third person, standing and sneaking.
4. After the rest distance is written (one write, done when `[Debug] iProbeWrite` is changed to 1
   while the game runs): how many frames until the camera is there, and b for 215.
5. With 65 passed at every world call (`[Debug] bProbeFov = 1`): is the camera's FOV (+0xBC) ours
   at the end of every frame, and which sites passed another value.
6. Seconds passed against real time: in play, in the pause menu, and with `sgtm 0.5`.

### Probe results

From the heavy lane's first run of the plugin on 2026-11-23 (a smoke run on Save 3, not an F02
take). Evidence: `reference/fnv/probe/smoke-20261123-NVCombat.log` and
`smoke-20261123-frames.csv` (frames 1 to 3000, 21850 to 21910, 29800 to 30400, 40400 to 40750 of
the run).

| Question | Answer | State |
|---|---|---|
| 1 | Both candidates and the FOV fallback turn on and off in the right frames (pistol, two cycles: frames 1817 and 2031, 40476 and 40691). Use the process flag. | answered for the pistol; repeat with the rifle in the F02 take |
| 2 | 9mm Pistol: type 3, sight FOV 65. Varmint Rifle: type 5, sight FOV 45, flags2 0x3008. | answered (stage 0, 2026-11-23) |
| 3 | `dd4` follows the player moving and drops about 40 units sneaking; `head` ignores sneaking and `b_head` falls to 87 looking down. `iEyeSource = 0` set. | answered |
| 4 | The camera is at the new distance in the frame of the write (within 1 unit) and exact from the next frame; it stayed for the 3 s logged. b for 215 is 207.6 at the test spot. | answered |
| 5 | Ours at the end of every frame (5486 frames). Sites 0x86EB8B and 0x872B6B pass the engine's value every frame; no site passed another value. | answered |
| 6 | In play, game seconds equal real seconds; the pause menu runs no camera frames; with `sgtm 0.5` `dt_game` is half of `dt_raw` and the camera `dt` follows real time. | answered |

Left for the light lane before stage 1: questions 2 (rifle), 3 and 6 (`sgtm 0.5`), in one stage 0
F02 take plus a few seconds walking, sneaking and looking 30 degrees down. If question 3 shows
that player+0xDD4 follows the player, set `iEyeSource = 0` and say so in the Log; nothing else in
the plugin depends on these three answers.

Stage 1, rest (`[Camera] bEnable=1`): take F01. Pass: hip FOV, the three rest items, the turns
close as before. Also by eye: first/third switch both ways, a conversation, the Pip-Boy, sitting,
a wall behind the player.

Stage 2, aim (`[Aim] bEnable=1`): take F02. Pass: every aim row of "What FNV has to match". By
eye: a tap on aim, aim with a wall on the right and with the back to a wall, aim while sneaking,
view key and Pip-Boy during aim, a scoped weapon. "Holster during aim" was on this list and is
dropped: the engine ignores a held R while aim is held ("Decisions after step 3").

Then first-slice step 3 as written in `MODLOG.md`, plus, with the aim camera on: recheck (a) at
2 m and 10 m again, 30 m on a target that shows hits, the corner test, the mouse turn per count
while aiming, and F02 once without the frame limit (`MODLOG.md`, "Frame rate").

### Aim framing sweep (light lane)

Plugin version 2 or later (the log's first line). Save 3 loads with nothing equipped: the log says
"weapon none: nothing equipped (fists)" and no aim camera runs. Equip before any aim check
(`player.equipitem 000E3778`, rifle `0007EA24`) and see the log line "weapon 000E3778" first.

1. From Save 3, standing where it loads, third person, 60 fps limit, 1600x900. For `fDistance` 56,
   45, 40, 35, 30 (edit the MO2 INI; it is read again within 0.5 s while camera frames run): pistol
   drawn, hold aim at least 0.5 s, full-size screenshot, release. Then the same five with the
   Varmint Rifle.
2. Read on each screenshot: the head's rightmost x; the head's top y, or, if the head touches the
   left edge, the y where its top meets x = 0; the muzzle; whether the near plane cuts the head,
   hair, shoulder or weapon (a hole or a flat cut). From `NVCombat_frames.csv` at full aim: `u` 1,
   `b_dd4`, `advance`.
3. Choose the value whose pistol rightmost x is closest to 247, among values where nothing is cut
   with either weapon; on a tie the larger value. If x 295 or less is not reached at 30 without a
   cut, stop and hand back.
4. Set it in the MO2 INI and record one F02 take with it (far scale, timings, centre, rest after
   aim; all are expected to stay as measured at 56).
5. Write the readings as a table in the Log: value, pistol x and y, rifle x and y, cut or not. The
   head-top row is recorded pass or fail and does not choose the value (Decision 2 under "Aim
   framing").

Then redo with the pistol equipped the by-eye items that were done with fists on 2026-11-23 (log
of that session: `wpn_ref` 0 from load until frame 43338): aim hold and release, a tap on aim,
sneak then aim, holster while aiming, the wall cases (front, right, left, behind-left, back to the
wall), view key during aim, Pip-Boy during aim. The scoped revolver, the rifle aim and the view
switches of pass 3 had a weapon and stand.

Position reads for recheck (a) at 10 m and 30 m: `pos_x`, `pos_y`, `pos_z` in
`NVCombat_frames.csv` give the player's position every frame; the console is not needed. The mouse
turn per count while aiming comes from the same file (rotation `r0` to `r8` against the counts
`fnv_drive.py` sent).

### Other decisions of 2026-11-23 (second heavy session)

- Aim on/off log lines: not buffered (every log line is flushed) and not a stage difference. In the
  passes without them, nothing was equipped: Save 3 loads with fists, the high process's weapon
  entry (+0x114) is empty, so the weapon class is none and the plugin correctly gave no aim camera
  (`byeye2/02-aim.png` shows raised fists and no ammunition counter). Version 2 writes the weapon
  line after every load ("weapon none" included) and one line each time the engine aims without
  the aim camera, with the reason (fists, melee or thrown, built-in scope, weapon not drawn, camera
  not owned). The stub test checks these lines.
- Near scale 3 to 4 % above Mafia (1.5475 and 1.954 against 1.49 and 1.91): accepted. Not a pass
  item. Near over far is 1.084 (pistol) and 1.090 (rifle), under the 1.11 this design predicted for
  the test spot, whose store front is closer than Mafia's facade.
- Rest distance: `b_dd4` reads 211.3 (= 215 - 3.74, the full written distance) in the frames where
  the plugin takes or hands back the camera, and 203 to 206 in play. So the engine reaches the
  written distance and then holds the camera about 6 units closer; the cause is not identified
  (the engine's camera collision margin is one candidate, unverified). Accepted: the rest framing
  rows pass and 205 to 206 is inside the range. No change.
- F01 turn sums (313 and 335 against vanilla 349 and 339): no tolerance; information only. The take
  sends 3142 counts, one full turn at the vanilla FOV 75, and the engine scales third-person turn
  speed by FOV / 75, so at 65 the camera turns 3142 x 0.002 rad x 65 / 75 = 312 degrees. The left
  sum 313.2 is close to that (roughly: the orbit should make the picture turn a little less); the
  right sum 334.8 is not explained. The hip FOV row already checks the
  picture. A later F01 at FOV 65 sends `--counts-per-turn 3625` for a full turn.
- Shoulder width at aim: no such row exists in "What FNV has to match" (Mafia's aim frame cuts the
  body), so nothing is measured. Body scale at aim is covered by the two head rows.

### Decisions after step 3 (2026-11-23, third heavy session)

Measured in the game: plugin version 2, `fDistance` 45, Varmint Rifle, no frame limit (about 143
fps), Goodsprings. "Engine alone" below means `[Camera] bEnable = 0`, `[Aim] bEnable = 0` and
`iProbeWrite = 9`: the plugin only logs, and the engine has the values found before any write (side
40, height -10, chase distance 53.1, wheel 30 to 250). The Stewie's Tweaks fragment stays loaded in
that state, so "engine alone" is not a game without the mod folder. Evidence:
`reference/fnv/probe/heavy3/` (screenshots, `heavy3-frames-reduced.csv`, `heavy3-NVCombat.log`,
the scripts in `scripts/`).

- Back to a wall: accepted for the first slice, no change. With the character's back against a
  metal wall, the engine's camera sat 12.1 units behind the eye point with the plugin on (the
  plugin's advance was 0) and 9.9 with the engine alone; in both the body is not drawn and the
  picture is the view from the head (`B-1-on-rest`, `B-2-on-aim`, `B-3-engine-rest`,
  `B-4-engine-aim`). So this is the engine's camera collision, which this design keeps on purpose,
  and the plugin adds nothing to it. A camera that stays outside the body in tight places would
  replace that collision. It is decided in feature 7 (cover), where a wall next to the player is
  the main case. Mafia's camera with the back to a wall is not measured; clip M04 now asks for it.
- View after a conversation: the engine returns to the view the talk started in; no change. Talk
  started in third person, four runs (Easy Pete starts it; the player starts it with E; the same
  with the pause menu opened and closed during the talk; the engine alone): third person again
  0.25 s after the dialogue menu closes, and the plugin owns the camera from that frame. Talk
  started in first person (view key first): first person after. The light session's talk ended in
  first person because it started there: its hand-back line gives the reason "view switch" alone,
  which is what the view key writes; a talk started in third person writes "first person, view
  switch" (four of four here). That session's frame log is gone, so the key press itself is not on
  record. After a talk in third person the engine's FOV is still on its way back from the dialogue
  zoom (about 52); the plugin passes it with the ratio kept, as designed (54.53 in, 47.26 out).
- Holster while aiming: nothing to fix. The light session's by-eye script tapped R (`key 0x52`),
  which is reload; with a full magazine it does nothing. Holster is a held R. Held for 1.2 s while
  aim is held, the weapon stays out, with the plugin on and with its layers off, and it is still
  out after aim is released. Without aim the same hold holsters (the weapon is away 0.47 s after
  the wanted state drops) and a tap draws again. The plugin has no input hook.
- Recheck (a) at 30 m: taken out of the first slice. A bullet mark at 30 m is 2 to 5 px in a
  1600x900 picture and recoil moves the view between frames, so the picture cannot judge it. 2 m
  and 10.23 m pass, and those are the distances where a wrong start point of the projectile shows
  most: a start point beside the camera gives an error that is constant in game units (shots
  parallel to the view axis) or zero at the surface aimed at (shots aimed at the point under the
  reticle), so its angle on screen falls with distance. It is measured in feature 4 (damage model),
  which needs a hit log in the plugin (which shot hit where); 30 m is then read from that log.
- Corner test: taken out of the first slice; it is information for feature 7 and is done in that
  feature's survey, which needs a placed corner anyway.

## Sources read

- Modern Camera (xNVSE) 2.1 source, `D:\Modding\FNV\_downloads\source\` (zip). Its `LICENSE` is
  MIT and its README says so. The MODLOG's earlier line "no reuse without asking" came from the
  Nexus page's permission box. The plugin is written new; if a routine is taken from this source,
  its copyright notice goes into `plugin/THIRD_PARTY.md`. Credit the author on any release.
- JIP LN NVSE source, commit 5a30ac4 (2024-05-25), `D:\Modding\FNV\_downloads\source\JIP-LN-NVSE`.
  GPL-3: facts (addresses, offsets) only, no code copied.
- xNVSE source, commit dfb7928 (2026-11-13), `D:\Modding\FNV\_downloads\source\xNVSE`. Facts only.
- A3PC 2.03 scripts in its MO2 mod folder.
