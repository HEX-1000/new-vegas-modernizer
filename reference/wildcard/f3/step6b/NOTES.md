# F3 step 6b, 2026-12-02 (light lane)

Item 1 done: `[Squad]` bEnable 1, bFlank 1, bFlankFirst 1, bLog 1 (now 0), fLogInterval 0.5, bFlankNotice 0, iNotice* 7/50/8.

Item 2 done (frame pass, version 24, bLog 1). Files in `frame/`.
- Console `load S0Frame` took 152 s (log 251.2 to 403.4 s); pass 1 not counted.
- Pause-menu reload: "a load starts" 678.885 s, "state reset" 679.849 s, so 1.0 s (limit 5 s). The load lists S0Frame as "SOFrame" in the menu, 14th row from the bottom, and shows a missing-content prompt (Yes).
- Pass 1: 8,912 frames, median 16.68 ms, largest 52.89, 5 over 33.4 ms (27.08, 41.71, 55.9, 57.05, 107.21 s).
- Pass 2 (counted): 8,911 frames, median 16.68, p95 16.79, p99 16.89, largest 37.67, 3 over 33.4 ms:
  55.89 and 57.04 s (the console steps) and 109.18 s (one frame of the 65.5 s pair). No other frame. No stop event.
- No "FAULT" or "SQUAD FAULT" line, no new crash log, no freeze.

Item 3 not done. `tools/review_video_f3_step6.py` covers M1 only, in ASCII captions. M2's flee (FF0023C1, log 593 to 615 s):
`fight6.mp4` has no clock mark, and the men are far and small in it. Estimated offset, not verified: video 8 s about log 593 s.

Heavy lane, same day: the offset measured, video t = log t - 584.7 s (the player's push at log 671.3 to 672.3 s seen as a
ground shift at video 86.55 to 87.5 s), and the man found on screen from the log. `m2-ring.csv` (from `tools/f3_m2_ring.py`)
and `m2-ring-check.png`. The video's cut points, ring and captions: `docs/feature-plan.md`, F3, "Step 6b, items 1 and 2
done; M2's flee placed in the video".

Items 3 to 5 done (light lane, 2026-12-02). Item 3: `review_step6.mp4` (76.3 s), built by `tools/review_video_f3_step6b.py`;
contact sheet checked (captions, ring, end card fine).
User's answers (item 4):
- (a) M1: yes, the message was true; the men really moved to the flank.
- (b) Text stays as is ("They are moving to flank you."); no side named.
- (c) Notice on, values unchanged (Perception 7, Survival 50, Intelligence 8).
- (d) M2: wants a clear decision, not a dial. The ganger fell back, then came back to the same spot with conditions
  unchanged: "saçma" (senseless). A return would make sense only if conditions changed, for example coming back
  with allies in a crowd. Neither "more" nor "less": a hurt man who fled must not return alone to the same
  place unless something changed. (The "4" at the end of his reply was a typo.)
- (e) Weigh the odds on sight (version 25 gets the key that opens the 120 s gate).
Item 5 done: `Squad.bFlankNotice=1`, `Squad.bLog=0` in the NVCombat.ini of the MO2 profile.
