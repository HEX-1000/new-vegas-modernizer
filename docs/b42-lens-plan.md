# B42 Optics lens for the scoped guns that have none (2026-12-19)

Arca's decision (2026-12-19): every scoped gun gets a lens, tuned in game one by one; the files go to MO2's
overwrite folder; modlist.txt does not change. Arca's answers in the middle lane chat of 2026-12-19: the console key
moves for the tuning time (below), and the order is mod by mod, sniper rifles first.

## Facts

1. B42 Optics gives a weapon a lens when `Config\B42Optics\Guns\<EditorID>.ini` exists (read once at game start,
   `ln_B42Optics.txt` 71 to 92). The line is `0=scale|x|y|z|rotation|zoom|var|reticle texture|lens mesh`.
2. B42 Optics has its own editor (`ln_B42Optics.txt` 845 to 1119). It opens on a gun without a file too, with the
   default `1|-3|10|0|0|5|0|weapons\scope\mildot_o|B42\Optics\LensN.nif` (line 948), and on Enter it writes the
   file with JIP `SetINIString` (line 936). A file the game writes lands in MO2's overwrite folder (zebumper's and
   KBQuickDisplay's game-written files are there already). The file is written at Enter; the game need not be saved.
3. The editor opens with Right Ctrl held and Enter (line 851), and Right Ctrl held makes the steps fine (line 988)
   and switches the lens mesh (lines 1052, 1063). In Wild Card Right Ctrl is the console key (Stewie's Tweaks
   `iConsoleKey = 157`, winning file `mods\FNV Wild Card Hardcore INI Tweaks\NVSE\Plugins\nvse_stewie_tweaks.ini`
   line 871), so the console would open first and the editor never would.
4. `tools/b42_lens_list.py` (output `reference/wildcard/b42-lens/`): 127 winning scoped records in needs-on, 42
   with a file, 85 without. The 98 of docs/modern-into-needs-on.md fact 11 counted each override again.
   Of the 85: 17 non-playable (companions' and scripted copies), 12 "scope from mod" weapons with no mod slot whose
   effect is 14 (B42 Optics stops at once on them, `B42OW0` lines 246 to 250: Mysterious Magnum, arcWeapBACU1,
   arcWeapBACU2, arcWeapMP153U3, 8 of the Gun Add-on), and 11 that are not guns or not for play (R9000 Camera x2,
   The Faderator x5, Debug MegaPistol, ModTest, Binoculars). Binoculars is optional, last.
5. The temporary console key: `overwrite\NVSE\Plugins\nvse_stewie_tweaks.ini`, the winning file with line 871
   `iConsoleKey = 41` (the key left of 1, the game's default), SHA-256 a2821c5bfa439cb3..., written 2026-12-19.
   `final_freeze.py verify --against reference/wildcard/modern-into-needs-on/freeze-20261217` before and after it:
   only Death Counter.ini (accepted 2026-12-19). The overwrite folder is outside the manifest. The game writes
   Stewie's autosave counter (line 2002, `_iAutoSaveIndex`) into this copy while it is there (1 to 3 in sitting 1),
   so its hash changes from sitting to sitting; only line 871 and that line differ from the list's file.
6. Sitting 1 (2026-12-19, 04:10 and 04:13): both files written by the editor in
   `overwrite\Config\B42Optics\Guns\`, one `[0]` section, 9 fields: `arcWeapScout.ini`
   `0.207999|-3.832|9.83472|-0.213292|0|5|0|weapons\scope\morry16_german_o|B42\Optics\LensN.nif`, `arcWeapPSR.ini`
   `0.531999|-9.24001|10.562|-0.0141823|0|5|0|weapons\scope\varmit_o|B42\Optics\LensN.nif`. verify afterwards:
   Death Counter.ini only. No crash file.
7. Sitting 2 (2026-12-19, 11:15 to 11:50): the Scout and the Police Sniper Rifle showed their lens without the
   editor. New files: arcWeapPSRU2, arcWeapBSR, arcWeapBSRUnique, arcWeapMSRU2, arcWeapMMRU1; the Scout tuned
   again. Arca also tuned the vanilla Anti-Materiel Rifle and Sniper Rifle, whose files are in `B42 Optics NV
   Patches`: the editor wrote into that mod's files (an existing file is written where it is, not to overwrite)
   and verify named both. Repaired with the game closed: Arca's two files moved to overwrite (a copy in
   `reference/wildcard/b42-lens/arca-tuned-in-list-files/`), the mod's two files given back their bytes and write
   times (the same bytes as that mod's `NVDLC05WeapNVAntiMaterielRifleCustom.ini` and
   `WeapAnchorageSniperRifle.ini`; hashes and times from `reference/wildcard/modern-into-needs-on/t4/snap/snap.json`).
   Then every other gun file of the enabled mods (the winning one per name, 47) was copied unchanged into overwrite
   (`reference/wildcard/b42-lens/copied-to-overwrite.txt`), so the editor now writes into overwrite for every gun.
   verify: Death Counter.ini only.
8. The editor opens only on a weapon the game counts as scoped. Arca's reading in sitting 2: it works on scopes,
   not on reflex sights. arcWeapMSR and arcWeapMMR aim through iron sights (no scope on the model; both have a mod
   slot 2 with effect 14, item 0010C860, not tried). Bitter Memory (arcWeapMSRU1) has a reflex-style sight (Arca), so
   the editor did not open. The Phallic Firearm (LolWeapMDICKBUTT, mil_Add-On.esp) has no Has Scope flag, so it
   is not scoped for the game. Arca: these are not needed; skipped.
9. Sitting 3 (2026-12-19, 12:04 to 12:12): files for arcWeapG3U1, arcWeapFranken50U1, arcWeapBBRUnique1 in
   overwrite; the other five had iron sights (Arca: "some had iron sights"; rows marked by the missing file).
   No list file written, no crash file, verify: Death Counter.ini only.
10. Sitting 4 (2026-12-19, 12:21 to 12:34): files for arcWeapAUGU1, AMsigM4A1Kitty, arcWeapL85LSWU1,
    arcWeapPKMU3 and arcWeapMarineUniqueDMb (row 18, missed in sitting 3). `AMsigM4A1KittyEquipped.ini` copied byte
    for byte from Kitty's. arcWeapBAC with its scope mod (000EED3C) attached: the editor did not open; Arca: the
    same sight as an earlier gun, treated as a reflex sight. arcWeapAUG and arcWeapRPG: no file (no scope to tune).
    No list file written, no crash file, verify: Death Counter.ini only.
11. Sitting 5 (2026-12-19, 12:41 to 12:50): files for arcWeapMauserU4, arcWeapTRU1, arcWeapPPKU2,
    arcWeapMac10U1, arcWeapCAWSU1. No file for arcWeapDE and the three MP153 shotguns. No list file written, no
    crash file, verify: Death Counter.ini only.
12. Sitting 6 (2026-12-19, 13:03): one file, WeapNVPlasmaDefender, tuned with a scope mod Arca had attached; the
    editor opened only then. The Red Dot (510010A7) on LolWeapMCZ805 is a reflex sight: the editor did not open.
    The others had iron sights. No list file written, no crash file, verify: Death Counter.ini only.
13. Why the iron sights: most guns skipped as "iron sights" carry both Has Scope and Scope from Mod; B42 Optics
    counts them as scoped only while the scope mod is attached (`B42OW0`). `scope_mods.csv` (from
    `tools/b42_lens_list.py`) lists every playable weapon with a scope-mod slot and no gun file, with the mod item.
    Arca's idea (2026-12-19): a pass by scope mod after the list. Red Dot and the slots without an item are left
    out; Basic Pistol Scope on arcWeapBAC did not open the editor in sitting 4.
14. Sittings 7 and 8 (2026-12-19, 13:23 to 13:42): files for the 11 guns marked yes in sitting 8's table. Arca: the
    K9000 Cyberdog Gun, FIDO and the Binoculars break their own mechanics with the lens, revert them; none of the
    three has a file anywhere (overwrite or mods), so nothing on disk to revert: what the editor changed was in the
    running game only (B42 Optics' `*` aux variables and model swaps are not kept past the session). No file for the
    5.56mm Pistol, Paciencia, arcWeapL85LSW and arcWeapDEDual. LolWeapMAN94's lens scale is 0.004 (others 0.26 to
    0.89): Arca, it looked right in game. No list file written, no crash file, verify: Death Counter.ini only.

## The tuning sitting (Arca, by hand; game launched through MO2)

- Load the save `B42ayar` (made once in sitting 1 at a quiet place with the console line `save B42ayar`, never
  Arca's own save; quit without saving).
- Console (the key left of 1): `player.additem <form ID> 1` for each gun of the sitting; for a "+ mod" gun also the
  mod item, attached in the Pip-Boy.
- Per gun: equip it, draw it, first person. Hold Right Ctrl and press Enter: the editor opens with its help picture.
  Mouse moves the lens; Up/Down arrows move it along the barrel; the two keys right of 0 change its size; Left/Right
  arrows turn it (Delete resets); mouse wheel sets the zoom; PgUp/PgDn the second value (End resets); `,` and `.`
  change the reticle, with Right Ctrl held the lens shape. Right Ctrl held makes every step fine. Enter saves
  ("Scope saved"), Backspace leaves the editor.
- After the sitting, game closed: `python tools/final_freeze.py verify --mo2 "C:\Modlists\FNV Wild Card" --against
  reference/wildcard/modern-into-needs-on/freeze-20261217` must name Death Counter.ini only, and each gun of the
  sitting must have its file in `C:\Modlists\FNV Wild Card\overwrite\Config\B42Optics\Guns\`. Tick the rows below.
  If verify names any other file: stop, middle lane.

## Order (form IDs as the game shows them in needs-on)

Sitting 1, the check: after it, verify and the files are read before anything else. In sitting 2, the Scout's lens
must show without the editor (the file is read at game start).

| # | Sitting | Editor ID | Name | Form ID | Done |
|---|---|---|---|---|---|
| 1 | 1 | arcWeapScout | Scout Rifle | 51044D29 | yes |
| 2 | 1 | arcWeapPSR | Police Sniper Rifle | 51000DC3 | yes |
| 3 | 2 | arcWeapPSRU2 | Death's Whisper | 510185CD | yes |
| 4 | 2 | arcWeapBSR | Bullpup Sniper Rifle | 51000DC2 | yes |
| 5 | 2 | arcWeapBSRUnique | Hitman's Heatmaker | 51006F4D | yes |
| 6 | 2 | arcWeapMSR | Mercenary Sniper Rifle | 5107E56C | skipped: iron sights |
| 7 | 2 | arcWeapMSRU1 | Bitter Memory | 51081B4B | skipped: reflex sight |
| 8 | 2 | arcWeapMSRU2 | Heilong | 5106FCD8 | yes |
| 9 | 2 | arcWeapMMR | Mercenary Marksman's Rifle | 5100D95D | skipped: iron sights |
| 10 | 2 | arcWeapMMRU1 | Vintorez | 5105E989 | yes |
| 11 | 3 | arcWeapG3 | Marine Assault Rifle | 51042945 | skipped: iron sights |
| 12 | 3 | arcWeapG3U1 | Precision Sniper Rifle | 51045F13 | yes |
| 13 | 3 | arcWeapM14 | Enhanced Battle Rifle | 51042944 | skipped: iron sights |
| 14 | 3 | arcWeapFranken50 | Anti-Armor Rifle | 5106D8A5 | skipped: iron sights |
| 15 | 3 | arcWeapFranken50U1 | Stanton's Rage | 5106E49A | yes |
| 16 | 3 | arcWeapMakeshiftAMR | Makeshift Anti-Materiel Rifle | 51073EC6 | skipped: iron sights |
| 17 | 3 | arcWeapBBRUnique1 | Prototype Enclave Battle Rifle | 5100C26B | yes |
| 18 | 3 | arcWeapMarineUniqueDMb | Mojave Campaign Rifle | 5101228A | yes (sitting 4) |
| 19 | 4 | arcWeapAUG | Bullpup Assault Carbine | 5106D8A4 | skipped: no scope |
| 20 | 4 | arcWeapAUGU1 | Mystifier | 5106EA93 | yes |
| 21 | 4 | AMsigM4A1Kitty | Hello Kitty | 5107808E | yes |
| 22 | 4 | arcWeapL85LSWU1 | California Star | 5106D8EE | yes |
| 23 | 4 | arcWeapPKMU3 | Heat of Reaction | 5106A324 | yes |
| 24 | 4 | arcWeapBAC | Bullpup Marine Rifle, + mod 000EED3C | 5107DF6D | skipped: reflex sight with its scope mod |
| 25 | 4 | arcWeapRPG | Mercenary Rocket Launcher | 51070285 | skipped: no scope |
| 26 | 5 | arcWeapDE | .44 Pistol | 51000DC5 | skipped: no file |
| 27 | 5 | arcWeapMauserU4 | Millenium Smuggler | 5105CB76 | yes |
| 28 | 5 | arcWeapTRU1 | Million Knives' Hand | 51044D27 | yes |
| 29 | 5 | arcWeapPPKU2 | Megatron | 5106C102 | yes |
| 30 | 5 | arcWeapMac10U1 | Plissken's Escape | 5105E39B | yes |
| 31 | 5 | arcWeapCAWSU1 | Desert Storm | 51045F16 | yes |
| 32 | 5 | arcWeapMP153 | Field Shotgun | 5105480B | skipped: no file |
| 33 | 5 | arcWeapMP153U1 | Thunderclap | 510577CE | skipped: no file |
| 34 | 5 | arcWeapMP153U2 | Old Country Cleaner | 510577CF | skipped: no file |
| 35 | 6 | LolWeapMAN94 | Mercenary's Burst Rifle | 5200167A | no file: see sitting 8 |
| 36 | 6 | LolWeapMCZ805 | Tactical Military Rifle, + mod 510010A7 | 5200170C | skipped: red dot (reflex) |
| 37 | 6 | WeapNVC6520Custom | Wait it loads from a mag? | D7000ADD | skipped: no file |
| 38 | 6 | WeapLaserRifleUnique | AER14 Prototype | 001479B3 | skipped: no file |
| 39 | 6 | VFSWeapLaserRifleVanGraff | Van Graff Laser Rifle | 001251CD | skipped: no file (scope slot without a mod item) |
| 40 | 6 | WeapNVPlasmaDefender | Plasma Defender | 00090727 | yes, with a scope mod attached |
| 41 | 6 | WeapNVThatGun | That Gun | 00133058 | skipped: no file |
| 42 | 7 | NVDLC05WeapNV556mmPistolCustom | 5.56mm Pistol | 05000813 | skipped: no file |
| 43 | 7 | NVDLC05WeapHuntingRifleUnique | Paciencia | 0500080C | skipped: no file |
| 44 | 7 | NVDLC03WeapCyberdogGun | K9000 Cyberdog Gun | 0300E39E | skipped: breaks its mechanics (Arca) |
| 45 | 7 | NVDLC03WeapCyberdogGunFido | FIDO | 0300FD3C | skipped: breaks its mechanics (Arca) |
| 46 | 7, optional | WeapNVBinoculars | Binoculars | 000E6346 | skipped: breaks its mechanics (Arca) |

`AMsigM4A1KittyEquipped` (5107808F) has the same model as row 21: its file is a byte copy of
`AMsigM4A1Kitty.ini` under its own name, made with the game closed after sitting 4.

## Sitting 8: the scope-mod pass (after sitting 7)

Console: `player.additem 0010C860 11` (Rifle Scope) and `player.additem 0010C85B 2` (Hi Cal Pistol Scope), then each
gun; attach its scope in the Pip-Boy before the editor.

| # | Editor ID | Name | Form ID | Scope mod | Done |
|---|---|---|---|---|---|
| 47 | arcWeapAUG | Bullpup Assault Carbine | 5106D8A4 | Rifle Scope 0010C860 | yes |
| 48 | arcWeapFranken50 | Anti-Armor Rifle | 5106D8A5 | Rifle Scope 0010C860 | yes |
| 49 | arcWeapG3 | Marine Assault Rifle | 51042945 | Rifle Scope 0010C860 | yes |
| 50 | arcWeapL85LSW | Bullpup Light Machinegun | 5105E39A | Rifle Scope 0010C860 | skipped: no file |
| 51 | arcWeapM14 | Enhanced Battle Rifle | 51042944 | Rifle Scope 0010C860 | yes |
| 52 | arcWeapMMR | Mercenary Marksman's Rifle | 5100D95D | Rifle Scope 0010C860 | yes |
| 53 | arcWeapMP153 | Field Shotgun | 5105480B | Rifle Scope 0010C860 | yes |
| 54 | arcWeapMSR | Mercenary Sniper Rifle | 5107E56C | Rifle Scope 0010C860 | yes |
| 55 | arcWeapMakeshiftAMR | Makeshift Anti-Materiel Rifle | 51073EC6 | Rifle Scope 0010C860 | yes |
| 56 | arcWeapRPG | Mercenary Rocket Launcher | 51070285 | Rifle Scope 0010C860 | yes |
| 57 | LolWeapMAN94 | Mercenary's Burst Rifle | 5200167A | Rifle Scope 0010C860 | yes (scale 0.004, see fact 14) |
| 58 | arcWeapDE | .44 Pistol | 51000DC5 | Hi Cal Pistol Scope 0010C85B | yes |
| 59 | arcWeapDEDual | Dual .44 Pistols | 52002A09 | Hi Cal Pistol Scope 0010C85B | skipped: no file |

## The end (done 2026-12-19, game and MO2 closed)

- `overwrite\NVSE\Plugins\nvse_stewie_tweaks.ini` deleted: the console is Right Ctrl again (the list's file, line
  871 `iConsoleKey = 157`). Arca checks it at the next start.
- The 47 copies of fact 7 were all still byte-equal to their mod's file and were deleted.
- Left in `overwrite\Config\B42Optics\Guns\`: 35 files: 32 new guns tuned by Arca, `AMsigM4A1KittyEquipped` (copy
  of Kitty's), and Arca's retuned vanilla Anti-Materiel Rifle and Sniper Rifle (they win over B42 Optics NV
  Patches). A copy with hashes: `reference/wildcard/b42-lens/final/` and `final-sha256.txt`.
- verify: Death Counter.ini only. Whether the 35 files later move into an MU mod is a freeze question for the
  heavy lane (docs/publish-order.md).
