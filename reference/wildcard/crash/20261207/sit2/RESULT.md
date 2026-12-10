# Sitting 2, result (stopped before the watch)

Outcome: no run. The game crashed during the main-menu LOAD of `L2219` (plan step 1 to 2), before "hazır" and before
the watch. The plan has no case for this, so the work stopped here.

Facts:
- Crash log: `prepcrash-CrashLogger.2026-12-07-00-45-48.log` (copy; original in `$g\Crash Logs`). Log time 00:44:25,
  playtime 00:01:21.
- `prepcrash-NVCombat.log`: last line is `[79.912] a load starts at frame 0`. The crash came about 1.4 s after it.
- Exception: ACCESS_VIOLATION, thread Main, eip 0x00AA939F (FalloutNV.exe, game code, not heap data), ebp 0x001AF0AC.
- Registers: eax 82DDF5F8, ebx FFFFFFFF, ecx 89094664, edx 89094664, edi 3333CB40, esi 53E80264, esp 001AED38.
- Calltrace: 0x00AA939F, 0x00AA7B33, 0x00AA3F90, 0x0040100E, 0x0086455C, 0x00848A18, 0x0085084B (the load
  entry, as in the earlier crashes), 0x008467D3, 0x007D3548, then Stewie's Tweaks
  `SkipLoadConfirmation::StartMenu_LoadSelectedSaveIfInLoadMenu`, then jip_nvse `MenuHandleClickHook`.
- Differences from the three earlier crashes: the frame below 0x0085084B is 0x00848A18 (earlier 0x0084893C), and the
  fault is in 0x00AA939F, which no earlier log had. The load came from the main menu, which the sitting 1 reading
  expected to pass.
- Not done: `find`, the watch, the second run, the updates to the plan's status paragraph and "Open" item, the
  crash register line, the `sit1/RESULT.md` note and the memory note.

Goes to the heavy lane: a main-menu load of `L2219` crashed, which goes against "that load passes".

Read by the heavy lane, 2026-12-07 (docs/feature-plan.md, F7, "The load crash, sitting 2 read"):
- The fault is in the game's default heap allocator (0xAA8F50), called for the data of record 11,968 of 11,973
  (creature 00165C37, 8,500 bytes) in the load's second pass. The heap's bookkeeping was wrong before the call.
- One fault with the 21:23:57 line or a fault of its own: not decided by reading. Its own line in the crash register
  (2026-12-07 00:45:46).
- Not the save's bytes alone: the same bytes (`Autosave - 3` of 22:18:30) passed a main-menu load by CONTINUE at
  22:20 on 2026-12-06. New in this load was the start menu's load list.
- The updates left open above are made, except the memory note's wording, which changed (the main menu's LOAD is no
  longer the advised start).
- Next: "The load crash, sitting 3" in the same file (start by CONTINUE; the load list tried on purpose at the end).
