# NVCombat release files

`NVCombat.ini` here is the INI of the packaged release (`docs/release-plan.md`, decision 3, step 1). It has the
comments of `plugin/NVCombat.ini` (the stage 0 file, which `install_mo2.py --ini` and the host test use and which is
not changed) and the values of the INI the user played with: `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU
NVCombat\NVSE\Plugins\NVCombat.ini`, read on 2026-12-10 (last written 2026-12-09 21:06; the session of 2026-12-10
12:48 ran 7093 s with it). Comments that named another value or said "the take decides" were rewritten to say
where the value came from.

Check: `python tools/release_ini_check.py "<the copy's NVCombat.ini>"`. On 2026-12-10 it printed 218 keys, no
unknown key, no reader limit broken, and only the 29 lines below marked "start value"; `release_ini_check: passed`.

0.38.0 (2026-12-17): the copy's INI is the same file (last written 2026-12-09 21:06), and the check printed
`release_ini_check: passed (0 problems)` again. `plugin/release/NVCombat.ini`, both tables, the fragment,
`plugin/THIRD_PARTY.md` and `LICENSE` have no change against the tag `v0.37.0`; only the DLL (version 38) and
`NVCombat_README.md` differ.

0.41.0 (2026-12-21): the copy's INI is the one of version 41's play check (last written 2026-12-21 19:04:18, sha256
b72d65c4...; `docs/v41-play-check-report.md`). The release INI got the ten `[F10]` keys of versions 39 and 40 with
the copy's values (`bNoGiveWay` 1, `sGiveWayKinds`, `fEscapeChance` 1, `fEscapeGap` 300 and the six other `fEscape`
and `iEscapeGroup` keys), the two keys of version 41 at the code's start value (`iEscapeStay` 1, `fCornerNear` 1000;
the copy has no line), the copy's `[Rival] fReturnDaysMin` 0.25, `fReturnDaysMax` 3 and `fGapDays` 0.5, and the
comments of `plugin/NVCombat.ini` for them. The check printed 230 keys, 31 "start value" lines and
`release_ini_check: passed (0 problems)`. Against the tag `v0.38.0`: the F10 table, the fragment,
`plugin/THIRD_PARTY.md` and `LICENSE` have no change; the rivals table has one new line (`T gone`); both tables are
byte-equal to the copy's.

0.50.0 (2026-12-24; `docs/feature-plan.md`, F13, "After the second long play, decided", item 6): the INI of needs-on is the
one of the second long play (last written 2026-12-23 19:08:15, sha256 2ee45843...). The release INI got the section
`[Tactics]` with the comments of `plugin/NVCombat.ini` and the play's values, `[Rival] bOnSight`, `bParentedAway` and
`bParentWorld` 1, `iEscorts1` 2 and `iEscorts2` 3, `iEscortsFaction1` to `iEscortsFaction3` 4, 5, 5, and `[Sight]
bPlayerLooks` 1. Against 0.41.0's INI no other key differs (230 keys then, 276 now). Two things differ from needs-on's INI:
the five `bLog` keys, which needs-on keeps at 1, and `[Tactics] bHighGround`, 0 here and 1 there. `release_ini_check.py`
has them as `OFF_KEYS`, and printed 58 "start value" lines and `passed (0 problems)`. Its limits are the reader's of
version 44 on (384 keys, values of 191 characters). The DLL and both tables are byte-equal to needs-on's. Against the tag
`v0.41.0`: the F10 table has new `K` lines (the ways of fighting by kind) and the same bases; the rivals table is new; the
fragment, `plugin/THIRD_PARTY.md` and `LICENSE` have no change.

0.51.0 (2026-12-29; `docs/player-presets-camera-health.md`, Part 2): the release INI keeps every value of 0.50.0's; only
comments changed. The author's own camera and aim framing of 2026-12-28 and 29 are in needs-on's INI and are not the
release's; `release_ini_check.py` has those 18 keys as `OWN_CAMERA`. The plan names "90 / 38 / -15 / 179" as the release's
camera; those are the values of `plugin/NVCombat.ini`, the stage 0 file, and the release INI has had 81 / 55 / -22 / 100
since 0.37.0. New in the zip: `plugin/NVCombat.json`. The DLL, the JSON and both tables are byte-equal to needs-on's; the
tables, the fragment, `plugin/THIRD_PARTY.md` and `LICENSE` have no change against the tag `v0.50.0`.

## The rule

A feature is on only if it is on in the copy's INI and `docs/feature-plan.md` or `MODLOG.md` records an in-game
take that passed or the user's verdict for it. Every log (`[Debug]`, `[Probe]`, each section's `bLog`) is off. On
2026-12-10 every switch that is on in the copy has such a record, so the release turns nothing off. 0.50.0 turns off
`[Tactics] bHighGround`, which found no place in two plays.

## The features

FP is `docs/feature-plan.md`, ML is `MODLOG.md`.

| Feature | Switch | Release | Record |
|---|---|---|---|
| Third-person rest camera | `[Camera] bEnable` | on | ML "2026-11-26 (night, light lane): port step S2b, camera at FOV 90 and crosshair, done and judged"; pose C: FP P4, "The verdict (2026-11-29, the user, after the review video)"; FOV 81: ML "2026-12-09 (medium lane, Opus 5.5): the in-game test list for the open items" |
| Shot limit 60 degrees | `[Camera] fShotMaxDegrees` | 60 | ML "2026-11-27 (night, light lane): version 10's take; the shot lands on the crosshair in all six cases; `fShotMaxDegrees` stays 60" |
| Aim camera, heights by weapon class | `[Aim] bEnable` | on | ML "port step S2b" (above); FP P3, "The verdict (2026-11-29, the user, after the review clip)"; ML "2026-11-29 (night, the user): verdict on version 19; all right, nothing to build" |
| Speeds of people (M1) | `[Move] bEnable` | on | ML "## Log", 2026-11-25 night: "the user watched the M1 review video. Verdict: the speeds walk 119, run 266 and sprint 431 are right" |
| Start and stop weight (M2) | `[Weight] bEnable` | on | ML "2026-11-26 (night, light lane): S3's halved weight checked in the game and judged right" |
| Speed by Agility | `[Agility] bEnable` | on | ML "2026-11-27 (night, light lane): port step S3b, speed by Agility and the shoulder swap, done; ..." (the user's verdict in it) |
| Power armor aim camera (P1) | `[PowerArmor] bEnable` | on | FP "P1. Third person in power armor (plugin version 9)"; ML "2026-11-28 (light lane): the user's verdict on P1's picture; P1 done" |
| Turn toward travel (M3) | `[Turn] bEnable` | on | ML "2026-11-28 (night, light lane): P2 items 5 to 7 for version 14; ..." (the user's play: "natural"); pad: ML "2026-11-30 (light lane): version 20's take on the pad passed, ..." |
| View kept at getting up | `[Turn] bGetUpKeepsView` | on | ML "2026-11-29 (evening, light lane): version 17's take; the getting up holds the view; ..." (a take that passed) |
| Dynamic camera (P4) | `[Dynamic] bEnable` | on | FP P4, "The verdict (2026-11-29, the user, after the review video)" (strength 2); FP P4, "The verdict on version 19"; sprint values: ML "2026-12-08 night (medium lane, Opus 5.5): ..." and the user's "the sprint camera is right" in ML of 2026-12-09 |
| Engine squad layer, flank, flank notice, weighing at sight, memory of a flight, flight home, `fHelpless` 0.5, rally (F3) | `[Squad] bEnable`, `bFlank`, `bFlankFirst`, `bFlankNotice`, `bWeighOnSight`, `bFledRemember`, `bFleeHome`, `fHelpless`, `bRally` | on | FP F3, "F3 closed (2026-12-03, the user's decision; ...)": "everything built in F3 stays" |
| Scripted fights left to the game | `[Squad] bScriptFight` | on | `docs/f10-take/J1-jacklyn-results.md` (2026-12-03): "So `bScriptFight` 1 is right" |
| Ambush | `[Squad] bAmbush` | off | off in the copy; FP F3, "F3 closed": "Not tried and off: ambush" |
| No flight without a place | `[Squad] bNoPlaceFight` | off | off in the copy; FP F3, "F3 closed": "Built and not proven in the game" |
| NPC sight by light (F8) | `[Sight] bOn`, `bSneaking` | on | FP F8, "The play with `[Sight]` on, and the decision (2026-12-04; ...)": "everything was fine" |
| Flight decision (F10), known value, fled men hold, fire hold | `[F10] bOn`, `iKnownValue`, `bFledHolds`, `bFireHold` | on | FP F10, "Version 33's take, done (light lane, 2026-12-04; ...)": the user's verdict and "the take's keys stay as the setting" |
| No flight on the odds for fighters (0.41.0) | `[F10] bNoGiveWay` | on | `docs/v39-take-results.md` (2026-12-20): all pass lines passed, Arca's "different, more exciting"; ML "2026-12-20: NVCombat 39's take with Arca": "`bNoGiveWay` stays 1" |
| The weak man's escape; the man who got away keeps away (0.41.0) | `[F10] fEscapeChance` 1 and the keys after it | on | `docs/v41-play-check-report.md` (2026-12-21): all pass lines passed, Arca saw no problem, the rate "yerinde", the version stays |
| Knife men hide from a drawn gun, by sight, on hidden ground, in four patterns with hops; by kind (0.50.0) | `[Tactics] bMeleeHold`, `bHoldSight`, `bHoldThrown`, `bHoldSeen`, `bGround`, `bPatterns`, `bHops`, `bByKind` | on | FP F13, "After the second long play, decided", item 5: "Stay on" per rule, with Arca's words |
| Short guns come near (0.50.0) | `[Tactics] bRange` | on | the same table: "Stays on" |
| A place on the flank; the short gun's flank (0.50.0) | `[Tactics] bFlankPlace`, `bFlankShort` | on | the same table: "Stays on"; for `bFlankShort` "no fault, and no effect seen in this play" |
| High ground for rifles (0.50.0) | `[Tactics] bHighGround` | off | the same table: 64 searches in two plays, no high ground found |
| Rivals of 20 groups, on sight only, more escorts; the return in a parent worldspace (0.50.0) | `[Rival] bOnSight`, `iEscorts*`, `bParentWorld` | on | the same table: Hex returned in the Mojave with 2 of 2 escorts; Arca: "2 kişi vardı yanında, doğaldı" |
| The man with an enable parent is put away (0.50.0) | `[Rival] bParentedAway` | on | not met in the play; FP F13, "Version 50's short start, done" (one start in the copy); the heavy lane's decision in item 5 |
| The player's look scaled too (0.50.0) | `[Sight] bPlayerLooks` | on | FP F13, "After the long play, decided", item 2; Arca: "Böyle kalsın" |
| Camera sliders in the pause menu (0.51.0) | `bEnable` in `[NVCombat Camera]` of `nvse_stewie_tweaks.ini` | off (the plugin writes 0 at the first start) | `docs/player-presets-camera-health.md`, Part 2, "In the game"; ML 2026-12-29, "Camera set by Arca, C2 and C3 done": "good now" |
| Pad rumble by kind | `[Rumble] bOn` | on | FP F6, "Rumble, read and designed (2026-12-04, ...)": "it rumbles, good", then 1.5 |
| Rivals (F7) | `[Rival] bOn`, `bParented` | on | `reference/wildcard/f7/take35/results.md`, "Sixth sitting, closed (2026-12-06, ...)": "The user's answer ...: `Rival.bOn` 1, `Rival.bParented` 1" |
| Rival escape note | `[Rival] bNoteEscape` | on | on (the code's start value) in the takes of the line above; no verdict of its own |
| Set3D guard (load crash) | `[Fix] bSet3DGuard` | on | FP F7, "The load crash, closed (2026-12-07, heavy lane, Fable 5.2; ...)": sitting 7 passed three starts of three; `reference/wildcard/final/RESULT.md`, rule 5 |

Not an NVCombat feature: the camera shake on a hit is the separate mod Dynamic Camera Shake (FP P4, "The verdict on
the shake").

## Keys at the code's start value

The copy has no line for these 58 keys, so the game ran with the code's start values; the release INI writes those
values (read in `plugin/src/camera_math.h` `DynCfg`, `plugin/src/move_math.h` `TurnCfg`, `plugin/src/config.h`
`Settings`, `plugin/src/f10_math.h` `EscapeCfg`, `plugin/src/tactics_math.h` and `plugin/src/rival_math.h` `Cfg`):

- `[Dynamic]`: the five `fDrawn*` and five `fSneak*` keys, `fSprintSide`, `fSprintHeight`, `fSprintTime`,
  `fSprintFrom`, `fSprintFull`, `fTrailBackward`, `fTrailSide`, `fTrailTime`, `fTrailMaxSide`, `fTrailMaxIn`.
- `[Turn]`: `fTurnTauRun`, `fTurnTauStand`, `fAimTurnTime`, `fPivotAngle`, `fAttackHold`, `iStates`, `bStick`.
- `[Squad]`: `fNoticeCooldown`, `sNoticeText`.
- `[F10]` (0.41.0): `iEscapeStay`, `fCornerNear`.
- `[Tactics]` (0.50.0): the seven `fMelee*` keys, `fHoldSightTime`, `fGroundMax`, `iGroundSources`, `iGroundRays`,
  `fGroundHead`, `fHopRest`, `fHopMax`, `fHopGain`, `fSideGain`, `fWaitNear`, `fShortGun`, `fLongGun`, `fHighMin`,
  `fHighWalk`, `fRoleTime`, `fRangeClose`, `fRangeFire`.
- `[Rival]` (0.50.0): `iEscortsFaction1` to `iEscortsFaction3`.

## Values outside the design ranges

`[Camera] fRestFOV` 81 is outside `kDesignRanges` (90 only), so `NVCombat.log` writes one note for it at each read of
the INI. The value still applies; it is the user's choice of 2026-12-09.

## Sources of the texts

Step 3's check: each claim of `NVCombat_README.md` and `docs/nexus-page.md`, and the file that holds it.

| Claim | Source |
|---|---|
| Game 1.4.0.525 only; the plugin does not load on another runtime | `plugin/src/main.cpp`, `NVSEPlugin_Query` (`runtimeVersion == kRuntime_1_4_0_525`) |
| xNVSE 6.3.10 or later | `plugin/src/main.cpp` near line 423 (interfaces laid out as 6.3.10's); `docs/release-plan.md` (xNVSE 6.3.10 in the list's game folder) |
| Played only in the author's copy of FNV Wild Card, 239 plugins (240 since 0.51.0); not run without it | `docs/release-plan.md`, "What was read" and decision 6 |
| Rivals use JIP LN's `SetRefName` and `TravelToRef`; without them no name and no walk order | `plugin/src/main.cpp`, `RivalLine` calls (`SetRefName`, `TravelToRef player 1`), return values not used; `docs/feature-plan.md` F7, "Version 34, to build", item 1 |
| The Stewie's Tweaks fragment stops the wheel from changing distance or view | `plugin/NVCombat_Tweaks.ini`; `docs/camera-design.md` (the fragment) |
| The sprint pose needs speeds above the run speed (a sprint mod) | `plugin/release/NVCombat.ini`, `[Dynamic]` sprint comment; `plugin/src/camera_math.h` `DynCfg` |
| Each part's behaviour and values | the comments and values of `plugin/release/NVCombat.ini`; `NVCombat.log` of 2026-12-10 ("settings:" lines) |
| Robots and turrets always fight | `plugin/release/NVCombat.ini`, `[F10]` comment (mode "none") |
| Sight: 5 times by day, 2 at night, outdoors, line of sight | `plugin/release/NVCombat.ini`, `[Sight]` comment and values |
| Rumble kinds and strengths; the game's Rumble setting | `plugin/release/NVCombat.ini`, `[Rumble]` |
| The Set3D guard | `plugin/release/NVCombat.ini`, `[Fix]` comment; `plugin/src/set3d_guard.h` |
| Rows of plugins not loaded are skipped and counted; defaults for the rest | `plugin/src/f10_math.h` and `plugin/src/rival_math.h` `ParseTable`; the table's `D` line |
| 0.51.0: the page, its switch and sliders, when a change acts, the restart message, the file the values go to, the aim view, B42's lens, the full-screen scope not tried | `docs/player-presets-camera-health.md`, Part 2, "The four answers" and "In the game"; `plugin/NVCombat.json`; `WithMenu` and `MenuStart` in `plugin/src/config.h`, `SeedMenu` in `plugin/src/main.cpp` |
| 0.51.0: with the switch off the camera is 0.50.0's; fights, rivals and movement unchanged; the same rival record | `git diff v0.50.0 -- plugin/src` (only `camera_math.h`, `config.h` and the camera parts of `main.cpp`; `rival_math.h` has no change) |
| 0.51.0: tried with Stewie's Tweaks 9.70 only; 240 plugins | `docs/findings/list-empty-test.md` (the list's version); `docs/player-presets-camera-health.md`, H2 |
| 7135 base rows, 6454 in the game and story DLCs; 726 rows of 21 other plugins (682 and 44; 707 until 0.41.0); their names | `tools/make_release.py` output; `plugin/test/release_tables.cpp` output; `docs/release-plan.md`, "What was read" |
| A3PC writes the same camera settings | `docs/wildcard-port.md` (the camera row and the rest camera row) |
| The patched places; chaining to another plugin's hook; not patched when not as expected | `plugin/src/main.cpp` `Chain`; `NVCombat.log` of 2026-12-10 (the "site" lines) |
| `NVCombat.log` in the game folder | `plugin/README.md`, "Logs (game folder)"; `plugin/src/main.cpp` `g_dir` |
| Rivals in the co-save record; disabled put-aways; the name set again after each load | `plugin/src/main.cpp` `RivalSave`, `RivalLoad`, `RivalPutAwaySend`, the `SetRefName` after a load; `docs/feature-plan.md` F7 (JIP's name map keyed by address) |
| Credits, AI disclosure, licence | `README.md`, `plugin/THIRD_PARTY.md`, `LICENSE` |
| Nexus tags and permission fields | `docs/handoff-publish.md` (articles 28 and 180, read again on 2026-12-10); `docs/release-plan.md` decision 9 |
| 0.38.0: version 37 started the rivals only with Stewie's code at 0x4839C0; its "rival: OFF" text; NVCombat never calls that function; version 38 logs the kind of code | `plugin/README.md`, "Version 38"; `ReadyWhy` in `plugin/src/rival_math.h` at the tag `v0.37.0`; `plugin/src/main.cpp` `RivalSetup` |
| 0.38.0: nothing else changed; the INI, tables and fragment are 0.37.0's | `git diff v0.37.0` on those files, empty on 2026-12-17; `MODLOG.md`, 2026-12-15 night, "NVCombat 38 built" ("Nothing else of NVCombat changed" in `plugin/README.md`, "Version 38") |
| Version 38 played: in needs-on since 2026-12-15, "rival: ready" | `MODLOG.md`, 2026-12-15 night (Part 3) and 2026-12-17 (Part 4: "rival: ready", Gage returned and died, "104326 camera frames, 0 faults") |
| FNV Wild Card 5.8 ships Stewie's Tweaks 9.70 with `bMisc = 1`; short lists; the weapon not drawn; 10.05's DLL holds the right test, not run here | `docs/findings/list-empty-test.md` |
| The report of broken camera and movement after removal mid-game; cause not known | `docs/handoff-publish.md`, comments of 2026-12-11 (Calixo69) and "Open" |
| 0.41.0: fighters do not give way on the odds; hurt they reposition; civilians, brahmin, critters, Cowardly men and a script's 0 still run | `plugin/README.md`, "Version 39"; `plugin/release/NVCombat.ini`, `[F10] bNoGiveWay` comment |
| 0.41.0: in 0.38.0 many enemies fled before they had been hit | `docs/feature-plan.md`, F11 / `MODLOG.md` 2026-12-19 heavy lane: take32, 76 of 215 gave way, 75 of them before any hit |
| 0.41.0: the weak man's escape (three men, a third lost, two left, the weakest; door, far home or 3000 units beyond; away out of view at 3500; one at a time, 300 s apart) | `plugin/README.md`, "Version 40" and "Version 41" (defaults); `plugin/release/NVCombat.ini`, `[F10]` escape comments and values |
| 0.41.0: the escape and `gone` message texts | `plugin/NVCombat_Rivals.txt`, the `T escape` and `T gone` lines |
| 0.41.0: the man who got away and stays keeps away; cornered within 1000 units he fights; the message at his death | `plugin/README.md`, "Version 41" and its second to fourth builds; `[F10] iEscapeStay`, `fCornerNear` comments |
| 0.41.0: returns in 0.25 to 3 game days, 0.5 between returns (2 to 4 and 1 before) | the copy's INI and `plugin/release/NVCombat.ini` `[Rival]`; the 0.38.0 release INI (2, 4, 1) |
| 0.41.0: a refused escort is disabled and removed | `plugin/README.md`, "Version 39" (F7 item 1 step 3); `docs/feature-plan.md`, F7, "Open after 0.38.0", item 1 |
| 0.41.0: the save's rival record is unchanged | `plugin/README.md`, "Version 39", "Version 40", "Version 41": "The co-save record (NVRV version 1) ... unchanged" |
| 0.41.0: version 41 played since 2026-12-21; sha256 95a3ee5a... | `docs/v41-play-check-report.md`; `MODLOG.md`, 2026-12-21 play check; `tools/make_release.py` `DLL_SHA256` |
| 0.50.0: how knife men hide, rush and go in (1200 units, hit, gang, patience), the four ways, the short guns' ranges (2 and 4 times), the flank place | `plugin/release/NVCombat.ini`, `[Tactics]` comments and values; `plugin/README.md`, "Version 42" to "Version 50" |
| 0.50.0: in 0.41.0 knife men ran across open ground | `plugin/README.md`, "Version 42", "Why": 33 of 41 melee Fiends at full health in their last row, 9 within 300 units |
| 0.50.0: Fiends lie in wait more often than NCR troopers | `plugin/NVCombat_F10.txt`, the `K` lines (Wait 35 and 15) |
| 0.50.0: in 0.41.0 a man tied to a switch stayed at his place, crouched; now he is put away | `docs/feature-plan.md`, F13, "After the long play, decided", items 1, 3 and 4 |
| 0.50.0: `bParentedAway` tried in one start, put away again after a load; not met in the long play; five put-aways in 600 s | `docs/feature-plan.md`, F13, "Version 50's short start, done" and "After the second long play, decided", item 5; `kHoldPuts`, `kHoldTime` in `plugin/src/rival_math.h` |
| 0.50.0: the return from the yard outside Vault 3 in the Mojave | `docs/f13-play-report-2.md`, "Rivals"; `[Rival] bParentWorld` comment |
| 0.50.0: 20 groups; 2, 3, 3 and 4, 5, 5 men; on sight only | `plugin/NVCombat_Rivals.txt`, the `B` lines; `plugin/release/NVCombat.ini` `[Rival]`; `plugin/README.md`, "Version 47" |
| 0.50.0: far enemies on the compass from farther away | `docs/f13-play-report.md`, "Seeing farther on the compass" (Arca's words); `[Sight] bPlayerLooks` comment |
| 0.50.0: a hiding man walks on under two goals; high ground found nothing in 64 searches | `docs/feature-plan.md`, F13, "After the second long play, decided", item 5 |
| 0.50.0: earlier saves load; 0.41.0 reads no rival from any save of 0.50.0 | `Unpack` in `plugin/src/rival_math.h` (reads record versions 1 and 2, writes 2) and in `git show v0.41.0:plugin/src/rival_math.h` (any version but 1 empties the store); `RivalLoad` in v0.41.0's `main.cpp` (the log line) |
| 0.50.0: 0.41.0 cannot read all of the new INI and rivals table | v0.41.0's `kMax` 256 keys (`config.h`), `kMaxBands` 16 and `kMaxNames` 256 (`rival_math.h`); now 276 keys, 20 bands, 485 names |
| 0.50.0: version 50 played since 2026-12-23; sha256 bb628a84... | `docs/f13-play-report-2.md`; `tools/make_release.py` `DLL_SHA256` |
