# F3 step 8: results so far (2026-12-02, light lane)

Settings: A = bFleeHome 0, fHelpless 0, bRally 0 (v26 features off). B = bFleeHome 1, fHelpless 0.5, bRally 1.
Both pairs: same mod list, same kit, same door start. Counts are NVCombat.log lines inside each take's window.

| take | setting | armor | save | inside | deaths (reloads) | flight lines | rally starts | rally ends | squad groups | members seen fleeing |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | B | power armor | #0013 | 10 min | 0 | 11 | 3 | 2 | 19 | 9 |
| 2b | B | none | #0015 | 6 min | 0 | 2 | 1 | 1 | 18 | 1 |
| 3 | A | none | #0016 | 11 min | 3-4 by the user (6 reloads in the log) | 15 | 0 | 0 | 34 | 7 |
| 4b | A | power armor | #0017 | 4.5 min | 0 | 5 | 0 | 0 | 24 | 7 |

Void attempts (kept as `*-death1.*`): take 2 (B, no armor) died after 29 s; take 4 (A, armor) died after 70 s.

Notes
- Take 3's six reloads include loads the user made himself; deaths by the user's count: 3 or 4.
- The user's first judgement after take 3 (A, no armor): the NPCs were clearly better than before (in take 2b).
- Crash logs: none new in either folder after any take. "NOT as read" and "FAILED": none. Probe before each take: 0 not forms.
- Saves differ between pairs (#0015 and #0016 are not the same file; #0017 is new), so one pair is not a clean test.
- Not yet done: the five Turkish questions of the plan (item 7), the frame pass with B's keys and bLog 0, the report to the heavy lane (item 8).
- Open for the heavy lane (from the previous handoff): whether a running flight ends when the man is no longer outmatched; flag bits other than 1.

Files: take1.*, take2b.*, take3.*, take4b.* (mkv, cells, watcher notes), take*-squad/ (console.txt from `wc_f3_squad.py`).

## The user's answers (2026-12-03, Turkish, translated)
- (a) Best take: no idea.
- (b) A convict gave way "while in armor" (he did not say which armored take, 1 or 4b): he went somewhere behind and took cover. Whether
  that made sense he does not know; he would accept a full bail-out far away and hidden, but hiding in a place still in view does not
  look sensible.
- (c) Did one come back to fight: he did not notice; if it happened it did not stand out.
- (d) Nothing senseless that stood out.
- (e) Difficulty fine; with focus and the right weapon he would not die.
He was not told which take was A or B. Open: which armored take the cover-taking was in (cells and videos: take1.mkv, take4b.mkv).

## State left
- INI (MO2 mod `[NoDelete] MU NVCombat`): [Squad] bLog 0; bFleeHome 1, fHelpless 0.5, bRally 1 (B), set 2026-12-03 by the heavy lane at the user's word.
- Frame pass with B's keys and bLog 0 (step 7 item 7) not done; it waits for version 27.
- The heavy lane's reading and the decision: `docs/feature-plan.md`, F3, "After step 8".
