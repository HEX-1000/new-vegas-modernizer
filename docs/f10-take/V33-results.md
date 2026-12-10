# Version 33's take, lab fight (2026-12-04, plugin 33, set 8, hurt-at 0, 120 s)

Files: `docs/f10-take/V33/` (`place.out`, `go.out`, `fight8.mp4`, `fight-lines.txt` = the fight's log lines, the squad CSV rows
are in the game folder's `NVCombat_squad.csv`, t 785.5 to 802.2). Keys: those of "Version 33's take, the plan", item 1.
Log start (version 33 line, F10 settings line with `fire hold` 1, "f10 fire hold: ... cost call installed, ... cost call installed"):
all present, no site "left alone".

## Item 3 read
- Script fight: all 8 men "none -> fight (a script started his fight)" at 785.496 to 786.299.
- First verdict by the odds and the CSV `hurt` of that row (a row at or before the verdict):
  - FF002235 (ganger): give way at 787.5 s, R 0.0207, hurt -1.00 (the fire-hold line at the same second says "a hit damaged him", so the row came before the hit was counted).
  - FF002233 (ganger): give way at 789.5 s, R 0.116, hurt 0.27.
  - FF002236 (ganger): give way at 797.5 s, R 0.0389, hurt 0.32.
  - FF002232 (ganger): no verdict by the odds; no CSV row after 789.0 s (died).
  - Hurt 0 or more at 2 of 3 verdicts: a hit ended the script hold, as designed. The third (hurt -1.00) is the row-timing case above.
- Gangers "give way (the odds)": 3 of 4. Troopers: "fight", no later verdict for any of them. No "a rally holds" for a ganger.
- Flip: no ganger went from "give way" back to "fight". None went "give way" to "fight" with all four troopers alive.
- Fight length: all four gangers dead, four troopers alive (go.out), the CSV ends at 802.2 s (about 16 s of fight).
- Fire hold lines: 7. Over by "a hit damaged him" 5 (held 1.0 to 3.0 s), over by "its time" 2 (FF002236 4.4 s, FF002237 6.0 s).
  Counts: moves with fire dropped 3 (FF00223B), 5 (FF002236); plain attacks raised 1 to 6 for every man.
- Distance at the start: gangers 1628 to 2339 from the player, troopers 427 to 1096 from the player (ncr at y +400, gangers at y -1800 to -2400);
  between the sides about 2000 to 2800, above `fFireHoldNear` 700, so holds started for all eight (`fhold` 1 in the CSV).
- Longest `fhold` stretch per man: 0.5 to 5.6 s; every one moved (21 to 519 units) during it. No man stood still 3 s or more.
- Review video: Claude read frame 7 s only (troopers at the fence aiming, gangers out of view); not judged whether anyone walked to cover. Left to the user's review.

## For the heavy lane
- None of the three flags occurred: no give way -> fight flip, no hold with "moves with fire dropped 0" for every man (FF002237's hold ran its 6.0 s with 0 dropped but plain attacks raised 6; the others dropped some), no still man.
- One thing to read: the fight ended in about 16 s with the gangers dead, so `bFledHolds` and `fNerveScale` hardly ran in the lab.

# The play (F3Bison, no tgm after the user turned it off; log t 2349.2 to 2423.3, 75 s)

- Crash logs: none new (game folder newest 2026-12-03 20:20, overwrite\Root\Crash Logs newest 2026-12-01).
- Men in the CSV: 5 (000DA10B, 00176937, then 1B02034D and 1B02034C), kind powder_ganger. `fknown` above 0 in 96 of 156 rows
  (00176937: 36 of 64; 1B02034D: 14 of 16; 1B02034C: 12 of 14; 000DA10B: 0 of 28). The design's item 1 holds: F10 knew the player in the play.
- 00176937: 2363.4 "fight -> give way (the odds)", R 0.188 against threshold 0.239, "his level 0, the group's value 97". Two "squad flight"
  lines (2363.4, 2381.0), goal 2 in 36 rows (2363 to 2381), place "the engine's" (a door in another space, his home 1532 away, usable).
  No "a rally holds", no return to "fight" in the log.
- 000DA10B: "fight (no enemy known)" only; no row after 2363.0.
- 1B02034D and 1B02034C (appear at 2416): "fight (no enemy known)", then each a fire hold of 4.3 s over by its time (2422.1, 2422.8),
  moves with fire dropped 17 and 10, plain attacks raised 5 and 5; `fhold` 1 in 9 rows each. No verdict by the odds in the 7 s logged.
- Keys after the session: `F10.bLog=0 Squad.bLog=0`; the others stay (the user's word needed).

# The user's verdict (2026-12-04)
- 1 (fNerveScale 0.4): the convicts did not flee as easily as before, better. One fled when the user took the riot shotgun; none fled while the user held a pistol. "The last setting was good."
- 2 (bFledHolds): the man who fled did not come back; at the end of his flight he waited crouched.
- 3 (fOwnHealth 0): yes, they fought to the end, also when hurt.
- 4 (bFireHold): good. They could react a little faster, not needed.
- 5: no wish for enemies who stay hidden and never start the fight ("the game loses its meaning").
- 6: more immersive than vanilla and than the modlist. No senseless behaviour reported.
- Decision: the keys of the take stay as the setting: F10.bOn=1 iKnownValue=1 fHurt=0 fOwnHealth=0 fNerveScale=0.4 bFledHolds=1 bFireHold=1, bLog 0.
  Open for later, not now: a shorter fire hold (fFireHoldTime 6.0) if the user asks.
