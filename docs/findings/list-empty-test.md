# Stewie's Tweaks 9.70 calls some engine lists empty: the `[Inlines] bMisc` test at `0x8256D0`

Status (2026-12-17): measured in one copy of FNV Wild Card 5.8. The fault is in Stewie's Tweaks 9.70 and not in
its current version, 10.05: the 10.05 DLL holds the right test and not 9.70's.

## Versions

- Fallout: New Vegas 1.4.0.525 (Steam, x86), xNVSE 6.3.10.
- FNV Wild Card 5.8. It ships lStewieAl's Tweaks and Engine Fixes 9.70 (Nexus 66347; DLL and PDB dated
  2025-05-26) and sets `[Inlines] bMisc = 1` in all nine of its `nvse_stewie_tweaks.ini` files.
- Stewie's Tweaks 10.05 (Nexus, 2026-10-19; DLL dated 2026-10-19), read as bytes only, never loaded here.

## What the player sees

In this setup, in some starts the player cannot draw a weapon. The player's third-person animation map lacks
the weapon's Equip, Aim and AimUp groups. The map is built from a list of animation files that the engine makes
once, while the data loads. That list came out short: the entry `Characters\_Male\IdleAnims` should hold 1317
files and held 297 to 1151 in the short starts.

## The two runs at `0x8256D0`

`0x8256D0` is the engine's "is this list empty" test for its singly linked list type. The head node holds two
dwords, `item` at `[ecx]` and `next` at `[ecx+4]`; the list is empty when both are 0. The image has 939 calls to
it.

Stewie's Tweaks 9.70 with `[Inlines] bMisc` not 0 writes 12 bytes there (11 of code and an `int3`), in its
PostPostLoad handler (`Inlines::WriteHooks`, 0x10038A60 in the DLL):

```
0F 57 C0        xorps  xmm0, xmm0
66 0F 2F 01     comisd xmm0, qword ptr [ecx]
0F 94 C0        sete   al
C3              ret
```

The right test. It stood at `0x8256D0` in an earlier game image of ours with Stewie's Tweaks 10.05, and the
10.05 DLL holds it once (file offset `0xCEFF8`), while 9.70's run is nowhere in that DLL. In the 9.70 DLL it is
the other way round: 9.70's run once (`0xC0EE4`), the right run nowhere.

```
8B 41 04        mov    eax, dword ptr [ecx+4]
0B 01           or     eax, dword ptr [ecx]
0F 94 C0        sete   al
C3              ret
```

The engine's own function at that address starts `55 8B EC 83 EC 08 89 4D FC 8B 45` and is also right.

## Why a NaN reads as empty

9.70's run reads `item` and `next` as one double (`next` is the high dword) and compares it with 0.0. `comisd`
sets ZF, PF and CF for an unordered result, so `sete` returns 1 for a NaN as well as for 0.0. The double is a NaN
when its exponent bits are all 1 and its mantissa is not 0. A head with a non-zero `item` therefore reads as
empty when its `next` pointer lies:

- from `0x7FF00000` to `0x7FFFFFFF`, or
- from `0xFFF00000` up.

It also reads as empty, as it should, when both dwords are 0, and, wrongly, when `item` is 0 and `next` is
`0x80000000` (minus zero).

The engine's sort of the animation list (`0x5FF950`) takes nodes from the head and stops at the first head the
test calls empty. Whatever lies behind that node is lost.

In this setup the game's 8-byte blocks lay from `0x80D4xxxx` to `0x85Axxxxx` at the main menu, and the player's
list, made while the data loaded, lay from `0x8000564C` up. So the heap passed through `0x7FFxxxxx` during the
data load, and a list whose nodes were taken there was cut.

## What was measured

Every row is a start of the game by script to the main menu, with a small xNVSE plugin of ours that logs each
animation list when it is made (`birth`) and its node pointers. Totals: third-person list of 1317, first-person
list of 512. "Five more interface mods" is the profile with M.U.X. Interface Overhaul, M.U.X. Weapon Icons, OX
Toolkit, Vanilla UI Extension and Transparent Power Armor Interface on, and the HUD mods they replace off.

| setup | starts | player's list at birth |
|---|---|---|
| with five more interface mods, 9.70's run in place | 6 | short in 6 of 6: 364, 297, 1151, 740, 643, 1052 |
| the same, `[Tweaks] bInlineVanillaFunctions = 0` (the run stays) | 6 | short in 6 of 6: 1076, 647, 759, 773, 1106, 898 |
| the same, `[Inlines] bMisc = 0` | 6 | whole in 6 of 6 |
| the same, 9.70's run in place, the plugin under its new file name, no write | 1 | short: 512 of 1317 |
| the same, the plugin writes the right run over 9.70's after Stewie's write | 6 | whole in 6 of 6 |
| the profile without the five interface mods, 9.70's run in place | 6 | whole in 6 of 6 |

`[Inlines] bMisc = 0` also undoes Stewie's other writes of the same group (`0x4839C0`, `0x6B7F20`, `0x63F7B0`,
`0x401000`, `0x401030`), so that row shows the group. The row with the right run written back at `0x8256D0`
alone, the other five left in place, shows the one function.

In all six starts of that row, the plugin's node log found four nodes of the player's list with their `next`
pointer in the window, for example:

```
nodes menu Characters\_Male\IdleAnims 1317 lo 7FFF0B88 ... nan 4
```

With the right test those nodes did no harm: the list stayed whole at the main menu and through every later
pass.

Nine more starts with the right run written and nothing else that re-makes a list: the player's list 1317 and
the first-person list 512 at the main menu and after loading a save, the third-person map with 1081 keys, and the
weapon drawn in every start. The keys of the map equal those of an earlier start whose list was whole.

The profile without the interface mods had the fault less often: 0 of 6 short at birth here, 1 of 9 short in an
earlier count. With fewer files the heap likely passes the window before or after the player's list is made;
this was not read.

## How to check your own game

At the main menu, read the 11 bytes at `0x008256D0` of `FalloutNV.exe` with a memory viewer (Cheat Engine's
Memory View, "Go to address", or x32dbg attached to the game).

| the bytes | reading |
|---|---|
| `0F 57 C0 66 0F 2F 01 0F 94 C0 C3` | 9.70's run: the fault can happen |
| `8B 41 04 0B 01 0F 94 C0 C3 CC CC` | the right integer test |
| `55 8B EC 83 EC 08 89 4D FC 8B 45` | the engine's own function |

Whether a given start is hit depends on where the heap's blocks lie during the data load, so one clean start
proves nothing.

## Remedies

1. Stewie's Tweaks 10.05 (or later), which holds the right test. For a modlist this means moving a core plugin
   over 17 months of changes, so it is the list makers' step; it was not tested in this setup.
2. `[Inlines] bMisc = 0` in the `nvse_stewie_tweaks.ini` that wins. The list was whole at birth in 6 of 6
   starts. It turns off all six of the group's writes, not only the faulty one, and it changes a value the
   list's makers chose. NVCombat 0.37.0 checks for Stewie's bytes at `0x4839C0` and turns its rival part off
   without them; version 38 drops that check.
3. Write the right 9 bytes over 9.70's exact run after Stewie writes it. Stewie writes in its PostPostLoad
   handler. xNVSE sends PostPostLoad to its listeners in the order the plugins loaded, and in this setup that
   was the order of the lower-cased DLL file names in MO2's merged `NVSE\Plugins` folder. Our plugin is
   therefore named `zMUAnimList.dll`, so it loads last and its listener runs after Stewie's. It writes only when
   the 11 bytes are 9.70's, reads them back, and writes nothing else. It needs no hook. The fifth row of
   "What was measured" and the nine starts after the table are this remedy.

## Not known

- In which version between 9.70 and 10.05 the test changed. The readme in the 10.05 archive has no changelog
  by version, and the Nexus changelog was not read.
- Which other lists of the game the fault cut in play. The test is the list type's own and has 939 callers; only
  the animation lists were measured.
- How often the fault comes outside this profile, and whether the list's stock profiles show it. Their files
  differ, so their heap does too.
- Whether any thread of the game runs with denormals read as zero (MXCSR bit 6). There 9.70's test would also
  call every list of one item empty: with `next` 0 the double is a denormal, whatever the `item` pointer.

## Records

The full log of the work, with every start, is in `MODLOG.md`, the entries of 2026-12-14 and 2026-12-15 (series
K1, L1, M1, L2, M2, N1 and L3). The decisions and the reads are facts 73 to 77 and decisions D27 to D30 of
`docs/modern-into-needs-on.md`. The raw logs and memory images are kept outside the repository.
