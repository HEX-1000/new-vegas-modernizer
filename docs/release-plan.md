# Release plan: NVCombat as a packaged mod

Written 2026-12-10 by the heavy lane (Fable 5.2); carried out in full the same day (`docs/handoff-publish.md`). It answers items 2 and 3 of `docs/handoff-publish.md`: a GitHub
Release and a Nexus page. Changed the same day after the user's answers ("The user's answers"): no run without
the list, and both sites go ahead. Nothing is published before the user's one yes in step 5.

## What was read for this plan (2026-12-10)

- `plugin/build/NVCombat.dll`, `plugin/dist/.../NVCombat.dll` and the DLL in the modlist copy
  (`mods\[NoDelete] MU NVCombat`) are the same file: version 37, 454144 bytes, sha256
  `6a05d62293321923fbdf2f1c8c83f9d23a98a7ff8516d21034bff5e12824b144`. It is the DLL of the final pass and of
  every session since; today's session ran 7093 s and ended "173285 camera frames, 0 faults".
- The plugin needs the game at 1.4.0.525 (`NVSEPlugin_Query`, `main.cpp` near line 7099) and xNVSE. It loads no
  other DLL and looks up no command of another plugin. The two scripts it compiles for rivals
  (`kRivalSpawnText`, `kRivalCountText`, `main.cpp` 6105 to 6127) use the game's and xNVSE's commands only.
  JIP LN, JohnnyGuitar, Stewie's Tweaks, kNVSE and B42 Recoil appear in the source as things it works beside, not
  as things it calls.
- The tables name bases by plugin file name and form ID. A row whose plugin is not loaded is skipped and counted
  in `NVCombat.log` (`ModIndexOf`, `main.cpp` 5958; the log lines at 6013 and 6907). Of the F10 table's 7135 base
  rows, 6454 are in `FalloutNV.esm` and the four story DLCs; of the rivals table's rows, all but 25 are in
  `FalloutNV.esm`. So the same tables serve a game without the list; the list's own NPCs fall to the defaults.
- `plugin/NVCombat.ini` is the stage 0 file: every feature off, the log on. The INI the user plays with is the
  copy's (`mods\[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.ini`, 192 keys); it differs from the repo's file in
  84 keys (camera values, FOV 81, every feature switch).
- xNVSE 6.3.10 lies in the list's game folder (`[NoDelete] Stock New Vegas`: `nvse_loader.exe`, `nvse_1_4.dll`),
  and that folder's `Data` holds only the game's ten ESMs. An MO2 profile with every mod off is the game, the
  DLCs and xNVSE.
- Not known: how NVCombat behaves outside the Wild Card copy. Versions 8 to 37 ran nowhere else, and the `lab`
  install of versions 1 to 7 (`D:\Modding\FNV\MO2`) no longer exists.

## Decisions

1. The release is NVCombat alone. The other parts stay in the repository as source: each patches or drives
   another author's mod (`docs/handoff-publish.md`, the Nexus rules).
2. The DLL is version 37 as built. The release number is `0.37.0`, the tag `v0.37.0`.
3. The release INI is a new file, `plugin/release/NVCombat.ini`: the comments of `plugin/NVCombat.ini` with the
   values of the copy's INI as it stands on the day of step 1. A feature is on in it only if it is on in the
   copy's INI and `docs/feature-plan.md` or `MODLOG.md` records an in-game take that passed or the user's
   verdict for it; any other feature is off and the README calls it experimental. `[Debug]` and `[Probe]` logs
   are off. `plugin/NVCombat.ini` is not changed: `install_mo2.py --ini` and the host test use it.
4. The tables ship as they are, the ones that were played. 707 of their rows (682 in the F10 table, 25 in the rivals table) name records of 21 other authors'
   plugins by file name and form ID (no content of those plugins). Step 2 reads the Nexus rule on exactly this
   point before the zip is made. If the rule asks for those authors' approval, the zip's tables hold the rows of
   the game's ten ESMs only (a filter in the release tool), the README says so, and the full tables stay in the
   repository for users of the list.
5. One zip serves GitHub and Nexus, laid out as it installs into `Data`:
   `NVSE/Plugins/NVCombat.dll`, `NVCombat.ini`, `NVCombat_F10.txt`, `NVCombat_Rivals.txt`,
   `NVSE/Plugins/tweaks/inis/NVCombat_Tweaks.ini`, and at the root `NVCombat_README.md`, `NVCombat_LICENSE.txt`,
   `NVCombat_THIRD_PARTY.md`.
6. No run without the list (the user, 2026-12-10: no sitting, publish directly). So the README and the Nexus
   page say in plain words: built for and played only inside the FNV Wild Card modlist (the author's copy, 239
   plugins); not run without the list; by its source it needs only the game at 1.4.0.525 and xNVSE. No text
   claims more than that.
7. One yes of the user's covers both sites: the zip's file list, the README and the Nexus page are shown
   together (step 5). GitHub first, then Nexus.
8. Names. The GitHub repository `new-vegas-modernizer` is the whole project; NVCombat is the one part of it that
   is packaged. The DLL, the zip and the GitHub release keep the name NVCombat ("NVCombat 0.37.0"). The Nexus
   page is "New Vegas Modernizer - NVCombat" (the user left the name to Claude).
9. Nexus permission fields (the user, 2026-12-10): forks and changes allowed with credit, use for AI training
   allowed.

## Steps

Middle lane (Opus 5.5) unless a step names another. Each step ends with its check.

1. **The release INI.** Write `plugin/release/NVCombat.ini` by decision 3. Put the list of features, on or off,
   with the record that decided each (file and heading) into `plugin/release/README.md` as a table.
   Check: a key-by-key comparison with the copy's INI prints only the keys that decision 3 turns off or leaves
   to the code's start value; the host test's INI reader reads the file without an unknown key.
2. **The rule, then the zip.** Read articles 28 and 180 of help.nexusmods.com again; a change against
   `docs/handoff-publish.md` goes to the user. Answer decision 4's question from the article's own words and
   write the sentence that decided it into the handoff. Then `tools/make_release.py` writes
   `plugin/dist/NVCombat-0.37.0.zip` by decision 5 from `plugin/build/NVCombat.dll`,
   `plugin/release/NVCombat.ini`, the two tables (whole or filtered, by decision 4), the tweaks fragment,
   `LICENSE`, `plugin/THIRD_PARTY.md` and the README of step 3. Check: the tool prints the zip's file list and
   the DLL's sha256 (the value above); with filtered tables it also prints the rows kept and dropped per plugin,
   and the plugin's own parsers (`f10::ParseTable`, `rival::ParseTable`, run on the host) read both tables with
   0 lines not understood; `um publish check` on the unpacked zip with `--game` set to the stock game folder
   prints 0 failures, and every warning is answered in the handoff.
3. **The texts.** `NVCombat_README.md` for the zip (source: `plugin/release/README.md`): what each feature does
   and its INI section, where it was played (decision 6's sentence), requirements (the game at 1.4.0.525, xNVSE
   6.3.10 or later; optional: Stewie's Tweaks for the fragment, a sprint mod for the sprint camera, a pad for
   rumble), install with MO2 and by hand, uninstall (say what the rivals' co-save data does when the DLL is
   gone; read it in the source), the log's place, other camera mods (the sites it patches, from the source), the
   plugins the tables name, credits, the AI disclosure of the repository README, the licence. Then
   `docs/nexus-page.md`: the name of decision 8, summary, description, requirements, the tags "AI-Generated
   Content" and "AI Media", the permission fields of decision 9, the media from `docs/media`. Check: every
   claim in both texts names a file in the repository that holds it; `write-guard:scan` on the new files is
   clean.
4. **The installed copy against the zip** (no game start). Check: the zip's DLL and tables are byte-equal to the
   files in `mods\[NoDelete] MU NVCombat` (the tables from line 3 on; with filtered tables, the kept rows), and
   the zip's INI differs from the copy's only as step 1's check allows. This is what "the file that was played"
   rests on.
5. **The user's yes.** One message shows the zip's file list, `NVCombat_README.md` and `docs/nexus-page.md`.
   Nothing is committed to `main`, tagged or uploaded before the yes.
6. **GitHub Release** (light lane). Commit the new files, tag `v0.37.0`, `gh release create` with the zip; the
   repository README's "not a packaged release yet" paragraph is replaced by a link to the release. Check:
   `gh release view v0.37.0` lists the zip with the size the tool printed; the downloaded zip has the same
   sha256.
7. **Nexus page.** The user logs in. The form is filled from the draft, the zip of step 6 is the file, and the
   user presses publish, or says yes to that one click.

A fault report from a user without the list is the first evidence about the game without the list: it goes to
the middle lane, and to the heavy lane when a feature would have to be cut or changed.

## Not touched

- The profiles `[NoDelete] MU Hardcore Performance` and `[NoDelete] MU Hardcore Performance Needs On`, their
  saves and INIs, and the installed mod `[NoDelete] MU NVCombat`. The user's character lives in the needs-on
  profile (11 saves, the newest of 2026-12-10 12:48).
- `plugin/NVCombat.ini`, the two tables in `plugin/`, `plugin/src`, the MO2 instance (no profile or mod is added).
- Other authors' files: none goes into the zip or the repository.
- YouTube (memory note of 2026-12-10).

## The user's answers (2026-12-10)

1. The run without the list: no. Publish directly (decision 6).
2. The Nexus permission fields: yes to the recommendation (decision 9).
3. The name: left to Claude (decision 8).
