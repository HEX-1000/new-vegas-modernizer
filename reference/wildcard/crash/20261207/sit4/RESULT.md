# Load crash, sitting 4 (2026-12-07, light lane) - RESULT

Outcome: no console-load run happened. Both starts (CONTINUE from the main menu) crashed inside the load, with the
probe armed. Step 5 done after the second crashed start, as the plan says. Goes to the heavy lane.

## What was done
- Version 36 installed. Probe INI: bLoadWatch=1, sForm=FF0023E5, sAddr1=2627B000, sAddr2=2627B138.
- Start 1 (pid 13160, crash log CrashLogger.2026-12-07-10-17-14.log) and start 2 (pid 11892,
  CrashLogger.2026-12-07-10-32-51.log). Files in `start1\` and `start2\`: crash log, NVCombat.log,
  NVCombat_probe.log, probe.txt, Windows dump (start 2 also loadframe.txt).
- Step 3 and 4 (find, threads, the L2219 console load) were NOT run: the game never reached the world.
- Step 5: Probe.bLoadWatch=0 set; probe files moved to `end\`; game not running; L2219.fos/.nvse still in saves;
  the newest autosave is still Autosave - 8. No new crash log in `overwrite\Root\Crash Logs` (newest 2026-12-01).

## Both starts, identical
- Arming 1 (PreLoadGame): self test passed, 58/59 threads set, 0 failed. No disarm record (game ended in the load).
- Slot 0 (FF0023E5): not armed (not in the form map at the main menu's load). Slots 1 and 2 armed.
- Slots 1 and 2 were written during the load (2627B138 at 47 ms / 938 ms, 2627B000 at 453..515 ms / 1344..1407 ms),
  all from the main thread, values 00000019 -> 0 -> 01011D68 -> 0101C794 -> 0102F55C (first dword ends 0102F55C).
  Those are the load's own writes of other objects at those addresses, not the helmet.
- Fault 1: C0000005 at 00AA939F (FalloutNV.exe), main thread, after 734 ms (start 1) / 1750 ms (start 2).
  Load frame 001AF614: buffer index 11975 of 11975 (the last record), form ID 00159830, form type 0000003A,
  the form 2628FF70. Crash log call trace starts 00AA939F < 00AA7B33 < 00AA3F90 < 0040100E; JIP's
  MenuHandleClickHook is on the stack (the CONTINUE click).
- probe_log.py says "W2: 2628FF70 is not an armed address". Not acted on: W2 is defined for the console-load run
  (step 4a), not for a crashed start. sAddr1 was NOT changed.
- Fault records 3 and 4 are in CrashLogger.dll (the crash logger itself faulting after fault 1).
- start 2 loadframe.txt: "the form's 0x68 bytes: not in the dump"; last reference that passed the call 2628FF70,
  mismatch byte 00.

## For the heavy lane
- The start's crash is the load crash itself, with form 00159830 (plan expected 00159832 / FF0023E5) at 2628FF70,
  the last record of the save CONTINUE loads. It is reproducible (2 of 2, same record, same eip).
- The probe's slots were not on the faulting object, so no write to it was caught. Option for a next sitting:
  sAddr1=2628FF70 (the W2 reading) with the same start. Not tried (plan: at most 3 runs, no switch tried).

Read by the heavy lane, 2026-12-07 (docs/feature-plan.md, F7, "The load crash, sitting 4 read"):
- The two starts crashed with the 00:45:46 line's fault (the default heap's allocate, 0xAA939F), not with the load
  crash of the console loads. It is not a new line of the crash register.
- 00159830 (`BrahminRibcage`) is not 00159832 (`SkeletonTorsoNaked`), and it did not fault: the frame's index is
  11,975 of 11,975, so the loop over the records was over and the frame's form is the last record's. Its 0x68
  bytes in the fault record are a whole reference. `sAddr1=2628FF70` is not run; W2 is for the console load's
  fault only.
- New: in both starts the free block the allocator took came from the list of 2,132-byte or 2,136-byte blocks and
  carries the size 0x0627B000 with the "not committed" flag. That fits the word 0x2627B000, the pool cell where
  the load makes a reference at 515 ms (start 1), by Claude's reading the helmet FF0023E5. Sitting 2's size,
  0x062B71A0, has the form of a pool cell's address too.
- Whether the armed probe has a part in the start's crash is not decided: two of two with it, but the same fault
  came without it in sitting 2, and `Autosave - 8` was loaded for the first time here.
- Next: "The load crash, sitting 5" in the same file (a start by CONTINUE with the probe off, Windows set to write
  a full-memory dump, and the console load with the probe if a start passes).
