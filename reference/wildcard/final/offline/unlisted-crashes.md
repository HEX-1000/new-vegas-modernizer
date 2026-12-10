# Crashes that stopped a step and have no crash register line

These are the two crashes without a line in the crash register (`docs/wildcard-port.md`, "Stop rule"), listed for the final pass's verdict (Part E of `docs/final-pass.md`).

The register's own text says "A line in the crash register is not a stop"; both of these were stops (rule 1, the step's own session), so they were written into `MODLOG.md` and `docs/feature-plan.md` instead. `docs/final-pass.md` line 126 names both.

## 1. F6 step 2's try, 2026-11-30 15:45:37

Facts

- Time: the log's header says the game started 15:32:00; "Playtime: 00:13:34"; the file name is `CrashLogger.2026-11-30-15-45-37.log`. MODLOG: "Session 15:32 to 15:45:37".
- Step and what was running: F6 step 2, Soft-Lock Aim-Assist (`AimAssist.esp`, ticked in the copy for the try, 233 active plugins), light lane, Claude driving. Session: CONTINUE, `tgm`, `StopQuest PointThatSomewhereElseQuest`, five driven mouse aims at a settler moved by console, all NPC AI stopped with `tai` (about 8 minutes). The crash came 21 s after the last aim, with no input sent, `tai` still on, `[Turn]` (M3) off for the comparison, the mod's `fTimeBase` set to 5 by console.
- Exception, as the log names it: `EXCEPTION_ACCESS_VIOLATION (C0000005)`, thread `[FNV] Main`. Registers: eip 0x00C4B39A, eax 0, ecx 0, esi 0, edi 0x18673FFA.
- Faulting address: `FalloutNV (0x00C4B39A)`, no function name. Call trace, all `FalloutNV.exe`: 0x00C4B39A, 0x004AAE42, 0x008D6AA7, 0x0091E262, 0x0087C751, 0x0087A82D, 0x0087A7B8, 0x0086F7B0, 0x0086EE67, 0x0086B3E8, then `nvse_steam_loader (0x100021C4)`, 0x00ECC470, KERNEL32, ntdll. No function names appear in it. The plan lists the same exe addresses. Nothing in the exe was read for this address.
- Names on the stack (quoted from the log): `Class: Character: ID: 1B01FD3E (TLDGSHunter1ref) Plugin: "TLD_Travelers.esm"`, with its `NiControllerManager` ("Scene Root"), `BSFadeNode` ("Scene Root") and `HighProcess`; `NiNode` "Bip01 Spine2 Grab 2", "Bip01 Spine2" and "Bip01 Arm L Helper" of `ID: 00104C80 (EasyPeteRef)` (base 00104C7F GSEasyPete, "Last modified by: New Vegas Redesigned II CKR.esm"); a `LowProcess` of ref 0015D9A2 (base 0015861A VHDDeadNCRTrooper, "Last modified by: Goodies.esp"). MODLOG and the plan also name `bhkRagdollPenetrationUtil` and `AILinearTaskThread` on the stack (read from the log's later lines, not re-read here). `AimAssist.esp` appears only in the log's load order list. No script, no NVCombat on the stack or trace.
- NVCombat.log: ends at 15:45:14 with no fault line (the crash left no closing line). `nvse.log` had nothing new.

What was decided, and where

- Stopped by the stop rule, item 1. Written in `docs/feature-plan.md` F6, "Step 2's try" (heading at line 6413; the crash at lines 6456 to 6467), `MODLOG.md` lines 7989 to 7994 ("Cause not known"; line 7998: "Not a crash register line: the crash stopped the step"), `NOTES.md` lines 114 to 122, handoff `.claude/handoffs/20261130-light-f6-step2-stopped.md`.
- No cause was read. `docs/feature-plan.md` line 6463: "The cause is not known. What was unusual in the session: `tai` for about 8 minutes, actors moved by console, quest variables set by console." Line 6469: the user's guess was that NPCs moved by console and stopped by `tai` lost their own behaviour; "no evidence either way".
- Left open for the heavy lane (line 6488): "whether the first crash was the step's (it came with the mod on and with `tai`; the user's own session with the mod on did not crash)". The user's own try the same afternoon (16:00 to 16:08, 201 s on the pad, no console command) had no crash log and "9901 camera frames, 0 faults" (lines 6468 to 6474).
- Only later mention: `docs/feature-plan.md` line 2379 (D1 sweep design): the console's `tai` "stops the AI of every actor in the game: F6 step 2's try crashed with `tai` on for 8 minutes, cause not known"; the sweep avoids `tai` and uses `SetActorsAI 0` on its own placed copy instead.
- I found no later entry that decides this crash or repairs it. The aim assist's repair (F6, "Step 2's repair") is about the mod's two faults, not this crash. Status: open, cause unknown, not provoked again, no register line.

Sources

- `reference/wildcard/f6/step2/logs/CrashLogger.2026-11-30-15-45-37.log` (also `CrashLogger.log` in the same folder)
- `reference/wildcard/f6/step2/probe/console_15-32_to_15-45.txt` (named in the plan)
- `docs/feature-plan.md` lines 2379, 6413 to 6490; `MODLOG.md` lines 7981 to 7998; `NOTES.md` lines 114 to 122; `docs/final-pass.md` line 126.

## 2. F3 step 4's fight E, 2026-12-01 19:33:05

Facts

- Time: the log's header says the game started 19:11:02; "Playtime: 00:22:02"; the file name is `CrashLogger.2026-12-01-19-33-05.log`. MODLOG: crash at 19:33:05, the troopers released at 19:33:04.
- Step and what was running: F3 step 4 (the engine's squad layer), light lane, plugin version 22, `[Squad]` bEnable, bFlank, bFlankFirst, bLog at 1. Fight E, set 6: two NCR troopers (`NCRTrooperHMGun2`, 000A46EF) placed 150 units left and right of the player and made teammates with `SetPlayerTeammate 1`, then released against the gangers, the player standing and not shooting. Crash about 1 s after `StartCombat`.
- Exception, as the log names it: `EXCEPTION_ACCESS_VIOLATION (C0000005)`, thread `[FNV] AI Linear Task Thread 1`. Registers: eip 0x0058615A, eax 0, ecx 0, esi 0x98B60438, ebx 0x27152F78 (`Class: AILinearTaskThread`).
- Call trace (no function names in the log): `FalloutNV (0x0058615A)`, 0x009903F0, 0x00990139, 0x0098D1E0, `NVCombat (0x1000669B)`, 0x009861A6, 0x009915B0, 0x008C7DEE, 0x008C71A8, 0x008C7764, 0x00AA64E0, KERNEL32, ntdll.
- Names on the stack: `Class: PlayerCharacter` (0x80883E48, in stack slot 09), `TileMenu "MenuRoot/HUDMainMenu"`, `AILinearTaskThread`, and `RTTI: NiTPrimitiveArray<class CombatGroup *>`. NVCombat is on the call trace (module NVCombat + 0x669B, the plugin's strategy update hook). Other module in the trace: none beyond the game's exe.
- The plan names the function names from the heavy lane's read of the exe image: 0x0058615A is a getter "controller + 0x9C" called with 0; 0x00990139 is inside the pick (0x9900F0); the info block builder is 0x990320; the group update is 0x98D1A0. esi 0x98B60438 is the player's combat group (in the squad log's last write at 1321.911 s: "00000014 alone in 98B60438").
- `NVCombat.log`: no "FAULT" line, no exit message. `nvse.log`: only the MAPMO lines and "Error on line 1". Process memory 2.64 of 4 GiB, default heap 277 of 800 MiB.

What was decided, and where

- Light lane: stopped by the stop rule (a crash in the step's own session whose log names NVCombat). Keys put back to 0 in the copy. Written in `docs/feature-plan.md`, F3, "Step 4" (heading line 4152; the crash lines 4188 to 4198; stop line 4199), `MODLOG.md` lines 8707 to 8727, handoff `.claude/handoffs/20261201-light-f3-step4-stopped.md`.
- Heavy lane, same evening 19:57 to 20:20 (`docs/feature-plan.md` lines 4214 to 4251, item 1; `MODLOG.md` lines 8729 to 8758; handoff `.claude/handoffs/20261201-heavy-f3-after-step4.md`). Cause: "the engine's pick cannot read a group that has the player in it". The pick's info block builder walks every member (actor, virtual +0x428 combat controller, controller + 0x9C, state + 0x1C8) and tests none of them; the PlayerCharacter's virtual +0x428 is `xor eax, eax; ret` (0xACBB70), so the player has no combat controller. So with the layer on, any fight with a teammate in the player's group crashes at that group's first pick. The plan calls this a read of the engine's code with a stated inference (line 4232: a trooper had joined the group by then; the squad log's last rows were at most 0.5 s older and still showed the player alone).
- Repaired in NVCombat version 23 (no new key): while the engine picks strategies, a group of two or more with a member that has no actor, combat controller or combat state is not handed to the engine's update, and its strategy is cleared. Built outside the game: 1,524 checks pass, `plugin/build/build23.log`, DLL SHA-256 starts 4BCD153C029C686B. Cost: companions never get a squad role.
- Checked in the game in step 5, fight E, 2026-12-01 23:33 (`docs/feature-plan.md` lines 4383 to 4391): no crash. The player's group 877201A0 logged "is left out of the engine's strategy update: 2 members, and member 00000014 has no combat controller or no combat state (the player has none)" at 5734.7 s and 5900.5 s, with rows of 1, 2 and 3 members and never a strategy. Line 4523 of the plan says of step 5's crash that it is "not" this one ("player's group, repaired in version 23"). Status: repaired and checked once in step 5; no register line; the final pass has no listed try for it in the register.
- One side finding of that heavy read: a console `ForceGroupStrategy` (`fgs`) on a member of the player's group would crash the same way; the tools do not do it (`NOTES.md` tool state, no `fgs` on a teammate).

Sources

- `reference/wildcard/f3/step4/CrashLogger.2026-12-01-19-33-05.log`; session logs in `reference/wildcard/f3/step4/logs_fights/` (`NVCombat.log`, `NVCombat_squad.csv`), `place6_E.out`, `go6_E.out`, `E/`.
- `docs/feature-plan.md` lines 4152 to 4251, 4293 to 4296, 4383 to 4391, 4523; `MODLOG.md` lines 8707 to 8758; `NOTES.md` lines 519 to 521; `docs/final-pass.md` line 126.
