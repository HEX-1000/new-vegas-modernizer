# F13, the long play in needs-on: report (light lane, 2026-12-23)

Version 48 (DLL SHA-256 starts DDEF2EC131E27BBE), INI `f885199f68e43e0e...`, profile Needs On. Commands: `docs/feature-plan.md`,
F13, "The long play's commands". Files: `reference/wildcard/f13/long-play/` (`start1/`, `start2/`, `f13_play.txt`). No judgement here.

## The starts (L4)

| | start1 (2026-12-22) | start2 (2026-12-23) |
|---|---|---|
| Length | about 27 min of log | about 3 h |
| End | closed from the game | crash |
| `check.py` | PASS | settings and "no fault/OFF" PASS; the five exit-line checks FAIL (no exit line after a crash) |
| `f13_play.py` | 3 NOT PASSED: 1B033327 attacks at 3426 to 3719 units, limit 3072 | 1 NOT PASSED: "1 rows with mh 1 and the target within 1200 units" |
| `f12_looks.py` | PASS | PASS |

## Events (L5)

- No OFF line, no plugin fault line, no key changed.
- One crash, start2, `start2/CrashLogger.2026-12-23-15-56-19.log`: access violation at FalloutNV 0x007AF430, main thread.
  The stack goes from the xNVSE main loop through `supNVSE` (`f_Bars_BarSetBarValue`) into a script function
  (`nvseRuntimeScript49DIP_ProcessUDF`). NVCombat is in the module list only, not in the stack. Arca: it came after opening
  Vault 3's gear door with its control panel (the door itself is the game's own behaviour, `VaultDoorSCRIPT`).

## Numbers (L6, both starts; the whole output is in `f13_play.txt`)

| | start1 | start2 |
|---|---|---|
| Ground: searches / places taken / arrived / failed | 17 / 12 / 9 / 0 | 18 / 17 / 10 / 1 |
| Found by: his unseen / a comrade's / ring | 9 / 1 / 7 | 4 / 2 / 12 |
| Held rows with a sight row, target had line of sight | 127 of 155 (82 %) | 114 of 169 (67 %) |
| Held rows by goal: Hide / FindTarget / none / KillTarget | 89 / 41 / 25 / 6 | 134 / 26 / 16 / 11 |
| Held lines, rows that break the hold | 17, 0 | 21, 0 |
| Hidden (mhw 14) rows without line of sight | 12 of 2 men, longest 3.5 s | 22 of 3 men, longest 7.5 s |
| Ambush (mhw 12) rows without line of sight | 0 | 12 of 1 man, longest 5.6 s |
| Men freed at their second verdict (reason 11) | 3 | 5 |
| Gangs' go | 2 | 10 |

Patterns, both starts together:

| | Run | Creep | Round | Wait |
|---|---|---|---|---|
| Gangs drawn / men held | 20 / 3 | 21 / 6 | 22 / 1 | 17 / 7 |
| Held seconds | 22 | 54 | 6 | 92 |
| Hops (median gain, units) | 0 | 2 (484) | 0 | 1 (409) |
| Hides set to fHopRest | 0 | 7 | 3 | 12 |
| First blow after the first held row, median | 14 s (1 man) | 190 s (2 men) | none | 20 s (2 men) |

- F13's earlier comparison (9 of 41, 33 of 41) is not read here: see block 1 of `f13_play.txt`.
- Shooter's place, start1: turn round the target median 6 degrees, most 76 (16 roles); start2: 3, 22 (12). High ground for a
  rifle found "nothing" 11 and 36 times; height gained read in 1 role, 9 units.
- By kind (both): fiend 70 gangs, Run 26 %, Creep 26 %, Round 24 %, Wait 24 % (expected 25, 20, 20, 35).
- On sight, start2: fiend yes 113, no 1; ncr_trooper no 12; ncr_heavy no 1.
- F12: targets with a scaled row at 3000 units or more: 73 and 68; highest `v` above -30: 73 and 66; gun men who fought the
  player among them: 5 and 17, all above -30. Returns: 0.

## Rivals

- start1: Mamba (Viper) got away at 265.9 s; her original stays in the world (enable parent); found dead at 303.0 s.
- start2: Hex (Fiend) got away at 2043.5 s from 2,799 units; her original stays in the world; away points were written at
  2123.7 s (player 381 units off) and 2501.5 s (2,038), "cornered, he fights on" at 2506.0 s (376); found dead at 2509.4 s,
  466 s after the escape. At 10861 s Hex's record still logged "is due and waits for the worldspace".
- No rival returned in either start.

## Arca's words (L7 and unasked)

- After start1: "oynadım bir süre bir tuhaflık görmedim".
- Question 1 (did melee men drop out of sight, did it look natural): "bıçaklı silahlı adam kaybolması gibi bişey hatırlamıyorum ama
  çok da oynamadım". Not asked again after start2. Questions 2 to 12: not asked.
- Escapes (the one complaint): "kaçanları kaçamadan öldürüyorum sürekli, bir yerde çöküyor oluyor"; "gözden kaybolduktan sonra
  bence kaçabilmesi lazım başarıyla"; "ağır hatta düşünülsün". The example, a Fiend killed crouching in a field long after the
  message, was told before start2 and is not in start1's log. Later, about Mamba's 37 s: "büyütecek bişey değil".
- Seeing farther on the compass: "compass da düşmanları daha uzun menzilde gördüğüm için daha hızlı indirdim" (a guess of Arca's).
- Hearing: in an indoor gang's base (a Monte Carlo building), with a loud rifle, some men in other rooms did not come; "bir tık
  daha perceptive olabilir npc'ler belki... eğer tabi risky ve costly olmayacak ise". Nothing of ours changes hearing; not checked.

## For the heavy lane

1. Judge each F13 rule, set the values, name the release. needs-on keeps version 48 and its keys until then.
2. The escape: whether a man who got out of view must be gone, against "A man with an enable parent, decided" (2026-12-06)
   and version 41's "keeps away".
3. The hearing wish.
4. The crash in the list's own script (not ours by the stack).
