# Final pass, Part A items 2 and 3: the copy's plugins, read 2026-12-07 (medium lane)

The game and MO2 were closed. Nothing in the copy, the original profile or the list was changed.
Commands: `tools/esp_overlap.py --in-place` (new switch: the plugin counted at its own place) and
`--check-masters` (new), `tools/dragbody_patch.py` into the scratchpad, `tools/race_playable.py` (new).
Outputs: `overlap/*.txt` and `*.tsv` (one per plugin), `overlap/masters.txt`, `overlap/moved/`, `races.txt`.

## Masters

`esp_overlap.py --check-masters` over the copy: 235 active plugins, every file found, no plugin names a master
that is not active before it ("no master fault").

## DragbodyMerge.esp with MU Dragbody Patch.esp after it

The patch was built again from the copy as it stands, with the command of D1 (`docs/feature-plan.md` line 2977,
plus the hands of 2026-12-04, which the tool now always builds): `--restore-npc NVDLC01Christine --restore-armor
NVDLC01ChristineOutfit`. The new file is byte for byte the installed one (SHA-256 D1F2398868E0251A...). So the
installed patch is what D1's decided rules give on today's set: no value is lost beyond the ones D1's part 3
decided to leave, and none of the order changes below touched the patch's input.

The overlap counts at their places (`DragbodyMerge.esp.txt`, `MU Dragbody Patch.esp.txt`) are kept for the
record. The patch's "lost" and "both" rows name `DragbodyMerge.esp`, plus one NPC_ SNAM and one NPC_ DNAM row of
`YUPDate.esm`: the patch's rule takes the winner's value where the merged plugin's value is an older one. After the
patch only `Atmospheric Lighting Tweaks.esp` wins a record of it (one CELL), as D1 decided.

## The twelve races (item 3)

`race_playable.py`: 152 races in `DragbodyMerge.esp`, 152 not playable in their winning record. The twelve the
patch overrides (000RaceSato, McNamara, FiringRangeDude, ElijahChristine, Jed, Daniel, Dawes, Loyal, Hanlon, Benny,
DocMitchell, PapaKhan) are won by `MU Dragbody Patch.esp`, not playable. The patch's SHA-256 begins D1F23988.

## The other three plugins only in the copy (for the heavy lane)

- `Dynamic Controller.esp`: no master, 154 new records, overrides nothing.
- `RoniPiplight.esp`: overrides one record, `PipboyLight640` (LIGH 0002923E), whose winner is FalloutNV.esm; its
  DATA and FNAM are the plugin's own change. No "lost" or "both" row.
- `pipboy2500_newfeat.esp` (place 216, after `World.esp`): overrides `PipBoy` (ARMO 00015038) and `PimpBoy`
  (ARMO 0011BACB). Rows: BNAM and DNAM of both lost (YUP - Base Game + All DLC.esm's change); PimpBoy's ETYP lost
  and MOD3 "both" (`fixy crap ue.esp`'s change). Its own changes: FULL, MODL, MOD2, MOD3, MOD4, YNAM. No later
  plugin wins either record. Every row: `overlap/pipboy2500_newfeat.esp.tsv`.

## Found: six shared plugins stand in another place in the copy

`final_freeze.py make` found the shared plugins out of order. The difference of the two `plugins.txt` (and the
same in `loadorder.txt`): in the copy `TFRP - L38 Control Room Overhaul.esp`, `Supplemental Ammo Crafting.esp`,
`DynamicWeaponSpread.esp`, `Faster Terminals.esp`, `RAD-JustAssortedModsPatch.esp` and
`Campfire_Cookin'_NoAddiction.esp` stand earlier than in the original (Campfire Cookin' at 124, in the original
145). The copy's `plugins.txt` of 2026-11-26 20:33 (`_backup`, before S3) has the original's order; the one of
2026-11-30 19:59 (before D1) has the new one. No record of the project names this move.

What it changes, read with `esp_overlap.py --in-place` in both profiles (`overlap/moved/`): for five of the six
the rows and the later winners are the same in both profiles. For `Campfire_Cookin'_NoAddiction.esp` they are
not: in the original it loads after `PerkOut.esp` and wins 16 food records (ALCH: Salisbury Steak, Yao Guai,
Mole Rat, Ant, Bloatfly meat and others); in the copy it loads before `PerkOut.esp`, and PerkOut wins those 16.
So the food items' effects and conditions differ between the copy and the original.

This is a difference of the set that `docs/final-pass.md` does not list. Putting the original's order back would
change the copy, which Part A must not do. For the heavy lane, before Part B: keep the copy's order (and write it
into "The set as it stands"), or put the six plugins back in the original's order before the freeze.
