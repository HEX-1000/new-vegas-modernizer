# What is published, and in which order

Decided 2026-12-15 (heavy lane, Fable 5.2), after D29 of `docs/modern-into-needs-on.md` and the user's word of the
same day: the page, the repository and the episode are done in order once the needs-on profile is confirmed and
frozen. Replaced, not appended to. Nothing is posted, pushed, uploaded or released without the user's yes for
that step.

## A. The finding's report (does not wait for the freeze)

The fault is in a file that every player of FNV Wild Card 5.8 loads, so the report goes out when it is right,
not when the episode is ready. Three things make it right.

1. Series N1 (D29): the one function shown by a patch of that function alone. Without it the report can only
   name the group `bMisc`.
2. Stewie's Tweaks 10.05 read as bytes (light lane; ten minutes). The user downloads the main file of Nexus mod
   66347 by hand and unpacks it into `D:\Projects\New Vegas Mods\downloads\stewie-10.05\`, outside the instance
   and the repository. It is never installed and never loaded. A byte search of its `nvse_stewie_tweaks.dll` for
   9.70's run `0F 57 C0 66 0F 2F 01 0F 94 C0 C3` and for the right run `8B 41 04 0B 01 0F 94 C0 C3`; the page's
   changelog between 9.70 and 10.05 read by eye for a line on this.

   | the DLL holds | reading | the report goes to |
   |---|---|---|
   | the right run and not 9.70's | Fixed in the current version. | The makers of FNV Wild Card: 5.8 ships 9.70 with `[Inlines] bMisc = 1` in every profile. Not to lStewieAl. |
   | 9.70's run | The current version has the fault. | lStewieAl, and the list's makers. |
   | neither | The inline is built another way. | Nobody yet: the middle lane reads the routine that writes `0x8256D0` in 10.05, then this table again. |

3. The note, `docs/findings/list-empty-test.md` (middle lane). For a reader outside the project: the versions;
   the two runs with their instructions; why a NaN reads as empty and which pointers make one (0x7FF00000 to
   0x7FFFFFFF, 0xFFF00000 up); what was seen (the counts of M1, M2, N1 and L3, a `nodes` line); how to check
   one's own game (the 11 bytes at `0x8256D0` at the main menu); the remedies (the version step 2 names,
   `[Inlines] bMisc = 0`, the plugin's fix, with the DLL's file name `zMUAnimList.dll` and why it has it: D30);
   what is not known (which other lists are cut, how often outside
   this profile). No claim beyond the record. Committed and pushed with the user's yes: the repository is
   public, so the push is the publication.
4. The report's text (middle lane), short, with the link to the note. Where each addressee takes bug reports
   is read on their pages first. The user posts it, or says yes to its posting.

Not reported: kNVSE's thread (D29).

## B. NVCombat 38 (middle lane, its own session; after L3, before Part 3)

D29: the rival's readiness no longer asks for the bytes at `0x4839C0`.

- Files: `plugin/src/rival_math.h` (`ReadyWhy` loses the bytes as a condition), `plugin/src/main.cpp`
  (`RivalSetup`, `RivalReadyCheck`: the compare becomes a log line that names `as read in lab`, `the engine's
  own` or `other` with the bytes), the host test of `rival_math.h`, the version number, `plugin/README.md`.
- Check: the host tests; the build clean. In the game: "rival: ready" in Part 3's short start. If
  `vfs_winners.py` shows that an `NVCombat.dll` in `$X` wins over `[NoDelete] MU NVCombat`'s, one start by
  script before Part 3 in M2's state (`bMisc = 0`, made and removed as M2 made it) with the DLL in `$X`:
  "rival: ready" on the engine's own bytes. If it does not win, that start is left out and the entry says so.
- Not touched: anything else of NVCombat; the 0.37.0 release's files; `[NoDelete] MU NVCombat` before Part 3.
- Not in 38 unless it is ready by then: Calixo69's report on removal from a save (`docs/handoff-publish.md`,
  "Open").

## C. After Part 4 (the profile confirmed and frozen; the test saves and characters wiped)

1. Release 0.38.0 of NVCombat, by the steps of `docs/release-plan.md` for the new version (the zip, the byte
   check, the tag, the GitHub Release). The changelog's first line: the rival part was off in a game without
   Stewie's Tweaks' inline at `0x4839C0`.
2. The repository: `README.md` and `plugin/README.md` brought to the state of the frozen profile; a link to the
   note of A 3. Whether the fix is offered as a file of its own depends on the list's answer to the report: if
   the list moves to a Stewie's version with the right test, it is not published.
3. The Nexus page: `docs/nexus-page.md` first, then the form: the new file, the changelog, the requirement
   text for the rivals, a line for players of the list on the finding.
4. The episode, by `docs/video-plan.md` as replaced on 2026-12-17 (heavy lane): the footage is the character
   Arca in the frozen profile, continued from the Novac save, and the finding joins the episode in its AI
   part. Next is that plan's step 1, the take order (middle lane).
5. The Nexus Videos link and the sharing texts.

## D. Release 0.41.0 (plugin version 41; versions 39 and 40 not released alone)

Ordered by `docs/feature-plan.md`, F11, "Version 41's play check", item 6 and T9; the play check passed on
2026-12-21 (`docs/v41-play-check-report.md`).

1. The new freeze: `reference/wildcard/modern-into-needs-on/freeze-20261221` (done 2026-12-21, middle lane).
2. The texts and the trial zip by `docs/release-plan.md` steps 1 to 4 (done 2026-12-21, middle lane; `MODLOG.md`).
3. The user's yes on the zip's file list, `plugin/release/NVCombat_README.md`, `release-notes-0.41.0.md` and
   `docs/nexus-page.md` ("Update to 0.41.0"). Given 2026-12-21 ("onaylıyorum"), for GitHub and Nexus.
4. After the yes (light lane): one commit of everything pending since `1c92d4a`, push, `make_release.py --copy-ini`
   again, the byte check, tag `v0.41.0`, `gh release create`, then the Nexus form by `docs/nexus-page.md`.

## E. Release 0.50.0 (plugin version 50; versions 42 to 49 not released alone)

Ordered by `docs/feature-plan.md`, F13, "After the second long play, decided" (2026-12-24, heavy lane), items 6 and
9. Arca's word of that day: nothing more is built, and the GitHub and Nexus pages are brought to the version that
runs ("güncelleyeceğiz şuan çalışan halle"). That word orders the release. The yes of step 4 is still asked, on
the finished texts. No step needs a game start, and needs-on is not touched at any step.

1. The tool's two pass lines (middle lane): F13, "The two pass lines, to change". Its checks pass before step 3.
   Done 2026-12-24; one printed count was 10 where the plan had 9, accepted by Arca.
2. The new freeze of needs-on, as D 1 (middle lane): `reference/wildcard/modern-into-needs-on/freeze-20261224`.
   Done 2026-12-24.
3. The release INI, the texts and the trial zip by `docs/release-plan.md` steps 1 to 4 (middle lane). Done 2026-12-24
   (`MODLOG.md`).
   - `plugin/release/NVCombat.ini` by item 6 of the decision. Check: its values differ from 0.41.0's INI in the keys
     item 6 names and in no other; `tools/release_ini_check.py` against needs-on's INI names only the logs and
     `[Tactics] bHighGround`. Another difference: stop, to the heavy lane.
   - The zip's DLL is needs-on's, not a new build: 553,984 bytes, SHA-256 starts BB628A84BC5777A6. The two tables
     are needs-on's, byte for byte (the rivals table has 20 bands).
   - The texts: `plugin/release/NVCombat_README.md`, `plugin/release/README.md`, `release-notes-0.50.0.md`,
     `docs/nexus-page.md` ("Update to 0.50.0"), and what `tools/make_release.py` names of the version. What they
     say is in item 6: the changes for the player, the limits, what was tried of `bParentedAway`, going back to
     0.41.0.
4. Arca's yes on the zip's file list, `NVCombat_README.md`, `release-notes-0.50.0.md` and `docs/nexus-page.md`.
   One yes covers GitHub and Nexus. Given 2026-12-24, on the condition that nothing in it is illogical or personal ("eğer
   içinde bir mantıksızlık ya da kişisel dosya yoksa onaylıyorum"); checked the same day (`MODLOG.md`).
5. After the yes (light lane): one commit of everything pending since `ec48574`, push, `make_release.py --copy-ini`
   again, the byte check, tag `v0.50.0`, `gh release create`, then the Nexus form by `docs/nexus-page.md`, as D 4
   and the entries of 2026-12-21 in `MODLOG.md` did it. A step whose output differs from 0.41.0's: stop, to the
   middle lane.

## F. Release 0.51.0 (plugin version 51: the camera sliders)

Asked by Arca on 2026-12-29. The profile is frozen (`reference/wildcard/modern-into-needs-on/freeze-20261229`); no step
needs a game start or touches needs-on.

1. The texts, the release INI (0.50.0's values, new comments) and the trial zip by `docs/release-plan.md` steps 1 to 4
   (middle lane). Done 2026-12-29 (`MODLOG.md`). The slider page ships in the zip at
   `NVSE/Plugins/tweaks/MenuConfig/NVCombat.json`; Stewie's Tweaks stays optional.
2. Arca's yes on the zip's file list and the texts, for GitHub and Nexus. Given 2026-12-29.
3. After the yes: one commit of everything pending since `98ce45d` except `reference/wildcard/player-faces/faces.md` (a table
   made from Dragbody's files; that plan's decision 5), push, `make_release.py --copy-ini` again, the byte check, tag
   `v0.51.0`, `gh release create`, then the Nexus form by `docs/nexus-page.md`. Done 2026-12-29 (`MODLOG.md`).
