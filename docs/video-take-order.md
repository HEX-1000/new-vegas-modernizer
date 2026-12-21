# Episode S01: the take order

Written 2026-12-17 (middle lane, Opus 5.5), step 1 of `docs/video-plan.md`. The light lane runs it with Arca
(step 2), sitting by sitting, from the repository root. Nothing here was run in the game; the game was closed.
Where this order and the plan differ, this order holds; the differences are listed first, with the reason.

Changed the same evening (middle lane, Opus 5.5) after sitting 1, which Arca played as free play in place of block A
(items 11 to 18 below). Sitting 2 is now the controlled sitting: block A, then block B's must fights.

Changed again 2026-12-19 (middle lane, Opus 5.5) after the plan's Decided 4 to 11 (items 19 to 25 below). Sitting 2
was played as free play as well (take07 to take28); free play is closed. The controlled sitting is now sitting 3:
the camera take of two parts (`s01_cue.py cam`, in place of block A), the walk, G08 and G10. Block C is out.
Sittings 4 and 5 run only on Arca's word.

## Changes from the plan

1. **The freeze.** `verify` against `$R/freeze` printed 14 differences on 2026-12-17, all
   "original profile saves/...: gone": the 14 files of `C:\Modlists\_backup\20261126-original\saves` that were
   removed on the user's word the same day (`MODLOG.md`, 2026-12-17, the finding's note entry). `make` was run
   into a new folder, `$R/freeze-20261217` (exit 1 with decision 13's line only, no `needs-on differs:` line;
   output in `$R/freeze-20261217.make.txt`), and `verify` against it printed "frozen set unchanged". This order
   verifies against `$R/freeze-20261217`. The old folder is kept as it was.
2. **`falloutprefs.ini`.** The plan sets Radio 0 and Music 0 in the game's audio menu and also leaves
   `falloutprefs.ini` untouched. The game writes those sliders into that file (`[Audio] fDefaultMusicVolume` and
   `fDefaultRadioVolume`, both 1.0 in needs-on), and the file is in the frozen set. So it is handled like the two
   INI files: copied with its sha256 before each sitting and put back byte for byte after it.
3. **The Mafia take (G19) is played by hand.** M01 and M02 were played by the user in Free Ride while the session
   recorded (`MODLOG.md`, "2026-11-22/23: baseline step 8"); `tools/mafia_drive.py` came later (M03 on) and has
   no turn or aim command of its own. "The way M01 and M02 were" is the hand.
4. **Block A runs on `tools/s01_cue.py`** (new, with the stub test `tools/test_s01_cue.py`, ALL PASSED three
   runs). Arca's own load of the save is the signal: at each load the script sets the next part's keys, waits
   for the plugin's new "settings: camera" line and beeps the go cue. Arca never leaves the game in block A.
5. **"The game's own camera" (G01) is `[Camera] bEnable = 0` with `[Debug] iProbeWrite = 9`.** `bEnable = 0`
   alone stops the plugin's writes but leaves its last values in the engine; a change of `iProbeWrite` to 9
   writes back the values found before any write (`plugin/src/main.cpp`, `ProbeWrite`; `docs/camera-design.md`,
   "Decisions after step 3", "engine alone"). G02 sets both back.
6. **`[Rival] bLog = 1` beside `[Squad] bLog = 1`** in every sitting. It logs only: the rivals read at each load,
   and every 10 s for a due rival what he waits for. Block C needs it.
7. **G14 is any rival's return, not Coral's only.** The save holds three live rivals ("3 rivals live" at
   1022.263 in sitting 1's log); one of the other two may come first. The log names who came.
8. **`tgm` in block B** applies to all three fights once it is needed, so the three stay alike, and the try with
   the free camera always has it.
9. **Block D:** a start whose player list is whole at the main menu cannot show the fault; it is quit at the
   main menu and counts as one of the four starts.
10. **One folder `D` for all sittings**, and the three files go back at the end of every sitting, not only the
    last, so the profile is the frozen one whenever Arca plays outside the order.

After sitting 1 (2026-12-17 evening):

11. **Sitting 1 was free play** (take01 to take06, `takes.md`); no `S01base` or `S01cam` was made. Arca decided
    one more short controlled sitting for what free play cannot give: block A (G01 to G04, G06, G07) and the must
    fights G08 and G10. That is sitting 2 below; the old sittings 1 and 2 are folded into it.
12. **`S01base` is not made any more.** Block A starts from `S01cam`, made in sitting 2 near wherever Arca's
    latest save stands (`Save 15 Arca Mojave Wasteland 09 54 24`), not near Novac. Sitting 4 loads `S01cam` where it
    loaded `S01base`. Sitting 3 starts from Arca's latest save.
13. **G14 may already be on film.** Lowell returned at 4574.586 s of sitting 1's log (melee, "escorts 0 of 1",
    dead at 4581.572). Step 3 judges whether that return serves G14. Sitting 3 is run only if it does not, and
    only if no return comes during sitting 2's walk take (item 16).
14. **In block B, G08 and G10 come first**; G09 (want) and the free camera try follow only on Arca's word. The
    fights are loaded from one save, so their order changes nothing on film.
15. **`capture_clip.py check` reads the video in blocks of 600 frames.** The old code held the whole take in
    memory (about 5 GB for 900 s) and was killed for low memory after take01 in sitting 1. Same output as before
    on take06 (compared line by line).
16. **The walk to the gang's place is recorded** (the free play loop). It serves G18's travel, and Coral falls due
    on game day 15.03 (item in "Facts"), so a return may come on that walk.
17. **`falloutprefs.ini` goes back with the other two files**, as the order always said. In sitting 1 the game
    wrote more than the two sliders into it at exit (shadows, `bFull Screen` 1 to 0, LOD distances), which a
    hand reset of the sliders does not undo; the file was put back after sitting 1. Arca still sets Radio and Music
    to 0 at the main menu; turning them up again by hand is not needed.
18. **Take numbers go on from the table in `takes.md`**, not from the files in `D`: take06 is listed there and Arca
    may delete its files, so the next take is take07 either way.

After the plan's decisions of 2026-12-19 (items 11 to 18 are the record of 2026-12-17; where they and the sittings
below differ, the sittings hold):

19. **The controlled sitting is sitting 3**, not 2: sitting 2 was played (take07 to take28, `$D/ini/sit2`,
    `$D/ini/sit2b`, `$D/logs/sit2-start1` and `sit2-start2`), so `<k>` 3 keeps its files apart. Its items keep
    the old sitting 2's order: 3.1 to 3.3 as before, 3.4 and 3.5 the camera take, 3.6 to 3.10 as before. Sitting 3
    of block C is gone with block C.
20. **The camera take runs on `tools/s01_cue.py cam`** (stub test `tools/test_s01_cue.py`, ALL PASSED three runs on
    2026-12-19). Part cam1: nobody touches the pad; the game's own camera for 5 s, the mod's for 3 s, then
    `fRestSide` 0, 110, 55 and `fRestFOV` 65, 90, 81, 3 s apart (G03). Part cam2: `fov_watch.py` for 40 s while
    Arca aims five times with the pistol (G04). `block-a` stays in the script and is not run.
21. **Two parts, not three: the game's own camera comes and goes without a load** (`plugin/src/main.cpp` as read
    2026-12-19). With `[Camera] bEnable = 0` and `[Debug] bProbeFov = 0` (needs-on's value) `UpdateState`'s FOV
    layer is off, so the world FOV call passes the engine's own value from the next frame on; `WriteRest` stops
    writing. The change of `iProbeWrite` to 9 in the same write makes `ProbeWrite` write the values captured
    before any write back once (`CheckSettings` 1222, `ProbeWrite` 1840). `bEnable = 1` again: `WriteRest` writes
    the mod's values in the next camera frame. `iProbeWrite` back to 0 asks for nothing.
22. **3.2 asks for the pistol only** (G04's rifle cycles are out), and for no named save: Arca's latest save
    after sitting 2 is the start.
23. **`verify` names one file, `Death Counter.ini`** (the game wrote it at a death on 2026-12-18; Arca accepted it
    on 2026-12-19). B4 and S4 expect that one line. Read 2026-12-19:
    `DIFFERENCE: changed: C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Settings\Config\Main And Pause Menus Overhaul\Death Counter.ini (...)`
    and `1 difference(s) from the freeze in ...`. The sha256 values and the write time in the line may change
    when Arca dies again; the file's name may not.
24. **A load that does not end stops the sitting, after a memory dump.** On 2026-12-18 the game stood 54 min in a
    load from the Mojave into Freeside with no crash file and no dump (`MODLOG.md`, 2026-12-19, "a second freeze");
    Arca ended it in Task Manager. Now the dump comes first ("The load that does not end" below).
25. **3.6 names two places** where a group of four started a flank in the takes, from the log's cells read in
    `FalloutNV.esm` (exterior cells with no name; the nearest map markers): take26 (cell `000DDE8B`, grid 0,26)
    by the door of the New Vegas Medical Clinic, about 170 m east of Freeside's North Gate; take27 (cell
    `000DDE71`, grid 2,29, a group of Fiends) about 120 m west of Fields' Shack, about 220 m north-east of the
    clinic. take05's place (grid 7,-5, near Gibson Scrap Yard) is left out: the plan asks for two at most, and
    these two are near each other and near Freeside, where sitting 2 ended (the load of item 24). The place stays
    Arca's choice.

## Facts read for this order (2026-12-17)

- D: 235 GB free.
- The files the game reads in needs-on (`tools/vfs_winners.py`, "14 files, 0 LOSES, 0 DIFFERS"):
  `NVSE\Plugins\NVCombat.ini` from `[NoDelete] MU NVCombat`, sha256 `edd62346404a9f7a...`;
  `NVSE\Plugins\MUAnimList.ini` from `[NoDelete] MU Modern Settings`, sha256 `73e6df216a1d8681...` (CRLF,
  `bFixEmptyTest=1`). The profile's `falloutprefs.ini`: sha256 `df7b1395d7ea1b92...`.
- `Save 14   Arca  Novac  08 10 57` was written 2026-12-16 20:35. Sitting 1's session started 19:52 and Coral got
  away at 1021 s of its log (about 20:09), so her record is in the save. Due on game day 15.03; the game day at
  her escape was 11.52.
- A due rival returns only when (feature-plan, F7, "The design", item 6): the player stands outdoors in the
  Mojave (her worldspace `000DA726`); no fight for 30 s; no menu; the player has walked at least 3500 units
  (about 50 m) since the last load, door or fast travel, so the trail has a point 3500 to 7000 units back out of
  view; nobody but the player and teammates within 3000 units (about 43 m). So never in Novac. The corner
  message comes when the rival fights or is within 2200 units; his spoken line within 1500 units.
- `[Squad] bLog = 1` writes the clock line every 10 s ("clock: t ... = unix ms ... = PC ... local") and opens
  `NVCombat_squad.csv` in the game folder, written new at each game start (`plugin/README.md`, "Version 25";
  `main.cpp`, `LogClock`, `SquadOpenCsv`). Strategy changes are logged as "squad: group 0x... at frame N:
  strategy X -> Y".
- Every read of the INI while the game runs logs a "settings: camera ..." line; `[Squad] bEnable` and `bFlank`
  act at once (`SquadApply`, logged).
- `MUAnimList.log` lines: `fix written postpostload ...`; `found Characters\_Male\IdleAnims <n> ...` (the
  player's list at the main menu, whole at 1317); `found Characters\_1stPerson\IdleAnims <n>` (512);
  `load 1 Characters\_Male\IdleAnims <n> map3 ...` after a load.
- After a start by hand the logs stay at the top of the game folder (memory of 2026-12-14: only a scripted start
  moves them). MO2 may fill needs-on's `archives.txt` when it starts (sitting 1, 2026-12-16 19:52).
- Crash folders on 2026-12-17: newest `$G/Crash Logs/CrashLogger.2026-12-14-11-40-47.log`, newest
  `$M/overwrite/Root/Crash Logs/CrashLogger.2026-12-11-18-51-55.log`, `$M/crashDumps` empty.
- The game runs in OneTweak's borderless full screen; the recorder takes the 1920x1080 client area and prints
  `WARNING: client size 1920x1080, wanted 1600x900`, which is expected.

Read after sitting 1 (`$D/logs/sit1-start1/NVCombat.log`):

- The rivals at the end: 3 live. Coral is due on game day 15.03; Belle got away at 5600.718 s ("due on day 17.20
  (now 13.58)"); Lowell is dead. The session ended at 6117.8 s, a little after 13.58. A rival can return only
  after his due day, so block A from an `S01cam` made before day 15.03 has no due rival in it.
- The rival summary line: "2 candidates, 1 escapes, 1 returns, 1 deaths, 0 got away again, 0 called off; 3 lines
  sent, 1 FAILED". The failed line is for step 3; it stops nothing here.
- One flank notice, at 5423.904 s (group of 4, one with the flank role): G11's candidate, step 3.

## Names

Every Bash call of the light lane starts with this line (the shell keeps no variables between calls). All
sittings use the folder sitting 1 made.

```bash
M="C:/Modlists/FNV Wild Card"; G="$M/[NoDelete] Stock New Vegas"; P="$M/profiles/[NoDelete] MU Hardcore Performance Needs On"; R=reference/wildcard/modern-into-needs-on; D=../showcase/play-20261217; export PYTHONPATH="D:/Projects/universal-modder"
```

- `<k>`: the sitting's number (3 to 5, in the order below; sittings 1 and 2 are done). `<j>`: the game start's
  number in the sitting.
- Takes: `$D/takeNN` with NN two digits, one above the highest take number in the table of `$D/takes.md` (the
  recorder writes over a file of the same name). The first take of sitting 3 is take29. The test take is
  `$D/test01`.
- `$D/takes.md`: one row per take: name, start time, length, size, the `check` result, the shot IDs it is for,
  what Arca said about it. Its first lines hold the crash folders' newest names (item B7).

## Rules for the light lane

- Talk with Arca happens only when Arca has switched out of the game. Arca says "hazır" (ready), "bitti" (done)
  or "menüde" (at the main menu).
- Before anything Arca does, show the Turkish text of that step as written here.
- After each take: `python tools/capture_clip.py check "$D/takeNN.mkv"`, and `ls -l "$D"/takeNN.*`. Passes:
  1920x1080 (1600x900 for the Mafia take), `r_frame_rate` 60/1, exact repeats 5 % or less, `.json` present,
  `.audio.raw` larger than 0 bytes. A take that Arca ended by switching out has the terminal in its last seconds;
  that is expected.
- Stop and report (to the middle lane): a `check` that fails the line above or a missing file; a crash or a
  freeze (the crash file's name; a long frame after Arca's own switch out is not a freeze, ask first); a new file
  in a crash folder; an output that differs from the one this order expects; a sha256 that differs from the one
  written down; `s01_cue.py` exiting with 1.
- Stop the sitting and report (to the middle lane): a load screen that does not end, after the dump of "The load
  that does not end" below.
- Stop the sitting and hand up (to the heavy lane): Friend of the Night in Arca's perks; a `verify` (B4 or S4)
  with a `DIFFERENCE` line for any file other than `Death Counter.ini` (item 23).
- A rival who returns inside the camera take or a fight of block B: the take goes on as play and is noted in
  `takes.md`; a camera part or a fight it spoiled is taken again. The return itself may serve G14.
- The light lane changes no file this order does not name, deletes nothing and uploads nothing. One `MODLOG.md`
  entry per sitting names the folder, the takes and the report.

## The load that does not end

Arca switches out and says that a load screen does not end. The game is not ended before the dump. Arca:

> Oyunu henüz kapatma. Görev Yöneticisi'ni aç (Ctrl+Shift+Esc). Ayrıntılar sekmesinde FalloutNV.exe satırına sağ
> tıkla ve döküm dosyası oluşturma seçeneğini seç (İngilizce Windows'ta "Create dump file" ya da "Create memory
> dump file"). Bitince açılan pencerede dosyanın yeri yazar; o yeri bana söyle ya da kopyala. Sonra FalloutNV.exe
> satırına yine sağ tıkla ve "Görevi sonlandır"ı (End task) seç.

Then: `mkdir -p "$D/dumps" && cp -p "<the path Arca gave>" "$D/dumps/sit<k>-start<j>.dmp" && ls -l "$D/dumps"`;
E1 to E3; `cp -p "$P/falloutprefs.ini" "$D/ini/sit<k>/falloutprefs.ini.after-start<j>"`; S1 to S6. The sitting
stops; the report names the dump, the last lines of `NVCombat.log` and the cell the load came from (the last
"clock:" line). No dump made (the menu item missing, an error): the report says so, and the game is ended as
above.

## Shown to Arca before the first take (sitting 3, item 3.2)

> **Her çekimde:**
> - Oyunu her açışında ses ayarlarından Radyo'yu ve Müzik'i 0 yap. Radyodaki şarkılar lisanslı, videoya telif
>   uyarısı getirir. Efekt ve konuşma sesleri açık kalsın. Oturum sonunda ayar dosyasını ben eski haline
>   getiriyorum.
> - Çekimin saklanacak kısmında konsol ya da menü açma. Kayıt yüklemek, kaydetmek gibi konsol işleri çekimin
>   başında ya da sonunda olur, o kısım kesilir.
> - Çekim sürerken oyundan çıkma (Alt-Tab yapma). Oyun arkada durur ve kayıt o sırada ekranı çeker. Konuşmamız
>   çekimler arasında.
> - Karşılaştırmalı çekimlerde aynı kayıttan başlarsın; aynı yer, saat, silah ve kıyafet. Yalnızca benim
>   değiştirdiğim ayar farklı olur.
> - Ekranda NVIDIA'nın ya da başka bir programın FPS göstergesi olmasın (NVIDIA'nınki Alt+R ile kapanır).
> - Oyunun ayar menülerinde başka bir şey değiştirme.
> - Bir yükleme ekranı bitmezse oyunu kapatma; Alt-Tab yapıp bana söyle. Önce oyunun o anki belleğini bir
>   dosyaya kaydettireceğim, sonra kapatırız.

## Before every sitting (the game and MO2 closed)

- B1. `tasklist | grep -i -E "FalloutNV|ModOrganizer|mafia"` prints nothing.
- B2. `df -h /d`: at least 50 GB free.
- B3. The saves, in PowerShell (`<date>` is today as YYYYMMDD):
  `robocopy "C:\Modlists\FNV Wild Card\profiles\[NoDelete] MU Hardcore Performance Needs On\saves" "C:\Modlists\_backup\<date>-saves-before-s01-sitting<k>" /E /NFL /NDL /NJH /NJS; "exit $LASTEXITCODE"`.
  Exit code under 8; then in Bash `ls "$P/saves" | wc -l` and the same for the backup folder print the same
  number.
- B4. `python tools/final_freeze.py verify --mo2 "$M" --against $R/freeze-20261217 | grep -E "^DIFFERENCE|difference\(s\)|frozen set unchanged"`
  prints one `DIFFERENCE: changed:` line whose path ends in `\Main And Pause Menus Overhaul\Death Counter.ini (...`
  and then `1 difference(s) from the freeze in ...` (item 23; "frozen set unchanged" alone passes as well).
  Notes are not differences. If a `DIFFERENCE` line names `$P/archives.txt`, do item S3 first, then B4 again. A
  `DIFFERENCE` line for any other file: stop and hand up.
- B5. The three files, with their sha256:
  `mkdir -p "$D/ini/sit<k>" && cp -p "$M/mods/[NoDelete] MU NVCombat/NVSE/Plugins/NVCombat.ini" "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini" "$P/falloutprefs.ini" "$D/ini/sit<k>/" && (cd "$D/ini/sit<k>" && sha256sum NVCombat.ini MUAnimList.ini falloutprefs.ini | tee sha256.txt)`.
  Expected: `edd62346404a9f7a...`, `73e6df216a1d8681...`, `df7b1395d7ea1b92...`. Another value: stop and report.
  In sitting 1 also
  `python tools/vfs_winners.py --mo2 "$M" --profile "[NoDelete] MU Hardcore Performance Needs On" "[NoDelete] MU NVCombat" "[NoDelete] MU Modern Settings" | grep -E "NVCombat\.ini\s|MUAnimList\.ini\s|files,"`:
  each of the two files is won by its own mod, and the last line is "14 files, 0 LOSES, 0 DIFFERS".
- B6. `python tools/nvc_ini.py --mo2 "$M" set Squad.bLog=1 Rival.bLog=1`; it prints the path and the two keys.
- B7. `ls -t "$G/Crash Logs" | head -1; ls -t "$M/overwrite/Root/Crash Logs" | head -1; ls "$M/crashDumps" | wc -l`;
  the three answers go into `$D/takes.md` under the sitting's heading.
- B8. Arca is told: "MO2'yi her zamanki gibi aç; profil kutusunda Needs On profili seçili olsun. Oyunu MO2'den
  başlat. Ana menüde ses ayarlarından Radyo'yu ve Müzik'i 0 yap."

## After every game exit (item 10 of the plan)

- E1. `mkdir -p "$D/logs/sit<k>-start<j>" && cp -p "$G/NVCombat.log" "$G/nvse.log" "$G/MUAnimList.log" "$D/logs/sit<k>-start<j>/" && { [ -f "$G/NVCombat_squad.csv" ] && cp -p "$G/NVCombat_squad.csv" "$D/logs/sit<k>-start<j>/"; true; }`.
  Before the next start, never after it (a start writes over them).
- E2. In the copy of `NVCombat.log`: the first line "NVCombat 38, ...", a line "rival: ready", and the exit line
  "exit message 1: N camera frames, F faults". F above 0 or a missing line: written into `takes.md` and the
  report; it does not stop the sitting.
- E3. B7's three commands again; a newer crash file or a crash dump: stop and report.

## After every sitting (item 11 of the plan)

- S1. B1 prints nothing.
- S2. Put back:
  `cp -p "$D/ini/sit<k>/NVCombat.ini" "$M/mods/[NoDelete] MU NVCombat/NVSE/Plugins/NVCombat.ini" && cp -p "$D/ini/sit<k>/MUAnimList.ini" "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini" && cp -p "$D/ini/sit<k>/falloutprefs.ini" "$P/falloutprefs.ini" && sha256sum "$M/mods/[NoDelete] MU NVCombat/NVSE/Plugins/NVCombat.ini" "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini" "$P/falloutprefs.ini"`:
  the three values are those of `$D/ini/sit<k>/sha256.txt`.
- S3. `ls -l "$P/archives.txt"`. If it is larger than 0 bytes:
  `cp -p "$P/archives.txt" "$D/ini/sit<k>/archives.txt.mo2-filled" && cp -p "C:/Modlists/_backup/20261213-needs-on-frozen/profile/archives.txt" "$P/archives.txt" && ls -l "$P/archives.txt"`
  (0 bytes, 2026-12-12 22:42).
- S4. B4 again, with the same expected answer. A `DIFFERENCE` line for any file other than `Death Counter.ini`:
  stop and hand up (the plan's "Back to the heavy lane").
- S5. `ls "$P/saves" | wc -l` is at least the number of B3. The new saves are named in the report.
- S6. The `MODLOG.md` entry.

## Sitting 1: free play (done 2026-12-17)

Arca played free play in place of block A: take01 to take06, logs in `$D/logs/sit1-start1`, the last save
`Save 15 Arca Mojave Wasteland 09 54 24`. See `takes.md` and items 11 to 18.

## Sitting 2: free play (done 2026-12-18)

Two game starts, take07 to take28, logs in `$D/logs/sit2-start1` and `sit2-start2`; the second start ended in the
freeze of item 24. See `takes.md`.

## Sitting 3: the camera take and the squad fights (block B)

Done 2026-12-19 as far as it goes: take29 and take30 (the camera take), take32 to take37 (one long fight with
G08's keys, not by 3.7's rules). G10 and 3.8 were not taken and are not taken with version 38 (the plan's
Decided 12). Arca wants the pair with version 39: the middle lane writes it here as a new sitting after that
version's play verdict, from items 3.6 to 3.9 with a new save `S01gang39` (the plan's Decided 13).

One game start. The camera take (two parts, about 2 minutes with the loads), then the walk, then two fights of
about 5 minutes each. Saves made: `S01cam`, `S01gang`. Takes: take29 on (one for the camera take, the walk's
takes, one per fight).

- 3.1. B1 to B8 with `<k>` 3. B5 has no `vfs_winners.py` line this time.
- 3.2. Arca reads "Shown to Arca before the first take", then:

  > Oyunu aç, ana menüde Radyo ve Müzik'i 0 yap. Son kaydını yükle. Pip-Boy'da Stats, Perks listesine bak:
  > Friend of the Night var mı?
  >
  > Sonra yakınlarda, insanlardan uzak, açık ve düz bir yere yürü. Önünde yaklaşık 10 metre ötede sabit bir hedef
  > olsun (bir kaya, tabela ya da araba enkazı). Oyunun saati 19:00 ile 07:00 arasındaysa saat 10:00 olana kadar
  > bir kez bekle; birden fazla gün bekleme. Elinde nişangahsız bir tabanca olsun, kılıfta. Hedefe dönük dur ve
  > konsolu aç (sağ Ctrl), `save S01cam` yaz. Kamera çekimi bu kayıttan başlayacak.
  >
  > Sonra Alt-Tab yapıp bana şunları söyle: Friend of the Night var mı; oyunun günü ve saati (Pip-Boy'un üst
  > köşesinde); nişangahsız tabancanın adı.

  Friend of the Night present: stop the sitting and hand up. No pistol without a scope: stop and report. The
  game's day and hour and the pistol's name go into `takes.md`.
- 3.3. The test take. `python tools/capture_clip.py rec "$D/test01" 10 --exe FalloutNV.exe` in the background.

  > Oyuna dön ve 15 saniye kadar etrafta yürü. İki kısa bip duyunca Alt-Tab yap.

  Then `check` as in the rules, and `ffmpeg -v error -ss 5 -i "$D/test01.mkv" -frames:v 1 "$D/test01.png"`;
  the light lane looks at the picture: the game's HUD, and no FPS counter or other overlay. An overlay: Arca
  turns it off and 3.3 is done again.
- 3.4. The camera take (G03, G04). `rm -f "$D/STOP"`, then two commands in the background:
  `python tools/capture_clip.py rec "$D/takeNN" 300 --exe FalloutNV.exe --stop-file "$D/STOP"` and
  `python tools/s01_cue.py --mo2 "$M" --game "$G" --out "$D" cam`. The script prints "waiting for the first
  load". Arca is told:

  > Şimdi kamera bölümü: iki kısa parça, oyundan hiç çıkmadan. Her parçaya konsolda (sağ Ctrl) `load S01cam`
  > yazarak başlarsın. Yükleme bitince üç kısa ince bip duyarsın: bu "başla" demek. Bipten önce kıpırdama.
  >
  > 1. Hiçbir tuşa ve çubuğa dokunma, sadece dur. Yaklaşık 30 saniye boyunca kamera kendi kendine değişecek:
  >    önce oyunun kendi kamerası gelir, sonra benimki; sonra kamera sağa sola kayar, yakınlaşıp uzaklaşır. İki
  >    uzun ince bip gelince parça biter. Sonra yine `load S01cam` yaz.
  > 2. Tabancayı çek ve hedefe beş kez nişan al: iki saniye nişanda tut, iki saniye bırak. Ateş etme. Beşinci
  >    nişandan sonra bir kez daha `load S01cam` yaz. Tek uzun kalın bip gelir, kayıt durur (iki kısa bip daha);
  >    sonra Alt-Tab yap.
  >
  > Bir şey ters giderse (ölürsen, biri saldırırsa) Alt-Tab yapıp bana söyle.

  Parts and keys (set by the script; every other key stays at its release value): cam1 starts 3 s after its go
  cue: `Camera.bEnable=0` with `Debug.iProbeWrite=9` in one write (the game's own camera), held 5 s;
  `Camera.bEnable=1` with `Debug.iProbeWrite=0`, held 3 s; `fRestSide` 0, 110, 55, then `fRestFOV` 65, 90, 81, 3 s
  apart; then two long high beeps. Each write waits for the plugin's "settings: camera" line. cam2:
  `tools/fov_watch.py` for 40 s into `$D/cam2-fov.csv` from its go cue.
  Stop rule: the script's STOP after the third load, or Arca's switch out. Then wait until the recorder has
  printed "recording stopped".
- 3.5. After the camera take: the take's `check`. `$D/cues.txt` has two lines "go cam1" and "go cam2", eight
  "set cam1 change" lines each followed by "read by the plugin", "cam1 changes done", "STOP written" and
  "fov_watch ended with 0"; the script exited 0; `$D/cam2-fov.txt` ends with the two summary lines "third=1: ..."
  and "third=0: ...". `grep "PROBE write 9" "$G/NVCombat.log" | tail -1` prints one line; its "N values changed"
  goes into `takes.md` (N 0: written into the report; it does not stop the sitting).
  Arca switched out early or the script exited 1: the report names the last "go" line. Then the rest of the
  camera take once more: 3.4 with the next take number and `cam --from <the part of the last "go" line>` at the
  end of the script's command (a part spoiled is taken whole; Arca is told which part comes first and starts it
  with `load S01cam`). A second failure: the camera take stops for this sitting and the report says so; the walk
  and block B go on.
- 3.6. The walk to the fight (G18's travel; a rival's return). `grep "release values written" "$D/cues.txt" | tail -1`
  prints the line of the last run of the camera take. `rm -f "$D/STOP"`, then the recording loop of "Free play"
  in the background, with `n` the next take number. Arca:

  > Şimdi kavga yerini bulma yürüyüşü; kayıt açık. Yakınlarda, aynı gruptan dört ya da daha fazla silahlı
  > düşmanın açık arazide durduğu, iki yanında da boşluk olan bir yer seç ve oraya yürü (hızlı seyahat yok,
  > yürüyerek ya da koşarak). Gündüz olsun. Yolda bir kavgaya girersen her zamanki gibi oyna. Ekranın köşesinde
  > geri dönen bir düşmanın adını görürsen dur, geldiği yöne dön, yaklaşıp konuşmasına izin ver, sonra savaş.
  > Yere varınca seni görmeyecekleri bir yerde dur ve konsolda `save S01gang` yaz. Sonra Alt-Tab yapıp "bitti"
  > de, yeri ve grubu söyle.
  >
  > Önceki çekimlerde dört kişilik bir grubun seni kuşatmaya başladığı iki yer var, ikisi de Freeside'ın
  > yakınında: New Vegas Medical Clinic'in kapısının önü (Freeside'ın kuzey kapısından yaklaşık 170 metre
  > doğuda), ve kliniğin yaklaşık 220 metre kuzeydoğusunda, Fields' Shack'in yaklaşık 120 metre batısındaki açık
  > arazi (orada Fiend'ler vardı). Bunlardan birine ya da bildiğin başka bir yere gidebilirsin; seçim senin.
  > Uygun bir yer bulamazsan bunu söyle; o zaman bu bölümü bırakırız.

  On "bitti": as in "Free play". Then `grep -E "returns|rival message|rival line|is dead|got away" "$G/NVCombat.log"
  | tail -10` into `takes.md` with the takes of the walk. A "returns" line: that take is noted in `takes.md` as a
  G14 candidate; step 3 judges whether it replaces take26 (the plan's Decided 7). Arca finds no place: block B
  stops and the report says so (G08 and G10 then fall back to take27, the plan's Decided 10); go to 3.10.
- 3.7. Block B, the must fights, in this order, each a take of its own: G08 `Squad.bEnable=0 Squad.bFlank=1`;
  G10 `Squad.bEnable=1 Squad.bFlank=1`. For each:
  1. `python tools/nvc_ini.py --mo2 "$M" set <the two keys>`, then `python tools/nvc_ini.py --mo2 "$M" show
     Squad` shows them.
  2. `rm -f "$D/STOP"`; in the background `python tools/capture_clip.py rec "$D/takeNN" 600 --exe FalloutNV.exe
     --stop-file "$D/STOP"`.
  3. Arca:

     > Oyuna dön. Bip gelince konsolda `load S01gang` yaz. Yükleme bitince düşmanların göreceği bir yere yürü ve
     > orada 60 saniye kıpırdamadan dur: ateş etme, saklanma, sadece dur. Sonra savaşı sonuna kadar oyna. Bitince
     > Alt-Tab yapıp "bitti" de ve 60 saniye dolmadan öldüysen söyle. Ölürsen aynı çekimde hemen `load S01gang`
     > yazıp baştan al.

  4. On "bitti": `touch "$D/STOP"`, wait for "recording stopped", `check`.
  5. `F="$D/fights/takeNN"; mkdir -p "$F" && cp -p "$G/NVCombat.log" "$G/NVCombat_squad.csv" "$F/"`; then
     `grep "state reset (game loaded)" "$F/NVCombat.log" | tail -1` gives the load's time t (the number in the
     brackets); `uv run tools/wc_f3_squad.py "$F/NVCombat_squad.csv" --out "$F" --from <t> --log "$F/NVCombat.log"`.
     Into `takes.md`: the shot ID, the strategies the summary lists for the group, the flank notices, Arca's words.
  - Deaths: when Arca has died twice inside the 60 s, counted over all fights of block B, every fight of block B
    is taken again from G08 on, each with `tgm` typed after `load S01gang` (the console answers "God Mode ->
    On"; if it says Off, `tgm` once more). The report says so; the fact sheet will call the fights a test.
  - Stop rule of a fight: Arca's "bitti", or the recorder's end at 600 s.
- 3.8. Arca is asked once:

  > İki zorunlu kavga tamam. İki isteğe bağlı çekim daha var, her biri aynı kayıttan yaklaşık 5 dakika: aynı
  > kavga bir ayar farkıyla, bir de kavgayı yukarıdan izleme denemesi. Çekelim mi, yoksa burada bitirelim mi?

  If yes, both, in this order:
  - G09 `Squad.bEnable=1 Squad.bFlank=0`, as 3.7 items 1 to 5 (the deaths rule of 3.7 counts it too).
  - The free camera, with G10's keys (`Squad.bEnable=1 Squad.bFlank=1`, set and shown as 3.7 item 1), recorded
    like a fight (3.7 items 2, 4 and 5). Arca:

    > Bir kez daha `load S01gang`. Sonra konsolda `tgm` yaz (ölmezsin, çünkü bu sırada savaşamayacaksın). Görüş
    > alanlarına yürü ve dur. "They are moving to flank you." yazısı çıkınca ya da 30 saniye sonra konsolda `tfc`
    > yaz: kamera serbest kalır. Kamerayı yukarı kaldır ve savaşı yukarıdan 30 saniye izle. Sonra `tfc` ve `tgm`
    > yazıp savaşı bitir. Kamera karakterden ayrılmazsa boş ver, savaşı bitir.

    No free view: written in `takes.md`, and G10's track picture (D07) is the view from above.

  If no: G09 is covered by the squad log's line with the engine's value (the plan's "else").
- 3.9. `python tools/nvc_ini.py --mo2 "$M" set Squad.bEnable=1 Squad.bFlank=1`. Report lines (they stop nothing
  now; step 3 of the plan judges them): G10's summary with no strategy "flank" for the group; G08's with any
  strategy other than "none".
- 3.10. Arca may play on; nothing more is recorded (free play is closed, the plan's Decided 4). Arca quits the game
  from the pause menu. E1 to E3 with `<j>` 1, then S1 to S6.

## Sitting 4, only on Arca's word: the fault (block D, G21 and G20's log)

Not scheduled (the plan's Decided 11): run only when Arca asks for it, after sitting 3 (it loads `S01cam`).
At most four starts with the fix off, then one with it on. No save is made in this sitting until its last start.

- 4.1. B1 to B8.
- 4.2. The key:
  `python -c "import sys,pathlib; p=pathlib.Path(sys.argv[1]); b=p.read_bytes(); assert b.count(b'bFixEmptyTest=1')==1; p.write_bytes(b.replace(b'bFixEmptyTest=1', b'bFixEmptyTest=0')); print('bFixEmptyTest=0 written')" "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini"`;
  `grep bFixEmptyTest "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini"` prints the comment line
  and the key line `bFixEmptyTest=0`.
- 4.3. Starts `<j>` = 1 to 4. Arca:

  > Oyunu MO2'den aç (ilk açılışta Radyo ve Müzik'i 0 yap). Ana menüye gelince hiçbir şeye basmadan Alt-Tab yap
  > ve "menüde" de. Bu açılışta oyunun bilinen hatasını açık bıraktım: bazen karakterin animasyon listesi eksik
  > yükleniyor ve silah çekilmiyor. Her açılışta olmuyor; en çok dört kez deneyeceğiz.

  On "menüde": `grep -F -e 'fix written' -e 'found Characters\_Male\IdleAnims' -e 'found Characters\_1stPerson\IdleAnims' "$G/MUAnimList.log"`.
  Expected: no "fix written" line, one "found Characters\_Male\IdleAnims <n>" line.
  - n = 1317 (whole): "Bu açılışta liste tam, hata çıkmaz. Ana menüden oyundan çık." Then E1 to E3, next start.
  - n under 1317 (short): `rm -f "$D/STOP"`; in the background
    `python tools/capture_clip.py rec "$D/takeNN" 120 --exe FalloutNV.exe --stop-file "$D/STOP"`. Arca:

    > Liste bu sefer eksik. Oyuna dön; bip gelince Yükle menüsünden S01cam kaydını yükle. Yükleme bitince 20
    > saniye boyunca silah çekme tuşuna beş kez kadar bas. Sonra Alt-Tab yapıp "bitti" de ve silahın çıkıp
    > çıkmadığını söyle. Sonra oyuna dönüp duraklatma menüsünden kaydetmeden çık.

    On "bitti": `touch "$D/STOP"`, `check`; after Arca's exit E1 to E3 and
    `grep -F 'load 1 Characters\_Male\IdleAnims' "$D/logs/sit4-start<j>/MUAnimList.log"`. Into `takes.md`: n at the
    menu, n after the load, and whether the weapon came out (G21).
  - The block ends at the first start whose weapon did not come out, or after the fourth start.
- 4.4. Put the key back: `cp -p "$D/ini/sit4/MUAnimList.ini" "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini" && sha256sum "$M/mods/[NoDelete] MU Modern Settings/NVSE/Plugins/MUAnimList.ini"`:
  `73e6df216a1d8681...`.
- 4.5. One more start (G20's log). Arca:

  > Düzeltmeyi geri açtım. Oyunu bir kez daha aç; ana menüde Alt-Tab yapıp "menüde" de. Sonra S01cam'i yükle,
  > yükleme bitince yine Alt-Tab yapıp "hazır" de.

  At the menu, the grep of 4.3: "fix written postpostload ...", "found Characters\_Male\IdleAnims 1317",
  "found Characters\_1stPerson\IdleAnims 512". After the load:
  `grep -F -e 'load 1 Characters\_Male\IdleAnims' -e 'load 1 Characters\_1stPerson\IdleAnims' "$G/MUAnimList.log"`:
  1317 and 512. Another number: stop and report. Then Arca is asked whether to go on with free play in this
  start; if not, Arca quits. E1 to E3; S1 to S6.

## Sitting 5, only on Arca's word: Mafia: Definitive Edition (G19)

Not scheduled (the plan's Decided 11): run only when Arca asks for it. New Vegas closed. Mafia's settings are Mafia's own and are not put back.

- 5.1. Arca:

  > Mafia: Definitive Edition'ı aç. Ayarlar: pencere modu, 1600x900, pencere çerçevesi açık; Field of View 65;
  > VSync açık; müzik sesi 0. Ekran 60 Hz olsun, NVIDIA göstergesi kapalı (Alt+R). Free Ride'a gir, arabadan in ve
  > uzun bir görüşü olan açık bir caddede dur; tabanca kılıfta. Sonra Alt-Tab yapıp "hazır" de.

- 5.2. `rm -f "$D/STOP"`; in the background
  `python tools/capture_clip.py rec "$D/takeNN" 120 --stop-file "$D/STOP"` (the recorder's default game is Mafia).
  Arca:

  > Oyuna dön; bip gelince 2 saniye dur. Fareyle kamerayı yavaşça bir tam tur sola çevir (yaklaşık 4 saniye),
  > sonra bir tam tur sağa. Sonra tabancayı çek (1 tuşu) ve beş kez: sağ tuşu 2 saniye basılı tut, bırak, 2 saniye
  > bekle. Ateş etme. Sonra Alt-Tab yapıp "bitti" de.

- 5.3. `touch "$D/STOP"`; `check`: 1600x900, 60/1. No `WARNING` line in the recorder's output. Measuring is step 3's.

## Free play (the record of sittings 1 and 2; its loop records sitting 3's walk)

Free play is closed (the plan's Decided 4). The loop below still records the walk of item 3.6, where Arca is shown
3.6's text, not this section's. The Turkish texts here were shown in sittings 1 and 2; this list came first:

> **Serbest oyunda (hazırlık yok, oynarken yaptıkların):**
> - Üç ayrı yerde, kameraya dokunmadan en az 10 saniye yürü ya da koş.
> - Bir çatışmayı ilk görüşten son atışa kadar hiç menü açmadan oyna; ilk atıştan önce nişanı bir saniye tut.
> - Bir kere gizlice yaklaş ve bir siperin arkasından nişan al; gizlilik göstergesi ekranda dursun.
> - Açık alanda üç ya da daha fazla insan düşman görürsen ve güvenliyse bir dakika yerinden ayrılma; onlara seni
>   kuşatacak zaman ver.
> - Biri kaçarsa bırak gitsin.
> - Daha önce kaçan bir düşman adıyla geri gelirse ilk atıştan önce gelip konuşmasına izin ver.
>
> Anları işaretlemen gerekmiyor: kuşatma uyarılarını, kaçışları ve geri dönüşleri sonradan oyunun günlüğünden
> ben bulurum. Çekimler arasında günlüğün bilemeyeceğini söyle: güzel görünen bir çatışma, saklamaya değer bir
> görüntü.

`[Squad] bLog` and `[Rival] bLog` are 1 from B6. `rm -f "$D/STOP"`, then in the background (NN as always):

```bash
n=NN; while [ ! -f "$D/STOP" ]; do f=$(printf "%s/take%02d" "$D" "$n"); python tools/capture_clip.py rec "$f" 900 --exe FalloutNV.exe --stop-file "$D/STOP" --wait 60 || break; n=$((n+1)); done
```

> Şimdi serbest oyun: istediğin kadar oyna, kayıt 15 dakikalık parçalar halinde kendiliğinden sürüyor (her parça
> başında bir bip, sonunda iki bip). Baştaki "serbest oyunda" listesini aklında tut. Bitirmek istediğinde Alt-Tab
> yapıp "bitti" de.

On "bitti": `touch "$D/STOP"`, wait for the last "recording stopped", `check` for each take of the loop. A take
whose recorder ended because the game was not in front after 60 s ends the loop; it is noted, not an error.

## The shot list in this order

The plan's shot list as of 2026-12-19, with where each shot comes from.

| ID | Where | Notes |
|---|---|---|
| G01, G02 | out | the game's own camera beside the mod's is cam1's first change (G03) |
| G03 | sitting 3, item 3.4, part cam1 (two takes if 3.5 repeats a part) | the time of each change in `$D/cues.txt` |
| G04 | sitting 3, item 3.4, part cam2 | the FOV in `$D/cam2-fov.*` |
| G06, G07 | out | |
| G08, G10 | sitting 3, item 3.7, one take each | tracks and summaries in `$D/fights/`; else take27 |
| G09 | sitting 3, item 3.8, on Arca's word | else the squad log's line |
| G11 | covered: take27 03:05 | alternates take26 09:45, take05 04:43 |
| G12 | in the logs; step 3 of the plan, item 4, decides | want |
| G13 | covered: take27 00:39 | alternates take05 07:39, take07 14:20 |
| G14 | covered: take26 06:20 to 06:40 | a return seen in sitting 3's walk (item 3.6) may replace it; step 3 judges |
| G16 | `$D/logs/sit2-start1/NVCombat.log` | V, recorded by Arca in the studio |
| G17 | none here | V, commands on the recording day |
| G18 | travel on film (take05, take07, take13, take27 and others), sitting 3's walk | step 3 of the plan picks the clean fight |
| G19 | sitting 5, only on Arca's word | else D03 alone |
| G20 | `MUAnimList.log` in the three starts of `$D/logs` | V |
| G21 | sitting 4, item 4.3, only on Arca's word | else the note's numbers alone |

Sitting 4 comes after sitting 3 (it loads `S01cam`), and sitting 4's starts are never in the same game start as
another block.

## Check (the plan's step 1)

- Every must shot of the plan's shot list has a take or a take on film: G03 and G04 (the camera take), G08 and
  G10 (block B, else take27), G11, G14 and G16 to G18 (on film or V), G20 (the logs). G09 has its item on Arca's
  word; G19 and G21 have their sittings, only on Arca's word.
- Every take has a stop rule and its Turkish sentences.
- The light lane's choices are fixed: the INI values, the save to load, the next take number, the part a repeated
  camera take starts from, the one file `verify` may name. The choices left to Arca are play: the target, the
  place of the fights, food and water, whether to play on, and the optional takes of 3.8.
