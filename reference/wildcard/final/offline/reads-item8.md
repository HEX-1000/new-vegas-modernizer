# Item 8 reads (offline, read-only, 2026-12-07)

Game folder (ModOrganizer.ini line 4, gamePath): C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas
MO = C:\Modlists\FNV Wild Card. Copy profile = "[NoDelete] MU Hardcore Performance". Original profile = "FNV Wild Card - Hardcore - Performance Mode".

## 1. What writes 0xC0_Init_Save.fos

Scan: every file under mods\ (enabled and disabled), searched as bytes for "init_save", case-insensitive, UTF-8 and UTF-16LE. UTF-16 gave no hit. No file or folder name contains it. Hits are in two mods only:

| Hit | File and offset | Role |
|---|---|---|
| mods\New Game Initialization Script | NVSE\Plugins\Scripts\gn_Init.txt, lines 25 and 28 (byte 805 and 875 in the lowercase view) | Writer. `Con_Save 0xC0_Init_Save` then `Con_LoadGame 0xC0_Init_Save` |
| same mod | meta.ini, byte 1051 (Nexus description, modid 90331, v1.3.0.0) | Describes the file |
| mods\[O] Death and Reload Consequences | DeathConsequences.esm, bytes 1461 and 5550 | Only reads: compares the loaded save name with "0xc0_init_save.fos" |

Enabled state (modlist.txt):
- New Game Initialization Script: enabled in both profiles. Copy profile line 1112 (`+`), original profile line 1088 (`+`).
- [O] Death and Reload Consequences: disabled in both. Copy line 1135 (`-`), original line 1111 (`-`).

So the writer is the NVSE script gn_Init.txt of New Game Initialization Script. It is an enabled `gn_` script (JIP LN runs it at new game, per the mod's text).

What it is for (gn_Init.txt lines 1-2 and meta.ini description): "Creates a Save and immediately loads it as soon as all player controls are enabled. Used to initialise mods when a new game is started." Mods that do not start on a new game need a reload; the script does the reload by saving and loading 0xC0_Init_Save. The description says the save "is kept until the player starts a new game". Script lines 16-17: it acts only when AuxVar "ScriptsInitialized" on Goo1 is not set, so it does not repeat in a loaded game that already ran it. Line 19: holding key 46 (C) aborts, but only when `_IsNewGame` is 0 (CoC load).

Would a new game write it again: yes. Same name, so it overwrites the old file (and its .nvse). The script starts 3 seconds after start (line 43) and saves once controls are enabled. I did not run a new game to confirm; this is read from the script.

The save itself (both profiles, identical: SHA-256 prefix 264F0166520C):
- 0xC0_Init_Save.fos, 4,158,547 bytes; 0xC0_Init_Save.nvse, 147,420 bytes; both written 2026-11-26 14:51:28 in both profiles' saves folders.
- Header: "FO3SAVEGAME", header size 0x8A, language ENGLISH, then player name "Spike", class "Drifter" (the class field), level 1, location "Goodsprings", play time "000.15.30". So it holds a player name. It is an early-new-game state in Goodsprings, level 1.
- Original profile's saves folder holds 14 files, the copy's holds 65.

## 2. Debug switches of the three script mods

Installed files are byte-identical (SHA-256) to the sources in D:\Projects\mash-ups\{aim-assist,pad-tap,flashlight}\mod. The original profile's modlist.txt has none of the three. The copy profile has them enabled (modlist.txt lines 2 Flashlight, 5 Pad Tap, 6 Aim Assist, all `+`). No MUAimAssist/MUPadTap/MUFlashlight INI in overwrite\ or in the game folder.

Switches that are ON: none. All debug values are 0.

### [NoDelete] MU Aim Assist
Files (mods\[NoDelete] MU Aim Assist\): meta.ini; Config\MUAimAssist.ini; NVSE\plugins\scripts\gr_MUAimAssist.txt; NVSE\user_defined_functions\MUAimAssist\frame.txt.
- MUAimAssist.ini line 12 `[Main] bDebug=0` (off = 0). 1 prints "MUAA took <name>..." and "MUAA let go, reason N" to the console (frame.txt lines 293-294, 373-374). Runtime: AuxVar `*_MUAA_Debug` (set at gr line 8, read per frame at frame.txt line 130). gr line 38-40 prints "MUAA: registered" when it is 1.
- Not debug but a switch: line 6 `bEnable=1` (0 = whole mod off). Line 10 `bPadOnly=1` (pad only; 0 also allows keyboard and mouse).

### [NoDelete] MU Pad Tap
Files: meta.ini; Config\MUPadTap.ini; Config\Dynamic_Controller_Mod.ini; NVSE\plugins\Controller Support.ini; NVSE\plugins\scripts\gr_MUPadTap.txt; NVSE\user_defined_functions\MUPadTap\frame.txt; (no plugin).
- MUPadTap.ini line 9 `[Main] bDebug=0` (off = 0). 1 prints "MUPT: tap" per tap passed on (frame.txt lines 30-31). Runtime AuxVar `*_MUPT_Debug`, set at gr line 57 only when registration succeeded.
- MUPadTap.ini line 7 `bEnable=1` (0 = bridge off).
- Dynamic_Controller_Mod.ini line 8 `[Options] Debug_Mode=0` (third-party mod's key, shipped in this folder; off = 0). Current 0.
- Controller Support.ini: no debug key.

### [NoDelete] MU Flashlight
Files: Config\MUFlashlight.ini; RoniPiplight.esp; meshes\RoniFlashlight\pointlight.nif; NVSE\plugins\scripts\gr_MUFlashlight.txt; NVSE\user_defined_functions\MUFlashlight\frame.txt. (No meta.ini.)
- MUFlashlight.ini line 11 `[Main] bDebug=0` (off = 0). 1 prints "MUFL h .. s .. R .. fade .. w .." once a second (frame.txt lines 165-177) and "MUFL: registered" (gr lines 53-55). Runtime AuxVar `*_MUFL_Debug` (gr line 7). README line 52 says the same.
- Line 9 `bEnable=1` (0 = reach light off).

No test-mode or probe switch exists in the installed files. Probes are offline tools only (aim-assist\probe_compile.py).

## 3. AuxVars the start scripts write

All are on the Player reference (`Player.AuxVarSetFlt "*name"`), temporary (the `*` prefix, "temporary AuxVars" in gr_MUAimAssist.txt line 2), written each time the gr_ script runs, which the file headers say is once at every game start (JIP LN script runner). The scripts do not say whether it runs again after a load of a save from inside the game; I did not test that. The earlier note in memory says the precompile line in nvse.log is not proof of a run, so read the AuxVar.

| Mod | Script | Marker AuxVar and value | Console line |
|---|---|---|---|
| Aim Assist | NVSE\plugins\scripts\gr_MUAimAssist.txt | `*_MUAA_On` = bEnable from the INI (line 6), so 1 now. Also `*_MUAA_Held`, `*_MUAA_Has`, `*_MUAA_Seek` set to 0 (lines 26-28). All other `*_MUAA_*` copy INI values (lines 7-24). The frame function is registered only if On >= 1 (lines 30-36). | `player.AuxVarGetFlt "*_MUAA_On"` |
| Pad Tap | NVSE\plugins\scripts\gr_MUPadTap.txt | `*_MUPT_On` = status: first -1 (line 13), then -2..-6 on each failure (lines 19, 24, 33, 38, 46), 1 at the end when registered (line 64). Also `*_MUPT_Last`=0 (line 12), `*_MUPT_Fn` (ref, line 54), `*_MUPT_Key`, `*_MUPT_JamKey`, `*_MUPT_Debug` (lines 55-57). Codes: 1 registered, -1 off in INI, -2 JustAssortedMods.esp not loaded, -3 Dynamic Controller.esp not loaded, -4 bRB is not 2, -5 key out of range or equals JAM's key, -6 JAM function not found. | `player.AuxVarGetFlt "*_MUPT_On"` (expect 1) |
| Flashlight | NVSE\plugins\scripts\gr_MUFlashlight.txt | `*_MUFL_On` = bEnable (line 6), 1 now. Also `*_MUFL_Rec` (ref of form 0032FE in RoniPiplight.esp, lines 38-39), `*_MUFL_S`=SMin, `*_MUFL_W`=0, `*_MUFL_Dark`=0, `*_MUFL_DbgT`=0 (lines 32-35), and the clamped INI values (lines 19-29). Frame registered only if On >= 1 and the record is valid (lines 41-51). | `player.AuxVarGetFlt "*_MUFL_On"`; the record: `player.AuxVarGetRef "*_MUFL_Rec"` |

Notes: On=1 for Aim Assist and Flashlight only shows the INI was read, not that the frame function was registered (registration is the last step after the On check; Flashlight can also stop at an invalid record with a console line). For Aim Assist a stronger sign is that `*_MUAA_Held` reads 0 only after the script ran, since it is set at line 26 before the On check. For Flashlight `*_MUFL_S` equals the clamped fSMin (650) after the run. Pad Tap's On = 1 is set after registration, so it does show registration.
