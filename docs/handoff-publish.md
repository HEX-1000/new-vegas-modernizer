# Handoff: publish, state on 2026-12-10

Project is finished (verdict in `reference/wildcard/final/RESULT.md`).

Done on 2026-12-10:
- GitHub repo `HEX-1000/new-vegas-modernizer`, branch `main`; made public on 2026-12-10 at the user's request. Commits use the GitHub noreply
  address (set in this repo's local git config only). Content is chosen by the allowlist in `.gitignore`;
  `README.md` and an MIT `LICENSE` are in the repo. `um publish check` passed (0 failures).
- Left out on purpose: other authors' files (RoniPiplight.esp, pointlight.nif, the Pip-Boy 2500 script, the
  edited Fast Travel Expenses script, the edited Another Millenia and controller configs), build output and DLLs.
- Old path `D:\Projects\mash-ups` replaced in tools, plugin txt files and docs.
- Media cleanup: 22 showcase files (1.5 GB) moved to `D:\Projects\New Vegas Mods\showcase`, same relative paths.
  Every other mp4, mkv, png, jpg, raw, csv, log, gz and npy under `reference` and `docs` was deleted (12,432 files,
  69.4 GB); list in `showcase\deleted-files.txt`. Kept csv: `reference/weapons`, `reference/consumables`.
  mash-ups is now 158 MB. Docs that name deleted clips or pngs now point at missing files; `reference/DELETED.md`
  (2026-12-10) says so and lists the moved files, and `pad-tap/model.py` runs without its deleted csv.
- `NVCombat-archive` stays next to mash-ups, outside the repo.

Not done:
1. Done: the repo is public (2026-12-10).
2. GitHub Release and 3. Nexus page: planned on 2026-12-10 in `docs/release-plan.md` (heavy lane). NVCombat
   alone, one zip for both sites. The user's answers of 2026-12-10: no run without the list, publish directly;
   Nexus permissions as recommended; the name left to Claude (Nexus page "New Vegas Modernizer - NVCombat").
   Next: middle lane, steps 1 to 5 of that plan (the release INI, the rule and the zip, the texts, the byte
   check, the user's one yes), then the GitHub Release and the Nexus page.
   Steps 1 to 4 done on 2026-12-10 (middle lane, Opus 5.5). Step 5: the user's yes of 2026-12-10, with the
   tables whole ("evet, tablolar tam kalsın, devam et"), for the commit, the tag, the GitHub Release and the
   Nexus page:
   - Step 1: `plugin/release/NVCombat.ini` and `plugin/release/README.md` (the feature table with each record).
     Every switch on in the copy has a record, so nothing is turned off. `tools/release_ini_check.py`: 218 keys,
     no unknown key, only the 29 keys the copy leaves to the code's start value differ; passed.
   - Step 2, decision 4: articles 28 (updated 2026-11-22) and 180 (updated 2026-11-29) read again. The sentence
     that decides it, article 28: "User-submitted content that is predominantly intended to interact with
     existing user-submitted content is subject to the approval of all parties involved and may be removed at
     the request of the author of the original content." NVCombat is not predominantly meant to interact with
     other mods: of its 7135 F10 base rows 6454 are the game's and the story DLCs', the other 707 rows (682 F10,
     25 rivals) name records of 21 plugins by file name and form ID only, and none of them is needed. So the
     tables ship whole and the README lists the 21 plugins. If an author asks, the filtered tables (the ten
     ESMs only) are decision 4's fallback. Changes against the notes below: the approval rule says
     "predominantly"; "AI Assisted" now also asks for the tools used and evidence of expertise; article 180
     names the AI-training and fork permission fields at upload but no field called "AI disclosure"; basic AI
     disclosure is already required, the new rules from 2027-01-02.
   - Step 2, the zip: `python tools/make_release.py --copy-ini "<copy's NVCombat.ini>"` writes
     `plugin/dist/NVCombat-0.37.0.zip`, 284160 bytes, sha256
     `c723f0b1bae290741a73be6d01d057d3f17c64e1727af8b12ba95989382ec9de`, 8 files; DLL sha256 as in the plan.
     The tables read on the host with `plugin/test/release_tables.cpp` (the plugin's parsers): 0 lines not
     understood. `um publish check` on the unpacked zip with the stock game folder: 0 failures, 1 warning ("no
     README"): the README is `NVCombat_README.md`, named so that an install by hand into `Data` does not
     overwrite another mod's README.
   - Step 3: `plugin/release/NVCombat_README.md`, `docs/nexus-page.md`; the source of each claim is in
     `plugin/release/README.md`, "Sources of the texts". write-guard scan clean. Found while writing: the rivals
     send two JIP LN console commands (`SetRefName`, `TravelToRef`), so the plan's "looks up no command of
     another plugin" does not hold for them; the README names JIP LN as optional for the rivals' names and
     approach. To check on the form: the xNVSE requirement's Nexus ID (67883) and the category.
   - Step 6 done on 2026-12-10: commit 0a6d005 on `main`, tag `v0.37.0`, release
     https://github.com/HEX-1000/new-vegas-modernizer/releases/tag/v0.37.0 with `NVCombat-0.37.0.zip`, 284160
     bytes; the downloaded zip's sha256 is the tool's. The repository README links the release.
   - Step 7 done on 2026-12-10: published https://www.nexusmods.com/newvegas/mods/100983 under the user's
     account (author shown: blueschamploo). Filled as `docs/nexus-page.md`, with these choices on the form:
     main file "NVCombat 0.37.0" (the zip downloaded from the GitHub release, same sha), version 0.37.0;
     file-to-file requirement New Vegas Script Extender (xNVSE), minimum 6.3.10b (the form's search found it);
     tags AI-Generated Content, AI Media, Gameplay; third-party content "No" with a credits line (Modern
     Camera MIT notice, xNVSE and JIP LN read for facts, the Wild Card authors); permissions picked to match
     MIT: re-upload, conversion, modification, asset use, AI training and forks allowed with credit,
     monetisation allowed (MIT allows commercial use), donation points allowed. Media: Nexus takes only
     jpg/png/gif up to 8 MB and the clips' GIFs were 4.6 to 61 MB, so the gallery has one PNG still per clip
     (hero-gecko-fight first); no header image. Right after publishing the file showed "virus scan in
     progress", which Nexus clears by itself.
     Checked on the live page at 15:00 on 2026-12-10 (not logged-in view of the public page): virus scan "Safe
     to use"; category "Gameplay Effects and Changes"; version 0.37.0; tags AI-Generated Content, AI Media,
     Gameplay; the requirement card "NVCombat 0.37.0 requires (1)" opens
     https://www.nexusmods.com/newvegas/mods/67883 (xNVSE). The card prints "6.4.9", the current version of
     the xNVSE page's file, not a minimum; the description's requirement line still says "xNVSE 6.3.10 or
     later". Nothing on the page needs a change.
   - Step 4: the zip's DLL is byte-equal to the copy's; both tables are equal from line 3 on (line 2 holds the
     old folder path in the copy); the INI differs only as step 1's check allows.
3. Nexus page, the facts behind the plan: read the site's current AI-content rule first. The user allows uploading to their Nexus account,
   with approval of the page before it goes up. No YouTube: the user's YouTube (HEX) account stays out of this
   project (decided 2026-12-10); a long showcase video only if the project grows a lot, under other terms.
   Media for the page: `docs/media` (README clips, made by `tools/make_readme_media.sh` from `showcase`).
   Nexus rules read on 2026-12-10 (help.nexusmods.com articles 28 "File Submission Guidelines" and 180 "AI
   Policy Changes 2026"):
   - Tag: "AI-Generated Content" (AI wrote most of the code). "AI Assisted" does not fit. Add "AI Media" if
     Claude writes the page text. New uploads must fill the AI disclosure and the new AI-training and fork
     permission fields at upload; the rules are enforced for all mods from 2027-01-02.
   - No placeholder pages: a public page needs a working file with its requirements stated. So a Nexus page
     needs a packaged release first; today there is none (README: "not a packaged release yet").
   - Mods meant to work with other users' mods need those authors' approval and may be removed at their
     request; their AI permission defaults to "Ask Me", which forbids putting their files into AI editing
     workflows without written permission. This hits MU Flashlight, the glove meshes, the Pip-Boy clock fix and
     both fixes. NVCombat alone is the candidate, but its F10 and rivals tables come from the Wild Card copy's
     roster and load order, and it was never run outside that copy.
   - The Nexus tab in Chrome was not logged in; the user logs in themselves.
4. Closed on 2026-12-10 (heavy lane), both overtaken:
   - The Another Millenia balance function compiles and runs since 2026-12-09 (`MODLOG.md`, the entry "the
     in-game test list": the console line "MU AM balance: 40 guns cut, 6 shop entries removed"; the cause was
     short variable names).
   - Part F steps 3 and 4 of `docs/final-pass.md` were not run as written. The user plays the new character in
     the needs-on profile, not in the copy as decision 21 said: 11 saves there, the newest of 2026-12-10 12:48;
     the copy's and the original profile's `saves` folders are empty; `selected_profile` names the needs-on
     profile. Read on 2026-12-10: `nvse.log` has "NVCombat; version 37 ... loaded correctly"; `NVCombat.log` of
     the 12:48 session has both tables read with 0 lines not understood and 0 of plugins not loaded, the guard
     installed, and "exit message 1: 173285 camera frames, 0 faults" after 7093 s; no crash log of 2026-12-10.
     The four crash logs of 2026-12-08 and 2026-12-09 are read in `MODLOG.md`.
   - Read at 15:00 on 2026-12-10: the error lines of `nvse.log` against `RESULT.md`, rule 5. The log is the
     session started at 13:47. The user closed the game and MO2 at about 15:04; `NVCombat.log` then ends with
     "exit message 1: 183217 camera frames, 0 faults" after 4585 s, and `nvse.log` did not change after 14:54.
     `error|fail|cannot|unable` matches 13 lines, the same count as each start in rule 5, with 7 distinct texts:
     the MAPMO `MAPMOCallbackMenuModeSCRIPT` error ("Error in script", "Operator $ failed", "Script line
     approximation", three times each), one "Error on line 1" (a mismatched parenthesis before the UDF
     precompile lines), and the three `RegisterCommand` lines `FailQuest`, `GetQuestFailed`,
     `SetJohnnyOnFailQuestEventHandler`. S0's `nvse.log` itself is gone (deleted in the media cleanup), so the
     comparison is against rule 5's text, which names the same set. No new error text. `NVCombat.log` of this
     session: both tables read with 0 lines not understood and 0 of plugins not loaded, the guard installed.
     No crash log of 2026-12-10 in either crash log folder and no dump in `%LOCALAPPDATA%\CrashDumps`.

Support links, 2026-12-10, at the user's request: `.github/FUNDING.yml` (`buy_me_a_coffee: hex.1000`, the link
of the user's GitHub profile) and the repository's Sponsorships feature turned on in Settings; the repository
page shows "Sponsor" and "Sponsor this project". The Nexus description has a "Support" section before
"Credits" with https://buymeacoffee.com/hex.1000 (saved in the form's BBCode view; the live page shows the link).

Media, 2026-12-10 afternoon. A Nexus comment (PepperDelRoni, 15:06) called the gallery blurry: the four stills
were 720 to 960 px frames of the downscaled README clips. Replaced by full-resolution frames of the showcase
captures (1920x1080, 1920x1080, 1920x960, 1920x540; thumbnail the gecko aim), the old four deleted, and the
comment answered from the user's account at the user's request. The README clips were cut again at 1280 px
(power armor 1920). While the user played on a pad, `tools/capture_clip.py rec` recorded two 15-minute takes
into `../showcase/play-20261210/` (take1 15:42:41, take2 15:57:58; NVCombat.log time = PC time - 15:09:27.7).
From them: README clips `night-fight` (take2 336 s, the rival and flank notices on the HUD) and `cover-aim`
(take1 421 s), and three Nexus stills (take2 338.8 s and 351.0 s, take1 425.3 s); the gallery has 7 images.

Comments and names, 2026-12-10 evening. Answered from the user's account at the user's request:
mercenariomuerto (18:12, "crash on startup"; asked whether the game starts without NVCombat, for `NVCombat.log`,
game version and store, xNVSE version, a crash log, other camera mods), Zoluro (19:15, "video ?"; pointed to the
GitHub README clips) and markoridisanta123 (18:56, a camera for New Vegas Driveables when riding a horse or a car;
answered that riding and driving are on the list, that the driving camera will be measured against driving games
installed here (Assetto Corsa, Forza Horizon 6, GTA IV) as the aim camera was against Mafia: DE, no date). The
Nexus account was renamed from blueschamploo to `HEX1OOO` (letter O: Nexus refused a dot, `hex1000` was taken);
the page's Author ("Created by") reads `HEX 1000`. A HEX 1000 episode about NVCombat is planned in
`docs/video-plan.md`.

darlingg (20:28) asked whether the list is "Fallout Wild Card - A Wabbajack Modlist for FNV and TTW", whether it
is a requirement, and which of its mods NVCombat uses. Answered at 20:39 at the user's request: FNV Wild Card 5.8,
the New Vegas list, not a requirement; the optional JIP LN NVSE, Stewie's Tweaks and Enhanced Movement, and the 21
plugins of the F10 table by name. At the user's request the live description then got the same facts (saved
through the form; `docs/nexus-page.md` matches): the list's version and that it is not a requirement in "Where it
was played", Enhanced Movement in the optional requirements, the 21 plugin names in "Compatibility".

Comments of 2026-12-11, answered at 09:05 from the user's account at the user's request:
- Calixo69 (00:13): removed NVCombat mid-save; that save then had broken camera and movement (first person shows
  the own shoulder and hat, third person the character does not face the camera's way, WASD walks the wrong way,
  mouse look very fast and erratic); a save from before the install was fine. This contradicts the README's
  "Uninstall" ("the game is then as without it", only rivals stay in the co-save). Answered: not intended, a bug
  in the mod or in that claim; first guess (not confirmed) camera and movement values written while running that
  ended up in the save; asked for the view and aim state at the save, their other camera and movement mods, and
  the broken save (.fos and .nvse).
- miss99kiss88 (08:43): their own AI-made DLL triggers VirusTotal alerts. Answered with general false-positive
  advice (which engines, a plain unpacked Release build, vendor false-positive reports, published source); our
  DLL was not checked on VirusTotal.

Open:
- Calixo69's report: find what of NVCombat's state stays in a save after removal, then fix it or correct the
  README's "Uninstall" and `docs/nexus-page.md`. Middle lane, its own session.
- mercenariomuerto's crash: waiting for their answer (none by 2026-12-11 09:05). A log or crash report goes to the
  middle lane.
- Vehicles: decided on 2026-12-10 (heavy lane) in `SPEC.md`, "Vehicles". The mod's name is New Vegas Drivables
  (Nexus 100007). No vehicles and no second ride camera of our own; NVCombat stands down while the player rides,
  and measured values go into that mod's own camera settings. Next: step V1 there (middle lane, offline).
- Not done, suggested to the user: links to YouTube (@hex.1000) and GitHub (HEX-1000) in the Nexus profile, so the
  letter-O account name can be checked against them.

Publish nothing without the user's approval.
