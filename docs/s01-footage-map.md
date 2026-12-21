# Episode S01: the footage, shot by shot

Written 2026-12-19 (middle lane, Opus 5.5), step 2 of `.claude/handoffs/20261219-light-to-middle-sitting-2-end.md`.
Input: the 25 kept takes of `../showcase/play-20261217` (take01 to take28 less 06, 12, 15, 16), their
`checks/*.check.txt`, and the logs of the three game starts (`logs/sit1-start1`, `logs/sit2-start1`,
`logs/sit2-start2`). The game was closed; nothing was recorded or changed in the game.

## How a log line was placed in a take

`tools/s01_log_to_takes.py <D>` (new) turns a log time into PC time with the log's clock lines (one every 10 s,
interpolated) and then into a take position with the take's `clock.json` (`first_bytes_unix_ms`). Checked on the
frames: the corner message of a return is absent 0.5 s after the computed time and present 1.5 s after it
(take13), or comes in at 0.5 s (take26). So a position below is right to about 1 s, and the event is never
earlier than given. Frames were read at -2, +0.5, +1.5 and +3 s of each event, and contact sheets of 24 s around
each return.

Around every event below, the `check` counts 47 to 60 new frames per second, so the takes that fail the 5 % line
have their stalls elsewhere. take04's stall at 305 to 314 s ends 20 s before Lowell's return.

## The events on film

| take | position | log (start, s) | event | seen on the frames |
|---|---|---|---|---|
| take04 | 05:35.7 | sit1, 4574.6 | Lowell (Jackal, melee) returns, 3734 units away; escort spawn FAILED, so alone | message "Lowell, the Jackal who ran from you 3 days ago, has found you." from 05:37; first person, night |
| take04 | 05:42.7 | sit1, 4581.6 | Lowell is dead, 6179 units from the player | "Lowell is dead."; the player's ammo stays 6\22 from return to death |
| take05 | 04:41.7 | sit1, 5423.9 | flank start, group of 4, notice shown | "They are moving to flank you." from 04:43; third person, shotgun; the weapon menu is open 2 s before |
| take05 | 07:38.5 | sit1, 5600.7 | a Viper (later Belle) gave way and got away | "A Viper got away from you. This is not over."; the man is not seen in the frames read |
| take07 | 06:33.6 | sit2 s1, 588.8 | group of 2: strategy fall back | nothing seen: the player runs through rocks at night, no enemy in view |
| take07 | 12:24.5 | sit2 s1, 939.7 | Ember (Jackal, melee) returns with 1 escort | message "... has found you. And not alone." from 12:52 (the message waits until he fights) |
| take07 | 13:03.6 | sit2 s1, 978.8 | Ember is dead, 5757 units from the player | "Ember is dead."; the player's ammo stays 11\0 |
| take07 | 14:19.8 | sit2 s1, 1055.0 | a Powder Ganger (later Lefty) got away | message on screen; night, the Strip's tower in view; the man is not seen |
| take13 | 04:12.3 | sit2 s1, 7700.9 | Coral (Viper) returns with 1 escort | message "Coral, the Viper who ran from you 5 days ago, has found you. And not alone." from 04:15; the player in third person takes cover behind a car ("[HIDDEN]") |
| take13 | 04:34.4 | sit2 s1, 7723.0 | Coral is dead, 2603 units away | the player's ammo stays 4\15; Coral and her escort are not seen in the frames read |
| take26 | 06:15.3 | sit2 s2, 33522.6 | Lefty (Powder Ganger) returns with 1 escort | message from 06:16; the weapon menu is open 06:16 to about 06:20, the message is still on screen after it closes |
| take26 | 06:35.8 | sit2 s2, 33543.1 | the escort gives way (health 0.54), dies 2 s later | |
| take26 | 06:36.3 | sit2 s2, 33543.6 | Lefty is dead, 2449 units away | the player fires (ammo 32 to 23, hit marks), a small figure far ahead, then "Powder Gangers Infamy Gained!" |
| take26 | 09:44.8 | sit2 s2, 33732.1 | flank start, group of 4, notice shown | notice from 09:45; the player has just come out of a door (New Vegas Medical Clinic) |
| take27 | 00:38.9 | sit2 s2, 34089.1 | a Fiend (Hex) got away | "A Fiend got away from you. This is not over."; third person, the man not seen |
| take27 | 03:04.3 | sit2 s2, 34234.5 | flank start, group of 4 (2 with the flank role), notice shown | notice from 03:05; first person, rifle, a bighorner near |

Not on film: Belle's return at 38364.1 s of start 2 (escort spawn FAILED, dead 20 s later, 2040 units away). The
recording loop had ended after take28. Flank starts with no notice line (the reason was not read):
take05 05:29.9, 05:56.1, 13:51.6; take07 12:58.7; take13 02:38.7, 04:02.0.

The handoff named five events (Coral's and Lefty's returns, two flank notices, Hex's escape); the table has sixteen. New to the record: Lowell's return in take04,
Ember's return in take07, the flank notice in take05, and the two "got away" messages in take05 and take07.

## The shot list

| ID | need | on film | where | what is missing |
|---|---|---|---|---|
| G01 to G04, G06, G07 | must | no | block A was never run | all of it |
| G08, G10 | must | no | block B was never run | all of it, with the squad CSV of each fight |
| G09 | want | no | | the fallback (the squad log line) is in every log |
| G11 | must | yes, 3 | take05 04:42, take26 09:45, take27 03:05 | none; take27 is the cleanest (no menu, no door) |
| G12 | want | log only | fall back take07 06:34; gave way take05 07:38, take07 14:18, take26 06:36, take27 00:27 and 03:00 | the men giving way are not seen in the frames read |
| G13 | want | yes, 3 messages | take05 07:39, take07 14:20, take27 00:39 | the man running is not seen |
| G14 | must | yes, 4 returns | take04 (Lowell, alone), take07 (Ember), take13 (Coral), take26 (Lefty) | see below |
| G16 | must | log exists | `logs/sit2-start1/NVCombat.log` (exit line: 362030 camera frames, 0 faults); sit1 also; start 2 has no exit line (freeze) | V, Arca records it |
| G17 | must | | | V, on the recording day |
| G18 | must | travel yes | third-person walks and runs in take05, take07, take13, take27 and others | the clean fight (F2) is not picked here |
| G19 | want | no | sitting 5 | all of it |
| G20 | must | log part yes | all three starts: `fix written postpostload`, player list 1317, first person 512 | the note's table and the starts.csv count (V); sitting 4's item 4.5 is not needed for the log |
| G21 | want | no | sitting 4 | all of it |

### G14, the four returns

The plan's G14 is the rival's name on screen and the escorts with her. The name is on screen in all four. "And not
alone" is in three (Ember, Coral, Lefty). The rival is seen as a person in one: Lefty in take26, far ahead and
small, while the player shoots him.

In the other three the player did not kill the rival: the ammo counter does not change from the message to "is
dead", and the rival died 2603 to 6179 units (about 37 to 88 m) from the player, 6 to 39 s after the return. The
log does not say who killed them. The squad CSV gives Lowell's and Coral's group 2 targets, so someone besides the
player was in their fight; a teammate is the likely one, not proven. A camouflaged NPC runs past the camera 3 s
after Lowell's death.

take26 is the best G14 take: the return, the message (after the weapon menu closes at about 06:20), the shots
and the death in 21 s, frame rate 52 to 60. Its flaw for F6 is that the meeting is not seen before the first shot.

## The FAILED line of sitting 1

Sitting 1's summary had "3 lines sent, 1 FAILED". The failed line is Lowell's escort: "the spawn of an escort
(base 1B0028E2): the function gave a reference that is not an NPC of that base". Belle's return in start 2 failed
the same way (base 00167DFB). Both are faults of the plugin's check, not of the game:

- `RivalSpawn` (`plugin/src/main.cpp`, about line 6243) accepts the new reference only when its base form is the
  base it asked for.
- 00167DFB is `VViperGangSpawnNRGunD` (FalloutNV.esm) and 1B0028E2 is `TLDJackalGangMember` (TLD_Travelers.esm).
  Both take their traits from a leveled NPC list (TPLT to an LVLN: 0015F93F and 00167DD6). The one working escort
  base the log names, 00101C8C (Lefty's escort), has an NPC as its template. Most likely the engine gives a
  reference of an LVLN-template NPC a base made at the spawn, so the check fails although an NPC was placed (not
  read on the reference itself).
- That NPC stays in the world: no name, not in the party, no StartCombat order, not tracked and not put away.
  This is a leftover the rival design does not expect.
- 26 of the 344 E bases found in the two masters have an LVLN template: viper 12 of 47, jackal 8 of 58, fiend 4 of
  110, powder ganger 2 of 28 (`tools/rival_lvln_bases.py <table> <FalloutNV.esm> <TLD_Travelers.esm>`, new; the 10 other
  E bases are in other plugins and were not read). Each escort pick of a Viper rival has about one chance in four to fail.

A fix would accept a reference whose leveled origin is the asked base (most likely kept in the reference's
leveled-creature extra data; not read in this repository), or leave LVLN-template bases out of the table's E lines. Either changes the frozen
NVCombat, so it is a decision for the heavy lane, not done here.

## For the heavy lane (step 3)

1. Whether the footage is enough: the must shots that are missing are block A (G01 to G04, G06, G07) and G08 and
   G10. Free play cannot give them. G11, G13, G14 (take26), G16, G18's travel and G20's log are on film or in the
   logs.
2. G14: take26 serves the name, the escort line and a kill; or a controlled take after a due day (block C) for a
   meeting seen before the first shot.
3. The escort spawn fault: fix in NVCombat (new freeze) or leave it and say nothing of escorts on film beyond the
   message.
4. Three of four rivals died to someone other than the player within 40 s: whether that matters for the episode's
   claim about rivals.

Decided 2026-12-19 (heavy lane): `docs/video-plan.md`, "Decided 2026-12-19", items 4 to 11. One controlled
sitting is left (a camera take of two parts, G08 and G10); G14 is take26, 06:20 to 06:40; the escort fault
waits for version 39 (`docs/feature-plan.md`, F7, "Open after 0.38.0"); the quick deaths change no claim.
