# F5 trial results: Take Cover (2026-12-05, light lane)

## Step 3, the install (done)

- Crash logs before: `overwrite\Root\Crash Logs` newest 2026-12-01 01:54; game folder's `Crash Logs` newest
  2026-12-03 20:20. No new ones.
- Backups beside the profile files: `*.bak-20261205-takecover` for `modlist.txt`, `plugins.txt`, `loadorder.txt`.
- Mod `mods\[NoDelete] MU Take Cover`: 85 files (82 `.kf`, `TakeCoverMod.esp`, `meta.ini`, `Config\Dynamic_Controller_Mod.ini`).
  First mod line of `modlist.txt`. Plugin appended to `plugins.txt` and `loadorder.txt` (236 active, as planned).
- Pad INI: a copy of Pad Tap's, one line changed, `hLBk=47` to `hLBk=16` (Q; decision 2, second row, see
  `trial-facts.md`). Diff checked.
- `overwrite`: 711 files before; still 711 before the game start. `Debug.bLog=1` set.

## Step 5, the load (done, game started 00:54, read 01:14)

- `nvse.log`, `jip_ln_nvse.log`, `JohnnyGuitarNVSE.log`: no line names a Take Cover file or script.
- `kNVSE.log`: no line with "covermod"; no error on the mod's paths. (kNVSE reads its animations by idle form, the
  log has 1818 lines, none about the mod.)
- `NVCombat.log`: version 33; every site line "as read" or "owned by ..., patched"; 0 lines with "NOT as read" or
  "FAILED". The game ran about 19 minutes without a crash log (`CrashLogger.log` 0 bytes).
- The mod's own start message: none seen (not looked for in the game).
- The game was at the user's save (first person, Hunting Shotgun, a wooden walkway) when read.

## Result: dropped (2026-12-05)

Step 6's rerun (medium lane): `prep` with `GetController >> 0`, `ref0` with Q alone 0.0 units (Auto Move off
Q). Then the user tried the mod by hand for about three minutes (`trial/step6/play1*`) and dropped it: "bu mod baya
kötü ya ... direkt silelim bunu". Everything the install changed was reverted; the list is in
`docs/feature-plan.md`, F5, "Take Cover dropped". Steps 7 to 9 did not run.

## Step 6, Claude's checks: not started (written before the driver; run 1 is in `trial/step6/run1/`)

The plan names measurements (runs of W/A/S/D, camera values, lean, three covers, peek and shot, frame log) but
no driver for them; `fnv_drive.py` has `con`, `raw`, `shot` and fixed take scripts only. Writing the driver is
code that the plan left open. Handed up.
