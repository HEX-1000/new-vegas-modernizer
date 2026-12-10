# Sitting 5 result (2026-12-07, light lane)

- Full dump: set (DumpType 0x2, DumpCount 0x4). Dump FalloutNV.exe.9352.dmp, 1,962,426,928 bytes, in run1.
- Start 1 (CONTINUE, probe off): passed. Process 9352 Responding True; NVCombat 36; log had "probe load watch 0", no "probe: arming". No second start needed.
- Catch: probe on by INI, "probe load watch 1" line seen. find1.txt: FF0023E5 form at 2627B000, first dword 0102F55C, ID FF0023E5, root node 82C76AB8 (not 0).
  Deviation: base form 0000003B at 2400EBA0 (plan expected A4001F54). Noted, went on.
- Run 1 (console load L2219): case a, game gone about 4 s into the load (crash log 11:04:17, playtime 00:02:07).
  - Fault: C0000005 at 8D036015 (no module), params 0 2AAE8B43. Not 00AA939F, so W1 applies.
  - probe_log: W1, the writer is caught. hit 2 at 2313 ms, thread 5000, slot 0 2627B000, 0102F55C -> 0102F55B, eip 005101CC (FalloutNV.exe). hit 3 same on slot 1. Self test passed, 58 threads set, 0 failed.
  - Frames of the writer: 0050F97E < 0050EA08 < 0050F758 < 005F7893 < 005F7A28 < 005F75BF < 0042B8A7 < 005624B0 < 00932A34 ... up to the console (improved_console.dll, 005AC29A).
  - loadframe.txt: buffer index 10076 of 11973, form FF0023E5 type 3A at 2627B000, the form's first dword 0102F55B, flags 00200508 (was 00000508), load buffer 1C13EBD0.
  - Faults 2 to 4 are inside CrashLogger.dll, after fault 1.
- No further start (plan: after W1, step 4). Probe off (bLoadWatch=0), probe files moved to end\. Game closed (no FalloutNV process).
- Crash register: a console load's crash is the 22:19:58 line's test, not a new line.
- Registry entry stays set. L2219.fos/.nvse stay in saves.

Files in run1: probe.txt, loadframe.txt, NVCombat_probe.log, NVCombat_probe_9352_1.dmp, NVCombat.log, CrashLogger.2026-12-07-11-04-17.log, the full dump. threads.txt and find1.txt in the sit5 folder.

Back to the heavy lane: read W1's writer at 0x005101CC (a decrement of the first dword, the code at 0x0050F97E and up) and who sets 0x2627B000's block for freeing.
