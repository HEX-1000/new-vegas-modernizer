# F7 load crash, sitting 3 result (2026-12-07, light lane)

Game closed at the end. `L2219.fos` and `.nvse` stay in the saves folder. Nothing in the copy was changed.
No new CrashLogger log in either folder; the newest is still `CrashLogger.2026-12-07-00-45-48.log`.

## Part 1: CONTINUE start, watch on 00159832, console load of L2219

- Start by CONTINUE passed. NVCombat.log: "after all plugins loaded" 61.78 s, "a load starts" (the start) 88.67 s, 26.9 s between.
- `find1.txt`: 00159832 at 2628FEA0 (not 2627B138; the address is not a condition), first dword 0102F55C, ID at +0xC
  00159832, base form 00019391, root node present (vtable 010A8F90, 'Scene Root'). 00159830 at 2628FF70.
- Watch: `watching 2628FEA0 in 58 threads (58 set, 0 failed)`, value at the start 0102F55C.
- Console load: try 1 at 08:55:43, the line did not arrive in 30 s; try 2 at 08:56:15, "a load starts" 4.4 s after
  the line (NVCombat.log 173.263 s).
- The game exited at 08:56:18.315, code C0000005, about 2 s after "a load starts". `watch.txt`: `the process exited
  (code C0000005)`, `0 hits`, `value changed: no`. No `fault` or `second chance` line, no `.dmp`, no CrashLogger log.
- `fnv_watch_fault.py`: `hits 0 | last other record: none`, `0084893C is not among the stack words`.
- Case: 4a (game gone), then none of R1, R2, R3 (no fault record, so no "faulting form at"). By the plan: no second
  run. The crash is the 22:19:58 line's test (provoked by the console load).
- The watch did not see the write. It also saw no exception before the exit, so the breakpoints may not cover the
  crashing thread or the process died without a debug event the tool reports. Not read further here.

## Part 2: the load list (LOAD, L2219, no watch)

- list1: passed. `Responding True`, 00159832 at 2628FF08, first dword 0102F55C, root node present; heap used
  362.16 MiB of 800 MiB (45.3 %). Files `list1\find.txt`, `list1\heap.txt`. Its NVCombat.log was not copied before
  the next start overwrote it, so its seconds between "after all plugins loaded" and "a load starts" are not known.
- list2: passed. `Responding True`, 00159832 at 2628FF08, same first dword, heap 361.73 MiB (45.2 %). NVCombat.log:
  49.14 s to 77.69 s, 28.5 s. Files `list2\`.
- Between the runs the user closed and reopened MO2 once (after the part 1 crash). The plan does not make MO2's
  state a condition.
- No start crashed in this sitting; the only crash is the part 1 console load.
- Side observation: after list2 the game seemed to aim down sights all the time. The user found the cause: the Alt
  key (Alt+Tab) is the aim key. NVCombat.log shows "aim on at frame 3" right after each load and later toggles. Not
  a fault of the test.

## The user's answer about the pick

- Last night: not answered (the user's reply spoke only of this morning).
- Today (list1, list2): with the mouse ("fare ile seçtim herhalde"); no gamepad connected since this morning.
- Whether the pointer passed over other rows: the user does not remember.

## For the heavy lane

- The same save by the list passed twice today (mouse), after a CONTINUE start; the console load crashed with
  C0000005 about 2 s after its start, as in sitting 2's model, but the watch caught nothing.
- No crash in a start or in the list, so the 00:45:46 line's test did not recur.
- Open: the watch's blind spot (no hit, no fault record) and the pick (pointer over other rows) as a variable.

Read by the heavy lane, 2026-12-07 (docs/feature-plan.md, F7, "The load crash, sitting 3 read"):
- Windows logged the crash (event 1000, 08:56:16.648) and wrote `FalloutNV.exe.8072.dmp`: C0000005 at 0x00848A0C,
  a `push` in the load's second pass with esp above the stack's end, edx 0x0102F55B. The same fault as before.
  08:56:18.315 is when the dump was done, so the fault came within about a second of "a load starts".
- The watch got no exception event of the main thread, though its breakpoint was set there (dr0 0x2628FEA0 in the
  dump). A debugger does not get that thread's exceptions.
- The dumps of all four crashes name the record: FF0023E5 (index 10,076 of `L2219`), a created reference of the
  armor A4001F54 (`HelmetNVNCRTrooperStrapsCig`, DragbodyMerge.esp), at 0x2627B000 in this run. Not 00159832.
- Copies of the dumps and `loadframes.txt`: `reference/wildcard/crash/wer/`.
- Next: the medium lane builds the watch inside NVCombat ("The load crash, the watch inside NVCombat").
