# N-B step 3: which mod wins the files of the mods on only in needs-on

Run 2026-12-13 (middle lane, Opus 5.5), the game and MO2 closed:

```
python tools/vfs_winners.py --mo2 $M --profile $N --against-profile $MM --only-against $C --out $R\offline\winners.txt
```

Last line: `7365 files, 131 LOSES, 29 DIFFERS`. The set is 13 mods: the plan's 12 and `[H] Sleep Wait Hardcore
Needs` (decision 16). Every row is in `winners.txt`.

## LOSES (131): no hand-up

The plan's hand-up line is a plugin, a script, an INI or a `.json` of the set that loses in needs-on to a mod other
than `[NoDelete] MU Settings`. None does. By the winner and the extension:

| winner in needs-on | files |
|---|---|
| `[FOMOD] [INI] New Vegas Animation overhaul - Guns` | 93 `.wav` |
| `Anniversary Anim Packmod` | 14 `.kf` |
| `Chinese Pistol Replacer` | 9 `.dds` |
| `Shoulder Mounted Machine Gun - Rat Runners Arsenal` | 3 `.dds` |
| `[2K] Physically Based Rangers` | 2 `.dds` |
| `New Vegas Animation Overhaul (NVAO) - Throwverhaul` | 2 `.wav` |
| `FNV Clean Animations - Red Glare` | 2 `.wav` |
| `[NoDelete] MU Settings` | 2 `.ini` (below) |
| `[O] [2K] PipBoy 3000 Remastered` | 1 `.dds` |
| `[4k] WAP Year One and Bonus - Scripted` | 1 `.wav` |
| `[4k] Physically Based Plasma Rifles` | 1 `.dds` |
| `DB Shotgun FNV` | 1 `.kf` |

## DIFFERS (29), with the reason

- `Config\Another Millenia Config.ini`, `Config\Add-on Config.ini`: `[NoDelete] MU Settings` wins in needs-on, the
  authors' files in Modern Mode. Expected: the balance of `fixes/another-millenia-balance/` (2026-12-09).
- `meshes\armor\headgear\combatrangerhelmet\EyeLightGreen.nif`, `EyeLightRed.nif`: `[PH] Ranger Helmet Lumen
  Lights` wins in needs-on; Modern Mode has the mod off, so no winner there. Expected.
- 24 files `Config\ISControl\*.ini` (12 of `Another Millenia`, 12 of the Gun Add-on) and
  `NVSE\plugins\scripts\gr_hitAMattackanimmult.txt` (of `Hit - Millenia Animations - Part 2`): the set's own file
  wins in needs-on, `[M] Iron Sights Aligned - Mod Support` (Nexus 81933, 2.4.0.0) in Modern Mode. That mod is off
  in needs-on (line 103), in the copy and in the stock profile. All 24 INIs differ in bytes from the `[M]` ones.
  The two scripts differ: the `[M]` one sets `SetWeaponAnimAttackMult 1.0` for five more guns
  (`arcWeapM14Classic`, `arcWeapM14ClassicU1`, `LolWeapMPPSh41`, `LolWeapMPPSh1t`, `LolWeapMClassic1911`) and drops
  the `StringToRef "mil_Add-on.esp:..."` lines of the authors' one.

## Written down for the user's play (no hand-up)

The list aligns the Another Millenia guns' iron sights with a patch in the profiles that run the set: Modern Mode
with `[M] Iron Sights Aligned - Mod Support`, `FNV Wild Card - Classic - Hardcore - Performance Mode` with
`[Classic] Iron Sights Aligned - Mod Support` (on there, 209 files named `arcWeap*`, `LolWeap*` or `*hitAM*`).
Needs-on has neither on, so the guns use the authors' own `ISControl` files. This is the plan's open item on how
the guns' sights look; it is a matter of look, and the plan leaves it to the user's play. Switching a patch on is a
`modlist.txt` change, which the plan does not allow in this pass.

## Run again in N-C2 (2026-12-13, after the shop's repair)

The same command with `--out $R\offline\winners_n-c2.txt`. Last line: `7365 files, 131 LOSES, 30 DIFFERS`. The set
is 14 mods: `[NoDelete] MU Millenia Shop Fix` joins it, being on in needs-on and not in the copy. Against
`winners.txt` one row changed: `mil-Shop.esp` is held by the MU mod and the Shop Add-on, won by `[NoDelete] MU
Millenia Shop Fix` in needs-on and by the Shop Add-on in Modern Mode (`DIFFERS`). This is the repair of decision
N12 (`fixes/millenia-shop-vendor/`): the vendor's `FGGS` and `FGTS` padded to 200 bytes. No other row changed.
