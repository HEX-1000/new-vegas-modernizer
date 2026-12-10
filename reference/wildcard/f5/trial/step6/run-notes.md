# F5 trial, step 6: run notes (light lane, 2026-12-05)

- prep: ok (`tgm True, third True, drawn True, kit short of: nothing`), `prep_ready.png` read.
- ref0: ok. Heading vs travel median at most 0.1 deg; roll Q 5.948, E -5.92; Q alone 485.2 units in 2 s;
  forward bit share during Auto Move 1.0 (so the Auto Move check sees it); rest camera X 67, Z -28, dist 80.
- Time of day changed from day to night during the sitting (pictures look1/2 are day, later ones night).
- Wall search (look1 to look8): the first "wall" (mark from the first sitting) was a gap between two buildings.
  `wall1` there ended with approach `blocked False` twice (the player slid 900 units along the wall): those two
  pushes were not against a wall and are not counted.
- Second wall (mark `wall`, pos -31449.96 -27506.07, yaw 233.17, flat concrete wall, approach `blocked True` both
  pushes): `wall1 --slide` ended "NO COVER after 2 push(es)". `IsIdlePlaying 0.0` both times; `wall1_in1.png`
  shows the player standing against the wall, no cover pose.
- Driver issue for the medium lane: the console answers "Spike is not restrained" and " is not sneaking", but the
  summary shows `GetRestrained None` and `IsSneaking None` (the driver does not parse these two answers).
- Stopped here: wall pushes made 2 of 4. Corner, low cover, first person, ref1 and report not run.
- (Medium lane, later the same day.) Run 1's files moved to `run1/` (`run1/raw/` the recordings). Cause and
  decisions: `docs/feature-plan.md`, F5, "Step 6's stop, read and decided". The rerun's files go here.
