# T1 (2026-12-03, plugin 30, set 8, F10.bOn=0, hurt-at 0, 120 s, watching only)

Files: `docs/f10-take/T1/` (fight8.mp4, console, placed pictures, go.out). Log: `NVCombat.log` t 1277 to 1311.

Start-up check (item 2 of the plan): no line of item 10's "should not hold" list; table line: 94 kinds, 7135 bases,
48 classes, 4 creature types, 234 plugins, 7282 lines, 0 not understood; 9 of 9 squad calls point at NVCombat;
StartCombat's table entry was the game's 0x005C1750, replaced and chained.

Kinds and confidence as the roster: 4 x powder_ganger (full, confidence 3, "via placed base"), 4 x ncr_trooper
(full, confidence 3).

Verdicts (t = log seconds; the first lines came at 1277.04):
- ganger FF002346: fight -> give way at 1278.05 (R 0.0523, threshold 0.541, J 0.23; 1 of 1 targets known)
- ganger FF002344: give way at 1280.07 (R 0.135, thr 0.617, J 0.28; 2 of 4 known); back to fight at 1287.09 "a rally
  holds" (R 0.193); give way again at 1311.12 (R 0.288, thr 1.06 at health 0.28)
- ganger FF002345: give way at 1281.07 (R 0.0195, thr 0.698, J 0.23; 2 of 4 known)
- ganger FF002347: give way at 1288.09 (R 0.0253, thr 0.702, J 0.23; 2 of 4 known)
- troopers FF0023D4, FF0023EA, FF0023D2, FF0023E2: only "none -> fight (no enemy known)" lines at the start
  (thr 0.365 to 0.504, J 0.50); no later change line, so none gave way.

Counts: "f10 test:" at 1307: planner 696, men not in high process 0, state's update 0 (only the planner call is
used in this fight); F10's verdict given 0 0 0 (bOn 0, as wanted); verdicts made 690, give way 8, repositions 0.
Squad flight lines: 18. Fight result: three gangers dead, one alive at the end (health 90.5, 690 units away).

Not yet done: the per-man fown/fest/ftrue and the engine's ratio columns from the CSV, and the time from verdict to
goal 2 (T2 measures it with F10.bOn=1). Crash logs: read at the end of the session.
