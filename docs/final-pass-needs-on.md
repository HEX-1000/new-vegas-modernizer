# The needs-on profile's pass: plan

Written 2026-12-12 (night), heavy lane (Fable 5.2), for the middle lane (Opus 5.5). Replace this file when the plan
changes; do not append. Lines marked (Claude) are choices without a test. The method, the tools and the rules this
plan borrows are in `docs/final-pass.md` (the pass of 2026-12-07) and `reference/wildcard/final/RESULT.md`; this file
names what differs. Read for it, the game and MO2 closed, nothing in the instance changed: the handoff
`.claude/handoffs/20261212-medium-to-heavy-needs-on-final-pass.md`, those two files, `MODLOG.md` 2026-12-07 to
2026-12-12, the list files of both MU profiles, of the stock profile and of `Modern Mode - Hardcore - Performance
Mode`, and three read-only runs of 2026-12-12 (under "What was read"). Changed 2026-12-13 midday (heavy lane)
after N-C's hand-up: this State line, decisions N11 to N15, Part N-C2, the pass rule, "Not to be touched", "Hand
up", "Not known".

State: N-A and N-B done 2026-12-13 morning, no hand-up (`MODLOG.md`, that day). N-C driven 09:19 to 10:39 the
same day and handed up (`reference/wildcard/final-needs-on/N-C-handup.md`). The heavy lane decided the same day
(N11 to N15; the evidence is in `MODLOG.md`, 2026-12-13 midday). N-C2 done 2026-12-13 afternoon, the profile
passes (`reference/wildcard/final-needs-on/RESULT.md`). N-D's sitting and read done the same afternoon,
clean (no heap watch in it; `MODLOG.md`). The pass is done. Nothing else is added to the profile before the pass is done
(the user, 2026-12-13); the Modern Mode work comes after it and is not part of this plan
(`.claude/handoffs/20261213-heavy-to-heavy-modern-mode.md`). The needs-on `saves` folder holds the user's test character
"Pete" (2026-12-12 22:44 to 22:51) and the pass's saves; the user's decision: kept until the pass is done, and
the character is started from zero (N-D). N-C2 moves all of it to a backup folder instead of deleting it
(Claude). The MU profiles' `saves` are outside the freeze.

## The decision

`[NoDelete] MU Hardcore Performance Needs On` gets a reduced pass, not the full one of 2026-12-07.

Not needed again:

- The common path's legs 3 to 7 and the lab tries of start 2. They try the crash register's lines, and the code
  behind those lines is shared by both MU profiles and has not changed: `NVCombat.dll` is the frozen file (version
  37, SHA-256 begins 6A05D622, written 2026-12-07 12:59:39), and the five plugins that only the MU profiles load
  are the frozen bytes. The verdict of 2026-12-07 on them holds here.
- Part D, the original profile. It was not run then (decision 19) and nothing since asks for it.
- A second xEdit check of our own plugin (decision N5).

Needed, because no test and no reading covers it:

- The freeze is stale. `final_freeze.py verify` against the freeze of 2026-12-07 prints 124 `DIFFERENCE` lines
  (the list is under "What was read"). The profile that is played is not the set that was judged.
- Another Millenia: 11 mods and 4 plugins that the copy never held. Their masters and record overlaps were read on
  2026-12-12 and are clean (below). Not read yet: which mod wins each of their files, and the references inside
  the four plugins.
- The heap with Another Millenia was never measured, and a load froze on 2026-12-12 00:28 after 1 h 41 min of play
  without a dump. Decision 20 of `docs/final-pass.md` names such a freeze as what reopens the heap.
- Frame time. Since the pass two scripts run every frame (the glove swap, the Quick Select guard), and the third
  person view changed. No recording was taken since.
- The wrong models of 2026-12-12 (an NPC drawn in changing outfits). Cause not known; never looked for without
  Dustin's save.
- The game's opening with Another Millenia and the needs on. The one new game since the pass was started before
  Another Millenia went on.

What the profile has that the copy never had is play: the user's sessions of 2026-12-08 to 2026-12-12 with Dustin
(1:15, 1:17, 1:52, 0:18, 1:08 and about 1:41 are the six that ended in a fault; the takes of 2026-12-10 and the
test sessions have no length on record). Each fault was read on its day: two crashes in Fast Travel Expenses' map
handler (repaired 2026-12-08), one in kNVSE on a worker thread, one in the engine with a merchant and a cazador on
the stack, one without a log, one freeze in a load. No log names NVCombat or an MU file; the crash without a log
and the freeze name nothing. That play stands in for the dropped legs: fights, saves, loads and the Pip-Boy ran in
it for hours with the set as it is. It also means four faults without a known cause in five days. This pass does
not find their causes; it measures the heap, and the register's rule for them stays (compare a second log with
the first, then decide).

## What was read on 2026-12-12

- `modlist.txt`, needs-on against the copy: 14 lines differ. Decision 16's two; the 11 Another Millenia mods
  (lines 246, 433, 434, 936 to 943); line 52, `[PH] Ranger Helmet Lumen Lights`, on in needs-on and off in the
  copy, the stock profile and Modern Mode. No `MODLOG.md` entry says who switched it on between 2026-12-07 evening
  and 2026-12-08 15:12; the user asked for it to stay on (2026-12-12).
- `plugins.txt` and `loadorder.txt`: the copy's lines in the copy's order plus `mil.esp`, `mil_Add-On.esp`,
  `mil-Shop.esp` after `Freeside and Strip Wall Replacers.esp` and `Another Millenia+Addon Compat.esp` after
  `10mmpistolRedux.esp`. Modern Mode has the four at the same neighbours (`OX Toolkit.esm` stands before `mil.esp`
  there). The copy's own lists are the frozen bytes.
- Modern Mode differs from the stock profile in far more than this set (its UI, its scopes, 14 plugin lines). So
  the set was taken out of it; the profile is not "the copy plus Modern Mode".
- The winning plugin files: `mil.esp` from `[Classic] Update 2.6d` (624,895 bytes), `mil_Add-On.esp` from
  `[Classic] Update 2.1e` (324,172), `mil-Shop.esp` from the Shop Add-on mod, the compat plugin from `Another
  Millenia Addon Renamed`. Modern Mode lists `Addon Renamed` above the two updates and needs-on below them; the
  three share no file, so that order changes nothing.
- `python tools/esp_overlap.py --mo2 $M --profile $N --check-masters`: `239 active plugins ...; files not found:
  none`, `no master fault`.
- `esp_overlap.py --in-place` for the four plugins: `mil.esp` 44 lines, `mil_Add-On.esp` 12, `mil-Shop.esp` 7, the
  compat plugin 339. No line names `DragbodyMerge.esp`, `MU Dragbody Patch.esp`, `pipboy2500_newfeat.esp`,
  `Dynamic Controller.esp` or `RoniPiplight.esp`, as a holder before or a winner after. What the lines show is the
  authors': `mil.esp` carries cell headers older than YUP's for about 25 cells and the two Lonesome Road
  worldspaces; `mil_Add-On.esp` one cell (`2ETopsBennysFloor`); `mil-Shop.esp` the `GREETING` topic's quest list
  (both with `Better Brotherhood.esm`; `Better Brotherhood - VNV Patch.esp` wins after) and the `NAVI` record
  (both with `Freeside and Strip Wall Replacers.esp`; `VanGraffOverhaul.esp` wins after). The compat plugin wins
  all of its 46 weapons and loses no value.
- `python tools/final_freeze.py verify --mo2 $M --against reference/wildcard/final/freeze`: exit 1, 124
  `DIFFERENCE` lines, 49 notes. By class, with the entry that explains each:
  - 14 of the original profile's saves (Part F, 2026-12-07).
  - 83 files of `[NoDelete] MU First Person Left Glove` (the swap, 2026-12-11).
  - `[NoDelete] MU NVCombat\NVSE\Plugins\NVCombat.ini` (camera values, 2026-12-08 and 2026-12-09).
  - `[NoDelete] MU Pad Tap`: `MUPadTap.ini`, `Controller Support.ini`, new `gr_MUPadTapQS.txt` and
    `MUPadTap\qs_frame.txt` (2026-12-08).
  - `[NoDelete] MU Settings`: new `Config\Another Millenia Config.ini`, `Config\Add-on Config.ini`,
    `scripts\ln_MU_AMBalance.txt`, `MU\AMBalance.txt` (2026-12-09); new `scripts\gr_Fast Travel Expenses.txt`,
    `MU_Ammo.ini`, `MU_Compass.ini`, and `SweetStewie.ini` with one key and one comment line changed
    (2026-12-08; its write time is 2026-12-12 21:33:06, the content is that day's); `Death Counter.ini` (MAPMO's
    own write).
  - The needs-on profile: `modlist.txt`, `plugins.txt`, `loadorder.txt`, `lockedorder.txt` (2026-12-09), three
    `modlist.txt.bak-20261212-*` files, `falloutprefs.ini` (the reset). The copy: `falloutprefs.ini`, `archives.txt`.
  - Two list files written since the freeze: `[O] [INI] Fallout 4 Controller Scheme\NVSE\Plugins\Controller
    Support.ini` (2026-12-08 03:42:31; put back that day, SHA-256 begins add22259) and `Wild Card Base INI
    Tweaks\Config\Main And Pause Menus Overhaul.ini` (2026-12-12 17:55:31; no entry, see "Not known").
  - Not in the list, so the frozen bytes: `NVCombat.dll`, the five plugins, `falloutcustom.ini` and `fallout.ini`
    of both MU profiles, the copy's four list files.
- The INI reset of 2026-12-12 night changed `falloutprefs.ini` only. Against the frozen file it now reads
  `bFull Screen=1`, `bDrawShadows=1`, `iActorShadowCountInt=6`, `iActorShadowCountExt=6`,
  `fSpecularLODStartFade=2000`, `fLightLODStartFade=3500`, `iMaxDecalsPerFrame=10`,
  `bForceHighDetailReflections=1`, `fBlockLoadDistanceLow=50000` and the list's HUD and Pip-Boy colour.
  `falloutcustom.ini`, the list's own file and unchanged, holds the first nine keys with the frozen values
  (`bFull Screen=0`, shadows off, 8000, 16000, 24, 0, 30000). The frozen `falloutprefs.ini` held exactly those
  values, the list's install-day file does not; so the game reads `falloutcustom.ini` over `falloutprefs.ini` and
  writes the result back at its exit. By that reading the reset changes the HUD and Pip-Boy colour and nothing
  else: the window stays the list's borderless one and the shadows stay off. Not tried in the game.
- The start save's bytes are on disk: `C:\Modlists\_backup\20261126-original\profiles\FNV Wild Card - Hardcore -
  Performance Mode\saves\Save 2   Spike  Goodsprings  00 17 07.fos` and `.nvse`. Both MU profiles' `saves` folders
  are empty; `selected_profile` names needs-on; the newest crash log is `CrashLogger.2026-12-11-18-51-55.log`.
- `heap.csv` and `legs.csv` of the copy's start 1 are gone (`*.csv` is not tracked). The copy's numbers below are
  from `RESULT.md` and `reference/wildcard/final/compare.md`.

## Decisions

N1. **A reduced pass**, as "The decision" says: tools (N-A), checks on disk (N-B), one driven start of about 40
    minutes (N-C), the freeze kept through the new character's first sitting (N-D).
N2. **The new character lives in needs-on** (the user: the play since 2026-12-08, `docs/video-plan.md`, the
    handoff). This replaces decision 21 of `docs/final-pass.md`. The copy is not part of this pass: nothing in it
    is checked or changed. Its verdict of 2026-12-07 does not cover what the shared MU mods got since. With
    `[PH] Ranger Helmet Lumen Lights` off there, the Ranger helmet is expected to show the missing-model mark it
    showed in needs-on on 2026-12-12 with the mod off. If the user plays the copy again, that is a step of its own.
N3. **The driven start is legs 0, 1 and 2 of `tools/wc_final.py`, two places more, and leg 7.** From the Spike
    save's bytes, as on 2026-12-07, so that the numbers stand beside S0's and the copy's. Leg 1 gives pass 2
    against S0. Leg 2 unchanged, all 14 places: the heap's level after the same 14 loads is the one number that
    compares with the copy's 638.2 MiB, and Freeside, McCarran and the Strip are the crowded places. Not chosen:
    a shorter list of places (a tool change, and the level after it compares with nothing); the path from the new
    character's save (a tour by console into Nipton and the Fort would touch its quests).
N4. **No start of the stock profile or of Modern Mode.** Frame time is judged against S0, the heap against the
    copy's start 1. A stock start is asked for only by the heavy lane, and only if the wrong models show (N8).
N5. **xEdit: "Check for Errors" on the four Another Millenia plugins, once, by the user's hand; nothing else.**
    The pass of 2026-12-07 checked the plugins the profile adds to the stock set, and these four are new by that
    rule; it is the only check of the references inside them. Not again for our five: the check reads a plugin and
    its masters, both are the frozen bytes, and it ran in the copy on 2026-12-07 (`RESULT.md`, rule 7). xEdit's
    conflict view is not used: `esp_overlap.py` read the same records on 2026-12-12.
N6. **The authors' record conflicts of the four plugins stay as they are; no patch plugin.** They stand in the
    same relative order in the list's own Modern Mode profile, none touches a record of ours, and a 240th plugin
    moves every index after it.
N7. **The heap stays at 800 MiB through the pass.** Lines for a hand-up (Claude; from `RESULT.md`, rule 4: a load
    adds 73 to 90 MiB to the standing committed level for 0.1 to 0.3 s): after leg 2 the committed level at 680
    MiB or more (the copy: 638.2), or any committed reading of 780 MiB or more. In the first sitting: a reading of
    780 or more, or a level of 710 or more at its end. The process's free address space is read once (N-A item 4):
    decision 20 names it as the first measurement before a larger heap is decided.
N8. **The wrong models are looked for once, at the New Vegas Medical Clinic, in the driven start.** The same
    outfit in every picture: not met without Dustin's save, one line in the result, and the user watches for it
    in play. A change of outfit: the set does it; the pass stops there and goes to the heavy lane.
N9. **The reset INIs stay as they are; no hand edit of `falloutprefs.ini` or `falloutcustom.ini`.** The game is
    expected to write the nine keys back into `falloutprefs.ini` at the first exit. That write is taken into the
    freeze once, with its keys listed. If the user wants exclusive full screen or shadows, that is a change to
    `falloutcustom.ini`, a decision of its own before the freeze.
N10. **The verdict is the middle lane's when no line of "Hand up" is met.** Otherwise the heavy lane's, with the
    numbers.
N11. **The 36.8 ms frame at 27.0 s of N-C's pass 2 is not a stop event** (2026-12-13, heavy lane). It is the
    Shift+W frame of `docs/wildcard-port.md`, "Stop rule": one frame at one place of view 1's run, the list's own
    (149 ms in S0's first pass, before NVCombat was in the copy). It came in counted passes before, with our layer
    on and off: 33.8 and 35.1 ms on 2026-12-02, 36.0 to 37.7 ms in F3 step 3. N-C's recordings have 35.6, 36.6 and
    36.8 ms, and 50.9 in the process's first pass. The copy's pass 2 had a largest frame of 31.79 ms; its place
    was not written down and the csv is gone. So the 33.4 ms line runs through this frame's usual size and
    needs-on's size is inside the copy's range. The pass's reload took 20.5 s (25.6 in the copy), so pass 2 read
    the place from disk again. Pass 2's other tests are met: median 16.68, p99 16.91, no frame of 50 ms or more,
    and with this frame left out two frames over 33.4 ms, both console steps. The stop rule names the frame from
    now on ("Added 2026-12-13" there). Not read: what loads at that place.
N12. **The shop's crash is a malformed record in the list's `mil-Shop.esp`. A copy of the plugin with that
    record repaired wins over the list's file** (2026-12-13, heavy lane). The vendor's NPC record
    `aaaMilleniaShopNVVendor` (0700BFE2 in the file, 5300BFE2 in the game) has `FGGS` and `FGTS` fields of 84
    bytes, 21 values; the game's format is 200 bytes, 50 values (`FGGA` is 120, as it should be). When the game
    builds the NPC it adds the race's FaceGen values to the NPC's in a loop over the race's count (the function
    at 0x00652AF0), and its array's range check (0x006578B0) calls the CRT's invalid-parameter handler at value
    22: C0000417. Both crash logs have this call trace; the stack holds the race's data and the NPC's data at
    +0x134 as the two arguments. Of 11,219 NPC records with these fields in the instance's 473 plugin files this
    is the only one with a short field. The body texture on the stack is the same load task's file and is not the
    fault. The repair fills both fields to 200 bytes with zeros after the 84 present (Claude: the 21 values stay
    and values 22 to 50 add nothing to the race's; how the face then looks was not seen). It is a file of a new
    MU mod, on in needs-on only, so no plugin is added, moved or switched and decision 13 is not touched. Not
    chosen: `mil-Shop.esp` off (MO2 sorts the unlocked plugins again as in decision 13, every index after 0x53
    moves, the shop is gone); a start of Modern Mode in that cell first (Modern Mode has the same file and the
    same `bLoadFaceGenHeadEGTFiles=1`, so by this reading it crashes there too; not tried, and neither result
    changes the repair); the user staying out of the shop for good.
N13. **Nothing is changed for Crash Logger** (2026-12-13, heavy lane). Its handler ended in its own `vsprintf_s`
    at the Freeside crash, so no log was written; the empty log of 2026-12-11 11:21 fits. It is the list's
    version 5.14, and a newer one is a mod update, which this pass does not make. Windows wrote a dump for the
    Freeside crash: the `LocalDumps` key has no `FalloutNV.exe` entry, so its defaults hold
    (`%LOCALAPPDATA%\CrashDumps`, the newest 10 dumps of all programs). A crash without a log is read from that
    dump with `tools/mdmp_read.py`, and the dump is copied the same day. The crash of 2026-12-11 11:21 left
    neither. Reopened when a crash in N-D or later leaves neither a log nor a dump. The register gets two lines
    in `RESULT.md`: 2026-12-13 09:58:29, `coc FreesideCentral`, an access violation reading 0x60 at 0x00CC0E29 in
    the engine's cell load, not ours, not again on the leg's second run; and 10:35:14 and 10:39:22, the shop,
    the list's record, repaired by N12.
N14. **No new N-C. A short start, N-C2, takes what is left** (2026-12-13, heavy lane). Legs 0, 1 and 2 stand as
    driven: the repair changes one NPC record of an interior cell that no leg loads, so the frame numbers and
    the heap's level after the 14 places do not depend on it. Left for N-C2: the shop with the repair, step 7's
    clean exit (N9), the reads after the exit, the saves, the freeze. Then N-D.
N15. **What the user saw in leg 2 is written into the result and is no line of the pass rule** (2026-12-13,
    heavy lane). The Goodsprings exit message came up several times, and the player stood inside geometry or
    near a ceiling for a while at McCarran, the yard and the saloon. Both came with travel by `coc` from a save
    made before Goodsprings' exit, which the new character does not do. Why was not read. If either shows in
    N-D with doors or fast travel, the user says so and it goes to the heavy lane.

## Part N-A. The tools (middle lane; the game and MO2 closed)

1. `tools/final_freeze.py`, `tools/test_final_freeze.py`. The needs-on profile's expected difference from the copy
   becomes: the 14 `modlist.txt` lines of "What was read"; `plugins.txt` and `loadorder.txt` equal to the copy's
   once the four Another Millenia lines are taken out (any other difference is a line `needs-on differs:`);
   `lockedorder.txt` hashed and not compared. `manifest.csv` also gets the four winning plugin files. The folders
   of the 12 mods on only in needs-on are covered by `list_touched.txt`, as every list mod is. `ini_keys.txt`
   reads the `copy` rows for `needs_on` too (the same files win), with `DefaultHeapInitialAllocMB` 800.
   Check: the stub test passes; `make` into a scratch folder prints the counts of Part B step 3 of
   `docs/final-pass.md` for the copy and the original, the needs-on line with 14 lines and 4 plugins, decision
   13's one line under "not as expected", and no line `needs-on differs:`; `verify` right after prints "frozen
   set unchanged".
2. `tools/wc_final.py`, `tools/test_wc_final.py`: `--profile <name>` (default the copy) wherever the tool takes
   the profile (`self.profile`, the saves folder). `--original` keeps its meaning. Before the start, legs
   `start`, `frame`, `travel` and `end` are read for a check that assumes the copy (the needs at 0, the copy's
   folder); a fix gets its stub case. Check: the stub test passes with the new case.
3. `tools/vfs_winners.py`, new, with a stub test: for every loose file of a named set of mods, the mod that wins
   it in a profile, by `modlist.txt` priority among the enabled mods (`*.mohidden` and `meta.ini` left out; BSA
   contents not counted). `--against-profile` adds the second profile's winner and marks the files whose winner
   differs. Check on the stub: a file two mods hold goes to the one higher in the list; a disabled mod never wins.
4. `tools/fnv_heap.py vm`, new subcommand (skip it if it is more than a short addition; then say so in the
   result): one `VirtualQueryEx` walk of the game's process, printing the free address space in all, the largest
   free block and the committed total. It only reads.
5. No tool for the clinic and the shop: `wc_f3.py console` lines and the driver's picture call, in a scratchpad
   script if that is easier. Read with `tools/esp_records.py` before the start: the clinic's cell and the
   reference of `NVMedicalStudentAM` in it; the shop's cell and its vendor's reference in `mil-Shop.esp`.

Not to be touched in N-A: anything under `C:\Modlists`.

## Part N-B. The checks on disk (middle lane; the game and MO2 closed)

Every command runs in PowerShell from `D:\Projects\New Vegas Mods\mash-ups`, after:

```
$M = "C:\Modlists\FNV Wild Card"; $R = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\final-needs-on"
$C = "[NoDelete] MU Hardcore Performance"; $N = "[NoDelete] MU Hardcore Performance Needs On"
$MM = "Modern Mode - Hardcore - Performance Mode"; $S = "$M\profiles\$N\saves"; $D = (Get-Date -Format yyyyMMdd)
$G = "$M\[NoDelete] Stock New Vegas"; $K = "$env:LOCALAPPDATA\CrashDumps"
$env:PYTHONPATH = "D:\Projects\universal-modder;D:\Projects\New Vegas Mods\mash-ups\tools"
```

Results go to `$R` (`offline\`, `freeze\`, `start1\`, `RESULT.md`).

0. `Get-Process FalloutNV, ModOrganizer -ErrorAction SilentlyContinue` prints nothing. The newest three files of
   both crash log folders and of `$K` are written down. `Get-ChildItem -LiteralPath $S` prints nothing; if it
   holds files, the user has started the character: stop and ask before anything is copied or deleted there.
1. `python tools/esp_overlap.py --mo2 $M --profile $N --check-masters`: last line `no master fault`.
2. `python tools/esp_overlap.py --mo2 $M --profile $N --in-place --out $R\offline\overlap_<name>.txt <file>` for
   the four winning plugin files of "What was read". Expected: 44, 12, 7 and 339 lines; `Select-String` over the
   four outputs for the five names of our plugins finds nothing.
3. `python tools/vfs_winners.py --mo2 $M --profile $N --against-profile $MM` for the 12 mods on only in needs-on.
   Expected by reading, not yet run: `[NoDelete] MU Settings` wins `Config\Another Millenia Config.ini` and
   `Config\Add-on Config.ini` (`fixes/another-millenia-balance/`); the two updates win `mil.esp` and
   `mil_Add-On.esp` in both profiles; `[PH] Ranger Helmet Lumen Lights` wins its two meshes. Every file whose
   winner differs between the profiles is written into `$R\offline\winners.md` with the reason. A plugin, a
   script, an INI or a `.json` of the set that loses to a mod other than `[NoDelete] MU Settings`, in needs-on
   and not in Modern Mode: "Hand up".
4. `uv run tools/mopp_check.py mo2 $R\offline\mopp.csv $M $N`: the last line ends `over 2 problems 0 errors 0`,
   and the two rows over 0 are the lamp files of `World7.bsa`. The count of nifs is written down (the copy:
   22774 on 2026-12-07).
5. The installed files are the repository's builds: `python glove-first-person/build.py --status`,
   `python tools/needs_off_menu.py --mo2 $M --check --profile $N` (its line ends `Needs On: above Vanilla UI Plus
   none`), and for `pad-tap/`, `fixes/another-millenia-balance/` and `fixes/fast-travel-expenses/` the check each
   has, or a rebuild into the scratchpad and a hash compare. A file that differs is not installed again here: it
   is named with both hashes, "Hand up".
6. `powershell -NoProfile -File tools\final_unit_tests.ps1 -Scratch <an empty scratchpad folder>`: `ALL TESTS
   PASSED`, `STUB TEST PASSED`, `exit 0`, `installed NVCombat.dll SHA-256 6A05D62293321923...`.
7. `Wild Card Base INI Tweaks\Config\Main And Pause Menus Overhaul.ini`: what differs from the mod's own file, if
   the list's archive of it is in `$M\downloads`; if not, the file's content is kept in `$R\offline\` and the user
   is asked what was changed in the game's menu at about 17:55 on 2026-12-12. It is not put back.
8. The backup: `robocopy "$M\profiles\$N" "C:\Modlists\_backup\$D-needs-on-frozen\profile" /E /XD saves /NFL
   /NDL` (exit code under 8), and the MU folders under 200 MiB as Part B step 4 of `docs/final-pass.md` does.
9. `python tools/final_freeze.py make --mo2 $M --out $R\freeze`, expected as N-A item 1; then `verify --against
   $R\freeze`: "frozen set unchanged".
10. xEdit, by the user's hand at the middle lane's word (5 to 10 minutes). Before: the SHA-256 of `fallout.ini`,
    `plugins.txt` and `loadorder.txt` of `$M\profiles\$N`. The user: MO2, the profile box reads `[NoDelete] MU
    Hardcore Performance Needs On`, "xEdit (Basic)", only `mil.esp`, `mil_Add-On.esp`, `mil-Shop.esp` and `Another
    Millenia+Addon Compat.esp` ticked, "Check for Errors" on each of the four, xEdit closed without saving, MO2
    closed. The lane reads `C:\Modlists\FNV Wild Card\Modding tools\xEdit\FNVEdit_log.txt` (its write time must be
    the session's): the lines after each "Checking for Errors in" line, copied to `$R\offline\xedit.txt`.
    - No error line: passed.
    - A NULL reference in a field: written down, no stop.
    - A reference that could not be resolved: the record and the field are read with `tools/esp_records.py`. It
      goes to "Hand up" when the record is one every game loads or reaches (a weapon of a leveled list, the
      shop's cell or vendor, a script's reference); otherwise it is written down.
    After: the three hashes again. `fallout.ini` changed (MO2 wrote it at xEdit's launch on 2026-12-07): the
    bytes of before are put back. Another plugin order: "Hand up" (decision 13 of `docs/final-pass.md`). Then
    `verify`: "frozen set unchanged".

## Part N-C. The driven start (middle lane; about 40 minutes; the user starts and quits the game)

Before:

- `Get-Process ollama*, llama-server* -ErrorAction SilentlyContinue` prints nothing; if it does, the user is asked
  to stop it (it held video memory and slowed the game on 2026-12-11). `Get-Process RTSS, steam`: both run.
- The pad is off (decision 11 of `docs/final-pass.md`); leg 0 reads it.
- The start save: the two `Save 2   Spike  Goodsprings  00 17 07` files of the backup are copied to
  `$S\FinalStart.fos` and `$S\FinalStart.nvse` with the write time set to now, as Part B step 5 of
  `docs/final-pass.md` does. `(Get-FileHash -LiteralPath "$S\FinalStart.fos").Hash` begins 22C0D8FC6A383E8A.
- `verify`: "frozen set unchanged".
- Said to the user in Turkish: MO2's profile box must read the needs-on profile; the game's launcher settings are
  not opened; CONTINUE, Yes on the "content no longer present" dialog; "hazır"; no window switch until the cue;
  about 40 minutes; quit from the pause menu at the cue.

At "hazır": `python tools/fnv_heap.py watch $R\start1\heap.csv --ms 100` in the background.

1. The profile: `python tools/wc_f3.py --mo2 $M console $R\start1 'IsModLoaded \"mil.esp\"'` answers 1, and
   `Select-String -LiteralPath "$G\nvse.log" -Pattern 'NVCombat; version 37'` finds its line. If not: the user
   quits, nothing is driven (the start of 2026-12-07 22:31 ran in another profile than the one meant).
2. `python tools/wc_final.py --mo2 $M --profile $N --out $R\start1 start`. Exit 3 (not on the start save's spot):
   the user loads `FinalStart` from the LOAD list at a cue, then `start` again.
3. The first check, as Part C start 1 step 2: the three AuxVars `*_MUAA_On`, `*_MUPT_On`, `*_MUFL_On` and
   `*_MUPT_QS` read 1.00; `NVCombat.log` has "NVCombat 37," and "set3d guard: installed"; the console log has
   `MU AM balance: 40 guns cut, <n> shop entries removed` (6 on 2026-12-09; the number is written down).
4. `python tools/wc_final.py --mo2 $M --profile $N --out $R\start1 frame`, then the same with `travel`.
   One heap reading (`fnv_heap.py once`) and, if built, `fnv_heap.py vm` right after `travel`.
5. The clinic: `coc` into its cell, the player put 300 units in front of `NVMedicalStudentAM`'s reference and
   turned to it, 12 pictures in 60 s (`$R\start1\clinic_00.png` to `_11.png`). The lane reads the 12 pictures:
   one outfit in all, the Followers' coat. If the NPC is not in the cell at that hour, `set gamehour to 12` and
   once more; still not there: the same look at any NPC of the cell that wears `OutfitFollowersDoctor`.
6. The shop: `coc` into `mil-Shop.esp`'s cell, 20 s, one picture with the vendor in it, one heap reading.
7. `python tools/wc_final.py --mo2 $M --profile $N --out $R\start1 end`: the cue, the user quits.

After the exit: the reads of "Around every start" in Part C of `docs/final-pass.md` (the three crash folders,
`nvse.log` and `NVCombat.log` copied to `$R\start1\`, `overwrite` listed, the exe's hash begins 518C87F5,
`tools/rtss_frames.py sum` over every recording). Then `Remove-Item` on every file in `$S`: the folder was empty
before the pass put `FinalStart` there, so all of it is the pass's; `Get-ChildItem -LiteralPath $S` prints nothing.
Then `verify`. Expected: one `DIFFERENCE` line, `falloutprefs.ini` of the needs-on profile, and against the file
of before the start the nine keys of "What was read" back at `falloutcustom.ini`'s values (N9). Then the freeze is
made again (`make`), the keys are listed in the result, and `verify` prints "frozen set unchanged". A
`DIFFERENCE` line for `Death Counter.ini` alone is MAPMO's write. Any other line: "Hand up".

A crash or a freeze in the start: "Crashes and freezes inside the final pass" in `docs/final-pass.md`, the copy's
rules. A freeze also gets the heap watch's last ten rows in the report.

Driven 2026-12-13, 09:19 to 10:39: steps 1 to 5 ran, step 6 crashed twice, step 7 and "After the exit" did not
run. The numbers are in `N-C-handup.md`. Part N-C2 takes the rest.

## Part N-C2. The shop's repair and the short start (middle lane; the user starts and quits the game once)

The repair, with the game and MO2 closed and `$M`, `$R`, `$N`, `$MM`, `$S`, `$D` set as in Part N-B:

1. `fixes/millenia-shop-vendor/build.py` with a stub test beside it, in the manner of `fixes/ranger-eye-light/`.
   Input: `$M\mods\[Classic] [O] [DUST] Another Millenia Shop Add-on NV\mil-Shop.esp`, 62,830 bytes, SHA-256
   18DA1338315274783BB7909508EB5B75E20045F45317ADCE775EB41E65EA0A10. Another hash: nothing is written, "Hand
   up". The input is read, never written. Output: the same bytes with one change. In the record NPC_ 0700BFE2
   (not compressed, 751 bytes of data) `FGGS` and `FGTS` are each made 200 bytes by 116 zero bytes after the 84
   present, the record's data size becomes 983 and the size of the top group `NPC_` grows by 232. The file is
   63,062 bytes. `--check` prints the change and writes nothing; `--status` compares the installed file with a
   fresh build.
   The tool checks its own output on every build and writes nothing when a check fails: the output parses to its
   last byte with the same count of groups and records; the `TES4` record and every record but 0700BFE2 are the
   same bytes; in 0700BFE2 every field but the two is the same bytes in the same order, and the two begin with
   the old 84 bytes and end in 116 zeros; all seven NPC_ records then have `FGGS` 200, `FGGA` 120, `FGTS` 200.
   Stub cases: a plugin with one short record is repaired; a compressed record, a field that is short by another
   length, or a second short record makes the tool stop.
2. The output is installed as `$M\mods\[NoDelete] MU Millenia Shop Fix\mil-Shop.esp`, the mod's only file.
3. `$M\profiles\$N\modlist.txt` gets one new line 2, `+[NoDelete] MU Millenia Shop Fix`, above `+[NoDelete] MU
   Flashlight`, with the file's CRLF line ends. The top of the file is the highest priority, and no other mod
   holds a `mil-Shop.esp` above the list's. No other line and no other profile's file is written. The profile as
   it was is in `C:\Modlists\_backup\<N-B's date>-needs-on-frozen\profile` (N-B step 8); if that folder is not
   there, the backup is made first.
4. `tools/final_freeze.py` and its stub test: the needs-on profile's expected difference from the copy is 15
   `modlist.txt` lines, the 15th this one; the winning `mil-Shop.esp` in `manifest.csv` is the MU mod's file.
5. The checks, each with its expected output:
   - `python fixes/millenia-shop-vendor/build.py --status`: the installed file is the build.
   - N-B step 1: `no master fault`.
   - N-B step 2 for `mil-Shop.esp` alone, on the MU mod's file: the 7 lines of `$R\offline\overlap_mil-Shop.esp.txt`.
   - N-B step 3: one more `DIFFERS` row, `mil-Shop.esp`, won by `[NoDelete] MU Millenia Shop Fix` in needs-on and
     by the Shop Add-on in Modern Mode; written into `$R\offline\winners.md`.
   - N-B step 9: `make` prints the needs-on line with 15 lines and 4 plugins and no line `needs-on differs:`;
     `verify`: "frozen set unchanged".

The short start, about 10 minutes. Before it: N-C's "Before" without the copy of the start save.
`FinalStart.fos` and `.nvse` are still in `$S` (the hash begins 22C0D8FC6A383E8A); their write time is set to
now, so that CONTINUE loads them. The user is told what N-C's "Before" says, with 10 minutes instead of 40.
Results go to `$R\start2`.

1. N-C steps 1, 2 and 3 (the profile, `start`, the first check), with `$R\start2`.
2. The shop. `coc aaaMilleniaShopNV`, 20 s, `python tools/fnv_heap.py once`, then the player put near the
   vendor's reference 5300C5DB and turned to it as at the clinic, and one picture (`$R\start2\shop_1.png`): the
   vendor "Century" with a head and a body, no missing-model mark. Then `coc Goodsprings`, 10 s, the shop once
   more the same way (`shop_2.png`).
3. N-C step 7: `end`, the cue, the user quits from the pause menu.

After the exit: N-C's "After the exit", with one change. The files in `$S` are not deleted: every file there
(Pete's and the pass's) is moved to `C:\Modlists\_backup\$D-needs-on-saves\`, and `Get-ChildItem -LiteralPath
$S` prints nothing. `verify`, `make` and the second `verify` as written there. A `DIFFERENCE` line for the
needs-on `modlist.txt` whose only change is MO2's own rewrite of the same lines in the same order is written
down; any other order of mods or plugins after MO2's start: "Hand up".

Done 2026-12-13, 11:56 to 12:07: every step as written, no crash, the vendor shown twice. The exit did not write
`falloutprefs.ini` (N9 not met as written; `RESULT.md`, rule 7). The pass rule's seven lines are met.

## The pass rule

1. Crashes and freezes: none in the driven start, or one that is not ours and does not come again on the leg's
   second run (a register line). N-C: the Freeside crash is such a line; the shop's two crashes are the list's
   record and are met when N-C2's two entries of the shop pass (N12, N13). N-C2: none.
2. Frame time. Leg 1's pass 2 against S0 (median 16.68, p99 16.92, largest 41.08 ms, four frames over 33.4 ms)
   by the stop rule's four tests: no stop event. Met in N-C by N11. Leg 2's places beside the copy's start 1
   (`RESULT.md`, rule 3): a p99 more than 3.0 ms over the copy's at a place is written down; at Freeside the
   copy's was 20.60 ms.
3. The heap: N7's lines are not reached. The numbers are written beside the copy's: 448.3 MiB committed after
   legs 0 and 1, 638.2 after leg 2, peak used 624.6 (the load of `coc Novac` from Nipton), peak committed in leg
   2 723.5.
4. Logs. `NVCombat.log`: "NVCombat 37,", the guard's "installed" line, "0 faults" at the exit, no fault line but
   the three text matches of `RESULT.md`, rule 5. `nvse.log`: the seven error texts of rule 5; each new text is
   traced to its mod and listed. That list is what the first sitting's read expects.
5. N-B's checks gave their expected output; xEdit's lines are judged as step 10 says.
6. The clinic's 12 pictures show one outfit (N8). The shop's cell loads with its vendor, twice, in N-C2.
7. The last `verify` prints "frozen set unchanged".

All seven met: the profile passes, the middle lane writes `$R\RESULT.md` (each rule with its numbers, N-C's from
`N-C-handup.md` and N-C2's, the heap and frame numbers beside the copy's and S0's, the register's two lines of
N13, N15's two observations) and one `MODLOG.md` entry, and N-D follows. Not all met: "Hand up".

## Part N-D. The first sitting (the user; then one light session)

The user plugs the pad in, starts MO2, reads the profile box (the needs-on profile; the launcher settings are not
opened), starts a new game and plays through Doc Mitchell's house to Goodsprings, or further. The user's own check
in the house: the Pip-Boy is the handheld one and its Stats page lists six rows, H2O, FOD and SLP among them.
Three rows mean the copy runs, a Pip-Boy on the wrist the stock profile: the user quits and says so. A session
open beside the game runs `python tools/fnv_heap.py watch $R\sitting1\heap.csv --ms 100` from the game's start.
If a load does not end: Task Manager, Details, `FalloutNV.exe`, "Create memory dump file", then "End task".

After the sitting, a light session reads, and stops and reports where the output differs:

1. `Get-ChildItem -LiteralPath $S` lists the new saves; the `saves` folders of the copy and the stock profile are
   empty; `Select-String -LiteralPath "$G\nvse.log" -Pattern 'NVCombat; version 37'` finds its line.
2. Both crash log folders and `$K`: nothing newer than the driven start's.
3. `Select-String -LiteralPath "$G\NVCombat.log" -Pattern 'fault','set3d guard'`: the guard's "installed" line
   and the three text matches; a guard line for a reference is copied into the report.
4. The error lines of `$G\nvse.log`: the texts listed in `$R\RESULT.md`, rule 4, and no other.
5. `heap.csv`: the peak used and committed, and the committed level in its last minute, against N7's lines.
6. `python tools/final_freeze.py verify --mo2 $M --against $R\freeze`: "frozen set unchanged", or lines for
   `falloutprefs.ini` (a setting the user changed in the game's options, asked) and `Death Counter.ini` only.

Clean: the pass is done and the character is the video's. A fault, a line of N7, or a crash log that names
`SSHQMalcolmHolmes` (`RESULT.md` of 2026-12-07, rule 7): heavy lane before the character goes further.

## Not to be touched

- The stock profile, the copy's profile, Modern Mode's profile, and every mod folder of the list.
- `NVCombat.dll`, `NVCombat.ini`, every installed file of the `[NoDelete] MU` mods, the Another Millenia balance.
- `modlist.txt`, `plugins.txt`, `loadorder.txt` and `lockedorder.txt` of any profile: no line is switched or
  moved, by hand or in MO2. The one exception is N-C2's new line 2 in the needs-on `modlist.txt`.
- The list's `mil-Shop.esp` and its mod folder: read by the build, never written.
- `falloutcustom.ini` and `falloutprefs.ini` (N9); the heap's size.
- `$S`, except the pass's own `FinalStart` and the saves of the driven start.
- No mod is installed, updated or cleaned; xEdit saves nothing.

## Hand up to the heavy lane

- A crash of the driven start with NVCombat, an MU file or one of our scripts in its trace or stack; a second
  crash on a leg; a freeze.
- A stop event in pass 2; N7's heap lines; an outfit that changes in the clinic's pictures (with the pictures).
- N-B: a master fault; an overlap line that names one of our five plugins; a file of step 3's kind; an installed
  file that is not the repository's build; a xEdit line of step 10's kind; another plugin order after an MO2
  start; a `needs-on differs:` line that "What was read" does not explain.
- Any `DIFFERENCE` line of a `verify` that this plan does not name.
- The game opens in exclusive full screen or with shadows (N9's reading is then wrong): the start is not driven.
- N-C2: the build's input has another hash; a check of the build or of step 5 does not give its output; the shop
  crashes again (with the log and the dump; whether `mil-Shop.esp` goes off is decided then); the vendor stands
  without a head or with the missing-model mark; another order of mods or plugins after MO2's start.

## Not known when this was written

- What froze the load of 2026-12-12 00:28. No dump. N-C and N-D measure the heap; they do not show that fault.
- What drew `NVMedicalStudentAM` in changing outfits. Shown on Dustin's save only; a start with the glove mod off
  had it too.
- Whether the game reads `falloutcustom.ini` over `falloutprefs.ini` for all nine keys. Read from the files'
  history, not tried; the first exit of N-C shows it.
- What wrote MAPMO's INI in the list's folder on 2026-12-12 17:55:31, and what rewrote `SweetStewie.ini` at
  21:33:06 with the content of 2026-12-08.
- Who switched `[PH] Ranger Helmet Lumen Lights` on in needs-on between 2026-12-07 and 2026-12-08.
- How sights and scopes of the Another Millenia guns look under the stock profile's scope mods; Modern Mode runs
  them with B42 Optics. A matter of look, left to the user's play.
- Why the vendor's two FaceGen fields are 84 bytes in the list's `mil-Shop.esp` (Nexus 81057, version 1.6, as
  MO2's `meta.ini` names it); the download is not in `$M\downloads`. Whether Modern Mode crashes in the shop: by
  N12's reading it does; not tried. One web search on 2026-12-13 found no report of this crash. The list's
  author and the mod's author have not been told; that is the user's to decide.
- What the engine fault at 0x00CC0E29 in Freeside's load was (N13's first register line). It did not come again.
- What made Crash Logger's handler fail, and why the crash of 2026-12-11 11:21 left no dump either.
