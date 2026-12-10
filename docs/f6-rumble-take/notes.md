# F6 rumble take, notes (2026-12-04, light lane, plugin version 31)

Log: `C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas\NVCombat.log` (game folder). Backups: `C:\Modlists\_backup\20261204-before-rumble\`.

- Item 1 done: DLL 306B68FEEF4EC90F installed (install_mo2.py, no --ini); `[Rumble]` in the copy's INI (bOn 1, bLog 1, kinds as built);
  `bGamePadRumble=1` in profile `[NoDelete] MU Hardcore Performance` only.
- Item 2 passed: "[Rumble] installed: the entry of 0x00A255B0 jumps to NVCombat; 13 of the 13 call places as read" and
  "after all plugins loaded: the rumble function's entry still jumps to NVCombat" (33.130 s).
- Item 3 passed: `tgm` read off ("God Mode disabled."); one Powder Ganger (0016BA6B) placed at the player; log 549.946:
  `rumble: struck from 0x0089CF33, left 0.750, right 0.750, 300 ms: passed`. The player died, the game reloaded the last save.
- Item 4 passed: `setpos z` +700 (6549.83 to 7249.83), health 83.15 to 55.87; log 602.905:
  `rumble: pain from 0x008A7F0B, left 0.750, right 0.750, 500 ms: passed`.
- Item 5: five pistol shots (R to draw, left mouse x5): 10 lines `fire` (0x00524134, 0x00524174), all dropped; no `shake` line.
  Weapon wheel: Claude's H hold (JAM-VNV `JWHKey=35`) gave no line; Claude could not move the wheel (no key-down command in
  the driver). From the user's own earlier play in this session (log 300 to 309 s): `script` lines from 0x005DB1A1, dropped.
- Item 6: the user played on the pad; verdict (2026-12-04): "it rumbles, good", moving on. No strength change asked for.
- Item 7: `bLog` set to 0 (the copy's INI; bOn stays 1). Exit line (838.031 s): 62 calls (passed, scaled, dropped): struck 8 0 0,
  pain 1 0 0, block 0, shake 1 0 0, melee hit 0, hit blocked 0, lock pick 0, fire 0 0 44, script 0 0 8, other 0; 0 without a line.
  No new crash log (latest `CrashLogger.2026-12-03-20-20-46.log`). Open: melee hits did not show in the count (0 melee hit).
- After the verdict (2026-12-04): the user fell from a height and the character died: no rumble. Not tested before: a fatal fall may not reach
  the pain call (0x8A7F06); to the heavy lane if wanted (what the user feels). The user asked for more strength: struck, pain, block, shake,
  melee hit, hit blocked, lock pick set 1 to 1.5 (fire, script, other stay 0), `bLog` 1 again for a melee test. Next: melee test by the user.
- Second session (1.5 strength): the user tried melee, explosives and damage: all rumble, strength 1.5 felt good. Exit line (457.789 s): 147 calls:
  struck 0/28/0 (passed/scaled/dropped), pain 0, shake 0/26/0, melee hit 0/11/0, hit blocked 2/0/0, fire 0/0/80 dropped, script 0, other 0;
  0 without a line. No new crash log. `bLog` set to 0 again (bOn 1, keys at 1.5 for the seven kinds, fire/script/other 0).
- Open: a fatal fall gives no rumble (the user's test); the pain call was not read for that case. Heavy lane if the user wants one.
