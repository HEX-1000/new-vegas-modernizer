# F7 take 1, run 6 (light lane, 2026-12-06): stopped in step 3.5

Plugin 34 (dll 5B718FEC85B4362F, Rivals table 26245 bytes). Log copy: `a/NVCombat-run6-stopped.log`.

## Passed
- Step 1: all three files "same"; crash log folders: only the old 2026-12-01 file, game folder empty.
- Step 2: all six load lines once, no "rival: OFF", no "NOT". After CONTINUE: "rival load: 1 rivals" (Dusty), as expected.
- 3.1: "a load starts" 3.4 s after the line; "rival load: no record in this save"; tgm True. Placed all four with los 1.0.
  The pictures show small distant figures; four could not be counted by eye (1300 to 2300 units).
- 3.2: all expected lines in order: candidate FF002345 (Sly, band jackal, female, melee), 85 units away; message
  "A Jackal got away from you. This is not over."; Disable; MarkForDelete; "put away (... the bit read 1 tick(s)
  after Disable)". `fight12_ini.png` shows the message in the corner. No frozen picture in fight12.mp4.
- 3.3: iDebugMake=0.
- 3.4: "GetIsReference not read" for all four; GetDead rA 1, rB 1, rD 1, rC None (not read). Read as: rC is the
  put-away original. No live man with GetDead 0.

## Stop: 3.5, no return
150 s watch (`p35`), 0 stills of messages. The log never has "Sly returns". Lines every 10 s from 985 s on:
- 985 to 1227 s (about 240 s, all kills were done by 14:02:26): `rival: Sly is due (day 19.39, now 15.64..15.70) and waits for the fight not quiet`
- from 1237 s to the end of the log (1377 s): `... and waits for no trail point`

Two things for the medium lane:
1. "due on day 19.39 (now 15.63, fDebugReturnSeconds)": with fDebugReturnSeconds=20 the due day is 3.76 days ahead, not
   20 real seconds ahead. The "is due" line prints with day 19.39 > now. Read how fDebugReturnSeconds becomes the due day.
2. "waits for no trail point" with fSpawnMin=1500, fSpawnMax=4000, fClearRadius=0 in the prison yard. Why no point
   is found (navmesh, the yard's size, the ring 1500 to 4000) is not read. `fight not quiet` for 240 s after the
   last kill is also unexplained (quiet after 30 s).

3.6, 3.7 and part B not run (they need the return). No new crash log. Game still open, player alive, tgm on,
Rival.iDebugMake 0, Rival.bLog 1.
stderr "shot:" lines: 0 in all four commands. "frozen picture" note: only in 3.2's video, "none of 3 s or more".
