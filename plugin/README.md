# NVCombat plugin

xNVSE plugin for Fallout: New Vegas 1.4.0.525 (x86). First part: the third-person camera of
`docs/camera-design.md`. Second part, from version 5: movement, `docs/movement-design.md` (step M1,
the speeds of people, and the probes of stage M0; from version 6 step M2, the player's weight at
the start and the stop; from version 11 step M3, the turn toward the direction of travel). The
designs, the numbers and the engine facts
are in those files; this file says how to build, install, switch stages and read the logs.

State (2026-12-29): version 51 (SHA-256 AF5336AC...) is the DLL in the frozen needs-on profile
(`[NoDelete] MU Hardcore Performance Needs On` of the FNV Wild Card copy; freeze
`reference/wildcard/modern-into-needs-on/freeze-20261229`) and the DLL of release 0.51.0. Releases 0.37.0, 0.38.0,
0.41.0 and 0.50.0 shipped versions 37, 38, 41 (its fourth build) and 50. The packaged files and their texts are in `release/`.
The sections from "Version 7" on record each version as it was built; the newest is at the end.

This folder also holds a second, separate plugin, `zMUAnimList.dll` (`src/animlist.cpp`); see the last section.

## Files

- `src/engine.h`: every game address and offset the plugin uses, each with its source.
- `src/camera_math.h`: the camera rules as plain functions (transition, FOV, forward move).
- `src/move_math.h`: the movement rules as plain functions (which weapon terms the engine's speed
  formula gets, the scale to the wanted speed; `StepWeight`, the current speed of step M2; `StepTurn`,
  the body's yaw of step M3).
- `src/squad_math.h`: version 24's rules of the squad log and the flank notice as plain functions (the
  threshold of the engine's ratio test, a goal's type, when a flank starts, who notices it, the cooldown).
- `src/f10_math.h`: version 30's rules of the flight decision as plain functions (the doctrine table's parser, a
  man's kind, the confidence rules, the verdict, the man's record, the scripts' orders).
- `src/rumble_math.h`: version 31's rumble kinds by caller and the rule that passes, scales or drops a rumble.
- `src/config.h`: settings, their start values, the INI reader.
- `src/probe.h`: version 36's load watch (write breakpoints in every thread and a vectored exception handler; off
  unless `[Probe] bLoadWatch` is 1).
- `src/set3d_guard.h`: version 37's guard at Set3D's call of 0x56C7D0 (`[Fix] bSet3DGuard`, on unless 0).
- `src/main.cpp`: hooks, the camera frame, the movement hooks, the logs, the xNVSE entry points.
- `test/test_math.cpp`: host test of the rules and the INI reader against the designs' numbers.
- `test/test_probe.cpp`: version 36's host test of `src/probe.h`, built into the same exe as `test_math.cpp`.
- `test/test_guard.cpp`: version 37's host test of `src/set3d_guard.h`, built into the same exe.
- `test/engine_model.h`: the engine's speed formula for people as read from the game, for the two
  tests. Since version 21 also the engine's group strategy rules that `[Squad]` leans on.
- `../tools/wc_f3_squad.py`: reads `NVCombat_squad.csv` (version 21, `[Squad] bLog`) and writes what each
  combat group did, with a map from above; since version 24 also each man's ratio, threshold and goals, and
  with `--log NVCombat.log` the flank notices.
- `test/test_stub.cpp`: loads the built DLL into a fake game image and plays frames through the
  patched call sites (stages 0 to 2, INI reload, probe switches, the frame log; the speed formula
  sites, the mover's vtable entry, the PickAnimations calls and speed reads; step M2 with a start, a
  stop, a sprint, a jump, a bump, a menu, aim and the gait switch). It tests the plugin's plumbing,
  not the engine facts. Its frames are paced by the clock at 60 a second and it waits a fixed
  number of frames for an INI reload. One check of the swap failed once, in a run beside a disk
  scan, with the reload about half a second late (2026-11-27); run it again before reading a
  single failure of that kind as a fault.
- `../tools/replay_view_rule.py`: runs the first/third person FOV rule over a recorded
  `NVCombat_frames.csv` and prints where it differs from the recorded `fov_out`. Keep its rule equal
  to `UpdateState` in `src/main.cpp`.
- `build/prev/NVCombat.v2.dll`: the version 2 DLL that was in MO2 until 2026-11-23. The version 3 DLL
  (in MO2 until 2026-11-24) was not kept. Version 4 differs from it only in the FOV weight near the
  Pip-Boy (`UpdateState`, the `pipCut` lines; `docs/camera-design.md`, "First and third person").
  `build/prev/NVCombat.v4.dll`: the version 4 DLL that was in MO2 until 2026-11-25. Version 5 leaves
  the camera code as it was. `build/prev/NVCombat.v5.dll`: the version 5 DLL that was in MO2 until
  the night of 2026-11-25. Version 6 adds `[Weight]`; with that section missing or off it does what
  version 5 did.
- `test/test_stub_host.cpp`: since version 30 the stub test's exe, which holds only the fake game image; the test
  above is built as `test_stub_body.dll` ("Version 30").
- `NVCombat.ini`: the stage 0 settings file. `NVCombat_Tweaks.ini`: the Stewie's Tweaks fragment.
- `NVCombat_F10.txt`: version 30's doctrine table, installed beside the INI. Made by `python tools/f10_table.py`
  from `reference/wildcard/f10/roster/`; since version 46 `python tools/f13_bykind.py` adds seven fields to some K lines. Not
  edited by hand.
- `NVCombat_Rivals.txt`: version 34's table of rivals (bands, bases, names, weapons, texts, lines), installed beside
  the F10 table. Made by `python tools/f7_table.py` from `reference/wildcard/f7/rivals_src.txt`, the roster and the
  copy's load order; not edited by hand.
- `build.cmd`, `install_mo2.py`. `build/` and `dist/` are outputs.

## Build

    plugin\build.cmd

Needs Visual Studio Build Tools 2019 (x86 compiler, Windows SDK). It runs the host test, builds
`build\NVCombat.dll`, runs the stub test (about 5 minutes, in three parts at the same time since version 49; an exe and a DLL since version 30,
"Version 30"), and stages the MO2 mod layout in
`dist\NVCombat`. A failing test stops the build before `dist` is written. The line about
`vswhere.exe` is printed by the Build Tools' own script and is harmless.

## Install

    python plugin/install_mo2.py          DLL, tables, tweaks fragment and sliders' page; the INI in MO2 is kept
    python plugin/install_mo2.py --ini    also resets the INI in MO2 to plugin/NVCombat.ini (stage 0)
    python plugin/install_mo2.py --status

Versions 1 to 7 ran in profile `lab` of `D:\Modding\FNV\MO2` (mod `NVCombat`), which no longer exists; the
commands now need `--mo2 <instance dir> --profile <profile>` (see `--help`). In the FNV Wild Card copy the mod is
`[NoDelete] MU NVCombat`. The script puts the mod's line at the top of `modlist.txt`, so it is not used on the
frozen needs-on profile: there a new DLL is copied over the mod's `NVSE\Plugins\NVCombat.dll` with MO2 closed and
`tools/final_freeze.py verify` is run after it (as Part 3 of `docs/modern-into-needs-on.md` did). The INI
the game reads, and the one to tune, is the one in the mod's `NVSE\Plugins` folder. The game and
MO2 must be closed to install. Stewie's Tweaks rewrites the tweaks fragment in its own layout at
game start, so `--status` shows that file as "differs" after a run; its three settings are the
same.

## Stages

The plugin reads the INI again within half a second of a change, while camera frames run (not in
the pause menu).

| Stage | INI | What the plugin does |
|---|---|---|
| 0 probe | `[Camera] bEnable = 0`, `[Aim] bEnable = 0`, `[Debug] bLog = 1` | Nothing in the game. One CSV row per camera frame. |
| 1 rest | `[Camera] bEnable = 1` | Writes side, height and distance into the engine's settings and the chase distance; third-person FOV. |
| 2 aim | also `[Aim] bEnable = 1` | Aim camera: forward move and FOV on one smoothstep. |

Probe switches under `[Debug]`, for stage 0:

- `bProbeFov = 1`: passes `fRestFOV` at the world FOV calls although `[Camera]` is off.
- `iProbeWrite`: a change of the number while the game runs does one write, once. 1: rest distance
  into the chase distance and the wheel settings. 2: wheel settings only. 3: chase distance only.
  9: the values found at the first camera frame, back. Game settings live in the process, so a
  restart also restores them.

## Movement (versions 5 and 6)

| INI | What the plugin does |
|---|---|
| no `[Move]` section, or `[Move] bEnable = 0` | Nothing in movement. The hooks pass every call on. |
| `[Move] bEnable = 1` | Step M1: people walk at `fWalkSpeed` and run at `fRunSpeed` (units per second at SpeedMult 100). Drawing a weapon changes no speed; a drawn heavy weapon keeps the engine's penalty (`iWeaponPenalty`). SpeedMult, crippled legs, armor, sneaking and perks stay the engine's. Creatures keep the engine's speeds. `iActors = 0` limits it to the player. |
| `[Weight] bEnable = 1` | Step M2 (version 6): the player starts and stops with weight. The plugin keeps one current speed and moves it toward the speed the engine wants; the animation's pace follows it. After the keys are released the last direction is kept until the speed has fallen. In the air, swimming, seated, knocked down, dead, in VATS and with the movement controls off the engine's word and speed pass unchanged. |
| `[Debug] bLogMove = 1` | The movement columns of the frame log are filled, and `NVCombat.log` gets one line each time the player's walk or run speed is calculated with other inputs, and one each time step M2 starts or stops managing the player, with the reason. |

- The engine keeps each actor's two speeds until something clears them. When a `[Move]` value
  changes, the plugin clears the player's at the next camera frame (a log line says so). Other
  people take the new value when the engine calculates theirs again; a load does it for everyone.
- A speed formula line reads: `walk speed, player: weapon type 5, holstered 0, sneaking 0: engine
  69.30; weapon terms removed: 77.00, x 1.5455 = 119.00; returned 69.30 ([Move] off)`. "engine" is
  what the game would use, the second number is the game's formula without the weapon terms, the
  third is that times the scale. Lines stop after 200 until the next load.
- Hooks: two call sites of the speed formula (0x885B88 walk, 0x885D24 run), the twelve calls of
  `Actor::PickAnimations`, the five speed reads inside it, and the vtable entry of
  `PlayerMover::SetMovementFlags`, which is replaced after all plugins have loaded and chained to
  what was there (kNVSE in `lab`). With `[Weight]` off all but the formula hooks only count. The
  load log names the owner of every site, and of the sites the design names but the plugin leaves
  alone.
- `[Weight]` values, all read again while the game runs: `fAccel` (units/s2 toward a walk or a run),
  `fAccelSprintLow` and `fAccelSprintHigh` (toward the sprint, under and above the run speed),
  `fStopTime` (seconds for 90 to 10 % of the speed the keys were released at), `fDecel` (toward a
  lower speed while moving), `fStopEndSpeed` (the stop ends under it), `fGaitSwitchStart` and
  `fGaitSwitchStop` (under them a run plays the walk clip, while the keys are held and in the
  stop; 0 is off), `fAimMoveMultPistol` and `fAimMoveMultRifle` (the speed while aiming as a share
  of the walk speed). Start values and what each does to the look: `docs/movement-design.md`, "M2".
- The sprint is found by its size: the engine's run speed more than 1.25 times the run speed the
  formula gave. `mv_base` in the frame log is that formula value.
- `tools/move_report.py` reads a slow stop up to 0.1 s too early (it follows the measured speed,
  which swings with the stride). For step M2 read the stop from `mv_v` and the rows with
  `mv_state` 5.
- With `bLogMove = 1` the plugin follows one person for the probes: the first one
  `PickAnimations` is called for while moving. It lets go after three seconds of standing and at a
  load. The log names the reference id.

## Logs (game folder)

`NVCombat.log`, always written: version, settings on every reload, the first bytes of the game
functions used, who owned each call site at load and again after all plugins loaded, then events
(camera owned or handed back with the reason, aim on and off, weapon changes, probe writes, rest
camera writes once a second, speed formula lines, cached speeds cleared, faults).

Aim on and off lines appear only for a drawn gun-class weapon while the plugin owns the camera.
After every load, version 2 writes the equipped weapon, or "weapon none: nothing equipped (fists)".
Save 3 loads that way: equip a weapon before checking the aim camera. Each time the engine aims
without the aim camera, one line names the reason ("aim signal without the aim camera at frame N:
..."): fists, melee or thrown, built-in scope, weapon not drawn, camera not owned, aim layer off.

`NVCombat_frames.csv` with `bLog = 1`: one row per camera frame, written at the start of the next
frame. Both files are replaced at every game start; copy what is evidence to
`reference/fnv/probe/`. Columns:

- Time: `frame`, `t` (seconds since load), `dt_raw` (real time since the last camera frame), `dt`
  (the time the camera used: capped at 0.1, zero when the game's frame time is zero), `dt_game`
  (the engine's seconds passed).
- State: `third`, `b64b`, `want_third`, `scope`, `controls`, `vats`, `dialog`, `vanity`, `pip`,
  `sit_call`, `sit_proc`, `knocked`, `life`, `owned`, `not_owned` (bits: 1 first person, 2 view
  switch, 4 VATS, 8 dialogue, 0x10 vanity, 0x20 seated, 0x40 scope flag, 0x80 Pip-Boy, 0x100 not
  alive, 0x200 knocked down).
- Aim: `proc_ok`, `aim_flag` (process +0x228), `sight_node` (player +0xE34 set), `weapon_out`,
  `want_weapon_out`, `drawn_call` (`Actor::IsWeaponDrawn`), `sig_flag`, `sig_node`, `sig_fov` (the
  three signal candidates), `aim_on`, `u`, `a`, `zoom`, `latch` (the engine's aim zoom is being
  discarded), `view_w` (first / third person FOV weight; from version 3 it follows `b_dd4` of the
  frame before over `chase` while `third` and `want_third` differ).
- Weapon: `wpn_ref`, `wpn_formtype`, `wpn_type`, `wpn_flags1`, `wpn_flags2`, `wpn_sight_fov`,
  `wpn_class` (0 none, 1 pistol, 2 rifle).
- FOV: `have_fov`, `fov_engine` (what the engine passed in `UpdateCamera`), `fov_out` (what was
  passed on), `fov_scene_end` (the scene camera's FOV at the end of the frame), `fov_p670`,
  `fov_p674`, `fov_base` (`fDefaultWorldFOV`), `fov_sites_world` (bit mask of the other
  SetCameraFOV calls that reached the world scene graph in the frame; bit numbers are in the load
  log), `fov_sites_diff` (those that passed another value than `fov_engine`), `fov_sites_replaced`
  (those that got our value), `fov_diff_value`.
- Camera: `have_cam`, `cam_x/y/z` (the node after the engine's last write), `r0` to `r8` (the
  node's rotation, row-major), `b_dd4` and `b_head` (how far the engine's camera is behind the eye
  point along the view axis, for the two eye sources), `advance`, `out_x/y/z` (the node after the
  plugin).
- Positions: `pos_x/y/z`, `heading`, `d58_*`, `dd4_*`, `de0_*` (the three player camera fields),
  `head_*` (player position plus the first-person eye offset).
- Engine values: `chase`, `gs_pos_x`, `gs_pos_z`, `gs_wheel_min`, `gs_wheel_max`,
  `gs_force_default`, `gs_chase_max`; `probe_write`, `rest_writes` (values written in the frame).
- Movement, from version 5. The counts are taken by the hooks between the camera frame before and
  this one, so they belong to the update that led to this row's position. `mv_calls` and `mv_in`,
  `mv_out` are always filled; the rest only with `bLogMove = 1`.
  - The player's movement word: `mv_calls` (calls of `PlayerMover::SetMovementFlags`), `mv_in`
    (the last word it got; it keeps its value in a frame without a call), `mv_out` (what was passed
    on; with `[Weight]` on it keeps the last direction during a stop), `mv_held` (the word the mover
    holds at the camera frame). Bits: 1
    forward, 2 backward, 4 left, 8 right, 0x10 and 0x20 turn, 0x100 walking, 0x200 running, 0x400
    sneaking, 0x800 swimming, 0x1000 jump.
  - Speeds: `mv_w` (the speed wanted for the word, the aim factor included), `mv_v` and `mv_state`
    (the plugin's current speed and state with `[Weight]` on; with it off `mv_v` equals `mv_w` and
    the state is 0. States: 1 standing, 2 at the wanted speed, 3 rising, 4 falling while moving, 5
    the stop, 6 in the air, 7 not managed for another reason), `mv_base` (the player's run speed as
    the formula gave it, before the perks), `spd_walk`, `spd_run` (the
    engine's cached speeds), `spd_bits` (1 walk valid, 2 run valid), `calc_walk`, `calc_run` (calls
    of the two formula sites for the player).
  - Animation: `anim_mult` (the pace, `AnimData` +0x10C of the third-person body),
    `anim_mult_1st`, `pick_calls` (calls of `PickAnimations` for the player), `pick_sites` (which
    of the twelve call sites, as bits in the order of `kPickSites`; 0x200 is the control
    function's), `spd_reads` (speed reads inside `PickAnimations` for the player), `spd_read` (the
    last value the engine got there: the plugin's speed while step M2 manages the player).
  - View: `orbit_yaw`, `orbit_pitch` (the globals the engine adds to the camera's angles),
    `view_yaw`, `view_pitch` (the look heading and pitch `UpdateCamera` stored), `body_yaw` (the
    player's heading until step M3), `seat_rot` (player +0x6E4).
  - Controller: `cc_vx/y/z` (the character controller's velocity, Havok units), `cc_state` (0 on
    the ground, 1 jumping, 2 in the air; -1 not read).
  - `off_player`, `off_npc`, `off_other`: hook calls that ran on another thread than the camera's,
    for the player, for the followed person and for any other actor. The log names each kind once.
  - The followed person: `npc_ref`, `npc_word`, `npc_pick`, `npc_pick_sites`, `npc_reads`,
    `npc_spd_read`, `npc_anim_mult`, `npc_spd_walk`, `npc_spd_run`, `npc_x/y/z`.
- Later columns are listed with their version below: probe T (version 7), Agility and the swap
  (version 8), the large body (version 9).

## Driving notes from the first run (2026-11-23)

- `tools/fnv_drive.py con` takes commands with quotes. From PowerShell the inner quotes are lost;
  run it from Git Bash, or the save name arrives as separate words.
- When the tool ends, the game can lose focus and open the pause menu. No camera frames run in the
  pause menu, so the INI is not read there. Start the next call with Esc only after a screenshot
  shows the menu.
- The console's closing key is lost in the loading screen (known). After `load`, close the console
  before anything else.

Added 2026-11-23 (third heavy session):

- R: a tap (`key 0x52`) draws a holstered weapon and reloads a drawn one; holster is a held key
  (`hold 0x52 1200`). The engine ignores the hold while aim is held.
- `player.setpos x <value>` works from the console, one axis per command (`x`, `y`, `z`). A wall to
  test against: `x -67984.6`, `y 4860`, `z 8395` puts the character beside a metal wall east of the
  Goodsprings store, wall on its right when it faces north.
- A talk without the user: `prid 00104C80` (EasyPeteRef), `moveto player`, `setrestrained 1`; walk a
  few steps, turn around, press E (`key 0x45`); leave with the number key 9 (`key 0x39`, Stewie's
  `bNumberedDialogHotkeys`). `setrestrained 0` afterwards. Wheel, Enter and arrow keys do nothing in
  the dialogue menu through the driver.
- Enhanced Camera's body shows only from about 70 degrees down in first person; look down 80 or more
  when checking it. 1000 mouse counts are 84.03 degrees of pitch in first person (checked against `r7`).
- In menus `click x y` does not move the game's cursor; relative motion does (`rel`, about 1.24 px per
  count in the Pip-Boy), then `mdown x y left` / `mup left` click where the game's cursor is. In the
  Pip-Boy the Left and Right arrows change the sub-tabs; the main tabs were not reached this way yet.
- The pause menu after a call can swallow the next call's keys without any error; take a screenshot
  first and start with Esc when it shows the menu (`ec.py pipnav --esc`).
Added 2026-11-23 (light session, "Step 4"; scripts in `reference/fnv/probe/ecmeet/scripts/`):

- Knockdown: `player.pushactoraway player 5` knocks the player down; `player.damageav fatigue 300` does not
  (restore with `player.restoreav fatigue 300`).
- Death: `player.kill`; the game then loads the last save by itself (Save 3, a first-person save).
- Seats in the Prospector Saloon: `cellrefs.py 00106185` lists the furniture refs of the cell. `player.moveto
  00107D4D` seats the character in a booth at once, without the sit-down animation. For the animation, face the
  bench until "E) Sit Booth" shows and press E. Console `activate player` on the selected booth does nothing, and
  `00107D4D.activate player` is a script error in xNVSE's parser.
- `fnv_drive.py con` pastes with Ctrl+V. If the console is not open at that moment, Ctrl toggles sneak and V opens
  VATS. After `load`, check that a "state reset (game loaded)" line was added to `NVCombat.log` before going on;
  once the load paste was lost this way.
- In first person the engine starts its vanity camera after about 90 s without input.
- The frame log grows to more than 100 MB in a long run. `reference/fnv/probe/heavy3/scripts/h3.py`
  reads its last rows by seeking (`tail`), lists the rows where chosen columns change (`changes`),
  and sets keys in the MO2 INI (`set_ini`).
Added 2026-11-24 (light session, "Step 4b"; scripts in `reference/fnv/probe/viewkey3/scripts/`):

- Start Steam before MO2 (`steam.exe -silent`). Without it MO2 stops at a "Launch Steam" dialog and the
  game does not start.
- The Pip-Boy opens and closes with a tap of Tab (`key 0x09`).
- `con "qqq"` can end with "target window is not in the foreground" on Enter: the game quit at the first
  Enter (the exit line is in `NVCombat.log`), so the error is harmless.
- `vk.py moves <first>` lists every view switch with `b_dd4`, `view_w` and `fov_out` per frame (`--brief`
  for three lines each, `--file=` for a kept log); `vk.py pip <first>` gives the Pip-Boy rows of step 4b.
- To see a FOV step in a clip, compare consecutive frames with `measure_clip.py pair ... --region
  0,0,1600,430`: a step with the camera still shows as a scale with the centre at 800,450 and rotation 0.
Added 2026-11-24 (light session, "Pip-Boy clock fault"; script in `reference/fnv/probe/clock/scripts/`):

- With NVCombat off there is no "state reset" line; check a load by counting `NVSE DLL DoLoadGameHook` lines in
  `nvse.log` (one per load).
- `ck.py open <tag>` reads the Pip-Boy 2500 date strip: in first person at level it sits at 330,262 to 580,316
  of the 1600x900 client (checked with the set alone; `ecbody/pipnav-1-stats.png` has it at the same place).
Added 2026-11-25 (heavy session, plugin version 5):

- The main menu without the user: the console does not open there, but the game's cursor follows relative
  motion. From its start at the centre, `raw "rel 140 -26" "sleep 80"` three times and `"rel 136 -25"` put it on
  Continue (the save's name and picture show beside it; Continue is Save 4 while that is the newest save), then
  `raw "mdown 1500 336 left" "sleep 120" "mup left"` loads it. Check with `shot` before the click.
- The game opens its pause menu when it loses focus, and the user typing in another window is enough. Keys
  sent then do nothing in the game. Start a call after an idle time with `shot`; if the menu shows, send
  `raw "key 0x1B" "sleep 1500"` and the take in the same command line.
- `fnv_drive.py move <take> <config> --rec 0` plays a take without recording a clip.
- Jump is Space (`key 0x20`). A held view key (`key 0x46 down` ... `up`) is the vanity camera.
- A changed `[Move]` value reaches other people only when the engine calculates their speeds again; a load
  does it. Set the INI before the game starts when people's speeds are measured.

## Version 7 (2026-11-25): `fDecelAim` and probe T

- `[Weight] fDecelAim` (1400 units/s2): the rate toward a lower speed while the aim flag is set with a weapon
  out. `fDecel` (473) is used for every other fall while moving (sprint back to run).
- `[Debug] iProbeTurn`, `fProbeTurnDeg`, `fProbeTurnRate`: probe T of `docs/movement-design.md`, "M3". The
  modes are listed in `NVCombat.ini`. Frame log columns: `pt_mode`, `pt_offset` (radians the heading was
  turned in modes 4 and 5), `pt_back` (times the orbit yaw or the seated rotation was not what the plugin
  had written). Leave it at 0 for play. Driver: `python tools/probe_turn.py t1|t2|t3`.
- The heading is written through the engine's own setter (actor virtual +0x2C4). After a load, in first
  person and when the mode changes the plugin puts body and view together again.
- `python tools/nvc_ini.py set Section.key=value ...` changes the INI the game reads (the copy in the MO2 mod
  folder) while the game runs; `show [Section]` prints it.
- The version 6 and 7 DLLs are kept as `build/prev/NVCombat.v6.dll` and `NVCombat.v7.dll`.

## Version 8 (2026-11-26): `[Agility]`, the shoulder swap, the FOV 90 values

Built for port step S3b of `docs/wildcard-port.md`. With `[Agility]` off and no swap, it does what version 7
does. Not run in the game yet: S3b is its first run.

- `[Agility] bEnable`, `fRunPerPoint` (0.025), `fWalkPerPoint` (0), `fAccelPerPoint` (0.06): the rule of
  `docs/movement-design.md`, "Agility". The two formula hooks multiply their result by 1 + (Agility - 5) x the
  share, for every person `[Move]` applies to; the player's `fAccel`, `fAccelSprintLow`, `fAccelSprintHigh` and
  `fDecel` are multiplied by 1 + (Agility - 5) x `fAccelPerPoint` (kept between 0.5 and 2) and `fStopTime` is
  divided by it. The speeds need `[Move]`, the start and stop need `[Weight]`.
- Agility is read with the game's own function 0x66EF50 on the formula's owner, actor value 10. That function
  cuts the value to 1 to 10 itself (read from the game's image); the plugin cuts it again. At load the plugin
  checks how the function starts and writes "Agility read: the function at 0x0066EF50 starts as expected"; if
  it does not, the layer stays off and the log says so.
- When the player's Agility changes (a chem, clothes, the console), the log has "player's Agility a -> b at
  frame n" and the player's cached speeds are cleared in the next camera frame. Other people get the new
  value when the engine calculates their speeds again.
- With `bLogMove`, the "run speed, player" and "walk speed, player" lines carry "; Agility n, x factor =
  speed" while the layer acts. Without the layer the lines are version 7's.
- `[Camera] iSwapKey` (built-in 45, X; 0 = no key; the INI template and the copy hold 0 since 2026-11-27,
  when the swap was switched off), `fSwapTime` (0.25 s): the shoulder swap of `docs/camera-design.md`. The key is a DirectInput scan code. It is read once per camera frame with
  `GetAsyncKeyState`; a press counts when the plugin owns the camera, the game's time runs, the console byte
  is 0 and the game's window is in front. The first frame after a break of more than 0.1 s only takes the
  key's state. The log has "shoulder swap at frame n (key): to the left shoulder". The shoulder is kept
  through loads; a game start begins on the right one.
- `[Debug] iProbeSwap`: a change to another number than 0 while the game runs swaps once, as the key does
  (`python tools/nvc_ini.py --mo2 <instance dir> set Debug.iProbeSwap=1`). The stub test swaps this way, and it tells a key
  that is not read apart from a swap that does not work.
- New frame log columns, the last five of a row: `mv_agi` (the player's Agility as the control frame read it;
  0 while the layer does nothing), `mv_agi_acc` (the factor on the start and stop; 1 without one),
  `cam_side` (the side written into `fOverShoulderPosX`: `fRestSide` on the right shoulder, minus that on the
  left), `swap_key` (the swap key is held), `console` (the engine's console byte, 0x11DEA2E).
- Built-in values (they apply when a key is missing from the INI): the FOV 90 camera (90, 38, -15, 179; aim
  distance 45, zoom 2.135 and 2.716) and the weights judged in port step S3 (946, 484, 200, 0.225 s). The
  design ranges the log reports against are the FOV 90 camera's. The stub test still plays the FOV 65 camera
  and the first weights; it names them in every INI it writes.
- The DLL now links `user32.lib` for the key and the window.
- Install into an MO2 instance: `python plugin/install_mo2.py --mo2 <instance dir> --profile <profile>`
  (its own help text has the FNV Wild Card example). It keeps the INI of the MO2 mod; the new keys are added
  by hand or with `tools/nvc_ini.py`.
- The version 8 DLL is also kept as `build/prev/NVCombat.v8.dll` (SHA-256 starts C5EE1B9A82F9E2ED).

## Version 9 (2026-11-27): `[PowerArmor]`, the aim camera of a large body

Built for step P1 of `docs/feature-plan.md`; the rule is in `docs/camera-design.md`, "Power armor". With
`[PowerArmor] bEnable = 0`, or a player whose scale is under `fMinScale`, it does what version 8 does. Not
run in the game yet: the light-lane take with `tools/wc_pa_aim.py` is its first run.

- `[PowerArmor] bEnable` (1), `fMinScale` (1.05), `fAimSide` (70), `fAimDistance` (110). While the player's
  scale is at or above `fMinScale`, the side written into `fOverShoulderPosX` is `fRestSide + a x (fAimSide -
  fRestSide)` with the aim weight `a` of the frame, times the swap's sign, and the forward move stops
  `fAimDistance` behind the eye in place of `[Aim] fDistance`. The rest camera, the height, both FOVs and the
  times are not changed. It acts only with `[Camera]` and `[Aim]` on.
- The four values are built in. An INI without the section (the FNV Wild Card copy's, until the keys are
  added) gets them, so the DLL alone switches the rule on. To switch it off: `python tools/nvc_ini.py --mo2
  <instance dir> set PowerArmor.bEnable=0`.
- The scale is the number the console's `GetScale` prints: the reference's own scale (player +0x3C) times the
  height of its NPC record (record +0x1F4), read in every camera frame. No game function is called and no
  hook is added. Titans of The New West sets the first one to 1.10, 1.12 or 1.14 in power armor.
- In a state the plugin does not own (seated, the Pip-Boy, a view switch) the side is `fRestSide` at once, as
  the forward move is off at once.
- A change of the scale while the aim is held (an armor put on by a hotkey) shows as a step of the side and
  the distance in one frame. There is no glide for it.
- Log: "power armor camera on at frame n: scale 1.100 (reference 1.100 x record height 1.000) is at or above
  fMinScale 1.050; aim side 70.00, aim distance 110.00", and "power armor camera off at frame n: scale ...",
  one line per change and one after every load. The settings line: "settings: power armor 1 (from scale
  1.050: aim side 70.00, aim distance 110.00)".
- Design ranges the log reports against: `fAimSide` 38 to 90, `fAimDistance` 45 to 130.
- New frame log columns, the last four of a row: `pa_scale` (the scale read), `pa_on` (the rule acts in this
  frame), `aim_dist` (the aim distance of the frame: `[PowerArmor] fAimDistance` or `[Aim] fDistance`),
  `side_seen` (how far the engine's camera is to the right of the eye point, before the forward move).
  `cam_side` now holds the side of the frame, which is beyond `fRestSide` while a large body aims. The
  version 8 columns keep their places.
- What `side_seen` reads in the game, worked out from version 8's frame log of 2026-11-27
  (`reference/wildcard/p1/side_seen.py` and `side_seen_s6_take.txt`): 0.9963 times `cam_side` in the same row
  (0.9962 to 0.9969 over 35,955 rows, sides 38 to 85, both outfits), and the new value in the very row in
  which the side changed. In the stub test the two are equal, up to the float step of a position near 70,000
  units (0.008). A wall on the camera's side makes `side_seen` smaller.
- Read from the game's image for this version (`tools/fnv_mem.py`, game closed): `GetScale` is 0x567400 (the
  reference's +0x3C, times the NPC record's +0x1F4 for base type 0x2A, the creature record's +0x13C for 0x2B);
  the only two code reads of `fOverShoulderPosX` are at 0x94B610 and 0x94B660, inside `UpdateCamera` and after
  the world FOV call the plugin's camera frame starts at, so a side written there is used in the same frame
  (the frame log named above shows the same).
- The stub test plays it: scale 1.04 and 1.10, the first frame of an aim, a wall, a seated frame, the left
  shoulder, the record's height, other INI values with the rifle, the INI switch.
- The version 9 DLL is also kept as `build/prev/NVCombat.v9.dll` (243,712 bytes, SHA-256 starts
  669F9A7AF73B505E).

## Version 10 (2026-11-27): `[Camera] fShotMaxDegrees`, the limit of the turn toward the crosshair

Built for step P1 of `docs/feature-plan.md` after version 9's take; what the engine does with a shot, the
numbers of the take and the decision are in `docs/camera-design.md`, "Where a shot goes". With
`fShotMaxDegrees = 10` it does what version 9 does. Run in the game 2026-11-27 (light lane; `MODLOG.md`,
"version 10's take"): the log lines as described below, the engine's value 10 before the first write, every
shot within 0.20 degrees of the crosshair with 60, and "80249 camera frames, 0 faults". The copy holds version
10 with `fShotMaxDegrees = 60` and `[PowerArmor] bEnable = 1`.

- The engine starts the player's shot at the weapon and turns it toward the point under the crosshair, in
  third person by at most `fAutoAimMaxDegrees3rdPerson` degrees on each axis (10). In version 9's take the
  power armor camera, 70 to the side, needed 21 to 26 degrees for a wall 2.3 m away, and the hole lay 4 to 7
  degrees left of the crosshair.
- `[Camera] fShotMaxDegrees` (60; design range 10 to 90; the code accepts 0 to 180). While `[Camera] bEnable`
  is 1 the plugin writes it into `fAutoAimMaxDegrees3rdPerson` (0x11CE780) in every camera frame, beside the
  rest camera's settings; a value found changed is written again. With `[Camera]` off the setting is left
  alone. `[Debug] iProbeWrite = 9` puts the first value back with the others.
- The value is built in. An INI without the key (the FNV Wild Card copy's, until the key is added) gets 60. To
  go back to the engine's behaviour: `python tools/nvc_ini.py --mo2 <instance dir> set Camera.fShotMaxDegrees=10`.
- Log: "engine values before any write" ends with `fAutoAimMaxDegrees3rdPerson` as found (10 unless another
  mod set it); the settings line "settings: shot limit 60.00 degrees (fAutoAimMaxDegrees3rdPerson)", with "; not
  written while [Camera] is off" when that is so; a value outside 10 to 90 gets the usual design-range note.
- New frame log columns, the last four of a row: `gs_shot_max` (the setting as found at the start of the
  frame, so the plugin's value shows from the frame after a write) and `d30_x`, `d30_y`, `d30_z` (player+0xD30,
  the point the engine turns a shot toward: where the ray from the camera along the view axis ended). The
  distance from `out_x`, `out_y`, `out_z` to that point is how far the thing under the crosshair is from the
  camera. The columns of versions 8 and 9 keep their places. `tools/wc_pa_aim.py` copies the new columns, the
  camera's place and the view direction into `rows.csv`.
- No new hook and no call into the game: one more setting write and one more read of three floats.
- Read from the game's image for this version (`tools/fnv_mem.py`, game closed): the ray and its end point
  (0x964260, stored at 0x964A92), the turn and its limit (0x965620, called at 0x9BD9E2; the setting is named
  at 0x966576 only). `docs/camera-design.md`, "Engine facts used", has the rows.
- Tests: the host test has the built-in value, the key, the design range, the hard limit and the table of
  "Where a shot goes"; the stub test has the engine's 10 kept while `[Camera]` is off, 60 written with the rest
  camera, another value from the INI, a value changed from elsewhere written again, probe write 9, the log
  lines and the four columns. 594 checks, 0 failures.
- The version 10 DLL is also kept as `build/prev/NVCombat.v10.dll` (244,224 bytes, SHA-256 starts
  43FAE14110A645CC).

## Version 11 (2026-11-28): `[Turn]`, step M3, the turn toward the direction of travel

Built for step P2 of `docs/feature-plan.md`. The rule, the probe that carries it and what was decided when it
was built are in `docs/movement-design.md`, "M3". With `[Turn]` missing or off it does what version 10 does.
Its first run in the game (2026-11-28, night) showed that a mouse turn spins the view; version 12 repairs that.

- What it does: in third person the body turns toward the keys (W 0, D 90, S 180, A -90 degrees from the view,
  two keys between) and runs forward, and the view stays where the mouse put it. The mover hook turns the
  player's real heading, through the engine's own setter (actor +0x2C4), and passes "forward" as the only
  direction, so the engine plays the forward clip of whatever is in the hands and the travel follows the body.
  It writes view minus body into the seated rotation (player +0x6E4), which the engine adds to the heading
  where the camera reads it.
- With no key the body keeps its yaw and the view turns around the standing character. The engine's
  turn-on-the-spot bits are cleared from the word while the rule runs.
- A wanted direction more than `fPivotAngle` from the body at more than a quarter of the run speed is a reverse:
  no direction is passed, so `[Weight]`'s stop runs with the body's yaw kept; under a quarter of the run speed the
  body turns at the standing rate; under 45 degrees the plain rule goes on. In the air and with `[Weight]` off
  there is no brake.
- On aim, on an attack and for `fAttackHold` after it, while swimming and with the movement controls off, the
  body comes to the view within `fAimTurnTime`; until it is there the engine gets the direction nearest to the
  keys' as seen from the body. After that nothing is written and the engine's word passes, as in version 10. In
  first person, during the view switch, seated, knocked down, dead, in VATS, in dialogue and with the Pip-Boy up
  the body is the view at once. (Since version 13 also on an attack.)
- An attack is read from the process's animation action (+0x2EC, a signed 16-bit value; 2 to 7 count). The field
  was read in the game's image for this version; its values are JIP's names and were not seen in the game.
- `[Turn]`: `bEnable` (0), `fTurnTauRun` (0.29 s), `fTurnTauStand` (0.14 s), `fAimTurnTime` (0.1 s), `fPivotAngle`
  (135), `fAttackHold` (1.0 s), `iStates` (1: every third-person state; 0: only with a weapon out and not
  sneaking). It does nothing while `[Debug] iProbeTurn` is set. Switch it with `python tools/nvc_ini.py --mo2
  <instance dir> set Turn.bEnable=1`; the tool adds the section to an INI that has none.
- In the FNV Wild Card copy 360 Movement and Diagonal movement must be off with it: their scripts turn skeleton
  nodes from the same keys (`docs/feature-plan.md`, "P2").
- The camera frame's part: after a load a seated rotation that is not zero while the player is not seated is set
  to zero (a save made with the body turned), with `[Turn]` on or off, and the line "turn: after the load the
  seated rotation is ..." is written. (Version 15 keeps the saved view there: "Version 15".) When two camera
  frames in a row come without a control frame, or one comes
  in a state in which the body is the view, body and view are put together there.
- Switched off while the body is turned, the body comes to the view in the next control frame. After five
  faults the seated rotation is set to zero with the rest of the plugin's work.
- Log: the settings line "settings: turn 1 (every third-person state; tau at run speed 0.290 s, ...)". With
  `bLogMove`, one line per change of the mode: "turn: the rule at frame ...", "closing to the view", "with the
  view", "reverse, the brake", "reverse, the turn", "off". "turn: at frame N the seated rotation held ..., the
  plugin had written ..." means the engine or another plugin wrote the field (20 lines at most per load).
- New frame log columns, the last five of a row: `turn_mode` (0 off, 1 with the view, 2 the rule, 3 closing to
  the view, 4 the reverse's brake, 5 the reverse's turn), `turn_want` (the wanted direction in radians, -1
  without one), `turn_hold` (seconds left of the attack hold), `turn_act` (the animation action, read in every
  row, also with `[Turn]` off; -1 is none), `turn_back` (writes of the seated rotation by others). The columns of
  versions 8 to 10 keep their places. With `bLogMove`, `heading` and `body_yaw` are the body, `view_yaw` the view,
  `seat_rot` the difference, `mv_in` the keys' word and `mv_out` what the engine got.
- No new hook. Calls into the game: the heading's setter (probe T used it), and with `[Weight]` off the two
  cached speed reads `[Weight]` makes otherwise.
- Tests: the host test has the keys' angle, the eight directions, the time constant by speed, the turn's
  numbers at 30, 60 and 120 frames a second (44.8, 70.9 and 86.0 degrees of 90 after 0.2, 0.45 and 0.9 s), the
  word, the closing, the attack hold, the reverse with step M2 (first weights: the speed along the old direction
  passes zero after 0.53 s and is 90 % the other way after 0.85 s; the weights of 2026-11-26: 0.32 and 0.57 s)
  and the settings. The stub test has the rule, a mouse turn, aim, an attack with its hold, first person, a
  seat, camera frames without control frames, `iStates` 0, the layer switched off, a load and the reverse. 704
  checks, 0 failures. The stub test now takes about 80 seconds.
- The version 11 DLL is also kept as `build/prev/NVCombat.v11.dll` (256,000 bytes, SHA-256 starts 744321C1F914C879).

## Version 12 (2026-11-28): the mouse turn with the body turned

Version 11's first run in the game (`MODLOG.md`, 2026-11-28, night): with `[Turn]` on, every frame with mouse
input in third person doubled the seated rotation, and the camera spun. Version 12 repairs that and changes
nothing else. With `[Turn]` missing or off it does what version 10 does. Its run in the game (2026-11-28,
night) showed the mouse turn repaired and a view that jumps to the body at a shot; version 13 repairs that and
replaces the rule below.

- The cause, read in the game's image (`docs/movement-design.md`, "M3", "The mouse turn"): the engine's look
  code turns a player who is not seated by calling 0x931D30, which writes "look heading + turn" as the heading,
  and the look heading is the heading plus the seated rotation. With the body turned by s, a mouse turn of d
  leaves the heading at body + s + d. That is the new view. Version 11 took the view as the heading plus the
  seated rotation and so counted s twice: new s = 2 x old s + d, which is what the frame log of the first run
  shows.
- The repair: the plugin keeps the heading as its last write left it. A control frame that finds another
  heading takes that heading as the view. A control frame that finds the heading unchanged takes the heading
  plus the seated rotation, as before (`move_math.h`, `ViewYaw`; "another" means further than 0.0001 rad). The
  two other places that read the view use the same rule: `[Turn]` switched off with the body turned, and the
  camera frame's part.
- A heading written by a script or by a door while the body is turned is now the view as well. Version 11
  would have added the seated rotation to it.
- Known limit: a mouse turn that leaves the heading within 0.0001 rad of the body's yaw is not seen, and that
  frame's mouse turn is lost. It happens only when one frame's mouse turn carries the view onto the body's yaw
  to within that limit.
- New frame log column, the last of a row: `turn_look`, 1 when the control frame took the heading as the view
  (a mouse turn with the body turned, or a heading written from outside), else 0. In a take without mouse input
  it has to be 0 in every row; a 1 there means something else writes the player's heading, and the view jumps to
  the body in that frame. The columns of versions 8 to 11 keep their places.
- No new hook, no new call into the game, no new setting.
- Tests: for a mouse turn the stub's fake engine now runs the yaw part of the look code as read
  (`test/engine_model.h`, `LookYaw`). Version 11's stub test added the turn to the heading, which is why it
  passed. Run against version 11's code before the repair, the changed stub test failed in 19 checks. New in the
  stub test: 120 mouse frames with the body 90 degrees from the view, standing and running (the view moves by
  their sum and in no frame by more than the mouse), a heading set from outside, a mouse turn while seated (sit
  state 4: the seated rotation takes it and the plugin writes nothing), and the count of `turn_look`. New in the
  host test: the view rule, the same mouse frames against the model, three mouse frames while the body closes
  to the view, and version 11's rule beside it (its first mouse frame moves the view by 90 degrees). 729 checks
  (314 host, 415 stub), 0 failures.
- The DLL: 257,024 bytes, SHA-256 starts 5330960AB4153F05. Version 11 stays as `build/prev/NVCombat.v11.dll`.

## Version 13 (2026-11-28): the shot with the body turned

Version 12's run in the game (`MODLOG.md`, 2026-11-28, night): the mouse turn works, but the first shot from the
hip with the body 180 degrees from the view made the view jump 119 degrees to the body. Version 13 repairs
that. With `[Turn]` missing or off it does what version 10 does. Run in the game on 2026-11-28 (afternoon):
the shot is repaired; a talk started with the body turned ended with the view turned away (version 14).

- The cause (`docs/movement-design.md`, "M3", "The shot"): B42 Recoil, a mod of FNV Wild Card, turns the player
  in each frame of a recoil. Its script reads the player's angles (`GetAngleEx`) and writes them back with its
  angle added (`SetAngleEx`). With `[Turn]` on the heading it reads is the body's yaw, so it writes "body +
  angle". Version 12 took a heading it had not left as the view. The engine did not clear the seated rotation:
  the value near zero in the frame log is the plugin's own write after that.
- Repair 1, the view rule: the view is the heading plus the seated rotation, whoever turned the heading
  (`move_math.h`, `ViewYaw`). For that the engine's own turn must turn the heading by its angle too. It is the
  function 0x931D30, which the look code calls for the mouse and the stick: it reads the look heading (the
  heading plus the seated rotation), adds the angle and writes the sum as the heading. The plugin now stands
  where that function calls the look heading (`main.cpp`, `TurnByLookHook`) and, for the player while the
  seated rotation holds the plugin's value, makes the call with the seated rotation at zero. Every other call
  passes through as it was: other actors, the player with `[Turn]` off, a seated player.
- The patch: eight bytes at 0x931D43 (`8B 82 BC 02 00 00 FF D0`, the virtual call) become a call of the
  plugin's function and three no-ops. It is the first patch here that is not a call site, so it is written only
  when those eight bytes and the function's first byte are the ones read from the game. The log says "site
  0x00931D43 (the look heading in the turn by an angle): as read from the game; patched", and after all plugins
  have loaded "... still points at NVCombat". When either check fails, the log has "NOT patched, [Turn] stays
  off" or "[Turn] stays off", and the layer does nothing.
- Repair 2: an attack brings the body to the view in its first control frame, not within `fAimTurnTime`. B42
  Recoil notes the heading when a shot leaves and measures its return against it; a body still turning then
  would make it turn the view by tens of degrees after a burst. The aim keeps `fAimTurnTime`; an attack during
  an aim's closing ends the closing.
- Repair 3: a heading found changed while the player is more than 256 units from the place of the plugin's
  last write came with a new place (a door, a script's `MoveTo`). It is the body's yaw and the view; the log
  line is "turn: placed at frame ...". A change of place with the heading left alone changes nothing. Version
  12 took such a heading as the view and kept the body's old yaw.
- The known limit of version 12 (a mouse turn that lands within 0.0001 rad of the body's yaw is lost) is gone:
  the limit now only decides whether a turn by others is counted and whether a new place came with a heading.
- Frame log: `turn_look` is now the number of the engine's turns in the frame that read the heading alone (1 in
  a mouse frame while the plugin holds the view; 0 while the body is the view's). New last column `turn_moved`:
  radians by which others turned the heading since the plugin's last write, the engine's turn included. A row
  with `turn_moved` not zero and `turn_look` 0 is a script's turn. The columns of versions 8 to 12 keep their
  places.
- One new patch, no new call into the game (the look heading is the call the game made there), no new setting.
- Tests. The stub's fake engine holds the 62 bytes of 0x931D30 as read from the game, and a mouse turn runs
  them with the plugin's patch inside, so the patch's bytes and its calling convention are run, not modelled.
  New in the stub test: the function before and after the patch (the rest of it unchanged, the game's result
  with `[Turn]` off, another actor), a script's turn with the body turned (single, a recoil of 15 frames and
  its return, together with the mouse), a move without a heading, two doors, the attack in one frame, the shot
  of version 12's run (S held, the attack, ten frames of a script's recoil), and the counts of `turn_look` and
  `turn_moved`. New in the host test: the view rule and the place rule, the same inputs against version 12's
  rule (a script's turn of 0.003 rad moves its view by 90 degrees) and version 11's, and the shot. Run against
  the version 12 DLL the new stub test fails in 34 checks. 775 checks (337 host, 438 stub), 0 failures.
- The DLL: 259,072 bytes, SHA-256 starts 0EA64B6700012F38. Version 12 stays as `build/prev/NVCombat.v12.dll`
  (257,024 bytes, SHA-256 starts 5330960AB4153F05).

## Version 14 (2026-11-28): the talk with the body turned

Version 13's run in the game (`MODLOG.md`, 2026-11-28, afternoon): the shot is repaired, but a talk started with
the body 180 degrees from the view made the view jump 65.6 degrees at its start and left it 180 degrees away from
the speaker at its end. Version 14 repairs that. With `[Turn]` missing or off it does what version 10 does. Not
run in the game yet.

- The cause of the end (`docs/movement-design.md`, "M3", "The talk"): the engine keeps the player's seated
  rotation over a talk. The dialogue menu calls the player's function 0x961D90 with 1 when a talk starts and with
  0 when it ends; it copies the seated rotation into a global (0x11E0D60) and back. With `[Turn]` on that field is
  the plugin's angle from the body to the view, and the angle of before the talk came back onto the heading the
  talk had turned to the speaker.
- The cause of the start: Stewie's Tweaks, `bTurnFurtherWhileSeated` (on in FNV Wild Card), cuts the seated
  rotation to 2 rad on either side at every switch to first person. -3.14152 became -2.00000, and the view moved
  by the difference.
- Repair 1: a call-site patch at 0x961DCF, where 0x961D90 calls the actor's part of a talk (0x933890) after its
  copy (`main.cpp`, `TalkHook`). At a talk's start, while the seated rotation holds the plugin's value, body and
  view are put together there, before the engine switches to first person, and the global takes the seated
  rotation as it then is (zero for a standing player). At a talk's end, a value the plugin holds is put back
  over the engine's. Every other call passes on unchanged: a seated player's talk, a talk started with body and
  view together, `[Turn]` off.
- The patch is made like the camera's and the formula's (a call that keeps and calls the previous target). The
  log says "site 0x00961DCF (the actor's part of a talk in the player's): owned by the game (0x00933890);
  patched", and after all plugins have loaded "... the player's talk call still points at NVCombat". When the
  site is not a call, calls another game function, or 0x961D90 does not start as read from the game, the log has
  "NOT patched" and "the player's talk call is not patched; [Turn] stays off", and the layer does nothing.
- Repair 2: a seated rotation the plugin wrote and finds cut to exactly 2 rad on the same side, with the player
  not seated, is put back before it is read (`move_math.h`, `SeatCut`; `main.cpp`, `TurnUncut`): in the control
  frame, in the camera frame and at a talk's start. It covers a switch to first person that no control frame saw
  coming. The view key and the Pip-Boy never needed it: there a control frame brings the body to the view one
  frame before the switch.
- New log lines (with `bLogMove = 1`, at most 20 of each between two loads): "turn: a talk starts at frame ...
  with the body turned (view ..., body ...): body and view put together; the seated rotation the engine keeps
  over the talk was ..., now ...", "turn: a talk ends at frame ... while the plugin holds the view: ...", and
  "turn: the seated rotation was cut to ... at frame ... (another plugin's limit for a seated player); the
  plugin's ... is put back". The frame log has no new column.
- One new patch (five bytes, a call's target), one new write into the game (the float at 0x11E0D60), no new
  setting. The call the hook makes is the one the game made there.
- Tests. The stub's fake engine holds the 74 bytes of 0x961D90 as read from the game, and a talk runs them with
  the plugin's patch inside. A stand-in does Stewie's cut as read from its DLL. New in the stub test: the function
  before and after the patch (the rest of it unchanged; with `[Turn]` off the value is kept and written back as
  the game does), the talk of version 13's run (the body 180 degrees away, the start, the switch to first person
  with the cut, 100 frames of the engine's turn to the speaker, the end, third person again), a talk's end while
  the plugin holds the view, the cut outside a talk with a control frame next and with none, and a seated
  player's talk. New in the host test: the cut rule. Run against the version 13 DLL the new stub test fails in 21
  checks, the talk's and the cut's among them. 802 checks (340 host, 462 stub), 0 failures.
- The DLL: 261,632 bytes, SHA-256 starts 0DBE3B36508D5EFE. Version 13 stays as `build/prev/NVCombat.v13.dll`
  (259,072 bytes, SHA-256 starts 0EA64B6700012F38).

## Version 15 (2026-11-28): the knockdown, the load and the seat with the body turned

Version 14's run and the user's play (`MODLOG.md`, 2026-11-28, evening and night) passed, with five findings
that are not in the stop rule's list: the view jumped to the body at a knockdown, started along the body after
two kinds of load, and looked along the body for one frame when a chair was used; and a log line was written
where it did not belong. Version 15 repairs them (`docs/movement-design.md`, "M3", "The knockdown, the load and
the seat"). With `[Turn]` missing or off it does what version 10 does, with one difference: a save made with the
body turned is loaded with the body turned to the saved view. Not run in the game yet.

- The knockdown. The engine's heading setter does nothing for a player who is knocked down or not alive. After
  its call the heading is read back (`main.cpp`, `TurnRelease`); when it is not the view, the view stays in the
  seated rotation and the body stays the plugin's (`TurnKeep`). Log: "turn: at frame ... the engine did not take
  the heading (a knocked down or dead player): the body stays at ... and the view at ..., held in the seated
  rotation (...)".
- The load. xNVSE's message that a load starts drops the turn's state, and nothing of the turn is read or written
  until the load's reset; the log has "a load starts at frame ...: the turn's state of the game before is
  dropped". After the reset a save's seated rotation is no longer cleared. With `[Turn]` on: "turn: after the
  load the seated rotation is ... and the player is not seated (the save was made with the body turned): the
  view ... and the body ... stay as saved", then at the first control frame "turn: at frame ... a turned view is
  found that the plugin did not write (...): body and view are taken as they are". With `[Turn]` off: "... with
  [Turn] off: the body is turned to the saved view and the seated rotation is 0".
- The seat. A call-site patch at 0x509849, where the furniture's activation clears the seated rotation of a
  standing player who takes a seat (0x5098C0; `main.cpp`, `SeatHook`): body and view are put together before the
  engine clears the field. Log at load: "site 0x00509849 (the seated rotation cleared when the player takes a
  seat): owned by the game (0x005098C0); patched", and after all plugins have loaded "... the seat's call still
  points at NVCombat". In the game: "turn: a seat is taken at frame ... with the body turned (view ..., body
  ...): body and view put together before the engine clears the seated rotation". `[Turn]` works without this
  patch: when the site is refused the log has "the seat's call is not patched; [Turn] works without it" and a
  note under the settings, and a seat taken with the body turned shows one frame of the view along the body, as
  in version 14.
- The engine's clearing found in a control frame (the seat's call not the plugin's, or a sit that ends or fails
  while the plugin holds the view): the plugin's value goes back and body and view are put together
  (`move_math.h`, `SeatCleared`). Log: "turn: at frame ... the seated rotation of the standing player was cleared
  (the plugin had written ...): the view stays and the body comes to it"; the frame log's `turn_back` counts it.
  Version 14's line "the seated rotation held ...; the view is taken as it is now" stays for every other value
  found there.
- After the seat's call and after such a clearing the body stays with the view for two seconds (`kSeatHold`; the
  frame log shows `turn_mode` 1 with `turn_hold` counting down).
- The line "turn: a talk starts ... with the body turned" is written only when body and view were apart.
- One new patch (five bytes, a call's target), no new write into the game beyond the fields the plugin already
  writes, no new setting, no new column in the frame log. A second xNVSE message is handled (the load's start).
- Tests. The stub's heading setter does nothing for a knocked down or dead player, as the game's. The stub holds
  the 22 bytes of 0x5098C0 as read from the game and the call at 0x509849, which the plugin patches. New in the
  stub test: the seat's site before and after the patch; the play's knockdown (the heading not taken, 30 frames
  on, the engine's turn of the lying body, camera frames without control frames, up again) and a dead player;
  the run's chair (the seat's call, the frame after, 40 frames with the seat's heading while the weapon is put
  away, seated, standing again); a talk started with body and view together; the engine's clearing found in a
  control frame and the two seconds after it; three loads (a save made with the body turned, from another cell,
  with camera frames and a control frame inside the load, `[Turn]` on and off; a save with body and view
  together). New in the host test: the clearing rule. Run against the version 14 DLL the new stub test fails in
  38 checks, the knockdown's, the seat's and the loads' among them. 842 checks (343 host, 499 stub), 0 failures.
- The DLL: 265,216 bytes, SHA-256 starts 98B6015575D6BA5D. Version 14 stays as `build/prev/NVCombat.v14.dll`
  (261,632 bytes, SHA-256 starts 0DBE3B36508D5EFE).
- `tools/wc_p2_switch.py` has a new action `on`: it puts the three plugins of 360 Movement and Diagonal movement
  back into `plugins.txt` by the order of `loadorder.txt`, without copying a backup over the lists. It is the way
  back once M3 is the copy's everyday setting and other steps have changed the lists (`docs/feature-plan.md`,
  P2).

## Version 16 (2026-11-29): `[Aim] fSneakWalkRaise`, the aim camera in the sneak walk

P3's take (`docs/feature-plan.md`, P3, "The take's result"): in third person with the aim held, the head is over
the picture's top edge while the player sneaks and walks. The list's sneak walk holds the upper body higher than
the still sneak, and the eye point, from which the engine places the camera, stays at the sneak height. Version
16 raises the camera in that state (`docs/camera-design.md`, "Sneak walk at aim"). With `fSneakWalkRaise = 0` it
does what version 15 does. Run in the game the same afternoon (`docs/feature-plan.md`, P3, "Version 16's
take"): the measured full raise is 28, above the design range (the plugin applies such a value and logs "note:
[Aim] fSneakWalkRaise = 28 is outside the design range 0 to 25"). The user chose half, 14, the same day; the
copy holds 14.

- `[Aim] fSneakWalkRaise = 15` (design range 0 to 25; 0 = off), `fSneakWalkInTime = 0.25`, `fSneakWalkOutTime =
  0.3` (0.1 to 0.6 s). The built-in values are these, so an INI without the keys gets the rule from the DLL.
- The rule (`main.cpp`, `HeightStep`; `camera_math.h`, `StepRaise` and `AimHeight`): while the plugin owns the
  camera and the word the engine was given has the sneak bit and a direction bit, a weight goes to 1 within the
  up time, and back to 0 within the down time otherwise. The height written into `fOverShoulderPosZ` is
  `fRestHeight + fSneakWalkRaise x aim weight x smoothstep(weight)`. Not owned: `fRestHeight` at once.
- No new hook and no call into the game: the height was written before, with `fRestHeight` in every frame.
- Log: "settings: sneak walk at aim: height +15.00 (up in 0.250 s, down in 0.300 s)", with "; off" at 0 and
  "; it needs [Camera] and [Aim]" when one of the two is off. No line per walk.
- Frame log, the last three columns: `cam_height` (the height written), `raise_p` (the weight before its
  smoothstep), `sneak_walk` (1 while the rule sees a sneak walk). `gs_pos_z` is the setting as found at the
  start of the frame, so in a glide it is the height of the frame before.
- Tests: the host test has the height by aim weight and walk weight, the weight over time, the three keys and
  their design ranges. The stub test plays the sneak walk through the DLL: at rest, the still sneak at aim, the
  first frame of a walk, the full raise, the four directions, a wall, the walk's end, a walk without the sneak,
  the aim's end during the walk, a seated frame, other INI values and 0. 907 checks (369 host, 538 stub),
  0 failures.
- The stub test is linked with `/MD` now (`build.cmd`). The fake game image must start under 0x0043FA70, and
  with the C runtime linked in the test's own code had grown up to that address (0x0043FA00 in version 15,
  0x00440A00 with this version's checks). With `/MD` it starts at 0x004210E8. The DLL under test stays `/MT`.
- Two swap checks of the stub test compare within 0.001 now, not 0: the plugin does not write a setting again
  that is within 0.0005 of the wanted value, so a glide's last step can leave it that far off. That showed once
  in this version's first build (38.000 printed, not equal).
- The DLL: 266,752 bytes, SHA-256 starts 54729A9A54AF2E1C. Version 15 stays as `build/prev/NVCombat.v15.dll`
  (265,216 bytes, SHA-256 starts 98B6015575D6BA5D).

## Version 17 (2026-11-29): `[Dynamic]`, `[Aim] fSide`, and the view at a getting up

Three things in one build (`docs/feature-plan.md`, P4): the dynamic camera and the aim side of every body
(`docs/camera-design.md`, "Dynamic camera"), and the rule for the getting up after a knockdown
(`docs/movement-design.md`, "M3", "The getting up"). Built and tested here; taken in the game the same evening
(`docs/feature-plan.md`, P4, "Version 17's take": no fault, the getting up holds the view, the layers give the
design's numbers; with `[Dynamic]` on the view key does nothing while the player runs). With `[Dynamic]`
off, `[Aim] fSide` equal to `fRestSide` and `[Turn] bGetUpKeepsView = 0`, it does what version 16 does.

What the DLL does with an INI of version 16 (no new key in it): the aim side is 38, which is the rest side of
now, so nothing moves; `[Dynamic]` is off; the getting up's rule is on.

- `[Aim] fSide = 38` (design range 34 to 50). The side written into `fOverShoulderPosX` goes from `fRestSide` to
  `fSide` with the aim weight (`main.cpp`, `SideStep`), as a large body's goes to `[PowerArmor] fAimSide` since
  version 9. A large body keeps its own. A rest pose at side 45, 50 or 55 then has the aim picture of now.
- `[Camera] fRestDistance`: the design range is 100 to 215 (160 to 215 before), for the closer rest poses.
- `[Dynamic] bEnable = 1` needs `[Camera]`. Two layers on the rest pose (`camera_math.h`, `StepDynamic` and
  `DynamicOut`; `main.cpp`, `DynamicStep` and `DynamicApply`):
  - The state layer. A weapon out (`fDrawn...`: side +6, height -3, distance -15, FOV 0, time 0.6 s), sneaking
    (`fSneak...`: +4, 0, -15, 0, 0.6 s) and the sprint (`fSprint...`: 0, -2, +12, +4, 0.8 s). The sprint is read
    from the player's speed: nothing up to `fSprintFrom` (1.05) times the run speed, all of it from `fSprintFull`
    (1.30) times.
  - The motion layer. The player's travel is the place of this camera frame against the last, over the game's
    seconds of the frame, in the camera's own horizontal axes, as a share of the run speed the formula gave
    (`mv_base`). Forward at the run speed the distance grows by `fTrailForward` (10), backward it shrinks by
    `fTrailBackward` (6), a side step moves the side by `fTrailSide` (6) against the travel, and the FOV widens
    by `fTrailFOV` (2). Limits: `fTrailMaxSide` 10, `fTrailMaxIn` 10, `fTrailMaxOut` 20, `fTrailMaxFOV` 6. A
    frame in which the player is more than 256 units away (a door) is no travel.
  - Every moving value follows its target on a critically damped spring (`StepSpring`): no overshoot from rest,
    no kink when the target turns back, the same curve at every frame rate. A time is the seconds for 95 % of
    the way (`f...Time`, `fTrailTime` 0.25).
  - `fStrength` scales both layers: 0 the rest pose only, 1 the numbers above, 2 twice. The motion layer's
    limits do not scale.
  - The aim: all of it is multiplied by 1 minus the aim weight. At full aim the camera is version 16's aim
    camera (aim distance, aim side, zoom, the sneak walk's raise) and the chase distance is the rest distance.
  - A state the plugin does not own: nothing is added, at once, and the chase distance is left to the engine,
    as before. The drawn weapon's and the sneak's weights go on meanwhile, so their pose is there in the first
    owned frame; the motion layer and the sprint's weight start over, so the trail builds up again from the rest
    pose and the FOV and the distance do not step in that frame.
  - Where it is written: the side and the height into the two settings as before; the distance into the chase
    distance, with the wheel's range narrowed to it (`fVanityModeWheelMax` the distance, `fVanityModeWheelMin`
    one under it), as the rest distance always was; `fVanityModeForceDefault` stays the rest distance; the FOV
    through the rest FOV of the world FOV call. No new hook, no call into the game, no rotation.
  - Not known before the take: whether the engine follows a chase distance that changes in every frame without
    a step, and how even the game's place and seconds are from frame to frame (the springs smooth both).
- `[Turn] bGetUpKeepsView = 1` (built in as 1). In a camera frame with `[Turn]` on, the chosen view third
  person, the player alive, not seated and knocked down, a heading that moved since the camera frame before, at
  the same place, is the engine's turn of the body (`move_math.h`, `GetUpTurn`; `main.cpp`, `TurnGetUp`, called
  from `TurnFrame`). The angle is given back twice: the seated rotation takes it off (`GetUpSeat`), and so does
  the look heading `UpdateCamera` stored for this frame (`engine.h`, `kLookHeading`: read here on 2026-11-29,
  the engine stores it before the world FOV call and builds the camera's yaw from the stored value after it). So
  the camera of that same frame looks where it looked. The plugin then holds the view as after a release the
  engine did not take: the body stays the plugin's, and once the player is up the rule goes on with the body
  turned. This also holds for a knockdown with body and view together, where version 15 held nothing.
  `SetHeading` moves the rule's "heading before" by what the plugin itself turned, so the plugin's own writes
  are never taken for the engine's.
- Log. Settings: "settings: aim side 38.00 (rest side 38.00)", "settings: dynamic camera 1 (strength 1.00; side,
  height, distance, FOV and time: drawn ..., sneak ..., sprint ... from 1.05 to 1.30 of the run speed; trail
  forward ..., limits ...)", "settings: at a getting up the view stays and the body takes the engine's turn
  (bGetUpKeepsView 1)". At a getting up: "turn: at frame N the engine turned the body of the knocked down player
  by 88.16 degrees (heading ..., knocked state 6): the view stays at ..., the seated rotation goes from ... to
  ...", at most 20 per load, with `bLogMove` on or off.
- The line "rest camera: N engine values found changed and written again since the last line" counts only
  writes over a value the plugin had not left there (another writer, or the first write). Until version 16 it
  counted every write; with the dynamic camera the plugin's own values change in nearly every frame of travel.
  The frame log's `rest_writes` still counts every write.
- Frame log, the last thirteen columns: `dyn_on` (the layers act: `[Dynamic]` and `[Camera]` on, the camera
  owned), `dyn_drawn`, `dyn_sneak`, `dyn_sprint` (the three weights), `dyn_fwd`, `dyn_right` (the travel as
  shares of the run speed), `dyn_side`, `dyn_height`, `dyn_dist`, `dyn_fov` (what the layers added in the frame,
  after the aim's share; `dyn_side` is the shoulder's part), `dyn_trail` (the motion layer's part of the side),
  `cam_dist` (the chase distance of the frame), `turn_getup` (radians given back at a getting up, in the row of
  the frame it happened in; `seat_rot` and `view_yaw` of that row are the values after the rule). 180 columns.
- The settings file has 90 keys and 13,426 bytes. The reader held 96 keys and the plugin read 16,384 bytes;
  they are 192 and 65,536 now, and a file that fills the buffer gets a note in the log.
- `tools/replay_view_rule.py` adds `dyn_fov` to the rest FOV when the column is there.
- Tests. Host: the aim side, the spring (95 % after its time at 30, 60 and 150 frames a second, no overshoot,
  no kink at the start or when the target turns back), the sprint's weight, every row and the motion layer at
  rest values, the limits, strength 0 and 2, the rows' times, the aim's share, the keys and their ranges, the
  project's own settings file read through the reader; the getting up's angle and seated rotation, and the three
  takes of version 15's run through a model of the engine's write (`test/engine_model.h`, `GetUpWrite` and
  `SetterTakes`). Stub: the fake engine's camera can stand behind a player who walks (`g_walk`, `g_eyeFollows`),
  it stores the look heading before the world FOV call and the test reads what the camera would be built from
  (`g_cameraYaw`), and it can turn the body after the control function (`g_bodyTurn`), as the game does at a
  getting up. Played through the DLL: the dynamic camera part (a weapon drawn, the first frame and 0.6 s in;
  sneaking; the aim in and out; a seated frame; the run forward, backward, to both sides; a seated frame while
  running; the sprint; a door; other values; strength 0 with rest side 50 and aim side 40; off) and the getting
  up's part (push90 with the body turned, a knockdown with body and view together, the switch off, first
  person). Version 15's knockdown check "the view turns with it" is now "the body takes it and the view stays".
  1,122 checks (475 host, 647 stub), 0 failures. The stub test takes about 3 minutes (about 10,670 frames at 60
  a second).
- Run against the version 16 DLL the new stub test fails in 77 checks: the dynamic camera's, the aim side's and
  the getting up's, and the frame log's columns.
- The DLL: 278,528 bytes, SHA-256 starts 51B24C1217322992. Version 16 stays as `build/prev/NVCombat.v16.dll`
  (266,752 bytes, SHA-256 starts 54729A9A54AF2E1C).
- For the copy (the light lane, `docs/feature-plan.md`, P4, "Version 17's take"): install the DLL without
  `--ini`, then `python tools/nvc_ini.py --mo2 ... set Aim.fSide=38 Dynamic.bEnable=1 Dynamic.fStrength=1
  Turn.bGetUpKeepsView=1`. `nvc_ini.py` adds the missing section and keys; every other `[Dynamic]` key keeps
  the DLL's built-in value until it is set.

## Version 18 (2026-11-29, night): the view key with `[Dynamic]` on, and `[Aim] fHeight`

Two repairs after version 17's take and the user's verdict (`docs/feature-plan.md`, P4, "Version 18";
`docs/camera-design.md`, "The view key and the chase distance" and "Aim height"). Built and tested here, not
run in the game yet. With `[Aim] fHeight` equal to `fRestHeight` and `[Dynamic]` off it does what version 17
does.

What the DLL does with the copy's INI as it is (no new key in it): the aim height is -15, the rest height of
now, so no picture changes; `[Dynamic]` is off there, so nothing is held for the view key.

- The view key. Read in the game's image: at the key's press the engine stores the chase distance (0x942CED),
  and at the release it switches the view only if the press was shorter than `fVanityModeDelay` (0.25 s) and the
  chase distance is still that number (0x942D82). Version 17's layers wrote a new distance in every frame of a
  run, so a tap did nothing. Now, in a frame with the engine's vanity flag set and the dynamic camera acting,
  the distance of the frame is the chase distance the engine has (`camera_math.h`, `HeldDistance`; `main.cpp`,
  `DynamicApply`): `WriteRest` then writes no chase distance and narrows the wheel's range to that number. The
  side, the height and the FOV go on, and the springs run underneath. From 0.3 s the vanity camera has the
  camera, as before. With `[Dynamic]` off nothing is held. No new hook, no new engine address.
- `[Aim] fHeight = -15` (design range -15 to 0; the take starts at -10). The height written into
  `fOverShoulderPosZ` goes from `fRestHeight` to `fHeight` with the aim weight (`AimHeight`, which takes the aim
  height now; `main.cpp`, `HeightStep`), as the side goes to `fSide`. The sneak walk's raise adds on top, and the
  dynamic camera's height as before. Every body, a large one too. In a state the plugin does not own it is the
  rest height at once. A rest pose at height -18, -20 or -22 then has the aim height of now, and a value above
  -15 pushes the camera up at aim.
- The getting up in first person: no code change. The comment at `TurnGetUp` and the stub's test (d) now say
  what the game does (it shows a knockdown in third person, so the rule acts and the first-person view comes
  back where it was).
- Log. Settings: "settings: aim height -15.00 (rest height -15.00)". At a press of the view key with the
  dynamic camera acting: "view key down at frame N: the chase distance stays 140.015 while the key is held (the
  dynamic camera's is 140.018)", one line per press.
- Frame log: one new last column, `dist_held` (1 in a frame in which the distance was held for the view key;
  `cam_dist` is the engine's chase distance there). 181 columns; every earlier column keeps its place from the
  front.
- The settings file has 91 keys.
- Tests. Host: the aim height (pose C's -22 to the built-in -15 and to -10, with and without the sneak walk's
  raise; the same weight as the side), `HeldDistance`, and the engine's view key as a model
  (`test/engine_model.h`, `ViewKeyFrame`, from the image) played against the distance the plugin writes: in a run
  version 17's rule writes in each of a tap's 4 frames and the view does not switch; version 18's writes none
  and it switches; a press of 0.3 s does not switch; the key `[Aim] fHeight`, its range, an INI of version 17 and
  the project's own settings file. Stub, through the DLL: the view key part (a tap of 4 frames while the trail
  builds up: the chase distance, the camera and the wheel's range stay, the FOV goes on, the view switches; a
  press of 0.27 s: held, no switch, the dynamic camera's distance in the frame after; a hold of 0.5 s into the
  vanity camera; `[Dynamic]` off: a changed chase distance is written again), the aim height part (rest height
  -22 with `fHeight` -10: the glide with the aim weight, -10 at full aim, +5 in the sneak walk, the rest height in
  a seated frame; no key: -15), and test (d) as the game does it. 1,197 checks (511 host, 686 stub), 0 failures.
  The stub test plays about 11,430 frames.
- Run against the version 17 DLL the new stub test fails in 32 checks: the view key's 5, the aim height's 7, the
  version and the two new log lines, and the frame log's (every column counted from the end moved by one). The
  new test (d) passes there too.
- The DLL: 279,040 bytes, SHA-256 starts 25EE144893BB7D23. Version 17 stays as `build/prev/NVCombat.v17.dll`
  (278,528 bytes, SHA-256 starts 51B24C1217322992).
- For the copy (the light lane, `docs/feature-plan.md`, P4, "Version 18", "The take"): install the DLL without
  `--ini`; for the take `python tools/nvc_ini.py --mo2 ... set Camera.fRestSide=55 Camera.fRestHeight=-22
  Camera.fRestDistance=110 Aim.fHeight=-10 Dynamic.bEnable=1 Dynamic.fStrength=2`.

## Version 19 (2026-11-29, night): the aim height by weapon class and state

The user's verdict on version 18 (`docs/feature-plan.md`, P4, "The verdict on version 18";
`docs/camera-design.md`, "Aim height by weapon class and state"): another aim height for the pistol and the
rifle, standing, in the still sneak and in the sneak walk. Built and tested here, not run in the game yet. With
none of the seven new keys in the INI it does what version 18 does.

What the DLL does with the copy's INI as it is (`fHeight = -10`, `fSneakWalkRaise = 14`, no new key): both
classes get -10 standing, -10 sneaking and a raise of 14, so no picture changes.

- One row per weapon class: the height at full aim standing, the height sneaking, and what the sneak walk adds
  to the sneaking height (`camera_math.h`, `AimRow`, `RowOf`, `StanceHeight`, `RowHeight`; `config.h`,
  `aimPistol` and `aimRifle`; `main.cpp`, `HeightStep`). The height at full aim is `stand + (sneak - stand) x
  smoothstep(q) + raise x smoothstep(p)`; the height written goes to it from `fRestHeight` with the aim weight,
  and the dynamic camera's height adds as before.
- The keys, all in `[Aim]`: `fHeightPistol`, `fHeightRifle` (standing; range -15 to 0; without the key:
  `fHeight`); `fSneakHeightPistol`, `fSneakHeightRifle` (sneaking; -15 to 0; without the key: the class's standing
  height); `fSneakWalkRaisePistol`, `fSneakWalkRaiseRifle` (0 to 28; without the key: `fSneakWalkRaise`);
  `fSneakHeightTime = 0.25` (0.1 to 0.6 s). The verdict is -15, -10, -15, -15, 19, 24 in that order: camera
  heights -15 / -15 / 4 (pistol) and -10 / -15 / 9 (rifle).
- The class is the one the aim began with (`g_aimCls`, set where `g_zoom` is). A weapon put away or changed
  under a held aim keeps its row until the next aim begins.
- `q`, the sneak's weight, follows the sneak bit of `mv_out` within `fSneakHeightTime`, both ways. In a frame
  the plugin does not own, and in the first frame after a load, it is the state's at once.
- The sneak walk's rule is on while one of the two raises is above 0; the settings line's "; off" follows that.
- No new hook, no new engine address, no call into the game.
- Log. Settings: "settings: aim height by class: pistol -15.00 standing, -15.00 sneaking, +19.00 in the sneak
  walk; rifle -10.00 standing, -15.00 sneaking, +24.00 in the sneak walk; between standing and sneaking in 0.250
  s". These are the values that act, after a missing key took `fHeight` or `fSneakWalkRaise`. The lines "aim
  height ..." and "sneak walk at aim: height ..." still show the two old keys.
- Frame log: three new last columns, `aim_cls` (the class the height is taken for: 0 before a first aim, 1
  pistol, 2 rifle), `sneak_q` (`q` before its smoothstep) and `aim_height` (the height at full aim of this frame;
  `cam_height` is equal to it at aim weight 1). 184 columns; every earlier column keeps its place from the front.
- The settings file has 92 keys: `fSneakHeightTime` is new, and the six class keys stand in it as comment lines
  with the verdict's values, because a class key in the file would take `fHeight`'s effect away.
- Tests. Host: the six cells of the verdict at full aim, at rest and at half the aim weight; the stance height
  along `q`; the largest step of the rifle's glide (0.5 units a frame at 60 fps); an INI of version 18 gives
  version 18's height at every weight for every class; the seven keys, each key's fallback, the design ranges;
  the project's own settings file. Stub, through the DLL: the pistol and the rifle standing, in the still sneak
  and in the sneak walk at full aim (-15, -15, +4; -10, -15, +9), the rifle's glide between the stances both
  ways, standing up out of the sneak walk, a seated frame (the rest height at once, and the standing height
  without a glide after it), a weapon type changed under a held aim (the row stays), the next aim on the other
  row, and the weapon put away in the rifle's sneak walk (the height leaves along the rifle's row). 1,286 checks
  (560 host, 726 stub), 0 failures. The stub test plays 11,947 frames. Version 18's own stub part passes
  unchanged.
- Run against the version 18 DLL the new stub test fails in 41 checks: the new part's 15, the version and the
  new log line, and the frame log's 24 (every column counted from the end moved by three, and the new rows).
- The DLL: 281,600 bytes, SHA-256 starts CB03CEA6E862C0A2. Version 18 stays as `build/prev/NVCombat.v18.dll`
  (279,040 bytes, SHA-256 starts 25EE144893BB7D23).
- For the copy (the light lane, `docs/feature-plan.md`, P4, "Version 19", "The take"): install the DLL without
  `--ini`; then `python tools/nvc_ini.py --mo2 ... set Aim.fHeightPistol=-15 Aim.fHeightRifle=-10
  Aim.fSneakHeightPistol=-15 Aim.fSneakHeightRifle=-15 Aim.fSneakWalkRaisePistol=19 Aim.fSneakWalkRaiseRifle=24`.

## Version 20 (2026-11-30): the turn on a gamepad

Found in F6's step 1 (`docs/feature-plan.md`, F6, "Step 1, the second half"): with `[Turn]` on, a stick pulled
back or pushed sideways made the character run backward. The cause and the design are in
`docs/movement-design.md`, "M3", "The pad". With `[Turn] bStick = 0`, or with no pad, it does what version 19
does. Taken in the game on 2026-11-30 and passed; the copy holds it (`docs/feature-plan.md`, F6, "Version 20's
take").

What changes in the game: on the pad the character runs where the stick points as seen from the camera, at any
angle, with the body facing its travel. At aim, during an attack and in first person the stick moves the
character as the unmodded game does. Keys and mouse are as in version 19.

- The engine's part (`engine.h`, `kMoveKeyboard` and the lines above it): the pad's movement word has no bit 0x40
  and one direction bit, and the mover's update then sends the animation's travel along the stick as seen from
  the body. A word with 0x40 travels along its direction bits.
- The rule (`move_math.h`: `PadWord`, `StickAxis`, `StickAngle`, `StickFits`, `DirectionBit`, and the pad's lines
  in `StepTurn`; `main.cpp`: `PadStep`, `TurnStep`). In a control frame whose word is the pad's, the wanted
  direction is the view plus the stick's angle, and a word the turn writes a direction into (the rule's
  "forward", the closing's one bit) or takes it out of (the brake) gets 0x40. While the body is the view's the
  word passes as it came.
- The stick is read from the pad state the engine holds (`engine.h`, `kPadLeftX`, `kPadLeftY`, `kPadPresent`) and
  cut as the control function cuts it: under 7849 zero, else whole hundredths of the full push. Nothing is
  called and nothing is patched.
- Two guards. At load and after all plugins have loaded, the engine's stick read (0xA23390) has to start with
  `push ebp` and hold the three instructions that name the pad state (`CheckPadRead`, `CheckPadAgain`). In a
  control frame the stick's angle has to lie within a quarter turn of the word's direction bit. When either
  fails, the pad word's own bit is the direction: four directions, still with 0x40.
- The switch: `[Turn] bStick`, built in as 1, read again while the game runs. The settings file has it, with 93
  keys now.
- Log. At load: "the pad's stick read is as read from the game: the left stick is read at 0x011F35B0 and
  0x011F35B2", or "... is NOT as read from the game; the stick is not read, and on the pad [Turn] takes the
  word's own direction" after the bytes of the three places; the same question again after all plugins loaded.
  Settings: "settings: on the pad the turn takes the stick's angle, and the engine moves the character by the
  word (bStick 1)". Once per session, with any `[Debug]` setting: "pad: the stick made the movement word at
  frame ...". At most 20 times per load: "turn: at frame ... the stick (x, y) does not fit the pad's word ...;
  the word's own direction is taken".
- Frame log: three new last columns, `pad` (0 the keys' word or no direction; 1 a pad word, the stick's angle
  was taken; 2 a pad word, its own direction was taken; 3 a pad word with `bStick = 0` or with `[Turn]` off or not
  reached), `stick_x` and `stick_y` (the left stick as the engine cuts it; filled in every control frame the pad
  state can be read, also with `[Turn]` off). 187 columns; every earlier column keeps its place from the front.
  In a pad row with `turn_mode` other than 1, `mv_out` has 0x40; with `turn_mode` 1 it is `mv_in`.
- Tests. `test/engine_model.h` has the engine's part as read: `PadAxis`, `PadWord`, `MoverTravel`. Host: the
  axis cut against the model over the whole range; the stick's angle; which words are the pad's; the fit of an
  angle to a word; the one direction bit; then the control frame with the model on both sides: version 19's
  fault (stick back, the body faces the camera, the travel goes the other way), version 20 on the same push (the
  travel along the body in every frame, and where the stick points at the end), the stick at 35 and at 120
  degrees (35.13 and 119.67 after the engine's cut), at 100 degrees (90: the dead zone is per axis), the rule
  without the stick's angle, the aim (the word passes, the travel is the stick's), the closing (one bit with
  0x40 in each frame), the brake's word, and that a keys' word never enters the pad's rule. Stub, through the
  DLL: the fake control function builds the pad's word from a raw stick and the fake mover travels by
  `MoverTravel`; the same cases with `bStick = 0` and 1, half a push (the walk bit stays), the pad state taken
  away, a pad state that holds the opposite stick, the reverse with `[Weight]` (the brake holds "forward" with
  0x40 and the character goes on along the body while it slows), and the stick let go at speed.
  1,377 checks (603 host, 774 stub), 0 failures. The stub test plays 13,984 frames. Version 19's own stub parts
  pass unchanged, with three bookkeeping changes: the frame log's place checks count from the row's end as it was
  before the three new columns, the closing and reverse rows of the pad's part are counted apart, and the
  cached speeds are cleared 20 times, not 18 (the pad's part switches `[Weight]` off and on once more).
- `build.cmd` now runs the stub test at high priority (`start "" /b /wait /high`). The test paces its frames by
  the clock, and on 2026-11-30 four runs in a row each failed one to four older camera checks, other ones each
  time (an aim out, a wall, a changed side, "5 frames into the aim"): a value caught on its way because another
  process had the CPU for a moment. A background job ran beside the first three. The pad's checks passed in all
  of them. At high priority the next run passed whole.
- Run against the version 19 DLL the new stub test fails in 57 checks: 16 of the pad's part (the mover's word
  without 0x40, the travel off the body, the body at the word's direction and not at the stick's angle), the
  version and the four new log lines, and the frame log's 36 (every column counted from the end moved by three,
  and the new rows). One pad check passes there by accident: with the stick 35 degrees right version 19's body
  stays at the view and the engine sends the travel to 35 degrees from it.
- The DLL: 284,672 bytes, SHA-256 starts 238C77D3043AED31. Version 19 stays as `build/prev/NVCombat.v19.dll`
  (281,600 bytes, SHA-256 starts CB03CEA6E862C0A2; copied from the copy's mod folder, which holds it).
- For the copy (the light lane, `docs/feature-plan.md`, F6, "M3 on the pad", "The take"): install the DLL
  without `--ini`. No key has to be set: `bStick` is built in as 1. For the comparison of the take: `python
  tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" set Turn.bStick=0`, and `Turn.bStick=1` after it.

## Version 21 (2026-12-01): `[Squad]`, the engine's own group strategies

Found in F3 (`docs/feature-plan.md`, F3, "The engine's squad layer"): the game holds a finished squad layer and
never runs it. With the four keys of `[Squad]` at 0 or missing, version 21 does what version 20 does. Built and
checked outside the game on 2026-12-01; not run in the game.

What changes in the game with the keys on: a group of enemies picks a plan, and some of its members get a role
in it (go round, move up, fall back) while the others keep shooting. The plugin picks nothing and moves nobody;
it lets the engine's code run and repairs one value that code reads.

- The engine's part (`engine.h`, "the engine's group strategies"; the rules as code in `test/engine_model.h`).
  Each combat group can run one of four strategies: fall back, advance, flank, ambush. A strategy gives members
  a role, the role is a value in each member's planner, and four goals of the planner ask for it. The group
  picks a strategy every 5 s, but the function that picks returns "none" while the INI setting
  `bDisableCombatGroupStrategies` is not 0, and the exe builds that setting as 1. Behind it, the start tests of
  flank and ambush read "the highest detection level in the group", which the engine's code never computes: a
  comparison the wrong way round leaves it at the lowest integer.
- `[Squad] bEnable = 1`: the plugin holds the engine's setting at 0. The exe builds the setting in its own
  start-up code, after the plugins have loaded, so the first write waits for xNVSE's message that the start is
  over (`CheckSquadAgain`, `SquadApply`). After that the value is looked at twice a second and after every read
  of the INI. With the key back at 0 the value found at the start is put back. The write happens only while the
  name at the setting's address is the setting's.
- `[Squad] bFlank = 1`: at the one call where flank's start test reads the value (0x9908FB) the plugin calls the
  engine's function and passes on the real highest detection level when it is higher (`SquadGate`,
  `SquadMaxDetection`: over every member with a combat controller, as the engine's own loop takes them).
  `bAmbush` does the same at ambush's call (0x990C7A); it is 0 and was not tried. Both calls are patched only
  while the faulty comparison (0x990626) stands as read from the game. The engine's function is not changed.
  Both keys act only while the engine picks strategies, so they need `bEnable`.
- `[Squad] bLog = 1`: the plugin stands at the one call of the group's strategy update (0x9861A1), lets the
  engine's function run, and then writes `NVCombat_squad.csv` next to `NVCombat.log`: for each group, every
  `fLogInterval` seconds (0.5) and at every change of its strategy, one row per member. Columns: `t` (the
  plugin's clock, as in `NVCombat.log`), `frame`, `group`, `strategy` (-1 none, 0 fall back, 1 advance, 2 flank,
  3 ambush), `forced` (1: started by the console's `ForceGroupStrategy`), `members`, `targets`, `i`, `ref` (the
  member's form ID), `role` (1 flank, 2 fall back, 3 ambush, 4 advance), `x`, `y`, `z`, `det` (detection level of
  its target, -100 to 100; -999 with no combat state), `gun` (1: its longest reach is a gun's or a thrown
  weapon's), `out` (1: the strategies do not count it), `seen_x`, `seen_y`, `seen_z` (where it last saw its
  target), `proc1`, `proc2` (the vtables of its two combat procedures, 0 for none), `px`, `py`, `pz` (the
  player). `NVCombat.log` gets a line at every change of a group's strategy, with each member's role, and a line
  for every start test the plugin answered. `../tools/wc_f3_squad.py` reads the file.
- Threads: which threads run the group's update was not read. This part keeps no state but the log's (a table
  of the groups seen and the file), behind a lock that is taken only after everything was read from the game.
- Faults: an exception in this part is counted apart ("SQUAD FAULT" in `NVCombat.log`). The third one switches
  this part off for the rest of the game session: its three calls pass through and the engine's setting goes
  back. The camera and movement parts go on.
- At load the log says which of the three calls were patched ("squad hooks: ..."); after all plugins have
  loaded, how many still point at NVCombat and what the engine's setting is.
- Tests. Host: the keys and their built-in values, an INI of version 20, the shipped INI, and the engine's rules
  (`engine_model.h`: the lowest and the highest detection level as the engine computes them, flank's start
  test with the engine's value and with the real one, how many members get the flank role for six group
  shapes). Stub, through the DLL: a fake group of three members with controllers and states; the three calls
  with no `[Squad]` section, with `bEnable` alone, a setting put back from elsewhere, flank's start test for
  five cases (80, an engine's value above it, nobody detecting, a member without a controller, no member),
  ambush's test left alone, the log's rows and lines for a flank that starts, is forced and ends, the keys off
  again, and three faults from a member that cannot be read.
  1,436 checks (622 host, 814 stub), 0 failures.
- Found on the way: with four more INI objects among its locals the host test ended in a stack overflow before
  its first line (exit code 0xC00000FD), and `build.cmd` went on to build the DLL, because `if errorlevel 1` is
  false for a negative exit code. The four objects are static now, and `build.cmd` compares the exit code of
  both tests with 0. One stub run of the day failed one old camera check ("swap: the side setting is the left
  shoulder's"), the timing kind named under version 20; the run before and the run after passed it.
- The DLL: 291,328 bytes, SHA-256 starts 2A2C362E54737382. Version 20 stays as `build/prev/NVCombat.v20.dll`
  (284,672 bytes, SHA-256 starts 238C77D3043AED31).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "The engine's squad layer", step 3): install the DLL
  without `--ini`, then `python tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" set Squad.bEnable=0
  Squad.bFlank=0 Squad.bAmbush=0 Squad.bLog=1 Squad.fLogInterval=0.5` for the first fight and
  `Squad.bEnable=1 Squad.bFlank=1` for the second.
- Run in the game on 2026-12-01 (F3, "Step 3"): three fights, no fault. With the keys on a group advanced
  where it could have flanked; a flank started by itself only when the men did not all see the player.

## Version 22 (2026-12-01): `[Squad] bFlankFirst`, flank before advance

Found in step 3 and read in the exe's image the same evening (`docs/feature-plan.md`, F3, "After step 3"). With
`bFlankFirst` at 0 or missing, version 22 does what version 21 does. Built and checked outside the game on
2026-12-01; not run in the game.

What changes in the game with the key on: a group of three or more that sees its enemy sends one or two members
round first and closes in afterwards. With version 21 it closed in and did not go round.

- The engine's part (`engine.h`, "The pick"; as code in `test/engine_model.h`, `Pick`). The pick (0x9900F0)
  walks the strategies in a fixed order: fall back, advance, flank, ambush. The running strategy ends the walk
  and stays. Any other one is asked its start test (the first entry of its vtable), and the first that passes
  has every member's role cleared and starts. So a strategy earlier in the order replaces a running one that
  stands later. Advance's test passes when two or more members carry a gun, every member detects its target
  and each gunman stands 1,024 units or more from his target: the usual open fight. A group that could flank
  therefore advances, and an advance can end a running flank at any pick.
- `[Squad] bFlankFirst = 1`: the plugin stands at advance's start test (`AdvanceCanStartHook`; the vtable entry
  at 0x0108D97C, which holds 0x990D60 in the game). The engine's test runs first. When it passes, the plugin
  answers "no" while the group's running strategy is flank, and while flank's own start test passes: the
  engine's function 0x9908B0, called through flank's vtable (0x0108D93C) on the object in the engine's table
  (0x011F18B4), with the pick's own group and info block. That call reads the highest detection level through
  `FlankMaxHook`, so it sees what the pick sees a moment later; the info block fills its values at the first
  read, and the test writes nothing else. With no flank object in the table, or one of another class, nothing
  is called and the engine's answer stands.
- What follows from the engine's own rules: flank runs while a flanker keeps the role; then advance may start,
  because flank's test fails for 30 s after a flank; when the advance is over, flank's test passes again at
  once, because another strategy ran since. Fall back still comes before both. A group of two, a group
  without a gun and a group mixed with its enemies cannot flank and advance as before.
- The key needs `bEnable` and `bFlank`: without them no flank can start, and the hook then changes nothing. The
  log says so in a note.
- The vtable entry is replaced at load (`ChainVtable`: only when it holds the game's function or another
  plugin's code, which is then chained) and looked at again after all plugins have loaded.
- Log: at load "squad order: Advance's start test installed"; after all plugins have loaded "Advance's start
  test still points at NVCombat"; the settings line ends with "flank before advance 0" or 1; with `bLog`, a
  line for each answer the plugin turned ("squad: Advance's start test for group ... passed and is answered
  no: a flank runs" or "a flank can start", 300 lines at most). The plugin's own question to flank's test
  writes no "Flank's start test" line; the pick's question after it does.
- Faults: an exception in the hook is a squad fault; after three the hook passes the engine's answer on.
- Tests. Host: the key and its built-in value, an INI of version 21, the shipped INI, and the pick as the
  engine has it and with the plugin's answer (`engine_model.h`: `Pick`, `AdvanceAnswer`, `PickFlankFirst`) in
  twelve checks. Stub, through the DLL: the two strategies as objects with their vtables in the engine's table,
  the pick as a loop over them; the hook with no `[Squad]` section, with the key off, with it on while flank
  can start, while a flank runs, after a flank, with the sides mixed, with nobody detecting, with the engine's
  own no, with a running advance, with no flank object, without `bFlank`, and after three faults.
  1,475 checks (639 host, 836 stub), 0 failures (`build/build22.log`).
- The DLL: 293,888 bytes, SHA-256 starts 64DFCED79E66EB3B. Version 21 stays as `build/prev/NVCombat.v21.dll`
  (291,328 bytes, SHA-256 starts 2A2C362E54737382; taken from the copy's mod folder).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "After step 3", step 4): install the DLL without
  `--ini`, then `python tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" set Squad.bEnable=1 Squad.bFlank=1
  Squad.bFlankFirst=1 Squad.bAmbush=0 Squad.bLog=1 Squad.fLogInterval=0.5`. The tool adds the new key to the
  copy's INI.

## Version 23 (2026-12-01): the player's group is left out; a pair's advance ends when a flank can start

Found in step 4 and read in the exe's image the same evening (`docs/feature-plan.md`, F3, "After step 4"). With
every `[Squad]` key at 0 or missing, version 23 does what version 20 does. Built and checked outside the game on
2026-12-01; not run in the game.

What changes in the game with the layer on: a fight with companions no longer crashes, and the player's own
group gets no strategy (companions fight as in the list). With `bFlankFirst`, a group whose members join one
after the other flanks once three are there; with version 22 its first two members advanced and the group never
flanked.

- The engine's part (`engine.h`, "The pick's info block"; as code in `test/engine_model.h`, `InfoBlockReads`,
  `GatheringGroup`). The group's update (0x98D1A0) does nothing for a group of one and keeps its pick's timer at
  "due", so the first pick comes in the update in which the group gets its second member. The pick builds an
  info block (0x990320) from every member: actor, virtual +0x428 (the combat controller), controller + 0x9C (the
  combat state), state + 0x1C8, with no test. PlayerCharacter's virtual +0x428 returns 0 (0xACBB70). So the
  first pick of the player's group with a teammate in it reads through 0 (the crash at 0x0058615A, step 4, fight
  E). The console's `ForceGroupStrategy` builds the same block (0x9862E0).
- The guard (`SquadGuard`, called from `GroupUpdateHook` before the engine's function; no key). While the
  engine's setting is 0, a group of two or more with a member that has no actor, no controller or no state is
  not handed to the engine's update, and a strategy it still holds (only the console can have set one) is
  cleared together with the "forced" byte, as the engine does for a group of one. With the setting at 1 the
  engine builds no info block and the guard does nothing. If the guard itself cannot read the group, that is a
  squad fault and the call goes to the engine as before.
- After three squad faults the engine's setting now goes back in the same call (`SquadFault` calls
  `SquadApply`), not at the camera frame's next check: without the guard the engine must not pick.
- `[Squad] bFlankFirst`, the second rule (`AdvanceGoesOnHook`; the third entry of advance's vtable, 0x0108D984,
  which holds 0x990EC0 in the game: "a member still has the advance role", asked every second while an advance
  runs). `AdvanceCanStartHook` keeps, at every advance that starts, whether the info block counts fewer than
  three members (`g_squadSmall`, 16 groups, behind the squad lock; an entry does not run out by time). The
  go-on hook runs the engine's test first and answers "no" for such an advance once flank's own start test
  would pass: three or more members who are not "out", one whose longest reach is a gun's, the highest
  detection level above 0, and the engine's "the two sides stand among each other" (0x9899A0, called by the
  plugin while its first nine bytes are as read) false. The engine then clears the strategy; at its next pick
  advance rests and the walk reaches flank. Never for a forced strategy; nothing with `bFlank` at 0.
- The note "bFlankFirst is set, but Advance's start test is not the plugin's" is written only after the hooks
  were tried (version 22 wrote it at 0.001 s, before the hook installed at 0.002 s).
- Log: at load "squad order: Advance's go-on test installed" (and "the function at 0x009899A0 does NOT start as
  read from the game" if it does not); after all plugins have loaded "Advance's go-on test still points at
  NVCombat"; "squad: group ... is left out of the engine's strategy update: N members, and member ... has no
  combat controller or no combat state" once per group (again after 10 s without that group; 20 lines, 300 with
  `bLog`); with `bLog`, "squad: Advance's go-on test for group ... passed and is answered no" (300 lines).
- Tests. Host: the info block and the guard, the go-on answer, and fight D's timeline as the engine has it, with
  version 22 and with version 23, a pair that stays a pair, a pair joined at 20 s, four at the first pick, in 18
  checks. Stub, through the DLL: the guard before the setting exists, with no `[Squad]` section, with the
  player as a member (the engine's function is not reached, the strategy and the forced byte are cleared, the
  rows are still written), a group of one, a member without a state, an entry without an actor, one log line;
  the go-on hook for an advance of three, for a pair, for the pair grown to three while forced, with nobody
  detecting, with the third member out, with no gun, with the sides mixed, with the engine's no, with
  `bFlankFirst` off, with `bFlank` off, then the "no", the answer given once, and the pick that reaches flank;
  after three faults the guard and the hook pass through and the setting is back at once. 1,524 checks (657
  host, 867 stub), 0 failures (`build/build23.log`).
- The DLL: 296,960 bytes, SHA-256 starts 4BCD153C029C686B. Version 22 stays as `build/prev/NVCombat.v22.dll`
  (293,888 bytes, SHA-256 starts 64DFCED79E66EB3B).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "After step 4", step 5): install the DLL without
  `--ini`, then the same `nvc_ini.py` line as for version 22. No new key.

## Version 24 (2026-12-02): what the engine weighs, in the squad log; the flank notice

Decided in `docs/feature-plan.md`, F3, "After step 5b", items 6 and 7; the facts read in the exe's image the
same day (F3, "Version 24"). With `[Squad] bFlankNotice` and `bLog` at 0 or missing, version 24 does what version
23 does. Built and checked outside the game on 2026-12-02; not run in the game.

What changes in the game: with `bLog` nothing (the log has more columns); with `bFlankNotice` a player whose
character notices it reads "They are moving to flank you." on the HUD when a group of enemies starts a flank
against him.

- The engine's part (`engine.h`, "The strength ratio and the planner's goal"). Each man's combat state keeps a
  strength ratio (+0x08): his side's strength over the side his group fights, renewed every 7.5 s, 100 at the
  start. The engine's ratio test (0x9A1380, the planner's world state 0xF, which the Flee goal asks for) takes a
  threshold from a table of five floats at 0x011C52A8 by the man's confidence (+0xC9: 0 cowardly to 4
  foolhardy), less +0xCC when the threshold is above 0, and counts him as outmatched when the threshold is above
  his ratio. The table is filled once from the settings `fConfidenceCowardly` to `fConfidenceFoolhardy`, when
  the first AI data object is made. In the dump of `lab` it holds 1000, 2, 1, 0.5, 0 and the settings hold
  1000, 0.375, 0.1875, 0.0375, 0. A man's plan is his controller's +0xA0, its goal at +0xC; the 16 goals are
  kept in a table at 0x011F17A0, so the goal's type is its index there.
- `[Squad] bLog = 1`: fourteen columns after version 23's 24, which keep their places: `dist` (to the player),
  `ratio`, `thr` (the threshold of the ratio test for this man, as the plugin computes it from the table and
  the state: `squad_math.h`, `Threshold`), `weak` (1: the threshold is above the ratio; the engine's test also
  asks one more thing of the man, 0x4030B0 on +0x1C4, which the plugin does not), `conf`, `cmod`, `str` (his
  strength), `sbase` (its base), `fst` (+0xD8; 1: the ratio is not renewed), `goal` (0 to 15; -1 no plan,
  -2 a goal not in the table), `gown` and `genemy` (the group's +0xC0 and +0xC8), `rall` and `rgun` (the two
  reaches behind `gun`). With no combat state the numbers that are never below 0 in the game are -1. A value
  that is not finite is written as -1e9. The rows are built on the heap now (up to about 330 characters a row).
- After the game's start `NVCombat.log` names the table's five values and the five settings ("squad: the ratio
  test's thresholds ..."), and says "(they differ: the test reads the table)" when they differ.
- `[Squad] bFlankNotice = 1` (keys `iNoticePerception` 7, `iNoticeSurvival` 50, `iNoticeIntelligence` 8,
  `fNoticeCooldown` 20, `sNoticeText`). At the group's strategy update (`SquadNoticeCheck`, after the engine's
  function and after the guard) the plugin keeps each group's last strategy (32 groups, behind the squad lock);
  when it becomes flank and the player is among the group's targets (+0x08: entries of 0x68 bytes, the actor
  first) a flag is set. The next camera frame (`SquadNoticeFrame`, the main thread) reads the player's current
  Perception (6), Survival (44) and Intelligence (9) with the game's actor value read (0x66EF50, the one
  `[Agility]` uses) and, if one of them is at or above its key and the last notice is `fNoticeCooldown` seconds
  old or more, calls the HUD's message function (0x7052F0, cdecl: the text, 0, no icon, no sound, 3 s, 0). A
  key of 11, 101 or 11 closes its route; 0 opens it to every character. The text: 47 characters at most,
  without `;` or `#` (they start a comment); a pair of double quotes around it is taken off. Several flanks
  within one frame give one notice.
- Every such flank writes one line: "squad: flank notice at frame ...: group ... started a flank against the
  player (N members, M with the flank role); Perception p, Survival s, Intelligence i (needed 7, 50 or 8);
  shown: ..." or "not shown: the character does not notice it" or "not shown: the last notice was X s ago" (200
  lines at most). At load: "squad notice: the HUD's message function starts as expected" (or "does NOT start as
  expected", and nothing is shown). The settings lines end with the notice's line.
- Faults: an exception in the check or in the notice is a squad fault, as in versions 21 to 23.
- `../tools/wc_f3_squad.py`: for each member his confidence and threshold, the ratio's median and lowest over
  the rows where it has left 100, the share of rows outmatched, the share of rows per goal, the distance to the
  player; with `--log NVCombat.log` the notices.
- Tests. Host: the six keys and their built-in values, the text reader (quotes, the 47-character cut, an empty
  value, a missing key), an INI of version 23, the shipped INI, the threshold for each level with and without the
  modifier, the start value 100, a goal's type, when a flank starts, the three routes of the notice, the
  cooldown. Stub, through the DLL: the threshold table, the five settings, the goals' table and two plans, the
  states of three men (brave and outmatched, average at 100, foolhardy) and the group's strengths; the header
  (38 columns, version 23's in their places) and each new value in the rows; the notice off, on with a character
  who does not notice it, with Perception 7, a flank that runs on, the cooldown, Survival 50 with a quoted text
  and no squad log, two flanks in one frame, Intelligence 8, a flank against someone else, an advance; the log
  lines. 1,577 checks (684 host, 893 stub), 0 failures (`build/build24.log`). The first run failed three old
  checks "version 20 reverse, 20 frames after the stick went back" (the timing kind named under version 20); the
  next run passed them.
- The DLL: 302,080 bytes, SHA-256 starts 3B165603F4BB071C. Version 23 stays as `build/prev/NVCombat.v23.dll`
  (296,960 bytes, SHA-256 starts 4BCD153C029C686B).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "Version 24", step 6): install the DLL without
  `--ini`, then `python tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" set Squad.bLog=1
  Squad.fLogInterval=0.5 Squad.bFlankNotice=0`. The tool adds the missing keys; the other notice keys keep their
  built-in values while they are missing.

## Version 25 (2026-12-02): the ratio gate, the memory of men who fled, `hurt` and `fled`, the clock line

Decided in `docs/feature-plan.md`, F3, "Version 25, the design", from the user's answers (d) and (e) of step 6b;
the facts read in the exe's image the same day. With `[Squad] bWeighOnSight`, `bFledRemember` and `bLog` at 0 or
missing, version 25 does what version 24 does. Built and checked outside the game on 2026-12-02; not run in the
game.

What changes in the game: with `bWeighOnSight` enemies weigh the odds from the start of a fight and a much weaker
side gives way before anyone is hit; with `bFledRemember` a man who fled does not walk back alone into the same
fight, or into a later one, while his side is still too weak.

- The engine's part (`engine.h`, "The ratio gate"). Every 7.5 s the engine renews a man's strength ratio
  (0x9A1060), but only while the time since the last hit that damaged him is under 120 s (the call at 0x9A10A2,
  0x435E00: the clock at 0x011F1BF0 less the state's +0xA0; the double 120 at 0x010718B8). Otherwise the ratio is
  100 and the man is never outmatched. A fight's combat state is new in each fight: the stamp, the ratio, the
  confidence modifier and the weigh's timer (+0x20C, the first length drawn from 0 to 7.5 s) start again. In step
  6's M2 a hurt ganger fled, his fight ended when he had no target left, and 14 s later a new fight sent him back
  to where he had last seen the player, unweighed.
- The hook (`RatioGateHook`): the call at 0x9A10A2, patched only while the bytes from 0x9A1099 to 0x9A10B7 (the
  call's target apart) and the double 120 are as read. The engine's function runs first; when its value shuts the
  gate and a key opens it for this man, the plugin returns 0 (as if he had just been hit). The man is the state's
  +0x1C4 (his controller) +0xBC (0x97AE90), taken only when his own controller holds this state.
- `[Squad] bWeighOnSight = 1`: the gate is open for every man.
- `[Squad] bFledRemember = 1` (`fFledMemory`, 300 s, cut to 0.1 to 3600): at each group update the plugin notes
  every member with the Flee goal (`SquadFledWalk`; 32 men by ref id, behind the squad lock; with `bLog` too).
  For a man seen fleeing within `fFledMemory` seconds the gate is open; when he first shows up with another combat
  state (a later fight) the length of his weigh's timer (+0x210) is set to 0, so the state's next update weighs
  him. A load clears the list (temporary ref ids are used again).
- `[Squad] bLog = 1`: two columns after version 24's 38, `hurt` (seconds since the stamp on the game's clock; -1
  for no hit in this fight) and `fled` (seconds since the plugin last saw the man fleeing; -1 never). Lines:
  "squad weigh: the gate is opened for <ref> at frame ... (on sight | last seen fleeing N s ago; nobody has hit
  him in this fight | his last hit N s ago)" (300 at most), "squad weigh: <ref>, last seen fleeing N s ago, is in
  a new fight (state ...): his first weigh is made due" (300), and every 10 s "clock: t <log's seconds> = unix ms
  <PC> = PC <local time> local (read within ... ms)". At load "squad weigh: the ratio gate's call installed"; at
  a load "the memory of men who fled is cleared (N entries)"; at exit the count of opened gates and made-due
  weighs. The settings line "settings: weigh on sight ..., men who fled stay weighed ... (for N s ...)".
- Tools: `tools/capture_clip.py` writes `<base>.clock.json` (the PC time at ffmpeg's start and when the first
  bytes reach the file: the first frame was taken at or before it); `tools/wc_f3.py` notes it after each take and
  the PC time round each timed console line; `tools/wc_f3_squad.py` reads `hurt` and `fled`.
- Faults: an exception in the gate or the walk is a squad fault, as in versions 21 to 24; after three the hook
  returns the engine's value.
- Tests. Host: the three keys and their built-in values, the cut of `fFledMemory`, an INI of version 24, the
  shipped INI; the gate at 0, 119.9, 120 s, after no hit and for a value that is not a number; `hurt`; the list
  (noted, renewed, remembered 65 s later and at 300 s but not at 300.1 s, a later fight, ref id 0, a full list
  gives up the man seen fleeing longest ago); M2's return weighed: alone and hurt 0.06 under his 0.598, with
  three healthy allies 1.12. Stub, through the DLL and the game's own bytes round the call (entered through a
  thunk; the two ends return weighed or not): keys off (not hit, hit 50 s and 121 s ago), `bWeighOnSight`, a
  state its man's controller does not hold, `bFledRemember` before and after a man takes the Flee goal, his later
  fight (made due once, weighed; his old state not), the others' timers untouched, the two columns, the memory
  running out, the clock line, the load lines, the list cleared by a load. 1,617 checks (703 host, 914 stub), 0
  failures (`build/build25.log`). The first run failed three checks, all of the test's own making: a count that
  missed the man's first line, and (two checks) a 2.1 s `Sleep` that put the stub's fixed frame schedule behind, so the next 90
  frames ran at once and the INI was not read again; frames in place of the sleep.
- The DLL: 307,712 bytes, SHA-256 starts 33202C20D73BEA1D. Version 24 stays as `build/prev/NVCombat.v24.dll`
  (302,080 bytes, SHA-256 starts 3B165603F4BB071C).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "Version 25, the design", step 7): install the DLL
  without `--ini`; the keys by that step.

## Version 26 (2026-12-02): where a man flees, his home, `fHelpless`, the rally, the +0x264 probe

Decided in `docs/feature-plan.md`, F3, "After step 7b", item 4 (a to g); the facts read in the exe's image the same
day (`engine.h`, "The flight place" and "An actor's start"; the plan's "Version 26, built"). With `[Squad]
bFleeHome`, `fHelpless`, `bRally` and `bLog` at 0 or missing, version 26 does what version 25 does. Built and
checked outside the game on 2026-12-02; not run in the game.

What changes in the game: with `bLog` the log names, for every flight, the place the engine chose. With
`bFleeHome` a man who would run off in any direction runs to his home instead; with `fHelpless` a man far weaker
than the side he fights runs home first. With `bRally` a man who reached his place and is left alone there takes
up the fight from it for a while.

- The engine's part. 0x99EBE0 (thiscall: the combat state, a path object, the place, a type; it answers 1 on
  every way out) tries, in this order: an ally who is not fighting (0x997400 writes his point, space and
  reference, then a radius), a door out of the cell (not for type 10: the far side's point and its cell), cover
  (only with a path object), the state's destination (+0xC4: a reference or a point), and else nothing (flag 1 in
  the place, 0x99F455). The door is tried when the time since the state's +0xE0 is above
  fCombatFleeUseDoorRestrictTime; while the state's byte +0xD8 (the squad log's `fst`) is 0, each call first rolls
  with fCombatFleeInitialDoorRestrictChance and, when the roll wins, sets +0xE0 to now, which keeps the door shut for
  that time. Two calls: 0x99B1C9 in FindCombatLocation (types 10 and 12; a
  place without a space then gets the man's, and a point must pass the path test 0x9A02A0 or the location fails)
  and 0x97E90D in the controller's direct flee (type 12, no path object; flag 1 picks a procedure without a place,
  else one that goes to the place).
- The hooks (`FleeFindHook`, `FleeDirectHook`, both through `FleePlaceAt`): each call patched only while the bytes
  round it (the call's target apart) and the function's way out with no place are as read. They act only while
  `bLog`, `bFleeHome`, `fHelpless` or `bRally` is on. The engine's function runs first; the plugin reads its answer
  from the place before and after the call (`sq::FleeBranchOf`): nothing when flag 1 is new, the destination when
  its reference or point is there, an ally for another reference, else a door or cover by the place's space
  against the man's.
- His home: the actor's start, the point at +0x160 and the space at +0x170 (the interior cell or the worldspace; 0
  for none), as the game's reader 0x87F920 gives them, read only while that reader starts with the bytes read. A
  reference from the master file has its editor place there; a reference made in the game (placeatme) the place
  where it was made, so the lab's men have a home too. It is usable (`sq::HomeCheck`) when it lies in his space,
  at least `fHomeMinFromTarget` units from his target, farther from the target than he is, and at most
  `fHomeMaxDistance` units from him; without a target in his space only the space and the distance from him count.
- `[Squad] bFleeHome = 1` (`fHomeMinFromTarget` 1000, cut to 0 to 50000; `fHomeMaxDistance` 8000, 0 to 100000):
  where the engine found nothing, the place becomes the one that came in, with his start's point and space. After
  FindCombatLocation's call the path test decides: with no path the man gets no location and fights on.
- `[Squad] fHelpless` (0 = off, cut to 0 to 1; 0.5 is the value meant): a man whose ratio is under this share of
  his threshold (the squad log's `ratio` and `thr`) gets his usable home in place of an ally, a door, cover or
  nothing. A destination stays.
- `[Squad] bRally = 1` (`fRallyArrive` 300 units, 10 to 5000; `fRallyQuiet` 4 s, 0 to 120; `fRallyTime` 25 s, 0.5
  to 600; `iRallyMax` 2, 0 to 4): at each group update a man with the Flee goal starts a rally when he is in the
  fight of his last flight place, within `fRallyArrive` units of it in his space (an ally's or a destination's
  reference is read again where it stands now), not hit for `fRallyQuiet` seconds (or not at all in this fight),
  and has had fewer than `iRallyMax` rallies within `fFledMemory` seconds. Then his weigh is made due, and for
  `fRallyTime` seconds the ratio gate (version 25's call) answers 1000 s for him, so the engine leaves his ratio at
  100 and he is not outmatched. A hit that damages him (a new stamp) ends the hold at once; the next group update
  ends the rally and makes his weigh due. The time running out and another fight end it too. Whether the engine
  ends a running flight when the man is no longer outmatched is not read: step 8 shows it.
- `[Squad] bLog = 1`: three columns after version 25's 40: `fplace` (the branch of his last flight place: -1 none,
  0 nothing, 1 ally, 2 door, 3 cover, 4 destination, 5 home, 6 home first, 7 unread) and its point `fpx`, `fpy`.
  Lines: "squad flight: <ref> (type N, FindCombatLocation | the direct flee) at frame ...: the engine's answer
  <branch> [<ref>] [at (x, y, z) in <space>, N from him, N from his target]; his home <place>: <usable | the
  refusal>; ratio R against T [(helpless)]; the place he gets: the engine's | his home (bFleeHome | fHelpless)".
  The same answer in the same fight within 2 s writes no line; the next line counts them (600 lines at most).
  "squad rally: <ref> reached his flight place (<branch>[, followed], N units from it; not hit for N s) ...", "squad
  rally: <ref>'s rally ends ... a hit damaged him; his weigh is made due | its time is over | his fight is another
  one" and "squad rally: the gate answers 1000 s for <ref> ..." (300 lines each). The "clock:" line ends with "the
  player's cell <id> interior" or "cell <id> exterior, worldspace <id>". At load "squad flight: the flight place
  in FindCombatLocation installed, in the direct flee installed" and "squad flight: the actor's start reader is as
  read"; at a load "the flight places and rallies are cleared (N entries)"; at exit the counts of answers, homes
  given and rallies. The settings line "settings: flight home ..., home first under ..., rally ...".
- The keys are read again while the game runs, like every key (the INI's write time, twice a second), so a take
  can switch them without a restart.
- Faults: an exception while the plugin reads or changes the place is a squad fault; the engine's answer stands.
  After three the hooks call the engine's function only.
- `tools/fnv_proc264.py once [--out FILE.jsonl] [--label TEXT] [--all]` (item g): read-only, it walks the
  engine's map of references ([0x011C95C8] + 0x78, the map the ally search walks), takes each actor with a high
  process, walks his list at +0x264 and reports every entry that is not a form pointer, with the actor, his base,
  his cell and whether the value is the ref id of a loaded reference. Checked against a fake memory only; its first
  run in the game is step 8's.
- Tests. Host: the nine keys, their built-in values and cuts, an INI of version 25, the shipped INI; the branch
  read from the place before and after (each branch, a path object missing, type 10, no change); the home and its
  five refusals, without a target too; `fHelpless` with R3's gangers' ratios and thresholds; the plugin's answer
  for each branch; the flight table (a full table gives up the oldest answer); the rally's start (each condition),
  the starts it keeps, its three ends, the gate's 1000 s. Stub, through the DLL, the game's bytes round both calls
  and a stand-in for 0x99EBE0 that writes the place as each way out does: the install lines; the log alone (the
  engine's answer left, the line, a repeat without a line); `bFleeHome` (nothing becomes his home, an ally stays);
  `fHelpless` (home before an ally at ratio 0.2, the engine's cover at 0.3, a start in another space refused, no
  start); the direct flee's door; the three columns; the settings line; `bRally` (none at a place in another space,
  a start with the weigh made due, the gate at 1000 s, a hit ending it, a second rally, the time running out, no
  third, an ally's place that moved); the clock line's cell; a load clearing the table; no squad fault. 1,682
  checks (735 host, 947 stub), 0 failures (`build/build26.log`).
- The DLL: 320,000 bytes, SHA-256 starts BC5C5AE53B2D878D. Version 25 stays as `build/prev/NVCombat.v25.dll`
  (307,712 bytes, SHA-256 starts 33202C20D73BEA1D; copied from the copy's installed DLL, the same file).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "Step 8, the plan"): install the DLL without `--ini`;
  the keys by that step.

## Version 27 (2026-12-03): the rally's weigh when he stops, `[Squad] bNoPlaceFight`

Decided in `docs/feature-plan.md`, F3, "After step 8", item 9 (a to c); read in the exe's image the same day (the
plan's "Version 27, built"). With `bNoPlaceFight` at 0 or missing, version 27 differs from version 26 only in when a
rally's weigh is made due. Built and checked outside the game on 2026-12-03; not run in the game.

What changes in the game: a man whose rally starts while he still runs to his place is weighed as soon as he stops
there, not about 7 s later. In step 8 he stood at his place with HideFromTarget for those seconds. With
`bNoPlaceFight` a man who should flee but has no place to go does not run off in any direction; he fights on.

- The rally's weigh. The state's update (0x998A50) calls the renewal 0x9A1060 when the weigh's timer (+0x20C) is
  over, then starts the timer again with `fCombatThreatRatioUpdateTime`, 7.5 s (0x998DEB to 0x998E21). The renewal
  returns at once while the state's byte +0xD8 (`fst`) is 1 (0x9A107D), before the ratio gate. Version 26 set the
  timer's length to 0 only at the rally's start; four of step 8's five rallies started at `fst` 1, so the length
  was spent on a renewal that did nothing and the gate came 7.4 to 9.5 s later, while `fst` had gone to 2 within
  0.8 to 2.0 s. Version 27 (`sq::RallyWeighDue`): at the start, and at each group update while the rally holds, the
  gate has not yet answered for it and `fst` is not 1, the length is set to 0. The gate's answer (`RallyHolds`)
  ends the writes for that rally. The later writes happen only while the gate's call is the plugin's. A hit still
  ends the rally and makes his weigh due.
- `[Squad] bNoPlaceFight = 1` (0 as built). FindCombatLocation (0x99AC20) is the precondition of `CombatActionMove`
  and its kin (their vtables' first entry, 0x97C490, calls it through 0x97BEB0 with the action's location type).
  When 0x99EBE0 answers 0 there, FindCombatLocation takes its own way for a failed place (0x99B459), as when the
  path test fails: it frees the place, stores no place for the type with FLT_MAX and answers 0. That store is a
  cache inside the `CombatPlanner` (+0x20C8), which is made on the stack for each planning pass (0x97FB80,
  0x97DA50) and zeroed by its constructor (0x97E330, through 0x9958B0), so the refusal counts for one pass and
  the next pass asks again. In step 8 type 12 was the Flee goal's and type 10 HideFromTarget's (the goal in the
  man's next CSV row). So the hook answers 0 only in FindCombatLocation, only for type 12, only when the engine's
  function answered and the place he gets is still nothing: no home given, because `bFleeHome` is off or his home
  was refused (`sq::NoPlaceFights`). The place is left as the engine wrote it. Never in the direct flee (0x97E4B0):
  it sets +0xD8 to 1 before it asks (0x97E8EC) and with an answer 0 makes no procedure (0x97E917 jumps past
  0x9801B0), which would leave the man at `fst` 1 with his ratio never renewed. Step 8 saw no call there.
- Not read, Claude's reading: with no plan for Flee in a pass, the planner goes on to the later goals (KillTarget
  and the others). The take shows it: after a "he fights on" line the man's `goal` in the CSV should leave 2.
- `[Squad] bLog = 1`: the rally's start line ends "his weigh is made due" or "his weigh waits until he stops
  running (fst 1)". A new line, once per rally: "squad rally: <ref> stopped running (fst N) at frame F, S s into his
  rally: his weigh is made due" (300 lines). The flight line's end "the place he gets: none, FindCombatLocation is
  told it failed: he fights on (bNoPlaceFight)", and `fplace` 8 in the CSV. The settings line "settings: a flight
  with no place fights on N (FindCombatLocation, type 12)", with a note when the key is on and that call is not the
  plugin's. The exit line adds "N no place (bNoPlaceFight)" and "N of them made due after the start".
- Tests. Host: `RallyWeighDue` (fst 0, 1, 2, before and after the gate's answer), `NoPlaceFights` (the key, the
  site, type 10, no answer, every branch, the plugin's home), the branch name of 8, a new entry's two fields, 8 is
  no place for a rally. Stub (c8), with a model of the state's update as read: a rally that starts at `fst` 1
  writes nothing and says so; an update at `fst` 1 writes nothing; a length of 0 at `fst` 1 is spent on nothing
  (the model); at `fst` 2 the update writes, with one line; a second update writes without a line; the state's
  update then asks the gate (1000 s); no write after it; a hit ends the rally as before. `bNoPlaceFight`: the
  settings line; nothing at type 12 gives 0 with the engine's function run once and the place left, the line,
  `fplace` 8; type 10, the direct flee and an ally give 1; with `bFleeHome` a usable home gives 1 and a refused one
  0; the key off gives 1. No squad fault.
- The stub test itself: built `/O1` (its fake image must start under 0x435DC0, and with `/O2` the test's `.rdata`
  ended at 0x43512A, so the image began at 0x436108); `WaitFrame` no longer catches up with a burst of frames after
  a delay (with `/O1` alone two squad checks failed in two runs: an INI change not read within 45 frames that took
  under the plugin's 0.5 s check; one run also two camera swap checks). The DLL's own build is unchanged.
- 1,713 checks (744 host, 969 stub), 0 failures (`build/build27.log`); the stub test alone once more, 969 and 0
  (`build/stub27_run3.log`).
- The DLL: 321,024 bytes, SHA-256 starts DEA2213B68545AD2. Version 26 stays as `build/prev/NVCombat.v26.dll`
  (320,000 bytes, SHA-256 starts BC5C5AE53B2D878D).
- For the copy (the light lane, `docs/feature-plan.md`, F3, "Version 27, built", item 4): install the DLL without
  `--ini`, so the copy keeps B's keys; `bNoPlaceFight` is added for the take.

## Version 28 (2026-12-03): `[Sight]`, NPC sight by light

Designed in `docs/feature-plan.md`, F8, "The design"; what was built and the two refinements in F8, "Version 28,
built". With `[Sight]` missing, or `bOn` and `bLog` at 0, version 28 does what version 27 does. Built and checked
outside the game on 2026-12-03; not run in the game.

What changes in the game with `bOn` 1: an NPC who sees a lit target outdoors sees it from k times as far as the game
allows, k from `fNightMult` in the dark to `fDayMult` in daylight. A target that is not seen (heard, or behind cover,
or outside the view cone) and a target under a Stealth Boy keep the game's numbers. In pitch dark (light 7 or less)
nothing changes: k times "never" is "never". NPCs look for other NPCs within a larger radius, so NPC fights can start
from farther.

- Hook A, the call 0x8A152D in the pair's detection (0x8A0D10), the only call of the sight formula 0x642ED0 (cdecl,
  25 arguments, `sight::Args`, 0x64 bytes removed by the caller). Patched at load only while the 12 bytes round the
  call (0x8A1529) are as read; chained, so another plugin's hook there stays behind ours. The thunk jumps straight
  to the next owner while `bOn` and `bLog` are 0; otherwise `OnSight` copies the arguments, divides the distance
  (the fifth) by k when `sight::Applies` says so, and calls the next owner with the copy and EBP set to the caller's
  frame (`CallNextSight`). The caller's own argument block is not written.
- Hook B, the four address bytes at 0x8E4771 (`mov ecx, 0x011CD7D8`, `fSneakMaxDistance`, the radius of NPC targets
  in the detection update 0x8E40D0; the code doubles it outdoors). Patched only with A and only while the 15 bytes
  at 0x8E4770 are as read and the call at 0x8E4775 is 0x403E20 (`lea eax, [ecx+4]`). They name the plugin's
  setting object: the setting's vtable and name, and a value that each camera frame sets to the game's value, or with
  `bOn` 1 to it times the larger of `fDayMult` and `fNightMult`, at most `fMaxRange`, never less than the game's
  value. `fSneakMaxDistance` itself is not written: other code reads it (the plan, F8, item 6).
- After all plugins loaded: both places are still the plugin's, and the setting at 0x011CD7D8 is named
  `fSneakMaxDistance` (its name pointer at +8). Until then, and if not, the radius object holds the game's value.
- `[Sight]` keys: `bOn`, `fDayMult` (3), `fNightMult` (2), `iLightDay` (70), `iLightNight` (15), `fMaxRange` (0, no
  limit), `bSneaking` (1), `bInteriors` (0), `bLog`, `iLogEvery` (20). The four values are placeholders until the
  measurement. The settings line "settings: sight N (...)", with a note when a key is on and A is not the plugin's.
- `NVCombat_sight.csv` (`bLog` 1, works with `bOn` 0): `t,frame,from,looker,target,who,dist,k,why,light,seen,los,
  out,inv,per,sneak,sval,sneaking,moving,running,alert,combat,sound,sight,pterm,v`. `from` is the pair's return
  address (who called 0x8A0D10), `looker` and `target` the form IDs read from its frame ([ebp-0x98], [ebp+0xC]),
  `who` 1 the player looks, 2 the player is the target, 0 between NPCs (-1 the frame was not read). `dist` is the
  game's distance; `k` is 1 when not applied, and `why` says why (`sight::Why`: 0 applied, 1 off, 2 not seen, 3 a
  Stealth Boy, 4 indoors, 5 sneaking, 6 beyond `fMaxRange`, 7 k is 1). `sval` is the formula's sneak value, the
  three terms are what the formula wrote, `v` what it returned (above 0: seen). Every row with the player; between
  NPCs the first and then one in `iLogEvery`. One `fwrite` per row; flushed every 0.5 s and at the exit. Every 10 s
  while A does more than pass on, `NVCombat.log` counts the calls, the scaled ones and the rows.
- Three faults in the part ("SIGHT FAULT") switch it off alone: A passes straight through, the radius holds the
  game's value.
- Tests. Host: the argument layout (size 0x64, the offsets of the fields the plugin reads), k at both ends, between,
  with the two lights equal and reversed; every `Applies` case; `RadiusValue` (off, on, the larger k, capped, never
  under the game's); the sneak value; the NPC rows; the INI keys. A model of the formula (`engine_model.h`,
  `SightV`) gives the design's ranges (3,308 units at light 100, about 2,860 at 70, 783 at 15, never at 7, half
  indoors), and with the scale k times them; a target that is heard and not seen keeps the game's value and terms.
  Stub: the five places' bytes, both patched at load and nothing else round them changed; with no section the
  formula gets the game's call (stack, EBP, return address); with `bOn` the scaled distance for light 100, 40 and 5,
  the game's for not seen, a Stealth Boy and indoors, `bSneaking`, `fMaxRange`; the radius times 4, following the
  game's setting within a frame, capped at 8000; the log with `bOn` 0 (two player rows, three of seven NPC rows,
  every column of one row, the terms and the value); three faults switch the part off and nothing else.
- 1,800 checks (789 host, 1,011 stub), 0 failures (`build/build28.log`). The host test's two new INI readers are
  `static` (an `Ini` is 27 KB; on main's stack the first run ended in a stack overflow, 0xC00000FD).
- The DLL: 328,704 bytes, SHA-256 starts 4B5B9A2DED941227. Version 27 stays as `build/prev/NVCombat.v27.dll`
  (321,024 bytes, DEA2213B68545AD2).
- Installed in the copy on 2026-12-03 without `--ini`; the copy's INI got a `[Sight]` section with `bOn` 0 and
  `bLog` 1 for the measurement (`docs/feature-plan.md`, F8, "Version 28, built").

## Version 29 (2026-12-03): `[Sight] bPlayerLooks`, the start values

Decided in `docs/feature-plan.md`, F8, "After measurement session 1"; built as in F8, "Version 29, built". With
`bOn` 0, version 29 does what version 28 does.

The measurement found a third caller of the pair's detection: 0x96C5B6 (the log's `from` 0096C5BB), the player's
own look at each NPC, whose value the game compares with `fPlayerDetectActorValue` (-30). Version 28 scaled every
caller, so with `bOn` 1 the player would have "detected" NPCs k times farther, which from the setting's name is
when an enemy's mark shows on the compass. Not asked for, so now left out.

- `bPlayerLooks` (0): when the looker is the player, the scale is not applied (`why` 8). A looker that cannot be
  read from the pair's frame may be the player, so it is not scaled either while the key is 0 (with 0x8A0D10 not as
  read, nothing is scaled; the load line says so). With 1, version 28's rule.
- The frame is read once per call, before the rule (`SightFrameRead`, `SightPairRead`), and the log's row uses that
  read. A fault there counts as a sight fault; three switch the part off as before.
- `fDayMult` is 5 as built (was the placeholder 3). The other three values stay (2, 70, 15). The settings line
  ends its sight part with "the player's own look too" or "not".
- The model of the formula in the tests keeps the exe's exponent (2) for version 28's checks; new checks use the
  copy's (5, set by Sweet Dynamic Detection System at each load) and reproduce two of session 1's rows exactly.
- Tests. Host: who looks (an NPC pair applied; the player's look and an unread looker not, both applied with the
  key; `bOn` 0 first; not seen first with the key), the key read and the built-in values, session 1's NPC pair at
  148.6 units (sight 123.84, Perception 25.65, v 114) and the sneaking player at 1,399.6 units with the run flag (v
  -8), the game's range at exponent 5 (1,473 units at light 78, Perception 6) and k times it at light 78 and 15.
  Stub: the player's look keeps the game's distance and value, an NPC pair is scaled, with `bPlayerLooks` 1 the
  player's look is scaled, the settings line; a frame that cannot be read is no longer scaled.
- 1,816 checks (801 host, 1,015 stub), 0 failures (`build/build29.log`).
- The DLL: 329,216 bytes, SHA-256 starts C53B6F0B8E172344. Version 28 stays as `build/prev/NVCombat.v28.dll`
  (328,704 bytes, 4B5B9A2DED941227).
- Installed in the copy on 2026-12-03 at 13:20 without `--ini`; the copy's `[Sight]` set by hand to `fDayMult` 5 and
  `bPlayerLooks` 0, `bOn` 0 and `bLog` 1 kept.

## Version 30 (2026-12-03): `[F10]`, the flight decision; `[Squad] bScriptFight`

Designed in `docs/feature-plan.md`, F10, "The design", "The design, changed" and "The roster, step 2, done"; what
was built, read and chosen in F10, "Version 30, built". With `[F10]` missing, or `bOn` and `bLog` at 0, and
`bScriptFight` 0, version 30 does what version 29 does, with one exception: a rally can now start at a cover place
(below). Built and checked outside the game on 2026-12-03; not run in the game.

What changes in the game with `bOn` 1: the game makes a man flee by one test, his side's strength over his enemies'
against a threshold from his confidence. The plugin now answers that test for every NPC and creature it has a
doctrine for, from what the man knows: the enemies he has detected, his error in judging them, weapons' reach
against distance, the allies near him, his health and his kind's nerve. The player's group keeps the game's test.

- The ratio test 0x9A1380 is not changed. Its three calls are: 0x9AAC17 in the planner's world state (Flee needs
  its 1), 0x97E745 in the combat of men not in high process (a 1 starts the direct flee), 0x999082 at the end of
  the state's update. Each is patched at load only while the bytes round it are as read and the test starts as
  read, and chained like the other squad calls; "after all plugins loaded" now counts 9 squad calls. A call runs
  the engine's test first. With `bOn` 1 the answer is the man's verdict when he has one for this combat state that
  is not older than `fFresh`; else the engine's. A verdict to give way is not given to a man whose controller has
  no target (the engine's own test answers 0 then).
- The verdicts are made in the group's update (version 21's hook; `F10Walk`, `F10Judge`), for each member every
  `fInterval`, and kept in a table of 96 men behind the squad's lock. The calls only read the table. Everything
  from the game is read before the lock is taken. A group with the player in it is left out.
- The rules are plain functions in `src/f10_math.h` (`Judge`, `Decide`, `ConfRules`, `ModeFor`, the draws, the
  man's record, the orders); the INI's `[F10]` comment says them in plain words.
- The doctrines: `NVCombat_F10.txt`, installed beside the INI (94 kinds, 7,135 bases, 48 classes, 4 creature
  types; made by `python tools/f10_table.py` from `reference/wildcard/f10/roster/`). Lines: `K` a kind (name,
  mode, judgement, nerve, recover), `D` the two fallback kinds, `B` a base (plugin, form ID, kind, flags: `3` a
  Foolhardy value read as Brave, `n` a named line, `g` guarded), `C` a class, `T` a creature type. It is read once,
  after the DataHandler (0x11C3F2C) lists the loaded plugins: at "all plugins loaded", or after the next load when
  the list is still empty then. Plugin names become load indexes there; a base of a plugin that is not loaded is
  counted and left out. Without the table F10 judges no one.
- A man's kind: his placed base when it has a named line, else the entry his leveled list picked, else the placed
  base, else the base he has now, else his class (NPC) or creature type, else the fallback. The placed base and
  the picked entry come from ExtraLeveledCreature (0x2E) in his extra list.
- His confidence is read when he is judged (the actor value's current number, which scripts change) beside his base
  form's own. A value above 4 is 4. A 4 on a base marked `3` is read as 3 only while it equals the form's own. A 0
  that the form does not have (a script set it) gives way at once, in every mode. The engine's raise for a fleeing
  man (state +0xC9 above +0xC8) is added.
- Modes. full: gives way while his odds are under his nerve, and comes back at `fRegain` times it. reposition (a
  kind's mode, and every man with confidence 4): never gives way; hurt under his kind's `recover` share with a
  known enemy who reaches him, the test answers 1 and the plugin steers the engine's flight: the door is shut
  (state +0xE0 set to the game's clock), no home is given, and only cover or an ally within `fRepositionMax` is
  taken. Any other answer is refused (FindCombatLocation is told the place failed) and he fights on. At his place
  the rally starts at once, with or without `bRally`. One per `fRepositionWait` (a refused one starts the wait
  too; one that never arrives ends after it), and `iRallyMax` within `fFledMemory`. A man not in high process gets
  "fight" in this mode. none: always fights.
- Overrides, in this order: a script-set 0 gives way; a rally that holds gives "fight"; a fight a script started
  (`bScriptFight`) gives "fight".
- `[Squad] bScriptFight` (0): the plugin replaces StartCombat's execute in xNVSE's command table (interface 3,
  opcode 0x1016; only while the entry is named StartCombat and holds code) and chains to what was there. An order
  on an NPC or creature whose controller gets a new combat state makes that fight the script's; without a state
  yet, his first new one within 10 s. Until the first hit that damages him after the order, F10 answers "fight"
  for him and the ratio gate is left to the engine (`bWeighOnSight` and `bFledRemember` do not open it). 16 orders
  are kept. The entry is checked again after each load.
- `[F10]` keys: `bOn`, `bLog`; `fInterval` (1), `fFresh` (3), `fMemory` (20), `iKnownLevel` (2), `fMeleeReach`
  (250), `fRepositionMax` (1500), `fRepositionWait` (30); `fErrorMax` (0.7), `fJudgePerception` (0.05),
  `fJudgeIntelligence` (0.05), `fJudgeLevel` (0.01), `fReachFloor` (0.5), `fRememberWeight` (0.7), `fAllyNear`
  (1000), `fAllyFar` (3000), `fConf0` to `fConf4` (2, 1.4, 1, 0.7, 0.4), `fHurt` (1), `fNerveSpread` (0.2),
  `fRegain` (1.5). All are start values. The INI reader holds 256 keys now (192 before).
- With `bOn`, `bWeighOnSight` and `bFledRemember` decide nothing for a man F10 has a verdict for, and `fHelpless`
  reads F10's odds and nerve.
- `bLog` 1 (works with `bOn` 0: the verdicts are made and written down, the engine's test still answers). It opens
  `NVCombat_squad.csv` like `[Squad] bLog` and adds eleven columns at the end (54 in all): `f10` (-1 none, 0
  fight, 1 give way, 2 reposition), `fown`, `fest`, `ftrue`, `fknown`, `ftgt`, `fR`, `fthr`, `fJ`, `fkind`, `fh`.
  `NVCombat.log`: "f10: <ref> (<kind>, <mode> via <source>; confidence ...) at frame N: <before> -> <after>
  (<why>): R = own / estimate (true; known, remembered, reach him), threshold, J, health, process, repositions" at
  each change of a man's verdict or its reason; "f10 reposition:" when one is taken or refused; "script fight:"
  for each order and binding; every 10 s "f10 test:" with the count of answers at the three calls, how many were
  F10's and how many of those unlike the engine's. The exit line "f10: N verdicts made, ...".
- The rally at a cover place. The engine's cover answer has no space at the plugin's call (FindCombatLocation
  gives it the man's space after the call, 0x99B520). Until version 29 the flight record kept that null, and the
  rally's arrival check needs the man's space to be the place's, so no rally started at cover. Version 30 records
  the man's own space for such a place. This changes `[Squad] bRally` too: a man who flees to cover can now rally
  there.
- F10 is part of the squad part: three faults ("SQUAD FAULT") switch it off with `[Squad]`, and the calls pass
  through.
- Tests. Host (`TestF10`): the table's parser with faulty lines, the key's order, the confidence rules, the
  draws' statistics over 20,000 men, a Ranger and a Jackal at the same odds (the Jackal gives way about 23 % of
  the time at 1.5 times his nerve, the Ranger never), nerve, reach, allies, memory and the carry after a flight,
  the hold, the modes, the overrides, the reposition's counts, the orders, the `[F10]` keys and the shipped INI.
  Stub (`TestF10Stub`): the three calls patched and owned by the game before; the table waiting for the
  DataHandler and read at the first load, with its counts; with no section the engine's answer and nothing read;
  with `bLog` alone the verdict lines of a Ranger (placed base), a Jackal (picked entry, 4 read as 3, not in high
  process) and a robot (creature type, mode none), the eleven columns, and the engine's answer still given; with
  `bOn` the verdict at each call, the hold, a rejected target, a remembered enemy, `fFresh`, `fMemory` 0; a
  reposition refused at a door and taken at cover, its wait, and the rally at the cover; StartCombat with the same
  state, a new state and no state, the gate left to the engine, the hit that ends it; the calls answered on a
  second thread while the group's update makes verdicts; a load clears the records.
- The stub test is two files since this version. `test_stub.exe` (`test/test_stub_host.cpp`) holds only the fake
  game image and is linked at the game's base; `test_stub_body.dll` (`test/test_stub.cpp`) holds the test. As one
  exe the test's own code lay in the game's low addresses, with 1.4 KB left to grow, and version 30 calls a game
  function at 0x00410220, inside that code. The fake image now runs from 0x00403020 to 0x01303020.
- Every `Ini` in the host test is `static` now: with 256 keys an `Ini` is 36.9 KB, and the 35 of them on `main`'s
  stack ended the test in a stack overflow (0xC00000FD) before its first line.
- 1,976 checks (903 host, 1,073 stub), 0 failures (`build/build30.log`).
- The DLL: 371,712 bytes, SHA-256 starts 91162BE990E0B791. Version 29 stays as `build/prev/NVCombat.v29.dll`
  (329,216 bytes, C53B6F0B8E172344).
- Installed in the copy on 2026-12-03 at 20:01 without `--ini`: the DLL and `NVCombat_F10.txt`. The copy's INI got
  `[Squad] bScriptFight` 0 and an `[F10]` section with `bOn` 0, `bLog` 1 and the values as built
  (`tools/nvc_ini.py`).

## Version 31 (2026-12-04): `[Rumble]`, the pad's rumble by kind

Designed in `docs/feature-plan.md`, F6, "Rumble, read and designed"; built as in its "Version 31, to build". With
`[Rumble]` missing, or `bOn` and `bLog` at 0, version 31 patches nothing that version 30 does not. Built and checked
outside the game on 2026-12-04; not run in the game, not installed.

The game makes every rumble through one function, 0xA255B0 (thiscall on the input object; left, right, ms, three
more, force; `ret 0x1C`). It plays one rumble at a time, and the game's `bGamePadRumble` decides whether any reaches
the pad (JIP LN sends nothing while it is 0). Version 31 sorts each call by its caller and scales or drops it.

- The hook: at the first read of the INI with `bOn` or `bLog` at 1 (at load when the INI says so), the function's
  first nine bytes must be `55 8B EC 83 EC 74 89 4D E8`. Then its first six become `E9 <rel32> 90`, a jump to
  `RumbleHook`; `RumbleOriginal` runs the six bytes (push ebp; mov ebp, esp; sub esp, 0x74) and jumps to
  0xA255B6. Bytes not as read: the line "[Rumble] does nothing: ... NOT patched", and the next read of a changed
  INI tries again. The 13 call places (`src/rumble_math.h`, `kCallSites`) are checked at each try: one that is not
  `E8` to 0xA255B0 gets a note, and its calls count as other. After all plugins have loaded the entry is checked
  again ("the rumble function's entry still jumps to NVCombat", or "is NOT the plugin's; [Rumble] does nothing").
- `RumbleHook` is naked: with the part off it jumps straight to `RumbleOriginal`. Else it keeps ECX and calls
  `OnRumble` with the caller's stack: [0] the return address, [1] and [2] the strengths, [3] the time, [7] force.
  The kind comes from the return address (`rumble::PlaceOf`, each place's address plus 5). `rumble::Apply`: with
  `bOn` 0 the call passes; else a key of 0 (or below 0, or not a number) drops it, and any other key multiplies
  both strengths, a product above 1 being 1. A scaled call gets its two new strengths written into the caller's
  stack slots; a dropped one returns with `ret 0x1C`, so the game's function does not run and a dropped rumble
  cannot block a wanted one. Nothing else on the stack or in ECX changes.
- Kinds and keys (built in): `fStruck` 1 (0x89CF2E), `fPain` 1 (0x8A7F06; a fall with damage comes here),
  `fBlock` 1 (0x89C72D), `fShake` 1 (0x8D1B22), `fMeleeHit` 1 (0x89CFCE, 0x89D040, 0x89D0AA), `fHitBlocked` 1
  (0x89C7AD), `fLockpick` 1 (0x78F571, 0x78FC36), `fFire` 0 (0x52412F, 0x52416F), `fScript` 0 (0x5DB19C, the
  script command `SetRumble`), `fOther` 0 (every other caller: a plugin's own call, such as Stewie's Pip-Boy
  tabs). The INI reads a key between 0 and 10. `bOn` and `bLog` are 0 as built.
- `bLog` 1 (works with `bOn` 0: every call passes and is written down): one line per call, "rumble: <kind> from
  <return address>, left, right, <ms> ms, forced <0 or 1>: passed", "scaled to <l> <r>" or "dropped", for the first
  400 calls, then one line that the cap is reached. The exit line counts every call the hook saw: "rumble: N calls
  (by kind: passed, scaled, dropped): struck p s d, ...; M of them without a line".
- The settings line "settings: rumble <bOn>, rumble log <bLog> (...)" with the ten keys. After five plugin faults
  the hook passes everything on.
- The install writes six bytes of code while the game runs when the INI is changed during play. At load (the take's
  way, the INI set before the game starts) no other thread runs the function yet.
- Not in it: no game setting, record or plugin slot changed; no rumble of the plugin's own.
- Tests. Host (`TestRumble`): each of the 13 return addresses gives its kind and place, and one byte off on either
  side gives other; each kind's key at 0, 0.5, 1 and 3 (dropped; scaled 0.375 and 0.25; passed; cut to 1); a
  negative key and one that is not a number drop; `bOn` 0 passes whatever the key; the built-in values; the keys
  read and cut to 0 and 10; the shipped INI has `[Rumble]` with `bOn` 0, `bLog` 0 and the keys as built, within the
  reader's 256 keys, and no design note. Stub: the function's nine bytes as read in the fake image with a stub
  behind them, all call places but 0x78FC36 as `call 0xA255B0; ret`, and a place no kind names. With no section:
  nothing patched, a call arrives with its seven arguments, ECX and ESP as they came, no rumble line at load. One
  entry byte changed with `bOn` 1: not patched and the line says so. As read: patched (a jump out of the game's code
  and a no-op, the rest unchanged), 12 of 13 places and the note on 0x78FC36 at each try. Then: struck at 0.5
  arrives with 0.375 and 0.375 and the other five arguments; pain at 0 does not arrive and ESP is where the caller
  expects it; melee hit at 1 arrives unchanged; shake at 3 is cut to 1; fire and the unnamed place are dropped;
  0x78FC36 made a call after the patch counts as other and is dropped; the other lock pick place passes. `bOn` 0
  and `bLog` 1: pain at 0 passes and is logged as forced; 400 struck calls pass, the cap's line comes once. Both 0:
  a struck call at 0 passes and no line is written. The lines and the exit line's counts (409 calls) are checked
  word for word.
- 2,091 checks (994 host, 1,097 stub), 0 failures (`build/build31.log`).
- The DLL: 375,808 bytes, SHA-256 starts 306B68FEEF4EC90F. Version 30 stays as `build/prev/NVCombat.v30.dll`
  (371,712 bytes, 91162BE990E0B791).

## Version 32 (2026-12-04): the death rumble

Designed in `docs/feature-plan.md`, F6, "The death rumble, read and designed"; built as in its "Version 32, to build".
With `fDeath` missing or 0, version 32 does nothing that version 31 does not. Built and checked outside the game on
2026-12-04; not run in the game, not installed.

The engine asks for no rumble when the player dies: the pain function returns before its rumble call for an actor
whose life state is 1, 2 or 6, and a fall or a hit that kills sets that state first. So the plugin makes this rumble
itself.

- `[Rumble]` gets `fDeath` (both motors' strength, read between 0 and 1; 0 is no death rumble; 0 as built) and
  `fDeathTime` (seconds, read between 0.1 and 2; 0.8 as built). The cap of 2 s: whether the rumble timers run in the
  reload's loading screen was not read.
- `DeathFrame`, once per camera frame right after `ReadSnap`: `rumble::DeathWatch` keeps the last frame's life state
  (`s.life`, actor +0x108). A death is due in the frame in which the state is 1 or 2 after a frame in which it was
  neither (`rumble::DeathDue`). The first frame after the plugin's start, and the first after a frame without a valid
  player (no player pointer, or `s.vtblOk` false), only note the state.
- When a death is due, `bOn` is 1, `fDeath` is above 0, the plugin is not disabled and the rumble function's entry is
  the plugin's (`g_rumbleHookOk`): the pointer at 0x11F35CC (`engine.h`, `kInputObjectPtr`) is read, and if it is not
  null the plugin calls `RumbleOriginal` with ECX that object and the seven arguments `fDeath`, `fDeath`, the ms, 0, 0,
  0, 1 (forced), pushed as 32-bit values as the script command does. `RumbleOriginal` is the plugin's way past its own
  hook, so the call is not sorted as `other` and dropped. Forced, because a rumble the killing hit started would block
  an unforced one.
- With `bOn` and `bLog` both 0 the death is not counted or written, as the rest of `[Rumble]` is off then.
- The thread: the camera frame runs on the thread the plugin calls the main thread (`g_mainThread`, set in
  `BeginFrame`). That this is the thread that runs the rumble timers (0xA257C0, from the main loop) was not read
  in this session; the install's check shows whether the death rumbles.
- `bLog` 1: one line per death, "rumble: death, left 0.600, right 0.600, 1500 ms: sent", or "rumble: death (life state
  1): not sent, <why>" (bOn is 0; fDeath is 0; the plugin is disabled after five faults; the rumble function's entry is
  not the plugin's; no input object). These lines are not under the 400-line cap. The exit line ends with "death: N
  sent, M not sent", and is written when there were deaths even without other calls.
- The settings line ends with "death <strength> for <ms> ms".
- Tests. Host (`TestDeathRumble`): every pair of the states 0 to 6 (the 10 pairs from 0, 3, 4, 5 or 6 to 1 or 2 are
  due); the watch over frames (the first frame, a frame without a player, the state staying 1 or 2, 2 to 0 to 2);
  `fDeath` at 0, 0.5, 1, 3, below 0 and not a number; `fDeathTime` at 0, 0.1, 0.8, 2, 5 and not a number (100, 100,
  800, 2000, 2000 and 800 ms); the keys read and held to their ranges; the shipped INI has both keys (0 and 0.8)
  within the reader's 256 keys. Stub: the input object's pointer set to a fake object. With the entry not patched (the
  version 31 part's changed byte) a death sends nothing and the line says why. With the entry patched, `bOn` 1,
  `fDeath` 0.6, `fDeathTime` 1.5 and `fOther` 0: one call at 0 to 1 and one at 0 to 2, each arriving with 0.6, 0.6,
  1500, 0, 0, 0, 1 and ECX the fake object; none while the state stays 1 or 2, at 1 to 2, 2 to 0, 0 to 4 or 0 to 6;
  none in the first frame after a frame whose player's vtable is not the player's, nor after a frame without a player;
  none with `fDeath` 0, with `bOn` 0, with a null input object, or with `bOn` and `bLog` 0; `fDeath` 3 and
  `fDeathTime` 5 arrive as 1 and 2000 ms with no line under `bLog` 0. The lines, the exit line (4 sent, 4 not sent)
  and no plugin fault are checked word for word. `test_stub.cpp` also checks "NVCombat 32".
- 2,133 checks (1,015 host, 1,118 stub), 0 failures (`build/build32.log`).
- The DLL: 377,344 bytes, SHA-256 starts 245F9E9684B612BD, staged in `dist/NVCombat`. Version 31 kept as
  `build/prev/NVCombat.v31.dll` (375,808 bytes, 306B68FEEF4EC90F).

## Version 33 (2026-12-04): F10's fight wishes

Designed in `docs/feature-plan.md`, F10, "The fight wishes, designed"; built as in its "Version 33, to build". With
the eight new keys missing or at their values as built, version 33 does what version 32 does. Built and checked
outside the game on 2026-12-04; installed in the copy, not run in the game.

What changes in the game, with `[F10] bOn` 1 and the keys at the design's start values: a man counts the target the
game sends him against as known once his group has detected it; men flee only when clearly outmatched; a man who
loses an even fight does not leave it for his wounds; a man who gave way stays away until the odds really change;
and at the start of a fight a man with a gun takes a position before he fires.

- `iKnownValue` (0 to 100; 0 as built, 1 the start value). In the user's play F10 never knew the player (`fknown` 0
  in every convict row), so nobody could flee. Now a target is known now when his own detection level is
  `iKnownLevel` or more (as before), or when it is his controller's target (state +0x1C4, controller +0xC0) and the
  state's detection value (+0x6C, the group's value the engine sends him to attack on) is `iKnownValue` or more.
  The detection level is asked only for men in high process, as before.
- `fNerveScale` (0.05 to 4; 1 as built, 0.4 the start value) multiplies every threshold.
- `fOwnHealth` (0 to 1; 1 as built, 0 the start value): his own strength (the state's +0xD0, which falls with his
  health share h) is multiplied by (1 - `fOwnHealth` x (1 - h)) / max(h, 0.05), so at 0 he counts himself at full
  health. At 1 the factor is 1 at any h, so the engine's value stands as in version 32 (the formula alone would
  differ under h 0.05). Allies and enemies count at their current health as before. `fHurt` is unchanged (1 as
  built, 0 the start value).
- `bFledHolds` (0 as built, 1 the start value), for a man in mode full whose verdict "give way (the odds)" stands:
  every enemy he knows or remembers counts whole (no reach share, no `fRememberWeight`), so running away does not
  raise his odds; an enemy he detected in this fight is remembered for `[Squad] fFledMemory`, not `fMemory`; a running
  rally does not override his verdict; and with `bOn` the rally walk starts no rally for a man whose fresh record has
  mode full. Reposition mode and men F10 does not judge keep their rallies.
- `bFireHold` (0 as built, 1 the start value), `fFireHoldTime` (6 s), `fFireHoldNear` (700 units), `fFireHoldCost`
  (2). At his first verdict of a fight with a known enemy, a man in mode full or reposition who has not been damaged
  in this fight (state +0xA0 still -FLT_MAX) and whose nearest known enemy is beyond `fFireHoldNear` starts a hold of
  `fFireHoldTime` x (0.5 + J) seconds. It is decided once per fight; mode none never holds. It is over for the fight
  when its time is up, a hit damages him, or the nearest known enemy comes within `fFireHoldNear`; each verdict
  checks that. The hold is made with `bLog` alone too, but only acts with `bOn`.
- The two cost calls (`engine.h`, "The fire hold"): 0x97AE5F in the plain ranged attack's cost and 0x97C392 in the
  move with fire's cost, both calls of the base cost 0x979E40 (thiscall (action; controller, x) -> float, ret 8).
  Each is patched with `Chain` only after its bytes from 0x97AE5C and 0x97C38F are as read, at the first read of the
  settings with `bFireHold` 1 after the squad hooks are in (at load when the file has it, else when it is set while
  the game runs). Once patched they stay; with `bFireHold` 0 they pass the engine's value on. A call whose bytes
  differ is left alone and logged; the rest of F10 runs. "after all plugins loaded" counts them among the squad calls
  when they are patched. The hook runs the engine's function, then, with `bOn` and `bFireHold`, for a man whose
  record holds a verdict for this combat state not older than `fFresh` and whose hold is on: the plain attack gets
  the engine's value plus `fFireHoldCost`, the move with fire FLT_MAX (the planner drops it). Otherwise, and after
  a fault ("SQUAD FAULT ... the fire hold's cost"), the engine's value.
- Log. The settings line "settings: F10 wishes (version 33): iKnownValue ..., fNerveScale ..., fOwnHealth ...,
  bFledHolds ..., bFireHold ... (fFireHoldTime ..., fFireHoldNear ..., fFireHoldCost ...)", and a note when
  `bFireHold` is set but a cost call is not the plugin's. At the try: "f10 fire hold: the plain ranged attack's cost
  call installed, the move with fire's cost call installed". The verdict line gets "; his level L, the group's value
  V;" after "N remembered" (L his level of his controller's target, -1 when that target is not among the group's
  targets or he is not in high process; V the state's value) and ends with ", fire hold on", ", fire hold over
  (why)" or ", no fire hold". When a hold is over: "f10 fire hold: <ref> held N s of N (over: its time | a hit
  damaged him | an enemy within <fFireHoldNear> units); moves with fire dropped N, plain attacks raised N" (300
  lines). The "f10 test:" lines and the exit line end with "fire hold: moves with fire dropped N, plain attacks
  raised N".
- The squad CSV gets two columns at the end (56 in all): `flvl` (his level of his controller's target at the
  verdict, -1 not read) and `fhold` (1 while his hold is on).
- Tests. Host (`TestF10`): every version 30 case unchanged at the defaults; a man at health 0.2 who is twice his
  enemy at full health gives way with `fOwnHealth` 1 and `fHurt` 1 and fights with 0 and 0; `OwnFactor` at 0.5, at
  1 and under h 0.05; `fNerveScale` 0.4 (fights at R 0.5, gives way at R 0.2); `bFledHolds` (R 0.15 at 2000 and 5000
  units against the 0.3 that sent him away; 0.43 without; only for mode full with the verdict standing); the hold
  (start, once per fight, its length by J, over by time, hit and a near enemy, none for mode none, a man already
  hit, an enemy at `fFireHoldNear`); the keys read, held to their ranges, version 32's values when missing, and
  in the shipped INI. Stub (`TestF10Stub`, part 8): the settings line; the cost calls untouched without `bFireHold`;
  a target at level 0 with the group's value 5 unknown with `iKnownValue` 0 and known with 1; with `bRally` a full-mode
  man's rally keeps him with `bFledHolds` 0 and not with 1, no new rally with 1 after a hit ended his, one with 0;
  the memory with `bFledHolds` (the design's 100 s scaled to 0.5 s with `fFledMemory` 1 s and `fMemory` 0.2 s);
  `bFireHold`: both calls patched after their bytes, the engine's 1.5 before the hold, 3.5 and FLT_MAX during it,
  1.5 for the robot (mode none), a man without a record and a record older than `fFresh`, the verdict line's "fire
  hold on", `fhold` 1 and 0, the over line after 0.6 s with 1 and 1, and the exit counts. The five existing stub
  checks of verdict lines that held "N remembered, N reach him" now hold the new field; `lastRow` and the header
  test take 56 columns; "NVCombat 33".
- 2,167 checks (1,035 host, 1,132 stub), 0 failures (`build/build33.log`).
- The DLL: 382,464 bytes, SHA-256 starts 8D56ED9891F5B601, staged in `dist/NVCombat`. Version 32 kept as
  `build/prev/NVCombat.v32.dll` (377,344 bytes, 245F9E9684B612BD).
- Installed in the copy on 2026-12-04 with MO2 and the game closed (`install_mo2.py --no-tweaks`: the copy's
  Stewie's Tweaks fragment differs from the build's only in blank lines and was left as it is). `--status` shows
  the DLL and the table "same". The copy's INI got the eight new keys at their values as built through
  `tools/nvc_ini.py`; nothing else in it changed (a diff of before and after shows only the eight added lines).

## Version 34 (2026-12-05): `[Rival]`, rivals (F7)

Designed in `docs/feature-plan.md`, F7, "The design"; built as in its "Version 34, to build"; the facts read in
step 1 and the build's results are in "Version 34, step 1: the facts read" and "Version 34, built". With `[Rival]`
missing or `bOn` 0, version 34 does what version 33 does, except that a co-save record of the rivals is read at a
load and written back at a save when one exists. Built and checked outside the game on 2026-12-05; installed in
the copy, not run in the game.

What changes in the game, with `[Rival] bOn` 1 (and `[Squad] bEnable` 1, `[F10] bOn` 1): a gang man with no name of
his own (an `E` line in `NVCombat_Rivals.txt`) who gives way to the player or a teammate (F10's verdict "give way
(the odds)") and gets away alive leaves the world. Two to four game days later he comes back along the player's
trail with a name, a better weapon and one to three men of his band, and a corner message says who he is. Got away
again, he comes back at the next rank; from `iRankMax` on he does not run; killed, he is gone.

- No call site in the game's code is added or changed. Changes go as console lines through xNVSE's console
  interface (`RunScriptLine2` with the calling reference: `Disable`, `MarkForDelete`, `AddItem`, `EquipItem`,
  `SetRefName` (JIP), `TravelToRef player 1` (JIP), `StartCombat player`) and through two functions compiled at
  DeferredInit with the script interface's `CompileScript` (the spawn: `PlaceAtMe` at the player, `MoveTo` the
  trail point, the new reference back as the result; the count of living actors near the player). Everything runs
  on the main thread at xNVSE's message 20 (`kMessage_MainGameLoop`), once a second, not in a menu (the interface
  manager's +0xC is not 1), only after a save was loaded. References are looked up by ID in the game's form map at
  every tick (the walk xNVSE and JIP use; 0x4839C0's first 16 bytes are logged and compared, not called).
- `F10Judge` notes a candidate when a man's "give way" turns true and his controller's target is the player or a
  teammate; one who goes back to the fight is a candidate no more. A new override, "a rival's last stand"
  (`kWhyLastStand` 12), keeps a rival of rank `iRankMax` or more in the fight; it comes after the script's 0 and
  before the rally. The StartCombat order of a party waits `fPartyOrder` (`f10::Order::window`; StartCombat's hook
  still notes 10 s). The group's update stamps the time the player was last among its targets (the quiet rule).
- The co-save: xNVSE skips the record of a plugin without an opcode base, so version 34 calls `SetOpcodeBase(0x7F00)`
  at load only to tag its record; it registers no command. The record `NVRV`, version 1, 984 bytes: eight slots, the
  last return's day, sixteen leftovers. A base that does not resolve at a load drops its rival.
- What turns the part off, logged once as "rival: OFF (why)": the console interface missing or older than version
  3, the script or serialization interface missing, the spawn function not compiled, the table missing or with no
  base, the form lookup's bytes not as read, form 0x14 not the player. Else "rival: ready: ...".
- Log (with `bLog`; at most 2,000 lines): the candidates, the escapes, the put-aways, every console line ("rival
  line: <ref>: <text>"), the messages ("rival message: ..."), what a due rival waits for (every 10 s), the returns,
  the hunt every 10 s, the ends, the trail emptied, the save and the load; always: "rival FAILED: ..." and the
  debug lines. The settings line "settings: rival ..."; a note when `bOn` is set but the part is off or `[F10] bOn`
  is not. The exit line "rival: N candidates, N escapes, N returns, N deaths, N got away again, N called off; N
  lines sent, N FAILED".
- Tests. Host (`TestRival`, and `TestF10` for the override and the order's window): the table's parser, the
  candidate's rules, every way of getting away, the slots, the name, the days, the waits, the trail and its point,
  the weapon, the escorts, the line, the texts, the hunt with `iApproach` 1 and 0, every end, the leftovers, the
  record and its versions, the keys, the shipped INI, and each of the eight "OFF" causes (`rival::ReadyWhy`). Stub
  (`TestRivalStub`, in F10's scene): model console, script and serialization interfaces that record what they get;
  the form map with the player, `GameDaysPassed` and two NPC bases; the three load lines and "ready"; nothing sent
  or called with `bOn` 0 through every block before; the candidate, a load that clears him and the trail, his
  escape and the put-away of a placed reference (`Disable` alone); the place not clear; a spawn that fails; the
  return of rank 1 with one escort at trail point 8; the hunt with `iApproach` 1 (TravelToRef, StartCombat, the
  message, the line 4 s later); a save, a load and a save that gives the same 984 bytes, the name set again after
  the load; group updates on another thread through every line and call (none waited for the lock) and through the
  hunt (no fault); the party called off in an interior and its members, made in the game, put away (`Disable`,
  `MarkForDelete`); the return with `iApproach` 0 (StartCombat at once); the death, the dead text, the escort put
  away; the exit line. The actors of the fake image grew to 0x1A0 bytes (the teammate byte at +0x18D); the HUD
  stub's text buffer to 256; "NVCombat 34".
- 2,273 checks (1,102 host, 1,171 stub), 0 failures (`build/build34.log`).
- The DLL: 422,400 bytes, SHA-256 starts CD42FA19A1A473FE, staged in `dist/NVCombat` with `NVCombat_Rivals.txt`
  (26,245 bytes, 56E59046FF7FF2AB). Version 33 kept as `build/prev/NVCombat.v33.dll` (382,464 bytes,
  8D56ED9891F5B601; copied from the copy's installed DLL).
- Installed in the copy on 2026-12-05 with MO2 and the game closed (`install_mo2.py --no-tweaks`). `--status` shows
  the DLL and both tables "same". The copy's INI got the 31 `[Rival]` keys at the design's values with `bOn` 0
  through `tools/nvc_ini.py`; a diff of before and after shows 33 lines added and none changed or removed.

## Version 35 (2026-12-06): a rival whose original has an enable parent (F7)

Decided in `docs/feature-plan.md`, F7, "A man with an enable parent, decided"; built as in its "Version 35, to
build". With `[Rival] bOn` 0, version 35 does what version 34 does. No call site in the game's code is added or
changed, and no engine function is called that version 34 does not call. Built and checked outside the game on
2026-12-06; installed in the copy, not run in the game.

Why: the engine ignores `Disable` on a reference that has an enable state parent (`Cmd_Disable` 0x5C45E0 checks
0x56A9F0 and only prints a warning). Take 1's run 8 met it with Gage (001629A7, whose parent is Functional Post Game
Ending's `RaiderRoadToggle`); 515 of the 772 placed references that lead to a rival base have such a parent.

What changes in the game, with `[Rival] bOn` 1 and `bParented` 1 (the default): such a man can still become a rival.
His original is not put away; it stays at its place as an ordinary man of his gang, and the rival who returns is a
second man. If that original is found dying or dead before the return, the rival is forgotten.

- `F10Judge`'s candidate reads the man's enable parent (`EnableParentOf`: the same extra-data getter 0x410220 as
  `KeyOf`, type 0x37, the parent at +0xC) and keeps its form ID in `rival::Candidate::parent`. With `bParented` 0
  such a man cannot be a candidate and is not kept for `iDebugMake` (`rival::CanBeRival`).
- `rival::Escape` sets put state 3 for a man with a parent. Version 34 wrote 3 for a refused `Disable`
  (`kPutRefused`); it is `kPutStays` now, so the record stays version 1 and a version 34 record with 3 (Gage's in
  the user's saves) is read as a staying original. A `Disable` the engine refuses for another reason keeps its
  "rival FAILED" line after 3 ticks and then counts as staying.
- No `Disable` is sent for a staying original, also with `iDebugMake` 2. A returned rival, his escorts and the
  leftovers are made at run time, have no parent and are put away as in version 34.
- Each second, a record that is away and whose original stays looks the original up; found in memory with life
  state 1 or 2 (not `IsDead`'s "not 0") the record ends with a log line and no message (`rival::StayEnds`). After
  the return the original's death means nothing to the record.
- A candidate who is the staying original of a living record (away or out) takes no slot and gets no message
  (`rival::StaysOriginal`).
- `[Rival] bParented` (1), read while the game runs like the other keys.
- Log: "rival: <Name>'s original <id> has the enable parent <parent>; it is not put away and stays in the world"
  (with `bLog`, after the escape's line); "rival: <id> got away (<why>), but he is <Name>'s original, which stays in
  the world; no new record"; "rival: <Name>'s original <id>, which stayed in the world, was found dead before his
  return (life state N); the record ends"; the load's line ends "; N originals stay in the world"; the settings line
  gains "a man with an enable parent can be one N" before "debug:".
- Tests. Host (`TestRival`): `CanBeCandidate` and `CanBeRival` with and without a parent and `bParented` 0 and 1
  (every version 34 case unchanged without a parent); `Escape` with and without a parent; `StaysOriginal` (away,
  out, free, another reference); `StayEnds` (life states 0 to 3, out of memory, after the return, an original to
  put away); `StayingCount`; a packed record with put 3 unpacked as staying, still version 1 of 984 bytes; put 4
  refused; `AwayAgain` and `Withdraw` overwrite a staying original as before; the key and the shipped INI's last
  key. Stub (`TestRivalStub`, part 10): the model's `GetByType` gives the Jackal an enable parent (16020914) and the
  model console ignores `Disable` on him as the engine does (and, on request, every `Disable`): the escape with the
  "stays" line and no `Disable` after more than 3 ticks; the staying original who gives way again (no slot, no
  message); a save, a load with "1 originals stay in the world" and the same bytes saved again; life state 3 keeps
  the record, 1 ends it with no message, no return after; `bParented` 0 (no candidate, nothing for `iDebugMake`
  1); `iDebugMake` 2 (gets away at once, no `Disable`); the return of rank 1 with the lines of any return, the
  original's death after it ending nothing, the rival's death ending the record; a refused `Disable` without a
  parent (the version 34 "FAILED" line, then staying, then ended by life state 2). "NVCombat 35".
- 2,309 checks (1,110 host, 1,199 stub), 0 failures (`build/build35.log`).
- The DLL: 425,472 bytes, SHA-256 starts BE1A727CA19C69D6, staged in `dist/NVCombat`. Version 34 kept as
  `build/prev/NVCombat.v34.dll` (423,936 bytes, 5DFA2319D3657E40: the build that take 1's run 8 ran, with the
  rival's life state in the log).
- Installed in the copy on 2026-12-06 with MO2 and the game closed (`install_mo2.py --no-tweaks`). `--status` shows
  the DLL and both tables "same". The copy's INI got `Rival.bParented=1` through `tools/nvc_ini.py` (one line
  added); `Rival.bOn` stays 0.

## Version 36 (2026-12-07): `[Probe]`, the load watch (F7, the load crash)

Ordered in `docs/feature-plan.md`, F7, "The load crash, the watch inside NVCombat"; the build's record is "The load
crash, the watch inside NVCombat, built", the sitting that uses it "The load crash, sitting 4". With `[Probe]
bLoadWatch` 0 (built in and shipped) version 36 does what version 35 does: no handler is added and no thread's context
is touched.

Why: a watch from outside the game (`tools/fnv_watch.py watch`) cannot see a write by the game's main thread, because
no exception of that thread reaches a debugger. The probe runs in the game's own process.

- `src/probe.h` (Windows only, no game types). With `bLoadWatch` 1, the first thing at `kMessage_PreLoadGame`: a
  4-byte write breakpoint in every thread on the object of `sForm` (looked up in the form map, as Rival does), on
  `sAddr1`, on `sAddr2`, and on a dword of the probe's own for a self test; a vectored exception handler first in the
  chain. Disarmed at `kMessage_PostLoadGame` and at the exit messages.
- `NVCombat_probe.log` in the game folder, one JSON line per record (`arm`, `selftest`, `hit`, `dump`, `fault`,
  `disarm`), appended across starts, each with the process ID. A hit has the thread, the value before and after, eip
  with its module and the 16 bytes on each side, the registers, 96 stack dwords and the ebp chain. A fault (an access
  violation: the first four of an arming and every one with eip in no module) has the same and, when a frame returns
  to 0x0085084B, the save load's locals as `tools/mdmp_loadframe.py` reads them; the exception then goes on unchanged.
  Once per arming, a hit that leaves slot 0, 1 or 2 not a multiple of 4 also writes
  `NVCombat_probe_<pid>_<arming>.dmp`.
- `NVCombat.log`: "settings: probe load watch N (...)"; "probe: arming N (PreLoadGame): ...; threads N set, N failed;
  self test passed" and "probe: arming N disarmed (PostLoadGame): ...".
- Limits: threads made after the arming are not watched; a fault on a stack that cannot be used never reaches the
  handler (Windows' dump stands in for it).
- Keys: `[Probe] bLoadWatch` (0), `sForm`, `sAddr1`, `sAddr2` (hex; empty: none). Read while the game runs like the
  other keys; an arming takes the values of the moment.
- Tools: `tools/probe_log.py` reads the log; `tools/fnv_watch.py threads` lists the game's threads, whether each is
  hidden from debuggers, and its start.
- Tests: host (`test/test_probe.cpp`, called from `test_math.cpp`): the arming with a second thread and the self test,
  a hit from each thread, `dec` on 0102F55C with the dump once, a fault in the test's own `__try`, the frame reader on
  a made-up stack, nothing after the disarming, `bLoadWatch` 0; the `[Probe]` keys. Stub: "NVCombat 36", and a load
  with the built-in values writes no arming line.
- 2,329 checks (1,129 host, 1,200 stub), 0 failures (`build/build36.log`).
- The DLL: 451,072 bytes, SHA-256 starts DE866ABF8B98FE7F, staged in `dist/NVCombat`. Version 35 kept as
  `build/prev/NVCombat.v35.dll` (425,472 bytes, BE1A727CA19C69D6).
- Installed in the copy on 2026-12-07 with MO2 and the game closed (`install_mo2.py --no-tweaks`). `--status` shows
  the DLL and both tables "same". The copy's INI got the `[Probe]` block appended with `bLoadWatch = 0`; its other
  keys are as they were. Not run in the game yet.

## Version 37 (2026-12-07): `[Fix]`, the guard at Set3D (F7, the load crash)

Ordered in `docs/feature-plan.md`, F7, "The load crash, the guard at Set3D"; the build's record is "The load crash,
the guard at Set3D, built", the sitting that uses it "The load crash, sitting 6".

Why: `TESObjectREFR::Set3D` (0x5702E0) stores the reference's address at +0xCC of its root node by a call of 0x56C7D0
at 0x570D97, without testing that the node is a `BSFadeNode` (0xE4 bytes). For a reference whose root is a plain
`NiNode` (0xAC bytes) the write lands 0x20 bytes behind the node, in the next heap block. In the copy one reference
had such a root: FF0023E5, an XMarker that our test tool placed (`tools/wc_f3.py visit`, `player.placeatme 0000003B
1`, 2026-12-06 20:48:51) and that stayed in the lab line's saves. It was first read as an NCR trooper's helmet, through
a reading of the save's index ref IDs that was off by one ("The load crash, sitting 6 read", items 3 and 4). The write
damaged a creature's base form; deleting that form in a console load crashed the game ("The load crash, sitting 5
read").

What the guard repairs in general ("The load crash, sitting 6 read", items 2 and 8): the fault is the engine's. For a
reference whose base is one of nine marker forms (00000001, 00000002, 00000010, 00000015, 00000017, 00000023,
00000024, 00000034 and XMarker 0000003B), the function behind `PlaceAtMe` (0x4698A0) builds an empty `NiNode` and
passes it to `Set3D`, both at a placement into a loaded cell and in every load of a save that holds such a reference
in a loaded cell (the load calls it at 0x84F4BC). Without the guard each of those calls writes the reference's address
0x20 bytes behind the node. NVCombat places no marker; how often the list's own scripts place one is not known, and
the guard's lines in the user's play will show it. The original profile has no guard, so a save that holds such a
marker can crash there the same way. In sitting 6 three console loads of `L2219` passed with the guard, each with its
line for FF0023E5, where five of five crashed before it. `[Fix] bSet3DGuard` stays 1 as the copy's setting, not as a
trial.

- `src/set3d_guard.h` (Windows only, no game types). The call at 0x570D97 is patched with `Chain` at the plugin's load,
  whatever the key is. With `[Fix] bSet3DGuard` 1 the hook calls the node's virtual at vtable +0x10 (the node for a
  `BSFadeNode`, 0 for a `NiNode`; the engine's other callers of 0x56C7D0 make this test): not 0, the old target is
  called as before; 0, it is not called, the case is counted and logged. With 0 every call goes on to the old target,
  as in version 36. The hook is a naked stub that passes the node, the reference, its return address and Set3D's ebp to
  a stdcall function; the line is built on the stack and memory is read only where `VirtualQuery` finds it readable.
- `NVCombat.log`: "site 0x00570D97 (Set3D's store of the reference in its root node): owned by the game (0x0056C7D0);
  patched"; "set3d guard: installed, a plain node is skipped; bSet3DGuard 1, iSet3DGuardLog 32"; "settings: set3d guard
  1 (iSet3DGuardLog 32; the call at 0x00570D97 ...)"; for each skipped node while the count is at most `iSet3DGuardLog`
  "set3d guard: ref <ID> at <address> flags <flags>, base <ID> type <type> (or base none), node <address> vtable
  <vtable>, block <the two dwords before the node>, behind <13 dwords from node + 0xAC>, chain <the hook's return, then
  the ebp chain from Set3D's frame, up to 12; an address outside the exe as module+offset>, thread <ID>, case <n>"; at
  `kMessage_PostLoadGame` and at the exit messages "set3d guard: <n> plain nodes since the start" when n changed.
- Keys: `[Fix] bSet3DGuard` (1), `iSet3DGuardLog` (32, 0 to 100000). Read while the game runs.
- Tests: host (`test/test_guard.cpp`): a plain node (+0xCC unchanged, the old target not called, the line's fields), a
  `BSFadeNode` (the old target called once with the node and reference), 40 plain nodes with the limit 32, `bSet3DGuard`
  0, a reference with base 0, a node whose memory behind ends at an uncommitted page, a made-up ebp chain (an exe
  address, kernel32+0x1000, one in no module) and a chain of 21 frames cut at 12; the `[Fix]` keys. Stub: the site
  patched and the game's bytes of 0x56C7D0 left, the hook called as the site calls it on a plain node and a
  `BSFadeNode` (vtables at 0x0109B5AC and 0x010A8F90), the three log lines and one guard line; "NVCombat 37".
- 2,352 checks (1,148 host, 1,204 stub), 0 failures (`build/build37.log`).
- The DLL: 454,144 bytes, SHA-256 starts 6A05D62293321923, staged in `dist/NVCombat`; imports kernel32 and user32.
  Version 36 kept as `build/prev/NVCombat.v36.dll` (451,072 bytes, DE866ABF8B98FE7F).
- Installed in the copy on 2026-12-07 with MO2 and the game closed (`install_mo2.py --no-tweaks`). `--status` shows
  the DLL and both tables "same". The copy's INI got the `[Fix]` block appended (`bSet3DGuard = 1`,
  `iSet3DGuardLog = 32`); the INI before is `C:\Modlists\_backup\NVCombat.ini.20261207-v36`. First run in the game in
  sitting 6 (2026-12-07; the paragraph above).

## Version 38 (2026-12-15): the rivals no longer ask for another mod's bytes

Ordered in `docs/modern-into-needs-on.md`, D29 (fact 75 d), and `docs/publish-order.md`, B.

Why: up to version 37 the rival part was off unless the first 16 bytes at 0x4839C0 were `3E 8B 0D C0 54 1C 01 8B 44
24 04 33 D2 F7 71 04`, the run read in the `lab` image. That run is Stewie's Tweaks' inline, written there under
`[Inlines] bMisc = 1`; the engine's own function starts `55 8B EC 51 C7 45 FC 00 00 00 00 83 3D C0 54 1C` (series M2,
`bMisc = 0`, 12 starts). The plugin never calls that function: it walks the form map itself, and in M2 the walk found
the player for form 0x14 while the part was off for the bytes alone. So version 37's rivals were off in every game
without Stewie's inline, and the README of release 0.37.0 names Stewie's Tweaks for the mouse wheel only.

- `src/rival_math.h`: `ReadyIn` loses `lookupBytes`; `ReadyWhy` has seven causes. `LookupKind` names the 16 bytes "as
  read in lab (Stewie's Tweaks' inline)", "the engine's own" or "other".
- `src/engine.h`: `kLookupFormByIdEngine`, the engine's own run, beside `kLookupFormByIdBytes`.
- `src/main.cpp` (`RivalSetup`): the bytes are still logged by the "code" line; the rival line reads "rival: the form
  lookup's bytes are <kind> (not called, not a condition); form 0x14 is the player; ...". Form 0x14 giving the player
  stays the condition. Nothing else of NVCombat changed.
- Tests: host, `ReadyWhy` with seven causes and `LookupKind` on lab's run, the engine's run, a jump over the first byte
  and lab's run with its 16th byte changed. Stub: the fake image now holds the engine's own run at 0x4839C0; the code
  line with those bytes, the rival line naming them "the engine's own", and "rival: ready"; "NVCombat 38".
- 2,353 checks (1,149 host, 1,204 stub), 0 failures, no compiler warning (`build/build38.log`).
- The DLL: 454,144 bytes, SHA-256 starts AFC898D8B2ED8451, staged in `dist/NVCombat`; imports kernel32 and user32.
  Version 37 kept as `build/prev/NVCombat.v37.dll` (454,144 bytes, 6A05D62293321923).
- In the trial profile `[NoDelete] MU Modern Settings` (line 15 of `modlist.txt`) has a lower priority than
  `[NoDelete] MU NVCombat` (line 13), so a copy of the DLL there would not win; the start by script in M2's state that
  `docs/publish-order.md` B asks for in that case is left out.
- Installed on 2026-12-15 night in Part 3 of `docs/modern-into-needs-on.md`: the DLL alone copied over
  `[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.dll` with MO2 closed (not `install_mo2.py`, which would move the mod's
  line in the frozen profile). Part 3's short start in needs-on: "rival: the form lookup's bytes are as read in lab
  (Stewie's Tweaks' inline) (not called, not a condition)" and "rival: ready". Part 4's sitting (the user's new game to
  Novac, 2026-12-16): "rival: ready", rivals in play (Gage returned and died, Coral got away), "104326 camera frames,
  0 faults" (`MODLOG.md`, 2026-12-17).
- Released as NVCombat 0.38.0 (`docs/publish-order.md`, C 1): the 0.37.0 files with this DLL.

## Version 39 (2026-12-19): no flight in general combat, a rival's escape (F11)

Ordered in `docs/feature-plan.md`, F11, "Version 39, to build" (steps 1 to 8, 10 to 12; step 9 waits for version 40).

Why: in take 32 (`../showcase/play-20261217/fights/take32`) 76 of 215 men gave way on the odds, 75 of them never hit,
and Flee was the goal of 6,468 rows. The decision of F11 is that fighters fight to the end and only a rival breaks off.

- `[F10] bNoGiveWay` (0, as version 38): with 1 a man of a full-mode kind with confidence 1 to 3 gets mode reposition:
  he never gives way on the odds; hurt under his kind's `recover` and in reach he repositions to cover or an ally.
  Confidence 0 keeps full. `sGiveWayKinds` (`civilian,brahmin,critter`, at most 16 names) keeps full for those kinds;
  names the table does not have are logged ("f10 (...): sGiveWayKinds: ...; not kinds of the table: ...").
- A rival's escape (`fEscapeHealth` 0.5, `fEscapeNerve` 1, `fEscapeChance` 0.35, `fEscapeGap` 180 s, `fEscapeTime`
  60 s, `fEscapeMinPlace` 2500): with `bNoGiveWay` 1 one man at a time may still give way, as a rival's candidate. He
  must be of a kind whose version 38 mode is full, confidence 1 to 3, high process, fighting the player or a teammate,
  not held by a script's fight or a last stand, hit in this fight, health under `fEscapeHealth`, R under his kind's
  nerve x fConf x `fEscapeNerve` x (1 + fNerveSpread x u) (no hurt factor). A rival slot must be free (or he is a
  returned rival under iRankMax who holds his own), no escape may run, the last must have started `fEscapeGap` ago,
  and his draw (fixed per man and fight) must be under `fEscapeChance`. One try per fight. Overrides: a script's 0,
  then the last stand, then a running escape (over the rally and a script's fight).
- His flight place: he is helpless (home first). A place of none, or cover or an ally nearer than `fEscapeMinPlace`,
  is refused at the first call: FindCombatLocation is told it failed, the escape is called off (verdict "fight (a
  rival's escape: no place far enough)") and he stays a man who gave way, so his next verdict ends the candidate. The
  door is not shut for him. After `fEscapeTime` he is judged as a fighter for the rest of the fight.
- Log: "f10 escape: <ref> (<kind>; health, hit in this fight; R under the threshold; the draw under fEscapeChance;
  <slot>) starts at frame N: he gives way and is a candidate"; "f10 escape: <ref>'s escape ends at frame N after S s:
  <he got away | he is dead | called off | fEscapeTime is over | a load>[; detail]". The "f10 test:" line adds
  "rivals' escapes started N, refused (once per man and fight) for no slot, another running, fEscapeGap, the draw".
  The verdict line names version 38's mode where bNoGiveWay changed it: "reposition via picked entry (version 38:
  full)". The squad CSV's `f10` column is 3 while an escape runs.
- `src/f10_math.h`: `ModeFor` takes the flag and the give-way kind; `kWhyEscape`, `kWhyEscapeOff`; `Overrides.escape`;
  `EscapeCfg`, `EscapeIn`, `EscapeStart` (16 refusal reasons), `EscapeThreshold`, `EscapeDraw`, `EscapeTimeOver`,
  `EscapePlaceOk`, `EscapeCalledOff`; `Man` keeps the escape's start, its once-per-fight flag and its end.
- `src/config.h`: the eight keys; the INI reader keeps values up to 191 characters (48 before).
- F7, "Open after 0.38.0", item 1 step 3: a reference the spawn check rejects is sent Disable and, made in the game
  (FF), MarkForDelete in the same tick; the FAILED line ends "; <ref> (its base <id>) is disabled and marked for
  delete".
- F7, item 2 step 1 (logging only): "rival: <name>'s combat target at his first tick with a combat controller (N
  units from the player): <ref (base, name)>"; at death "rival: <name>'s killer as the engine recorded it: ..." (the
  actor's killer at +0xC0, written by Actor::Kill 0x89D900 at 0x89E79F); the return line ends "; the player's health
  0.xx, his fight quiet|not quiet".
- The co-save record (NVRV version 1), the doctrine table and its format are unchanged.
- Tests: host, `ModeFor` with and without the flag, the confidence 3 man at R 0.1 (gives way in 38, fights in 39,
  repositions hurt), the escape's conditions one at a time (17 cases), its threshold, draw, time and place answers, the
  override order, the eight keys read, cut and at defaults, and the shipped INI. Stub (block 11): the settings line,
  bNoGiveWay's fight, no slot, the escape's start and candidate, a second man refused, the "f10 test:" counts, a far
  door taken, near cover refused and called off, home first in a new fight, the getaway, the rejected spawn removed,
  the target, killer and return lines.
- 2,395 checks (1,171 host, 1,224 stub), 0 failures, no compiler warning (`build/build39.log`).
- The DLL: 463,360 bytes, SHA-256 starts AC626D53B02C11E3, staged in `dist/NVCombat`. Version 38 kept as
  `build/prev/NVCombat.v38.dll` (454,144 bytes, AFC898D8B2ED8451).

## Version 40 (2026-12-20): the weak man's escape (F11)

Ordered in `docs/feature-plan.md`, F11, "Version 40, to build: the weak man's escape" (steps 1 to 8), from "The weak
man's escape, decided".

Why: version 39's rule picked men who were about to die (median 2.8 s to live in take32), and the engine's flight
places kept a man within 3000 units of the player. Version 40 picks the weakest man of a group that has lost men, and
sends him to a point away from the player.

- `bNoGiveWay` 0 does what version 39 does with it; with `bNoGiveWay` 1 and `fEscapeChance` 0 no escape starts. No
  hook site was added or changed.
- The group: `F10Walk` notes each group once per update with its men (members that are NPC records and not dead), its
  peak, a seed, and whether a returned rival under iRankMax is among them. A record not seen for 30 s is made new.
  Ready: a peak of at least `iEscapeGroup` (3), lost at least `fEscapeLosses` (0.33) of the peak, two men or more
  left; a returned rival's party is ready from a peak of 2 and may be down to its last man.
- The decision, once per group and fight, at the first verdict of the group's weakest man after the group is ready:
  the weakest is the own-slot returned rival when there is one, else the lowest strength at full health (the state's
  strength over the health share, at least 0.05), equal values to the lower reference ID; a man without a value (not
  above 0) and a creature are not ranked. His own no spends the decision (he cannot become a rival, not a full-mode
  kind by version 38, confidence not 1 to 3, a script's fight, his last stand, he had one in this fight); not ready
  leaves it open (not in high process, another target, no man ranked, the group not ready); the counted ones spend it
  (`fEscapeChance` 0, no slot, another runs, `fEscapeGap` 600 s, the group's draw at or over `fEscapeChance` 0.5).
  The draw is fixed for a group and a fight.
- His place at FindCombatLocation's call: a door the engine found, indoors and outdoors; outdoors his home when it
  passes the home check and lies at least `fEscapeAway` (3500) from the player; else the away point, `fEscapeRun`
  (3000) beyond him on the line from the player through him, at his height (a man on the player's spot runs along the
  player's look). Indoors without a door, without the engine's answer or without the player in his space: no place in
  this pass (FindCombatLocation is told it failed; he fights on until the next pass). The direct flee's call keeps
  version 39's way. `fEscapeMinPlace`'s refusal is gone.
- The turn's rule: 2 s after the start or the last turn without a Flee goal the away point turns by +40, then -40
  degrees; no Flee goal within `fEscapeTry` (6 s) of the start calls the escape off (he fights on); a Flee goal seen
  once ends the rule.
- The fourth way to get away, only for the man whose escape runs: out of view and farther than `fEscapeAway`
  (`AwayName` 7, "out of view, beyond fEscapeAway (a rival's escape)"). F7's three ways stand for every candidate. A
  man who got away and stays in the world (an enable parent) keeps the escape's verdict for the rest of the fight.
- `[Rival] iDebugMake` 3: each change to 3 starts an escape at the next verdict of the nearest man within 4000 units
  whom F10 judged in the last 5 s and who may leave, whatever his group, the gap and the draw; a slot must be free.
  "rival debug: iDebugMake 3: <ref>, N units away, may leave: his escape starts at his next verdict".
- Log (`[F10] bLog` or `[Rival] bLog`): "f10 escape decision: group <ptr> (peak P, N men now) at frame F: its weakest
  man <ref> (<kind>, value V[, a returned rival under iRankMax]; the others L to H | no other man ranked) -> yes|no
  (<reason>); the group's draw D, fEscapeChance C"; "f10 escape: <ref> (<kind>; the weakest man of his group | forced
  by iDebugMake 3; <slots>) starts at frame F, N units from the player: ..."; "f10 escape place: <ref> at frame F[ (he
  got away and stays in the world)]: a door (the engine's) | his home, N units from the player (fEscapeAway N) | the
  away point at turn k (straight|+40 degrees|-40 degrees) at (x, y, z), N units from the player, 3000 from him[; his
  home ...] | refused, <why>: no place in this pass, he fights on; he is N units from the player" (at most one per
  second and man); "f10 escape: <ref>'s away point turns to turn k ..."; "f10 escape: <ref>'s first Flee goal at frame
  F, S s after the start, N units from the player"; the end line adds "from the player N units at the start, N at the
  nearest, N at the end". The "f10 test:" line: "rivals' escapes started N; groups' decisions N, without a start for
  the weakest man may not leave N, no slot N, another running N, fEscapeGap N, the draw N". The squad CSV's `f10` is
  3 while an escape runs and for a man who stays out.
- `src/f10_math.h`: `EscapeCfg` (`chance`, `gap`, `time`, `group`, `losses`, `away`, `run`, `tryTime`); `Group`,
  `GroupNote`, `GroupReady`, `GroupDraw`; `FullStrength`, `Ranked`, `Weakest`; `EscapeIn` rebuilt, `EscapeStart`
  with 17 answers and `EscapeSpends`, `EscapeCountIndex`, `EscapeMayLeave`; `AwayPoint`, `EscapeTurn`,
  `EscapeGotAway`; `Man` gets the turn, its time, "a Flee goal was seen", "got away, stays out" and "may leave".
  `EscapeThreshold`, `EscapeDraw`, `EscapePlaceOk` are gone; `kWhyEscapeOff` reads "a rival's escape: no place".
  `squad_math.h`: `kFleeAway` (9, "the away point"). `rival_math.h`: `kAwayEscape` (7).
- `src/config.h` and the INI: `fEscapeHealth`, `fEscapeNerve`, `fEscapeMinPlace` out; `iEscapeGroup` (2 to 32),
  `fEscapeLosses` (0 to 1), `fEscapeAway` (500 to 10000), `fEscapeRun` (500 to 8000), `fEscapeTry` (2 to 30) in;
  `fEscapeChance` 0.5 and `fEscapeGap` 600 by default; `[Rival] iDebugMake` 0 to 3.
- `tools/f10_flee_count.py` prints each escape's `dist` at its first and last `f10` 3 row; for take32 from 8538.0 its
  numbers stay those of version 39 (20,772 rows, 215 actors, 76 with a give-way row, 75 not hit, Flee 6,468,
  HideFromTarget under "fight" 1,281 rows of 42 actors, 1,184 without a gun).
- The co-save record (NVRV version 1), the doctrine table and its format are unchanged.
- Tests: host, a group's readiness at peaks 2, 3, 4, 5, 7 and 10 and a returned rival's party, the record made new
  after 30 s and the oldest replaced, the draw, the strength at full health, the weakest (tie, dog, own slot, none),
  `EscapeStart`'s 17 cases with whether each spends, `iDebugMake` 3's forced case, the away point at three turns and
  along the look, the turn's rule and call-off, the fourth way, the eight keys read, cut, at defaults and in the
  shipped INI. Stub (block 11): the settings line; no decision for a group of two and of three with one man left; a
  group of four that lost two: its weakest of confidence 4 (no, spent), no slot, the draw over the chance (one
  decision only), the start; another group's weakest while it runs; the turns and the call-off; a third group within
  the gap; iDebugMake 3; the away point at turns 0 and 1, a near home passed over, a far home, a door outdoors and
  indoors, indoors without a door refused while the escape runs; the first Flee goal; in view he stays, out of view
  he gets away by the fourth way; with an enable parent he keeps the escape's verdict; a returned rival's party of
  two that lost its escort starts in his own slot; the "f10 test:" counts; the return, target and killer lines.
- 2,432 checks (1,192 host, 1,240 stub), 0 failures, no compiler warning (`build/build40.log`). One run before it
  failed a camera check of the stub ("swap: the side setting is the left shoulder's: -38.000 (expected -38.000 +-
  0.000)"), outside version 40's code; the run again passed it.
- The DLL: 473,088 bytes, SHA-256 starts 61F3D4D6D90F620D, staged in `dist/NVCombat`. Version 39 kept as
  `build/prev/NVCombat.v39.dll` (463,360 bytes, AC626D53B02C11E3).
- The first run in the game (2026-12-20, the lab's character outside the Powder Gangers' camp, six escapes forced
  with `iDebugMake` 3) passed: five of six had a Flee goal after 1.0 s and stood 1,500 units or more farther from
  the player after 15 s; none came nearer than his start; one got away by going home; one was killed 0.9 s after
  his start. Two of the escapes ran down slopes of 13 and 15 % and passed. Four ended at `fEscapeTime`: from the
  away point, 3,200 to 3,400 units from a player who stood still, the man was still in view. Exit line 0 faults.
  Details: `docs/feature-plan.md`, F11, "The first run, done". Arca's take in needs-on comes next.

## Version 41 (2026-12-20): the man who got away keeps away (F11)

Ordered in `docs/feature-plan.md`, F11, "Version 41, to build: the man who got away keeps away" (steps 1 to 8), from
"After version 40's take, decided".

Why: in version 40's take both men who got away had an enable parent, so they stayed in the world, and version 40 kept
such a man out only for the rest of the fight he left. One walked back into the battle 53 s after "This is not over";
both were dead before a return, and no message told the player.

- With no rival's record away version 41 does what version 40 does, apart from the two defaults below. No hook site
  was added or changed.
- The copy: `RivalSetLastStand` also copies, behind the squad lock, the originals of the records that are away and
  stay in the world (state away, put "stays"), with the rival's name. Cleared at a load as the other copies are.
- Keeps away: at each verdict, a man in that copy whose controller's target is the player or a teammate of the player
  gets the escape's verdict ("give way (a rival's escape)"), mode full, and the escape's place at FindCombatLocation's
  call, as version 40's man who stays out. With another target he is judged as any man of his gang. It is set again
  at every verdict, so it ends with the record (the original found dead, forgotten) or with the return; from the
  return on he is an ordinary man. Version 40's own "stays out" for the rest of the fight he left is unchanged.
  It does not depend on `bNoGiveWay`: a staying original of a record made with `bNoGiveWay` 0 keeps away too.
- He is not noted as a candidate (with `iDebugMake` 1 or 2 he still can be; version 35's "no new record" line then
  stands), he may not leave (no escape of his own), and he is not ranked when his group's weakest man is looked for,
  as a dog is not.
- Told: when such an original is found dying or dead before the return, the record ends as before and the HUD gets
  the table's new text `gone`, "The {kind} who got away from you is dead." ({kind}: the band's word), whoever killed
  him. A table without the line gives the log line only. On Arca's word (2026-12-21) an original found dead before
  it was put away (no enable parent, Disable not yet sent) gets the same message when its record ends.
- Defaults: `fEscapeChance` 1 and `fEscapeGap` 300 (0.5 and 600 in version 40), in `EscapeCfg` and the INI, whose
  comment also says what a man who stays in the world does.
- Log (`[F10] bLog` or `[Rival] bLog`), once per fight at his first verdict that keeps him away: "f10 escape keeps
  away: <ref> (<kind>) at frame F: he is <Name>'s original, whose record is away; N units from the player". The
  verdict line is written at that verdict too. The place line says "(he got away and stays in the world)" for him.
  The text: "rival message: "The Jackal who got away from you is dead."".
- `src/f10_math.h`: `Man` gets `escKept` and `escKeptLogged` (cleared in a new fight); `StaysOut` (version 40's flag
  or version 41's). `src/rival_math.h`: `kTxtGone` ("gone"), `kTextCount` 8. `src/main.cpp`: `StayCopy`, `g_stay`,
  `StayingFind`; `EscapeHolds`, `F10Of` and the place line read `StaysOut`; the end of a staying record calls
  `RivalText(kTxtGone)`.
- `reference/wildcard/f7/rivals_src.txt` has the `T | gone` line and `tools/f7_table.py` the key. The tool could not
  run in full here: the roster's CSV files (`reference/wildcard/f10/roster/roster.csv`, `assign.csv`,
  `doctrines.csv`) are not in the repository (`.gitignore` leaves out `*.csv`) and are not on this disk. Its source
  reader was run on the new source and gives the eight texts in the order it writes them; the one new line was put
  into `plugin/NVCombat_Rivals.txt` after the `dead` line, in that form. Nothing else of the table changed (the
  header keeps its date of 2026-12-05).
- The co-save record (NVRV version 1), the doctrine table and the return's gates and days are unchanged.
- Tests: host, the defaults, his record's two new flags (the same fight keeps them, a new fight clears them), the
  text `gone` read and formatted with the band's word and a table without it; version 40's escape cases keep 0.5
  and 600. Stub: the stub's table has the `gone` line (8 texts); (10b) the staying original keeps away and is no
  candidate, and as `iDebugMake` 1's candidate gets "no new record" as in version 35; (10d) and (10h) the record's
  end gives the message; (11h2) a new fight with the player as target keeps him away (the line once per fight, f10 3,
  the planner's call, the away point with "stays in the world"), another target judges him as before, the player
  again in the same fight keeps him away, no candidate and no message, a group of four with him that lost two picks
  the robot as its weakest man; (11i) after the return his verdict is not the escape's; (10i) without a parent he
  gets away during a talk (no Disable then) and is found dead before he is put away: the message.
- 2,444 checks (1,194 host, 1,250 stub), 0 failures, no compiler warning (`build/build41.log`).
- The DLL: 474,112 bytes, SHA-256 starts E811C3C9223E2C40, staged in `dist/NVCombat`. Version 40 kept as
  `build/prev/NVCombat.v40.dll` (473,088 bytes, 61F3D4D6D90F620D, copied from needs-on).

### Version 41, the second build (2026-12-21): the first verdict of a new fight

Ordered in `docs/feature-plan.md`, F11, "Version 41, the second build: the first verdict of a new fight", from "After
the stopped first run, decided". `kVersion` stays 41; the two builds differ in the log's first line (the build's date
and time) and the DLL's SHA-256.

Why: in the first run (`reference/wildcard/f11/v41-first-run/`) the controller of the man who got away had no target
yet at a new fight's first verdict, so the keep-away test failed for that one verdict (1 s), and in that second he had
the goal KillTarget.

- With no record away the second build does what the first does. No hook site was added or changed.
- The rule, at each verdict of the original of a record that is away, no escape of his running (`f10::KeepsAway`):
  his controller's target is the player's side: he keeps away; another actor: he is judged as any man of his gang;
  no target, and the player's side among his group's targets: he keeps away (new); no target, and the player's side
  not among them (or no target at all): he is judged as any man of his gang.
- The player's side (`PlayerSide` in `src/main.cpp`): the player, or an NPC or creature with the teammate flag. The
  first build asked for an NPC, as `RivalCandidateOf` does; who can become a candidate is not changed.
- The group's targets are the list `F10Walk` hands to `F10Judge` (a target whose strength cannot be read is left
  out, as before).
- With no controller's target the ratio test's hook still gives the engine's answer (version 30's rule). The
  verdict "give way (a rival's escape)" is made at the first verdict, so when the controller gets its target the
  planner is told 1 at once, without waiting for the next verdict.
- Log (`[F10] bLog` or `[Rival] bLog`; both lines count toward the escape lines' limit): the "keeps away" line ends
  with "; his target <ref or none>; N targets of his group, the player's side among them: yes|no". New: "f10 escape
  judged as his gang: <ref> (<kind>) at frame F: he is <Name>'s original, whose record is away; his target <ref or
  none>; N targets of his group, the player's side among them: yes|no", at a fight's first verdict that does not
  keep him away, and at a verdict that follows one of the same fight that kept him away.
- Tests: host, the four rows of the rule. Stub (11h3): (a) no target at a new fight's first verdict, the player among
  the group's targets: "none -> give way (a rival's escape)", the "keeps away" line once with "his target none; 2
  targets of his group, the player's side among them: yes", f10 3; the controller then gets the player and the
  planner's call answers 1 from that verdict; no target again in the same fight: he still keeps away; the group
  drops the player: "judged as his gang" once; (b) no target, the group's only target another actor, and (c) no
  target in the group: judged as before, the line once; (d) his target a creature with the teammate flag: he keeps
  away. The stub's player has a strength only in (11h3) (`g_f10PlayerStrength`), so the earlier blocks keep the
  player out of the group's targets as before. (11i) counts the "keeps away" lines from before the return instead of
  a fixed number.
- 2,456 checks (1,198 host, 1,258 stub), 0 failures, no compiler warning (`build/build41-second.log`).
- The DLL: 475,136 bytes, SHA-256 starts ADA257F929FB408A, staged in `dist/NVCombat`. The first build kept as
  `build/prev/NVCombat.v41-first-build.dll` (474,112 bytes, E811C3C9223E2C40).

### Version 41, the third build (2026-12-21): the place of the man who stays out

Ordered in `docs/feature-plan.md`, F11, "Version 41, the third build: the place of the man who stays out", from
"After the second stopped run, decided". `kVersion` stays 41; the builds differ in the log's first line and the DLL's
SHA-256.

Why: in the second stopped run the verdicts were right, but the man who stays out got the straight away point at every
planner's ask, 3,000 units beyond a man already 7,400 to 10,500 units out, on rising ground. A Flee goal held on it after
2 of 34 asks; without one the planner took FindTarget (he walked toward the player) or KillTarget.

- With no man who stays out the third build does what the second does; with `[F10] iEscapeStay` 0 it does what the
  second does in every case. No hook site was added or changed.
- His place at FindCombatLocation's call (`f10::EscapePlace`), in this order: a door the engine found; outdoors his
  home when it passes the home check and lies at least `fEscapeAway` from the player; where he stands when he is at
  least `[Rival] fAwayFar` from the player; nearer, the away point at his try (0 straight, 1 +40, 2 -40 degrees); from
  try 3 on, where he stands; indoors without a door, or the player not in his space, where he stands. "Where he stands"
  is written as the away point is: the place as it came in, its point his position, its space his space. The call then
  answers that a place was found.
- The try (`f10::EscapeTryNext`, `Man::escTry`, `Man::escAwayLast`): at an ask, when the last place given to him in this
  fight was an away point and he has no Flee goal now (`MemberGoal(controller) == kGoalFlee`, read before the lock), the
  next try, up to 3; with a Flee goal it is kept. A new fight sets it to 0 (`ManNewFight`). Reading (Claude): the plan's
  "an away point was given to him earlier in this fight" is taken as the last place given, so a far man who stands is
  not moved through tries he never ran.
- `iEscapeStay` 2: where 1 gives "where he stands" outdoors with the player in his space (far, or after the third try),
  his home instead when the home check passes or refuses only with "not farther from his target than he is" and his
  home lies at least `fEscapeAway` from the player.
- Kept as built (Claude): when the engine's function gives no answer, the place is refused for both men (the hook
  answers 0 then anyway). The man whose escape runs keeps version 40's place, turn rule, `fEscapeTry` and call-off.
- `[F10] iEscapeStay` (0 to 2, default 1) in `EscapeCfg`, the INI with a comment, and the settings line ("iEscapeStay N
  (the man who stays out: ...)").
- Log (`[F10] bLog` or `[Rival] bLog`): the place line names "where he stands (N units from the player, fAwayFar F)",
  "where he stands (three away points gave no Flee goal)", "where he stands (indoors without a door)", "where he stands
  (the player is not in his space)", and with 2 "his home, N units from the player (iEscapeStay 2, in the place of where
  he stands: <why>; fEscapeAway A)". New, once per try, counted toward the escape lines' limit: "f10 escape place: <ref>
  at frame F: the away point at turn k gave no Flee goal; the next is <the away point at turn k+1 | where he stands>".
  The "squad flight" line: "the place he gets: where he stands (a rival's escape; he stays out)". `src/squad_math.h`:
  the flight branch `kFleeStands` (10, "where he stands"), the CSV's `fplace` 10.
- Tests: host, each row of the place for the man who stays out, the tries 0 to 3 and "stays at 3", the man whose escape
  runs with the same inputs, `iEscapeStay` 0, 1 and 2, the try's rule and its reset in a new fight, the key read, cut,
  at its default and in the shipped INI, the branch name 10. Stub (11h4), the staying original in a new fight with the
  player as target, `fAwayFar` 6000: (a) 7,000 out, no home: his own position at each call, `fplace` 10; (b) 2,000 out
  without a Flee goal: straight, +40, -40, then his own position, which stays, a line per try given up; (c) a new fight
  starts straight again, an ask with a Flee goal keeps the try; (d) indoors without a door: his own position in his
  cell, the call answers 1; (e) his home 4,000 from the player: his home; (g) `iEscapeStay` 0: the second build's
  answers; (h) `iEscapeStay` 2: his home 7,000 from the player when refused as "not farther", his own position when
  refused as another space. (f), the man whose escape runs, is (11h), unchanged.
- 2,479 checks (1,213 host, 1,266 stub), 0 failures, no compiler warning (`build/build41-third.log`).
- The DLL: 477,184 bytes, SHA-256 starts EC9ACAEB308B340D, staged in `dist/NVCombat`. The second build kept as
  `build/prev/NVCombat.v41-second-build.dll` (475,136 bytes, ADA257F929FB408A).

### Version 41, the fourth build (2026-12-21): the cornered man

Ordered in `docs/feature-plan.md`, F11, "Version 41, the fourth build: the cornered man", from "After the stopped
sitting, decided". `kVersion` stays 41; the builds differ in the log's first line and the DLL's SHA-256.

Why: in the third build's sitting the man who stays out stood beside the player. Once the player was within about 400
to 650 units the engine asked for his place again every 1.05 s; each "where he stands" started the Flee action anew
(its voice line, the stand-up), then Hide crouched him. Arca saw him crouch and get up again and again.

- With no man who stays out the fourth build does what the third does; with `[F10] fCornerNear` 0 it does what the
  third does in every case. No hook site was added or changed.
- The rule (`f10::EscapePlace`, through `f10::EscapeStandsOrCornered`): wherever the man who stays out would get
  "where he stands", the player is in his space, his distance from the player is known and under `fCornerNear` (above
  0), he is cornered: the place is refused with `kEscWhyCornered` (the reason he would have stood in `stood`). The
  home of `iEscapeStay` 2 is tried first; a door, a home that passes, and an open try come before as built.
- His record (`Man::escCornered`, `f10::EscapeCornered`): set at FindCombatLocation's call, behind the lock, only when
  his record's state is this state; the verdict 0, the reason `kWhyCornered` ("a rival's escape: cornered"),
  `gaveWay` false. The call answers 0 as for the other refusals (the place left as the engine wrote it, `fplace` 8);
  his try is not moved. `StaysOut` is false for him, so `EscapeHolds`, `F10View.staysOut` and the CSV's `f10` 3 end
  (the CSV shows 0). `ManNewFight` clears the flag: a new fight starts with "give way (a rival's escape)" and the
  straight point.
- `f10::Decide`: the override `cornered` (the last field of `Overrides`): verdict 0 with the new reason, after the
  script's 0 and the last stand, before the escape. `F10Judge` reads it from his record. A cornered man gets no
  "keeps away" line and no "judged as his gang" line, starts no escape (also not by `iDebugMake` 3), may not leave
  (`escMay` false), is not ranked and is no candidate, as before.
- `[F10] fCornerNear` (0 to 3000, default 1000; 0 off) in `EscapeCfg`, the INI with a comment after `iEscapeStay`,
  and the settings line ("fCornerNear N units (...)").
- Log (`[F10] bLog` or `[Rival] bLog`), counted toward the escape lines' limit: once per cornered man and fight "f10
  escape cornered: <ref> at frame F: where he would stand the player is N units from him (fCornerNear C); he fights for
  the rest of this fight". The place line of that ask (written whatever the one-second gap) says "refused, cornered: no
  place in this pass, he fights on". The verdict line names "fight (a rival's escape: cornered)". The "squad flight"
  line: "he fights on until the next pass (a rival's escape: cornered)". The "f10 test" line ends with "cornered N".
- Tests: host, the override's place in the order; the place at 2,000, 1,000 and 999 units after the tries, indoors
  without a door at 300, at `fAwayFar`, with the player in another space, with a try open, at a door, at a home that
  passes, `iEscapeStay` 2 with and without a home that may stand in; `fCornerNear` 0, `iEscapeStay` 0 and the man whose
  escape runs unchanged row by row; the record's flag and its reset in a new fight; the key read, cut, at its default
  and in the shipped INI. Stub (11h5), the staying original with the player as target: (a) 2,000 out: straight, +40,
  -40, his own position; then 400 units out: the call answers 0, the cornered line, the place line, the verdict line,
  `fplace` 8, `f10` 0, the ratio test answers 0, and a later ask in that fight changes nothing; (b) a new fight: "give
  way (a rival's escape)" and the straight point; (c) no escape start, no candidate, no message, no "judged as his
  gang" line; (d) a fight 300 units out: three away points, cornered at the fourth ask; (e) `fCornerNear` 0: where he
  stands at 400 and 300. (f), the man whose escape runs, is (11h), unchanged; (g) is (11h4), unchanged (its distances
  are 2,000 and more, and indoors the player is in another space). Found dead after cornering was not staged in the
  stub: the record's end and the `gone` message are not changed by this build.
- 2,496 checks (1,222 host, 1,274 stub), 0 failures, no compiler warning (`build/build41-fourth.log`).
- The DLL: 478,208 bytes, SHA-256 starts 95A3EE5A6C6904F9, staged in `dist/NVCombat`. The third build kept as
  `build/prev/NVCombat.v41-third-build.dll` (477,184 bytes, EC9ACAEB308B340D).

## Version 42 (2026-12-22): the charge and the far shot (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 42, to build: the charge and the far shot" (steps 1 to 9), from "The
first build, designed".

Why: in the plays of versions 40 and 41, 33 of 41 melee Fiends who went for the player were at full health in their last
row, and 9 came within 300 units. They ran across open ground at a drawn gun. The profile's range factors let a man
with a 9 mm pistol fire at any distance his projectile reaches.

- Two rules under a new section `[Tactics]`, both 0 as built. Both read F10's record, so they need `[F10] bOn`; a note in
  the log says so when it is off. With both at 0 none of the four new calls is patched and version 42 does what version
  41 does, apart from the CSV's new columns.
- `bMeleeHold`: a person (an NPC of a kind with a mode, in high process, no teammate) with a melee weapon or bare hands
  whose target has a gun drawn. The step is made at F10's verdict (`TacticsRead`, `tac::Step`); the first rule that
  matches wins: his patience is over (`fMeleeHoldTime` times 0.5 + J held seconds: free for the rest of the fight); the
  target is within `fMeleeRush`, or a hit damaged him in the last 8 s, or another melee man of his group was within
  `fMeleeRush` of the same target in the last 8 s and he is within `fMeleeJoin` (he rushes, and goes on for 8 s); a gun
  man of his group stands within `fMeleeFireCover` of the target (free); he is within 1.5 times `fMeleeRush` and not held
  yet (free); the gun points at him (held); it turned away less than `fMeleeLookAway` ago (still held); else free. The
  player's gun points at him within `fMeleeView` degrees of the look heading, an NPC's when he is that NPC's target.
- While he is held the blow's cost is FLT_MAX at 0x97B4B4 (CombatActionAttackMelee) and 0x97B5F1
  (CombatActionAttackHandToHand), as long as he stands farther than `fMeleeRush` from his target at the call. KillTarget
  then has no plan and the engine takes HideFromTarget. At FindCombatLocation's call with place type 10 he gets the
  engine's cover when it lies within `fMeleeCoverMax` of him, else his own position; no ally, destination or home. An
  escape goes before the hold. Type 12 is as in version 41.
- `bRange`: after the engine's range function 0x9A9180 at 0x9D0CA2 (CombatProcedureAttackRanged) and 0x9D3C88
  (CombatProcedureEngageTarget), for such a person with a weapon of type 3 to 9: the maximum is at most `fRangeClose`
  times the weapon's record maximum, the absolute maximum at most `fRangeFire` times it, the minimum at most half the
  new maximum. The function's entry and its other three callers are not touched.
- The squad CSV has eight more columns after `fhold`: `tref` and `tdist` (his controller's target and its distance, -1 in
  another space), `wtype` and `wmax` (the weapon in his hands, -1 and 0 for none), `act` (his animation action, -1 when
  not in high process), `mh` (0 none, 1 held, 2 free, 3 rush), `mhw` (the reason's number, `tac::Reason`), `rcap` (the last
  absolute maximum the range rule gave him). 64 columns.
- Log: the settings line "settings: tactics (version 42)" after each read, with the state of the four calls; under
  `bLog` "tactics melee" per change of state, "tactics hide place" per place given (the same answer within a second
  writes none), "tactics range" once per weapon form and call. The exit line counts blows refused, hide places and ranges
  cut.
- `src/tactics_math.h`, new: both rules without a read of the game. `src/engine.h`: the four calls with the bytes round
  them, compared with the image by `reference/wildcard/f13/build/sites.py`. `src/config.h`, `NVCombat.ini`: the twelve keys.
- `tools/f13_play.py` reads a play's CSV and log for both rules.
- Tests: host, each rule with the one before it not holding, the band, the patience at three values of J, the bearing
  across north and south, the stamps, the range rule, the keys' limits and the shipped INI. Stub: the four calls at 0
  and 1, who is held and who is not, the blow at the call, the hide place for each of the engine's answers, the reasons, the
  ranges, a fault, the lines and the new columns.
- 2,548 checks (1,244 host, 1,304 stub), 0 failures, no compiler warning (`build/build42.log`).
- The DLL: 490,496 bytes, SHA-256 starts 655BB5277D283EB6, staged in `dist/NVCombat`. Version 41's fourth build kept as
  `build/prev/NVCombat.v41-fourth-build.dll` (95A3EE5A6C6904F9).
- Not run in the game yet.

## Version 43 (2026-12-22): the hold closed (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 43, to build: the hold closed" (steps 1 to 8), from "After the first run,
decided".

Why: in version 42's first run a man was held in 12 of 12 rows without a line of sight to the player, and a held man took
dynamite in hand, left the rule and ran in to throw.

- Three keys in `[Tactics]`: `bHoldSight` 0, `fHoldSightTime` 3 (0.5 to 30), `bHoldThrown` 0. Both rules need `bMeleeHold`; a
  note in the log says so when it is off. With both at 0 version 43 does what version 42 does, apart from two CSV columns.
- `bHoldSight`: "the gun points at him" also needs a line of sight between the two, in either direction, in the last
  `fHoldSightTime` seconds. The call of the sight formula (0x8A152D, version 28's) notes it: a pair that is a man and his
  target at his last verdict gets the time of its row and of its last row with a line of sight in the man's record. Other
  pairs cost a walk through 96 places and no lock. The formula's arguments and answer stay. Without a row in the window,
  without the hook or after its faults the gun's direction decides alone. A held man with the gun on him and no line of
  sight is free at that verdict (`mhw` 11). A gun that turns away keeps `fMeleeLookAway`, seen or not.
- `bHoldThrown`: a man with a grenade (weapon type 10) or a thrown weapon (13) in hand is of the rule; mines (11, 12) are
  not. A held man gets FLT_MAX as the cost of the grenade attacks too, beyond `fMeleeRush`: at 0x97BBA4 (the grenade attack
  and the one from cover share this cost), 0x97B9BF (the one that flushes a target) and 0x97C6E7 (the move with a grenade
  attack). The three calls are patched at the first read with `bMeleeHold` and `bHoldThrown` at 1.
- The squad CSV has two more columns after `rcap`: `tlook` and `tsee`, the seconds since the pair's last sight row and since
  its last one with a line of sight, -1 for none in this fight. 66 columns. They stay -1 with `bHoldSight` 0.
- Log: a second settings line, "settings: tactics, the hold closed (version 43)", with the state of the three calls (one
  line holds 1,023 characters); "tactics melee" ends with the last line of sight; the exit line counts the grenade attacks
  refused.
- `src/engine.h`: the three calls with the bytes round them, compared with the image by
  `reference/wildcard/f13/build43/sites.py`.
- `tools/f13_play.py`: the hold's line by rule, the line of sight's line, the count for ActivateCombatItem.
- Tests: host, the aim without a line of sight, the window at 2.9 and 3.1 s, the times, the thrown types, the keys. Stub:
  the rows of the pair in both directions and of other pairs, out of sight and back, the thrown types, the three calls in
  each case of the blow's, a thrower's stamp, the keys at 0.
- 2,570 checks (1,251 host, 1,319 stub), 0 failures, no compiler warning (`build/build43.log`).
- The DLL: 494,080 bytes, SHA-256 starts E48ACB84C952426C, staged in `dist/NVCombat`. Version 42 kept as
  `build/prev/NVCombat.v42.dll` (655BB5277D283EB6).
- Not run in the game yet.

## Version 44 (2026-12-22): the ground (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 44, to build: the ground" (steps 1 to 8), from "What goes in before the
play, decided", items 4 and 5.

Why: a held melee man had the engine's cover or the spot he stood on, often in plain view, and every gang fought the same way.

- Twelve keys in `[Tactics]`. `bGround` 0 needs `bMeleeHold`; `bPatterns` 0 needs `bGround`; a note in the log says so. With both
  at 0 version 44 does what version 43 does, apart from four CSV columns. No call site is added.
- `bGround`: at FindCombatLocation's call with place type 10 a held man gets a point his target cannot see. In this order
  (`iGroundSources`): where he, or a man of his gang with the same target, stood without a line of sight in the last 20 s
  (noted at the sight formula's call); outdoors 24 points round him at 0.25, 0.5 and 0.9 of `fGroundMax`, nearest first; the
  engine's cover within `fGroundMax`; else where he stands. The point stays the same from ask to ask. While he has one,
  reason 11 (out of the target's sight) does not free him.
- A place ends when the target sees it (one view test a second on his way; after the arrival a sight row with a line of
  sight, from 1 s on), when the hold ends, or when his plan's goal is not HideFromTarget or Ambush within 3 s. After three
  such failures he has version 43's rules for the rest of the fight. One search per man in 3 s, `iGroundRays` view tests an
  ask, 200 a second for all.
- `bPatterns`: each gang and target draws Run, Creep, Round or Wait from the judgement J of the man at whose verdict it is
  drawn (`tac::PatternWeights`), kept until 30 s after its last use. Creep and Round hop to the next hidden point after
  `fHopRest`. Wait holds a man between 1.5 times `fMeleeRush` and `fWaitNear` whatever the gun does (`mhw` 12); a near
  target, a hit or a patience that ends sends the whole gang in for 8 s (`mhw` 13), and it has Run from then on.
- Three engine functions are called, each only while its first 16 bytes are as read, outside the squad lock and behind a
  guard of their own (the third "GROUND FAULT" turns `bGround` off for the session): the view test 0x9A7940, the terrain's
  height 0x4572E0, the cover search 0x99B8E0. The height function can make a land record for a cell that has none, so the
  plugin looks first that the point's cell is in the grid, outdoors, loaded and has its land's data; other points are left out.
- The cover search is asked alone only when the engine answered with an ally: for every other answer the engine has just
  asked it itself.
- A Round hop from the ring is possible only up to about 2,710 units from the target: farther off, no ring point within
  `fHopMax` 900 turns him 15 degrees without taking him over 100 units farther away. He stays at his place there.
- When a gang man comes within `fMeleeRush`, the others rush with reason 4 (he joins), which stands before 13 in the order;
  13 is seen after a hit or a patience that ends.
- The squad CSV has four more columns after `tsee`: `pat` (-1 none, 0 Run, 1 Creep, 2 Round, 3 Wait), `gsrc` (0 none or where he
  stands, 1 his unseen place, 2 a comrade's, 3 the ring, 4 the engine's cover), `gdist` (to his place, -1), `ghid` (the last
  view test: 1 hidden, 0 seen, -1 none). 70 columns. `fplace` 11 is "hidden ground".
- Log: a third settings line, "settings: tactics, the ground (version 44)", with "as read" or not for each function; under
  `bLog` "tactics pattern", "tactics ground" (searches and changes of a place) and "tactics hop"; an exit line of its own.
- `src/config.h`: the INI reader holds 384 keys (256 before); the file has 254.
- `reference/wildcard/f13/build44/`: the four reads (`reads.md`) and `sites.py`, which compares the first bytes.
- `tools/f13_play.py`: the ground's and the patterns' blocks with their pass lines.
- Tests: host, the step, the gangs, the weights and the draw, the ring, the class tests at their limits, the man's place, the
  keys. Stub: the three functions with their first bytes, the search from each source, a place seen, failed, taken and
  reached, the cells without a height, the budgets, Wait's go, the hops, three faults.
- 2,613 checks (1,277 host, 1,336 stub), 0 failures, no compiler warning (`build/build44.log`).
- The DLL: 514,560 bytes, SHA-256 starts AEDCBB3295B00A0C, staged in `dist/NVCombat`. Version 43 kept as
  `build/prev/NVCombat.v43.dll` (E48ACB84C952426C).
- Not run in the game yet.

## Version 45 (2026-12-22): the shooter's place (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 45, to build: the shooter's place" (steps 1 to 7), from "What goes in before
the play, decided", item 6.

Why: the engine sends a man round the target's flank only when it finds a cover edge there, so the flank role had a plan in 100
of 7,859 rows. Men with a gun fought straight on.

- Nine keys in `[Tactics]`: `bFlankPlace` 0, `bFlankShort` 0 (needs `bFlankPlace`), `bHighGround` 0, `fShortGun` 1024,
  `fLongGun` 1500, `fHighMin` 150, `fHighWalk` 1500, `fRoleTime` 25, `bDebugRoles` 0. They do not need `bMeleeHold`. With the
  first three at 0 version 45 does what version 44 does, apart from three CSV columns.
- `bFlankPlace`: the call of the cover search in FindCombatLocation (0x99AF40). The engine's search runs first. When it answers
  0 to an ask of type 4 (flank) by a man with a gun in hand and the flank role, he gets the first of six points round the target
  from which he would see it: turned 70, 100 and 45 degrees to his side, then to the other; at 0.8 times his closing distance
  (record maximum times `fRangeClose`) or his own distance, whichever is lower, and not under 600. The point stays the same
  while the target is within 600 units of where it stood. Types 2 and 5 and the engine's own cover are not changed.
- `bFlankShort`: a man with a short gun (record maximum up to `fShortGun`) beyond 1.3 times his closing distance, with
  another man of his group in the fight, may get the flank role from the plugin, by one draw a fight against 0.3 + 0.5 J.
- `bHighGround`: a man with a rifle (types 5 to 7, from `fLongGun` on), outdoors, may get it likewise, against 0.2 + 0.6 J. His
  point is the highest of the 24 ring points with a view of the target: `fHighMin` over its feet, 100 over his own, at least
  1,500 from it and within his closing distance. The farthest ring point is 0.9 times `fHighWalk` from him, as in version 44.
- The role reaches the planner at 0x9AAC5B, in the world state's build: property 0x13 becomes 1 when no strategy of the group
  runs. The handler reads a small table without a lock; an entry holds for `fFresh` after the man's last verdict.
- Who may get a role: an NPC of a kind with a mode, in high process, no teammate, whose verdict is to fight, with a living
  target in his space, no strategy running in his group and no enemy within 384 units.
- A role ends within 200 units of his place, with an enemy within 384, after `fRoleTime`, with another weapon, without a Flank
  plan for 3 s, without high ground, when a strategy of the group's starts, or when the line above no longer holds. No new one
  for 30 s, unless he has moved 500 units; after two without a plan none in that fight.
- The view test is asked with the man as the looker. Where his own body stands in the way the same line is asked from the
  target with him as the target actor. It shares version 44's budgets (`iGroundRays` an ask, 200 a second).
- A fault count of its own: the third "SHOOTER FAULT" turns the three keys off for the session.
- The squad CSV has three more columns after `ghid`: `prole` (0 none, 1 the flank for a short gun, 2 high ground), `fpsrc` (0
  none, 1 a side point, 2 high ground, 3 a cover the engine found for him), `fpdist` (to it, -1). 73 columns. The `role`
  column stays the engine's.
- Log: a fourth settings line, "settings: tactics, the shooter's place (version 45)"; under `bLog` "tactics role" and "tactics
  flank place"; an exit line, "tactics roles".
- `reference/wildcard/f13/build45/`: the reads (`reads.md`) and `sites.py`, which compares the bytes with `src/engine.h`.
- `tools/f13_play.py`: the shooter's block with its pass lines.
- Tests: host, the distances, the six points, who may get a role, the filter and order of high ground, each end, the draw, the
  keys. Stub: the role in the world state (the game's own setter runs), the points and their order, each end, the engine's flank
  role, high ground, the view test both ways, three faults.
- An old fault of the stub test is mended: the rivals' part cleared six places of a list with three and wiped the group's
  target count, so the [Tactics] part ran without the group's enemy.
- 2,652 checks (1,297 host, 1,355 stub), 0 failures, no compiler warning (`build/build45.log`).
- The DLL: 531,456 bytes, SHA-256 starts A65BB5B012B0F9AD, staged in `dist/NVCombat`. Version 44 kept as `build/prev/NVCombat.v44.dll`
  (AEDCBB3295B00A0C).
- Not run in the game yet.

## Version 46 (2026-12-22): by kind (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 46, to build: by kind" (steps 1 to 4), from "What goes in before the play,
decided", item 7.

Why: a gang's pattern, a gun man's role and a held man's patience followed the judgement J alone, so a Fiend and a Legion man of
the same J fought alike.

- One key in `[Tactics]`: `bByKind` 0. With it at 0 version 46 does what version 45 does. No call site and no CSV column is added.
- A K line of `NVCombat_F10.txt` has six fields or thirteen. The seven after `recover`: the weights of Run, Creep, Round and Wait (0
  or more, their sum above 0), the flank's chance and high ground's (0 to 1), a factor on the hold's patience (0.25 to 4). Another
  number of fields, or a value outside its range, is a line not understood. An older table, with six fields a line, still reads:
  its kinds have the formulas. An older DLL reads the new table too: it stops after the sixth field's value.
- With `bByKind` 1 and a kind that has the fields: the gang's pattern is drawn from the weights of the kind of the man at whose
  verdict it is drawn, the two roles' chances take the place of 0.3 + 0.5 J and 0.2 + 0.6 J, and `fMeleeHoldTime` times 0.5 + J is
  multiplied by the factor. `iDebugPattern` and `bDebugRoles` go before the table as before.
- The values (29 of the 94 kinds; every other kind keeps the formulas):

  | Kind | Run | Creep | Round | Wait | Flank | High | Patience |
  |---|---|---|---|---|---|---|---|
  | fiend | 25 | 20 | 20 | 35 | 0.5 | 0.2 | 0.9 |
  | crazed_addict | 60 | 15 | 10 | 15 | 0.2 | 0.1 | 0.6 |
  | raider | 30 | 25 | 20 | 25 | 0.4 | 0.3 | 1 |
  | jackal | 25 | 20 | 20 | 35 | 0.4 | 0.3 | 1 |
  | viper | 25 | 25 | 20 | 30 | 0.5 | 0.3 | 1 |
  | powder_ganger | 30 | 25 | 25 | 20 | 0.4 | 0.3 | 1 |
  | freeside_thug | 45 | 20 | 25 | 10 | 0.3 | 0.1 | 0.8 |
  | slaver | 25 | 25 | 30 | 20 | 0.5 | 0.4 | 1 |
  | great_khan | 15 | 30 | 35 | 20 | 0.6 | 0.5 | 1.1 |
  | white_legs | 20 | 30 | 30 | 20 | 0.6 | 0.5 | 1 |
  | dead_horses | 10 | 30 | 25 | 35 | 0.6 | 0.7 | 1.2 |
  | sorrows | 10 | 30 | 25 | 35 | 0.6 | 0.7 | 1.2 |
  | marked_men | 20 | 35 | 35 | 10 | 0.7 | 0.5 | 1.1 |
  | legion_recruit | 25 | 35 | 30 | 10 | 0.6 | 0.3 | 1 |
  | legion_line | 10 | 40 | 40 | 10 | 0.7 | 0.4 | 1.2 |
  | legion_elite | 5 | 35 | 45 | 15 | 0.8 | 0.5 | 1.3 |
  | legion_scout | 5 | 30 | 30 | 35 | 0.8 | 0.8 | 1.4 |
  | ncr_rear | 25 | 35 | 25 | 15 | 0.4 | 0.4 | 1 |
  | ncr_trooper | 10 | 40 | 35 | 15 | 0.6 | 0.6 | 1.2 |
  | ncr_heavy | 10 | 45 | 30 | 15 | 0.3 | 0.3 | 1.2 |
  | ncr_recon | 5 | 30 | 35 | 30 | 0.8 | 0.9 | 1.4 |
  | ncr_ranger | 5 | 25 | 35 | 35 | 0.8 | 0.9 | 1.5 |
  | bos_knight | 10 | 45 | 35 | 10 | 0.6 | 0.4 | 1.2 |
  | bos_paladin | 10 | 45 | 35 | 10 | 0.6 | 0.4 | 1.2 |
  | enclave_remnant | 5 | 40 | 40 | 15 | 0.8 | 0.6 | 1.3 |
  | mercenary | 15 | 35 | 30 | 20 | 0.6 | 0.5 | 1.1 |
  | caravan_guard | 15 | 35 | 30 | 20 | 0.6 | 0.5 | 1.1 |
  | security | 15 | 35 | 30 | 20 | 0.6 | 0.5 | 1.1 |
  | deserter | 15 | 35 | 30 | 20 | 0.6 | 0.5 | 1.1 |

- Their source is `reference/wildcard/f13/bykind/doctrine_fields.txt`. `python tools/f13_bykind.py` writes them onto the K lines and
  leaves every other line as it is, byte for byte; run twice it gives the same file. To change a value: change that file and run
  the tool. `tools/f10_table.py` writes six fields a line, so the tool runs again after it.
- Log: a fifth settings line, "settings: tactics, by kind (version 46)"; one line after the table is read with the number of kinds
  that have the values; "tactics pattern" and "tactics role" say "from the table, J" or "from the formula at J".
- `tools/f13_play.py`: block 9, the gangs' patterns per kind beside the share their weights give; it takes version 46's logs.
- Tests: host, the K line's forms and errors, the draw's shares, the chances, the patience, the plugin's own table with thirteen and
  with six fields. Stub: a kind with the fields and one without, the key at 1 and 0, for the patterns, the patience and the roles.
  `tools/test_f13_bykind.py`.
- 2,666 checks (1,307 host, 1,359 stub), 0 failures, no compiler warning (`build/build46.log`).
- The DLL: 537,600 bytes, SHA-256 starts 502B18EFD3AF9F7E, staged in `dist/NVCombat` with the new table. Version 45 kept as
  `build/prev/NVCombat.v45.dll` (A65BB5B012B0F9AD), its table as `build/prev/NVCombat_F10.v45.txt`.
- Not run in the game yet.

## Version 47 (2026-12-22): the wider rivals (F7)

Ordered in `docs/feature-plan.md`, F7, "Version 47, to build: the wider rivals" (steps 0 to 6). What was found and what differs
from the plan: "Version 47, steps 0 to 6, done", there.

Why: only the six gangs had rivals, and a returned rival came with one to three men.

- **On sight**, `[Rival] bOnSight`, 0 as built. With 1 a man starts an escape, or is noted as a candidate, only when the game's own
  rule would have him attack the player on sight. The plugin reads the rule itself, from the man's aggression and from how his
  factions stand to the player's (their entries, with the changes made in the game): aggression 1 attacks an enemy, 2 a neutral
  too, 3 everybody. A hit by the player, a crime and the present fight do not count, so a friendly faction's man whom the player
  shot does not come back with a party. Neither script command gives this answer (`reference/wildcard/f7/onsight/reads.md`).
  - The known miss: a faction that a quest makes hostile only by the mark `SetPCEnemyofFaction` reads "no".
  - Asked once per man and fight, on the main thread. Until the answer is there he is no candidate, and his group's decision on an
    escape waits.
  - With `bLog` 1, one line per man and fight: "rival on sight: <man> (<kind>, band <band>) at frame N: yes|no (aggression A,
    relation R); with the player's crimes, as GetFactionRelation: R2".
- **The bands.** `NVCombat_Rivals.txt` has 21 bands and 1,128 bases (before: 6 and 354). The new ones: the NCR, the Legion, the
  Brotherhood, the Remnants, Great Khans, Kings, Freeside thugs, Omertas, security, caravan guards, mercenaries, Boomers, slavers,
  wanderers, crazed addicts. They have rivals only with `bOnSight` 1; with 0 only version 41's six bands do.
- **The party's size.** A `B` line has a fourth field, the class: `g` a gang, `f` a faction (missing: `g`). Escorts at the first,
  second and third return: `iEscorts1` to `iEscorts3` 2, 3, 3 for a gang (before: 1, 2, 3), `iEscortsFaction1` to
  `iEscortsFaction3` 4, 5, 5 for a faction. Each man takes his own point of the player's trail from the rival's point back; when no
  point within `fSpawnMax` is left, the others stand beside the last one, 120 units apart.
- **The save.** The co-save record `NVRV` is version 2 (six men per party, 24 left behind). Version 47 reads versions 1 and 2 and
  writes 2. **A save made with version 47 and loaded with version 46 or an older one down to 38 loses its rivals, and nothing
  else.**
- If the read of the rule faults, one "rival: OFF for the bands beyond the six gangs'" line is written: those bands have no new
  rivals until the game is started again, and the six gangs go on as in version 41, without the test.
- With `bOnSight` 0 and version 41's table, version 47 does what version 46 does, except the record's version and the escorts.
- `tools/f7_table.py`: a `G` line with the name `*` takes every full name of its kind. Left out of every band and listed by the run
  (`reference/wildcard/f7/table-run-47.txt`): bases whose traits come from a leveled list, corpses, children, and, for a `*` line,
  single persons. A band left with fewer than three bases stays out. `tools/test_f7_table.py`.
- 2,696 checks (1,316 host, 1,380 stub), 0 failures, no compiler warning (`build/build47.log`).
- The DLL: 542,208 bytes, SHA-256 starts 6B2EA04BBE22518F, staged in `dist/NVCombat` with the new table. Version 46 kept as
  `build/prev/NVCombat.v46.dll` (502B18EFD3AF9F7E), its rivals table as `build/prev/NVCombat_Rivals.v46.txt`.
- Run in the game once, in the copy (2026-12-22): 0 faults ("The short start, done" in `docs/feature-plan.md`, F13).

## Version 48 (2026-12-22): the hop's ask (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 48, to build: the hop's ask, the seen hold, the Round's reach" (steps 1 to 7),
from "After the short start, decided", items 3 and 5 to 7.

Why: a man at his hidden place needs no move, so the engine asked nothing more for him, and Creep, Round and Wait played like Run
until the gun turned away.

- One key in `[Tactics]`: `bHops` 0, which needs `bPatterns`; a note in the log says so. With it at 0 version 48 does what version 47
  does, apart from the two rules without a key below.
- `bHops`: the word at 0x108CDD8 (`CombatActionHide`'s execute function, 0x97D2D0) is replaced, once, and only while it holds the
  engine's function with its first bytes as read. The handler calls the engine's function first, in every case. Then the Hide it has
  made gets `fHopRest` as its time and its byte +0x3D becomes 1, which makes the engine drop the place at the timer's end, so that
  the next plan asks for one. This is done only for a held man with a fresh verdict whose gang's pattern hops at his distance
  (`tac::HopLook`: Creep, Round, Wait beyond `fWaitNear`), and only on a Hide procedure in its state 0.
- With `bHops` a hop is due `fHopRest` less 1.5 s (`kRestSlack`) after the arrival. The arrival is noted up to one verdict late and
  the ask comes at the Hide's end.
- Without a key: **a place holds a man out of sight only when his target has seen him in this hold.** Such a man has the new reason 14,
  "hidden: the gun is on him and he is out of sight at his place", in the place of 8. A man held by the direction alone and never seen
  is free at his next verdict with reason 11, place or not. The mark ends with the hold and with a change of target.
- Without a key of its own (under `bPatterns`): **a Round man beyond the Round's reach hops as Creep.** `tac::RoundReach` computes the
  reach when the settings are read: 2,710 units with the built values. The hop's line says "Round, beyond its reach".
- A guard of its own: the third "HOP FAULT" turns `bHops` off for the session.
- Log: a line "settings: tactics, the hops (version 48)" with the slot and the function; under `bLog` "tactics rest", 200 at most; an
  exit line "tactics hops: N Hides set to fHopRest; N hop faults". No new CSV column: `mhw` carries 14.
- `reference/wildcard/f13/build48/`: the three reads (`reads.md`) and `sites.py`, which compares the word, the bytes and the fields.
- `tools/f13_play.py`: rows with `mhw` 14 are hidden rows and rows with 12 ambush rows, not runs; a long hold with such rows is
  hidden. New: the rests, the hops a man and the Round men who hopped as Creep; the men freed by reason 11 at the verdict after their
  held line. A "HOP FAULT", or a slot not installed with `bHops` 1, is not passed.
- Checks of version 47 that changed, all by the two rules without a key:
  - host, "44 ground: an aimed man out of sight at a place of the rule is held": he is seen first, and the reason is 14;
  - stub, "the ground: taken when the plan hides him, arrived": likewise;
  - stub, the Round hop from 3,375 units, which found no point: now a Creep hop;
  - stub, the counts in the ground's exit line, and the host's count of keys (38).
- 2,711 checks (1,324 host, 1,387 stub), 0 failures, no compiler warning (`build/build48.log`).
- The DLL: 545,792 bytes, SHA-256 starts DDEF2EC131E27BBE, staged in `dist/NVCombat`. Version 47 kept as `build/prev/NVCombat.v47.dll` (6B2EA04BBE22518F).
- Run in the game once, in the copy (2026-12-22): three hops, 0 faults ("Version 48's short start, done" in `docs/feature-plan.md`, F13).

## Version 49 (2026-12-23): the man with an enable parent is put away (F7)

Ordered in `docs/feature-plan.md`, F13, "Version 49, to build" (steps 1 to 6), from "After the long play, decided", items 4, 5 and 7.

Why: three of four placed Fiends have an enable state parent. Such a man stayed at his place after "got away from you", and a
rival who got away in the yard outside Vault 3 waited for that yard and did not come back.

- Two keys in `[Rival]`, both 0 as built: `bParentedAway` (it needs `bParented` 1; a note in the log says so) and `bParentWorld`. With
  both at 0 version 49 does what version 48 does; the table has no Legion band.
- `bParentedAway`: the original with an enable parent is put away by the engine's function 0x5AA500, which `Disable` itself calls
  after its check for a parent. Same second, same conditions as `Disable` for the others. The disabled bit is read at the next ticks.
  - The hold: his put state is 4 (`kPutHeld`). Each second he is looked up. Switched on again, by a load or by his parent, he keeps
    away as an original that stays, and he is put away again when the conditions hold. Found dead, the record ends with the message.
  - Five put-aways of one original within 600 s; at the sixth the hold is given up and he stays. A load starts this count anew.
  - The bit not set 3 ticks after the call: the "rival FAILED" line, and he stays.
  - When the record ends, nothing is done to him.
  - The call is made only while the function starts with its ten bytes as read, under a fault guard. The third "RIVAL LIST FAULT" turns
    the key off for the session.
  - A direct call does not send xNVSE's event `OnDisable`, which `Disable` sends.
- `bParentWorld`: a rival returns in the worldspace he got away in or in one of its parents, at most four up. A man of the yard
  00148C05 returns in the Mojave too; a man of the Mojave does not return in a yard or a town. His party is not called off there: the
  hunt's test for "lost" follows the same rule.
- The co-save record keeps version 2. **A save made while an original is held away (put state 4), loaded with version 47 or 48, loses
  its rivals, and nothing else.** A save without such a man is read as before.
- `NVCombat_Rivals.txt`: the Legion's band is out, because its 18 bases are all Centurions. 20 bands, 1,110 bases, 485 names. Its lines
  stand as comments in `reference/wildcard/f7/rivals_src.txt`. The run: `reference/wildcard/f7/table-run-49.txt`.
- Log: the line "settings: rival (version 49)" with both keys and "as read" for 0x5AA500; under `bLog` one line each for the
  put-away with its bit, "still switched off after the load", "is switched on again", "is put away again", the worldspace's parents, and a
  return in a parent; an exit line "rival list: N put-aways by the engine's list, N times found switched on again; N faults".
- `reference/wildcard/f13/v49/`: the reads (`reads.md`), `sites.py` and `world_parents.py`.
- The stub test runs in three parts at the same time (`test/run_stub.ps1`: core, rivals, tactics), because one process took over 10
  minutes. `build/stub/test_stub.exe` on its own still runs all of it. The parts share the load and the squad block, so those checks run
  three times.
- 2,740 checks (1,332 host, 1,408 stub, each counted once), 0 failures, no compiler warning (`build/build49.log`).
- The DLL: 551,936 bytes, SHA-256 starts C93C780727C2DD04, staged in `dist/NVCombat` with the new table. Version 48 kept as
  `build/prev/NVCombat.v48.dll` (DDEF2EC131E27BBE), its rivals table as `build/prev/NVCombat_Rivals.v48.txt`.
- Not run in the game yet.

## Version 50 (2026-12-23): the hold by sight (F13)

Ordered in `docs/feature-plan.md`, F13, "Version 50, to build" (steps 1 to 5), from "After the long play, decided", item 6.

Why: in the long play the knife men were held in 23 % of their far rows. In 35 % the gun did not point at them, so nothing held them.

- Two keys in `[Tactics]`: `bHoldSeen` 0, which needs `bPatterns`, `bGround` and `bMeleeHold` (a note in the log says so), and
  `fFlankFar` 3500 (1000 to 20000). With `bHoldSeen` 0 and `fFlankFar` 20000 version 50 does what version 49 does. With the built
  3500 the short gun's flank starts nearer than in version 49.
- `bHoldSeen`: a melee man whose gang's pattern is Creep, Round or Wait is held once his target, gun drawn, has had a line of sight on
  him in `fHoldSightTime`, wherever the gun points. The new reason 15 is "his gang keeps to hidden ground: the target has a line on
  him". Hidden at his place he stays held with reason 14. In `tac::Step` the rule stands after the ambush band's and before the aim's.
  - Not for 20 s (`kNoGroundWide`) after a search near him that found no hidden ground.
  - A man whom reason 15 held and whom no rule holds now is free at once, without `fMeleeLookAway`.
  - The rush, the fire cover and the patience end this hold as they end the others. A Run gang keeps the aim test alone.
- The lines of sight are now also read with `bHoldSight` 0 while `bGround` has them noted, because `bHoldSeen` needs them. No older
  rule reads them in that case.
- `fFlankFar`: the short gun's flank role is drawn only within this of the target. The draw waits until then; it stays one draw a man
  and fight.
- Log: a line "settings: tactics, the hold by sight (version 50)" with both keys. The line of a search for high ground says how many of
  the ring's 24 points each test dropped: too low over the target, too low over him, nearer than 1,500, beyond his closing distance, no
  view, and no height, near a failed place, not tested. A point counts under the first test it did not pass.
- No call site, no engine function and no CSV column is added; `mhw` carries 15.
- `tools/f13_play.py`: an attack row within 2 s after a man's first row with a new target is not held against the far shot's line; a held row
  within `fMeleeRush` fails only when the man's row before it was within it too; reason 15 is a row in sight; block 10 prints the far
  rows by reason beside version 48's long play. The long play's two starts, which failed, now pass, and block 10 gives the numbers
  of `reference/wildcard/f13/after-long-play/far_rows.txt`.
- Checks of version 49 that changed: the host's count of keys (40), the count of "tactics rest" lines (7, from the new scene), and the
  version 45 scene, which has `fFlankFar` 5000 because its men stand farther than 3,500.
- 2,757 checks (1,344 host, 1,413 stub, each counted once), 0 failures, no compiler warning (`build/build50.log`).
- The DLL: 553,984 bytes, SHA-256 starts BB628A84BC5777A6, staged in `dist/NVCombat`. Version 49 kept as `build/prev/NVCombat.v49.dll`
  (C93C780727C2DD04). Both tables are version 49's.
- Run in the game once, in the copy (2026-12-23): 0 faults, a man held by sight, put away, put away again after a load, back with two
  men ("Version 50's short start, done" in `docs/feature-plan.md`, F13). A man who escapes while he is held keeps `mh` 1 in the CSV.

## Version 51 (2026-12-28): camera sliders on the pause menu's Tweaks page

Ordered in `docs/player-presets-camera-health.md`, Part 2 (steps C0 and C1).

- `NVCombat.json` is a page of lStewieAl's Tweaks (pause menu, Settings, Tweaks: "NVCombat camera"). It goes to
  `NVSE\Plugins\Tweaks\MenuConfig\`. One switch and seven sliders; their section in `nvse_stewie_tweaks.ini` is `[NVCombat Camera]`:
  `bEnable`, `fDistance`, `fDrawnDistance`, `fStrength`, `fFOV`, `fFirstFOV`, `fSide`, `fHeight`. Without lStewieAl's Tweaks there is
  no page and nothing changes.
- While `bEnable` is 1 each value takes the place of its key in `NVCombat.ini` (`WithMenu` in `config.h`): `[Camera] fRestDistance`,
  `[Dynamic] fDrawnDistance`, `[Dynamic] fStrength`, `[Camera] fRestFOV`, `fRestSide` and `fRestHeight`. The two aim zooms are worked out
  again from the new rest FOV, so the aim FOVs stay those of `NVCombat.ini`. A missing value leaves its key; a value outside the slider's range is cut
  to it. `NVCombat.ini` stays the source of every other key. `[Camera]` and `[Dynamic]` must be on for their sliders to act.
- `fFirstFOV` is new: the world FOV in first person (`FirstFov` in `camera_math.h`). It replaces the value only in the engine's SetCameraFOV
  calls, as the third-person FOV does; `fDefaultWorldFOV` is not written, because the arms' FOV at
  the sights is worked out from it. The engine zooms to the weapon's sight FOV, an absolute value (0x95DE30), so the slider's share is taken away on the
  way there: at the sights, under a scope, in VATS and in a dialogue the picture is the engine's. The Pip-Boy's own FOV is not touched.
  B42 Optics' lenses are the exception: B42 sets the weapon's sight FOV to the world FOV, so the slider's value holds around the lens.
- The plugin reads the menu's file when its write time changes, at most twice a second, in camera frames. No camera frame runs behind the
  pause menu, so a new value acts when the game goes on.
- After all plugins loaded the plugin writes the keys the section lacks, with the values of now and `bEnable` 0, because the menu shows a
  missing key as 0.
- Log: "menu sliders: N missing keys written", "settings: menu sliders ..." with the seven values, and "settings: with the
  sliders: ..." with what they give.
- Release 0.51.0 ships `NVCombat.json` (`FILES` in `tools/make_release.py`).
- Built 2026-12-28: 557,056 bytes, SHA-256 starts AF5336AC8E7AC534, no compiler warnings; host test and the stub test's three parts
  passed (`build/build51.log`). Installed in the needs-on profile.
- In the game (2026-12-28, two starts): the page, the writing of the values, the switch without a restart, and the first-person FOV at 80, 90
  and 100 with an SMG and a sniper rifle work as described. Not tried: the engine's own scope picture (scope flag 1); a lens' magnification at
  two slider values was not measured. One crash while a gun was equipped by console, cause not known. Details in the plan, "State of C0 and C1".

## The second plugin: `zMUAnimList.dll` (not part of NVCombat)

A separate xNVSE plugin of this project, in the frozen needs-on profile since 2026-12-15. It writes the right "is
this list empty" test at the game's address `0x8256D0` over the faulty one that Stewie's Tweaks 9.70 writes there
under `[Inlines] bMisc = 1`. The fault cut the game's lists of animation files while the data loaded, and then the
player could not draw a weapon in some starts. The note for readers outside the project is
`docs/findings/list-empty-test.md`; the decisions are D27 to D30 of `docs/modern-into-needs-on.md`.

- Files: `src/animlist.cpp` (the plugin; its head comment lists every log line), `src/animlist_rule.h` (the rule for
  the passes and the fix's choice), `test/test_animlist.cpp` (host test of the rule), `build_animlist.cmd` (runs the
  host test, builds `build\animlist\zMUAnimList.dll`, stages it in `dist\MUAnimList\NVSE\Plugins`). NVCombat's build
  and DLL are not touched by it, nor it by them.
- The name starts with `z` (D30): xNVSE sends PostPostLoad to its listeners in load order, which here is the order
  of the DLL file names, so the plugin's listener runs after Stewie's write. The plugin's own name, `MUAnimList.ini`
  and `MUAnimList.log` (game folder) keep the old name.
- It writes the 11 bytes only when they are exactly 9.70's run, reads them back, and writes nothing else of the
  game's code. It installs no hook.
- `MUAnimList.ini`, `[Main]`: `bFixEmptyTest` (1: the fix), `iMode` (0 off, 1 the log only, 2 the cure of D28, 3
  the probe and then the cure), `iMaxPasses`, `bWatch`. The profile has `iMode=1`, `bFixEmptyTest=1`.
- Installed by `fixes/modern-settings/build.py`, step `cure`, into `[NoDelete] MU Modern Settings` (`--mode 1 --fix
  1`); the profile's DLL is version 3, 162,304 bytes, SHA-256 starts FAFCE47A00E13526.
- Not offered as a download: by `docs/publish-order.md` C 2 that waits for the answer of FNV Wild Card's makers to
  the report (`docs/findings/wildcard-report.md`). Stewie's Tweaks 10.05 holds the right test itself.
