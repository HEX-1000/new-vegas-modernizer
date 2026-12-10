# Feature 3 downloads (movement survey)

Source: the Nexus pages as read on 2026-11-24 through the signed-in browser
(`MODLOG.md`, Log entry "Feature 3, step 1 item 1: the mod pages"). Each
line: Nexus page, then the exact file(s) to take from its Files tab ("Main" =
Main Files, "Optional" = Optional Files). Nothing here is installed yet; step 2
of "Feature 3" installs them, all disabled, under a new MO2 separator "Movement
survey" above "Camera survey".

All 15 files of parts F and G are taken (decided 2026-11-24, `MODLOG.md`,
"Decisions before step 2"). The user moved the downloads to the light lane on
the same day: the session takes them through the signed-in Brave with Claude in
Chrome. Free Nexus account: each file needs "Slow download" after the download
button. Tick a box when all files of its line are in MO2's downloads folder.

## How the session downloads

Done 2026-11-24 for all 15 files (light lane, `MODLOG.md` Log). What worked:
open `https://www.nexusmods.com/newvegas/mods/<mod>?tab=files&file_id=<id>`
(that URL is the "Slow download" page itself; the ids are the `data-id` of
the `dt[data-name]` rows on the Files tab), click "Slow download" once (a
script click in the page is enough), wait for the file. Brave saves without a
"Save as" window to `D:\Modding\FNV\_downloads\manual\`, not to
`D:\Downloads`. The second file from the site needed the user to allow
"download multiple files" once in Brave; a second click while that prompt
waits gives a duplicate. Files uploaded in 2026 by the new Nexus uploader are
named `<file name> <mod number> <version> <date> <code>.<ext>` (spaces, no
dashes), e.g. `Main 1.2 99587 ...`. The list below is the plan as written
before.

1. First choice, "Manual download": on the Files tab, the file's "Manual
   download" button, then "Download" if a box lists requirements, then "Slow
   download". The file lands in the folder Brave saves to. Move it to
   `D:\Modding\FNV\MO2\downloads\` (136 files are there today; the names have
   the form `<name>-<mod number>-<version>-<time>.<ext>`). Before moving,
   compare the size with the one the Files tab states and check that the name
   holds the mod number.
2. If Brave opens a "Save as" window for each file, or blocks the second file
   of a page: ask the user to switch that off in Brave's download settings,
   or to click that one window. A window outside the page is not reachable
   from the extension.
3. Second choice, "Mod Manager Download" with MO2 open, as in part B of
   `baseline-downloads.md`: Brave then asks whether to open the handler, which
   is also a window outside the page; the user clicks it.
4. The session never types or reads credentials. A login form: stop and ask
   the user. Only "Slow download"; nothing that costs money.
5. One file at a time; wait until it is complete (no `.crdownload` beside it)
   before the next.

Everything these mods require is already in `lab` at a new enough version
(xNVSE 6.4.9, JIP LN 57.30, JohnnyGuitar 5.28, kNVSE 37, ShowOff 1.84, UIO 2.30,
Stewie's Tweaks 10.05), except NV Compatibility Skeleton (F3 below).

## F. The candidates of step 2

- [x] F1 Enhanced Animations - 3rd Person Movement (Wombat): https://www.nexusmods.com/newvegas/mods/95967?tab=files
  Main: Enhanced Animations - 3rd Person Movement (1.03a); Optional: Patch - 360 Movement (1.02)
  Files: `Enhanced Animations - 3rd Person Movement-95967-1-03a-1770701133.7z`, `Patch - 360 Movement-95967-1-02-1770265627.7z`
- [x] F2 360 Movement: https://www.nexusmods.com/newvegas/mods/71940?tab=files
  Main: 360 Movement (1.2). File: `360 Movement-71940-1-2-1619527056.zip`
- [x] F3 NV Compatibility Skeleton (required by F2): https://www.nexusmods.com/newvegas/mods/68776?tab=files
  Main: NVCS Installer (13). File: `NVCS Installer-68776-13-1675087064.zip`
- [x] F4 Modern AAA Turn In Place (xNVSE): https://www.nexusmods.com/newvegas/mods/99587?tab=files
  Main: Main 1.2. File: `Main 1.2 99587 1.2 2026-09-27T23-35Z 4xqNIPEc.zip`
- [x] F5 Momentum - Movement Inertia: https://www.nexusmods.com/newvegas/mods/93957?tab=files
  Main: Momentum (ESPless) (1.2.0). File: `Momentum (ESPless)-93957-1-2-0-1771586686.zip`
- [x] F6 True Movement: https://www.nexusmods.com/newvegas/mods/88804?tab=files
  Main: True Movement (1.51). File: `True Movement-88804-1-51-1727352270.zip`
- [x] F7 Enhanced Movement: https://www.nexusmods.com/newvegas/mods/85459?tab=files
  Main: Enhanced Movement (1.43); Main: Enhanced Movement INI (1.41)
  Files: `Enhanced Movement-85459-1-43-1769554260.7z`, `Enhanced Movement INI-85459-1-41-1766398888.7z`
- [x] F8 Dramatic Inertia - 3rd Person Movement Overhaul: https://www.nexusmods.com/newvegas/mods/82035?tab=files
  Main: Dramatic Inertia - 3rd Person Movement Overhaul (1.6). Not the "Custom Grips Compatible" file.
  File: `Dramatic Inertia - 3rd Person Movement Overhaul-82035-1-6-1720381638.zip`
- [x] F9 JAM - Just Assorted Mods: https://www.nexusmods.com/newvegas/mods/66666?tab=files
  Main: Just Assorted Mods (4.6). File: `Just Assorted Mods-66666-4-6-1717763151.7z`

## G. Named by the pages, added to step 2 on 2026-11-24

Decided by the heavy lane (`MODLOG.md`, "Decisions before step 2"): G1 and G3
are configurations of step 2 (`diamove`, `wea-diamove`, `physics`). G2 is a
reserve: downloaded and installed disabled, used only if `diamove` fails.

- [x] G1 DiaMoveNVSE Patched (recommended on F1's page): https://www.nexusmods.com/newvegas/mods/78534?tab=files
  Main: DiaMoveNVSE Patched (1.0.1). File: `DiaMoveNVSE Patched-78534-1-0-1-1664963575.7z`
- [x] G2 Diagonal movement (optional on F2's page; reserve): https://www.nexusmods.com/newvegas/mods/64333?tab=files
  Main: Diagonal Movement 0.6b. File: `Diagonal Movement 0.6b-64333-0-6b-1655024628.zip`
- [x] G3 Player Physics (named by users on F5's page): https://www.nexusmods.com/newvegas/mods/99081?tab=files
  Main: Player Physics (1.0.3); Main: PlayerPhysics INI (1.0.3)
  Files: `Player Physics 99081 1.0.3 2026-08-20T19-49Z MJeSdrQB.7z`, `PlayerPhysics INI 99081 1.0.3 2026-08-20T19-50Z pHjneZ2v.7z`

Not needed for step 2: MCM Extender (93642). It only gives Enhanced Movement,
Momentum and Player Physics their in-game menus; step 2 runs every mod at its
defaults and sets what it must in the INI files.

## Where each goes in MO2

Under the separator "Movement survey", in this order from top to bottom of
MO2's list (a later mod wins file conflicts), all disabled after installing:

1. Diagonal Movement (G2)
2. 360 Movement (F2)
3. Dramatic Inertia (F8)
4. Enhanced Animations - 3rd Person Movement (F1)
5. Enhanced Animations - Patch - 360 Movement (F1, optional file, its own MO2 mod)
6. True Movement (F6)
7. Enhanced Movement (F7)
8. Enhanced Movement INI (F7, its own MO2 mod)
9. Just Assorted Mods (F9)
10. Momentum (F5)
11. Modern AAA Turn In Place (F4)
12. DiaMoveNVSE Patched (G1)
13. Player Physics, then PlayerPhysics INI (G3)
14. NV Compatibility Skeleton (F3), last: its page and F2's page say its
    skeleton must win over every other skeleton.

Reasons for the order, from the pages: F1 loads after 3rd Person Animation
Fixpack (already above, under "Minor Fixes"); with F2, F1 loads after F2 and the
patch after both; F6's description says to load before F7. Plugins (.esp) keep
the order MO2 gives them. `360Movement - diagonal movement patch.esp` is not
installed: step 2 does not choose that option in 360 Movement's installer.
