# Movement code design (feature 3)

Decided 2026-11-25, heavy lane. Replace this file when the design changes; do not append.
Inputs: `reference/mafia-de-movement.md` (starting values, last table), `reference/fnv-movement.md` (the
survey), `MODLOG.md` ("The Mafia clips measured, the targets and the four questions"), `SPEC.md` ("How
references are used"), and the sources under "Sources read". Lines marked (Claude) are choices without a
measurement and are open to change. Numbers marked "start" are starting values: the user's play test
decides what stays.

State (2026-11-25, night): steps M1 and M2 and the probes of stage M0 are built (NVCombat version 6) and
have run in the game. The user judged M1 on 2026-11-25: walk 119, run 266 and sprint 431 stay, people keep
119. M2 was measured as configuration `m2` and judged by the user from the review video on 2026-11-25 (nothing
bothered the eye); the open settings were then decided by the heavy lane ("Open"). Version 7 (late night)
adds `fDecelAim` and probe T; probe T has run ("Probe T, results"). M4 and M5 are not built: the user
stopped all work that night to install the Wild Card list first (`NOTES.md`, "Decisions"). Added 2026-11-29:
the getting up after a knockdown is decided and built with plugin version 17 ("M3", "The getting up"; host and
stub tests pass; taken in the game the same evening, the view holds). Added 2026-11-28:
M3 is built as plugin version 11, for every third-person state ("M3", "As built"; the list's part and the test
are in `docs/feature-plan.md`, "P2"). Its first run in the game that night showed a mouse turn spinning the
view; version 12 repairs it ("M3", "The mouse turn"; host and stub tests pass; not run in the game). Added 2026-11-26:
"Agility", a rule designed that day and built the same night as version 8 (host and stub tests pass; not run
in the game, port step S3b is its first run). Since 2026-11-26 the weights are half the first ones (the M2
table), and version 8's built-in values equal them. Every fact marked
"read here" comes from the copy of the exe's code (`tools/fnv_mem.py dump`); "probe" marks what was seen
in the game on 2026-11-25, with the files in `reference/fnv/probe/move/m0/`. The answers to P1 to P6 are
in "Probes of stage M0"; what they change for M2 and M4 is in "What the probes add".

## Decision

1. The three speeds are set by the plugin, at the two places where the engine calls its speed formula
   for people. Creatures keep the engine's speeds. Sprint is Enhanced Movement's perk, times 1.62.
2. Acceleration and the stop are one number per actor, the current speed, which the plugin moves toward
   the speed the engine wants. The plugin gives that number to the engine where it picks the animation.
   The engine sets the animation's pace from it, so the feet keep pace with the ground.
3. After the keys are released the plugin keeps the player's movement flags set until the current speed
   has fallen. That is what carries the actor the last metre.
4. The body turns by the player's real heading. The view is kept by the engine's own orbit angle, which
   the engine adds to the heading when it places the camera. Skeleton nodes are the fallback.
5. Enhanced Movement sets its sprint through the engine's own run speed, so the plugin's speed code
   sits behind it and turns its one-frame change into a ramp. Nothing of the mod is rewritten.

Order of work, each step played by the user before the next one starts: M1 the three speeds and sprint,
M2 start and stop, M3 the turn, M4 people other than the player, M5 start and stop animations by eye.

## How the engine moves an actor (read here)

One chain for the player and for people. Addresses are FNV 1.4.0.525.

1. Input to flags. The player's control function (it holds 0x941B60 and 0x9426AE) reads the four
   movement controls and builds a 16-bit word: 1 forward, 2 backward, 4 left, 8 right, 0x100 walking,
   0x200 running, 0x400 sneaking. Opposite keys cancel. It hands the word to
   `PlayerMover::SetMovementFlags` (vtable 0x109297C + 0xC) by the call at 0x941D4B. That call is the
   only place the keyboard's movement reaches the engine. People get their word from the AI through
   `ActorMover::SetMovementFlags` (vtable 0x109223C + 0xC, function 0x9DE060).
2. Flags to a speed. `Actor::GetWalkSpeed` (0x884DC0) and `Actor::GetRunSpeed` (0x884EB0) return a value
   cached in the process (`cachedValues` +0x38 and +0x3C, valid bits 0x1000 and 0x2000 at +0x44). When a
   bit is clear they call `Actor::CalculateWalkSpeed` (0x885A50) or `CalculateRunSpeed` (0x885BF0),
   which Character and PlayerCharacter share. Creature has its own two (0x8D4EB0, 0x8D4F10).
3. The formula. `CalculateWalkSpeed` calls 0x647D10 at 0x885B88:
   speed = SpeedMult / 100 x `fMoveBaseSpeed` x leg condition x `fMoveNoWeaponMult` (holstered only)
   x (1 - armor penalty - two-hand weapon penalty) x `fMoveSneakMult` (sneaking only).
   `CalculateRunSpeed` calls 0x647F00 at 0x885D24, which is the walk formula times `fMoveRunMult`, then
   multiplies by the combat controller's run factor, then applies the perk entry point "Modify Run
   Speed" (0x2A) at 0x885D60. Values in `lab`: base 77, run 4, sneak 0.57, no weapon 1.1, two-hand
   rifle 0.1, heavy weapon 0.1, medium armor 0.075, heavy armor 0.15.
4. Speed to animation. `Actor::PickAnimations` (0x895110) chooses the group from the word (forward
   before backward before left before right; the fast groups when 0x200 is set) and reads the speed
   from step 2. It then sets the animation's pace:
   `AnimData::movementSpeedMult` (+0x10C) = speed / the forward animation's own speed.
   The divisor is always the forward clip of the gait (walk or run), also when a backward or sideways
   clip plays, and it is cut to a whole number (0x494300).
5. Animation to position. The distance comes from the clip's root motion at that pace (the survey: the
   speed swings within a step). This last step was not read here: by JIP's names it goes through
   `Actor::Move` (vtable +0x250, 0x8A62B0) into the character controller (`velocity` +0x4F0), and the
   body is moved by Havok's character states (0xCD4000 to 0xCD4B00, where Player Physics hooks).

What follows from the code:

- The speed is the formula's, the pace follows the speed, and the distance follows the pace. A changed
  speed therefore changes the feet with it. This answers the first risk of question 1: no sliding from
  a scaled speed, as long as the speed is changed at step 2 to 4 and not at step 5. Player Physics
  changes step 5 (three calls of 0xD6AEF0 in the character states), behind the animation's pace; that
  would leave the feet out of step with the ground (not seen in a clip).
- The survey's numbers fit: pistol walk 77.2 against 77; holstered 87.6 against 84.7; backward run 305
  against forward 348 with the game's clips and equal with Enhanced Animations, whose backward clip is
  as long as its forward clip. Measured speed over formula speed is 1.00 to 1.04, by clip.
- Probe P1 (does `PickAnimations` run every frame for a moving actor) decides between hooking the speed
  it reads and writing the pace directly; see M2. Answered: it does, so the speed hook stands.

## What the probes add (2026-11-25)

- The player's word always carries 0x40 (JIP: the movement comes from the keyboard). Standing with
  "always run" on it is 0x0240, with it off 0x0040. A direction adds its bit; Shift, "always run" off and
  aim give 0x100 in place of 0x200. A mouse turn while standing adds 0x20 or 0x10, and the mover keeps
  that bit for five frames after the turn ends. A jump puts no bit into this word.
- The mover's call comes once per camera frame, standing and moving, in both views and in the vanity
  camera. It does not come while the pause menu or the Pip-Boy is up (no camera frame comes then either).
- `PickAnimations` runs once per frame for the player, from the control function (0x9426AE), and reads
  the speed once per frame while a direction bit is set and the player is on the ground. In the air it
  reads none.
- For another person it runs once per frame too, from 0x888588, with one speed read per frame while the
  person walks and none while the person turns on the spot or stands. Those calls run on another thread
  than the camera's (9 to 14 such hook calls per frame for all other actors on the Goodsprings street).
  M4's state per actor is read and written there. Whether it is always the same thread is not known.
- The pace is the speed over a whole number per clip: 85 for the walk (holstered and rifle), 81 for the
  pistol's aim walk, 353 for the run (holstered and pistol), 364 for the rifle's run. Measured speed over
  the engine's speed is 1.00 to 1.04 forward, up to 1.09 sideways and backward at the aim walk, and 0.90
  for the backward run.
- In the air the animation does not move the player. After a jump from a run the controller's
  horizontal velocity follows the word and the cached speed directly (run 338.8 gives 343 in the air):
  the key released in the air stops the travel within about 0.15 s, S in place of W turns it around
  within 0.2 s. After a jump from standing a key pressed in the air moves nothing. The jump lasts
  0.83 s. A landing in a run drops to about 82 u/s for two frames.
- The engine calculates a person's two speeds only when something clears them. Drawing, holstering and
  equipping a weapon do; a change of the INI does not. NVCombat clears the player's; a person seen
  walking 20 s after the layer was switched on still had 84.7 (first check, 12 s of rows).

## M1: the three speeds and sprint

How the base speeds are set. Two call-site hooks, both with seven plain arguments and a float result:

| Site | Calls | The hook |
|---|---|---|
| 0x885B88 in `CalculateWalkSpeed` | walk formula 0x647D10 (owner of actor values, weapon, armor, sneaking, holstered, flag, flag) | calls on with the weapon terms removed, then times `fWalkSpeed` / `fMoveBaseSpeed` |
| 0x885D24 in `CalculateRunSpeed` | run formula 0x647F00 (owner, weapon, armor, holstered, flag, sneaking, flag) | the same, times `fRunSpeed` / (`fMoveBaseSpeed` x `fMoveRunMult`) |

- "Weapon terms removed": the weapon argument is passed as none and holstered as false, so neither the
  holstered bonus nor the two-hand penalty applies. Drawing a weapon then changes no speed, as the
  starting values ask. Heavy weapons (type 8 and 9) keep the engine's penalty (Claude: a minigun should
  slow a person; `iWeaponPenalty` 1; 0 removes it too, 2 leaves the engine's rules).
- Everything else in the formula stays the engine's: SpeedMult, crippled legs, armor weight, sneaking,
  the combat controller's factor and every perk. Those are New Vegas rules, not the reference's.
- The two sites are reached only for people (Character and PlayerCharacter). Creatures keep 77 and 4.
  (Claude) Reason: a creature's walk would play 54 % faster and nobody asked for that. Its cost: a
  person now runs at 266 where a creature of speed 100 runs at 308. Open to the user after play.
- `iActors` 1 gives every person the speeds, 0 the player only. Start 1: pillar 1 names NPCs, and one
  rule for everyone is what the user judges. People will walk at 119 in place of 77 to 85, so their walk
  clip plays 1.4 to 1.5 times as fast. That is the first thing to look at in Goodsprings.
- The cached speeds are stale after a change of the settings: when the INI is read again, the plugin
  clears bits 0x3000 on the player's process; other people follow at their next recalculation.
- Expected readings with 119 and 266 set, from the clip factors above: walk 119 to 123, run 270 to 278.
  All inside 5 %. The INI values are trimmed after the first take if a reading is outside.
- Sneak follows from `fMoveSneakMult`: 152 running and 68 walking (the sneak run is 196 now; the sneak
  walk was not measured). Not a target; Mafia's crouch is not measured. Left as it falls out (Claude).
- Moving while aiming: the control function does not set the run flag while the player aims (it tests
  `Actor::IsAiming`, 0x8BBC10, before it sets 0x200), so aiming moves at the walk speed, 119 for every
  weapon. Pistol target 122: met. Rifle target 82: needs the factor 0.69, which is part of M2 (the
  player's state lives there).

How Enhanced Movement sets its sprint (read from its scripts, `tools/esp_scripts.py`):

- The perk `EMPerkSprintSpeed` has one entry: entry point 0x2A "Modify Run Speed", function multiply,
  value 1. On the sprint key the script writes the factor into the entry (`SetNthPerkEntryValue1`),
  then calls JIP's `SetSpeedMult` with no argument, which only clears the cached-speed bits. The engine
  recalculates and the run speed is the formula times the factor. On release it writes 1 the same way.
- The factor is 1 + `iSprintSpeedBonus` / 100, then corrected for the engine's weapon terms: with
  `bWeaponPenalty` 0 it multiplies by `fMoveNoWeaponMult` when a weapon is out and divides by one minus
  the two-hand penalty. The plugin removes those terms itself, so the mod's correction would add 10 %
  with a pistol and 22 % with a rifle. `bWeaponPenalty` is set to 1: the mod then corrects nothing.
  The same for armor (`bArmorPenalty` 1: heavy armor slows the sprint as it slows the run; Claude).
- It swaps the run clips for sprint clips (`SetActorAnimationPath`, kNVSE) and restarts the group.
- Companions get an actor effect and their own perk (`bCompanionSprint`). Set to 0 for now: the
  companion rule belongs to M4.
- Shipped it costs 7 Action Points per second and stops the sprint at zero. `iCost_AP` 0 until feature
  5 decides the meter (Claude; the user said on 2026-11-25 that this is decided there).

Enhanced Movement's INI for M1: `iSprintSpeedBonus` 62, `bEnableDiaMove` 0, `bWeaponPenalty` 1,
`bArmorPenalty` 1, `bCompanionSprint` 0, `iCost_AP` 0; the rest as shipped (key Shift, hold, not toggle).
Keys while playing: Shift held sprints, Caps Lock switches between walk and run.

What the user plays at M1: walk, run and sprint in Goodsprings in both views, holstered and with pistol
and rifle out; people walking in town; a fight. What to judge: are the three speeds right for the
Mojave, and does the walk of people look hurried. Starts and stops are still instant at this step.

Built and checked on 2026-11-25 (NVCombat version 5, `[Move]` in `NVCombat.ini`):

- The argument order holds. With the layer off the plugin logged the engine's result and the result
  without the weapon terms: walk 84.70 and 77.00 holstered, 77.00 and 77.00 with the pistol out, 69.30
  and 77.00 with the rifle out; run 338.80, 308.00 and 277.20 against 308.00 each time.
- With the layer on the hooks returned 119.00 and 266.00 holstered and with the rifle out. Measured from
  position over 3 s each: walk 123.5 and 122.4, run 277.5 and 276.5 (`tools/move_probe.py`; 122.1, 117.8,
  272.1 and 274.0 by `tools/move_measure.py`, which cuts the stretch differently). All inside 5 % of the
  start values, as expected above. No trim of the INI values yet; the light lane's `m1` takes decide.
- Only the player's speeds follow a change of the INI at once. For the `m1` takes and for play the INI
  is set before the game starts, so every person is calculated through the hooks from the load on.
- Not checked in the game: a heavy weapon, armor, a crippled leg, sneaking, people's speeds with the
  layer on, sprint. The stub test covers the rules for the first and the fourth.

## M2: weight at the start and the stop (the player)

Built on 2026-11-25 as NVCombat version 6 (`[Weight]`) and checked in the game the same night. The rules
are `StepWeight` in `plugin/src/move_math.h`; the game side is `WeightStep` in `plugin/src/main.cpp`.

State for the player: `v`, the current speed in units per second. Each control frame the plugin moves `v`
toward the wanted speed `w`, where `w` is the engine's own speed for the word (walk or run speed, the
sprint's perk included, times the aim factor while aiming) or 0 with no direction flag. Time is the game's
seconds passed, so slow motion (feature 5) slows movement with the world. No value is per frame.

| Case | Rule | Start value | From |
|---|---|---|---|
| `w` above `v`, not a sprint | `v` rises at `fAccel` | 946 u/s2 (2026-11-26, the user's verdict after S3; was 473): run start 0.22 s | run from standing 10 to 90 % in 0.45 s |
| `w` is the sprint, `v` under the run speed | `v` rises at `fAccelSprintLow` | 484 u/s2 (2026-11-26, the user's verdict after S3; was 242): run speed after 0.52 s | Mafia: run speed 1.1 s after a sprint start |
| `w` is the sprint, `v` above the run speed | `v` rises at `fAccelSprintHigh` | 200 u/s2 (2026-11-26, the user's verdict after S3; was 100): full sprint after 1.37 s | run to sprint 1.3 s; sprint from standing 2.5 s |
| keys released (`w` 0) | `v` falls in a straight line. The rate is fixed when the keys are released: 0.8 times the larger of `v` and the run speed, over `fStopTime` | 0.225 s (2026-11-26, the user's verdict after S3; was 0.45): run stop 0.22 s and 30 units | stop from a run and from a sprint, both 0.45 s for 90 to 10 % |
| `w` under `v`, still moving, not aiming | `v` falls at `fDecel` | 473 u/s2 | (Claude) not measured: sprint to run in 0.33 s |
| `w` under `v`, the aim flag set with a weapon out | `v` falls at `fDecelAim` (version 7) | 1400 u/s2 | (Claude) a run reaches the aim speed in 0.12 s, near the aim camera's 0.154 s; at 473 the walk clip played at up to 3 times its pace for 0.35 s |
| aiming with a rifle-class weapon | `w` times `fAimMoveMultRifle` | 0.69 | 82 u/s against 119 |
| aiming with a pistol-class weapon | `w` times `fAimMoveMultPistol` | 1.0 | 122 u/s against 119 |

- "The sprint": the word has the run flag and the engine's run speed is more than 1.25 times the run
  speed the formula gave (`kSprintRatio`). The formula's value is what the hook at 0x885D24 returns for
  the player, before the perks; Enhanced Movement's perk gives 1.62 times it, and a perk that adds 10 %
  stays a run. "The run speed" in the table is that formula value (266; less with armor or sneaking).
- The stop under the run speed (Claude; Mafia's walk stop is not measured): a walk uses the run's
  deceleration, so it stops in 0.2 s over 16 units. With one time for every speed a walk would carry
  33 units, which is much for placing the character at a door. With the values of 2026-11-26 a walk
  stops in 0.10 s over 6 units (measured in the FNV Wild Card copy).
- A frame that crosses the run speed on the way to the sprint uses both rates for their share of the time.

Where it hooks (version 5 had all three as counting hooks):

- `PlayerMover::SetMovementFlags`, by its vtable entry, chained in front of kNVSE's. Once per control
  frame it reads the word, the engine's two speeds (`Actor::GetWalkSpeed` and `GetRunSpeed`, called for
  the player), the aim flag and the weapon class, updates `v`, and passes on the word the engine is to see.
- Keeping the actor moving: while no direction flag is set and `v` is above `fStopEndSpeed` (20 u/s), the
  word passed on carries the last direction and gait flags; its other bits are the real word's. The
  engine then keeps the movement clip playing at the pace of the falling `v`. Under the threshold the
  real word passes and the engine blends to standing.
- The current speed into the engine: the five speed reads inside `PickAnimations` return `v` for the
  player while the plugin manages the player (never under 1 u/s), and the engine's value otherwise and
  for every other actor. The engine computes the pace itself for whichever clip plays.
- The gait switch: under `fGaitSwitchStop` (150 u/s) a stop passes the walk flag in place of the run
  flag, so the last part of a stop is walking steps and not a slow run cycle. `fGaitSwitchStart` does the
  same while the keys are held and is 0 (off), so a start leans into the run at once. With it above 0,
  Enhanced Movement begins its sprint only when the run word passes (seen: 0.3 s later at 150). Both
  values are Claude's, from stills of the two (`m2-check/F03a_feet.png`, `m2-gait/F03a_feet.png`); the
  review video shows both to the user.

Why the stop works (read here, 2026-11-25): the keys reach the engine only through the word. The control
function also builds a vector from the four keys and `Actor::GetMovementSpeed` (the call at 0x941B60), but
the vector is used only in the block from 0x942721 to 0x9427EF. That block runs when the byte at 0x11C3C0D
or a second flag (read through 0x11E0B64) is set; it sets the player's form flag 0x10 and moves the
controller by the vector. By what it does it is movement without collision (the console's `tcl`); that
was not tried in the game. In normal play `PickAnimations` and the mover take the direction from the
word, and in the game the kept word moved the body in every stop.

Not managed, the word passes unchanged and `v` is the engine's speed for it: in the air, swimming or
flying (word bits 0x800 and 0x2000), seated, knocked down, dead, in VATS, with the movement controls
disabled (player +0x680, bit 0x01), and in the first call after 0.25 s without one (a menu, a load). After
a menu a held key therefore gives the engine's speed at once and a released key leaves nothing held.

The air (decided 2026-11-25): it stays the engine's. In the air the engine takes the travel from the word
and its own cached speed, not from the pace (probe P6). Which read feeds it was not found: it is not the
call at 0x941B60 (above), and the four other callers of `Actor::GetMovementSpeed` in the mover's code
(0x9DDCC9, 0x9E1E6C, 0x9E3546, 0x9EA9F4) are not traced; the last one is path following.

- A jump counts at once: the controller's state is 1 for one frame at take-off. Leaving the ground without
  a jump counts after 0.06 s (`kAirGrace`), so the single frames off the ground on rough terrain change
  nothing (seen: a start and a stop went on through them). A run along the Goodsprings street had one air
  of four frames in 27 s. An air like that ends a start or a stop early; it is not a visible fault.
- At landing `v` is the engine's speed for the word: a held key runs on without a second start, a released
  key leaves the character standing.
- Known, for the user's play: a jump skips the start. W and Space together travel at the full run speed
  in the air and land at it, as the game always did, and a key released in the air stops the travel within
  0.15 s. If play asks for weight in the air too, the read behind the air has to be found and given `v`.
  That is a new piece of work for the heavy lane.

Checked in the game on 2026-11-25 (heavy lane, 60 fps limit, Save 4, files in
`reference/fnv/probe/move/m2-check/` and `m2-gait/`). The light lane measures the full set as `m2`.

| Item | Start value | In the game |
|---|---|---|
| Run from standing, 10 to 90 % | 0.45 s | 0.40 to 0.46 s by position, eight starts |
| Walk from standing | | 0.21 to 0.25 s |
| Stop from a run, 90 to 10 % | 0.45 s | 0.43 to 0.45 s |
| Stop from a run, distance after 90 % | 70 units | 59 to 62 (76 to 79 after the key release); backward 51 |
| Stop from a sprint | 0.45 s, 105 units | 0.43 s, 97 units (125 after the release) |
| Stop from a walk | | 0.22 s, 15 to 17 units after the release |
| Sprint from standing | run speed after 1.1 s, 90 % after 2.5 s | 1.05 s and 2.3 s; the full sprint after 2.7 s |
| Sprint to run | | 0.35 s |
| Moving while aiming, rifle | 82 u/s | 84 to 91 |
| Aim during a run | | at the aim speed after 0.39 s |
| First person | the same | run 0.44 s; stop 0.43 s and 59 units |

- The measured speed follows `v` through every start and stop, within the stride's swing (0.85 to 1.2
  times `v`, up to 1.4 in the last frames of a stop). The body stands in the frame the stop ends. Both
  risks of question 1 are settled in the game: the pace follows the speed, and the kept word carries the
  body.
- Direction changes without a pause (F13) are as before: the new direction in one frame at the full
  speed. The reverse and the turn are M3.
- 46,437 camera frames in two game processes: no fault, no crash log, no error line in `nvse.log`.

What does not look right yet, for the review video and for M5:

- In the first tenths of a start the run clip plays slowly (pace 0.02 to 0.5), and in a sprint start the
  sprint clip does for a full second. `fGaitSwitchStart` is the switch for the first; the second is M5.
- Aim during a run: the engine gives the walk word at once, so the walk clip plays at up to 3 times its
  pace for 0.35 s while `v` falls from 266 to 82. A larger `fDecel` shortens it, and sprint to run with it.
- `tools/move_report.py` finds the fall from the measured speed, which swings with the stride. A slow
  stop therefore starts up to 0.1 s before the key release in its table (0.55 s and 89 units for the run
  above). For M2 the fall and the stop distance are read from `mv_v` and from the position after the
  first row with `mv_state` 5.

What the user judges at M2, from the review video (Claude drives): does a start feel heavy or sluggish,
does the stop carry too far to place the character at a door or a ledge, does the sprint build too slowly
to be useful in a fight, and the walking steps at the end of a stop and at a start, on or off. Every
number above is in the INI and is read again while the game runs.

## Agility (designed 2026-11-26, built the same night as plugin version 8, measured in port step S3b and judged right by the user on 2026-11-27)

Why: the Wild Card list scales the walk and run speed by Agility (Stewie's Tweaks,
`bAgilityScalesMovementSpeed`: times 1 + (Agility - 5) x 0.025, for the player and for people). That tweak
takes the walk formula site from the plugin and is off in the profile copy from port step S3 on
(`docs/wildcard-port.md`, decision 8). The user wants Agility to count, "more realistic" if possible, and
left the rule to the heavy lane. Every number here is a start value (Claude); the user's play decides.

The rule, with d = Agility - 5 and Agility cut to 1 to 10:

| What | Factor | Start value | At Agility 1 / 5 / 10 |
|---|---|---|---|
| Run speed (the hook at 0x885D24), and with it the sprint, which is a perk on top of the run | 1 + d x `fRunPerPoint` | 0.025, the list's value | run 239 / 266 / 299; sprint 388 / 431 / 485 |
| Walk speed (the hook at 0x885B88), and with it the speed while aiming | 1 + d x `fWalkPerPoint` | 0 | 119 each |
| The player's `fAccel`, `fAccelSprintLow`, `fAccelSprintHigh` and `fDecel`; `fStopTime` divided by it | 1 + d x `fAccelPerPoint`, cut to 0.5 to 2 | 0.06 (factor 0.76 / 1 / 1.30) | the next table |

What the start and stop factor gives with the weights of 2026-11-26 (`fAccel` 946, `fAccelSprintLow` 484,
`fAccelSprintHigh` 200, `fStopTime` 0.225). Computed by the host test from `StepWeight` at 60 fps; the test
holds these numbers and fails if the rule moves.

| | Agility 1 | Agility 5 | Agility 10 |
|---|---|---|---|
| Run from standing, 10 to 90 % | 0.27 s | 0.22 s | 0.19 s |
| Walk from standing, 10 to 90 % | 0.13 s | 0.10 s | 0.08 s |
| Stop from a run, 90 to 10 % | 0.30 s | 0.22 s | 0.17 s |
| Stop from a run, units after 90 % | 36 | 30 | 26 |
| Sprint from standing: the run speed after | 0.65 s | 0.55 s | 0.48 s |
| Sprint from standing: the full sprint after | 1.63 s | 1.38 s | 1.20 s |

- The Agility 5 column is what port step S3 measured with the halved weights and without the rule (0.22 s,
  0.09 s, 0.22 s and 30 units, 0.52 s and 1.37 s to the list's 439.5), at the save's Agility 6. With the rule
  on, Agility 6 is no longer the middle: the run is 272.7 and the factor on the start and stop 1.06.
- The first design computed these times with the first weights (0.53 / 0.45 / 0.39 s and 0.59 / 0.45 / 0.35
  s). The halved weights halve the difference too: between Agility 1 and 10 a run start now differs by 0.07
  s and a stop by 0.12 s and 10 units. If the user finds that too small, `fAccelPerPoint` is the number: at
  0.10 the factors are 0.6 and 1.5 (run start 0.37 and 0.15 s, stop 0.37 and 0.15 s). The light lane may set
  it between 0 and 0.12, and `fRunPerPoint` between 0 and 0.04; a wish outside that goes to the heavy lane.
- Why this shape: a walk is a pace a person chooses, so a clumsy and an agile person walk alike. What
  differs is how fast they run and how quickly they start, stop and turn back; the last is what the word
  means. The list's rule scales the walk too and has no start or stop to scale. The run keeps the list's
  2.5 %, so two people of different Agility run as far apart as the list has them.
- `fDecelAim` is not scaled: it follows the aim camera's time.
- The sprint and Enhanced Movement's own Agility term (decided 2026-11-26 after S3): the list's Enhanced
  Movement 1.25a multiplies its sprint factor by 1 + (Agility - 5) x `iAgilityMultiplier` / 100 when
  `bAgilityAffectsSpeed` is 1 (read from `EnhancedMovementSprintScript`: `Player.GetAV Agility`, both sides
  of 5, worked out when the sprint starts). The list has 1 and 2, which is why S3 read 439.5 at Agility 6
  and not 431. With this rule on top the sprint would change by 4.5 % per point where the run changes by
  2.5 %, for the player only. So `bAgilityAffectsSpeed` is 0 in the MU copy of `EnhancedMovement.ini` from
  S3b on, and the sprint is 1.62 times the run at every Agility. `lab`'s 1.43 had no such term.
- Which Agility: the current value, with chems, clothes and implants, read the way the list's tweak reads
  it: the game function 0x66EF50 called on the actor's ActorValueOwner (the `owner` of `SpeedFormula`) with
  actor value 10, this-call, one stack argument, float result. Read from the tweak's code on 2026-11-26
  (`nvse_stewie_tweaks.dll` 9.70, offset 0x72C0: `push 0xA; mov eax, 0x66EF50; mov ecx, esi; call eax`) and
  from the game's image the same night (`tools/fnv_mem.py func 0x66EF50`): the function calls the owner's
  virtual +0xC with the code and hands the result to 0x66F190, which cuts it by the actor value's kind, a
  SPECIAL value to 1 to 10 (the upper limit is the float 10 at 0x1017B78) and a skill to 0 to 100. The
  plugin cuts the value to 1 to 10 again.
- For whom: the speed factors apply where `[Move]` applies (`iActors`: every person or the player only);
  creatures never. The start and stop factor is the player's, because M2 is. People get it with M4.
- A change of Agility while playing: the engine keeps a person's two speeds until something clears them.
  The base game's speeds do not depend on Agility, so a change of it likely clears nothing (not tested). In
  the player's control frame (`AgilityStep`, before `WeightStep`) the plugin reads the player's Agility and,
  when it differs from the last frame's, marks the player's cached-speed bits (0x3000) to be cleared in the
  next camera frame, as after a change of the INI. The log names the change. People follow at their next
  calculation.
- Threads: the formula hooks run on other threads for people. The read is one call of a game function on
  the owner the game's own formula reads SpeedMult from in the same call, so it adds no new kind of access.
  In the list Stewie's tweak made the same call at the same place for every person.
- Guards: at load the plugin looks at the first bytes of 0x66EF50 (`55 8B EC`, or another plugin's jump);
  if they are others the layer stays off and the log says so. The read runs under an exception handler; a
  fault gives Agility 5 for that call and counts toward the five faults that switch the plugin off.
- Settings: `[Agility] bEnable` (0 in the template), `fRunPerPoint` (0.025), `fWalkPerPoint` (0),
  `fAccelPerPoint` (0.06). With the section missing or off, version 8 returns what version 7 returns: the
  stub test plays version 7's checks through version 8 and counts no call of 0x66EF50 while the layer is
  off.
- Log: with `bLogMove`, the "run speed, player" and "walk speed, player" lines carry "; Agility n, x factor
  = speed" while the layer acts. New frame-log columns `mv_agi` and `mv_agi_acc` are at the end of the row,
  so the tools that read columns by name keep working.
- Tests (2026-11-26, both pass): the host test for the factors, their limits and the table above; the stub
  test with a function at 0x66EF50 in the fake image (Agility 1, 5 and 10 for the player and another
  person, values outside 1 to 10, other shares, `iActors` 0, a creature, a change of Agility clearing the
  bits, the start and the stop at Agility 10 and 1, the layer off again). In the game:
  `docs/wildcard-port.md`, step S3b.
- Measured in the game (S3b, 2026-11-27, FNV Wild Card copy; `MODLOG.md`, Log): the speeds exactly as in the
  first table (run 239.40 / 266.00 / 299.25, sprint 387.83 / 430.92 / 484.79, walk 119); run start 0.267 /
  0.217 / 0.184 s, walk start 0.133 / 0.100 / 0.083 s, stop from a run 0.284 / 0.234 / 0.166 s and 34.2 / 30.5
  / 27.7 units, sprint from standing at the run speed after 0.616 / 0.517 / 0.450 s and full after 1.583 /
  1.334 / 1.151 s. The stops lie within one frame of the second table, the sprint times 0.03 to 0.05 s under
  it, as in S3. A person of Agility 6 ran at 272.65. A change by the console reached the player's run at once.
- The user's verdict (2026-11-27): the speed difference and the start and stop difference between Agility 1
  and 10 are both right. `fRunPerPoint` 0.025, `fWalkPerPoint` 0 and `fAccelPerPoint` 0.06 stay.
- Not chosen: the two formula hooks installed again after all plugins have loaded and chained to Stewie's
  function. Reasons in `docs/wildcard-port.md`, decision 8.

## M3: the turn toward the direction of travel

Choice: the player's real heading turns; the plugin keeps the view.

Why this works in this engine (read here): `PlayerCharacter::UpdateCamera` stores the player's heading in
0x11E076C at its start and builds the camera's yaw at 0x94B4DB as that value plus the global 0x11E0B60;
the pitch likewise with 0x11E0B58. The three globals 0x11E0B58, 0x11E0B5C and 0x11E0B60 are the orbit
pitch, the chase distance and the orbit yaw. The engine writes the orbit yaw only for its vanity camera:
zero when the view key is held, mouse movement while it is held (0x945D47), zero when it is released,
and zero in one reset function whose callers are not read. No other code writes it. The camera's wall
collision is expected to run on the final position and stay the engine's (probe T1 shows it).

A second channel exists. The heading `UpdateCamera` reads is not the field at player +0x2C but the
player's virtual +0x2BC (0x953F20), which returns the actor's heading plus player +0x6E4 (JIP's name:
seated rotation; it lets a seated player look around). Other engine code that asks where the player
looks may use the same virtual, and then the reticle and the shots would follow this channel and not
the orbit yaw. Probe T tries both and the rule below uses the one that keeps the shots under the
reticle; "orbit yaw" in the rule stands for the chosen channel.

Why not skeleton nodes: with the heading left at the camera the engine still strafes, so sideways and
backward clips play under a rotated body. 360 Movement needs replaced clips for that and has them only
for a holstered weapon. With the real heading the engine sees "forward" and plays the forward clip of
whatever weapon is out, the frame log shows the turn, and people already move this way.

The rule, in the hook of M2 (third person, not aiming, not attacking):

1. View: the mouse still turns the heading in the engine. The plugin reads how far the heading moved
   since its own last write and adds that to its view yaw. Look speed, FOV scaling and the gamepad stay
   the engine's.
2. Wanted direction: view yaw plus the keys' angle (W 0, D 90, S 180, A -90, two keys between).
3. Body yaw: turns toward the wanted direction by the share 1 - exp(-dt / tau) of the remaining angle.
   `fTurnTauRun` 0.29 s at run speed (Mafia: 45 degrees after 0.2 s, 75 after 0.45, 85 after 0.9; this
   gives 45, 71, 86), `fTurnTauStand` 0.14 s from standing (body turned after 0.4 s), between by speed.
4. The engine gets the body yaw as the heading (player +0x2C) and "forward" as the only direction flag.
5. In the camera frame, before 0x94B4DB, the plugin writes orbit yaw = view yaw - body yaw. The site it
   already owns (0x94AF2E) is early enough.
6. Standing with no key: the body yaw stays, the view turns around the character (free look at rest).
7. Reverse: when the wanted direction is more than `fPivotAngle` (135 degrees) from the body at speed,
   `v` falls with the old direction held, the body turns once `v` is under a quarter of the run speed,
   then the start rule runs (three phases, "Decided from probe T"). Computed for the rule as built
   (host test): the speed along the old direction passes zero after 0.53 s and is 90 % the other way
   after 0.85 s with the first weights; 0.32 s and 0.57 s with the weights of 2026-11-26.
8. Aim, attack, first person: the body yaw goes to the view yaw within `fAimTurnTime` (0.1 s) and the
   orbit yaw to zero. The word then passes unchanged and the engine strafes as now. (Since version 13 an
   attack brings the body to the view at once: "The shot".)
9. While the vanity flag (0x11E07B8) is set the plugin writes nothing; afterwards the view yaw starts
   from the body yaw.

Probe T, before M3 is written (plugin switches, no rule yet):

- T1: orbit yaw written to 90 and 180 degrees, standing, third person, no vanity flag. Does the camera
  go there and stay; does the engine write the global back; where does the character sit on screen
  (the shoulder offset could follow the heading, not the view; then the position layer corrects it).
- T2: at 90 degrees, hip fire and aim fire at a wall: do the shots land under the reticle. The same
  with player +0x6E4 written in place of the orbit yaw.
- T3: heading written each frame in the mover hook with W held: does the body turn without a jump,
  does the travel follow the heading, does the frame log show it.
- T4: the same with NVCombat's rest and aim camera on: framing rows of F01 and F02 unchanged at orbit
  yaw 0; no hand-back.
- If T1 or T3 fails with no cure: the fallback keeps the heading at the camera, passes "forward" as the
  flag, turns the vector in `Actor::Move` (0x8A62B0) by the keys' angle and turns the body's root node
  by the same angle after the animation update. It needs no new clips either. It is not designed
  further until a probe asks for it.

Probe T, results (2026-11-25, late night; NVCombat version 7, `lab`, 60 fps limit, rest and aim camera on;
files in `reference/fnv/probe/move/probe-t/`, tool `tools/probe_turn.py`, switches `[Debug] iProbeTurn`):

- T1, passes. The orbit yaw written at the camera frame's start (0x94AF2E) turns the camera in the same
  frame: camera yaw = heading + orbit yaw at 90, 180 and -90 degrees, also after a mouse turn of 45 degrees.
  Nothing wrote the value back in 1,214 frames. The player's place in the camera's view is the same at every
  angle (38 units left of the axis, 212 in front, 103 below): the shoulder offset follows the view, so no
  position correction is needed.
- The second channel works the same way for the camera: the seated rotation (player +0x6E4) at 90 degrees
  gives look heading = heading + 90, and nothing wrote it back. One difference seen: the HUD compass follows
  the look heading. With the orbit yaw the compass shows the body's heading; with the seated rotation it
  shows the view's.
- T2, passes for both channels. Body turned 90 degrees away from the view, pistol: the hip shot and the
  aimed shot land under the reticle on a brick wall (`t2_center_sheet.png`; the first run, kept in
  `t2-first/`, aimed every case at the same spot and showed nothing). The shot follows the camera, not the
  body's heading. The gun itself points along the body, so the body has to come to the view when a shot
  starts (rule 8).
- T3, passes. The heading written once per control frame in the mover hook, through the engine's own setter
  (actor virtual +0x2C4, 0x8A6A00, which the engine's look code calls), with W held at 90 degrees/s: the body
  turns without a jump (largest step 1.7 degrees a frame), the travel follows the heading (mean difference
  0.1 degrees, largest 4.6) and the forward run clip plays. With the turn taken back through the orbit yaw
  or through the seated rotation in the same hook call, the camera's yaw did not change in any frame of a
  full circle (largest step 0.00 degrees), and a mouse turn still turned the view.
- T4, passes. The camera stayed owned in every frame; rest FOV 65 and chase distance 215, aim FOV 50.2 and
  forward move 163 to 167 units, the same with the view turned 90 degrees as without.
- Timing, seen once: a change of the heading made in the camera frame (not in the control frame) while the
  orbit yaw holds the offset gives one frame with a wrong camera yaw, because `UpdateCamera` has read the
  look heading before 0x94AF2E and reads the orbit yaw after it. The same change with the seated rotation
  gave no wrong frame.
- 27,497 camera frames in the process, 0 faults, no crash log, no error line in `nvse.log`, largest frame gap
  0.027 s.

Decided from probe T (heavy lane, 2026-11-25; M3 is not built):

- The channel is the seated rotation, not the orbit yaw: the compass stays with the view, and a change in
  the camera frame costs no wrong frame. The orbit yaw is the fallback. "Orbit yaw" in the rule above reads
  as this channel.
- Every write of the heading and of the channel is made in the mover hook; the heading goes through the
  engine's setter. The camera frame only checks the channel, and puts body and view together when no control
  frame came (a menu).
- State is the body's yaw as last written. Each control frame: view = heading + channel (a mouse turn has
  moved the heading since the last write), then the rule. With no key the body's yaw is written back, so the
  view turns around the standing character. The engine's turn-in-place bits (0x10, 0x20) are cleared from
  the word while the plugin turns the body.
- The reverse (rule 7) as three phases, so the speed does not swing around the threshold: brake (no direction
  passed, step M2's stop runs, the body keeps its yaw) until the speed is under a quarter of the run speed;
  then the turn at the standing rate with "forward" passed; back to the normal rule under 45 degrees.
- "Attacking" for rule 8: the process's current animation action (HighProcess +0x2EC, JIP's field; values 2
  to 7 are the attack actions and block). The field was read in the process image on 2026-11-28 (a signed
  16-bit value, -1 for none: "Engine facts used"); the values are not seen in the game until version 11's
  `turn_act` column. The body stays with the view for `fAttackHold` (start 1.0 s, Claude) after the last
  attack frame.
- The body is the view at once (no 0.1 s) in first person, seated, knocked down, dead, in VATS, in dialogue
  and with the Pip-Boy up. It goes to the view within `fAimTurnTime` for aim, an attack, swimming and with
  the movement controls off; during that time the word carries the direction nearest to the keys' as seen
  from the body. (Version 13: at once for an attack, "The shot".) In the air the rule goes on (the engine takes the air's direction from the word and the
  heading); only the reverse's brake is skipped there.
- To check in the game when M3 is built: the handheld Pip-Boy opened with the body turned (no control frame
  and no camera frame come while it is up, so the last frames before it decide); the activation prompt
  under the reticle with the body turned; sitting down with the body turned (the engine's setter does
  nothing while seated); a scripted change of the player's angle (it would be taken as a view turn).
- Known limit: the word has eight directions, so a gamepad's stick gives eight directions (feature 11).
  (Closed in version 20: the pad's word has four, and the turn takes the stick's own angle. "The pad".)

What the user plays at M3: running in all eight directions, circles around a point, a reverse, a walk
through a door; then drawing and aiming from odd angles. What to judge: does the character go where
the keys point without fighting the camera, and is the turn too slow for a fight.

Decided 2026-11-27 (heavy lane, after the user's S6 answer "whichever is more modern and realistic"): M3 is
built for the FNV Wild Card copy as plugin version 11 (planned as 10 until version 10 became the shot limit
of P1), after versions 9 and 10. The plan of that day kept 360 Movement for a holstered weapon and for
sneaking and gave M3 the state "weapon out, not sneaking" (Claude), and left to the build session how the
body's yaw is handed from one to the other.

Decided 2026-11-28 (heavy lane, when version 11 was built): M3 acts in every third-person state, and 360
Movement and Diagonal movement are switched off in the copy. The handover cannot be made clean. Read from
`360Movement.esp` (`gk360MovementScript`) and its Diagonal movement patch (`xlrDiagFixS`):

- 360 Movement keeps its own angle between the heading and the body (`bipOffsetAngle`, written into the node
  `360Corr2`). Holstered and moving it goes to the keys' angle by a tenth of what is left per frame. With a
  weapon out it goes to zero by a fifth per frame, about 0.33 s at 60 frames a second.
- For the body to stay where it is at a draw, M3's heading has to be the wanted yaw minus that angle in
  every frame of those 0.33 s. The plugin cannot know the angle: it is a script variable and a node of the
  skeleton, and reading either each frame needs facts about the scene graph and the frame's order that are
  not read. A model of it fails in the case that matters most, running toward the camera (S held, a retreat):
  the script's angle sits beside 180 degrees on the side it came from, and from there it falls to zero
  through the left or through the right. Guessed wrong, the body spins a full turn in a third of a second.
- Without the angle, a draw while running sideways turns the body to the view and back to the travel, and a
  draw while running toward the camera turns it away from the travel, then brakes and turns it back.
- Diagonal movement's patch twists the pelvis by 45 degrees from the keys (W or S with A or D) in exactly
  the state M3 was planned for (weapon out, not sneaking, not aiming, no attack key). With M3 the body
  already heads along the travel, so the legs would point 45 degrees past it. Its script cannot be told.

With 360 Movement off there is one rule for every state and nothing to hand over: a draw and a holster change
nothing in the body's yaw. Lost with it: 360 Movement's lean of the spine at a start, a stop and in a turn
(step M5 is where a lean comes back), and its own sneak clips. `[Turn] iStates = 0` keeps the plan of
2026-11-27 for a look at it (body to the view within `fAimTurnTime` while holstered or sneaking); it is not
the copy's setting. What changes in the copy and how it is tested: `docs/feature-plan.md`, "P2".

As built (version 11, 2026-11-28; `plugin/src/move_math.h`, `StepTurn`, and `plugin/src/main.cpp`, `TurnStep`
and `TurnFrame`; not run in the game):

- The rule and "Decided from probe T" as written above, with these differences.
- Rule 9 belonged to the orbit yaw, which the vanity camera writes. With the seated rotation the vanity
  camera's own angle is not touched, so the rule goes on while the vanity flag is set (Claude; to check: hold
  the view key standing and running sideways). Passing the engine's word there would turn the travel around
  for the frames of a tap of the view key while the body runs toward the camera.
- The reverse's brake needs `[Weight]` managing the player and the ground; without them the plain rule turns
  the body (also at 180 degrees).
- The attack hold counts in every state; the body is with the view while it runs.
- The view is the heading plus the seated rotation as found in each control frame. A seated rotation found
  that the plugin did not write is not taken back: the view is taken as it is, the line "turn: at frame ..."
  is written, and `turn_back` counts it. Seated, the plugin writes zero once and then leaves the field to the
  engine; the heading is not written (the setter does nothing there).
- After a load, a seated rotation that is not zero while the player is not seated is set to zero in the
  first camera frame, with `[Turn]` on or off: whether the engine saves the field is not known, and a view
  left turned with the layer switched off would stay turned. The control frames between the load and that
  camera frame write nothing. (Changed in version 15: the engine does save the field, and the saved view is
  kept. "The knockdown, the load and the seat".)
- Switched off while the body is turned (`bEnable = 0`, or `iProbeTurn` set), the body comes to the view in
  the next control frame.
- Tests: `plugin/README.md`, "Version 11".

The mouse turn (version 12, 2026-11-28, heavy lane, after version 11's first run in the game; `MODLOG.md`,
"P2's first run", and the entry after it):

- The fault: with `[Turn]` on, every frame with mouse input in third person doubled the seated rotation
  (0.128, 0.258, 0.520, 1.044, 2.090 rad in five frames at 0.003 rad of mouse a frame), standing and running, and
  the camera spun. With no mouse input the view held: in the take without the mouse it stayed within 0.00001
  rad over 1,625 frames while the body turned through the full circle.
- The cause, read here: the look code turns a player who is not seated by writing "look heading + turn" as
  the heading ("Engine facts used", "Look code, yaw"), and the look heading is the heading plus the seated
  rotation. With the body turned by s, a mouse turn of d leaves heading = body + s + d, which is the new view
  itself. Version 11 followed "Decided from probe T" (view = heading + channel, "a mouse turn has moved the
  heading since the last write") and counted s twice: new s = 2 x old s + d. Rule 1 above (add the heading's
  change to the view yaw) fails the same way. Probe T's "a mouse turn still turned the view" was true and did
  not measure by how much.
- The order in a frame, from the first run's frame log: at every camera frame the heading was the body's yaw
  as the plugin wrote it, also in the mouse frames. So the look code runs first, the mover hook after it, and
  `UpdateCamera` after both; the camera never sees the heading the look code left. The look function also gets
  a pointer to the movement word and sets its turn bits, which puts it before the word's call at 0x941D4B.
  Its call site in the control function was not found (two direct calls exist, 0x7ED25C and 0x946898, neither
  in the control function; in `lab`'s image 27 calls and jumps of that function point into plugin modules).
- The repair: the plugin keeps the heading as its last write left it (read back from the field after the
  setter). In a control frame, a heading further than 0.0001 rad from that one is the view; a heading left as
  it was gives view = heading + seated rotation, as before. Both agree when the seated rotation is zero.
  `move_math.h`, `ViewYaw`; the same rule where `[Turn]` is switched off with the body turned and in the camera
  frame's part.
- What else it changes: a heading written by a script or a door while the body is turned is the view. With
  version 11 it was the view less the seated rotation. The body keeps its own yaw across such a write.
- Why 0.0001 rad (Claude): seen too large, a frame's mouse turn is lost when it carries the view onto the
  body's yaw to within the limit; seen too small, a rounding of the heading by other code would make the view
  jump to the body. The second is the worse fault. The engine was not seen to round the heading: the take
  without the mouse shows no change at the log's 0.00001 rad.
- Not chosen: a hook on the look code's call of 0x931D30 (0x945F90) that takes the turn before the engine
  adds it. It would give the turn itself and no limit, but it is a new patch in a function where Stewie's
  Tweaks, Enhanced Camera and others already patch, and the rule above needs none.
- The frame log's new last column `turn_look` is 1 when a control frame took the heading as the view. A take
  without mouse input has to show 0 in every row.
- The stub's fake engine had no look code and added a mouse turn to the heading, so version 11's tests passed.
  It now runs the yaw part as read (`plugin/test/engine_model.h`, `LookYaw`). Tests: `plugin/README.md`,
  "Version 12".
- Probe T's modes 4 and 5 (`iProbeTurn`) still take the turn back through the channel without this rule, so a
  mouse turn doubles there too. They are a probe and are left as they are.

The shot (version 13, 2026-11-28, heavy lane, after version 12's run in the game; `MODLOG.md`, "version 12's
run", and the entry after it):

- The fault: S held, the body 180 degrees from the view, the first shot from the hip. In the frame the shot
  left, the view and the camera jumped 119 degrees to the body and stayed there
  (`reference/wildcard/p2/v12/de/e-P`, frames 71853 to 71859).
- The cause is not in the engine's fire code. B42 Recoil (`B42 Recoil - ESPless` in the list; its scripts
  `ApplyRecoil.txt` and `ApplyReturn.txt`) turns the player in each frame of a recoil and of its return: it reads
  the player's angles with JIP's `GetAngleEx` and writes them back with `SetAngleEx`, its angle added. The Z
  angle it reads is the heading field, which with M3 is the body's yaw. So its write is "body + angle". The
  engine's own turn wrote "view + angle" ("The mouse turn"). Version 12 took every heading it had not left as
  the view, which fits the engine's write and not the script's. The frame log shows it: in frame 71856 the
  heading was 0.00314 rad off the plugin's last write (`turn_look` 1) and was taken as the view. The seated
  rotation of 0.002 in that frame is the plugin's own write (view minus body), not a reset by the engine.
- With `[Turn]` off the same shot turns the heading by up to 0.27 degrees a frame and back
  (`p2/v12/fault/turn_off/e-P`): the recoil's sway.
- The two kinds of write cannot be told apart from the heading alone. The look code's mark in the movement word
  (its turn bits 0x10 and 0x20) does not reach the mover hook in the copy: none of the 97,510 control frames of
  version 12's session has one, the 1,135 mouse frames included.
- The repair, part 1: the engine's turn becomes a turn of the heading. 0x931D30 calls the look heading (virtual
  +0x2BC) at 0x931D43. The plugin's function stands there now (eight bytes: a call and three no-ops) and makes
  the same call, for the player with the seated rotation at zero while that field holds the plugin's value
  (`main.cpp`, `TurnByLookHook`). The function then writes "heading + angle" for all its twelve callers. Every
  writer now turns the heading by an angle, and the view is always the heading plus the seated rotation
  (`move_math.h`, `ViewYaw`). The limit of 0.0001 rad no longer decides anything about the view, and the look
  heading is right from the moment of the turn, not only after the control frame.
- The patch is refused, and `[Turn]` stays off with a log line, when the eight bytes are not the ones read from
  the game or the function does not start with `push ebp` (a jump there is another plugin's replacement). It is
  checked again after all plugins have loaded. No DLL of the copy holds an address of that function as a
  constant (94 DLLs searched for 0x931D30 to 0x931D6D and 0x945F90). Whether the bytes are the game's in the
  copy's process is seen at the first start: the image read here is `lab`'s.
- Why not the call site in the look code (0x945F90), which version 12 named: it covers the mouse and the stick
  only. The function has eleven more callers. Two are in 0x953060, which stands among the player's functions,
  works on an angle difference and calls the turn while the sit state is 0 (not read in full; what it is for is
  not known). With the view held in the seated rotation, a call for the player from any of the eleven would move
  the view by the seated rotation.
- The repair, part 2: an attack brings the body to the view at once, not within `fAimTurnTime`. B42 Recoil reads
  the heading when a shot leaves (`OnFire.txt`) and keeps the first one as the point its return goes back to. At
  a later shot it compares the heading with that point, and a difference of up to 90 degrees against the
  recoil's direction counts as recoil to be returned. A body still turning when the first shot leaves gives such
  a difference, and the view would turn by it after the burst. In version 12's run the attack's action showed in
  the frame log 3 frames before the script's first write (frames 71853 and 71856), the control frame saw it one
  frame later, and the closing needs 6. With the body at the view from the attack's first control frame, the
  script reads the view, as it does without M3. The aim keeps its 0.1 s; an attack during it ends it.
- To check in the game: a weapon whose first shot leaves in the frame its attack starts would still be read with
  the body turned. The 9mm Pistol leaves two control frames. Item 4e takes an automatic weapon as well.
- Left as it is: after the attack hold the body turns back to the keys while a return of B42 Recoil may still
  run (it lasts 0.5 to 1.6 s). The return's turns still move the view by themselves. Its size check reads the
  body's yaw then and gives the full return even where the player has pulled the mouse back; the difference is
  at most the recoil's own size. `fAttackHold` up to 2 covers the return.
- The repair, part 3: a heading that comes with a new place. Version 12 took a heading written by a door as the
  view. With the new rule alone it would be the body's yaw with the old angle to the view kept, and the camera
  would look that angle away from where the door points. So a heading found changed while the player is more
  than 256 units from the place of the plugin's last write is the body's yaw and the view (`ViewYaw`,
  `PlaceTurn`; the log line "turn: placed at frame ..."). 256 units: a sprint covers 44 in a frame of 0.1 s. A
  change of place alone (the console's `setpos`) changes nothing, and a script's `SetAngle` without a move
  counts as a turn of the view.
- The order at a door is not known: whether the camera frames without control frames put body and view
  together before the engine writes the new heading. Both orders give the door's heading as the view. Item 4k
  shows which one runs.
- The frame log: `turn_look` is now the count of the engine's turns that read the heading alone (1 in a mouse
  frame while the plugin holds the view, modes 2 to 5). The new last column `turn_moved` is the angle by which
  others turned the heading since the plugin's last write, the engine's turn included. A row with `turn_moved`
  not zero and `turn_look` 0 is a script's turn. While the body is the view's (mode 1: aim, attack, the hold)
  the plugin holds nothing and both columns are 0; a recoil shows in `view_yaw` there.
- Not covered: code that reads the look heading and writes the heading without 0x931D30 (none is known), and a
  script that reads the player's Z angle as the direction of the view while the body is turned away from it
  (holstered or weapon out, no attack): it reads the body's yaw.
- Tests: `plugin/README.md`, "Version 13".

The talk (version 14, 2026-11-28, heavy lane, after version 13's run in the game; `MODLOG.md`, "version 13's
run", and the entry after it):

- The fault: a talk started with the body 180 degrees from the view (`reference/wildcard/p2/v13/j/`). In the
  frame the view went to first person the seated rotation went from -3.14152 to -2.00000 and the view jumped
  65.6 degrees; the talk then turned to the speaker. At the talk's end the seated rotation was -3.14152 again, on
  the heading the talk had turned, and the camera looked 180 degrees away from the speaker.
- The end, read here: the engine keeps the player's seated rotation over a talk. The dialogue menu's start
  (0x761A20) calls the player's virtual +0x278 (0x961D90) with 1, and its end (0x762160) calls it with 0. That
  function copies the seated rotation into the global 0x11E0D60 at a start and copies the global back at an end.
  It is made for a seated player who has looked around: the look comes back after the talk. With M3 the field is
  the angle from the body to the view, and the engine wrote the angle of before the talk onto a heading that had
  been turned to the speaker in between.
- The start: not the engine. Stewie's Tweaks (`bTurnFurtherWhileSeated = 1` in every INI set of FNV Wild Card:
  "allows turning to 230 degrees from vanilla 180 and 360 degrees in third person") hooks the end of the engine's
  view switch (0x951A10, at 0x9520E1) and, after a switch to first person, cuts the seated rotation to 2 rad on
  either side (its DLL, the function at offset 0x6C0C0; the same cut stands in the look code's seated branch, at
  0x945E9F). The engine's own limit is pi/2 and sits only in the look code's seated branch.
- The order in the menu's start (0x761D72 to 0x761E06): the player's virtual +0x278 with 1, then the switch to
  first person, then the turn to the speaker (0x953060, which calls the turn by an angle while the player
  stands). No control frame comes after it, so in version 13 body and view came together only in the next camera
  frame, after the engine had kept the plugin's angle and after the cut.
- Why the view key and the Pip-Boy passed in version 13's run (4h, 4i): there the engine first sets the view it
  is moving to (player +0x64C), a control frame sees it and brings the body to the view, and the switch comes a
  frame later with the seated rotation at zero (`hi/h-H`: frames 197413 and 197414).
- The repair, part 1: a hook where 0x961D90 calls the actor's part (0x961DCF, a call of 0x933890 with the same
  flag; `main.cpp`, `TalkHook`). It runs after the copy either way. At a start, while the seated rotation holds
  the plugin's value, body and view are put together there (the view into the heading, zero into the seated
  rotation), and the global takes the seated rotation as it then is, zero for a standing player. The switch to
  first person then finds zero and has nothing to cut, the turn to the speaker turns heading and view together,
  and the end writes zero back. At an end, a value the plugin holds is written back over the engine's (not seen
  to happen: no control frame runs during a talk).
- A talk of a seated player, a talk started with body and view together, and every talk with `[Turn]` off pass
  as the engine made them: the hook then only calls on.
- The patch is a call site like the camera's and the formula's: it is written only when the site is a call of
  0x933890 or of another plugin's code, and when 0x961D90 starts with `push ebp`. It is checked again after all
  plugins have loaded. Without it `[Turn]` stays off, with a log line. No DLL of the copy holds an address of
  0x961D90 to 0x961DD9, of 0x933890, of the vtable entry 0x108ACB4 or of the global as a constant (94 DLLs
  searched).
- Why a hook and not a correction in the next camera frame: the camera frame comes after the engine has kept
  the angle, and `UpdateCamera` has read the look heading before the plugin's part runs, so the frame of the
  correction would still show the wrong view. At the hook nothing has been drawn.
- The repair, part 2: the cut can come without a talk, from any switch to first person that no control frame
  saw coming (0x950110, which calls the view switch, has 21 callers; they are not read). A seated rotation the
  plugin wrote, found at exactly 2 rad on the same side while the plugin's
  value lies beyond 2 rad and the player is not seated, is put back before the field is read (`move_math.h`,
  `SeatCut`; `main.cpp`, `TurnUncut`; in the control frame, in the camera frame and at a talk's start). The
  state then brings body and view together as in first person. The log line is "turn: the seated rotation was
  cut to ...".
- Not covered: when such a cut comes after the frame's mover call, or with no control frame, the camera of that
  one frame has already read the cut value (up to 65 degrees off); the next frame is right. No case of it is
  known. Another plugin that writes the seated rotation of a standing player in another way is taken as before:
  the view as it is, the line "turn: at frame ...", `turn_back`.
- Read on the way, for the record. Every code place in the exe that writes the seated rotation: zero in the
  player's constructor (0x938B9E), in a reset the player's vtable holds at +0x70 (0x95CC37) and in 0x5098C0 (six
  callers: 0x509849, 0x509869, 0x925E55, 0x925ED6, 0x927B5D, 0x928868; not read); the look code's seated branch; the seated
  branch of 0x953060; 0x961D90. The engine saves the field in a save and reads it back (the field's address is
  passed at 0x955AD9, 0x9575A9, 0x959471 and 0x95A743), so version 11's clearing after a load is needed.
  0x953060 is the turn of the view to a talk's speaker: standing it calls the turn by an angle with a share of
  the angle between the look heading and the speaker, seated it adds that share to the seated rotation.
- The chair (not taken in the game yet): the talk's global is the only place where the engine keeps the seated
  rotation and writes it back, so a seat has no such fault. Sitting down, the plugin writes zero once and leaves
  the field to the engine. Which of the zero writes runs at standing up is not read. To see in item 4j: the
  view goes to the seat's heading when the player sits and stays there after standing up, as with `[Turn]` off.
- Tests: `plugin/README.md`, "Version 14".

The knockdown, the load and the seat (version 15, 2026-11-28, heavy lane, after version 14's run and the user's
play; `MODLOG.md`, the two light-lane entries of that evening and night, and the entry after them). Five
findings, none in the stop rule's list and none seen by the user. Four have a cause in the plugin; the fifth is a
log line.

The knockdown (the play, frames 17780 and 17781: the view went 40.6 degrees to the body in one frame):

- The cause: the engine's heading setter does nothing for a knocked down player ("Engine facts used", "Heading's
  setter"). In a state in which the body is the view's, the plugin wrote the view into the heading through that
  setter and zero into the seated rotation. The heading stayed, the zero was written, and the view was the
  body's heading. The same happens for a player who is not alive.
- The repair: after the setter's call the heading is read back (`main.cpp`, `TurnRelease`). When it is not the
  view, the seated rotation takes the angle from the heading to the view, the plugin goes on holding it, and the
  body stays the plugin's (`TurnKeep`), so every control frame tries again. The view stays where it was. When the
  player is up again the rule goes on with the body turned, as after any stop. The log has "turn: at frame ...
  the engine did not take the heading (a knocked down or dead player): ...", once per knockdown.
- While the engine turns the lying body (the play: 57.5 degrees at getting up, with the seated rotation at zero,
  so the engine's own), the view turns by the same angle, as it does with `[Turn]` off.
- When `[Turn]` is switched off in such a state, the seated rotation becomes zero all the same and the view goes
  to the body: with the layer off nothing would bring them together later.
- The mode line's "body" was the view in that frame (the third finding's twin); it is the heading now.

The getting up (decided 2026-11-29, heavy lane, for version 17; the reasons and the take's check are in
`docs/feature-plan.md`, P2, "The getting up, decided"): the view stays and the body takes the engine's turn, in
third person with `[Turn]` on. Built with version 17 the same evening (`main.cpp`, `TurnGetUp`; `move_math.h`,
`GetUpTurn` and `GetUpSeat`; `plugin/README.md`, "Version 17"); taken in the game the same evening ("The take"
at the end). What the build added to the points below is under "The build" at their end.

- Read in `reference/wildcard/p2/v15/knock/push90-frames.csv`: `knocked` is 1 for 2.35 s, 5 for two frames, 6 for
  1.33 s, then 0. The heading changes once, in the first camera frame with 6 (+1.5387), with `pos` equal to the
  frame before. `turn_moved` has the angle one row later: the control frame sees the turn after the camera frame
  did. Through state 6 the heading stays although every control frame passes the view to the setter
  (`TurnRelease`), so the setter does nothing in 5 and 6 either, and the look code cannot turn the heading
  there.
- Where: `TurnFrame`, before its early return for `g_turnKept`, with `TurnOn()`, `s.wantThird` and `s.knocked`
  not zero. It keeps the heading and the place of the camera frame before in two values of its own, set in the
  first frame with `knocked` not zero (`g_turnHead` and `g_turnPos` are current only while the plugin holds the
  view, and the lying body slides: 180 units in `push90`).
- The rule: a heading that moved by more than `mv::kHeadingMoved` with the place not `FarApart`: the seated
  rotation minus that angle; `g_turnWrote` and `g_turnHave` set, `g_turnHead` the new heading, `g_turnKept` set,
  `TurnKeep`. The control frames then go on as after a release the engine did not take, and at state 0 the rule
  runs with the body turned. One log line per knockdown with the angle.
- This also covers a knockdown with body and view together. Version 15 holds nothing there (`TurnRelease`
  returns true when the angle is zero), and the view turns as without the plugin.
- The switch: `[Turn] bGetUpKeepsView` (the name may change with the build), read like the section's other
  values; 0 leaves `TurnFrame` as in version 16.
- Tests: the angle's rule as a pure function in `move_math.h` with checks in `test/test_math.cpp`; the engine
  model (`test/engine_model.h`) gets the heading's write at the change from 5 to 6, with the setter still doing
  nothing in 5 and 6.
- Not read at the time of the decision: whether the engine reads the heading for the camera after the world FOV
  call, where `BeginFrame` calls `TurnFrame`. Read in the build session, below.
- The build (version 17, 2026-11-29 evening, heavy lane):
  - The engine reads the heading for the camera before the plugin's camera frame, and keeps it in a global.
    `UpdateCamera` starts by storing the look heading (the heading plus the seated rotation, the player's
    virtual +0x2BC) at 0x11E076C, at 0x94AE88. The world FOV call comes after it, at 0x94AF2E. The camera's yaw
    is then built from the stored value, at 0x94B4DB in third person (`docs/camera-design.md`, "Engine facts
    used", "The look heading of a frame"; read from the image of 2026-11-25 with `tools/fnv_mem.py`). So a
    seated rotation corrected in the camera frame alone would show the turned view for one frame.
  - The rule therefore gives the angle back twice in that frame: to the seated rotation, for every later read,
    and to the stored look heading, for this frame's camera. No patch of the engine's write of the heading is
    needed, and none was looked for.
  - The same global would close the one-frame cases noted under "The talk" ("Not covered": a cut that comes
    after the frame's mover call) and "The seat" (a clearing before the frame's camera). Not built: no case of
    either is known, and version 17 changes nothing there.
  - More conditions than the decision names: the player alive and not seated (a seated player's seated rotation
    is the engine's).
  - The rule keeps its own "heading of the camera frame before" (`g_getUpHead`, with the place) from the first
    camera frame with the knocked state not zero. Every write of the heading by the plugin (`SetHeading`) moves
    that value by what the write changed, so the plugin's own turn is never read as the engine's. This matters
    if the setter takes a heading while the knocked state is still not zero, which the logs did not show.
  - The switch is `[Turn] bGetUpKeepsView`, built in as 1.
  - The log line is written with `bLogMove` on or off, at most 20 per load. The frame log has the angle in the
    new column `turn_getup`, in the row of the frame it happened in, and `seat_rot` and `view_yaw` of that row
    hold the values after the rule. `turn_moved` no longer shows the turn a row late: the control frame finds
    the heading the rule already took.
  - Tests: `plugin/README.md`, "Version 17". The stub's fake engine turns the body after the control function
    and before the camera, as the game does, stores the look heading before the world FOV call, and the test
    reads the stored value after the plugin's part: it is the view as it was, in the frame of the turn.
  - Not known until the take: whether anything else in the frame reads the player's look heading afresh (the
    crosshair's ray follows the scene camera, which is built from the global); and whether the engine writes the
    heading at a getting up in one frame in every case, as in the three takes. More than one write is handled
    the same way, each in its frame.
- The take (version 17, 2026-11-29 evening, light lane; `docs/feature-plan.md`, P4, "Version 17's take", item
  2): in five knockdowns with the switch on the engine wrote the heading once, in the row of 5 to 6 (-105.89,
  -28.25, -2.40, -19.15 and -113.47 degrees), and the view and the camera's yaw moved by 0.00 in that row; a
  clip shows no turn of the picture. With the switch off the view turns with the body (+70.28). The mouse does
  not turn the view while knocked down, with the switch on or off. In first person the game shows the
  knockdown in third person (`want_third` 1), so the rule acts there too and the first-person view comes back
  where it was; the stub's test (d) modelled a player who stays in first person and expected version 16's
  turn. The rule is on in the copy.
- Version 18 (2026-11-29, night, heavy lane): the stub's test (d) now plays what the game did in `first90`
  (`reference/wildcard/p4/v17/knock/first90-frames.csv`): the wanted view goes to third person in the frame of
  the fall and the view flag 3 frames later; the rule acts at 5 to 6; 5 frames after the player is up the
  wanted view goes back, and the view flag 2 frames after that. Expected and found: the body takes the turn,
  the view stays, and back in first person body and view are together where the view was. The rule's code did
  not change (the version 17 DLL passes the new test (d) as well); the comment at `TurnGetUp` no longer lists
  first person under "Not changed".

The load (the run: a load started in another cell, 156 degrees off; the play: an autosave loaded after a death,
160.6 degrees off):

- One cause for both. The engine saves the seated rotation, so a save made with the body turned holds the body's
  heading and the angle to the view; the saved view is their sum. Versions 11 to 14 wrote zero into the seated
  rotation in the first camera frame after the load's reset ("so the view starts behind the body"), which turns
  the view to the body. That is the play's case.
- The run's case: camera frames come while a load runs, before xNVSE's message that it has ended. Version 14's
  log has two of them, 2.4 and 4.0 s apart, the second with the save's heading and seated rotation; the reset
  came 39 s later, when the console was closed. In those frames the plugin still held the state of the game
  before. With the player in another place and another heading, the door rule ("placed") took the save's
  heading as the body's yaw and the view. Loaded where the save was made, the same frame gave the saved view:
  the heading plus the seated rotation.
- The repair, part 1: xNVSE's message that a load starts (`kMessage_PreLoadGame`) drops the turn's state, and
  until the reset nothing of the turn is read or written (`g_loadRunning`). The message's number, 6, is xNVSE's
  `PluginAPI.h` as remembered, in line with the five numbers the plugin already uses; the source was not at hand.
  The log line "a load starts at frame ...: the turn's state of the game before is dropped" shows in the game
  whether it comes. If it does not, a load behaves as in version 14 except for part 2.
- The repair, part 2: in the first camera frame after the reset, a seated rotation that is not zero while the
  player is not seated is the save's. With `[Turn]` on nothing is written: the next control frame takes the
  body as it stands and the view as saved (the path a switch-on with a turned view always took; it has a log
  line now). With `[Turn]` off the body is turned to the saved view and the seated rotation becomes zero. Either
  way the camera looks where it looked at the save.
- Not covered: a save made while the player was knocked down with the body turned, loaded with `[Turn]` off and
  the player still down. The setter does nothing, the seated rotation becomes zero, the view starts along the
  body.

The seat (the run, 4j: one frame of the camera looking along the body when a chair is used with the body turned):

- The cause, read here: the furniture's activation (0x5095B0), for a standing player and a seat, calls 0x950340
  (third person for the seat), then 0x5098C0, then 0x953D80, which gives the player the package that sits them
  down. 0x5098C0 writes zero into the seated rotation and nothing else. The seat's heading comes with the
  package one or two frames later (the run: 5.92100 rad in all three tries, the chair's own direction turned
  around; with `[Turn]` off the same value at sit state 3). In between, the view was the body's heading. What the
  record of that run called "the engine turns the heading by the same angle" is this write of the seat's
  heading; the test had put the view opposite to the chair, so the two could not be told apart.
- The engine expects zero in that field for a standing player, so the clearing is not meant to move the view.
- The repair, part 1: a hook at the call (0x509849; `main.cpp`, `SeatHook`). While the seated rotation holds the
  plugin's value, body and view are put together before the engine clears the field, so no camera frame sees
  the view along the body. A call site like the talk's. `[Turn]` does not need it: when the site is not as read
  from the game the plugin writes nothing there, says so in the log and goes on with part 2.
- The repair, part 2: a seated rotation found at exactly zero where the plugin wrote an angle, with the player
  not seated, is taken as the engine's clearing (`move_math.h`, `SeatCleared`): the plugin's value goes back and
  body and view are put together in that control frame. Version 14 took the view as the heading there, and it
  stayed at the body. This covers the five other callers of 0x5098C0 (0x509869: a seated player stands up;
  0x925E55, 0x925ED6, 0x927B5D and 0x928868 in the process's furniture code, where a sit ends or fails; none of
  the four read in full). Where the clearing comes before the frame's camera, that one camera frame still
  shows the view along the body.
- After either part the body stays with the view for two seconds (`kSeatHold`; the attack hold's counter). In
  the run's first try the player put a drawn weapon away for 0.67 s before sitting; the plugin took the seat's
  heading as a turn of the view and turned the body back against it. With the hold nothing is written in that
  time.
- To the eye, with the body turned away from the view: at E the body is at the view in one frame, then the
  engine sits the player down as with `[Turn]` off.
- Left as it is: a seated player who has looked around and stands up. The engine clears its own seated rotation
  there and the view goes to the seat's heading, with or without the plugin.

The line (the run: "turn: a talk starts ... with the body turned" for a talk started with body and view
together): the line is written only when the two were apart.

- Tests: `plugin/README.md`, "Version 15".

The pad (version 20, 2026-11-30, heavy lane, after F6's step 1; `docs/feature-plan.md`, F6, "Step 1, the second
half" and "M3 on the pad"; taken in the game the same day and passed: F6, "Version 20's take", where the mover's
travel follows the word with 0x40 and the stick's direction without it, as read below):

- The fault: with `[Turn]` on, a stick pulled back or pushed sideways made the character run backward. In
  `reference/wildcard/f6/step1/session-b/b9_m3on_frames.csv` the stick goes back at frame 11713: `mv_in` 0x0202,
  `mv_out` 0x0201, the body turns from 258 to 78 degrees to face the camera, and in every frame of that turn the
  travel is the body's heading plus 180 (130.6 at heading 310.3, 201.8 at 21.8, 258 at 78). When the stick is let
  go (`mv_in` 0x0240, `mv_out` 0x0241, the weight layer's stop) the travel is 78: along the body.
- The cause, read here (the image of 2026-11-25). The control function builds the word in one of two ways.
  - The keys' way, from 0x941983: it sets 0x40 in every word, then the direction bits from the four controls.
  - The pad's way, 0x9413CF to 0x94197E, taken while 0x4B71D0 returns true: the left stick's two values come
    from 0xA23390 (values 7 and 8); an axis whose absolute value is under 7849 becomes zero and the rest is cut
    to whole hundredths of the full push (0x941147 to 0x9411CF). The word gets one direction bit: forward or
    backward when |y x `fForwardBias`| > |x| (the setting 0x11E0B94, 1.7), else left or right. It gets no 0x40.
    Walk or run comes from the stick's length (run above 0.95; between 0.8 and 0.95 by a remap; below that the
    walk, with `fMaxAnalogWalkSpeed`, 1.8), and a speed factor goes into the global 0x11A3B3C, which the control
    function hands to `PickAnimations` at 0x9426A4 for the pace.
  - Both ways end at the mover's call (0x941D4B). After it the control function gives the mover a vector
    (0x94280B, 0x9EA570 writes PlayerMover +0x88): on the pad the stick's x and y times the speed (0x9418C4,
    and times 4.25 at 0x941933); for the keys one fixed axis times the speed (0x941B87).
  - The mover's update (0x9E9E50, the PlayerMover's virtual +0x14, called at 0x942830) takes the animation's
    travel of the frame (0x494390). When the word has a direction, the vector and the travel are not zero and
    0x40 is clear, it gives the travel the vector's direction and keeps its length (0x9E9F92 to 0x9EA05F). Then
    it calls `Actor::Move` (virtual +0x250).
  - So on the pad the direction bit only picks the clip, and the travel follows the stick as seen from the
    body. Version 19 turned the body to the view plus 180 for a stick pulled back and passed "forward": the
    forward clip played, and the engine sent its travel to the body's back.
  - No other code in the exe tests that bit of the player's word. Searched: every test of 0x40 within 32 bytes
    after a read of mover +0x94 (486 reads) and after a virtual call through +0x20 (242 calls). The one hit is
    0x9EA02D.
- In the copy the pad's way runs only while the stick is pushed: with the stick at rest the frame log's word
  carries 0x40 (0x0240). What makes that so is not read. 0x4B71D0 tests the byte 0x11D8A84 and the byte at
  0x11D8C50, and in `lab`'s image the six bytes after its call at 0x941A2B are no-ops (another plugin's).
- The repair (`move_math.h`: `PadWord`, `StickAxis`, `StickAngle`, `StickFits`, `DirectionBit`, `StepTurn`;
  `main.cpp`: `PadStep`, `TurnStep`). No new hook and no call into the game.
  1. A pad frame is a control frame whose word has a direction and no 0x40.
  2. In a pad frame the wanted direction is the view plus the stick's own angle, atan2(x, y). The two values are
     read from the pad state the engine holds, the 16-bit values at 0x11F35B0 and 0x11F35B2, valid while the
     byte at 0x11F35C8 is not zero (what 0xA23390 returns for 7 and 8), and cut as the control function cuts
     them. So the body follows any angle. The plan's "Known limit of M3" said a stick gives eight directions;
     the pad's word has four.
  3. Every word the turn writes a direction into (the rule's "forward", the closing's nearest direction) or
     takes the direction out of (the reverse's brake) gets 0x40. The engine then moves the character by the
     word, as it does for the keys: the path versions 11 to 19 ran on in the game.
  4. While the body is the view's (aim, an attack and its hold, first person and the other states of rule 8)
     the word passes as the engine made it, and the stick moves the character as in the unmodded game, at any
     angle.
  5. In the closing to the view (0.1 s) a pad word gets one direction bit, not two. For a word with two keys
     the mover's update adds a sideways share (0x9EA062 to 0x9EA1B9, read in part) whose size comes from the
     vector's x (0x9EA0EF): the speed for the keys, the stick's x on a pad frame.
- Why the bit and not a hook that rewrites the vector at 0x94280B: both give the same travel. The bit needs no
  new patch, and the engine then runs the code it runs for every key press.
- What stays the engine's: walk or run by the stick's length, the analog pace factor, the right stick's turn of
  the view (the look code, through version 13's patch). After the stick is let go the engine builds the keys'
  word again, and the weight layer's stop holds "forward" on it as before.
- The engine's dead zone is per axis: an axis under 24 % of the full push is zero. A full push within 13.9
  degrees of an axis is therefore exactly that axis. DS4Windows' own dead zone (10 %) and anti-dead-zone (20 %)
  come before it.
- Two guards on the stick's read. At load, and again after all plugins have loaded, the plugin looks at the
  engine's read: 0xA23390 has to start with `push ebp`, and the three instructions that name the pad state
  (0xA23401, 0xA2340C, 0xA23422) have to stand as read from the game. In a control frame the stick's angle is
  taken only when it lies within a quarter turn of the word's direction bit (the engine takes forward or backward
  within 59.5 degrees of that axis and left or right within 30.5). When either fails, the pad word's own bit is
  the direction: four directions, still with 0x40, and a log line says so.
- The switch: `[Turn] bStick`, built in as 1. 0 is version 19. The keys are not touched by either value: a word
  with 0x40 never enters the pad's rule.
- The frame log's last three columns: `pad` (0 the keys' word or no direction; 1 a pad word, the stick's angle
  was taken; 2 a pad word, its own direction was taken; 3 a pad word with the rule off or `[Turn]` off),
  `stick_x` and `stick_y` (the stick as the engine cuts it, in every row the pad state can be read).
- Not known until the take: whether the engine's read stands in the copy's process as in `lab`'s image
  (Controller Support NVSE is ticked there now; the log's line at load says); whether a plugin of the copy reads
  0x40 from the mover (kNVSE holds the mover's vtable entry; the keys' words carry the bit all the time, so a
  reader would take the pad for the keys while the turn acts); how the body's turn feels with a stick whose
  angle changes all the time (the time constants are the keys'); the walk at half a push under the weight layer.
- Tests: `plugin/README.md`, "Version 20".

## M4: people other than the player

- Speeds: from M1 (`iActors` 1).
- Start: the same `v` rule through the same five calls in `PickAnimations`, keyed by the actor. The
  wanted speed is the engine's own for that actor.
- Stop: open. The AI drops the direction flags when it wants the actor to stand at a point; holding
  them would carry the actor about a metre past it. Probe N: hook `ActorMover::SetMovementFlags` in log
  mode on the settler of F16 and on one fight; write how often and where the AI stops an actor (a
  path's end, a door, furniture, cover). Then choose between a short hold and none.
- People already turn toward their travel, at the engine's rate. The settler's 90 degree snap in 0.2 s
  (F16) is the thing to soften; where the AI sets an actor's heading is not read yet.
- Companions' sprint: Enhanced Movement's own rule or one speed rule of the plugin. Decided here.

## M5: start and stop animations, by eye

After M2 and M3 play well: the lean at a start, the stopping steps, the pivot. Candidates under the new
speeds: Enhanced Animations and Dramatic Inertia (`MODLOG.md`, question 1). Also here: whether the
sprint clip should start only once `v` passes the run speed. Then the camera's lag at a start (0.35 to
0.4 m in Mafia), which belongs to the camera layer.

## Settings (`NVCombat.ini`, read again when the file changes)

    [Move]    bEnable, iActors, fWalkSpeed (119), fRunSpeed (266), iWeaponPenalty (1)       in version 5
    [Weight]  bEnable, fAccel (946), fAccelSprintLow (484), fAccelSprintHigh (200), fStopTime (0.225),
              fDecel (473), fStopEndSpeed (20), fGaitSwitchStart (0), fGaitSwitchStop (150),
              fAimMoveMultPistol (1.0), fAimMoveMultRifle (0.69)                            in version 6
              fDecelAim (1400)                                                              in version 7
    [Agility] bEnable, fRunPerPoint (0.025), fWalkPerPoint (0), fAccelPerPoint (0.06)       in version 8
    [Turn]    bEnable, fTurnTauRun (0.29), fTurnTauStand (0.14), fAimTurnTime (0.1), fPivotAngle (135),
              fAttackHold (1.0), iStates (1: every third-person state; 0: weapon out and not sneaking)
                                                                                            in version 11
    [Debug]   bLogMove (the columns below; in version 5), iProbeTurn, fProbeTurnDeg, fProbeTurnRate (probe T;
              in version 7; columns `pt_mode`, `pt_offset`, `pt_back`)

A missing section leaves its layer off. With all four off the plugin changes nothing in movement. The
values in brackets are the plugin's built-in ones, used when a key is missing; the first four of `[Weight]`
were 473, 242, 100 and 0.45 until version 7. With `[Agility]` the row has two more columns, `mv_agi` and
`mv_agi_acc`, after the ones listed below.

Columns of the frame log with `bLogMove`, as version 6 writes them (each is described in
`plugin/README.md`, "Logs"): `mv_calls`, `mv_in` and `mv_out` (the word before and after the plugin),
`mv_held`, `mv_w`, `mv_v`, `mv_state`, `mv_base`, `spd_walk`, `spd_run`, `spd_bits`, `calc_walk`, `calc_run`,
`anim_mult`, `anim_mult_1st` (+0x10C of the two bodies), `pick_calls`, `pick_sites`, `spd_reads`,
`spd_read`, `orbit_yaw`, `orbit_pitch`, `view_yaw`, `view_pitch`, `body_yaw`, `seat_rot`, `cc_vx`,
`cc_vy`, `cc_vz`, `cc_state`, `off_player`, `off_npc`, `off_other`, and the `npc_` columns of one
followed person. With `[Weight]` off `mv_v` equals `mv_w` and `mv_state` is 0. With it on, `mv_state` is
1 standing, 2 at the wanted speed, 3 rising, 4 falling while moving, 5 the stop (the direction is kept),
6 in the air, 7 not managed for another reason; `mv_base` is the run speed without the sprint.
`view_yaw` is the engine's look heading and `body_yaw` the player's heading; with M3 the first is the view
and the second the body, and `seat_rot` is their difference. Version 11 adds five columns at the end of a row:
`turn_mode`, `turn_want`, `turn_hold`, `turn_act` and `turn_back` (`plugin/README.md`, "Version 11"), and
version 12 one more after them, `turn_look` ("Version 12"); with
M3 `mv_in` is the keys' word and `mv_out` what the engine got. `tools/move_report.py` reads position and heading as
before; `tools/move_probe.py` reads the new columns.

## Probes of stage M0 (plugin logs only, changes nothing)

Run on 2026-11-25 in `lab` as it is (no movement mod, NVCombat's camera on, 60 fps limit: median frame
time 16.66 ms), Save 4, `bLogMove` 1, `[Move]` off: the takes F03a, F13 and F15a, and two new ones, M0x
(jumps, Caps Lock, vanity camera, first person, Pip-Boy, pause menu) and M0y (keys changed in the air).
Files in `reference/fnv/probe/move/m0/`; `python tools/move_probe.py <take>-frames.csv` prints the
numbers below. The person of P1 and P2 walks only in the first 11 s after a load, before a take's rows
start, so those rows are in `person-frames.csv`.

| | Question | Decides | Answer |
|---|---|---|---|
| P1 | How many times per frame does `PickAnimations` run for the moving player, and for a walking person? | the speed hook or the pace fallback (M2, M4) | Once, in every one of 6,700 rows, standing too, always from 0x9426AE. One speed read per frame while a direction bit is set, none standing and none in the air. A walking person (00104F0A): once per frame from 0x888588 with one speed read, on another thread. The speed hook is taken; the fallback is not needed. |
| P2 | Is `anim_mult` the engine's speed over a constant per clip, and what is measured speed over formula speed per clip? | the trim of `fWalkSpeed` and `fRunSpeed` | Yes: 84.70 / 85, 338.80 / 353, 308 / 353 (pistol), 77 / 81 (aim walk), 277.2 / 364 (rifle). Measured over formula: walk 1.04, run 1.03 to 1.04, pistol run 1.04, backward run 0.90, sideways run 1.01, aim walk 1.00 forward and 1.04 to 1.09 otherwise, first person run 1.01; the person's walk 0.98 to 1.00. With 119 and 266 set: 1.03 to 1.04. No trim yet. |
| P3 | Does the mover hook run every frame of play, standing too? Which words arrive for each key, with aim, with Caps Lock, in first person, in a menu? | where `v` is updated | One call in every row. Words: "What the probes add". Aim gives the walk bit. First person gives the same words. No call in the pause menu (3.4 s) or while the Pip-Boy is up (2.6 s). The word comes out of kNVSE's and the game's code unchanged, except that the mover keeps a turn bit five frames longer. |
| P4 | Orbit yaw and pitch in third person, in first person and in the vanity camera; any write outside it? | M3 | Both are 0 in every row outside the vanity camera, in both views. With the view key held 4 s they followed the mouse (yaw 5.3 rad around for 600 counts, wrapping at pi; pitch 0 to 0.59 for 200 counts) and were 0 again in the first row after the key was released. The look heading equalled the player's heading in every row; player +0x6E4 was 0. |
| P5 | Who owns each site at load and after all plugins have loaded? | the chain order | The two formula sites, the twelve `PickAnimations` calls and the five speed reads: the game at load, NVCombat afterwards. The mover's vtable entry: kNVSE at load; NVCombat chains in front of it after all plugins have loaded and still owns it after each load of a save. 0x941B60 and 0x94215F: xNVSE (after all plugins). 0xCD400B: Stewie's Tweaks. The two pace calls, the other Player Physics sites, the vtable entries of `CalculateWalkSpeed`, `CalculateRunSpeed` and `Move`: the game. 0xC6D4E4 is not a call here (JIP has not placed its hook). |
| P6 | In a jump: which path moves the player (the controller's velocity against position)? | what "not managed" must cover | The controller's velocity: position speed over it is 7.08 on the ground and in the air, on both axes. On the ground that velocity comes from the animation; in the air from the word and the cached speed ("What the probes add"). Controller state 1 for one frame at take-off, 2 for 49 frames, 0 again at landing; single frames of state 2 on bumps. |

## Engine facts used

FNV 1.4.0.525. "Read here": from the process image of 2026-11-25 (`reference/fnv/probe/mem/`), `lab` at
the main menu. JIP = JIP LN source; xN = xNVSE source. "Probe": seen in the game on 2026-11-25. Version 5
uses the rows on the word, the mover, the cached speeds, the calculation, the formula and
`PickAnimations`; version 11 uses the look heading's row (the seated rotation), the heading's setter and
the animation action; version 12 uses the two rows on the look code's yaw; version 13 patches inside the
turn by an angle (its row) and no longer needs the look code's rows; version 14 patches the call in the
player's talk function and uses the rows on the talk and on the seated rotation's writers; version 15 patches
the call in the furniture's activation and uses the rows on a seat taken, on when the setter does nothing and
on xNVSE's load messages; version 20 reads the pad state and uses the rows on the pad (the last seven rows of
the table); the rows on the
orbit yaw, `Actor::Move` and the controller's writes are still
unused by running code. The plugin checks every site at load as it does for the camera: a site that is
not the expected call is not patched. `plugin/src/engine.h` holds the same facts as constants.

| Fact | Value | Source |
|---|---|---|
| Movement word | 1 forward, 2 backward, 4 left, 8 right, 0x10 and 0x20 turn, 0x40 from the keyboard (set in every word of the player), 0x100 walking, 0x200 running, 0x400 sneaking, 0x800 swimming, 0x1000 jump (never seen in the player's word), 0x2000 flying | JIP; use read here; probe |
| Mover | actor +0x190; `PlayerMover` vtable 0x109297C, `ActorMover` 0x109223C; `SetMovementFlags` at +0xC, `GetMovementFlags` at +0x20 | JIP; read here |
| Player's word applied | indirect call at 0x941D4B; the word is the 16-bit local at ebp - 0x6C of the control function | read here; xN names the local |
| `PlayerMover::SetMovementFlags` in `lab` | the vtable entry points into kNVSE | read here |
| `PlayerMover` vtable | +0xC `SetMovementFlags` (kNVSE in `lab`; the game's is 0x9EA3E0), +0x14 0x9E9E50 and +0x18 0x9EA2F0, both called by the control function with the frame's seconds (0x942830, 0x941D7E); +0x18 keeps the turn bits in the word while their timer (mover +0x9C) runs | read here |
| The player's key vector | built in the control function at ebp - 0x1BC from the four keys and `GetMovementSpeed`; used only at 0x942752 and 0x94278D, inside the block 0x942721 to 0x9427EF, which needs the byte at 0x11C3C0D (0x456C70 returns it) or a second flag read through 0x11E0B64 | read here |
| Movement controls disabled | player +0x680, bit 0x01 | xN (`kControlFlag_Movement`) |
| `Actor::GetMovementSpeed` | 0x8A0B10: run or walk by the word, swimming and flying apart. Thirteen callers: 0x5C3259, 0x885732, 0x91281A, 0x92FF78, 0x9418A3, 0x941B60 (through xNVSE), 0x946F67, 0x99C7AF, 0x99D352, 0x9DDCC9, 0x9E1E6C, 0x9E3546, 0x9EA9F4 (path following, vtable 0x1092A08) | read here |
| Its call in the control function | 0x941B60, owned by xNVSE, whose hook reads the game's frame through EBP: a hook chained in front of it must not change EBP | xN; read here |
| Cached speeds | `GetWalkSpeed` 0x884DC0, `GetRunSpeed` 0x884EB0; process +0x2C `cachedValues`: walk +0x38, run +0x3C, valid bits 0x1000 and 0x2000 at +0x44 | JIP; read here |
| Calculation | `CalculateWalkSpeed` vtable +0x458 (0x885A50), `CalculateRunSpeed` +0x45C (0x885BF0), shared by Character and PlayerCharacter; Creature 0x8D4EB0 and 0x8D4F10 | JIP; read here |
| Formula calls | 0x885B88 calls 0x647D10; 0x885D24 calls 0x647F00; perk entry 0x2A applied at 0x885D60 | read here |
| Formula arguments | walk: owner, weapon, armor, sneaking, holstered, is a person (virtual +0x218), overencumbered (+0x358); run: owner, weapon, armor, holstered, is a person, sneaking, overencumbered (cdecl, seven 32-bit values, float result). The owner is the actor + 0xA4. The holstered bonus needs holstered and a person; the two-hand penalty needs a weapon, holstered false and type 2, 5, 6, 8 or 9 (0x646CB0; type 7, the energy rifle, is not in its table), 8 and 9 with `fMove2HBigPenalty` | read here; probe (the results without the weapon terms are equal holstered, with pistol and with rifle) |
| Speed settings (value at address + 4) | `fMoveBaseSpeed` 0x11D0448, `fMoveRunMult` 0x11D0898, `fMoveSneakMult` 0x11CFFF4, `fMoveNoWeaponMult` 0x11D0C30, `fMove2HRPenalty` 0x11D08BC, `fMove2HBigPenalty` 0x11D09AC, `fMoveMediumArmorPenalty` 0x11D0024, `fMoveHeavyArmorPenalty` 0x11D0EAC. At plugin load they hold the exe's own values (base 85, sneak 0.6, big penalty 0.15); the data files set 77, 0.57 and 0.1 before a save is loaded | JIP; values read here; probe |
| `Actor::PickAnimations` | 0x895110; twelve callers: 0x888588 (people, on another thread), 0x8EF2AE, 0x8FEA2A, 0x8FEB3D, 0x8FEBED, 0x921A88, 0x92258D, 0x94006C, 0x9400B0, 0x9426AE (the control function, the only one seen for the player), 0x94753A, 0x971C20 | read here; probe |
| Speed reads in it | 0x896BFD, 0x896C6E, 0x896F8A (walk); 0x896C0D, 0x896F7A (run); actor in ECX, float result; one per frame for an actor with a direction bit on the ground | read here; probe |
| Pace | `AnimData` +0x10C, set by 0x8950F0 from 0x896FF6 and 0x897136 as the function's first argument x speed / forward clip speed; the clip speed from 0x494300, cut to a whole number (its lookup is hooked by kNVSE) | JIP (field); read here |
| `Actor::Move` | vtable +0x250, 0x8A62B0 for all three actor classes | JIP; read here |
| Character controller | process +0x138; `velocity` +0x4F0 (Havok units: position speed is 7.08 times it), state +0x3F0 (0 on the ground, 1 take-off, 2 in the air), throwback +0x500 and timer +0x524; JIP's velocity hook at 0xC6D4E4 (not placed in `lab`) | JIP; probe |
| Animation data | process +0x1C0 (third-person body), player +0x690 (first-person body); both hold the same pace | JIP; probe |
| Player Physics' sites | 0xCD414D, 0xCD45D0, 0xCD4A2A (calls of 0xD6AEF0); 0xCD47AB, 0xCD4AA2 (0xC6D5C0); 0xCD400B; 0x94215F; four vtable entries of the character states | its DLL's hook table |
| Camera angles | `UpdateCamera` stores the look heading (virtual +0x2BC) in 0x11E076C and the pitch in 0x11E0764; yaw = 0x11E076C + 0x11E0B60 at 0x94B4DB; pitch = 0x11E0764 + 0x11E0B58 | read here |
| Look heading | the player's virtual +0x2BC (0x953F20) = the actor's heading (0x8BD7B0) + player +0x6E4 (seated rotation), normalised | JIP (field name); read here |
| Orbit yaw writes | 0x942CE7 (vanity starts, zero), 0x942DFF (vanity ends, zero), 0x945D4D (mouse in vanity), 0x9500FE (a reset function that ends at 0x95010F; its callers are not read) | read here |
| `Actor::IsAiming` | 0x8BBC10, calls the process virtual +0x404 | read here |
| Heading's setter | actor virtual +0x2C4, 0x8A6A00 for the player and for people. Read again on 2026-11-28: it passes the angle on to 0x931B60 only while the actor's life state (+0x108) is 0 or 4. 0x931B60 does nothing when the actor's virtual +0x230 is true, or in sit states 4, 5, 9 and 10 when the process's virtual +0x4C8 is not zero and the actor is the player; else 0x4B1480 brings the angle into 0 to 2 pi and the heading is written (through 0x5757A0 or 0x5757D0). The engine's look code calls it (0x9447E6, and through 0x931D30 for the mouse). The virtual +0x230 is 0x884560 for the player: true when the process's virtual +0x40C is not zero (not read further). In version 14's play the setter did nothing in the frame the knocked state became 1 (heading 3.02968 before and after a call with 2.32098), so a knocked down player keeps the heading, and so does one whose life state is not 0 or 4 | JIP; read here; probe T; used by version 11; version 14's play (frames 17780, 17781); used by version 15 |
| Look code, yaw | The look function 0x9445B0 has five cases (table at 0x946008); case 0, from 0x945506, is the mouse and the stick. Its yaw part, 0x945D97 to 0x945F95, runs when the frame's turn is not zero (or the function's second argument is set). In vanity mode (0x11E07B8, or 0x11E07C1 with the process's virtual +0x610 zero) the turn goes into the orbit yaw. Else it sets the turn bits 0x10 or 0x20 in the word its third argument points at, and skips the turn when the life state is not 0, when 0x8A7570 returns 10 or when 0x93A740 returns true (the last two not read further). Then by the sit state (virtual +0x214, 0x8D8800): 4, the seated rotation takes the turn and is kept within -pi/2 to pi/2; 0, 0x931D30 is called with the turn; any other value, nothing | read here 2026-11-28; the first run of version 11; used by version 12 |
| Turn by an angle | 0x931D30 (this-call, one float): calls the virtual +0x2BC (the look heading: heading plus seated rotation, into 0 to 2 pi), adds the angle and passes the sum to the heading's setter (virtual +0x2C4). The seated rotation is not changed, so with one that is not zero the heading jumps by it. Twelve direct callers; the look code's is 0x945F90 | read here 2026-11-28; the first run of version 11 (new seated rotation = 2 x old + the mouse in every mouse frame) |
| The look heading's call in it | 0x931D43, eight bytes: `8B 82 BC 02 00 00` (mov eax, [edx + 0x2BC]) and `FF D0` (call eax), with the actor in ECX, its vtable in EDX and one argument (0) pushed at 0x931D39; the float result is added to the angle at 0x931D4B. The function is 62 bytes (to 0x931D6D) and starts with `55 8B EC`. Version 13 writes a call of its own function and three no-ops there | read here 2026-11-28; the stub test runs the function's bytes with the patch in them |
| Callers of the turn by an angle | 0x88D4BF, 0x8AD555, 0x919930, 0x921C85, 0x922215, 0x922492, 0x925DD8, 0x92807F, 0x945F90 (the look code), 0x9538D3 and 0x953915 (both in 0x953060, which stands among the player's functions, works on an angle difference and calls the turn while the sit state is 0; its callers are 0x706B14, 0x761E06, 0x762E8A and 0x762F85), 0x9634C9. Only the look code's call was read in full; 0x953060 in part; the others not | read here 2026-11-28 |
| Turn bits in the player's word | The look code sets 0x10 or 0x20 in the word its third argument points at when the frame's turn is not zero (0x945DD0 to 0x945E18). That word is not the one that reaches 0x941D4B in the copy: none of the 97,510 control frames of version 12's session has a turn bit in `mv_in`, the 1,135 mouse frames included | read here 2026-11-28; version 12's frame log |
| Script writes of the player's angle | B42 Recoil (in the copy) calls JIP's `GetAngleEx` and `SetAngleEx` on the player in each frame of a recoil and of its return: new Z = the heading field + its angle. How `SetAngleEx` writes the field was not read; the frame log shows the heading changed between two control frames | its scripts `ApplyRecoil.txt`, `ApplyReturn.txt`, `OnFire.txt`; version 12's frame log (frames 71856 to 71859) |
| A talk's start and end, the player's part | 0x961D90, the player's virtual +0x278 (vtable entry 0x108ACB4), this-call with one flag: calls 0x9500A0, then with 1 copies the seated rotation into the float at 0x11E0D60 (0x961DAA), with 0 copies that float back (0x961DBB), then calls the actor's part 0x933890 with the flag (0x961DCF). 74 bytes, starts with `55 8B EC`. Nothing else in the exe names 0x11E0D60 | read here 2026-11-28; version 13's run (the value of before the talk came back at its end); the stub test runs the function's bytes with the patch in them |
| Who calls it | The dialogue menu's start, 0x761A20: the player's with 1 at 0x761D72, the speaker's at 0x761DBC, then the switch to first person (the call at 0x761DEF is itr-nvse's in `lab`; the game's target is not read) and the turn to the speaker, 0x953060, at 0x761E06. The menu's end, 0x762160: the speaker's with 0 at 0x762267, the player's at 0x76227F | read here 2026-11-28 |
| The turn to a talk's speaker | 0x953060 (player, the speaker, a share of 0 to 1, a flag): while the sit state is 0 it calls the turn by an angle (0x9538D3, 0x953915) with a share of the angle from the look heading to the speaker; else it adds that share to the seated rotation (0x953A0D, 0x953A4C). Callers 0x706B14, 0x761E06, 0x762E8A, 0x762F85 | read here 2026-11-28 |
| Writers of the seated rotation | Zero: the player's constructor (0x938B9E), a reset at the player's vtable +0x70 (0x95CC37, in 0x95C9C0), and 0x5098C0 (callers 0x509849, 0x509869, 0x925E55, 0x925ED6, 0x927B5D, 0x928868; see "A seat taken"). The look code's seated branch (a turn, kept within -pi/2 to pi/2). The seated branch of 0x953060. 0x961D90 at a talk's end. Saved and loaded with the game: the field's address is passed at 0x955AD9, 0x9575A9, 0x959471 and 0x95A743 | read here 2026-11-28 (every instruction of the image with the displacement or the immediate 0x6E4) |
| A seat taken | 0x5098C0 (this-call on the player, no argument, 22 bytes, starts with `55 8B EC`) writes zero into the seated rotation and nothing else. The furniture's activation, 0x5095B0, casts its activator (0xEC43FB; the result is used as the player from there on) and reads the sit state (virtual +0x214). Standing, when 0x5094F0 returns false (a seat, by what the run shows; when it returns true the function takes a branch with message boxes and a call of 0x7054F0, not read further, and clears nothing): 0x950340 with 1, 0x5098C0 at 0x509849, 0x953D80 with the furniture. Seated: 0x950340 with 1, 0x5098C0 at 0x509869, then a virtual of the player (standing up). 0x950340 sets player +0x64D and, when player +0x64A is zero, calls 0x950110 with 0 (the view switch's caller). 0x953D80 makes a package (0x670B90 with 6) for the furniture and gives it to the player (virtual +0x2F4); the seat's heading comes with it one or two frames later. In `lab` xNVSE has a jump at 0x509660 and itr-nvse a call at 0x509679, both in the branch 0x509849 is not in. The four other callers stand in the process's furniture code (functions 0x925700, 0x9278D0 and 0x9287E0): each sets the sit state (process +0x13D) to 0 and, for the player, calls 0x5098C0; 0x925700 also holds the turn of a person, not the player, to the furniture's heading (0x925DB5, 0x925DD8) | read here 2026-11-28 (0x5095B0 in full; the four in part); version 14's run (three chairs: the seated rotation zero one or two frames before the heading 5.92100); version 15 patches 0x509849; the stub test runs the function's bytes |
| xNVSE's load messages | `kMessage_PreLoadGame` (6) before the game reads a save, `kMessage_PostLoadGame` (8) after the load. Camera frames come between the two with the save's values in the player: version 14's run, a console `load` from another cell: frame 92427 with the new place and the old heading, 92428 with the save's heading and seated rotation, the plugin's reset 39 s later, with the console closed; the play: "camera owned" 0.17 s before the reset at each of the four loads after a death | xNVSE's `PluginAPI.h` from memory for the number 6 (not read here; 1, 2, 7, 8, 14 and 18 are in use and fit); version 14's logs; used by version 15 |
| The view switch | 0x951A10 (player, one flag), called from 0x93FC36, 0x942B73 (the control function), 0x9501EC and 0x950279 (both in 0x950110, which has 21 callers), 0x950329 (in 0x950290) and 0x95C7C3. In `lab` Enhanced Camera and ShowOff hook its end (0x9520D8, 0x9520E1) | read here 2026-11-28; not read in full |
| Stewie's Tweaks, `bTurnFurtherWhileSeated` | On in every INI set of FNV Wild Card. Its hook at the view switch's end (0x9520E1; DLL offset 0x6C0C0) cuts the seated rotation to -2 to 2 rad after a switch to first person (flag set, player +0x64C zero). Its call at 0x945E9F stands in place of the look code's limit: 2 rad in first person, none in third | its DLL in the copy, read 2026-11-28; version 13's run (-3.14152 became -2.00000 in the frame the view went to first person) |
| Animation action | HighProcess +0x2EC, a signed 16-bit value: the getter 0x8DA230 is `movsx eax, word ptr [ecx + 0x2EC]`, and 0x8FE64B stores -1 when a process is set up. Values by JIP's names: -1 none, 0 equip, 1 unequip, 2 to 6 the attack actions, 7 block, 8 recoil, 9 reload | JIP (names); read here 2026-11-28; the values are not seen in the game before version 11's `turn_act` column |
| Sprint perk | `EMPerkSprintSpeed`: entry point 0x2A, multiply, value 1 | Enhanced Movement's plugin file |
| Actor value, cut to its range | 0x66EF50: this-call on an ActorValueOwner, one stack argument (the actor value's code; Agility is 10), float result. It calls the owner's virtual +0xC and then 0x66F190 (code, value), which cuts a SPECIAL value to 1 to 10 and a skill to 0 to 100 | read here 2026-11-26; Stewie's Tweaks 9.70 calls it the same way; first used by version 8, not yet run in the game |
| The pad's stick in the control function | 0x941100 to 0x9411E3, while 0x4B71D0 returns true: 0xA23390 with (0, 7), (0, 9) and (0, 8) gives the left stick's x, the right stick's x and the left stick's y; a left value under 7849 and a right value under 8689 (absolute) become 0; the left values become value x 100 / 32767 in whole numbers, later divided by 100.0 (0x9413E7 to 0x941405) | read here 2026-11-30; used by version 20 |
| The pad's word | 0x9413CF to 0x94197E. One direction bit: forward or backward when the absolute value of y x `fForwardBias` (0x11E0B94, 1.7) is above that of x, else left or right (0x94144D to 0x94154C). No 0x40. Walk or run from the stick's length, cut to 1: above 0.95 the factor in 0x11A3B3C is 1, between 0.8 and 0.95 and below 0.8 it comes from a remap (0x4B3AB0), and the run bit also needs the run control or that length, a process value (virtual +0x3E4, not read) other than 7, no overencumbrance, no aim and the player's +0x640 under `fGrabMaxWeightRunning` (0x9416D3 to 0x94179C; xNVSE has a jump at 0x941702); else 0x100 and `fMaxAnalogWalkSpeed` (0x11E0B78, 1.8). The keys' way starts at 0x941983 and sets 0x40 first of all | read here 2026-11-30; session B's frame log (0x0201, 0x0202, 0x0101 with the stick, 0x0240 at rest); used by version 20 |
| The mover's vector | PlayerMover +0x88, three floats, written by 0x9EA570 (callers 0x93FEB8 with the zero vector at 0x11F426C, 0x94280B in the control function, 0x947591). At 0x94280B it gets the control function's local at ebp - 0x1E0: on the pad the stick's x and y times `GetMovementSpeed` x the factor in 0x11A3B3C (0x9418A3 to 0x9418C4) x 4.25 (0x941933); for the keys one fixed axis times that speed (0x941B87). Saved and loaded with the mover (0x9EA5A0, 0x9EA610) | read here 2026-11-30 |
| The mover's update | 0x9E9E50, the PlayerMover's virtual +0x14, called from the control function at 0x942830 with the frame's seconds. It reads the animation's travel of the frame (0x494390, into a local vector), zeroes it when 0x8B7320 returns true for an object of the player (not read), and then, when the word (mover +0x94) has a direction, two player states are false (virtual +0x2E8, 0x50D4A0), the vector's and the travel's lengths are above zero and the word's 0x40 is clear, sets the travel's x and y to the vector's x and y over its length times the travel's length (0x9E9F92 to 0x9EA05F). For a word with a bit of 1 or 2 and a bit of 4 or 8 it then adds a sideways share from the vector's x (0x9EA062 to 0x9EA1B9, read in part). It ends in `Actor::Move` (virtual +0x250, 0x9EA232) | read here 2026-11-30; session B's frame log (the travel is the body's heading plus the stick's angle); used by version 20 |
| Who tests 0x40 of the player's word | Only 0x9EA02D, in the mover's update. Searched: `and` or `test` of 0x40 within 32 bytes after each of the 486 reads of [register + 0x94] into a register and after each of the 242 virtual calls through +0x20 (`GetMovementFlags` is 0x9185E0 for the PlayerMover, at +0x1C and +0x20 of its vtable) | read here 2026-11-30 |
| The pad state | 0xA23390 (this-call on the input object, pad index, value index 1 to 10; a jump table at 0xA23460): for 7, 8, 9 and 10 it returns the 16-bit values at 0x11F35B0, 0x11F35B2, 0x11F35B4 and 0x11F35B6 while the byte at 0x11F35C8 is not zero, else 0. 37 direct callers, most of them in menu code; the control function's are 0x941118, 0x94112A and 0x94113C, the look code's 0x9455DA, 0x945629 and 0x9456C0. The exe's two XInput imports sit at 0xFDF394 and 0xFDF398 and no code in the image names those two slots (how the state is filled was not read) | read here 2026-11-30; version 20 reads the two left values and checks the three instructions at 0xA23401, 0xA2340C and 0xA23422 |
| The pad's flag | 0x4B71D0: true when the byte at 0x11D8A84 is not zero and the byte at 0x11D8C50 is zero. The control function reads the stick and takes the pad's way while it is true (0x941100, 0x9413B5); the view key's release skips its chase distance comparison when it is true (`docs/camera-design.md`, "The view key and the chase distance"). In the copy the word carries 0x40 whenever the stick rests, so there the pad's way runs only while the stick is pushed; why is not read | read here 2026-11-30; session B's frame log |

## Files and tools

- Code: `plugin/src/`, the same DLL (`MODLOG.md`, "Where the rebuilt mechanics run"). New: the movement
  rules as plain functions beside `camera_math.h`, with a host test against this file's numbers, and
  stub tests for the mover hook and the speed hooks.
- `tools/fnv_mem.py`: `dump` copies the exe's image out of the running game; `dis`, `func`, `vt`,
  `xref`, `f32`, `who` read the copy with the game closed. The copy is the user's own game image and is
  never part of a release.
- `tools/esp_scripts.py`: script sources and game settings of a plugin file.
- `plugin/src/move_math.h` (the M1 and M2 rules), `plugin/test/engine_model.h` (the engine's formula as
  read, for the two tests). How to switch the layers and read the log lines: `plugin/README.md`, "Movement".
- `tools/move_probe.py`: the numbers of P1 to P6 from a frame log. `tools/fnv_drive.py move M0x <config>`
  and `M0y`: the two extra takes of stage M0.

## Build order

1. Done on 2026-11-25. Heavy lane, one session: plugin version 5 with stage M0 (the log columns and
   the probes P1 to P6) and M1 (the two formula hooks). Built, tested on the host and in the stub,
   installed in `lab` with `[Move] bEnable = 0` and `bLogMove = 1`; the probes run.
2. Done on 2026-11-25. Light lane: Enhanced Movement on with the INI above and `[Move] bEnable = 1` set
   before the game starts; takes F03a, F03b, F03c, F03-1st, F03s1 to F03s3 and F05 as configuration `m1`.
   Walk 119.5 to 124.2, run 269.5 to 276.3, sprint 435.7 to 441.7 u/s, people's walk 119: no trim
   (`reference/fnv-movement.md`, "Configuration `m1`"). Next: the user plays M1.
3. Done on 2026-11-25, heavy lane: plugin version 6 with M2, after the user's verdict on the speeds.
   Built, tested on the host and in the stub, installed in `lab` with `[Weight] bEnable = 1`, checked in
   the game ("M2", "Checked in the game").
4. Light lane: the takes of configuration `m2` and one review video; Claude drives, the user judges from
   the video (handoff `.claude/handoffs/20261125-light-m2-takes.md`). Then the user's verdict on M2.
5. Probe T: done on 2026-11-25. M3: built on 2026-11-28 as plugin version 11 (heavy lane; host and stub
   tests); first run that night (the mouse spins the view); repaired the same night as version 12; version 12's run (the view jumps at a shot) and version 13; version 13's run (a talk ends with the view turned away) and version 14, all on 2026-11-28. Light lane: the takes of `docs/feature-plan.md`, "P2"; the user judges.
6. M4 and M5 as above.

Each step ends with one take without the frame limit (`MODLOG.md`, "Frame rate").

## Open

- Decided 2026-11-25, late night, by the heavy lane (the user watched the M2 review video, found nothing that
  bothered the eye and left the open settings to it; each is one INI value and can be changed back):
  - Walking steps at the end of a stop stay on (`fGaitSwitchStop` 150); at a start they stay off
    (`fGaitSwitchStart` 0).
  - Aim during a run gets its own rate, `fDecelAim` 1400 (0.12 s); `fDecel` stays 473 for sprint to run.
  - Creatures keep the engine's speeds. Looked at again when fights are tuned (features 4 and 6).
  - Sprint costs no Action Points until feature 5 decides the meter. Armor slows the sprint as it slows the
    run.
  - Enhanced Movement's `bStrengthRequirements` is set to 0: a weapon above the character's Strength no
    longer blocks the sprint. Reason: `SPEC.md`, "Stats", item 2 (Strength keeps a small effect, not a hard
    one); a drawn heavy weapon still slows by a tenth. Not looked at in the game after the change.
- The open finding of `m2-startstep` is explained (frame log of F03s1): with `fGaitSwitchStart` 150 the word
  passed on is the walk word until `v` passes 150 (0.30 s), and Enhanced Movement starts its sprint only when
  the run word passes. Until then the plugin sees a plain run and uses `fAccel` 473 in place of
  `fAccelSprintLow` 242, so 266 u/s comes after 0.78 s in place of 1.07 s. Both earlier observations are
  this one effect. The setting stays 0, so nothing follows from it.
- Decided 2026-11-25: the air stays the engine's ("M2", "The air"). Open only if play asks for weight in
  a jump: which read gives the air its speed.
- Decided 2026-11-25: other people's cached speeds are not cleared when a `[Move]` value changes while
  the game runs. Walking the list of loaded actors from the camera's thread, while their updates run on
  another thread, is a risk taken for a tuning convenience, and the three speeds are settled. A load
  still does it. M4 keeps a state per actor; that state can carry the number of the last settings change
  and clear a stale actor's speeds at its next speed read. It is added there if tuning needs it.
- For M4, from P1: the speed reads of other people run on another thread. The state per actor must be
  safe there, and the frame time used for it must be the one that thread's update uses. M2's state is the
  player's only and is touched on the camera's thread only.
- Measured in `m1` and its review takes: sprint (the perk's 1.62 on top of 266 gives 430.92, measured
  435.7 to 441.7), a heavy weapon (0.9 times), heavy armor (0.85 times), people's walk at 119.
- Not read yet: where the AI sets a person's heading, how a jump takes its speed (see "M2", "The air"), and
  where the control function calls the look function 0x9445B0 (the mouse's turn of the heading is read:
  "Engine facts used", "Look code, yaw").
- Player Physics' source: its page says it is on GitHub; a web search did not find it. Its hook names
  and sites were read from the DLL's own table. The cause of its frame gaps stays untraced.
- The light lane's check `em62` runs at the engine's speeds and stays valid: it tests the factor and
  the strafe pause, not the base speed.

## Sources read

- The process image, as above. `Enhanced Movement.esp` 1.43 (39 scripts, four perks) and its INI.
  `360Movement.esp` (one script). `PlayerPhysics.dll` 1.0.3 (strings and its hook table; GPL-3, facts
  only).
- JIP LN NVSE source, commit 5a30ac4 (GPL-3, facts only): `GameObjects.h` (`ActorMover`, `PlayerMover`,
  `Actor`, `PlayerCharacter`), `GameProcess.h` (`CachedValues`, `AnimData`), `havok.h`
  (`bhkCharacterController`), `netimmerse.h` (`TESAnimGroup`), `settings_enum.h`, `hooks.h`
  (`ApplyActorVelocityHook`), `jip_fn_actor.h` (`SetSpeedMult`).
- xNVSE source, commit dfb7928: `Hooks_Gameplay.cpp` (the sites 0x941B60, 0x941702, 0x94215F).
- Modern Camera 2.1 source (MIT): the vanity flag and the chase distance global.
