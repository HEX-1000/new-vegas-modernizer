# The load crash, sitting 6 (2026-12-07, light lane)

Version 37 (Set3D guard on: bSet3DGuard 1, iSet3DGuardLog 32). No crash anywhere in the sitting.

## Before the game
- All expected values held: newest save Autosave - 8 (09:04:39); crash logs 2026-12-07-11-04-17 (game folder) and
  2026-12-01-01-54-28 (MO2 overwrite); newest dump FalloutNV.exe.9352.dmp; no NVCombat_probe files; registry
  DumpType 0x2 (DumpCount 4); INI as planned.

## Start (CONTINUE)
- Passed. pid 10004, Responding True, log line 1 "NVCombat 37".
- Site 0x00570D97: owned by the game (0x0056C7D0); patched. Guard installed.
- Start's load: one guard line for FF0023E5 at 0x2627B000, base 0000003B, vtable 0109B5AC, node 0x81074440,
  case 1. "1 plain nodes since the start".
- find1: first dword 0102F55C, root node 81074440, base form 0000003B at 2400EBA0.

## Console loads of L2219 (probe off): both passed
- load1: "a load starts" 143.6, "state reset" 775.3 (about 631 s). Guard line for FF0023E5, node 0x95726C84, case 2.
  Count 2.
- load2: start 939.2, reset 1570.9 (about 632 s). Guard line, node 0x81882190. Count 3.
- Each load took about 10 minutes. Sitting 4's note says a console load of F3Lab took about 150 s. Cause not
  looked into. wc_f3.py logged "no new 'state reset' within 600 s" each time, then the reset came 5 to 10 s later.

## load3 with the probe (sAddr1 = A + 0x20 = 2627B020): passed
- Try 1 of the load line did not arrive in 30 s; try 2 worked. Start 1622.6, reset 2254.2. Guard line, node
  0x9A816EF8. Count 4.
- probe.txt: arming 1 "self test passed", threads 58 seen, 58 set, 0 failed; slot 0 (form FF0023E5) armed;
  slot 1 (2627B020) armed; slot 2 not armed (empty); slot 3 (self test) 1 hit. Hits per slot [0, 0, 0, 1], 0 faults.
  Disarmed (PostLoadGame), values at the end 0102F55C and 2400EBA0 (slot 1 unchanged).
- So the forecast "a write of XMarker's form address to the base field inside the load" did NOT show: slot 1 had
  no hit. The probe's "case" line was not read (no fault).
- find2 and find3 (find3 taken after the load): form at 2627B000, first dword 0102F55C, root node changed each
  time (81882190 in find2). Files: find1.txt, find2.txt, find3.txt.

## Not checked (as the plan says)
- Set3D's real ebp chain; calls from other threads. Who built XMarker's base and the plain node stays open.

## End
- bLoadWatch back to 0 (sAddr1 still 2627B020 in the INI; harmless with the watch off).
- Game closed 13:53:59. No new crash log in either folder, no new dump.
- NVCombat_probe files moved to `end\`. NVCombat.log copied (4 "plain nodes" count lines, last 4).
- Newest saves: Autosave - 9 (13:53:58, written as the game closed), then 8 and 7. CONTINUE loads Autosave - 9.
- Registry entry, [Fix], L2219.fos and .nvse unchanged.
