# Modern Mode's repair: plan

Written 2026-12-13 (afternoon), heavy lane (Fable 5.2), for the middle lane (Opus 5.5). Replace this file when the
plan changes; do not append. Lines marked (Claude) are choices without a test. The method and the tools this plan
borrows are in `docs/final-pass-needs-on.md` (the needs-on pass, done 2026-12-13); this file names what differs.
Read for it, the game and MO2 closed, nothing under `C:\Modlists` changed: the handoff
`.claude/handoffs/20261213-heavy-to-heavy-modern-mode.md`, `MODLOG.md` 2026-12-13, the list files and INI files of
all 21 profiles, the mod folders named below, and five read-only scripts whose code and output are in
`reference/wildcard/modern-mode/read/`.

State (2026-12-13 evening, `MODLOG.md`): M-A, M-B and M-C item 1 (D4) done. Start 1 stopped at the game's launcher
(the shipped INI names another GPU); after D4, start 2 ran ten minutes with no crash. M-C items 2 to 4, M-D and M-E
were not run: the user judged the copy and decided to bring Modern's mods but the Pip-Boy group into needs-on.
That is a new piece for the heavy lane; this plan stops here unless the heavy lane revives it.

## The decision

The user's, 2026-12-13 (`MODLOG.md`, the two Modern Mode entries of that day):

- `Modern Mode - Hardcore - Performance Mode` is made to run and is tried as the list has it. What makes it crash is
  found, in the code of OX Toolkit and the M.U.X. series if needed, and repaired.
- No NVCombat, no MU mod and no extra goes on it. The user compares the two lists at the end.
- The work is done on a copy of the profile. The list's own profile and needs-on are never used for it.
- No waiting for the list's version 6.6.

## What was read on 2026-12-13

1. Version 6.6 is not out. `https://raw.githubusercontent.com/PsychoticNM/Wild-Card-FNV/main/modlists.json`:
   `"version": "5.8"`, `dateUpdated` 2025-05-30, the repository's last commit 2025-05-29. Nexus 85177: the version
   field reads 6.6, "Last updated" 29 May 2025, the activity log's last entry 2026-12-11 21:28. Discord was not
   read today.
2. The profile `$MM`: 13 files, all of 2026-11-26 11:14 (the install) but `modlist.txt` (MO2's rewrite of
   2026-11-27). No `saves` folder: it was never started here. 236 active plugins, 246 names in `loadorder.txt`.
   SHA-256 begins 22B28CD6 (`modlist.txt`), 9690B40E (`plugins.txt`), 87DC587E (`loadorder.txt`).
3. The 15 `[NM]` mods of `read/nm15.txt` are on in `$MM` and off in every other Performance profile of the list,
   with two exceptions (the Pip-Boy 3000 RTR patch in Vanilla Plus Casual Performance; NVR itself in Dust
   Performance). With the 15 off no plugin leaves the load order and no master is lost (`read/order_check.txt`).
   `[NM] Strip Lights Region Fix` is a 16th `[NM]` mod; it is on in both Modern Performance profiles and stays on.
4. What only the Modern profiles have on, of the list's 19 profiles (`read/across.txt`): OX Toolkit, M.U.X.
   Interface Overhaul, M.U.X. Weapon Icons, Vanilla UI Extension, Transparent Power Armor Interface, B42 Optics
   and its two patch mods, Iron Sights Aligned - Mod Support, B42 True Leaning (also on in the two MU profiles),
   and the Modern INI tweak mod. What they have off and nearly every other profile has on: the three PSRO mods,
   WAP Bozar scope, Christine's Sniper, Scope Aim Tweaks, Condition Meter Icons, The HUD Editor, Two-Way Compass
   Fade, Vanilla UI Plus - Max Carry Weight Patch.
5. No DLL is Modern's own. Against needs-on the copy lacks `NVCombat.dll`, `PipBoyTweaks.dll` and `Controller
   Support.dll` and adds `DynamicReflections.dll` (Real Time Reflections, on in 16 of the list's 19 profiles). The
   root files are the same seven from the same two mods (`read/roots.txt`). So what is Modern's own is data: menu
   XML, two plugins, script runner files, INI files, textures.
6. OX Toolkit (Nexus 83277, version 1.1, file of 2023-10-14): `OX Toolkit.esm` (210,622 bytes, SHA-256 begins
   CA9A6EDC, ESM flag, no master at all, 21 scripts, the quest `OX`), eight XML files under `menus\prefabs\OX\`,
   two UIO lists that put `OX\Editor.xml` and `OX\ItemExplorer.xml` into `HudMainMenu`. Line 82 of `plugins.txt`.
   Its page asks for VUI+ 9.48 or later (installed: 9.48), JIP LN, JohnnyGuitar, ShowOff, AnhNVSE, UIO and xNVSE
   (installed: 6.3.10b). Its start code (`OXMain`) runs in `GameMode` under `GetGameLoaded`: at the first game
   frame after a new game or a load, not at the main menu. It registers a key handler for each of 266 key codes.
   M.U.X. Interface Overhaul 8.2b (`M.U.X. Series - Interface Overhaul.esp`, SHA-256 begins 6C26114D, 43 scripts)
   starts the same way and reads `Config\OX Toolkit\Mod Configuration\MUX.ini`.
   By this reading a crash in these scripts comes at the first game frame, and a crash before the main menu comes
   from elsewhere: the XML that UIO puts into the HUD, a DLL, or a setting. Not tried.
7. Menu XML (`read/xml_check.txt`): 441 menu and UIO files win in the copy, 409 in the stock hardcore performance
   profile; 106 menu XML files have another winner (Vanilla UI Extension over VUI+'s files; M.U.X. holds
   `hud_main_menu.xml` and `vats_menu.xml`, which The HUD Editor holds in the stock profile). Every UIO entry's XML
   file is there. Every `<include>` resolves as in the stock profile except three inside M.U.X.'s own files
   (`HotKeys.xml`, `VUI+\Image_Outline.dds`, `MUXC\Box.xml`), which no mod folder of the list holds; the mod ships
   that way.
8. The INI files. Every profile as the list ships it has `fallout.ini` with `STestFile2=FalloutNV_lang.esp` and
   `falloutprefs.ini` with `sD3DDevice="NVIDIA GeForce RTX 4060 Ti"` (the author's PC). `FalloutNV_lang.esp` is in
   no folder of this install. Only four profiles have `STestFile2=` empty and the RTX 3050: Dev Mode and the stock
   hardcore performance profile, whose files were written on 2026-11-26 at 13:22 and 14:35 (the launcher of the
   list's step D4, "Configuring Game Settings", by the files' dates), and the two MU profiles copied from the
   second. `$MM` is as shipped. Whether the game crashes on the
   missing test file is not known. The list's FAQ (Q7, crash before the main menu) names "re-run Configuring Game
   Settings" first. `falloutcustom.ini` of `$MM` equals the stock hardcore performance profile's.
9. The two INI tweak mods differ in three files only one has, one key of `ccc_prefs.ini` and about 30 lines of
   `nvse_stewie_tweaks.ini` (keys the Modern file lacks, `bArmorConditionLabel`).
10. Shared between profiles: `overwrite` (748 files, 61 MiB) and every mod folder. Saves and INI files are the
    profile's own (`settings.ini`). Root Builder copies root files at each start and clears them after
    (`copyfiles=**`, `autobuild`, `backup`, `cache`). MO2 adds a disabled line to a profile's `modlist.txt` for
    every mod folder the file does not name, when it loads that profile.
11. The list's words about Modern Mode (`MODLOG.md`, 2026-11-26 and 2026-12-13): the page, "crashes at start
    because of oxtoolkit"; the helpers, switch off OX Toolkit and Improved Console on Modern profiles; some users
    still crash with OX Toolkit off; one user's cure, OX Toolkit switched off in the plugin list only; the FAQ,
    "ONLY HARDCORE VERSION IS PLAYABLE". No crash log of a Modern profile was read by us.
12. `$MM` holds the list's `mil-Shop.esp` with the short FaceGen fields (N12 of the needs-on plan): by reading it
    crashes in the Millenia shop as needs-on did.

## Decisions

M1. **The copy is `[NoDelete] Modern Hardcore Performance`** (Claude: the name). It is `$MM`'s 13 files with the 15
    lines of `read/nm15.txt` switched off. `[NoDelete]` keeps it through a Wabbajack update, as the MU profiles.
M2. **Start 1 runs the copy as it is**, with the author's INI files, for the crash log (the handoff's word).
M3. **Then the list's step D4 is run on the copy**, whatever start 1 gave: "Configuring Game Settings" with the
    options of `docs/wildcard-install.md`, D4. It is the list's own install step for the profile that is played,
    not a repair, and needs-on's files went through it. One change at a time: D4 comes after start 1, so that the
    log of start 1 shows what the shipped INI does.
M4. **A repair leaves everything on.** The helpers' cure (OX Toolkit and Improved Console off) is a diagnosis step
    here. Switching a mod of the profile off for good is the user's decision, through the heavy lane.
M5. **Repairs are files in one mod, `[NoDelete] Modern Repair`**, on only in the copy, at the top of its
    `modlist.txt`. Each file is built by a script under `fixes/modern-mode/` that reads the list's file, checks its
    SHA-256 and writes the changed copy, with a stub test and `--status`, in the manner of
    `fixes/millenia-shop-vendor/`. The repository holds the script and never the mod's file. No list mod folder is
    written. OX Toolkit's page forbids changing and re-uploading its XML files: a changed copy stays on this PC and
    is not shared.
M6. **Order of repair forms**: (1) a place in the load order, an INI value, an XML file or a record's field, none
    of which needs a compiler; (2) a script runner file (`nvse\plugins\scripts\`), compiled by the game at start;
    (3) a plugin script compiled again in the GECK: not without the heavy lane.
M7. **The shop's repair goes on in the copy**: one line `+[NoDelete] MU Millenia Shop Fix` (Claude). It is the
    repair of the list's own file that needs-on has, not an MU feature. It goes in with Part M-D, not before
    start 1. The user can strike this line; then the shop is left out of the pass rule.
M8. **needs-on stays byte for byte.** Before each Modern start a snapshot, after it a check: `overwrite` is put
    back as it was, every list file the game wrote is put back with its write time, and what the Modern session
    wrote goes into `[NoDelete] Modern Output` (on only in the copy) at the same relative path, so the copy keeps
    its own settings and reads them from there the next time. `final_freeze.py verify` must print "frozen set
    unchanged" after every session. MO2's profile box is back on needs-on when a session ends.
M9. **The heap stays the list's 400 MiB** and the INI values stay the list's (the user, 2026-12-13: the list's
    settings to the letter). A load that freezes is handed up, not cured with a larger heap here.
M10. **Each session begins with the 6.6 check** (item 1's URL). Another version than 5.8: stop and tell the user.
    A Wabbajack update is never run without the user's decision.

## Part M-A. The tools and the copy (middle lane; the game and MO2 closed)

Every command runs in PowerShell from `D:\Projects\New Vegas Mods\mash-ups`, after:

```
$M = "C:\Modlists\FNV Wild Card"; $R = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\modern-mode"
$MM = "Modern Mode - Hardcore - Performance Mode"; $X = "[NoDelete] Modern Hardcore Performance"
$N = "[NoDelete] MU Hardcore Performance Needs On"; $D = (Get-Date -Format yyyyMMdd)
$F = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\final-needs-on\freeze"
$G = "$M\[NoDelete] Stock New Vegas"; $K = "$env:LOCALAPPDATA\CrashDumps"
$env:PYTHONPATH = "D:\Projects\universal-modder;D:\Projects\New Vegas Mods\mash-ups\tools"
```

0. M10's check. `Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` prints nothing.
   `python tools/final_freeze.py verify --mo2 $M --against $F`: "frozen set unchanged", or the lines the user's
   own play since 2026-12-13 explains (`falloutprefs.ini`, `Death Counter.ini`, the autosave index); any other
   line: "Hand up". The needs-on `saves` folder is listed and not touched.
1. `tools/mm_copy.py`, new, with a stub test.
   `make --mo2 $M`: stops if `$M\profiles\$X` exists or if one of `$MM`'s three list files has another hash than
   item 2 of "What was read". Copies `$MM`'s 13 files. In the copy's `modlist.txt` each line of `read/nm15.txt`
   must stand once with `+` and becomes `-` in place; then `+[NoDelete] Modern Repair` and
   `+[NoDelete] Modern Output` become lines 2 and 3. CRLF line ends are kept. Creates the two mod folders, empty.
   `check --mo2 $M [--also <line> ...]`: the copy against `$MM`. Passes when `modlist.txt` differs in the 15
   lines, the two new lines, the `--also` lines and disabled lines MO2 added for mods `$MM`'s file does not name,
   with the enabled mods in `$MM`'s order; `plugins.txt` and `loadorder.txt` are `$MM`'s (or differ as `--also`
   says); the other files are equal, `archives.txt`, `lockedorder.txt` and `initweaks.ini` hashed and not
   compared, `fallout.ini` and `falloutprefs.ini` compared from D4 on against the files D4 left.
2. `tools/mm_guard.py`, new, with a stub test.
   `snap --mo2 $M --profile $X --out <folder>`: `overwrite` whole (bytes, SHA-256, write time); for every mod on
   in the copy but the two Modern mods, each file's size and write time; SHA-256 too for every plugin file (esp,
   esm) and for every file under 2 MiB that is not an asset (not nif, dds, kf, wav, ogg, mp3, bsa, bik, egm, egt,
   tri, lip, dll, exe), and the bytes of the files under 2 MiB among them.
   `check`: every file of those folders whose bytes changed, that is new or that is gone. Equal bytes with another
   write time is a note and is left as it is (MO2 may set the plugin files' times for the copy's load order, and
   sets them again for needs-on's). `meta.ini` at a mod's top is left out.
   `restore`: the session's bytes of each changed or new file go to `$M\mods\[NoDelete] Modern Output\<relative
   path>` (a file under `overwrite\Root\` goes to `<folder>\root\` instead: logs); then the old bytes and write
   time are put back and new files are deleted. A file with another size or time and no hash, a changed file with
   no kept bytes, a changed file in a `[NoDelete] MU` folder, or a file that is gone: nothing is written, exit 1,
   "Hand up". After it `check` prints "as before".
3. `tools/final_freeze.py` and its stub test: the folders `[NoDelete] Modern Repair` and `[NoDelete] Modern
   Output` are left out of `list_touched.txt`, and their disabled lines in a compared `modlist.txt` are named and
   not counted, as the `-[NoDelete] MU` lines are.
4. `python tools/mm_copy.py make --mo2 $M`, then `check`: passes. `robocopy "$M\profiles\$X"
   "C:\Modlists\_backup\$D-modern-copy\profile" /E /NFL /NDL` (exit code under 8).
   `python tools/esp_overlap.py --mo2 $M --profile $X --check-masters`: "236 active plugins", "files not found:
   none", `no master fault`.
5. `verify --against $F`: "frozen set unchanged" (the two new folders are empty and left out by item 3).

Not to be touched in M-A: anything under `C:\Modlists` but the new profile folder, the two new mod folders and the
backup folder.

## Around every start of the copy

Before, with the game and MO2 closed: M10's check; `verify`: "frozen set unchanged";
`python tools/mm_guard.py snap --mo2 $M --profile $X --out $R\<start>\snap`; the newest three files of
`$M\overwrite\Root\Crash Logs`, `$G\Crash Logs` and `$K` written down. Said to the user in Turkish: MO2's profile
box is set to `[NoDelete] Modern Hardcore Performance`; the program box reads "FNV Wild Card" as always;
"Configuring Game Settings" and "Fallout Launcher" are not opened (but in D4); what to do in the game and where to
stop; at a crash, what was on the screen; after the game: the profile box back to `[NoDelete] MU Hardcore
Performance Needs On`, MO2 closed, "kapattım".

After "kapattım", with both closed:

1. Line 2 of `$M\ModOrganizer.ini` reads `selected_profile=@ByteArray([NoDelete] MU Hardcore Performance Needs
   On)`. If not, the user is asked to switch the box and close MO2 again.
2. The session was the copy's: `$G\nvse.log` names `DynamicReflections.dll` and not `NVCombat.dll`, and
   `$G\NVCombat.log` has the write time of before.
3. Copied to `$R\<start>\`: `$G\nvse.log`, `falloutnv_error.log`, `CrashLogger.log`, `ImprovedConsole.log`,
   `JohnnyGuitarNVSE.log`, `jip_ln_nvse.log`, `ShowOffNVSE.log`, `FalloutNV_d3d9.log`, every new file of the three
   crash folders, and the copy's four list files.
4. `python tools/mm_guard.py check`, then `restore`, then `check`: "as before".
5. `python tools/mm_copy.py check` with the `--also` lines in force: passes. Another order of mods or plugins after
   MO2's start: "Hand up".
6. `verify`. In the first session MO2 may write the two disabled Modern lines into the needs-on `modlist.txt`
   when the box goes back to needs-on: then expected `DIFFERENCE` lines for that file only, and a diff against
   `C:\Modlists\_backup\20261213-needs-on-frozen\profile\modlist.txt` shows those two lines and nothing else. Then
   the old freeze folder is kept under a dated name, `make` writes `$F` again (no line `needs-on differs:`), and
   `verify` prints "frozen set unchanged". From the second session on: "frozen set unchanged" at once. Plugin
   files that MO2 gave another write time, with equal bytes by the guard's hashes, are notes; if `verify` prints
   them as `DIFFERENCE`, they are listed in the result and `make` is run again. That alone is no hand-up.

## Part M-B. Start 1, as it is (middle lane; the user starts the game; 5 to 15 minutes)

The user: New Game from the main menu, through Doc Mitchell's house as fast as the game allows, out of the door,
to the saloon, in and out, a save by hand, quit from the pause menu. A crash anywhere ends the start; the user says
where (before the main menu, at New Game, in the house, at a door, outside) and what the screen showed. A load
that does not end: Task Manager, Details, `FalloutNV.exe`, "Create memory dump file", then "End task".

Then "Around every start", and the result is one of:

- No crash to the end: Part M-C item 1 (D4), Part M-D item 2 (the shop), then Part M-E. Nothing else is
  repaired; that is written down.
- A crash before the main menu, a crash at the first game frame or later, or a freeze: Part M-C.

## Part M-C. D4 and the cause (middle lane; the user starts the game for each step)

1. **D4.** The user: MO2, the copy in the profile box, "Configuring Game Settings", Run, Options as
   `docs/wildcard-install.md` D4 says (Ultra preset, Windowed off, 1920 x 1080), OK, the launcher closed, the box
   back to needs-on, MO2 closed. The lane: the copy's `fallout.ini` now has `STestFile2=` empty and its
   `falloutprefs.ini` names the RTX 3050; both diffs against `$MM`'s files go to `$R\d4\`. `falloutcustom.ini` is
   unchanged. D4 is wrapped as a start is: the snapshot before it, steps 1 and 4 to 6 after it. Then start 2, as
   M-B's start. If start 1 crashed before the main menu and start 2 reaches it, the shipped INI was that crash's
   cause; it is written into the result with both logs.
2. **The log.** The Crash Logger file of the crash is read first: the exception, the module of each stack line,
   and the lines that name a script, a form, a menu or a tile. A dump in `$K` is read with `tools/mdmp_read.py`.
   The cause is named when the log shows it: a script of `OX Toolkit.esm` or of M.U.X.'s plugin with the command
   that ran; a tile or an XML file of `OX\` or `MUX\`; a DLL as the faulting module. The post that the list's
   helpers answered on 2026-05-25 ("Improved console causes crash on modern mode") holds a crash log of another
   user; it is read in the user's browser only at the user's word.
3. **Isolation starts**, only when the log does not name the cause, one change each, in the copy's three list
   files only, each undone before the next by putting those three files back from the backup of M-A item 4:
   - I1: `OX Toolkit.esm` taken out of the copy's `plugins.txt` (the scripts off, the XML on).
   - I2: the OX Toolkit mod's line switched off (the XML off as well).
   - I3: `Improved Console (NVSE)` switched off, OX Toolkit on.
   - I4: both off, as the helpers say. If it still crashes: the M.U.X. group off (Interface Overhaul, Weapon
     Icons, Vanilla UI Extension, Transparent Power Armor Interface, OX Toolkit), then the sights group (B42
     Optics and its two patches, Iron Sights Aligned - Mod Support).
   Each start goes as far as the crash point of the start before it and one minute beyond. The results go into
   one table, `$R\cause.md`: the change, where the start ended, the log's first lines.
4. With OX Toolkit named: its Nexus page's bug reports and posts are read in the user's browser for the same
   fault, at the user's word, before a repair is built.

## Part M-D. The repair (middle lane; the game and MO2 closed)

1. The repair is built by M5 and M6 for the cause Part M-C named, and installed into `[NoDelete] Modern Repair`.
   `--status` prints that the installed file is the build. The copy's three list files are as M-A item 1 left them.
2. The shop (M7): `python fixes/millenia-shop-vendor/build.py --status`: the installed file is the build. The
   copy's `modlist.txt` gets `+[NoDelete] MU Millenia Shop Fix` as line 4. `python tools/mm_copy.py check --also
   "+[NoDelete] MU Millenia Shop Fix"`: passes.
3. `python tools/esp_overlap.py --mo2 $M --profile $X --check-masters`: `no master fault`. If the repair is a
   plugin: `python tools/esp_overlap.py --mo2 $M --profile $X --in-place <the plugin>` shows no record lost that
   the list's file wins.
4. `verify`: "frozen set unchanged".

A second cause that shows in Part M-E goes through M-C and M-D once more. A third: "Hand up".

## Part M-E. The check starts and the pass rule (middle lane; the user starts the game twice)

Start A: as M-B's start, then ten minutes outside after the saloon. Start B: CONTINUE on start A's save; five
minutes; F11 opens OX Toolkit's menu and Esc closes it; the console opens (Right Ctrl in needs-on; the same key
is expected here) and `player.getav health` answers; with `python tools/fnv_heap.py watch $R\startB\heap.csv
--ms 100` running from the start, `coc aaaMilleniaShopNV`, `coc Goodsprings`, `coc aaaMilleniaShopNV` by
`tools/wc_f3.py console`, a picture of the vendor each time; quit from the pause menu. If `wc_f3.py console` reads
no answer in this profile (it reads `ConsoleOut.txt`), the user types the three lines.

The pass rule:

1. Starts A and B end with the user's quit: no crash, no freeze.
2. OX Toolkit's menu opened and closed; the HUD is M.U.X.'s (a picture); the console answered with Improved
   Console on; the vendor "Century" stood with a head and a body, twice (left out if M7 is struck).
3. No new file in the three crash folders. The error lines of `nvse.log` are listed by text, each traced to its
   mod; a line that names a repaired file is a fault.
4. Every mod and plugin of `$MM` is on in the copy but the 15, or the user decided otherwise and it is written
   here. `mm_copy.py check` passes.
5. needs-on: the last `verify` prints "frozen set unchanged", `mm_guard.py check` prints "as before", the profile
   box reads needs-on.

All met: the middle lane writes `$R\RESULT.md` (the cause with its log lines, the repair and its build, each rule
with what was seen, the heap's peak beside needs-on's) and one `MODLOG.md` entry. Not all met: "Hand up".

## Part M-F. The user's trial (the user; then one light session per sitting)

Two command files, `tools\modern_before.cmd` and `tools\modern_after.cmd`, written in Part M-E's session
(Claude): the first runs M10's check, `verify` and `mm_guard.py snap` and prints "start" or "stop"; the second
runs "Around every start", steps 1, 2 and 4 to 6, and prints "clean" or "stop: tell Claude". The user runs the
first before a sitting in the copy and the second after MO2 is closed. A light session reads a "stop" and the
sitting's logs and stops where the output differs from Part M-E's. What the user thinks of Modern Mode beside
needs-on is the user's to say; no change follows from it without the heavy lane.

## Not to be touched

- The list's 19 profiles, `$MM` among them; the two MU profiles and their `saves`.
- Every list mod folder and every `[NoDelete] MU` folder: read, never written by us. What the game writes there
  in a Modern session is put back (M8).
- `overwrite` after a session's restore; `NVCombat.dll`, `NVCombat.ini`; the heap's size; the copy's
  `falloutcustom.ini`; any INI value of the list but through D4 or a repair that this plan's Part M-D names.
- No mod is installed, updated, downloaded or cleaned. Wabbajack is not run. xEdit and the GECK save nothing.
- Nothing is posted or sent: no Nexus comment, no Discord message, no upload of a repaired file.

## Hand up to the heavy lane

- M10: another version than 5.8.
- `$MM`'s list files have other hashes than item 2; MO2 gave the copy another order of mods or plugins.
- A `DIFFERENCE` line of `verify` that this plan does not name; `mm_guard.py restore` exits 1.
- Start 1 and start 2 both crash and the isolation starts name no cause; or the copy starts only with one of the
  15 `[NM]` mods on.
- The cause is a DLL. The repair would need a script compiled in the GECK, a mod of the profile switched off, a
  mod installed or updated, a list INI value changed, or a file outside the copy and `[NoDelete] Modern Repair`.
- Two repairs for the same cause did not pass; a third cause.
- A crash that leaves neither a log nor a dump, twice. A freeze in a load (with the heap watch's last ten rows).
- The vendor crashes the shop with M7's line on.

## Not known when this was written

- What crashes Modern Mode. No log of ours exists. Items 6 to 8 are readings.
- Whether the missing `FalloutNV_lang.esp` of the shipped `fallout.ini` crashes the game, and whether that is the
  crash many of the list's users report on profiles they did not run D4 in.
- Whether the Modern profiles run without NVR. The list keeps NVR on in Dust Performance ("DOESN'T SEEM TO WORK
  WITHOUT NVR"); for Modern the casual Performance profile has it off, and a helper said "Disable it then".
- Why the FAQ calls only the hardcore Modern profiles playable. The casual ones differ in the `[C]` mods (Item
  Assistant among them, a menu mod) and the `[H]` mods.
- Whether the three missing includes in M.U.X.'s files (item 7) matter. The mod ships them.
- What the list's test build changed for OX Toolkit and Improved Console. Nobody outside has it.
- How the copy performs on the RTX 3050 with Real Time Reflections on and NVR off. Not measured; the user's play.
