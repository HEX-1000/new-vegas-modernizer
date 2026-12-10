# F8 measurement, session 2 (light lane, Sonnet 5.5, 2026-12-03 13:50 to 14:50), stopped at item 3

State: NVCombat 29 loaded clean (no "NOT as read", "FAILED" or "SIGHT FAULT"; no new crash log). `[Sight]` bOn 0, bLog 1
throughout. Items 1, 2 and 4 to 8 were not run. The game stays open with 7 held NCR troopers placed around the player.

## Driving facts found (all also true for the next session)
- The console opens with Right Ctrl (`--console-vk 0xA3` before `con`). The tilde sends keys into the game.
- Results land in the game folder's `ConsoleOut.txt` (`[NoDelete] Stock New Vegas`), not in `overwrite`.
- `set GameHour to 12` works (read back 12.00 with `show GameHour`). The clock then runs about 0.35 game hours per real
  minute, so set it before each take. `GetGameHour` and `player.GetSneaking` are not commands; use `show GameHour`.
- `rN` is a command name: use `rB1` and the like for console reference variables. `prid <id>` then `setpos` works.
- A quest NPC (Malcolm Holmes, 0010651A) walked up and opened a dialog at about 14:30; the game stops (sight counter
  0) until it ends. The user took the Sunset Sarsaparilla star cap that morning, which may start it.
- Killing a `con` batch part way leaves the console open; Right Ctrl closes it.

## Item 3: the ladder's line of sight
- Place: Primm "Wilderness -12 -14", player at (-50500, -60500), z about 6290. Hops of 3,000 units from (-60784,
  -74197): no crash. Terrain samples every 250 units to 8,200 (`terr_<bearing>.json`, `GetTerrainHeight`, eyes
  100 above ground): clear to all seven rungs only on bearing 90 (the whole line), 112 and, from (-49700, -60500),
  75; others blocked by ridges at 5,250 to 6,500 units.
- But the rows' `los` is not the terrain line: a rock close east of the player blocks bearings 90 to 112, a hollow
  blocks 1,400 on 160 and 180, and the far rungs (7,000, 8,050) stayed `los` 0 on 75, 112, 120, 125, 135.
- Rows with `los` 1 (CSV `NVCombat_sight.csv`, from 0096C5BB, player looker): 616 units (south), 2,800 (180),
  4,200 (165), 5,644 (150). `los` 0: 1,400 (160, 180), 7,000 and 8,050 (112 to 135).
- Probes at 2,800 units: `los` 1 on bearings 150, 180, 210 (from -50500, -60500) and 75, 120, 135 (from -49700,
  -60500); 0 on 0, 45, 60, 90, 105, 270.
- Light at noon 99 to 100 in every row; v at 616 units 64, at 700 units 54 to 57.
- Not decided (heavy lane, with the user): move to a more open place for the far rungs, or accept five rungs and
  leave 7,000 and 8,050 untested (the formula fits every row seen so far).
- Left in the world: troopers FF00241B, FF002439, FF002442, FF002446, FF002449, FF00244B, FF00244D (restrained,
  ghost). `tcl` was sent once to test a higher eye point; its state is not known.
