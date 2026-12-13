# Our work inside FNV Wild Card: port plan

Decided 2026-11-26, heavy lane, with the user. Changed the same day after S0 and S1: decisions 8 to 11, the
facts those two steps found, S3's first item. Changed again that evening after S2 and the user's verdict on
it: decisions 4 and 8, new decisions 12 to 14, new steps S2b and S3b; then, on the user's questions, decisions
15 (crosshair, part of S2b) and 16 (the NVR profiles, step S7). Changed late that night when version 8 was
built: decisions 8 and 13, the stop rule's frame-time paragraph, step S3b, "Open". Changed 2026-11-27 (heavy
lane) after S3b: decision 13 (the swap is off), the stop rule's frame-time paragraph, "Open". Changed
2026-11-27 (heavy lane) after S6: decision 6 (M3 is built), the S6 note on power armor; changed 2026-11-28
when plugin version 11 was built: decision 6 (M3 in every third-person state, 360 Movement off), and that night
after the user's play: decision 6 and the M3 row of the table (M3 becomes the everyday setting); the work after the
port (plugin versions 9 and 10, the missing features and their order) is in `docs/feature-plan.md`. Changed
2026-11-29 (heavy lane, with the user's yes): the stop rule, which now holds the crash register and the final
pass. Changed 2026-12-01 (heavy lane): two lines of the crash register and the final pass's heap item (the
copy's default heap is 600 MiB); the same night (light lane, the user's yes): the heap item (800 MiB). Changed
2026-12-07 (heavy lane) when the load crash was closed: decision 5 (ReShade stays at 5.9.2), the saves rule, the
final pass's part on the crash register, the register's 22:19:58 and 00:45:46 lines. Changed the same day (heavy
lane) when the final pass was planned: the paragraph that opens the final pass's parts ("Stop rule") points to
`docs/final-pass.md`. Changed that night (heavy lane) at the final pass's verdict: the same paragraph names the
result, and the register's last column holds each line's result. Replace
this file when the plan changes; do not append.
State: S0, S1, S2, S2b, S3, S3b, S4 and S5 are done (`MODLOG.md`, Log). S3b's Agility rule is judged right; its
shoulder swap is switched off (decision 13). The copy holds NVCombat version 8 with `[Agility]` on and
`iSwapKey = 0`. S4 is done and judged (2026-11-27, way A): the handheld set is on, the Holo Panel is off (it took
the Tab-hold light away), and the copy's `falloutcustom.ini` has `fPipboy1stPersonFOV=47.0` for the closer
device; the light works in the jumpsuit and in T-45d (device in the gauntlet), with and without the helmet
(helmet checked 2026-11-27). Videos:
`reference/wildcard/s4/video/review/S4_review.mp4`, `reference/wildcard/s4/wayA/video/review/S4_wayA.mp4`.
S5 is done and judged (2026-11-27): the three needs settings are 0, the needs read 0 and stay 0 over 25.5 game hours
of waiting, a 20 s sprint and 1.2 game hours in T-45d; the mods that use the settings were read and none breaks
(`MODLOG.md`, "port step S5"; `reference/wildcard/s5/`). The wait menu's 8-hour limit stays (the user's choice).
Open after S5 were the leather glove fault and MO2 sorting two plugins of the copy by itself on some runs
(`MODLOG.md`, S4 way A and S5). Both were read on 2026-11-28: the glove has a cause and a step, built that
night and tested on 2026-11-29: a first-person model, the bare hand, for the leather glove and for 25 other armor
gloves that look the same way, the mod `[NoDelete] MU First Person Left Glove`, on in the copy and kept
there by the user's verdict of 2026-11-29 (`docs/feature-plan.md`, "G1", "The verdict"; the cause, found that morning: nothing is deformed, the game draws
the gloves as their files say, so the mod is a choice of what first person draws, not a repair), and the sorting is the list author's locked plugin order and needs nothing
(`docs/feature-plan.md`, "P2", "In the copy"). S6 played (2026-11-27, evening): two of the user's notes fixed and checked in game (M no longer
takes a ReShade screenshot, End does; the compass shows the quest marker at any distance); the heavy
lane then read the power armor fault, decided M3 and ordered the missing features (`docs/feature-plan.md`;
next: plugin version 9). The play profile is
Hardcore Performance: the user tried NVR on 2026-11-27, saw 20 to 30 fps and dropped it; S7 is dropped. After S6 (the user, 2026-11-27): of NVCombat's features not yet built, the ones we need are added on
top of the list if they do not break it; the heavy lane plans which and in what order from the S6 answers and
`docs/nvcombat-vs-list.md`.
Steps are carried out by light-lane sessions, one step per session, each step judged by the user before the
next one starts.
Inputs: `docs/wildcard-install.md`, `docs/camera-design.md`, `docs/movement-design.md`, `MODLOG.md` ("Handheld Pip-Boy 2500 set", "Pip-Boy clock fault"), `SPEC.md`, and
the list on disk (`C:\Modlists\FNV Wild Card`, read on 2026-11-26). Lines marked (Claude) are choices
without a test and are open to change.

## What the user said (2026-11-26)

- The first 17 minutes of the list: nothing bothered. Our third-person movement, our camera and the
  handheld Pip-Boy "felt more modern" than what the list has.
- All three go into the list: the camera with the aim camera, movement weight with the speeds, the handheld
  Pip-Boy 2500.
- Hunger, thirst and sleep are switched off. The rest of the Hardcore profile (damage, accuracy, radiation,
  loot rarity) stays.
- "If it is going to crash the modlist, we may leave the list alone." Stability of the list outranks every
  item of this plan. See "Stop rule".

## Decisions

1. **Everything happens in a copy of the profile.** The copy is named `[NoDelete] MU Hardcore Performance`
   and is made from `FNV Wild Card - Hardcore - Performance Mode`. The original profile is never edited and
   stays the fallback: the user can play it at any time as the author shipped it.
2. **No file of the list is edited.** Not a mod folder, not an INI inside one, not a profile other than the
   copy. A changed setting is a new MO2 mod whose name starts with `[NoDelete] MU `, enabled only in the
   copy, at the top of the priority order so its file wins. A list mod that has to go is unticked in the
   copy only. This replaces decision 8 of `docs/wildcard-install.md` for the copy; for the original profile
   decision 8 still holds.
3. **The plugin replaces, it is not mixed.** Where NVCombat and a list mod own the same thing, the list mod
   is unticked in the copy and NVCombat runs with the values measured in `lab`. Table: "Per feature".
4. **Order:** S0 copy and baseline, S1 plugin probe, S2 camera, S2b camera at FOV 90 and the crosshair, S3
   movement, S3b speed by Agility, S4 handheld Pip-Boy, S5 needs off, S6 the user plays, S7 the same set in
   an NVR copy (only if the user chooses an NVR profile). One step per light-lane session. A step that fails is switched off again before
   the next one starts, so every step is tested on a setup that is known to run.
5. **xNVSE and the list's core plugins are not updated.** The list has xNVSE 6.3.10, JIP LN 57.30,
   JohnnyGuitar 5.16, kNVSE 37, Stewie's Tweaks 9.70, Enhanced Movement 1.25a, Advanced 3rd Person Camera
   1.02. `lab` had xNVSE 6.4.9, JohnnyGuitar 5.28, Stewie's Tweaks 10.05, Enhanced Movement 1.43, A3PC 2.03.
   Where our work needs the newer version, the work is changed or dropped, not the list. ReShade stays at 5.9.2
   as well (decided 2026-12-07; `docs/feature-plan.md`, F7, "The load crash, closed", item 8): the notice at the
   game's start that offers a newer version is ReShade's own, the list's install names 5.9.2, and its DLL in
   `C:\ProgramData\ReShade` serves both profiles, so an update would change the original profile too. The list
   has no ENB.
6. **M3, the turn toward the direction of travel, is built after all (decided 2026-11-27 after S6), as plugin
   version 11 (version 10 became P1's shot limit).** The list's 360 Movement does the turn for a holstered weapon and for sneaking. The
   plan of 2026-11-27 left it those states and gave M3 the weapon that is out. Changed on 2026-11-28, when
   version 11 was built: M3 acts in every third-person state and the plugins of 360 Movement and Diagonal
   movement go off in the copy, because the change between the two at a draw cannot be made clean
   (`docs/feature-plan.md`, "P2"; `docs/movement-design.md`, "M3"). Tested as versions 11 to 14 and judged in
   the user's play of 2026-11-28: keep it. Version 15 passed its run that night, and M3 is the copy's everyday
   setting since then (`docs/feature-plan.md`, P2, "The everyday setting", "Version 15's run"). **Not ported:** Enhanced Camera (the first-person body): the list ships it switched off
   and marked `[EX]`; it stays off. M4 and M5.
7. **Needs off by game settings, Hardcore mode stays on** (Claude). The engine's Hardcore flag also carries
   ammo weight, healing over time and companion death; switching the flag off (`Hardcore Forever.ini`,
   `bHardcore=0`) would remove those too. Step S5.
8. **Speed by Agility: the list's tweak is off in the copy from S3 on, and NVCombat gets its own rule in
   version 8, step S3b** (Claude; the user's play decides the numbers). Stewie's Tweaks'
   `bAgilityScalesMovementSpeed` is on in the list and was off in `lab`. It writes its own call over the walk
   formula site 0x885B88 after NVCombat has patched it, and its code calls the game's formula directly, so
   NVCombat's walk hook is never reached. With `[Move]` on and the tweak left on, people would keep the
   engine's walk instead of 119, and the run would be 266 times the Agility factor (1 + (Agility - 5) x
   0.025: 239 at Agility 1, 299 at 10). With the tweak off the sites are owned as in `lab`, where every
   value was measured. The user wants speed by Agility, in a more realistic form if that is possible
   (2026-11-26), and left the rule to the heavy lane.
   - The rule (`docs/movement-design.md`, "Agility"), per point of Agility above or below 5: the run speed
     changes by 2.5 %, the list's value, and the sprint with it; the walk does not change; the player's
     start and stop are 6 % quicker or slower. For the player and for people (people: the speed only).
     Why this shape: a walk is a pace a person chooses, so a clumsy and an agile person walk alike; what
     differs is how fast they run and how quickly they start, stop and turn back. The list's tweak scales
     the walk too and has no start or stop to scale.
   - When: after S3, as S3b. S3 then runs on the DLL that was measured in `lab` (version 7), and the rule
     changes the same numbers S3 checks. Between S3 and S3b Agility changes no walk or run speed in the copy.
   - The sprint (decided after S3): the list's Enhanced Movement has its own Agility term, 2 % per point on
     the sprint factor for the player (`bAgilityAffectsSpeed=1`, `iAgilityMultiplier=2`; read from its
     sprint script). S3 measured it: 439.5 at Agility 6 against 431. From S3b on it is 0 in the MU copy of
     `EnhancedMovement.ini`, so one rule sets the sprint: 1.62 times the run at every Agility. Left on, the
     sprint would change by 4.5 % per point where the run changes by 2.5 %. Until S3b it stays as S3 left it.
   - Built as version 8 on 2026-11-26. The times it gives with S3's halved weights are in
     `docs/movement-design.md`, "Agility", and in step S3b.
   - Not chosen: hooking the walk formula again after all plugins have loaded and calling Stewie's function
     from it. That keeps the list's rule unchanged (the walk scaled, no start or stop) and makes NVCombat's
     speeds depend on another plugin's patch.
   - Jump height by Agility is another tweak and stays.
9. **While aiming, the speed is NVCombat's** (Claude). Stewie's `bMovementPenalties` (on in the list, off in
   `lab`) scales the player's speed by direction (backward 65 %, backward diagonals 60 %, sideways and
   forward diagonals 90 %) and while aiming (70 %, melee 60 %). `[Weight]` sets the aim speed too (pistol
   1.00, rifle 0.69 of the walk); both together would give 0.70 and 0.48. By decision 3 the list's aim value
   goes to 100 in the copy from S3 on. The direction values and the melee value stay the list's: NVCombat
   has none, and a slower retreat is a combat rule of the list. The tweak's hooks sit at 0x941985 and
   0x9418A8 in the player's control function, not on a site NVCombat patches; how they act with M2 on is
   not known and is measured in S3.
10. **A site the plugin only watches is not a stop event.** `NVCombat.log` names sites it patches and sites
   it only reads (the name holds "not patched"). The stop rule and S1's "not a call" rule are about the
   first kind. 0x00C6D4E4 is of the second kind: its bytes `8B 45 08 D9 00` are the game's own code (JIP LN
   has not placed its hook there, as in `lab`), and nothing in the plugin depends on it.
11. **The 4GB-patched exe stays where Root Builder put it**, in `overwrite\Root`. Root Builder took its
   backup of the game folder before the exe was patched (its cache holds the unpatched exe, written 02:06;
   the patch is from 13:21), so it treats the patched exe as a root mod's file: copied into the game folder
   at every start, moved back at every exit. That is Root Builder working as built, and the game runs
   patched (S1: xNVSE and 52 plugins loaded). Making the patched exe the backup would mean resetting Root
   Builder's cache and backup, which every profile shares, the original included, and would gain nothing.
   Guard: a copy at `C:\Modlists\_backup\20261126-original\FalloutNV.4GB-patched.exe` (SHA-256
   518C87F5...502A57). `overwrite\Root` is never emptied.
12. **Third-person FOV is 90; the aim picture stays the one judged in S2** (the FOV is the user's verdict of
   2026-11-26; the user picked the other numbers in S2b, all equal to the start values). Start values for S2b: `fRestFOV = 90`,
   `fRestSide = 38`, `fRestHeight = -15`, `fRestDistance = 179`, `fZoomPistol = 2.135`, `fZoomRifle = 2.716`,
   `fDistance = 45`. Reasons:
   - The picture the user called better is S1's: the list's camera at 63 / -21 / 179 and FOV 90
     (`reference/wildcard/s2/fov_65_vs_90.png`). The character's size on screen follows 1 / (distance x
     tan(FOV / 2)). At 90 with our 215 the character would be 0.83 of the size in that picture; 179 gives
     the same size.
   - The aim camera moves forward only, so the rest side and height are the aim's too. The full-aim picture
     depends on side, height, `fDistance` and the aim FOV, not on the rest distance. From 90 the zoom
     factors 2.135 and 2.716 give 50.2 and 40.4, the aim FOVs of S2 (1.36 and 1.73 from 65). With side 38
     and height -15 the full-aim picture is then the one the user fought with and accepted, and the mouse
     turns as fast while aiming as in S2.
   - With the list's side of 63 the head would leave the aim picture at those FOVs. This is an estimate from
     the head's place in the sweep of 2026-11-23: its right edge would be about 37 degrees off the view
     axis, and half the picture is 32 degrees wide with the pistol and 26 with the rifle. S2b shows it.
   - New against S2 and not seen yet: the zoom from rest to aim is 2.1 and 2.7 times in 0.154 s where it
     was 1.36 and 1.73; at rest the mouse turns 1.38 times as fast as in S2 (the engine scales the turn
     with the FOV; the list's own third person had the same speed); third and first person have the same
     picture width, so the view key no longer changes it.
13. **The shoulder swap is built (version 8) and switched off (2026-11-27).** The user wanted it only if it
   is cheap and makes no conflict. The camera's part was cheap: a key (X) turns the sign of the rest side
   with a short glide (`docs/camera-design.md`, "Shoulder swap"), and S3b found no conflict. The user's
   verdict after S3b: the glide is right, but a swap means the weapon goes to the other hand, and without
   that it has no point. The weapon in the left hand is not cheap: the skeleton holds the weapon on the
   right hand and every clip is made for it, so the plugin would have to mirror the player's pose every
   frame (three to four sessions by Claude's estimate, and a write into a skeleton that 360 Movement, Enhanced Movement and kNVSE
   write too; same section, "The weapon in the left hand"). So the copy has `iSwapKey = 0` and X does
   nothing. The left hand is not planned; the user says in S6 whether it is worth that cost. Against the
   list as installed the copy lacks A3PC's swap on X, which also moved only the camera.
14. **The one Pip-Boy stall of S2 is not a stop event; a second one is.** In run2 the frame poll saw no
   frame for 150 ms at the Tab press (116.98 s) and that second had 54 frames; run and run3 (the same
   input) and 20 more openings show no gap. That opening was from first person, where the plugin owns no
   camera, and no camera frame runs while the Pip-Boy is up. Every `wc_run.py` pass opens the Pip-Boy once,
   so each later step adds a sample. From now on: a gap over 50 ms at a Pip-Boy opening in a warm pass of
   any later step goes to the heavy lane, together with 20 openings at `bLog = 0` and 20 with
   `[NoDelete] MU NVCombat` unticked.
15. **The crosshair stays the list's own mod, set by an MU copy of its INI** (the user's wish of 2026-11-26:
   smaller while aiming and while running with a weapon out, a more modern kind if possible, none while
   unarmed; picked in S2b: lines 8-24 x 3 in every weapon-out state, the list's modes 3, and holstered 0). It is drawn by JAM (`JustAssortedMods.esp`, module
   JDC, "Just Dynamic Crosshair" in the MCM). Its settings are 18 global variables, loaded after the game
   starts from `Config\JustMods.ini`, section `[JDC]`; the MCM page writes the same file. The winning file
   is the list's, in `FNV Wild Card Hardcore INI Tweaks`. So `[NoDelete] MU Settings` gets a copy of that
   file with `[JDC]` changed, and from then on a change in the MCM lands in the copy's file.
   - Modes, by the MCM's names: 0 Nothing, 1 Vanilla, 2 Dot, 3 Dynamic, 4 Dynamic and dot, 5 Dot (big), 6
     Dynamic and dot (big), 7 Mock-Up. The list has: weapon out 3 in both views, sighting in third person
     3, sighting in first person 0, scope 0, holstered 7; lines 16 to 72 long and 8 wide, 0 to 232 from the
     centre (`JDCLengthMin`, `JDCLengthMax`, `JDCWidth`, `JDCOffsetMin`, `JDCOffsetMax`).
   - Start values: `JDCModeHolstered = 0`, `JDCModeSighting3rd = 2`, weapon out unchanged at 3 with
     `JDCLengthMin = 8`, `JDCLengthMax = 24`, `JDCWidth = 3`; the rest as the list has it.
   - "Holstered" in that module is every state without a gun in the hands: a holstered weapon, fists, melee
     weapons (types 0 to 2), thrown weapons and mines (types 10 to 13). With 0 none of them has a
     crosshair. If a grenade throw needs one, 2 (a dot) is the other choice.
   - The dynamic lines show the real spread: the script hands the HUD 0.5 x `JDCDistance` x tan(spread),
     cut to 0 to 1 (how the HUD turns that into a distance was not read). While running the spread is
     large, which is why the crosshair is. Thinner and shorter lines keep that information, a smaller
     `JDCOffsetMax` would cut it off, a dot shows none.
   - While sighting, the script scales the spread by the weapon's own sight FOV, not by NVCombat's aim FOV,
     so dynamic lines would not match the real spread in our aim camera. A dot has no such error.
16. **The NVR profiles: the user may try one at any time; our work moves there only after S5, by a second
   copy (step S7).** Facts read 2026-11-26: the install holds 20 profiles, each with its own saves and INIs
   (`LocalSaves`, `LocalSettings`); choosing another one in MO2 changes no file of the one left. Against
   Hardcore Performance, `FNV Wild Card - Hardcore - NVR Mode` enables 45 more mods (New Vegas Reloaded,
   Lumen, Real Time Reflections, the Strip overhauls, weathers) and 8 fewer (the `[PM]` performance mods),
   13 more plugin files and 3 fewer (`Atmospheric Lighting Tweaks.esp`, its EVEM patch, `Dusty Distance
   Redone.esp`). A save of one profile loaded in the other misses plugins, so each profile keeps its own
   saves (`docs/wildcard-install.md`, decision 3). The display settings of the two are the same (1920 x
   1080, the same `falloutcustom.ini` lines). The frame rate with NVR on this PC (RTX 3050 8 GB,
   i3-12100F) is not measured; the install plan recorded users' reports of 15 to 30 fps on a 3050.
   - What moves without new work: the MU mods lie in `mods\` and serve every profile; the speeds, times and
     camera values depend on the plugin and the engine, not on the graphics.
   - What is new per profile: its own baseline, because the stop rule compares with it, and the site owners
     with the other mods loaded. `Enhanced FOV - ESPless` is enabled in the NVR profile and not in the
     Performance one, and New Vegas Reloaded hooks the renderer; neither was read.
   - Not both at once: the port is finished in the Performance copy first.

## Stop rule (the user's condition; changed 2026-11-29)

Changed on 2026-11-29 with the user's yes, after F2 was stopped for a crash of the list's own mods in the
user's play. Until then any crash and any file in `Crash Logs` stopped the open step. The user's view that day:
crashes are expected while mods are added, removed and changed; what has to be stable is the finished list, by
a pass at the end and a new character after it.

A step stops, its mods are unticked in the copy and the result is written into `MODLOG.md` when any of these
happens:

1. The game crashes or freezes, or a crash log is written, in the step's own test session. Or a crash log of
   any other time names something the step added or changed (the step's mod, script or DLL, or NVCombat) in its
   call trace or on its stack.
2. In the step's own session: `NVCombat.log` reports a fault; `nvse.log` holds an error line that the baseline
   run of S0 did not have; the frame time is worse than the baseline's (median or largest gap, from the frame
   log or by the user's eye).

No fix is tried in the light lane. The heavy lane then decides between a change and dropping the item. Two
steps stopped in a row: stop the whole plan and ask the user whether to go on. A line in the crash register is
not a stop and does not count here.

Any other crash (the user's play, a call trace and a stack with only the list's own mods) does not stop a step.
The light lane writes one line into the crash register below and goes on. A second line with the same faulting
function and the same mod goes to the heavy lane. The user is not asked to report crashes: every session reads
`overwrite\Root\Crash Logs` and the game folder's `[NoDelete] Stock New Vegas\Crash Logs` at its start and at its
end. Root Builder moves a log from the game folder to `overwrite` only at a clean exit of the game, so after a
crash the log stays in the game folder (step 7's two logs of 2026-12-02 were missed there). When a crash log
names a save file (a `BSFile` line on its stack), the session that writes the register's line also copies that
save and its `.nvse` into the line's reference folder: autosaves rotate, and the two saves of 2026-12-06 were
still there only by luck.

Crash register:

| Time | State of the copy | Faulting function | Mods and scripts named | What was being done | Tried on purpose |
|---|---|---|---|---|---|
| 2026-11-29 10:55 (game started 10:53) | NVCombat 15 with M3 on; F2's first test state (B42 True Leaning with its own keys, Enhanced Movement's lean on) | access violation in JIP LN's `StrCompareCS`, under `Tile::GetComponentFullName` and `GetActiveUIComponentFullName` | The HUD Editor's `OnMouseoverChangeScript`, started by JIP's menu mouseover hook; the start menu's save list tiles (`saveload_container`, `lb_saveload_template_item`); nothing of ours | the pause menu's load list, a click on an autosave row (`reference/wildcard/f2/t2/logs_plain/CrashLogger.2026-11-29-10-55-11.log`; `docs/feature-plan.md`, F2, "The stop, decided") | no; in the final pass. Final pass (2026-12-07): thirty clicks on autosave rows of the pause menu's load list in the copy, no crash; the original profile was not driven. Still the list's by reading; met a second time in the rehearsal (the 2026-12-07 16:20:25 line) |
| 2026-11-30 17:30 (game started 17:22) | the copy as before F6 step 2's repair, plus a mod of script text probe files (`[NoDelete] MU AA Probe`, deleted after) | access violation in `ntdll` while freeing memory, called from Improved Console's `AddVariableDeclarationsHook` inside the game's script compile (0x005B0D40, 0x005AED4B) | xNVSE's `CompileScript` (`CompileScriptEx`, `CompileAndCacheScript`), started by a console line through Improved Console's `ScriptExecuteHook`; nothing of the aim assist was installed | the heavy lane's diagnosis at the main menu: the typed console line `ref rU = CompileScript "MUAAProbe/declfirst.txt" 1` (`reference/wildcard/f6/aa2/run1/logs/CrashLogger.2026-11-30-17-30-58.log`; `docs/feature-plan.md`, F6, "Step 2's repair, the compile fault") | provoked by that line; not for the final pass: no play path types it, and the method is dropped |
| 2026-11-30 20:40 (game started 20:08) | the copy with D1 installed (Dragbody's 17 mods and two plugins, 234 active plugins); the crash stopped D1's part 4 take and is also listed here | access violation in Charisma Overhaul's `CHRSkill::GetPlayerAndTargetCHR` (`CHROverhaul.dll` + 0x11F8), under its hook on `GetActorValueFloat` | `CHROverhaul.dll` of `[H] CHR Tweaks`, a mod of the list; `PlayerCharacter`, `TESNPC` and `HUDMainMenu` on the stack; no file of Dragbody's, no script, no NVCombat | the sweep's console lines `disable` and `markfordelete` on a `placeatme` copy of Melissa while that copy held the player in a conversation; the mod reads the conversation's partner in every frame and read freed memory (`reference/wildcard/d1/part4/logs/CrashLogger.2026-11-30-20-40-41.log`, `chroverhaul-disasm.txt`; `docs/feature-plan.md`, D1, "Part 4, the crash decided") | provoked by the delete; not for the final pass: the original profile runs the same DLL, and the sweep deletes nothing any more. Not searched: whether a script of the list deletes the speaker of an open conversation |
| 2026-12-01 00:28 (game started 00:26) | the copy with D1 installed and the rebuilt patch (234 active plugins); the freeze stopped the check of D1's repair and is also listed here | no exception, a deadlock: `[FNV] Main` waits for the lock 0x011F4380 in `NiObjectNET`'s code (0x00A5BFA0), under a texture's destructor, the texture cache's purge (0x00A61CD0) and the out-of-memory handler (0x00866A90, stage 0), while it holds the renderer's lock (renderer + 0x180, taken at 0x00E6DC4B); `[FNV] LoadingMenu` holds 0x011F4380 (taken at 0x0078D0BF) and waits for the renderer's lock (0x00E90B45) | none: only the game's own code on the three waiting stacks; the default heap (400 MiB, the list's `nvse_config.ini`) gave no 5.33 MiB; `NVTF.dll` leaves the renderer's lock in place because the winning `NVTF.ini` names keys it does not read | `coc Goodsprings` from the Correctional Facility, the first cell change after CONTINUE, while `Data\Textures\Landscape\DirtWasteland01_N.dds` was loading (minidump `reference/wildcard/d1/part4/on4/FalloutNV-hang-0028.dmp`, outputs in `on4/dump/`; `docs/feature-plan.md`, D1, "The freeze decided") | not provoked; in the final pass: the heap's fill read with `tools/fnv_heap.py` through the long session in both profiles, and the heap's size and the Tick Fix's keys decided from it, or sooner by D1's heap measurement. Final pass (2026-12-07): the heap watched through three starts of the copy at 800 MiB, no freeze; used at most 624.6 MiB, committed at most 732.1 MiB (over 720 MiB for 2.0 s); 800 MiB stays (`docs/final-pass.md`, decision 20). The original profile's 400 MiB was not measured |
| 2026-12-01 01:45 (game started 01:42) | the copy with D1 installed and the rebuilt patch (234 active plugins); the freeze stopped D1's heap measurement (pass `on1`) and is also listed here | no exception, a freeze; the main thread waits in `RtlEnterCriticalSection` from 0x00A5BFAF under 0x00A5C250 and the out-of-memory handler (0x00866AF5), the renderer's lock taken (0x00E6DC64): the 00:28 chain; other threads not read | none read so far; the default heap's counter at 395.37 of 400 MiB from 01:45:23 to the kill | the same path as 00:28: CONTINUE, `tgm`, first person, `coc Goodsprings` from the Correctional Facility; the two passes with Dragbody off reached 398.5 MiB in every load and did not freeze (minidump `reference/wildcard/d1/part4/heap/on1/FalloutNV-hang-0145.dmp`; `docs/feature-plan.md`, D1, "The heap measured") | not provoked; the second line with the same function: heavy lane (the heap's size). Decided the same night: the heap is 600 MiB in the copy, for the whole list (`docs/feature-plan.md`, D1, "The web search and the three repairs"); the same path is run twice at 600 with the heap watched. Run the same night (light lane): no freeze in two passes at 600 and two at 800; the heap is 800 MiB since then, because at 600 its committed memory reached 97 % in the coc's load (`docs/feature-plan.md`, D1, "The check at 600 and 800 MiB"). Final pass (2026-12-07): `coc Goodsprings` from the yard ran in two starts of the copy, no freeze; see the 00:28 line |
| 2026-12-01 01:54 (game started 01:52) | the copy with D1 installed (234 active plugins); the user's new game, tried with Dragbody on at the user's wish | access violation at 0x005FDF6A on `[FNV] Main` (eax, ecx 0), under 0x005FE007, 0x007B1CC8, 0x007ADE4A and JIP LN's `MenuHandleClickHook` | JIP LN's click hook; the player's `TESNPC`, `RaceSexMenu` and an `RSM_list_item` tile on the stack; no file of Dragbody's named | a click on "Benny" in the character creation's race list, 1 min 51 s after the start: `DragbodyMerge.esp`'s race `000RaceBenny`, one of its twelve races left playable; default heap 194 MiB (`reference/wildcard/d1/part4/heap/user_newgame/CrashLogger.2026-12-01-01-54-28.log`; `docs/feature-plan.md`, D1, "The heap measured") | not on purpose; D1's: the race exists only with Dragbody on. Two players report the same crash on the mod's page. Repaired the same night: the patch's third build takes the playable flag off the twelve races, so the menu lists the game's four (`docs/feature-plan.md`, D1, "The web search and the three repairs"); checked by one look at the race menu, where no such race can be clicked any more. Final pass (2026-12-07): Part B read all 152 races of `DragbodyMerge.esp` as not playable in the winning records; the user sees the race menu when the new character is made |
| 2026-12-02 00:11 (game started 2026-12-01 21:58) | the copy with NVCombat 23 and `[Squad]` bEnable, bFlank, bFlankFirst and bLog at 1 (F3 step 5); the crash stopped step 5 and is also listed here | access violation at 0x00D31433 on `[FNV] Main`, call trace 0x00D31433 and 0x00D1F58A only | Havok's collision code: `hkPackedNiTriStripsShape` (ebx), `hkpCollisionDispatcher`, `hkpAllCdBodyPairCollector`, an `hkpSimpleShapePhantom` named "DecalCaster", `hkp3AxisSweep`, `bhkCollisionFilter`; a static ref 000A6763 (ParkingLotLight02, last changed by "VNV LOD Guide Plugins Merge.esp"); NVCombat only in the module list | F3 step 5's fight H at the NCR Correctional Facility yard: four Powder Gangers in a flank against the player standing in `tgm`, 36 s into the take, 2 h 13 min of play with five console loads of F3Lab; default heap 274 of 800 MiB (`reference/wildcard/f3/step5/CrashLogger.2026-12-02-00-11-27.log`; `docs/feature-plan.md`, F3, "Step 5") | not on purpose. Read by the heavy lane on 2026-12-02 (F3, "After step 5"): not the layer's; Havok's tree query asked the packed triangle shape for a triangle number its data does not hold (the getter 0xCA3C40 returns 0, the caller reads it untested); the stack names the lamp 000A6763, 1,188 units behind the player from the gangers' side, whose collision the list's `Wild Card Optimization Patch 01` (`World7.bsa`) rebuilt: 463 triangles and a 5,580-byte MOPP against the game's 12 and 83. Tried on purpose in F3 step 5b (the lamp shot at, the layer off, no NPC); in the final pass in both profiles. Repaired 2026-12-02 by `[NoDelete] MU Collision Fixes` (the 01:06 line). Final pass (2026-12-07): Part B found the two stock files winning and no other mesh with keys beyond its data; legs 4 and 6 fought in the yard with both lamps enabled, no crash. Not tried in the original profile, which keeps the faulty mesh (`docs/final-pass.md`, decision 5) |
| 2026-12-02 01:06 (game started 00:57) | the copy with NVCombat 23 and every `[Squad]` key at 0 (F3 step 5b, item 1) | access violation at 0x00DD2C9F on `[FNV] Main`, call trace 0x00DD2C9F and 0x00DD2568 only (not 0x00D31433) | `hkpAllRayHitCollector` (ecx); no file of NVCombat's; the lamp is not named in the log | step 5b's item 1: `F3Lab` loaded by console, the player in `tgm` 400 units south of the lamp 000A6763, facing it, firing the 10mm SMG at the pole (burst 1) and then up at its head; about 9 s into the recording, 5 s after the first shot; no NPC placed; 8 min 50 s of play (`reference/wildcard/f3/step5b/lamp/CrashLogger.2026-12-02-01-06-24.log`, `lamp.mp4` and its notes in the same folder) | provoked on purpose: shooting at the lamp's place, the layer off. The same session's pair: with the lamp disabled (`prid 000A6763`, `disable`, `GetDisabled` read 1), the same spot and weapon, a first 60 s of fire whose aim drifted up into the sky (not counted), then 30 s each aimed by picture at the pole's place, at its head's and at the ground at its foot: no crash in 90 s of aimed fire (`reference/wildcard/f3/step5b/lamp2/`). So the crash needs the lamp's collision, not the layer. The address is not fight H's, a ray query (`hkpAllRayHitCollector`) against fight H's pair collector; whether it is the same triangle-number fault was not read. The heavy lane reads it; until then `tools/wc_f3.py place` disables 000A6763 after each load of `F3Lab`. Read by the heavy lane on 2026-12-02 (`docs/feature-plan.md`, F3, "After step 5b", item 1): the same fault as fight H's line. The ray query's leaf built the shape key 466 (edi 0x1D2), the triangle getter 0xCA3C40 returned 0 because the patch's mesh has 463 triangles, and 0x00DD2C9F read the 0 (esi); fight H's key was 471. So the crash is the list's `Wild Card Optimization Patch 01`; the model stands in 31 places of the base game and Lonesome Road, in both profiles. For the final pass: every collision mesh of that patch checked with a complete MOPP reader, and each faulty one replaced by the game's own mesh as a loose file in a `[NoDelete] MU` mod; the lab keeps disabling 000A6763. Done early on 2026-12-02 after R1's crash (F3, "Step 7, crash 1, read"): a reader built from the engine's opcode table found keys 463 to 472 beyond the 463 triangles of `parkinglotlight02.nif` and `nv_parkinglotlight02.nif`, and no such fault in any other mesh of the copy; `[NoDelete] MU Collision Fixes` holds the two stock files; checked in the game by shooting the lamp (step 7b). Final pass: see the 00:11 line |
| 2026-12-02 11:55 (game started 10:53) | the copy with NVCombat 24 and `[Squad]` bEnable, bFlank, bFlankFirst, bLog and bFlankNotice at 1 (F3 step 6, after fight M3) | access violation at 0x00865DFB on `[FNV] Main` in the game's save code (`BGSSaveFormBuffer` in ecx and esi), under Stewie's Tweaks' `SaveManager::DoIncrementalAutosave`, called by xNVSE's `SendQuitGameMessage` from the menu's quit | a placed gecko's `HighProcess` and `Creature` (FF002125) on the stack; no NVCombat in the call trace or on the stack | the user quit the game from the menu after fight M3 (five geckos placed by `tools/wc_f3.py`), 1 h 2 min of play; corrected 2026-12-02 (F3, "Step 7, crash 1, read", item 5): the creature is the game's ref 000E366F (cell 000E19C7, a leveled base made at load), not a placed gecko, and the bad pointer 0x0015982B is the ref id of another creature of that cell, left unresolved in the list at HighProcess +0x264; it left `Autosave - 2.fos.tmp` (2 MiB) in the copy's saves, which the game does not load (`reference/wildcard/f3/step6/crash/CrashLogger.2026-12-02-11-55-34.log`; `docs/feature-plan.md`, F3, "After step 6", item 3) | not on purpose; the list's (Stewie's save on quit). In the final pass: quit from the menu after a fight with placed creatures, in both profiles. Final pass (2026-12-07): in the copy the user quit from the pause menu after leg 6's five placed geckos (start 1), after set 6 (start 2) and at McCarran (start 3), no crash; 30 probe passes, no unresolved entry. Not met again; the cause stays unread; the original profile was not driven |
| 2026-12-02 12:09 (game started 11:56) | the copy with NVCombat 24 and `[Squad]` bEnable, bFlank, bFlankFirst, bLog and bFlankNotice at 1 (F3 step 6, fight M2); the crash stopped step 6 and is also listed here | access violation in xNVSE's `ArrayVar::SetElementFromAPI` (nvse_1_4.dll + 0x54E1, `mov edi, [edi+0xC]`, edi 0x333BEB40 not readable), under `CreateArray` and JIP LN's `Cmd_GetTeammates_Execute` | a lambda (script FF002166) in a `ForEach`, run by JIP's main loop callbacks: Don't Block Me's `gr_Don'tBlockMe!.txt` (`SetGameMainLoopCallback`, every 15 frames, `foreach ... <- GetTeamMates`); JIP walks the game's list of the player's teammates (player + 0x5FC) untested, so an entry pointed to freed memory; NVCombat only in the module list | 4 s after `tools/wc_f3.py go`'s last reading of set 6 (four gangers dead, the two troopers ncrA and ncrB alive, made teammates by `placeatme` and `SetPlayerTeammate 1` from the console; ncrB's `GetDistance player` read 0.00), 12 min 28 s of play (`reference/wildcard/f3/step6/crash/CrashLogger.2026-12-02-12-09-22.log`; `docs/feature-plan.md`, F3, "After step 6", item 2) | not on purpose. Read by the heavy lane on 2026-12-02: not the layer's, the stop lifted. Not read: which teammate was freed and by what; Claude's guess, not checked: teammates made from temporary references by the console, which no play path does. In the final pass: set 6 twice with the layer off and the same readings after the fight. Final pass (2026-12-07): set 6 twice in the copy's start 2 with the frozen set (the layer on; `docs/final-pass.md`, decision 6), `go`'s readings, 60 s and a probe pass after each: no crash. Closed as not met again |
| 2026-12-02 15:45 (game started 15:37) | the copy with NVCombat 25 and `[Squad]` bEnable, bFlank, bFlankFirst, bLog, bFlankNotice and bFledRemember at 1, bWeighOnSight 0 (F3 step 7, before R1) | access violation at 0x00865DFB on `[FNV] Main` in the game's save code (`BGSSaveFormBuffer` in ecx and esi), under Stewie's Tweaks' `SaveManager::DoIncrementalAutosave` and the game's pending autosave (0x851D90 from the main loop) | the game's creature ref 00159852 (cell 000E18E5, base FF001B8A made at load) with its `HighProcess` on the stack; eax 0x00159851, the ref id of another creature of that cell; no NVCombat in the call trace or on the stack | the session's first 8 min, before `place` of set 8 passed; found in the game folder's `Crash Logs` by the heavy lane, not seen by the light lane (`reference/wildcard/f3/step7/crash/CrashLogger.2026-12-02-15-45-50.log`; `docs/feature-plan.md`, F3, "Step 7, crash 1, read", item 5) | not on purpose. The second line with 11:55's function: read by the heavy lane the same day. HighProcess's save walks a list at +0x264 whose entries the load reads as ref ids and `Actor::InitLoadGame` (0x932B70, through the process's +0x55C) turns into references; for this creature that never ran. Why: not read; next a read-only probe of those lists after CONTINUE and after `load F3Lab`. Final pass: see the 11:55 line |
| 2026-12-02 16:09 (game started 15:56) | the copy as at 15:45 (F3 step 7, fight R1) | access violation at 0x00D3124F on `[FNV] Main` (in 0xD31110, Havok's tree query beside fight H's 0xD312F0), under 0x00C9F254 and 0x009AE7F3 (combat code) | `hkPackedNiTriStripsShape` (ebx), key 471 (ecx 0x1D7), the triangle getter's 0 (eax); `hkpSphereShape`, `hkpFixedBufferCdPointCollector`, `hkpCollisionDispatcher` on the stack; no ref named; NVCombat only in the module list | R1: set 8 placed with 000A6763 disabled, `go 8 --seconds 120 --hurt-at 0`; the game died 3 s into the recording, after "strategy none -> flank" in `NVCombat.log`. Found in the game folder's `Crash Logs` by the heavy lane (`reference/wildcard/f3/step7/crash/CrashLogger.2026-12-02-16-09-28.log`; `docs/feature-plan.md`, F3, "Step 7, crash 1, read") | not on purpose; the step's own crash, so step 7 stopped. The 00:11 line's fault and key: the same lamp model's second ref 000A6776 stands about 1,045 units south of the player's spot, among the gangers; the lab disabled only 000A6763. Repaired by `[NoDelete] MU Collision Fixes` (the 01:06 line); checked in step 7b. Final pass: see the 00:11 line |
| 2026-12-03 12:16 (game started 12:10) | the copy with NVCombat 28, `[Sight]` bOn 0 and bLog 1 (F8's measurement, before the first placement) | access violation at 0x00877C6D on `[FNV] Main`, call trace 0x009054DF, 0x0087A8A8, 0x0087D185, 0x0087B29C, 0x005739E8, 0x008AD86A, then 0x00912907, 0x0090BD78, 0x00886799 and Stewie's Tweaks `ProcessManager__UpdateLowActors_UpdateProcessLists` (Process.cpp:228); a creature, `000E7AAB`, on the stack | Stewie's Tweaks (in the trace), the game's low-actor process lists; not NVCombat | 25 s after `player.setpos x`, `setpos y`, `setpos z` (-50500, -61000, 6400) by console, a jump of about 6,000 units over Primm into cells that were not loaded; the console left open | not yet; the retry moves in short hops. Final pass: not tried (`docs/final-pass.md`, decision 7); the copy's 22 far travels by `coc` and `cow`, which load the place, ran without a crash |
| 2026-12-06 21:23:57 (game started 21:19:32; the crash log's header time is the start, corrected 2026-12-06 by the medium lane; called "the 21:19 crash" in the plan) | the copy with NVCombat 35, `[Rival]` bOn 1, bParented 1, bLog 0; `[NoDelete] MU Aim Assist` with `bPadOnly` 1 (the user's first play after F7 and the pad-only gate), the DS4 connected | access violation with eip 0x8D03600B (not code; "corrupt stack or heap?"), call trace 0x0084893C, 0x0085084B, 0x00851324, 0x0093FF7E, 0x0086FA31, 0x0086E765, 0x0086B3E8 | esi a `BSAnimGroupSequence` `Characters\_Male\1hpaimis.kf`; `BGSLoadFormBuffer` and `BGSSaveLoadChangesMap` on the stack, the file `Autosave - 2.fos`; Dead Money's creature ref 0100A841 (`NVDLC01HologramSuites2REF`), ref 00159830 (`BrahminRibcage`); NVCombat only in the module list; default heap 275 of 800 MiB | the user's play, 4 min 25 s: a rival got away on his own at 226.650 s (`000F1050`, Dutch, slot 2); the player died with a pistol at 258.28 ("camera handed back ...: not alive"); "a load starts" at 263.149, the crash about 2 s into that load, before any later line of `NVCombat.log` (`reference/wildcard/crash/20261206/`). The user said it came just before quitting | not on purpose; first line with this trace; not read in the exe yet. Decided 2026-12-06 (heavy lane): no stop, and one medium session reads it now with the game closed, because Rival sends `Disable` to a man who got away and this was the first death's reload with Rival on (`docs/feature-plan.md`, F7, "The 21:19 crash, to read"). Read by the medium lane the same day (F7, "The 21:19 crash, read"): not ours as far as reading shows. The trace is the player's death reload (0x93FF7E, a timer in the player's update) into the game's load 0x847DF0; in its second pass over the save's changed forms the form kept by the record's load buffer since the first pass (buffer +0x24) had a matching type byte but a vtable that pointed into the heap, so it was freed or overwritten during the load. `Autosave - 2.fos` was written at 21:22:39, 40 s before Dutch got away; its co-save holds Dobbs and Pike, no party, no leftover, no reference from 0xFF000000 (Rival never spawned in this game); the three originals are persistent references of FalloutNV.esm. The Dead Money ref on the stack is stale (no record in this save); esi is from the player's update, not the load. Not known: the form's ID (no minidump). In the final pass: a death's reload within a minute of a rival's escape, twice with `Rival.bLog=1` and twice with `Rival.bOn=0`. Read again by the heavy lane the same night with the 22:19:58 line (F7, "The load crash, both lines read"): the form is a plain reference whose vtable pointer is lower by one (0x0102F55B for 0x0102F55C), so it was not freed; by reading it is the save's first reference record, 00159832 (`SkeletonTorsoNaked`, clutter moved by Havok at about 21:15, 170 units from `BrahminRibcage`); `Autosave - 2.fos` of 21:22:39 is kept as `reference/wildcard/crash/20261206/saves/a02_2122_crash1.fos`. The final pass's test for this line is set after the catch (F7, "The load crash, to catch"). Corrected 2026-12-07 by the heavy lane from Windows' dump of this crash (`reference/wildcard/crash/wer/FalloutNV.exe.15928.dmp`; F7, "The load crash, sitting 3 read"): there was a minidump after all, and its load frame names the record: index 10,067, the created reference FF0023E5 (an NCR trooper's helmet on the ground, base A4001F54 `HelmetNVNCRTrooperStrapsCig` of `DragbodyMerge.esp`), not 00159832. Corrected again on 2026-12-07 by the heavy lane (F7, "The load crash, sitting 6 read"): FF0023E5 is no helmet. It is the XMarker that our test tool placed by console (`tools/wc_f3.py visit`, `player.placeatme 0000003B 1`, 2026-12-06 20:48:51); the save records XMarker, and "the armor" came from `tools/fos_records.py` reading a 1-based index 0-based. Closed with the 22:19:58 line. Final pass: see the 22:19:58 line |
| 2026-12-06 22:19:58 (game started 22:00:34, playtime 19:22; written by the light lane; read by the heavy lane the same night) | the copy with the flashlight reach installed (F9, "The reach's take", item 3 running) and NVCombat 35 as at 21:23; whether `[Rival]` acted is not known (that session's `NVCombat.log` was overwritten at the restart) | access violation with eip 0x8D036002 (not code; "corrupt stack or heap?"; the log's trace line prints 0x9D036002), the return address 0x0084893C on the stack, call trace 0x0085084B, 0x00851324, 0x0093FF7E, 0x0086FA31, 0x0086E765: the 21:23:57 line's call | ecx 0x2627B138 and eax 0x8D036000 as in the 21:23:57 line, edx 0x0102F55B (`TESObjectREFR`'s vtable less one); `BGSLoadFormBuffer` and `BGSSaveLoadChangesMap` on the stack, the file `Autosave - 3.fos`; ref 00159830 (`BrahminRibcage`); a character 001393C6 that has no record in that save (old stack contents); NVCombat only in the module list; default heap 271 of 800 MiB | between item 3c (22:17) and 3d (22:22) of the reach's take; what the user was doing is not known (the game was started again at 22:20:26). `CrashLogger.2026-12-06-22-19-58.log` is in the game folder's `Crash Logs` | not on purpose. **Second line with the same chain as the 21:23:57 line: to the heavy lane**, per the rule above. Whether the reach (a sixth light's changes at load) or Rival touches that reload is open. Read by the heavy lane 2026-12-06 (`docs/feature-plan.md`, F7, "The load crash, both lines read"): one fault with the 21:23:57 line, at the same object in both sessions; by reading the object is 00159832 (`SkeletonTorsoNaked`), whose Havok record is in every autosave from 21:16:04 to 22:18:30 and in no save before; loads of such a save from the main menu passed three times, the two loads in the running game crashed. Not the reach's: its files were made at 21:54:07, after the first crash, so F9 is not stopped. What writes into the reference is not known and nothing is switched off. Next: a write watch catches the writer in one light sitting (F7, "The load crash, to catch"). The log and the save are kept in `reference/wildcard/crash/20261206/` (`saves/a03_2218_crash2.fos` and `.nvse`). Provoked a third time on 2026-12-07 at 00:23:42 in the catch's sitting 1 (this line's test, not a new line): a console load of the lab save `L2219` in the running game at the skeleton's spot, no death, the same call and edx 0x0102F55B (`reference/wildcard/crash/20261207/sit1/`); a console load of the same save from Goodsprings passed. Read by the heavy lane the same day (F7, "The load crash, sitting 1 read"): it fits the model; the writer is still not known; next the light lane's "The load crash, sitting 2". Sitting 2 did not reach its run (the 2026-12-07 00:45:46 line); the catch goes on in F7, "The load crash, sitting 3", with the start by CONTINUE. Provoked a fourth time on 2026-12-07 at 08:56:16 in sitting 3 (this line's test): the console load crashed at 0x00848A0C (a `push` after the same call, esp above the stack's end, edx 0x0102F55B), no CrashLogger log, and the attached watch saw nothing (`reference/wildcard/crash/20261207/sit3/`). Read by the heavy lane the same day from the dumps Windows writes to `%LOCALAPPDATA%\CrashDumps` (F7, "The load crash, sitting 3 read"; copies in `reference/wildcard/crash/wer/`): in all four crashes the record is the created reference FF0023E5, an NCR trooper's helmet on the ground (base A4001F54 `HelmetNVNCRTrooperStrapsCig` of `DragbodyMerge.esp`; in every lab-line autosave since before 21:14:53 on 2026-12-06), at 0x2627B138 or 0x2627B000; "the object is 00159832" and the model with the skeleton's Havok record are withdrawn. A debugger does not get the main thread's exceptions, so the writer is to be caught by a watch inside NVCombat, version 36, off by default (F7, "The load crash, the watch inside NVCombat"). Provoked a fifth time on 2026-12-07 at 11:04:17 in sitting 5 (this line's test), with the write caught by that watch. Read by the heavy lane the same day (F7, "The load crash, sitting 5 read"): the engine's `TESObjectREFR::Set3D` stores the reference's address at +0xCC of its root node without testing that the node is a `BSFadeNode` (0x570D97); the helmet's root is a plain `NiNode` of 0xAC bytes, so the address went into the next heap block, a creature's base form, over its list pointer; the next load deleted that form, and its destructor's list removal (0x510130) lowered "the list's count", the helmet's first dword. The engine's fault, shown by one reference of 2,252; not ours. What gives the helmet the base form XMarker and a plain node is open (both saves record the armor). Repair decided: NVCombat 37 stores the address only in a `BSFadeNode` (`[Fix] bSet3DGuard`; F7, "The load crash, the guard at Set3D"), checked by two console loads at the spot in sitting 6. In the final pass: a console load at the helmet's spot with `bSet3DGuard` 1 and 0. Sitting 6 (2026-12-07, NVCombat 37, `bSet3DGuard` 1): three console loads of `L2219` at the spot passed, each with a guard line for FF0023E5 (`reference/wildcard/crash/20261207/sit6/`). Read by the heavy lane the same day (F7, "The load crash, sitting 6 read"): there is no helmet and no part of `DragbodyMerge.esp`. FF0023E5 is the XMarker that `tools/wc_f3.py visit` placed by console on 2026-12-06 at 20:48:51 (the save records base 0000003B; "the armor" was `tools/fos_records.py` reading a 1-based index 0-based, corrected). The plain node is the engine's: the function behind `PlaceAtMe` (0x4698A0) gives a reference whose base is one of nine marker forms an empty `NiNode` at the placement and in every load of a save that holds it, and `Set3D` writes behind it. Whose: the engine's fault, set off by our test tool's marker; not NVCombat's and not the list's as far as seen; the lab line only, never the user's own game. **Closed**: repaired by NVCombat 37's guard, which stays on; five of five such loads crashed before it, three of three passed with it. The final pass's load with `bSet3DGuard` 0 is dropped. The original profile has no guard: a save that holds such a marker is not loaded there. Decided 2026-12-07 after sitting 7 (heavy lane; F7, "The load crash, closed"): the marker is not deleted by console; lab work goes back to saves that never held it (`F3Lab`), and `L2219` stays as the test object. Final pass: no try in the original profile; in the copy none while the plugin is version 37 (sittings 6 and 7 are the tries: seven loads with the marker and the guard on, no crash), else one console load of `L2219`. The 21:23:57 line's test of a death's reload after a rival's escape is withdrawn: Rival had no part. Final pass (2026-12-07): each of the copy's three starts has the guard's "installed" line; three guard lines, all for FF0023E5, in leg 5's loads of start 1; none for another reference |
| 2026-12-07 00:45:46 (game started 00:44:25, playtime 1 min 21 s; written and read by the heavy lane the same day) | the copy with NVCombat 35 (`[Rival]` bOn 1) and the scripts of `MU Flashlight`, `MU Aim Assist` and `MU Pad Tap` loaded; no tool attached to the game | access violation at 0x00AA939F on `[FNV] Main`, in the default heap's allocate (0xAA8F50): after a free block is cut, the write of the back link of the block behind it, to 0x89094664, which is not committed; call trace 0x00AA7B33, 0x00AA3F90, 0x0040100E, 0x0086455C, 0x00848A18 (the load's second pass, a record's data being allocated), 0x0085084B, 0x008467D3, 0x007D3548 | Stewie's Tweaks `SkipLoadConfirmation::StartMenu_LoadSelectedSaveIfInLoadMenu` and JIP LN's `MenuHandleClickHook` (the start menu's load list); `MemoryHeap`, `BGSLoadFormBuffer` and the file `L2219.fos` on the stack, creature forms from earlier calls; NVCombat only in the module list; "Game's Heaps: Failed to log memory" | F7's load crash sitting 2, before its run: the user picked `L2219` in the main menu's LOAD list about 30 s after the menu came; "a load starts" at 79.912 s in `NVCombat.log`, the crash 1.4 s later (`reference/wildcard/crash/20261207/sit2/`) | not on purpose. Read by the heavy lane (`docs/feature-plan.md`, F7, "The load crash, sitting 2 read"): the heap's bookkeeping was wrong before the call (a free block of 98.7 MiB in the large list that is not the last block and ends in memory that is not committed); the allocation was for record 11,968 of 11,973 (creature 00165C37, 8,500 bytes). Whether it is the 21:23:57 line's fault with another victim is not decided: the log holds neither the heap object nor the block's header. The same save bytes (`Autosave - 3` of 22:18:30) passed a main-menu load by CONTINUE at 22:20 on 2026-12-06. Tried on purpose in F7, "The load crash, sitting 3", part 2 (LOAD and `L2219`, up to two starts); a second crash goes to the heavy lane. In the final pass: loads through the main menu's list in both profiles. Came again twice on 2026-12-07, at 10:17:12 and 10:32:49, in the two starts of F7's load crash sitting 4 (CONTINUE of `Autosave - 8`, NVCombat 36 with the load watch armed; this line's fault, not a new line): 0x00AA939F under the load's 0x00848BEA, a request of 0x2B4 bytes after the load's two passes (`reference/wildcard/crash/20261207/sit4/`). Read by the heavy lane the same day (F7, "The load crash, sitting 4 read"): in both starts the block taken from the list of 2,132-byte or 2,136-byte blocks carries the size 0x0627B000 and the "not committed" flag, which fits the word 0x2627B000, the address of the pool cell that holds the helmet FF0023E5 in these sessions; this line's own size, 0x062B71A0, has the form of a pool cell's address too. Whether the armed load watch has a part is not decided. Next: F7, "The load crash, sitting 5" (a start with the load watch off and Windows' full-memory dump). Sitting 5's start with the load watch off passed (2026-12-07). Read again by the heavy lane the same day (F7, "The load crash, sitting 5 read"): by reading this is the 22:19:58 line's write, the helmet's address stored 0x20 bytes behind its plain root node, which is a free block's size word when a block of 0x14 bytes lies between the node and that free block; the layout is not shown, because these crashes' dumps hold no heap memory. NVCombat 37's guard is the test: with it this fault must not come back, and its log line shows what the write would have hit; a start that crashes here with the guard on goes to the heavy lane. Sitting 6's one start (2026-12-07, the guard on, the load watch off) passed. Read by the heavy lane the same day (F7, "The load crash, sitting 6 read"): the object is our test tool's XMarker, not a helmet; `Set3D` does run on it inside a start's load (the first guard line, 1.8 s after "a load starts"); the layout this fault needs was not seen in that start. Corrected there: record 11,968 is the creature reference 0015982B, not 00165C37 (`tools/fos_records.py`'s index was off by one), which is what the dump's frame said. Before the guard the fault came in 1 of 9 starts with the load watch off and in 2 of 2 with it armed, so the test is F7, "The load crash, sitting 7": three starts with the watch armed and the guard on. Sitting 7 (2026-12-07): three starts by CONTINUE with the load watch armed and `bSet3DGuard` 1 passed, where two of two crashed without the guard. Closed as the 22:19:58 line's write; a fault at 0x00AA939F with the guard on reopens it. Read by the heavy lane the same day (F7, "The load crash, closed", item 1): in sitting 7's second start the word at the node + 0xCC, where `Set3D` writes, was 0x40000E9C, the size word of a free block behind a block of 0x14 bytes, which is the layout this fault needs; the guard skipped the write. This line's own final-pass test (loads through the main menu's list in both profiles) is withdrawn; the 22:19:58 line's decision holds for it. Final pass (2026-12-07): no fault at 0x00AA939F in three starts of the copy with the guard on; see the 22:19:58 line |
| 2026-12-07 16:20:25 (game started 16:11:24, playtime 8:59; written by the medium lane in the final pass's rehearsal, Part A item 10) | the copy as frozen for Part B but `Probe.sForm` not yet emptied; NVCombat 37 with the guard; `S0Frame` loaded by console | access violation in JIP LN's `StrCompareCS` under `Tile::GetComponentFullName`, `Cmd_GetActiveUIComponentFullName` inside a `Let` of a script function (runtime script FF0023B0), called by JIP's `MenuHandleMouseoverHook` event; the stack names the pause menu's load list (`MenuRoot/StartMenu/NOGLOW_BRANCH/saveload_container/lb_saveload_template_item`) | none of ours: NVCombat is not in the call trace, and no `[NoDelete] MU` script registers a menu or mouseover handler. Mods whose scripts call `GetActiveUIComponentFullName` in a handler: Pip-Boy UI Tweaks, Local Map Overhaul, Challenges Tracker, ySI Assorted Fixes, B42 Recoil (pattern editor); which one ran was not read | the driver had the load list open and pressed Esc to close it; at that moment the user switched windows (the user, 2026-12-07: "tam araya girdim"); the game's cursor stood on LOAD. Files: `reference/wildcard/final/rehearsal/crash/` | not tried; the final pass's leg 5 closes no list by Esc (each list click loads a save), and the user does not switch windows during a driven take. Read by the heavy lane at the verdict (2026-12-07): the 10:55 line's fault a second time (the same function on the same tiles), so the stop rule sends it up. Nothing of ours is on the trace, and leg 5's thirty list clicks in the copy passed. The list's by reading; which of the five mods' handlers ran is not read. Nothing is changed and no step is stopped: the game is paused in that menu, so the cost is a new start. A third time in the user's play goes to the heavy lane, which then reads the handler's script |
| 2026-12-12 about 00:28 (game started 2026-12-11 22:46:49, playtime about 1 h 41 min; written by the medium lane 2026-12-12) | the copy as after G1's swap (`docs/feature-plan.md`, G1, "The swap, taken"), Dragbody on, default heap 800 MiB; the user's own play, no tool attached | not known: a freeze, no crash log (the user ended the game in Task Manager after 2 to 3 min of a loading screen that did not answer), no minidump, no Windows hang report | not known; NVCombat's log has no fault and its 10 s sight line stops at 6070.352 s (00:27:59), after an interval of 10.8 s; `falloutnv_error.log` and `falloutnv_havok.log` end in the middle of a line (their buffers were lost at the kill), the last havok lines Strip sidewalk and road models | the door from the Lucky 38 to the Strip: `Autosave - 4` written at 00:27:35 (7.4 MB, normal size), then the load; six save loads in the session before it (the last at 00:20:38). Logs in `reference/wildcard/crash/20261212/` (not tracked) | not on purpose. Fits the 2026-12-01 00:28 chain (a load into an exterior, the main thread stops) but nothing shows it without a dump. Next time: in Task Manager, Details, right click `FalloutNV.exe`, "Create memory dump file" before "End task"; the dump goes to the heavy lane with `tools/mdmp_read.py`. A second freeze in a load with a dump: heavy lane (the heap's size, the Tick Fix's lock keys) |

The final pass comes after the last step and before the new character. Its detailed plan was written on
2026-12-07 and is `docs/final-pass.md`: the parts and their lanes, the try for each line of the register, the
common path that a driver runs in both profiles, the pass rule. Where that file and the parts below or the
register's last column differ, that file holds. It differs in these points: a try is made in the original
profile only inside the common path, or when a lab try crashed in the copy; the lamp is not shot at again and its
repair is not carried into the original profile; the 12:09 line's set 6 runs with the frozen set as it is; the
12:16 line is not tried; the new character's first sitting is the pass's last check. Run on 2026-12-07; the
verdict of that night (`reference/wildcard/final/RESULT.md`): the copy passes, with no crash and no freeze in
three starts of the copy. The original profile was not driven: the start meant for it ran in the copy's profile,
and it is not run again (`docs/final-pass.md`, decision 19), so "in both profiles" below and in the register
reads "in the copy". The heap stays at 800 MiB (decision 20). Left: the new character's first sitting, in the
copy, and the log read after it. The parts as decided before
that plan:

- The set of changes is frozen: nothing is added, removed or changed after it starts.
- Every line of the crash register is tried on purpose in the copy and in the original profile (for the 10:55
  line: the pause menu's load list, thirty clicks on autosave rows in each). The load crash's three lines
  (2026-12-06 21:23:57 and 22:19:58, 2026-12-07 00:45:46) are an exception, decided 2026-12-07
  (`docs/feature-plan.md`, F7, "The load crash, closed", items 3, 4 and 6): no try in the original profile; in
  the copy sittings 6 and 7 are the tries while the plugin is version 37, else one console load of `L2219`. Lab
  sessions start from a save without our marker (`F3Lab` by console load), each start reads the guard's
  "installed" line in `NVCombat.log`, and a guard line for a reference other than FF0023E5 is noted.
- A record-level conflict check of the plugins the work added or changed against the list (FNVEdit, read only;
  `tools/esp_overlap.py` for a count). The list's own load order is kept.
- One long driven session in each profile on the same path (travel through cell changes, fights, the Pip-Boy,
  thirty saves and loads), with the crash logs and the frame times compared.
- The default heap: `tools/fnv_heap.py watch` runs through that session in both profiles. The copy has 800
  MiB since 2026-12-01 (an MU copy of `nvse_config.ini`; the list and the original profile have 400), decided
  after two freezes at the limit: first 600, then 800 the same night, because at 600 the heap's committed
  memory reached 97 % in the load of `coc Goodsprings` (`docs/feature-plan.md`, D1, "The check at 600 and 800
  MiB"). The Tick Fix's lock keys that the installed DLL does not read stay unread (D1, "The web search and the
  three repairs"). The long session's numbers, used and committed, say whether 800 holds over many cells, and
  whether the keys need a decision after all.
- The copy passes when it does not crash where the original does not. Then the new character, with nothing
  added or removed after.

Frame time is compared between warm passes: the second run of a session against S0's (median 16.68 ms, p95
16.80, p99 16.92, largest 41.08, four frames over 33.4 ms). The first run after a start has extra spikes of
its own (54.7 ms in S1).

Every second pass from S0 to S3b has those four frames and no other over 33.4 ms (read again on 2026-11-27
from the seven `rtss.csv` files). Two are the console steps before the rifle, at 55.6 to 56.0 s and 56.8 to
57.2 s. The second is the pass's largest: 41.1 ms in S0, then 42.1, 43.6, 42.6, 42.5, 42.3 and 44.2 in S3b.
The first was 34.0 to 36.8 ms, and 41.3 in S3. So the same frame differs by several ms from pass to pass,
and one S0 pass is one sample. The other two come as a pair 65.5 to 65.7 s apart (ten pairs in the first and
second passes, mean 65.56 s; 2^16 ms is 65.536 s). The pair's place in the pass moved from 18 to 19 s and 84
to 85 s (S0 to S2) to 29 to 34 s and 94 to 99 s (S2b to S3b), while the console frames stayed where they
were. So the pair follows a timer of about 65.5 s, not the input. It was called autosaves until S3b; an
autosave written 19 s into S3b's second pass came without a long frame. S0 has the pair, so it is the list's
own. What the timer is was not read.

Decided 2026-11-27 (Claude): in a second pass a stop event is a median or p99 more than 0.1 ms over S0's, a
frame of 50 ms or more, a fifth frame over 33.4 ms, or a frame over 33.4 ms that is neither a console step
nor one of the pair. S3b's 44.16 ms is not a stop event.

Added 2026-12-01 (Claude, after F3 step 3): the counted pass is a second pass only when the save was loaded
again from the pause menu, which takes about 2 s. A console `load` takes 21 to 60 s and reads the place again
from disk; a pass after it is a first pass and has the Shift+W spike. F3 step 3's three passes all came after
console loads and all had that frame at the same size (36.0 to 37.7 ms at 27.0 s), with `[Squad]` on and off, so
that stop was lifted (`docs/feature-plan.md`, F3, "After step 3"). No second pass by this method has been taken
since D1 and the 800 MiB heap; F3 step 4 takes the first.

Added 2026-12-13 (heavy lane, after N-C of the needs-on pass): the Shift+W frame is not a stop event in any pass
while it is one frame under 50 ms on view 1's Shift+W leg (24.8 to 28.8 s of the script), and it is not counted
among the frames over 33.4 ms. The 33.4 ms line runs through its usual size: in counted passes it was 33.8 and
35.1 ms on 2026-12-02 (layer on and off; a third pass had none), 36.0 to 37.7 ms in F3 step 3 and 35.6 to 36.8
ms in the needs-on profile on 2026-12-13; the copy's pass 2 of 2026-12-07 had a largest frame of 31.79 ms whose
place was not written down. The final pass's reload also takes 16 to 26 s with its dialog, not 2 s, so its pass 2
reads the place from disk again. On that leg a frame of 50 ms or more, or more than one frame over 33.4 ms, in a
counted pass is a stop event as before.

The first pass's spike on the Shift+W leg is the list's own and is not a stop event (decided 2026-11-26 from
the `rtss.csv` files and frame logs of S0 to S3). It comes in the first pass of a game session and in no
second pass, at one place on the path: S1's first pass, with every layer off, has 51 ms in the frame log at
-67,382 / 1,679 (35 ms in RTSS, 25.8 s); S2b's 70 ms at -67,522 / 1,718 (69 ms, 25.7 s); S3's 68 ms at
-67,544 / 1,724 (67 ms, 27.5 s; later because that sprint built more slowly). S0's first pass, before
NVCombat was in the copy, has a frame of 149 ms at 26.4 s and 54 frames in that second
(`s0/run-interrupted`; that pass kept one sample a second and no position). S2's first pass turned at FOV
65, took another path and has no gap there (44 ms at 28.3 s elsewhere). What loads at that place was not
read. A gap on that leg in a first pass is written into the Log and nothing more. In a second pass it is a
stop event like any other.

Not a fault with version 7: a line in `NVCombat.log` that a value is outside its design range (version 7 holds
the ranges of the FOV 65 design, and the value applies). Version 8 holds the FOV 90 ranges, so with the copy's
values it writes no such line.

## What the list holds (facts, read on 2026-11-26)

The handoff named two overlapping mods. The enabled set of the profile (1,037 mods) holds more:

| Area | List mod (enabled) | What it does | How it does it |
|---|---|---|---|
| Camera | Advanced 3rd Person Camera 1.02 | rest position 63 right, -21 up, 180 back (the engine reads 179); shoulder swap on X | a script writes the engine's camera settings every frame, the same settings NVCombat writes. Its Stewie fragment `A3PC_Tweaks.ini` sets `bNoScrollwheelPOVChange = 1` (the main INI has 1 too) and `bOnlyChangeCameraHeightIfPOVKeyHeld = 0` (the main INI has 1) |
| Camera | FOV Slider (`FOVSlider.ini` in `Wild Card Base INI Tweaks`) | world FOV 90, first-person FOV 80, Pip-Boy FOV 65 | game settings |
| Camera, first person | Smooth True Iron Sights Camera, Aim Transition Patch (a DLL), Iron Sights Aligned, B42 Weapon Inertia | first-person aim | not read |
| Movement | Walking Inertia 2.0 | a speed ramp at the start; no stop (`bStoppingInertia=0`); sets `fMoveBaseSpeed` 80, `fMoveRunMult` 3.73 (run 298), `fMoveSneakMult` 0.55 | a script writes the player's SpeedMult (`SetSpeedMult`) and a run-speed perk |
| Movement | True Movement 1.51 with the "More Subtle Effect" config | speed on slopes, jump momentum, sinking in water | a script writes SpeedMult, actor velocity and gravity |
| Movement | 360 Movement 1.2 with NV Compatibility Skeleton 13, Diagonal movement and their patches | the body turns toward the travel, holstered and sneaking | rotates skeleton nodes; the heading stays the camera's |
| Movement | Enhanced Movement 1.25a | sprint on Shift, bonus 80 %, 7 AP per second, drains water; the sprint factor times 1 + (Agility - 5) x 0.02 for the player (`bAgilityAffectsSpeed=1`, `iAgilityMultiplier=2`) | the perk `EMPerkSprintSpeed`, as in 1.43; the Agility term is in `EnhancedMovementSprintScript` (`Player.GetAV Agility`, worked out when the sprint starts), read 2026-11-26 |
| Movement | Stewie's Tweaks 9.70, `bAgilityScalesMovementSpeed` (1 in the main INI and in `SweetStewie.ini` of `Sweet Config Prescriptions`; `fAgilityMovementSpeedMult` 0.025, player and people) | walk and run times 1 + (Agility - 5) x 0.025 | `WritePatches`, called from its `NVSEPlugin_Load`, writes a call to its function (DLL offset 0x72C0) at 0x885B88 and at 0x647F29 and 0x647F71 inside the run formula. The function calls the game's walk formula 0x647D10 by address, not the call's previous target. `NVCombat.dll` loads before `nvse_stewie_tweaks.dll`, so Stewie's call replaces NVCombat's. Read from the DLL and its PDB |
| Movement | Stewie's Tweaks, `bMovementPenalties` (1; values in `SweetStewie.ini`) | the player's speed by direction (backward 65 %, backward diagonals 60 %, sideways and forward diagonals 90 %), while aiming 70 %, melee aim 60 % | hooks at 0x941985 and 0x9418A8 in the player's control function; they read the movement word of the keys and scale a speed factor of the game (0x11A3B3C) |
| Animation | Enhanced Locomotion, 3rd person Movement Animations Overhaul, 3rd Person Animation Fixpack, NPCs Sprint kNVSE | movement clips through kNVSE | |
| Pip-Boy | PipBoy 3000 Remastered (with the T4 body fix and recolor), Vanilla Style Pip-Boy 3000 | the wrist device | `meshes\pipboy3000\` |
| Pip-Boy | No More Pip-Boy Glove (an ESM), Pip-boy Glove Remade | the glove | |
| Pip-Boy | Pipboy Holo Panel 1.22c | in power armor the Pip-Boy is a holo panel (`PowerArmorOnly=1`); it has a switch `HandHeldSupport` for the Pip-Boy 2500, off | scripts, own meshes and animations |
| Pip-Boy | B42 Dynamic Pip-Boy, Pip-Boy Screen Always On, Instant and Faster Pipboy (two `pipboy.kf` files), High Resolution Screens (a DLL), Configurable Pip-Boy Light Color | buttons, the wrist screen in third person, the raise animation, screen resolution, the light | |
| Needs | Hardcore Forever (`Player.SetHardcore 1` at every load), Hardcore Needs Rearranged (HUD), Sleep Wait Hardcore Needs, HealingSystems (doctors and detox add to the needs), Enhanced Movement's water drain | | |
| Crosshair | JAM - Just Assorted Mods, module JDC, with `JDC fix` and `JAM Patch - For the dynamic crosshair` | a crosshair that widens with the spread; a mode per state (weapon out, sighting, scope, holstered, by view) | a script sets HUD values every frame from 18 globals; `Config\JustMods.ini`, `[JDC]` (decision 15) |

- Mods that keep settings write their INI in place, in the list's mod folders, when the game starts or a
  setting changes. On 2026-11-26, 27 such files carry that day's times (14:41, 16:14, 16:53, 16:54, 17:44),
  among them `JustMods.ini` and the main `nvse_stewie_tweaks.ini`. Whether a value in them changed is not
  known: the backup of S0 holds the profile, not the mod folders. A file an MU mod provides is written in
  the MU mod instead.
- The list's INI tweak mods win over the mods' own INIs: `FNV Wild Card Hardcore INI Tweaks` (it holds the
  `EnhancedMovement.ini` the game reads: `bUseINI=1`, bonus 80, `bWeaponPenalty=1`, `bArmorPenalty=1`,
  `bStrengthRequirements=0`, `bDrainAP=1`, `iAPCost=7`, `bDrainH2O=1`, `bEnableDiaMove=1`,
  `iCompanionSprint=1`), `Wild Card Base INI Tweaks`, `Rose FNV INI Tweaks`. Before reading a setting, find
  which mod's copy wins: the line nearer the top of `modlist.txt` has the higher priority.
- Stewie's Tweaks reads its main INI (`FNV Wild Card Hardcore INI Tweaks`) and then every file in
  `NVSE\Plugins\Tweaks\INIs\` (`bMultiINISupport = 1`; 19 enabled mods bring such a fragment), and a
  fragment's value replaces the main INI's. A Stewie setting is therefore read from both places. The list
  has `bNoScrollwheelPOVChange = 1`, `bNoTurningAnim = 1`, `bBetterAutoWalk = 0`. Other Stewie tweaks on in
  the list and off in `lab` that touch moving: `bOverencumberedTweak`, `bDoubleJump` (with `iMaxJumpCount =
  0`), `bRepeatJumping`, `bJumpWhileAiming`, `bAgilityScalesJumpHeight`, `bSpeedMultScalesJumpHeight`,
  `bCrippledLegsScaleJumpHeight`, `bMoveDuringOpenPipboyAnim`, `fWadingMovementMult = 0.5`. None was read.
- 51 NVSE plugin DLLs load, 52 with NVCombat. Who owns NVCombat's sites after all plugins have loaded (S1):
  NVCombat, at every site it patches (world FOV, camera rotation chained to JohnnyGuitar, 16 of 16
  SetCameraFOV calls, the run formula, 12 of 12 PickAnimations calls, 5 of 5 speed reads, the mover's
  vtable entry chained to kNVSE), except the walk formula (Stewie's Tweaks, decision 8). `fov_base` reads
  90 in every view: FOV Slider sets `fDefaultWorldFOV`, the setting NVCombat reads.
- The profile keeps its own saves and INIs (`LocalSaves=true`, `LocalSettings=true`; 14 saves in its `saves`
  folder). The `overwrite` folder is shared by all profiles. Before S0 it held 180 files: 175 cell offset
  caches and 5 settings files (`Config\kbqd\KBQuickDisplay.ini`, `Config\zebumper\zebumper's cross mods
  config.ini`, `NVSE\Plugins\improved_console.ini`, `kNVSE.ini`, `supNVSE.ini`).
- MO2 runs Root Builder in copy mode with redirect. At every start it copies `overwrite\Root` into the game
  folder; at exit it moves every new or changed file of the game folder to `overwrite\Root` and puts its
  backup back. So the logs of a run (`nvse.log`, `NVCombat.log`, the frame log) are found in
  `overwrite\Root`, and so is the 4GB-patched `FalloutNV.exe` (decision 11). The game folder itself holds
  the unpatched exe between runs.
- The console opens with Right Ctrl (`iConsoleKey = 157` in the winning `nvse_stewie_tweaks.ini`). Pasting
  works, but a quoted argument is split, so a save is loaded through the menu.
- The list writes an autosave about once a minute into ten slots, so an autosave of the copy does not last.
  Test runs start from the hard save `Save 2   Spike  Goodsprings  00 17 07`.
- Wabbajack removes files that are not part of the list when the list is installed again or updated; names
  with `[NoDelete]` are kept. This is the list's own convention (`[NoDelete] Stock New Vegas`); the rule
  itself is from memory of Wabbajack's documentation and was not read today. Do not run Wabbajack on this
  folder again without a copy of the profile and of the `[NoDelete] MU` mods elsewhere.
- The plugin: since S3b (2026-11-27) the copy's `[NoDelete] MU NVCombat` holds version 8 (SHA-256 starts
  C5EE1B9A82F9E2ED, equal to `plugin/dist/NVCombat/NVSE/Plugins/NVCombat.dll` and `plugin/build/prev/NVCombat.v8.dll`).
  Version 7 is kept as `plugin/build/prev/NVCombat.v7.dll` (B4B15E01EFB2126A). The INI last used in `lab`:
  `D:\Projects\NVCombat-archive\lab-backup\mods-config\NVCombat\NVSE\Plugins\NVCombat.ini`.
- The game's needs rates are three game settings found in the exe image: `fHCStarvationRate`,
  `fHCDehydrationRate`, `fHCSleepDeprivationRate`. Their values and whether zero stops the needs are not
  tested. The list sets game settings through Stewie's Tweaks files of this form:
  `NVSE\Plugins\Tweaks\GameSettings\<name>.ini`, section `[GameSettings]`, `name=value`.

## Per feature: what happens to the list's mod

| Our work | In the copy | The list's mod | Why |
|---|---|---|---|
| Rest camera 38 / -15 / 179, third-person FOV 90 (decision 12; 215 and 65 until S2 was judged) | NVCombat `[Camera]` on | Advanced 3rd Person Camera unticked | Both write the same engine settings every frame. A3PC could hold our three numbers, but the aim camera needs `[Camera]` on (`aimLayer = aimEnable && camEnable` in `main.cpp`), and A3PC has no FOV. Lost: A3PC's glide between first and third person, and the shoulder swap on X (decision 13). |
| Aim camera (forward move to 45 units, aim FOV 50.2 and 40.4, 0.154 s in, 0.275 s out) | NVCombat `[Aim]` on | none has it | The piece no list mod has. First person keeps the list's FOV 90 and its aim mods. |
| Speeds: walk 119, run 266 for people | NVCombat `[Move]` on, `iActors=1` | Walking Inertia unticked (it also set base 80 and run 3.73) | The hooks set people only; game settings would change creatures too. Creatures go back to the data files' 77 x 4. |
| Sprint 431 | Enhanced Movement stays; `iSprintSpeedBonus=62` in an MU copy of its INI | configured | 1.25a uses the same perk as 1.43, so step M2 finds the sprint the same way (read from its scripts; not run). AP cost stays the list's 7: the list has its own bullet time on Action Points, so the placeholder "no cost until feature 5" does not apply here (Claude). |
| Start and stop with weight (M2) | NVCombat `[Weight]` on | Walking Inertia unticked | Two ramps on one speed would add up. M2 also has the stop, which the list does not. |
| Speed by Agility | NVCombat `[Agility]`, version 8, from S3b on | Stewie's `bAgilityScalesMovementSpeed` set to 0 in the copy from S3 on; Enhanced Movement's `bAgilityAffectsSpeed` set to 0 in the MU copy of its INI from S3b on | Decision 8: left on, Stewie's tweak takes the walk formula site from NVCombat, and Enhanced Movement's term would scale the sprint a second time. Between S3 and S3b Agility changes the sprint only (Enhanced Movement's 2 % per point). |
| Shoulder swap on X | none: NVCombat's swap is built (version 8) and off, `[Camera] iSwapKey = 0`, since 2026-11-27 | Advanced 3rd Person Camera unticked since S2 (it had the swap on the same key) | Decision 13. |
| Speed while aiming (pistol 1.00, rifle 0.69 of the walk) | NVCombat `[Weight]` | Stewie's `iAimSpeedPercentage` set to 100 in the copy | Decision 9: two factors on one speed. |
| Speed by direction, melee aim | not ours | Stewie's `bMovementPenalties` stays | Decision 9. Not tested with M2: its hooks read the keys, and during M2's stop the keys are released while the body still moves. |
| Slopes, jump momentum, sinking | not ours | True Movement stays | It writes SpeedMult, which passes through the speed hooks; M2 follows the changed speed. Not tested together. |
| Turn toward the travel (M3) | built as version 11 for every third-person state (decision 6, changed 2026-11-28); repaired in versions 12 to 14 after three runs; version 14 passed its run and the user's play on 2026-11-28; version 15, built that night, repairs five findings of them and passed its run the same night; the copy holds version 15 with `[Turn] bEnable = 1` (`docs/feature-plan.md`, "P2") | 360 Movement's and Diagonal movement's plugins are off in the copy since version 15's run, when M3 became the everyday setting | They turn skeleton nodes and do not touch what NVCombat hooks. Not tested with M2: during M2's stop the keys are released while the body still moves, and 360 Movement's script reads the keys. |
| Handheld Pip-Boy 2500 | the set of `MODLOG.md` plus the clock fix | see S4 | The set uses `meshes\pipboy2500\` and its own plugin file, so the wrist replacers do not conflict by file. |
| Pip-Boy clock fix | `pipboy-clock-fix`, rebuilt against the downloaded remake | | The changed script was only run on xNVSE 6.4.9, which removed a size limit for compiled scripts; on 6.3.10 it may not compile. Then the clock stands still and the heavy lane decides. |
| Mafia's measured values | all of them are the values in `NVCombat.ini` | | Nothing is entered by hand into a list mod. |

## Rules for every step

- USER, by hand: every Nexus download (four mods in S4), every sign-in, the profile copy in MO2's dialog,
  the verdict after each step.
- AGENT (the light-lane session): edits only the copy's `modlist.txt`, `plugins.txt` and `loadorder.txt`
  (MO2 closed) and the `[NoDelete] MU` mod folders; runs the game tests itself after telling the user (the
  user does not touch the PC during a take); reads logs; writes the Log entry. It makes no design decision:
  a result this plan does not cover goes to the heavy lane.
- The backup made before S0 is at `C:\Modlists\_backup\20261126-original\`: the original profile with its
  14 saves, `ModOrganizer.ini`, the list of files in `overwrite`, and the patched exe (decision 11).
- After every run: list `overwrite` again. A new file that is a setting goes into an MU mod; the list of
  new files goes into the Log. Move `NVCombat.log` and `NVCombat_frames.csv` from `overwrite\Root` into the
  step's folder under `reference/wildcard/` (left there, Root Builder copies them into the game folder at
  every start). Delete nothing else in `overwrite\Root`, and check that `overwrite\Root\FalloutNV.exe` is
  still the patched one (SHA-256 starts 518C87F5).
- Saves made in the copy never go into the original profile's `saves` folder, and no save of the copy is loaded
  there by any way (2026-12-07): the copy's saves name plugins the original profile lacks, and a lab save that
  holds a marker placed by console (`L2219`, the lab line's autosaves of 2026-12-06 and 2026-12-07) crashes
  without NVCombat's guard (`docs/feature-plan.md`, F7, "The load crash, closed", item 7).
- Tools take the instance and the profile as arguments (`--mo2`, `--profile`): `plugin/install_mo2.py`,
  `tools/nvc_ini.py`, `tools/fnv_drive.py`, `pipboy-clock-fix/build.py` (since S4). A run is made with
  `tools/wc_run.py` (the same input each time), frame times come from RTSS through `tools/rtss_frames.py`, the
  frame log is summed up by `tools/wc_frames.py`. Still pointing at `lab`: `tools/probe_turn.py`.
- The game starts as the list starts it (MO2's "FNV Wild Card" entry), with Steam and RTSS running.
- `[Debug] bLog = 1` writes about 2.2 MB of frame log a minute. It stays on for test runs. Before the user
  plays the copy for themselves, set it to 0.

## Steps

### S0. The copy and its baseline (done 2026-11-26, passes)

The copy `[NoDelete] MU Hardcore Performance` starts and plays as the original. Its three lists and its INIs
equal the original's. Baseline: "Stop rule". `nvse.log`: 51 plugins loaded, error lines only from Main And
Pause Menus Overhaul. No crash log. Evidence: `reference/wildcard/s0/`.

### S1. The plugin's probe (done 2026-11-26, no stop-rule event)

`[NoDelete] MU NVCombat` (DLL version 7, `plugin/NVCombat.ini` as it is: every layer off, `bLog = 1`) is the
top line of the copy's `modlist.txt`, without the plugin's Stewie fragment. 26,560 camera frames, 0 faults,
frame time equal to the baseline within 1 ms, no new error kind in `nvse.log`. Site owners: "What the list
holds". Frame log: rest camera 63 / -21 / 179, FOV 90 in both views; in 12 aim episodes the three aim
signals rise in the frame in which the engine's FOV drops (to 60 with the pistol, 45 with the rifle);
`mv_calls` 1 per frame. Evidence: `reference/wildcard/s1/`. The mod stays enabled in the copy.

### S2. Camera (done and judged 2026-11-26, no stop-rule event)

Done as written below. Frame time equal to the baseline; one stall of about 100 ms at a Pip-Boy opening in
the comparison pass did not repeat in 21 later openings (decision 14). Results of every check and
the asks: `MODLOG.md`, Log, "port step S2". Evidence and the review video: `reference/wildcard/s2/`. The step
stays on in the copy. The user's verdict: third-person FOV 90, "65 looks bad" (decision 12, step S2b); the
narrow aim view stays; the shoulder swap only if cheap and without conflict (decision 13); the seated camera
against a wall is low priority and stays.

1. Untick `Advanced 3rd Person Camera` in the copy. `NVCombat.ini`: `[Camera] bEnable = 1`, `[Aim] bEnable =
   1`, values as in `plugin/NVCombat.ini`. Add the plugin's Stewie fragment to the MU mod (S1 left it out:
   `install_mo2.py` without `--no-tweaks`). With A3PC unticked its own fragment goes too:
   `bNoScrollwheelPOVChange` stays 1 (main INI and our fragment), `bOnlyChangeCameraHeightIfPOVKeyHeld`
   goes from 0 to the main INI's 1; write what the wheel and the held view key do, it is not a fault.
   In `NVCombat.log` the walk formula site still names Stewie's Tweaks: expected until S3 (decision 8).
2. Checks, by frame log and screenshots: rest framing (side 38, height -15, chase 215, FOV 65); the aim
   cycle with pistol and rifle (`u` to 1, FOV 50.2 and 40.4, forward move); first person keeps the list's
   FOV in every frame; the view key both ways; the Pip-Boy in third person; a talk; sitting; a scoped
   weapon; sneak and aim; aim with the back to a wall; the list's bullet time while aiming (the camera
   runs on real time: write what is seen, it is not a fault); first-person aim as before S2.
3. One review video for the user, about a minute: rest, walk, aim in and out with both weapons, a fight.
4. Known and accepted until the user says otherwise: X no longer swaps the shoulder; the third-person
   picture is narrower than the list's (65 against 90).
5. Asks for the user: is 65 right next to the list's first person at 90; is the shoulder swap missed.

### S2b. Camera at FOV 90 and the crosshair (done and judged 2026-11-26)

Done as written below. The user picked R1 (38 / -15 / 179), the start zoom (2.135 / 2.716), `fInTime` 0.154,
crosshair X1 (thin lines 8-24 x 3, lines while aiming too) and no crosshair without a gun in the hands.
`[NoDelete] MU Settings` holds the MU copy of `JustMods.ini`. Found: the size globals reach the HUD only with
`set JDC.iSettingUpdate to 1` (or a load); a dot is as large as `JDCWidth` (one pixel at 3, five at 8). Frame
time: one spike of 69 ms in the first of two passes, not in the second (`MODLOG.md`, Log; for the heavy lane).
Evidence: `reference/wildcard/s2b/`.

The DLL stays version 7 and no list mod is ticked or unticked. For the camera only values of the copy's
`NVCombat.ini` change, with `tools/nvc_ini.py`, while the game runs. For the crosshair the console sets
globals during the test, and at the end one MU mod is added (item 9). From `Save 2`, standing where it
loads, third person, the save's pistol, the rifle from the console as `wc_run.py --rifle` adds it.

1. Set the start values of decision 12. `NVCombat.log` then notes values outside the design range: expected
   ("Stop rule").
2. Stills, full size, same spot and heading. For each of three rest settings (side / height / distance) the
   rest picture, full aim with the pistol and full aim with the rifle: R1 38 / -15 / 179, R2 50 / -20 / 179,
   R3 63 / -21 / 179 (the list's). Nine stills. Then at R1 the two aims with two weaker zooms: Z2
   `fZoomPistol` 1.73 and `fZoomRifle` 2.41 (aim FOV 60 and 45, the first-person sights of the two test
   weapons in S1's log) and Z1 1.36 and 1.73 (72.7 and 60.1, what the copy had after the FOV change). Four
   stills. From the frame log at each full aim: `u` 1, `fov_out`, `b_dd4`, `advance`.
3. One sheet for the user: a row per rest setting (rest, pistol aim, rifle aim) and a row with the three
   zooms at R1, each picture labelled. One clip of about 20 s at R1 with the start zoom: walk, run, a turn
   at rest, aim in and out with both weapons.
4. Checks at R1: the view key both ways and one Pip-Boy opening (first person keeps the list's FOV, no
   frame with another FOV at the switch); one `wc_run.py` pass as the warm pass for the stop rule.
5. Asks for the user: which rest row; which zoom; is the aim-in too abrupt. If it is, show `fInTime` 0.20
   and 0.25. The light lane sets what the user picks inside these ranges: side 34 to 66, height -23 to
   -11, distance 160 to 215, `fZoomPistol` 1.36 to 2.135, `fZoomRifle` 1.73 to 2.716, `fDistance` 35 to 60,
   `fInTime` 0.154 to 0.25. A wish outside them goes to the heavy lane.
6. Write the chosen values into the Log, into `plugin/NVCombat.ini` and into the two tables of
   `docs/camera-design.md` ("Rest camera", "FOV"). Back the copy's `NVCombat.ini` up next to the Log's
   evidence: `install_mo2.py` writes the template over it.
7. The crosshair (decision 15), with the camera values of item 5. The modes and sizes are globals, so the
   console changes them while the game runs (`set JDCModeSighting3rd to 2`); no file changes during the
   test. For four settings, with the pistol: a still standing with the weapon out, a still at full aim,
   and a frame from a short run with the weapon out. X0 the list's. X1 thin lines: `JDCLengthMin` 8,
   `JDCLengthMax` 24, `JDCWidth` 3. X2 as X1 with a dot while sighting: `JDCModeSighting3rd` 2 (the start
   values). X3 a dot for both: `JDCModeOut3rd` 2 and `JDCModeSighting3rd` 2. Twelve pictures as a second
   sheet. Then with `JDCModeHolstered` 0: one still holstered, one with fists raised, one with a grenade
   in the hand.
8. Asks for the user: which crosshair row; without a crosshair while holstered, unarmed and with melee and
   thrown weapons, or a dot there (`JDCModeHolstered` 2). A wish the eight modes and the size values cannot
   give (another shape, a crosshair that shows only over a target) goes to the heavy lane.
9. Create `[NoDelete] MU Settings`, enabled in the copy only, the line under `[NoDelete] MU NVCombat` in
   `modlist.txt`, with `Config\JustMods.ini`: a copy of the winning file with the chosen `[JDC]` values.
   Start the game again and load: the crosshair is the chosen one. Until this mod exists no JAM setting is
   changed through the MCM in the copy, because the write lands in the list's file.

### S3. Movement (done and judged 2026-11-26, no stop-rule event)

The user's verdict: the run start, the walk start and the sprint's build are too sluggish and the stop too long;
all four about half as long. Set in the copy's INI (`fAccel` 946, `fAccelSprintLow` 484, `fAccelSprintHigh`
200, `fStopTime` 0.225). Checked in the game the same night (run start 0.22 s, walk start 0.09 s, sprint at
266 after 0.52 s and full after 1.37 s, run stop 0.22 s and 30 units; no stop-rule event; evidence
`reference/wildcard/s3/halved/`) and judged right by the user; also in `plugin/NVCombat.ini` and
`docs/movement-design.md`. The stop with 360 Movement looks natural.

Done as written below. Walk 120 to 121, run 268 to 269, start 0.43 s, stop 0.43 s and 59 units, aim walk 119.5
(pistol) and 82.0 (rifle), aim during a run 0.13 s: as in `lab`. The list's direction values act with M2 on and
the stop from a backward run has no jump; 360 Movement shows no twist during the carried stop. Found: the sprint
is 439.5, not 431, because the list's Enhanced Movement scales it by Agility (`bAgilityAffectsSpeed=1`), so
Agility still changes the sprint before S3b; first-person travel is 0.84 of the run speed, and the aim strafe and
pistol backward diagonals differ from the list's values, all three the same with the plugin's layers off. Loading
`Save 2` now asks once about the missing `Walking_Inertia.esm`. Frame time equal to the baseline in the
comparison pass; the first pass had a spike of 67 ms on the same leg as S2b's. Results, numbers and asks:
`MODLOG.md`, Log, "port step S3". Evidence and the review video: `reference/wildcard/s3/`.

1. Untick `Walking Inertia` in the copy (its ESM leaves the copy's load order). The mod `[NoDelete] MU
   Settings` (made in S2b, item 9) gets a copy of the winning `EnhancedMovement.ini` at `Config\`, one value changed:
   `iSprintSpeedBonus=62`. The same mod gets `NVSE\Plugins\Tweaks\INIs\SweetStewie.ini`, a copy of the file
   in `Sweet Config Prescriptions` with two lines changed: `bAgilityScalesMovementSpeed = 0` (decision 8)
   and `iAimSpeedPercentage = 100` (decision 9). `NVCombat.ini`: `[Move] bEnable = 1`, `[Weight] bEnable =
   1`, `bLogMove = 1`, set before the game starts.
2. First, before any measurement, `NVCombat.log` after all plugins have loaded: the walk formula site must
   read "now calls ... (NVCombat)", and with a step taken a line "walk speed, player: ..." must appear. If
   the site still names `nvse_stewie_tweaks.dll`, the fragment did not win over the main INI: stop, heavy
   lane (the next candidate is an MU copy of the main `nvse_stewie_tweaks.ini` with the same line).
3. Use a new game, or the user's save after this check: Walking Inertia wrote the player's SpeedMult, and
   the value may be stored in the save. Console: `player.getav SpeedMult` must print 100. If not, write the
   value, set it with `player.setav SpeedMult 100`, and say so in the Log. Write `player.getav Agility` too.
4. Checks against `docs/movement-design.md`, "M2", "Checked in the game": walk 119 to 124, run 266 to 278,
   sprint about 431, start 0.40 to 0.46 s, stop 0.43 to 0.45 s and 59 to 62 units, aim during a run, the
   aim walk (pistol about 122, rifle 84 to 91; a value 0.70 times that means the list's aim value still
   acts). Then what `lab` never had: the run backward, sideways and on the diagonals against the forward
   run (the list's 65, 60 and 90 %), with the feet in each and a stop from a backward run (does the speed
   jump when the key is released); a slope and a jump with True Movement on; a stop, a reverse and a
   diagonal with 360 Movement on, holstered and with a weapon out (strips of frames 0.1 s apart: does the
   body twist during the carried stop); people walking in Goodsprings and one fight; a companion's sprint
   if one is at hand; AP falling during a sprint.
5. One review video for the user. Asks: the same as for `m2` in `lab`; whether the stop looks right with
   the body turned by 360 Movement.
6. In S3 Agility does not change the walk and run speed. It comes back in S3b (decision 8); S3 is not
   changed for it.
7. If the twist shows, or the feet slide or the speed jumps in a direction the list slows: write it, leave
   the step on, and hand to the heavy lane (for the twist the choice is between a shorter stop, 360
   Movement off, and building M3; for the directions, between `bMovementPenalties` off and a change of M2).

### S3b. Speed by Agility and the shoulder swap (done 2026-11-27, no stop-rule event; Agility judged right, the swap switched off afterwards)

Done as written below, in one game session. With `[Agility]` off version 8 gave S3's numbers and the sprint
431; with it on the speeds were exact and the start and stop within one frame of the table in item 3. A person
of Agility 6 ran at 272.65. The swap works on X at rest and while aiming. Frame time: the comparison pass equal
to the earlier ones except the console frame, 44.16 ms against S0's 41.08 (for the heavy lane). The user: the
Agility differences are right; the glide's speed is right, but without the weapon going to the other hand the
swap "has no point"; the heavy lane switched it off the same day (decision 13). Results: `MODLOG.md`, Log, "port step S3b". Evidence and the review video:
`reference/wildcard/s3b/`.

Version 8 passes the host test and the stub test (`MODLOG.md`, Log, "NVCombat version 8"). The game has never
run it: the call of the game's Agility function and the swap key are first seen here. S4 may go before or
after this step.

1. Game and MO2 closed. Copy the copy's `NVCombat.ini` aside. Install the DLL with `python
   plugin/install_mo2.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance"`
   (without `--ini` it keeps the INI of the MO2 mod); `--status` must show the DLL of `plugin/dist` (the
   hash in the Log). Add the new keys with `tools/nvc_ini.py set`: `Camera.iSwapKey=45`,
   `Camera.fSwapTime=0.25`, `Agility.bEnable=0`, `Agility.fRunPerPoint=0.025`, `Agility.fWalkPerPoint=0`,
   `Agility.fAccelPerPoint=0.06`, `Debug.iProbeSwap=0`. In the MU copy of `EnhancedMovement.ini`
   (`[NoDelete] MU Settings\Config\`): `bAgilityAffectsSpeed=0` (decision 8). Stewie's
   `bAgilityScalesMovementSpeed` stays 0.
2. First a pass with `[Agility]` off, from `Save 2`. `NVCombat.log` must hold "NVCombat 8", "Agility read:
   the function at 0x0066EF50 starts as expected", the site owners as in S3, no "outside the design range"
   note and no FAULT. Takes F03a and F03s1 as in S3's halved check: walk 120 to 121, run 268 to 269, run
   start 0.22 to 0.23 s, run stop 0.22 s and 30 units, as version 7 gave. The sprint is now 431 (`spd_run`
   430.92), not 439.5: that is Enhanced Movement's term off. In the frame log `mv_agi` is 0, `mv_agi_acc` 1,
   `cam_side` 38 and `console` 0 in every row. Then the two `wc_run.py` passes for the stop rule. If a walk,
   run, start or stop differs from S3's, or the log says the function does NOT start as expected: stop,
   version 7 back (`plugin/build/prev/NVCombat.v7.dll`), heavy lane. A sprint that still reads 439.5 means
   Enhanced Movement did not read the MU file: write it down, it is not a stop event.
3. `Agility.bEnable=1` with `nvc_ini.py` while the game runs. Read `NVCombat.log` before anything else: a
   line "run speed, player: ... Agility 6, x 1.0250 = 272.65" and no FAULT. A FAULT "in the Agility read":
   `bEnable=0` at once, stop, heavy lane. Write `player.getav Agility` and `player.getbaseav Agility`. Then
   at Agility 1, 5 and 10 (`player.setav Agility n`; `getav` again, and the log's "player's Agility a -> b"
   and the column `mv_agi` say what the plugin read): walk, run, sprint, a run from standing, a stop from a
   run, a sprint from standing. Expected, computed from the rule with S3's halved weights; S3's own readings
   lay within 0.01 s and 1 unit of the Agility 5 column, the two sprint times 0.03 to 0.05 s under it:

   | | Agility 1 | Agility 5 | Agility 10 |
   |---|---|---|---|
   | Walk (engine's speed) | 119 | 119 | 119 |
   | Run (engine's speed) | 239.4 | 266 | 299.3 |
   | Sprint (engine's speed) | 387.8 | 430.9 | 484.8 |
   | `mv_agi_acc` | 0.76 | 1 | 1.30 |
   | Run from standing, 10 to 90 % | 0.27 s | 0.22 s | 0.19 s |
   | Stop from a run, 90 to 10 % | 0.30 s | 0.22 s | 0.17 s |
   | Stop from a run, units after 90 % | 36 | 30 | 26 |
   | Sprint from standing: the run speed after | 0.65 s | 0.55 s | 0.48 s |
   | Sprint from standing: the full sprint after | 1.63 s | 1.38 s | 1.20 s |

4. Agility set by the console and then W: the run has the new speed from the first second, without a weapon
   draw or a load (`spd_run`, and "player's cached speeds cleared" in the log).
5. One person of the town, after a load made with `[Agility]` on (a person's speeds are calculated at the
   load; a switch while the game runs reaches only the player at once): its Agility from the console and its
   run speed from the frame log's `npc_spd_run`, expected 266 x (1 + (Agility - 5) x 0.025); `npc_spd_walk`
   119.
6. The shoulder swap, third person: X at rest (the log has "shoulder swap at frame n (key): to the left
   shoulder", `cam_side` goes from 38 to -38 in 0.25 s, a still of each shoulder), X again; at full aim with
   both weapons on the left shoulder (a still each: is the head or the weapon in the way of the target); with
   a wall on the left; X during a view switch; X with the Pip-Boy up and in first person (no swap is
   expected: the plugin does not own the camera then); the console opened, x typed, closed (no swap line).
   If X does nothing: `Debug.iProbeSwap=1`. If that swaps, the key is not read (write `swap_key` while X is
   held); if not, the swap itself fails. Write what else in the list reacts to X.
7. One review clip: the same run, start and stop at Agility 1, 5 and 10 next to each other; a sprint start
   at 1 and 10; the swap at rest and at aim. Asks: is the difference between 1 and 10 right, too small or
   too large (speed, and start and stop apart); is the swap wanted as it is. The light lane sets what the
   user picks inside `fRunPerPoint` 0 to 0.04, `fAccelPerPoint` 0 to 0.12, `fSwapTime` 0.15 to 0.4, and
   `iSwapKey` 0 if the swap is not wanted. A wish outside that goes to the heavy lane.
8. At the end load `Save 2` again, so the character has its own Agility; the list's autosaves of this
   session hold the test values and are not for play. Write the chosen values into the Log,
   `plugin/NVCombat.ini` and `docs/movement-design.md` ("Agility").

### S4. Handheld Pip-Boy 2500

1. USER downloads, the same files as in `lab` (`lab-backup\mods-config\*\meta.ini` names each archive): A
   Familiar Friend - Pip-Boy 2500 v12 (Nexus 38844), YAPR 0.6h (70342), Handheld Fixes 0.1 (76009: Animation
   Fixes, Thumbless Anims, PipBoy 2500 ESP, YAPR handheld ini), Pip-Boy 2500 - High Poly Remake 2K v1.0
   (99764). If a page offers a newer file, take the version named here and write down the newer one.
2. AGENT installs them as `[NoDelete] MU` mods in `lab`'s order (lowest first): A Familiar Friend (its own
   plugin left inactive), YAPR, Animation Fixes, Thumbless Anims, PipBoy 2500 ESP, YAPR handheld ini
   (`iRemoveMode=0`, `bHandHeldMode=1`, `bAllowLight=1`), the remake, then the clock fix built by
   `pipboy-clock-fix/build.py` against the downloaded remake (it stops if the script's hash differs).
   `pipboy2500_newfeat.esp` is the only new plugin file; it goes last in the copy's load order.
3. Unticked in the copy for the first test: `[VO] [2K] [INI] Pipboy Holo Panel ESPless` and its config mod,
   `B42 Dynamic Pip-Boy - Bouncy Natural Buttons - Espless`, `[1k-] [O] [INI] Pip-Boy Screen Always On (No
   Plugin)`. Left on: the Pip-Boy 3000 replacers and the glove mods (no shared file with the set), No More
   Pip-Boy Glove, Instant and Faster Pipboy (the set sits above it and wins the two `pipboy.kf` files if it
   carries them; write the real conflict list from MO2 into the Log), High Resolution Screens, the light
   colour mod, Pip-Boy UI Tweaks.
4. First load: `nvse.log` must hold "script file successfully precompiled" for `PB25K_Clock_Update.txt` and
   no "Failed to precompile" line. If it fails with the fix: try once with the clock fix unticked (the
   remake's own script). Write both results. A clock that does not turn does not stop the step; the device
   itself decides.
5. Checks: the five of `MODLOG.md`, "Handheld Pip-Boy 2500 set", and the clock readings R1 to R4 of "Check
   of the changed clock script". Added for the list: the skin of the hand on the device (the list has a Type
   4 body); the device opened in third person with the body turned by 360 Movement; the forearm in three
   armors; the Pip-Boy in a suit of power armor from the console on a throwaway load (with the holo panel
   off the big hands hold the device: write what is seen).
6. Second test, only if the first passes: the two Holo Panel mods on again with `HandHeldSupport=1` in an MU
   copy of `PipBoyHoloPanel.ini`. Its own notes ask for `pipboy2500_edisleado.esp` to be off (it is) and say
   the device vanishes once when armor is changed with the menu open. If the handheld works outside power
   armor and the panel inside it, it stays on; otherwise it stays off.
7. One review video for the user.

### S5. Needs off (done and judged 2026-11-27, no stop-rule event)

Found in the step: the engine spells the sleep value `SleepDeprevation` (item 2's `SleepDeprivation` is rejected);
the needs go to 0 at the load instead of staying where they were (item 3); the wait menu allows at most 8 hours
with the settings at 0, so item 3's 24 h were three waits of 8 h.

1. `[NoDelete] MU Settings` gets `NVSE\Plugins\Tweaks\GameSettings\MU_NoNeeds.ini`: `[GameSettings]`,
   `fHCStarvationRate=0`, `fHCDehydrationRate=0`, `fHCSleepDeprivationRate=0`. The MU copy of
   `EnhancedMovement.ini` gets `bDrainH2O=0`. An MU copy of the winning `HealingSystems.ini` gets
   `bDoctorHealingAdvancesNeeds=0` and `bDoctorRadRemovalAdvancesNeeds=0`.
   Since 2026-12-07 (`docs/final-pass.md`, decision 16, Part A3) the three files are in `[NoDelete] MU Needs Off`
   (on in the copy, off in `[NoDelete] MU Hardcore Performance Needs On`); MU Settings' `EnhancedMovement.ini`
   has the list's `bDrainH2O=1` and the Needs Off copy has 0.
2. Before the change, in the copy: console `GetGameSetting` for the three rates (write the values), and
   `player.getav Hunger`, `Dehydration`, `SleepDeprivation`.
3. After: the three rates print 0; wait 24 game hours with the wait menu; the three values are what they
   were. A sprint of 20 s adds nothing to Dehydration.
4. If a value still rises: write which and by how much per game hour, and hand to the heavy lane. The next
   candidates are a small script that holds the three values at 0, and the detox penalties of
   `HealingSystems.ini`. Not chosen here.
5. Left as they are: the HUD's needs counters (they will read 0), food and water as healing items, sleep as
   healing. Hiding the counters is a later wish, not part of this step. (2026-12-07: the counters are the wait
   and sleep menu's rows; their mod is switched off in the copy, `docs/final-pass.md`, decision 15. Decided the
   same evening, not carried out yet: the Pip-Boy's H2O, FOD and SLP go in the copy, the needs-off files move to
   `[NoDelete] MU Needs Off`, and a second profile has the needs on; decisions 16 to 18 and Part A3 there.)

### S6. The user plays the copy

The user plays an hour or more and says: which profile is the play profile from now on, a new game or the
old save, what to tune (every NVCombat value is one INI line), whether the turn with a drawn weapon
(M3) is wanted, and whether a shoulder swap with the weapon in the left hand is wanted at its cost (decision
13). Added 2026-11-27: which of the features the list lacks (`docs/nvcombat-vs-list.md`: enemy AI, player cover,
an unpaused Pip-Boy, armor by body part, rivals, gamepad) the user misses in play, and how damage feels. That
answer opens the next heavy-lane session.
The user, 2026-11-27: the character Spike and its saves are for tests only; when the work is finished they are
deleted and the real game starts from zero, so the real play is a new game. The NVR profile was tried in a copy
(`[NoDelete] MU Hardcore NVR`) with a new test character and dropped (20 to 30 fps); S6's profile question is
answered: Hardcore Performance.

S6 notes (the user played 2026-11-27, 17:04 to 18:04; details in `MODLOG.md`, "S6 play notes"):
- Sleep stops at 8 hours, as the wait menu did in S5 (Sleep Wait Hardcore Needs with the needs off). The user: not
  important; left as it is.
- Fixed and checked in game: M took a ReShade screenshot besides opening the map (`ReShade.ini`
  `KeyScreenshot` moved from M to End, in the shared game folder); the compass showed the quest marker only near
  the target (`MU_QuestMarkers.ini` in `[NoDelete] MU Settings`, `bDistanceBasedQuestMarkerVisibilty = 0`).
- Third person in power armor looks bad (with a pistol neither the weapon nor the crosshair shows; with a rifle
  the character aims from near the belly). Read 2026-11-27 (heavy lane, a take in T-45d): Titans of The New West
  makes the player 1.10 times as large with large shoulder plates, and the aim camera sits behind the right
  plate; the crosshair is drawn; the low rifle is Titans' own hold. The plugin gets aim values for power armor
  in version 9 (`docs/feature-plan.md`, "P1"; `docs/camera-design.md`, "Power armor"). Nothing in the copy was
  changed; until version 9 the fault stays.
- The user's answers (2026-11-27, evening): (1) tuning: no problem seen so far, nothing to change; (2) M3: keep
  whichever is more modern and realistic (the heavy lane decides); (3) the left-hand swap: not worth it, dropped;
  (4) missing features: add every one of them that can be added without breaking the list; (5) damage: the user
  needs more play to judge.

### S7. The same set in an NVR copy (dropped 2026-11-27: the user tried NVR, 20 to 30 fps, and chose Performance)

Kept for reference only; not to be carried out.

1. USER copies `FNV Wild Card - Hardcore - NVR Mode` to `[NoDelete] MU Hardcore NVR` in MO2's dialog. AGENT
   gives it every tick and untick the Log records for the Performance copy; the MU mods are the same
   folders.
2. A baseline pass with the MU mods unticked, as S0. Then a pass with them and `NVCombat.log` read as in
   S1: the site owners after all plugins have loaded. A site that is not NVCombat's, other than the ones
   this plan names: stop, heavy lane. Read first what `Enhanced FOV - ESPless` does to the FOV.
3. One pass per feature with the inputs of S2b, S3, S3b and S4: the camera and the view switch, the three
   speeds, a start and a stop, the Pip-Boy. The frame rate is lower and less even than in the Performance
   copy; the stop rule's frame-time item is compared with this profile's own baseline. The view switch and
   the aim-in are looked at again: both were only seen at 60 fps and above.
4. A new game or a save made in this profile. A save of the Performance copy is not carried over.

## Open

- Decided 2026-11-26 (heavy lane, the version 8 session), no longer open: the first pass's frame-time spike is
  the list's own ("Stop rule"); Enhanced Movement's Agility term goes off in S3b (decision 8).
- The list's own movement values that S3 found with the plugin's layers off too: aim strafe left 0.73 and right
  0.62 of the aim walk (the list's INI says 90 % for both), the pistol's backward diagonals at 0.36 and 104
  degrees, first-person travel at 0.84 of the engine's speed, people's backward run at 0.59. Decided
  2026-11-26: they stay. They are the same with NVCombat's layers off, so the plugin does not cause them;
  changing them means editing or switching off something of the list (`bMovementPenalties`, a movement clip),
  which decisions 2 and 9 leave alone. What causes them was not read. A likely part is the list's movement
  clips: the engine sets a clip's pace from the forward clip's speed whichever clip plays
  (`docs/movement-design.md`, "How the engine moves an actor"), and with the game's own clips `lab` measured
  1.00 to 1.09 sideways and 0.90 backward. If the user names one of them in S6 (the aim strafe is slower to
  the right than to the left), the heavy lane reads Stewie's two hooks and the clips then.
- No longer open: the weapon in the left hand with a shoulder swap (decision 13). The user after S6: not worth
  its cost; dropped. The swap stays off.
- Decided 2026-11-27 (heavy lane), no longer open: S3b's console frame of 44.16 ms is not a stop event, and
  the stop rule now names its limits ("Stop rule").
- What the timer of about 65.5 s is that gives every pass two frames of 34 to 39 ms ("Stop rule"). The list
  alone has it (S0). Not needed for a step.
- A person's walk speed in a fight. In S3b's F17 the settler's walk formula returned 178.5 (1.5 x 119) in
  138 rows, 110 of them with the walk bit in the movement word (0x0100, 0x0104, 0x0108), as all of S3's 34
  rows had, and 101.745 (0.855 x 119) with the word 0x0108 in the take's last 29 frames. NVCombat's factor for a walk is 1 (`fWalkPerPoint` 0), so both numbers are the game's or
  the list's. Decided 2026-11-27: not read further. If people in a fight look too slow or too fast to the
  user in S6, the heavy lane reads what else changes the walk formula's result (Stewie's hook, decision 8).
- What loads at -67,520 / 1,720 in a session's first pass ("Stop rule"); not needed for a step.
- Decision 15 says a dot has no spread error while sighting; S2b found a dot is only as large as `JDCWidth`, so
  with the picked thin lines (3) a dot would be one pixel. Thin lines with a visible dot would need a width
  between 3 and 8 (not tried) or something the eight modes do not have.
- Whether the user moves to an NVR profile (decision 16). The user tries the list's own NVR profile by hand
  first; nothing of ours is in it.
- The list's INI files that the game rewrote in place on 2026-11-26 ("What the list holds"): whether any
  value changed. A check needs the files as Wabbajack installed them.
- The seated camera against a wall (inside the head): low priority, stays. A fix means the plugin owning
  the seated camera, which it leaves to the game. Not planned.
- Whether people should get the start and stop by Agility too (M4, not built). The Agility numbers were
  judged right in S3b.
- Whether the list's Agility tweak also scaled creatures: two of its three calls sit inside the run
  formula, and which actors reach them was not read. With the tweak off in the copy, creatures have the
  data files' speeds.
- The engine sources the designs were read from (JIP LN, xNVSE, Modern Camera) are gone:
  `D:\Modding\FNV\_downloads\source\` no longer exists (checked 2026-11-26). Version 8 did not need them:
  the console's open flag and the Agility function were read from the game's image with `tools/fnv_mem.py`
  (`docs/camera-design.md` and `docs/movement-design.md`, "Engine facts used").
- Why the exe was moved to `overwrite\Root` at the exit of 16:11 and not at the user's exit of 14:53. Not
  needed for any step.
- Aim Transition Patch and Smooth True Iron Sights Camera: what they hook is not read. S2 shows whether
  first-person aim changes; if it does, read them before deciding.
- M2 with the list's movement clips: the user's eye on S3's review video. (360 Movement and True Movement were
  measured in S3: no twist during a stop, no speed jump on a slope.)
- The remake's clock script on xNVSE 6.3.10 (S4); the remake's own requirements were not read again.
- The Holo Panel's handheld mode with YAPR and `pipboy2500_newfeat.esp` (S4).
- Answered in S5: zero settings stop the needs; Enhanced Movement's sprint drain is off; the mods that use the
  settings do not break (Titans' division by the dehydration setting never runs in this list). Not tested: the two
  HealingSystems lines, scripts that add to the needs (Lab detox, the encounter mods), S6S Perks' Dustbowl in a save
  started before S5, sleeping in a bed. The wait menu's 8-hour limit with the needs off stays (the user, S5).
- From the install, unchanged: `Warnings.txt` unread; the RTSS and NVPI settings not checked by an agent.
  Neither blocks this plan. (The ReShade installer equals reshade.me's 5.9.2 file: checked before S0.)
- The author gives no support for a changed list. That holds for the copy; the original profile stays as
  installed.
