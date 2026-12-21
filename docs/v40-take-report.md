# Version 40's take: report (light lane, 2026-12-20)

Decided 2026-12-20 (heavy lane, Fable 5.2): `docs/feature-plan.md`, F11, "After version 40's take, decided", and
F12 for the compass. Two corrections from that read: both men who got away were found dead before a return
(000F9CDD at 1598.7 s, 00178903 at 2071.4 s; the log's "found dead before his return" lines), so no rival is out
and no man "stayed out"; and the HideFromTarget rows are not higher as a share of the fight rows (10.8 %, against
12.9 % in version 39's take and 11.6 % in version 38's).

Logs: `../showcase/play-20261217/logs/sitv40-start1/` (NVCombat.log, squad CSV, nvse.log, MUAnimList.log). INI copies and sha256: `../showcase/play-20261217/ini/sitv40/`. Saves backup: `C:\Modlists\_backup\20261220-saves-before-s01-sittingv40` (37 files, equal to needs-on's before the sitting).

## Before and after
- T1: no process running; 159 GB free; `verify` 7 differences, all expected (DLL 61f3d4d6, INI dd75c682, F10 table 89087eb7, rivals table 8c82a7a0, `Death Counter.ini`, copy `modlist.txt` cc2b1ee7, `needs_on_vs_copy`); B5 hashes: NVCombat.ini dd75c682, MUAnimList 73e6df21, falloutprefs df7b1395.
- T2: keys set and shown as written (`bNoGiveWay` 1, logs 1, `fEscapeChance` 1, `fEscapeGap` 60, `iMax` 3, Squad bEnable/bFlank 1). Crash folders before: `CrashLogger.2026-12-14-11-40-47.log`, `CrashLogger.2026-12-11-18-51-55.log`, `crashDumps` 0.
- After: no new crash file, `crashDumps` 0. S2: three files back (hashes equal to `sha256.txt`; logs 0, `fEscapeChance` 0.5, `fEscapeGap` 600, `iMax` 3). S3: `archives.txt` was 1323 bytes (MO2 filled it); copy kept as `archives.txt.mo2-filled`, 0-byte file restored. S4: 7 differences, same as T1. S5: needs-on saves 41 (37 before), newest Autosave - 6.

## T4 and T5 (pass lines)
- First line `NVCombat 40, built Dec 20 2026 12:51:50`; settings line present (1); `rival: ready` 1.
- Exit: `exit message 1: 147612 camera frames, 0 faults, player FOV field left to a downstream value 0 times` (at 2849 s).
- Gang men fought: fiend 98 lines (also ncr_trooper, insect, deathclaw, bighorner, war_dog, gecko, wild_dog).
- "give way (the odds)" outside civilian/brahmin/critter: 0. "rival FAILED|SQUAD FAULT": 0.
- `v40_first_run.py --take`: decisions 19 (counts); `yes lines against the rules: 0`; `overlaps 0; escapes without an end line 0`. PASSED. (Its "first run's line (step 9)" says "not passed"; not a pass line in the take.)

## T6 (no pass line)
- Decisions: no (he cannot become a rival) 10, no (not a full-mode kind) 6, yes 3. No "no slot" (0), so `Rival.iMax` stayed 3.
- Escapes 3, all Fiends, all "the weakest man of his group":
  1. 000F9CDD: start 3392 units from the player, nearest 3359, end 6095; first Flee goal 3.0 s after start; got away (farther than fAwayFar) after 18.0 s. Away point at turn 0 then turn 1 (+40 degrees); home failed the home check.
  2. 00178903: start 6445, got away after 0.7 s (home passed, 6896 units from the player); last seen 5246 units out (stayed in the world).
  3. 000FB843: start 3961, nearest 3724, dead after 3.2 s.
- `f10_flee_count.py`: 19,950 rows, 239 actors; Flee 548 rows (2.7 %), of them 428 a rival's escape, 112 give way, 8 reposition. Give-way rows: 10 actors, deathclaw 6, civilian 3, brahmin 1 (the 10 are non-gang kinds, matching the 0 above). HideFromTarget under "fight": 1925 rows of 47 actors (gun 0: 1686, gun 1: 239), against 1,069 rows of 17 actors in version 39's take (`docs/v39-take-results.md`). Not a pass line; it is higher.
- `rivals' escapes started 3; groups' decisions 19, ... no slot 0, another running 0, fEscapeGap 0, the draw 0`.
- The grep for "combat target at his first tick / killer as the engine recorded it / returns (" printed nothing.

## T7: Arca's answers (Turkish, as given)
1. Seen a man break off and run? "2 kez birinin benden kaçtığının bildirimi geldi de, combatta olduğum için asla görmedim öyle kaçıp kaybolan." The log has two got-away escapes.
2. to 5. (poorly armed, timing, run and vanishing, came back): not answered, nothing seen; not asked.
5. (added later) Did a man who ran come back? Not waited for. Arca: "geri gelmelerini beklemedim, birkaç gün beklesem gelirlerdi bence, bir sıkıntı yoktur herhalde". A guess, not seen: the log has no `returns (` line (the sitting was shorter than a game day), so the return of men who got away was not tested.
6. Crouching enemy waiting? "evet bir kez oldu gördüm ilk başta".
7. Anything senseless? "hayır başka garip bir şey olmadı".
Also, unasked: the game "muazzam çalışıyor", "kesinlikle daha iyi bu son değişikliklerle", long play, many fights.

## Verdict (T9)
- Question 6 is a yes: by T9 the report goes to the heavy lane (item 9 of "decided"), not to the release. Detail not asked: when in the sitting, which kind, and whether it was an escaping man or an ordinary enemy. HideFromTarget under "fight" is also higher than version 39's.
- Questions 2 to 5 have no answer; escapes did happen (2 got away, 1 dead) but Arca saw none.
- Version 40 stays installed in needs-on; version 39's backup is untouched. No commit.

## New request from Arca (for the heavy lane)
Show an enemy on the compass (red dot, bottom centre of the screen) from the moment he sees and shoots at the player, because with the widened NPC sight Arca sometimes cannot find the shooter for a long time. Arca asked whether a mod switches this off or whether it goes against the game's nature. Not answered by measurement. Known from files: `Sweet Dynamic Detection System` is on in needs-on, `Two-Way Compass Fade` is off, `plugin/README.md` line 1538 says compass marks were "not asked for, so now left out".
