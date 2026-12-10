# Load crash sitting, 2026-12-07 (light lane run, stopped at step 3)

Files are in this folder.

- Step 1: game closed, newest old crash log was CrashLogger.2026-12-06-22-19-58.log, L2219.fos/.nvse present.
- Step 2 (player watch): passed. find_player.txt: form 808843DC, ID 00000014 at +0xC, first dword 0108AA3C in FalloutNV.exe.
  player/watch.txt: 54 threads (54 set, 0 failed), detached: yes, 0 hits, value unchanged. Game responding after.
- Step 3, load 1 (load-console.txt): 'a load starts' after 4.6 s, 'state reset' after 280.8 s, no crash. The user then
  closed the game (Alt+Tab trouble), so the God Mode line and find1.txt were not taken. Not a crash.
- Step 3, load 2 (load2/load-console.txt): same save, no watch, no death. 'a load starts' 3.7 s after the command,
  game crashed about 3 s later. New log: CrashLogger.2026-12-07-00-23-42.log (copied here; Application Error event 1000
  at 00:23:42; NVCombat_load2.log copied).
  - EXCEPTION_ACCESS_VIOLATION, thread [FNV] Main, playtime 00:01:45.
  - Top frame: corrupt stack or heap? at 0x9D03600A; then FalloutNV 0x0084893C, 0x0085084B, 0x005C554E, 0x005E234B...
    through improved_console ScriptExecuteHook (the console command running), nvse_console_clipboard, 0x0071C84B.
  - eax 0x8D035FFF, ebx 0x80000001, ecx 0x33713F17.
- Result: the same load passed once (280 s) and crashed once (3 s) with no watch and no death. The fault repeats
  without a death. The same save, same start (CONTINUE, then console load).
- Not done: find1.txt, runs A and B. The watch was not attached during either load.
- To the heavy lane: the plan says a crash in this load goes against the model. Decide the next run (watch on 00159832
  during a load that crashes, or read this log in full).
- Read by the heavy lane, 2026-12-07 (docs/feature-plan.md, F7, "The load crash, sitting 1 read"): load 2's crash
  fits the model. Load 1 ended with `Autosave - 6.fos` (00:21:00, the lab line's spot), and the second start's
  CONTINUE loaded that save, not `Autosave - 5` (Goodsprings). So load 2 ran with the skeleton's 3D present.
  Next: "The load crash, sitting 2" in the same file.
- Sitting 2 stopped before its run (`../sit2/RESULT.md`): the main-menu LOAD of `L2219` crashed in the heap
  allocator. Next: "The load crash, sitting 3" in `docs/feature-plan.md`, F7.
