# T2 (2026-12-03, plugin 30, set 8, F10.bOn=1, hurt-at 0, 120 s)

Files: `docs/f10-take/T2/` (fight8.mp4, console, go.out). Log: `NVCombat.log` t 2269 to 2300. Refs are new each place
(the men FF002347 and FF0018CA changed roles against T1); kinds were read from the log lines.

"f10 test:" at 2299.7: planner 895, men not in high process 0, state's update 0; F10's verdict given 188 0 0, of
these unlike the engine's 31 0 0; verdicts made 889, give way 15, repositions 0. Only the planner call is used.
No line of item 10's "should not hold" list.

Verdict to goal 2 (frames from the squad CSV, about 60 frames per second):
- FF002345 (ganger): give way frame 64836, goal 2 at 64866 (30 frames, 0.5 s)
- FF0018CA (ganger): give way 64896, goal 2 at 64926 (30 frames, 1.0 s by the CSV clock)
- FF002344 (ganger): give way 64957, goal 2 at 64987 (30 frames, 1.0 s)
- FF002346 (ganger): give way 65737, goal 2 at 65744 (7 frames, 0.1 s)
Each gave a "squad flight" line (type 12, FindCombatLocation) with cover or an ally as the answer. Goal 2 rows:
FF0018CA 21, FF002346 12, FF002344 5, FF002345 3. The four troopers: 0 rows of goal 2, none fled.

Rally: "give way -> fight (a rally holds)" for FF0018CA twice and FF002346 once, each followed by a new "give way (the
odds)" 1 to 6 s later (FF0018CA: 2279.7 rally, 2280.7 give way, 2288.7 rally; FF002346: 2285.7, 2289.7, 2295.7).
The men flip between flee and fight; to be judged in the video.

Not found: a ganger with "give way" who still attacked 10 s later (not checked row by row beyond the first goal 2).
Not yet: the user's judgement of the video; crash logs (read at the end of the session).
