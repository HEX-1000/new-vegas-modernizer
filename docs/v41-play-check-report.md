# Version 41's play check: report (light lane, 2026-12-21)

Verdict: all pass lines passed. Arca saw no problem; decision on question 7 left to Claude: the version stays (release 0.41.0 is the middle lane's next step). Nothing committed.

Logs: `../showcase/play-20261217/logs/sitv41-start1/` (NVCombat.log, squad CSV, nvse.log, MUAnimList.log, `v40_out.txt`, `v41_out.txt`). INI copies and sha256: `../showcase/play-20261217/ini/sitv41/` (with `archives.txt.mo2-filled`). Saves backup: `C:\Modlists\_backup\20261221-saves-before-s01-sittingv41` (41 files, equal to needs-on's).

## Before and after
- T1: no process running; 159 GB free; S3 first (`archives.txt` was 1323 bytes, MO2 filled it; copy kept, 0-byte file restored); `verify` 7 differences, all expected (DLL 95a3ee5a, INI b72d65c4, F10 table 89087eb7, rivals table 80def718, `Death Counter.ini`, copy `modlist.txt` cc2b1ee7, `needs_on_vs_copy`). B5 hashes: NVCombat.ini b72d65c4, MUAnimList 73e6df21, falloutprefs df7b1395. Crash folders before: `CrashLogger.2026-12-14-11-40-47.log`, `crashDumps` 0.
- T2: the three log keys set to 1; every shown value as T2 lists.
- After: no new crash file, `crashDumps` 0. S2: three files back (hashes equal to `sha256.txt`; logs 0). S3: `archives.txt` 0 bytes. S4: 7 differences, same as T1. S5: needs-on saves 41 (41 before).

## T4 and T5 (pass lines)
- First line `NVCombat 41, built Dec 21 2026 15:22:31`; settings line 1; `rival: ready` 1.
- Exit: `exit message 1: 54881 camera frames, 0 faults, player FOV field left to a downstream value 0 times` (1207 s).
- Gang men fought: fiend 77, war_dog 10, great_khan 3, ncr_trooper 2, mercenary 2.
- "give way (the odds)" outside the rules: 0. "rival FAILED|SQUAD FAULT": 0.
- `v40_first_run.py --take`: decisions 11; `yes lines against the rules: 0`; `overlaps 0; escapes without an end line 0`. PASSED.
- `v41_play_check.py`: `version 41's new lines: PASS`. Staying originals: 00132873 (Ripjaw), 1B022F94 (Rot). Verdicts against the rule 0; (a) 3 fights read at 15 s, failed 0; (b) failed 0; (c1) failed 0; (c2) 0 cornered lines, failed 0; (c3) 0 read. The (c2) and (c3) lines were not read: no man was cornered in the log.

## T6 (no pass line)
- Decisions: no (fEscapeGap) 5, no (not a full-mode kind) 4, yes 2. Escapes 2, both Fiends, both "the weakest man of his group", both got away:
  1. 1B022F94 (Rot): start 4735 units, got away 4.4 s later (farther than fAwayFar); message at 475.3; found dead before his return at 568.5 (life state 1; Arca killed him, message "The Fiend who got away from you is dead."). Staying original: 190 rows with f10 3, about 96 s, nearest 1060, last 1576 units.
  2. 00132873 (Ripjaw): start 2761, got away after 22.5 s (out of view beyond fEscapeAway); message at 1007.9. 251 rows with f10 3, about 127 s, nearest 2732, last 6015.
- No `returns (` line; no cornered line; no `is forgotten`.
- `f10_flee_count.py`: 8570 rows, 86 actors; Flee 421 rows (4.9 %), all a rival's escape; HideFromTarget under "fight" 761 rows of 15 actors (10.5 % of the fight rows; version 40's take 10.8 %, version 39's 12.9 %, version 38's 11.6 %).
- `rivals' escapes started 2; groups' decisions 11 ... fEscapeGap 5 ... cornered 0`.

## T7: Arca's answers (Turkish, as given)
1. "2 kez a fiend has got away from you, this is not over mesajini gordum, bi kere de kacani oldurdum onun mesajini gordum, bi sikinti yok gibi". (The earlier open question is answered: the "is dead" message was seen.)
2. "evet sorun yok kacmalarda".
3. "kaciyordu uzaga dogru orada da dusmanlari vardi ncr birligi, olmeden hemen once bi egildi kacacak yeri kalmadigi icin... bir sikinti gormedim". The log has no cornered line for him: the crouch before the death was not the cornered rule; not investigated.
4. "sorun gormedim, bu konuyu baska onemli dedigin bir detay yoksa gecelim". The crouching Fiend or Viper question is closed by this.
5. "yerinde bence": the rate stays (`fEscapeChance` 1, `fEscapeGap` 300).
6. "gormedim simdilik".
7. "nasil uygun gorursen oyle karar ver": the version stays.
Unasked, noted: the compass (F12): Arca hears far gunfire and has to search for the fight; Arca does not want to break the game's mechanics. New work named by Arca: weapon-based and role-based behaviour for enemies (see the handoff of 2026-12-21).
