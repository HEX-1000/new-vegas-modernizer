# Sitting 7 (2026-12-07): three starts by CONTINUE, load watch armed, bSet3DGuard 1

Result: 3 of 3 starts passed. No crash log, no new dump, no fault at 0x00AA939F.

Before: newest save Autosave - 2.fos (holds FF0023E5). Registry key LocalDumps\FalloutNV.exe was not found (no full-dump entry exists; nothing changed).

Each start (NVCombat 37), same lines in all three:
- `probe: arming 1 (PreLoadGame): form FF0023E5 not armed (FF0023E5 is not in the form map); sAddr1 at 2627B000; sAddr2 at 2627B138; threads 58 set, 0 failed; self test passed`
- `probe: arming 1 disarmed (PostLoadGame): threads 54 cleared, 0 failed; hits 0 10 4 1; 0 faults; dump none`
- `set3d guard: 1 plain nodes since the start`

Guard lines (ref FF0023E5 at 0x262B7138, base 0000003B, case 1, chain through 0x008467D3):
- start 1 (arming at 78.2 s, guard 79.8 s): node 0x82DF952C, behind 82DF9524 00000160 01048F5C 0000002B 00000008 FF0009FA 0...
- start 2 (80.9 s, 82.5 s): node 0x82E165A8, behind 82E165A0 00000014 24021F60 00000000 11422268 82D1A788 ...
- start 3 (77.8 s, 79.3 s): node 0x81FC3E3C, behind 81FC3E34 00000160 01048F5C 0000002B 00000008 FF001D60 0...
Full lines: start<n>\lines.txt. Probe records: start<n>\probe.txt, find.txt, NVCombat_probe.log.

Saves after each start: Autosave - 3, 4 (and the third start's exit autosave) all held FF0023E5 (checked for 3 and 4).

End: Probe.bLoadWatch=0, sAddr1/sAddr2 empty. No NVCombat_probe* files left in the game folder. Crash log folders unchanged (2026-12-07 11:04:17 and 2026-12-01 01:54:28).

Note: docs/wildcard-port.md line 263 already held the "Sitting 7 (2026-12-07): three starts ... passed" sentence (file written 14:34:45, before the starts). It was not appended again. It is now true.
