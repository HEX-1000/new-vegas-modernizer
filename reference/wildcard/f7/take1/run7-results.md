# F7 take 1, run 7 (light lane, Sonnet 5.5, 2026-12-06): stopped in step 3.5

DLL 5B718FEC85B4362F, Rivals table 26245 bytes 56E59046FF7FF2AB, both same. Crash log folders: only the old
CrashLogger.2026-12-01-01-54-28.log in overwrite\Root\Crash Logs; no new crash.

## Passed
- Step 1: keys set. Step 2: all six log lines as expected (34, opcode base, form lookup, table 354 bases / 505 lines,
  ready, settings "rival 1, rival log 1 ... due after 20 real s, make 0"). No "rival: OFF".
- 3.1: F3Lab load took 10 min 29 s (14:22:42 to 14:33:11; runs 1 to 5: 116 to 332 s). "a load starts" 3.4 s after the
  line, "rival load: no record in this save", tgm True. Four men placed (rA 1868, rB 2100, rC 1300, rD 2277 units,
  los 1.0). `fight12_placed.png` shows three distant men; the fourth not seen in the picture.
- 3.2: candidate FF0023D6, 88 units away, slot 0, Rags (band jackal, female, melee), due day 19.12 (now 15.63,
  fDebugReturnSeconds); message, Disable, MarkForDelete, "put away ... 1 tick(s) after Disable". Message in the corner of
  `fight12_ini.png`. No frozen picture, no "shot:" line.
- 3.3 done. 3.4: rA, rB, rD GetDead 1. rC answered "requires a reference" to every command from 14:37:48 (before the
  kill), so rC is the put-away original (FF0023D6 by the log). `GetIsReference` was "not read" for all four, so no
  "left alone" line came and `--skip-ref` separated nobody. rC GetDead None.
- 3.5 start: "back on place's spot: moved 619 units, now 0 from the spot, facing 180" (the new tool step works).

## Stop in 3.5
- "Rags is due ... and waits for no trail point" until 1335 s. The walk started at 14:42:08.
- 1343.711 (5 s into the walk): `Rags returns (slot 0, rank 1) at the trail point 4 (-33184, -26005, 5937), 1754 units
  from the player: FF0023D6; escorts 1 of 1: FF0023D7; weapon 0011A8B9 (rank 1, melee)`. Trail point 4 is the place's own
  start spot (-33183.6, -26005.2). The returned man has the SAME form ID as the put-away original (FF0023D6).
- 1344.696: holds the weapon; message "has found you"; hunt line "in memory, 2095 units from the player, fights".
- 1345.697 (1 s later): `rival message: "Rags is dead."` and `rival: Rags (slot 0) is dead; the record ends, his escorts
  are left over`. Nobody killed him (the player does not shoot, the other men were dead).
- `watch` then cut the walk short ("walk cut short; keys released", "stopped after 10 s"), so no "the walk: N units"
  line, no hunt lines with a falling distance, no `face_*.png`, no LNGetName, no 3.6 or 3.7.
- Not read: why the record read dead one second after the return. Possible link (unverified): the new reference got the
  put-away original's form ID FF0023D6, and the dead test may have read the old, killed/deleted state. Medium lane to
  read `plugin/src/` (the dead test, the spawn's returned ID) and the game's log; do not take this as read.

Game and MO2 left running; the party (Rags FF0023D6, escort FF0023D7) is in the yard. Files: `a/msg_1.png`,
`a/msg_2.png`, `a/walk_before.png`, `a/NVCombat` log is the game folder's.
