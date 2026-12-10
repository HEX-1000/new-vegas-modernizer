# Deleted evidence files

On 2026-12-10 every capture and data file under `reference/` and `docs/` was deleted from the author's folder:
mp4, mkv, png, jpg, raw, csv, log, gz and npy, 12,432 files, 69.4 GB. None of them was ever in this repository;
the repository holds only the text records. The records (`MODLOG.md`, `NOTES.md`, `docs/`, `reference/`) are
left as they were written, so they still name these files by path. A path of one of those types under
`reference/` or `docs/` names a file that no longer exists, with these exceptions:

- `docs/media/`: the README clips, in the repository.
- `reference/weapons/*.csv` and `reference/consumables/*.csv`: kept, outside the repository.
- The 22 files below: moved to a folder next to the repository (`../showcase/`), same relative path. Not in the
  repository.

Logs named only by file name (`nvse.log`, `NVCombat.log`, `CrashLogger.*.log`) usually mean the game folder's
copy at the time of the record, not a file in this repository.

Tools that read generated csv files (for example `tools/f10_doctrines.py` reads `reference/wildcard/f10/roster/`)
need their generator run again first (`tools/f10_roster.py`).

## Moved to `../showcase/`

- `docs/f10-take/V33/fight8.mp4`
- `reference/fnv/probe/move/m1/review/M1_review.mp4`
- `reference/wildcard/f2/t3/f2b_review_cut.mp4`
- `reference/wildcard/f3/step6b/review_step6.mp4`
- `reference/wildcard/f9/reach/take/3g-turn.mp4`
- `reference/wildcard/final/copy/start2/b/fight6.mp4`
- `reference/wildcard/g1/sweep_before_after.png`
- `reference/wildcard/g1/sweep_sheet_open_left.png`
- `reference/wildcard/lod-pop/20261201/pan_game_part.mp4`
- `reference/wildcard/lod-pop/take3/X0.mkv`
- `reference/wildcard/p1/p1_clips.mp4`
- `reference/wildcard/p2/v15/chair/chairH2.mp4`
- `reference/wildcard/p2/v15/knock/push90.mp4`
- `reference/wildcard/p3/v16/p3v16_review.mp4`
- `reference/wildcard/p4/shake/p4shake_review.mp4`
- `reference/wildcard/p4/v19/p4v19_review.mp4`
- `reference/wildcard/s2/review/s2_user_fight_0-25.mp4`
- `reference/wildcard/s2b/clip/S2b-clip.mp4`
- `reference/wildcard/s3/fight/fight.mp4`
- `reference/wildcard/s3/halved/review/S3_halved_review.mp4`
- `reference/wildcard/s3b/review/S3b_review.mp4`
- `reference/wildcard/s4/wayA/video/review/S4_wayA.mp4`
