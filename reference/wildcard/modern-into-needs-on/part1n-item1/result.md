# Item 1 result: when Stewie's Tweaks writes 0x8256D0

## Verdict (top)

NOT a stop condition. Stewie writes 0x8256D0 inside its handler for the NVSE message PostPostLoad (type 9). PostPostLoad is the last message NVSE sends before the game's WinMain runs, so the write is before the data (ESM/ESP) load. It is inside the last message, not after it. Nothing in the DLL writes the address a second time. One point stays open: the order of listeners inside that one message (see "Ordering inside PostPostLoad").

Not traced: where in FalloutNV.exe the ESM/ESP load runs. "Before data load" rests on NVSE loading its plugins from a hook that wraps the WinMain call (source below) and on the exe image showing that hook. The data load itself was not located in the exe.

## a. Stewie DLL (nvse_stewie_tweaks.dll, NVSE info version 0x3CA = 970)

Files: `C:\Modlists\FNV Wild Card\mods\[1k-] lStewieAl's Tweaks and Engine Fixes\nvse\plugins\nvse_stewie_tweaks.dll` (1017856 bytes) and `.pdb` (25415680 bytes).
Image base is 0x10000000 (pefile). .text is RVA 0x1000, size 0xAF428. Names come from the PDB (`llvm-pdbutil dump --symbols` and `--publics`; address = section 1 offset + 0x1000). The PDB symbol `Inlines::WriteHooks` starts exactly at the code that holds the write, so PDB and DLL match. Scripts and dumps are in the scratchpad item1 folder (a2.py to a9.py, mh.txt, load.txt, whfull.txt, syms.txt, publics.txt).

### Chain

1. `NVSEPlugin_Query` at 0x100776D0. Fills the plugin info (name "lStewieAl's Tweaks", version 0x3CA), refuses the editor, accepts NVSE >= 0x6030000. Writes nothing to the game.
2. `NVSEPlugin_Load` at 0x10077720 (size 1091). It runs during NVSE plugin load (part b). It does:
   - gets the NVSE messaging interface and registers `MessageHandler` as a listener with sender "NVSE" (string at 0x100E0CC8): `push 0x1006AF90` at 0x10077939, the register call at 0x10077947. The handler address is a relocated pointer at 0x1007793A. This is the only reference to MessageHandler in the DLL (scan of all 23222 relocations).
   - `WriteRelCall(0x870662, 0x10003AE0)` at 0x100779C9. 0x10003AE0 is `handleQueuedNonMainThreadPrints`. What the exe code around 0x870662 is was not traced.
   - `HandleINIs` (0x1005E860), loads `Data\NVSE\Plugins\nvse_stewie_tweaks.ini`, then `WritePatches` (0x10077B70, size 38579).
   - `NVSEPlugin_Load` does NOT call `Inlines::WriteHooks`. A linear sweep of .text (235540 instructions, resynced after bad bytes) found exactly one call/jmp rel32 site that targets 0x10038A60.
3. `MessageHandler` at 0x1006AF90 (size 2154). Dispatch: `eax = msg.type - 1; if eax > 0xD goto return`, then the byte table at 0x1006B7EC and the dword table at 0x1006B7D4. Decoded (message type: target):
   - 1 ExitGame and 7 ExitGame_Console: 0x1006B7A3 (autosave patch, writes 0x851050)
   - 4 SaveGame: 0x1006B42A
   - 8 PostLoadGame: 0x1006AFBF, falls on into 0x1006B108 (same code NewGame uses)
   - 9 PostPostLoad: 0x1006B454 (the hook writer)
   - 14 NewGame: 0x1006B108
   - every other type, and type 0 PostLoad (eax = -1 fails the unsigned compare): return, no action.
   Message numbers are NVSE's enum, see part b.
4. PostPostLoad branch, 0x1006B454 to 0x1006B79A, in order:
   - 0x1006B454: if `[0x100ECDE4]` is set, `GetModuleHandleA("nvac.dll")` and patch a call at +0x13B6 if it matches. Not related to our address.
   - 0x1006B497: `cmp [0x100F04E0],0; je return`. 0x100F04E0 is `or`-ed from INI `[Tweaks] bInlineVanillaFunctions` (0x1005F77F) and also assigned in `PostInitSettings` (0x1006AE95) from a `GetModuleHandleA` test of "EngineOptimizations.dll" (only when `[0x100F0DCC]` is 0). If it is 0, no inline hook runs at all.
   - 0x1006B4A4: `cmp byte [0x6FA89E],0xE8; je continue`. Otherwise it prints "[Tweaks] Inlines Conflict: Please disable bInlineCommonFunctions in NVTF.ini" and returns with no write. In the trial image 0x6FA89E is `E8 4D 81 F6 FF` (a call), so the check passes.
   - 0x1006B4C3 to 0x1006B4DA: `VirtualProtect(0x401000, 0xD8104C, 0x40, &old)` (import 0x100B1088 is KERNEL32 VirtualProtect): the whole exe image becomes writable.
   - 0x1006B4DC: `cmp [0x100F0B08],0; je skip`, then `call 0x10038A60`. 0x100F0B08 is `[Inlines] bMisc`: the INI loader at 0x10069BAE passes 0x100F0B08 with the section string "Inlines" (0x100DE5D4) and the key string "bMisc" (0x100D99FC); another argument is the literal 1 (I did not decode its meaning).
   - then, each behind its own flag: Pathing::InitHooks, SaveLoad::InitHooks, UI::InitHooks, DynamicCastReducer::InitHooks, Process::InitHooks, an inline block at 0x1006B53D (flag 0x100F0B18), another at 0x1006B6A4 (flag 0x100F0B10), Rendering::InitHooks.
   - 0x1006B79A: second VirtualProtect call restores the old protection, return.
5. `Inlines::WriteHooks` at 0x10038A60 (size 6070). I listed every branch in the function (whfull.txt): none jumps over the 0x8256D0 write or the other writes; the only jumps are small loops. When the function is entered the 0x8256D0 write always happens.

### Writes inside WriteHooks (found as immediates in the DLL)

| exe address | DLL address | note |
|---|---|---|
| 0x401030 | 0x10038D52 (WriteHooks+0x2F2) | |
| 0x401000 | 0x10038D80 | |
| 0x8256D0 | 0x10038F18 (WriteHooks+0x4B8) | source at 0x100C24E4 is `0F 57 C0 66 0F 2F 01 0F 94 C0 C3 CC`, copied as qword plus dword (12 bytes: the 11 code bytes plus a trailing int3) |
| 0x4839C0 | 0x100390C0 (WriteHooks+0x660) | `movups [eax],xmm0` and following, sources at 0x100C21AC onward |
| 0x6B7F20 | 0x100396A5 (WriteHooks+0xC45) | |
| 0x63F7B0 | 0x100396F0 (WriteHooks+0xC90) | the other hit, 0x10021595 in `KeepRouletteBets::OnFreePlacedBet`, is a call to the game function, not a write |

0x4839C0 is written by the same routine at the same moment, also unconditionally once WriteHooks runs. The only other .text immediates equal to 0x4839C0 are in other functions (about 36, for example `LoadGameCallback`, `DeferredInit`); I read them as uses of the game function, not as writes, but did not inspect each one.

### Can anything run it, or write 0x8256D0, a second time

- Callers of 0x10038A60: only MessageHandler+0x555 (0x1006B4E5). No data pointer to it (no relocation has value 0x10038A60) and no immediate use of the address in .text.
- MessageHandler type 9 runs again only if NVSE sends PostPostLoad again. The NVSE source dispatches it once (PluginManager.cpp:669, part b).
- Any other write of 0x8256D0 in the DLL: a byte scan of the whole mapped image for any dword in 0x8256B0..0x8256F0 gives exactly one hit, 0x10038F19 (the WriteHooks operand). Not covered: an address computed at run time (base plus offset), and other plugins in the modlist (not studied).
- The other message cases (SaveGame, NewGame, PostLoadGame, ExitGame) do not name 0x8256D0 or the other hook addresses above.
- Stewie has a function `DeferredInit` (starts near 0x10081230; its sites call 0x4839C0 but it does not write the hook addresses). Who calls it was not traced; it is not in the chain to WriteHooks.

### Evidence from the trial image

`dis 0x8256D0` shows `xorps xmm0,xmm0; comisd xmm0,[ecx]; sete al; ret`, then `int3` at 0x8256DB: exactly Stewie's 11 bytes are live in the trial. At 0x401030 the trial shows `push [esp+4]; mov ecx,0x11F6238; call 0xAA4060; ret`. At 0x4839C0 it shows `3E 8B 0D C0 54 1C 01 ...` (`mov ecx, ds:[0x11C54C0]`); I did not compare it with the original bytes.

## b. xNVSE 6.3.10 source

Clone: `C:\Users\Nika\AppData\Local\Temp\claude\s\202770805955\scratchpad\item1\nvse`, shallow, tag `6.3.10`, commit `9c444217ea9c7adc0f38ba5e749babcfdd4c09e8` ("Cleaned up some hooks, made them run immediately."). Below, `P` = `...\item1\nvse\nvse\nvse\` (plugin core), `L` = `...\item1\nvse\nvse\` (holds `steam_loader\` and `loader_common\`).

### Message numbers (P`PluginAPI.h` enum, lines 213 to 271, counted from 0)

0 PostLoad (213), 1 ExitGame (215), 2 ExitToMainMenu (217), 3 LoadGame (219), 4 SaveGame (224), 5 ScriptPrecompile (226), 6 PreLoadGame (233), 7 ExitGame_Console (236), 8 PostLoadGame (238), 9 PostPostLoad (245), 10 RuntimeScriptError (247), 11 DeleteGame (250), 12 RenameGame (252), 13 RenameNewGame (255), 14 NewGame (257), 15 DeleteGameName (260), 16 RenameGameName (261), 17 RenameNewGameName (262), 18 DeferredInit (265), 19 ClearScriptDataCache (266), 20 MainGameLoop (267), 21 ScriptCompile (268), 22 EventListDestroyed (270), 23 PostQueryPlugins (271). Stewie's switch over types 1 to 14 matches this numbering.

### Messages before the data load (all inside plugin installation)

Order in P`PluginManager.cpp`, `InstallPlugins(const std::vector<std::string>&)` (565 to 636) and `InstallPlugins(void)` (646 to 686):
1. Query loop: LoadLibrary and `NVSEPlugin_Query` for every plugin (570 to 607).
2. `kMessage_PostQueryPlugins` (23), line 609: after all queries, before any `NVSEPlugin_Load`.
3. Load loop: `NVSEPlugin_Load` for each plugin that queried OK, `SafeCallLoadPlugin` at line 625 (loop 611 to 633).
4. The function returns (635). Back in `InstallPlugins(void)` (the call is line 661): `s_currentLoadingPlugin = NULL`, then `kMessage_PostLoad` (0) at line 667, then `kMessage_PostPostLoad` (9) at line 669. Both are `Dispatch_Message(0, type, NULL, 0, NULL)`.

So PostLoad and PostPostLoad reach every listener only after ALL plugins' `NVSEPlugin_Load` calls have returned. PostPostLoad (comment at PluginAPI.h:245: "sent right after PostLoad to let plugins register listeners during the first and defer dispatches to the next") is the last message before the data load.
Dispatch (PluginManager.cpp:876 to 933): sender 0 uses `s_pluginListeners[0]`, and listeners are called in vector order (loop 908 to 928). `RegisterListener` (799 to 839) resolves sender "NVSE" to handle 0 (`LookupHandleFromName` 935 to 938) and appends to `s_pluginListeners[0]` (838), so listener order is the order of registration, i.e. the order the plugins' Load functions ran. The listener check at line 811 uses `GetNumPlugins()`, which counts the plugin currently loading (217 to 224), so registering from inside Load works.

### Messages after the data load (game running)

- `kMessage_DeferredInit` (18): P`Hooks_Gameplay.cpp:841`, in `HandleMainLoopHook` (797) inside the block `if (!s_recordedMainThreadID)` (799 to 847), the first pass of NVSE's main-loop hook. `WriteDelayedHooks()` runs just before it (820). `kMessage_MainGameLoop` (20) follows every pass (848).
- The main-loop hook: `kMainLoopHookPatchAddr = 0x0086B386` (Hooks_Gameplay.cpp:35), installed by `WriteRelJump` in `Hook_Gameplay_Init` (1026 to 1030); line 1029 says the address only runs when New Vegas is in the foreground. In the trial image 0x86B386 is a `jmp` into `nvse_1_4.dll+0x72450`, inside the exe function that starts at 0x86A850 (heuristic start). That the first pass is after the ESM/ESP load: not traced in the exe.
- Save/load and others: PreLoadGame (6) Serialization.cpp:750, PostLoadGame (8) :763, LoadGame (3) :784, SaveGame (4) :675, NewGame (14) :963, Delete/Rename :935 to :955, exit messages Hooks_Gameplay.cpp:985, ClearScriptDataCache (19) PluginManager.cpp:1038, ScriptPrecompile (5) Hooks_Script.cpp:605, ScriptCompile (21) Hooks_Script.cpp:708 and :1114, RuntimeScriptError (10) Utilities.cpp:983, EventListDestroyed (22) Hooks_Other.cpp:105 and :114.

### When NVSE loads plugins (hook, relative to data load)

1. L`steam_loader\main.cpp` `InstallHook` (118 to 165) rewrites the rel32 of the call to the game's WinMain at `procHookInfo.hookCallAddr` (149 to 160) so it calls `OnHook`. For the Steam 1.4.0.525 exe that address is 0x00ECC46B (no-gore variant 0x00ECC3FB): L`loader_common\IdentifyEXE.cpp:395 to 404`. In the trial image the call at 0x00ECC46B goes to `nvse_steam_loader.dll+0x2160`, which confirms it.
2. `OnHook` (main.cpp:48 to 67): `LoadLibrary(g_dllPath)` (line 53) loads `nvse_1_4.dll`, then calls the original WinMain (62). NVSE is therefore loaded before the WinMain body runs.
3. P`nvse.cpp` `DllMain` (216 to 223): `DLL_PROCESS_ATTACH` calls `NVSE_Initialize()` (88), which calls `CommandTable::Init()` (nvse.cpp:155), which calls `g_pluginManager.Init()` (CommandTable.cpp:413), which calls `InstallPlugins()` (PluginManager.cpp:188). `Hook_Gameplay_Init` and the other hooks (nvse.cpp:160 onward) are installed afterwards in the same DllMain call.
4. Result: every plugin Query and Load call, plus PostQueryPlugins, PostLoad and PostPostLoad, run inside the LoadLibrary of nvse_1_4.dll, before the WinMain body and so before the game reads ESM/ESP files.
5. A separate earlier path exists for plugins that export `NVSEPlugin_Preload` (L`steam_loader\PluginPreload.h`, called from `InstallHook`, main.cpp:162). Stewie does not use it: its only exports are NVSEPlugin_Query (RVA 0x776D0) and NVSEPlugin_Load (RVA 0x77720).

### Ordering inside PostPostLoad (the open point)

Listeners of one message run in registration order (PluginManager.cpp:908). That is the order the Load functions ran, which is the order of the `*.dll` directory iteration (PluginManager.cpp:655 to 659). The code does not sort it; Windows file enumeration is normally alphabetical, but I did not verify the order under MO2's virtual file system. A plugin that registers its own PostPostLoad listener and sorts after `nvse_stewie_tweaks.dll` should run after Stewie's write; this is unverified. A listener acting on `DeferredInit` (18) always runs after every plugin's PostPostLoad, but it is after game init, and I did not establish whether the data load is finished by then.

## c. Callers of 0x8256D0 in the trial image

`xref 0x8256D0` returns 939 call sites, all `call` (no `jmp`, no data words). Range 0x405A33 to 0x9F26BF. Full list: `C:\Users\Nika\AppData\Local\Temp\claude\s\202770805955\scratchpad\item1\xref8256.txt`. At every site I read, `ecx` holds a pointer to a list head and `al` is tested afterward (1 = empty).

Ten of them. Function start is a visible `push ebp / mov ebp,esp` prologue; the site lies inside the function. The description is only what the shown code does; I have no game symbol names.

| function start | call site(s) | what the code shows |
|---|---|---|
| 0x405A00 | 0x405A33 (`ecx = this+4`) | compares two lists (`this+4` and `arg+4`): first their counts via 0x5AE380, then, if the first is not empty, walks both |
| 0x47D740 | 0x47D75B | gets a list from 0x5D8A70(this); if not empty, walks it, calls 0x47D7C0 on each item and clears a result flag on the first failure |
| 0x4D0490 | 0x4D04EC | has an SEH frame; list from 0x717E50(0x4BFFB0(this)); skips the body when null or empty |
| 0x56A1E0 | 0x56A211 | calls 0x569DF0(flag) on `this`, then on each item of a list from 0x41EDA0(0x5D43C0(this)), stepping with 0x726070 |
| 0x66DF40 | 0x66DF61 | frees the list at `this+4`: while not empty, takes the head (0x6815C0), calls 0x401030 on it, removes the head with 0x63F7B0 |
| 0x775920 | 0x77593D | same free-all-items loop for the list at `this+0x18C` (0x401030 per item, steps with 0x726070) |
| 0x7F6A20 | 0x7F6A2B, 0x7F6A50 | works on the global list at 0x11DB150: returns early if empty, else scans for the item whose first dword equals the argument |
| 0x83E230 | 0x83E249, 0x83E276 | sets `this+0xC = 0`, then drains the list at `this+4`: take head (0x6815C0), remove it (0x63F7B0), re-test empty, call 0x83E2D0(item, wasLast) |
| 0x923E40 (`ret 0xC`) | 0x923EE1 | tests the list at `this+0x6C` for empty inside a longer function that branches on its arguments |
| 0x9B8900 | 0x9B8912 | tests the list at `this+0x88`; if not empty, reads a byte at +0x28 of the first item and sets a local flag from it |
