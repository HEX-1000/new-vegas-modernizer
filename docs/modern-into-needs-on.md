# Modern Mode's mods into the needs-on profile: decisions and plan

Written 2026-12-13 (evening), heavy lane (Fable 5.2), for the middle lane (Opus 5.5); changed late the same evening
by the heavy lane (D15, D16, start A2's reload test, start R, the walk) and at night (D17, facts 20 to 24, the
probe of Part 1b, start A3 in place of start A2, start R as the control). Replace this file when the plan
changes; do not append. Lines marked (Claude) are choices without a test. The method, the tools and the rules this
plan borrows are in `docs/final-pass-needs-on.md` (the needs-on pass, Parts N-B to N-D), `docs/modern-mode-repair.md`
("Around every start of the copy") and the stop rule of `docs/wildcard-port.md`; this file names what differs. Read
for it, the game and MO2 closed, nothing under `C:\Modlists` changed: the handoff
`.claude/handoffs/20261213-medium-to-heavy-modern-into-needs-on.md`, `MODLOG.md` of 2026-12-13, the list files of
needs-on, of the Modern copy and of the stock profile, the folders and scripts of the 22 mods and of the needs-on
mods they meet, NVCombat's source and `docs/camera-design.md`. For the change: the handoff
`.claude/handoffs/20261213-medium-to-heavy-b42-text.md`, the nine `nvse.log` files under `reference/wildcard`, B42
Core's script, B42 Recoil's script (lines 1 to 200 and 440 to 470, the rest searched) and four of its six
functions, and a search of the 64 script texts of the two M.U.X. plugins. For the night's change: the handoff
`.claude/handoffs/20261213-medium-to-heavy-a2-pad-movement.md`, the logs and saves of start A2's two sessions, and
the script texts of the trial profile's 239 plugins and 342 script runner files (`tools/script_dump.py`): those of
OX Toolkit, M.U.X.'s controller and setup scripts, Dynamic Controller, Quick Select, Realtime Weapon Modding
System and MU Pad Tap read, the rest searched for calls that stop the player.

State: Part 1 done 2026-12-13 night (`MODLOG.md`). Part 1b done the same night. Start A3 and start R driven the same night (`MODLOG.md`): the lock comes with t1 and not without it (D17's third row); handed up. `$X` is the build of `t1,t2` again; the probe's key 2 is F8. Start A driven 2026-12-13 evening (`MODLOG.md`): its items hold
(needs icons at 450 and 600, Wild Card's thresholds being 400 and 550), crosshair 8 / 24 / 6 built into `$X` by
the user's pick; the JAM loot list was not seen. T1's verdict is open on one `nvse.log` text of B42 Recoil (D15).
Start A2 stopped at item 1 on a movement lock with t1 and the pad (MODLOG, 2026-12-13 late evening). Reading does
not find its cause (D17): start A3 takes start A2's place and reads the lock where it happens; start R and start B
wait for it. needs-on's files as frozen
(freeze made again). No console teleports in any start (D16).

## The decision (the user, 2026-12-13)

The mods `[NoDelete] Modern Hardcore Performance` has on and needs-on has off go into `[NoDelete] MU Hardcore
Performance Needs On`, all groups but the Pip-Boy group (the handheld 2500 stays), only where they cause no conflict
and no fault. The camera and movement group must not replace NVCombat: only what NVCombat lacks is taken from it.
The needs-on crosshair becomes thicker and easier to see. Then the freeze and the xEdit checks again, then the
playthrough. Trials run in a profile copied from needs-on, never in the played one. Which mods pass, and how, was
left to this lane.

## What was read (facts)

The scripts and their output: `reference/wildcard/modern-into-needs-on/read/` (`winners_if_on.txt` is the file winner
of each of the 2,260 files of 18 candidate folders if all were on in needs-on; `b42_gun_ini_coverage.txt`,
`scoped_all.txt`, `scoped_millenia.txt`; the crosshair textures as a picture).

1. **Where the 22 stand in the list's own profiles.** `FNV Wild Card - Hardcore - Performance Mode` (the profile
   needs-on was copied from) has Advanced 3rd Person Camera, 360 Movement, its patch for the animation overhaul,
   the Fixpack's 360 patch and Walking Inertia on. They are off in needs-on because this project switched them off
   for NVCombat (`docs/wildcard-port.md`, "Per feature"; `docs/feature-plan.md`, step A1 of 2026-11-30). The other
   17 are off in the stock profile and on only in the Modern profiles.
2. **The two M.U.X. plugins override nothing.** `OX Toolkit.esm` (ESM flag, no master, 23 new records) and
   `M.U.X. Series - Interface Overhaul.esp` (master `FalloutNV.esm`, 49 new records): 0 overridden records against
   the 239 active plugins of needs-on (`tools/esp_overlap.py`). Neither script set changes a game setting or an INI
   setting of the game; they write only their own INI files.
3. **M.U.X. and The HUD Editor both replace `menus\main\hud_main_menu.xml` and `menus\vats_menu.xml`.** In needs-on's
   order M.U.X. would win both (line 168 against 1258). M.U.X.'s own page text names The HUD Editor as not
   compatible. The HUD Editor's script writes every frame to an element only its own file has. M.U.X.'s file keeps
   the vanilla elements as shells (`HitPoints`, `ActionPoints`, `HardcoreMode`, `ReticleCenter`, `Info` and others)
   and draws its own blocks (`MUX_Compass`, `MUX_Weapon`, `MUX_Status` and others). M.U.X. also restyles JAM's loot
   list and two B42 prefabs, as in Modern.
4. **How needs-on shows the needs today.** The winning MAPMO settings file (`Wild Card Base INI Tweaks`, the list's
   bytes again since the morning) has `bShowHardcoreNeeds=0`: MAPMO's four bars are off. What the HUD shows is the
   game's own labels. `[H] [MI] Hardcore Needs Rearranged` holds three HUD Editor edits (compass, breath meter,
   sneak indicator), a MAPMO settings file that loses to the list's, and a script that places MAPMO's hidden icons.
5. **How M.U.X. shows the needs.** No bars. `MUX_Status` draws an icon for thirst, hunger, sleep and radiation
   once the value reaches its first stage, faint at stages 1 and 3, solid at 2 and 4 (`MUXSetupScript` 702 to 737,
   option `bStatus`, on in the winning `MUX.ini`). Nothing fades them. The numbers stay on the Pip-Boy's Stats page.
   `Modern Mode - Hardcore` runs the needs this way. The vanilla `HardcoreMode` block is kept in M.U.X.'s file with
   empty x and y; where its labels land was not seen.
6. **M.U.X.'s compass is its own.** The engine's compass window is hidden (`HUD_Template.xml` 240 to 251). A script
   builds the strip from `GetCompassTargets` (colour by `IsCompassHostile`, within 10,000 units and 45 degrees
   either side of the view) and from the active quest's targets through `GetCurrentQuestObjectiveTeleportLinks`,
   with no distance limit; other quests' targets within `bDistance` + 1000 (5,000 units). So by reading, the MU rule
   "quest markers at any distance" holds for the active quest without Stewie's key, and hostile ticks are drawn.
   Whether Stewie's `bShowFiringEnemies` and `bHideEnemyMarkers` reach the list `GetCompassTargets` returns is not
   known. `[MI] [O] Two-Way Compass Fade` is one texture for the engine's compass, which M.U.X. hides.
7. **`[MI] Condition Meter Icons` writes into `ActionPoints/Meter:0` and `justify_right_text:0`**, which M.U.X.'s
   file does not have at those places. The Modern INI mod sets Stewie's `bArmorConditionLabel = 0` (needs-on: 1).
8. **Vanilla UI Extension replaces 30 menu files of Vanilla UI Plus** (Stats, Items, Map, container, barter, wait,
   dialogue and others). No MU mod holds one of them in needs-on, no MU script writes a HUD element, and
   NVCombat's source names none. One MU script reads a menu element: `gr_Fast Travel Expenses.txt` reads
   `MapMenu/GLOW_BRANCH/MM_Tabline/_CurrentTab`; the Extension's `map_menu.xml` has `GLOW_BRANCH` and `MM_Tabline`
   (line 1304). `[MI] Vanilla UI Plus - Max Carry Weight Patch` is one script record over `Vanilla UI Plus.esp`;
   Modern runs without it.
9. **M.U.X.'s gamepad code ("Controller Tweaks", quest `ACT`) is off in the winning `MUX.ini`** (`[Preset4]` values
   1 to 8 are 0). What still runs: in every menu frame `EnableButton 12303`, `EnableButton 33728`, `EnableTrigger
   1`, and at load `EnableButton 14`. The controller set (Dynamic Controller Mod, Controller Support NVSE, Fallout 4
   Controller Scheme) shares no file path with the five interface mods. Dynamic Controller disables buttons only
   while its own wheel is held. MU Pad Tap only reads buttons. The list never runs the two sets together.
10. **The crosshair is JAM's Just Dynamic Crosshair in both profiles.** M.U.X.'s `Reticle.xml` is the label of the
    activation prompt, not a crosshair, and M.U.X. has no size option for one. M.U.X. ships its own seven JDC
    textures: a white core with a black outline (`jdc_textures_mux_left_cleanjam_right.png`); needs-on's winner
    today, Clean JAM, is a plain white line that fills 6 of 16 texture pixels. The size is `[JDC]` in
    `Config\JustMods.ini`: needs-on `JDCLengthMin=8`, `JDCLengthMax=24`, `JDCWidth=3`, `JDCModeHolstered=0` (the
    user's choice X1 of 2026-11-26); Modern 16, 72, 8 and 7. At width 3 the white line is about 1 screen pixel wide.
    JDC's visibility copies `AmmoTypeLabel`, which M.U.X.'s file lacks; whether that hides anything is seen in T1.
11. **B42 Optics and PSRO exclude each other.** The list author's notes say so on both sides ("Not compatible with
    NVR or PSRO", "Not compatiable with b42 optics"), and both use the vanilla reticle texture names. B42 Optics is
    one script: a weapon gets a lens scope when `Config\B42Optics\Guns\<EditorID>.ini` exists; any other scoped
    weapon keeps the game's full-screen overlay. With the four sight mods on, 84 of the 182 scoped weapon records
    of needs-on's load order (overrides counted again) have such a file and 98 have none: 34 of the 37 scoped guns
    of `mil.esp` have none, the Gun Add-on's 13 all have one. The lens is a second render of the scene at 512
    pixels while aiming.
12. **B42 Optics and NVCombat.** The lens is first person only. In third person the engine cuts to its scope view
    as it does today, and at release B42 Optics taps the view key to go back (`tc 13`); while aiming it disables
    the view key and the Pip-Boy key. It calls `fov` every frame of the aim. NVCombat passes the engine's FOV
    unchanged in first person and while the scope flag is up (`main.cpp` 2029, 2064), and a weapon with a built-in
    scope has no aim camera (1974 to 1978), so by reading the two do not write the same thing. A weapon whose scope
    comes from a weapon mod and has none attached is left alone by B42 Optics (`B42OW0`, "scope from mod"): the
    plain 9mm Pistol and Varmint Rifle, NVCombat's test weapons, both have a B42 file.
13. **`[INI] Scope Aim Tweaks (Plugin)`** adds a blur and a fade from black when a scoped weapon aims; the list's
    note on it reads "B42 Scopes off". Its plugin `Scope Aim Tweaks.esm` is master of nothing.
14. **`[M] Iron Sights Aligned - Mod Support`** is the same installer as the `[FOMOD]` one that is on, with more
    chosen: 251 sight files, 212 of them for weapons that have none today (211 match a weapon of the load order,
    mostly Another Millenia guns). It would win over 40 files of `Wild Card Base INI Tweaks` (15 differ), 24 of the
    two Another Millenia mods (all differ) and 4 of the `[FOMOD]` one. Read by ISControl Enabler, which is on.
15. **Enhanced FOV** sets the first-person, third-person, viewmodel and Pip-Boy FOV at every start and view change
    (the list's file: 90, 90, 90, 57; needs-on has 90, 90, 80, 47 from `falloutcustom.ini`), raises each weapon's
    sight FOV with the world FOV (`ISAdjust`), and adds one thing nothing else has: with a scoped weapon in third
    person, holding Activate switches the scope off, by clearing the weapon's scope flag. That flag is what
    NVCombat's aim camera rule reads. B42 Optics does not need Enhanced FOV.
16. **Real Time Reflections** is one DLL and four shaders. Its settings file comes from `Rose FNV INI Tweaks`, on in
    both profiles: reflections on every environment-mapped material, the low quality mode (sky only, no LOD), two
    cube faces a frame, a screen-space fake indoors. Shader Loader is on in needs-on. The cost on the RTX 3050 was
    never measured; the Modern copy ran ten minutes with it and the user named no slowdown.
17. **The two INI mods** hold the same files but four (`ItemAssistant.ini` and the two encounter files only in the
    Wild Card one, `CraftingXP.ini` only in the Modern one, whose mod is off) and differ in two: Stewie's
    `bArmorConditionLabel` (1 and 0) and JIP CCC's `AntiOverlap` (0 and 1; it moves the sneak meter, the enemy bar
    and the quest text when the companion bar shows). Both hold the same `MUX.ini`.
18. **MO2's lock.** `lockedorder.txt` pins 77 plugins to their index among the active plugins. A plugin taken out or
    put in moves every later index, MO2 puts the locked ones back, and neighbours change places (decision 13 of
    `docs/final-pass.md`: 39 pairs after one removal). In needs-on `TheHUDEditor.esm` is active plugin 38 (ESM
    flag), `Vanilla UI Plus - Max Carry Weight Patch.esp` 118, `Scope Aim Tweaks.esm` 71. A mod switched on in
    `modlist.txt` by hand does not get its plugin ticked by MO2 (Claude: MO2's behaviour as known, not tested
    here), so the tool writes the plugin lines itself and each start asks the game whether both are loaded.
19. **The Modern copy's start 2** (ten minutes, 2026-12-13): `nvse.log` holds MAPMO's known error text and no line
    of OX Toolkit, M.U.X. or B42 Optics.
20. **Start A2's two sessions, from the logs and the saves.** Session 1 (18:43:50 to 18:47:36): the load ends at 93.1 s
    of `NVCombat.log` and the stick moves the player at 94.2 s. At 150.3 s the weapon leaves the hands ("weapon none").
    At 206.3 s the 9mm Pistol is back, at the end of a sight interval of 13.7 s in place of 10.0 (Claude: a menu open
    for about 3.7 s; the earlier entry calls it a stall). The view is switched at 174.4, 176.5, 189.0 and 196.8 s, so
    the view key worked between. Exit at 226.0 s. None of the three autosaves holds a new created reference, so the
    pistol was unequipped, not dropped. Session 2 (18:52:39 to 18:55:04): no weapon change; one sight interval (112 to
    122 s) has 2,025 formula calls where the others have 4,500 to 5,400. The two `nvse.log` files hold the same lines
    but the two autosaves (one load each, no `Division by zero`). When the lock began, whether it came in session 2 and
    how it ended are not on record.
21. **What stops the stick and WASD at once.** Three kinds of lock, by reading: the game's own movement flag
    (`DisablePlayerControls` with its first argument), xNVSE's flags kept per mod (`DisablePlayerControlsAlt`,
    `DisablePlayerControlsAltEx`), and a speed of 0 (`SpeedMult`). `DisableControl` and `DisableKey` act on keys and
    mouse buttons and `DisableButton` on pad buttons, so none of these alone stops both devices (Claude: as xNVSE and
    JIP LN are known, not tested here). Among the 6,302 plugin scripts and 342 script runner texts the trial loads,
    outside the game's own quests, these set one of the three: B42 Interact (`ln_b42interact.txt` 1039 to 1045:
    `SpeedMult` damaged by 299 and looking disabled while an interaction's animation plays, given back by its event
    `B42Rab`); the reload fix of Unofficial Patch NVSE Plus (`UPNVSEP1by1ReloadFixQuestSCRIPT`: with a pad connected the
    movement flag for one frame, started only by a loop reload, which the 9mm Pistol does not have); B42 Bash (the
    movement flag set and cleared in one call, on a bashed lock); Enhanced Movement (`AltEx` bits 6 and 7); Simple
    Death; OX Toolkit (fact 22). Reading ties none of them to the reload button with a 9mm Pistol.
22. **OX Toolkit's handlers** (`OXMain` 50 to 52, registered at every load). F11 runs `OXActivator`: opening the bar
    sets OX's own `AltEx` flags (bits 1, 2 and 5 to 11; not bit 0, movement) and calls `DisableControl` for all 28
    controls; closing it with F11 enables them all. `OXMenuOpen` runs at every menu that opens: it hides the bar, calls
    `FreezeTime 0` and `SetGlobalTimeMultiplier 1 1`, clears OX's flags and enables only controls 13 and 15. So a menu
    opened while the bar is open leaves 26 controls disabled for keys and mouse (forward, back, attack and ready weapon
    among them) until F11 is pressed twice, and every menu the user opens sets the time multiplier to 1, whatever JAM's
    bullet time or Quick Select had set. Start A opened and closed the bar with F11. Whether F11 was pressed in start A2
    is not on record.
23. **M.U.X.'s pad calls, read again.** `EnableButton 12303` is the D-pad, A and B; `EnableButton 33728` is Y, LB, RB
    and both stick clicks. They and `EnableTrigger 1` run in `ACTxScript`'s MenuMode block; Dynamic Controller's own
    `DCMuMenuUp` enables its buttons in menus too (LB, RB and B by MU Pad Tap's file). `EnableButton 14` (D-pad down,
    left, right) runs after the OX bar is closed (`MUXSetupScript` 440 to 475), not at load. Quick Select disables D-pad
    left and right at load (`DisableButton 12`) and enables them itself in menus. At every load `ACTxScript` also
    registers `TNVS` on control 6 (aim), whatever the options; it changes only the night scope's image space. With
    `[Preset4]` at 0 no line of M.U.X.'s 43 scripts disables a button, a control or the player's controls.
24. **Quick Select and Realtime Weapon Modding System on the pad.** Quick Select opens on D-pad left (weapons), right
    (aid) and up (throwables). While open it slows time (`sgtm`), stops the mouse and the right stick and disables A, B,
    X, Y, the triggers and controls 4, 5, 6, 13, 25 and 26. Letting X go drops the selected item, letting the D-pad go
    equips it, and the empty first square unequips the weapon (`QuickSelectCloseMenu` 22 to 26). Realtime Weapon Modding
    System (LB with D-pad up) disables control 4 and the mouse while its key is held. Both leave the left stick and WASD
    alone and both stop the camera, which the user saw turning. M.U.X. replaces Realtime Weapon Modding System's prefab
    file, JAM's `JLM.xml` and B42 Descriptions' `B42DWorld.xml` (`read/winners_if_on.txt`).

## Decisions

D1. **The verdict for each of the 22.** In, each after its trial step: OX Toolkit, M.U.X. Interface Overhaul, M.U.X.
    Weapon Icons, Vanilla UI Extension, Transparent Power Armor Interface (T1); B42 Optics, B42 Optics NV Patches,
    B42 Optics - Laser Rifle Rebirth Patch, `[M] Iron Sights Aligned - Mod Support` (T3); Real Time Reflections,
    Feminine Sound Variants (T4). In only if the user wants its one gain, in a reduced form: Enhanced FOV (T5).
    Out: Advanced 3rd Person Camera, 360 Movement, its two animation patches, Walking Inertia (D7); Modern Mode
    Hardcore INI Tweaks (D9); the four Pip-Boy mods (the user).
D2. **M.U.X. holds the HUD, as Modern has it.** Off in needs-on with it: The HUD Editor (fact 3), Hardcore Needs
    Rearranged (its edits belong to The HUD Editor, fact 4), Condition Meter Icons (fact 7), Two-Way Compass Fade
    (fact 6), VUI+ Max Carry Weight Patch (Modern's state, and D10 needs its plugin slot). The needs are shown by
    M.U.X.'s status icons and by the Stats page; MAPMO's bars stay off, which is the list's setting and what the
    user asked back on 2026-12-13. The controller set stays on.
D3. **The MU compass and quest marker files stay as they are.** `MU_Compass.ini`, `MU_QuestMarkers.ini` and
    `SweetStewie.ini` keep their keys; under M.U.X. they may do nothing (fact 6), and T1 checks the two things the
    user asked for: an attacker's tick and the active quest's marker far away.
D4. **Settings for the new mods go into one new mod, `[NoDelete] MU Modern Settings`**, on only where M.U.X. is, its
    line directly above `+[NoDelete] MU Settings`. `[NoDelete] MU Settings` is not changed, so the copy profile and
    the frozen needs-on set stay as they are during the trial. Built by `fixes/modern-settings/build.py` (reads the
    winning file, checks its SHA-256, writes the changed copy; `--status`; a stub test), never edited by hand:
    - `Config\OX Toolkit\Mod Configuration\MUX.ini`: the winning file's bytes, so that the settings menu writes
      here and not into the list's mod.
    - `NVSE\Plugins\Tweaks\INIs\MU_MUX.ini`: `[Tweaks]`, `bArmorConditionLabel = 0` (Modern's value; M.U.X. draws
      the weapon block itself), with a comment in the manner of `MU_Compass.ini`.
    - `Config\ccc_prefs.ini`: the winning file's bytes with `AntiOverlap=1` (Modern's value for this HUD; not
      testable without a companion; Claude).
    - With T2: `Config\JustMods.ini`, `[NoDelete] MU Settings`' bytes with the three `[JDC]` values of D5.
    - With T3: `Config\Scope Aim Tweaks.ini` with `bRadialBlur=0` and `bFadeInFromBlack=0`.
    - With T5: `Config\EFOV_Config.ini`, the file of `Wild Card Base INI Tweaks` with `Viewmodel=80`, `Pipboy=47`,
      `ISAdjust=0`, `Notifications=1` (needs-on's numbers kept; only the scope switch is new).
D5. **The crosshair stays JDC and gets M.U.X.'s outlined textures and larger sizes.** `JDCLengthMin`,
    `JDCLengthMax`, `JDCWidth`: the user's word of 2026-12-13 night: needs-on's lengths, Modern's thickness, so
    KU 8 / 24 / 8 (`--jdc 8 24 8`). Start A's sheet shows K0 8 / 24 / 3, KU and 8 / 24 / 6 (one step thinner, in
    case width 8 reads as blocks at length 8); the user confirms KU or names the other. (The earlier sheet of K1 12 /
    36 / 6, K2 16 / 48 / 8 and K3 16 / 72 / 8 is dropped.) The user's pick on start A's sheet (2026-12-13 evening):
    8 / 24 / 6 (`--jdc 8 24 6`); at width 8 the lines read as squares. The middle lane sets any value inside width
    4 to 8, minimum 8 to 16, maximum 24 to 72; `JDCModeHolstered` stays 0 and the modes stay the user's of
    2026-11-26. The dot shown while sighting in third person is as large as the width (one pixel at 3, five at
    8), so it grows with the lines. If T1 fails, the sheet is made on Clean JAM's textures with widths 6, 8 and
    10 and the same lengths, and `$X` holds only `JustMods.ini`.
D6. **The sights: B42 Optics in place of PSRO, as Modern has it, if T3 passes.** Off with it: the three PSRO mods,
    `[O] WAP Bozar and LMG - Bozar overlay scope` and `DKS and Friends Christine's Sniper` (PSRO's overlays for two
    guns). Scope Aim Tweaks stays on with its two effects off (D4), because its plugin's slot must not move (D10).
    What the user gets: a real lens on 84 scoped weapon records, and the game's plain overlay on the other 98, where
    PSRO's cleaner overlay is lost. What it costs: a second render while aiming. If T3 fails, the sights stay as
    needs-on has them and the rest goes on.
D7. **Camera and movement: nothing of the five replaces or joins NVCombat.** Advanced 3rd Person Camera writes the
    engine settings NVCombat's `[Camera]` writes every frame. Walking Inertia is a second ramp on the speed
    NVCombat's `[Weight]` owns and sets the base speeds for creatures too. 360 Movement is what NVCombat's `[Turn]`
    replaced, and its animation patches without its plugin give the wrong backpedal of 2026-11-30. What they have
    and NVCombat lacks: A3PC's glide between first and third person, and its shoulder swap, which NVCombat has
    built and the user switched off on 2026-11-27 (`[Camera] iSwapKey`). Neither can be taken from A3PC without the
    rest. Enhanced FOV has one such piece, the scope switch in third person (fact 15): T5, last, optional, with the
    FOV numbers of D4. The user's word of 2026-12-13 night: Modern's camera and FOV are not wanted, NVCombat's stay,
    and only functions needs-on lacks are taken. By that rule T5 stays for the scope switch alone; any change of
    framing, FOV or aim camera in start D is a fail (start D, item 4). The user can still strike T5 with a word.
D8. **Real Time Reflections goes in if it costs no frames that show** (T4), with the list's settings file as it is.
D9. **The INI mod is not swapped.** `FNV Wild Card Hardcore INI Tweaks` stays; it holds the controller and
    encounter settings needs-on uses. The two values Modern changes come in through D4.
D10. **No plugin index moves.** In `plugins.txt` and `loadorder.txt` the line `TheHUDEditor.esm` becomes `OX
    Toolkit.esm` and the line `Vanilla UI Plus - Max Carry Weight Patch.esp` becomes `M.U.X. Series - Interface
    Overhaul.esp`, each in place. Both new plugins override nothing, so their place decides nothing. `Scope Aim
    Tweaks.esm` stays. The plugin count stays 239. `lockedorder.txt` is not written: its line for the Max Carry
    Weight Patch then names an absent plugin, as 18 of its 77 lines already do, and every other locked plugin
    keeps the index it is locked to.
D11. **The trial profile is `[NoDelete] MU Needs On Trial`** (Claude: the name), a copy of needs-on's files without
    `saves` and the `.bak-` files. needs-on stays byte for byte until Part 3: a snapshot before every trial start,
    and after it every file under `mods` and `overwrite` is put back; what the session wrote is kept as evidence
    under the step's folder and is not carried to the next start.
D12. **needs-on gets exactly the edits that were tested.** One tool holds each step's edits as data and applies them
    to the trial profile in Part 2 and to needs-on in Part 3. A step that failed is not applied.
D13. **The copy profile `[NoDelete] MU Hardcore Performance` is not changed.** Whether it follows is the user's
    word later.
D14. **The heap stays needs-on's 800 MiB** (N7 of `docs/final-pass-needs-on.md`), the INI values stay the list's, and
    each session begins with the version check of M10 in `docs/modern-mode-repair.md`.
D15. **The B42 Recoil text of start A: T1 is neither passed nor failed on it. Start A3 carries a reload test, and
    start R follows if A3 shows the text.** (Start A2 was to carry it and stopped before it.) Read with the game
    closed:
    - The text. `B42RecM` (`ln_B42Recoil.txt` 445 to 450) divides 1 by `*_CrSPS`. Only `CoreSPS` writes that value
      (`ln_B42Core.txt` 566 to 570: JIP's `CalculateShotsPerSec` times the attachment and perk factors), and every
      `CoreSPS` call reaches `B42RecM` through `CoreOnSPS`. So each line means the shots-per-second value was 0
      when read. Line 577 of `ln_B42Recoil.txt` guards the same value with `GetMaxOf 3`, so its author met a 0
      there. Why it was 0 after start A's two in-session loads is not read.
    - The effect, by reading, not seen in the game: at every load `Nuker.txt` erases the fire delay `*_RcFD`; a
      failed `B42RecM` leaves it erased; `OnFire.txt` 274 to 281 then starts the recoil timer with a time below 0.
      The gun would have no recoil curve until `CoreSPS` runs again with a value: the Pip-Boy closed, the view key
      (0.25 s later), a perk or attachment change, the weapon equipped again. In start A the Pip-Boy was opened
      after the first reload and no line followed.
    - The count. With t1: 2 of 2 in-session loads, five lines each (start A, both by the user's hand). Without
      t1: 0 of 4 in N-C 1 (needs-on; the frame leg's reloads after pass 1 of `wc_run.py`, as start A's second
      one was) and 0 of 3 in the play session of 2026-12-12 (`reference/wildcard/crash/20261212/nvse.log`).
      None of the 8 first loads on record has it.
    - The five mods of t1. Vanilla UI Extension, Weapon Icons and the power armor mod hold no script. A search
      of the 64 script texts of `OX Toolkit.esm` and the M.U.X. plugin finds no `Goo1`, no `*_Cr` variable, no
      `Core` event, no `CalculateShotsPerSec`, and no equip, unequip or weapon write outside Controller Tweaks
      and its scope code (off, fact 9). M.U.X. adds an `OnActorEquip` handler and main-loop callbacks that read
      the weapon.

    So the count points at t1 or at start A's session (console lines, the yard, the fight), and reading finds no
    link. If t1 is the cause, the effect comes back at every reload in play, so the text is not waved through.
    The test is the same three reloads by the user's hand in each start:

    | start A3 (t1 on) | start R (t1 off) | verdict (the middle lane's) |
    |---|---|---|
    | no `Division by zero` line | not run | T1 passes on this text. Register line: seen once, in start A. Such a line in a later start: "Hand up". |
    | at least one line | at least one line | The list's own, in needs-on today. T1 passes. In every later start the text is known text 8 of rule 4, after in-session loads only. A register line; the user is told the effect D15 reads. A repair is the user's word, in its own plan. |
    | at least one line | none | t1's set causes it. T1 stays open and start B waits: "Hand up" with both logs and the user's answers about the recoil. |

    From start A3 on this table judges the text, in place of the `nvse.log` line of Part 2's pass rule.
D16. **No console teleport of the player in any start** (the user, 2026-12-13 evening, after start A's half-loaded
    yard): no `coc`, no `player.setpos` or `moveto`, no leg `travel`, no fight leg. A place is reached on foot or
    through a door from `FinalStart`'s spot, or by a reload. `placeatme`, `additem` and `equipitem` stay. Where
    this plan had the leg `travel` (starts B and C) the walk takes its place: by the user's hand at a cue, RTSS
    recording (`tools/rtss_frames.py`; about three minutes, the length is the middle lane's and the same in both
    starts): from `FinalStart`'s spot on foot to the Prospector Saloon, in through its door, once around the room,
    out again. It is read by median and p99 only; its largest frames are the two door loads.
D17. **The movement lock of start A2: T1 waits, and start A3 reads the lock where it happens before any mod is split
    off.** By the user's words a press of the reload button (X) left the player unable to move forward or back, by the
    stick and by WASD, with the camera and the jump working and no draw or fire. Reading (facts 20 to 24) does not name
    the cause: with `[Preset4]` at 0 no script of t1 disables movement, the list's scripts that do are not tied to X
    (fact 21), and the two pad menus that take controls stop the camera (fact 24). Reading does give the three kinds of
    lock that fit (fact 21), a state of OX Toolkit that fits the keyboard half (fact 22) and one event on record: the
    weapon left the hands 57 s after the load (fact 20).
    - Not done: a split of t1. Three of its five mods hold no script and M.U.X. does not run without OX Toolkit, so a
      split has two legs and a sitting for each, and its answer ("it is M.U.X.'s set") names neither the lock nor what
      lifts it. Not done either: a repeat on the keyboard alone, because without a pad `GetController` is 0 and the pad
      branches of Quick Select, Dynamic Controller and the reload fix do not run.
    - Done: one sitting with a probe (Part 1b) that reads the player's locks at a key press without opening a menu and
      then lifts them one at a time. The kind of lock names its script through `tools/script_dump.py`.
    - M.U.X. stays in T1. It is the interface the user asked for and it goes out only by the user's word, after the
      cause is known. What would be left of T1 then is Vanilla UI Extension alone (Weapon Icons and the Transparent
      Power Armor Interface are textures for M.U.X.'s blocks): the HUD and the five mods of D2 stay as needs-on has
      them, D10's two plugin lines are not written, and T2 falls back as D5 says. Whether Vanilla UI Extension runs
      without OX Toolkit is not read.
    - The verdict after start A3 (the middle lane's):

    | start A3 shows | what follows |
    |---|---|
    | no lock in two passes of the user's sequence | T1's pad line passes as "seen in A2, not in A3". The probe stays in `$X` until the first sitting is read, so a lock in play can be read and lifted with two keys; the user is told the keys. Start B follows; D15's table judges the text. |
    | a lock, and the probe or a release names its kind | The script that sets it is named from the dump. A script of OX Toolkit or M.U.X.: "Hand up" with `$R\a3`. Any other script, or none found: start R (t1 off, the same sequence, the probe on). The lock comes there too: it is the list's own or the save's; T1's pad line passes, a register line, the user is told what lifts it, a repair is the user's word in its own plan. No lock there in two passes: "Hand up" with both folders. |
    | a lock, every value as at rest and no release lifts it | Start R the same way, then "Hand up" with both folders whatever it shows: the lock is then in the engine's state or in NVCombat's movement hook, which the probe does not read. |

    The middle lane does not cure the lock, does not switch a mod of t1 off and changes no setting of M.U.X., OX
    Toolkit, Quick Select or Dynamic Controller.

## Part 1. The tools, the mod and the trial profile (middle lane; the game and MO2 closed)

Variables for every command, PowerShell from the repository's folder:

```
$M = "C:\Modlists\FNV Wild Card"; $R = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\modern-into-needs-on"
$N = "[NoDelete] MU Hardcore Performance Needs On"; $T = "[NoDelete] MU Needs On Trial"
$X = "[NoDelete] MU Modern Settings"
$F = "D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\final-needs-on\freeze"
$G = "$M\[NoDelete] Stock New Vegas"; $K = "$env:LOCALAPPDATA\CrashDumps"; $D = (Get-Date -Format yyyyMMdd)
$env:PYTHONPATH = "D:\Projects\universal-modder;D:\Projects\New Vegas Mods\mash-ups\tools"
```

0. M10's version check. `python tools/final_freeze.py verify --mo2 $M --against $F`: "frozen set unchanged".
   `Get-ChildItem -LiteralPath "$M\profiles\$N\saves"` prints nothing; if it holds files the user has started the
   character: stop and ask.
1. `tools/trial_profile.py` and `tools/test_trial_profile.py`, new. The steps are a table in the tool:
   - `t1`: `+` for `[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit`, `[FOMOD] [1k-] [O] [M] [INI] M.U.X.
     Series - Interface Overhaul`, `[1k-] [O] [M] [FOMOD] M.U.X. Series - Weapon Icons`, `[M] [O] Vanilla UI
     Extension`, `[1k] [M] [O] Transparent Power Armor Interface`; `-` for `[MI] The HUD Editor (v2.7.2)`, `[H] [MI]
     Hardcore Needs Rearranged`, `[MI] Condition Meter Icons`, `[MI] [O] Two-Way Compass Fade`, `[MI] Vanilla UI Plus
     - Max Carry Weight Patch`; a new line `+[NoDelete] MU Modern Settings` directly above `+[NoDelete] MU Settings`
     (if MO2 already wrote the name as a `-` line elsewhere, that line is moved there and switched); the two plugin
     lines of D10 in `plugins.txt` and in `loadorder.txt`.
   - `t3`: `+` for `[M] [1k] [INI] [O] B42 Optics`, `[M] [1k-] [O] INI] [FOMOD] B42 Optics NV Patches`, `[M] [1k]
     [INI] [O] B42 Optics - Laser Rifle Rebirth Patch`, `[M] Iron Sights Aligned - Mod Support`; `-` for `PSRO -
     Gesundheit Edition`, `[1k] [O] PSRO - Mod Compatibility Compendium`, `[O] [1k] [FOMOD] PSRO - Peripheral Scope
     Reticle Overhaul`, `[O] WAP Bozar and LMG - Bozar overlay scope`, `DKS and Friends Christine's Sniper`.
   - `t4`: `+` for `Real Time Reflections - NVSE` and `[O] Feminine Sound Variants`. `t5`: `+` for `Enhanced FOV -
     ESPless`. (T2 is a file of `$X`, no list line.)

   Commands: `make` (copies needs-on's profile files but `saves\` and `*.bak-*` into `$M\profiles\$T`, with their
   attributes, and an empty `saves`; refuses when the folder exists), `step <name> --profile <P>`, `undo <name>
   --profile <P>`, `check --profile <P> --base <backup or profile> --steps <names>`. A step keeps the file's line
   ends and encoding, moves no other line, prints every changed line with its number, and writes nothing when a
   line it expects is missing or already in the other state. `check` passes when the three list files equal the
   base's with exactly the named steps' edits and the other profile files have the base's bytes (`archives.txt`,
   `lockedorder.txt` and `initweaks.ini` hashed and not compared, as `mm_copy.py` does; `falloutprefs.ini` by the
   keys of N9).
   Check: the stub test passes (each step applied and undone gives the first bytes back; a missing line stops it;
   `check` names an extra switched line and a moved plugin).
2. `fixes/modern-settings/build.py` with a stub test, in the manner of `fixes/millenia-shop-vendor/`: the files of
   D4 for the steps named (`--steps t1,t2,...`, `--jdc <min> <max> <width>`), into `$M\mods\$X`. Each source's path
   and SHA-256 are written into the tool at the first build; another hash later stops the build. `--status`
   compares the installed files with a fresh build. First build: `--steps t1`.
3. `tools/mm_guard.py`: `restore` gets a way to keep the session's files in a folder instead of a mod (`--keep
   <folder>`), with a stub case. `tools/final_freeze.py` and its stub test: `[NoDelete] MU Modern Settings` joins
   the names whose disabled line MO2 may add to a profile's `modlist.txt` (as the two Modern mods are treated); the
   freeze of today must still read equal.
4. `python tools/trial_profile.py make`, then `step t1 --profile $T`, then `check --profile $T --base $N --steps
   t1`: passed. `python tools/esp_overlap.py --mo2 $M --profile $T --check-masters`: "239 active plugins", "no
   master fault". `python tools/vfs_winners.py --mo2 $M --profile $T --against-profile $N` for `$X` and the five
   interface mods: `$X` wins its three paths; M.U.X. loses only `MUX.ini` (to `$X`) and the two power armor
   textures (to the Transparent mod); nothing of the set loses to another mod.
5. The start save: `C:\Modlists\_backup\20261207-original-before-final\saves\Save 2   Spike  Goodsprings  00 17
   07.fos` and `.nvse` copied to `$M\profiles\$T\saves\FinalStart.fos` and `.nvse`; the `.fos` hash begins
   22C0D8FC6A383E8A.
6. `verify`: "frozen set unchanged". Backup: `C:\Modlists\_backup\$D-trial\profile` (the trial's files).

Not to be touched in Part 1: needs-on's profile folder, `[NoDelete] MU Settings`, any list mod folder.

## Part 1b. The probe (middle lane; the game and MO2 closed)

For D17. `fixes/modern-settings/build.py` gets a step `probe` with a stub case: `NVSE\plugins\scripts\gr_MUProbe.txt`
and its functions under `NVSE\user_defined_functions\MUProbe\` into `$X`, in the manner of `[NoDelete] MU Pad Tap`.
Every variable name carries a prefix (`iMUPR`, `fMUPR`, `rMUPR`): short names made a function fail to compile without a
message in this project before. At every game start the script registers two key handlers, on Scroll Lock (70) and Pause
(197); the middle lane may take two other keys that no control and no mod of the list uses. Neither handler opens a
menu.

- Key 1 reads. One console line for each value, `MUPR <name> <number>`, and nothing is changed: the seven flags of
  `GetPlayerControlsDisabled`, one call for each (movement, Pip-Boy, fighting, POV, looking, rollover text, sneaking);
  xNVSE's per-mod flags if one of its functions reads them for all mods; `IsControlDisabled` 0, 1, 2, 3, 4, 7 and 12;
  `IsKeyDisabled` 17 and 31; `IsButtonDisabled` 16384 and 4096, and the triggers and the left stick if JIP LN reads
  them; `GetGlobalTimeMultiplier`; `SpeedMult`, `InventoryWeight` and `CarryWeight` of the player; `GetAnimAction`,
  `IsWeaponOut`, the equipped weapon's form, `GetRestrained`, `GetKnockedState`, `GetSitting`, `IsPC1stPerson`,
  `GetController`; the aux variables `*_QSOPN`, `IntDSB`, `*LC` and `*InB` of `Goo1` (Quick Select open; B42 Interact's
  lock and its activation stop; B42 Inject busy) and `_JAMInfoDisable` of the player (JAM's loot list); `GetUIFloat` of
  `HUDMainMenu\visible`, `HUDMainMenu\OX_Toolkit\visible`, `HUDMainMenu\JLM\visible` and `HUDMainMenu\_ACT+Alpha`; the
  player's X and Y.
- Key 2 lifts, one step for each press, and prints `MUPR release <n>` with the player's X and Y: 1 nothing (the position
  alone); 2 `SetGlobalTimeMultiplier 1`; 3 `Player.RestoreAV SpeedMult 999` and `Player.SetSpeedMult`; 4
  `EnablePlayerControls`; 5 `EnableControl` 0 to 27 and `EnableKey` 17, 31, 30, 32; 6 `EnableButton 65535`, both
  triggers, both sticks; 7 `Player.SetRestrained 0`; then it prints `MUPR end`. A step that lifts a lock which is not
  set changes nothing.

A function name the middle lane cannot confirm in xNVSE's or JIP LN's command lists is left out and noted; the read at
rest (start A3, item 1) shows which lines print. Checks: the stub test; `build.py --steps t1,t2,probe --jdc 8 24 6`,
then `--status`: the build; `vfs_winners.py`: `$X` wins its paths and the two new ones are no other mod's;
`trial_profile.py check --steps t1`: passed; `verify`: "frozen set unchanged". `tools/trial_profile.py` gets a step `x`
with a stub case, for start R: only the line `+[NoDelete] MU Modern Settings` directly above `+[NoDelete] MU Settings`,
with `build.py --steps probe` (then `$X` holds the probe alone). `x` and `t1` are never on together.

`tools/script_dump.py <instance> <folder of list files> <out>` writes every script text a profile loads (written for
D17's read, no stub test, reads only): the search for the script that sets a lock runs over its output for the trial's
four list files.

Not to be touched in Part 1b: as in Part 1, and no file of OX Toolkit, M.U.X., Quick Select, Dynamic Controller or MU
Pad Tap.

## Around every trial start

Before, with the game and MO2 closed: the "Before" list of Part N-C in `docs/final-pass-needs-on.md` with `$T` in
place of the needs-on profile (no ollama, RTSS and Steam running, the pad off by decision 11 of
`docs/final-pass.md`, `FinalStart`'s write time set to now, `verify`: "frozen set unchanged"), then `python
tools/mm_guard.py snap --mo2 $M --profile $T --out $R\<step>\snap`, and the newest three files of the three crash
folders written down. The user is told in Turkish: MO2's profile box on `[NoDelete] MU Needs On Trial`; CONTINUE,
Yes on the "content no longer present" dialog; "hazır"; no window switch until a cue; no setting changed in an
in-game settings menu; quit from the pause menu at the cue; then the box back on needs-on, MO2 closed, "kapattım".
At "hazır" the heap watch runs as in N-C. (In `docs/modern-mode-repair.md` the name `$X` is the Modern profile; here
it is the new mod, and the profile of every command is `$T`.)

After "kapattım": items 1, 3, 4 and 6 of "Around every start of the copy" in `docs/modern-mode-repair.md`, with
these changes. The logs, `NVCombat.log` and the trial's four list files go to `$R\<step>\`. The restore is
`mm_guard.py restore --keep $R\<step>\written`. In place of item 5: `trial_profile.py check --profile $T --base $N
--steps <the steps on>`. At the first return to needs-on MO2 may write `-[NoDelete] MU Modern Settings` into the
needs-on `modlist.txt`: handled as item 6 handles the two Modern lines. MO2 may also fill the needs-on
`archives.txt` at that switch, as on 2026-12-13 at 15:22: it is put back empty with its old write time from
`C:\Modlists\_backup\20261213-needs-on-frozen`. `tools/rtss_frames.py sum` over every recording. Another order of
mods or plugins after MO2's start: "Hand up".

## Part 2. The trial starts (middle lane; the user starts and quits the game for each)

Each driven start begins as N-C steps 1 to 3 with `$T` (`wc_final.py --profile $T`, leg `start`), and step 1 also
asks `IsModLoaded "OX Toolkit.esm"` and `IsModLoaded "M.U.X. Series - Interface Overhaul.esp"`: both answer 1, which
shows the session is the trial's and both plugins are active.

A step passes when every line below holds, no stop-rule event of `docs/wildcard-port.md` happened, `NVCombat.log`
ends with "0 faults", `nvse.log` holds no error text beyond `reference/wildcard/final-needs-on/RESULT.md`, rule 4,
and N7's heap lines are not reached. B42 Recoil's `Division by zero` text is judged by D15's table and not by
this line; the lines are counted per load in every start (`Select-String -Pattern 'DoLoadGameHook','Division by
zero'` over `nvse.log`). A failed step is undone (`undo`, and `build.py` without it) and the next one runs; two
failed steps in a row stop the plan for the user. Pictures and logs go to `$R\<step>\`.

**Start A: T1, the interface, and T2, the crosshair.** Driven 2026-12-13 evening (`MODLOG.md`): the items hold.
Left open: the loot list of item 4 (start A3) and D15. T1 passes when D17's table passes its pad line, the loot
list shows and D15's table says so.

1. The HUD, third person, weapon out: M.U.X.'s health and action point bars, its compass strip and its weapon
   block; no second compass, no label at a screen corner (fact 5), a crosshair (fact 10). Holstered: no crosshair.
2. The needs. `player.setav dehydration 250`, the same for `hunger`, `sleepdeprivation` and `radiationrads`: four
   status icons, faint. The same with 450: solid. One picture each. The Pip-Boy: the handheld 2500, its Stats page
   with six rows and the numbers set, Items and Data pages readable inside the screen, the clock running. Then all
   four back to 0: the icons go. A need without an icon at 250: "Hand up" (the candidate there is MAPMO's bars
   through one key).
3. The compass. An attacker in front of the player has a tick in the hostile colour. The active quest's marker
   shows when the player faces its target, turning once around in eight steps. (The fight leg and the far marker
   after `coc Novac` are dropped by D16.) Not as written: "Hand up" with the pictures.
4. The menus: a container (the weight line is there), the JAM loot list on a body, barter, the wait menu, the pause
   menu, the world map with one click on a found marker (the Fast Travel Expenses prompt as before), M.U.X.'s own
   settings menu opened with F11 and closed again.
5. Frame time: leg `frame` with pass 2, by the stop rule's four tests against S0, and written beside needs-on's
   N-C numbers.
6. T2. With the pistol out: for K0, KU and 8 / 24 / 6 (D5) the console sets `JDCLengthMin`, `JDCLengthMax`,
   `JDCWidth` and `set JDC.iSettingUpdate to 1`; a still standing, a still at full aim and a frame of a run for
   each. One sheet of 9 pictures for the user after the start. The confirmed size goes into `build.py --steps
   t1,t2 --jdc`.
7. Leg `end`, the cue, the user quits from the pause menu.

**Start A3: the pad with the probe, the loot list and the reload test; the user, about twelve minutes. It takes the
place of start A2, which stopped at its item 1** (MODLOG, 2026-12-13 late evening; D17). t1 on, `$X` the build of
`t1,t2,probe`, the pad on from before MO2's start. The driver only reads the console, at items 1 and 6. Before and after
as around every trial start, with the pad on, and from "hazır" `python -I tools/pad_watch.py watch $R\a3 --mo2 $M` runs
(every button with its time; its limits of 300 and 360 s are the middle lane's to lengthen or to start again).
NVCombat's frame log is on if the switch start B's item 4 uses changes no file under "Not to be touched". Pictures and
logs to `$R\a3\`.

0. Before the start the user is asked, and the answers go into `MODLOG.md`: did the lock come in the second session
   (18:52) too; how did it end in the first (by itself, after a menu, only at the quit); what was pressed just before it
   (a D-pad direction, RB, LB with a D-pad direction, the Pip-Boy, F11); did the user take the weapon off (the log has
   it gone 57 s after the load and back after a menu); did left and right work; was the HUD on the screen; did time look
   slowed.
1. At rest. After CONTINUE and before the pad is touched the user presses key 1 once; the driver opens the console once
   and takes its text and a picture (`wc_ma.py step`, label `p0`). Every value of Part 1b is there as a number; a value
   the script could not read is noted. No `MUPR` line at all: the probe did not compile, and the sitting goes on with
   the fallback below.
2. The lock. The user goes through the pad in the order of item 0's answers, two passes at most, about three minutes
   each: move, aim, fire, each D-pad direction, Dynamic Controller's hold functions, the RB tap, the Pip-Boy opened and
   closed, the reload button with the weapon out and with it holstered. At the lock: hands off the pad, key 1, the stick
   forward for three seconds; then key 2 and the stick forward for three seconds, again and again until the player walks
   or `MUPR end` was due (eight presses). Then the Pip-Boy opened and closed once and one more try. If the player walks,
   the sitting goes on with item 3. If not, item 5's reload 1 comes first, the user says whether the player walks after
   it, and items 3 and 4 follow it. No lock in two passes: on with item 3.
3. The crosshair in third person, at rest and aiming: confirmed, or another size inside D5's ranges is named. Any other
   pad button that acts differently than in needs-on is said.
4. The loot list: the user looks at a container in the world that holds something (a crate or a mailbox in Goodsprings)
   and takes one item from JAM's list; the list is readable and inside its frame. (Claude: JAM lists containers as it
   lists bodies. If no list shows on a container, the user says so and the check moves to start B: `player.placeatme
   0016BA6B 1`, `kill` on that reference, the list on the body, a picture.)
5. The reload test (D15). Each reload is from the pause menu: LOAD, the row `FinalStart`, Yes.
   - Reload 1, as items 2 to 4 left the player. Then 10 s in the world with no key.
   - Reload 2, straight after. Then the weapon out, three shots at the ground, the view key once, 3 s.
   - Reload 3. Then 10 s with no key and no Pip-Boy, the weapon out, three shots at the ground.

   The user's two answers afterwards: did the gun kick after reload 2, and after reload 3, as it did in item 2?
6. The driver takes the console's text once more (label `p1`); the user quits from the pause menu at the cue.

The fallback, if item 1 shows no `MUPR` line: at the lock the user presses Scroll Lock, which the driver watches from
outside the game, and the driver types Part 1b's reads as console lines (`wc_ma.py step`), the player's position first,
then each release as its own step with a position read after three seconds of the stick held forward. A lock that is
gone as soon as the console opens is a result: a menu lifts it, and the handlers that run at every menu are fact 22's,
Dynamic Controller's and Quick Select's.

The session was the trial's when the user saw M.U.X.'s HUD and `$G\NVCombat.log` has a new write time. The read, into
`MODLOG.md`: the `MUPR` values at the lock that differ from those at rest; the release, if any, after which the position
changed by more than 50 units; `pad_watch`'s buttons in the 30 s before key 1 and `NVCombat.log`'s lines of the same
span; the `Division by zero` lines after each of the four loads with the user's two answers. D17's table and D15's table
give what follows. Any other new error text is judged by Part 2's pass rule. Unless D17's first row keeps the probe,
`$X` goes back to the build of `t1,t2` before the next start.

**Start R: the control, the same sitting without t1, about eight minutes. It runs when D15's table asks for it (A3's
`nvse.log` holds a `Division by zero` line) or D17's table does.** Before: `undo t1 --profile $T`, `step x --profile
$T`, `build.py --steps probe`, `check --profile $T --base $N --steps x`: the trial's list files are needs-on's but for
`$X`'s line, and `$X` holds the probe alone. Around the start as every trial start, the pad and `pad_watch` as in A3,
pictures and logs to `$R\r\`. The user loads `FinalStart` with CONTINUE and does A3's items 1, 2 (the same order, two
passes at most) and 5, gives the same answers and quits as in item 6. The session was the control's when the user saw
needs-on's HUD, without M.U.X.'s bars. After: the same read; then `undo x`, `step t1 --profile $T` (it moves and
switches a `-[NoDelete] MU Modern Settings` line MO2 may have written), `check --steps t1`: passed, and `build.py
--status`: the build the next start needs. The verdicts by D15's and D17's tables.

**Start B: T3, the sights.** Before: `step t3`, `build.py --steps t1,t2,t3`, `check`, `--check-masters` (239, no
fault), and `vfs_winners.py` for the four sight mods (the result written down; a file of them that loses to a mod
other than one of the four: "Hand up"). The weapons come from the console: the Anti-Materiel Rifle (built-in scope,
B42 file), one Gun Add-on rifle with a B42 file and one scoped `mil.esp` rifle without (both named from
`read/scoped_millenia.txt`), the save's 9mm Pistol, a Varmint Rifle without a scope mod.

Before start B, `tools/wc_final.py` learns Vanilla UI Extension's load list, which t1 brings (titled "Characters",
rows `AUTO` and `#0002 FinalStart`): `menu_seen` and the row's place from start A's `load_enter.png` and
`load_final.png` (the row was clicked at (1012, 144), Yes at (962, 694)), with a case on those two pictures in
`tools/test_wc_final.py`; needs-on's list must still be known. If start A3 left the loot list open, it is item 0
here (start A3, item 4).

1. The crosshair is the picked one.
2. First person, Anti-Materiel Rifle and the Gun Add-on rifle: aiming shows the scene inside the lens with the
   reticle in the middle, no full-screen overlay and no black lens; after release the view is as before the aim (a
   picture before and after at the same spot). RTSS for 10 s aiming and 10 s not, same spot: both medians written
   down; over 33.4 ms while aiming is a fail.
3. Third person, the same two: aim goes to the lens, release comes back to third person with NVCombat's rest
   camera; five quick aims in a row; then the view key and the Pip-Boy key work and the player walks and runs.
4. Third person, the plain 9mm Pistol and the plain Varmint Rifle: NVCombat's aim camera as before (frame log: `u`
   reaches 1, `fov_out` 50.2 and 40.4; `wpn_sight_fov` 65 and 45).
5. The `mil.esp` rifle without a file: aiming shows a full-screen overlay scope that is centred and whole. The
   picture goes on a sheet for the user, who knows PSRO's look from play.
6. Iron sights in first person for three Another Millenia guns whose files `[M] Iron Sights Aligned - Mod Support`
   changes (one each from the groups of fact 14): the front sight sits on the screen's middle. Off by more than
   the sight's own width: that one mod goes off again, the rest of T3 stays, and item 2 is run once more.
7. Leg `frame`; the walk (D16), its median and p99 written down; `end`.

**Start C: T4, Real Time Reflections and Feminine Sound Variants.** Before: `step t4`, `check`.

1. `nvse.log` names `DynamicReflections.dll`; no message box at the start.
2. Leg `frame` and the walk (D16): no stop event in the leg; the walk's p99 not more than 3.0 ms over start B's
   walk (Claude: the line
   the needs-on pass used for a note is the fail line here, because this mod is only looks). A fail: Real Time
   Reflections alone goes off again; Feminine Sound Variants stays (three sounds for a female character).
3. Looks: the player in the save's armor and in one MU Dragbody outfit from the console, outdoors by day and
   inside the saloon (through its door, on the walk), close in third person, and a first-person picture of a metal
   weapon. A sheet for the user: no black,
   white or mirror-bright surface. The user's no is a fail.

**Start D: T5, Enhanced FOV, only if the user wants the scope switch.** Before: `step t5`, `build.py` with `t5`,
`check`, `vfs_winners.py` for the mod (its `EFOV_Config.ini` loses to `$X`).

1. First person at start C's spot: the same framing as start C's picture; the handheld Pip-Boy opens with T1's
   framing.
2. The view key three times both ways, then a sprint: `fov_out` never leaves the range it had in start C at the
   same actions. The pistol's and the rifle's third-person aim as T3 item 4, with the same `wpn_sight_fov`.
3. A scoped rifle in third person: Activate held one second while looking at nothing: the icon shows the scope
   off; aiming gives NVCombat's aim camera (`u` reaches 1, `fov_out` 40.4) and a shot lands where the crosshair
   is (the user's eye). Held again: the scope is back.
4. No aim camera in item 3, or anything of items 1 and 2 not as written: the mod goes off again. There is no
   second attempt in this plan.

After the last start the middle lane writes `$R\RESULT.md`: each step, passed or failed, with its numbers and
pictures, and the list of steps that go into needs-on.

## Part 3. Into needs-on, the freeze and the checks (middle lane; MO2 closed; xEdit by the user's hand)

1. Backup: `robocopy "$M\profiles\$N" "C:\Modlists\_backup\$D-needs-on-before-modern\profile" /E /XD saves /NFL
   /NDL` (exit code under 8). `Get-ChildItem -LiteralPath "$M\profiles\$N\saves"` prints nothing.
2. `python tools/trial_profile.py step <name> --profile $N` for every passed step, in order; `check --profile $N
   --base C:\Modlists\_backup\$D-needs-on-before-modern\profile --steps <those>`: passed; needs-on's `modlist.txt`,
   `plugins.txt` and `loadorder.txt` hold the same lines in the same order as the trial's. `build.py --status`: the
   installed `$X` is the build for those steps.
3. `tools/final_freeze.py` and its stub test: needs-on's expected difference from the copy becomes the 15 mod
   lines and 4 plugins of today plus the passed steps' lines; in the plugin lists that is `OX Toolkit.esm` and
   `M.U.X. Series - Interface Overhaul.esp` only in needs-on and the two plugins they replace only in the copy,
   on the same two indices. The manifest takes `$X`'s folder as it takes the MU folders.
4. N-B's checks on needs-on, each with its expected output: step 1 ("239 active plugins", "no master fault");
   step 2 (the same line counts as on 2026-12-13, which shows that none of the four changed place);
   `esp_overlap.py --in-place` for `OX Toolkit.esm` and `M.U.X. Series - Interface Overhaul.esp` (0 overridden
   records each); step 3 for the mods now on only in needs-on, written new into `$R\offline\winners.md`; step 4 (the
   last line as on 2026-12-13, the count of nifs written down); step 5 (`needs_off_menu.py --check` now names
   Vanilla UI Extension above Vanilla UI Plus for the Stats file: expected, written down); step 6; step 9 (`make`
   into `$R\freeze`, no line `needs-on differs:`; `verify --against $R\freeze`: "frozen set unchanged").
5. xEdit as N-B step 10, with six plugins ticked: `OX Toolkit.esm`, `M.U.X. Series - Interface Overhaul.esp` and
   the four Another Millenia plugins. The lines after each "Checking for Errors in" go to `$R\offline\xedit.txt` and
   are judged by step 10's rules. The three hashes before and after; then `verify`.
6. The short start in needs-on, ten minutes: N-C steps 1 to 3 and 7, with `FinalStart` copied in as in Part 1
   item 5 and moved out again after; the HUD picture of T1 item 1 and one aim with the pistol. After the exit:
   `verify`, and `make` again if only write times moved.
7. The trial profile and its backup stay on disk until the first sitting is read; nothing else is removed.

## Part 4. The first sitting (the user; then one light session)

As Part N-D of `docs/final-pass-needs-on.md`, with two changes: the user's own check in Doc Mitchell's house is
M.U.X.'s HUD, the handheld Pip-Boy and a Stats page of six rows; and step 6's `verify` runs against `$R\freeze`.
The user is told once: M.U.X.'s and OX Toolkit's settings menus write into `$X` (`MUX.ini`) and, for a few options,
into OX Toolkit's own folder; a wanted change is fine, the light session lists the files it finds changed.
If D17's first row kept the probe, Part 3 names `probe` among `$X`'s steps, the user is also told its two keys (key 1 at
a lock, then key 2 until the player walks), the light session takes the `MUPR` lines from the console if a lock came,
and the probe goes out after that read: `build.py` without `probe`, then `make` and `verify` against the new freeze.

## The pass rule

1. Every step that went into needs-on passed its lines in Part 2; `$R\RESULT.md` names the failed ones and they are
   off in needs-on.
2. Part 3 item 4 gave its expected output and xEdit's lines are judged.
3. The short start: no crash, the HUD as in the trial, `NVCombat.log` with "0 faults".
4. The last `verify` prints "frozen set unchanged".

All four met: one `MODLOG.md` entry, and Part 4 follows.

## Not to be touched

- The stock profile, the copy's profile, the Modern copy, and every mod folder of the list. `[NoDelete] MU Settings`.
- needs-on's profile folder before Part 3; in Part 3 only the three list files, through the tool.
- `lockedorder.txt` of any profile; the order of any mod or plugin line (D10).
- `NVCombat.dll`, `NVCombat.ini`, the heap's size, `falloutcustom.ini`, `falloutprefs.ini`, `fallout.ini`.
- The five camera and movement mods of D7 and the four Pip-Boy mods stay off. No mod is installed or updated;
  xEdit saves nothing.

## Hand up to the heavy lane

- A crash, a freeze or a stop-rule event in a trial start whose trace or log names NVCombat or an MU file; two
  failed steps in a row (then the user is asked).
- T1: a need without an icon; no hostile tick or no quest marker; a menu of item 4 that does not open or shows
  text outside its frame; a stop event in the frame leg; `IsModLoaded` answering 0 for one of the two plugins.
- D15: start R without a `Division by zero` line after A3 had one; such a line in a later start after A3 had
  none; the user's word that the gun did not kick after a reload in a start whose log has no such line.
- D17: the rows of its table that say so; a lock of the player in any later start; a pad button other than
  the lock that acts differently than in needs-on; the user's wish to go on without M.U.X.
- T3 item 4: NVCombat's aim camera differs with B42 Optics on.
- Another order of mods or plugins after an MO2 start; a `check` that does not pass; a master fault; a `verify`
  line this plan does not name; an installed file of `$X` that is not the build.
- A file of the new mods that loses to a mod where the plan says it wins.
- Any wish to switch on one of the mods of D7, or to change a value outside the ranges of D5.

## Not known when this was written

- Where the vanilla `HardcoreMode` labels land under M.U.X.'s file (fact 5), and how the four status icons read at
  a glance in play. The user played Modern ten minutes from a new game, with every need at 0.
- Whether Stewie's compass keys act on M.U.X.'s strip (fact 6).
- What M.U.X.'s button calls do to Dynamic Controller in a menu (fact 9); by reading they enable what Dynamic
  Controller enables itself there (fact 23).
- Why the player could not move in start A2, when it began and what lifts it (D17).
- Whether `DisableControl` reaches the pad's buttons and whether the game's movement flag stops the jump
  (fact 21 takes both as no).
- Whether Vanilla UI Extension runs without OX Toolkit (D17).
- The lens's cost on the RTX 3050 and Real Time Reflections' cost.
- Whether `[M] Iron Sights Aligned - Mod Support`'s numbers, used in Modern beside Enhanced FOV's viewmodel FOV 90,
  sit right at needs-on's 80 (T3 item 6 looks at three guns, not at 212).
- Whether Vanilla UI Extension's container and barter menus miss anything of the Max Carry Weight Patch.
- MO2's rule for `lockedorder.txt`; D10 is made so that the rule has nothing to do.
- The list's 6.6: not out on 2026-12-13.
- Why B42 Core's shots-per-second value read 0 after start A's two in-session loads, and whether the recoil
  stops after such a load (D15).
- Whether two walks by hand give the same p99 within 3.0 ms (D16); start B's walk is the first number.
