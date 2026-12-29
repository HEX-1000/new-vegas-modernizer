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

15. Second look (2026-12-28; a few special guns were seen with the old scope in play). Read from files, not tried in the
    game. No weapon was added since 2026-12-19 and none of the 75 files is lost, but the list read records only. Some
    mods change a scope by script at game start; `tools/b42_lens_list.py` now lists those too (`script_scopes.csv`).
    - Old full-screen scope: Annabelle (`WeapNVMissileLauncherUnique`, 00162019) always, and the Missile Launcher
      (`WeapMissileLauncher`, 00004340) with its Guidance System (0010C86E). `Missile Launcher Scope Change` and its
      TOTNW patch give them the flag and `laserScope.NIF`; neither has a gun file. Off in power armor.
    - No lens although a gun file exists: All-American (`WeapNVMarksmanCarbineUnique`, 00106FEB), Marksman Carbine
      (`WeapNVMarksmanCarbine`, 00106FEA) and the Bozar (`NVDLC05WeapNVLightMachineGunUnique`, 05000806). The WAP mods'
      `gr_ARseries.txt` and `gr_wwpbozar.txt` set "scope from mod" (flag 21) and the guns have no slot of effect 14,
      so `B42OW0` stops. Their models have a glass with a painted reticle: that mod's own way of aiming.
    - Old screen left on purpose: K9000, FIDO, Binoculars (fact 14). Not for play: The Faderator, ModTest, the cameras.
16. For the launchers a gun file alone may not be enough: the TOTNW patch's `MissileLauncherScopeUDF1.txt` and
    `UDF2.txt` run at every equip and unequip by the player and set `laserScope.NIF` again. B42 Optics swaps it for an
    empty mesh 0.1 s after an aim starts and removes it when the aim ends (`B42O1b`, `B42O0`), so the old screen could
    flash at the first aim after an equip. Look for that in the sitting. If it shows, both files go into
    `[NoDelete] MU Settings` without their two SetScopeModelPath lines (the list's files stay as they are).

17. Third look (2026-12-29): the models themselves. The side view of all 327 different base models of the 358 playable guns
    without a working lens was drawn and looked at, and so was every version with one weapon mod on it that adds something
    on top (pictures and scripts in `reference/wildcard/b42-lens/models/`; seven Makarov and PPK pistol models could not
    be read). Guns with a real scope on the model that the records do not call scoped: Duel, Stalker's Field Rifle and
    Shitting Thunder (ACOG), Hello Kitty (Launcher), Bitter Memory (SUSAT), and with their scope mod the Bullpup Marine
    Rifle and the Bullpup Light Machinegun (SUSAT). Facts 8 and 10 took three of these for reflex sights because the
    editor did not open; the cause is the missing flag. Tubes that are red dots, left alone: Der Bullenwelpe, Big Chungus,
    Kasey, The Commando, 12.7mm SMG (GRA) with its sight. Why2000 and Lobrez zoom to 25 but have iron sights. Dual .44
    Pistols have a scope mod and are left out (two pistols, not aimed).
18. A gun file alone makes B42 Optics set the Has Scope flag, so most of these need only the file. Arca's tuned lenses sit on
    the eyepiece in the model (side within about 0.1, height within about 1), so the first values come from the model.
    The NV Patches files for All-American, Marksman Carbine and Bozar match the WAP models' sighting node; the first
    two name a reticle, `weapons\scope\triji_o`, that is in no mod and no archive.

19. The double scope (measured in the game, 2026-12-29). All-American, Marksman Carbine and Bozar still carried the full-screen
    picture of their record (`interface\HUD\mildotscope.NIF`). The game loads it when the gun is taken up; B42 Optics clears it
    only when an aim ends (`B42O0`), so both scopes were seen until the gun was taken up again. Cleared by hand before the
    first taking up, both scopes were gone at once. `gr_zzz_MU_LensScopes.txt` clears it at game start; after that none
    of the 85 guns with a lens file carries an old picture. Why B42's and Enhanced FOV's own clearing at start misses
    these three was not looked for further; the WAP scripts take their scope flag away at that time.
20. A model's part can stand elsewhere in the game than `side.py` works out: Bitter Memory's eyepiece is at 13.94, not 13.59.
    Its own sighting node (13.95) was right. A lens is only placed when a picture from the game shows it.

## Sitting 9 (done 2026-12-29; to be judged in ordinary play)

Arca (2026-12-29): everything but the launchers and the guns left on purpose. In place, nothing of the list's changed:
- `overwrite\Config\B42Optics\Guns\`: ten new files (rows 62 to 71). Rows 62 to 64 are the NV Patches files, in 62 and 63 the
  reticle `RSR_duplexscope_o_trimmed`; row 71 is Kitty's file; the rest are worked out from the model.
- `[NoDelete] MU Settings\NVSE\Plugins\scripts\ln_0_MU_LensFlags.txt` (new): flag 21 off for rows 62 to 64 and 68, on for row 70.
- Temporary, since put back: `iConsoleKey` = 41 in the `nvse_stewie_tweaks.ini` of `[NoDelete] MU Settings` (not in overwrite: the camera sliders write to
  this file), and `mu_lens.txt` in the game folder (console: `bat mu_lens` gives the guns and the two scope mods).
- Backup: `C:\Modlists\_backup\20261229-before-lens-sitting9` (gun files, the INI, the saves).

| # | Editor ID | Name | Form ID | Done |
|---|---|---|---|---|
| 60 | WeapNVMissileLauncherUnique | Annabelle | 00162019 | left out (Arca) |
| 61 | WeapMissileLauncher | Missile Launcher, + mod 0010C86E | 00004340 | left out (Arca) |
| 62 | WeapNVMarksmanCarbineUnique | All-American | 00106FEB | double scope fixed (fact 19), seen |
| 63 | WeapNVMarksmanCarbine | Marksman Carbine | 00106FEA | double scope fixed (fact 19), seen |
| 64 | NVDLC05WeapNVLightMachineGunUnique | Bozar | 05000806 | double scope fixed (fact 19), seen |
| 65 | arcWeapBBRUnique2 | Duel | 5105D766 | good, seen |
| 66 | arcWeap74uU3 | Stalker's Field Rifle | 5106F08E | good, seen |
| 67 | arcWeapM14ClassicU1 | Shitting Thunder | 520099E1 | good, seen |
| 68 | arcWeapMSRU1 | Bitter Memory | 51081B4B | lens moved to 13.94, scale 0.76, good, seen |
| 69 | arcWeapBAC | Bullpup Marine Rifle, + mod 000EED3C | 5107DF6D | good with the scope (the user) |
| 70 | arcWeapL85LSW | Bullpup Light Machinegun, + mod 0010C860 | 5105E39A | good with the scope (the user); stripes gone without it, seen |
| 71 | AMsigM4A1KittyLauncher | Hello Kitty (Launcher) | 51078090 | good, seen |

First round (the user, 2026-12-29) and what was changed after it (seen in the game later, see the runs below):
- New mod `[NoDelete] MU Lens Model Fixes` (ticked in needs-on only), ten model copies from `fixes/lens-models/build.py`: the painted reticle
  hidden in rows 62 to 67, with the glass disc in 65 and 67. In 66 the painted reticle is the only circle the model has at that place.
- Rows 62 and 63: the reticle size 9.556 was made for `triji_o`, which is missing. With the trimmed duplex picture that puts the picture's
  black rim at the lens edge (share shown 1.04; the user's own lenses with trimmed pictures show 0.18 to 0.53). Now 2.37 (0.45).
- Row 67: the lens was 1.1 behind the eyepiece's rim; Duel and Stalker's have 0.1. Now 5.91, scale 0.59 (the same ACOG at 0.96 / 1.05 size).
- Row 70 without its scope: `ISControl` stands 13.8 further back for the iron sights, which brings the shoulder strap at the end of the stock
  into view (drawn: `models/strap.png`). The strap is taken out of the four models without the scope, also when the gun lies on the ground.
- The user opened HIPControl's editor by accident on row 70 (Right Ctrl was free while the console key was moved). It wrote
  `overwrite\Config\HPControl\arcWeapL85LSW.ini`, all zeros; removed, copy in the backup folder.

Second round (the user, 2026-12-29): the double image was there again on every gun taken up, sometimes a crooked lens instead; after going
to other guns and back each gun was right, without any change of settings. So the painted reticles were not its cause; it belongs to
the first time a gun is taken up (cause: fact 19). Bitter Memory has no double image and stays off its place after changing guns.

Two runs by script (2026-12-29, save `B42ayar`, no save made, pictures in `reference/wildcard/b42-lens/sitting9/`): facts 19 and 20. In the first,
the double scope was made on All-American and Bitter Memory's lens was placed; in the second, with the new script and file, All-American
and Bitter Memory were right at the first taking up. Bitter Memory's sighting node is the list's again (no model copy).
Not tried by script: the two Bullpups with their scope mod. The user saw doubles on every gun picked; the runs found them on three only.

A gun that is worse with the lens: delete its file (rows 62 to 64 and 68 also need their flag line taken out, 62 to 64 fall back to the NV
Patches file). The model copies go by unticking `MU Lens Model Fixes`.
Put back: `iConsoleKey` 157, `mu_lens.txt` and the probe gone, the user's autosaves (the runs had rolled them) from the backup
`C:\Modlists\_backup\20261229-before-lens-probe`. The ten gun files are in `reference/wildcard/b42-lens/final/`, the scripts in `fixes/lens-models/scripts/`.
The probe works when run from the console (`RunBatchScript`); it did not start by itself at a load.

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
