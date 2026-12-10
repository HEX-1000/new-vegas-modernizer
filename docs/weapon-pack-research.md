# Modern real-world weapon pack: research (2026-12-08, medium lane, Opus 5.5)

Research only. Nothing was downloaded, installed or switched on.

## Finding

The Wild Card list already ships Another Millenia (AM) and its add-ons, with patches. They are switched on in
the list's Classic, Dust and Modern Mode profiles (10 profiles) and off (`-`) in both MU profiles.
No download is needed.

| Mod folder (as in modlist.txt) | Nexus | Version in list | Plugin |
|---|---|---|---|
| `[4k] [DUST] [Classic] [O] [INI] Another Millenia` | 76133 | 2.6 | `mil.esp` |
| `[Classic] Update 2.6d` | (AM update) | 2.6d | `mil.esp` (overwrites) |
| `[DUST] [Classic] [O] 4k] Another Millenia Gun Add-on` | 77358 | 2.1 | `mil_Add-On.esp` |
| `[Classic] Update 2.1e` | (add-on update) | 2.1e | `mil_Add-On.esp` (overwrites) |
| `[Classic] [DUST] [O] Another Millenia Addon Renamed` | 83647 | 1.0 | `Another Millenia+Addon Compat.esp` |
| `[Classic] [O] [DUST] Another Millenia Shop Add-on NV` | 81057 | 1.6 | `mil-Shop.esp` (a vendor; optional) |
| `[Classic] [O] [DUST] Another Millenia - Weapon Hotkey Icons Patch` | 91742 | 1.0 | none |
| `[DUST] Another Mil Consistent Icons` | | | none |
| `[2K] [Classic] [O] [DUST] Another Millenia - Lore Friendly Branding` | 85044 | 1.11 | none (textures; optional) |
| `[Classic] [DUST] Hit - Millenia Anim Pack 1` | 77817 | 1.1 | none |
| `[Classic] [INI] [DUST] Hit - Millenia Animations - Part 2` | 85192 | 1.2 | none |

This is the set `Modern Mode - Hardcore - Performance Mode` switches on (diff against
`FNV Wild Card - Hardcore - Performance Mode`). Dust-only patches (AWSOMER, B42 Dropmag) are left out: the MU
profile uses JSRS, and B42 Dropmag is off there.

Plugins: the needs-on profile has 235 active; this set adds 3 or 4 (239 with the shop). Under the 255 cap.

## Nexus facts (read 2026-12-08)

- AM 76133: 4,744 endorsements, first upload 2022-04-13, last update 2026-11-11, current 2.7a (list has 2.6d).
  Requires all DLC, JIP LN, JohnnyGuitar, kNVSE, ShowOff (all in the list), ISControl (in the list);
  Bullet Belt Framework only for the PKM belt (not in the list). Weapons go into the vanilla leveled lists;
  the FAQ says mods that use vanilla lists see the weapons, and the mod prints "AM start / AM run successful" to
  the console, which points to injection by script at start (not proven: `mil.esp` not read). If so, no
  conflict with `TLD LVLI Total Overhaul.esp`. Not to be mixed with WotNM or other Millenia packs (author's FAQ).
  Covers AK-47, AKS-74U, M4A1, G3, FAMAS, AUG, ACR, L96A1, SR-25, M14, MP5, MP7, Uzi, Desert Eagle, 92FS, USP,
  Glock 19, 1911 and more.
- Gun Add-on 77358: 2,663 endorsements, 2023-04, updated 2026; adds M16A2, AK-74, AN-94, G36K, Galil, CZ805,
  Spectre M4 and others.
- Not covered by either: P90, Five-seveN, AWP (L96A1 is the AW family). P90 exists alone (49218, 2013, 860
  endorsements; kNVSE anims 76644). Five-seveN only 83737 (43 endorsements).
- Weapons of the New Millenia 55008: 61,106 endorsements but 2014, ESM plus optional ESPs, built for old
  animation replacers. Not recommended over AM.
- Config: `Config\Another Millenia Config.ini` switches each weapon's world integration on or off, offers name
  choices (generic to real names) and per-unique settings.

## Balance (the user's condition: damage and DPS must stay balanced)

`[INI] [H] Caliber Based Damage - espless` (82543, v3.0) is on in the needs-on profile. At game start it walks
every loaded weapon (`GLTA 40`) and sets damage from the weapon's ammo list (`Config\CBD\BaseGame.ini`: 14
vanilla lists), times 0.95 for pistols, 0.9 for full auto, 1.1 for single action. So an AM gun on a vanilla
caliber gets the same per-shot damage as a vanilla gun on that caliber. Not fixed by CBD: fire rate, clip size,
spread, weapons whose ammo is not in the 14 lists, and how often the guns spawn.

Proposed check before play (not done): with the set on, read every AM weapon's final damage after CBD, fire
rate, ammo, clip and spread; compare DPS with the vanilla weapon of the same class and caliber; cut outliers
with an ESPless NVSE script or switch the weapon off in the AM config. Threshold to be set by the user
(proposal: no more than 15 % above the vanilla peer).

## Outcome (2026-12-09)

The user said yes, with the 15 % limit. The set (11 mods, 4 plugins: 239 active) is on in the needs-on
profile; backup `C:\Modlists\_backup\20261208-before-another-millenia\` (modlist, plugins, loadorder,
lockedorder; locked indices at 81 and above moved by 3, at 213 and above by 4). DPS check and fix:
`fixes/another-millenia-balance/` (README.md, BALANCE.md): 53 of 240 guns above the limit, 40 cut,
13 taken out of the world.
