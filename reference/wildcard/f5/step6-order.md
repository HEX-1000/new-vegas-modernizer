# F5 trial, step 6: the order (written 2026-12-05, medium lane, Opus 5.5; updated the same day for the rerun)

The plan is `docs/feature-plan.md`, F5, "The trial, the steps", step 6, and "Step 6's stop, read and decided"
(the rerun). The driver is `tools/wc_f5.py` (its text at the top says what every command does); its stub test
`tools/test_wc_f5.py` passed after the rerun's changes (44 checks, 222 s, no game). Results go to
`reference/wildcard/f5/trial/step6/` and, written by hand, to `trial-results.md`.

The first run (2026-12-05, light lane) stopped with no cover at the wall: the pad was connected, and JIP LN's
`IsControlPressed` then reads only the pad, so W never passed the mod's entry test. Its files are in
`step6/run1/` (`raw/` with them); `spots.json` (the marks `wall` and `start`) and `run-notes.md` stay in `step6/`.
For the rerun the medium lane drives the sitting itself (the plan: the driver's steps after the entry have never
run in the game).

## Changed for the rerun (the plan's decisions 1 to 3)

1. Auto Move has no key in this profile copy: `falloutprefs.ini` has `Auto Move=00FFFFFF` (was `0010FFFF`, Q);
   the backup `falloutprefs.ini.bak-20261205-automove` is beside it. Q alone must not move the player.
2. The trial runs on keyboard and mouse with the DS4 off. `prep`, `ref` and `cover` first read JIP's
   `GetController`; anything but 0 ends the command before any key with "a pad is connected" (or "GetController
   gave no answer").
3. `cover` reads the quest's variables (1CoverQuest, `<load index>000ADD`, the index from `GetModIndex
   "TakeCoverMod.esp"`): PosX and PosX2 are set to 0 by `SetVariable` before each push and read by the game's
   `ShowQuestVars` after it (xNVSE's `GetVariable` prints nothing in the console). A push with no cover gets one
   line in the summary, `push N, no cover: ...`:
   - `pad connected`: GetController 1;
   - `the script did not see the keys`: PosX2 still 0 (script line 160 never ran);
   - `the entry was reached, the idle did not play`: PosX2 within 5 units of the player's X; the driver then types
     `EnableKey 30`, `32`, `257` and `33` (script lines 200 to 203 took them);
   - anything starting with `unknown`: a driver or read problem.
   If `SetVariable` does not show in the read, the summary's second line says `SetVariable took False` and the
   values before each push are compared instead (same lines).
4. The parse fix: "Spike is not restrained" and " is not sneaking" (and the "is" forms) are now read as
   GetRestrained and IsSneaking 0 or 1 (they were `None` in run 1).

## Against the plan, decided in the medium lane (two changes and one addition)

1. The leave is S, not Q. The script leaves cover on `IsIdlePlaying` and `IsKeyPressed 31` (S), line 239.
   `trial-facts.md` said "Q again" from line 279, which is the sneaking entry (corrected there).
2. `tgm` goes off for the three shots of each peek and on again after (the driver reads "God Mode disabled." and
   "God Mode enabled."). With `tgm` on the ammo count does not fall (NOTES.md, tool state, S2), so the plan's
   "the count of 9mm rounds falls by 3" could not be read otherwise. No enemy is placed before step 7.
3. The peek key is Left Alt (`--peek-key alt`), as the plan says for a peek read by `IsControlPressed 6`, which
   does not see the right mouse button in this copy (F6). Added: if the peek pictures show no peek and the rounds
   do not fall, the cover is run once more with `--peek-key rmb` (the script enables the right mouse button again
   in the left stand-still, line 411).

## Before

- MO2 and the game closed: nothing to do; the install of steps 3 and 5 stands. `[Debug] bLog = 1` is set
  (`python tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" show Debug`). The copy's `falloutprefs.ini` reads
  `Auto Move=00FFFFFF`.
- The DS4 off before the game starts (switched off, not only unplugged from Steam Input or DS4Windows). `prep`'s
  first console block reads `GetController`: it must print 0.
- The user starts the game (MO2, CONTINUE) and says "hazır". The game must be in front for every command: if the
  user is in the terminal, ask for Alt+Tab and wait (memory: game focus and exit). No questions to the user while
  the game is fullscreen; one line before each command says what it is for (memory: say what driven checks are
  for).

## Commands

In Git Bash, from `D:\Projects\mash-ups`, with
`export PYTHONPATH="D:/Projects/universal-modder;D:/Projects/mash-ups/tools"`,
`M="C:\Modlists\FNV Wild Card"` and `O=reference/wildcard/f5/trial/step6`. Send each command's output to a file
in the scratchpad and read it (output can be cut at 2 KB here). Each recorded command prints its summary and
writes `<name>-summary.txt`, `<name>.json`, `<name>.mp4`, `<name>-frames.csv`, `<name>-actions.txt` (clip seconds
of every step), `<name>-console.txt` and pictures `<name>_<tag>.png`.

1. `python tools/wc_f5.py --mo2 "$M" prep $O` (2 to 3 min: the console load). First wanted in its output:
   `GetController 0: no pad connected`. Wanted in its last line: `tgm True, third True, drawn True, kit short of:
   nothing`; read `prep_ready.png` (third person, 9mm Pistol drawn, the yard). Otherwise stop and report. Note:
   `prep` marks `start` again (F3Lab's own place); the mark `wall` from run 1 stands.
2. `python tools/wc_f5.py --mo2 "$M" ref $O ref0` (about 45 s and the encode). Read `ref0-summary.txt`. Wanted:
   every run's "heading vs travel median" at or under 10; the roll of Q and E about 5.9 degrees each, opposite
   signs; `Q alone: <n> units in 2 s: ok (wanted under 5)`.
3. The wall: `back $O wall` (run 1's second wall, flat concrete, `approach` was blocked there twice). Only if the
   mark is lost: find a building wall from pictures: `shot $O look1`, `turn <deg>`, `face <yaw>`, `walk W <s>`,
   `state`. Stand a few metres from it, the view square to it, then `approach` (W until blocked, at most 5 s).
   Wanted: `'blocked': True`. If not blocked, the player slides along the wall: turn 5 to 10 degrees toward square
   and try again. Then `walk S 0.5` and `mark $O wall`.
4. Three covers at the wall, `back $O wall` before each:
   - `python tools/wc_f5.py --mo2 "$M" cover $O wall1 --kind wall --peek --slide`
   - `python tools/wc_f5.py --mo2 "$M" cover $O wall2 --kind wall --peek --crouch`
   - `python tools/wc_f5.py --mo2 "$M" cover $O wall3 --kind wall --peek --lean`
   Read each summary and the pictures `_before`, `_in1` (or `_in2`), `_peek`, `_peek_after`, `_after`, and those
   of the option (`_slideA`, `_slideD`, `_crouch`, `_crouch2`, `_leanQ`, `_leanE`). "IN COVER" in the first line
   and the pose in `_in1` agree; if they do not, the picture decides and the disagreement is written down. The
   second line must read `quest <XX>000ADD, SetVariable took True`; `quest None` is a stop (medium lane).
5. A building corner: find it, square to the wall beside the corner, `mark $O corner`, then
   `cover $O corner --kind corner --peek`.
6. Something lower than the chest (a crate, a barrel, a car, a low wall), at most two minutes of looking from
   pictures: `mark $O low`, then `cover $O low --kind low --peek`. None found in two minutes: written down, left
   to the user's fight.
7. From first person: `back $O wall`, then `cover $O wallfp --kind wall --first`. Wanted in the summary: `third 0`
   after leaving and `'1'` among the third values seen (the script switches to third person and back).
8. `back $O start`, then `ref $O ref1`.
9. `python tools/wc_f5.py report $O` writes `report.md`: ref1 against ref0 by the plan's measure, the covers'
   table and the findings by the numbers. Then `NVCombat.log` in the game folder: "0 faults" wanted.
10. After the user closes the game (and MO2): the copy's `falloutprefs.ini` still reads `Auto Move=00FFFFFF`.

## Stop and report (no judgment in the light lane)

- To the heavy lane (the plan's rerun stops): `ref0` says `Auto Move still on Q`; the game wrote the old line
  back (step 10); `GetController` prints 1 with the DS4 off (a command ends with "a pad is connected", or a
  summary line `no cover: pad connected`); a `cover` that ends NO COVER with `no cover: the script did not see the
  keys` or `no cover: the entry was reached, the idle did not play`. A no-cover line on push 1 followed by a cover
  on push 2 is not a stop: it is written down for the heavy lane and the sitting goes on.
- To the medium lane: `Q alone ... NOT under 5`; a `no cover: unknown ...` line; `quest None` or `SetVariable
  took False` with values that do not explain the push.
- No cover in four pushes at the wall and the corner together (each `cover` makes at most two): the user tries
  once by hand; still none: stop, untick `[NoDelete] MU Take Cover`, heavy lane (plan, step 6 item 2).
- A command ends with a Python error, the console does not open or close, or `god mode state uncertain` is
  noted: stop and report to the medium lane with the output file. Type `tgm` by hand and read the answer before
  anything else.
- A crash or a freeze: the stop rule (`docs/wildcard-port.md`) and memory: a frozen FNV.

## Findings (the plan's list; not stops)

Each finding gets a clip of about 10 s: `python tools/clip_tools.py cut $O/raw/<name> $O/<name>_finding.mp4
<start s> <end s>`, the seconds from `<name>-actions.txt`. Then the user sees the clip and says whether to fight
anyway. The findings: the body turns or shakes in cover; the camera switches between two poses in cover; the view
ends more than 10 degrees from where it was; M3 or the camera's rest values differ after leaving (report.md's
"NOT ok" lines); a lean or a key no longer works after leaving; Auto Move left on after a leave. Every finding goes
to the heavy lane after the sitting.

Expected already from the script (lines 1854 to 1876): after the first leave the mod writes fOverShoulderPosX 40
and fOverShoulderPosZ its saved value, which is 0 unless the sneaking rifle entry saved it; `report` may then show
the camera's values "NOT ok" in ref1. That is a finding with its clip, not a fault of the driver.
