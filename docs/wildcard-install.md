# Fallout Wild Card: install plan

Decided 2026-11-26, heavy lane, with the user. Replace this file when the plan changes; do not append.
It is carried out by a light-lane session together with the user. Nothing here is started yet.
Sources: the list's Nexus page (85177, read whole through the user's signed-in browser), Wabbajack's own
records for the list (`wabbajack-tools/mod-lists`: `repositories.json`, the author's `modlists.json`, the
status report of 2026-11-25), mod.pub and The Best of Times for Tale of Two Wastelands, this PC.

## Decisions

1. The list is **FNV Wild Card 5.8** (Wabbajack name "FNV Wild Card", machine URL `WildCardFNV/FNVWildCard`).
   The user chose it on 2026-11-26 knowing that it holds no Fallout 3 and no Tale of Two Wastelands.
2. **Wild Card TTW is not installed.** It is a second list of the same author: version 5.0 of 2024-05-27,
   called "work in progress", 826 archives. Tale of Two Wastelands would be installed by hand and the page no
   longer says how; the list was made for TTW 3.3 and mod.pub offers only 3.4.0 today. TTW stays a later
   step: a current TTW list (Begin Again 6.1.0 of 2026-05-02 is made for TTW 3.4) or a later Wild Card. The
   user owns Fallout 3 GOTY on Steam.
3. **Profile: Wild Card, performance variant (no NVR)**, changed 2026-11-26 by the user. Before: Modern casual.
   Reason: the list's own FAQ (Iro's PDF, Q7 and Q9) says Modern is broken in the newest patch ("only the
   hardcore version is playable", "I recommend Wildcard or Vanilla Plus"), and users crash in Modern even with
   `oxtoolkit` disabled; the performance profiles hold no NVR, which suits the RTX 3050 (users report 15 to 30
   fps with NVR on a 3050). Step D12 is therefore the Wild Card performance profile, with no `oxtoolkit` step.
   NVR 4.2.1 is still installed (step D7) for later. All profiles (Classic, Modern, Dust, Wild Card, Vanilla
   Plus, Dev) come with the one install; each needs its own save.
4. **Where.** The list, its downloads and Wabbajack go on C: (NVMe), with the paths the guide writes:
   `C:\Modlists\FNV Wild Card`, `C:\Modlists\FNV Wild Card\downloads`, `C:\Modlists\Wabbajack`. The game that
   runs is the list's own copy, `[NoDelete] Stock New Vegas` inside the list's folder, so it runs from C: as
   the user wants. Steam's New Vegas stays in the Steam library on D:; it is only the clean source.
5. **`lab` is kept**, by the guide's own back-up-and-restore: the present game folder (4GB-patched, with xNVSE)
   is moved aside before the clean install and moved back at the end. No path in `lab`, in its MO2 or in
   `tools/` changes. The plugin's source is in this repository in any case.
6. **Fallout 3 is not installed for this.** The page lists it as required, but none of the list's 1,395
   sources is a Fallout 3 file (status report). If Wabbajack asks for it, install it then.
7. **Downloads are made by Wabbajack**: by themselves with Nexus premium, or by the user's click on each of
   1,382 Nexus files without it. They are not clicked by an agent. Reasons: Wabbajack shows those pages in
   its own window, where the browser extension cannot act (Claude's knowledge of Wabbajack, not checked
   today); and automatic downloading is what Nexus sells as premium, so an agent clicking through for a free
   account works around that limit and puts the user's account at risk. A tool's README found on 2026-11-26
   says Nexus's terms forbid automated download programs; the terms themselves were not read. The user said
   they click by hand if the agent cannot.
8. **The guide is followed as written** and in its order. No mod is added, removed or changed until the list
   runs. Nothing of this project (NVCombat) goes into the list in this piece of work.

## What the list is (facts)

| | FNV Wild Card | Wild Card TTW |
|---|---|---|
| Version, last update | 5.8, 2025-05-30 | 5.0, 2024-05-27 |
| Sources | 1,395: 1,382 Nexus, 4 HTTP, 1 ModDB (a click), 1 Google Drive, 7 files of New Vegas itself | 826: 825 Nexus, 1 HTTP; no TTW among them |
| Size | 42.0 GB downloads, 68.9 GB installed, 2.5 GB list file | 22.2 GB, 52.8 GB |
| Wabbajack, 2026-11-25 | Available, 0 failed, not forced down | Available, 0 failed |

- The Nexus page shows version 6.5 and names Fallout 3; Wabbajack has 5.8. The page may describe a version
  that is not out. Where a step does not match what is on screen, stop.
- The page: minimum GTX 1070 8 GB, 16 GB RAM in two modules, SSD, 149 GB free with the game. No support from
  the author once a mod or INI is changed. The Posts and Bugs tabs of the page are empty; support is on the
  author's Discord, which was not read (the invite did not open in the browser).
- The user's account downloaded the list's 5.6 INI files on 2026-01-21, so the attempt of that month was this
  list, not the TTW one. What failed then is not known.
- This PC: i3-12100F, 16 GB (2 x 8), RTX 3050 8 GB (driver 621.40), Windows 11 Pro. C: NVMe, 315 GB free.
  D: SATA SSD, 68 GB free. Steam is at `D:\Programs\Steam` (`C:\Program Files\Steam` is a junction to it).
  New Vegas: `D:\Programs\Steam\steamapps\common\Fallout New Vegas`, 9.4 GB; `lab`: `D:\Modding\FNV\MO2`, 12 GB,
  saves and INIs inside its profile.

## Space on C: (315 GB free)

| | GB |
|---|---|
| Downloads (can be deleted after the install; an update fetches them again) | 42 |
| Installed list | 69 |
| The list's copy of the game, and its BSAs unpacked by the guide's tool (Claude's estimate for the second) | 10 + up to 10 |
| The list file and Wabbajack | 3 |
| Total | about 135 |

D: needs 10 GB for the clean New Vegas while the `lab` copy is set aside (it has 68).

## Open, and what would stop the install

- New Vegas Reloaded: the guide wants nightly build 4.2.1 of 2025-04-28 from that project's Discord, and says
  the list crashes at start without NVR. Whether that build is still there is not known. It is checked before
  anything is downloaded (step A3).
- The list has had no update for 18 months. Its sources all answer today; that says the download works, not
  that the game runs.
- The RTX 3050 is at the stated minimum. If the frame rate is low, the page's answer is its performance mods
  ("PM" in MO2) and lower settings; ask before changing anything else.
- Importing the list's NVIDIA profile (step D10) changes the driver's settings for New Vegas, which `lab` also
  uses. The 60 fps limit of `lab` is checked again when `lab` is next used.

## Who does what

- USER, by hand: every sign-in (Steam, Nexus, Discord), every purchase, Steam's uninstall and install, Windows
  Security settings, installers that ask for administrator rights, the clicks inside Wabbajack and MO2.
- AGENT (the light-lane session): reads and checks state, moves and copies folders after the user's go-ahead,
  watches logs and free space, writes the Log. It asks before every download and before running any program.
  It never types a password, never changes a security setting, never clicks a Nexus download.
- A check that fails, or a screen that differs from the step: stop, write what was seen, ask. No substitute
  files, no other versions, no guesses.

## Steps

### A. Before anything is downloaded or changed

- A1 AGENT. Game and MO2 not running. Free space: C: at least 150 GB, D: at least 12 GB. Write both down.
- A2 AGENT. Read `reports/modListSummary.json` of `wabbajack-tools/mod-lists` again: "FNV Wild Card" must show
  0 failed; the author's `modlists.json` must still say 5.8. Otherwise stop: this plan is for 5.8.
- A3 USER. New Vegas Reloaded's Discord (invite on the list's page, "New Vegas Reloaded Discord Server"):
  category DEVELOPMENT, channel Nightly Builds, build 4.2.1 released 4/28/2025. Download it and keep the
  archive. If it is not there: stop, ask on the Wild Card Discord which build to take.
- A4 USER, optional but cheap: the Wild Card Discord (link "discord" on the page): read the newest announcements
  for anything about 5.8 not working or about a new version. Tell the agent what it says.
- A5 USER. Nexus: premium for the time of the install, or clicking by hand (decision 7).
- A6 AGENT checks, USER installs what is missing, from the page's own links, then restarts the PC: Visual C++
  runtimes (the all-in-one package, `install_all.bat` as administrator), DirectX runtime of June 2010, .NET
  Framework 4.8, 7-Zip.
- A7 AGENT. Create `C:\Modlists\Wabbajack` and `C:\Modlists\FNV Wild Card\downloads`.
- A8 USER. Windows Security: add both `C:\Modlists` folders as exclusions; under App & browser control,
  Exploit protection settings, "Force randomization for images (Mandatory ASLR)" is "Use default (Off)".

### B. Clean New Vegas (changed 2026-11-26: `lab` is not kept)

- B1 DONE 2026-11-26 (the user's decision, replaces "set `lab` aside"). The user uninstalled FNV and the
  reference games (Mafia: DE, GTA IV, Shadow of Mordor, Black Mesa) from Steam; the agent deleted their
  leftovers, `D:\Modding\FNV` (the `lab` MO2, staging, downloads) and the saved settings, after backing up the
  small non-reproducible files to `D:\Projects\NVCombat-archive\`. Counter-Strike 2 and Fallout 3's Steam
  data were left alone. D: has 236 GB free, C: 314 GB. Decision 5 (keep `lab`) no longer holds, and step E1
  and E2 have nothing to restore.
- B2 DONE (FNV is gone from Steam; no `appmanifest_22380.acf`, `common\` holds no FNV folder).
- B3 USER. Steam: install Fallout: New Vegas (English) into the D: library. Do not start it yet.
- B4 AGENT. The install is clean: `FalloutNV.exe` has 16,549,704 bytes and the SHA-256 recorded in `MODLOG.md`
  ("`FalloutNV.exe` before the 4GB Patcher"); no `nvse_*`, `FNVpatch.exe` or `FalloutNV_backup.exe`; the four
  DLC masters and `FalloutNV.esm` are in `Data`.

### C. Wabbajack

- C1 USER. Download Wabbajack from wabbajack.org into `C:\Modlists\Wabbajack`, rename it "Wabbajack
  Launcher.exe", run it once, close it. Always start it from that file.
- C2 USER. Wabbajack, Settings: log into Nexus.
- C3 USER. Browse lists, tick the non-featured lists, search "FNV Wild Card", check that it says 5.8, Download &
  Install. Installation Location `C:\Modlists\FNV Wild Card`; the download location fills itself. Install;
  accept the Nexus request.
- C4 USER. Without premium, click each download as Wabbajack shows it. The ModDB file and perhaps the Google
  Drive file want a click in any case. On an error: close Wabbajack, open it, same settings; on a second
  error Retry. It goes on where it stopped.
- C5 AGENT, while it runs, reading only: free space on C:, Wabbajack's log for failed archives.
- C6. Done when Wabbajack shows "Finished Installing FNV Wild Card". Close it, no desktop shortcut. Do not
  open Mod Organizer yet. An archive that cannot be fetched after the retries: stop and write its name.

### D. After Wabbajack, in the guide's order

- D1 AGENT. Copy everything from the clean Steam folder into the list's `[NoDelete] Stock New Vegas` folder
  (use the folder as it is named on disk). Check the count.
- D2 USER. Start Fallout: New Vegas from Steam once: "Detecting Video Hardware", OK, close the launcher.
- D3 USER. Run `ModOrganizer.exe` in `C:\Modlists\FNV Wild Card`: `FalloutNV_lang.esp` found, Yes; tutorial, No;
  nxm links, Yes.
- D4 USER. In MO2's program list choose "Configuring Game Settings", Run, Options: Ultra preset, Windowed off,
  1920 x 1080, OK, close the launcher. Close MO2.
- D5 USER. `Modding tools\FNV BSA Decompressor.exe`: both paths point into the Stock folder; Decompress; close.
- D6 USER. `FNVpatch.exe` in the Stock folder: "FalloutNV.exe patched!". AGENT checks `FalloutNV_backup.exe` is there.
- D7 USER. MO2, "Install Mod from Archive": the NVR archive of A3 (now at
  `C:\Modlists\_manual\nvr-4.2.1\NVR 4.2.1.7z`, SHA-256 3CAE46FD...18438870), named
  `[NM] [NoDelete] - New Vegas Reloaded (NVR)`, Replace.
- D8 USER. A user environment variable `DXVK_STATE_CACHE` with the value `disable`. AGENT deletes a DXVK state
  cache under Steam's `shadercache\22380` if one exists (the page writes 2490). Restart the PC.
- D9 USER. RivaTuner Statistics Server: add the Stock folder's `FalloutNV.exe`, detection level Low, limit
  59.95, Setup: passive waiting on, limiter "front edge sync". Leave it running in the tray.
- D10 USER. Nvidia Profile Inspector: import `Modding tools\Fallout - New Vegas.nip`, Apply. NVIDIA overlay off.
- D11 USER. ReShade 5.9.2 setup: the Stock folder's `FalloutNV.exe`, Vulkan, preset `Rose.ini` from the Stock
  folder. `reshade-shaders` must end up in the Stock folder.
- D12 USER. MO2: pick the Wild Card profile, performance variant (decision 3). No `oxtoolkit` step (that was for
  Modern). Check that "Managed Game" in MO2's settings points to the `[NoDelete] Stock New Vegas` folder, not
  to a Steam path (FAQ Q6).
- D13 USER. Program "FNV Wild Card", Run. A prompt about read-only INI files: "Clear the Read Only Flag". If the
  game's launcher shows instead, repeat D4.
- D14 USER plays, AGENT reads. The list's own main menu shows; a new game starts; ten minutes with a fight and
  a door. Then: the Stock folder's `Crash Logs`, and the frame rate the user saw. Write both into the Log.

### E. Close (no `lab` to bring back)

- E1, E2: dropped (the `lab` was deleted, see B1).
- E3 AGENT. A Log entry in `MODLOG.md`: versions, sizes, what was skipped, every stop, and `NOTES.md` updated.

## After the install

The user plays the list and says how to go on. If the project's plugin is to run in it, that is a heavy-lane
session: the list holds Enhanced Movement and Advanced 3rd Person Camera, which touch what NVCombat owns.
