# F10 take, item 6: Jacklyn (2026-12-03, about 23:00 to 23:08)

Keys: F10.bOn=1 F10.bLog=1 Squad.bLog=1 Squad.fLogInterval=0.5 Squad.bScriptFight=1.
Logs are in the game folder `[NoDelete] Stock New Vegas` (NVCombat.log, NVCombat_squad.csv), not in `overwrite\Root`
at this point (the game's folder holds them after the exit; overwrite\Root held only the 18:41 session).
Save: the user's own autosave face to face with Jacklyn; the user made a new save there and repeated 7 to 8 fights.

Log findings
- "script fight: StartCombat on 00106515" at 350.6, 390.8, 415.1, 950.0, 962.9, 1002.5, 1022.2 s: the console-free
  script StartCombat reaches the hook (6 to 7 fights).
- Each time: verdict `wanderer`, confidence 2 ("his value 2, his form's 2"), "fight (a script started his fight)",
  and "squad weigh: the gate is left to the engine for 00106515" about 1 to 6 s later.
- Last "f10 test" line (1032.5 s): F10's verdict given 56, unlike the engine's 1, verdicts made 60, give way 0,
  repositions 0 (refused 0). No "should not hold" line seen. No new crash log (newest in the game folder
  is 20:20, before this session; overwrite\Root has none after 12-01). Exit message normal at 1045 s.
- CSV (lone target, ratio 0.06 to 1.2, fown 4324 vs fest 806 in some rows): he stays goal 2 rows only on the
  engine's side; F10 never said give way.

User's answers (Turkish, summarized)
- Q1: she walks away with her back turned, hardly attacks while watched, shoots as soon as the user turns: matches the
  quest, "immersive". So `bScriptFight` 1 is right.
- Q2: she did not flee even at very low health (the user's health was low too). The user likes it. One try to flee
  after two bullets in 7 to 8 fights, "normal". F10's give way count is 0, so that flee was the engine's, not F10's.
- Wish (for the heavy lane): NPCs flee rarely; at near equal strength, numbers and health they fight to the death;
  clearly outmatched they flee or stay sneaky and avoid combat; even reckless ones should hold fire and take
  position for more damage (trigger discipline).

Not checked: which row of the CSV the one flee belongs to; per-fight timings.
Next: item 7 (F3Bison, takes A and B).
