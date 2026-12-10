# T3 (2026-12-03, plugin 30, set 8, F10.bOn=1, Squad.bScriptFight=1, hurt-at 0, 120 s)

Files: docs/f10-take/T3/. Log: NVCombat.log t 3257 to 3276 (the lines at 2860 to 2969 are earlier, outside this take).

- The console's StartCombat reaches the plugin's hook: 15 "script fight: StartCombat on <ref>" lines in the take
  (8 men, one per second, 3257.6 to 3264.7). The combat state in the line is "no state yet" for some and "the new
  state is the script's fight" for others.
- Each of the eight men got "none -> fight (a script started his fight)" at 3265.16 to 3265.99 (frames 95447 to 95497).
- "squad weigh: the gate is left to the engine" for FF0023D4, FF002347, FF002345 (3265.3 to 3268.0).
- By the odds afterwards, all four gangers: FF002347 give way at 3267.16 (R 0.0596), FF001720 at 3268.17 (R 0.168),
  FF002345 at 3269.18 (R 0.0306), FF002346 at 3276.19 (R 0.0426). No trooper gave way.
- "f10 test:" at 3275.2: planner 967, others 0; F10's verdict given 260, unlike the engine's 36; verdicts 964, give way
  18, repositions 0. 4 squad flight lines after 3265. No line of item 10's "should not hold" list.
- Question for the heavy lane: the gangers' verdict by the odds came 2 to 3 s after the script's fight, not "after
  the first hit that damages him" as item 5 expected. Whether any of them had been hit by then is not read here
  (health column of the CSV not checked).
After T3: Squad.bScriptFight=0 (done).
