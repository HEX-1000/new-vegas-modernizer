# Version 39's take: results (light lane, 2026-12-20)

Run from `docs/feature-plan.md`, F11, "Version 39's take" (T1 to T9). One game start, `S01gang`, about 50 min
(exit message at 3046 s). Logs: `../showcase/play-20261217/logs/sitv39-start1/`. Saves backup before:
`C:\Modlists\_backup\20261219-saves-before-s01-sittingv39` (43 files).

## Pass lines
- T1: `verify` 6 differences, all expected (DLL, INI, F10 table, rivals table, tweaks fragment, `Death Counter.ini`).
- T4: `NVCombat 39, built Dec 19 2026 21:24:27`; settings line found; `sGiveWayKinds: 3 kinds ...`; `rival: ready` 1;
  exit message 1: 159347 camera frames, 0 faults. No new crash file (newest 2026-12-14 and 2026-12-11; crashDumps 0).
- T5: give-way verdicts outside the rules 0; escapes starts 0, ends 0, overlaps 0; "rival FAILED"/"SQUAD FAULT" 0.

## Numbers (T6), from t 104.326
8,807 rows, 64 actors. Flee goal 11 rows (0.1 %; baseline 31.1 %), all under verdict "reposition". Flee under
"fight" 0 (baseline 36). HideFromTarget under "fight" 1,069 rows of 17 actors (baseline 1,281 of 42). Actors with a
give-way row 0 (baseline 76). Repositions 15. Rivals' escapes started 0. Verdict lines version 38 would have
judged in mode full: 2. No "returns" or "killer as recorded" lines.

## Arca's answers (Turkish, as given)
- Overall: "hissedilir şekilde farklıydı düşman davranışları, oyunun hem heyecanı hem de keyfi arttı"; "saldırıyorlar artık".
- 1 (crouch and wait): "hayır".
- 2 (fought to the end): "evet".
- 3: "siper aldılar, arkamdan dolaşan da oldu, combat vanilla değildi bence"; did not see the "flank" message in the
  last play, may be too little play.
- 4 (escape): wants an occasional escape, chosen as the man with the weakest inventory / least damage chance
  (example: 5 raiders, the weakest leaves); with a tuned rate, neither too often nor too rare; immersive.
- 5 (anything senseless): "saçma bişey görmedim".

## After the sitting
- `bLog` keys 0; `bNoGiveWay` stays 1; `MUAnimList.ini` and `falloutprefs.ini` put back (sha256 as before);
  MO2 had filled `archives.txt` (copy: `ini/sitv39/archives.txt.mo2-filled`), put back to 0 bytes. `verify`: 5 differences.
- Saves: 37 now, 43 before. Missing: `S01cam`, `Save 24 Arca Lucky 38 24 18 58`, `Autosave - 4`, `Autosave - 5`. New:
  `Save 32 Arca Prison Building 25 57 42`. Deleted by Arca on purpose (2026-12-20); not to be restored.

## Verdict (T9)
Yes to 1, 2, 3 (no straight rush; cover and a flank round the back). Question 4: no escape occurred (0 in the log), so
the escape's values (fEscape*) are untested in play; Arca's wish is a weak-man escape (see below).
- Arca's decision (2026-12-20): everything goes into ONE release, 0.39.0. Order: heavy lane (design) -> middle lane builds
  it as version 40 and takes it through a short take -> new freeze and publish (`docs/publish-order.md`) as 0.39.0.
  `bNoGiveWay` stays 1. The plan's "Version 40, wider rivals" is a separate, later item unless the heavy lane says otherwise.
- To the heavy lane first (a design wish, changes what is built): pick the man who escapes by his inventory/weakness
  among a group, with a tuned rate. Today a rival's escape draws on health, nerve, chance 0.35, gap 180 s.
- Decided 2026-12-20 (heavy lane, Fable 5.2): `docs/feature-plan.md`, F11, "The weak man's escape, decided" and
  "Version 40, to build: the weak man's escape". Read there too: this take had no man who could become a rival (no
  gang man among its 64 actors), which is why no escape started.
