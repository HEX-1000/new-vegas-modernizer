# Part 3 item 4, N-B step 3: winners of the mods on only in needs-on (2026-12-15 night)

`python tools/vfs_winners.py --mo2 $M --profile $N --against-profile $MM --only-against $C --out $R\offline\winners.txt`,
after steps t1, t3 and t4 were applied to needs-on. The set is 26 mods: the 13 of 2026-12-13 (11 Another Millenia
mods, the Ranger helmet lights, Sleep Wait Hardcore Needs), the shop fix, and the 12 that the steps switch on
(t1: OX Toolkit, Interface Overhaul, Weapon Icons, Vanilla UI Extension, Transparent Power Armor Interface, and
`[NoDelete] MU Modern Settings`; t3: B42 Optics, its NV Patches and Laser Rifle Rebirth Patch, `[M] Iron Sights
Aligned - Mod Support`; t4: Real Time Reflections - NVSE, Feminine Sound Variants).

Result: `9461 files, 131 LOSES, 52 DIFFERS` (2026-12-13: 7365, 131, 29). Set against
`reference/wildcard/final-needs-on/offline/winners.txt` row by row:

- LOSES: the same 131 rows as on 2026-12-13, none added, none gone. No file of the 12 new mods loses.
- 48 new DIFFERS rows (and 25 old ones no longer differ: 29 - 25 + 48 = 52):
  - 40 `Config\ISControl\*.ini` go to `[M] Iron Sights Aligned - Mod Support` in
    needs-on and to `Wild Card Base INI Tweaks` in Modern Mode. Fact 14 of `docs/modern-into-needs-on.md` named
    them by reading: "It would win over 40 files of `Wild Card Base INI Tweaks`". T3 passed with this state (the
    trial's lists are line for line needs-on's).
  - `Config\ccc_prefs.ini`, `Config\JustMods.ini`, `Config\OX Toolkit\Mod Configuration\MUX.ini`,
    `Config\Scope Aim Tweaks.ini`, `NVSE\Plugins\Tweaks\INIs\MU_MUX.ini`, `NVSE\Plugins\zMUAnimList.dll`,
    `NVSE\Plugins\MUAnimList.ini`: `[NoDelete] MU Modern Settings` wins, as `fixes/modern-settings/build.py` builds
    it (steps t1, t2, t3, cure). In Modern Mode the list's files win or there is none.
  - `mil-Shop.esp`: the shop fix, as since Part N-C2 (2026-12-13's file was made before it).
- Old rows whose winner changed: 24 `Config\ISControl\*.ini` of the two Another Millenia gun mods and
  `NVSE\plugins\scripts\gr_hitAMattackanimmult.txt` now go to `[M] Iron Sights Aligned - Mod Support`, which is in
  the set, so they are not LOSES. In Modern Mode the same files go to the same mod (2026-12-13's step 3 named
  them), so they no longer differ. Fact 14 named these 24 by reading too.

By step 3's rule (a plugin, script, INI or `.json` of the set that loses to a mod other than `[NoDelete] MU
Settings` in needs-on and not in Modern Mode) nothing is handed up. The Another Millenia guns now use the sights
of `[M] Iron Sights Aligned - Mod Support`, as in Modern Mode: written down for the user's play.
