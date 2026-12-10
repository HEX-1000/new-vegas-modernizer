# Game mash-ups: project notes

Last updated: 2026-12-01 (heavy lane: D1's patch rebuilt for the wearable
Boomer outfit, the game not started. The user's verdict of that day keeps
every overhaul. The patch takes the game's male model for the outfit; the
hand slots stay the plugin's for Janet, so a man in it will probably show
no hands, a case the game does not lead to. Installed, 1C2E4E6C, checked
outside the game; Dragbody on, 234 active plugins. Next: light lane, one
still of the outfit; `docs/feature-plan.md`, D1, "The repair";
`MODLOG.md`, last entry). Before that, 2026-11-30, night (light lane: D1's part 4 taken to the end,
no stop rule. Every NPC of the list swept with Dragbody on and off; no
conversation, no crash, 0 faults; McCarran's and the Fort's frame time the
same with it on, about 300 MiB more video memory; the wearable Boomer
outfit draws no body with it on (a missing model); G1's lines installed and
right. Dragbody on in the copy, 234 active plugins. Next: the user's
verdict from `reference/wildcard/d1/part4/sheets/`; `docs/feature-plan.md`,
D1, "Part 4, the second take"; `MODLOG.md`, last entry). Before that, the
same night (heavy lane: D1's part 4 crash decided, the
game not started. The crash is the sweep's delete, not D1: Charisma
Overhaul's code reads the partner of an open conversation in every frame,
with no check that it exists, and the sweep had deleted that partner; the
conversation comes from a package of the base game. D1 is not changed and
Dragbody goes on again. The sweep stays in the studio; `tools/wc_d1.py`
now only disables a copy, switches its AI off when it places it, and ends
when a conversation is open. One stop in the stop rule's count; one line
in the crash register. The missing files get no repair before the stills.
Next: light lane, the eight items at the end of `docs/feature-plan.md`,
D1, "Part 4, the crash decided", first the method's check on Melissa;
`MODLOG.md`, last entry). Before that, the same evening (light lane: D1's
part 4 stopped by the
stop rule. Installed (17 mods, the two plugins after the hair patch, 234
active plugins; the patch equals the kept file); 15 of 1,174 paths of the
plugin and 36 textures in Dragbody's models are missing, most at another
path in the archives. The sweep's studio (`tools/wc_d1.py`) took 37 of 91
entries with no red triangle seen; then the game crashed 2 s after the
sweep deleted a copy of Melissa that held the player in a conversation
(Charisma Overhaul's call trace). Dragbody is off again (lines `-`, plugin
lists from the backup, 232 active plugins); the folders stay in `mods`.
Next: heavy lane, the crash and the sweep's method. `docs/feature-plan.md`,
D1, "Part 4, the take"; `MODLOG.md`, last entry). Before that, the same
evening (light lane: R1's take passed, no stop
rule. `[NoDelete] MU Pad Tap` is on in the copy, 232 active plugins. Both
scripts compile; every tap of RB in the pad logs was passed on to JAM's
bullet time (20 lines in the session) and none of 4 holds; no RB press
opened VATS; 0 faults, no crash log, frame time as the aim assist's take.
The user: "oyun cillop gibi çalışıyor"; no value changed. R1 is done;
rumble put off by the user to the end (optional), so F6 is done. Next:
light lane, D1's part 4. `docs/feature-plan.md`, F6, "R1 on the pad, the take";
`MODLOG.md`, last entry). Before that, the same evening (heavy lane: R1 on the pad is designed
and written, not installed, the game not started. Dynamic Controller Mod,
a mod of the list, already tells a tap of RB from a hold: the hold taps
B42 Bash's key (the melee), and the tap was the VATS control, at RB's
release. The new mod `[NoDelete] MU Pad Tap` (`pad-tap/`, no plugin file)
moves the tap to key 100, and a script passes that key on to JAM's bullet
time, because JAM hears only the physical key. Also in it: `Button_Timer`
10 to 13 (with 10, 4 of the user's 14 measured taps could be read as
holds), the same RB with the weapon holstered, LB and RB together no
longer press V. 1,742 model checks and the name check pass. Next: light
lane, the take with the user's minute on the pad; then D1's part 4.
`docs/feature-plan.md`, F6, "R1 on the pad, decided"; `pad-tap/README.md`;
`MODLOG.md`, last entry). Before that, the same evening (light lane: R1
on the pad tried.
JAM's `JBTButton=512` gives bullet time on an RB tap, but VATS still
opens on the same tap with an enemy in range, and a held RB toggles
bullet time besides its melee hit, because JAM acts at the press. Back at
`JBTButton=0` in the copy. No crash, 0 faults, no new `nvse.log` error.
The user's design: tell a hold (melee) from a tap (bullet time) first.
`docs/feature-plan.md`, F6, "R1 on the pad, the try"; `MODLOG.md`, the
entry before the last). Before that, the same evening (light lane: the
aim assist's take with the user's fight passed; on in the copy, the
list's mod off, 232 active plugins; `MODLOG.md`, the third entry from the
end). Before that, the
same evening (heavy lane: the aim assist's compile
fault is found and repaired. Five lines of `frame.txt` gave a JIP LN
command a bare variable as an out-parameter; the game's compiler refuses
that with no message. With the variables in parentheses the whole file
compiles in the game, checked by `aim-assist/probe_compile.py` in two
starts to the main menu. The function has not run yet. One crash came
from a console line of the diagnosis (`CompileScript` typed in the
console; Improved Console's hook), not from the aim assist. The copy is
as before (the list's Soft-Lock Aim-Assist on, 233 active plugins).
Next: light lane, the take with the user's fight. `docs/feature-plan.md`,
F6, "Step 2's repair, the compile fault"; `MODLOG.md`, last entry).
Before that, the same evening (light lane: the take of the aim
assist's repair, stopped by the stop rule. The frame function did not
compile in the game: first `rCT` was refused because `rct` is the short
name of the console command RunCellTest (renamed `rCombatTarget`); after
that the compile failed with no message in any log, `CompileScript` gave
"Invalid Form", and in the user's fight with LT held nothing happened. No
crash, 0 faults. The copy is as before the step (the list's Soft-Lock
Aim-Assist on, 233 active plugins). Two stops of F6 step 2 in a row: the
user decides whether to go on. Next: heavy lane, the compile failure.
`docs/feature-plan.md`, F6, "Step 2's repair, the take"; `MODLOG.md`, last
entry). Before that, the same evening (heavy lane: the aim assist's repair
is decided and written, not run in the game. Our own aim assist as
script text, `aim-assist/`, with no plugin file: a press of LT takes the
hostile actor nearest the crosshair, and the view follows it while LT is
held; the stick still moves the aim on the target and a full push leaves
it. Not the list mod's values (the choice of the target is in its
script), not NVCombat (four new engine facts for what script functions
give). Checked outside the game: 1,142 checks of the arithmetic, every
function name found in the pinned DLLs. Next: light lane, the take with
the user's fight; then R1 and D1's part 4. `docs/feature-plan.md`, F6,
"Step 2's repair"; `MODLOG.md`, last entry). Before that, late
afternoon (light lane: the user then
tried Soft-Lock Aim-Assist on the pad, no console commands: no crash, 0
faults. Verdict: it works but feels cheap, it does not take the nearest
target and lets a moving enemy get away while LT is held; for the heavy
lane. The mod stays on in the copy (233 active plugins). Found: R1 (RB)
opens VATS on the pad; the user wants bullet time there, which is on
LB+RB now; JAM's `JBTButton` is the light lane's next try. Next: heavy
lane, the aim assist's repair; light lane, R1 and D1's part 4.
`docs/feature-plan.md`, F6, "Step 2's try"; `MODLOG.md`, last entry).
Before that, the same afternoon (light lane: F6 step 2,
Soft-Lock Aim-Assist, stopped by the stop rule. The game crashed in the
step's session, 21 s after the last aim with `tai` on; the crash log names
an NPC of TLD Travelers and Easy Pete, not the mod and not NVCombat. Before
that the mod moved the view in none of five mouse aims: its aim test
`IsControlPressed 6` reads 0 with the right button held. The pad's LT was
not reached. The mod is off again and the copy byte for byte as before
the step. Next: heavy lane, step 2's decision; D1's part 4 waits for its
call. `docs/feature-plan.md`, F6, "Step 2's try"; `MODLOG.md`, last
entry). Before that, the same afternoon (light lane: version 20's take
passed, no stop rule. On the pad the character runs where the stick points
as seen from the camera; at aim and in first person the game's own
movement; with `bStick = 0` version 19's fault comes back. The copy holds
version 20 with `[Turn]` on for keys and pad. A1 done in the copy: the three
mods with 360 Movement's clips unticked, kNVSE no longer fixes the Sigma
set's backward and sideways files; the user's look at the review video
`reference/wildcard/anim/a1/a1_review.mp4`: right, A1 done. Next:
F6 step 2 (aim assist) and D1's part 4. `docs/feature-plan.md`, F6,
"Version 20's take", and "A1's change"; `MODLOG.md`, last entry). Before
that, the same afternoon (heavy lane, nothing run in the game,
the copy unchanged: why M3 ran backward on the pad is read in the engine.
The game moves a pad's character along the stick as seen from the body,
whatever the movement word says, while the word lacks the bit 0x40 that
only the keys' words carry. Plugin version 20 is built, 1,377 checks pass,
the DLL is in `plugin/dist/NVCombat`: on the pad M3 takes the stick's own
angle and marks its words with 0x40, `[Turn] bStick`, built in as 1. The
copy still holds version 19, so pad play needs `[Turn] bEnable = 0` until
version 20's take passes. The animation search: the skeleton is the newest
there is; the "forward jog" backpedal the user saw was 360 Movement's
forward clip, left active when P2 switched that mod's plugin off; step A1
unticks three mods. Rumble: the engine's settings are listed, the item
stays open. Next: light lane, version 20's take with the user on the pad,
then A1, F6 step 2 and D1's part 4. `docs/feature-plan.md`, F6, "M3 on the
pad", and "A1. Movement animations"; `docs/movement-design.md`, "M3", "The
pad"; `plugin/README.md`, "Version 20"; `MODLOG.md`, last entry). Before
that, the same afternoon (light lane: F6 step 1 is done. The
three controller mods are on in the copy, the INI merge came out empty, the
user played ten minutes on the DualShock 4 with M3 off: everything good, no
stop rule. Found: on the pad M3 runs the character backward on a back or
side push, because the stick moves the character relative to the body M3
turned; for the heavy lane, with the user's wish for modern skeleton and
movement animation mods. DS4Windows now keeps the Xbox pad after an
alt-tab. Next: heavy lane, M3's turn from the stick; then F6 step 2 and
D1's part 4. `docs/feature-plan.md`, F6, "Step 1, the second half", and
"Open"). Before that, 2026-11-30 (light lane: F6's first check; see
`MODLOG.md`). Before that, 2026-11-30, night (light lane: the user's verdict on the
shake is applied. Dynamic Camera Shake is on in the copy in place of
`krCamShake.esp`, with its near miss off because its time change ends the
slow-downs of JAM, Bullet Time Improved and Quick Select; no sway. P4 is
done. Not run in the game since; the next game start checks `nvse.log`.
Next: F6, then D1's part 4; `docs/feature-plan.md`, P4, "The verdict on
the shake"). Before that, the same night (light lane: the shake's try, no stop
rule. The list already runs Subtle Camera Shake (`krCamShake.esp`), the
mod Dynamic Camera Shake was rewritten from; the try swapped them. At
rest, at aim and in first person neither moves the picture by more than
0.5 px; on a hit Dynamic Camera Shake kicks it by 16 to 24 px for about
0.3 s, the list's mod by under 3 px. The copy is back to the list's mod,
with `[NoDelete] MU Dynamic Camera Shake` installed and unticked. Next:
the user's verdict on three questions, then F6 and D1's part 4;
`docs/feature-plan.md`, P4, "The try's result"; `MODLOG.md`, last
entry). Before that, 2026-11-30 (heavy lane, nothing run in the game, nothing
installed: D1's part 3 is decided. Dragbody's merged plugin goes right
after `NVR2R+CKR - CKR Hair Patch.esp`, and a generated patch plugin
right after it puts back what other plugins of the copy changed in 129
records, while the look stays Dragbody's. The patch is built and checked
outside the game: `reference/wildcard/d1/patch/`, made by the new
`tools/dragbody_patch.py`. The 2K Burned Man; Dragbody's files above the
list's. Next: light lane, the try of Dynamic Camera Shake (P4), F6, then
D1's part 4, the install and the sweep. `docs/feature-plan.md`, D1,
"Part 3, decided" and "Part 4"; `MODLOG.md`, last entry). The steps
between this and the next paragraph (version 18's take, version 19 and
its verdict) are in `MODLOG.md` only. Before that, 2026-11-29 (night,
heavy lane, nothing run in the game:
plugin version 18 is built, 1,197 checks pass, the DLL is in
`plugin/dist/NVCombat`, the copy still holds version 17 unchanged. It
repairs the two things between the user's verdict and the copy. The
view key: the engine stores the chase distance when F goes down and
switches the view at the release only if the chase distance is still
that number, and the dynamic camera wrote a new one in every frame of a
run; now the plugin writes none while the key is down. The aim height:
a new key `[Aim] fHeight`, built in as -15 (the height of now, so a
lower rest pose no longer aims lower); the push the user asked for is a
value above it, and the take starts at -10. Next: light lane, version
18's take with pose C and strength 2, `docs/feature-plan.md`, P4,
"Version 18", "The take"; if the view key passes, C, `[Dynamic]` on,
strength 2 and `Aim.fHeight = -10` go into the copy and the user picks
the aim height from the review video. `docs/camera-design.md`, "The
view key and the chase distance" and "Aim height"; `plugin/README.md`,
"Version 18"; `MODLOG.md`, last entry). Before that, the same
evening (light lane: version 17's take, no
stop rule. The copy holds version 17 with the rest pose of now,
`[Dynamic]` off and the getting up's rule on: at a getting up after a
knockdown the view now stays. In the take the four rest poses, the
state and motion layers and the engine's following of the chase
distance all match the design; frame time as version 16. A finding for
the heavy lane: with `[Dynamic]` on, the view key does nothing while
the player runs; it comes with the trail's distance, and a strength
above 0 needs it repaired. The user's verdict the same evening: pose C
(55 / -22 / 110) and strength 2, with the camera raised a little at aim,
because in C the top of the head leaves the aim picture (at aim the
height stays the rest pose's). Nothing changed in the copy for it. Next:
heavy lane, plugin version 18 (the view key while running, an aim
height with a small push up), then its light-lane take with C and
strength 2; `docs/feature-plan.md`, P4, "Version 17's take" and "The
verdict"; `MODLOG.md`, last entry). Before that, the same evening (heavy lane, nothing run in the
game: plugin version 17 is built, 1,122 checks pass, the DLL is in
`plugin/dist/NVCombat`, the copy still holds version 16. It has the
dynamic camera, `[Dynamic]`, built in as off: a weapon drawn, sneaking
and the sprint each move the camera's side, height, distance and FOV a
little, and the camera trails the player's travel, all on springs and
all gone at full aim; the aim side of every body, `[Aim] fSide` 38, so a
rest pose further to the side keeps the aim picture of now; and the
getting up's rule, `[Turn] bGetUpKeepsView`, built in as on. Read in the
game's image for it: the engine keeps the look heading of a frame in a
global before the plugin's camera frame runs and builds the camera from
it, so the rule corrects that global too and no frame should show the
turned view. Next: light lane, version 17's take, `docs/feature-plan.md`,
P4, "Version 17's take"; then the user picks a rest pose and a strength
from its review video. `plugin/README.md`, "Version 17"; `MODLOG.md`,
last entry). Before that, the same evening (heavy lane, nothing run in
the game:
the three open items are closed. The stop rule is changed with the
user's yes and holds a crash register and the final pass,
`docs/wildcard-port.md`, "Stop rule". The getting up after a knockdown:
the view stays and the body takes the turn, built with version 17,
`docs/feature-plan.md`, P2, "The getting up, decided". Dragbody's NPC
overhauls are the new step D1 after F6, `docs/feature-plan.md`, D1; new
`tools/esp_overlap.py`. The same evening, at the user's request, the
Discord's fourteen archives were downloaded into
`C:\Modlists\_manual\dragbody` (5.8 GB, all pass 7-Zip's test, nothing
unpacked), then, at the user's word, the Nexus files (Over My Dragbody
3.1, The Burned Man Lives in 2k and 4k) and Dead Money Horror Overhaul.
The merged plugin is counted against the copy: no master missing, 191
NPCs and 101 armors overridden, no race; D1's part 3 is the heavy
lane's, `docs/feature-plan.md`, D1, "The count".
Next: P4, version 17, heavy lane; `MODLOG.md`, last entry). Before that,
the same afternoon (light lane: F2's variant B test; with
`ModKey=257` and the script copy, a key still held when the aim ends no
longer reaches the game (0 of 14 tries; the second test 12 of 14); items 1
to 7 and 11 pass; no stop rule; the user's verdict the same day: keep it,
F2 is done and on in the copy with variant B; next: P4 (heavy lane);
`docs/feature-plan.md`, F2, "Variant B's test" and "The verdict on
variant B"; `MODLOG.md`, last entry). Before that, the same afternoon (version 16's
take and the user's verdict, light lane: the copy holds version 16 with
`fSneakWalkRaise = 14`; P3 is done; `docs/feature-plan.md`, P3). Before
that, the same afternoon (heavy lane, nothing run in the game:
P3 is repaired as plugin version 16, a raise of the camera's height in the
sneak walk at aim, `[Aim] fSneakWalkRaise` 15, 907 checks pass, the DLL in
`plugin/dist/NVCombat`, the copy still on version 15; F2's stop is
decided: the 10:55 crash is not F2's, variant B is next; the dynamic
camera is searched (no mod fits) and designed as version 17, P4; a change
of the stop rule is proposed and waits for the user; next: light lane,
version 16's take; `docs/camera-design.md`, "Sneak walk at aim" and
"Dynamic camera"; `docs/feature-plan.md`, P3, P4, F2, "Open"; `MODLOG.md`,
last entry). Before that, the same day (P3's take, light lane: fault A; the sneak walk
holds the upper body higher than the still sneak while the eye point and
the camera stay at the sneak height, so the head goes over the top edge,
with A, D and W and both weapons; M3 has no part; no stop rule; the copy
as before; next: the heavy lane on P3's repair and F2's stop;
`docs/feature-plan.md`, P3, "The take's result"; `MODLOG.md`, last
entry). Before that, the same day (F2's second test, light lane: with `ModKey=257`
Q and E lean only during the aim and do nothing for the game meanwhile,
in both views; a key let go after the aim reaches the game (talk, door,
pickup, Auto Move), so variant B would be next; but a crash log of the
user's play after the first test (10:55, JIP under The HUD Editor's
mouseover script in the load list; B42 not in the call trace) stopped the
step by the stop rule: F2 is off in the copy, the heavy lane decides;
P3's take can come first; `docs/feature-plan.md`, F2, "The second test's
result"; `MODLOG.md`, last entry). Before that, the same day (F2's design,
heavy lane, nothing run in the
game: the aim-only lean is B42's `ModKey=257` in an MU copy of its
`Settings.ini`, Enhanced Movement's lean goes off, and a one-line script
copy is held ready in case a key let go late reaches the game; the copy
still holds the first test's state; the camera finding is P3 and starts
with a light-lane take; next: light lane, F2's second test, then P3's
take; `docs/feature-plan.md`, F2, "The design", and P3). Before that, the
same day (F2's verdict, light lane: the lean stays, only
while aiming; the heavy lane builds that and reads a finding from the
user's play: sneaking, aiming and walking sideways in third person, the
character above the shoulders is not seen; `docs/feature-plan.md`, F2,
"The verdict", and "Open"). Before that, the same day (F2's test, light lane: B42 True Leaning is
ticked in the copy and the MU `EnhancedMovement.ini` has `bEnableLeaning=1`,
`bLean3rdPersonOnly=1`, the node at 0; first person leans by Q, E and by
itself near an obstacle; third person gets nothing; Q is also the game's
Auto Move, a short E press for a pickup jerks the view, Enhanced Movement
tilts the body in first-person fights; no stop rule; `bLog = 0` again;
the user's verdict next, then the heavy lane on the keys;
`docs/feature-plan.md`, F2, "The test's result"; `MODLOG.md`, last
entry). Before that, the same day (G1's verdict, light lane: the user keeps the
bare hand, the mod as it is, and the five outfits as they are; G1 is done;
`--status` shows all 46 files "same"; after a list update run `--status`
again; `docs/feature-plan.md`, G1, "The verdict"; next: F2, leaning, light
lane). Before that, 2026-11-29, morning (G1's cause, heavy lane: nothing is
deformed; a drawing made outside the game with the plain skinning rule,
`tools/fp_pose.py`, lies on the game's pictures, so the game draws the
gloves and the five outfits' `pipboyoff` shapes as their files say, parts
the unmodded game never shows on the player, about 26 cm from the camera
in the held pose; no repair is built; the user chooses the left hand from
`reference/wildcard/g1/offline/choices.png`: the bare hand as now, the
armor's own glove, or the remade Pip-Boy glove; `docs/feature-plan.md`,
G1, "The cause"; `MODLOG.md`, last entry). Before that, the same
night (G1's test, light lane: the game takes the
first-person glove model; the sweep found the same blow-up in 26 of the 29
armor gloves without power armor, and all 26 got the bare hand, so the mod
`[NoDelete] MU First Person Left Glove` holds 46 mesh files and is on in
the copy; five outfits keep a blown-up piece of their body mesh; with a
weapon out the left hand is bare too; no stop rule; the user's verdict
next; `MODLOG.md`, last entry; `docs/feature-plan.md`, G1, "The test's
result"). Before that, 2026-11-28, late night (G1 built by the heavy lane
as another step than planned: a first-person model, the bare hand, for the
leather glove; `docs/feature-plan.md`, G1). Before that, the
same night (version 15's run, light lane: passed with
no stop rule; M3 is the copy's everyday setting from now on: version 15,
`[Turn] bEnable = 1`, the three plugins of 360 Movement and Diagonal
movement off, `bLog = 0`; one finding for the heavy lane, the view turned
with the body at the getting up after a knockdown; next: G1, heavy lane;
`MODLOG.md`, last entry). Before that, the same night (plugin version 15
built by the heavy lane, not run in the game: it repairs the five findings of version 14's
run and of the user's play, in which M3 was judged "natural": the view is
kept at a knockdown and at a load, and no frame looks along the body when
a seat is taken; decided the same night: M3 becomes the copy's everyday
setting at the end of version 15's run, `[Turn] bEnable = 1` with the
three plugins of 360 Movement and Diagonal movement off; the copy holds
version 14 with `[Turn]` off until then; light lane next, then G1;
`MODLOG.md`, last entry; `docs/feature-plan.md`, P2). Before that, the
same day, late afternoon (plugin version 14 built by the
heavy lane, not run in the game: it repairs the talk started with the body
turned; the engine keeps the seated rotation over a talk, and Stewie's
Tweaks cuts it at a switch to first person; `MODLOG.md`, last entry; the
copy holds version 13 with `[Turn]` off; light lane next). Before that,
the same afternoon: version 13's run: the mouse turn, the shot, doors and
a load pass, a talk started with the body turned ends with the view 180
degrees away from the speaker (`MODLOG.md`, "version 13's run"). Before
that, 2026-11-28, night (version 12's run: the mouse turn works,
but a hip shot while the body turns to the view zeroes the seated
rotation and the view jumps to the body; stop rule, `[Turn]` off, the
three plugins back on, version 12 stays in the copy; heavy lane next;
`MODLOG.md`, "version 12's run"). Before that: the mouse turn's fault was
read in the engine and repaired as plugin version 12 (`MODLOG.md`,
"version 12"). Before that: P2's first run: with `[Turn]`
on a mouse turn spins the camera; stop rule, `[Turn]` off, the three
plugins back on (`MODLOG.md`, "P2's first run"). Before that: plugin
version 11, step M3, was built; M3 acts in every third-person state and 360
Movement's plugins go off in the copy with it; `docs/feature-plan.md`,
"P2". Before that, 2026-11-27: port step S3b is done: speed by Agility is
judged right and on in the copy, which holds NVCombat version 8; the
shoulder swap is switched off, `iSwapKey = 0`, because the user wants the
weapon in the other hand with it and that is not cheap,
`docs/wildcard-port.md` decision 13; next is S4. Before that, 2026-11-26,
late night: port steps S2b and S3 are done and
judged, the weights halved by the user's verdict; NVCombat version 8 is
built for step S3b, with speed by Agility, the shoulder swap on X and
the FOV 90 built-in values; it passes the host and stub tests and has
not run in the game; the copy still holds version 7; S3's three open
items are decided; `MODLOG.md`, last entry. Before that, the same
night: port step S2, the camera, is done and
judged; the heavy lane then decided what follows from it,
`docs/wildcard-port.md` decisions 8 and 12 to 14: third-person FOV 90 with
the aim picture of S2 kept, step S2b lets the user pick the framing;
speed by Agility becomes NVCombat's own rule in plugin version 8, step
S3b, after S3; the shoulder swap goes into version 8 if there is room.
Before that, late afternoon: the heavy lane decided S1's three
items, `docs/wildcard-port.md` decisions 8 to 11: the list's Agility speed
tweak, which takes NVCombat's walk-formula site, goes off in the copy
from S3 on; the "not a call" site is only watched; the patched exe stays
in `overwrite\Root`. S2 may start. Before that: port steps S0 and S1 done
in the copy `[NoDelete] MU Hardcore Performance`: S0 passes, S1 runs with
0 faults and the baseline's frame time;
`MODLOG.md`, last entries. Before that, the same day: the port of our work
into the list is
decided with the user and planned in `docs/wildcard-port.md`: camera,
movement and the handheld Pip-Boy go into a copy of the profile, needs are
switched off there. Before that, the same day:
FNV Wild Card 5.8 is installed on C: and runs:
profile Hardcore - Performance Mode, main menu reached, a new game played
about 17 minutes without a crash at near 60 fps, smooth; the
record is the last entry of `MODLOG.md`, the plan is
`docs/wildcard-install.md`; the user plays and decides next. On
2026-11-25, late night, the user stopped all other work until the list is
installed; the same session decided the open settings, built plugin
version 7 and ran probe T.
Before that: plugin version 6 with step M2, start and
stop, is built, checked in the game and on in `lab`; the light lane's takes
and the review video are next. Before: the user judged M1 from the review
video: the three speeds stay. Before that: plugin
version 5 built, the probes P1 to P6 answered. Earlier the same day: the
aim corrected by the user, the best New Vegas, references are not copied; the
route stays FNV; the movement code designed, `docs/movement-design.md`).
Replace this file when the plan
changes; do not append. The mod's plan and journal are in `MODLOG.md`. The
description of the wanted game will be in `SPEC.md`.

## Decisions

- The port, decided with the user on 2026-11-26 (heavy lane): the list is
  played, nothing in it bothered, and our camera, our movement and the
  handheld Pip-Boy "felt more modern". All three go into the list, and
  hunger, thirst and sleep are switched off; the rest of Hardcore stays.
  The user's condition: "if it is going to crash the modlist, we may leave
  the list alone", so everything runs in a copy of the profile, no file of
  the list is edited, and a step that crashes is switched off again. Plan,
  facts and steps S0 to S6: `docs/wildcard-port.md`. The list holds more
  overlapping mods than the two first named (Walking Inertia, True
  Movement, 360 Movement, Diagonal movement, FOV Slider at world FOV 90)
  and older versions than `lab` had (xNVSE 6.3.10, Enhanced Movement 1.25a,
  A3PC 1.02); none of them is updated. M3 was decided on 2026-11-27 after
  S6 and built on 2026-11-28 as plugin version 11, for every third-person
  state, with 360 Movement's and Diagonal movement's plugins off in the
  copy (`docs/feature-plan.md`, "P2"); its first run showed the mouse
  spinning the view; version 12 repairs that, and its run showed a second
  fault (a hip shot during the turn to the view); `[Turn]` is off.
- The stop of 2026-11-25, late night ("first we install the modlist, then
  we work on it if needed") ended with the decision above. The plugin's
  code is not changed by the port; `lab` is gone.
- The play base, decided by the user on 2026-11-26 after the facts were
  read: the Wabbajack list FNV Wild Card 5.8 (Nexus 85177), profile
  changed the same day to Hardcore - Performance Mode (Modern is reported
  broken; the user wants the Hardcore bundle, survival needs and damage
  tuning together). It is installed and starts. `lab` was deleted. It holds no Fallout 3 and no Tale of Two Wastelands: the
  author's TTW list is a separate one, of May 2024, and is not installed.
  TTW stays a wish for later (the user owns Fallout 3 GOTY on Steam;
  Begin Again 6.1.0 is a current TTW list). Every decision, the facts and
  the steps: `docs/wildcard-install.md`. `lab` is gone (deleted by the user's
  decision, step B1; the plugin's source is in this repository). Also wanted by the user: an NPC face mod seen in a
  video (name not known). Claude's proposal, not answered: mechanics are
  still built and measured in `lab` and played and judged in the list.
- The aim, corrected by the user on 2026-11-25: the best New Vegas that can
  be built, as modern as possible. It is not a clone of Mafia or of any
  game. References give ideas and starting values; the user's play test
  decides what stays. `SPEC.md`, "How references are used".
- Route A confirmed by the user on 2026-11-25, after asking about Unreal,
  Unity and RTX Remix: the work goes on in FNV. A new project in another
  engine stays a note for later (`MODLOG.md`, "Route question, 2026-11-25").
- Melty is not used. (Terms and privacy concerns; a universal-modder field note
  also reports a Melty startup task renaming another game's proxy DLL to
  `.melty-off`.)
- Tooling: Claude Code + universal-modder + rea.
- Route A, decided by the user on 2026-11-22: Fallout: New Vegas is the host.
  Modern third-person mechanics are rebuilt inside it.
- Main reference for feel: Mafia: Definitive Edition (the user's Steam copy).
  It replaced The Last of Us Part II on 2026-11-22. Mad Max is dropped.
- There is one host. References are not limited to one game: one reference
  per mechanic, listed in `SPEC.md`.
- Reference games are used only from licensed copies. On 2026-11-22 the user
  mentioned downloading a PC build of TLOU2 from a "GOG-like" site; Claude
  declined to unpack, run or measure from an unlicensed copy. If a game
  folder that is not a store install appears on disk, ask where it came from
  before touching it.
- Vehicles and car combat are out of the first scope unless `SPEC.md` says
  otherwise.
- Console dumps (PS2/PS3/PS4, Xbox, Xbox 360, DS, Switch) are later phases
  and are not needed for this mod.

## What the user wants

- Bring Fallout to the quality of modern third-person games, in graphics and
  in mechanics. Priority: melee and general combat, an action camera, guns.
- The user owns all FNV DLC.
- The full description is in `SPEC.md` (2026-11-22): VATS out, slow motion
  in, lethal locational damage, no stat-based aim, real-time healing and
  Pip-Boy, enhanced NPC AI, first person kept, vehicles parked, graphics low
  priority, private use.
- The engine does not change. The user assumed it would on 2026-11-22 and was
  told it cannot.
- Stability (the user, 2026-11-29, after F2's stop): crashes during the
  work are expected while mods are added, removed and changed; what has to
  be stable is the finished list. When the whole vision works and the user
  is satisfied, a stabilization pass (load order, a check that the mods do
  not conflict, or another way the heavy lane proposes), then a new
  character from zero, with nothing added or removed after that. The stop
  rule stays as written until the heavy lane and the user change it
  (`docs/feature-plan.md`, "Open").
- Wanted next (the user, 2026-11-29), for the heavy lane: Dragbody's NPC
  Overhauls (Nexus 95789, public now, before on Patreon) in the list if it
  fits; and a modern dynamic action camera as the last touch on NVCombat
  (The Last of Us Part II and GTA VI style: closer to the character, a little
  lower and from the side, with small smooth pans and zooms by action and
  movement), starting with a search for existing work.

## Tool state (2026-11-22)

- FNV Wild Card, found 2026-12-01 (F3 step 3): `Save 2` can be loaded by console as its byte copy
  `S0Frame` in the copy's saves (`load S0Frame`, in the world, not at the main menu: a line typed there
  right after a start went to the menu and Enter took CONTINUE). A save file put into the profile's saves
  while the game runs is not seen until the next start (MO2's virtual folder).
- FNV Wild Card, found 2026-12-01 (heavy lane, after F3 step 3): a console `load` is a full load. It took 21
  to 60 s for a save at the place the player already stood (`F3Lab`, `S0Frame`), where a reload from the pause
  menu or the game's own reload at death takes 2 to 3 s ("a load starts" to "state reset" in `NVCombat.log`).
  A frame pass after a console load is a first pass: it has the Shift+W spike at 27 s. For the counted second
  pass of `tools/wc_run.py`, load the save again from the pause menu, and check that the reload took under 5 s.
  `tools/wc_f3_squad.py` counts game time since F3 step 4 (stretches with fewer than 10 camera frames a second
  are left out and listed).
- FNV Wild Card, found 2026-12-01 (F3 step 4): the user starts the game from MO2, loads CONTINUE, says "hazır"
  and closes the game and MO2 at Claude's word; Claude drives only the take (the user's wish; Claude's start
  lost minutes on window pictures that timed out on the loading screen and the main menu). A `MessageBoxEx` line
  of 230 characters or more never reached the game (none of the cues of F3 steps 1 to 3 is in ConsoleOut.txt; the
  30-character "Done" box always came): keep a cue under 100 characters and give the full steps in the chat. A
  cue box after an Alt+Tab may not take the pad's A; Esc closed it (85 s lost in fight D). A console `load F3Lab`
  took 92 and 93 s that session; `tools/wc_f3.py place --load` waits for NVCombat.log's "state reset" up to 150
  s. Output of `python ... *> file` from PowerShell is UTF-16: decode it before grep. To start a take when the
  user comes back into the game, a background PowerShell loop can wait for FalloutNV as the foreground window
  (`GetForegroundWindow`) and then run the tool (fight D, the chain of E to G).
- FNV Wild Card, found 2026-12-01 (heavy lane, after F3 step 4): with the engine's squad layer on
  (`bDisableCombatGroupStrategies` at 0), never type `ForceGroupStrategy` (`fgs`) on the player, a companion or
  any teammate: the console builds the pick's info block for that actor's group, the player has no combat
  controller, and the game crashes (0x0058615A). Plugin version 23 guards the engine's own pick, not the
  console. On gangers `fgs` is fine. In the stub test and the model, `small` cannot be a variable's name: the
  Windows headers define it as `char` (the build of version 23 failed on it once).
- FNV Wild Card (2026-11-26, S0 and S1): `install_mo2.py`, `nvc_ini.py` and
  `fnv_drive.py` take `--mo2 "C:\Modlists\FNV Wild Card"` (and `--profile`);
  `fnv_drive.py ... start` starts MO2's "FNV Wild Card" entry with a
  profile (MO2 closed first). The game runs fullscreen 1920x1080 and
  screenshots work. The console is on Right Ctrl (`--console-vk 0xA3`);
  console paste splits quoted arguments, so load saves through the menu
  (the game's own cursor moves about 1.5 px per mouse count across, 1.2 down;
  check every step with `shot`). `tools/wc_run.py` is the fixed S0/S1 input
  with RTSS frame times (`tools/rtss_frames.py`, RTSS must run);
  `tools/wc_frames.py` reads a frame log. The list autosaves about once a
  minute into ten slots; start runs from `Save 2` (hard save). Root
  Builder moves new and changed game-folder files to `overwrite\Root` when
  the game exits: logs are there after a run (move NVCombat's out), and the
  4GB-patched `FalloutNV.exe` lives there now; never clear `overwrite\Root`.
  `tools/probe_turn.py` still needs a path for `nvc_ini.set_values`.
- FNV Wild Card, found in S2 (2026-11-26): after the user alt-tabs out of
  the fullscreen game, window capture (`shot`, gfxcapture) times out and
  `console_checked` fails with it; desktop duplication still works (ffmpeg
  `-f lavfi -i "ddagrab=output_idx=0,hwdownload,format=bgra"`).
  `capture_clip.py rec` records the screen, so any window in front of the
  game ends up in the clip. Improved Console reads a form ID that starts
  with a digit before a dot as a string (`00104C80.activate player` fails);
  use the ref's editor ID (`EasyPeteRef`). As an argument a form ID works
  (`player.moveto 00106348`). `player.moveto` to a chair seats the player;
  a short W stands up, E does not. `fnv_drive.py con` does not check that
  the console closed (a key sent after it is typed into the console); use
  `Game.console_checked`. `tgm` also makes ammo endless. JAM's bullet time
  is on V (toggle). Driven fights cannot aim at moving enemies; the user
  offered to play a fight while Claude records. Talks: walk up and press E;
  console activation opens no dialogue. Form IDs from `FalloutNV.esm` were
  read with a one-off scanner (EDID, NAME, DATA of WEAP, CREA, NPC_, FURN,
  REFR, ACHR): Sniper Rifle 00004353, NVCrGecko 0010CD73, EasyPeteRef
  00104C80, porch chairs 00106348 and 00106349.
- FNV Wild Card, found in S2b (2026-11-26): `tools/wc_s2b.py` takes camera
  stills, a clip and crosshair pictures; `tools/s2b_sheets.py` makes the
  review sheets. JAM's crosshair modes change by console (`set
  JDCModeOut3rd to 2`); its sizes reach the HUD only after `set
  JDC.iSettingUpdate to 1`; a load reads `[JDC]` from `JustMods.ini` again.
  `Save 2` is the 11th row of the load list in both menus: from the main
  menu's centre `rel 142 -10` x4 onto LOAD (1816, 510), then `rel -128 33`
  x4 onto the save (1054, 670); in the pause menu LOAD is at (1816, 512)
  and the save at (1024, 670). Frag Grenade 00004330.
- FNV Wild Card, found in S3 (2026-11-26): the copy's `modlist.txt`,
  `plugins.txt` and `loadorder.txt` are all CRLF. Since Walking Inertia is
  off, loading `Save 2` shows a "content no longer present" dialog; Yes is
  at (962, 624), from the save row `rel -41 -38`. A click on a load-list row
  needs a press of about 150 ms (80 ms did nothing once). The game folder's
  `ConsoleOut.txt` gets every console line with its output, so
  `tools/wc_s3.py con` reads `getav` values without a screenshot. Third
  person turns 0.0630 degrees per mouse count here (`wc_s3.py calib`).
  `tools/wc_s3.py take` plays `fnv_drive.py`'s movement takes from Save 4's
  street spot by `setpos` (no load); `prep-fight` and `fight` set up and
  record a user-played fight. `tools/s3_legs.py` gives speeds per key
  direction (`--off` when `[Weight]` is off), `tools/s3_sprint.py` the
  sprint's rise. Switch god mode off only with no hostile near: the player
  died once and the list loaded its autosave.
- `tools/nif_tree.py` (2026-11-27): the node tree of a NIF, or a node's
  chain of parents (`--path Weapon`).
- FNV Wild Card, found in S3b (2026-11-27): `tools/wc_s3b.py` (swap stills,
  cases, wall, clip), `tools/s3b_sprint.py` (sprint times to the run speed
  of the take's Agility), `tools/clip_onset.py` (motion onset of a clip, to
  line takes up), `tools/review_video_s3b.py`. The pause menu's cursor
  starts where it was left: check with `shot` before each click; a Yes
  missed once and needed a nudge. `prid <ref>` then `getav` reads a
  person's value (Improved Console); check it with a player value set
  apart. `setforcerun 1` made no person run; the engine fills a person's
  run speed only when it runs (F17's hostile settler does). After `qqq`
  MO2 exits by itself about 20 s later. Git Bash `sed -i` on a CRLF file
  writes it back as LF and misses patterns with `\r`: edit CRLF files in
  binary (Python) or with Edit.
- FNV Wild Card, S4 (2026-11-27): `tools/wc_s4_arm.py` puts armors on by
  console and takes first-person pictures with the Pip-Boy closed, rising
  and open; `tools/wc_s4_setswitch.py off|restore` switches the handheld
  set off for a comparison and back (lists backed up, checked byte for
  byte); `tools/wc_s4_holo.py on|off` sets up the Holo Panel with its MU
  INI. `tools/wc_s3.py con <out.txt> "<cmd>"` is the checked console call.
  `qqq` through `fnv_drive.py con` quits the game (the closing key then
  fails harmlessly). In the load list the cursor sometimes lands elsewhere:
  check each step with `shot` and move by `rel` (about 1.49 px per count
  across, 1.21 down).
- FNV Wild Card, S4 item 7 (2026-11-27): `tools/wc_s4_clips.py <clip> <out>`
  records one clip per call (open, clock, leather, forearms, pa, pa2,
  light) with the steps timed; `tools/review_video_s4.py` builds the video.
  A note's time runs about 1 s ahead of the clip for console steps
  (`console_checked` takes pictures before and after): check cut points on
  frames. `TogglePipBoyLight` with no argument reads the light (0/1). In
  third person a 350 ms S tap turns the character to face the camera (360
  Movement); a `tfc` camera is harder to place and hides the body after a
  console armor change. MO2 took up to 65 s to exit after `qqq`. Git Bash
  needs `PYTHONPATH="D:/Projects/universal-modder;D:/Projects/New Vegas Mods/mash-ups/tools"`.
- FNV Wild Card, S4 way A (2026-11-27): `wc_s4_clips.py paA` (T-45d, the
  device in the gauntlet, light held on and off with a `TogglePipBoyLight`
  read after each hold, then the jumpsuit); `tools/review_video_s4_wayA.py`.
  A console step inside a recording takes 8 to 9 s. `wc_s3.py con` passes
  `GetNumericINISetting "fPipboy1stPersonFOV:Display"` (a quoted argument
  without spaces). The copy's `falloutcustom.ini` is CRLF. MO2 rewrites
  `modlist.txt` at start and `plugins.txt`/`loadorder.txt` at exit, so a
  restored plugin order does not survive a run.
- FNV Wild Card, power armor take (2026-11-27): `tools/wc_pa_aim.py` (con,
  wear pa|suit, third, stills <tag>, aim <name> [Section.key=value ...])
  takes full-size rest and aim pictures and a frame-log row per picture;
  it needs `[Debug] bLog = 1`. The main menu's CONTINUE is four `rel 142
  -33` from the cursor's start, then Enter (it loads the newest save).
  Titans' animation sets switch by console (`set
  TNWQstPlayerScript.fAnimSet1HP to -1`, `fAnimSet2HAR2H`; 1 is on) and
  apply at the next draw. NVCombat applies camera values outside its
  design ranges and writes a note. A take overwrites the ten autosave
  slots within ten minutes.
- NVCombat version 9 (built 2026-11-27, not run in the game): the aim
  camera of a large body, `[PowerArmor]`, built in as on; switch it off
  with `python tools/nvc_ini.py --mo2 <instance dir> set
  PowerArmor.bEnable=0`. `wc_pa_aim.py` writes the four new frame log
  columns into `rows.csv`; use a new out folder for a take with them.
- Build notes of that night. `fnv_mem.py func` can start too early (asked
  for 0x7AF430 it began at 0x7AF300); `dis` from the address itself is
  the safe read. The stub test paces its frames by the clock and waits
  a fixed number of frames for an INI reload: one swap check failed once
  in a run beside a disk scan (the reload came late; cause not found),
  and passed in the next two runs. Python fed to Git Bash through a heredoc loses its
  backslashes here (a script with `b"\n"` and `b"\0"` came out with real
  line breaks and NUL bytes); write scripts with the Write tool.
- Which scripts of the copy set a scale: a scan of the active plugins'
  script sources and the NVSE text files, kept as
  `reference/wildcard/p1/scan_scale.py` with its output
  `scan_scale.txt` (2 minutes; do not run a regular expression with a
  leading wildcard over a whole ESM, the first try ran 20 minutes without
  an answer).
- P1's take (2026-11-27): `tools/wc_p1_shot.py` (shots at full aim, a
  picture before and after), `tools/wc_p1_holes.py` (new bullet holes
  and their angle from the crosshair), `tools/p1_sheet.py` (the sheet).
  A rifle hole is clear at 2.3 m (the take wrote "about 4 m"; worked
  out later from the pictures); at 15 to 20 m it was not found.
  Tap R reloads, as known. Within 1 m of a wall on the camera's side
  the engine pulls the camera in (`side_seen` 0.92 of `cam_side`), so
  take pictures on open ground. T-51b is `000A6F77` (helmet `000A6F78`).
- NVCombat version 10 (built 2026-11-27, not run in the game): `[Camera]
  fShotMaxDegrees` (60, built in) is written into the engine's
  `fAutoAimMaxDegrees3rdPerson`; 10 is the engine's own. The engine turns
  a shot from the weapon toward the point under the crosshair by at most
  that angle (`docs/camera-design.md`, "Where a shot goes"). The frame
  log's last four columns are `gs_shot_max` and `d30_x`, `d30_y`, `d30_z`
  (the crosshair's point); `wc_pa_aim.py` copies them, the camera's place
  (`out_*`) and the view direction (`r1`, `r4`, `r7`) into `rows.csv`.
  The wall's distance from the camera is the distance from `out` to
  `d30`: do not guess it.
- `tools/wc_p1_holes.py` printed degrees 0.75 times too small until
  2026-11-27 (FNV's FOV number is the horizontal angle of a 4:3 picture);
  corrected. Any angle worked out from a picture's pixels needs the focal
  length 540 / (0.75 x tan(FOV / 2)) for a 1920 x 1080 picture.
- Reading the game's code: `uv run tools/fnv_gs.py <regex>` finds game
  settings by name in the image and lists the code places that name
  each (new 2026-11-27). Code names the setting's own address, in `mov
  ecx, <address>` before a call of 0x403E20, not the value's. Holes of
  earlier shots in later pictures give the wall's place by bearings
  (`reference/wildcard/p1/shot_geometry.py`).
  The player died once with no input sent and the list loaded its
  autosave: watch the HP bar in long takes, `tgm` if needed.
- Version 10's take (2026-11-27): `tools/wc_p1b_place.py` puts the
  player square to the billboard north-east of Primm by `setpos` and
  `setangle`, the crosshair on a chosen spot, and prints the wall's
  distance (`probe`, `case`); `tools/p1b_sheet.py` makes the holes
  sheet. Geckos attack the player there from below the view and push
  the player along: use `tgm` and check `pos_*` before and after a
  shot. To find who is near: a batch file of `prid <id>` and
  `GetDistance player` lines over the list `GetActorsByProcessingLevel
  0` prints (`reference/wildcard/p1b/p1bdist.txt`); `prid <id>` then
  `kill`. `tgm` keeps the ammo counter still, so shots cannot be
  counted on the HUD with it on. A spent casing in the air can show as
  a "hole" in `wc_p1_holes.py`; look at the picture. Near the board's
  right part a rock pulls the camera in (`side_seen` far under
  `cam_side`). A `qqq` through `fnv_drive.py con` once missed the
  console and its keys went to the game (sneak, VATS); quit with
  `Game.console_checked(["qqq"])` and check that the game exits.

- NVCombat version 12 (built 2026-11-28, `plugin/dist/NVCombat`, DLL
  5330960AB4153F05; not installed yet: the copy holds version 11 with
  `[Turn] bEnable = 0` since its first run that night, where a mouse turn
  doubled the seated rotation every frame; version 12 repairs that):
  `[Turn]`, step M3. Switch: `python tools/nvc_ini.py --mo2 <instance dir> set
  Turn.bEnable=1` (the tool adds the section). With it on, the copy's
  `plugins.txt` must be without `Diagonal movement.esp`, `360Movement.esp`
  and `360Movement - Diagonal movement Patch.esp`; the mods stay ticked.
  The frame log's last six columns are `turn_mode`, `turn_want`,
  `turn_hold`, `turn_act`, `turn_back` and (version 12) `turn_look`, which
  is 1 when the control frame took the heading as the view (a mouse turn
  with the body turned) and has to be 0 in a take without mouse input;
  with `bLogMove`, `heading` is
  the body, `view_yaw` the view, `mv_in` the keys and `mv_out` what the
  engine got. `turn_act` is written with `[Turn]` off too.
- P2 (2026-11-28): `tools/wc_p2_switch.py off|restore|status` drops the
  three plugins of 360 Movement and Diagonal movement from the copy's
  `plugins.txt` and puts the lists back (checked byte for byte);
  `tools/wc_p2.py take <name>` runs P2's takes (first-H, a to i as -H
  holstered and -P with the pistol, e-M, x-H; `--no-face` skips the mouse
  turn to heading 90 that starts each take). In this list the "content no
  longer present" dialog lists every plugin a save was made with that is
  off; Yes sits under the save row (`rel -59 11` with four names).
  Stewie's Tweaks rewrites `NVCombat_Tweaks.ini` at start (same values).
  Found in version 12's run: Enter opens LOAD on the main menu, loads the
  highlighted save row and answers Yes when the cursor is on it. The
  Machete is `WeapNVMachete` 000CE569 (`wc_p2.py ... e-M --machete
  000CE569`). With `tgm` the magazine stays full, so 4e's reload needs
  `tgm` off. With the view at heading 90 the D leg of `first-H` runs into
  the truck south of the street; `b`'s S+D and last D can hit the stop
  sign and the truck: check a slow leg on the sheet.
- P2, version 13's run (2026-11-28): `tools/p2_check.py <take>-frames.csv`
  prints a take's numbers (`turn_look`/`turn_moved` runs, the view's
  turn and largest step, legs with body and ground speed; `--rows A B`
  prints rows). `wc_p2.py` has `e-S` (9mm Submachine Gun 0008F217, 200
  rounds `Ammo9mm` 0008ED03) and `e-R` (`e-P` with `tgm` off, toggled and
  checked). `tools/wc_p2_board.py go|shot` is 4f at the billboard
  (`go --near` once the board's cells are loaded); `tools/wc_p2_door.py
  place|use` is 4k (load doors near Goodsprings listed in its help; their
  front faces rotation z minus 90 degrees). Before starting the game check
  that RTSS and Steam run (`tasklist`): the 59.95 fps limit of every take
  comes from RTSS's profile `D:\Programs\RivaTuner Statistics
  Server\Profiles\FalloutNV.exe.cfg` (`Limit=5995`, denominator 100), and
  without RTSS the game runs at about 95 fps; ask the user to start RTSS.
  Without Steam MO2 stops at "Launch Steam" (`steam.exe -silent` starts it). Leaving
  Goodsprings from `Save 2` opens the "revise your character" box
  (Finished, then No at "Character Stat Presets"); a player stuck in the
  air state (`cc_state` 2) after it is cleared by a save and a load. At
  the billboard check for attackers first (Powder Gangers `1b0235c9`,
  `1b0235ca`, Gecko Hunter `16518a`): `GetActorsByProcessingLevel 0`,
  then a `bat` of `prid`/`GetDistance player`. After a console `load` the
  console stays open (Right Ctrl). Reading the last row of a large frame
  log takes about 0.7 s: not between timed key steps.
- P2, version 14's run (2026-11-28): `tools/wc_p2_talk.py place|turn|mark|
  finish|state` drives 4j (talks and chairs on the saloon porch; `--x --y
  --view` for another spot); `wc_p2.py` has `b-R` (the Varmint Rifle
  0007EA24). `fnv_drive.py con` needs `--console-vk 0xA3` (before `con`):
  without it the paste goes to the game and its Ctrl toggles sneak. In the
  evening Easy Pete leaves the porch: `prid EasyPeteRef`, `moveto player`,
  `setpos`, `SetRestrained 1` keeps him (0 frees him). The dialog's cursor
  moves about one row per 25 to 30 counts down; Enter picks the row under
  it. A chair's "Sit" prompt in third person needs the player 38 units left
  of the line to it and the view about 30 degrees down. Vault 21 jumpsuit
  `VaultSuit21` 00104184; T-45d 00014E13, helmet 00014C08, Power Armor
  Training 00058FDF. `set gamehour to 12` for daylight clips.
- P2, version 15's run (2026-11-28): `tools/wc_p2_chair.py try` (the porch
  chair with the body turned; `--view --x --y --pitch`, `--rec`),
  `tools/wc_p2_load.py load|mark|finish|save` (a console load with the
  plugin's lines; after a console `load` close the console with Right
  Ctrl, the picture check misses it, then `finish`), `tools/wc_p2_knock.py
  try --how push` (`prid EasyPeteRef`, `pushactoraway player 5` knocks the
  player down; `damageav fatigue` does not). The list's pause menu has no
  "main menu" choice: QUIT offers "Exit Game" only, so a main-menu load
  needs a restart. After the game exits, its logs are in the instance's
  `overwrite/Root`, and MO2 leaves on its own within about a minute. At
  noon Easy Pete goes inside to eat (`EasyPeteEat12x2`). The game's menu
  cursor moves about 1.5 pixels per count across and 1.1 to 1.6 down.
- F2 (2026-11-29): `tools/wc_f2_switch.py status|on|off` (B42 ticked and the
  two lean values, backups first); `tools/wc_f2.py hold <out> <name> --keys Q
  [--aim] [--fire] [--tap] [--hold s]` (`--keys none` aims only), `scan`,
  `pic`, `state`, `summary`: roll = asin(r6), the right axis is the
  rotation's column 0 (r0, r3, r6) and the view column 1; `wc_f2_clip.py
  [--part take]`, `review_video_f2.py`. A press under 1 s gets its picture
  after the release (a picture takes about a second). Q is Auto Move in this
  list: a Q test walks on until a S tap. `GetReticleRange 19 300` and
  `player.GetActorTiltAngle Y` work in the console; `GetQuestVariable` prints
  nothing. A console step inside a recording took 9 to 15 s. From the
  pause menu: Esc, `rel 148 -43` x4 onto LOAD, Enter, `rel -132 66` x4 and
  `rel 0 24` x2 onto `Save 2` (the 14th row), Enter, `rel -31 -70` x2 onto
  Yes; check each with `shot`. After a talk, Tab can land after the talk
  closed by itself and open the Pip-Boy. The saloon porch post at x
  -67719.2, y 3325.2, heading 120.6 is 122 units ahead (B42's corner lean).
- F2's second test (2026-11-29): `wc_f2_switch.py status|on [--variant-b]|off`
  now switches the design's states (the first test's state is gone);
  `wc_f2.py hold ... --aim --key-up-late 1.0` lets the aim go first;
  `tools/wc_f2_late.py <frames.csv>` prints a take's time line;
  `tools/wc_f2_tilt.py` reads `GetActorTiltAngle Y` with E still down.
  `GetCrosshairRef` in the console names what E would use; check it
  before every activation try (a placed rifle can roll off the
  crosshair). `tgm` is a toggle that survives a load: read its console
  line ("God Mode enabled") after each reload. Aiming at a person for
  about 3 s with a weapon drawn makes the list's Point That Somewhere Else
  turn them hostile (infamy) and block talk meanwhile; for tests at Easy
  Pete use `StopQuest PointThatSomewhereElseQuest` and `StartQuest` after
  (a load starts it again). The door `00106373` (General Store) is faced
  from x -69291, y 3484, heading 0.6 in first person and x -69329 in third.
  The third-person talk spot for Easy Pete is x -67860.7, y 3407.1, view
  272.79. Stewie's menu: pause, Settings, Tweaks, Ctrl+F to search; a mark
  before a setting means on. After a crash its log stays in the game
  folder's `Crash Logs` until the next clean exit moves it to
  `overwrite\Root\Crash Logs` (read from the times of the 10:55 crash), so
  check both folders at the start of a session too.
- P3's take (2026-11-29): `tools/wc_p3.py` (`place` to F2's road spot with
  the view level, `weapon pistol|rifle`, `sneak on|off` checked by the
  sneak bit 0x400 of `mv_in`, `state`, `set <tag>` for a weapon's states,
  `clip`, `measure`: middle-second medians from the first `aim_on` row),
  `tools/review_video_p3.py`. `mv_in` is filled with `bLogMove = 0`. The
  copy runs at 1920x1080 fullscreen. `Save 2` loads with the view about
  13.5 degrees down: run `place` before pictures that are compared. Main
  menu to `Save 2` that day: `rel 142 -10` x4 onto LOAD, Enter, `rel -128
  66` x4 and `rel 0 24` x2 onto the 14th row, Enter, the dialog lists four
  plugins (360 Movement's two, Diagonal movement, Walking Inertia), `rel
  -31 -70` x2 onto Yes, Enter; checked with `shot` each time. `fd.shot`
  with `scale=1.0` also writes a full-size `_small.png`. A `qqq` by
  `console_checked` quits the game; its closing check then fails because
  the window is gone, which is harmless.
- Version 16's take (2026-11-29): `tools/wc_p3_v16.py` (`walk`: a 60 fps
  clip of one aim with a walk inside it and the frame log's rows; `heads`:
  the hair's top in every frame; `track`: the frame log around the keys;
  `pose turn|shot|reload`; `walkshot`; `face <degrees>`),
  `tools/head_top.py` (the hair's top in a picture by colour; it finds
  something else when the head is not in the picture, so check crops),
  `tools/review_video_p3v16.py`. With M3 on, `player.setangle z` turns the
  body only, and the mouse at rest turns the camera only: aim the
  crosshair with `face`, which reads the camera's yaw from the view axis
  `atan2(r1, r4)`, not from `heading`. At rest 0.063 degrees per count, at
  aim about 1.8 times fewer. A clip lags the frame log by about 0.1 s. The
  rifle added by console has no ammunition. `set gamehour to 12` before
  pictures that are compared (corrected 2026-11-29, F2 variant B: this
  note said the game time runs about 20 times faster than real time,
  from "2:41 PM on the pause menu at 14:41"; that clock shows the PC's
  time, so the game's speed was not measured). A reload in third person
  ends the aim.
  `rm` with a variable in its path is refused by Claude Code's safety
  check; write `"${S:?}"/...`.
- F2's variant B test (2026-11-29): `tools/wc_f2_clip_b.py [--part
  all|door]` (the review clip; `door` expects the player at the door spot
  in third person) and `tools/review_video_f2b.py`. Close a talk with Tab
  only after the greeting line has ended (4 s or more after E): a Tab
  during the greeting does not close it, and a console `setpos` in an
  open talk moves the player with the talk still on. `fd.use_instance`
  takes a `Path`, not a string. The pause menu's clock shows the PC's
  time, not the game's. `set gamehour to 12` sends Easy Pete inside to
  eat; leave the hour as `Save 2` has it for tries at him. In third
  person the door `00106373` is under the crosshair from x -69329, y 3484,
  heading 0.6, set in first person and then F.
- Heavy lane, 2026-11-29 (the three open items). Nexus answers without a
  sign-in at `https://api.nexusmods.com/v2/graphql` (POST, JSON):
  `mod(modId, gameId: 130)` gives name, version, description and
  `modRequirements` (DLC, Nexus mods, outside links, and the mods that
  need this one); `modFiles(modId, gameId)` gives every file with size
  and date. A deleted mod answers null. No list of an archive's contents
  was found there, and downloads still need the user. `python
  tools/esp_overlap.py --mo2 <instance> --profile <name> <plugin file>
  [--after <plugin>] [--out <tsv>]` says what a plugin that is not in
  the profile would override and whose changes it would lose, field by
  field (3.5 s for 329 NPC records against 232 plugins); the plugin's
  path is a Windows path. A frame log's rows around a knockdown: the
  `knocked` column is 1 down, 5 for two frames, 6 getting up, 0 up.
- Dragbody's downloads (2026-11-29, at the user's request, through
  Claude in Chrome). The session cannot see the user's open tab; it
  opens its own, where Discord is signed in. The server is "Dragbody's
  Mod Emporium", `discord.com/channels/638200238078820372`; a channel's
  messages are `li[id^="chat-messages-"]`. The JavaScript tool refuses a
  result that holds a query string: cut links at `?`. `python
  tools/mediafire_get.py --out <folder> [--list] <page> ...` reads a
  MediaFire file page, takes the button's address and fetches the file
  with curl (a manifest with SHA-256). For a large file (1.63 GB)
  MediaFire answers a script with 403 and sends a browser through
  `?action=check`: that one is clicked in Chrome. The click turns the
  tab to an advertiser's page (navigate it away, touch nothing) and
  opens the file page again in a new tab, where the download runs.
  Chrome saves to `D:\Downloads` (the Windows Downloads folder is moved
  there) as `Unconfirmed <n>.crdownload` until it ends. Manual downloads
  of the project live in `C:\Modlists\_manual\<name>`. Nexus in the same
  browser (only when the user asks for it): open
  `nexusmods.com/newvegas/mods/<mod>?tab=files&file_id=<file>` with the
  file ID from the API's `modFiles`; Cloudflare's check passes by itself
  in about 6 s (if it asks for a click, stop and ask the user); the
  page's one Download button, at 1013, 284 in a 1568 x 768 view, starts
  the file at once. `7z e <archive> -o<folder> -ir!*.esp -ir!*.esm`
  takes only the plugins out of an archive.
- Heavy lane, 2026-11-29 (version 17's build). `uv run tools/fnv_mem.py
  dis <address> -n <count>`, `func` and `xref` work with the game closed,
  on the image saved on 2026-11-25 (`reference/fnv/probe/mem/`). `dis`
  must start at an instruction's first byte: take the start from a jump
  target or from `func`, or the first lines are wrong. `plugin\build.cmd`
  takes about four minutes now (the stub test alone three): run it from
  the PowerShell tool with a timeout of ten minutes and its output in
  `plugin\build\build<version>.log`. To see what a new stub test finds in
  an older DLL: a scratch folder with `stub\test_stub.exe` (from
  `plugin\build\stub`) and the old DLL as `NVCombat.dll` one level up;
  run the exe from `stub` (version 17's test fails 77 checks on version
  16). A Python script inside a Bash heredoc loses a backslash before
  Python reads it (a doubled backslash and n became a line break in a C
  string): write such text with the Edit tool. The copy's INI gets
  version 17's keys with `python tools/nvc_ini.py --mo2 "C:\Modlists\FNV
  Wild Card" set Aim.fSide=38 Dynamic.bEnable=1 Dynamic.fStrength=1`: the
  section and missing keys are added, and every other `[Dynamic]` key
  keeps the DLL's built-in value until it is set. In a frame log of
  version 17, `dyn_fwd` and `dyn_right` are the player's speed as shares
  of the run speed (`mv_base`), `cam_dist` is the chase distance written,
  and `turn_getup` the angle given back at a getting up.
- Heavy lane, 2026-11-29 (version 18's build). In Git Bash, `grep -c
  $'\r'` reports 0 for a file with CRLF line endings; count them with
  Python on the bytes. The plugin's sources and `NVCombat.ini` are LF,
  the documents (`docs/`, `MODLOG.md`, `NOTES.md`, `plugin/README.md`)
  CRLF; the Edit tool keeps both. `tools/fnv_mem.py func` gives a wrong
  start inside the player's update (0x93E860, about 20 KB, with jump
  tables): disassemble from an address that is known to start an
  instruction (the byte before a data word that `xref` names, less the
  opcode's length) and check that the listing runs through it. A game
  setting's name is the string at the pointer 8 bytes after its
  address. The copy's INI gets version 18's take values with `python
  tools/nvc_ini.py --mo2 "C:\Modlists\FNV Wild Card" set
  Camera.fRestSide=55 Camera.fRestHeight=-22 Camera.fRestDistance=110
  Aim.fHeight=-10 Dynamic.bEnable=1 Dynamic.fStrength=2`. In a frame log
  of version 18 the last column, `dist_held`, is 1 while the view key
  is down and the dynamic camera acts; `chase` must be one number over
  those rows for the engine to switch the view.
- Version 17's take (2026-11-29, light lane): `tools/wc_p4_v17.py`
  (`still`, `poses` sets the four rest poses in the INI and takes the
  stills, `states`, `stateaims`, `motion --legs fwd|side|view|wall`,
  `path --strength`, `knock [--first] [--mouse N] [--aim-first]`, `spot
  x y z view`; and offline `project`, `states-an`, `motion-an`,
  `getup-an`), `tools/p4_sheet.py` (the sheet; `--measure` reads the
  suit's place and width), `tools/review_video_p4v17.py`. This ffmpeg
  build has no `-filter_complex_script`: use `-/filter_complex <file>`.
  `Game.console_checked` reads the picture's brightness and fails in a
  dark scene (dusk on a porch): send `set gamehour to 12` with
  `Game.console`, which does not check, and look with `shot`. The game's
  clock ran from noon to dusk in about 20 minutes of the take. With
  `[Dynamic]` on, F does nothing while running (a finding, not a tool
  fault). The General Store's door `00106373` opens from its south side
  (run north from x -69329, y 3150, E after 1.4 s); from its back it does
  not. From S3's street spot facing east the path walk, run, sprint, A
  and D stays on open ground. The projection of the player's middle
  through the camera node (`project`) does not give the picture's place
  (203 px against 164 read): read places from the pictures. If the user
  closes MO2 while the game runs, Root Builder does not clear and the
  game folder keeps that session's files until the next clean exit
  (seen for a play at 16:22).
- Version 18's take (2026-11-29, night, light lane): `tools/wc_p4_v18.py` (`viewkey --case
  runW|runS|sprint|draw|stand|hold [--rec]`, `viewkey-an`, `aimin`, `path` with F tapped in the run),
  `tools/review_video_p4v18.py`. On the main menu Enter did not open LOAD that night (`fnv_drive.py raw` sends no
  `scanmode on`, and with scan mode it failed too); a click did (`mdown 1816 510 left`, 300 ms, `mup left`; the
  first click of 150 ms did nothing). `fnv_drive.py raw` does not focus the game or set scan mode: drive menus
  through `Game` (it does both). `tools/head_top.py`'s default x range (120 to 620) misses the rifle's head
  standing at aim, which sits at the left edge: use x 0 to 620. In a large frame log (over 100 MB) the time a
  script notes and the log's time drift apart by up to about 0.5 s (`last_row` is slow): find a key's press in
  the log by its own columns (`vanity` for F), not by the script's notes. `wc_p1_holes.py` reports hundreds of
  "holes" when the light changes between the two pictures: zoom on the crosshair and read the hole by eye.
  `player.moveto 00106373` from inside the General Store puts the player outside at its door. PowerShell's
  `Set-Content -Encoding utf8` writes a BOM; Python reads such a script, but strip it.
- Version 19's take (2026-11-29, night, light lane): `tools/wc_p4_v19.py` (`stance`, `aimin`, `keep`, `keepcon`,
  `review` record a 60 fps clip with the frame log's rows; `heads` reads the hair's top in every frame from x 0
  and writes `<name>-heads.csv` into the clip's folder, so do not run it on another take's clips; `an` reads the
  frame log against the marks), `tools/review_video_p4v19.py`. The game's clock goes from noon to dusk in about
  20 minutes and `head_top.py` fails at dusk: send `set gamehour to 12` through `Game.console` (unchecked)
  before every clip that is measured. In the menus the game's cursor moves only by `rel`; `move` and the
  coordinates of `mdown x y` move the Windows cursor, so `mdown` clicks where the game's cursor is. Main menu
  that night: `rel 142 -10` x4 onto LOAD, `mdown` 300 ms; `rel -129 69` x4 and `rel 0 24` x2 onto `Save 2` (the
  14th row, "#0002 Goodsprings", 17.07); pause menu: from the menu's cursor to LOAD (1816, 512), then `rel -133
  69` x4; the dialog's Yes from the row `rel -23 -70` x2 (`rel -28 -70` from x 1046). Enter did nothing on the
  pause menu's LOAD. Window pictures (gfxcapture) timed out in the world from one moment on while they worked in
  the pause menu and the recordings (desktop duplication) went on; a new game session repaired it. R held under a
  held aim does not holster; `player.unequipitem` by console does. `tgm` is a toggle that survives a load in
  the same session. `fnv_drive.py con qqq` once did not open the console; `wc_p3.py con <dir> qqq` quits. The
  user cannot see Claude Code's questions while the game is fullscreen: keep temporary files in the session's
  scratchpad and do nothing that asks for a permission during a take.
- The shake's try (2026-11-30, night, light lane): `tools/wc_p4_shake.py` (`clip` records a still, aimed or
  W-held clip in a set view; `hit` places a ganger; `shift` gives the picture's shift per frame by phase
  correlation with numpy), `tools/review_video_p4shake.py`. The console is a menu: a script that sets a value
  only outside menus reads 0 there, and the console shows two decimals (use `print $(1000 * (...))`). Improved
  Console takes variables: `ref rPG = player.placeatme 0016BA6B 1`, then `rPG.moveto player -700 0 0`,
  `rPG.setav aggression 3`, `rPG.startcombat player` gives a ganger that fights (`placeatme` with a distance put
  him beside the player, calm). After a game session started by script, MO2 sometimes stays without a window
  and ignores a close request (`taskkill` without `/F`); once the game folder holds no logs and the unpatched
  exe (3A87F92F), end it with `/F`, then check the copy's `loadorder.txt`: once it was gone and had to be put
  back from a backup. Back up `modlist.txt`, `plugins.txt` and `loadorder.txt` before a session that changes
  them. The main menu can take clicks before it is ready: check with `shot` before moving to LOAD.
- D1's part 3 (2026-11-30, heavy lane): `tools/dragbody_patch.py --mo2 <instance> --profile <name> --plugin
  <DragbodyMerge.esp> [--after <plugin>] --out <patch.esp> [--report <file>] [--restore-npc <EditorID> ...]`
  builds the patch plugin for the merged plugin and reads it back; about 3.5 s. It takes the plugin's place
  from `plugins.txt` when the plugin is active there, else from `--after`. Its output is the same bytes for the
  same profile, so a changed SHA-256 means a plugin before the place changed. Since 2026-12-01 (D1, "The
  repair") it also looks up the model files of the armors the plugin changed (through `tools/d1_paths.py`,
  about 57,900 loose paths and 45 archives) and takes the winner's model group where the plugin's file is in
  no enabled mod and no loaded archive; so a changed SHA-256 can also mean a mod's files changed. It does that
  only while the plugin is active in the profile, and more than `--max-missing-models` (5) such groups stop
  it, because that many mean one of Dragbody's mods is unticked. The file is 1C2E4E6C now. A record type it has no rule for
  is reported with `!` and left as the plugin has it; a subrecord type it has no layout for stops it instead of
  being copied from another plugin. `tools/bsa_names.py <archive> [text]` lists a BSA's paths (version 104
  only). 7-Zip (`C:\Program Files\7-Zip\7z.exe l -slt -ba`) lists an archive with sizes and CRCs without
  unpacking it. The project's three large documents have CRLF line ends: a text put into them by a script goes
  through a CRLF conversion and a check that no bare LF is left.
- F6's first check (2026-11-30, light lane): the DualShock 4 reaches the game through DS4Windows
  (`D:\Programs\ds4\win-x64\DS4Windows.exe`, the user's profile `x-box`; settings are XML files beside the exe,
  read at its start: stop it with `Stop-Process`, edit, start it again; `CloseMinimizes` is on, so closing the
  window only hides it). Any process can read the virtual pad with `XInputGetState` (`xinput1_3`, slot 0), so
  a script sees the user's pad input while the game runs (`tools/pad_watch.py`). With the pad switch on, the
  main menu takes keys but no mouse. After the user's pad play the window capture stopped (identical pictures,
  then 20 s time-outs) while the game ran; the cause was not found. Without pictures: the list's autosave each
  minute shows the game runs, F5 writes `quicksave.fos` when keys reach it, and `ConsoleOut.txt` lists console
  commands (the drive's `type` line did not reach the console; `fnv_drive.py con` pastes). The frame log is off
  in the copy now (`NVCombat_frames.csv` missing). The capture stopped because the user alt-tabbed.
  Since that day DS4Windows is v3.9.9 (old folder `D:\Programs\ds4\win-x64-3.5-backup`), the default profile is
  `ds4` (a virtual PS4 pad, no XInput) and an auto profile gives `x-box` while `FalloutNV.exe` is the foreground
  program; a script's `Start-Process` gets no foreground (Windows' lock): press and let go Alt by
  `keybd_event`, then `SetForegroundWindow`. Every plug of the Xbox pad reads a fixed 10 to 12 % until a stick
  moves.
- F6 step 1's second half (2026-11-30, light lane): `tools/wc_f6.py` (`still`: pad state and two pictures with
  no input, the view's shift between them; `mouse`, `key`; `cue`: a `MessageBoxEx` box in the game for the user,
  closed by A or Enter; `pad`: waits for the user's pad input and logs it; `play`: logs the pad with whether the
  game is in front and takes a half-size picture every N s while it is). Its console calls use Right Ctrl.
  Since that day DS4Windows' `AutoProfileRevertDefaultProfile` is False: the Xbox pad comes when the game is in
  front and stays after an alt-tab and after the game closes, until `ds4` is picked in DS4Windows. With the
  revert on, each return to the game showed the game's own "Xbox 360 Controller has been disconnected" box and
  a Steam toast. With the pad switch on, the main menu has CONTINUE highlighted at once; Enter loads it. Window
  pictures (gfxcapture) time out while the game is out of front and work again once it is back (25 pictures
  after two alt-tabs). `fnv_drive.py con qqq` quits the game and then fails on its closing Enter, harmlessly.
  The frame log's `mv_in` and `mv_out` show M3's rewrite of the key word (back 0x0202, forward 0x0201).
  The game folder's `ConsoleOut.txt` is 37 MB and grows across sessions; read its tail, not the whole file.
- Heavy lane, 2026-11-30 (version 20's build). Reading the image: `fnv_mem.py dis` prints nothing, or a few
  wrong lines, when it starts inside an instruction or runs into a plugin's jump (Stewie's Tweaks at 0x94195A,
  0x9427AA and 0x9EA1CE, xNVSE at 0x941702 in `lab`'s image): start again at the next instruction after the
  jump's five bytes, counted from the bytes. A byte search finds what the tool's `xref` does not: a 16-bit
  immediate (the stick's dead zones 7849 and 8689 led to the control function's pad code), every place a
  displacement is used, and the direct callers of a function with the pushes in front of each call. No code in
  the image names the two XInput import slots (0xFDF394, 0xFDF398); the pad state itself is at 0x11F35A8 on
  (`docs/movement-design.md`, "Engine facts used", "The pad state"). `uv run tools/fnv_gs.py "[Rr]umble"` lists
  the engine's twelve rumble settings with the code places that name them (`docs/feature-plan.md`, "Open",
  rumble). `plugin\build.cmd` through the PowerShell tool: `cmd /c "`"<path>\build.cmd`" > `"<log>`" 2>&1"`;
  to run the stub test alone, `Start-Process` with `-WorkingDirectory plugin\build\stub` and
  `-RedirectStandardOutput` (a `cmd /c "cd /d ... && test_stub.exe"` line did not find the exe). The stub test
  fails older camera checks when anything else loads the PC (a background agent did: three runs, three
  different sets): run the build alone. Claude Code refused a script that plugs a virtual Xbox pad (`vgamepad`,
  ViGEm); pad takes stay the user's hands unless the user allows it. With a new column at the frame log's end,
  the stub test's place checks count from `tail`, the row's end as it was before version 20.
- Version 20's take (2026-11-30, light lane): `tools/wc_f6_m3.py` (`case`: S3's spot through `wc_p2.reset`,
  `--drawn`, `--first`, `--sneak`, a cue box, the user's stick logged until idle, the frame log sliced, the
  checks printed into `<case>-an.txt`; `an`: step 5's checks A to F of any slice; `rows`: rows with the travel).
  The cue box (`MessageBoxEx`) stops the camera frames while it is open; a box sent while the game is out of
  front does not open (the user was writing to Claude); once A did not close a box at the first presses (about
  80 s). `case` now checks that the frames stop after the cue, sends it again if not, and waits for the frames
  to run again before it waits for the stick. Text in a box: ASCII only. The pad's view key in this list is LB,
  not R3. Travel from `pos_x`/`pos_y` row to row is clockwise from north, as `heading`. From S3's spot a sprint
  along 125 degrees meets an obstacle at about x -69800, y 1840 (the travel slides up to 66 degrees off the body
  for 1.5 s). CONTINUE loaded an autosave in the saloon; `player.moveto 00106373` put the player outside.
  `tools/wc_a1.py take a1-H` (A1's clip: run and walk S, W, A, D holstered), `tools/review_video_a1.py` (two
  clips side by side at full and half speed, captions through a Python argument list, no shell escaping).
- F6 step 2's try (2026-11-30, light lane; stopped by a crash): `tools/wc_f6_aa.py` (`point`: the view a set
  angle off a ref, from the camera's place at aim; `aim`: a held right-button aim with pictures and the frame
  log; `padaim`: the user's LT aim after a cue box, not run yet; `an`: the view's change over the aim and after
  it). Every command waits up to 240 s for the game to be in front (a call while the user is in Claude Code
  ends in "could not bring FalloutNV to the front"). Quest variables print by console: `print "x " +
  $AimAssistQ.fClosest` (any quest's script variables the same way). `tai` stops all actors and
  `GetLOS` still answers; the session crashed with it on, cause not known: avoid it, or note it in the record.
  Moving a person by `<ref>.moveto player 0 -450 0` puts him on open ground in front of the player
  (`GoodspringsSettler01Ref`, after `player.setpos` to x -70352, y -981, z 8140, facing south).
  `GetActorsByProcessingLevel 0` lists who is near, with editor IDs. Scripts of a plugin: `tools/esp_scripts.py`
  (as noted above); `step2/probe/esp_dump.py` also prints records and quest data.
- F6 step 2's repair (2026-11-30, heavy lane; not run in the game): `aim-assist/` holds our own aim assist as
  script text (`mod/`, what MO2 sees: no plugin file), `model.py` (the frame function's arithmetic against a
  model camera, 1,142 checks; `-v` prints the offset over time) and `check_names.py <mods folder>` (every
  function name in the scripts against the pinned DLLs). Only the game compiles the script. What a script
  extender function does is read from the plugin's source with `gh search code <name> --repo
  carxt/JohnnyGuitarNVSE` and `gh api repos/<repo>/contents/<path> -H "Accept: application/vnd.github.raw"`
  (the newest source, not the pinned version's); geckwiki.com answers HTTP 403 to a fetch. A function's
  existence in the pinned version is read from the DLL's strings.
- F6 step 2's repair, the take (2026-11-30, light lane; stopped). A script file's compile errors: JIP LN's
  `jip_ln_nvse.log` lists them with the line ("[SCRIPT RUNNER] Errors were found ...") for the `gr_` files and
  for a `CompileScript` called while a `gr_` file runs (the UDF shows as `nvseRuntimeScript<n><stem>`).
  xNVSE's own precompile of `user_defined_functions` writes only "Failed to precompile script file at ..." to
  `nvse.log`, no reason (`CachedScripts.cpp`). A console `CompileScript "<dir>/<file>.txt"` answers "Invalid
  Form" when it fails, with no reason either. Nothing a script prints at the start reaches `ConsoleOut.txt`
  (it begins at the main menu). A script variable may not be named like any console command or its short
  name: `rCT` clashed with `rct`, RunCellTest (the short names are strings in `FalloutNV.exe`; the plugins'
  are in `nvse.log`'s RegisterCommand lines with the alias in brackets). PowerShell's `Get-ChildItem` reads
  `[NoDelete]` in a path as a wildcard: use `-LiteralPath`, or Bash. At the main menu the console's open or
  closed state cannot be read from brightness (the art changes): `wc_f6.py con` then fails with "could not
  open the console"; the console's input cursor at the bottom left (full picture) shows it open. The first
  `fnv_drive.py con` at the main menu typed `v` instead of the paste; `wc_f6.py con qqq` worked there. CONTINUE
  on a save made with a plugin that is now off asks "Continue Loading?" (Enter: Yes).
- F6 step 2's compile fault (2026-11-30, heavy lane). Which lines of a script function file the game refuses:
  `python aim-assist/probe_compile.py make <frame.txt> <mod dir> [--extra ...] [--scripts ...]`, the folder
  into the copy as a mod at the top of `modlist.txt`, one start to the main menu, then `probe_compile.py read
  <mod dir> <nvse.log> <jip_ln_nvse.log>` (`reference/wildcard/f6/aa2/probe_install.py` installs and removes
  the mod and puts the lists back). While the game runs its logs are in the game folder (`[NoDelete] Stock New
  Vegas\nvse.log`); Root Builder moves them to `overwrite\Root` at the exit. About 170 s from the start to the
  last precompile line with 620 probes. Rules found: a JIP LN command that fills script variables
  (`GetAngleEx`, `GetPosEx`, `GetNifBlockTranslationAlt`) needs them in parentheses, `(fX)`, in script text;
  bare, the compile fails with no message. JohnnyGuitar's `GetCameraTranslation` takes them bare (names as
  text) and fails in parentheses, with a message in `nvse.log`. xNVSE's own compile errors go to `nvse.log`
  ("Error on line N"); the game's own are printed only while the console is open. The "Error on line 1 ...
  Mismatched parentheses" before the precompile lines is the list's own (every session has it). Never type
  `CompileScript` in the console here: Improved Console's hook into the compile crashed the game
  (`aa2/run1/logs/`). The installed xNVSE is 6.3.10 (`nvse.log`, third line); JIP's log prints "6.40". At the
  main menu use `aa2/con_open.py <file> --open-first` for console lines (no brightness check); `qqq` there
  quits, and MO2 exits within a minute. A Python text with `\n` inside a non-raw string in a Bash heredoc
  becomes a line break: write such scripts with the Write tool.
- The aim assist's take (2026-11-30, evening, light lane; `reference/wildcard/f6/aa3/`). `aa3/an.py <frame log>
  <ConsoleOut.txt> <start byte> [<out dir>]` gives frame times (all, aim on, aim off) and counts the "MUAA"
  console lines; note `ConsoleOut.txt`'s size before a fight as the start byte. `wc_f6.py play` ends 30 s after
  the user goes to Claude Code (`--away 30`); the user may go on playing after it, unlogged. `GetLeftTrigger` by
  console reads 0.00 with LT held just before (`aa3/lt_check.py`): not usable from the console. Once after
  CONTINUE the game's aim flag stuck on from the load's third frame with the weapon holstered (`NVCombat.log`:
  "aim signal without the aim camera at frame 3: weapon not drawn"): the weapon did not come out and the pad
  hardly worked for about four minutes. Look for that line right after a load before the user's fight. After
  the user's play the game sits in the pause menu: `wc_f6.py key ... --vk 0x1B` first, then `con qqq`. The frame
  log and `NVCombat.log` land in `overwrite\Root` at the exit (`overwrite` +2): move them to the evidence folder.
- R1's try (2026-11-30, evening, light lane; `reference/wildcard/f6/r1/`). `r1/r1_ini.py set|restore|state`
  switches JAM's `JBTButton` in `[NoDelete] MU Settings` (the INI is CRLF; Git Bash's `grep` and `cat -A` hide
  the CR, so check bytes in Python). JAM's quest scripts: `tools/esp_scripts.py` on `JBTImproved.esp` (it
  overrides JAM's bullet time script). `wc_f6.py con ... qqq` fails its close check once the game is gone, as
  `fnv_drive.py` does. `taskkill //IM ModOrganizer.exe` (no `/F`) closed MO2 after about 35 s; Root Builder put
  only `NVCombat.log` new into `overwrite\Root` (frame log off).
- R1's design (2026-11-30, evening, heavy lane; not run in the game): `pad-tap/` holds the mod and three
  scripts: `make_ini.py` (the two INI copies from the scheme's files, with a SHA-256 check of the sources),
  `model.py` (1,742 checks; it reads `reference/wildcard/f6/r1/rb_pad.csv`), `check_names.py` (it loads
  `aim-assist/check_names.py` with this mod's files). Script text read with `tools/esp_scripts.py`: `Dynamic
  Controller.esp` (7,911 lines; RB is `DCMxRB`, `DCMxRBxButtonHold`, `DCMxRBxButtonRelease`), `B42Bash.esp`,
  `JustAssortedMods.esp` (in `[1k-] JAM - Just Assorted Mods`). The dump is not UTF-8: send it to a file and
  read or grep that. Sources through the web agent: xNVSE at tag 6.3.10
  (`raw.githubusercontent.com/xNVSE/NVSE/6.3.10/nvse/nvse/...`), JIP LN at `main` (the event loop is
  `internal/lutana.h`, the pad commands `functions_ln/ln_fn_gamepad.h` and `internal/xinput.cpp`). Found: a
  script's `TapKey` is seen by `IsKeyPressed` (game state) and not by JIP's `SetOnKeyDownEventHandler`
  (physical state); JIP's `IsButtonPressed` and `OnButtonDown` read the pad before `DisableButton`'s mask;
  `eval` gives 1 or 0.
- R1's take (2026-11-30, evening, light lane; `reference/wildcard/f6/r1b/`). `r1b/r1b_install.py
  install|debug 0|1|untick|restore|state` (MU Pad Tap in the copy). `wc_f6.py play ... --idle N` now also ends
  when the pad has not changed for N s, so one cue box can follow another. `r1b/rb_an.py <box>_pad.csv
  actions.txt <tag> <ConsoleOut.txt> <start byte> [<end byte>]` lists each button press with its length against
  the "MUPT: tap" lines; `r1b/fl_an.py` maps console lines to the frame log by the log's last row (good to a few
  seconds only: the log's `t` does not run like the clock) and finds rows with the VATS bit. Dynamic
  Controller Mod's quest values print by console: `print "x " + $DCM.bRB`. A console line can fail with no
  sign: the scene line (`tgm` and two placed enemies) left nothing in `ConsoleOut.txt` and `wc_f6.py con`
  reported nothing wrong; check `console.txt` for the answer (`God Mode enabled.`) before a cue box. The
  frame log's `dt_raw` is in seconds. The frame log's VATS bit is also on in the frames of the player's death.
  The list's Weapon Based Hands Clip Distance writes a `GetEditorID rGun` error into `nvse.log` at some loads.
- D1's part 4 take (2026-11-30, evening, light lane; `reference/wildcard/d1/part4/`). `tools/d1_paths.py --mo2
  --profile --plugin --out` looks up every model and texture path of a plugin's records (and the textures in the
  provider's models) in the enabled mods, overwrite, Data and the BSAs the game loads (SArchiveList and those
  named after an active plugin); about 2 s. The game's `fallout.ini` is not strict INI (free text at the end):
  read keys by line, not with `configparser`. `tools/wc_d1.py` (`con`, `studio`, `sweep <list.tsv>`, `shot`,
  `walk <cell>` with RTSS and `nvidia-smi`; `walk` not run yet), `tools/d1_sheets.py` (sheets per group, on and
  off side by side). `tm` hides the console's dark background too, so the brightness check of
  `console_checked` fails with the HUD off: keep the HUD. Improved Console: `printc "X %i" rRef` prints a ref's
  form ID, and an `FF...` ID works as `FF0023DA.disable`; the ID of a deleted copy is given again to the next
  `placeatme`. The console's `fov 25` narrows the first-person view (back: `fov 90 80`). A `placeatme` copy of a
  force-greeting NPC (Melissa) starts its conversation at 200 units even with `SetRestrained 1`; deleting it
  then crashed the game (Charisma Overhaul reads the conversation target's Charisma). Since 2026-11-30, night,
  `sweep` never deletes a copy (disable only), switches the copy's AI off in the placing batch (`SetActorsAI 0`;
  `--ai on` for the first take's method; entries with an armor column keep the AI on), asks `menumode 1009`
  after the full still and ends with exit code 3 when a conversation is open or the answer is not read; each
  game session gets a new out folder. Not run in the game yet. Do not use `markfordelete` on anything a menu
  or a conversation may point to. Settlers walk through the
  Goodsprings studio spot. The list's autosave wrote no save in 32 minutes of console work. With the pad's
  profile on, the main menu takes keys only: CONTINUE by Enter, `Save 2` not reachable by mouse.
- D1's second take (2026-11-30, night, light lane). Run in the game: `SetActorsAI 0` leaves a copy upright,
  arms down, no conversation; the tool reads `menumode 1009` (`MenuMode 1009 >> 0`). A copy takes the player's
  heading from `moveto player`, and `setangle` does not turn a copy with its AI off: the sweep turns the player
  north for the placing, then south. `fw <id>` fades slowly (3 % after minutes, a pink sky after a `coc` from
  the Fort); `fw <id> 1` sets the weather at once. A line pasted after `coc` in the same console batch sends its
  Ctrl+V to the game once the load closes the console, and Ctrl toggles sneak: put `coc` last. The sneak
  indicator ([HIDDEN], [CAUTION], [DANGER], "Detected by") under the compass shows sneak in a picture.
  `coc CampMCTermInt01` puts the player outside the rooms in the dark (the console check fails there; `walk
  --at`); the Fort's camp is the Mojave world's cell `TheFort`, its NPCs persistent references (scratchpad
  readers of a cell's references and of a reference's position were used; not kept). The prison outfit makes
  the NCR attack at McCarran. A first `coc` into the Fort in a session discovers it and writes an autosave;
  armor put on by console wrote one too: compare the saves with the backup after every session.
  `glove-first-person/build.py --install` refuses while MO2 or the game runs, so G1's check needs a session of
  its own. `tools/wc_g1_sweep.py ... <tag> <armor>` is G1's Pip-Boy check. `tools/d1_sheets.py <on> <off>
  <out> --list sweep.tsv --on-over <on2>` makes the on-and-off sheets from two on folders. Each game start to
  the menu here: about 45 s; CONTINUE's load about 25 s.
- Build notes of 2026-11-28. The stub test takes about 80 s now. Scripts
  of a plugin: `python tools/esp_scripts.py <file.esp>` with a Windows
  path (`C:/...`); a Git Bash path (`/c/...`) is not found by Python. A
  bash heredoc with a backslash in Python text fails here too: use the
  Edit tool. A byte pattern search over
  `reference/fnv/probe/mem/FalloutNV_image.bin` finds the readers of a
  field (for +0x2EC: `0F BF 80 EC 02 00 00`), and `uv run tools/fnv_mem.py
  dis` reads around a hit.

- `D:\Projects\universal-modder` at a34eae7, `D:\Projects\rea` at tag
  `rea-agents-6.10.1`. Both are installed as Claude Code plugins.
- `um` is on PATH (`D:\Projects\universal-modder\bin\um.cmd`; the first run
  in a session can take over two minutes). `rea` is not on PATH.
- In the second session two MCP servers failed to connect: `rea` (connection
  closed) and universal-modder's `fal` (401, env var `FAL_KEY` is unset). fal
  only matters when generating assets.
- Present on PATH: git, node, python, uv, ffmpeg.
- C++ for the xNVSE plugin (32-bit): Visual Studio Build Tools 2019, MSVC
  14.29.30133 with x86 compiler and libraries, Windows SDK 10.0.26100. `cl` is
  not on PATH; use the x86 developer prompt. Found 2026-11-23, nothing built
  yet.
- Engine reference sources, outside the project, read only: they were at
  `D:\Modding\FNV\_downloads\source\` (Modern Camera 2.1 zip, MIT; `JIP-LN-NVSE`,
  GPL-3; `xNVSE`). That folder no longer exists (checked 2026-11-26); they
  have to be downloaded again before a fact is read from them.
- Measuring clips: `uv run tools/measure_clip.py <command>` (uv fetches
  OpenCV; the system Python 3.14 has none). Recording: `python
  tools/capture_clip.py rec`. Driving FNV takes: `python tools/fnv_drive.py`
  (PYTHONPATH must contain `D:\Projects\universal-modder`); one F02 clip's
  standard measurements: `python tools/survey_measure.py`.
- Movement numbers from a frame log: `python tools/move_measure.py runs
  <NVCombat_frames.csv>` (no packages needed). Node transforms of a NIF:
  `python tools/nif_nodes.py <file.nif> [name prefix]`.
- Movement takes (feature 3): `python tools/fnv_drive.py move <take>
  <configuration>` loads Save 4, plays the take and writes into
  `reference/fnv/probe/move/<configuration>/`; `python tools/move_report.py
  <configuration>` prints the tables; `python tools/feet_strip.py` makes
  close-ups from a clip; `python tools/cmp_strip.py <take> <clip time>
  <out.png>` puts the same moment of a take from several configurations into
  one picture. Method and limits: `reference/fnv-movement.md`.
- Movement from a Mafia clip: `uv run tools/move_clip.py` (`pitch` finds the
  camera's pitch from a forward run, `plane` tracks the camera over the
  ground, `runs` and `profile` read speeds, `strip` makes frame strips).
  Method, masks and limits: `reference/mafia-de-movement.md`. Forward speed
  depends on the pitch; take m/s from sideways legs.
- Engine code, found 2026-11-25: FalloutNV.exe's code is encrypted on disk,
  so it is read from a copy of the running game's memory. `python
  tools/fnv_mem.py dump` makes the copy (game running; done once, in
  `reference/fnv/probe/mem/`); `uv run tools/fnv_mem.py dis|func|vt|xref|f32|who`
  read it with the game closed. A game setting's value is at its address + 4.
  The engine facts found so far: `docs/movement-design.md` and
  `docs/camera-design.md`, "Engine facts used".
- The image is the lab's game of 2026-11-25, so a vtable entry or a call
  in it can hold a mod's function (Stewie's Tweaks at +0x22C of the three
  actor classes), and that mod's DLL in the copy can be another version.
  The exe file's `.rdata` is not encrypted: `python tools/pe_u32.py
  <FalloutNV.exe> <va>` reads the game's own vtable entry from the file
  (found 2026-12-04; the exe is in `C:\Modlists\FNV Wild Card\[NoDelete]
  Stock New Vegas\`).
- Scripts and game settings of a plugin file: `python tools/esp_scripts.py
  <file.esp> [out_dir | --list | --gmst]`.
- Movement layer of the plugin (version 5, 2026-11-25): `[Move]` and
  `[Debug] bLogMove` in NVCombat's INI; `plugin/README.md`, "Movement". A
  changed `[Move]` value reaches the player at once and other people only
  after a load, so set it before the game starts when people matter.
- Step M2 of the plugin (version 6, 2026-11-25): `[Weight]` in NVCombat's
  INI, every value read again while the game runs; `plugin/README.md`,
  "Movement". In the frame log `mv_w`, `mv_v`, `mv_state` and `mv_base` show
  what it does; `mv_state` 5 is the stop. `move_report.py` reads a slow stop
  up to 0.1 s too early, so read stops from `mv_v`.
- Starting the game by script loads the last save by itself (seen twice on
  2026-11-25, night): about 40 s after `ModOrganizer.exe -p lab
  "moshortcut://:New Vegas"` the character stands in Save 4. Check with `shot`.
- Probe numbers from a frame log taken with `bLogMove = 1`: `python
  tools/move_probe.py <take>-frames.csv`. Two takes for them in
  `fnv_drive.py move`: `M0x` (jumps, Caps Lock, vanity camera, first person,
  Pip-Boy, pause menu) and `M0y` (keys changed in the air). `--rec 0` runs a
  take without recording a clip.
- Starting the game without the user, found 2026-11-25: `ModOrganizer.exe -p
  lab "moshortcut://:New Vegas"`; at the main menu the console does not open,
  but the driver can click Continue (which is Save 4): `fnv_drive.py raw "rel
  140 -26"` three times and `"rel 136 -25"` move the game's cursor from the
  centre onto it (check with `shot`), then `"mdown 1500 336 left"`, `"mup
  left"`. Takes load Save 4 by console afterwards.
- The game opens its pause menu when it loses focus (the user typing in
  another window is enough). Keys sent then do nothing in the game; take a
  `shot` first and send Esc when it shows the menu. Tell the user not to
  touch the PC while a take runs, and say so before closing the game.
- FNV console, found 2026-11-24: a batch file in the game folder (`bat name`)
  runs many commands at once; `printc "%.1f" (<function> <arguments>)` prints
  a function's value from a batch and `scof "file.txt"` writes the console to
  a file. JIP's `GetTerrainHeight x y` gives the ground height in loaded
  cells; `GetFirstRef 42 2` and `GetNextRef` list the people there. Send
  console commands with `console_checked` in `fnv_drive.py`: a lost close key
  sends the next paste to the game as V (VATS).
- Mafia: Definitive Edition takes scripted keys and mouse: `python
  tools/mafia_drive.py` (`shot`, `raw`, `turn`, `take <name> <out_base>`;
  bindings and mouse scale in the file). It drives blind, so only takes in an
  open space; the user plays long runs. `python tools/clip_tools.py cut` turns
  a raw take into a 60 fps clip, `sheet` makes a contact sheet. Before a
  recording, bring the game to the front (`mafia_drive.py raw "sleep 200"`),
  or `capture_clip.py rec` waits for it.
- The Pip-Boy clock fix is built by `python pipboy-clock-fix/build.py`
  (`--install`, `--status`) and checked by `pipboy-clock-fix/test_clock.py`.
- Nexus pages return 403 to automated reads. They can be read through the
  user's signed-in browser (Brave) with Claude in Chrome: the page-text tool
  returns only the footer, so first run `tools/nexus_page_text.js` in the page
  (it puts description, files, posts and bugs into one `<article>`), then read
  the page text. The site's file preview did not load in that browser.
- Heavy lane, 2026-12-01 (D1's web search). A Nexus page's comments in the
  user's Chrome: open `...mods/<id>?tab=posts`, wait 6 s, read `li.comment`
  (`.comment-name`, `time`, `.comment-content-text`). More pages: take the
  tab's own address from `#mod-page-tab-posts a` (`data-target`), turn its
  query into `?RH_CommentContainer=key:value,key:value,page:N` (without
  `tabbed`) and fetch it with the page's session; `&page=N` on the plain
  query gives page 1 again. The JavaScript tool cuts a long result: put the
  rows into the page's body as `<article>` and read the page text. An
  async function's result comes back only with `await` before the call.
  The API (`tools`-free copy of the query: `reference/wildcard/d1/web/
  scripts/nexus_q.py`) has descriptions, requirements and file lists, no
  comments; `modRequirements` has no `externalRequirements` field. GitHub's
  raw files answer curl without a sign-in (`raw.githubusercontent.com/
  <owner>/<repo>/HEAD/<path>`, the tree from `api.github.com/repos/.../
  git/trees/HEAD?recursive=1`). `7z e <rar> -o<dir> -ir!*.esp -ir!*.esm`
  took Dragbody's eleven archives' plugins out in under two minutes. A
  heap CSV's shape (time at the limit, turnover there, large steps):
  `reference/wildcard/d1/web/scripts/heap_shape.py <csv> ...`. An NPC's
  inventory in every plugin that holds it, with each armor's health and
  slots: `npc_inv.py` there. A scratchpad path given to a Windows Python
  as `/c/...` is not found; give `C:/...`.
- Far objects (L1, 2026-12-04): `tools/lodpop_pairs.py <clip> <pop.csv>
  <out_dir>` counts a sweep's pop events (rows of `cam_pop.py`'s CSV at 23
  or more, less than 0.2 s apart) and cuts a before/after pair at the
  strongest ones, by time stamp (a frame number is wrong in a clip that
  missed frames: `pan_game_part.mp4` has 1033 frames for 17.8 s).
  `tools/wc_lodpop_switch.py --mo2 <dir> off|restore <backup dir>` unticks
  LOD Fixes' DLL, Fog-based Object Culling and Engine Optimizations in the
  copy and puts the lists back. `fnv_drive.py take F00 ... --no-load
  --counts-per-turn N --turn-seconds S` is a sweep in whatever view the game
  is in: N counts left over S seconds and back; not run in the game yet with
  `--turn-seconds`. Console command names can be read from the exe file as
  plain text (`ToggleOcclusion`, `ToggleMultiboundCheck`, `ToggleWaterSystem`,
  `ToggleLODLand`, `ToggleBorders` are there). A plugin's symbol file
  (`.pdb`) gives the names of the engine functions it hooks without a
  disassembler (`LOD Fixes.pdb`, `LODFlickerFix.pdb`).
- Far objects, the second measure (L1, 2026-12-04, after take 1):
  `python reference/wildcard/lod-pop/take1/pop2.py measure <clip> <csv>
  [--rows 150 262]`, `events <csv> ... [--min 55]`, `show <clip> <csv>
  <prefix> [--top 4 | --at t ...] [--rows ...] [--crop ...]`. Use it
  instead of `cam_pop.py` and `lodpop_pairs.py`: `cam_pop.py`'s phase
  correlation locks to 0 on still HUD text in its band (the sneak text
  "[CAUTION]" made 600 to 730 false frames a sweep) and its rows 30 to 200
  miss the hills in a level view. Set `--rows` to where the far ridges
  stand in the picture. A pop of the record has sum3 61 to 94 with the
  ridges against the sky; in a band of fences and towers frames without a
  pop reach 64, so look at `show`'s pictures. `take F00` (with 5714 counts
  and 14 s run in the game on 2026-12-04) does not change pitch or zoom;
  the pitch is set before it with `raw "rel 0 <counts>"` (negative looks
  up). `tfc` put the free camera inside the character's head and the mouse
  did not turn it; after it the player was sneaking with the weapon drawn,
  so check a still for the sneak text before a sweep.
- Far objects, take 2 (L1, 2026-12-04): `python reference/wildcard/lod-pop/take2/sweep.py <name> [--n 6800]
  [--band r0 r1 c0 c1 ...]` is one sweep with pop2's measure, events and pictures; `chain.ps1 -Steps
  "W:ToggleWaterSystem","R2:"` runs toggle, sweep, toggle and the sheets; `sheet.py <clip> <csv> <out.jpg>
  [--at t ...]` puts every sum3 event (or the given times) on one page; `still_compare.py <out.jpg> --clips ...
  --at ...` shows several sweeps at the same moments. `pop2.py show --top` with its default `--min 0` joins a
  whole sweep into one event: use `--at`. `wc_lodpop_switch.py ... off <dir> --only "<mod>"` unticks one of its
  three mods. After `cow`, the console stays open: tap Right Ctrl once before the checked calls.
  `player.setangle z` turns the character, not the third-person camera: turn the camera with `raw "rel <n> 0"`
  (positive turns right; 1825 counts is about 115 degrees) and check the compass in a still. Game time runs
  during a sitting (night about 20 minutes after `set gamehour to 12`).
- The final pass's tools (Part A of `docs/final-pass.md`, 2026-12-07, medium lane). `tools/final_freeze.py make
  --mo2 <dir> --out <folder>` and `verify --against <folder>` (about 60 s each; stub test
  `tools/test_final_freeze.py`): the frozen set's counts, order, manifest, keys, list files written after the
  install, the original profile against its backup. The game rewrites 25 of the list's INIs at each start; `verify`
  shows those as notes. MO2's plugins.txt in this list holds only active plugins, without `*`.
  `tools/esp_overlap.py --in-place <plugin>` counts a plugin at its own place in the profile, `--check-masters`
  checks every active plugin's masters. `tools/race_playable.py --mo2 --profile <plugin>`: each race's playable
  flag in its winning record. `tools/wc_final.py` (stub test `tools/test_wc_final.py`) is the common path's driver;
  `tools/final_compare.py` writes `reference/wildcard/final/compare.md`. Version 37's tests run on the installed
  DLL without a build: `powershell -NoProfile -File tools\final_unit_tests.ps1 -Scratch <empty folder>` (the stub
  test loads `..\NVCombat.dll` beside its folder). `tools/profile_restore.py snap|restore <folder> <backup>
  <list>` is L1's step 16 as a tool: hashes before a start, then puts changed files back and deletes new ones.
- Part A3 (2026-12-07): `final_freeze.py` reads a third profile, `--needs-on` (default `[NoDelete] MU Hardcore
  Performance Needs On`), writes `needs_on_vs_copy.txt` and stops with `needs-on differs:` beyond decision 16's two
  `modlist.txt` lines; `archives.txt` is MO2's own and not compared. `tools/needs_off_menu.py --mo2 <dir>
  [--check] [--profile <name>]` builds `[NoDelete] MU Needs Off`'s `stats_menu.xml` from Vanilla UI Plus's file
  (stops on any anchor count that differs) or compares the installed file with a rebuild.
- The final pass's rehearsal (2026-12-07, medium lane; `reference/wildcard/final/rehearsal/`): in the pause menu
  the game's cursor goes 1.50 px per count across and 1.14 down, and `rel` steps sent without a wait are partly
  lost (30 ms between steps reached LOAD exactly). A window picture of the game while the terminal is in front
  did not show its open pause menu: focus first, then the picture. Esc in the load list closes the pause menu
  too. The load list: first row y 86, a row every 58.5 px, 15 rows on the first screen, newest first as the saves
  folder by write time; orange text pixels tell the pause menu and the list apart (`wc_final.menu_seen`).
  `wc_final.py wait-check` (Part A2, 2026-12-07): `coc Goodsprings`, T opens the wait menu, Right moves the hours
  (one of 23 presses was lost, so it sends 30; the slider stops at 24), Tab closes it. `coc
  GSProspectorSaloonInterior` puts the player on a wall top, where the game refuses to wait ("in the air").
  `load S0Frame` by console took 152 s twice (`wc_f3_frame.py cload` waits 150 s, then says no "state reset").
  Windows PowerShell 5.1 strips the quotes of a native argument: `'player.AuxVarGetFlt \"*_MUAA_On\"'`. A 6 s
  walk at the yard spot ends about 1500 units away facing a wall, where no placed man is in sight.

## Game state (2026-11-22)

- Steam library: `D:\Programs\Steam`. Documents folder: `D:\Documents`.
- Installed and started once: Fallout: New Vegas, Mafia: Definitive Edition.
  Versions and findings are in `MODLOG.md` under "Versions".
- Machine: RTX 3050, 1920x1080 at 120 Hz. 144 GB free on D:.
- Saves in `lab`: Save 3 is the camera spot (W walks there). Save 4
  (2026-11-24) is the movement spot on Goodsprings main street, third person,
  "always run" on; every movement take loads it.
- `lab` on 2026-11-25, late night: NVCombat version 7 (version 6 plus
  `[Weight] fDecelAim = 1400` and probe T, `[Debug] iProbeTurn = 0`);
  Enhanced Movement's INI with `bStrengthRequirements = 0`. Copies from
  before: `NVCombat.ini.20261125-v6.bak` and
  `EnhancedMovement.ini.20261125-strength.bak` beside the files. The rest
  as set up for the takes of `m2`: NVCombat
  with `[Move] bEnable = 1`, `[Weight] bEnable = 1` (start values;
  `fGaitSwitchStart` 0, `fGaitSwitchStop` 150), `bLog = 1` and `bLogMove = 1`
  (the frame log grows about 2.2 MB a minute); Enhanced Movement 1.43 and its
  INI on, with the six values of `docs/movement-design.md`, "M1". The game
  and MO2 are closed. To go back to M1 alone: `[Weight] bEnable = 0`. To go
  back further: `reference/fnv-movement.md`, "Configuration `m1`".
  `plugin/install_mo2.py` and a start by script need MO2 closed.

## Next steps

NOW (2026-11-27, night): the order of the work is `docs/feature-plan.md`.
Plugin version 10 (P1, the aim camera in power armor and the shot limit)
is in the copy with `fShotMaxDegrees = 60`, `[PowerArmor] bEnable = 1`
and `bLog = 0`. Its take that night put every shot on the crosshair
(`MODLOG.md`, "version 10's take"). The user judged the picture good on
2026-11-28 (side 70, aim distance 110 stay); P1 is done. Plugin version 11
(P2: M3, the turn toward travel) was built on 2026-11-28 by the heavy lane
and ran once that night (light lane): loads clean and the body follows the
keys, but a mouse turn doubles the seated rotation every frame and the
camera spins. Stop rule: the copy holds version 11 with `[Turn] bEnable =
0` and the three plugins active. The heavy lane read the cause in the
engine and built the repair the same night as version 12 (729 checks
pass; `docs/movement-design.md`, "M3", "The mouse turn"). Version 12 ran
that night (light lane): the mouse turn works and items 2 and 4a to 4d
pass, but the first hip shot with the body turning to the view zeroed the
seated rotation and the view jumped 119 degrees to the body. Stop rule: the
copy holds version 12 with `[Turn] bEnable = 0` (checked in the game) and
the three plugins active. The heavy lane found the cause on 2026-11-28 (day): B42
Recoil, a mod of the list, turns the player's heading itself in each frame
of a recoil, and version 12 took that heading as the view. Version 13 is
built (775 checks pass, not run in the game; `docs/movement-design.md`,
"M3", "The shot"): the engine's own turn is patched to turn the heading the
same way, an attack brings the body to the view at once, and a door's
heading is body and view. Version 13 ran that afternoon (light lane): the
mouse turn, the shot, two doors and a load pass; a talk started with the
body turned made the view jump 65 degrees at its start and left it 180
degrees away from the speaker at its end. Stop rule: the copy holds
version 13 with `[Turn] bEnable = 0` and the three plugins active. The
heavy lane read both causes the same day: the engine keeps the player's
seated rotation over a talk and writes it back at the end (0x961D90), and
Stewie's Tweaks (`bTurnFurtherWhileSeated`, on in the list) cuts it to 2
rad at every switch to first person. Version 14 is built (802 checks
pass, not run in the game; `docs/movement-design.md`, "M3", "The talk"):
a hook at the talk's start puts body and view together before the engine
keeps anything, and a cut value is put back. Version 14 passed its run and
the user's play ("natural"); version 15 repaired five findings of them and
passed its run that night, and M3 is the copy's everyday setting since
then (`docs/feature-plan.md`, P2). G1 was built late that night as a
first-person model for the leather glove (`glove-first-person/`, not
installed; `docs/feature-plan.md`, G1). Its test on 2026-11-29 put it on
in the copy with 26 gloves (`docs/feature-plan.md`, G1, "The test's
result"). The heavy lane found the cause that morning: nothing is
deformed, the game draws the meshes as their files say (G1, "The
cause"); the user chose the bare hand the same day (G1, "The verdict").
F2, leaning, was tested on 2026-11-29 and is on in the copy for the
user's verdict (`docs/feature-plan.md`, F2, "The test's result"). The
verdict the same day: it stays, only while aiming; the heavy lane designed
that the same day (F2, "The design": `ModKey=257`, Enhanced Movement's
lean off, a second test by the light lane) and made the user's camera
finding P3 (a take first). The second test the same day passed all but
item 5 (a key let go after the aim reaches the game) and was stopped by a
crash log of the user's play after the first test; F2 is off in the copy
until the heavy lane decides (F2, "The second test's result"). The heavy
lane decided that afternoon: the crash is not F2's and F2 goes on with
variant B (F2, "The stop, decided"). P3's take the same day showed the
head over the top edge in the sneak walk at aim; plugin version 16 raises
the camera there (P3, "The repair"); its take and the user's verdict the
same day: half the measured raise, 14 (P3, "The verdict"). The dynamic
camera was built as version 17 late that evening, with the getting up's
rule in it, and was taken the same evening (P4, "Version 17's take").
The user's verdict: pose C and strength 2, with a small push up at aim.
Version 18, built that night, repairs the view key in a run and adds
the aim height; its take the same night passed, and the copy holds it with pose C, strength 2 and the aim
height -10 until the user picks a value (P4, "Version 18's take"). The stop rule's change got the user's yes that evening
(`docs/wildcard-port.md`, "Stop rule").
Decided with M3: M3 acts in every third-person state, and the three plugins of 360
Movement and Diagonal movement go off in the copy (`docs/feature-plan.md`,
"P2"; `docs/movement-design.md`, "M3"). The three items open
since S4 were read the same day: MO2's plugin moves are the list
author's `lockedorder.txt` and need nothing; Improved AI stays off (the
author's note says "WIP"); the leather glove has a cause and a step,
G1, after P2's test (`docs/feature-plan.md`, "G1"; the step changed when
it was built, see above). The paragraph below is the port's record up to S3b.

FIRST (2026-11-26): the port into the list, light lane, one step per
session, from `docs/wildcard-port.md`: S0 the profile copy and its
baseline, S1 the plugin's probe, S2 camera, S3 movement, S4 handheld
Pip-Boy, S5 needs off, S6 the user plays. S0 and S1 are done
(`MODLOG.md`, last entries), and the heavy lane has decided S1's three
items (plan decisions 8 to 11). S2 is done and judged; S2b (camera at
FOV 90) and S3b (speed by Agility) are new steps. S2b and S3 are done
and judged, and NVCombat version 8 is built (2026-11-26, late night).
S3b is done (2026-11-27): the Agility rule is on and judged, the
shoulder swap is built and off (decision 13).
NEXT: S4 in a new light-lane session,
`.claude/handoffs/20261127-light-port-s4-pipboy.md`; it needs the user's
four Nexus downloads first. Never empty
`overwrite\Root`: it holds the 4GB-patched exe (a copy is in
`C:\Modlists\_backup\20261126-original\`).
`[NoDelete] MU NVCombat` stays enabled in the copy
with `bLog = 1`: playing the copy writes about 2.2 MB of frame log a
minute into `overwrite\Root`. The user judges each
step; a stopped step goes to the heavy lane. The items below are from
`lab` and are not worked on; they are kept as the record of what was done.

0. Optional, low priority, light lane: a look at the reported "New Vegas
   RTX" mod (path tracing; this PC has an RTX 3050).
1. Done 2026-11-25: plugin version 5 (the movement log columns, the probes
   P1 to P6, step M1). Results: `MODLOG.md`, "Plugin version 5: step M1 and
   the probes"; `docs/movement-design.md`, "Probes of stage M0".
2. Light lane, new session, can run before 3: where Enhanced Movement's
   TurnRight and TurnLeft lines in `falloutnv_error.log` come from, and the
   "pause when sprinting and strafing" report, with `iSprintSpeedBonus` 62.
3. Done 2026-11-25: configuration `m1`, all speeds within 5 %, no trim
   (`reference/fnv-movement.md`, "Configuration `m1`"). Done the same evening:
   the review takes (people, fight, minigun, armor) and one video,
   `reference/fnv/probe/move/m1/review/M1_review.mp4`. The user's verdict (2026-11-25):
   speeds 119, 266, 431 right; people's walk a little hurried but fine,
   vanilla's was too slow (people stay at 119). The three settings and the
   minigun sprint rule were not answered and stay as built
   (`.claude/handoffs/20261125-heavy-m2-after-review.md`).
4. Done 2026-11-25, night, heavy lane: plugin version 6 with M2, start and
   stop, checked in the game. The two points the probes opened are decided
   (the air stays the engine's; other people's cached speeds wait for a
   load). `docs/movement-design.md`, "M2"; `MODLOG.md`, "Plugin version 6".
5. Light lane, new session: the takes of configuration `m2` and one review
   video for the user (`.claude/handoffs/20261125-light-m2-takes.md`). Then
   the user's verdict on M2.
6. Then, each step judged by the user before the next: M3 the turn toward
   the direction of travel (heavy lane, probe T first), M4 people other
   than the player, M5 start and stop animations.
7. Later, with feature 9: feature 14, interface (`MODLOG.md`, "Feature 14:
   interface"). A short heavy-lane plan, then a light-lane survey of the
   candidates. Fallout 4 is installed only then.

Handoffs: `.claude/handoffs/20261125-light-m2-takes.md`,
`.claude/handoffs/20261125-light-em-checks.md`.

## Open questions

1. Can the Pip-Boy run without pausing the game? A mod does it (Real Time
   Menus - NVSE, Nexus 94910; found 2026-11-22, not installed). Open: is it
   stable here, and with slow motion running? Tested in feature 9.
2. Do public tools read Mafia: Definitive Edition's `sds_retail` archives?
   Untested here. Greavesy1899's Mafia Toolkit lists SDS version 20 (Mafia III
   and Mafia: DE) and has a table editor; Nexus mods for Mafia: DE replace
   `sds_retail\tables\tables.sds` (web search 2026-11-24). The user agreed the
   same day to use the data files where they hold the numbers wanted.
3. Reference games: Black Mesa, Grand Theft Auto IV: The Complete Edition,
   Middle-earth: Shadow of Mordor and Mafia: Definitive Edition are fully
   installed in `D:\Programs\Steam\steamapps\common` (Steam state 4 in the
   app manifests, read 2026-11-23). None started yet; recon when its feature
   comes up (`SPEC.md`, "References").
4. Answered 2026-11-23 (asked by the user the same day): a reduced
   Nemesis-like system is added as feature 13, with Shadow of Mordor as its
   reference; Shadow of War is not needed. Reasons, rules and limits:
   `SPEC.md`, "Rivals". Still open there, for the user when the feature is
   designed: whether a lost fight can end in defeat instead of a reload.
5. Answered 2026-11-25 (asked by the user on 2026-11-24 and 2026-11-25):
   looting, interaction and HUD at the level of Fallout 4 are feature 14;
   Fallout 4 is its reference and is installed when the feature starts (not
   on D: in Steam on 2026-11-24, no `appmanifest_377160.acf`); Fallout 4 mods
   are not collected; Fallout 4's physics engine is not possible. Reasons and
   the FNV candidates: `MODLOG.md`, "Feature 14: interface"; rows in
   `SPEC.md`. Still open there, for the user: the place of feature 14 in the
   order (Claude proposes with feature 9), and the list of behaviours, which
   is from Claude's memory of Fallout 4.
6. Answered by the user on 2026-11-25: Mafia's measured speeds are taken
   (run 266 units/s in place of 348, walk 119 in place of 88, sprint 431),
   as starting values; sprint lasts only while Shift is held. Still open:
   retakes in Mafia only if a number is wanted; `tables.sds` as a second
   source (question 2).
7. Answered by the user on 2026-11-25: the route question. The user wants
   New Vegas on the most modern physics engine available and asked about
   Unreal or Unity and RTX Remix. Answer: stay in FNV; another engine is a
   note for later. Facts and how such a project would feel: `MODLOG.md`,
   "Route question, 2026-11-25".
8. Decided 2026-11-25, late night, by the heavy lane at the user's word
   (`docs/movement-design.md`, "Open": all kept as built, except that
   Enhanced Movement's strength rule is switched off and aim during a run
   has its own rate). The question was:
   creatures keep the engine's speeds while people get the new ones; sprint
   costs no Action Points until feature 5 decides the meter; armor slows the
   sprint as it slows the run; a minigun's sprint is blocked by Enhanced
   Movement's strength rule unless Strength is 10.
9. Answered 2026-11-25: the user watched the video and nothing bothered
   the eye; settings as in question 8. The question was (video made
   2026-11-25, night:
   `reference/fnv/probe/move/m2/review/M2_review.mp4`, 79 s; numbers in
   `reference/fnv-movement.md`, "Configuration `m2`"; also ask whether aim
   during a run should reach the aim speed in 0.4 s as built or quicker, 0.12 s
   at `fDecel` 1400): is a start heavy or
   sluggish; does the stop carry too far; is the sprint's build-up too slow
   for a fight; walking steps at the end of a stop and at a start, on or
   off. Known and left as the game has it: a jump skips the start.
10. Answered 2026-11-26 (`docs/wildcard-install.md`, "Decisions"): the
    list is FNV Wild Card 5.8, on C:, profile Modern Mode; Fallout 3 GOTY
    is owned on Steam and not needed for it. Still open: whether New
    Vegas Reloaded's build 4.2.1 can still be had (step A3, before any
    download); Nexus premium or 1,382 clicks by hand (the user's; an
    agent does not click them); what the author's Discord says about 5.8
    today (not read); the name of the face mod.
