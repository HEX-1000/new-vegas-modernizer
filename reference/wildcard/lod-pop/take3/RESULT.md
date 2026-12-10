# L1 take 3, 2026-12-04 (medium lane, Opus 5.5): result

Repaired. With the mod `[NoDelete] MU Object LOD Box Fix` ticked in the copy there is no pop in X0 (third
person) and none in X1 (first person), and the tall ridges stand behind the fence in all four of X0's stills,
as in R0's. One start of the game, two sweeps.

## The build

`tools/lod_box_fix.py`, from `cause/lod_scan.py` and `cause/lod_types.py`. Its parse refuses a file unless it
is like the 1,088 read by the heavy lane: header line and version 20.2.0.7, only the seven block types of
`cause/lod_types_out.txt`, exactly one `BSMultiBoundNode` (block 0), `BSMultiBound` and `BSMultiBoundAABB` (24
bytes), the blocks ending where the footer starts and the footer naming block 0 as the only root, no rotation,
scale 1, node translation 0, every shape with a data block that has vertices.

- The first `scan` refused every file: the check "the blocks end at the end of the file" forgot the NIF footer
  (8 bytes: the number of roots, 1, and the root, 0). The check now reads the footer. That was the one repair of
  the tool; the files were never refused for what they hold.
- `scan` of `C:\Modlists\FNV Wild Card\mods\[PH] Wild Card Object and Tree FNV LOD\Meshes\Landscape\LOD`:
  1,088 files, 0 refused, 460 with more than one shape, 388 out of the box by more than 1 unit, 378 by more
  than 64 (WastelandNV 373, GamorrahWorld 2, TheStripWorldNew 2, NVDLC03BigMT 1, as in `cause/lod_scan_out.txt`).
- `build`: "files written 388, refused 0"; 470,071,263 bytes, the size `cause/lod_types_out.txt` gives.
- `verify`: passed. 1,088 files checked, 388 patched, none extra; every patched file has its source's size and
  differs only in the box's 24 bytes; the largest "out of box" is -0.993 in the patched files (every vertex at
  least 0.99 units inside) and 0.016 in the others.
- The fault's block `WastelandNV.Level4.X-8.Y-8.nif`: box before x -32804..-32443, y -27316..-23553, z
  5902..6028 (the first shape's strip); after x -33039..-15119, y -34071..-14686, z 5643..10100 (all four shapes
  and 1 unit).

## The mod

`C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Object LOD Box Fix\meshes\landscape\lod\<worldspace>\Blocks\`,
388 files, nothing else. The copy's `profiles\[NoDelete] MU Hardcore Performance\modlist.txt` got
`+[NoDelete] MU Object LOD Box Fix` as its first mod line (MO2 and the game closed; CRLF kept, 35 bytes added,
the rest byte for byte); the file before is `modlist.txt.bak-20261204-lodbox` beside it. No other profile
changed.

## The check

The user started MO2 with the copy, CONTINUE, "hazır", Alt+Tab to the game. `nvse.log` of the start: LOD Fixes
(version 133), FogCulling and EngineOptimizations "loaded correctly".

A's view as take 2 set it for B0 and B2: `cow wastelandnv -8 -7` (`X_load.png`: the console was still open,
closed with one tap of Right Ctrl), `X_prep.txt` (`tgm` "God Mode enabled.", `tdetect`, position read back as
-32163.91, -26071.50, 5912.08, hour 12, `fw 000FFC88`), `X_view.txt` (angles read back as x -1.55, z 79.55),
`raw "rel 1825 0"`. `X_view.png` against `take2/A_view.png`: compass at E, the tall tower in the middle, the
fence and the ridges on both sides, third person, no sneak text; the camera stands a little nearer the
character, and the sky is pink as in B2 (the weather change after `fw`).

| Sweep | Condition | Verdict | Largest sum3 | Events >= 40 | Take 2's sweep to compare |
|-------|-----------|---------|--------------|--------------|---------------------------|
| X0 | third person, 5714 counts, rows 150 to 262 | no pop | 45.6 | 7 | R0: 12 pops, 71.6, 21 |
| X1 | first person, 6800 counts, rows 100 to 220 | no pop | 53.4 | 4 | F1: 12 pops, 97.6, 12 |

Read from the pictures: `X0_sheet.jpg`, `X1_sheet.jpg` (every event with sum3 >= 40) and `X0_key.jpg`,
`X1_key.jpg` (at R0's and F1's pop times). In every row the ridges are in both frames and the difference shows
only the thin edges of the tower, the buildings, the fence and the character moving with the turn; there is no
filled band along a ridge. The events of X0 and X1 all fall in fast parts of the turn (dx 5 to 9).

`still_compare.jpg`: R0 and X0 at 1.0, 3.0, 15.4 and 16.5 s. X0 has the tall rocky ridges behind the fence in
all four, as R0. X0 starts a few degrees off R0 (the tower stands a little further right).

## State after the check

After the user closed the game and MO2:

- No crash log of 2026-12-04 in either crash folder (`overwrite\Root\Crash Logs`, the game folder's `Crash
  Logs`).
- `overwrite`: only `Config\zebumper\zebumper's cross mods config.ini` rewritten (62 bytes, same size), as in
  takes 1 and 2 (`overwrite_before.txt`, `overwrite_after.txt`).
- `selected_profile` names the copy; the mod is still the first mod line of its `modlist.txt`.

## Files

`X0.mkv`, `X1.mkv` (clips), `X0_pre.png`, `X1_pre.png`, `X_load.png`, `X_view.png`, `X1_view.png`,
`X_prep.txt`, `X_view.txt`, `<name>_pop2.csv`, `<name>_sweep.txt`, `<name>_<t>.jpg` (top four events),
`<name>_at_<t>.jpg`, `<name>_sheet.jpg`, `<name>_key.jpg`, `still_compare.jpg`, `overwrite_before.txt`,
`overwrite_after.txt`. `sweep.py` is take 2's, writing to `take3/`.
