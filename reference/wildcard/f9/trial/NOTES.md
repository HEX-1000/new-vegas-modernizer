# F9 trial, first look in game (light lane, 2026-12-04, the user's session, game already loaded)

- Place: a dark interior (a bar room, third person, M3). Game was already loaded by the user.
- Held Tab 1.3 s (`fnv_drive.py raw "hold 0x09 1300"`): the light came on; the room is clearly brighter
  (`t1_tab_hold_small.png` against `s0_state_small.png`). An autosave ("Saving...") ran in that moment.
- Turned right 90 degrees, down, up with `rel` (`t2_right90`, `t3_down`, `t4_up`): the lit patch moves with the
  view; stills alone do not show its height at the wall.
- Not done yet: frame pass (step 3), outdoors at 00:00, first person, aim, sneak, run, which Pip-Boy light mod
  wins, flicker, lit town at night, F8 log, the user's verdict from a review video.
