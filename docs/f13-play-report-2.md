# F13, the second long play in needs-on: report (light lane, 2026-12-24)

Version 50 (DLL SHA-256 starts BB628A84BC5777A6), INI `2ee45843be533a95...`, profile Needs On. Commands: `docs/feature-plan.md`, F13,
"The second long play's commands". Files: `reference/wildcard/f13/long-play-2/` (`start1/`, `f13_play.txt`, `l7-answers.md`). No
judgement here.

## The start (L4)

One start, 2026-12-23 evening to 2026-12-24 02:21 (the log's clock runs to 20,355 s, idle time included). Arca left by the pause menu.

- `check.py --play`: RESULT: 5 FAILED. The five are the exit-line checks. The log has no exit message and ends in ten-second clock
  lines in an interior cell. Every other line PASS. Cause not looked into. The first long play's crashed start also had no exit
  lines; this one has no new crash file.
- `f13_play.py`: not passed (2):
  - "15 rows with mh 1 and a fled value": the known line ("Version 50's short start, done").
  - "000F9CE7 has KillTarget with Move at t 18804.287 while held": **not foreseen by the commands. For the middle lane.**

## Events (L5)

No OFF line, no fault line, no "rival FAILED" line, no new crash file, no key changed.

## Numbers (L6; the whole output is in `f13_play.txt`)

- Far rows (block 10), version 48's play in brackets: 1,403 rows (1,042); held 34.4 % (23.3 %); the gun not on him 29.9 % (35.0 %);
  unseen 5.7 % (16.0 %); fire cover 2.8 % (15.6 %); his patience is over 26.1 % (1.9 %); seen, his gang keeps to hidden ground 16.5 %
  (0.0 %).
- Hold (block 2): 32 melee men of the rule, 23 held, 266 s held, 531 s free, 66 s rush. Rushes: the target is near 10, a hit damaged
  him 2, he joins 1, he rushes on 1.
- Held rows with a sight row: 503, the target had a line of sight in 374 (74 %). 42 held lines, 1 breaks the hold.
- Ground (6): 39 searches; ring point 20, his unseen place 9, nothing 7, a comrade's 3; taken 24, arrived 20, failed 4, given up 0.
- Patterns (7): gangs drawn Run 7, Creep 13, Round 3, Wait 9; held 44, 117, 63, 42 s; first blow after the first held row, median:
  55 s (1 man), 40 s (3 men), none, none; 4 goes. Hops in `check.txt`: 5 of 6 searches.
- Run (block 1), melee Fiends: 14 men, 3 within 300 units, 12 at full health on their last row (the earlier baseline: 9 of 41 and
  33 of 41).
- Shooter's place (8): high ground 17 searches, 408 points, 404 too low over the target, 3 too low over him, 1 beyond his closing
  distance; 26 places taken; turn round the target median 1 degree, most 6 (6 roles).
- Counts from `check.txt`: held lines with reason 15: 26. Men who got away: 1. Put away by the engine's list: 0. Switched on again: 0.
  Rival returns: 1, of them in a parent worldspace: 1. Parties called off: 0.

## Rivals

- 313 s: Hex (Fiend, rank 1) returned with 2 of 2 escorts, 3,703 units from the player, from worldspace 00148C05 into its parent
  000DA726. Hex was dead at 352 s, both escorts by 356 s.
- The log's "got away" line is that return's. No new escape is seen, so the put-away was not tried in this play.

## Arca's words (L7)

- Rival return: "2 kişi vardı yanında, doğaldı"
- Melee hiding: "En azından açıktan koşa koşa üzerime gelmediler, bir kaç kez sneak up yapabildi hatta başarıyla bir kaç melee
  silahlı npc"
- A long boring fight: "Hayır, sıkan uzun bir kavga olmadı"
- Question 1 (did the man who got away disappear) was not asked: nobody got away. Arca: one play is enough.

## The two open points, read (middle lane, 2026-12-24)

### The KillTarget line of 000F9CE7: the rule worked, the pass line does not know the distance

- The rows: at t 18803.774 his target is 1,333 units away, his goal is 4 (ActivateCombatItem). At 18804.287 it is 1,173 units away,
  his goal is 14 (KillTarget) with Move, and his state is still held. At 18804.441 the log says "held -> rush: he rushes: the target
  is near", 1,158 units. The sight rows have 1,280 units at 18803.959 and 1,173 at 18804.288.
- The cause: the plugin refuses a blow only while the target is farther than fMeleeRush (1,200) at that moment (`HeldFar` in
  `plugin/src/main.cpp`). The state changes at the next verdict. Between the two a man can be held and allowed to attack; here the
  row is 0.15 s before the verdict.
- The tool: `broken_holds` in `tools/f13_play.py` does not look at the distance. It found this one row in 42 held lines here, and none in
  the first long play (17 and 21 held lines) or the short starts of versions 48 and 50 (8 and 3).
- No change to the plugin is needed. Proposed for the pass line, which is the heavy lane's: leave out a row whose `tdist` is within
  fMeleeRush. The line "no row has mh 1 with the target within fMeleeRush when the row before it was within it too" still catches
  a man who stays held with the target near. Not changed in the tool.

### The missing exit lines: the plugin never got an exit message

- The game was still running long after the log's last line (02:21:30): the game's own `falloutnv_error.log` was written at 05:19:33, with
  radio lines at its end. The PC was powered off at 06:14:26. When the game itself ended, between those two times, is not recorded.
- NVCombat writes its clock line only from a camera frame. The log has other gaps of this kind in the same start, the longest
  3,972 s, and then goes on. So the log's end is the last camera frame, not the end of the game.
- An exit through the pause menu wrote "exit message 1" in the first long play's start 1 and in the short starts of versions 47, 48 and 50.
  Here no such line came, so the game most likely did not end that way. This does not fit "Arca left by the pause menu" above; Arca is
  asked. A main thread that hung at 02:21 is not ruled out by the files.
- No sign of a crash: no new crash file, no application error or hang in the Windows event log.
- What is lost: the exit lines' totals, so the fault counts of the five checks are not confirmed by them. `check.txt` has PASS for "no
  fault, OFF, FAILED or NOT as read line" over the whole log. The last autosave is of 02:15:04.
- Also seen: `ConsoleOut.txt` has `tcl` on at 02:12:19 and off at 02:12:29, ten seconds without collision near the end of the play.

## Next

1. Middle lane: done, above. No build, no key changed.
2. Heavy lane: the two pass lines (this one, and "mh 1 and a fled value"), then judge the rules, set the values, name the release.
   needs-on keeps version 50 and its keys until then.
3. Going back to version 48 costs the rivals of saves made while a man is held away. Arca was told before the play.

## Corrected by the heavy lane (2026-12-24)

Judged in `docs/feature-plan.md`, F13, "After the second long play, decided". Four statements above are wrong:

- "Arca left by the pause menu": Arca left the game open. No exit message could come; no hang.
- "No new escape is seen": FF00249E, a Fiend, got away at 18,917.7 s (01:57:33) and was put away (the rival Itch).
  `check.txt`'s "men who got away: 1" is this man, not Hex's return. Question 1 of L7 had a subject.
- "15 rows with mh 1 and a fled value: the known line": the rows are the wanderer 00162207's with the verdict give way
  (`f10` 1), not rows of an escape (`f10` 3). The escape's rows are there too, 9 of 1B0028E3, without a `fled` value.
- "leave out rows with `f10` 3" would not have passed this play. The line is replaced (item 4 of the decision).
