// NVCombat: xNVSE plugin for Fallout: New Vegas 1.4.0.525. First part: the third-person camera of
// docs/camera-design.md (rest camera, third-person FOV, aim camera). Cover, dodge and hit reactions come
// later into the same DLL.
//
// Three stages, switched in Data\NVSE\Plugins\NVCombat.ini (read again when the file changes):
//   stage 0  [Camera] bEnable=0, [Aim] bEnable=0, [Debug] bLog=1: changes nothing, logs one CSV row per
//            camera frame (the probe).
//   stage 1  [Camera] bEnable=1: writes the rest camera into the engine's own settings and sets the
//            third-person FOV.
//   stage 2  [Aim] bEnable=1: aim camera (forward move along the view axis and FOV on one smoothstep).
//
// Hooks, all call-site patches that keep and call the previous target (the game or another plugin):
//   0x94AF2E  UpdateCamera's call of BSSceneGraph::SetCameraFOV with the world FOV: a camera frame starts
//             here; the FOV is replaced on its way.
//   0x94BDD5  UpdateCamera's call of NiAVObject::SetLocalRotate on the camera node, the last write of the
//             node in the frame: the aim camera's forward move is added to the node's position after it.
//   16 more calls of SetCameraFOV: a call that passes this frame's engine value to the world scene graph
//             gets our value too; any other value passes unchanged.
// The engine's chase camera stays underneath: wall collision, mouse rotation, the view switch, vanity,
// dialogue, VATS, sitting, death, the Pip-Boy and scopes are the engine's.
//
// Game access is by address (engine.h). Reads of game memory in a camera frame run under one exception
// handler; after five faults the plugin stops doing anything and passes every call through.
//
// Second part, from version 5: movement (docs/movement-design.md). Step M1 and the probes P1 to P6.
//   [Move] bEnable=1   the walk and run speed of people: two call-site hooks on the engine's speed formula
//                      (0x885B88 walk, 0x885D24 run) pass it on without the weapon terms and scale the
//                      result to fWalkSpeed and fRunSpeed. Creatures never reach the two sites.
//   [Debug] bLogMove=1 the movement columns of the frame log, and one line in NVCombat.log each time the
//                      player's speed is calculated with other inputs (the engine's result, the result
//                      without the weapon terms, what was returned).
// Movement hooks that only count and pass on, for the probes and for step M2:
//   PlayerMover::SetMovementFlags, by its vtable entry, chained after all plugins have loaded;
//   the twelve calls of Actor::PickAnimations and the five speed reads inside it.
// Those are bare thunks that keep every register, so a hook of another plugin further down the chain
// sees the game's own registers and stack.
//
// From version 6: step M2, the player's weight at the start and the stop.
//   [Weight] bEnable=1 the mover hook keeps one number for the player, the current speed, and moves it
//                      toward the speed the engine wants (move_math.h, StepWeight). The five speed reads
//                      in PickAnimations return that number for the player, so the engine sets the
//                      animation's pace from it and the feet keep pace with the ground. After the keys
//                      are released the hook passes the last direction on until the speed has fallen.
//                      In the air, swimming, seated, knocked down, dead, in VATS and with the movement
//                      controls off the engine's word and speed pass unchanged.
//
// Version 7: [Weight] fDecelAim (the fall toward the aim speed has its own rate), and probe T of the
// movement design ([Debug] iProbeTurn): the plugin holds the orbit yaw or the seated rotation at an angle,
// or turns the player's heading while a direction key is held, to see whether the body can turn away
// from the view. The heading is written through the engine's own virtual (actor +0x2C4).
//
// Version 8 (for the FNV Wild Card port, step S3b):
//   [Agility] bEnable=1  speed by Agility. The two formula hooks multiply their result by 1 + (Agility - 5)
//                      x a share per point (run 2.5 %, walk 0), for every person [Move] applies to; the
//                      player's start and stop ([Weight]) are quicker or slower by 6 % per point. Agility
//                      is read with the game's own function 0x66EF50 on the formula's owner. When the
//                      player's Agility changes, the player's cached speeds are cleared.
//   [Camera] iSwapKey  shoulder swap: a press turns the sign of the rest side with a short glide. The key
//                      is read with GetAsyncKeyState once per camera frame; there is no input hook.
//   The built-in values are those of the FOV 90 camera and of the weights judged in port step S3.
// With [Agility] off and no swap, version 8 does what version 7 does.
//
// Version 9 (docs/camera-design.md, "Power armor"):
//   [PowerArmor]       the aim camera of a large body. Titans of The New West gives a player in power armor
//                      the scale 1.10 to 1.14 and large shoulder plates, and the aim camera of a body of
//                      scale 1 sits behind the right plate. While the player's scale is at or above fMinScale,
//                      the side the plugin writes goes from fRestSide to fAimSide with the aim weight, and the
//                      forward move stops fAimDistance behind the eye in place of [Aim] fDistance. The scale
//                      is read as the game's GetScale works it out: the reference's own scale times the
//                      height of its NPC record. No call into the game and no new hook.
// With [PowerArmor] off or a smaller body, version 9 does what version 8 does.
//
// Version 10 (docs/camera-design.md, "Where a shot goes"):
//   [Camera] fShotMaxDegrees  the engine turns the player's shot from the weapon toward the point under the
//                      crosshair, by at most fAutoAimMaxDegrees3rdPerson (10) on each axis in third person.
//                      With the camera 70 to the side a target nearer than about 4.7 m needs more, and the
//                      shot lands left of the crosshair (the take of version 9). While [Camera] is on the
//                      plugin writes this value into that setting, as it writes the rest camera's settings.
//                      One more setting write; no new hook and no call into the game.
//   The frame log's last four columns: that setting as found, and the point the engine turns a shot toward
//   (player+0xD30), which with the camera's place gives the distance of what the crosshair is on.
// With fShotMaxDegrees = 10, version 10 does what version 9 does.
//
// Version 11 (docs/movement-design.md, "M3"):
//   [Turn] bEnable=1   the turn toward the direction of travel. In third person the mover hook turns the
//                      player's real heading toward the keys (W 0, D 90, S 180, A -90 degrees from the view)
//                      and passes "forward" as the only direction, so the engine plays the forward clip and
//                      the travel follows the body. The view stays: the plugin writes view - body into the
//                      seated rotation (player +0x6E4), which the engine adds to the heading where the
//                      camera reads it. On aim or attack the body comes to the view within fAimTurnTime and
//                      the engine's word passes unchanged; in first person, seated, knocked down, dead, in
//                      VATS, in dialogue and with the Pip-Boy up the body is the view at once. The heading is
//                      written through the engine's own setter (actor +0x2C4), once per control frame. No
//                      new hook.
//   The frame log's last five columns: the turn's mode, the wanted direction, the attack hold, the
//   animation action the attack is read from (process +0x2EC), and writes of the seated rotation by others.
// With [Turn] off, version 11 does what version 10 does.
//
// Version 12 (docs/movement-design.md, "M3", "The mouse turn"): version 11 with the mouse turn repaired.
//   The engine's look code turns the player by writing "look heading + turn" as the heading (0x931D30), and
//   the look heading already holds the seated rotation. Version 11 added the seated rotation to that heading
//   once more, so with the body turned every frame with mouse input doubled it and the camera spun. Now a
//   heading the plugin did not leave is the view itself (move_math.h, ViewYaw).
//   The frame log's last column, turn_look: control frames whose heading was taken as the view.
// With [Turn] off, version 12 does what version 10 does.
//
// Version 13 (docs/movement-design.md, "M3", "The shot"): version 12 with the shot repaired.
//   B42 Recoil (in FNV Wild Card) turns the player in each frame of a recoil by reading the heading and
//   writing it back with its angle added. With the body turned, version 12 took that heading as the view and
//   the view jumped to the body. Now the view is always the heading plus the seated rotation, and the one
//   writer that did not fit that, the engine's own turn by an angle (0x931D30: the mouse, the stick), is
//   patched where it reads the look heading: while the plugin holds the view, it reads the heading alone
//   (TurnByLookHook). One new patch, eight bytes at 0x931D43; when they are not as read from the game,
//   [Turn] stays off.
//   An attack brings the body to the view at once, not within fAimTurnTime, so B42 Recoil reads the view when
//   the shot leaves. A heading that comes with a new place (a door) is the body's yaw and the view.
//   The frame log: turn_look counts the engine's turns that passed the patch; the new last column,
//   turn_moved, is how far others turned the heading since the plugin's last write.
// With [Turn] off, version 13 does what version 10 does: the patch then passes every call through unchanged.
//
// Version 14 (docs/movement-design.md, "M3", "The talk"): version 13 with the talk repaired.
//   The engine keeps the player's seated rotation over a talk: 0x961D90 copies it into a global when the
//   dialogue menu starts a talk and back when the talk ends. With the body turned that field was the plugin's
//   angle from the body to the view, and at the talk's end the view turned away from the speaker by it. One
//   new call-site patch, 0x961DCF (that function's call of the actor's part): at a talk's start body and view
//   are put together before the engine goes on, and the kept value becomes the seated rotation as it then is.
//   When the site is not the expected call, [Turn] stays off.
//   Stewie's Tweaks (bTurnFurtherWhileSeated, on in FNV Wild Card) cuts the seated rotation to +-2 rad at
//   every switch to first person. A value the plugin wrote and finds cut that way is put back (TurnUncut).
// With [Turn] off, version 14 does what version 10 does: the new hook then passes every call on unchanged.
//
// Version 15 (docs/movement-design.md, "M3"): the knockdown, the load and the seat with the body turned
//   (plugin/README.md, "Version 15").
//
// Version 16 (docs/camera-design.md, "Sneak walk at aim"):
//   [Aim] fSneakWalkRaise  the list's sneak walk carries the upper body higher than the still sneak, while the
//                      eye point and the camera stay at the sneak height, so at the aim distance the head is
//                      over the picture's top edge (P3's take). While the player sneaks and walks, the height
//                      the plugin writes into fOverShoulderPosZ goes up by this value times the aim weight,
//                      within fSneakWalkInTime, and comes down within fSneakWalkOutTime when the walk ends.
//                      The engine places the camera, as it does for the side. No new hook, no call into the
//                      game.
//   The frame log's last three columns: the height written, the walk's weight, and whether the rule saw a
//   sneak walk.
// With fSneakWalkRaise = 0, version 16 does what version 15 does.
//
// Version 17 (docs/camera-design.md, "Dynamic camera"; docs/movement-design.md, "M3", "The getting up"):
//   [Aim] fSide        every body has an aim side: the side the plugin writes goes from fRestSide to fSide with
//                      the aim weight, as a large body's goes to [PowerArmor] fAimSide since version 9. A rest
//                      pose further to the side then keeps the aim picture of now.
//   [Dynamic] bEnable=1  the dynamic camera. Two layers add small changes to the rest pose, through the values
//                      the engine reads (fOverShoulderPosX, fOverShoulderPosZ, the chase distance, the world
//                      FOV), so the engine places the camera and its collision applies. The state layer: a
//                      weapon drawn, sneaking and the sprint each add a side, a height, a distance and a FOV.
//                      The motion layer: the camera trails the player's travel, measured from the player's
//                      place in this camera frame against the last, in the camera's own axes. Every value
//                      follows its target through a critically damped spring (camera_math.h, StepDynamic).
//                      Both layers are multiplied by 1 minus the aim weight, so at full aim the camera is the
//                      aim camera of version 16. fStrength scales both. No rotation: no shake, no roll, no
//                      camera turned off the view axis. No new hook and no call into the game.
//   [Turn] bGetUpKeepsView  when a knocked down player starts to get up, the engine writes a new heading (the
//                      way the body came to lie) and the camera turned by that angle in one frame. In third
//                      person with [Turn] on, the plugin's camera frame now gives the angle back through the
//                      seated rotation and through the look heading UpdateCamera stored for this frame
//                      (engine.h, kLookHeading), so the view stays and the body takes the turn. No new hook.
//   The frame log's last thirteen columns: the dynamic camera's state and what it added, the chase distance
//   written, and the angle taken at a getting up.
// With [Dynamic] off, [Aim] fSide equal to fRestSide and bGetUpKeepsView = 0, version 17 does what version 16
// does.
//
// Version 18 (docs/camera-design.md, "The view key and the chase distance" and "Aim height"): two repairs after
// version 17's take.
//   The view key       At the key's press the engine stores the chase distance (0x942CED), and at the release it
//                      switches the view only if the chase distance is still that number (0x942D82). The dynamic
//                      camera wrote a new distance in every frame of a run, so a tap did nothing. While the
//                      engine's vanity flag is set (the key is down) and [Dynamic] acts, the distance of the
//                      frame is now the one the engine has, and the plugin writes none (camera_math.h,
//                      HeldDistance). The side, the height and the FOV go on. No new hook, no new address.
//   [Aim] fHeight      every body has an aim height: the height the plugin writes goes from fRestHeight to
//                      fHeight with the aim weight, as the side goes to fSide. A lower rest pose then keeps the
//                      aim picture, and a value above the rest height of now pushes the camera up at aim. The
//                      sneak walk's raise adds on top.
//   The frame log's last column: the chase distance was held for the view key in this frame.
// With [Aim] fHeight equal to fRestHeight and [Dynamic] off, version 18 does what version 17 does.
//
// Version 19 (docs/camera-design.md, "Aim height by weapon class and state"): the user's verdict on version 18
// wants another aim height for the pistol and the rifle, standing, in the still sneak and in the sneak walk.
//   [Aim] fHeightPistol, fHeightRifle                  the height at full aim, standing
//   [Aim] fSneakHeightPistol, fSneakHeightRifle        the height at full aim, sneaking
//   [Aim] fSneakWalkRaisePistol, fSneakWalkRaiseRifle  what the sneak walk adds to the sneaking height
//   [Aim] fSneakHeightTime                             seconds from the standing height to the sneaking one
//                      and back
//   The class is the one the aim began with, as the zoom's is. A key that is missing takes version 18's
//   value: a standing height is fHeight, a sneaking height is its class's standing height, a raise is
//   fSneakWalkRaise. No new hook, no new engine address, no call into the game.
//   The frame log's last three columns: the class the height is taken for, the sneak's weight, and the height
//   at full aim of this frame.
// With none of the seven keys in the INI, version 19 does what version 18 does.
//
// Version 20 (docs/movement-design.md, "M3", "The pad"): the turn on a gamepad. Found in F6's step 1: with
// [Turn] on, a stick pushed back or sideways made the character run backward.
//   The cause          The engine builds the pad's movement word without the bit 0x40 and with one direction
//                      bit, and its mover then moves the character along the stick as seen from the body
//                      (engine.h, kMoveKeyboard), whatever the word's direction says. The turn brought the
//                      body around to face the travel and passed "forward"; the engine still went the
//                      stick's way from that body.
//   [Turn] bStick      1 (built in): in a control frame whose word is the pad's, the wanted direction is the
//                      view plus the stick's own angle, read from the pad state the engine holds (engine.h,
//                      kPadLeftX), and a word the turn writes a direction into also gets 0x40, so the engine
//                      moves the character by the word. While the body is the view's (aim, attack, first
//                      person) the word passes untouched. 0 is version 19.
//   No new hook and no call into the game. The stick is read only when three instructions of the engine's own
//   read (0xA23390) are as read from the game; else the pad's word gives its one direction, and the log says so.
//   The frame log's last three columns: pad (0 the keys' word, 1 the stick's angle was taken, 2 the pad word's
//   own direction was taken, 3 a pad word with the rule off or [Turn] off), stick_x and stick_y (the stick as
//   the engine cuts it, in every frame the pad state can be read).
// With [Turn] bStick = 0, or with no pad, version 20 does what version 19 does.
//
// Version 21 (docs/feature-plan.md, F3, "The engine's squad layer"): the engine's own group strategies. The
// game holds a finished squad layer that it never runs: four strategies per combat group (fall back, advance,
// flank, ambush) that give members roles, and goals in each member's planner that act on the role. An INI
// setting the exe builds as "off" keeps it from picking a strategy, and behind it Flank and Ambush could not
// start anyway: their start test reads a value the engine never computes (engine.h, kGroupInfoMaxDetection).
//   [Squad] bEnable    0 (built in). 1: the engine's setting bDisableCombatGroupStrategies is held at 0 from
//                      the end of the game's start on. Fall back (the group's mean health at a third or less)
//                      and advance (every member with a gun detects its target and stands 1024 units or more
//                      from it) then start by themselves.
//   [Squad] bFlank     0 (built in). 1: Flank's start test gets the real highest detection level in the group.
//                      Flank then starts for a group of three or more with at least one gun whose members see
//                      the enemy, when no flank started in the last 30 s and the two sides are not mixed.
//   [Squad] bAmbush    0 (built in). The same for Ambush (two or more members, 60 s). Not tried.
//   [Squad] bLog       0 (built in). 1: NVCombat_squad.csv, every fLogInterval seconds one row per member of
//                      each combat group whose strategy update runs (place, role, detection level, the classes
//                      of its two combat procedures, the player's place), and one line in NVCombat.log at every
//                      change of a group's strategy and at every start test the plugin answered.
//   Three call sites: the group's strategy update (for the log; the engine's function runs first and unchanged)
//   and the read of that value in the two start tests. The plugin picks no strategy, gives no role and moves
//   nobody: what a strategy does is the engine's own code. A fault in this part switches this part off and
//   leaves the rest of the plugin running.
// With the four keys at 0 or missing, version 21 does what version 20 does.
//
// Version 22 (docs/feature-plan.md, F3, "After step 3"): the order of the engine's pick. The engine tries its
// strategies in a fixed order (fall back, advance, flank, ambush), a strategy earlier in that order replaces a
// running one that stands later, and Advance's start test passes in the usual open fight (every member with a
// gun detects its target from 1024 units or more). So with version 21 a group advanced where it could have
// flanked (step 3, fight B), and an advance could end a running flank at any pick.
//   [Squad] bFlankFirst 0 (built in). 1: Advance's start test answers "no" while the group's running strategy
//                      is Flank, and while Flank's own start test passes for the same group in the same pick.
//                      A group of three or more with a gun that sees its enemy then flanks first; Advance
//                      starts when no flank runs or can start (two members, a flank within the last 30 s, the
//                      two sides standing among each other). Fall back still comes before both.
//   One more hook: Advance's start test, by the first entry of the strategy's vtable (0x0108D97C), replaced at
//   load and chained. The engine's test runs first; Flank's test is the engine's own function, asked through
//   Flank's vtable. The plugin still picks no strategy, gives no role and moves nobody.
// With bFlankFirst at 0 or missing, version 22 does what version 21 does.
//
// Version 23 (docs/feature-plan.md, F3, "After step 4"): two faults of the engine's layer that step 4 found.
//   The guard (no key; it acts while the engine picks strategies, that is while its setting is 0). The pick
//   reads the combat controller and the combat state of every member of the group with no test, and the
//   player has no combat controller: the first pick of the player's group with a teammate in it crashed the
//   game (fight E). The plugin, at the group's strategy update, now leaves a group of two or more out when a
//   member has no actor, no controller or no state: the engine's update is not run for it, and a strategy
//   the group still holds is cleared as the engine clears it for a group of one. The player's group with
//   companions so gets no strategy and no role; its members fight as in the game as shipped. Groups of NPCs
//   are not touched by this.
//   [Squad] bFlankFirst, one more rule. A group's first pick comes when it gets its second member, so a
//   group whose members join one by one started Advance as a pair, and the running Advance kept Flank out
//   for the whole fight (fight D). One more hook: Advance's go-on test (the third entry of its vtable, asked
//   every second while an advance runs). The engine's test runs first. The answer is "no" for an advance that
//   started with fewer than three members, once Flank's own start test would pass: the group has three or
//   more who count, one of them with a gun, some member detects the target, and the two sides do not stand
//   among each other (the engine's own function for that, 0x9899A0, is called). With [Squad] bFlank on; never
//   for a strategy forced from the console. The engine then ends the advance itself, and its next pick,
//   within 5 s, reaches Flank: Advance rests for 60 s. An advance that started with three or more members
//   runs as before.
//   The note about bFlankFirst and the hook is no longer written before the hooks are installed.
// With every [Squad] key at 0 or missing, version 23 does what version 20 does.
//
// Version 24 (docs/feature-plan.md, F3, "After step 5b", items 6 and 7, and "Version 24"): what the engine
// weighs, in the squad log, and the flank notice.
//   [Squad] bLog       fourteen more columns per member, all read only (engine.h, "The strength ratio and the
//                      planner's goal"): dist (to the player), ratio, thr and weak (the threshold of the engine's
//                      ratio test for this man and its answer, 1 outmatched), conf, cmod, str, sbase, fst, goal
//                      (the planner's goal type, 0 to 15; -1 no plan, -2 a goal not in the engine's table), the
//                      group's gown and genemy, rall and rgun (the two reaches behind `gun`). The rows are built in
//                      a buffer on the heap now (a row is up to about 330 characters).
//   [Squad] bFlankNotice 0 (built in). 1: when a group's running strategy becomes flank at its update and the
//                      player is among the group's targets, the next camera frame (the main thread) reads the
//                      player's current Perception, Survival and Intelligence and, if one of them is at or above
//                      iNoticePerception (7), iNoticeSurvival (50) or iNoticeIntelligence (8), and the last notice
//                      is fNoticeCooldown (20) seconds old or more, shows sNoticeText through the HUD's message
//                      (engine.h, kQueueUIMessage). Every such flank gets a line in NVCombat.log, shown or not.
//   After the game's start the log names the five confidence thresholds the ratio test reads, and the five
//   settings they came from.
// With bFlankNotice and bLog at 0 or missing, version 24 does what version 23 does.
//
// Version 26 (docs/feature-plan.md, F3, "After step 7b", item 4, and "Version 26, built"): where a man flees, and
// whether he takes up the fight from there. The engine chooses a fleeing man's place in 0x99EBE0 (engine.h, "The
// flight place"): an ally, a door, cover, the state's destination, else none, and with none he runs anywhere.
//   Two more call sites: 0x99B1C9 (FindCombatLocation) and 0x97E90D (the direct flee), both to 0x99EBE0, each
//   patched only while the code round it and the function's way out with no place are as read, and chained. The
//   engine's function runs first.
//   [Squad] bLog       a line per answer (the man, the type, the branch, the point and its distances from him and
//                      from his target, his home and its distances, his ratio and threshold, the place he gets),
//                      and three more CSV columns: fplace (the branch of his last answer, -1 none yet), fpx, fpy.
//                      The "clock:" line also names the player's cell.
//   [Squad] bFleeHome  0 (built in). 1: where the engine found no place, the man's start becomes his place: the
//                      point and space the engine keeps in the actor (+0x160, +0x170; his editor place, or where
//                      he was made), when it lies in his cell or worldspace, at least fHomeMinFromTarget (1000)
//                      from his target, farther from it than he is, and within fHomeMaxDistance (8000) of him.
//   [Squad] fHelpless  0 (built in, off). A man whose ratio is under this share of his threshold gets his home in
//                      place of the ally, the door, cover or none (a destination stays).
//   [Squad] bRally     0 (built in). 1: a fleeing man who came within fRallyArrive (300) units of his flight place
//                      (an ally's: of that ally), in the fight of that answer, not hit for fRallyQuiet (4) s, stands
//                      for fRallyTime (25) s: the ratio gate answers 1000 s for him and his weigh is made due, so
//                      the engine leaves his ratio at 100. A damaging hit ends it and makes his weigh due. At most
//                      iRallyMax (2) rallies per man within fFledMemory.
//   Every new key is read again while the game runs, as every key is.
// With the four new keys at their built-in values and bLog at 0, version 26 does what version 25 does.
//
// Version 27 (docs/feature-plan.md, F3, "After step 8", item 9, and "Version 27, built"):
//   bRally     the rally's weigh is kept due. Step 8: four of five gate answers came 7.4 to 9.5 s after the rally's
//              start, because the man still ran (+0xD8 1) when his weigh was made due, and the engine's renewal
//              then does nothing and starts the timer again with 7.5 s (0x9A107D, 0x998E21). Now the length is
//              written only while +0xD8 is not 1, at the start and at each group update until the gate has
//              answered for this rally (squad_math.h, RallyWeighDue). bLog gives one line at the first such write
//              after the start ("he stopped ...").
//   [Squad] bNoPlaceFight  0 (built in). 1: when a flight's place is still nothing after the plugin's answer (no
//              home given), the call in FindCombatLocation answers 0 for it: the engine's own way for a place
//              that failed (as when the path test fails), so the Flee goal has no plan in this planning pass and
//              the planner goes on to the next goals. Only for type 12 and never in the direct flee
//              (squad_math.h, NoPlaceFights). The flight line names it, the CSV's fplace is 8.
// With bNoPlaceFight at 0, version 27 differs from version 26 only in the rally's weigh.
//
// Version 28 (docs/feature-plan.md, F8, "The design" and "Version 28, built"): NPC sight by light. Two patches, each
// made only while the code round it is as read from the game (engine.h, "NPC sight"):
//   A  0x8A152D, the one call of the sight formula 0x642ED0 (25 arguments, sight_math.h), chained. With [Sight] bOn
//      and bLog at 0 the plugin's thunk jumps straight on to the formula: return address, frame and arguments are
//      the game's. Otherwise the plugin copies the arguments, and when the target is seen (the fourth argument), not
//      invisible, the looker outdoors (the seventeenth; or bInteriors) and the rest of the rule holds
//      (sight::Applies), the distance it hands on (the fifth) is the game's divided by k(light): fNightMult at or
//      below iLightNight, fDayMult at or above iLightDay, a straight line between (the light is the sixth). Every
//      range at that light is then k times the game's; cover, the view cone and the 8192-unit gate stay the engine's.
//      The formula is called with EBP set to its caller's frame, as the game calls it.
//   B  the four address bytes at 0x8E4771 (mov ecx, fSneakMaxDistance; the radius of NPC targets in the detection
//      update) name a setting object of the plugin's: fSneakMaxDistance's vtable and name, and a value that each
//      camera frame sets to the game's value, or with bOn 1 to it times the larger k (at most fMaxRange). The game
//      setting itself is not changed. B is made only when A is.
//   [Sight] bLog 1     NVCombat_sight.csv: a row for every formula call with the player as looker or target, the
//                      first and then every iLogEvery'th between NPCs (the looker and the target are read from the
//                      caller's frame: [ebp-0x98], [ebp+0xC]). NVCombat.log gets a count of the calls every 10 s
//                      while A does more than pass on.
//   Three faults in this part switch it off alone ("SIGHT FAULT"); the radius object then holds the game's value.
// With bOn and bLog at 0 (built in), version 28 does what version 27 does.
//
// Version 29 (docs/feature-plan.md, F8, "After measurement session 1"): the player's own look at an NPC (the pair
// called from 0x96C5B6, whose value the game compares with fPlayerDetectActorValue) is not scaled unless [Sight]
// bPlayerLooks is 1; nor is a call whose looker cannot be read from the frame. The frame is read once per call,
// before the rule (a fault there counts as a sight fault). fDayMult is 5 as built.
//
// Version 36 (docs/feature-plan.md, F7, "The load crash, the watch inside NVCombat"): the load watch, probe.h. With
// [Probe] bLoadWatch 1, the first thing at kMessage_PreLoadGame arms write breakpoints in every thread on the object of
// sForm (looked up in the form map as Rival does), on sAddr1 and sAddr2, and on a dword of the probe's own for a self
// test; a vectored exception handler writes NVCombat_probe.log (and once a minidump) beside NVCombat.log. Disarmed at
// kMessage_PostLoadGame and at the exit messages. With bLoadWatch 0 (built in) nothing of it runs: no handler, no
// thread's context touched, and version 36 does what version 35 does.
//
// Version 37 (docs/feature-plan.md, F7, "The load crash, the guard at Set3D"): set3d_guard.h. The call at 0x570D97 in
// TESObjectREFR::Set3D, which stores the reference's address at its root node's +0xCC, is patched: with [Fix]
// bSet3DGuard 1 (built in) the address is stored only when the node's virtual at +0x10 returns the node (a BSFadeNode),
// the test the engine's other callers make; a plain NiNode is skipped and logged ("set3d guard: ref ..."). With 0 every
// call goes on to the old target, and version 37 does what version 36 does.
//
// Version 38 (docs/modern-into-needs-on.md, D29; docs/publish-order.md, B): the rivals' readiness no longer asks for
// the first 16 bytes at 0x4839C0. Those were Stewie's Tweaks' inline ([Inlines] bMisc 1), so version 37's rival part
// was off in every game without it. The plugin never calls that function; it walks the form map, and form 0x14 giving
// the player stays the condition. The bytes are logged and named: as read in lab, the engine's own, or other.
//
// Version 42 (docs/feature-plan.md, F13, "The first build, designed"): [Tactics], two rules that read F10's record, both 0
// as built (tactics_math.h; engine.h, "The melee hold and the far shot").
//   bMeleeHold 1       a melee man far from a target whose drawn gun points at him gets FLT_MAX as the cost of his blow at
//                      0x97B4B4 and 0x97B5F1, so the planner drops KillTarget and sends him to hide; the hide place
//                      (type 10 at 0x99B1C9) is the engine's cover near him, or where he stands. The step is made at
//                      F10's verdict (TacticsRead, tac::Step); the calls only read the record.
//   bRange 1           after the engine's range function at 0x9D0CA2 (firing) and 0x9D3C88 (closing in) the maximum and
//                      the absolute maximum of a gun are cut by the weapon's own range (tac::RangeCut).
// The squad CSV gets eight columns at its end. With both keys at 0 the four calls are not patched and version 42 does what
// version 41 does.
//
// Version 43 (docs/feature-plan.md, F13, "After the first run, decided"): two rules more for the melee hold, both 0 as
// built, both only with bMeleeHold.
//   bHoldSight 1       "the gun points at him" also needs a line of sight between the two in the last fHoldSightTime
//                      seconds. The sight formula's call (0x8A152D, version 28's) notes it for the pairs in the men's
//                      records (SightNotePair); the formula's answer stays. No row for a pair: the direction alone.
//   bHoldThrown 1      a man with a grenade (10) or a thrown weapon (13) in hand is of the rule, and a held man gets
//                      FLT_MAX as the cost of the grenade attacks too (0x97BBA4, 0x97B9BF, 0x97C6E7).
// The squad CSV gets tlook and tsee at its end. With both keys at 0 version 43 does what version 42 does.
//
// Version 44 (docs/feature-plan.md, F13, "What goes in before the play, decided", items 4 and 5): two rules more for the
// melee hold, both 0 as built. No call site is added; three engine functions are called from the hide place's handler
// (0x99B1C9), outside g_squadLock and behind a fault guard of their own (GroundFault): the view test 0x9A7940, the terrain's
// height 0x4572E0 and the cover search 0x99B8E0.
//   bGround 1          a held man's place is a point his target cannot see (GroundAnswer): where he or a man of his gang
//                      stood unseen (noted at the sight formula's call), a point of a ring round him, else the engine's
//                      cover, else where he stands. It stays the same point until it is seen, fails or the hold ends.
//   bPatterns 1        each gang and target draws Run, Creep, Round or Wait (tac::Gang), at F10's verdict.
// The squad CSV gets pat, gsrc, gdist and ghid at its end. With both keys at 0 version 44 does what version 43 does.
//
// Version 45 (docs/feature-plan.md, F13, "What goes in before the play, decided", item 6): the shooter's place, three rules
// for people with a gun, all 0 as built. Two call sites more, patched at the first read with bFlankPlace or bHighGround on.
//   bFlankPlace 1      at the cover search's call in FindCombatLocation (0x99AF40) a man with the flank role, whose type 4
//                      ask the engine answered with 0, gets a point on his target's side from which he would see it.
//   bFlankShort 1      some men with a short gun get the flank role from the plugin: F10's verdict gives it (tac::RoleStep,
//                      tac::MayRole), and the planner's world state gets it at 0x9AAC5B when no strategy of the group runs.
//   bHighGround 1      some men with a rifle get the role likewise, and high ground as their point.
// The squad CSV gets prole, fpsrc and fpdist at its end. With the three keys at 0 version 45 does what version 44 does.
//
// Version 46 (docs/feature-plan.md, F13, "What goes in before the play, decided", item 7): by kind. No call site is added.
//   bByKind 1          a man whose kind has the seven fields on its K line of NVCombat_F10.txt (tac::Doctrine) gets the
//                      patterns' weights, the two roles' chances and a factor on the hold's patience from there; every other
//                      man, and every man with the key at 0, has the formulas of versions 42 to 45.
//
// Version 48 (docs/feature-plan.md, F13, "After the short start, decided", items 3 and 5 to 7): the hop's ask. One word of data is
// replaced, CombatActionHide's execute function in its vtable (0x108CDD8), at the first read with bHops on.
//   bHops 1            the Hide of a held man whose gang's pattern hops at his distance lasts fHopRest and gives its place up at
//                      the end (HideExecuteHook), so the next plan asks for a place and the hop is searched. Without it a man
//                      at his place is asked nothing.
// Without a key: a place holds a man out of sight only when his target has seen him in this hold (reason 14, else 11), and a
// Round man beyond the Round's reach hops as Creep. For the rest version 48 with bHops 0 does what version 47 does.
//
// Version 49 (docs/feature-plan.md, F13, "After the long play, decided", items 4 and 5): the man with an enable parent. No call
// site and no data of the game are changed; one function of the game is called (0x5AA500, RivalListAdd).
//   [Rival] bParentedAway 1  the original of a rival who has an enable state parent is put away by the engine's disable list,
//                      which Disable refuses to do, and held away while the record lives: switched on again by a load or by his
//                      parent, he is put away again (RivalHold), at most 5 times in 600 s. His put state is 4 (kPutHeld).
//   [Rival] bParentWorld 1  a rival returns also in a parent of the worldspace he got away in (WorldFits), at most four up.
// With both keys at 0 version 49 does what version 48 does; its table has no Legion band.
//
// Version 50 (docs/feature-plan.md, F13, "After the long play, decided", item 6): the hold by sight. No call site is added.
//   [Tactics] bHoldSeen 1  a melee man whose gang's pattern is Creep, Round or Wait is held once his target, gun drawn, has had a
//                      line of sight on him in fHoldSightTime, wherever the gun points (reason 15), unless a search near him found
//                      no hidden ground in the last 20 s. Needs bGround and bPatterns.
//   [Tactics] fFlankFar    the short gun's flank (bFlankShort) is drawn only within this of the target.
// The line of a search for high ground says how many of the ring's points each test dropped. With bHoldSeen at 0 and fFlankFar
// at 20000 version 50 does what version 49 does.
// Version 51: camera sliders on the pause menu's Tweaks page (docs/player-presets-camera-health.md, Part 2). lStewieAl's
// Tweaks shows Tweaks\MenuConfig\NVCombat.json and writes changed values into [NVCombat Camera] of
// nvse_stewie_tweaks.ini when its menu closes. The plugin reads that section when the file's write time changes; while
// its bEnable is 1 the values take the place of their NVCombat.ini keys (config.h, WithMenu). After all plugins loaded
// the plugin writes the keys the file lacks, with bEnable 0 and the values of now, because the menu shows a missing key
// as 0. New with it: the world FOV in first person (camera_math.h, FirstFov). With bEnable 0 version 51 does what
// version 50 does.

#include <windows.h>
#include <intrin.h>
#include <cfloat>
#include <climits>
#include <cmath>
#include <cstdarg>
#include <cstdio>
#include <share.h>

#include "engine.h"
#include "camera_math.h"
#include "move_math.h"
#include "squad_math.h"
#include "sight_math.h"
#include "config.h"
#include "probe.h"
#include "set3d_guard.h"

using namespace fnv;

static const UInt32 kVersion = 51;
static_assert(sizeof(sight::Args) == 0x64, "the sight formula's 25 arguments take 0x64 bytes on the stack");

// ---- the part of the xNVSE plugin interface used here (layout from xNVSE PluginAPI.h)
struct PluginInfo { UInt32 infoVersion; const char* name; UInt32 version; };
struct NVSEInterface {
	UInt32 nvseVersion, runtimeVersion, editorVersion, isEditor;
	void* RegisterCommand;
	void* SetOpcodeBase;
	void* (*QueryInterface)(UInt32 id);
	UInt32 (*GetPluginHandle)(void);
};
struct NVSEMessage { const char* sender; UInt32 type; UInt32 dataLen; void* data; };
struct NVSEMessagingInterface {
	UInt32 version;
	bool (*RegisterListener)(UInt32 listener, const char* sender, void (*handler)(NVSEMessage*));
	bool (*Dispatch)(UInt32 sender, UInt32 type, void* data, UInt32 dataLen, const char* receiver);
};
// Version 30: xNVSE's command table (its own copy of the game's; a CommandInfo keeps its execute at +0x18)
struct NVSECommandTableInterface {
	UInt32 version;
	void* (*Start)(void);
	void* (*End)(void);
	void* (*GetByOpcode)(UInt32 opcode);
	void* (*GetByName)(const char* name);
};
typedef bool (*CmdExecute_t)(void* paramInfo, void* scriptData, char* thisObj, void* containingObj, void* scriptObj,
	void* eventList, double* result, UInt32* opcodeOffsetPtr);
enum { kInterface_Messaging = 2, kInterface_CommandTable = 3 };
// Version 34 (F7, rivals): the serialization (0), console (1) and script (6) interfaces, laid out as xNVSE 6.3.10's
// PluginAPI.h (docs/feature-plan.md, F7, "Version 34, step 1: the facts read").
enum { kInterface_Serialization = 0, kInterface_Console = 1, kInterface_Script = 6 };
struct NVSEConsoleInterface {
	UInt32 version;
	bool (*RunScriptLine)(const char* text, void* ref);
	bool (*RunScriptLine2)(const char* text, void* callingRef, bool suppressOutput);   // 6.3.10 ignores the flag
};
// NVSEArrayVarInterface::Element: 8 bytes of value (a form's pointer, a number as a double) and its type at +8
struct ScriptElement {
	union { char* str; void* form; double num; };
	UInt8 type;                  // 0 none, 1 number, 2 form, 3 string
};
static_assert(sizeof(ScriptElement) == 16, "xNVSE's Element is 16 bytes");
struct NVSEScriptInterface {
	bool (*CallFunction)(void* script, void* callingObj, void* container, ScriptElement* result, UInt8 numArgs, ...);
	UInt32 (*GetFunctionParams)(void* script, UInt8* types);
	void* ExtractArgsEx;
	void* ExtractFormatStringArgs;
	void* CallFunctionAlt;
	void* (*CompileScript)(const char* text);
};
typedef void (*SerCallback_t)(void* reserved);
struct NVSESerializationInterface {
	UInt32 version;
	void (*SetSaveCallback)(UInt32 plugin, SerCallback_t callback);
	void (*SetLoadCallback)(UInt32 plugin, SerCallback_t callback);
	void (*SetNewGameCallback)(UInt32 plugin, SerCallback_t callback);
	bool (*WriteRecord)(UInt32 type, UInt32 version, const void* buf, UInt32 length);
	bool (*OpenRecord)(UInt32 type, UInt32 version);
	bool (*WriteRecordData)(const void* buf, UInt32 length);
	bool (*GetNextRecordInfo)(UInt32* type, UInt32* version, UInt32* length);
	UInt32 (*ReadRecordData)(void* buf, UInt32 length);
	bool (*ResolveRefID)(UInt32 refID, UInt32* outRefID);
};
// xNVSE skips the co-save of a plugin without an opcode base ("plugin with default opcode base registered for
// serialization"). NVCombat registers no command; this base only tags its record. The copy's other plugins use bases from
// 0x2132 to 0x3DEF (nvse.log, 2026-12-05); xNVSE takes 0x2000 to 0x7FFF.
const UInt32 kOpcodeBase = 0x7F00;
// kMessage_PreLoadGame (version 15) is sent before the game reads a save; its number is xNVSE's PluginAPI.h
// as remembered, in line with the five numbers beside it, and the log line the handler writes shows in the
// game whether it comes.
enum {
	kMessage_ExitGame = 1, kMessage_ExitToMainMenu = 2, kMessage_PreLoadGame = 6, kMessage_ExitGame_Console = 7,
	kMessage_PostLoadGame = 8, kMessage_NewGame = 14, kMessage_DeferredInit = 18,
	kMessage_MainGameLoop = 20,   // version 34: once per pass of the game's main loop, on the main thread, menus too
};

// ---- one camera frame: what was read, what was decided, what was done. Also the CSV row.
struct Snap {
	bool third, wantThird, scope, dialog, vanity;
	UInt8 b64B, controls;
	UInt32 vats, pip, life, sitCall;
	bool vtblOk, procOk;
	bool aimFlag, weaponOut, wantWeaponOut, sightNode;
	int knocked, sitProc, drawnCall;
	UInt32 wpnRef, wpnFlags2;
	int wpnFormType, wpnType, wpnFlags1;
	float wpnSightFov;
	float pos[3], heading, cam3[3], cam1[3], camPos[3];
	float chase, gsPosX, gsPosZ, gsWheelMin, gsWheelMax, gsForceDefault, gsChaseMax;
	float baseFov, p670, p674, gameDt;
	float refScale, recordHeight, scale;   // version 9: the reference's scale, its NPC record's height, their product
	float gsShotMax;                       // version 10: fAutoAimMaxDegrees3rdPerson as found at the start of the frame
	float aimPt[3];                        // version 10: player+0xD30, the point the engine turns a shot toward
	int animAction;                        // version 11: the process's animation action (+0x2EC), -1 none or not read
};

// The movement part of a row (bLogMove). The counts were taken by the hooks between the camera frame
// before and this one, so they belong to the update that led to this frame's position.
struct MoveRow {
	int moverCalls;              // calls of PlayerMover::SetMovementFlags
	UInt32 wordIn, wordOut;      // the last word that call got, and what was passed on (the same until step M2)
	UInt32 wordHeld;             // the word the player's mover holds at the camera frame
	float w, v;                  // the speed wanted for the word; the current speed (the same with [Weight] off)
	int state;                   // mv::WeightState
	float runBase;               // the player's run speed as the formula gave it, before the perks (the sprint)
	float spdWalk, spdRun;       // the engine's cached speeds
	UInt32 spdBits;              // 1 the walk speed is valid, 2 the run speed
	int calcWalk, calcRun;       // calls of the two formula sites for the player
	float animMult, animMult1st; // the animation's pace, third-person and first-person body
	int pickCalls;               // calls of PickAnimations for the player
	UInt32 pickSites;            // which of the twelve call sites, as bits
	int speedReads;              // speed reads inside PickAnimations for the player
	float speedRead;             // the last value read there
	float orbitYaw, orbitPitch, viewYaw, viewPitch, bodyYaw, seatRot;
	float ccV[3];                // the character controller's velocity
	int ccState;
	int offPlayer, offNpc, offOther; // hook calls that ran on another thread than the camera's: for the player,
	                             // for the followed person, for any other actor
	UInt32 npcRef, npcWord;      // the person followed for the probe: reference id and movement word
	UInt32 npcPickSites;
	int npcPick, npcReads;
	float npcSpeedRead, npcAnimMult, npcSpdWalk, npcSpdRun, npcPos[3];
	int probeMode;               // probe T: the mode that ran in this frame
	float probeOffset;           //   how far the heading is turned away from the view, radians
	int probeBack;               //   times the orbit yaw or the seated rotation was not what the plugin had written
	float agility;               // the player's Agility as the control frame read it; 0 while [Agility] does nothing
	float agilityAccel;          // the factor on the player's start and stop; 1 without one
	int turnMode;                // version 11, step M3: mv::TurnMode of the last control frame
	float turnWant;              //   the wanted direction (view plus the keys' angle), -1 with no key or outside the rule
	float turnHold;              //   seconds left of the attack hold
	int turnBack;                //   times the seated rotation was not what the plugin had written
	int turnLook;                // version 13: the engine's turns by an angle that read the heading without the seated rotation
	float turnMoved;             // version 13: radians by which others turned the heading since the plugin's last write
	int pad;                     // version 20: 0 the keys' word (or no direction), 1 a pad word and the stick's angle was
	                             //   taken, 2 a pad word and its own direction was taken, 3 a pad word, the rule off
	float stickX, stickY;        //   the left stick as the engine cuts it (0 when the pad state cannot be read)
};

struct Frame {
	UInt32 n;
	double t;
	float dtRaw, dt;
	bool havePlayer;
	Snap s;
	MoveRow mv;
	bool owned;
	UInt32 notOwned;             // why not: bits in kNotOwnedNames
	bool sigFlag, sigNode, sigFov, aimOn, latch;
	int cls;
	float u, a, zoom, viewW;
	bool haveFov;
	float fovEngine, fovOut, fovSceneEnd;
	UInt32 sitesWorld, sitesDiff, sitesReplaced;
	float diffValue;
	bool haveCam;
	float cam[3], rot[9], head[3], bDD4, bHead, advance, out[3];
	int probeWrite, restWrites;
	float camSide;               // the side written this frame: fRestSide, or the large body's side, times the swap's sign
	int swapKeyDown, console;    // the swap key is held; the engine's console byte
	bool large;                  // version 9: [PowerArmor] acts in this frame (the layers are on and the body is large)
	float aimDist;               //   the aim distance of this frame: [PowerArmor] fAimDistance or [Aim] fDistance
	float sideSeen;              //   the engine's camera to the right of the eye point, before the forward move
	float camHeight;             // version 16: the height written this frame: fRestHeight plus the sneak walk's raise
	                             //   (version 18: from fRestHeight to [Aim] fHeight with the aim weight, plus the raise)
	float raiseP;                //   the sneak walk's weight before its smoothstep (cam::StepRaise)
	bool sneakWalk;              //   the rule saw a sneak walk in this frame
	// version 17: the dynamic camera
	bool dynOn;                  // the two layers act in this frame: [Dynamic] and [Camera] on, the camera owned
	float dynDrawn, dynSneak, dynSprint;   // the rows' weights
	float dynFwd, dynRight;      // the player's travel in the camera's axes, as shares of the run speed
	float dynSide, dynHeight, dynDist, dynFov;   // what the two layers added in this frame, after the aim's share
	float dynTrail;              //   and the motion layer's part of the side, in the camera's own right
	float camDist;              // the chase distance of this frame: fRestDistance plus the layers' (written while owned)
	float getUp;                 // radians the engine turned the body at a getting up, given back to the view
	bool distHeld;               // version 18: the view key is down and [Dynamic] acts: camDist is the engine's own
	// version 19: the aim height by weapon class and state
	int aimCls;                  // the class the aim height is taken for: the one the last aim began with (0 before it)
	float sneakQ;                // the sneak's weight before its smoothstep: 0 standing, 1 sneaking
	float aimHeight;             // the height at full aim of this frame: the class's stance height plus its raise's share
};

static const char* const kNotOwnedNames[] = { "first person", "view switch", "VATS", "dialogue", "vanity", "seated",
	"scope flag", "Pip-Boy", "not alive", "knocked down" };

// ---- state
static cfg::Settings g_set;
static cfg::Ini g_ini;
static char g_iniText[65536];                        // 16384 until version 16; version 17's file is 13,426 bytes
static char g_dir[MAX_PATH], g_iniPath[MAX_PATH];
static FILETIME g_iniTime = {};
// version 51: g_fileSet is NVCombat.ini alone, g_menu the sliders; g_set is both together
static cfg::Settings g_fileSet;
static cfg::Menu g_menu;
static char g_menuPath[MAX_PATH];
static FILETIME g_menuTime = {};
static bool g_menuSeen = false;
static bool g_iniSeen = false, g_iniMissingLogged = false;
static int g_lastProbeWrite = 0, g_probeWritePending = 0;
static FILE* g_log = nullptr;
static FILE* g_csv = nullptr;
static LARGE_INTEGER g_freq, g_start;
static double g_lastT = -1.0, g_lastIniCheck = -1.0, g_lastWriteLog = -1.0;
static int g_faults = 0;
static bool g_disabled = false;

static Frame g_f;
static bool g_open = false;
static UInt32 g_frameNo = 0;
static bool g_resetPending = true;

static float g_u = 0.f, g_zoom = 1.f, g_offFor = 0.f;
static bool g_aimOn = false, g_latch = false, g_owned = false;
static float g_prevEngFov = -1.f;
static bool g_fovAim = false;
static float g_viewW = 0.f;
static bool g_snapView = true, g_prevThird = false, g_prevWant = false, g_prevScope = false, g_prevPip = false;
static float g_behind = 0.f;                         // the engine's camera behind the eye, from the frame before
static float g_vanityHeld = 0.f;
// first-person eye in player space (x right, y forward, z up). Start value measured in `lab` on 2026-11-23,
// standing; replaced by the engine's own first-person camera whenever first person is seen.
static float g_headLocal[3] = { 0.f, -3.74f, 118.f };
static bool g_haveFov = false;                       // this frame's engine value and ours, for the later FOV calls
static float g_fovEngine = 0.f, g_fovOut = 0.f;
static bool g_haveOrig = false;
static float g_orig[8];                              // the six settings, the chase distance and (version 10) the shot limit before any write
static int g_writeCount = 0, g_fieldKept = 0;
static bool g_vtblWarned = false, g_procWarned = false, g_guardWarned = false;
// 0xFFFFFFFF: no weapon line written since the last load, so the first read always writes one ("none" included).
static UInt32 g_lastWeaponRef = 0xFFFFFFFF;
static bool g_prevSignal = false;

// Shoulder swap. The shoulder is kept through loads; a game start begins on the right one.
static bool g_swapLeft = false;                      // the wanted shoulder
static float g_swapP = 0.f;                          // 0 on the right shoulder, 1 on the left (cam::StepSwap)
static bool g_swapWasDown = false;
static int g_swapCode = -1;                          // the scan code g_swapVk was made from
static UINT g_swapVk = 0;
static int g_lastProbeSwap = 0;
static bool g_swapPending = false;
// Version 9: what the last log line about the large body said. -1 before the first frame after a load.
static int g_largeSeen = -1;
// Version 16: how far the camera has gone up for the sneak walk (cam::StepRaise). Zero after a load.
static float g_raiseP = 0.f;
// Version 19: the class the aim height is taken for (set when an aim begins, as g_zoom is), and the sneak's
// weight for the stance height (cam::StepRaise). The weight is the state's at once in the first frame after a
// load and in a frame the plugin does not own.
static int g_aimCls = cam::kClass_None;
static float g_sneakQ = 0.f;
static bool g_sneakQHave = false;
// Version 17: the dynamic camera. The springs, the player's place in the camera frame before, and the
// camera's horizontal axes as the engine last set them (the node's right and view columns). All start again
// after a load.
static cam::DynState g_dyn;
static cam::DynOut g_dynOut;                         // what the layers add in this frame, before the aim's share
static bool g_dynHavePos = false, g_dynHaveAxes = false;
static float g_dynPos[3] = { 0.f, 0.f, 0.f };
static float g_dynRight[2] = { 1.f, 0.f }, g_dynDir[2] = { 0.f, 1.f };
const float kDynPlaced = 256.f;                      // units in one frame: more is another place, not travel
const float kDynMinDistance = 30.f;                  // the chase distance the layers never go under
// Version 18: the chase distance was held for the view key in the camera frame before (one log line per press).
static bool g_distHeld = false;
// What the plugin left in the engine's values in the camera frame before (version 17): a value found
// different was changed by others, and only those writes are counted for the log's line. The dynamic camera
// changes its own values in nearly every frame of travel.
static float g_left[8];
static UInt32 g_haveLeft = 0;                        // one bit per value

static UInt32 g_nextFovA = 0, g_nextRotate = 0;
static UInt32 g_nextOther[kOtherFovCount];

// ---- movement state
// Counted by the movement hooks, taken and cleared at each camera frame. The hooks can run on other
// threads than the camera's, so the counts are changed with interlocked operations.
struct MoveAcc {
	volatile LONG moverCalls, pickCalls, pickSites, speedReads, calcWalk, calcRun, npcPick, npcPickSites, npcReads;
	volatile LONG offPlayer, offNpc, offOther;
	UInt32 wordIn, wordOut;
	float speedRead, npcSpeedRead;
	float w, v;                                      // step M2: what the mover hook last decided
	int state;
	float agility, agilityAccel;                     // version 8: what the control frame read and used
	int turnMode;                                    // version 11: what the control frame's turn decided
	float turnWant, turnHold;
	volatile LONG turnBack;
	volatile LONG turnLook;                          // version 13: counted in TurnByLookHook
	float turnMoved;                                 // version 13: summed over the control frames of a camera frame
	int pad;                                         // version 20: what the last control frame did with a pad word
	float stickX, stickY;                            //   the left stick as that control frame read it
};
static MoveAcc g_acc;
// Step M2. Written by the mover hook and read by the player's speed reads; both run on the camera's
// thread (probe P1), other actors' speed reads never touch it.
static mv::Weight g_weight;
static volatile LONG g_weightActive = 0;             // this control frame the player's speed is the plugin's
static float g_runBase = 0.f;                        // the player's run speed from the formula, before the perks
static double g_lastMoverT = -1.0;
static float g_airFor = 0.f;
static bool g_inAir = false;
static int g_weightWhy = -1;                         // why the player was not managed, for one log line per change
const float kAirGrace = 0.06f;                       // seconds off the ground without a jump before the air counts
const float kMoverBreak = 0.25f;                     // seconds without a mover call (a menu) after which v starts again
const float kMinPaceSpeed = 1.f;                     // the engine never gets a speed under this for the pace
static UInt32 g_nextWalkFormula = 0, g_nextRunFormula = 0, g_nextMover = 0;
static UInt32 g_nextPick[kPickCount], g_nextSpeed[kSpeedReadCount];
static bool g_moverHooked = false;
static bool g_speedDirty = false;                    // the player's cached speeds are to be calculated again
static DWORD g_mainThread = 0;                       // the thread the camera frames run on
static volatile LONG g_offThreadLogged[6][3];        // by hook (4: the talk call, 5: the seat's) and by whose call it was
// The person followed for the probes P1 and P2: the first person PickAnimations is called for while
// moving. Let go after three seconds without a direction flag, and at a load.
static volatile LONG g_watch = 0;
static UInt32 g_watchLogged = 0;
static float g_watchIdle = 0.f;
// Agility (version 8). g_agilityOk: the game's function looked as expected at load. g_agiSeen: the player's
// Agility at the last control frame, -1 before the first read; touched on the camera's thread only.
static bool g_agilityOk = false;
static float g_agiSeen = -1.f;
// what the last speed formula line for the player said, walk and run
struct CalcSeen { bool any, holstered, sneaking, applied; int type; float engine, plain, out, agility; };
static CalcSeen g_calcSeen[2];
static volatile LONG g_calcLines = 0;
// Probe T. The mode the state belongs to, how far the heading was turned (modes 3 to 5), and the value
// the plugin last wrote into the orbit yaw or the seated rotation. Touched on the camera's thread only.
static int g_probeMode = 0;
static float g_probeOffset = 0.f;
static bool g_probeHave = false;
static float g_probeWrote = 0.f;
static volatile LONG g_probeBack = 0;
static int g_probeBackLines = 0;
// Step M3 (version 11). Touched on the camera's thread only: the mover hook and the camera frame.
static mv::Turn g_turn;
static bool g_turnHave = false;                      // the seated rotation holds a value the plugin wrote
static float g_turnWrote = 0.f;                      //   that value
static float g_turnHead = 0.f;                       //   the heading as that write left it (version 12)
static float g_turnPos[3] = { 0.f, 0.f, 0.f };       //   where the player was at that write (version 13)
static bool g_turnByOk = false;                      // version 13: the engine's turn by an angle is patched and still ours
static int g_turnPlacedLines = 0;
static int g_turnQuiet = 0;                          // camera frames in a row without a control frame
static int g_turnModeSeen = -1;                      // the mode the last log line named
static bool g_turnAfterLoad = false;                 // the first camera frame after a load is still to come
static int g_turnBackLines = 0;
static bool g_talkOk = false;                        // version 14: the player's talk call is patched and still ours
static UInt32 g_nextTalk = 0;                        //   what that site called before
static int g_turnTalkLines = 0, g_turnCutLines = 0;
// Version 15.
static bool g_seatOk = false;                        // the seat's call in the furniture's activation is patched and still ours
static UInt32 g_nextSeat = 0;                        //   what that site called before
static bool g_turnKept = false;                      // the engine did not take the heading at the last release: the view
                                                     //   stays in the seated rotation (a knocked down or dead player)
// Version 20.
static bool g_padOk = false;                         // the engine's stick read is as read from the game: the pad state's
                                                     //   addresses are the ones it names (CheckPadRead)
static bool g_padHave = false;                       // this control frame's stick could be read
static float g_padX = 0.f, g_padY = 0.f;             //   the left stick as the engine cuts it
static int g_padMisfitLines = 0;
static bool g_loadRunning = false;                   // a load has started and its reset has not come: the player's values
                                                     //   are the save's, and nothing of the turn is read or written
static int g_turnKeptLines = 0, g_turnSeatLines = 0, g_turnClearedLines = 0;
// Version 17, the getting up: the heading and the place of the camera frame before, kept while the player is
// knocked down (g_turnHead and g_turnPos are current only while the plugin holds the view, and the lying body
// slides).
static bool g_getUpHave = false;
static float g_getUpHead = 0.f;
static float g_getUpPos[3] = { 0.f, 0.f, 0.f };
static int g_turnGetUpLines = 0;

// ---- small helpers
static double Now() {
	LARGE_INTEGER now;
	QueryPerformanceCounter(&now);
	return double(now.QuadPart - g_start.QuadPart) / double(g_freq.QuadPart);
}

// One write per line, so lines from two threads do not mix.
static void Log(const char* fmt, ...) {
	if (!g_log) return;
	char line[1024];
	int head = _snprintf_s(line, sizeof(line), _TRUNCATE, "[%9.3f] ", Now());
	if (head < 0) head = 0;
	va_list args;
	va_start(args, fmt);
	int body = _vsnprintf_s(line + head, sizeof(line) - head - 1, _TRUNCATE, fmt, args);
	va_end(args);
	size_t len = body < 0 ? strlen(line) : size_t(head + body);
	line[len++] = '\n';
	fwrite(line, 1, len, g_log);
	fflush(g_log);
}

// Version 25: the log's clock and the PC's, read one after the other. The log's t is the middle of the two
// readings of Now() round the PC's; "within" is their distance. The PC's time is UTC as unix milliseconds
// (what Python's time.time() gives, times 1000) and the local time.
const double kClockLineSeconds = 10.0;
static double g_lastClockLine = -1e9;
// Version 26: the player's cell for the clock line, for a watcher that follows the player from cell to cell
// (docs/feature-plan.md, F3, "Step 8, the plan", item 2): "cell 000D6FAF interior", "cell 0001A2B3 exterior,
// worldspace 000DA726", or "cell none". Read on the main thread.
static void PlayerCellText(char* buf, size_t size) {
	_snprintf_s(buf, size, _TRUNCATE, "cell none");
	__try {
		char* player = Player();
		char* cell = player ? At<char*>(player, kRefParentCell) : nullptr;
		if (!cell) return;
		if (At<UInt8>(cell, kCellFlags) & kCellInterior)
			_snprintf_s(buf, size, _TRUNCATE, "cell %08X interior", At<UInt32>(cell, kFormRefId));
		else {
			char* world = At<char*>(cell, kCellWorld);
			_snprintf_s(buf, size, _TRUNCATE, "cell %08X exterior, worldspace %08X", At<UInt32>(cell, kFormRefId),
				world ? At<UInt32>(world, kFormRefId) : 0);
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { _snprintf_s(buf, size, _TRUNCATE, "cell unreadable"); }
}
static void LogClock() {
	double a = Now();
	FILETIME ft, local;
	GetSystemTimePreciseAsFileTime(&ft);
	double b = Now();
	ULARGE_INTEGER u;
	u.LowPart = ft.dwLowDateTime;
	u.HighPart = ft.dwHighDateTime;
	double unixMs = double(u.QuadPart - 116444736000000000ULL) / 10000.0;
	SYSTEMTIME st = {};
	FileTimeToLocalFileTime(&ft, &local);
	FileTimeToSystemTime(&local, &st);
	char where[64];
	PlayerCellText(where, sizeof(where));
	Log("clock: t %.4f = unix ms %.1f = PC %04u-%02u-%02u %02u:%02u:%02u.%03u local (read within %.3f ms); the player's %s",
		0.5 * (a + b), unixMs, st.wYear, st.wMonth, st.wDay, st.wHour, st.wMinute, st.wSecond, st.wMilliseconds,
		1000.0 * (b - a), where);
}

static const char* ModuleOf(UInt32 addr, char* buf, size_t size) {
	HMODULE mod = nullptr;
	buf[0] = 0;
	if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT,
		reinterpret_cast<LPCSTR>(addr), &mod) && mod) {
		char path[MAX_PATH];
		if (GetModuleFileNameA(mod, path, MAX_PATH)) {
			const char* slash = strrchr(path, '\\');
			strncpy_s(buf, size, slash ? slash + 1 : path, _TRUNCATE);
		}
	}
	if (!buf[0]) strncpy_s(buf, size, "unknown module", _TRUNCATE);
	return buf;
}

static void TurnAbandon();
static void SquadApply(const char* when);
static void SquadOpenCsv();
static void SquadNoticeFrame(char* player, double t);   // version 24
static bool g_squadOrderOk = false;                  // version 22: Advance's start test (a vtable entry) is the plugin's
static bool g_squadHooksDone = false;                // version 23: the squad hooks were tried (the settings are read before)
static bool g_weighOk = false;                       // version 25: the call at 0x9A10A2 is the plugin's
static bool g_fleeFindOk = false, g_fleeDirectOk = false;   // version 26: the two calls of 0x99EBE0 are the plugin's
static bool g_homeOk = false;                        // version 26: 0x87F920 is as read: the actor's start fields may be read
// version 30 (F10): the ratio test's three calls are the plugin's; they were tried (the settings are read before);
// StartCombat's execute in xNVSE's table is the plugin's; F10's table was read
static bool g_ratioTestOk[kRatioTestSites] = { false, false, false };
static bool g_f10HooksDone = false;
static bool g_startCombatOk = false, g_startCombatTried = false;
static volatile bool g_f10TableOk = false;
static bool g_f10TableTried = false;
// version 34 (F7): every part the rivals need is there (RivalReadyCheck); that check's line was written
static volatile bool g_rivalReady = false;
static bool g_rivalReadyLogged = false;
// version 49: the engine's disable list is as read (looked at each time); bParentedAway is off for the session (faults)
static bool DisableListAsRead();
static bool g_listOff = false;
// version 33: the fire hold's two cost calls (engine.h, "The fire hold"); patched only with [F10] bFireHold, once
static void FireHoldApply(bool mayInstall);
static bool g_costOk[2] = { false, false };
static bool g_fireHoldTried = false;
// version 42: the melee hold's two cost calls and the range's two calls; each pair is patched once, at the first read of
// the settings with its key on after the squad hooks were installed. TacticsApply writes the settings line.
static void TacticsApply();
static bool g_meleeCostOk[kMeleeCostSites] = { false, false }, g_rangeOk[kRangeSites] = { false, false };
static bool g_meleeCostTried = false, g_rangeTried = false;
static bool g_thrownCostOk[kThrownCostSites] = { false, false, false }, g_thrownCostTried = false;   // version 43
static void SightApply();                            // version 28
static void SightOpenCsv();
static void SightFrame(double t);
static bool g_sightHooksDone = false;                // version 28: the sight patches were tried (the settings are read before)
static bool g_sightHookOk = false;                   //   the formula's call at 0x8A152D is the plugin's
static void RumbleApply(bool mayInstall);            // version 31
static bool g_rumbleTried = false;                   //   the entry's patch was tried (only with bOn or bLog)
static bool g_rumbleHookOk = false;                  //   the entry of 0xA255B0 jumps to the plugin
static void DeathFrame(bool valid, UInt32 life);     // version 32: the death rumble, once per camera frame

static void Fault(const char* where, DWORD code) {
	g_faults++;
	if (g_faults <= 5) Log("FAULT %d in %s: exception 0x%08X at frame %u", g_faults, where, code, g_frameNo);
	if (g_faults == 5) {
		g_disabled = true;
		if (g_probeHave && g_probeMode != 2 && g_probeMode != 5) At<float>(kOrbitYaw) = 0.f;   // the view goes back to the body
		TurnAbandon();
		SightApply();      // version 28: the formula's call passes through, the radius object holds the game's value
		RumbleApply(false);   // version 31: every rumble passes unchanged
		Log("DISABLED after five faults: every call now passes through unchanged");
	}
}

static void NotOwnedText(UInt32 mask, char* buf, size_t size) {
	buf[0] = 0;
	for (int i = 0; i < int(sizeof(kNotOwnedNames) / sizeof(kNotOwnedNames[0])); i++) {
		if (!(mask & (1u << i))) continue;
		if (buf[0]) strncat_s(buf, size, ", ", _TRUNCATE);
		strncat_s(buf, size, kNotOwnedNames[i], _TRUNCATE);
	}
}

// ---- CSV: one row per camera frame. A column is (name, printf format, value).
#define CSV_COLUMNS(X) \
	X("frame", "%u", f.n) X("t", "%.4f", f.t) X("dt_raw", "%.5f", f.dtRaw) X("dt", "%.5f", f.dt) \
	X("dt_game", "%.5f", f.s.gameDt) \
	X("third", "%d", f.s.third) X("b64b", "%d", f.s.b64B) X("want_third", "%d", f.s.wantThird) \
	X("scope", "%d", f.s.scope) X("controls", "%d", f.s.controls) X("vats", "%u", f.s.vats) \
	X("dialog", "%d", f.s.dialog) X("vanity", "%d", f.s.vanity) X("pip", "%u", f.s.pip) \
	X("sit_call", "%d", int(f.s.sitCall)) X("sit_proc", "%d", f.s.sitProc) X("knocked", "%d", f.s.knocked) \
	X("life", "%u", f.s.life) X("owned", "%d", f.owned) X("not_owned", "0x%X", f.notOwned) \
	X("proc_ok", "%d", f.s.procOk) X("aim_flag", "%d", f.s.aimFlag) X("sight_node", "%d", f.s.sightNode) \
	X("weapon_out", "%d", f.s.weaponOut) X("want_weapon_out", "%d", f.s.wantWeaponOut) \
	X("drawn_call", "%d", f.s.drawnCall) \
	X("sig_flag", "%d", f.sigFlag) X("sig_node", "%d", f.sigNode) X("sig_fov", "%d", f.sigFov) \
	X("aim_on", "%d", f.aimOn) X("u", "%.4f", f.u) X("a", "%.4f", f.a) X("zoom", "%.3f", f.zoom) \
	X("latch", "%d", f.latch) X("view_w", "%.4f", f.viewW) \
	X("wpn_ref", "0x%08X", f.s.wpnRef) X("wpn_formtype", "%d", f.s.wpnFormType) X("wpn_type", "%d", f.s.wpnType) \
	X("wpn_flags1", "0x%02X", f.s.wpnFlags1) X("wpn_flags2", "0x%08X", f.s.wpnFlags2) \
	X("wpn_sight_fov", "%.3f", f.s.wpnSightFov) X("wpn_class", "%d", f.cls) \
	X("have_fov", "%d", f.haveFov) X("fov_engine", "%.4f", f.fovEngine) X("fov_out", "%.4f", f.fovOut) \
	X("fov_scene_end", "%.4f", f.fovSceneEnd) X("fov_p670", "%.4f", f.s.p670) X("fov_p674", "%.4f", f.s.p674) \
	X("fov_base", "%.4f", f.s.baseFov) \
	X("fov_sites_world", "0x%04X", f.sitesWorld) X("fov_sites_diff", "0x%04X", f.sitesDiff) \
	X("fov_sites_replaced", "0x%04X", f.sitesReplaced) X("fov_diff_value", "%.4f", f.diffValue) \
	X("have_cam", "%d", f.haveCam) X("cam_x", "%.3f", f.cam[0]) X("cam_y", "%.3f", f.cam[1]) \
	X("cam_z", "%.3f", f.cam[2]) \
	X("r0", "%.5f", f.rot[0]) X("r1", "%.5f", f.rot[1]) X("r2", "%.5f", f.rot[2]) X("r3", "%.5f", f.rot[3]) \
	X("r4", "%.5f", f.rot[4]) X("r5", "%.5f", f.rot[5]) X("r6", "%.5f", f.rot[6]) X("r7", "%.5f", f.rot[7]) \
	X("r8", "%.5f", f.rot[8]) \
	X("b_dd4", "%.3f", f.bDD4) X("b_head", "%.3f", f.bHead) X("advance", "%.3f", f.advance) \
	X("out_x", "%.3f", f.out[0]) X("out_y", "%.3f", f.out[1]) X("out_z", "%.3f", f.out[2]) \
	X("pos_x", "%.3f", f.s.pos[0]) X("pos_y", "%.3f", f.s.pos[1]) X("pos_z", "%.3f", f.s.pos[2]) \
	X("heading", "%.5f", f.s.heading) \
	X("d58_x", "%.3f", f.s.cam3[0]) X("d58_y", "%.3f", f.s.cam3[1]) X("d58_z", "%.3f", f.s.cam3[2]) \
	X("dd4_x", "%.3f", f.s.cam1[0]) X("dd4_y", "%.3f", f.s.cam1[1]) X("dd4_z", "%.3f", f.s.cam1[2]) \
	X("de0_x", "%.3f", f.s.camPos[0]) X("de0_y", "%.3f", f.s.camPos[1]) X("de0_z", "%.3f", f.s.camPos[2]) \
	X("head_x", "%.3f", f.head[0]) X("head_y", "%.3f", f.head[1]) X("head_z", "%.3f", f.head[2]) \
	X("chase", "%.3f", f.s.chase) X("gs_pos_x", "%.3f", f.s.gsPosX) X("gs_pos_z", "%.3f", f.s.gsPosZ) \
	X("gs_wheel_min", "%.3f", f.s.gsWheelMin) X("gs_wheel_max", "%.3f", f.s.gsWheelMax) \
	X("gs_force_default", "%.3f", f.s.gsForceDefault) X("gs_chase_max", "%.3f", f.s.gsChaseMax) \
	X("probe_write", "%d", f.probeWrite) X("rest_writes", "%d", f.restWrites) \
	X("mv_calls", "%d", f.mv.moverCalls) X("mv_in", "0x%04X", f.mv.wordIn) X("mv_out", "0x%04X", f.mv.wordOut) \
	X("mv_held", "0x%04X", f.mv.wordHeld) X("mv_w", "%.3f", f.mv.w) X("mv_v", "%.3f", f.mv.v) \
	X("mv_state", "%d", f.mv.state) X("mv_base", "%.3f", f.mv.runBase) \
	X("spd_walk", "%.3f", f.mv.spdWalk) X("spd_run", "%.3f", f.mv.spdRun) X("spd_bits", "%u", f.mv.spdBits) \
	X("calc_walk", "%d", f.mv.calcWalk) X("calc_run", "%d", f.mv.calcRun) \
	X("anim_mult", "%.4f", f.mv.animMult) X("anim_mult_1st", "%.4f", f.mv.animMult1st) \
	X("pick_calls", "%d", f.mv.pickCalls) X("pick_sites", "0x%03X", f.mv.pickSites) \
	X("spd_reads", "%d", f.mv.speedReads) X("spd_read", "%.3f", f.mv.speedRead) \
	X("orbit_yaw", "%.5f", f.mv.orbitYaw) X("orbit_pitch", "%.5f", f.mv.orbitPitch) \
	X("view_yaw", "%.5f", f.mv.viewYaw) X("view_pitch", "%.5f", f.mv.viewPitch) \
	X("body_yaw", "%.5f", f.mv.bodyYaw) X("seat_rot", "%.5f", f.mv.seatRot) \
	X("cc_vx", "%.4f", f.mv.ccV[0]) X("cc_vy", "%.4f", f.mv.ccV[1]) X("cc_vz", "%.4f", f.mv.ccV[2]) \
	X("cc_state", "%d", f.mv.ccState) X("off_player", "%d", f.mv.offPlayer) X("off_npc", "%d", f.mv.offNpc) \
	X("off_other", "%d", f.mv.offOther) \
	X("npc_ref", "0x%08X", f.mv.npcRef) X("npc_word", "0x%04X", f.mv.npcWord) \
	X("npc_pick", "%d", f.mv.npcPick) X("npc_pick_sites", "0x%03X", f.mv.npcPickSites) \
	X("npc_reads", "%d", f.mv.npcReads) \
	X("npc_spd_read", "%.3f", f.mv.npcSpeedRead) X("npc_anim_mult", "%.4f", f.mv.npcAnimMult) \
	X("npc_spd_walk", "%.3f", f.mv.npcSpdWalk) X("npc_spd_run", "%.3f", f.mv.npcSpdRun) \
	X("npc_x", "%.3f", f.mv.npcPos[0]) X("npc_y", "%.3f", f.mv.npcPos[1]) X("npc_z", "%.3f", f.mv.npcPos[2]) \
	X("pt_mode", "%d", f.mv.probeMode) X("pt_offset", "%.5f", f.mv.probeOffset) X("pt_back", "%d", f.mv.probeBack) \
	X("mv_agi", "%.2f", f.mv.agility) X("mv_agi_acc", "%.4f", f.mv.agilityAccel) \
	X("cam_side", "%.3f", f.camSide) X("swap_key", "%d", f.swapKeyDown) X("console", "%d", f.console) \
	X("pa_scale", "%.4f", f.s.scale) X("pa_on", "%d", f.large) X("aim_dist", "%.3f", f.aimDist) \
	X("side_seen", "%.3f", f.sideSeen) X("gs_shot_max", "%.3f", f.s.gsShotMax) \
	X("d30_x", "%.3f", f.s.aimPt[0]) X("d30_y", "%.3f", f.s.aimPt[1]) X("d30_z", "%.3f", f.s.aimPt[2]) \
	X("turn_mode", "%d", f.mv.turnMode) X("turn_want", "%.5f", f.mv.turnWant) X("turn_hold", "%.3f", f.mv.turnHold) \
	X("turn_act", "%d", f.s.animAction) X("turn_back", "%d", f.mv.turnBack) X("turn_look", "%d", f.mv.turnLook) \
	X("turn_moved", "%.5f", f.mv.turnMoved) \
	X("cam_height", "%.3f", f.camHeight) X("raise_p", "%.4f", f.raiseP) X("sneak_walk", "%d", f.sneakWalk) \
	X("dyn_on", "%d", f.dynOn) X("dyn_drawn", "%.4f", f.dynDrawn) X("dyn_sneak", "%.4f", f.dynSneak) \
	X("dyn_sprint", "%.4f", f.dynSprint) X("dyn_fwd", "%.4f", f.dynFwd) X("dyn_right", "%.4f", f.dynRight) \
	X("dyn_side", "%.3f", f.dynSide) X("dyn_height", "%.3f", f.dynHeight) X("dyn_dist", "%.3f", f.dynDist) \
	X("dyn_fov", "%.3f", f.dynFov) X("dyn_trail", "%.3f", f.dynTrail) X("cam_dist", "%.3f", f.camDist) \
	X("turn_getup", "%.5f", f.getUp) X("dist_held", "%d", f.distHeld) \
	X("aim_cls", "%d", f.aimCls) X("sneak_q", "%.4f", f.sneakQ) X("aim_height", "%.3f", f.aimHeight) \
	X("pad", "%d", f.mv.pad) X("stick_x", "%.2f", f.mv.stickX) X("stick_y", "%.2f", f.mv.stickY)

static void CsvHeader() {
	const char* sep = "";
#define X(name, fmt, value) fprintf(g_csv, "%s%s", sep, name); sep = ",";
	CSV_COLUMNS(X)
#undef X
	fputc('\n', g_csv);
}

static void CsvRow(const Frame& f) {
	const char* sep = "";
#define X(name, fmt, value) fprintf(g_csv, "%s" fmt, sep, value); sep = ",";
	CSV_COLUMNS(X)
#undef X
	fputc('\n', g_csv);
}

// ---- settings
// version 37: the guard at Set3D (set3d_guard.h); its site is patched in InstallHooks, after the first read
static bool g_set3dGuardTried = false, g_set3dGuardPatched = false;
static void GuardLine(const char* line) { Log("%s", line); }

static void LogSettings(const cfg::Settings& s) {
	Log("settings: camera %d (FOV %.2f side %.2f height %.2f distance %.2f switch %.3f s), aim %d (in %.3f s "
		"out %.3f s distance %.2f zoom pistol %.3f rifle %.3f signal %d eye %d), log %d probe FOV %d probe write %d",
		s.camEnable, s.restFov, s.restSide, s.restHeight, s.restDistance, s.switchFovTime, s.aimEnable, s.inTime,
		s.outTime, s.aimDistance, s.zoomPistol, s.zoomRifle, s.signal, s.eyeSource, s.log, s.probeFov, s.probeWrite);
	Log("settings: move %d (%s, walk %.1f, run %.1f units/s, weapon penalty %d), log move %d", s.moveEnable,
		s.moveActors ? "every person" : "the player only", s.walkSpeed, s.runSpeed, s.weaponPenalty, s.logMove);
	Log("settings: weight %d (rise %.0f, to sprint %.0f then %.0f units/s2, stop %.3f s, fall %.0f units/s2, stop ends "
		"under %.0f units/s, gait switch start %.0f stop %.0f, aim move pistol %.2f rifle %.2f)", s.weightEnable,
		s.weight.accel, s.weight.accelSprintLow, s.weight.accelSprintHigh, s.weight.stopTime, s.weight.decel,
		s.weight.stopEndSpeed, s.weight.gaitSwitchStart, s.weight.gaitSwitchStop, s.aimMovePistol, s.aimMoveRifle);
	Log("settings: fall while aiming %.0f units/s2; probe turn %d (%.1f degrees, %.1f degrees/s)", s.weight.decelAim,
		s.probeTurn, s.probeTurnDeg, s.probeTurnRate);
	Log("settings: agility %d (run %.4f, walk %.4f, start and stop %.4f per point); shoulder swap key %d, %.3f s",
		s.agilityEnable, s.agility.runPerPoint, s.agility.walkPerPoint, s.agility.accelPerPoint, s.swapKey, s.swapTime);
	Log("settings: power armor %d (from scale %.3f: aim side %.2f, aim distance %.2f)%s", s.paEnable, s.paMinScale,
		s.paAimSide, s.paAimDistance, s.paEnable && !(s.camEnable && s.aimEnable) ? "; it needs [Camera] and [Aim]" : "");
	Log("settings: shot limit %.2f degrees (fAutoAimMaxDegrees3rdPerson)%s", s.shotMaxDegrees,
		s.camEnable ? "" : "; not written while [Camera] is off");
	Log("settings: sneak walk at aim: height +%.2f (up in %.3f s, down in %.3f s)%s", s.sneakWalkRaise,
		s.sneakWalkInTime, s.sneakWalkOutTime,
		s.aimPistol.walkRaise <= 0.f && s.aimRifle.walkRaise <= 0.f ? "; off"
			: !(s.camEnable && s.aimEnable) ? "; it needs [Camera] and [Aim]" : "");
	Log("settings: aim side %.2f (rest side %.2f)", s.aimSide, s.restSide);
	Log("settings: aim height %.2f (rest height %.2f)", s.aimHeight, s.restHeight);
	// version 19: the values that act, after a missing key took fHeight's or fSneakWalkRaise's
	Log("settings: aim height by class: pistol %.2f standing, %.2f sneaking, +%.2f in the sneak walk; rifle %.2f "
		"standing, %.2f sneaking, +%.2f in the sneak walk; between standing and sneaking in %.3f s", s.aimPistol.stand,
		s.aimPistol.sneak, s.aimPistol.walkRaise, s.aimRifle.stand, s.aimRifle.sneak, s.aimRifle.walkRaise,
		s.sneakHeightTime);
	const cam::DynCfg& d = s.dyn;
	Log("settings: dynamic camera %d (strength %.2f; side, height, distance, FOV and time: drawn %.1f %.1f %.1f %.1f "
		"%.2f s, sneak %.1f %.1f %.1f %.1f %.2f s, sprint %.1f %.1f %.1f %.1f %.2f s from %.2f to %.2f of the run speed; "
		"trail forward %.1f, backward %.1f, side %.1f, FOV %.1f in %.2f s, limits side %.1f, in %.1f, out %.1f, FOV %.1f)%s",
		s.dynEnable, d.strength, d.drawn.side, d.drawn.height, d.drawn.distance, d.drawn.fov, d.drawn.time, d.sneak.side,
		d.sneak.height, d.sneak.distance, d.sneak.fov, d.sneak.time, d.sprint.side, d.sprint.height, d.sprint.distance,
		d.sprint.fov, d.sprint.time, d.sprintFrom, d.sprintFull, d.trailForward, d.trailBackward, d.trailSide, d.trailFov,
		d.trailTime, d.maxSide, d.maxIn, d.maxOut, d.maxFov, s.dynEnable && !s.camEnable ? "; it needs [Camera]" : "");
	Log("settings: turn %d (%s; tau at run speed %.3f s, standing %.3f s; to the view in %.3f s; reverse from %.0f "
		"degrees; attack hold %.2f s)%s", s.turnEnable,
		s.turnStates ? "every third-person state" : "only with a weapon out and not sneaking", s.turn.tauRun,
		s.turn.tauStand, s.turn.aimTurnTime, s.turn.pivotAngle, s.turn.attackHold,
		s.turnEnable && s.probeTurn ? "; it does nothing while [Debug] iProbeTurn is set" : "");
	Log("settings: at a getting up the view %s (bGetUpKeepsView %d)", s.turnGetUp ? "stays and the body takes the "
		"engine's turn" : "turns with the body, as the engine made it", s.turnGetUp);
	Log("settings: on the pad the turn takes %s (bStick %d)%s", s.turnStick ? "the stick's angle, and the engine moves "
		"the character by the word" : "the word's direction bit, and the engine moves the character along the stick, as "
		"in version 19", s.turnStick, s.turnStick && !g_padOk ? "; the stick cannot be read here, so the pad word's own "
		"direction is taken" : "");
	if (s.agilityEnable && !g_agilityOk)
		Log("note: [Agility] bEnable is set, but the game's Agility function was not as expected at load; the layer stays off");
	if (s.turnEnable && !g_turnByOk)
		Log("note: [Turn] bEnable is set, but the engine's turn by an angle is not patched; the layer stays off");
	if (s.turnEnable && !g_talkOk)
		Log("note: [Turn] bEnable is set, but the player's talk call is not patched; the layer stays off");
	if (s.turnEnable && !g_seatOk)
		Log("note: [Turn] is on without the seat's call: a seat taken with the body turned shows one frame of the view "
			"along the body");
	if (s.agilityEnable && !s.moveEnable && !s.weightEnable)
		Log("note: [Agility] changes the speeds only with [Move] on and the start and stop only with [Weight] on");
	if (s.aimEnable && !s.camEnable) Log("note: [Aim] bEnable needs [Camera] bEnable; the aim camera stays off");
	if (s.logMove && !s.log) Log("note: [Debug] bLogMove needs bLog for the frame log; the speed formula lines are written");
	Log("settings: squad %d (the engine picks group strategies), flank's start test %d, ambush's start test %d, squad "
		"log %d (a row per member every %.2f s), flank before advance %d", s.squadEnable, s.squadFlank, s.squadAmbush,
		s.squadLog, s.squadLogInterval, s.squadFlankFirst);
	if ((s.squadFlank || s.squadAmbush) && !s.squadEnable)
		Log("note: [Squad] bFlank and bAmbush act only while the engine picks strategies ([Squad] bEnable = 1)");
	if (s.squadFlankFirst && !(s.squadEnable && s.squadFlank))
		Log("note: [Squad] bFlankFirst acts only with bEnable = 1 and bFlank = 1 (without them no flank starts)");
	Log("settings: weigh on sight %d, men who fled stay weighed %d (for %.1f s after they were last seen fleeing)",
		s.squadWeighOnSight, s.squadFledRemember, s.squadFledMemory);
	// version 26
	Log("settings: flight home %d (his start, at least %.0f units from his target and at most %.0f from him), home first "
		"under %.2f of his threshold (0: off), rally %d (within %.0f units, %.1f s without a hit, for %.1f s, at most %d "
		"within fFledMemory)", s.squadFleeHome, s.homeMinFromTarget, s.homeMaxDistance, s.squadHelpless, s.squadRally,
		s.rallyArrive, s.rallyQuiet, s.rallyTime, s.rallyMax);
	// version 27
	Log("settings: a flight with no place fights on %d (FindCombatLocation, type 12)", s.squadNoPlaceFight);
	// the first read of the settings comes before the hooks are installed; the hooks' own lines tell a failure then
	if (g_squadHooksDone) {
		if (s.squadNoPlaceFight && !g_fleeFindOk)
			Log("note: [Squad] bNoPlaceFight acts through the flight place's call in FindCombatLocation, which is not the "
				"plugin's");
		bool home = s.squadFleeHome || s.squadHelpless > 0.f;
		if ((home || s.squadRally) && !g_fleeFindOk && !g_fleeDirectOk)
			Log("note: [Squad] bFleeHome, fHelpless and bRally act through the flight place's calls, and neither is the "
				"plugin's");
		if (home && !g_homeOk) Log("note: [Squad] bFleeHome and fHelpless are set, but the actor's start is not read");
		if (s.squadRally && !g_weighOk) Log("note: [Squad] bRally acts through the ratio gate's call, which is not the plugin's");
	}
	Log("settings: flank notice %d (Perception %d, Survival %d or Intelligence %d; at most one per %.1f s): \"%s\"",
		s.noticeEnable, s.noticePerception, s.noticeSurvival, s.noticeIntelligence, s.noticeCooldown, s.noticeText);
	if (s.noticeEnable && !s.squadEnable)
		Log("note: [Squad] bFlankNotice tells of flanks, and without bEnable = 1 and bFlank = 1 the engine starts none by "
			"itself (only the console's ForceGroupStrategy does)");
	// the first read of the settings comes before the hooks are installed; the hooks' own lines tell a failure then
	if (s.squadFlankFirst && g_squadHooksDone && !g_squadOrderOk)
		Log("note: [Squad] bFlankFirst is set, but Advance's start test is not the plugin's; the engine's order stays");
	// version 28
	const sight::Cfg& v = s.sight;
	char range[48];
	if (v.maxRange > 0.f) _snprintf_s(range, sizeof(range), _TRUNCATE, "up to %.0f units", v.maxRange);
	else _snprintf_s(range, sizeof(range), _TRUNCATE, "no distance limit");
	Log("settings: sight %d (a seen target, the looker outdoors%s: the formula's distance divided by k; k %.2f at light %d "
		"or less, %.2f at light %d or more, a straight line between; %s; a sneaking target %s; the player's own look %s), "
		"sight log %d (every row with the player; between NPCs one row in %d)", v.on, v.interiors ? " or indoors" : "",
		v.nightMult, v.lightNight, v.dayMult, v.lightDay, range, v.sneaking ? "too" : "not",
		v.playerLooks ? "too" : "not", v.log, v.logEvery);
	if ((v.on || v.log) && g_sightHooksDone && !g_sightHookOk)
		Log("note: [Sight] is set, but the sight formula's call is not the plugin's; [Sight] does nothing");
	// version 30
	const cfg::Settings::F10Set& f = s.f10;
	Log("settings: script fight %d (a fight StartCombat starts is left to the game until the first hit that damages the man)",
		s.scriptFight);
	Log("settings: F10 %d, F10 log %d (a verdict per man every %.2f s, used for %.1f s; an enemy counts from detection level "
		"%d and for %.0f s after; melee reach %.0f units; a reposition at most %.0f units away, one per %.0f s)", f.on, f.log,
		f.interval, f.fresh, f.knownLevel, f.memory, f.meleeReach, f.repositionMax, f.repositionWait);
	Log("settings: F10 values: error %.2f; judgement per point of Perception %.3f, Intelligence %.3f, per level %.3f; reach "
		"floor %.2f, a remembered enemy %.2f; an ally whole within %.0f units, nothing beyond %.0f; nerve by confidence %.2f "
		"%.2f %.2f %.2f %.2f, hurt %.2f, spread %.2f, regain %.2f", f.c.errorMax, f.c.judgePerception, f.c.judgeIntelligence,
		f.c.judgeLevel, f.c.reachFloor, f.c.rememberWeight, f.c.allyNear, f.c.allyFar, f.c.conf[0], f.c.conf[1], f.c.conf[2],
		f.c.conf[3], f.c.conf[4], f.c.hurt, f.c.nerveSpread, f.c.regain);
	// version 33
	Log("settings: F10 wishes (version 33): iKnownValue %d (his own target known at the group's detection value %d or "
		"more; 0 off), fNerveScale %.2f, fOwnHealth %.2f, bFledHolds %d, bFireHold %d (fFireHoldTime %.1f s times 0.5 + J, "
		"fFireHoldNear %.0f units, fFireHoldCost %.1f)", f.knownValue, f.knownValue, f.c.nerveScale, f.c.ownHealth,
		f.c.fledHolds, f.fireHold, f.fireHoldTime, f.fireHoldNear, f.fireHoldCost);
	// version 39; version 40: the weak man's escape's values in the place of version 39's escape
	Log("settings: F10 no flight (version 40): bNoGiveWay %d (a full-mode man of confidence 1 to 3 %s), sGiveWayKinds \"%s\"; "
		"the weak man's escape: iEscapeGroup %d, fEscapeLosses %.2f, fEscapeChance %.2f, fEscapeGap %.0f s, fEscapeTime %.0f s, "
		"fEscapeAway %.0f units, fEscapeRun %.0f units, fEscapeTry %.0f s; iEscapeStay %d (the man who stays out: %s); "
		"fCornerNear %.0f units (%s)",
		f.noGiveWay, f.noGiveWay ? "never gives way on the odds; only a rival's escape" :
		"gives way on the odds, as in version 38", f.giveWayKinds, f.esc.group, f.esc.losses, f.esc.chance, f.esc.gap, f.esc.time,
		f.esc.away, f.esc.run, f.esc.tryTime, f.esc.stay, f.esc.stay == 0 ? "the escape's places, as the second build" :
		f.esc.stay == 1 ? "where he stands when far or after three away points" :
		"his home, else where he stands, when far or after three away points", f.esc.cornerNear,
		f.esc.cornerNear > 0.f ? "where he would stand nearer to the player, he is cornered and fights" : "off");
	if (f.fireHold && g_fireHoldTried && !(g_costOk[0] && g_costOk[1]))
		Log("note: [F10] bFireHold is set, but %s; the hold acts only through the calls that are", !g_costOk[0] && !g_costOk[1] ?
			"neither cost call is the plugin's" : !g_costOk[0] ? "the plain ranged attack's cost call is not the plugin's" :
			"the move with fire's cost call is not the plugin's");
	// the first read of the settings comes before the hooks are installed; the hooks' own lines tell a failure then
	if (g_f10HooksDone && (f.on || f.log)) {
		int ours = 0;
		for (bool ok : g_ratioTestOk) ours += ok ? 1 : 0;
		if (ours < kRatioTestSites)
			Log("note: [F10] is set, but only %d of the ratio test's %d calls are the plugin's; at the others the engine's "
				"answer stands", ours, kRatioTestSites);
		if (f.on && !g_fleeFindOk)
			Log("note: [F10] bOn: a reposition acts through the flight place's call in FindCombatLocation, which is not the "
				"plugin's; no reposition starts");
		if (g_f10TableTried && !g_f10TableOk) Log("note: [F10] is set, but its table was not read; F10 judges no one");
	}
	if (s.scriptFight && g_startCombatTried && !g_startCombatOk)
		Log("note: [Squad] bScriptFight is set, but StartCombat's execute is not the plugin's; it does nothing");
	// version 31
	const rumble::Cfg& r = s.rumble;
	Log("settings: rumble %d, rumble log %d (each strength times the kind's key, at most 1; 0 drops the call): struck %.2f, "
		"pain %.2f, block %.2f, shake %.2f, melee hit %.2f, hit blocked %.2f, lock pick %.2f, fire %.2f, script %.2f, other "
		"%.2f; death %.2f for %d ms", r.on, r.log, r.k[rumble::kStruck], r.k[rumble::kPain], r.k[rumble::kBlock],
		r.k[rumble::kShake], r.k[rumble::kMeleeHit], r.k[rumble::kHitBlocked], r.k[rumble::kLockpick], r.k[rumble::kFire],
		r.k[rumble::kScript], r.k[rumble::kOther], rumble::DeathStrength(r.death), rumble::DeathMs(r.deathTime));
	// version 34
	const rival::Cfg& v7 = s.rival;
	Log("settings: rival %d, rival log %d (at most %d; the last stand from rank %d; due %.2f to %.2f game days after the "
		"escape, again after %.2f, forgotten %.0f days after; %.2f days between two returns; territory %.0f; a candidate "
		"watched %.0f s; quiet after %.0f s; away beyond %.0f out of view, beyond %.0f, or in another space; out of view from "
		"%.0f degrees; the point %.0f to %.0f units; clear within %.0f; escorts %d %d %d; the party's order %.0f s; approach "
		"%d, engage within %.0f, the line within %.0f; lost after %.0f s or beyond %.0f; escape message %d, messages %.1f s; "
		"a man with an enable parent can be one %d; debug: due after %.0f real s, make %d)", v7.on, v7.log, v7.max, v7.rankMax,
		v7.returnDaysMin, v7.returnDaysMax, v7.retryDays, v7.forgetDays, v7.gapDays, v7.territory, v7.candidateTime,
		v7.awayQuiet, v7.awayNear, v7.awayFar, v7.viewAngle, v7.spawnMin, v7.spawnMax, v7.clearRadius, v7.escorts[0],
		v7.escorts[1], v7.escorts[2], v7.partyOrder, v7.approach, v7.engage, v7.taunt, v7.lostTime, v7.lostDistance,
		v7.noteEscape, v7.messageSeconds, v7.parented, v7.debugReturnSeconds, v7.debugMake);
	// version 47
	Log("settings: rival (version 47): on sight %d (%s); escorts of a faction's band %d %d %d", v7.onSight, v7.onSight ?
		"only a man who would attack the player on sight becomes a rival" : "not asked; the bands beyond the six gangs' have "
		"no rivals", v7.escortsFaction[0], v7.escortsFaction[1], v7.escortsFaction[2]);
	// version 49
	Log("settings: rival (version 49): bParentedAway %d (the engine's disable list, 0x%08X, is %s; %s), bParentWorld %d (%s)",
		v7.parentedAway, kDisableListAdd, DisableListAsRead() ? "as read" : "NOT as read", !v7.parentedAway ?
		"the original of a man with an enable parent stays in the world" : g_listOff ? "OFF after three faults" :
		!DisableListAsRead() ? "it does nothing" : "the original of a man with an enable parent is put away and held away",
		v7.parentWorld, v7.parentWorld ? "a rival returns also in a parent of his worldspace" : "a rival returns in his own "
		"worldspace only");
	if (v7.parentedAway && !v7.parented) Log("note: [Rival] bParentedAway is set, but bParented is not; it does nothing");
	if (v7.on && g_rivalReadyLogged && !g_rivalReady) Log("note: [Rival] bOn is set, but the part is OFF (its line above says why)");
	if (v7.on && !s.f10.on) Log("note: [Rival] bOn is set, but [F10] bOn is not; no man becomes a candidate");
	// version 36
	Log("settings: probe load watch %d (sForm \"%s\", sAddr1 \"%s\", sAddr2 \"%s\"; armed at each load's start, the records in "
		"NVCombat_probe.log)", s.probe.loadWatch, s.probe.form, s.probe.addr1, s.probe.addr2);
	// version 37
	Log("settings: set3d guard %d (iSet3DGuardLog %d; the call at 0x%08X %s)", s.fix.set3dGuard, s.fix.set3dGuardLog,
		guard::kSite, !g_set3dGuardTried ? "is patched after this first read" : !g_set3dGuardPatched ? "is NOT patched (its site "
		"line says why)" : s.fix.set3dGuard ? "is patched: a plain node is skipped" : "is patched: every call goes on to the "
		"old target, as in version 36");
}

static void OpenCsv() {
	if (g_csv) return;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sNVCombat_frames.csv", g_dir);
	g_csv = _fsopen(path, "w", _SH_DENYNO);   // shared, so the file can be read while the game runs
	if (!g_csv) { Log("cannot open %s", path); return; }
	setvbuf(g_csv, nullptr, _IOFBF, 1 << 16);
	CsvHeader();
	Log("frame log: %s", path);
}

static void GiveWayResolve(const char* when);   // version 39: [F10] sGiveWayKinds as the table's kind indexes

// ---- version 51: the sliders on the pause menu's Tweaks page
static void LogMenu(const char* when) {
	const cfg::Menu& m = g_menu;
	char text[256] = "";
	for (int i = 0; i < cfg::kMenuValues; i++) {
		size_t n = strlen(text);
		if (m.have[i]) _snprintf_s(text + n, sizeof(text) - n, _TRUNCATE, " %s %.2f", cfg::kMenuKeys[i].key, m.v[i]);
		else _snprintf_s(text + n, sizeof(text) - n, _TRUNCATE, " %s missing", cfg::kMenuKeys[i].key);
	}
	Log("settings: menu sliders %d (%s):%s; %s", m.on, when, text, m.on ? "they take the place of NVCombat.ini's keys" :
		"off, NVCombat.ini's keys are used");
	if (m.on) Log("settings: with the sliders: FOV %.2f side %.2f height %.2f distance %.2f, zoom pistol %.3f rifle %.3f, "
		"dynamic strength %.2f, drawn distance %.2f, first-person FOV %.2f (0: the engine's)", g_set.restFov, g_set.restSide,
		g_set.restHeight, g_set.restDistance, g_set.zoomPistol, g_set.zoomRifle, g_set.dyn.strength,
		g_set.dyn.drawn.distance, g_set.firstFov);
}

// Reads the menu's file when its write time changed. True when a value of the sliders differs. A file that is missing
// is a game without lStewieAl's Tweaks: no sliders.
static bool ReadMenu() {
	WIN32_FILE_ATTRIBUTE_DATA data;
	cfg::Menu fresh;
	if (GetFileAttributesExA(g_menuPath, GetFileExInfoStandard, &data)) {
		if (g_menuSeen && CompareFileTime(&data.ftLastWriteTime, &g_menuTime) == 0) return false;
		FILE* file = _fsopen(g_menuPath, "rb", _SH_DENYNO);
		if (!file) return false;
		size_t size = data.nFileSizeHigh || data.nFileSizeLow > 0x1000000 ? 0 : data.nFileSizeLow;
		char* text = size ? static_cast<char*>(malloc(size)) : nullptr;
		size_t len = text ? fread(text, 1, size, file) : 0;
		fclose(file);
		if (!len) { free(text); return false; }   // caught while it is written: read again at the next check
		static cfg::Ini ini;
		fresh = cfg::LoadMenu(text, len, ini);
		free(text);
		g_menuTime = data.ftLastWriteTime;
		g_menuSeen = true;
	}
	else g_menuSeen = false;
	if (!cfg::MenuDiffers(fresh, g_menu)) return false;
	g_menu = fresh;
	return true;
}

// After all plugins loaded (lStewieAl's Tweaks has written its own file by then): the keys the file lacks.
static void SeedMenu() {
	if (!g_menuSeen) { Log("menu sliders: no %s, so there is no page for them", g_menuPath); return; }
	int wrote = 0;
	bool failed = false;
	auto put = [&](const char* key, const char* value) {
		if (WritePrivateProfileStringA(cfg::kMenuSection, key, value, g_menuPath)) wrote++;
		else failed = true;
	};
	if (!g_menu.haveOn) put("bEnable", " 0");
	for (int i = 0; i < cfg::kMenuValues; i++) {
		if (g_menu.have[i]) continue;
		char value[32];
		_snprintf_s(value, sizeof(value), _TRUNCATE, " %.6f", cfg::MenuStart(g_fileSet, i, Setting(kGS_DefaultWorldFOV)));
		put(cfg::kMenuKeys[i].key, value);
	}
	if (failed) Log("note: menu sliders: %s cannot be written (error %lu); the page shows 0 for a key that is missing",
		g_menuPath, GetLastError());
	if (wrote) Log("menu sliders: %d missing keys written into [%s] of %s", wrote, cfg::kMenuSection, g_menuPath);
}

// Reads the INI when its write time changed. A file that is missing gives the built-in values, with both
// layers off. A file caught half written (no section in it) is read again at the next check.
static void CheckSettings() {
	bool menuNew = ReadMenu();   // version 51
	WIN32_FILE_ATTRIBUTE_DATA data;
	if (!GetFileAttributesExA(g_iniPath, GetFileExInfoStandard, &data)) {
		if (!g_iniMissingLogged) {
			g_iniMissingLogged = true;
			if (cfg::MoveDiffers(g_set, cfg::Settings())) g_speedDirty = true;
			g_set = cfg::Settings();
			InterlockedExchange(&guard::g_guard.logMax, g_set.fix.set3dGuardLog);   // version 37: the built-in values
			InterlockedExchange(&guard::g_guard.on, g_set.fix.set3dGuard ? 1 : 0);
			Log("no settings file at %s: camera, aim and movement stay off", g_iniPath);
		}
		return;
	}
	if (g_iniSeen && CompareFileTime(&data.ftLastWriteTime, &g_iniTime) == 0) {
		if (menuNew) {   // version 51: only the camera's values can differ, which are read from g_set in every frame
			g_set = cfg::WithMenu(g_fileSet, g_menu);
			LogMenu("the menu's file changed");
		}
		return;
	}
	FILE* file = _fsopen(g_iniPath, "rb", _SH_DENYNO);
	if (!file) return;
	size_t len = fread(g_iniText, 1, sizeof(g_iniText), file);
	fclose(file);
	if (len == sizeof(g_iniText))
		Log("note: the settings file is %u bytes or longer; what comes after that is not read", unsigned(len));
	cfg::Ini& ini = g_ini;
	if (!ini.Parse(g_iniText, len)) return;
	bool first = !g_iniSeen;
	g_iniSeen = true;
	g_iniMissingLogged = false;
	g_iniTime = data.ftLastWriteTime;
	g_fileSet = cfg::Load(ini);
	cfg::Settings fresh = cfg::WithMenu(g_fileSet, g_menu);   // version 51
	// The engine keeps each actor's walk and run speed until something clears them. After a change of the
	// [Move] values the player's are cleared at the next camera frame; other people follow when the engine
	// calculates theirs again (a load does it for everyone).
	if (cfg::MoveDiffers(fresh, g_set)) g_speedDirty = true;
	g_set = fresh;
	// version 37: the guard reads these two on whatever thread runs Set3D
	InterlockedExchange(&guard::g_guard.logMax, g_set.fix.set3dGuardLog);
	InterlockedExchange(&guard::g_guard.on, g_set.fix.set3dGuard ? 1 : 0);
	LogSettings(g_set);
	if (g_menuSeen) LogMenu("the settings were read");   // version 51
	GiveWayResolve("the settings were read");   // version 39
	char notes[512];
	if (cfg::DesignNotes(ini, notes, sizeof(notes))) Log("note: %s", notes);
	// a change of iProbeWrite while the game runs asks for one write; the value at start asks for nothing
	if (!first && g_set.probeWrite != g_lastProbeWrite && g_set.probeWrite != 0) g_probeWritePending = g_set.probeWrite;
	g_lastProbeWrite = g_set.probeWrite;
	// the same for iProbeSwap: a change to another number than 0 swaps the shoulder once
	if (!first && g_set.probeSwap != g_lastProbeSwap && g_set.probeSwap != 0) g_swapPending = true;
	g_lastProbeSwap = g_set.probeSwap;
	if (g_set.log) OpenCsv();
	if (g_set.squadLog || g_set.f10.log) SquadOpenCsv();   // version 30: [F10] bLog writes the squad CSV too
	if (g_set.sight.log) SightOpenCsv();   // version 28
	SquadApply("the settings were read");
	SightApply();
	RumbleApply(true);   // version 31: the entry is patched at the first read with bOn or bLog
	FireHoldApply(true); // version 33: the cost calls are patched at the first read with bFireHold after the hooks' load
	TacticsApply();      // version 42
}

// ---- reading the game
static void ReadSnap(char* player, Snap& s, bool probe) {
	s.third = At<UInt8>(player, kPcThird) != 0;
	s.b64B = At<UInt8>(player, kPc64B);
	s.wantThird = At<UInt8>(player, kPcWantThird) != 0;
	s.scope = At<UInt8>(player, kPcScope) != 0;
	s.controls = At<UInt8>(player, kPcControls);
	s.vats = At<UInt32>(kVatsMode);
	s.dialog = At<UInt8>(kMenuVisible + kMenuDialog) != 0;
	s.vanity = At<UInt8>(kVanityFlag) != 0;
	char* im = At<char*>(kInterfaceManagerPtr);
	s.pip = im ? At<UInt32>(im, kPipBoyMode) : 0;
	if (s.pip > 10) s.pip = 0;
	s.life = At<UInt32>(player, kActorLifeState);

	s.vtblOk = At<UInt32>(player, 0) == kVtblPlayer;
	s.sitCall = 0xFFFFFFFF;
	s.drawnCall = -1;
	if (s.vtblOk) {
		UInt32 fn = At<UInt32>(kVtblPlayer + kVirtSitSleepState);
		s.sitCall = reinterpret_cast<UInt32(__thiscall*)(char*)>(fn)(player);
		if (probe) s.drawnCall = reinterpret_cast<bool(__thiscall*)(char*)>(kIsWeaponDrawn)(player) ? 1 : 0;
	}
	else if (!g_vtblWarned) {
		g_vtblWarned = true;
		Log("note: the player's vtable is 0x%08X, expected 0x%08X; its virtual functions are not called",
			At<UInt32>(player, 0), kVtblPlayer);
	}

	char* proc = At<char*>(player, kActorProcess);
	s.procOk = proc && At<UInt32>(proc, 0) == kVtblHighProcess && At<UInt32>(proc, kProcLevel) == 0;
	if (proc && !s.procOk && !g_procWarned) {
		g_procWarned = true;
		Log("note: the player's process has vtable 0x%08X and level %u, expected 0x%08X and 0; aim and weapon are "
			"not read (logged once)", At<UInt32>(proc, 0), At<UInt32>(proc, kProcLevel), kVtblHighProcess);
	}
	s.wpnType = -1;
	s.wpnFormType = -1;
	s.animAction = -1;
	s.sightNode = At<void*>(player, kPcSightNode) != nullptr;
	if (s.procOk) {
		s.animAction = At<short>(proc, kProcAnimAction);
		s.aimFlag = At<UInt8>(proc, kProcAiming) != 0;
		s.weaponOut = At<UInt8>(proc, kProcWeaponOut) != 0;
		s.wantWeaponOut = At<UInt8>(proc, kProcWantWeaponOut) != 0;
		s.knocked = At<signed char>(proc, kProcKnocked);
		s.sitProc = At<UInt8>(proc, kProcSitSleep);
		char* entry = At<char*>(proc, kProcWeaponInfo);
		char* form = entry ? At<char*>(entry, 8) : nullptr;
		if (form) {
			s.wpnFormType = At<UInt8>(form, kFormType);
			s.wpnRef = At<UInt32>(form, kFormRefId);
			if (s.wpnFormType == kFormTypeWeapon) {
				s.wpnType = At<UInt8>(form, kWeapType);
				s.wpnFlags1 = At<UInt8>(form, kWeapFlags1);
				s.wpnFlags2 = At<UInt32>(form, kWeapFlags2);
				s.wpnSightFov = At<float>(form, kWeapSightFov);
			}
		}
		if (s.wpnRef != g_lastWeaponRef) {
			g_lastWeaponRef = s.wpnRef;
			if (!s.wpnRef) Log("weapon none: nothing equipped (fists), so no aim camera");
			else Log("weapon %08X: form type 0x%02X, weapon type %d, flags1 0x%02X, flags2 0x%08X, sight FOV %.2f", s.wpnRef,
				s.wpnFormType, s.wpnType, s.wpnFlags1, s.wpnFlags2, s.wpnSightFov);
		}
	}

	// The scale as the game's GetScale (0x567400) works it out: the reference's own scale times the height
	// of its NPC record.
	s.refScale = At<float>(player, kRefScale);
	char* record = At<char*>(player, kRefBaseForm);
	s.recordHeight = record && At<UInt8>(record, kFormType) == kFormTypeNpc ? At<float>(record, kNpcHeight) : 1.f;
	s.scale = s.refScale * s.recordHeight;

	s.heading = At<float>(player, kRefHeading);
	for (int i = 0; i < 3; i++) {
		s.pos[i] = (&At<float>(player, kRefPos))[i];
		s.cam3[i] = (&At<float>(player, kPcCam3rd))[i];
		s.cam1[i] = (&At<float>(player, kPcCam1st))[i];
		s.camPos[i] = (&At<float>(player, kPcCamPos))[i];
		s.aimPt[i] = (&At<float>(player, kPcAimPoint))[i];
	}
	s.chase = At<float>(kChaseDistance);
	s.gsPosX = Setting(kGS_OverShoulderPosX);
	s.gsPosZ = Setting(kGS_OverShoulderPosZ);
	s.gsWheelMin = Setting(kGS_VanityModeWheelMin);
	s.gsWheelMax = Setting(kGS_VanityModeWheelMax);
	s.gsForceDefault = Setting(kGS_VanityModeForceDefault);
	s.gsChaseMax = Setting(kGS_ChaseCameraMax);
	s.gsShotMax = Setting(kGS_AutoAimMaxDegrees3rdPerson);
	s.baseFov = Setting(kGS_DefaultWorldFOV);
	s.p670 = At<float>(player, kPcWorldFov);
	s.p674 = At<float>(player, kPcFirstFov);
	s.gameDt = At<float>(kTimeGlobal + kSecondsPassed);
}

// ---- reading the movement state (bLogMove)
static void TakeMoveCounts(MoveRow& m) {
	m.moverCalls = InterlockedExchange(&g_acc.moverCalls, 0);
	m.pickCalls = InterlockedExchange(&g_acc.pickCalls, 0);
	m.pickSites = UInt32(InterlockedExchange(&g_acc.pickSites, 0));
	m.speedReads = InterlockedExchange(&g_acc.speedReads, 0);
	m.calcWalk = InterlockedExchange(&g_acc.calcWalk, 0);
	m.calcRun = InterlockedExchange(&g_acc.calcRun, 0);
	m.npcPick = InterlockedExchange(&g_acc.npcPick, 0);
	m.npcPickSites = UInt32(InterlockedExchange(&g_acc.npcPickSites, 0));
	m.npcReads = InterlockedExchange(&g_acc.npcReads, 0);
	m.offPlayer = InterlockedExchange(&g_acc.offPlayer, 0);
	m.offNpc = InterlockedExchange(&g_acc.offNpc, 0);
	m.offOther = InterlockedExchange(&g_acc.offOther, 0);
	m.wordIn = g_acc.wordIn;
	m.wordOut = g_acc.wordOut;
	m.speedRead = g_acc.speedRead;
	m.npcSpeedRead = g_acc.npcSpeedRead;
	m.w = g_acc.w;
	m.v = g_acc.v;
	m.state = g_acc.state;
	m.runBase = g_runBase;
	m.agility = g_acc.agility;
	m.agilityAccel = g_acc.agilityAccel;
	m.turnMode = g_acc.turnMode;
	m.turnWant = g_acc.turnWant;
	m.turnHold = g_acc.turnHold;
	m.turnBack = InterlockedExchange(&g_acc.turnBack, 0);
	m.turnLook = InterlockedExchange(&g_acc.turnLook, 0);
	m.turnMoved = g_acc.turnMoved;
	g_acc.turnMoved = 0.f;
	m.pad = g_acc.pad;
	m.stickX = g_acc.stickX;
	m.stickY = g_acc.stickY;
}

// A person, not the player and not a creature, whose mover holds a direction flag.
static bool MovingPerson(char* actor) {
	__try {
		if (!actor || At<UInt32>(actor, 0) != kVtblCharacter) return false;
		char* mover = At<char*>(actor, kActorMover);
		return mover && At<UInt32>(mover, 0) == kVtblActorMover && (At<UInt32>(mover, kMoverWord) & kMoveDirections) != 0;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
}

// The followed person's row values. Its memory can be gone by now (the cell was unloaded), so every
// pointer is checked by its vtable and a fault here only lets the person go.
static void ReadWatch(MoveRow& m, float dt) {
	char* w = reinterpret_cast<char*>(g_watch);
	if (!w) return;
	bool keep = false;
	__try {
		if (At<UInt32>(w, 0) == kVtblCharacter) {
			m.npcRef = At<UInt32>(w, kFormRefId);
			for (int i = 0; i < 3; i++) m.npcPos[i] = (&At<float>(w, kRefPos))[i];
			char* mover = At<char*>(w, kActorMover);
			if (mover && At<UInt32>(mover, 0) == kVtblActorMover) m.npcWord = At<UInt32>(mover, kMoverWord);
			char* proc = At<char*>(w, kActorProcess);
			if (proc && At<UInt32>(proc, 0) == kVtblHighProcess) {
				char* anim = At<char*>(proc, kProcAnimData);
				if (anim) m.npcAnimMult = At<float>(anim, kAnimSpeedMult);
				char* cached = At<char*>(proc, kProcCachedValues);
				if (cached) {
					m.npcSpdWalk = At<float>(cached, kCachedWalkSpeed);
					m.npcSpdRun = At<float>(cached, kCachedRunSpeed);
				}
				keep = true;
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { keep = false; }
	if (keep && m.npcRef != g_watchLogged) {
		g_watchLogged = m.npcRef;
		Log("movement probe: following person %08X (the first one seen moving)", m.npcRef);
	}
	g_watchIdle = keep && (m.npcWord & kMoveDirections) ? 0.f : g_watchIdle + dt;
	if (!keep || g_watchIdle > 3.f) {
		Log("movement probe: person %08X let go (%s)", g_watchLogged, keep ? "stood for three seconds" : "no longer loaded");
		InterlockedExchange(&g_watch, 0);
		g_watchLogged = 0;
		g_watchIdle = 0.f;
	}
}

static void ReadMove(char* player, Frame& f) {
	MoveRow& m = f.mv;
	const Snap& s = f.s;
	m.orbitYaw = At<float>(kOrbitYaw);
	m.orbitPitch = At<float>(kOrbitPitch);
	m.viewYaw = At<float>(kLookHeading);
	m.viewPitch = At<float>(kLookPitch);
	m.bodyYaw = s.heading;
	m.seatRot = At<float>(player, kPcSeatedRotation);
	char* mover = At<char*>(player, kActorMover);
	m.wordHeld = mover && At<UInt32>(mover, 0) == kVtblPlayerMover ? At<UInt32>(mover, kPlayerMoverWord) : 0;
	m.ccState = -1;
	char* proc = At<char*>(player, kActorProcess);
	char* cached = proc ? At<char*>(proc, kProcCachedValues) : nullptr;
	if (cached) {
		m.spdWalk = At<float>(cached, kCachedWalkSpeed);
		m.spdRun = At<float>(cached, kCachedRunSpeed);
		m.spdBits = (At<UInt32>(cached, kCachedFlags) & kCachedSpeedBits) >> 12;
	}
	if (proc && s.procOk) {
		char* anim = At<char*>(proc, kProcAnimData);
		if (anim) m.animMult = At<float>(anim, kAnimSpeedMult);
		char* ctrl = At<char*>(proc, kProcCharCtrl);
		if (ctrl) {
			for (int i = 0; i < 3; i++) m.ccV[i] = (&At<float>(ctrl, kCtrlVelocity))[i];
			m.ccState = int(At<UInt32>(ctrl, kCtrlState));
		}
	}
	char* anim1 = At<char*>(player, kPcAnimData1st);
	if (anim1) m.animMult1st = At<float>(anim1, kAnimSpeedMult);
	// With [Weight] off the current speed is the engine's; with it on the mover hook's values are in the row.
	if (!g_set.weightEnable) {
		m.w = mv::WantedSpeed(m.moverCalls ? m.wordOut : m.wordHeld, m.spdWalk, m.spdRun);
		m.v = m.w;
		m.state = mv::kW_Off;
	}
	ReadWatch(m, f.dt);
}

// Makes the engine calculate the player's walk and run speed again, as JIP's SetSpeedMult does.
static void ClearCachedSpeeds(char* player) {
	char* proc = At<char*>(player, kActorProcess);
	char* cached = proc ? At<char*>(proc, kProcCachedValues) : nullptr;
	if (!cached) return;
	UInt32& flags = At<UInt32>(cached, kCachedFlags);
	UInt32 before = flags;
	flags &= ~kCachedSpeedBits;
	Log("player's cached speeds cleared (walk %.2f, run %.2f, flags 0x%08X -> 0x%08X); the engine calculates them again",
		At<float>(cached, kCachedWalkSpeed), At<float>(cached, kCachedRunSpeed), before, flags);
}

// ---- probe T (docs/movement-design.md, "M3"): can the body turn away from the view?
// The camera's yaw is the look heading plus the orbit yaw, and the look heading is the actor's heading plus
// the seated rotation. Modes 1 and 2 hold one of the two at a fixed angle. Modes 3 to 5 turn the heading at
// a fixed rate while a direction key is held; 4 and 5 take the turn back through one of the two, so the
// view stays. A value found changed since the plugin's last write is counted and logged: the engine or
// another plugin wrote it.
static bool ProbeUsesSeat(int mode) { return mode == 2 || mode == 5; }
static float& ProbeChannel(char* player, int mode) {
	return ProbeUsesSeat(mode) ? At<float>(player, kPcSeatedRotation) : At<float>(kOrbitYaw);
}

// The engine's own setter, as its look code calls it. It does nothing while the player sits or sleeps.
// Version 17: the getting up's rule compares the heading with the one of the camera frame before. What the
// plugin itself turns here is not the engine's turn, so that value moves by as much as this call moved the
// heading (nothing, when the setter did nothing).
static void SetHeading(char* player, float heading) {
	UInt32 fn = At<UInt32>(kVtblPlayer + kVirtSetRotation);
	float before = At<float>(player, kRefHeading);
	reinterpret_cast<void(__thiscall*)(char*, float)>(fn)(player, mv::Wrap2Pi(heading));
	if (g_getUpHave) g_getUpHead = mv::Wrap2Pi(g_getUpHead + mv::WrapPi(At<float>(player, kRefHeading) - before));
}

static void ProbeWrite(char* player, int mode, float value, const char* where) {
	float& channel = ProbeChannel(player, mode);
	if (g_probeHave && fabsf(mv::WrapPi(channel - g_probeWrote)) > 0.0001f) {
		InterlockedIncrement(&g_probeBack);
		if (g_probeBackLines++ < 20)
			Log("PROBE turn %d at frame %u (%s): the %s held %.5f, the plugin had written %.5f", mode, g_frameNo, where,
				ProbeUsesSeat(mode) ? "seated rotation" : "orbit yaw", channel, g_probeWrote);
	}
	channel = value;
	g_probeWrote = value;
	g_probeHave = true;
}

// The view goes back to the body: the channel to zero, and the heading takes the offset back so the
// picture does not jump.
static void ProbeRestore(char* player, const char* why) {
	if (!g_probeHave && g_probeOffset == 0.f) return;
	float offset = g_probeOffset;
	if (g_probeHave) ProbeChannel(player, g_probeMode) = 0.f;
	if (g_probeMode >= 4 && offset != 0.f) SetHeading(player, At<float>(player, kRefHeading) - offset);
	g_probeOffset = 0.f;
	g_probeHave = false;
	Log("PROBE turn %d put back at frame %u (%s): offset was %.4f rad", g_probeMode, g_frameNo, why, offset);
}

// After a load nothing of the probe's state is valid; the orbit yaw is a global and would stay.
static void ProbeForget() {
	if (g_probeHave && !ProbeUsesSeat(g_probeMode)) At<float>(kOrbitYaw) = 0.f;
	g_probeMode = 0;
	g_probeOffset = 0.f;
	g_probeHave = false;
}

// The camera frame's part: the mode changes here, and the channel is written again before the engine
// builds the camera's yaw from it (0x94B4DB, later in UpdateCamera).
static void ProbeTurnFrame(char* player, Frame& f) {
	int want = g_set.probeTurn;
	if (want != g_probeMode) {
		if (g_probeMode && f.s.vtblOk) ProbeRestore(player, "the mode changed");
		g_probeMode = want;
		g_probeOffset = 0.f;
		g_probeHave = false;
		g_probeBackLines = 0;
		Log("PROBE turn mode %d at frame %u (angle %.1f degrees, rate %.1f degrees/s; heading %.5f, orbit yaw %.5f, seated "
			"rotation %.5f)", want, f.n, g_set.probeTurnDeg, g_set.probeTurnRate, f.s.heading, At<float>(kOrbitYaw),
			At<float>(player, kPcSeatedRotation));
	}
	int mode = g_probeMode;
	if (mode && f.s.vtblOk) {
		if (f.s.vanity) g_probeHave = false;                     // the vanity camera owns the orbit yaw
		else if (!f.s.third || !f.s.wantThird) ProbeRestore(player, "not third person");
		else if (mode <= 2) ProbeWrite(player, mode, mv::WrapPi(mv::Radians(g_set.probeTurnDeg)), "camera frame");
		else if (mode >= 4) ProbeWrite(player, mode, mv::WrapPi(-g_probeOffset), "camera frame");
	}
	f.mv.probeMode = mode;
	f.mv.probeOffset = g_probeOffset;
	f.mv.probeBack = InterlockedExchange(&g_probeBack, 0);
}

// The control frame's part (modes 3 to 5), before the word is passed on: the heading turns while a
// direction key is held.
static void ProbeTurnStep(char* mover, UInt32 word) {
	int mode = g_probeMode;
	if (mode < 3 || !(word & kMoveDirections)) return;
	char* player = Player();
	if (!player || At<char*>(player, kActorMover) != mover || At<UInt32>(player, 0) != kVtblPlayer) return;
	if (!At<UInt8>(player, kPcThird) || !At<UInt8>(player, kPcWantThird) || At<UInt8>(kVanityFlag)) return;
	float dt = At<float>(kTimeGlobal + kSecondsPassed);
	if (!(dt > 0.f)) return;
	if (dt > 0.1f) dt = 0.1f;
	float d = mv::Radians(g_set.probeTurnRate) * dt;
	SetHeading(player, At<float>(player, kRefHeading) + d);
	if (mode >= 4) {
		g_probeOffset = mv::WrapPi(g_probeOffset + d);
		ProbeWrite(player, mode, mv::WrapPi(-g_probeOffset), "control frame");
	}
}

// ---- writing the rest camera into the engine's settings
static bool Put(float& target, float value) {
	if (fabsf(target - value) <= 0.0005f) return false;
	target = value;
	return true;
}

// The wheel range is narrowed to the distance. Min is never set equal to max: that made the engine's
// camera a non-number (Modern Camera's notes).
static int WriteDistanceSettings(float d) {
	int n = 0;
	n += Put(Setting(kGS_VanityModeWheelMax), d);
	n += Put(Setting(kGS_VanityModeWheelMin), d - 1.f);
	n += Put(Setting(kGS_VanityModeForceDefault), d);
	if (Setting(kGS_ChaseCameraMax) < d) n += Put(Setting(kGS_ChaseCameraMax), d);
	return n;
}

// ---- shoulder swap (docs/camera-design.md, "Shoulder swap")
// The key as a virtual key. iSwapKey is a DirectInput scan code as the list's INIs use them; codes from
// 0x80 up are the extended keys.
static bool SwapKeyDown() {
	int code = g_set.swapKey;
	if (code != g_swapCode) {
		g_swapCode = code;
		g_swapVk = code > 0 ? MapVirtualKeyA(code >= 0x80 ? (0xE000 | (code & 0x7F)) : UINT(code), MAPVK_VSC_TO_VK_EX) : 0;
		if (code > 0 && !g_swapVk) Log("note: [Camera] iSwapKey = %d is not a key of this keyboard; no swap key", code);
		else if (code > 0) Log("shoulder swap: scan code %d is virtual key 0x%02X", code, g_swapVk);
	}
	return g_swapVk && (GetAsyncKeyState(int(g_swapVk)) & 0x8000) != 0;
}

static bool GameInFront() {
	HWND window = GetForegroundWindow();
	DWORD pid = 0;
	if (window) GetWindowThreadProcessId(window, &pid);
	return pid == GetCurrentProcessId();
}

static void SwapToggle(const Frame& f, const char* how) {
	g_swapLeft = !g_swapLeft;
	Log("shoulder swap at frame %u (%s): to the %s shoulder", f.n, how, g_swapLeft ? "left" : "right");
}

// Once per camera frame. A press counts only in a frame in which the plugin owns the camera, the game's
// time runs, the console is closed and the game's window is in front. No camera frame comes while a menu
// or the console is up, so the first frame after a break only takes the key's state: a key typed there
// and still held does not swap.
static void SwapStep(Frame& f) {
	const cfg::Settings& c = g_set;
	bool down = c.camEnable && SwapKeyDown();
	f.console = At<UInt8>(kConsoleOpen);
	f.swapKeyDown = down;
	bool afterBreak = !(f.dtRaw > 0.f && f.dtRaw <= 0.1f);
	if (down && !g_swapWasDown && !afterBreak && f.owned && f.s.gameDt > 0.f && !f.console && GameInFront())
		SwapToggle(f, "key");
	g_swapWasDown = down;
	if (g_swapPending) {
		g_swapPending = false;
		if (c.camEnable) SwapToggle(f, "iProbeSwap");
	}
	g_swapP = cam::StepSwap(g_swapP, g_swapLeft, f.dt, c.swapTime);
}

// Version 9, once per camera frame, after the aim weight and the swap: the side to write and the aim
// distance. A large body (power armor) has its own aim side and aim distance; the side follows the aim
// weight of this frame, the weight the forward move uses. The engine reads the side setting later in the
// same UpdateCamera (0x94B610 and 0x94B660, after the world FOV call), so both move in one frame. In a
// state the plugin does not own the side is the rest side at once, as the forward move is off at once.
static void SideStep(Frame& f) {
	const cfg::Settings& c = g_set;
	const Snap& s = f.s;
	bool layers = c.paEnable && c.aimEnable && c.camEnable;
	f.large = layers && cam::LargeBody(s.scale, c.paMinScale);
	if (int(f.large) != g_largeSeen) {
		g_largeSeen = f.large;
		if (f.large)
			Log("power armor camera on at frame %u: scale %.3f (reference %.3f x record height %.3f) is at or above "
				"fMinScale %.3f; aim side %.2f, aim distance %.2f", f.n, s.scale, s.refScale, s.recordHeight, c.paMinScale,
				c.paAimSide, c.paAimDistance);
		else
			Log("power armor camera off at frame %u: scale %.3f (reference %.3f x record height %.3f), fMinScale %.3f%s",
				f.n, s.scale, s.refScale, s.recordHeight, c.paMinScale,
				!c.paEnable ? "; [PowerArmor] bEnable is 0" : !layers ? "; [Camera] or [Aim] is off" : "");
	}
	// Version 17: every body has an aim side ([Aim] fSide); a large body keeps its own. The aim weight is zero
	// while the aim layer is off. The dynamic camera's side belongs to the shoulder and turns its sign with the
	// swap; its trail is in the camera's own right and does not.
	float side = cam::AimSide(c.restSide, f.large ? c.paAimSide : c.aimSide, f.owned ? f.a : 0.f);
	f.camSide = (side + f.dynSide) * cam::SwapSign(g_swapP) + f.dynTrail;
	f.aimDist = f.large ? c.paAimDistance : c.aimDistance;
}

// Version 17, once per camera frame, before the aim weight is known: the dynamic camera's springs
// (camera_math.h, StepDynamic). The player's travel is the place of this camera frame against the last, over
// the game's seconds of this frame, in the camera's horizontal axes as the engine last set them, as a share
// of the run speed the formula gave (without the sprint's perk). A frame in which the player is in another
// place (a door) has no travel. The rows of the drawn weapon and of the sneak run in every state, so their
// pose is there when the camera comes back from a state the plugin does not own; DynamicApply decides what is
// used, and starts the motion layer and the sprint's row over in such a state.
static void DynamicStep(Frame& f) {
	const cfg::Settings& c = g_set;
	const Snap& s = f.s;
	if (!(c.dynEnable && c.camEnable)) {
		g_dyn = cam::DynState();
		g_dynOut = cam::DynOut();
		g_dynHavePos = false;
		return;
	}
	cam::DynIn in;
	in.dt = f.dt;
	in.drawn = s.procOk && s.weaponOut;
	UInt32 word = f.mv.wordOut;
	in.sneaking = (word & kMoveSneaking) && !(word & (kMoveSwimming | kMoveFlying));
	float run = g_runBase > 1.f ? g_runBase : c.runSpeed;
	if (g_dynHavePos && s.gameDt > 0.f && run > 1.f) {
		float d[2] = { s.pos[0] - g_dynPos[0], s.pos[1] - g_dynPos[1] };
		if (d[0] * d[0] + d[1] * d[1] <= kDynPlaced * kDynPlaced) {
			float right[2] = { g_dynRight[0], g_dynRight[1] }, dir[2] = { g_dynDir[0], g_dynDir[1] };
			if (!g_dynHaveAxes) {
				// before the first camera node of this game: the body's heading, clockwise from north
				dir[0] = sinf(s.heading); dir[1] = cosf(s.heading);
				right[0] = dir[1]; right[1] = -dir[0];
			}
			float k = 1.f / (s.gameDt * run);
			in.forward = (d[0] * dir[0] + d[1] * dir[1]) * k;
			in.right = (d[0] * right[0] + d[1] * right[1]) * k;
		}
	}
	for (int i = 0; i < 3; i++) g_dynPos[i] = s.pos[i];
	g_dynHavePos = true;
	cam::StepDynamic(g_dyn, c.dyn, in);
	g_dynOut = cam::DynamicOut(g_dyn, c.dyn);
	f.dynDrawn = g_dyn.drawn.x;
	f.dynSneak = g_dyn.sneak.x;
	f.dynSprint = g_dyn.sprint.x;
	f.dynFwd = in.forward;
	f.dynRight = in.right;
}

// Version 17, once per camera frame, after the aim weight: what the two layers add in this frame. Nothing in
// a state the plugin does not own (the rest pose at once, as the side and the height always were there), and
// the share 1 - a of it while the aim weight is a, so at full aim the camera is the aim camera and holds still.
static void DynamicApply(Frame& f) {
	const cfg::Settings& c = g_set;
	f.dynOn = c.dynEnable && c.camEnable && f.owned;
	// While the plugin does not own the camera, the motion layer and the sprint's row start over: a trail is a
	// lag, and when the camera comes back (the view key, a closed Pip-Boy, a talk's end) it builds up again from
	// the rest pose within its time. Carried over, the FOV and the distance would step in the first owned frame
	// by what the player's travel had built up meanwhile. The drawn weapon's and the sneak's rows go on, so their
	// pose is there at once.
	if (!f.owned) g_dyn.sprint = g_dyn.side = g_dyn.distance = g_dyn.fov = cam::Spring();
	float gate = f.dynOn ? cam::DynGate(f.a) : 0.f;
	if (gate > 0.f) {
		f.dynSide = g_dynOut.side * gate;
		f.dynTrail = g_dynOut.trailSide * gate;
		f.dynHeight = g_dynOut.height * gate;
		f.dynDist = g_dynOut.distance * gate;
		f.dynFov = g_dynOut.fov * gate;
	}
	// never closer than kDynMinDistance, or than a rest distance that is under it already
	float least = c.restDistance < kDynMinDistance ? c.restDistance : kDynMinDistance;
	float d = c.restDistance + f.dynDist;
	float wanted = d < least ? least : d;
	// Version 18, the view key. The engine stores the chase distance when the key goes down (0x942CED, in the
	// frame it raises the vanity flag) and switches the view at the release only if the chase distance is still
	// that number (0x942D82). The layers change the distance from frame to frame (in a run by thousandths of a
	// unit), so while the flag is set the distance of the frame is the engine's and WriteRest writes none; the
	// wheel's range follows it. With [Dynamic] off the distance is one number and nothing is held: version 16's
	// write goes on.
	f.distHeld = f.dynOn && f.s.vanity;
	f.camDist = cam::HeldDistance(f.distHeld, f.s.chase, wanted);
	if (f.distHeld && !g_distHeld)
		Log("view key down at frame %u: the chase distance stays %.3f while the key is held (the dynamic camera's is %.3f)",
			f.n, f.camDist, wanted);
	g_distHeld = f.distHeld;
}

// Version 16, once per camera frame, after the aim weight: the height to write. While the player sneaks and
// walks, the animation carries the upper body higher than in the still sneak, and the eye point, from which
// the engine places the camera, stays at the sneak height (docs/camera-design.md, "Sneak walk at aim"). The
// word is the one the engine was given at the last control frame, so the plugin's own stop ([Weight]), which
// keeps the last direction while the speed falls, counts as walking for as long as the body walks. In a state
// the plugin does not own the height is the rest height at once, as the side is.
//
// Version 19: the aim height and the raise are one weapon class's row (cfg::Settings, aimPistol and aimRifle;
// docs/camera-design.md, "Aim height by weapon class and state"). The class is the one the aim began with
// (g_aimCls, set where g_zoom is), so the height keeps its row while the aim weight falls with the weapon put
// away. The row's height at full aim goes from its standing value to its sneaking value with the sneak's
// weight, which follows the sneak bit of the same word within fSneakHeightTime. With no key of version 19 in
// the INI both rows are fHeight, fHeight and fSneakWalkRaise, and this is version 18's HeightStep.
static void HeightStep(Frame& f) {
	const cfg::Settings& c = g_set;
	bool on = c.aimEnable && c.camEnable;
	const cam::AimRow& row = cam::RowOf(c.aimPistol, c.aimRifle, g_aimCls);
	// the sneak walk's rule is on while one of the two classes has a raise
	bool layers = on && (c.aimPistol.walkRaise > 0.f || c.aimRifle.walkRaise > 0.f) && f.owned;
	UInt32 word = f.mv.wordOut;
	bool sneaking = (word & kMoveSneaking) && !(word & (kMoveSwimming | kMoveFlying));
	f.sneakWalk = layers && sneaking && (word & kMoveDirections);
	g_raiseP = layers ? cam::StepRaise(g_raiseP, f.sneakWalk, f.dt, c.sneakWalkInTime, c.sneakWalkOutTime) : 0.f;
	f.raiseP = g_raiseP;
	// The sneak's weight glides while the plugin owns the camera. In any other frame, and in the first frame
	// after a load, it is the state's at once, so the height is in its place when the camera comes back.
	if (on && f.owned && g_sneakQHave)
		g_sneakQ = cam::StepRaise(g_sneakQ, sneaking, f.dt, c.sneakHeightTime, c.sneakHeightTime);
	else g_sneakQ = sneaking ? 1.f : 0.f;
	g_sneakQHave = true;
	f.aimCls = g_aimCls;
	f.sneakQ = g_sneakQ;
	f.aimHeight = cam::RowHeight(c.restHeight, row, 1.f, g_sneakQ, g_raiseP);
	// Version 18: every body has an aim height; the height follows the aim weight as the side does (SideStep),
	// and is the rest height at once in a state the plugin does not own. The aim weight is zero while the aim
	// layer is off. Version 17: the dynamic camera's height on top (zero while the plugin does not own the
	// camera, and at full aim).
	f.camHeight = cam::RowHeight(c.restHeight, row, f.owned ? f.a : 0.f, g_sneakQ, g_raiseP) + f.dynHeight;
}

// One value the plugin keeps in the engine. `changed` counts the writes; `others` counts those where the value
// found was not the one the plugin left there: others changed it, or it is the plugin's first write (version
// 17: the log's line counts these, the frame log's column counts every write).
static void Keep(int slot, float& target, float value, int& changed, int& others) {
	bool ours = (g_haveLeft >> slot & 1) && fabsf(target - g_left[slot]) <= 0.0005f;
	if (Put(target, value)) {
		changed++;
		if (!ours) others++;
	}
	g_left[slot] = target;
	g_haveLeft |= 1u << slot;
}

// Every frame while [Camera] is on: a value found changed is written again. The chase distance itself only
// while the plugin owns the camera, so the engine's view switch, vanity and seated cameras keep their own.
// `side` is the side of this frame with the swap's sign (SideStep), `height` the height of this frame
// (HeightStep). Version 10: the shot limit too; the engine reads it when a shot starts, in third person only.
// Version 17: `distance` is the chase distance of this frame (DynamicApply: fRestDistance plus the dynamic
// camera's). While the plugin owns the camera the wheel's range is narrowed to that distance, as it always was
// to the rest distance, so the chase distance stays the range's upper end; the distance the idle vanity
// camera starts from stays the rest distance. Min is never set equal to max (WriteDistanceSettings).
// Version 18: while the view key is down and [Dynamic] acts, `distance` is the chase distance the engine has
// (DynamicApply), so the last line below writes nothing and the range is narrowed to that distance.
static int WriteRest(const cfg::Settings& c, bool owned, float side, float height, float distance, int& others) {
	int n = 0;
	float d = owned ? distance : c.restDistance;
	Keep(0, Setting(kGS_OverShoulderPosX), side, n, others);
	Keep(1, Setting(kGS_OverShoulderPosZ), height, n, others);
	Keep(2, Setting(kGS_AutoAimMaxDegrees3rdPerson), c.shotMaxDegrees, n, others);
	Keep(3, Setting(kGS_VanityModeWheelMax), d, n, others);
	Keep(4, Setting(kGS_VanityModeWheelMin), d - 1.f, n, others);
	Keep(5, Setting(kGS_VanityModeForceDefault), c.restDistance, n, others);
	if (Setting(kGS_ChaseCameraMax) < d) Keep(6, Setting(kGS_ChaseCameraMax), d, n, others);
	if (owned) Keep(7, At<float>(kChaseDistance), d, n, others);
	return n;
}

static void CaptureOriginals(const Snap& s) {
	if (g_haveOrig) return;
	g_haveOrig = true;
	float v[8] = { s.gsPosX, s.gsPosZ, s.gsWheelMin, s.gsWheelMax, s.gsForceDefault, s.gsChaseMax, s.chase, s.gsShotMax };
	for (int i = 0; i < 8; i++) g_orig[i] = v[i];
	Log("engine values before any write: fOverShoulderPosX %.3f, fOverShoulderPosZ %.3f, fVanityModeWheelMin %.3f, "
		"fVanityModeWheelMax %.3f, fVanityModeForceDefault %.3f, fChaseCameraMax %.3f, chase distance %.3f, "
		"fDefaultWorldFOV %.3f, fAutoAimMaxDegrees3rdPerson %.3f", v[0], v[1], v[2], v[3], v[4], v[5], v[6], s.baseFov,
		v[7]);
}

// Stage 0, question 4. One write, done once, when [Debug] iProbeWrite changes while the game runs:
//   1  the rest distance into the chase distance and the wheel settings (the direct method)
//   2  the wheel settings only (A3PC's method without its wheel notch; scroll one notch by hand)
//   3  the chase distance only
//   9  the values captured before any write, back
static void ProbeWrite(int mode, Frame& f) {
	float d = g_set.restDistance;
	float before = At<float>(kChaseDistance);
	int n = 0;
	if (mode == 1 || mode == 2) n += WriteDistanceSettings(d);
	if (mode == 1 || mode == 3) n += Put(At<float>(kChaseDistance), d);
	if (mode == 9 && g_haveOrig) {
		n += Put(Setting(kGS_OverShoulderPosX), g_orig[0]);
		n += Put(Setting(kGS_OverShoulderPosZ), g_orig[1]);
		n += Put(Setting(kGS_VanityModeWheelMin), g_orig[2]);
		n += Put(Setting(kGS_VanityModeWheelMax), g_orig[3]);
		n += Put(Setting(kGS_VanityModeForceDefault), g_orig[4]);
		n += Put(Setting(kGS_ChaseCameraMax), g_orig[5]);
		n += Put(At<float>(kChaseDistance), g_orig[6]);
		n += Put(Setting(kGS_AutoAimMaxDegrees3rdPerson), g_orig[7]);
	}
	f.probeWrite = mode;
	Log("PROBE write %d at frame %u: %d values changed; chase distance %.3f -> %.3f, wheel %.3f to %.3f, force "
		"default %.3f, chase max %.3f", mode, f.n, n, before, At<float>(kChaseDistance),
		Setting(kGS_VanityModeWheelMin), Setting(kGS_VanityModeWheelMax), Setting(kGS_VanityModeForceDefault),
		Setting(kGS_ChaseCameraMax));
}

// ---- the camera frame
static void ResetState(const char* why) {
	g_u = 0.f;
	g_aimOn = g_latch = g_fovAim = false;
	g_offFor = 0.f;
	g_prevEngFov = -1.f;
	g_snapView = true;
	g_prevPip = false;
	g_vanityHeld = 0.f;
	g_behind = 0.f;
	g_lastT = -1.0;
	g_lastWeaponRef = 0xFFFFFFFF;
	g_prevSignal = false;
	g_largeSeen = -1;
	g_raiseP = 0.f;
	g_aimCls = cam::kClass_None;
	g_sneakQ = 0.f;
	g_sneakQHave = false;
	g_dyn = cam::DynState();
	g_dynOut = cam::DynOut();
	g_dynHavePos = g_dynHaveAxes = false;
	g_distHeld = false;
	g_haveLeft = 0;
	g_getUpHave = false;
	g_turnGetUpLines = 0;
	// with the speed layer on, the loaded player's speeds are calculated again through the hooks; with the
	// movement log on, the same gives a speed formula line right after the load
	if (g_set.moveEnable || g_set.logMove || g_set.weightEnable) g_speedDirty = true;
	g_weight = mv::Weight();
	InterlockedExchange(&g_weightActive, 0);
	g_lastMoverT = -1.0;
	g_airFor = 0.f;
	g_inAir = false;
	g_weightWhy = -1;
	g_agiSeen = -1.f;
	g_acc.agility = 0.f;
	g_acc.agilityAccel = 1.f;
	InterlockedExchange(&g_watch, 0);
	g_watchLogged = 0;
	g_watchIdle = 0.f;
	g_calcSeen[0].any = g_calcSeen[1].any = false;
	InterlockedExchange(&g_calcLines, 0);
	ProbeForget();
	// the loaded player's heading and seated rotation are the save's: nothing of the turn is written here
	g_turn = mv::Turn();
	g_turnHave = false;
	g_turnQuiet = 0;
	g_turnModeSeen = -1;
	g_turnAfterLoad = true;
	g_turnKept = false;
	g_loadRunning = false;
	g_turnBackLines = 0;
	g_turnPlacedLines = 0;
	g_turnTalkLines = 0;
	g_turnCutLines = 0;
	g_turnKeptLines = 0;
	g_turnSeatLines = 0;
	g_turnClearedLines = 0;
	g_acc.turnMoved = 0.f;
	g_acc.turnMode = 0;
	g_acc.turnWant = -1.f;
	g_acc.turnHold = 0.f;
	g_padMisfitLines = 0;
	Log("state reset (%s)", why);
}

static void EndFrame() {
	if (!g_open) return;
	g_open = false;
	void* graph = WorldGraph();
	g_f.fovSceneEnd = graph ? At<float>(graph, kGraphFov) : 0.f;
	if (g_set.log && g_csv && g_f.havePlayer) CsvRow(g_f);
}

static void UpdateState(Frame& f, float fov, bool haveFov) {
	const cfg::Settings& c = g_set;
	const Snap& s = f.s;
	bool fovLayer = c.camEnable || c.probeFov;
	bool aimLayer = c.aimEnable && c.camEnable;
	float step = f.dtRaw < 0.1f ? f.dtRaw : 0.1f;

	// Who has the camera. A tap of the view key raises the vanity flag for a moment (Modern Camera's log:
	// 0.07 to 0.1 s), so only a flag held 0.3 s counts as the vanity camera.
	g_vanityHeld = s.vanity ? g_vanityHeld + step : 0.f;
	UInt32 sit = s.vtblOk ? s.sitCall : UInt32(s.sitProc);
	UInt32 why = 0;
	if (!s.third) why |= 0x1;
	if (!s.wantThird) why |= 0x2;
	if (s.vats) why |= 0x4;
	if (s.dialog) why |= 0x8;
	if (g_vanityHeld >= 0.3f) why |= 0x10;
	if (sit) why |= 0x20;
	if (s.scope) why |= 0x40;
	if (s.pip) why |= 0x80;
	if (s.life) why |= 0x100;
	if (s.knocked) why |= 0x200;
	f.notOwned = why;
	f.owned = why == 0;
	if (f.owned != g_owned) {
		char text[160];
		NotOwnedText(why, text, sizeof(text));
		Log("camera %s at frame %u%s%s", f.owned ? "owned" : "handed back", f.n, f.owned ? "" : ": ", text);
		g_owned = f.owned;
	}

	// Aim signal candidates. The engine's FOV: on when it drops below the player's FOV, off when it rises.
	if (haveFov) {
		if (fov >= s.baseFov - 0.01f) g_fovAim = false;
		else if (g_prevEngFov > 0.f) {
			if (fov < g_prevEngFov - 0.01f) g_fovAim = true;
			else if (fov > g_prevEngFov + 0.01f) g_fovAim = false;
		}
		g_prevEngFov = fov;
	}
	f.sigFlag = s.procOk && s.aimFlag;
	f.sigNode = s.procOk && s.sightNode && s.weaponOut;
	f.sigFov = g_fovAim;
	// A built-in scope is flag 0x4 without 0x2000. With 0x2000 the scope comes from a weapon mod (the 9mm
	// Pistol carries both flags); when that mod is attached the engine raises its scope flag, which hands
	// the camera back.
	bool hasScope = (s.wpnFlags1 & 0x4) != 0 && !(s.wpnFlags2 & 0x2000);
	f.cls = s.procOk && s.weaponOut && s.wpnFormType == kFormTypeWeapon && !hasScope ? cam::ClassOf(s.wpnType)
		: cam::kClass_None;
	bool signal = c.signal == 0 ? f.sigFlag : c.signal == 1 ? f.sigNode : f.sigFov;
	bool aimOn = aimLayer && f.owned && f.cls != cam::kClass_None && signal;
	// The engine aims but the aim camera stays off: say why, once per rise of the signal.
	if (signal && !g_prevSignal && !aimOn) {
		const char* reason = !aimLayer ? "aim layer off in the INI"
			: !f.owned ? "camera not owned"
			: !s.procOk ? "player process not read"
			: !s.weaponOut ? "weapon not drawn"
			: !s.wpnRef ? "nothing equipped (fists)"
			: hasScope ? "built-in scope (the engine's scope view)"
			: "not a gun class (melee, thrown or mine)";
		Log("aim signal without the aim camera at frame %u: %s", f.n, reason);
	}
	g_prevSignal = signal;
	if (aimOn && !g_aimOn) {
		g_zoom = f.cls == cam::kClass_Pistol ? c.zoomPistol : c.zoomRifle;
		g_aimCls = f.cls;            // version 19: the aim height's row, kept until the next aim begins (HeightStep)
		g_latch = true;
		g_offFor = 0.f;
		Log("aim on at frame %u (%s, zoom %.3f, u %.3f)", f.n, f.cls == cam::kClass_Pistol ? "pistol" : "rifle",
			g_zoom, g_u);
	}
	if (!aimOn) {
		if (g_aimOn) Log("aim off at frame %u (u %.3f)", f.n, g_u);
		g_offFor += step;
		// The engine's own aim zoom is discarded until the engine has taken it back.
		if (g_latch && ((haveFov && fov >= s.baseFov - 0.01f) || g_offFor > 1.f)) g_latch = false;
	}
	g_aimOn = aimOn;
	g_u = cam::StepAim(g_u, aimOn, f.dt, c.inTime, c.outTime);
	f.aimOn = aimOn;
	f.u = g_u;
	f.a = cam::Smoothstep(g_u);
	f.zoom = g_zoom;
	f.latch = g_latch;
	DynamicApply(f);

	// First / third person FOV weight. On the view key the engine moves its camera between the eye and the
	// chase distance, and its two view flags differ for exactly the frames of that move (measured at 60 fps:
	// about 70 units a frame, so 3 frames at 215 and 1 at 53). The weight follows the move: the camera's
	// distance behind the eye in the frame before, over the chase distance. No time is counted, so the
	// result does not depend on the frame rate. In the frame the flags agree again the weight jumps to its
	// target, as it does where the engine cuts (dialogue, scope, a load).
	// The Pip-Boy (version 4): the engine cuts both ways, and the flags differ for one frame each time. In
	// that frame the picture is third person: at the opening the camera is still at the chase distance, at
	// the closing it is already back there (measured 2026-11-24, b_dd4 211.25 and 207.98). So a frame in
	// which the flags differ while the Pip-Boy is up, or was up in the frame before, has the third-person
	// weight. Version 3 jumped to first person one frame early and faded for 0.2 s after the close.
	float target = s.wantThird && !s.scope && !s.dialog ? 1.f : 0.f;
	bool pipNow = s.pip != 0;
	bool pipCut = s.third != s.wantThird && (pipNow || g_prevPip);
	bool moving = s.third != s.wantThird && !s.scope && !s.dialog;
	if (s.vats) g_snapView = true;                                    // VATS keeps the engine's FOV
	else if (pipCut) {
		g_viewW = 1.f;
		g_snapView = true;
	}
	else if (moving) {
		g_viewW = cam::TravelWeight(g_behind, s.chase);
		g_snapView = true;                                            // the move ends with a jump to the target
	}
	else {
		bool cutToFirst = g_prevThird && g_prevWant && !s.third;
		bool viewChanged = s.third != g_prevThird;
		bool scopeEnd = g_prevScope && !s.scope;
		bool snap = g_snapView || s.scope || s.dialog || cutToFirst || viewChanged || scopeEnd;
		g_viewW = cam::StepView(g_viewW, target, f.dt, c.switchFovTime, snap);
		g_snapView = false;
	}
	g_prevThird = s.third;
	g_prevWant = s.wantThird;
	g_prevScope = s.scope;
	g_prevPip = pipNow;
	f.viewW = g_viewW;

	if (haveFov) {
		float out = fov;
		bool sane = s.baseFov > 10.f && s.baseFov < 170.f && fov > 1.f && fov < 179.f;
		if (sane && !s.vats) {
			// version 51: the first-person side of the picture is the slider's. A scope's view and a dialogue keep the
			// engine's FOV; the Pip-Boy, which raises the scope flag too, does not change what is seen behind it.
			float first = c.firstFov > 0.f && !s.dialog && (!s.scope || s.pip)
				? cam::FirstFov(fov, s.baseFov, c.firstFov, s.wpnSightFov) : fov;
			float third = fov;
			if (fovLayer) {
				// version 17: the dynamic camera widens the rest FOV; nothing of it is left at full aim (DynamicApply)
				float rest = c.restFov + f.dynFov;
				third = aimLayer && (g_latch || f.a > 0.f) ? cam::AimFov(rest, g_zoom, f.a)
					: cam::RestScaled(fov, rest, s.baseFov);
			}
			out = first + (third - first) * cam::Smoothstep(g_viewW);
		}
		if (!(out > 1.f && out < 179.f)) out = fov;
		f.haveFov = true;
		f.fovEngine = fov;
		f.fovOut = out;
		g_haveFov = true;
		g_fovEngine = fov;
		g_fovOut = out;
	}
}

static void HookMover(const char* when);
static void LogMoverOwner(const char* when);
static void LogSpeedSettings(const char* when);
static void TurnFrame(char* player, Frame& f);

static void BeginFrame(float fov, bool haveFov) {
	EndFrame();
	Frame& f = g_f;
	memset(&f, 0, sizeof(f));
	g_open = true;
	f.n = ++g_frameNo;
	f.t = Now();
	g_mainThread = GetCurrentThreadId();
	if (f.t - g_lastIniCheck >= 0.5) {
		g_lastIniCheck = f.t;
		CheckSettings();
		SquadApply("the camera frame's check");
		if (g_csv) fflush(g_csv);
	}
	SightFrame(f.t);   // version 28: the radius object follows the game's setting; the sight log's flush and count
	// version 25: the PC's clock beside the log's, every 10 s while the squad log is on (docs/feature-plan.md, F3,
	// "Version 25, the design", item 6)
	if (g_set.squadLog && f.t - g_lastClockLine >= kClockLineSeconds) {
		g_lastClockLine = f.t;
		LogClock();
	}
	char* player = Player();
	if (!player) {
		DeathFrame(false, 0);   // version 32: no player, so the next frame with one only notes its state
		if (haveFov) { g_haveFov = true; g_fovEngine = g_fovOut = fov; }
		return;
	}
	f.havePlayer = true;
	if (!g_moverHooked) HookMover("at the first camera frame");
	if (g_resetPending) {
		g_resetPending = false;
		ResetState("game loaded");
		LogMoverOwner("after the load");
		LogSpeedSettings("after the load");
	}
	SquadNoticeFrame(player, f.t);     // version 24: a flank against the player since the last frame
	f.dtRaw = g_lastT < 0.0 ? 0.f : float(f.t - g_lastT);
	g_lastT = f.t;
	ReadSnap(player, f.s, g_set.log);
	DeathFrame(f.s.vtblOk, f.s.life);   // version 32: a rumble in the frame the player's death starts
	// Real time, capped, and none while the game's own frame time is zero (pause, menus).
	f.dt = f.s.gameDt > 0.f ? (f.dtRaw < 0.1f ? f.dtRaw : 0.1f) : 0.f;
	TakeMoveCounts(f.mv);
	if (g_set.logMove) ReadMove(player, f);
	ProbeTurnFrame(player, f);
	TurnFrame(player, f);
	if (g_speedDirty) {
		g_speedDirty = false;
		ClearCachedSpeeds(player);
	}
	CaptureOriginals(f.s);
	DynamicStep(f);
	UpdateState(f, fov, haveFov);

	if (g_probeWritePending) {
		ProbeWrite(g_probeWritePending, f);
		g_probeWritePending = 0;
	}
	SwapStep(f);
	SideStep(f);
	HeightStep(f);
	if (g_set.camEnable) {
		int others = 0;
		f.restWrites = WriteRest(g_set, f.owned, f.camSide, f.camHeight, f.camDist, others);
		g_writeCount += others;
		if (g_writeCount && f.t - g_lastWriteLog >= 1.0) {
			Log("rest camera: %d engine values found changed and written again since the last line (frame %u, chase "
				"distance was %.3f)", g_writeCount, f.n, f.s.chase);
			g_writeCount = 0;
			g_lastWriteLog = f.t;
		}
	}
}

static float OnWorldFov(float fov) {
	BeginFrame(fov, true);
	return g_f.havePlayer ? g_f.fovOut : fov;
}

static void OnCameraNode(void* node) {
	if (!g_open || g_f.haveCam) BeginFrame(0.f, false);   // no world FOV call came first in this frame
	Frame& f = g_f;
	if (!f.havePlayer) return;
	const cfg::Settings& c = g_set;
	const Snap& s = f.s;
	float* tr = &At<float>(node, kNodeTranslate);
	float* r = &At<float>(node, kNodeRotate);
	for (int i = 0; i < 3; i++) f.cam[i] = tr[i];
	for (int i = 0; i < 9; i++) f.rot[i] = r[i];
	float dir[3] = { r[1], r[4], r[7] };                  // view direction: column 1

	// The first-person eye offset in player space, learned whenever the engine's camera is the eye itself.
	if (!s.third && !s.wantThird && !s.vats && !s.scope && !s.dialog && !s.pip && !s.life && !s.knocked) {
		float rel[3] = { tr[0] - s.pos[0], tr[1] - s.pos[1], tr[2] - s.pos[2] };
		float local[3];
		cam::WorldToLocal(rel, s.heading, local);
		if (fabsf(local[0]) < 60.f && fabsf(local[1]) < 60.f && local[2] > 20.f && local[2] < 200.f)
			for (int i = 0; i < 3; i++) g_headLocal[i] = local[i];
	}
	float headOff[3];
	cam::LocalToWorld(g_headLocal, s.heading, headOff);
	float right[3] = { r[0], r[3], r[6] };                // column 0
	f.bDD4 = f.bHead = f.sideSeen = 0.f;
	for (int i = 0; i < 3; i++) {
		f.head[i] = s.pos[i] + headOff[i];
		f.bDD4 += (s.cam1[i] - tr[i]) * dir[i];
		f.bHead += (f.head[i] - tr[i]) * dir[i];
		f.sideSeen += (tr[i] - f.head[i]) * right[i];
	}
	g_behind = f.bDD4;                                    // before the forward move: the engine's own camera
	// Version 17: the camera's horizontal axes for the dynamic camera's travel in the next frame. The right
	// column lies in the ground plane for a camera without roll, at every pitch; the view axis on the ground is
	// that column turned a quarter to the left.
	float rightLen = sqrtf(r[0] * r[0] + r[3] * r[3]);
	if (rightLen > 0.5f) {
		g_dynRight[0] = r[0] / rightLen;
		g_dynRight[1] = r[3] / rightLen;
		g_dynDir[0] = -g_dynRight[1];
		g_dynDir[1] = g_dynRight[0];
		g_dynHaveAxes = true;
	}

	if (c.aimEnable && c.camEnable && f.owned && f.a > 0.f) {
		float b = c.eyeSource == 0 ? f.bDD4 : f.bHead;
		float advance = cam::Advance(f.a, b, f.aimDist);
		if (advance >= 0.f && advance <= 1000.f) {
			for (int i = 0; i < 3; i++) tr[i] += dir[i] * advance;
			f.advance = advance;
		}
		else if (!g_guardWarned) {
			g_guardWarned = true;
			Log("GUARD: forward move %.1f from b %.1f at frame %u is not usable; the frame keeps the engine's camera "
				"(logged once)", advance, b, f.n);
		}
	}
	for (int i = 0; i < 3; i++) f.out[i] = tr[i];
	f.haveCam = true;
}

// ---- hooks
typedef void(__thiscall* SetCameraFOV_t)(void*, float, int, void*, int);

// Passes the call on. When the value was replaced on the world camera, player+0x670 holds our value for
// the length of the call and the engine's value again after it: JohnnyGuitar accepts a camera projection
// only when its FOV equals that field (Modern Camera 2.0.2's fix). A value someone downstream put there
// stays.
static void CallFov(UInt32 next, void* graph, float in, float out, int force, void* camera, int lodMult) {
	float* field = nullptr;
	if (out != in && graph && graph == WorldGraph()) {
		char* player = Player();
		void* worldCamera = At<void*>(graph, kGraphCamera);
		if (player && worldCamera && (!camera || camera == worldCamera)) {
			float* p = &At<float>(player, kPcWorldFov);
			if (*p > 1.f && *p < 179.f) field = p;
		}
	}
	float saved = field ? *field : 0.f;
	if (field) *field = out;
	reinterpret_cast<SetCameraFOV_t>(next)(graph, out, force, camera, lodMult);
	if (field) {
		if (*field == out) *field = saved;
		else g_fieldKept++;
	}
}

static void __fastcall FovHookA(void* graph, void*, float fov, int force, void* camera, int lodMult) {
	float out = fov;
	if (!g_disabled) {
		__try { out = OnWorldFov(fov); }
		__except (EXCEPTION_EXECUTE_HANDLER) { Fault("the world FOV call", GetExceptionCode()); out = fov; }
	}
	CallFov(g_nextFovA, graph, fov, out, force, camera, lodMult);
}

static void __fastcall RotateHook(void* node, void*, const float* rot) {
	reinterpret_cast<void(__thiscall*)(void*, const float*)>(g_nextRotate)(node, rot);
	if (g_disabled || !node) return;
	__try { OnCameraNode(node); }
	__except (EXCEPTION_EXECUTE_HANDLER) { Fault("the camera node call", GetExceptionCode()); }
}

// The game sets the world FOV again later in the frame with the value UpdateCamera passed; those calls get
// our value too. Another value comes from another source and passes unchanged.
static void OtherFov(int i, void* graph, float fov, int force, void* camera, int lodMult) {
	float out = fov;
	if (!g_disabled && graph && graph == WorldGraph()) {
		g_f.sitesWorld |= 1u << i;
		if (g_haveFov && fabsf(fov - g_fovEngine) < 0.01f) {
			out = g_fovOut;
			if (out != fov) g_f.sitesReplaced |= 1u << i;
		}
		else {
			g_f.sitesDiff |= 1u << i;
			g_f.diffValue = fov;
		}
	}
	CallFov(g_nextOther[i], graph, fov, out, force, camera, lodMult);
}

#define OTHER_FOV_HOOK(n) \
	static void __fastcall OtherFovHook##n(void* g, void*, float f, int a, void* c, int b) { OtherFov(n, g, f, a, c, b); }
OTHER_FOV_HOOK(0) OTHER_FOV_HOOK(1) OTHER_FOV_HOOK(2) OTHER_FOV_HOOK(3) OTHER_FOV_HOOK(4) OTHER_FOV_HOOK(5)
OTHER_FOV_HOOK(6) OTHER_FOV_HOOK(7) OTHER_FOV_HOOK(8) OTHER_FOV_HOOK(9) OTHER_FOV_HOOK(10) OTHER_FOV_HOOK(11)
OTHER_FOV_HOOK(12) OTHER_FOV_HOOK(13) OTHER_FOV_HOOK(14) OTHER_FOV_HOOK(15)
typedef void(__fastcall* FovHook_t)(void*, void*, float, int, void*, int);
static const FovHook_t kOtherFovHooks[kOtherFovCount] = { &OtherFovHook0, &OtherFovHook1, &OtherFovHook2, &OtherFovHook3,
	&OtherFovHook4, &OtherFovHook5, &OtherFovHook6, &OtherFovHook7, &OtherFovHook8, &OtherFovHook9, &OtherFovHook10,
	&OtherFovHook11, &OtherFovHook12, &OtherFovHook13, &OtherFovHook14, &OtherFovHook15 };

// ---- movement hooks
// A hook that ran on another thread than the camera's is counted, and named once per hook and actor kind.
// who: 0 the player, 1 the followed person, 2 any other actor.
static void NoteThread(int kind, int who, const char* what) {
	DWORD id = GetCurrentThreadId();
	if (!g_mainThread || id == g_mainThread) return;
	InterlockedIncrement(who == 0 ? &g_acc.offPlayer : who == 1 ? &g_acc.offNpc : &g_acc.offOther);
	if (InterlockedExchange(&g_offThreadLogged[kind][who], 1) == 0)
		Log("note: %s for %s ran on thread %lu, the camera frames run on thread %lu (logged once)", what,
			who == 0 ? "the player" : who == 1 ? "the followed person" : "another actor", id, g_mainThread);
}

static int WhoIs(char* actor) {
	return actor == Player() ? 0 : actor && actor == reinterpret_cast<char*>(g_watch) ? 1 : 2;
}

typedef float(__cdecl* Formula_t)(void*, void*, void*, UInt32, UInt32, UInt32, UInt32);

// Calls the next walk or run formula; the two take the same values in a different order (engine.h).
static float CallFormula(bool run, UInt32 next, void* owner, void* weapon, void* armor, UInt32 sneaking, UInt32 holstered,
	UInt32 isCharacter, UInt32 overencumbered) {
	Formula_t fn = reinterpret_cast<Formula_t>(next);
	return run ? fn(owner, weapon, armor, holstered, isCharacter, sneaking, overencumbered)
		: fn(owner, weapon, armor, sneaking, holstered, isCharacter, overencumbered);
}

static int WeaponTypeOf(void* weapon) {
	if (!weapon) return -1;
	__try {
		if (At<UInt8>(weapon, kFormType) == kFormTypeWeapon) return At<UInt8>(weapon, kWeapType);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {}
	return -1;
}

// Version 8. An actor's current Agility, cut to 1 to 10, read with the game's own function on the owner
// the speed formula got. The formula reads SpeedMult from the same owner in the same call, also on the
// other threads people are calculated on. A fault gives 5, which changes nothing.
static float ReadAgility(void* owner) {
	if (!owner) return mv::kAgilityMid;
	__try {
		return mv::CutAgility(reinterpret_cast<float(__thiscall*)(void*, UInt32)>(kGetActorValueCut)(owner, kAV_Agility));
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { Fault("the Agility read", GetExceptionCode()); }
	return mv::kAgilityMid;
}

// Step M1. The engine's formula is called without the weapon terms and its result scaled, so SpeedMult,
// crippled legs, armor and sneaking stay the engine's; what CalculateRunSpeed does after the call (the
// combat controller's factor, the perk entry "Modify Run Speed", which is the sprint) stays too.
// With the movement log on, the player's call also asks for the engine's own result and writes a line
// when anything differs from the line before. That is the check of the argument order: the result
// without the weapon terms must be the same holstered, with a pistol and with a rifle.
static float SpeedFormula(bool run, UInt32 next, void* owner, void* weapon, void* armor, UInt32 sneaking, UInt32 holstered,
	UInt32 isCharacter, UInt32 overencumbered) {
	const cfg::Settings& c = g_set;
	char* actor = owner ? static_cast<char*>(owner) - kActorAvOwner : nullptr;
	bool isPlayer = actor && actor == Player();
	bool apply = !g_disabled && c.moveEnable && isCharacter && actor && (c.moveActors != 0 || isPlayer);
	bool report = !g_disabled && c.logMove && isPlayer;
	// Step M2 needs the player's run speed before the perks: what this call returns, whoever calculated it.
	bool keep = run && isPlayer;
	if (!apply && !report) {
		float engineOnly = CallFormula(run, next, owner, weapon, armor, sneaking, holstered, isCharacter, overencumbered);
		if (keep) g_runBase = engineOnly;
		return engineOnly;
	}
	NoteThread(0, WhoIs(actor), "the speed formula");

	int type = WeaponTypeOf(weapon);
	mv::Terms terms = mv::WeaponTerms(c.weaponPenalty, type, holstered != 0);
	float base = Setting(kGS_MoveBaseSpeed);
	float scale = run ? mv::RunScale(c.runSpeed, base, Setting(kGS_MoveRunMult)) : mv::WalkScale(c.walkSpeed, base);
	float plain = CallFormula(run, next, owner, terms.weapon ? weapon : nullptr, armor, sneaking, terms.holstered ? 1 : 0,
		isCharacter, overencumbered);
	float scaled = plain * scale;
	// Version 8: Agility, for every actor the speeds apply to. agility 0 = the layer does nothing here.
	float agility = 0.f, agiFactor = 1.f;
	if (apply && c.agilityEnable && g_agilityOk) {
		agility = ReadAgility(owner);
		agiFactor = mv::AgilitySpeedFactor(agility, run ? c.agility.runPerPoint : c.agility.walkPerPoint);
	}
	float out = scaled * agiFactor;
	if (!(out >= 0.f && out < 100000.f)) out = plain;      // never a non-number into the engine
	if (!report) {
		if (keep) g_runBase = out;
		return out;
	}

	float engine = CallFormula(run, next, owner, weapon, armor, sneaking, holstered, isCharacter, overencumbered);
	InterlockedIncrement(run ? &g_acc.calcRun : &g_acc.calcWalk);
	CalcSeen& seen = g_calcSeen[run ? 1 : 0];
	bool changed = !seen.any || seen.type != type || seen.holstered != (holstered != 0) || seen.sneaking != (sneaking != 0) ||
		seen.applied != apply || fabsf(seen.engine - engine) > 0.005f || fabsf(seen.plain - plain) > 0.005f ||
		fabsf(seen.out - out) > 0.005f || seen.agility != agility;
	if (changed) {
		seen.any = true;
		seen.type = type;
		seen.holstered = holstered != 0;
		seen.sneaking = sneaking != 0;
		seen.applied = apply;
		seen.engine = engine;
		seen.plain = plain;
		seen.out = out;
		seen.agility = agility;
		LONG lines = InterlockedIncrement(&g_calcLines);
		// the Agility part is in the line only while the layer acts, so the line is version 7's otherwise
		char agi[64] = "";
		if (agility > 0.f) _snprintf_s(agi, sizeof(agi), _TRUNCATE, "; Agility %.0f, x %.4f = %.2f", agility, agiFactor, out);
		if (lines <= 200)
			Log("%s speed, player: weapon type %d, holstered %d, sneaking %d: engine %.2f; weapon terms %s: %.2f, x %.4f = "
				"%.2f%s; returned %.2f ([Move] %s)", run ? "run" : "walk", type, holstered != 0, sneaking != 0, engine,
				c.weaponPenalty >= 2 ? "kept (iWeaponPenalty 2)" : terms.weapon ? "kept for the heavy weapon" : "removed",
				plain, scale, scaled, agi, apply ? out : engine, apply ? "on" : "off");
		if (lines == 200) Log("speed formula lines stop here until the next load (200 written)");
	}
	if (keep) g_runBase = apply ? out : engine;
	return apply ? out : engine;
}

static float __cdecl WalkFormulaHook(void* owner, void* weapon, void* armor, UInt32 sneaking, UInt32 holstered,
	UInt32 isCharacter, UInt32 overencumbered) {
	return SpeedFormula(false, g_nextWalkFormula, owner, weapon, armor, sneaking & 0xFF, holstered & 0xFF,
		isCharacter & 0xFF, overencumbered & 0xFF);
}

static float __cdecl RunFormulaHook(void* owner, void* weapon, void* armor, UInt32 holstered, UInt32 isCharacter,
	UInt32 sneaking, UInt32 overencumbered) {
	return SpeedFormula(true, g_nextRunFormula, owner, weapon, armor, sneaking & 0xFF, holstered & 0xFF,
		isCharacter & 0xFF, overencumbered & 0xFF);
}

// The three hooks below are bare thunks: they keep every register and the stack as the game left them,
// call a plain function, and go on to the previous target.

static const char* const kWeightWhy[] = { "managed", "the layer is off", "the player or its process is not as expected",
	"in the air", "swimming or flying", "seated", "knocked down", "not alive", "VATS", "movement controls off",
	"first call after a break" };
enum { kWhy_Managed = 0, kWhy_Off, kWhy_NoPlayer, kWhy_Air, kWhy_Swim, kWhy_Seated, kWhy_Knocked, kWhy_Dead, kWhy_Vats,
	kWhy_Controls, kWhy_Break };

// Version 8, once per control frame, before the weight: the player's Agility. The engine keeps an actor's
// two speeds until something clears them, and its own speeds do not depend on Agility, so a changed value
// (a chem, clothes, the console) marks the player's speeds to be calculated again. Returns the factor on
// the player's start and stop.
static float AgilityStep(char* mover) {
	const cfg::Settings& c = g_set;
	g_acc.agility = 0.f;
	g_acc.agilityAccel = 1.f;
	if (!c.agilityEnable || !g_agilityOk || !(c.moveEnable || c.weightEnable)) {
		g_agiSeen = -1.f;
		return 1.f;
	}
	char* player = Player();
	if (!player || At<char*>(player, kActorMover) != mover || At<UInt32>(player, 0) != kVtblPlayer) return 1.f;
	float agility = ReadAgility(player + kActorAvOwner);
	if (g_agiSeen >= 0.f && agility != g_agiSeen) {
		Log("player's Agility %.0f -> %.0f at frame %u", g_agiSeen, agility, g_frameNo);
		if (c.moveEnable) g_speedDirty = true;
	}
	g_agiSeen = agility;
	float factor = c.weightEnable ? mv::AgilityAccelFactor(agility, c.agility.accelPerPoint) : 1.f;
	g_acc.agility = agility;
	g_acc.agilityAccel = factor;
	return factor;
}

// ---- step M3 (version 11): the turn toward the direction of travel (docs/movement-design.md, "M3")
static const char* const kTurnModeNames[] = { "off", "with the view", "the rule", "closing to the view", "reverse, the brake",
	"reverse, the turn" };

static bool TurnOn() { return g_set.turnEnable && g_set.probeTurn == 0 && g_turnByOk && g_talkOk; }

// Version 13. The engine's turn by an angle (0x931D30; the look code calls it for the mouse and the stick,
// eleven more callers) reads the look heading, adds its angle and writes the sum as the heading. For the
// player the look heading is the heading plus the seated rotation, which the engine expects to be zero
// while the player stands. With the view held there by the plugin, the sum would be the view plus the
// angle, written as the body's heading. This stands where that function called the look heading (the actor
// in ECX, its vtable in EDX, one stack argument, a float result) and makes the same call; for the player,
// while the seated rotation holds the plugin's value, the call is made with the seated rotation at zero.
// The function then turns the heading by its angle, as a script does, and the view is the heading plus the
// seated rotation whoever turned (move_math.h, ViewYaw). Every other call passes through unchanged. Called
// on any thread for other actors; for the player on the camera's thread.
typedef float (__thiscall* LookHeading_t)(char* actor, UInt32 arg);
static float __fastcall TurnByLookHook(char* actor, char* vtbl, UInt32 arg) {
	LookHeading_t look = At<LookHeading_t>(vtbl, kVirtLookHeading);
	if (actor != Player() || g_disabled || !g_turnHave) return look(actor, arg);
	float& seat = At<float>(actor, kPcSeatedRotation);
	float held = seat;
	seat = 0.f;
	float heading = look(actor, arg);
	seat = held;
	InterlockedIncrement(&g_acc.turnLook);
	return heading;
}

// The view as the game holds it now (move_math.h, ViewYaw). `placed` is set when the heading came with a
// new place: the caller then makes that heading the body's yaw.
static float TurnView(char* player, bool& placed) {
	float heading = At<float>(player, kRefHeading);
	placed = mv::HeadingMoved(heading, g_turnHave, g_turnHead) && mv::FarApart(&At<float>(player, kRefPos), g_turnPos);
	if (placed && g_set.logMove && g_turnPlacedLines++ < 20)
		Log("turn: placed at frame %u: the player is in another place with the heading %.4f (it was %.4f); body and view "
			"take it", g_frameNo, heading, g_turnHead);
	return mv::ViewYaw(heading, At<float>(player, kPcSeatedRotation), g_turnHave, g_turnHead, placed);
}

static UInt32 SitState(char* player) {
	return reinterpret_cast<UInt32(__thiscall*)(char*)>(At<UInt32>(kVtblPlayer + kVirtSitSleepState))(player);
}

// The body is the view's again: the view into the heading and zero into the seated rotation. Seated, the
// heading is the seat's (the engine's setter does nothing then), and a seated rotation the engine has
// written since the plugin's last write is the engine's.
// Version 15: the engine's setter also does nothing for a player who is knocked down or not alive
// (engine.h, kVirtSetRotation). Zero in the seated rotation then turned the view to the body (version 14's
// play: 40.6 degrees in the frame of a knockdown). So the heading is read back. When it is not the view, the
// view stays where it is: the seated rotation takes the angle from the heading to the view and the plugin
// goes on holding it. Returns false then, and the caller keeps the body as the plugin's (TurnKeep), so the
// next control frame tries again. With `must` (the layer goes off, and nothing would bring the body to the
// view later) the seated rotation becomes zero all the same.
static bool TurnRelease(char* player, float view, bool seated, bool must = false) {
	float& seat = At<float>(player, kPcSeatedRotation);
	bool foreign = g_turnHave && fabsf(mv::WrapPi(seat - g_turnWrote)) > 0.0001f;
	if (!seated) {
		SetHeading(player, view);
		float heading = At<float>(player, kRefHeading);
		float left = mv::WrapPi(view - heading);
		if (!must && fabsf(left) > mv::kHeadingMoved) {
			seat = left;
			g_turnWrote = left;
			g_turnHave = true;
			g_turnHead = heading;
			for (int i = 0; i < 3; i++) g_turnPos[i] = (&At<float>(player, kRefPos))[i];
			if (!g_turnKept && g_set.logMove && g_turnKeptLines++ < 20)
				Log("turn: at frame %u the engine did not take the heading (a knocked down or dead player): the body stays at "
					"%.4f and the view at %.4f, held in the seated rotation (%.5f)", g_frameNo, heading, mv::Wrap2Pi(view), left);
			g_turnKept = true;
			return false;
		}
	}
	if (!(seated && foreign)) seat = 0.f;
	g_turnHave = false;
	g_turnKept = false;
	return true;
}

// After a release the engine did not take: the body is where the heading is and stays the plugin's.
static void TurnKeep(char* player) {
	g_turn.own = true;
	g_turn.body = mv::Wrap2Pi(At<float>(player, kRefHeading));
}

// Version 14. The plugin's value back into a seated rotation another plugin has cut while the player stands
// (move_math.h, SeatCut: Stewie's Tweaks at a switch to first person). Called before the field is read for
// the view. The caller then goes on as the state asks, which in first person brings body and view together.
static void TurnUncut(char* player, UInt32 sit) {
	if (!g_turnHave || sit) return;
	float& seat = At<float>(player, kPcSeatedRotation);
	if (!mv::SeatCut(seat, g_turnWrote)) return;
	if (g_set.logMove && g_turnCutLines++ < 20)
		Log("turn: the seated rotation was cut to %.5f at frame %u (another plugin's limit for a seated player); the "
			"plugin's %.5f is put back", seat, g_frameNo, g_turnWrote);
	seat = g_turnWrote;
}

// After five faults: the view goes back to the body, with no call into the game.
static void TurnAbandon() {
	__try {
		char* player = Player();
		if (g_turnHave && player) At<float>(player, kPcSeatedRotation) = 0.f;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {}
	g_turn = mv::Turn();
	g_turnHave = false;
}

static bool TurnTogether(char* player, UInt32 sit, float* viewOut = nullptr);

// What the control frame decided, for the frame log, and one log line per change of the mode.
static void TurnNote(UInt32 word, float view) {
	int mode = g_turn.mode;
	g_acc.turnMode = mode;
	g_acc.turnWant = g_turn.want;
	g_acc.turnHold = g_turn.hold;
	if (mode == g_turnModeSeen) return;
	g_turnModeSeen = mode;
	if (g_set.logMove)
		Log("turn: %s at frame %u (word 0x%04X, view %.4f, body %.4f)", kTurnModeNames[mode], g_frameNo, word, view,
			g_turn.body);
}

// Version 20. The pad's part of a control frame, before the turn: whether the stick made this frame's word,
// and the left stick as the engine cut it. The pad state is the engine's own (engine.h, kPadLeftX): its input
// code fills it before the control function runs, and the control function builds the word from the same two
// values. Nothing is called and nothing is written. With [Turn] off this only fills the frame log's columns.
static void PadStep(UInt32 word) {
	g_padHave = g_padOk && At<UInt8>(kPadPresent) != 0;
	g_padX = g_padHave ? mv::StickAxis(At<short>(kPadLeftX)) : 0.f;
	g_padY = g_padHave ? mv::StickAxis(At<short>(kPadLeftY)) : 0.f;
	g_acc.stickX = g_padX;
	g_acc.stickY = g_padY;
	bool pad = mv::PadWord(word);
	g_acc.pad = pad ? 3 : 0;                 // TurnStep makes it 1 or 2 when its rule takes the word
	static bool seen = false;
	if (pad && !seen) {
		seen = true;
		Log("pad: the stick made the movement word at frame %u (word 0x%04X, stick %.2f %.2f%s)", g_frameNo, word, g_padX,
			g_padY, g_padHave ? "" : "; the pad state cannot be read");
	}
}

// Once per control frame, before the weight: reads the view and the player's state, moves the body's yaw
// (move_math.h, StepTurn), writes the heading and the seated rotation, and returns the word the weight
// layer and the engine are to see. The view comes from move_math.h, ViewYaw: the heading plus the seated
// rotation, whoever turned the heading since the last control frame (the engine's look code earlier in the
// same control function, through TurnByLookHook, or a script). Game memory is read and the engine's heading
// setter is called here; the caller holds the exception handler.
static UInt32 TurnStep(char* mover, UInt32 word) {
	const cfg::Settings& c = g_set;
	bool on = TurnOn();
	// with the layer off and nothing of it left in the game, nothing is read: version 10's control frame
	if (!on && !g_turn.own) {
		g_turn = mv::Turn();
		g_turnHave = false;
		TurnNote(word, 0.f);
		return word;
	}
	char* player = Player();
	char* proc = nullptr;
	// while a load runs or waits for its first camera frame, the state here is the one of the game before it
	// and the player's values are the save's
	bool valid = !g_resetPending && !g_loadRunning && player && At<char*>(player, kActorMover) == mover &&
		At<UInt32>(player, 0) == kVtblPlayer;
	if (valid) {
		proc = At<char*>(player, kActorProcess);
		valid = proc && At<UInt32>(proc, 0) == kVtblHighProcess && At<UInt32>(proc, kProcLevel) == 0;
	}
	if (!on || !valid) {
		// switched off while the body was turned: the view keeps its place and the body comes to it (version
		// 15: when the engine does not take the heading, the view goes to the body, since nothing holds it later)
		if (g_turn.own && valid) {
			UInt32 sitNow = SitState(player);
			TurnUncut(player, sitNow);
			bool placed = false;
			float view = TurnView(player, placed);
			TurnRelease(player, view, sitNow != 0, true);
		}
		g_turn = mv::Turn();
		g_turnHave = false;
		g_turnKept = false;
		TurnNote(word, 0.f);
		return word;
	}
	float& seat = At<float>(player, kPcSeatedRotation);
	UInt32 sit = SitState(player);
	TurnUncut(player, sit);
	if (g_turnHave && fabsf(mv::WrapPi(seat - g_turnWrote)) > 0.0001f) {
		InterlockedIncrement(&g_acc.turnBack);
		if (!sit && mv::SeatCleared(seat, g_turnWrote)) {
			// Version 15: the engine cleared the field of a standing player (engine.h, kSeatZero: a sit that ended
			// or failed, or a seat taken where the seat's call is not the plugin's). It expects zero there, so the
			// view is not meant to move: the plugin's value goes back, and body and view are put together as at the
			// seat's call. (Version 14 took the view as the heading, and it went to the body.)
			if (g_turnClearedLines++ < 20)
				Log("turn: at frame %u the seated rotation of the standing player was cleared (the plugin had written %.5f): "
					"the view stays and the body comes to it", g_frameNo, g_turnWrote);
			seat = g_turnWrote;
			TurnTogether(player, sit);
			if (g_turn.hold < mv::kSeatHold) g_turn.hold = mv::kSeatHold;
		}
		else {
			if (g_turnBackLines++ < 20)
				Log("turn: at frame %u the seated rotation held %.5f, the plugin had written %.5f (sit state %u); the view is "
					"taken as it is now", g_frameNo, seat, g_turnWrote, sit);
			g_turnWrote = seat;
		}
	}
	float heading = At<float>(player, kRefHeading);
	// A turned view the plugin did not write (the layer was switched on with one, or a save made with the
	// body turned was loaded: version 15): the body is taken as it stands and the rule goes on from there.
	if (!g_turn.own && !sit && fabsf(mv::WrapPi(seat)) > 0.0001f) {
		if (g_set.logMove && g_turnBackLines++ < 20)
			Log("turn: at frame %u a turned view is found that the plugin did not write (seated rotation %.5f, heading %.4f): "
				"body and view are taken as they are", g_frameNo, seat, heading);
		g_turn.own = true;
		g_turn.body = mv::Wrap2Pi(heading);
		g_turnHave = true;
		g_turnWrote = seat;
		g_turnHead = heading;
		for (int i = 0; i < 3; i++) g_turnPos[i] = (&At<float>(player, kRefPos))[i];
	}

	mv::TurnIn in;
	in.heading = heading;
	// version 13: others turned the heading by an angle since the plugin's last write (the engine's look code,
	// a script's recoil), and the view turned with it; a heading that came with a new place is the body's yaw
	// and the view
	if (mv::HeadingMoved(heading, g_turnHave, g_turnHead)) g_acc.turnMoved += mv::WrapPi(heading - g_turnHead);
	bool placed = false;
	in.view = TurnView(player, placed);
	if (placed && g_turn.own) mv::PlaceTurn(g_turn, heading);
	in.word = word;
	in.dt = At<float>(kTimeGlobal + kSecondsPassed);
	if (!(in.dt > 0.f)) in.dt = 0.f;
	if (in.dt > 0.1f) in.dt = 0.1f;
	char* im = At<char*>(kInterfaceManagerPtr);
	UInt32 pip = im ? At<UInt32>(im, kPipBoyMode) : 0;
	if (pip > 10) pip = 0;
	bool third = At<UInt8>(player, kPcThird) && At<UInt8>(player, kPcWantThird);
	in.snap = !third || sit || At<signed char>(proc, kProcKnocked) || At<UInt32>(player, kActorLifeState) ||
		At<UInt32>(kVatsMode) || At<UInt8>(kMenuVisible + kMenuDialog) || pip;
	bool weaponOut = At<UInt8>(proc, kProcWeaponOut) != 0;
	in.toView = (At<UInt8>(proc, kProcAiming) && weaponOut) || (word & (kMoveSwimming | kMoveFlying)) ||
		(At<UInt8>(player, kPcControls) & kControlsMovement) ||
		(c.turnStates == 0 && (!weaponOut || (word & kMoveSneaking)));
	int action = At<short>(proc, kProcAnimAction);
	in.attacking = action >= kAnimActionAttackFirst && action <= kAnimActionAttackLast;
	// The reverse brakes through the weight layer's stop, so it needs that layer managing the player (its
	// flag is still the one of the control frame before) and the ground.
	char* ctrl = At<char*>(proc, kProcCharCtrl);
	in.canBrake = c.weightEnable && g_weightActive && ctrl && At<UInt32>(ctrl, kCtrlState) == 0;
	if (c.weightEnable) in.v = g_weight.v;
	else in.v = mv::WantedSpeed(word, reinterpret_cast<float(__thiscall*)(char*)>(kGetWalkSpeed)(player),
		reinterpret_cast<float(__thiscall*)(char*)>(kGetRunSpeed)(player));
	in.runSpeed = g_runBase > 1.f ? g_runBase : c.runSpeed;
	// version 20: a word the pad's stick made. The stick's own angle is the direction when it can be read and
	// fits the word's direction bit; else the bit is the direction (four directions, as version 19 had them).
	in.pad = c.turnStick && mv::PadWord(word);
	if (in.pad) {
		float angle = 0.f;
		bool have = g_padHave && mv::StickAngle(g_padX, g_padY, angle);
		in.haveStick = have && mv::StickFits(word, angle);
		in.stick = angle;
		if (g_padHave && !in.haveStick && g_padMisfitLines++ < 20)
			Log("turn: at frame %u the stick (%.2f, %.2f) does not fit the pad's word 0x%04X; the word's own direction is "
				"taken", g_frameNo, g_padX, g_padY, word);
		g_acc.pad = in.haveStick ? 1 : 2;
	}

	mv::TurnOut out = mv::StepTurn(g_turn, c.turn, in);
	if (out.released) {
		if (!TurnRelease(player, in.view, sit != 0)) TurnKeep(player);
	}
	else if (g_turn.own) {
		if (fabsf(mv::WrapPi(heading - g_turn.body)) > 0.000001f) SetHeading(player, g_turn.body);
		seat = mv::WrapPi(in.view - g_turn.body);
		g_turnWrote = seat;
		g_turnHave = true;
		g_turnKept = false;
		g_turnHead = At<float>(player, kRefHeading);   // as the setter left it
		for (int i = 0; i < 3; i++) g_turnPos[i] = (&At<float>(player, kRefPos))[i];
	}
	TurnNote(word, in.view);
	return out.word;
}

// Body and view together outside the rule: the view into the heading and zero into the seated rotation
// (TurnRelease), and the turn's state as a control frame in such a state leaves it. The attack hold goes on.
// False when the engine did not take the heading (version 15): the view then stays in the seated rotation
// and the body stays the plugin's. `viewOut` gets the view.
static bool TurnTogether(char* player, UInt32 sit, float* viewOut) {
	bool placed = false;
	float view = TurnView(player, placed);
	bool together = TurnRelease(player, view, sit != 0);
	float hold = g_turn.hold;
	g_turn = mv::Turn();
	g_turn.hold = hold;
	g_turn.mode = mv::kT_View;
	if (!together) TurnKeep(player);
	g_acc.turnMode = g_turn.mode;
	g_acc.turnWant = -1.f;
	g_turnModeSeen = g_turn.mode;
	if (viewOut) *viewOut = view;
	return together;
}

// Version 14 (docs/movement-design.md, "M3", "The talk"). The engine keeps the player's seated rotation over
// a talk: 0x961D90 (the player's virtual +0x278) copies it into a global when the dialogue menu starts a
// talk and copies it back when the talk ends, so a seated player who had looked around looks there again
// afterwards. While the plugin holds the view, that field is the angle from the body to the view. The talk
// then puts the player in first person and turns the heading to the speaker, and the kept angle, written
// back at the end, turned the view away from the speaker by as much as the body had been turned (version
// 13's run: 180 degrees).
// TalkHook stands where that function calls the actor's part (0x961DCF), after the copy either way. At a
// start, while the seated rotation holds the plugin's value, body and view are put together there and then,
// before the engine's switch to first person (so a cut of the field at that switch finds zero), and what the
// engine kept becomes the seated rotation as it then is: zero for a standing player. At an end, a value the
// plugin holds is put back over the one the engine wrote. A talk of a seated player, and every talk while
// the plugin does not hold the view, pass as the engine made them. The dialogue menu runs on the camera's
// thread; a call on another thread is noted in the log.
static void OnTalk(char* player, bool start) {
	NoteThread(4, 0, "the player's talk call");
	if (g_resetPending || g_loadRunning || !g_turnHave || At<UInt32>(player, 0) != kVtblPlayer) return;
	float& seat = At<float>(player, kPcSeatedRotation);
	float& kept = At<float>(kTalkSeatKept);
	if (!start) {
		float engine = seat;
		seat = g_turnWrote;
		if (g_set.logMove && g_turnTalkLines++ < 20)
			Log("turn: a talk ends at frame %u while the plugin holds the view: the seated rotation stays %.5f (the engine "
				"wrote %.5f)", g_frameNo, seat, engine);
		return;
	}
	UInt32 sit = SitState(player);
	TurnUncut(player, sit);
	float body = At<float>(player, kRefHeading), was = kept, view = 0.f;
	TurnTogether(player, sit, &view);
	kept = seat;
	// version 15: no line when body and view were together already (the plugin holds the view whenever the
	// rule runs, also with nothing between the two)
	if (g_set.logMove && fabsf(mv::WrapPi(view - body)) > mv::kHeadingMoved && g_turnTalkLines++ < 20)
		Log("turn: a talk starts at frame %u with the body turned (view %.4f, body %.4f): body and view put together; the "
			"seated rotation the engine keeps over the talk was %.5f, now %.5f", g_frameNo, view, body, was, kept);
}

// Version 15 (docs/movement-design.md, "M3", "The seat"). When a standing player takes a seat, the
// furniture's activation writes zero into the seated rotation (engine.h, kSeatZero, at kSiteSeatZero), and
// the package that sits the player down gives the heading of the seat one or two frames later. While the
// plugin holds the view, that zero turned the view to the body for those frames (version 14's run: one frame
// of the camera looking the other way). SeatHook stands at that call: while the seated rotation holds the
// plugin's value, body and view are put together first, so the engine clears a field that is zero already,
// and the body stays with the view for kSeatHold while the engine sits the player down. Then it calls what
// stood there. The patch is not needed for [Turn]: without it the control frame's part does the same one
// frame later (TurnStep, SeatCleared).
static void OnSeat(char* player) {
	NoteThread(5, 0, "the seat's call in the furniture's activation");
	if (g_resetPending || g_loadRunning || !g_turnHave || At<UInt32>(player, 0) != kVtblPlayer) return;
	UInt32 sit = SitState(player);
	if (sit) return;
	TurnUncut(player, sit);
	if (fabsf(mv::WrapPi(At<float>(player, kPcSeatedRotation) - g_turnWrote)) > 0.0001f) return;   // not the plugin's value
	float body = At<float>(player, kRefHeading), view = 0.f;
	bool together = TurnTogether(player, sit, &view);
	if (g_turn.hold < mv::kSeatHold) g_turn.hold = mv::kSeatHold;
	if (g_set.logMove && fabsf(mv::WrapPi(view - body)) > mv::kHeadingMoved && g_turnSeatLines++ < 20)
		Log("turn: a seat is taken at frame %u with the body turned (view %.4f, body %.4f): %s", g_frameNo, view, body,
			together ? "body and view put together before the engine clears the seated rotation"
			: "the engine did not take the heading");
}

typedef void(__thiscall* SeatZero_t)(char* player);
static void __fastcall SeatHook(char* player, void*) {
	if (!g_disabled && player && player == Player()) {
		__try { OnSeat(player); }
		__except (EXCEPTION_EXECUTE_HANDLER) { Fault("the seat's call", GetExceptionCode()); }
	}
	reinterpret_cast<SeatZero_t>(g_nextSeat)(player);
}

typedef UInt32(__thiscall* ActorTalk_t)(char* actor, UInt32 start);
static UInt32 __fastcall TalkHook(char* actor, void*, UInt32 start) {
	if (!g_disabled && actor && actor == Player()) {
		__try { OnTalk(actor, start != 0); }
		__except (EXCEPTION_EXECUTE_HANDLER) { Fault("the talk call", GetExceptionCode()); }
	}
	return reinterpret_cast<ActorTalk_t>(g_nextTalk)(actor, start);
}

// Version 17, the getting up (docs/movement-design.md, "M3", "The getting up"). Once per camera frame. While
// the player is knocked down, in the chosen view third person, the engine's heading setter does nothing, so a
// heading that differs from the one of the camera frame before, at the same place, is the engine's own turn of
// the body: it writes the way the body came to lie when the character starts to get up (version 15's run: the
// frame the knocked state goes from 5 to 6; +88.16, -4.43 and -14.9 degrees). The view turned by that angle in
// one frame. Here the angle is given back: the seated rotation takes it off, and so does the look heading
// UpdateCamera stored at its start for this frame (engine.h, kLookHeading), from which the engine builds this
// frame's camera after the world FOV call. The plugin then holds the view as after a release the engine did
// not take (TurnRelease): the body stays the plugin's, the control frames try the heading again, and once the
// player is up the rule goes on with the body turned.
// Not changed: a player who is not alive, [Turn] off, and [Turn] bGetUpKeepsView = 0, which is version 16.
// A knockdown that starts in first person: the engine shows it in third person (the wanted view is third
// person from the fall until the player is up; version 17's take, reference/wildcard/p4/v17/knock/first90), so
// the rule acts there as well, and back in first person the view is where it was.
static void TurnGetUp(char* player, Frame& f, UInt32 sit) {
	const Snap& s = f.s;
	if (!(g_set.turnGetUp && TurnOn() && s.procOk && s.knocked && s.wantThird && !s.life && !sit)) {
		g_getUpHave = false;
		return;
	}
	float heading = At<float>(player, kRefHeading);
	float turn = g_getUpHave ? mv::GetUpTurn(heading, g_getUpHead, s.pos, g_getUpPos) : 0.f;
	g_getUpHave = true;
	g_getUpHead = heading;
	for (int i = 0; i < 3; i++) g_getUpPos[i] = s.pos[i];
	if (turn == 0.f) return;
	float& seat = At<float>(player, kPcSeatedRotation);
	float& look = At<float>(kLookHeading);
	float seatWas = seat;
	seat = mv::GetUpSeat(seatWas, turn);
	look = mv::Wrap2Pi(look - turn);
	g_turnWrote = seat;
	g_turnHave = true;
	g_turnHead = heading;
	for (int i = 0; i < 3; i++) g_turnPos[i] = s.pos[i];
	g_turnKept = true;
	TurnKeep(player);
	f.getUp = turn;
	if (g_set.logMove) {
		// the row shows what the engine builds this frame's camera from
		f.mv.seatRot = seat;
		f.mv.viewYaw = look;
	}
	if (g_turnGetUpLines++ < 20)
		Log("turn: at frame %u the engine turned the body of the knocked down player by %.2f degrees (heading %.4f, knocked "
			"state %d): the view stays at %.4f, the seated rotation goes from %.5f to %.5f", f.n, turn * 180.f / mv::kPi,
			heading, s.knocked, look, seatWas, seat);
}

// The camera frame's part. The control frames do the work. This puts body and view together when camera
// frames come without control frames (a state the control function does not run in), and it is where a
// loaded save's turned view is looked at.
// Version 15, the load (docs/movement-design.md, "M3", "The load"). The engine saves the seated rotation, so
// a save made with the body turned holds the body's heading and the angle to the view. Camera frames come
// while a load runs, with the save's values already in the player: nothing is done in them (g_loadRunning,
// set when xNVSE says a load starts). In the first camera frame after the load's reset: with [Turn] on, the
// saved body and view stay, and the next control frame takes them as they are; with [Turn] off, the body is
// turned to the saved view. Versions 11 to 14 wrote zero there, so the view started behind the body, up to
// 180 degrees from where it looked at the save; and a camera frame inside a load could take the save's
// heading for a door's.
static void TurnFrame(char* player, Frame& f) {
	const Snap& s = f.s;
	if (!s.vtblOk || g_loadRunning) return;
	float& seat = At<float>(player, kPcSeatedRotation);
	UInt32 sit = s.sitCall;
	if (g_turnAfterLoad) {
		g_turnAfterLoad = false;
		if (!g_set.probeTurn && !sit && fabsf(mv::WrapPi(seat)) > 0.0001f) {
			float was = seat, heading = At<float>(player, kRefHeading), view = mv::Wrap2Pi(heading + was);
			if (TurnOn())
				Log("turn: after the load the seated rotation is %.5f and the player is not seated (the save was made with the "
					"body turned): the view %.4f and the body %.4f stay as saved", was, view, heading);
			else {
				SetHeading(player, view);
				seat = 0.f;
				bool taken = fabsf(mv::WrapPi(view - At<float>(player, kRefHeading))) <= mv::kHeadingMoved;
				Log("turn: after the load the seated rotation is %.5f and the player is not seated, with [Turn] off: %s", was,
					taken ? "the body is turned to the saved view and the seated rotation is 0"
					: "the engine did not take the heading; the seated rotation is 0 and the view starts behind the body");
			}
		}
	}
	g_turnQuiet = f.mv.moverCalls ? 0 : g_turnQuiet + 1;
	// version 14: a cut of the plugin's value is undone in the first camera frame, control frame or not
	TurnUncut(player, sit);
	// version 17: the engine's turn of a knocked down player's body is given back to the view
	TurnGetUp(player, f, sit);
	// version 15: while the engine does not take the heading there is nothing to put together
	if (!g_turn.own || f.mv.moverCalls || g_turnKept) return;
	bool snap = !s.third || !s.wantThird || s.vats || s.dialog || s.pip || s.life || s.knocked || sit;
	if (!snap && g_turnQuiet < 2) return;
	bool together = TurnTogether(player, sit);
	f.mv.turnMode = g_turn.mode;
	if (g_set.logMove && together)
		Log("turn: body and view put together in the camera frame at frame %u (%s)", f.n,
			snap ? "a state in which the body is the view" : "no control frame came");
}

// Step M2, once per control frame: reads the player's state, moves the current speed and returns the word
// the engine is to see. Game memory is read here; the caller holds the exception handler. `accelFactor`
// is the Agility factor on the start and the stop (1 without one).
static UInt32 WeightStep(char* mover, UInt32 word, float accelFactor) {
	const cfg::Settings& c = g_set;
	InterlockedExchange(&g_weightActive, 0);
	char* player = Player();
	int why = kWhy_Managed;
	float walk = 0.f, run = 0.f, dt = 0.f, aimMult = 1.f;
	bool aiming = false;
	if (!c.weightEnable) why = kWhy_Off;
	else if (!player || At<char*>(player, kActorMover) != mover || At<UInt32>(player, 0) != kVtblPlayer) why = kWhy_NoPlayer;
	else {
		char* proc = At<char*>(player, kActorProcess);
		char* ctrl = nullptr;
		if (!proc || At<UInt32>(proc, 0) != kVtblHighProcess || At<UInt32>(proc, kProcLevel) != 0) why = kWhy_NoPlayer;
		else ctrl = At<char*>(proc, kProcCharCtrl);
		if (!why && !ctrl) why = kWhy_NoPlayer;
		if (!why) {
			// the engine's own speeds for this frame (the sprint's perk is in the run speed)
			walk = reinterpret_cast<float(__thiscall*)(char*)>(kGetWalkSpeed)(player);
			run = reinterpret_cast<float(__thiscall*)(char*)>(kGetRunSpeed)(player);
			dt = At<float>(kTimeGlobal + kSecondsPassed);
			if (!(dt > 0.f)) dt = 0.f;
			if (dt > 0.1f) dt = 0.1f;
			double now = Now();
			bool afterBreak = g_lastMoverT < 0.0 || now - g_lastMoverT > kMoverBreak;
			g_lastMoverT = now;
			// The air. A jump counts at once (controller state 1 at take-off); leaving the ground without one
			// counts after kAirGrace, so the single frames off the ground on rough terrain change nothing.
			UInt32 cs = At<UInt32>(ctrl, kCtrlState);
			if (cs == 0) {
				g_airFor = 0.f;
				g_inAir = false;
			}
			else {
				g_airFor += dt;
				if (cs == 1 || g_airFor > kAirGrace) g_inAir = true;
			}
			UInt32 sit = reinterpret_cast<UInt32(__thiscall*)(char*)>(At<UInt32>(kVtblPlayer + kVirtSitSleepState))(player);
			if (afterBreak) why = kWhy_Break;
			else if (g_inAir) why = kWhy_Air;
			else if (word & (kMoveSwimming | kMoveFlying)) why = kWhy_Swim;
			else if (sit) why = kWhy_Seated;
			else if (At<signed char>(proc, kProcKnocked)) why = kWhy_Knocked;
			else if (At<UInt32>(player, kActorLifeState)) why = kWhy_Dead;
			else if (At<UInt32>(kVatsMode)) why = kWhy_Vats;
			else if (At<UInt8>(player, kPcControls) & kControlsMovement) why = kWhy_Controls;
			// moving while aiming: a share of the walk speed by weapon class
			if (At<UInt8>(proc, kProcAiming) && At<UInt8>(proc, kProcWeaponOut)) {
				aiming = true;
				char* entry = At<char*>(proc, kProcWeaponInfo);
				char* form = entry ? At<char*>(entry, 8) : nullptr;
				if (form && At<UInt8>(form, kFormType) == kFormTypeWeapon) {
					int cls = cam::ClassOf(At<UInt8>(form, kWeapType));
					if (cls == cam::kClass_Pistol) aimMult = c.aimMovePistol;
					else if (cls == cam::kClass_Rifle) aimMult = c.aimMoveRifle;
				}
			}
		}
	}
	if (why != g_weightWhy) {
		if (c.logMove && c.weightEnable)
			Log("weight: %s at frame %u (word 0x%04X, v %.1f)", kWeightWhy[why], g_frameNo, word, g_weight.v);
		g_weightWhy = why;
	}
	float engine = mv::WantedSpeed(word, walk, run);
	UInt32 out = word;
	float w = engine;
	if (why == kWhy_Managed) {
		w = engine * aimMult;
		out = mv::StepWeight(g_weight, accelFactor != 1.f ? mv::ScaleWeight(c.weight, accelFactor) : c.weight, word, w,
			g_runBase, dt, aiming);
		InterlockedExchange(&g_weightActive, 1);
	}
	else if (why == kWhy_Off) {
		g_weight = mv::Weight();
		g_weight.state = mv::kW_Off;
	}
	else mv::FollowEngine(g_weight, word, engine, why == kWhy_Air ? mv::kW_Air : mv::kW_Other);
	g_acc.w = w;
	g_acc.v = g_weight.v;
	g_acc.state = g_weight.state;
	return out;
}

// PlayerMover::SetMovementFlags(word): the only place the keyboard's movement reaches the engine. Returns
// the word the engine is to see.
static UInt32 __stdcall OnMoverWord(char* mover, UInt32 word) {
	if (g_disabled) return word;
	NoteThread(1, 0, "PlayerMover::SetMovementFlags");
	InterlockedIncrement(&g_acc.moverCalls);
	UInt32 out = word;
	__try {
		ProbeTurnStep(mover, word);
		PadStep(word);
		UInt32 turned = TurnStep(mover, word);
		out = WeightStep(mover, turned, AgilityStep(mover));
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		Fault("the mover call", GetExceptionCode());
		InterlockedExchange(&g_weightActive, 0);
		out = word;
	}
	g_acc.wordIn = word;
	g_acc.wordOut = out;
	return out;
}

static __declspec(naked) void MoverHook() {
	__asm {
		pushad
		pushfd
		push dword ptr [esp + 0x28]          // the word: the call's one argument
		push ecx                             // the mover
		call OnMoverWord
		mov dword ptr [esp + 0x28], eax
		popfd
		popad
		jmp dword ptr [g_nextMover]
	}
}

// Actor::PickAnimations, at each of its twelve call sites.
static void __stdcall OnPick(int site, char* actor) {
	if (g_disabled || !g_set.logMove) return;
	if (actor == Player()) {
		NoteThread(2, 0, "Actor::PickAnimations");
		InterlockedIncrement(&g_acc.pickCalls);
		_InterlockedOr(&g_acc.pickSites, 1L << site);
		return;
	}
	if (!g_watch && MovingPerson(actor)) InterlockedCompareExchange(&g_watch, reinterpret_cast<LONG>(actor), 0);
	bool watched = actor && actor == reinterpret_cast<char*>(g_watch);
	NoteThread(2, watched ? 1 : 2, "Actor::PickAnimations");
	if (watched) {
		InterlockedIncrement(&g_acc.npcPick);
		_InterlockedOr(&g_acc.npcPickSites, 1L << site);
	}
}

#define PICK_HOOK(n) \
	static __declspec(naked) void PickHook##n() { \
		__asm pushad \
		__asm pushfd \
		__asm push ecx \
		__asm push n \
		__asm call OnPick \
		__asm popfd \
		__asm popad \
		__asm jmp dword ptr [g_nextPick + 4 * n] \
	}
PICK_HOOK(0) PICK_HOOK(1) PICK_HOOK(2) PICK_HOOK(3) PICK_HOOK(4) PICK_HOOK(5)
PICK_HOOK(6) PICK_HOOK(7) PICK_HOOK(8) PICK_HOOK(9) PICK_HOOK(10) PICK_HOOK(11)
typedef void (*Thunk_t)();
static const Thunk_t kPickHooks[kPickCount] = { &PickHook0, &PickHook1, &PickHook2, &PickHook3, &PickHook4, &PickHook5,
	&PickHook6, &PickHook7, &PickHook8, &PickHook9, &PickHook10, &PickHook11 };

// The speed reads inside PickAnimations (Actor::GetWalkSpeed and GetRunSpeed). Returns the speed the
// engine is to use for the animation's pace: the player's current speed while step M2 manages the player,
// the engine's own otherwise and for every other actor.
static float __stdcall OnSpeedRead(int site, char* actor, float value) {
	(void)site;
	if (g_disabled) return value;
	if (g_weightActive && actor == Player()) {
		float v = g_weight.v;
		value = v > kMinPaceSpeed ? v : kMinPaceSpeed;
	}
	if (!g_set.logMove) return value;
	int who = WhoIs(actor);
	NoteThread(3, who, "a speed read in PickAnimations");
	if (who == 0) {
		InterlockedIncrement(&g_acc.speedReads);
		g_acc.speedRead = value;
	}
	else if (who == 1) {
		InterlockedIncrement(&g_acc.npcReads);
		g_acc.npcSpeedRead = value;
	}
	return value;
}

#define SPEED_HOOK(n) \
	static __declspec(naked) void SpeedHook##n() { \
		__asm push ecx \
		__asm call dword ptr [g_nextSpeed + 4 * n] \
		__asm pop ecx \
		__asm sub esp, 4 \
		__asm fstp dword ptr [esp] \
		__asm push ecx \
		__asm push n \
		__asm call OnSpeedRead \
		__asm ret \
	}
SPEED_HOOK(0) SPEED_HOOK(1) SPEED_HOOK(2) SPEED_HOOK(3) SPEED_HOOK(4)
static const Thunk_t kSpeedHooks[kSpeedReadCount] = { &SpeedHook0, &SpeedHook1, &SpeedHook2, &SpeedHook3, &SpeedHook4 };

// ---- step F3 (version 21): the engine's group strategies (engine.h, "the engine's group strategies")
// The group's strategy update may run on another thread than the camera frame (not read which threads call
// it), so this part keeps no state but the log's, behind a lock, and reads the settings only.
static UInt32 g_nextGroupUpdate = 0, g_nextFlankMax = 0, g_nextAmbushMax = 0, g_nextAdvanceCanStart = 0;
static UInt32 g_nextAdvanceGoesOn = 0;
static volatile DWORD g_squadProbeThread = 0;   // the thread on which the plugin itself asks Flank's start test
static int g_squadOrderLines = 0;
static bool g_squadUpdateOk = false, g_squadFlankOk = false, g_squadAmbushOk = false;
static bool g_squadGoesOnOk = false;       // version 23: Advance's go-on test (a vtable entry) is the plugin's
static bool g_squadMixedOk = false;        //   and 0x9899A0 starts as read from the game: the plugin may call it
static bool g_squadReady = false;          // the game's start is over: the setting may be written
static bool g_squadIniOk = false;          // the setting stands at its address under its name
static int g_squadIniFound = -1;           // its value before the plugin's first write
static bool g_squadIniHeld = false;        // the plugin wrote the 0 that stands there
static bool g_squadOff = false;            // three faults in this part: it passes everything through
static int g_squadFaults = 0;
static FILE* g_squadCsv = nullptr;
static CRITICAL_SECTION g_squadLock;
static int g_squadGateLines = 0, g_squadChangeLines = 0;
struct SquadSeen { char* group; double last; int strategy; bool forced; };
static SquadSeen g_squadSeen[32];
const int kSquadMaxMembers = 64;           // a group with more members is logged up to here
// version 23, both behind g_squadLock (SquadMarkSet)
struct SquadMark { char* group; double seen; };
static SquadMark g_squadLeftOut[8];        // groups the guard left out (for one log line per group)
static SquadMark g_squadSmall[16];         // groups whose running advance started with fewer than three members
const double kSquadStale = 10.0;           // a left-out group not seen for this long gets its log line again
static int g_squadLeftOutLines = 0, g_squadSmallLines = 0;
// version 25: the ratio gate (engine.h, "The ratio gate") and the memory of men who fled (g_fled behind g_squadLock)
static UInt32 g_nextRatioGate = 0;
static sq::Fled g_fled[32];
static int g_weighLines = 0, g_weighDueLines = 0;
static volatile LONG g_weighOpened = 0, g_weighDue = 0;   // for the exit line
// version 26: the flight place (engine.h, "The flight place"), the man's home and the rally (g_flights behind
// g_squadLock)
static UInt32 g_nextFleeFind = 0, g_nextFleeDirect = 0;
static sq::Flight g_flights[32];
static int g_flightLines = 0, g_rallyLines = 0, g_rallyGateLines = 0;
static volatile LONG g_flightAnswers = 0, g_flightHomes = 0, g_ralliesStarted = 0;   // for the exit line
// version 27: answers given no place (bNoPlaceFight), rallies whose weigh was made due after the start, gate answers
static volatile LONG g_flightNoPlace = 0, g_rallyDueLater = 0;
static int g_rallyDueLines = 0;
const double kFlightLineGap = 2.0;           // s: the same answer for the same man in the same fight gets no line within it
// version 30: F10, the flight decision (f10_math.h). g_men and g_orders behind g_squadLock; the table is filled once at
// DeferredInit and only read after that.
static f10::Man g_men[96];
static f10::Order g_orders[16];
static f10::Table g_f10Table;
static UInt32 g_nextRatioTest[kRatioTestSites] = { 0, 0, 0 };
static volatile LONG g_testAnswers[kRatioTestSites], g_testF10[kRatioTestSites], g_testDiffer[kRatioTestSites];
static double g_testLineAt = -1e9;
static int g_f10Lines = 0, g_f10RepoLines = 0, g_f10NoTableLines = 0, g_f10TestLines = 0;
static int g_orderLines = 0, g_scriptGateLines = 0;
static volatile LONG g_f10Verdicts = 0, g_f10GiveWay = 0, g_repoStarts = 0, g_repoRefusals = 0, g_scriptOrders = 0;
static volatile LONG g_holdDropped = 0, g_holdRaised = 0;   // version 33: moves with fire dropped, plain attacks raised
static int g_holdLines = 0;
static UInt32 g_nextCost[2] = { 0, 0 };                      // version 33: the cost calls' previous targets
// version 42: [Tactics]. The stamps and the range lines' table behind g_squadLock
static UInt32 g_nextMeleeCost[kMeleeCostSites] = { 0, 0 }, g_nextRange[kRangeSites] = { 0, 0 };
static tac::Stamp g_rushStamps[64];
static UInt32 g_rangeSeen[kRangeSites][64];
static int g_rangeSeenCount[kRangeSites] = { 0, 0 };
static int g_tacLines = 0, g_tacPlaceLines = 0;
static volatile LONG g_blowsRefused = 0, g_hidePlaces = 0, g_rangesCut = 0;   // for the exit line
// version 43: the grenade costs' previous targets, and the pairs the sight formula's call looks for, one place for each
// place of g_men: the man and his target at his last verdict. Written behind g_squadLock, read without it: a pair read
// while it changes is checked again behind the lock (SightNotePair).
static UInt32 g_nextThrownCost[kThrownCostSites] = { 0, 0, 0 };
static volatile LONG g_grenadesRefused = 0;
struct SightPairWatch { volatile LONG man, target; };
static SightPairWatch g_sightPairs[_countof(g_men)] = {};
static bool SightCanNote();                     // the sight formula's call is the plugin's and gives the pair
// version 44: the ground and the patterns. The gangs, their draws' seed and the second's view tests behind g_squadLock
static tac::Gang g_gangs[32];
static unsigned g_gangSeed = 0;
static LONG g_raySecond = -1;
static int g_rayCount = 0;
static bool g_groundTried = false, g_viewOk = false, g_heightOk = false, g_coverOk = false;   // the functions' first bytes
static bool g_groundOff = false;                // three faults in the ground's engine calls
static volatile LONG g_groundFaults = 0;
static int g_groundLines = 0, g_patternLines = 0;
static volatile LONG g_groundSearches = 0, g_groundRays = 0, g_groundPlaces[tac::kSources], g_groundTaken = 0,
	g_groundArrived = 0, g_groundFailed = 0, g_groundSeen = 0, g_groundGaveUp = 0, g_groundHops = 0,
	g_patternsDrawn[tac::kPatterns], g_gangGoes = 0;   // for the exit line
// version 45: the shooter's place. g_roleWatch, one place for each place of g_men, is what the world state's call reads without
// a lock: the man with a role of the plugin's, and the plugin's clock in ms until which it holds (his last verdict + fFresh)
static UInt32 g_nextCoverFind = 0, g_nextRole = kStateItem90;
static bool g_shootTried = false, g_coverFindOk = false, g_roleOk = false, g_worldSetOk = false;
static bool g_shootOff = false;                 // three faults in its code
struct RoleWatch { volatile LONG man, until; };
static RoleWatch g_roleWatch[_countof(g_men)] = {};
static volatile LONG g_shootFaults = 0, g_rolesGiven[3], g_roleEnds[tac::kRoleEnds], g_rolesTaken = 0, g_rolesSet = 0,
	g_shotPlaces[4], g_shotNothing = 0, g_shotRays = 0;   // for the exit line
static int g_roleLines = 0, g_shotLines = 0;
static bool ShootOn() {
	return g_set.f10.on && (g_set.tactics.flankPlace || g_set.tactics.highGround) && !g_shootOff && !g_squadOff && !g_disabled;
}
// The plugin may give a role: both calls are its own, the setter and the view test are as read.
static bool RolesCan() { return ShootOn() && g_coverFindOk && g_roleOk && g_worldSetOk && g_viewOk; }
static bool GroundOn() {
	return g_set.f10.on && g_set.tactics.hold && g_set.tactics.ground && !g_groundOff && !g_squadOff && !g_disabled;
}
// version 48: the hop's ask
static UInt32 g_nextHideExecute = kHideExecute;
static bool g_hopTried = false, g_hopSlotOk = false, g_hideFnOk = false;
static bool g_hopOff = false;                   // three faults in its code
static volatile LONG g_hopFaults = 0, g_restsSet = 0;   // for the exit line
static int g_restLines = 0;
static bool HopsOn() {
	return g_set.tactics.hops && g_set.tactics.patterns && g_hopSlotOk && !g_hopOff && GroundOn();
}
static NVSECommandTableInterface* g_cmdTable = nullptr;
static CmdExecute_t g_nextStartCombat = nullptr;
static UInt32* g_startCombatEntry = nullptr;     // the execute pointer in xNVSE's table
const int kF10Targets = 32;                     // the group's targets a verdict takes (the rest are left out)
// version 34: F7, rivals (rival_math.h). Behind g_squadLock: the candidates, the men F10 judged lately (for [Rival]
// iDebugMake), the rivals that make their last stand. The table is filled once like F10's and only read after that.
static rival::Candidate g_cands[rival::kCandidates];
static rival::Candidate g_judged[16];
static UInt32 g_lastStand[rival::kSlots];
static int g_lastStandCount = 0;
static rival::Table g_rivalTable;
static bool g_rivalTableOk = false, g_rivalTableTried = false;
static volatile LONG g_playerTargetMs = 0;      // Now() in ms + 1 at the last group update that listed the player as a target
static volatile LONG g_candNotes = 0;           // for the exit line
static int g_rivalLines = 0;                    // log lines under [Rival] bLog (at most 2000)
// version 47 (docs/feature-plan.md, F7, "Version 47, to build: the wider rivals", step 2): the on-sight test. The answer lies
// in the man's record (f10_math.h, Man.sight) behind g_squadLock; g_sightAsk: a man of g_judged waits for it; g_onSightOff:
// the read faulted once, so the test and the bands beyond version 41's six are off until the game ends.
static volatile LONG g_sightAsk = 0;
static volatile LONG g_onSightOff = 0;
static bool SightTest() { return g_set.rival.onSight && !g_onSightOff; }
// version 39 (docs/feature-plan.md, F11, "Decided", item 3): the rival's escape. Behind g_squadLock: the running escape
// (ref 0: none) and the last start; the copy of the rival slots F10Judge reads (written by RivalSetLastStand on the main
// thread, as the last-stand list): the free slots and the out rivals under iRankMax, who have their own. g_giveWay: the
// table's kinds named in sGiveWayKinds, written at the reads of the settings and of the table.
// Version 40 (F11, "The weak man's escape, decided"): the running escape keeps his distance from the player at its start
// and his nearest since (-1: not in the player's space); g_groups, the groups' records (f10_math.h, Group), noted at each
// group update; g_escForce, the man iDebugMake 3 picked (0: none) and when; g_groupSeeds, a count that makes each new
// group record's seed.
struct EscapeRun {
	UInt32 ref;
	const void* state;
	double start, lastStart;
	int kind;
	bool own;                                   // a returned rival with his own slot
	float startDist, nearest;
};
static EscapeRun g_escape = { 0, nullptr, -1e9, -1e9, -1, false, -1.f, -1.f };
static int g_freeSlots = 0;
static UInt32 g_ownSlot[rival::kSlots];
static int g_ownSlotCount = 0;
static bool g_giveWay[f10::kMaxKinds];
static volatile LONG g_escStarts = 0, g_escEnds[6], g_escRefused[f10::kEscCounted], g_escDecisions = 0;
static volatile LONG g_escCornered = 0;   // version 41, fourth build: men who stayed out and were cornered
static int g_escLines = 0;
static f10::Group g_groups[32];
static unsigned g_groupSeeds = 0;
static UInt32 g_escForce = 0;
static double g_escForceAt = -1e9;
static bool IsOwnSlot(UInt32 ref) {   // behind g_squadLock
	for (int k = 0; k < g_ownSlotCount; k++)
		if (g_ownSlot[k] == ref) return true;
	return false;
}
// Version 41 (F11, "Version 41, to build: the man who got away keeps away", step 1): the originals that stay in the world
// while their record is away (state kAway, put kPutStays), with the rival's name; written by RivalSetLastStand beside
// g_ownSlot, behind g_squadLock.
struct StayCopy { UInt32 ref; char name[rival::kNameLen]; };
static StayCopy g_stay[rival::kSlots];
static int g_stayCount = 0;
static const StayCopy* StayingFind(UInt32 ref) {   // behind g_squadLock
	for (int k = 0; ref && k < g_stayCount; k++)
		if (g_stay[k].ref == ref) return &g_stay[k];
	return nullptr;
}

static void SquadFault(const char* where, DWORD code) {
	g_squadFaults++;
	Log("SQUAD FAULT %d in %s: exception 0x%08X at frame %u", g_squadFaults, where, code, g_frameNo);
	if (g_squadFaults == 3) {
		g_squadOff = true;
		Log("[Squad] is OFF after three faults: its calls pass through, the engine's setting goes back");
		// version 23: at once and on this thread, not at the camera frame's next check. Without the guard the
		// engine must not pick: its pick cannot read the player's group.
		SquadApply("three faults");
	}
}

static const char* StrategyName(int type) {
	static const char* const names[] = { "fall back", "advance", "flank", "ambush" };
	return type >= 0 && type < 4 ? names[type] : type == -1 ? "none" : "unknown";
}

typedef char*(__thiscall* GetController_t)(char* actor);
static char* MemberState(char* actor, char** controllerOut = nullptr) {
	if (controllerOut) *controllerOut = nullptr;
	if (!actor) return nullptr;
	char* controller = reinterpret_cast<GetController_t>(At<UInt32>(At<UInt32>(actor, 0) + kVirtCombatController))(actor);
	if (controllerOut) *controllerOut = controller;
	return controller ? At<char*>(controller, kControllerState) : nullptr;
}

static UInt32 MemberCount(char* group, char*& data) {
	data = At<char*>(group, kGroupMembers + kArrayData);
	UInt32 count = At<UInt32>(group, kGroupMembers + kArrayCount);
	return data && count <= 4096 ? count : 0;     // a count beyond that is not a member list
}

// The highest detection level any member of the group has of its target, over the members the engine's own
// loop takes (0x9905A0: every member with a combat controller). INT_MIN with no such member.
static int SquadMaxDetection(char* group, int& members) {
	int best = INT_MIN;
	members = 0;
	char* data;
	UInt32 count = MemberCount(group, data);
	for (UInt32 i = 0; i < count; i++) {
		char* state = MemberState(At<char*>(data, i * kMemberSize + kMemberActor));
		if (!state) continue;
		members++;
		int v = At<int>(state, kStateDetection);
		if (v > best) best = v;
	}
	return best;
}

// Version 23: the members as the pick's info block takes them (engine.h, "The pick's info block"). `whole`:
// every member has an actor, a combat controller and a combat state, which is what 0x990320 reads with no
// test. `counted`: members whose state is not "out"; `guns`: of those, the ones whose longest reach is a
// gun's (the info block's first list). `lacking`: the first member without a state, by its ref id.
struct SquadCount { UInt32 members; int counted, guns; bool whole; UInt32 lacking; };
static void SquadCountMembers(char* group, SquadCount& c) {
	c.counted = 0; c.guns = 0; c.whole = true; c.lacking = 0;
	char* data;
	c.members = MemberCount(group, data);
	for (UInt32 i = 0; i < c.members; i++) {
		char* actor = At<char*>(data, i * kMemberSize + kMemberActor);
		char* state = MemberState(actor);
		if (!state) {
			if (c.whole) c.lacking = actor ? At<UInt32>(actor, kFormRefId) : 0;
			c.whole = false;
			continue;
		}
		if (At<UInt8>(state, kStateOut)) continue;
		c.counted++;
		if (!(At<float>(state, kStateRangeGun) < At<float>(state, kStateRangeAll))) c.guns++;
	}
}

// A list of groups (g_squadLeftOut, g_squadSmall). SquadMarkSet puts a group in (or renews it), or takes it
// out; it gives back whether the group was in the list and seen there within the last kSquadStale seconds by
// the clock. A new group takes an empty place, or the place of the entry seen longest ago. SquadMarkHas
// renews the entry's time. No entry runs out by itself: a game that stands still in a menu keeps its marks
// (step 4, fight D: the cue box stood for 85 s one second after the advance had started). An entry of a
// group that is gone does no harm: a new group at the same address writes its own mark at its advance's start.
static bool SquadMarkSet(SquadMark* list, int size, char* group, bool in) {
	double t = Now();
	bool was = false;
	EnterCriticalSection(&g_squadLock);
	SquadMark* slot = nullptr;
	SquadMark* spare = &list[0];
	for (int i = 0; i < size; i++) {
		if (list[i].group == group) { slot = &list[i]; break; }
		if (!spare->group) continue;              // an empty place is found already
		if (!list[i].group || list[i].seen < spare->seen) spare = &list[i];
	}
	if (slot) was = t - slot->seen <= kSquadStale;
	if (in) {
		if (!slot) slot = spare;
		slot->group = group;
		slot->seen = t;
	} else if (slot) slot->group = nullptr;
	LeaveCriticalSection(&g_squadLock);
	return was;
}
static bool SquadMarkHas(SquadMark* list, int size, char* group) {
	double t = Now();
	bool has = false;
	EnterCriticalSection(&g_squadLock);
	for (int i = 0; i < size; i++) {
		if (list[i].group != group) continue;
		has = true;
		list[i].seen = t;
		break;
	}
	LeaveCriticalSection(&g_squadLock);
	return has;
}

// The guard (version 23). True: the engine's strategy update may run for this group. While the engine picks
// strategies, a group of two or more with a member the info block cannot take is left out; the engine does
// nothing for a group of one anyway. A strategy such a group still holds (only the console can have started
// one) is cleared the way 0x98D1A0 clears it for a group of one.
static bool SquadEnginePicks() { return g_squadIniOk && At<UInt8>(kIniNoGroupStrategies + kIniValue) == 0; }
static bool SquadGuard(char* group) {
	if (!SquadEnginePicks()) return true;
	SquadCount c;
	SquadCountMembers(group, c);
	if (c.members < 2 || c.whole) return true;
	if (At<char*>(group, kGroupStrategy)) At<char*>(group, kGroupStrategy) = nullptr;
	if (At<UInt8>(group, kGroupStrategyForced)) At<UInt8>(group, kGroupStrategyForced) = 0;
	bool told = SquadMarkSet(g_squadLeftOut, _countof(g_squadLeftOut), group, true);
	if (!told && g_squadLeftOutLines < (g_set.squadLog ? 300 : 20)) {
		g_squadLeftOutLines++;
		Log("squad: group 0x%08X at frame %u is left out of the engine's strategy update: %u members, and member %08X "
			"has no combat controller or no combat state (the player has none); the engine's pick would read through 0",
			reinterpret_cast<UInt32>(group), g_frameNo, c.members, c.lacking);
	}
	return false;
}

// The value Flank's and Ambush's start tests compare with 0. The engine's function runs first; with the key
// on, the real value takes its place when it is higher (it always is while the engine's stays INT_MIN).
typedef int(__thiscall* InfoInt_t)(char* info);
static int SquadGate(const char* name, UInt32 next, bool on, char* info) {
	int game = reinterpret_cast<InfoInt_t>(next)(info);
	if (g_disabled || g_squadOff || !on || !info) return game;
	int out = game;
	__try {
		char* group = At<char*>(info, kInfoGroup);
		if (group) {
			int members = 0;
			int real = SquadMaxDetection(group, members);
			if (real > out) out = real;
			// no line for the question the plugin asks itself (AdvanceCanStartHook): the pick asks it again
			if (g_set.squadLog && g_squadGateLines < 300 && g_squadProbeThread != GetCurrentThreadId()) {
				g_squadGateLines++;
				Log("squad: %s's start test for group 0x%08X at frame %u: the engine's value %d, the highest detection level "
					"of %d members %d, passed on %d (%s)", name, reinterpret_cast<UInt32>(group), g_frameNo, game, members,
					real, out, out > 0 ? "above 0: the test goes on" : "not above 0: no start");
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("a start test", GetExceptionCode()); out = game; }
	return out;
}
static int __fastcall FlankMaxHook(char* info, void*) { return SquadGate("Flank", g_nextFlankMax, g_set.squadFlank, info); }
static int __fastcall AmbushMaxHook(char* info, void*) { return SquadGate("Ambush", g_nextAmbushMax, g_set.squadAmbush, info); }

// Version 22: the order of the pick (engine.h, "The pick"). The plugin stands at Advance's start test, by its
// vtable entry. The engine's test runs first. When it passes and [Squad] bFlankFirst is on, the answer is
// still "no" while the group's running strategy is Flank (an advance would end it), and while Flank's own
// start test passes: the engine's function, asked through Flank's vtable with the pick's own group and info,
// so it reads what the pick reads a moment later (the highest detection level through FlankMaxHook, with
// [Squad] bFlank). The pick then goes on to Flank's entry: a running flank stays, a flank that can start does.
typedef bool(__thiscall* CanStart_t)(char* strategy, char* group, char* info);
static bool __fastcall AdvanceCanStartHook(char* strategy, void*, char* group, char* info) {
	bool game = reinterpret_cast<CanStart_t>(g_nextAdvanceCanStart)(strategy, group, info);
	if (!game || g_disabled || g_squadOff || !group || !info) return game;
	bool out = game;
	__try {
		const char* why = nullptr;
		char* running = At<char*>(group, kGroupStrategy);
		if (!g_set.squadFlankFirst) why = nullptr;
		else if (running && At<int>(running, kStrategyType) == kStrategyTypeFlank) why = "a flank runs";
		else {
			char* flank = At<char*>(kStrategyTable + 4 * kStrategyTypeFlank);
			if (flank && At<UInt32>(flank, 0) == kVtblStrategyFlank) {
				g_squadProbeThread = GetCurrentThreadId();
				bool can = reinterpret_cast<CanStart_t>(At<UInt32>(kVtblStrategyFlank))(flank, group, info);
				g_squadProbeThread = 0;
				if (can) why = "a flank can start";
			}
		}
		if (why) {
			out = false;
			if (g_set.squadLog && g_squadOrderLines < 300) {
				g_squadOrderLines++;
				Log("squad: Advance's start test for group 0x%08X at frame %u passed and is answered no: %s",
					reinterpret_cast<UInt32>(group), g_frameNo, why);
			}
		}
		// version 23: the pick starts the first strategy whose test passes, so this advance starts now. Kept: whether
		// the group has fewer than three members who count, by the info block's own count (AdvanceGoesOnHook).
		if (out) SquadMarkSet(g_squadSmall, _countof(g_squadSmall), group, At<int>(info, kInfoCount) < 3);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		g_squadProbeThread = 0;
		SquadFault("Advance's start test", GetExceptionCode());
		out = game;
	}
	return out;
}

// Version 23: Advance's go-on test, by the third entry of its vtable (engine.h, "The pick's info block"). A
// group makes its first pick as a pair, and a running advance ends the walk of every later pick, so the pair's
// advance kept Flank out after the group had grown (step 4, fight D). The engine's test runs first. With
// [Squad] bFlankFirst and bFlank on, the answer is "no" for an advance that started with fewer than three
// members (kept at its start test), once Flank's own start test would pass: the group has three or more who
// count, one of them with a gun, some member detects the target, and the two sides do not stand among each
// other (the engine's function, 0x9899A0, asked last; Flank's 30 s are over because the last strategy is
// another one). The engine then clears the strategy itself; at its next pick Advance rests (60 s from its
// last pick) and the walk reaches Flank. A strategy forced from the console is left alone.
typedef bool(__thiscall* GoesOn_t)(char* strategy, char* group);
typedef bool(__thiscall* SidesMixed_t)(char* group);
static bool __fastcall AdvanceGoesOnHook(char* strategy, void*, char* group) {
	bool game = reinterpret_cast<GoesOn_t>(g_nextAdvanceGoesOn)(strategy, group);
	if (!game || g_disabled || g_squadOff || !g_set.squadFlankFirst || !g_set.squadFlank || !g_squadFlankOk ||
		!g_squadMixedOk || !group) return game;
	bool out = game;
	__try {
		if (!At<UInt8>(group, kGroupStrategyForced) && SquadMarkHas(g_squadSmall, _countof(g_squadSmall), group)) {
			SquadCount c;
			SquadCountMembers(group, c);
			int members = 0;
			int best = SquadMaxDetection(group, members);
			if (c.whole && c.counted >= 3 && c.guns >= 1 && best > 0 &&
				!reinterpret_cast<SidesMixed_t>(kGroupSidesMixed)(group)) {
				out = false;
				SquadMarkSet(g_squadSmall, _countof(g_squadSmall), group, false);
				if (g_set.squadLog && g_squadSmallLines < 300) {
					g_squadSmallLines++;
					Log("squad: Advance's go-on test for group 0x%08X at frame %u passed and is answered no: the advance started "
						"with fewer than three members, the group has %d now (%d with a gun, the highest detection level %d); "
						"the engine ends it and its next pick can reach Flank", reinterpret_cast<UInt32>(group), g_frameNo,
						c.counted, c.guns, best);
				}
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		SquadFault("Advance's go-on test", GetExceptionCode());
		out = game;
	}
	return out;
}

// The engine's switch. The exe builds the setting as 1 in its own start-up code, which runs after the
// plugins have loaded, so the first write waits for xNVSE's message that the game's start is over. From then
// on the value is looked at twice a second (the camera frame's settings check) and after every read of the
// INI. With bEnable back at 0 the value found at the start is put back, if the 0 there is the plugin's.
static bool SquadIniIsThere() {
	const char* name = At<const char*>(kIniNoGroupStrategies + kIniName);
	if (!name || IsBadReadPtr(name, sizeof(kIniNoGroupStrategiesName))) return false;
	return strcmp(name, kIniNoGroupStrategiesName) == 0;
}

static void SquadApply(const char* when) {
	if (!g_squadReady || !g_squadIniOk) return;
	UInt8& value = At<UInt8>(kIniNoGroupStrategies + kIniValue);
	bool on = g_set.squadEnable && !g_disabled && !g_squadOff;
	if (on && value != 0) {
		Log("squad (%s): the engine's setting bDisableCombatGroupStrategies was %d and is 0 now: the engine picks "
			"group strategies", when, value);
		value = 0;
		g_squadIniHeld = true;
	} else if (on && !g_squadIniHeld && g_squadIniFound == 0) {
		g_squadIniHeld = true;      // nothing to write and nothing to put back
		Log("squad (%s): the engine's setting bDisableCombatGroupStrategies is 0 already", when);
	} else if (!on && g_squadIniHeld) {
		g_squadIniHeld = false;
		if (g_squadIniFound > 0 && value == 0) {
			value = UInt8(g_squadIniFound);
			Log("squad (%s): the engine's setting bDisableCombatGroupStrategies is back at %d, as found at the start",
				when, g_squadIniFound);
		}
	}
}

static void SquadOpenCsv() {
	if (g_squadCsv) return;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sNVCombat_squad.csv", g_dir);
	FILE* file = _fsopen(path, "w", _SH_DENYNO);
	if (!file) { Log("cannot open %s", path); return; }
	// version 24: fourteen columns after version 23's 24; version 25: two more; version 26: three more
	fputs("t,frame,group,strategy,forced,members,targets,i,ref,role,x,y,z,det,gun,out,seen_x,seen_y,seen_z,proc1,proc2,"
		"px,py,pz,dist,ratio,thr,weak,conf,cmod,str,sbase,fst,goal,gown,genemy,rall,rgun,hurt,fled,fplace,fpx,fpy,"
		"f10,fown,fest,ftrue,fknown,ftgt,fR,fthr,fJ,fkind,fh,flvl,fhold,"   // version 30: eleven more; 33: two
		"tref,tdist,wtype,wmax,act,mh,mhw,rcap,"                            // version 42: eight more
		"tlook,tsee,"                                                       // version 43: two more
		"pat,gsrc,gdist,ghid,"                                              // version 44: four more
		"prole,fpsrc,fpdist\n", file);                                      // version 45: three more
	fflush(file);
	g_squadCsv = file;
	Log("squad log: %s", path);
}

// Version 24: the planner's goal of a man, by its controller: -1 for no controller or no plan, -2 for a goal
// that is not in the engine's table, else its type (engine.h, "The strength ratio and the planner's goal").
static int MemberGoal(char* controller) {
	if (!controller) return -1;
	char* plan = At<char*>(controller, kControllerPlan);
	if (!plan) return -1;
	return sq::GoalType(&At<unsigned>(kGoalTable), kGoalTypes, At<unsigned>(plan, kPlanGoal));
}

// A float for the log: a value that is not finite is written as -1e9, so every reader can parse the row.
static double LogNum(float v) { return std::isfinite(v) ? double(v) : -1e9; }

// Version 25: seconds since the plugin last saw this man with the Flee goal; -1 for a man it never saw fleeing
// (or not since the last load). Only the plugin's table is read under the lock.
static double FledAge(UInt32 ref, double t) {
	EnterCriticalSection(&g_squadLock);
	const sq::Fled* f = sq::FledEntry(g_fled, _countof(g_fled), ref);
	double age = f ? t - f->last : -1.0;
	LeaveCriticalSection(&g_squadLock);
	return age;
}

// ---- version 26: the flight place, the man's home and the rally (docs/feature-plan.md, F3, "After step 7b", item
// 4, and "Version 26, built"; engine.h, "The flight place" and "An actor's start"). Both calls of 0x99EBE0 go
// through FleePlaceAt: the engine's function runs first, and its answer is read from the place before and after.
// With [Squad] bFleeHome or fHelpless the plugin may put the man's start into the place in its stead. Every answer
// is kept per man (g_flights) for the CSV and the rally.

// A reference's space as 0x575CA0 gives it, for a reference with a parent cell; null without one.
static void* SpaceOf(const char* ref) {
	char* cell = At<char*>(ref, kRefParentCell);
	if (!cell) return nullptr;
	if (At<UInt8>(cell, kCellFlags) & kCellInterior) return cell;
	char* world = At<char*>(cell, kCellWorld);
	return world ? world : cell;
}
static UInt32 FormIdOf(const void* form) { return form ? At<UInt32>(form, kFormRefId) : 0; }
static float Dist3(const float* a, const float* b) {
	float dx = a[0] - b[0], dy = a[1] - b[1], dz = a[2] - b[2];
	return std::sqrt(dx * dx + dy * dy + dz * dz);
}
static sq::PlaceView ViewOf(const void* place) {
	sq::PlaceView v;
	v.x = At<float>(place, 0); v.y = At<float>(place, 4); v.z = At<float>(place, 8);
	v.space = At<void*>(place, kPlaceSpace);
	v.ref = At<void*>(place, kPlaceRef);
	v.flags = At<UInt32>(place, kPlaceFlags);
	return v;
}

// The CSV's three columns: the branch of the man's last answer (-1 none) and its point.
static int FlightOf(UInt32 ref, float& x, float& y) {
	int branch = sq::kFleeNone;
	x = y = 0.f;
	EnterCriticalSection(&g_squadLock);
	if (const sq::Flight* f = sq::FlightEntry(g_flights, _countof(g_flights), ref)) { branch = f->branch; x = f->x; y = f->y; }
	LeaveCriticalSection(&g_squadLock);
	return branch;
}

// A place for the log: "at (x, y, z) in 000D6FAF, 1234 from him, 2345 from his target"; the distances only in his
// space, the target's only with a target there. A place without a space is in his: FindCombatLocation gives it his
// space after the call (0x99B520).
static void PlaceText(char* buf, size_t size, const sq::PlaceView& p, const float* manPos, const void* manSpace,
	const float* targetPos) {
	float pt[3] = { p.x, p.y, p.z };
	if (!p.space || p.space == manSpace) {
		char target[48] = "";
		if (targetPos) _snprintf_s(target, sizeof(target), _TRUNCATE, ", %.0f from his target", Dist3(pt, targetPos));
		_snprintf_s(buf, size, _TRUNCATE, "at (%.0f, %.0f, %.0f) in %08X%s, %.0f from him%s", p.x, p.y, p.z,
			FormIdOf(manSpace), p.space ? "" : " (his space, given after the call)", Dist3(pt, manPos), target);
	} else _snprintf_s(buf, size, _TRUNCATE, "at (%.0f, %.0f, %.0f) in %08X, another space than his", p.x, p.y, p.z,
		FormIdOf(p.space));
}

// ---- F10 (version 30): the flight decision (docs/feature-plan.md, F10; f10_math.h; engine.h, "F10"). The group's update
// makes a verdict for each member every fInterval (F10Walk) and keeps it in g_men; the ratio test's three calls only
// read it (RatioTestAt). A reposition goes through the flight place's calls and the rally (FleePlaceAt, FleeAfter,
// RallyCheck). Everything from the game is read before the lock is taken.
typedef float(__thiscall* StrengthOf_t)(char* actor, float scale);
typedef bool(__thiscall* StrengthRejects_t)(char* actor, int arg);
typedef int(__thiscall* DetectionLevel_t)(char* actor, char* target);
typedef unsigned short(__thiscall* GetLevel_t)(char* actor);
typedef void*(__thiscall* ExtraByType_t)(void* list, UInt32 type);
typedef int(__thiscall* AvInt_t)(void* owner, UInt32 code);
typedef float(__thiscall* AvFloat_t)(void* owner, UInt32 code);

static int AvIntOf(void* owner, UInt32 virt, UInt32 code) {
	return reinterpret_cast<AvInt_t>(At<UInt32>(At<UInt32>(owner, 0) + virt))(owner, code);
}
static bool HighProcess(char* actor) {
	char* p = At<char*>(actor, kActorProcess);
	return p && At<UInt32>(p, kProcLevel) == 0;
}
// His health share as the group's fall back reads it (0x98A4D0): current Health over base Health; 1 without a base.
static float HealthShare(char* actor) {
	void* owner = actor + kActorAvOwner;
	float cur = reinterpret_cast<AvFloat_t>(At<UInt32>(At<UInt32>(owner, 0) + kVirtAvFloat))(owner, kAV_Health);
	int base = AvIntOf(owner, kVirtAvBaseInt, kAV_Health);
	return base > 0 ? f10::Clamp01(cur / float(base)) : 1.f;
}
// The reach of the weapon in his hands: its longest range; a melee weapon, none, or one not read (a process below
// middle-high keeps no weapon there) gives [F10] fMeleeReach.
static float ReachOf(char* actor) {
	float melee = g_set.f10.meleeReach;
	char* proc = At<char*>(actor, kActorProcess);
	if (!proc || At<UInt32>(proc, kProcLevel) > 1) return melee;
	char* info = At<char*>(proc, kProcWeaponInfo);
	char* weapon = info ? At<char*>(info, 8) : nullptr;
	if (!weapon || At<UInt8>(weapon, kFormType) != kFormTypeWeapon) return melee;
	float range = At<float>(weapon, kWeapMaxRange);
	return At<UInt8>(weapon, kWeapType) <= 2 || !(range > 0.f) ? melee : range;   // 0 to 2: the melee types
}
// Version 42: the weapon form in his hands, null for none; `read` is false for a process that keeps no weapon there.
static char* WeaponInHand(char* actor, bool& read) {
	char* proc = At<char*>(actor, kActorProcess);
	read = proc && At<UInt32>(proc, kProcLevel) <= 1;
	char* info = read ? At<char*>(proc, kProcWeaponInfo) : nullptr;
	char* weapon = info ? At<char*>(info, 8) : nullptr;
	return weapon && At<UInt8>(weapon, kFormType) == kFormTypeWeapon ? weapon : nullptr;
}
static bool HoldsGun(char* actor) {
	bool read;
	char* weapon = WeaponInHand(actor, read);
	return weapon && tac::GunType(At<UInt8>(weapon, kWeapType));
}
// The distance to a target in the actor's space, -1 without one.
static float TargetDistance(char* actor, char* target) {
	if (!target) return -1.f;
	void* space = SpaceOf(actor);
	return space && SpaceOf(target) == space ? Dist3(&At<float>(actor, kRefPos), &At<float>(target, kRefPos)) : -1.f;
}
// A man's true strength as the engine's group sum takes it (0x98C870): the player's and a man's without a combat state
// through 0x8ACBE0, a man's with one his state's +0xD0; -1 for a target the sum leaves out.
static float TrueStrength(char* actor, char* player) {
	if (actor == player) return reinterpret_cast<StrengthOf_t>(kStrengthOf)(actor, -1.f);
	if (reinterpret_cast<StrengthRejects_t>(kStrengthRejects)(actor, 0)) return -1.f;
	char* state = MemberState(actor);
	return state ? At<float>(state, kStateStrength) : reinterpret_cast<StrengthOf_t>(kStrengthOf)(actor, -1.f);
}
// The runtime key: the base placed and the entry picked (ExtraLeveledCreature), the base now, class or creature type.
static f10::KeyIn KeyOf(char* actor) {
	f10::KeyIn k = { 0, 0, 0, false, 0, -1 };
	char* base = At<char*>(actor, kRefBaseForm);
	k.base = k.placed = FormIdOf(base);
	k.creature = base && At<UInt8>(base, kFormType) == kFormTypeCreature;
	if (void* extra = reinterpret_cast<ExtraByType_t>(kGetExtraByType)(actor + kRefExtraList, kExtraLeveledCreature)) {
		if (char* placed = At<char*>(extra, kExtraLcPlaced)) k.placed = FormIdOf(placed);
		k.picked = FormIdOf(At<char*>(extra, kExtraLcPicked));
	}
	if (base && !k.creature) k.cls = FormIdOf(At<char*>(base, kNpcClass));
	if (base && k.creature) k.ctype = At<UInt8>(base, kCreaType);
	return k;
}
// Version 35: the form ID of a reference's enable state parent (ExtraEnableStateParent), 0 when it has none. The same
// getter as KeyOf's, on the same thread.
static UInt32 EnableParentOf(char* ref) {
	void* extra = reinterpret_cast<ExtraByType_t>(kGetExtraByType)(ref + kRefExtraList, kExtraEnableParent);
	return extra ? FormIdOf(At<char*>(extra, kExtraEpParent)) : 0;
}
// His confidence now (the owner's current value, which SetAV and ModAV change) and his base form's own value.
static void ConfidenceOf(char* actor, int& current, int& form) {
	void* owner = actor + kActorAvOwner;
	current = AvIntOf(owner, kVirtAvInt, kAV_Confidence);
	char* base = At<char*>(actor, kRefBaseForm);
	form = base ? AvIntOf(base + kBaseAvComponent, kVirtAvInt, kAV_Confidence) : current;
}

// What the flight place and the CSV need of a man's record.
// Version 39: `escape`, his rival's escape runs (his verdict gives way for it); such a man is no reposition. Version 40: also
// for a man who got away and stays in the world (`staysOut`), for the rest of that fight. Version 41: also for the original
// of a record that is away, in a fight with the player or a teammate (f10::StaysOut).
// Version 42: `held`, the melee hold stands in a record fresh for this fight.
struct F10View { bool have; int verdict, why, mode; bool repo; float R, thr; bool escape, staysOut, held; };
static bool EscapeHolds(const f10::Man* m, UInt32 ref) {   // behind g_squadLock
	return m->verdict == 1 && m->why == f10::kWhyEscape && (g_escape.ref == ref || f10::StaysOut(*m));
}
static F10View F10Of(UInt32 ref, const void* state) {
	F10View v = { false, -1, 0, -1, false, 0.f, 0.f, false, false, false };
	const double t = Now();
	EnterCriticalSection(&g_squadLock);
	if (const f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref)) {
		if (m->state == state && m->verdict >= 0) {
			v.have = true; v.verdict = m->verdict; v.why = m->why; v.mode = m->mode;
			v.escape = EscapeHolds(m, ref);
			v.staysOut = v.escape && f10::StaysOut(*m) && g_escape.ref != ref;
			v.repo = !v.escape && (m->repoWanted || m->repoActive);
			v.R = m->r.R; v.thr = m->r.thr;
			v.held = m->tac.state == tac::kHeld && f10::FreshVerdict(m, state, t, g_set.f10.fresh) >= 0;
		}
	}
	LeaveCriticalSection(&g_squadLock);
	return v;
}
// Version 33 ([F10] bFledHolds): his record holds a verdict for this fight, fresh (fFresh), made in mode full.
static bool F10FullFresh(UInt32 ref, const void* state, double t) {
	EnterCriticalSection(&g_squadLock);
	const f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
	bool full = f10::FreshVerdict(m, state, t, g_set.f10.fresh) >= 0 && m->mode == f10::kFull;
	LeaveCriticalSection(&g_squadLock);
	return full;
}

// The squad CSV's eleven F10 columns: the man's last verdict in this fight and what it was made from; -1 (and "-" for
// the kind) without one. `f10`: 0 fight, 1 give way, 2 reposition; version 39: 3 while his rival's escape runs (version
// 40: and for a man who got away and stays in the world).
// Version 33: two more, `flvl` (his level of his controller's target at the verdict, -1 not read) and `fhold` (1 while
// his fire hold is on).
// Version 42: the melee hold's state and reason, and the range rule's last absolute maximum. Version 43: the seconds since
// the pair's last sight row and since its last one with a line of sight, -1 for none. Version 44: his gang's pattern, his
// place's source and point, and its last view test. Version 45: the plugin's role, the flank place's source and point.
struct F10Cols { int verdict, known, targets, kind; float own, est, trueSum, R, thr, J, health; int level, hold, mh, mhw;
	float rcap, tlook, tsee; int pat, gsrc, ghid; float place[3]; int prole, fpsrc; float fplace[3]; };
static F10Cols F10ColsOf(UInt32 ref, const void* state, double t) {
	F10Cols c = { -1, -1, -1, -1, -1.f, -1.f, -1.f, -1.f, -1.f, -1.f, -1.f, -1, 0, 0, 0, 0.f, -1.f, -1.f, -1, 0, -1, {}, 0, 0, {} };
	if (!state) return c;
	EnterCriticalSection(&g_squadLock);
	const f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
	if (m && m->state == state && m->verdict >= 0) {
		c.verdict = EscapeHolds(m, ref) ? 3 :
			m->verdict == 1 && m->mode == f10::kReposition ? 2 : m->verdict;
		c.known = m->r.known; c.targets = m->targets; c.kind = m->kind;
		c.own = m->r.own; c.est = m->r.est; c.trueSum = m->r.trueSum;
		c.R = m->r.R; c.thr = m->r.thr; c.J = m->r.J;
		c.health = m->health;
		c.level = m->targetLevel;
		c.hold = f10::FireHoldOn(*m, t) ? 1 : 0;
		c.mh = m->tac.state; c.mhw = m->tac.reason; c.rcap = m->tac.rangeCap;
		c.tlook = tac::Since(m->tac.lookAt, t); c.tsee = tac::Since(m->tac.seeAt, t);
		c.pat = m->tac.pattern; c.gsrc = m->tac.place.src; c.ghid = m->tac.place.hidden;
		memcpy(c.place, m->tac.place.p, sizeof(c.place));
		if (t - m->madeAt <= double(g_set.f10.fresh)) { c.prole = m->tac.role.kind; c.fpsrc = m->tac.role.place.src; }
		memcpy(c.fplace, m->tac.role.place.p, sizeof(c.fplace));
	}
	LeaveCriticalSection(&g_squadLock);
	return c;
}

// Version 39: the line that ends a rival's escape (under [F10] bLog or [Rival] bLog), and its count. Version 40: his distance
// from the player at the start, his nearest during the escape and at the end (-1: not known, not in the player's space).
static void EscapeEndLine(UInt32 ref, int end, double ran, float startDist, float nearest, float endDist, const char* detail) {
	if (end >= 0 && end < int(_countof(g_escEnds))) InterlockedIncrement(&g_escEnds[end]);
	if (!(g_set.f10.log || g_set.rival.log) || g_escLines >= 400) return;
	g_escLines++;
	Log("f10 escape: %08X's escape ends at frame %u after %.1f s: %s%s%s; from the player %.0f units at the start, %.0f at "
		"the nearest, %.0f at the end", ref, g_frameNo, ran, f10::EscapeEndName(end), detail && *detail ? "; " : "",
		detail ? detail : "", startDist, nearest, endDist);
}
// Version 40: the man's distance from the player, -1 when they are not in one space.
static float PlayerDistance(char* actor) {
	char* player = Player();
	if (!actor || !player) return -1.f;
	void* space = SpaceOf(actor);
	if (!space || SpaceOf(player) != space) return -1.f;
	return Dist3(&At<float>(actor, kRefPos), &At<float>(player, kRefPos));
}
// Version 40: his nearest distance during the escape, at each look (behind g_squadLock).
static void EscapeNearest(float d) {
	if (d >= 0.f && (g_escape.nearest < 0.f || d < g_escape.nearest)) g_escape.nearest = d;
}

// ---- version 44: the ground (F13, "What goes in before the play, decided", items 4 and 5). Called from FleeAfter only, for a
// held man's ask of type 10, so on a thread on which the engine makes the same view test itself (0x99C966). The records are
// read and written behind g_squadLock; every engine call is made outside it, behind this guard.
static void GroundFault(const char* where, DWORD code) {
	const LONG n = InterlockedIncrement(&g_groundFaults);
	Log("GROUND FAULT %ld in %s: exception 0x%08X at frame %u", n, where, code, g_frameNo);
	if (n == 3) {
		g_groundOff = true;
		Log("[Tactics] bGround is OFF after three faults: a held man hides as in version 43");
	}
}

typedef bool(__cdecl* ViewTest_t)(char* looker, char* target, const float* from, const float* to, int unused, int layer);
typedef bool(__thiscall* TerrainHeight_t)(char* tes, const float* xy, float* height);
typedef bool(__thiscall* CoverSearch_t)(char* state, void* weapon, char* query, void* path, char* place, int type);

// Version 45: the shooter's place has a fault count of its own.
static void ShootFault(const char* where, DWORD code) {
	const LONG n = InterlockedIncrement(&g_shootFaults);
	Log("SHOOTER FAULT %ld in %s: exception 0x%08X at frame %u", n, where, code, g_frameNo);
	if (n == 3) {
		g_shootOff = true;
		Log("[Tactics] bFlankPlace, bFlankShort and bHighGround are OFF after three faults: a man with a gun fights as in version 44");
	}
}

// Version 48: so has the hop's ask.
static void HopFault(const char* where, DWORD code) {
	const LONG n = InterlockedIncrement(&g_hopFaults);
	Log("HOP FAULT %ld in %s: exception 0x%08X at frame %u", n, where, code, g_frameNo);
	if (n == 3) {
		g_hopOff = true;
		Log("[Tactics] bHops is OFF after three faults: a man stays at his hidden place as in version 47");
	}
}

struct GroundAsk {
	bool shooter;        // version 45: the shooter's place asks
	char* man;
	char* target;
	float manPos[3], targetPos[3];
	const void* space;
	bool outdoors;
	float side;
	double t;
	int rays;            // view tests of this ask
	bool spent, faulted; // a budget is used up; an engine call faulted
	int tried[tac::kSources];
};

static void AskFault(GroundAsk& g, const char* where, DWORD code) {
	g.faulted = true;
	if (g.shooter) ShootFault(where, code); else GroundFault(where, code);
}
// Whether the ask may make one view test more (iGroundRays an ask, kRaysPerSecond over all men); counts it.
static bool RayAllowed(GroundAsk& g) {
	bool allowed = g_viewOk && g.rays < g_set.tactics.rays;
	if (allowed) {
		EnterCriticalSection(&g_squadLock);
		if (g_raySecond != LONG(g.t)) { g_raySecond = LONG(g.t); g_rayCount = 0; }
		allowed = g_rayCount < tac::kRaysPerSecond;
		if (allowed) g_rayCount++;
		LeaveCriticalSection(&g_squadLock);
	}
	if (!allowed) { g.spent = true; return false; }
	g.rays++;
	InterlockedIncrement(g.shooter ? &g_shotRays : &g_groundRays);
	return true;
}

// Whether the target cannot see a crouched man at the point: 1 hidden, 0 seen, -1 not asked (no budget, a fault). At the
// man's own place, and where his body is in the way, he is the target actor, whose body the ray passes by (engine.h).
static int GroundHidden(GroundAsk& g, const float* point) {
	if (!RayAllowed(g)) return -1;
	const float from[3] = { g.targetPos[0], g.targetPos[1], g.targetPos[2] };
	float to[3] = { point[0], point[1], point[2] + g_set.tactics.head };
	char* actor = nullptr;
	if (Dist3(point, g.manPos) <= tac::kArrived) {
		actor = g.man;
		memcpy(to, g.manPos, sizeof(to));
	} else if (tac::OwnBodyInWay(g.targetPos, g.manPos, point, g_set.tactics.head)) {
		actor = g.man;
		to[2] -= tac::kChest;
	}
	bool seen = true;
	__try { seen = reinterpret_cast<ViewTest_t>(kViewTest)(g.target, actor, from, to, 1, -1); }
	__except (EXCEPTION_EXECUTE_HANDLER) { AskFault(g, "the view test", GetExceptionCode()); return -1; }
	return seen ? 0 : 1;
}

// The terrain's height at x and y. False, without the call, for a point whose cell is not in the grid, loaded, outdoors and
// with a land that has its data (engine.h, "The terrain's height": then the call only reads).
static bool GroundHeight(GroundAsk& g, const float* xy, float& z) {
	__try {
		char* tes = At<char*>(kTesObject);
		char* grid = tes ? At<char*>(tes, kTesGrid) : nullptr;
		char** cells = grid ? At<char**>(grid, kGridCells) : nullptr;
		const int n = grid ? At<int>(grid, kGridSize) : 0;
		if (!cells || n <= 0) return false;
		const int x = int(std::floor(xy[0] / 4096.f)) - (At<int>(tes, kTesGridX) - n / 2);
		const int y = int(std::floor(xy[1] / 4096.f)) - (At<int>(tes, kTesGridY) - n / 2);
		if (x < 0 || y < 0 || x >= n || y >= n) return false;
		char* cell = cells[x * n + y];
		if (!cell || (At<UInt8>(cell, kCellFlags) & kCellInterior) || (At<UInt32>(cell, kFormFlags) & kCellNoLand)) return false;
		const UInt8 state = At<UInt8>(cell, kCellState);
		char* land = At<char*>(cell, kCellLand);
		if (state < 2 || state > 6 || !land || !At<char*>(land, kLandData)) return false;
		float height = 0.f;
		if (!reinterpret_cast<TerrainHeight_t>(kTerrainHeight)(tes, xy, &height) || !std::isfinite(height)) return false;
		z = height;
		return true;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { AskFault(g, "the terrain's height", GetExceptionCode()); return false; }
}

// The engine's cover search asked alone, as the flight place search asks it at 0x99F338. True when it wrote a cover into
// the place.
static bool GroundCover(GroundAsk& g, char* state, void* path, char* place, const UInt8* before) {
	memcpy(place, before, kPlaceSize);
	bool found = false;
	__try { found = reinterpret_cast<CoverSearch_t>(kCoverSearch)(state, nullptr, state + kStateCoverQuery, path, place, 10); }
	__except (EXCEPTION_EXECUTE_HANDLER) { AskFault(g, "the cover search", GetExceptionCode()); }
	return found && !g.faulted;
}

// The unseen places of one source in the order of their distance from him; 1 for a hidden one, 0 for none, -1 to stop.
static int GroundUnseen(GroundAsk& g, int src, int look, const tac::Unseen* list, int n, const tac::Place& p, float* out) {
	bool used[_countof(g_men)] = {};
	for (;;) {
		int best = -1;
		float bestWay = 0.f;
		for (int i = 0; i < n && i < int(_countof(used)); i++) {
			const tac::Unseen& u = list[i];
			if (used[i] || u.space != g.space || u.t < -1e8 || g.t - u.t > tac::kUnseenAge) continue;
			const float way = Dist3(u.p, g.manPos);
			if (best < 0 || way < bestWay) { best = i; bestWay = way; }
		}
		if (best < 0) return 0;
		used[best] = true;
		if (!tac::PointFits(look, g.manPos, g.targetPos, list[best].p, g.side, g_set.tactics) || tac::NearFailed(p, list[best].p))
			continue;
		const int hidden = GroundHidden(g, list[best].p);
		if (hidden < 0) return -1;
		g.tried[src]++;
		if (hidden) { memcpy(out, list[best].p, 12); return 1; }
	}
}

// A search over the unseen places and the ring; the source of what it found.
static int GroundSearch(GroundAsk& g, int look, const tac::Unseen* own, const tac::Unseen* mates, int nm, const tac::Place& p,
	float* out) {
	const tac::Cfg& c = g_set.tactics;
	if (c.sources & 1) {
		int r = GroundUnseen(g, tac::kSrcOwn, look, own, tac::kUnseenKept, p, out);
		if (r) return r > 0 ? tac::kSrcOwn : tac::kSrcNone;
		r = GroundUnseen(g, tac::kSrcComrade, look, mates, nm, p, out);
		if (r) return r > 0 ? tac::kSrcComrade : tac::kSrcNone;
	}
	if (!(c.sources & 4) || !g.outdoors || !g_heightOk) return tac::kSrcNone;
	const float first = tac::FirstBearing(look, g.manPos, g.targetPos, g.side);
	for (int i = 0; i < tac::kRingPoints; i++) {
		float at[3];
		tac::RingPoint(i, g.manPos, first, look == tac::kLookFirst ? c.groundMax : c.hopMax, at);
		if (!GroundHeight(g, at, at[2])) {
			if (g.faulted) return tac::kSrcNone;
			continue;
		}
		if (std::fabs(at[2] - g.manPos[2]) > tac::kClimb || !tac::PointFits(look, g.manPos, g.targetPos, at, g.side, c) ||
			tac::NearFailed(p, at)) continue;
		const int hidden = GroundHidden(g, at);
		if (hidden < 0) return tac::kSrcNone;
		g.tried[tac::kSrcRing]++;
		if (hidden) { memcpy(out, at, sizeof(at)); return tac::kSrcRing; }
	}
	return tac::kSrcNone;
}

// A change of a man's place: counted, and one line. `was` is the place before the change, `tries` his failed places after it.
static void GroundEvent(UInt32 ref, int event, const tac::Place& was, float way, int tries, double t) {
	if (event == tac::kPlaceSame) return;
	const bool gaveUp = event == tac::kPlaceFailed && tries >= tac::kTries;
	InterlockedIncrement(event == tac::kPlaceTaken ? &g_groundTaken : event == tac::kPlaceArrived ? &g_groundArrived :
		event == tac::kPlaceFailed ? &g_groundFailed : &g_groundSeen);
	if (gaveUp) InterlockedIncrement(&g_groundGaveUp);
	if (!g_set.tactics.log || g_groundLines >= 1500) return;
	g_groundLines++;
	Log("tactics ground: %08X at frame %u: %s: %s; %.1f s after it was given, he is %.0f units from it%s", ref, g_frameNo,
		tac::SourceName(was.src), event == tac::kPlaceTaken ? "taken, his plan hides him" : event == tac::kPlaceArrived ? "arrived" :
		event == tac::kPlaceFailed ? "failed, his plan does not hide him" : "seen by his target, it ends", t - was.givenAt, way,
		gaveUp ? "; given up: three places failed, version 43's rules for the rest of this fight" : "");
}

// Where a held man hides with bGround: `src` kSrcNone where he stands, kSrcCover the engine's cover as it stands in `place`,
// else the point. False when the rule has no answer (no target in his space, given up, a fault): version 43's answer.
struct GroundOut { int src; float p[3]; float way; };
static bool GroundAnswer(char* state, void* path, char* place, const UInt8* before, int engine, char* man, char* target,
	UInt32 ref, const void* space, const float* targetPos, double t, GroundOut& o) {
	o.src = tac::kSrcNone;
	o.way = -1.f;
	if (!targetPos || !space) return false;
	tac::Cfg c = g_set.tactics;
	c.hops = HopsOn();   // version 48: the rest's slack only while the plugin ends the Hides
	GroundAsk g;
	memset(&g, 0, sizeof(g));
	g.man = man;
	g.target = target;
	memcpy(g.manPos, &At<float>(man, kRefPos), sizeof(g.manPos));
	memcpy(g.targetPos, targetPos, sizeof(g.targetPos));
	g.space = space;
	g.outdoors = !(At<UInt8>(At<char*>(man, kRefParentCell), kCellFlags) & kCellInterior);
	g.side = tac::SideOf(ref);
	g.t = t;
	const UInt32 targetRef = At<UInt32>(target, kFormRefId);
	const float toTarget = Dist3(g.manPos, g.targetPos);

	// his record and his gang's unseen places
	tac::Unseen own[tac::kUnseenKept], mates[24];
	int nm = 0, pattern = tac::kPatNone, event = tac::kPlaceSame;
	tac::Place was, p;
	EnterCriticalSection(&g_squadLock);
	f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
	const bool his = m && m->state == state;
	if (his) {
		tac::Place& now = m->tac.place;
		if (now.src != tac::kSrcNone && now.target != targetRef) tac::PlaceEnd(now);
		was = now;
		event = tac::PlaceStep(now, -1, Dist3(now.p, g.manPos), m->tac.seeAt, t);
		p = now;
		pattern = m->tac.pattern;
		memcpy(own, m->tac.unseen, sizeof(own));
		for (const f10::Man& other : g_men) {
			if (!other.ref || other.ref == ref || !m->tac.group || other.tac.group != m->tac.group || !m->tac.target ||
				other.tac.target != m->tac.target) continue;
			for (const tac::Unseen& u : other.tac.unseen)
				if (t - u.t <= tac::kUnseenAge && nm < int(_countof(mates))) mates[nm++] = u;
		}
	}
	LeaveCriticalSection(&g_squadLock);
	if (!his) return false;
	GroundEvent(ref, event, was, Dist3(was.p, g.manPos), p.tries, t);
	if (tac::GaveUp(p)) return false;

	// a place that stands: one view test a second on his way
	int looked = -1;
	bool seen = false;
	if (tac::LookDue(p, t)) {
		looked = GroundHidden(g, p.p);
		if (g.faulted) return false;
		was = p;
		if (looked >= 0) seen = tac::PlaceLooked(p, looked == 1, t);
		if (seen) GroundEvent(ref, tac::kPlaceSeen, was, Dist3(was.p, g.manPos), p.tries, t);
	}

	// the engine's cover, from its own answer or asked alone. The engine's function had asked the cover search itself unless
	// its answer is an ally, so only then is it asked here.
	const bool useCover = (c.sources & 2) != 0;
	int cover = -1;                        // -1 not looked at, 0 none, 1 it stands in `place`
	float coverAt[3] = { 0.f, 0.f, 0.f };
	auto coverStands = [&]() {
		if (cover >= 0) return cover == 1;
		cover = 0;
		if (!useCover || (engine != sq::kFleeCover && !(engine == sq::kFleeAlly && g_coverOk && path &&
			GroundCover(g, state, path, place, before)))) return false;
		const sq::PlaceView v = ViewOf(place);
		if (v.space && v.space != space) return false;
		coverAt[0] = v.x; coverAt[1] = v.y; coverAt[2] = v.z;
		cover = 1;
		return true;
	};

	// a search: a first place for a man without one, or the hop of a man who has rested at his
	const float dist = toTarget;
	const int hop = p.src != tac::kSrcNone ? tac::HopDue(p, pattern, dist, c, t) : tac::kLookFirst;
	const bool search = p.src == tac::kSrcNone ? tac::SearchDue(p, t) : hop != tac::kLookFirst;
	bool gave = false, done = false;
	const tac::Place from = p;
	if (search) {
		float at[3];
		int src = GroundSearch(g, hop, own, mates, nm, p, at);
		if (g.faulted) return false;
		done = !(g.spent && g.rays == (looked >= 0 ? 1 : 0) && g_viewOk);   // no budget at all: the ask gives what it gave before
		if (done && src == tac::kSrcNone && coverStands()) {
			if ((hop == tac::kLookFirst ? Dist3(coverAt, g.manPos) <= c.groundMax :
				tac::PointFits(hop, g.manPos, g.targetPos, coverAt, g.side, c)) && !tac::NearFailed(p, coverAt)) {
				src = tac::kSrcCover;
				memcpy(at, coverAt, sizeof(at));
			}
		}
		if (g.faulted) return false;
		if (done) {
			p.searchAt = t;
			if (src != tac::kSrcNone) { tac::PlaceGive(p, src, at, targetRef, t); gave = true; }
			else if (hop == tac::kLookFirst) p.noGroundAt = t;
		}
	}
	// the engine's cover is asked again at each ask, and is not kept when it is gone
	bool coverGone = false;
	if (p.src == tac::kSrcCover && !gave) {
		if (coverStands() && Dist3(coverAt, g.manPos) <= c.groundMax) {
			if (Dist3(coverAt, p.p) > tac::kFailedNear) p.reachedAt = -1e9;
			memcpy(p.p, coverAt, sizeof(coverAt));
		} else { tac::PlaceEnd(p); coverGone = true; }
		if (g.faulted) return false;
	}

	// written back, unless a verdict changed the place meanwhile and this ask gave none
	EnterCriticalSection(&g_squadLock);
	m = f10::ManFind(g_men, _countof(g_men), ref);
	if (m && m->state == state && (gave || done || looked >= 0 || p.src == tac::kSrcCover || coverGone)) {
		tac::Place& now = m->tac.place;
		if (gave || (now.src == from.src && now.givenAt == from.givenAt) || seen) {
			const bool newer = now.takenAt > p.takenAt && !gave;
			const double taken = now.takenAt;
			const int tries = now.tries;
			if (tries == p.tries) { now = p; if (newer) now.takenAt = taken; }
		}
	}
	LeaveCriticalSection(&g_squadLock);

	o.src = p.src;
	memcpy(o.p, p.p, sizeof(o.p));
	o.way = p.src == tac::kSrcNone ? -1.f : Dist3(p.p, g.manPos);
	if (gave) InterlockedIncrement(&g_groundPlaces[p.src]);
	if (!done) return true;
	InterlockedIncrement(&g_groundSearches);
	const bool hopped = gave && hop != tac::kLookFirst;
	if (hopped) InterlockedIncrement(&g_groundHops);
	if (!c.log || g_groundLines >= 1500) return true;
	g_groundLines++;
	char what[160];
	if (gave)
		_snprintf_s(what, sizeof(what), _TRUNCATE, "he gets %s, %.0f units from him, %.0f from his target", tac::SourceName(p.src),
			o.way, Dist3(p.p, g.targetPos));
	else if (hop != tac::kLookFirst) strcpy_s(what, "no such place, he stays");
	else _snprintf_s(what, sizeof(what), _TRUNCATE, "nothing hidden within fGroundMax %.0f, he stays where he stands", c.groundMax);
	Log("tactics ground: %08X at frame %u: a search for %s: tried %d of his unseen places, %d of his comrades', %d ring points; "
		"%d view tests%s: %s", ref, g_frameNo, tac::LookName(hop), g.tried[tac::kSrcOwn], g.tried[tac::kSrcComrade],
		g.tried[tac::kSrcRing], g.rays, g.spent ? " (the budget is used up)" : "", what);
	if (hopped)
		Log("tactics hop: %08X at frame %u (%s): from (%.0f, %.0f, %.0f) to (%.0f, %.0f, %.0f), gain %.0f %s", ref, g_frameNo,
			pattern == tac::kPatRound && hop == tac::kLookCreep ? "Round, beyond its reach" : tac::PatternName(pattern),
			from.p[0], from.p[1], from.p[2], p.p[0], p.p[1], p.p[2], hop == tac::kLookRound ?
			tac::SideGain(g.manPos, g.targetPos, p.p, g.side) : dist - Dist3(p.p, g.targetPos), hop == tac::kLookRound ?
			"degrees round his target" : "units nearer to his target");
	return true;
}

// After the engine's answer: read it, maybe put his home in its stead, keep it, log it. `before` is the place as it
// came in. Version 27: true when the call is to answer 0 (bNoPlaceFight; the place is then left as the engine wrote it,
// FindCombatLocation frees it). Version 39: `escape`, his rival's escape runs. Version 41, third build: `staysOut`, he is
// the man who stays out (F10View.staysOut). Version 42: `held`, the melee hold stands and he asks where to hide (type 10).
static bool FleeAfter(int site, char* state, void* path, char* place, int type, const UInt8* before, bool answer,
	bool repo, bool escape, bool staysOut, bool held) {
	char* controller = At<char*>(state, kStateController);
	char* man = controller ? At<char*>(controller, kControllerActor) : nullptr;
	if (!man) return false;
	char* target = At<char*>(controller, kControllerTarget);
	UInt32 ref = At<UInt32>(man, kFormRefId);
	double t = Now();
	const float* manPos = &At<float>(man, kRefPos);
	void* manSpace = SpaceOf(man);
	const float* targetPos = target && manSpace && SpaceOf(target) == manSpace ? &At<float>(target, kRefPos) : nullptr;

	// the engine's answer
	sq::PlaceView b = ViewOf(before), a = ViewOf(place);
	char* dest = At<char*>(state, kStateDestination);
	bool destSet = dest && At<UInt8>(dest, 0) == 1;
	const void* destRef = destSet ? At<void*>(dest, kDestRef) : nullptr;
	const float* destPoint = destSet && !destRef ? &At<float>(dest, kDestPoint) : nullptr;
	int engine = answer ? sq::FleeBranchOf(b, a, destSet, destRef, destPoint, path != nullptr, type != 10, manSpace)
		: sq::kFleeUnread;

	// his home (the actor's start), and whether it can be his place
	float home[3] = { 0.f, 0.f, 0.f };
	void* homeSpace = g_homeOk ? At<void*>(man, kActorStartSpace) : nullptr;
	if (homeSpace) memcpy(home, &At<float>(man, kActorStartPos), sizeof(home));
	float manToTarget = targetPos ? Dist3(manPos, targetPos) : -1.f;
	float homeToMan = homeSpace ? Dist3(home, manPos) : -1.f;
	float homeToTarget = homeSpace && targetPos ? Dist3(home, targetPos) : -1.f;
	int refusal = sq::HomeCheck(homeSpace != nullptr, homeSpace && homeSpace == manSpace, targetPos != nullptr, homeToTarget,
		manToTarget, homeToMan, g_set.homeMinFromTarget, g_set.homeMaxDistance);

	// his ratio against his threshold (the engine's ratio test, as the squad log reads it)
	float table[kConfidenceLevels];
	for (int k = 0; k < kConfidenceLevels; k++) table[k] = At<float>(kConfidenceTable + 4 * k);
	float ratio = At<float>(state, kStateRatio);
	float thr = sq::Threshold(table, kConfidenceLevels, At<UInt8>(state, kStateConfidence), At<float>(state, kStateConfidenceMod));
	// version 30: when F10's verdict sent him away by the odds, fHelpless reads F10's R and threshold
	if (g_set.f10.on) {
		F10View fv = F10Of(ref, state);
		if (fv.have && fv.verdict == 1 && fv.why == f10::kWhyOdds) { ratio = fv.R; thr = fv.thr; }
	}
	// version 39: a rival's escape is taken as helpless: his home first when it passes the home check
	bool helpless = !repo && (escape || sq::Helpless(ratio, thr, g_set.squadHelpless));

	// the plugin's answer: the place as it came in, with his start as its point (the engine's destination point does
	// the same, 0x99F44C). Version 30: a reposition gets no home.
	int out = repo ? engine : sq::FleeAnswer(engine, refusal == sq::kHomeOk, helpless, g_set.squadFleeHome);
	// version 40: a rival's escape at FindCombatLocation's call (F11, "The weak man's escape, decided", item 5): a door the
	// engine found, indoors and outdoors; outdoors his home when it passes the home check and lies at least fEscapeAway from
	// the player, else the away point; indoors without a door, without the engine's answer, or without the player in his
	// space: no place for this planning pass (he fights on until the next pass asks). The engine's ally, cover and
	// destination are not taken. The direct flee's call keeps version 39's way (the engine's answer, his home first).
	// Version 41, third build (F11, "After the second stopped run, decided", item 2): the man who stays out gets a place
	// that can hold, from f10::EscapePlace: the door, his home, where he stands when far, the away point at his try, where
	// he stands after three tries or without a door indoors or without the player in his space. The man whose escape runs
	// is not changed.
	const bool escFind = escape && site == 0;
	const f10::EscapeCfg& ec = g_set.f10.esc;
	float escPoint[3] = { 0.f, 0.f, 0.f };
	float escHomeToPlayer = -1.f, escToPlayer = -1.f, escPointToPlayer = -1.f;
	int escTurn = 0, escTryWas = 0, escTryNo = 0;
	f10::EscPlaceOut escOut = { f10::kEscPlaceRefused, 0, f10::kEscWhyNone, f10::kEscWhyNone };
	const char* escRefused = nullptr;
	bool escCorneredNow = false;   // version 41, fourth build: his record was set to cornered at this ask
	if (escFind) {
		char* cell = At<char*>(man, kRefParentCell);
		const bool interior = !cell || (At<UInt8>(cell, kCellFlags) & kCellInterior);
		char* player = Player();
		const float* playerPos = player && manSpace && SpaceOf(player) == manSpace ? &At<float>(player, kRefPos) : nullptr;
		if (homeSpace && playerPos) escHomeToPlayer = Dist3(home, playerPos);
		if (playerPos) escToPlayer = Dist3(manPos, playerPos);
		const bool third = staysOut && ec.stay > 0;
		const bool fleeNow = third && MemberGoal(controller) == kGoalFlee;   // as F10Judge reads it, before the lock
		f10::EscPlaceIn pin;
		memset(&pin, 0, sizeof(pin));
		pin.staysOut = staysOut;
		pin.answer = answer;
		pin.door = engine == sq::kFleeDoor;
		pin.interior = interior;
		pin.playerHere = playerPos != nullptr;
		pin.homeOk = refusal == sq::kHomeOk;
		pin.homeNotFarther = refusal == sq::kHomeNotFarther;
		pin.homeToPlayer = escHomeToPlayer;
		pin.toPlayer = escToPlayer;
		pin.stay = ec.stay;
		pin.cornerNear = ec.cornerNear;
		EnterCriticalSection(&g_squadLock);
		if (f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref)) {
			escTurn = m->escTurn;
			const bool mine = third && m->state == state;
			if (mine) {
				escTryWas = m->escTry;
				escTryNo = m->escTry = f10::EscapeTryNext(m->escTry, m->escAwayLast, fleeNow);
			}
			pin.turn = escTurn;
			pin.tryNo = escTryNo;
			escOut = f10::EscapePlace(pin, ec.away, g_set.rival.awayFar);
			if (mine) m->escAwayLast = escOut.place == f10::kEscPlaceAway;
			// version 41, fourth build: cornered, he fights now and for the rest of this fight; his try is not moved
			if (mine && escOut.why == f10::kEscWhyCornered && !m->escCornered) {
				f10::EscapeCornered(*m);
				escCorneredNow = true;
			}
		} else escOut = f10::EscapePlace(pin, ec.away, g_set.rival.awayFar);
		LeaveCriticalSection(&g_squadLock);
		if (escOut.place == f10::kEscPlaceDoor) out = sq::kFleeDoor;
		else if (escOut.place == f10::kEscPlaceHome) out = sq::kFleeHomeFirst;
		else if (escOut.place == f10::kEscPlaceStands) out = sq::kFleeStands;
		else if (escOut.place == f10::kEscPlaceAway) {
			escTurn = escOut.turn;
			f10::AwayPoint(playerPos, manPos, ec.run, escTurn, At<float>(kLookHeading), escPoint);
			escPointToPlayer = Dist3(escPoint, playerPos);
			out = sq::kFleeAway;
		} else {
			escRefused = escOut.why == f10::kEscWhyNoAnswer ? "the engine's function gave no answer" :
				escOut.why == f10::kEscWhyIndoors ? "indoors without a door" : escOut.why == f10::kEscWhyCornered ? "cornered" :
				"the player is not in his space";
			out = sq::kFleeFightsOn;
		}
		if (escCorneredNow) InterlockedIncrement(&g_escCornered);
	}
	// version 42 (F13, "The first build, designed", item 4): the engine's cover near him, else where he stands
	// Version 44 (item 5 of "What goes in before the play, decided"): with bGround a place his target cannot see
	float hideDist = -1.f;
	float hideMax = g_set.tactics.coverMax;
	GroundOut ground = { tac::kSrcNone, {}, -1.f };
	bool onGround = false;
	if (held) {
		if (GroundOn()) {
			hideMax = g_set.tactics.groundMax;
			onGround = GroundAnswer(state, path, place, before, engine, man, target, ref, manSpace, targetPos, t, ground);
		}
		if (onGround) {
			out = ground.src == tac::kSrcNone ? sq::kFleeStands : ground.src == tac::kSrcCover ? sq::kFleeCover : sq::kFleeGround;
			hideDist = ground.way;
		} else {
			if (engine == sq::kFleeCover && (!a.space || a.space == manSpace)) {
				const float pt[3] = { a.x, a.y, a.z };
				hideDist = Dist3(pt, manPos);
			}
			out = hideDist >= 0.f && hideDist <= hideMax ? sq::kFleeCover : sq::kFleeStands;
		}
		InterlockedIncrement(&g_hidePlaces);
	}
	if (out == sq::kFleeHome || out == sq::kFleeHomeFirst) {
		memcpy(place, before, kPlaceSize);
		At<float>(place, 0) = home[0];
		At<float>(place, 4) = home[1];
		At<float>(place, 8) = home[2];
		At<void*>(place, kPlaceSpace) = homeSpace;
		InterlockedIncrement(&g_flightHomes);
	} else if (out == sq::kFleeAway) {   // version 40: written as his home is, in his space
		memcpy(place, before, kPlaceSize);
		At<float>(place, 0) = escPoint[0];
		At<float>(place, 4) = escPoint[1];
		At<float>(place, 8) = escPoint[2];
		At<void*>(place, kPlaceSpace) = manSpace;
	} else if (out == sq::kFleeStands) {   // version 41, third build: written as the away point is, at his own position
		memcpy(place, before, kPlaceSize);
		At<float>(place, 0) = manPos[0];
		At<float>(place, 4) = manPos[1];
		At<float>(place, 8) = manPos[2];
		At<void*>(place, kPlaceSpace) = manSpace;
	} else if (out == sq::kFleeGround) {   // version 44: likewise, at the hidden point
		memcpy(place, before, kPlaceSize);
		At<float>(place, 0) = ground.p[0];
		At<float>(place, 4) = ground.p[1];
		At<float>(place, 8) = ground.p[2];
		At<void*>(place, kPlaceSpace) = manSpace;
	}
	// version 27: still nothing, so no place at all (FindCombatLocation, type 12)
	bool noPlace = !repo && sq::NoPlaceFights(g_set.squadNoPlaceFight, site == 0, type, answer, out);
	if (escRefused) noPlace = true;   // version 40
	if (noPlace) {
		out = sq::kFleeFightsOn;
		InterlockedIncrement(&g_flightNoPlace);
	}
	// version 30: a reposition takes only cover or an ally at most fRepositionMax from him. Any other answer is refused at
	// FindCombatLocation's call, as bNoPlaceFight refuses an empty one; at the direct flee's call (a man who left high
	// process) it cannot be refused cleanly, and the engine's answer stands there. Either way his record notes it.
	float repoDist = -1.f;
	bool repoOk = false, repoStarted = false;
	if (repo) {
		sq::PlaceView p = ViewOf(place);
		float pt[3] = { p.x, p.y, p.z };
		if (answer && (!p.space || p.space == manSpace)) repoDist = Dist3(pt, manPos);
		repoOk = answer && site == 0 && f10::RepoPlaceOk(engine == sq::kFleeCover, engine == sq::kFleeAlly, repoDist,
			g_set.f10.repositionMax);
		if (!repoOk && site == 0) {
			noPlace = true;
			out = sq::kFleeFightsOn;
		}
		EnterCriticalSection(&g_squadLock);
		f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
		if (m && m->state == state) {
			if (!repoOk) f10::RepoRefused(*m, t);
			else if (!m->repoActive) { f10::RepoStarted(*m, t); repoStarted = true; }
		}
		LeaveCriticalSection(&g_squadLock);
		// counted once per reposition: the engine may ask for the place of a running one again
		if (repoStarted) InterlockedIncrement(&g_repoStarts);
		else if (!repoOk) InterlockedIncrement(&g_repoRefusals);
		if (g_set.f10.log && (repoStarted || !repoOk) && g_f10RepoLines < 300) {
			g_f10RepoLines++;
			Log("f10 reposition: %08X at frame %u (%s): the engine's answer %s, %.0f units from him: %s", ref, g_frameNo,
				site == 0 ? "FindCombatLocation" : "the direct flee", sq::FleeBranchName(engine), LogNum(repoDist),
				repoOk ? "taken, the door shut; he moves there and rallies at once" : site == 0 ?
				"refused (only cover or an ally within fRepositionMax), he fights on" :
				"not cover or an ally near enough, but the direct flee's answer cannot be refused; his next verdict is fight");
		}
	}
	// version 40: one line per place given to an escaping man at FindCombatLocation's call, at most one per second and man
	if (escFind && (g_set.f10.log || g_set.rival.log)) {
		bool due = false, stays = false;
		EnterCriticalSection(&g_squadLock);
		if (f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref)) {
			due = escCorneredNow || t - m->escPlaceLineAt >= 1.0;   // version 41, fourth build: the cornered ask has its line
			if (due) m->escPlaceLineAt = t;
			stays = (escCorneredNow || f10::StaysOut(*m)) && g_escape.ref != ref;
		}
		if (g_escape.ref == ref) EscapeNearest(escToPlayer);
		LeaveCriticalSection(&g_squadLock);
		// version 41, third build: a try given up, once per try
		if (escTryNo > escTryWas && g_escLines < 400) {
			g_escLines++;
			char next[48];
			if (escTryNo < f10::kEscTries) _snprintf_s(next, sizeof(next), _TRUNCATE, "the away point at turn %d", escTryNo);
			else strcpy_s(next, "where he stands");
			Log("f10 escape place: %08X at frame %u: the away point at turn %d gave no Flee goal; the next is %s", ref, g_frameNo,
				escTryWas, next);
		}
		// version 41, fourth build: once per cornered man and fight
		if (escCorneredNow && g_escLines < 400) {
			g_escLines++;
			Log("f10 escape cornered: %08X at frame %u: where he would stand the player is %.0f units from him (fCornerNear %.0f); "
				"he fights for the rest of this fight", ref, g_frameNo, LogNum(escToPlayer), ec.cornerNear);
		}
		if (due && g_escLines < 400) {
			g_escLines++;
			char what[200];
			const int stood = escOut.why == f10::kEscWhyStay2 ? escOut.stood : escOut.why;
			char standWhy[96];
			if (stood == f10::kEscWhyFar)
				_snprintf_s(standWhy, sizeof(standWhy), _TRUNCATE, "%.0f units from the player, fAwayFar %.0f", escToPlayer,
					g_set.rival.awayFar);
			else strcpy_s(standWhy, stood == f10::kEscWhyTries ? "three away points gave no Flee goal" :
				stood == f10::kEscWhyIndoors ? "indoors without a door" : "the player is not in his space");
			if (escRefused)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "refused, %s: no place in this pass, he fights on", escRefused);
			else if (out == sq::kFleeDoor) _snprintf_s(what, sizeof(what), _TRUNCATE, "a door (the engine's)");
			else if (out == sq::kFleeStands) _snprintf_s(what, sizeof(what), _TRUNCATE, "where he stands (%s)", standWhy);
			else if (out == sq::kFleeHomeFirst && escOut.why == f10::kEscWhyStay2)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "his home, %.0f units from the player (iEscapeStay 2, in the place of "
					"where he stands: %s; fEscapeAway %.0f)", escHomeToPlayer, standWhy, ec.away);
			else if (out == sq::kFleeHomeFirst)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "his home, %.0f units from the player (fEscapeAway %.0f)", escHomeToPlayer,
					ec.away);
			else _snprintf_s(what, sizeof(what), _TRUNCATE, "the away point at turn %d (%s) at (%.0f, %.0f, %.0f), %.0f units from "
				"the player, %.0f from him%s", escTurn, escTurn == 1 ? "+40 degrees" : escTurn == 2 ? "-40 degrees" : "straight",
				escPoint[0], escPoint[1], escPoint[2], escPointToPlayer, ec.run,
				homeSpace ? refusal == sq::kHomeOk ? "; his home is nearer to the player than fEscapeAway" : "; his home fails the "
				"home check" : "");
			Log("f10 escape place: %08X at frame %u%s: %s; he is %.0f units from the player", ref, g_frameNo,
				stays ? " (he got away and stays in the world)" : "", what, LogNum(escToPlayer));
		}
	}
	// version 42: one line per place given to a held man; the same answer again within a second writes none
	if (held && g_set.tactics.log) {
		bool due = false;
		EnterCriticalSection(&g_squadLock);
		if (f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref)) {
			due = m->tac.placeWas != out || t - m->tac.placeLineAt >= 1.0;
			if (due) { m->tac.placeWas = out; m->tac.placeLineAt = t; }
		}
		LeaveCriticalSection(&g_squadLock);
		if (due && g_tacPlaceLines < 600) {
			g_tacPlaceLines++;
			char what[96];
			if (out == sq::kFleeGround)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "%s, %.0f units from him", tac::SourceName(ground.src), hideDist);
			else if (out == sq::kFleeCover) _snprintf_s(what, sizeof(what), _TRUNCATE, "the engine's cover, %.0f units from him", hideDist);
			else if (hideDist >= 0.f)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "where he stands (the cover is %.0f units from him, %s %.0f)",
					hideDist, GroundOn() ? "fGroundMax" : "fMeleeCoverMax", hideMax);
			else strcpy_s(what, "where he stands");
			Log("tactics hide place: %08X at frame %u: the engine's answer %s; he gets %s; his target is %.0f units from him", ref,
				g_frameNo, sq::FleeBranchName(engine), what, LogNum(manToTarget));
		}
	}
	InterlockedIncrement(&g_flightAnswers);
	sq::PlaceView fin = ViewOf(place);
	// an ally's or a destination's reference: the place moves with it (the rally measures against it)
	const void* followed = out == sq::kFleeAlly || out == sq::kFleeDestination ? fin.ref : nullptr;

	// kept for the man; a line unless the same answer in the same fight had one within kFlightLineGap
	bool line = false;
	int linesHeld = 0;
	EnterCriticalSection(&g_squadLock);
	if (sq::Flight* f = sq::FlightNote(g_flights, _countof(g_flights), ref)) {
		bool repeat = f->branch == out && f->state == state && t - f->lineAt < kFlightLineGap;
		if (f->state != state) f->rallying = false;
		f->state = state; f->at = t; f->branch = out; f->type = type;
		// version 30: a place without a space is in his (cover: FindCombatLocation gives it his space after the call,
		// 0x99B520). Until version 29 the null was kept, and no rally started at cover (RallyCheck needs the same space).
		f->x = fin.x; f->y = fin.y; f->z = fin.z; f->space = fin.space ? fin.space : manSpace;
		f->ally = followed;
		f->allyRef = FormIdOf(followed);
		if (g_set.squadLog) {
			if (repeat) f->linesHeld++;
			else { line = true; linesHeld = f->linesHeld; f->linesHeld = 0; f->lineAt = t; }
		}
	}
	LeaveCriticalSection(&g_squadLock);
	if (!line || g_flightLines >= 600) return noPlace;
	g_flightLines++;

	char engineText[200], homeText[200], outText[160], refText[24] = "";
	if (engine == sq::kFleeNothing || engine == sq::kFleeUnread) engineText[0] = 0;
	else PlaceText(engineText, sizeof(engineText), a, manPos, manSpace, targetPos);
	if ((engine == sq::kFleeAlly || engine == sq::kFleeDestination) && a.ref)
		_snprintf_s(refText, sizeof(refText), _TRUNCATE, " %08X", FormIdOf(a.ref));
	if (homeSpace) {
		sq::PlaceView h = { home[0], home[1], home[2], homeSpace, nullptr, 0 };
		char at[160];
		PlaceText(at, sizeof(at), h, manPos, manSpace, targetPos);
		_snprintf_s(homeText, sizeof(homeText), _TRUNCATE, "%s: %s", at, sq::HomeRefusalName(refusal));
	} else _snprintf_s(homeText, sizeof(homeText), _TRUNCATE, "%s", g_homeOk ? "none (no start)" : "not read");
	if (held)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "%s (the melee hold)", out == sq::kFleeCover ? "the engine's cover" :
			out == sq::kFleeGround ? tac::SourceName(ground.src) : "where he stands");
	else if (escRefused)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "none, FindCombatLocation is told it failed: he fights on until the "
			"next pass (a rival's escape: %s)", escRefused);
	else if (escape && (out == sq::kFleeHome || out == sq::kFleeHomeFirst))
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "his home (a rival's escape)");
	else if (out == sq::kFleeAway)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "the away point, turn %d (a rival's escape)", escTurn);
	else if (out == sq::kFleeStands)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "where he stands (a rival's escape; he stays out)");
	else if (escape) _snprintf_s(outText, sizeof(outText), _TRUNCATE, "the engine's (a rival's escape)");
	else if (repo && repoOk) _snprintf_s(outText, sizeof(outText), _TRUNCATE, "the engine's (an F10 reposition)");
	else if (repo && site == 0)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "none, FindCombatLocation is told it failed: he fights on (an F10 "
			"reposition takes only cover or an ally within %.0f units)", g_set.f10.repositionMax);
	else if (out == engine) _snprintf_s(outText, sizeof(outText), _TRUNCATE, "the engine's");
	else if (out == sq::kFleeFightsOn)
		_snprintf_s(outText, sizeof(outText), _TRUNCATE, "none, FindCombatLocation is told it failed: he fights on (bNoPlaceFight)");
	else _snprintf_s(outText, sizeof(outText), _TRUNCATE, "his home (%s)", out == sq::kFleeHome ? "bFleeHome" : "fHelpless");
	char heldText[64] = "";
	if (linesHeld)
		_snprintf_s(heldText, sizeof(heldText), _TRUNCATE, "; answers like the last one without a line before this one: %d", linesHeld);
	Log("squad flight: %08X (type %d, %s) at frame %u: the engine's answer %s%s%s%s; his home %s; ratio %.3g against "
		"%.3g%s; the place he gets: %s%s", ref, type, site == 0 ? "FindCombatLocation" : "the direct flee", g_frameNo,
		sq::FleeBranchName(engine), refText, engineText[0] ? " " : "", engineText, homeText, LogNum(ratio), LogNum(thr),
		helpless ? " (helpless)" : "", outText, heldText);
	return noPlace;
}

typedef bool(__thiscall* FleePlace_t)(char* state, void* path, char* place, int type);
static bool FleePlaceAt(int site, UInt32 next, char* state, void* path, char* place, int type) {
	FleePlace_t engine = reinterpret_cast<FleePlace_t>(next);
	if (g_disabled || g_squadOff || !state || !place || !(g_set.squadLog || g_set.squadFleeHome ||
		g_set.squadHelpless > 0.f || g_set.squadRally || g_set.squadNoPlaceFight || g_set.f10.on))
		return engine(state, path, place, type);
	UInt8 before[kPlaceSize];
	bool read = true, repo = false, escape = false, staysOut = false, held = false;
	__try {
		memcpy(before, place, kPlaceSize);
		// version 30: an F10 reposition shuts the door before the engine looks for a place (the engine's own way: the
		// stamp at +0xE0 shuts it for fCombatFleeUseDoorRestrictTime). Version 39: not for a rival's escape.
		if (g_set.f10.on) {
			char* controller = At<char*>(state, kStateController);
			char* man = controller ? At<char*>(controller, kControllerActor) : nullptr;
			if (man) {
				F10View v = F10Of(At<UInt32>(man, kFormRefId), state);
				repo = v.repo;
				escape = v.escape;
				staysOut = v.staysOut;
				// version 42: a held man who asks where to hide; the escape goes first, a reposition asks with type 12
				held = v.held && g_set.tactics.hold && site == 0 && type == 10 && !escape;
				if (held) repo = false;
			}
			if (repo) At<float>(state, kStateDoorStamp) = At<float>(kGameClock);
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the flight place, before", GetExceptionCode()); read = false; }
	bool answer = engine(state, path, place, type);
	if (!read) return answer;
	bool noPlace = false;
	__try {
		noPlace = FleeAfter(site, state, path, place, type, before, answer, repo, escape, staysOut, held);
		if (held) answer = true;   // version 42: he has a place whatever the engine's function answered
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the flight place", GetExceptionCode()); }
	// version 27: bNoPlaceFight; FindCombatLocation's own way for a failed place (0x99B459)
	return noPlace ? false : answer;
}
static bool __fastcall FleeFindHook(char* state, void*, void* path, char* place, int type) {
	return FleePlaceAt(0, g_nextFleeFind, state, path, place, type);
}
static bool __fastcall FleeDirectHook(char* state, void*, void* path, char* place, int type) {
	return FleePlaceAt(1, g_nextFleeDirect, state, path, place, type);
}

// ---- version 45: the shooter's place (F13, "What goes in before the play, decided", item 6; engine.h, "The shooter's place").
// Whether a man standing at the point would see his target: 1 yes, 0 no, -1 not asked. He is the looker and the target the
// target actor. Where his own body stands in the way, the same line is asked from the target to him, which passes it by.
static int ShooterSees(GroundAsk& g, const float* point) {
	if (!RayAllowed(g)) return -1;
	const bool turned = tac::OwnBodyInWay(g.targetPos, g.manPos, point, tac::kChest);
	bool sees = false;
	__try {
		sees = turned ? reinterpret_cast<ViewTest_t>(kViewTest)(g.target, g.man, g.targetPos, point, 1, -1) :
			reinterpret_cast<ViewTest_t>(kViewTest)(g.man, g.target, point, g.targetPos, 1, -1);
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { AskFault(g, "the view test", GetExceptionCode()); return -1; }
	return sees ? 1 : 0;
}

// The engine's role of a man: the word in his entry of the group's members, while the group runs a strategy. May fault.
static int EngineRoleOf(char* group, const char* man) {
	if (!group || !At<char*>(group, kGroupStrategy)) return 0;
	char* data;
	const UInt32 count = MemberCount(group, data);
	for (UInt32 i = 0; i < count; i++)
		if (At<char*>(data, i * kMemberSize + kMemberActor) == man) return At<int>(data, i * kMemberSize + kMemberRole);
	return 0;
}

// The place the plugin writes: a plain point in his space, all else as the place came in.
static void WritePoint(char* place, const UInt8* before, const float* p, void* space) {
	memcpy(place, before, kPlaceSize);
	At<float>(place, 0) = p[0];
	At<float>(place, 4) = p[1];
	At<float>(place, 8) = p[2];
	At<void*>(place, kPlaceSpace) = space;
	At<void*>(place, kPlaceRef) = nullptr;
}

// After the cover search's answer to an ask of type 4; returns the answer FindCombatLocation gets. The engine's own place
// stays, and a man with a role of the plugin's keeps it as his place. Engine calls outside the lock; may fault.
static bool ShooterPlace(char* state, void* path, char* place, const UInt8* before, bool answer) {
	char* controller = At<char*>(state, kStateController);
	char* man = controller ? At<char*>(controller, kControllerActor) : nullptr;
	char* target = controller ? At<char*>(controller, kControllerTarget) : nullptr;
	void* space = man ? SpaceOf(man) : nullptr;
	if (!target || !space || SpaceOf(target) != space) return answer;
	bool read;
	char* gun = WeaponInHand(man, read);
	if (!gun || !tac::GunType(At<UInt8>(gun, kWeapType))) return answer;
	const float recordMax = At<float>(gun, kWeapMaxRange);
	const UInt32 ref = At<UInt32>(man, kFormRefId), targetRef = At<UInt32>(target, kFormRefId);
	const int engineRole = EngineRoleOf(At<char*>(controller, kControllerGroup), man);
	const tac::Cfg c = g_set.tactics;
	GroundAsk g;
	memset(&g, 0, sizeof(g));
	g.shooter = true;
	g.man = man;
	g.target = target;
	memcpy(g.manPos, &At<float>(man, kRefPos), sizeof(g.manPos));
	memcpy(g.targetPos, &At<float>(target, kRefPos), sizeof(g.targetPos));
	g.space = space;
	g.outdoors = !(At<UInt8>(At<char*>(man, kRefParentCell), kCellFlags) & kCellInterior);
	g.side = tac::SideOf(ref);
	g.t = Now();

	tac::Role role;
	EnterCriticalSection(&g_squadLock);
	f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
	const bool his = f10::FreshVerdict(m, state, g.t, g_set.f10.fresh) >= 0 && m->tac.people;
	if (his) role = m->tac.role;
	LeaveCriticalSection(&g_squadLock);
	if (!his || (role.kind == tac::kRoleNone && engineRole != kRoleFlankValue)) return answer;

	const int src = role.kind == tac::kRoleHigh ? tac::kShotHigh : c.flankPlace ? tac::kShotSide : tac::kShotNone;
	float at[3] = { 0.f, 0.f, 0.f }, turn = 0.f;
	int got = tac::kShotNone, tried = 0;
	bool gave = false, noPlace = false;
	int dropped[tac::kHighWhys] = {}, noHeight = 0, failedNear = 0, fitting = 0;   // version 50: a high search's points
	if (answer) {
		if (role.kind == tac::kRoleNone) return true;
		const sq::PlaceView v = ViewOf(place);
		at[0] = v.x; at[1] = v.y; at[2] = v.z;
		got = tac::kShotEngine;
		gave = role.place.src != got || Dist3(at, role.place.p) > tac::kFailedNear;
	} else {
		// an old cover of his in the path object would be tied to the plugin's point (engine.h): no point then
		if (src == tac::kShotNone || !g_viewOk || tac::GaveUp(role.place) || (path && At<UInt32>(path, kPathCoverEdge)))
			return false;
		if (tac::ShotStands(role, src, targetRef, g.targetPos)) {
			WritePoint(place, before, role.place.p, space);
			return true;
		}
		if (src == tac::kShotSide) {
			const float d = tac::SideDistance(Dist3(g.manPos, g.targetPos), recordMax, c);
			for (int i = 0; i < tac::kSidePoints && got == tac::kShotNone; i++) {
				tac::SidePoint(i, g.manPos, g.targetPos, d, g.side, at);
				at[2] = g.targetPos[2];
				if (g.outdoors && (!g_heightOk || !GroundHeight(g, at, at[2]))) { if (g.faulted) return false; continue; }
				if (tac::NearFailed(role.place, at)) continue;
				const int sees = ShooterSees(g, at);
				if (sees < 0) break;
				tried++;
				if (sees) { got = src; turn = tac::SideTurn(i); }
			}
		} else if (g.outdoors && g_heightOk) {
			float points[tac::kRingPoints][3];
			int n = 0, order[tac::kHighTests];
			const float first = tac::Bearing(g.manPos, g.targetPos);
			for (int i = 0; i < tac::kRingPoints; i++) {
				float* p = points[n];
				tac::RingPoint(i, g.manPos, first, c.highWalk, p);
				if (!GroundHeight(g, p, p[2])) { if (g.faulted) return false; noHeight++; continue; }
				const int why = tac::HighTest(p, g.manPos, g.targetPos, recordMax, c);
				if (why != tac::kHighOk) dropped[why]++;
				else if (tac::NearFailed(role.place, p)) failedNear++;
				else n++;
			}
			fitting = n;
			const int picked = tac::HighPick(points, n, order);
			for (int i = 0; i < picked && got == tac::kShotNone; i++) {
				const int sees = ShooterSees(g, points[order[i]]);
				if (sees < 0) break;
				tried++;
				if (sees) { got = src; memcpy(at, points[order[i]], sizeof(at)); }
			}
		}
		if (g.faulted) return false;
		gave = got != tac::kShotNone;
		// no high ground ends the role, unless the second's budget cut the search before its first test
		noPlace = !gave && src == tac::kShotHigh && !(g.spent && !tried);
	}

	bool stands = false, line = false;
	EnterCriticalSection(&g_squadLock);
	m = f10::ManFind(g_men, _countof(g_men), ref);
	if (m && m->state == state && m->tac.role.kind == role.kind) {   // no verdict ended the role meanwhile
		tac::Role& r = m->tac.role;
		stands = true;
		if (gave) {
			tac::PlaceGive(r.place, got, at, targetRef, g.t);
			memcpy(r.targetAt, g.targetPos, sizeof(r.targetAt));
		} else if (noPlace) {
			tac::RoleStop(r, tac::kRoleEndNoPlace, g.manPos, g.t);
			g_roleWatch[m - g_men].man = 0;
		} else if (!answer && r.place.src != tac::kShotNone) tac::PlaceEnd(r.place);   // the target has moved, and no new point
		line = gave || r.lineWas != got || g.t - r.lineAt >= 1.0;
		if (line) { r.lineAt = g.t; r.lineWas = got; }
	}
	LeaveCriticalSection(&g_squadLock);
	if (!stands) return answer;
	if (got == tac::kShotSide || got == tac::kShotHigh) WritePoint(place, before, at, space);
	if (gave) InterlockedIncrement(&g_shotPlaces[got]);
	else if (got == tac::kShotNone) InterlockedIncrement(&g_shotNothing);
	if (noPlace) InterlockedIncrement(&g_roleEnds[tac::kRoleEndNoPlace]);
	const char* whose = role.kind == tac::kRoleNone ? "the engine's flank role" : tac::RoleName(role.kind);
	if (c.log && line && (gave || got == tac::kShotNone) && g_shotLines < 1000) {
		g_shotLines++;
		char what[160];
		const float toTarget = Dist3(at, g.targetPos), way = Dist3(at, g.manPos);
		if (got == tac::kShotEngine)
			_snprintf_s(what, sizeof(what), _TRUNCATE, "a cover; he keeps it, %.0f units from his target, %.0f from him", toTarget, way);
		else if (got == tac::kShotSide)
			_snprintf_s(what, sizeof(what), _TRUNCATE, "none; he gets a side point, turned %.0f degrees, %.0f units from his target, "
				"%.0f from him", turn, toTarget, way);
		else if (got == tac::kShotHigh)
			_snprintf_s(what, sizeof(what), _TRUNCATE, "none; he gets high ground, %.0f units over his target, %.0f from it, %.0f "
				"from him", at[2] - g.targetPos[2], toTarget, way);
		else strcpy_s(what, "none; he gets nothing");
		char high[400] = "";   // version 50: each point under the first test it did not pass
		if (!answer && src == tac::kShotHigh && g.outdoors && g_heightOk) {
			const int noView = tried - (got == tac::kShotHigh ? 1 : 0);
			_snprintf_s(high, sizeof(high), _TRUNCATE, "; high ground, of %d points: %d too low over his target, %d too low over him, "
				"%d nearer to the target than %.0f, %d beyond his closing distance %.0f, %d without a view; %d without a height, %d "
				"near a failed place, %d not tested", tac::kRingPoints, dropped[tac::kHighUnderTarget], dropped[tac::kHighUnderHim],
				dropped[tac::kHighNear], tac::kHighFar, dropped[tac::kHighBeyond], tac::Closing(recordMax, c), noView, noHeight,
				failedNear, fitting - tried);
		}
		Log("tactics flank place: %08X at frame %u (%s): the engine's answer %s; %d points tested, %d view tests%s%s", ref, g_frameNo,
			whose, what, tried, g.rays, g.spent ? " (the budget is used up)" : "", high);
	}
	if (noPlace && c.log && g_roleLines < 1000) {
		g_roleLines++;
		Log("tactics role: %08X at frame %u: %s ends after %.1f s: %s", ref, g_frameNo, whose, g.t - role.givenAt,
			tac::RoleEndName(tac::kRoleEndNoPlace));
	}
	return answer || gave;
}

typedef bool(__thiscall* CoverFind_t)(char* state, void* weapon, char* query, void* path, char* place, int type);
static bool __fastcall CoverFindHook(char* state, void*, void* weapon, char* query, void* path, char* place, int type) {
	CoverFind_t engine = reinterpret_cast<CoverFind_t>(g_nextCoverFind);
	if (type != kPlaceTypeFlank || !state || !place || !ShootOn()) return engine(state, weapon, query, path, place, type);
	UInt8 before[kPlaceSize];
	bool kept = true;
	__try { memcpy(before, place, kPlaceSize); }
	__except (EXCEPTION_EXECUTE_HANDLER) { ShootFault("the flank place, before", GetExceptionCode()); kept = false; }
	const bool answer = engine(state, weapon, query, path, place, type);
	if (!kept) return answer;
	__try { return ShooterPlace(state, path, place, before, answer); }
	__except (EXCEPTION_EXECUTE_HANDLER) { ShootFault("the flank place", GetExceptionCode()); }
	return answer;
}

// The world state's build at 0x9AAC5B, for the planner: a man with a role of the plugin's gets property 0x13 = 1 when no
// strategy of his group runs. `frame` is the builder's EBP.
typedef void(__thiscall* WorldSet_t)(char* world, int property, int value);
static void __stdcall OnWorldState(char* frame) {
	if (!ShootOn() || !g_worldSetOk) return;
	__try {
		if (*reinterpret_cast<char**>(frame - kRoleFrameStrategyBelow)) return;
		const char* actor = *reinterpret_cast<char**>(frame - kRoleFrameActorBelow);
		if (!actor) return;
		const LONG ref = LONG(At<UInt32>(actor, kFormRefId)), now = LONG(Now() * 1000.0);
		for (const RoleWatch& w : g_roleWatch) {
			if (w.man != ref || !ref) continue;
			if (w.until < now) return;
			reinterpret_cast<WorldSet_t>(kWorldSet)(*reinterpret_cast<char**>(frame - kRoleFrameWorldBelow), kPropertyRole,
				kRoleFlankValue);
			InterlockedIncrement(&g_rolesSet);
			return;
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { ShootFault("the role in the world state", GetExceptionCode()); }
}
// At the call: [esp] the return address, ECX the state, EBP the builder's frame. The engine's function runs last.
static __declspec(naked) void RoleHook() {
	__asm {
		push ecx
		push ebp
		call OnWorldState
		pop ecx
		jmp dword ptr [g_nextRole]
	}
}

// Version 48: CombatActionHide's execute function, from its vtable, for the step runner on the thread that plans. The engine's
// function runs first, once and in every case; then the Hide it has just made gets fHopRest as its time and gives its place up
// at the end, for a held man (his last verdict, fresh) whose gang's pattern hops at his distance. Every other Hide stays the engine's.
static void HideRest(char* controller) {
	char* man = At<char*>(controller, kControllerActor);
	char* target = At<char*>(controller, kControllerTarget);
	const void* state = At<void*>(controller, kControllerState);
	if (!man || !target || !state) return;
	const UInt32 ref = At<UInt32>(man, kFormRefId);
	const double t = Now();
	int pattern = tac::kPatNone;
	EnterCriticalSection(&g_squadLock);
	const f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
	if (m && m->state == state && m->tac.state == tac::kHeld && f10::FreshVerdict(m, state, t, g_set.f10.fresh) >= 0)
		pattern = m->tac.pattern;
	LeaveCriticalSection(&g_squadLock);
	if (pattern == tac::kPatNone) return;
	const float dist = TargetDistance(man, target);
	if (dist < 0.f || tac::HopLook(pattern, dist, g_set.tactics) == tac::kLookFirst) return;
	char* hide = At<char*>(controller, kControllerProcedure2);
	if (!hide || At<UInt32>(hide, 0) != kVtblProcHide || At<UInt32>(hide, kProcedureState) != 0) return;
	const float was = At<float>(hide, kHideTime), rest = g_set.tactics.hopRest;
	At<float>(hide, kHideTime) = rest;
	At<UInt8>(hide, kHideGivesUp) = 1;
	InterlockedIncrement(&g_restsSet);
	if (!g_set.tactics.log || g_restLines >= 200) return;
	g_restLines++;
	Log("tactics rest: %08X at frame %u (%s), %.0f units from his target: his Hide lasts %.1f s (the engine's %.0f) and gives its "
		"place up at the end", ref, g_frameNo, tac::PatternName(pattern), dist, rest, was);
}
typedef void(__thiscall* HideExecute_t)(void* action, char* controller, int value);
static void __fastcall HideExecuteHook(void* action, void*, char* controller, int value) {
	reinterpret_cast<HideExecute_t>(g_nextHideExecute)(action, controller, value);
	if (!controller || !HopsOn()) return;
	__try { HideRest(controller); }
	__except (EXCEPTION_EXECUTE_HANDLER) { HopFault("the Hide's rest", GetExceptionCode()); }
}

// The rally's place now: an ally or a destination's reference kept with the answer is read again while it is still an
// actor with the same ref id; a fault there only means it is gone (no squad fault).
static bool ReadFollowed(const void* followed, UInt32 followedRef, float* point, const void*& space) {
	__try {
		UInt32 vtbl = At<UInt32>(followed, 0);
		if (vtbl != kVtblCharacter && vtbl != kVtblCreature && vtbl != kVtblPlayer) return false;
		if (At<UInt32>(followed, kFormRefId) != followedRef) return false;
		const float* p = &At<float>(followed, kRefPos);
		point[0] = p[0]; point[1] = p[1]; point[2] = p[2];
		space = SpaceOf(static_cast<const char*>(followed));
		return true;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return false; }
}

// The rally of one member at his group's update. Everything from the game is read before the lock is taken; the
// weigh's timer is written after it is left. Version 27: the length is written only while +0xD8 is not 1, and again
// at each update until the gate has answered for the rally (sq::RallyWeighDue).
static void RallyCheck(char* actor, char* controller, char* state, UInt32 ref, double t) {
	sq::Flight f;
	bool have = false;
	EnterCriticalSection(&g_squadLock);
	if (const sq::Flight* e = sq::FlightEntry(g_flights, _countof(g_flights), ref)) { f = *e; have = true; }
	LeaveCriticalSection(&g_squadLock);
	if (!have) return;
	float stamp = At<float>(state, kStateHitStamp);
	int fst = At<UInt8>(state, kStateRatioMode);
	bool sameFight = f.state == state;
	if (f.rallying) {
		int end = sq::RallyEnds(f.rallyStart, t, g_set.rallyTime, f.rallyStamp, stamp, sameFight);
		if (end == sq::kRallyGoesOn) {
			// version 27: his weigh kept due until the gate answers (only while the gate's call is the plugin's)
			if (!g_weighOk || !sq::RallyWeighDue(f.rallyWeighed, fst)) return;
			int writes = 0;
			EnterCriticalSection(&g_squadLock);
			sq::Flight* e = sq::FlightEntry(g_flights, _countof(g_flights), ref);
			bool due = e && e->rallying && e->state == state && !e->rallyWeighed;
			if (due) writes = ++e->rallyDueWrites;
			LeaveCriticalSection(&g_squadLock);
			if (!due) return;
			At<float>(state, kStateWeighTimer + 4) = 0.f;
			if (writes != 1) return;                     // the start or an earlier update made it due already
			InterlockedIncrement(&g_rallyDueLater);
			if (g_set.squadLog && g_rallyDueLines < 300) {
				g_rallyDueLines++;
				Log("squad rally: %08X stopped running (fst %d) at frame %u, %.1f s into his rally: his weigh is made due",
					ref, fst, g_frameNo, t - f.rallyStart);
			}
			return;
		}
		EnterCriticalSection(&g_squadLock);
		if (sq::Flight* e = sq::FlightEntry(g_flights, _countof(g_flights), ref)) e->rallying = false;
		LeaveCriticalSection(&g_squadLock);
		if (end == sq::kRallyHit) At<float>(state, kStateWeighTimer + 4) = 0.f;
		if (g_set.squadLog && g_rallyLines < 300) {
			g_rallyLines++;
			Log("squad rally: %08X's rally ends at frame %u after %.1f s: %s", ref, g_frameNo, t - f.rallyStart,
				end == sq::kRallyHit ? "a hit damaged him; his weigh is made due" : end == sq::kRallyTimeOver ?
				"its time is over" : "his fight is another one");
		}
		return;
	}
	// version 30: an F10 reposition rallies at its place with or without bRally, and at once (no quiet wait)
	F10View fv = { false, -1, 0, -1, false, 0.f, 0.f, false };
	if (g_set.f10.on) fv = F10Of(ref, state);
	if (fv.escape) return;   // version 39: no rally starts for a man whose rival's escape runs
	bool repo = fv.repo;
	if (!(g_set.squadRally || repo) || !sameFight || !sq::FlightHasPlace(f) || MemberGoal(controller) != kGoalFlee) return;
	// version 33 ([F10] bFledHolds): a man F10 judges in mode full stays away until the true odds change; no rally
	if (!repo && g_set.f10.on && g_set.f10.c.fledHolds && F10FullFresh(ref, state, t)) return;
	float place[3] = { f.x, f.y, f.z };
	const void* placeSpace = f.space;
	bool followed = f.ally && ReadFollowed(f.ally, f.allyRef, place, placeSpace);
	void* space = SpaceOf(actor);
	float dist = Dist3(&At<float>(actor, kRefPos), place);
	float hurt = sq::HurtSeconds(At<float>(kGameClock), stamp);
	int within = sq::RalliesWithin(f, t, g_set.squadFledMemory);
	if (!sq::RallyStarts(true, true, true, space && space == placeSpace, dist, g_set.rallyArrive, hurt,
		repo ? 0.f : g_set.rallyQuiet, within, g_set.rallyMax)) return;
	bool due = sq::RallyWeighDue(false, fst);        // version 27: not while he still runs
	bool started = false;
	EnterCriticalSection(&g_squadLock);
	sq::Flight* e = sq::FlightEntry(g_flights, _countof(g_flights), ref);
	if (e && e->state == state && !e->rallying) {
		e->rallying = true;
		e->rallyStart = t;
		e->rallyStamp = stamp;
		e->rallyWeighed = false;
		e->rallyDueWrites = due ? 1 : 0;
		sq::RallyNote(*e, t);
		started = true;
	}
	LeaveCriticalSection(&g_squadLock);
	if (!started) return;
	if (due) At<float>(state, kStateWeighTimer + 4) = 0.f;
	InterlockedIncrement(&g_ralliesStarted);
	if ((g_set.squadLog || (repo && g_set.f10.log)) && g_rallyLines < 300) {
		g_rallyLines++;
		char hit[48];
		if (hurt < 0.f) _snprintf_s(hit, sizeof(hit), _TRUNCATE, "nobody has hit him in this fight");
		else _snprintf_s(hit, sizeof(hit), _TRUNCATE, "not hit for %.1f s", hurt);
		Log("squad rally: %08X reached his %s place (%s%s, %.0f units from it; %s) at frame %u: he stands for %.1f s, his "
			"weigh %s (rally %d within %.0f s, at most %d)", ref, repo ? "F10 reposition's" : "flight", sq::FleeBranchName(f.branch),
			followed ? ", followed" : "", dist, hit, g_frameNo, g_set.rallyTime,
			due ? "is made due" : "waits until he stops running (fst 1)", within + 1, g_set.squadFledMemory, g_set.rallyMax);
	}
}

// For the ratio gate: true while a rally holds this man (bRally); `since` is its age. Version 27: the gate's answer
// is noted for the rally (rallyWeighed), so the group update stops making his weigh due.
static bool RallyHolds(char* state, UInt32 ref, float stamp, double t, double& since) {
	bool holds = false;
	EnterCriticalSection(&g_squadLock);
	sq::Flight* f = sq::FlightEntry(g_flights, _countof(g_flights), ref);
	if (f && f->rallying && f->state == state &&
		sq::RallyEnds(f->rallyStart, t, g_set.rallyTime, f->rallyStamp, stamp, true) == sq::kRallyGoesOn) {
		holds = true;
		since = t - f->rallyStart;
		f->rallyWeighed = true;
	}
	LeaveCriticalSection(&g_squadLock);
	return holds;
}

// One row per member. Everything that reads the game happens before the lock is taken, so a fault leaves no
// lock held. `text` gets the rows, `roles` a short list for the strategy line.
static int SquadRows(char* group, double t, int strategy, bool forced, char* text, size_t size, char* roles,
	size_t rolesSize) {
	char* data;
	UInt32 count = MemberCount(group, data);
	UInt32 targets = At<UInt32>(group, kGroupTargets + kArrayCount);
	float px = 0.f, py = 0.f, pz = 0.f;
	bool havePlayer = false;
	if (char* player = Player()) {
		px = At<float>(player, kRefPos); py = At<float>(player, kRefPos + 4); pz = At<float>(player, kRefPos + 8);
		havePlayer = true;
	}
	// version 24: the group's two strengths and the ratio test's table, the same for every row of this write
	float gown = At<float>(group, kGroupStrengthOwn), genemy = At<float>(group, kGroupStrengthEnemy);
	float table[kConfidenceLevels];
	for (int k = 0; k < kConfidenceLevels; k++) table[k] = At<float>(kConfidenceTable + 4 * k);
	size_t used = 0, rolesUsed = 0;
	roles[0] = 0;
	int rows = 0;
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
		char* entry = data + i * kMemberSize;
		char* actor = At<char*>(entry, kMemberActor);
		if (!actor) continue;
		int role = At<int>(entry, kMemberRole);
		char* controller = nullptr;
		char* state = MemberState(actor, &controller);
		UInt32 proc1 = 0, proc2 = 0;
		if (controller) {
			if (char* p = At<char*>(controller, kControllerProcedure1)) proc1 = At<UInt32>(p, 0);
			if (char* p = At<char*>(controller, kControllerProcedure2)) proc2 = At<UInt32>(p, 0);
		}
		int det = state ? At<int>(state, kStateDetection) : -999;
		int gun = state ? (At<float>(state, kStateRangeGun) < At<float>(state, kStateRangeAll) ? 0 : 1) : -1;
		int out = state ? At<UInt8>(state, kStateOut) : -1;
		float sx = state ? At<float>(state, kStateLastSeen) : 0.f, sy = state ? At<float>(state, kStateLastSeen + 4) : 0.f,
			sz = state ? At<float>(state, kStateLastSeen + 8) : 0.f;
		// version 24: what the engine weighs for this man. With no state: -1 for the numbers that are never
		// below 0 in the game, 0 for the others.
		float ax = At<float>(actor, kRefPos), ay = At<float>(actor, kRefPos + 4), az = At<float>(actor, kRefPos + 8);
		float dist = havePlayer ? std::sqrt((ax - px) * (ax - px) + (ay - py) * (ay - py) + (az - pz) * (az - pz)) : -1.f;
		float ratio = state ? At<float>(state, kStateRatio) : -1.f;
		int conf = state ? At<UInt8>(state, kStateConfidence) : -1;
		float cmod = state ? At<float>(state, kStateConfidenceMod) : 0.f;
		float thr = state ? sq::Threshold(table, kConfidenceLevels, conf, cmod) : -1.f;
		int weak = state ? (sq::Outmatched(thr, ratio) ? 1 : 0) : -1;
		float str = state ? At<float>(state, kStateStrength) : -1.f;
		float sbase = state ? At<float>(state, kStateStrengthBase) : -1.f;
		int fst = state ? At<UInt8>(state, kStateRatioMode) : -1;
		float rall = state ? At<float>(state, kStateRangeAll) : -1.f, rgun = state ? At<float>(state, kStateRangeGun) : -1.f;
		int goal = MemberGoal(controller);
		// version 25: since the last hit that damaged him (the game's clock), and since he was last seen fleeing
		float hurt = state ? sq::HurtSeconds(At<float>(kGameClock), At<float>(state, kStateHitStamp)) : -1.f;
		double fled = FledAge(At<UInt32>(actor, kFormRefId), t);
		// version 26: the branch of his last flight place and its point
		float fpx, fpy;
		int fplace = FlightOf(At<UInt32>(actor, kFormRefId), fpx, fpy);
		// version 30: his F10 verdict in this fight and what it was made from (the table is only read once it is whole)
		F10Cols fc = F10ColsOf(At<UInt32>(actor, kFormRefId), state, t);
		const char* fkind = g_f10TableOk && fc.kind >= 0 && fc.kind < g_f10Table.kindCount ? g_f10Table.kinds[fc.kind].name : "-";
		// version 42: his controller's target and its distance, the weapon in his hands, his animation action, the tactics
		char* tgt = controller ? At<char*>(controller, kControllerTarget) : nullptr;
		bool weaponRead;
		char* weapon = WeaponInHand(actor, weaponRead);
		int wtype = weapon ? At<UInt8>(weapon, kWeapType) : -1;
		float wmax = weapon ? At<float>(weapon, kWeapMaxRange) : 0.f;
		int act = HighProcess(actor) ? At<short>(At<char*>(actor, kActorProcess), kProcAnimAction) : -1;
		const float at[3] = { ax, ay, az };
		const float gdist = fc.gsrc ? Dist3(at, fc.place) : -1.f;   // version 44
		const float fpdist = fc.fpsrc ? Dist3(at, fc.fplace) : -1.f;   // version 45
		int n = _snprintf_s(text + used, size - used, _TRUNCATE,
			"%.3f,%u,%08X,%d,%d,%u,%u,%u,%08X,%d,%.1f,%.1f,%.1f,%d,%d,%d,%.1f,%.1f,%.1f,%08X,%08X,%.1f,%.1f,%.1f,"
			"%.1f,%.6g,%.6g,%d,%d,%.6g,%.6g,%.6g,%d,%d,%.6g,%.6g,%.1f,%.1f,%.2f,%.2f,%d,%.1f,%.1f,"
			"%d,%.6g,%.6g,%.6g,%d,%d,%.6g,%.6g,%.6g,%s,%.6g,%d,%d,"
			"%08X,%.1f,%d,%.6g,%d,%d,%d,%.6g,%.2f,%.2f,"
			"%d,%d,%.1f,%d,%d,%d,%.1f\n",
			t, g_frameNo, reinterpret_cast<UInt32>(group), strategy, forced ? 1 : 0, count, targets, i,
			At<UInt32>(actor, kFormRefId), role, ax, ay, az, det, gun, out, sx, sy, sz, proc1, proc2, px, py, pz,
			LogNum(dist), LogNum(ratio), LogNum(thr), weak, conf, LogNum(cmod), LogNum(str), LogNum(sbase), fst, goal,
			LogNum(gown), LogNum(genemy), LogNum(rall), LogNum(rgun), LogNum(hurt), fled, fplace, LogNum(fpx), LogNum(fpy),
			fc.verdict, LogNum(fc.own), LogNum(fc.est), LogNum(fc.trueSum), fc.known, fc.targets, LogNum(fc.R),
			LogNum(fc.thr), LogNum(fc.J), fkind, LogNum(fc.health), fc.level, fc.hold,
			tgt ? At<UInt32>(tgt, kFormRefId) : 0, LogNum(TargetDistance(actor, tgt)), wtype, LogNum(wmax), act, fc.mh, fc.mhw,
			LogNum(fc.rcap), LogNum(fc.tlook), LogNum(fc.tsee), fc.pat, fc.gsrc, LogNum(gdist), fc.ghid,
			fc.prole, fc.fpsrc, LogNum(fpdist));
		if (n < 0) { text[used] = 0; break; }       // the buffer is full: the rows so far are written
		used += size_t(n);
		rows++;
		int r = _snprintf_s(roles + rolesUsed, rolesSize - rolesUsed, _TRUNCATE, "%s%08X=%d", rolesUsed ? " " : "",
			At<UInt32>(actor, kFormRefId), role);
		if (r > 0) rolesUsed += size_t(r);
	}
	return rows;
}

static void SquadLogGroup(char* group) {
	double t = Now();
	char* running = At<char*>(group, kGroupStrategy);
	int strategy = running ? At<int>(running, kStrategyType) : -1;
	bool forced = At<UInt8>(group, kGroupStrategyForced) != 0;

	// is a row due, or did the strategy change? (the lock guards the table and the file only)
	bool changed = false, due = false;
	int before = -1;
	EnterCriticalSection(&g_squadLock);
	SquadSeen* slot = nullptr;
	SquadSeen* oldest = &g_squadSeen[0];
	for (SquadSeen& s : g_squadSeen) {
		if (s.group == group) { slot = &s; break; }
		if (s.last < oldest->last) oldest = &s;
	}
	if (!slot) {
		slot = oldest;
		slot->group = group; slot->last = -1e9; slot->strategy = -1; slot->forced = false;
	}
	before = slot->strategy;
	changed = strategy != slot->strategy || forced != slot->forced;
	due = t - slot->last >= double(g_set.squadLogInterval);
	if (changed || due) { slot->last = t; slot->strategy = strategy; slot->forced = forced; }
	LeaveCriticalSection(&g_squadLock);
	if (!changed && !due) return;

	// version 24: a row is up to about 330 characters, so the rows go to the heap and not to this thread's stack
	// (version 23 kept 14 KB there). A fault while the rows are built leaves this buffer behind; the third fault
	// switches the part off.
	const size_t kRowMax = 768;                  // version 25: two more columns; 26: three; 30: eleven; 42: eight; 43: two; 44: four; 45: three
	char roles[16 * kSquadMaxMembers];
	char* text = static_cast<char*>(malloc(kRowMax * kSquadMaxMembers));
	if (!text) return;
	text[0] = 0;
	int rows = SquadRows(group, t, strategy, forced, text, kRowMax * kSquadMaxMembers, roles, sizeof(roles));
	if (changed && g_squadChangeLines < 600) {
		g_squadChangeLines++;
		Log("squad: group 0x%08X at frame %u: strategy %s -> %s%s; %d members, roles (1 flank, 2 fall back, 3 ambush, "
			"4 advance): %s", reinterpret_cast<UInt32>(group), g_frameNo, StrategyName(before), StrategyName(strategy),
			forced ? " (forced from the console)" : "", rows, roles[0] ? roles : "none");
	}
	if (rows && g_squadCsv) {
		EnterCriticalSection(&g_squadLock);
		fputs(text, g_squadCsv);
		fflush(g_squadCsv);
		LeaveCriticalSection(&g_squadLock);
	}
	free(text);
}

// ---- version 24: the flank notice (docs/feature-plan.md, F3, "After step 5b", item 6). The group's update only
// notes that a flank against the player has started (any thread); the next camera frame, on the main thread,
// reads the player's values and shows the message or says why not.
struct NoticeSeen { char* group; int strategy; double seen; };
static NoticeSeen g_noticeSeen[32];           // behind g_squadLock
static volatile LONG g_noticePending = 0;     // 1: a flank against the player started since the last camera frame
static UInt32 g_noticeGroup = 0;              // behind g_squadLock: the group and its members at that update
static int g_noticeMembers = 0, g_noticeFlankers = 0;
static double g_noticeLast = -1.0;            // the camera frame's clock at the last notice shown (main thread)
static int g_noticeLines = 0;
static bool g_noticeFnOk = false;             // the HUD's message function starts as read from the game (load)

static bool PlayerIsTarget(char* group, char* player) {
	if (!player) return false;
	char* data = At<char*>(group, kGroupTargets + kArrayData);
	UInt32 count = At<UInt32>(group, kGroupTargets + kArrayCount);
	if (!data || count > 4096) return false;     // a count beyond that is not a target list
	for (UInt32 i = 0; i < count; i++)
		if (At<char*>(data, i * kTargetSize + kTargetActor) == player) return true;
	return false;
}

static void SquadNoticeCheck(char* group) {
	char* running = At<char*>(group, kGroupStrategy);
	int now = running ? At<int>(running, kStrategyType) : -1;
	// everything from the game is read before the lock is taken
	bool target = now == kStrategyTypeFlank && PlayerIsTarget(group, Player());
	int members = 0, flankers = 0;
	if (target) {
		char* data;
		UInt32 count = MemberCount(group, data);
		for (UInt32 i = 0; i < count; i++) {
			if (!At<char*>(data, i * kMemberSize + kMemberActor)) continue;
			members++;
			if (At<int>(data, i * kMemberSize + kMemberRole) == 1) flankers++;
		}
	}
	double t = Now();
	EnterCriticalSection(&g_squadLock);
	NoticeSeen* slot = nullptr;
	NoticeSeen* spare = &g_noticeSeen[0];
	for (NoticeSeen& s : g_noticeSeen) {
		if (s.group == group) { slot = &s; break; }
		if (!spare->group) continue;              // an empty place is found already
		if (!s.group || s.seen < spare->seen) spare = &s;
	}
	int before = slot ? slot->strategy : -1;
	if (!slot) { slot = spare; slot->group = group; }
	slot->strategy = now;
	slot->seen = t;
	if (sq::FlankStarted(before, now) && target) {
		g_noticeGroup = reinterpret_cast<UInt32>(group);
		g_noticeMembers = members;
		g_noticeFlankers = flankers;
		InterlockedExchange(&g_noticePending, 1);
	}
	LeaveCriticalSection(&g_squadLock);
}

typedef bool(__cdecl* QueueUIMessage_t)(const char* text, UInt32 emotion, const char* icon, const char* sound, float seconds,
	bool next);
const float kNoticeSeconds = 3.f;             // how long the HUD shows the text

static void SquadNoticeFrame(char* player, double t) {
	if (!InterlockedExchange(&g_noticePending, 0)) return;
	if (g_disabled || g_squadOff || !g_set.noticeEnable) return;
	EnterCriticalSection(&g_squadLock);
	UInt32 group = g_noticeGroup;
	int members = g_noticeMembers, flankers = g_noticeFlankers;
	LeaveCriticalSection(&g_squadLock);
	float per = -1.f, surv = -1.f, intel = -1.f;
	char why[160];
	why[0] = 0;
	__try {
		if (!g_agilityOk || !g_noticeFnOk) {
			_snprintf_s(why, sizeof(why), _TRUNCATE, "not shown: the %s does not start as read from the game",
				!g_noticeFnOk ? "HUD's message function (0x7052F0)" : "actor value read (0x66EF50)");
		} else {
			typedef float(__thiscall* Av_t)(void* owner, UInt32 code);
			Av_t av = reinterpret_cast<Av_t>(kGetActorValueCut);
			void* owner = player + kActorAvOwner;
			per = av(owner, kAV_Perception);
			surv = av(owner, kAV_Survival);
			intel = av(owner, kAV_Intelligence);
			sq::NoticeNeeds needs = { g_set.noticePerception, g_set.noticeSurvival, g_set.noticeIntelligence };
			if (!sq::NoticeQualifies(per, surv, intel, needs))
				_snprintf_s(why, sizeof(why), _TRUNCATE, "not shown: the character does not notice it");
			else if (!sq::NoticeDue(t, g_noticeLast, g_set.noticeCooldown))
				_snprintf_s(why, sizeof(why), _TRUNCATE, "not shown: the last notice was %.1f s ago", t - g_noticeLast);
			else {
				reinterpret_cast<QueueUIMessage_t>(kQueueUIMessage)(g_set.noticeText, 0, nullptr, nullptr, kNoticeSeconds, false);
				g_noticeLast = t;
				_snprintf_s(why, sizeof(why), _TRUNCATE, "shown: \"%s\"", g_set.noticeText);
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		SquadFault("the flank notice", GetExceptionCode());
		return;
	}
	if (g_noticeLines < 200) {
		g_noticeLines++;
		Log("squad: flank notice at frame %u: group 0x%08X started a flank against the player (%d members, %d with the "
			"flank role); Perception %.0f, Survival %.0f, Intelligence %.0f (needed %d, %d or %d); %s", g_frameNo, group,
			members, flankers, per, surv, intel, g_set.noticePerception, g_set.noticeSurvival, g_set.noticeIntelligence, why);
	}
}

// ---- version 25: the memory of men who fled and the ratio gate (docs/feature-plan.md, F3, "Version 25, the
// design"). The group's update notes every member it finds with the Flee goal, with the combat state of his
// fight. With [Squad] bFledRemember, a remembered man found in a later fight (another state) gets his first
// weigh at once: the length of the weigh's timer is set to 0, so the state's next update weighs him (the gate
// is open for him, RatioGateHook). Everything from the game is read before the lock is taken; the one write
// comes after it is left.
static void SquadFledWalk(char* group) {
	char* data;
	UInt32 count = MemberCount(group, data);
	double t = Now();
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
		char* actor = At<char*>(data, i * kMemberSize + kMemberActor);
		if (!actor) continue;
		char* controller = nullptr;
		char* state = MemberState(actor, &controller);
		if (!state) continue;
		UInt32 ref = At<UInt32>(actor, kFormRefId);
		// version 26: the rally, before the memory's own work (both read the same member); version 30: also for F10's
		// repositions
		if (g_set.squadRally || g_set.f10.on) RallyCheck(actor, controller, state, ref, t);
		bool fleeing = MemberGoal(controller) == kGoalFlee;
		bool due = false;
		double age = 0.0;
		EnterCriticalSection(&g_squadLock);
		if (fleeing) sq::FledNote(g_fled, _countof(g_fled), ref, t, state);
		else if (g_set.squadFledRemember) {
			sq::Fled* f = sq::FledEntry(g_fled, _countof(g_fled), ref);
			if (sq::FledRemembered(f, t, g_set.squadFledMemory) && sq::FledNewFight(f, state)) {
				f->state = state;
				due = true;
				age = t - f->last;
			}
		}
		LeaveCriticalSection(&g_squadLock);
		if (!due) continue;
		At<float>(state, kStateWeighTimer + 4) = 0.f;
		InterlockedIncrement(&g_weighDue);
		if (g_set.squadLog && g_weighDueLines < 300) {
			g_weighDueLines++;
			Log("squad weigh: %08X, last seen fleeing %.1f s ago, is in a new fight (state 0x%08X) at frame %u: his first "
				"weigh is made due", ref, age, reinterpret_cast<UInt32>(state), g_frameNo);
		}
	}
}

// Version 30: [Squad] bScriptFight (docs/feature-plan.md, F3, "After F3", item 6). True while a fight a script started
// with StartCombat holds for this man in this state: nobody has damaged him since the order. A pending order is bound to
// this state when the state is new and the order at most 10 s old.
static bool ScriptFightHolds(UInt32 ref, const void* state, float stamp, double t) {
	bool holds = false, bound = false;
	double age = 0.0;
	EnterCriticalSection(&g_squadLock);
	if (f10::Order* o = f10::OrderFind(g_orders, _countof(g_orders), ref)) {
		bound = f10::OrderBinds(*o, state, t);
		holds = f10::ScriptHolds(*o, state, stamp);
		age = t - o->at;
	}
	LeaveCriticalSection(&g_squadLock);
	if (bound && (g_set.squadLog || g_set.f10.log) && g_orderLines < 300) {
		g_orderLines++;
		Log("script fight: %08X's order of %.1f s ago is bound to his new fight (state 0x%08X) at frame %u", ref, age,
			reinterpret_cast<UInt32>(state), g_frameNo);
	}
	return holds;
}

// The engine's function runs first. When its value shuts the gate, [Squad] bWeighOnSight opens it for every man,
// bFledRemember for a man seen fleeing within fFledMemory seconds: the plugin returns 0, as if he had just been
// hit, and the engine weighs him now. The man is taken only when his own controller holds this state.
// Version 26: [Squad] bRally comes first. For a man a rally holds, the answer is 1000 s whatever the engine's
// value: the engine then leaves his ratio at 100.
typedef float(__thiscall* TimeSince_t)(float* stamp);
static float __fastcall RatioGateHook(float* stamp, void*) {
	float game = reinterpret_cast<TimeSince_t>(g_nextRatioGate)(stamp);
	if (g_disabled || g_squadOff || !stamp) return game;
	bool rallyOn = g_set.squadRally || g_set.f10.on;   // version 30: F10's repositions rally too
	if (!rallyOn && !sq::GateShut(game)) return game;
	bool onSight = g_set.squadWeighOnSight, fledOn = g_set.squadFledRemember;
	if (!rallyOn && !onSight && !fledOn) return game;
	float out = game;
	__try {
		char* state = reinterpret_cast<char*>(stamp) - kStateHitStamp;
		char* controller = At<char*>(state, kStateController);
		char* actor = controller ? At<char*>(controller, kControllerActor) : nullptr;
		double since = 0.0;
		if (actor && rallyOn && MemberState(actor) == state &&
			RallyHolds(state, At<UInt32>(actor, kFormRefId), *stamp, Now(), since)) {
			out = sq::kRallyGateSeconds;
			if (g_set.squadLog && g_rallyGateLines < 300) {
				g_rallyGateLines++;
				Log("squad rally: the gate answers %.0f s for %08X at frame %u (his rally is %.1f s old; the engine's value "
					"%.1f s): his ratio stays 100", sq::kRallyGateSeconds, At<UInt32>(actor, kFormRefId), g_frameNo, since,
					LogNum(game));
			}
		} else if (actor && sq::GateShut(game) && (onSight || fledOn) && MemberState(actor) == state) {
			UInt32 ref = At<UInt32>(actor, kFormRefId);
			double t = Now(), age = -1.0;
			bool remembered = false;
			if (fledOn) {
				EnterCriticalSection(&g_squadLock);
				const sq::Fled* f = sq::FledEntry(g_fled, _countof(g_fled), ref);
				remembered = sq::FledRemembered(f, t, g_set.squadFledMemory);
				if (f) age = t - f->last;
				LeaveCriticalSection(&g_squadLock);
			}
			// version 30: in a fight a script started, the gate is left to the engine until his first damaging hit
			bool script = g_set.scriptFight && ScriptFightHolds(ref, state, *stamp, t);
			if (script) {
				if ((g_set.squadLog || g_set.f10.log) && g_scriptGateLines < 300) {
					g_scriptGateLines++;
					Log("squad weigh: the gate is left to the engine for %08X at frame %u: a script started his fight and "
						"nobody has damaged him since", ref, g_frameNo);
				}
			} else if (onSight || remembered) {
				out = 0.f;
				InterlockedIncrement(&g_weighOpened);
				if (g_set.squadLog && g_weighLines < 300) {
					g_weighLines++;
					float hurt = sq::HurtSeconds(At<float>(kGameClock), *stamp);
					char why[48], hit[48];
					if (remembered) _snprintf_s(why, sizeof(why), _TRUNCATE, "last seen fleeing %.1f s ago", age);
					else _snprintf_s(why, sizeof(why), _TRUNCATE, "on sight");
					if (hurt < 0.f) _snprintf_s(hit, sizeof(hit), _TRUNCATE, "nobody has hit him in this fight");
					else _snprintf_s(hit, sizeof(hit), _TRUNCATE, "his last hit %.1f s ago", hurt);
					Log("squad weigh: the gate is opened for %08X at frame %u (%s; %s)", ref, g_frameNo, why, hit);
				}
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the ratio gate", GetExceptionCode()); out = game; }
	return out;
}

// ---- version 30: F10's verdicts, made at the group's update (docs/feature-plan.md, F10, "The design", items 2 to 10)
struct F10Target { char* actor; UInt32 ref; float strength, reach; const float* pos; };

static const char* VerdictName(int v, int mode) {
	return v < 0 ? "none" : v == 0 ? "fight" : mode == f10::kReposition ? "reposition" : "give way";
}

// Version 34 (F7, "The design", items 2 and 3): what a candidate needs, read from the game before the lock. False when he
// cannot be one at all (no E line for the base F10 took his kind from, not an NPC, dead, a teammate; version 35: an
// enable state parent with [Rival] bParented 0); `targetOk` tells
// whether his controller's target is the player or a teammate of the player.
static bool RivalCandidateOf(char* actor, UInt32 ref, const f10::KeyOut& key, char* ctlTarget, float health, double t,
	rival::Candidate& c, bool& targetOk) {
	targetOk = false;
	const rival::EBase* e = rival::FindE(g_rivalTable, key.key);
	if (!e) return false;
	// version 47: a band beyond version 41's six has rivals only while the on-sight test runs
	if (rival::WiderBand(g_rivalTable.bands[e->band].id) && !SightTest()) return false;
	rival::CandIn in;
	memset(&in, 0, sizeof(in));
	in.npc = At<UInt32>(actor, 0) == kVtblCharacter;
	in.alive = At<UInt32>(actor, kActorLifeState) == 0;
	in.teammate = At<UInt8>(actor, kActorTeammate) != 0;
	char* player = Player();
	in.targetPlayer = ctlTarget && ctlTarget == player;
	in.targetTeammate = ctlTarget && ctlTarget != player && At<UInt32>(ctlTarget, 0) == kVtblCharacter &&
		At<UInt8>(ctlTarget, kActorTeammate) != 0;
	in.hasE = true;
	if (!in.npc || !in.alive || in.teammate) return false;
	// version 35: his enable state parent; with bParented 0 such a man cannot be one (and is not kept for iDebugMake)
	UInt32 parent = EnableParentOf(actor);
	in.parented = parent != 0;
	if (!rival::CanBeRival(in, g_set.rival.parented)) return false;
	targetOk = rival::CanBeCandidate(in, g_set.rival.parented);
	memset(&c, 0, sizeof(c));
	c.ref = ref;
	c.parent = parent;
	c.base = e->key;
	c.band = e->band;
	char* base = At<char*>(actor, kRefBaseForm);
	c.sex = base && (At<UInt32>(base, kNpcBaseFlags) & 1) ? 1 : 0;
	// the weapon in his hand: types 0 to 2 are melee; none, or one not read, counts as a gun
	char* proc = At<char*>(actor, kActorProcess);
	char* info = proc && At<UInt32>(proc, kProcLevel) <= 1 ? At<char*>(proc, kProcWeaponInfo) : nullptr;
	char* weapon = info ? At<char*>(info, 8) : nullptr;
	c.melee = weapon && At<UInt8>(weapon, kFormType) == kFormTypeWeapon && At<UInt8>(weapon, kWeapType) <= 2;
	c.health = health;
	c.t = t;
	memcpy(c.pos, &At<float>(actor, kRefPos), sizeof(c.pos));
	void* space = SpaceOf(actor);
	c.space = FormIdOf(space);
	char* cell = At<char*>(actor, kRefParentCell);
	c.interior = !cell || (At<UInt8>(cell, kCellFlags) & kCellInterior);
	void* homeSpace = g_homeOk ? At<void*>(actor, kActorStartSpace) : nullptr;
	if (homeSpace) {
		memcpy(c.home, &At<float>(actor, kActorStartPos), sizeof(c.home));
		c.homeSpace = FormIdOf(homeSpace);
	}
	return true;
}
static bool IsLastStand(UInt32 ref) {   // behind g_squadLock
	for (int i = 0; i < g_lastStandCount; i++)
		if (g_lastStand[i] == ref) return true;
	return false;
}
// Version 41, second build (F11, "After the stopped first run, decided", item 3): the player's side for the original that
// keeps away is the player, or an NPC or creature with the teammate flag. (RivalCandidateOf's test, NPCs only, is not this.)
static bool PlayerSide(char* a, char* player) {
	if (!a) return false;
	if (a == player) return true;
	const UInt32 v = At<UInt32>(a, 0);
	return (v == kVtblCharacter || v == kVtblCreature) && At<UInt8>(a, kActorTeammate) != 0;
}

// Version 42 (F13, "The first build, designed", item 3): what the melee hold's step takes from the game, read before the
// lock. `people`: he is of the rule (an NPC record of a kind with a mode, in high process, no teammate of the player); the
// range rule asks only for that. in.t, in.J, in.sinceJoin and version 43's in.sight are filled behind the lock.
static void TacticsRead(char* actor, char* state, int kindMode, bool high, char* target, char* members, UInt32 count,
	tac::In& in, bool& people) {
	memset(&in, 0, sizeof(in));
	in.dist = in.sinceJoin = -1.f;
	in.sinceHit = sq::HurtSeconds(At<float>(kGameClock), At<float>(state, kStateHitStamp));
	in.maxGap = g_set.f10.fresh;
	in.noGround = in.sinceGo = -1.f;   // version 44: filled behind the lock, with in.ground and in.pattern
	in.pattern = tac::kPatNone;
	people = high && kindMode != f10::kNone && At<UInt32>(actor, 0) == kVtblCharacter && !At<UInt8>(actor, kActorTeammate);
	if (!people || !g_set.tactics.hold || !target || At<UInt32>(target, kActorLifeState) != 0) return;
	bool read;
	char* mine = WeaponInHand(actor, read);
	if (!read) return;
	if (mine) {
		const int type = At<UInt8>(mine, kWeapType);
		if (!tac::MeleeType(type) && !(g_set.tactics.thrown && tac::ThrownType(type))) return;   // version 43: throwers
	}
	in.dist = TargetDistance(actor, target);
	if (in.dist < 0.f || !HoldsGun(target) || !At<UInt8>(At<char*>(target, kActorProcess), kProcWeaponOut)) return;
	in.scope = true;
	const float* targetPos = &At<float>(target, kRefPos);
	if (target == Player())
		in.aimed = tac::PointedAt(targetPos, &At<float>(actor, kRefPos), At<float>(kLookHeading), g_set.tactics.view);
	else {
		const UInt32 v = At<UInt32>(target, 0);
		char* controller = nullptr;
		if (v == kVtblCharacter || v == kVtblCreature) MemberState(target, &controller);
		in.aimed = controller && At<char*>(controller, kControllerTarget) == actor;
	}
	void* space = SpaceOf(target);
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers) && !in.fireCover; i++) {
		char* other = At<char*>(members, i * kMemberSize + kMemberActor);
		if (!other || other == actor || other == target || At<UInt32>(other, kActorLifeState) != 0) continue;
		char* os = MemberState(other);
		if (!os || At<UInt8>(os, kStateOut) || !HoldsGun(other) || SpaceOf(other) != space) continue;
		in.fireCover = Dist3(&At<float>(other, kRefPos), targetPos) <= g_set.tactics.fireCover;
	}
}

// Version 45 (F13, "What goes in before the play, decided", item 6): what the shooter's role takes from the game, read before
// the lock. `people` is TacticsRead's; in.J, and that his verdict is to fight, are filled behind the lock.
static void RoleRead(char* actor, char* state, char* controller, char* target, char* group, bool people, int living,
	const f10::Enemy* enemies, int nt, double t, tac::RoleIn& in) {
	memset(&in, 0, sizeof(in));
	in.t = t;
	in.maxGap = g_set.f10.fresh;
	memcpy(in.pos, &At<float>(actor, kRefPos), sizeof(in.pos));
	in.dist = target && At<UInt32>(target, kActorLifeState) == 0 ? TargetDistance(actor, target) : -1.f;
	in.scope = people && in.dist >= 0.f;
	if (in.dist >= 0.f) memcpy(in.target, &At<float>(target, kRefPos), sizeof(in.target));
	in.strategy = group && At<char*>(group, kGroupStrategy);
	in.engineRole = EngineRoleOf(group, actor);
	bool read;
	char* weapon = WeaponInHand(actor, read);
	in.type = weapon ? At<UInt8>(weapon, kWeapType) : -1;
	in.gun = weapon && tac::GunType(in.type) ? At<UInt32>(weapon, kFormRefId) : 0;
	in.recordMax = weapon ? At<float>(weapon, kWeapMaxRange) : 0.f;
	in.nearest = in.dist;   // his own target counts too when the group's list lacks it
	for (int j = 0; j < nt; j++)
		if (in.nearest < 0.f || enemies[j].dist < in.nearest) in.nearest = enemies[j].dist;
	in.others = living;
	char* cell = At<char*>(actor, kRefParentCell);
	in.outdoors = cell && !(At<UInt8>(cell, kCellFlags) & kCellInterior);
	in.heights = g_heightOk;
	in.goalFlank = MemberGoal(controller) == kGoalFlank;
	in.u = f10::RoleDraw(At<UInt32>(actor, kFormRefId), reinterpret_cast<UInt32>(state));
}

// Version 46: where a draw's numbers come from, for its line; the judgement follows.
static const char* FromText(const tac::Doctrine* d) { return d ? "the table, J" : "the formula at J"; }

// Version 45: the counts and the lines of one verdict's change, outside the lock.
static void RoleLines(UInt32 ref, const char* kind, UInt32 target, const tac::Role& was, const tac::Role& now,
	const tac::RoleIn& in, int event, bool ended, int given, bool notDrawn, float chance) {
	const char* whose = was.kind == tac::kRoleNone ? "the engine's flank role" : tac::RoleName(was.kind);
	if (event == tac::kPlaceTaken && was.kind != tac::kRoleNone) InterlockedIncrement(&g_rolesTaken);
	if (ended) InterlockedIncrement(&g_roleEnds[now.end]);
	if (given != tac::kRoleNone && !notDrawn) InterlockedIncrement(&g_rolesGiven[given]);
	if (!g_set.tactics.log || g_roleLines >= 1000) return;
	if (event == tac::kPlaceTaken || event == tac::kPlaceFailed) {
		g_roleLines++;
		Log("tactics role: %08X at frame %u: %s: the place is %s, %.1f s after it was given; he is %.0f units from it", ref, g_frameNo,
			whose, event == tac::kPlaceTaken ? "taken, his plan is Flank" : "without a Flank plan", in.t - was.place.givenAt,
			LogNum(Dist3(in.pos, was.place.p)));
	}
	if (ended) {
		g_roleLines++;
		char where[96] = "";
		if (in.dist >= 0.f)
			_snprintf_s(where, sizeof(where), _TRUNCATE, "; turned %.0f degrees round his target, now %.0f units from it",
				std::fabs(tac::Wrap(tac::Bearing(in.target, in.pos) - was.startBearing)) * 180.f / tac::kPi, in.dist);
		const float ran = was.ran + float(in.t - was.at < in.maxGap ? in.t - was.at : in.maxGap);
		Log("tactics role: %08X at frame %u: %s ends after %.1f s: %s%s; %.0f units higher than at the start", ref, g_frameNo, whose,
			ran, tac::RoleEndName(now.end), where, in.pos[2] - was.startPos[2]);
	}
	if (given != tac::kRoleNone) {
		g_roleLines++;
		Log("tactics role: %08X (%s) at frame %u: %s%s: weapon %08X (type %d, record maximum %.0f), %.0f units from his target %08X; "
			"the draw %.3f against %.2f, from %s %.2f%s", ref, kind, g_frameNo, notDrawn ? "not drawn in this fight, " :
			"gets ", tac::RoleName(given), in.gun, in.type, in.recordMax, in.dist, target, in.u, chance, FromText(in.doctrine), in.J,
			g_set.tactics.debugRoles ? " (bDebugRoles: every draw passes)" : "");
	}
}

// One member's verdict. Everything from the game is read first; then his record is taken under the lock. Version 40:
// `group`, the engine's group, for the weak man's escape.
static void F10Judge(char* actor, char* state, UInt32 ref, const F10Target* targets, int nt, char* members, UInt32 count,
	double t, char* group) {
	const cfg::Settings::F10Set& fs = g_set.f10;
	f10::KeyOut key = f10::ResolveKey(g_f10Table, KeyOf(actor));
	if (key.kind < 0) return;
	const f10::Kind& kind = g_f10Table.kinds[key.kind];
	int current = 0, form = 0;
	ConfidenceOf(actor, current, form);
	f10::Conf conf = f10::ConfRules(current, form, key.as3, At<UInt8>(state, kStateConfidenceStart),
		At<UInt8>(state, kStateConfidence));
	f10::ManIn in;
	memset(&in, 0, sizeof(in));
	// version 39: bNoGiveWay gives a full-mode man of confidence 1 to 3 the mode reposition, unless his kind is in
	// sGiveWayKinds; `mode38` is the mode version 38 gives him (the verdict line names it when it differs)
	const int mode38 = f10::ModeFor(kind.mode, conf.own);
	in.mode = f10::ModeFor(kind.mode, conf.own, fs.noGiveWay, key.kind < f10::kMaxKinds && g_giveWay[key.kind]);
	in.kindJudgement = kind.judgement;
	in.kindNerve = kind.nerve;
	in.recover = kind.recover;
	in.conf = conf.eff;
	void* owner = actor + kActorAvOwner;
	AvFloat_t av = reinterpret_cast<AvFloat_t>(kGetActorValueCut);
	in.perception = av(owner, kAV_Perception);
	in.intelligence = av(owner, kAV_Intelligence);
	in.level = float(reinterpret_cast<GetLevel_t>(kGetLevel)(actor));
	in.health = HealthShare(actor);
	in.strength = At<float>(state, kStateStrength);
	in.reach = ReachOf(actor);
	in.u = f10::SpreadOf(ref, reinterpret_cast<UInt32>(state));
	in.high = HighProcess(actor);
	const float* pos = &At<float>(actor, kRefPos);
	// the group's targets: detected now at iKnownLevel or more (a man not in high process has no records: every target
	// counts for him, as the engine counts), else looked up in his memory below. Version 33 (iKnownValue): his
	// controller's target also counts as known now when the group's detection value of it (the state's +0x6C, which the
	// engine sends him to attack on) is iKnownValue or more.
	char* controller = At<char*>(state, kStateController);
	char* ctlTarget = controller ? At<char*>(controller, kControllerTarget) : nullptr;
	int groupValue = At<int>(state, kStateDetection);
	int targetLevel = -1;
	// version 41: the original of a record that is away is tested on his controller's target and his group's targets (below)
	const bool stayOn = g_set.rival.on && g_rivalReady && fs.on;
	char* const playerNow = stayOn ? Player() : nullptr;
	bool sideInGroup = false;
	f10::Enemy enemies[kF10Targets];
	bool now[kF10Targets];
	for (int j = 0; j < nt; j++) {
		if (stayOn && !sideInGroup) sideInGroup = PlayerSide(targets[j].actor, playerNow);
		f10::Enemy& e = enemies[j];
		e.strength = targets[j].strength;
		e.reach = targets[j].reach;
		e.dist = Dist3(pos, targets[j].pos);
		e.z = f10::NormalOf(ref, targets[j].ref, reinterpret_cast<UInt32>(state));
		bool his = ctlTarget && targets[j].actor == ctlTarget;
		int level = in.high ? reinterpret_cast<DetectionLevel_t>(kDetectionLevel)(actor, targets[j].actor) : -1;
		if (his) targetLevel = level;
		now[j] = !in.high || level >= fs.knownLevel || (his && fs.knownValue > 0 && groupValue >= fs.knownValue);
		e.known = now[j] ? f10::kNow : f10::kUnknown;
	}
	// his allies: the group's other members who are not out
	f10::Ally allies[kSquadMaxMembers];
	int na = 0, living = 0;   // version 45: `living`, those of them who are alive
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
		char* other = At<char*>(members, i * kMemberSize + kMemberActor);
		if (!other || other == actor) continue;
		char* os = MemberState(other);
		if (!os || At<UInt8>(os, kStateOut)) continue;
		allies[na].strength = At<float>(os, kStateStrength);
		allies[na].dist = Dist3(pos, &At<float>(other, kRefPos));
		na++;
		living += At<UInt32>(other, kActorLifeState) == 0;
	}
	float stamp = At<float>(state, kStateHitStamp);
	double fledAge = FledAge(ref, t);
	bool fled = fledAge >= 0.0 && fledAge <= double(g_set.squadFledMemory);
	bool scriptFight = g_set.scriptFight && ScriptFightHolds(ref, state, stamp, t);
	// version 34: F7's candidate (F10 must give its verdicts: [F10] bOn)
	rival::Candidate cand;
	bool candTarget = false;
	bool candidate = g_set.rival.on && g_rivalReady && fs.on &&
		RivalCandidateOf(actor, ref, key, ctlTarget, in.health, t, cand, candTarget);
	bool candNoted = false, candEnded = false;
	// version 41 (F11, "Version 41, to build", step 2; the second build, "After the stopped first run, decided", items 2 and
	// 3): his controller's target, none, the player's side or another actor, for the original of a record that is away (who
	// need not be a candidate)
	const int stayTarget = !ctlTarget ? f10::kStayTargetNone : PlayerSide(ctlTarget, playerNow) ? f10::kStayTargetPlayerSide :
		f10::kStayTargetOther;
	const UInt32 stayTargetRef = ctlTarget ? At<UInt32>(ctlTarget, kFormRefId) : 0;
	// version 39: the rival's escape; version 40: the weak man's escape (F11, "The weak man's escape, decided", items 3 to 5).
	// Read before the lock: his distance from the player, whether his plan's goal is Flee (as the CSV's `goal` column reads
	// it), and, when his group is ready and its decision open, the full strength of each of its men.
	const bool hitNow = f10::HitInFight(stamp);
	const bool escOn = fs.noGiveWay && g_set.rival.on && g_rivalReady && fs.on;
	const bool sightTest = SightTest();   // version 47
	const float myDist = escOn ? PlayerDistance(actor) : -1.f;
	const bool fleeGoal = escOn && MemberGoal(controller) == kGoalFlee;
	bool groupAsk = false;
	if (escOn && group) {
		EnterCriticalSection(&g_squadLock);
		const f10::Group* g = f10::GroupFind(g_groups, _countof(g_groups), group);
		groupAsk = g && !g->decided && f10::GroupReady(*g, fs.esc);
		LeaveCriticalSection(&g_squadLock);
	}
	f10::Ranked ranked[kSquadMaxMembers];
	int nr = 0;
	if (groupAsk) {
		for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
			char* other = At<char*>(members, i * kMemberSize + kMemberActor);
			if (!other || At<UInt32>(other, kActorLifeState) != 0) continue;
			f10::Ranked& k = ranked[nr++];
			k.ref = At<UInt32>(other, kFormRefId);
			k.man = At<UInt32>(other, 0) == kVtblCharacter;
			k.own = false;
			k.value = -1.f;
			if (!k.man) continue;
			if (other == actor) k.value = f10::FullStrength(in.strength, in.health);
			else if (char* os = MemberState(other)) k.value = f10::FullStrength(At<float>(os, kStateStrength), HealthShare(other));
		}
	}
	bool escStarted = false, escTimeOver = false, escOff = false, escDecided = false, escFleeFirst = false, escForced = false;
	bool escForceDropped = false, escStays = false;
	double escRan = 0.0;
	int escNo = -1, escCounted = -1, escFree = 0, escTurned = -1, escPeak = 0, escNow = 0;
	bool escOwn = false;
	float escStartDist = -1.f, escNearest = -1.f, escValue = -1.f, escLow = -1.f, escHigh = -1.f;
	double escDraw = 1.0;
	const void* escGroup = group;

	// version 42: the tactics' inputs; without [F10] bOn, or with both keys at 0, nothing is read and no man is held
	const bool tacOn = fs.on && (g_set.tactics.hold || g_set.tactics.range);
	tac::In tin;
	bool tacPeople = false;
	const bool shootOn = ShootOn();   // version 45
	if (tacOn || shootOn) TacticsRead(actor, state, kind.mode, in.high, ctlTarget, members, count, tin, tacPeople);
	tac::RoleIn rin;
	if (shootOn) RoleRead(actor, state, controller, ctlTarget, group, tacPeople, living, enemies, nt, t, rin);
	// version 46: his kind's own numbers; the table does not change after it was read
	tin.doctrine = rin.doctrine = g_set.tactics.byKind && kind.doctrine.set ? &kind.doctrine : nullptr;
	tac::Role roleWas, roleNow;
	int rolePlaceEvent = tac::kPlaceSame, roleGiven = tac::kRoleNone;
	bool roleEnded = false, roleNotDrawn = false;
	float roleChance = 0.f;
	// version 44: whether his plan hides him, for the place's self-check (engine.h, kGoalHide)
	const bool groundOn = tacOn && GroundOn();
	const int planGoal = groundOn ? MemberGoal(controller) : -1;
	tac::Place placeWas;
	int placeEvent = tac::kPlaceSame, placeTries = 0, drawn = tac::kPatNone;
	float placeWay = -1.f, weights[tac::kPatterns] = {};
	double drawU = 0.0;
	bool gangGo = false;
	memset(&placeWas, 0, sizeof(placeWas));

	f10::Result r;
	int before = -1, starts = 0;
	bool changed = false;
	EnterCriticalSection(&g_squadLock);
	f10::Man* m = f10::ManNote(g_men, _countof(g_men), ref, t);
	f10::ManNewFight(*m, state, fled, t - fledAge + double(g_set.squadFledMemory));
	// version 33 (bFledHolds): while his verdict to give way stands, an enemy he detected in this fight is remembered for
	// fFledMemory, not fMemory
	bool holds = fs.c.fledHolds && m->gaveWay;
	float memory = holds ? g_set.squadFledMemory : fs.memory;
	for (int j = 0; j < nt; j++) {
		if (now[j]) f10::Remember(*m, targets[j].ref, t);
		else enemies[j].known = f10::MemoryKnown(*m, targets[j].ref, t, memory);
	}
	if (m->repoActive && t - m->repoStart > double(fs.repositionWait)) m->repoActive = false;   // a run that never arrives
	// a rally that holds (bRally's, or a reposition's)
	const sq::Flight* fl = sq::FlightEntry(g_flights, _countof(g_flights), ref);
	bool rally = fl && fl->rallying && fl->state == state &&
		sq::RallyEnds(fl->rallyStart, t, g_set.rallyTime, fl->rallyStamp, stamp, true) == sq::kRallyGoesOn;
	in.gaveWay = m->gaveWay;
	in.repoActive = m->repoActive;
	// a reposition is checked and refused at the flight place's call in FindCombatLocation; without that call none starts
	in.repoAllowed = g_fleeFindOk && f10::RepoAllowed(*m, t, fs.repositionWait, g_set.squadFledMemory, g_set.rallyMax);
	// version 39: a running escape of his ends when fEscapeTime is over; while it runs he gives way as a full-mode man.
	// Version 40: after its start verdict the turn's rule reads his plan's goal; no Flee goal within fEscapeTry calls it off.
	bool escRuns = g_escape.ref == ref;
	if (escRuns) {
		escStartDist = g_escape.startDist;
		EscapeNearest(myDist);
		escNearest = g_escape.nearest;
		escRan = t - g_escape.start;
	}
	if (escRuns && f10::EscapeTimeOver(g_escape.start, t, fs.esc.time)) {
		g_escape.ref = 0;
		escRuns = false;
		escTimeOver = true;
		m->escEnd = f10::kEscEndTime;
	} else if (escRuns && t > m->escStart) {
		int turn = f10::EscapeTurn(*m, t, fleeGoal, fs.esc.tryTime);
		if (turn == f10::kEscTurnOff) {
			g_escape.ref = 0;
			escRuns = false;
			escOff = true;
			f10::EscapeCalledOff(*m);
		} else if (turn == f10::kEscTurnNext) escTurned = m->escTurn;
		else if (turn == f10::kEscTurnFlee) escFleeFirst = true;
	}
	// version 41: the original of a record that is away keeps away in every fight with the player or a teammate; with another
	// target he is judged as any man of his gang. He is not ranked (below), not noted as a candidate and may not leave.
	// The second build: with no controller's target he keeps away when the player's side is among his group's targets.
	const StayCopy* stayCopy = stayOn && !escRuns ? StayingFind(ref) : nullptr;
	const bool kept = stayCopy && f10::KeepsAway(stayTarget, sideInGroup);
	// version 41, fourth build: cornered in this fight (FleeAfter), he fights for the rest of it: no "keeps away" line, no
	// "judged as his gang" line, no escape, and he may not leave
	const bool cornered = m->escCornered;
	if (cornered) m->escMay = false;
	// the line "judged as his gang": at a fight's first verdict, or after a verdict of this fight that kept him away
	const bool judgedLine = stayCopy && !kept && !cornered && (m->verdict < 0 || m->escKept);
	m->escKept = kept;
	bool keptLine = false;
	char keptName[rival::kNameLen] = "";
	if (judgedLine) strcpy_s(keptName, stayCopy->name);
	if (kept) {
		m->escMay = false;
		if (!m->escKeptLogged && !cornered) {
			m->escKeptLogged = keptLine = true;
			strcpy_s(keptName, stayCopy->name);
		}
	}
	// version 40: a man who got away and stays in the world keeps the escape's verdict for the rest of this fight
	escStays = !escRuns && f10::StaysOut(*m);
	if (escRuns || escStays) in.mode = f10::kFull;
	// version 33 (bFledHolds): a running rally does not override the verdict of a man in mode full
	f10::Overrides o = { conf.script0, rally && (in.mode != f10::kFull || !fs.c.fledHolds), scriptFight,
		g_lastStandCount > 0 && IsLastStand(ref), escRuns || escStays,   // version 34: a rival's last stand; 39: the escape
		cornered };                                                      // version 41, fourth build
	r = f10::Decide(in, enemies, nt, allies, na, fs.c, o);
	// version 40: a new escape, decided at the first verdict of his group's weakest man after the group is ready (F11, "The
	// weak man's escape, decided", item 4), or forced by [Rival] iDebugMake 3. Version 41, fourth build: not for a cornered man.
	if (escOn && !escRuns && !escStays && !cornered) {
		f10::EscapeIn ei;
		memset(&ei, 0, sizeof(ei));
		// version 47: a man who would not attack the player on sight cannot become a rival; while the answer is not there he
		// may not leave either, and his group's decision stays open (kEscNoTarget)
		const bool sightNo = sightTest && m->sight == rival::kSightNo, sightNone = sightTest && m->sight == rival::kSightNone;
		ei.rival = candidate && !sightNo;
		ei.mode38 = mode38;
		ei.conf = conf.own;
		ei.scriptFight = scriptFight;
		ei.lastStand = o.lastStand;
		ei.had = m->escHad;
		ei.high = in.high;
		ei.target = candTarget && !sightNone;
		m->escMay = f10::EscapeMayLeave(ei);
		ei.forced = g_escForce == ref && t - g_escForceAt <= 10.0;
		f10::Group* g = group ? f10::GroupFind(g_groups, _countof(g_groups), group) : nullptr;
		ei.groupReady = g && !g->decided && f10::GroupReady(*g, fs.esc);
		if (ei.groupReady || ei.forced) {
			for (int k = 0; k < nr; k++) {
				ranked[k].own = IsOwnSlot(ranked[k].ref);
				if (StayingFind(ranked[k].ref)) ranked[k].man = false;   // version 41: he has left already, as a dog is not ranked
			}
			int w = f10::Weakest(ranked, nr);
			ei.ranked = w >= 0;
			ei.weakest = w >= 0 && ranked[w].ref == ref;
			escOwn = IsOwnSlot(ref);
			escFree = g_freeSlots;
			ei.slot = escFree > 0 || escOwn;
			ei.runs = g_escape.ref != 0;
			ei.sinceLast = t - g_escape.lastStart;
			if (g) escDraw = f10::GroupDraw(reinterpret_cast<UInt32>(group), g->seed);
			ei.draw = escDraw;
			escNo = f10::EscapeStart(ei, fs.esc);
			escForced = ei.forced;
			if (ei.forced && escNo != f10::kEscNoHigh && escNo != f10::kEscNoTarget) {   // a forced one is asked once
				g_escForce = 0;
				escForceDropped = escNo != f10::kEscYes;
			}
			if (g) { escPeak = g->peak; escNow = g->now; }
			if (!ei.forced && f10::EscapeSpends(escNo)) {
				g->decided = true;
				escDecided = true;
				escCounted = f10::EscapeCountIndex(escNo);
				escValue = w >= 0 ? ranked[w].value : -1.f;
				for (int k = 0; k < nr; k++) {
					if (k == w || !ranked[k].man || !(ranked[k].value > 0.f)) continue;
					if (escLow < 0.f || ranked[k].value < escLow) escLow = ranked[k].value;
					if (ranked[k].value > escHigh) escHigh = ranked[k].value;
				}
			}
			if (escNo == f10::kEscYes) {
				g_escape.ref = ref;
				g_escape.state = state;
				g_escape.start = g_escape.lastStart = t;
				g_escape.kind = key.kind;
				g_escape.own = escOwn;
				g_escape.startDist = g_escape.nearest = myDist;
				escStartDist = myDist;
				f10::EscapeStarted(*m, t);
				m->repoWanted = m->repoActive = false;
				escStarted = true;
				in.mode = f10::kFull;
				o.escape = true;
				r = f10::Decide(in, enemies, nt, allies, na, fs.c, o);
			}
		}
	}
	before = m->verdict;
	m->madeAt = t;
	m->verdict = r.verdict;
	m->why = r.why;
	m->mode = in.mode;
	m->kind = key.kind;
	m->source = key.source;
	m->conf = conf.own;
	m->read3 = conf.read3;
	m->health = in.health;
	m->r = r;
	m->targets = nt;
	// version 39: also while his rival's escape runs, so the candidate is noted at its start and ends when it ends
	m->gaveWay = in.mode == f10::kFull && r.verdict == 1 && (r.why == f10::kWhyOdds || r.why == f10::kWhyEscape);
	// version 34 (F7, item 3): a man whose gaveWay turns true is noted as a candidate; one whose gaveWay turns false again
	// went back to the fight and is a candidate no more. Every man who could be one is kept for iDebugMake.
	if (candidate) {
		if ((!in.gaveWay || m->sightWait) && m->gaveWay && candTarget && !kept) {   // version 41: the original that keeps away is not noted
			// version 47: with the on-sight test only on a yes; without an answer yet he waits for it
			m->sightWait = sightTest && m->sight == rival::kSightNone;
			if (!sightTest || m->sight == rival::kSightYes) {
				rival::CandidateNote(g_cands, rival::kCandidates, cand);
				candNoted = true;
			}
		} else if (in.gaveWay && !m->gaveWay) {
			m->sightWait = false;
			if (rival::Candidate* c = rival::CandidateFind(g_cands, rival::kCandidates, ref)) { c->ref = 0; candEnded = true; }
		}
		rival::CandidateNote(g_judged, _countof(g_judged), cand);
		if (sightTest && m->sight == rival::kSightNone) InterlockedExchange(&g_sightAsk, 1);   // version 47: RivalSight answers
	}
	if (r.why == f10::kWhyRepoHealth) m->repoWanted = true;
	else if (r.verdict == 0) m->repoWanted = false;
	if (rally) m->repoActive = false;
	// version 39: an escape's start and its end by time write a line, also when the verdict's value stays (a reposition)
	// version 40: the call-off too; version 41: the first verdict of a fight in which he keeps away
	changed = m->lineVerdict != r.verdict || escStarted || escTimeOver || escOff || keptLine;
	m->lineVerdict = r.verdict;
	starts = f10::RepoStartsWithin(*m, t, g_set.squadFledMemory);
	m->targetLevel = targetLevel;
	m->targetValue = groupValue;
	// version 33: the fire hold; a running one is checked first, then one is decided at the first verdict with a known
	// enemy (with bFireHold; the cost calls act on it only with bOn)
	bool hit = hitNow;
	bool holdOver = f10::FireHoldUpdate(*m, t, hit, r.nearest, fs.fireHoldNear);
	if (fs.fireHold) f10::FireHoldStart(*m, in.mode, r.known, hit, r.nearest, r.J, t, fs.fireHoldTime, fs.fireHoldNear);
	int hold = m->hold, holdEnd = m->holdEnd, holdMoves = m->holdMoves, holdAttacks = m->holdAttacks;
	double heldFor = m->holdOverAt - m->holdStart;
	float holdLen = m->holdLen;
	// version 42: the melee hold's step. A melee man near the target stamps his group first, whatever his own state.
	const int tacBefore = m->tac.state;
	m->tac.people = (tacOn || shootOn) && tacPeople;
	if (!g_set.tactics.range) m->tac.rangeCap = 0.f;
	// version 43: the pair the sight formula's call notes from now on
	const bool noteSight = tacOn && g_set.tactics.hold && g_set.tactics.holdSight && SightCanNote();
	tac::SightTarget(m->tac, noteSight || (groundOn && SightCanNote()) ? stayTargetRef : 0);   // version 44: the ground too
	{
		SightPairWatch& w = g_sightPairs[m - g_men];
		w.man = m->tac.target ? LONG(ref) : 0;
		w.target = LONG(m->tac.target);
	}
	tin.sight = !noteSight || tac::SightWindow(tac::Since(m->tac.lookAt, t), tac::Since(m->tac.seeAt, t),
		g_set.tactics.sightTime);
	// version 48; since version 50 also without bHoldSight, while bGround has the pairs noted (bHoldSeen reads it)
	tin.seen = (noteSight || (groundOn && SightCanNote())) && tac::Seen(tac::Since(m->tac.seeAt, t), g_set.tactics.sightTime);
	if (tacOn && g_set.tactics.hold) {
		tin.t = t;
		tin.J = r.J;
		if (tin.scope) {
			tin.sinceJoin = tac::StampSince(g_rushStamps, _countof(g_rushStamps), group, ref, stayTargetRef, t);
			if (tin.dist <= g_set.tactics.rush)
				tac::StampNote(g_rushStamps, _countof(g_rushStamps), group, ref, stayTargetRef, t);
		}
		// version 44: his place at this verdict, and his gang's pattern against this target
		tac::Place& pl = m->tac.place;
		tac::Gang* gang = nullptr;
		m->tac.group = group;
		if (groundOn) {
			if (pl.src != tac::kSrcNone && pl.target != stayTargetRef) tac::PlaceEnd(pl);
			placeWas = pl;
			placeWay = Dist3(pl.p, pos);
			placeEvent = tac::PlaceStep(pl, planGoal == kGoalHide || planGoal == kGoalAmbush ? 1 : 0, placeWay, m->tac.seeAt, t);
			placeTries = pl.tries;
			tin.ground = pl.src != tac::kSrcNone;
			tin.noGround = tac::NoGround(pl, t);
			if (tin.scope) {
				tin.pattern = tac::kPatRun;
				if (g_set.tactics.patterns && group) {
					gang = tac::GangFind(g_gangs, _countof(g_gangs), group, stayTargetRef, t);
					if (!gang) {
						tac::PatternWeights(tin.J, weights, tin.doctrine);
						drawU = f10::GroupDraw(reinterpret_cast<UInt32>(group), GetTickCount() + 7919u * ++g_gangSeed);
						drawn = g_set.tactics.debugPattern >= 0 ? g_set.tactics.debugPattern : tac::PatternDraw(weights, drawU);
						gang = tac::GangNote(g_gangs, _countof(g_gangs), group, stayTargetRef, drawn, t);
					}
					tin.pattern = gang->pattern;
					tin.sinceGo = tac::Since(gang->goAt, t);
				}
			}
		}
		tac::Step(m->tac, tin, g_set.tactics);
		if (m->tac.askGo && gang) { tac::GangGo(*gang, t); gangGo = true; }
		m->tac.pattern = gang ? gang->pattern : tin.pattern;
		if (m->tac.state != tac::kHeld || !groundOn) tac::PlaceEnd(pl);   // the hold's end is the place's
	} else {
		m->tac.state = tac::kNone;
		m->tac.reason = tac::kWhyScope;
		m->tac.seenInHold = false;
		m->tac.pattern = tac::kPatNone;
		tac::PlaceEnd(m->tac.place);
	}
	// version 45: the shooter's role and its place at this verdict
	{
		tac::Role& role = m->tac.role;
		roleWas = role;
		if (shootOn) {
			rin.scope = rin.scope && r.verdict == 0;
			rin.J = r.J;
			roleEnded = tac::RoleStep(role, rin, g_set.tactics, rolePlaceEvent);
			const int may = !roleEnded && RolesCan() ? tac::MayRole(role, rin, g_set.tactics) : tac::kRoleNone;
			if (may != tac::kRoleNone) {
				roleChance = tac::RoleChance(may, rin.J, rin.doctrine);
				if (g_set.tactics.debugRoles || rin.u < double(roleChance)) { tac::RoleGive(role, may, rin); roleGiven = may; }
				else if (!role.drawn) { role.drawn = roleNotDrawn = true; roleGiven = may; }
			}
		} else if (role.kind != tac::kRoleNone || role.place.src != tac::kShotNone) tac::RoleReset(role);
		roleNow = role;
		RoleWatch& w = g_roleWatch[m - g_men];
		w.until = LONG((t + double(fs.fresh)) * 1000.0);
		w.man = role.kind != tac::kRoleNone ? LONG(ref) : 0;
	}
	const tac::Man tacNow = m->tac;
	LeaveCriticalSection(&g_squadLock);

	InterlockedIncrement(&g_f10Verdicts);
	if (r.verdict == 1 && before != 1) InterlockedIncrement(&g_f10GiveWay);
	if (candNoted) InterlockedIncrement(&g_candNotes);
	// version 39: the escape's start, its end by time; version 40: the group's decision, the turns, the first Flee goal, the
	// call-off, the decisions without a start counted by reason
	if (escStarted) InterlockedIncrement(&g_escStarts);
	if (escDecided) InterlockedIncrement(&g_escDecisions);
	if (escCounted >= 0) InterlockedIncrement(&g_escRefused[escCounted]);
	if (escTimeOver)
		EscapeEndLine(ref, f10::kEscEndTime, escRan, escStartDist, escNearest, myDist,
			"he is judged as a fighter for the rest of this fight");
	if (escOff) {
		char detail[160];
		_snprintf_s(detail, sizeof(detail), _TRUNCATE, "no Flee goal within fEscapeTry (%.0f s) at the turns 0 to 2; he fights "
			"on", fs.esc.tryTime);
		EscapeEndLine(ref, f10::kEscEndOff, escRan, escStartDist, escNearest, myDist, detail);
	}
	const bool escLog = (fs.log || g_set.rival.log) && g_escLines < 400;
	if (escDecided && escLog) {
		g_escLines++;
		char others[64];
		if (escLow > 0.f) _snprintf_s(others, sizeof(others), _TRUNCATE, "the others %.0f to %.0f", escLow, escHigh);
		else _snprintf_s(others, sizeof(others), _TRUNCATE, "no other man ranked");
		Log("f10 escape decision: group %08X (peak %d, %d men now) at frame %u: its weakest man %08X (%s, value %.0f%s; %s) -> "
			"%s (%s); the group's draw %.3f, fEscapeChance %.2f", reinterpret_cast<UInt32>(escGroup), escPeak, escNow, g_frameNo,
			ref, kind.name, escValue, escOwn ? ", a returned rival under iRankMax" : "", others, escNo == f10::kEscYes ? "yes" :
			"no", f10::EscapeNoName(escNo), escDraw, fs.esc.chance);
	}
	if (escStarted && escLog) {
		g_escLines++;
		char slotText[64];
		if (escOwn) _snprintf_s(slotText, sizeof(slotText), _TRUNCATE, "his own slot, a returned rival under iRankMax");
		else _snprintf_s(slotText, sizeof(slotText), _TRUNCATE, "%d free rival slots", escFree);
		Log("f10 escape: %08X (%s; %s; %s) starts at frame %u, %.0f units from the player: he gives way and is a candidate", ref,
			kind.name, escForced ? "forced by iDebugMake 3" : "the weakest man of his group", slotText, g_frameNo, myDist);
	}
	if (escTurned >= 0 && escLog) {
		g_escLines++;
		Log("f10 escape: %08X's away point turns to turn %d (%s degrees) at frame %u: no Flee goal %.1f s after the start", ref,
			escTurned, escTurned == 1 ? "+40" : "-40", g_frameNo, escRan);
	}
	if (escFleeFirst && escLog) {
		g_escLines++;
		Log("f10 escape: %08X's first Flee goal at frame %u, %.1f s after the start, %.0f units from the player", ref, g_frameNo,
			escRan, myDist);
	}
	// version 41: once per fight; the second build: with his target and his group's targets, and the line "judged as his gang"
	char stayText[96] = "";
	if ((keptLine || judgedLine) && escLog) {
		char who[16];
		if (stayTarget == f10::kStayTargetNone) strcpy_s(who, "none");
		else _snprintf_s(who, sizeof(who), _TRUNCATE, "%08X", stayTargetRef);
		_snprintf_s(stayText, sizeof(stayText), _TRUNCATE, "his target %s; %d targets of his group, the player's side among them: "
			"%s", who, nt, sideInGroup ? "yes" : "no");
	}
	if (keptLine && escLog) {
		g_escLines++;
		Log("f10 escape keeps away: %08X (%s) at frame %u: he is %s's original, whose record is away; %.0f units from the player; "
			"%s", ref, kind.name, g_frameNo, keptName, PlayerDistance(actor), stayText);
	}
	if (judgedLine && escLog) {
		g_escLines++;
		Log("f10 escape judged as his gang: %08X (%s) at frame %u: he is %s's original, whose record is away; %s", ref, kind.name,
			g_frameNo, keptName, stayText);
	}
	if (escForceDropped) Log("rival debug: iDebugMake 3: %08X gets no escape: %s", ref, f10::EscapeNoName(escNo));
	if ((candNoted || candEnded) && g_set.rival.log && g_rivalLines < 2000) {
		g_rivalLines++;
		if (candNoted)
			Log("rival: candidate %08X (base %08X, band %s, %s, %s; health %.2f; in %08X%s) gave way to %s at frame %u", ref,
				cand.base, g_rivalTable.bands[cand.band].id, cand.sex ? "female" : "male", cand.melee ? "melee" : "guns",
				cand.health, cand.space, cand.interior ? ", an interior" : "", ctlTarget == Player() ? "the player" :
				"a teammate of the player", g_frameNo);
		else Log("rival: candidate %08X went back to the fight at frame %u; no longer a candidate", ref, g_frameNo);
	}
	if (holdOver && fs.log && g_holdLines < 300) {
		g_holdLines++;
		char end[64];
		if (holdEnd == f10::kHoldEndNear)
			_snprintf_s(end, sizeof(end), _TRUNCATE, "an enemy within %.0f units", fs.fireHoldNear);
		else _snprintf_s(end, sizeof(end), _TRUNCATE, "%s", f10::HoldEndName(holdEnd));
		Log("f10 fire hold: %08X held %.1f s of %.1f (over: %s); moves with fire dropped %d, plain attacks raised %d", ref,
			heldFor, holdLen, end, holdMoves, holdAttacks);
	}
	if (tacNow.state != tacBefore && g_set.tactics.log && g_tacLines < 1000) {
		g_tacLines++;
		char seenText[48];   // version 43
		const float seen = tac::Since(tacNow.seeAt, t);
		if (seen >= 0.f) _snprintf_s(seenText, sizeof(seenText), _TRUNCATE, "the last line of sight %.1f s ago", seen);
		else _snprintf_s(seenText, sizeof(seenText), _TRUNCATE, "no line of sight noted");
		Log("tactics melee: %08X (%s) at frame %u: %s -> %s: %s; his target %08X, %.0f units; held %.1f s of %.1f; %s", ref,
			kind.name, g_frameNo, tac::StateName(tacBefore), tac::StateName(tacNow.state), tac::ReasonName(tacNow.reason),
			stayTargetRef, tin.dist, tacNow.heldFor, tacNow.patience, seenText);
	}
	if (shootOn) RoleLines(ref, kind.name, stayTargetRef, roleWas, roleNow, rin, rolePlaceEvent, roleEnded, roleGiven, roleNotDrawn,
		roleChance);   // version 45
	// version 44: the place's change, the gang's draw and its go
	GroundEvent(ref, placeEvent, placeWas, placeWay, placeTries, t);
	if (drawn >= 0) InterlockedIncrement(&g_patternsDrawn[drawn]);
	if (gangGo) InterlockedIncrement(&g_gangGoes);
	if (g_set.tactics.log && (drawn >= 0 || gangGo) && g_patternLines < 400) {
		g_patternLines++;
		if (drawn >= 0)
			Log("tactics pattern: group %08X, first man %08X (%s) at frame %u, target %08X: %s (%s; the draw %.3f against Run %.2f, "
				"Creep %.2f, Round %.2f, Wait %.2f, from %s %.2f)", reinterpret_cast<UInt32>(group), ref, kind.name,
				g_frameNo, stayTargetRef, tac::PatternName(drawn), g_set.tactics.debugPattern >= 0 ? "iDebugPattern" : "drawn", drawU,
				weights[0], weights[1], weights[2], weights[3], FromText(tin.doctrine), tin.J);
		if (gangGo)
			Log("tactics pattern: group %08X goes in together at frame %u against %08X: %08X, %s; Run from now on",
				reinterpret_cast<UInt32>(group), g_frameNo, stayTargetRef, ref, tac::ReasonName(tacNow.reason));
	}
	if (!fs.log || !changed || g_f10Lines >= 600) return;
	g_f10Lines++;
	char holdText[48];
	if (hold == f10::kHoldOn) _snprintf_s(holdText, sizeof(holdText), _TRUNCATE, "fire hold on");
	else if (hold == f10::kHoldOver)
		_snprintf_s(holdText, sizeof(holdText), _TRUNCATE, "fire hold over (%s)", f10::HoldEndName(holdEnd));
	else _snprintf_s(holdText, sizeof(holdText), _TRUNCATE, "no fire hold");
	char mode38Text[32] = "";   // version 39: the mode version 38 gives him, when it is another
	if (mode38 != in.mode) _snprintf_s(mode38Text, sizeof(mode38Text), _TRUNCATE, " (version 38: %s)", f10::ModeName(mode38));
	Log("f10: %08X (%s, %s via %s%s; confidence %d%s, his value %d, his form's %d) at frame %u: %s -> %s (%s): R %.3g = own "
		"%.0f / estimate %.0f (true %.0f; %d of %d targets known, %d remembered; his level %d, the group's value %d; %d reach "
		"him), threshold %.3g, J %.2f, health %.2f, %s process, repositions %d within fFledMemory, %s", ref, kind.name,
		f10::ModeName(in.mode), f10::SourceName(key.source), mode38Text, conf.own, conf.read3 ? " (4 read as 3)" : "", current, form,
		g_frameNo, VerdictName(before, in.mode), VerdictName(r.verdict, in.mode), f10::WhyName(r.why), LogNum(r.R),
		LogNum(r.own), LogNum(r.est), LogNum(r.trueSum), r.known, nt, r.remembered, targetLevel, groupValue, r.canReach,
		LogNum(r.thr), r.J, in.health, in.high ? "high" : "not high", starts, holdText);
}

// Every 10 s under [F10] bLog: the ratio test's answers at its three calls.
static void F10TestLine(double t) {
	if (!g_set.f10.log) return;
	EnterCriticalSection(&g_squadLock);
	bool due = t - g_testLineAt >= 10.0;
	if (due) g_testLineAt = t;
	LeaveCriticalSection(&g_squadLock);
	if (!due || g_f10TestLines >= 2000) return;
	g_f10TestLines++;
	Log("f10 test: answers at its calls (the planner, men not in high process, the state's update): %ld %ld %ld; F10's "
		"verdict given %ld %ld %ld; of these unlike the engine's %ld %ld %ld; verdicts made %ld, give way %ld, repositions "
		"%ld (refused %ld); fire hold: moves with fire dropped %ld, plain attacks raised %ld; rivals' escapes started %ld; "
		"groups' decisions %ld, without a start for the weakest man may not leave %ld, no slot %ld, another running %ld, "
		"fEscapeGap %ld, the draw %ld; cornered %ld", g_testAnswers[0], g_testAnswers[1], g_testAnswers[2], g_testF10[0],
		g_testF10[1], g_testF10[2], g_testDiffer[0], g_testDiffer[1], g_testDiffer[2], g_f10Verdicts, g_f10GiveWay, g_repoStarts,
		g_repoRefusals, g_holdDropped, g_holdRaised, g_escStarts, g_escDecisions, g_escRefused[0], g_escRefused[1],
		g_escRefused[2], g_escRefused[3], g_escRefused[4], g_escCornered);
}

// The verdicts of a group's members, each at most every fInterval. The player's group is left out: his teammates keep
// the engine's test.
static void F10Walk(char* group) {
	if (!g_f10TableOk) {
		if (g_f10TableTried && !g_f10NoTableLines) {
			g_f10NoTableLines++;
			Log("f10: no table, so F10 judges no one (the ratio test stays the engine's)");
		}
		return;
	}
	char* player = Player();
	char* data;
	UInt32 count = MemberCount(group, data);
	if (!count) return;
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++)
		if (At<char*>(data, i * kMemberSize + kMemberActor) == player) return;
	F10Target targets[kF10Targets];
	int nt = 0;
	char* tdata = At<char*>(group, kGroupTargets + kArrayData);
	UInt32 tcount = At<UInt32>(group, kGroupTargets + kArrayCount);
	if (!tdata || tcount > 4096) tcount = 0;
	for (UInt32 j = 0; j < tcount && nt < kF10Targets; j++) {
		char* a = At<char*>(tdata, j * kTargetSize + kTargetActor);
		if (!a) continue;
		float s = TrueStrength(a, player);
		if (s < 0.f) continue;
		F10Target& e = targets[nt++];
		e.actor = a;
		e.ref = At<UInt32>(a, kFormRefId);
		e.strength = s;
		e.reach = ReachOf(a);
		e.pos = &At<float>(a, kRefPos);
	}
	double t = Now();
	// version 40 (F11, "The weak man's escape, decided", item 4): the group's men (members that are NPC records and not dead)
	// are noted once per update, with whether a returned rival under iRankMax is among them
	if (g_set.f10.noGiveWay && g_set.rival.on && g_rivalReady) {
		int men = 0;
		UInt32 refs[kSquadMaxMembers];
		for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
			char* actor = At<char*>(data, i * kMemberSize + kMemberActor);
			if (actor && At<UInt32>(actor, 0) == kVtblCharacter && At<UInt32>(actor, kActorLifeState) == 0)
				refs[men++] = At<UInt32>(actor, kFormRefId);
		}
		EnterCriticalSection(&g_squadLock);
		bool returned = false, made = false;
		for (int k = 0; k < men && !returned; k++) returned = IsOwnSlot(refs[k]);
		unsigned seed = ++g_groupSeeds * 0x9E3779B9u ^ unsigned(t * 1000.0);
		f10::GroupNote(g_groups, _countof(g_groups), group, men, returned, t, seed, made);
		LeaveCriticalSection(&g_squadLock);
	}
	for (UInt32 i = 0; i < count && i < UInt32(kSquadMaxMembers); i++) {
		char* actor = At<char*>(data, i * kMemberSize + kMemberActor);
		if (!actor) continue;
		char* state = MemberState(actor);
		if (!state) continue;
		UInt32 ref = At<UInt32>(actor, kFormRefId);
		EnterCriticalSection(&g_squadLock);
		const f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
		bool due = !m || m->state != state || m->verdict < 0 || t - m->madeAt >= double(g_set.f10.interval);
		LeaveCriticalSection(&g_squadLock);
		if (due) F10Judge(actor, state, ref, targets, nt, data, count, t, group);
	}
	F10TestLine(t);
}

typedef void(__thiscall* GroupUpdate_t)(char* group);
static void __fastcall GroupUpdateHook(char* group, void*) {
	// version 23: the guard comes before the engine's function. If the plugin cannot read the group, the call
	// is the game's own, as without the plugin, and this update writes no rows.
	bool run = true, read = true;
	if (!g_disabled && !g_squadOff && group) {
		__try { run = SquadGuard(group); }
		__except (EXCEPTION_EXECUTE_HANDLER) {
			SquadFault("the strategy update's guard", GetExceptionCode());
			run = true;
			read = false;
		}
	}
	if (run) reinterpret_cast<GroupUpdate_t>(g_nextGroupUpdate)(group);
	if (g_disabled || g_squadOff || !group || !read) return;
	// version 34 (F7, item 4): the time at which a group last listed the player among its targets ("the fight is quiet")
	if (g_set.rival.on) {
		__try {
			if (PlayerIsTarget(group, Player())) InterlockedExchange(&g_playerTargetMs, LONG(Now() * 1000.0) + 1);
		}
		__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the rivals' target stamp", GetExceptionCode()); return; }
	}
	// version 24: the flank notice, with or without the log
	if (g_set.noticeEnable) {
		__try { SquadNoticeCheck(group); }
		__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the flank notice's check", GetExceptionCode()); return; }
	}
	// version 25: the memory of men who fled, with or without the log; version 26: the rally; version 30: F10's
	// repositions rally too
	if (g_set.squadFledRemember || g_set.squadLog || g_set.squadRally || g_set.f10.on) {
		__try { SquadFledWalk(group); }
		__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the memory of men who fled", GetExceptionCode()); return; }
	}
	// version 30: F10's verdicts (with bLog alone they are made and logged, not given)
	if (g_set.f10.on || g_set.f10.log) {
		__try { F10Walk(group); }
		__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("F10's verdicts", GetExceptionCode()); return; }
	}
	if (!g_set.squadLog && !g_set.f10.log) return;
	__try { SquadLogGroup(group); }
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the squad log", GetExceptionCode()); }
}

// ---- version 30: the ratio test's three calls (engine.h, "F10"). The engine's test runs first, for the log and as
// the answer wherever F10 has no fresh verdict for this man in this fight (fFresh). A verdict to give way is not given
// to a man whose controller has no target (the engine's own test answers 0 then).
typedef bool(__thiscall* RatioTest_t)(char* state);
static bool RatioTestAt(int site, char* state) {
	bool game = reinterpret_cast<RatioTest_t>(g_nextRatioTest[site])(state);
	if (g_disabled || g_squadOff || !state || !(g_set.f10.on || g_set.f10.log)) return game;
	bool out = game;
	__try {
		InterlockedIncrement(&g_testAnswers[site]);
		if (g_set.f10.on) {
			char* controller = At<char*>(state, kStateController);
			char* actor = controller ? At<char*>(controller, kControllerActor) : nullptr;
			if (actor) {
				UInt32 ref = At<UInt32>(actor, kFormRefId);
				double t = Now();
				EnterCriticalSection(&g_squadLock);
				int v = f10::FreshVerdict(f10::ManFind(g_men, _countof(g_men), ref), state, t, g_set.f10.fresh);
				LeaveCriticalSection(&g_squadLock);
				if (v == 0 || (v == 1 && At<char*>(controller, kControllerTarget))) {
					out = v == 1;
					InterlockedIncrement(&g_testF10[site]);
					if (out != game) InterlockedIncrement(&g_testDiffer[site]);
				}
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the ratio test", GetExceptionCode()); out = game; }
	return out;
}
static bool __fastcall RatioTestHook0(char* state, void*) { return RatioTestAt(0, state); }
static bool __fastcall RatioTestHook1(char* state, void*) { return RatioTestAt(1, state); }
static bool __fastcall RatioTestHook2(char* state, void*) { return RatioTestAt(2, state); }
static void* const kRatioTestHooks[kRatioTestSites] = { reinterpret_cast<void*>(&RatioTestHook0),
	reinterpret_cast<void*>(&RatioTestHook1), reinterpret_cast<void*>(&RatioTestHook2) };
static const char* const kRatioTestNames[kRatioTestSites] = { "the ratio test in the planner's world state",
	"the ratio test in the combat of men not in high process", "the ratio test at the end of the state's update" };

// ---- version 33: the fire hold's two cost calls (engine.h, "The fire hold"; docs/feature-plan.md, F10, "The fight
// wishes, designed", item 5). The engine's base cost runs first. With [F10] bOn and bFireHold, for a man whose record
// holds a fresh verdict (fFresh) in this fight and whose hold is on, the plain ranged attack costs fFireHoldCost more
// (site 0) and the move with fire costs FLT_MAX, so the planner drops it (site 1). Otherwise, and after a fault, the
// engine's value.
typedef float(__thiscall* ActionCost_t)(char* action, char* controller, void* x);
static float CostAt(int site, char* action, char* controller, void* x) {
	float game = reinterpret_cast<ActionCost_t>(g_nextCost[site])(action, controller, x);
	if (g_disabled || g_squadOff || !controller || !g_set.f10.on || !g_set.f10.fireHold) return game;
	float out = game;
	__try {
		char* actor = At<char*>(controller, kControllerActor);
		char* state = At<char*>(controller, kControllerState);
		if (actor && state) {
			UInt32 ref = At<UInt32>(actor, kFormRefId);
			double t = Now();
			bool held = false;
			EnterCriticalSection(&g_squadLock);
			f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
			if (f10::FreshVerdict(m, state, t, g_set.f10.fresh) >= 0 && f10::FireHoldOn(*m, t)) {
				held = true;
				if (site == 0) m->holdAttacks++;
				else m->holdMoves++;
			}
			LeaveCriticalSection(&g_squadLock);
			if (held) {
				out = site == 0 ? game + g_set.f10.fireHoldCost : FLT_MAX;
				InterlockedIncrement(site == 0 ? &g_holdRaised : &g_holdDropped);
			}
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the fire hold's cost", GetExceptionCode()); out = game; }
	return out;
}
static float __fastcall CostHook0(char* action, void*, char* controller, void* x) { return CostAt(0, action, controller, x); }
static float __fastcall CostHook1(char* action, void*, char* controller, void* x) { return CostAt(1, action, controller, x); }
static void* const kCostHooks[kCostSites] = { reinterpret_cast<void*>(&CostHook0), reinterpret_cast<void*>(&CostHook1) };
static const char* const kCostNames[kCostSites] = { "the base cost in the plain ranged attack's cost",
	"the base cost in the move with fire's cost" };

// ---- version 42: the melee hold's two cost calls (engine.h, "The melee hold and the far shot"; docs/feature-plan.md, F13,
// "The first build, designed", item 3). The engine's base cost runs first. FLT_MAX only for a man whose record is fresh
// for this fight and says held, and who stands farther than fMeleeRush from his controller's target now.
static bool HeldFar(char* controller) {   // may fault
	char* actor = At<char*>(controller, kControllerActor);
	char* state = At<char*>(controller, kControllerState);
	char* target = At<char*>(controller, kControllerTarget);
	return actor && state && target && F10Of(At<UInt32>(actor, kFormRefId), state).held &&
		TargetDistance(actor, target) > g_set.tactics.rush;
}
static float MeleeCostAt(int site, char* action, char* controller, void* x) {
	float game = reinterpret_cast<ActionCost_t>(g_nextMeleeCost[site])(action, controller, x);
	if (g_disabled || g_squadOff || !controller || !g_set.f10.on || !g_set.tactics.hold) return game;
	float out = game;
	__try {
		if (HeldFar(controller)) {
			out = FLT_MAX;
			InterlockedIncrement(&g_blowsRefused);
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the melee hold's cost", GetExceptionCode()); out = game; }
	return out;
}
static float __fastcall MeleeCostHook0(char* a, void*, char* controller, void* x) { return MeleeCostAt(0, a, controller, x); }
static float __fastcall MeleeCostHook1(char* a, void*, char* controller, void* x) { return MeleeCostAt(1, a, controller, x); }
static void* const kMeleeCostHooks[kMeleeCostSites] = { reinterpret_cast<void*>(&MeleeCostHook0),
	reinterpret_cast<void*>(&MeleeCostHook1) };
static const char* const kMeleeCostNames[kMeleeCostSites] = { "the base cost in the melee attack's cost",
	"the base cost in the hand to hand attack's cost" };

// ---- version 43: the grenade attacks' three cost calls (engine.h, "The grenade attacks"; F13, "After the first run,
// decided", item 3), by the blow's rule: whoever is held, with a grenade in his hand or in his pack. With bHoldThrown.
static float ThrownCostAt(int site, char* action, char* controller, void* x) {
	float game = reinterpret_cast<ActionCost_t>(g_nextThrownCost[site])(action, controller, x);
	if (g_disabled || g_squadOff || !controller || !g_set.f10.on || !g_set.tactics.hold || !g_set.tactics.thrown) return game;
	float out = game;
	__try {
		if (HeldFar(controller)) {
			out = FLT_MAX;
			InterlockedIncrement(&g_grenadesRefused);
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the melee hold's grenade cost", GetExceptionCode()); out = game; }
	return out;
}
static float __fastcall ThrownCostHook0(char* a, void*, char* controller, void* x) { return ThrownCostAt(0, a, controller, x); }
static float __fastcall ThrownCostHook1(char* a, void*, char* controller, void* x) { return ThrownCostAt(1, a, controller, x); }
static float __fastcall ThrownCostHook2(char* a, void*, char* controller, void* x) { return ThrownCostAt(2, a, controller, x); }
static void* const kThrownCostHooks[kThrownCostSites] = { reinterpret_cast<void*>(&ThrownCostHook0),
	reinterpret_cast<void*>(&ThrownCostHook1), reinterpret_cast<void*>(&ThrownCostHook2) };
static const char* const kThrownCostNames[kThrownCostSites] = { "the base cost in the grenade attack's cost",
	"the base cost in the grenade attack that flushes a target's cost", "the base cost in the move with a grenade attack's cost" };

// ---- version 42: the range's two calls (item 5). The engine's function runs first and writes its three values; for a man
// of the rule with a fresh record they are then cut by the weapon's record maximum.
typedef void(__cdecl* WeaponRange_t)(char* controller, char* weapon, float* mn, float* mx, float* absolute);
static void RangeAt(int site, char* controller, char* weapon, float* mn, float* mx, float* absolute) {
	reinterpret_cast<WeaponRange_t>(g_nextRange[site])(controller, weapon, mn, mx, absolute);
	if (g_disabled || g_squadOff || !controller || !weapon || !g_set.f10.on || !g_set.tactics.range) return;
	__try {
		char* actor = At<char*>(controller, kControllerActor);
		char* state = At<char*>(controller, kControllerState);
		if (!actor || !state || At<UInt8>(weapon, kFormType) != kFormTypeWeapon) return;
		const float recordMax = At<float>(weapon, kWeapMaxRange);
		const int type = At<UInt8>(weapon, kWeapType);
		const UInt32 ref = At<UInt32>(actor, kFormRefId), form = At<UInt32>(weapon, kFormRefId);
		const tac::Range game = { *mn, *mx, *absolute };
		tac::Range cut = game;
		if (!tac::RangeCut(type, recordMax, g_set.tactics.rangeClose, g_set.tactics.rangeFire, cut)) return;
		const double t = Now();
		bool his = false, first = false;
		EnterCriticalSection(&g_squadLock);
		f10::Man* m = f10::ManFind(g_men, _countof(g_men), ref);
		if (f10::FreshVerdict(m, state, t, g_set.f10.fresh) >= 0 && m->tac.people) {
			his = true;
			m->tac.rangeCap = cut.absolute;
			if (g_set.tactics.log && g_rangeSeenCount[site] < int(_countof(g_rangeSeen[site]))) {
				first = true;
				for (int k = 0; k < g_rangeSeenCount[site]; k++) if (g_rangeSeen[site][k] == form) first = false;
				if (first) g_rangeSeen[site][g_rangeSeenCount[site]++] = form;
			}
		}
		LeaveCriticalSection(&g_squadLock);
		if (!his) return;
		*mn = cut.min;
		*mx = cut.max;
		*absolute = cut.absolute;
		if (cut.min != game.min || cut.max != game.max || cut.absolute != game.absolute) InterlockedIncrement(&g_rangesCut);
		if (first)
			Log("tactics range: weapon %08X (type %d, record maximum %.0f) at the %s call, first for %08X at frame %u: the engine's "
				"minimum %.0f, maximum %.0f, absolute maximum %.0f; given %.0f, %.0f, %.0f", form, type, recordMax,
				site == 0 ? "firing" : "closing in", ref, g_frameNo, LogNum(game.min), LogNum(game.max), LogNum(game.absolute),
				LogNum(cut.min), LogNum(cut.max), LogNum(cut.absolute));
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the weapon's range", GetExceptionCode()); }
}
static void __cdecl RangeHook0(char* c, char* w, float* mn, float* mx, float* a) { RangeAt(0, c, w, mn, mx, a); }
static void __cdecl RangeHook1(char* c, char* w, float* mn, float* mx, float* a) { RangeAt(1, c, w, mn, mx, a); }
static void* const kRangeHooks[kRangeSites] = { reinterpret_cast<void*>(&RangeHook0), reinterpret_cast<void*>(&RangeHook1) };
static const char* const kRangeNames[kRangeSites] = { "the weapon's range in the ranged attack",
	"the weapon's range in the approach" };

// ---- version 30: StartCombat ([Squad] bScriptFight; docs/feature-plan.md, F3, "After F3", item 6). The previous
// execute runs first; then, for an NPC or a creature, the order is kept with the combat state his controller held before
// and after the call.
static bool IsNpcRef(const char* ref) {
	UInt32 v = At<UInt32>(ref, 0);
	return v == kVtblCharacter || v == kVtblCreature;
}
static bool StartCombatHook(void* paramInfo, void* scriptData, char* thisObj, void* containingObj, void* scriptObj,
	void* eventList, double* result, UInt32* opcodeOffsetPtr) {
	bool npc = false;
	char* before = nullptr;
	if (!g_disabled && g_set.scriptFight && thisObj) {
		__try {
			npc = IsNpcRef(thisObj);
			if (npc) before = MemberState(thisObj);
		}
		__except (EXCEPTION_EXECUTE_HANDLER) { npc = false; }
	}
	bool r = g_nextStartCombat(paramInfo, scriptData, thisObj, containingObj, scriptObj, eventList, result, opcodeOffsetPtr);
	if (!npc) return r;
	__try {
		char* after = MemberState(thisObj);
		UInt32 ref = At<UInt32>(thisObj, kFormRefId);
		double t = Now();
		float clock = At<float>(kGameClock);
		EnterCriticalSection(&g_squadLock);
		f10::Order* o = f10::OrderNote(g_orders, _countof(g_orders), ref, t, clock, before, after);
		LeaveCriticalSection(&g_squadLock);
		InterlockedIncrement(&g_scriptOrders);
		if ((g_set.squadLog || g_set.f10.log) && g_orderLines < 300) {
			g_orderLines++;
			Log("script fight: StartCombat on %08X at frame %u: his combat state before 0x%08X, after 0x%08X: %s", ref,
				g_frameNo, reinterpret_cast<UInt32>(before), reinterpret_cast<UInt32>(after),
				!o ? "the same fight, the order adds nothing" : o->pending ?
				"no state yet; the first new one within 10 s is the script's fight" : "the new state is the script's fight");
		}
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("StartCombat's order", GetExceptionCode()); }
	return r;
}

// ---- F8 (version 28): NPC sight by light (docs/feature-plan.md, F8, "The design"; engine.h, "NPC sight")
// The formula's call runs on the AI's threads too (which ones was not read), so this part keeps no state but its
// counters, and reads the settings only (version 43: a pair of [Tactics] bHoldSight goes into the man's record behind
// g_squadLock, SightNotePair). A row goes to the file in one fwrite, which the C runtime locks.
static UInt32 g_nextSight = 0;
static bool g_sightFrameOk = false;        // 0x8A0D10 starts as read: the looker and the target are read from its frame
static bool g_sightRadiusOk = false;       // the radius of NPC targets reads the plugin's setting object
static bool g_sightNameOk = false;         // after the game's start the setting at 0x011CD7D8 is fSneakMaxDistance
static volatile LONG g_sightActive = 0;    // 1: the thunk calls OnSight (bOn, bLog or version 43's notes, and the part can act)
static bool g_sightOff = false;            // three faults in this part
static volatile LONG g_sightFaults = 0;
static FILE* g_sightCsv = nullptr;
static volatile LONG g_sightCalls = 0, g_sightScaled = 0, g_sightPlayerRows = 0, g_sightNpcCalls = 0, g_sightNpcRows = 0;
static double g_sightLastCount = -1.0, g_sightLastFlush = -1.0;
// Hook B's setting object: fSneakMaxDistance's vtable and name, and a value of its own (sight::RadiusValue). The code
// reads the value through 0x403E20 (lea eax, [ecx+4]), so it stands at +4 as in the game's setting.
struct SettingCopy { UInt32 vtbl; float value; UInt32 name; };
static SettingCopy g_sightRadius = {};

static void SightFault(const char* where, DWORD code) {
	LONG n = InterlockedIncrement(&g_sightFaults);
	Log("SIGHT FAULT %ld in %s: exception 0x%08X at frame %u", n, where, code, g_frameNo);
	if (n == 3) {
		g_sightOff = true;
		Log("[Sight] is OFF after three faults: the formula's call passes through, the radius object holds the game's value");
		SightApply();
	}
}

// Version 43 ([Tactics] bHoldSight): the thunk notes the lines of sight of the men's pairs.
static bool SightNotesWanted() { return (g_set.f10.on && g_set.tactics.hold && g_set.tactics.holdSight) || GroundOn(); }
static bool SightCanNote() { return g_sightHookOk && g_sightFrameOk && !g_disabled && !g_sightOff; }

// Whether the thunk does more than pass on, and the radius object's value. Main thread (the settings, the camera frame,
// the load and the faults).
static void SightApply() {
	bool alive = g_sightHookOk && !g_disabled && !g_sightOff;
	InterlockedExchange(&g_sightActive, alive && (g_set.sight.on || g_set.sight.log || SightNotesWanted()) ? 1 : 0);
	if (!g_sightRadiusOk) return;
	g_sightRadius.vtbl = At<UInt32>(kGS_SneakMaxDistance);
	g_sightRadius.name = At<UInt32>(kGS_SneakMaxDistance + kIniName);
	g_sightRadius.value = sight::RadiusValue(g_set.sight, Setting(kGS_SneakMaxDistance), alive && g_sightNameOk);
}

static void SightOpenCsv() {
	if (g_sightCsv) return;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sNVCombat_sight.csv", g_dir);
	FILE* file = _fsopen(path, "w", _SH_DENYNO);
	if (!file) { Log("cannot open %s", path); return; }
	setvbuf(file, nullptr, _IOFBF, 1 << 16);
	fputs("t,frame,from,looker,target,who,dist,k,why,light,seen,los,out,inv,per,sneak,sval,sneaking,moving,running,alert,"
		"combat,sound,sight,pterm,v\n", file);
	fflush(file);
	g_sightCsv = file;
	Log("sight log: %s", path);
}

// Each camera frame: the radius object follows the game's setting and the keys; every 0.5 s the log is flushed; every
// 10 s while the thunk does more than pass on, one line counts the calls.
static void SightFrame(double t) {
	SightApply();
	if (g_sightCsv && t - g_sightLastFlush >= 0.5) {
		g_sightLastFlush = t;
		fflush(g_sightCsv);
	}
	if (g_sightLastCount < 0.0 || !g_sightActive || !(g_set.sight.on || g_set.sight.log)) {   // version 43: no line for notes only
		g_sightLastCount = t;
		InterlockedExchange(&g_sightCalls, 0);
		InterlockedExchange(&g_sightScaled, 0);
		InterlockedExchange(&g_sightPlayerRows, 0);
		InterlockedExchange(&g_sightNpcRows, 0);
		return;
	}
	if (t - g_sightLastCount < 10.0) return;
	LONG calls = InterlockedExchange(&g_sightCalls, 0), scaled = InterlockedExchange(&g_sightScaled, 0);
	LONG player = InterlockedExchange(&g_sightPlayerRows, 0), npc = InterlockedExchange(&g_sightNpcRows, 0);
	Log("sight: %ld formula calls in %.1f s, %ld of them scaled; rows logged: %ld with the player, %ld between NPCs", calls,
		t - g_sightLastCount, scaled, player, npc);
	g_sightLastCount = t;
}

// What the pair's frame says about one call: its caller (the return address), the looker and the target, and who
// is who (sight::Who).
struct SightPairRead { UInt32 from = 0, lookerRef = 0, targetRef = 0; int who = sight::kWhoUnknown;
	char* looker = nullptr; char* target = nullptr; };   // version 44: the two pointers

// Reads the caller's frame (version 29: once per call, before the rule, which needs `who`); may fault. Nothing is
// read while 0x8A0D10 does not start as read.
static void SightFrameRead(char* frame, SightPairRead& p) {
	if (!g_sightFrameOk || !frame) return;
	UInt32 from = At<UInt32>(frame, kSightFrameReturn);
	char* looker = *reinterpret_cast<char**>(frame - kSightFrameLookerBelow);
	char* target = At<char*>(frame, kSightFrameTarget);
	UInt32 lookerRef = FormIdOf(looker), targetRef = FormIdOf(target);
	char* player = Player();
	p.from = from;
	p.lookerRef = lookerRef;
	p.targetRef = targetRef;
	p.looker = looker;
	p.target = target;
	p.who = player && looker == player ? sight::kWhoPlayerLooks : player && target == player ? sight::kWhoPlayerSeen :
		sight::kWhoNpcs;
}

// Version 43: one call of the formula for looker and target. When the two are a man and his target at his last verdict, in
// either direction, his record gets the time, and with a line of sight the second time. Any other pair costs the walk
// through g_sightPairs and no lock. Version 44: with bGround and bit 1 of iGroundSources a row without a line of sight also
// notes where the man stands (tac::UnseenNote). May fault, before the lock only.
static void SightNotePair(const SightPairRead& pr, bool los) {
	const UInt32 looker = pr.lookerRef, target = pr.targetRef;
	if (!looker || !target) return;
	const LONG a = LONG(looker), b = LONG(target);
	for (const SightPairWatch& w : g_sightPairs) {
		const LONG man = w.man, his = w.target;
		if (!man || !((man == a && his == b) || (man == b && his == a))) continue;
		const double t = Now();
		const char* body = man == a ? pr.looker : pr.target;
		const bool spot = !los && GroundOn() && (g_set.tactics.sources & 1) && body;
		float at[3] = { 0.f, 0.f, 0.f };
		const void* space = nullptr;
		if (spot) {
			memcpy(at, body + kRefPos, sizeof(at));
			space = SpaceOf(body);
		}
		EnterCriticalSection(&g_squadLock);
		f10::Man* m = f10::ManFind(g_men, _countof(g_men), UInt32(man));
		if (m && m->tac.target == UInt32(his)) {
			tac::SightNote(m->tac, los, t);
			if (space) tac::UnseenNote(m->tac.unseen, at, space, t);
		}
		LeaveCriticalSection(&g_squadLock);
	}
}

// One row of the log into `row`; 0 for none (an NPC pair between the rows kept). Reads the formula's three terms;
// may fault.
static int SightRow(char* row, size_t size, const sight::Args& game, const SightPairRead& pr, float k, int why, int v) {
	const UInt32 from = pr.from, lookerRef = pr.lookerRef, targetRef = pr.targetRef;
	const int who = pr.who;
	if (who > 0) InterlockedIncrement(&g_sightPlayerRows);
	else {
		if (!sight::NpcRowDue(InterlockedIncrement(&g_sightNpcCalls), g_set.sight.logEvery)) return 0;
		InterlockedIncrement(&g_sightNpcRows);
	}
	int sval = sight::SneakValue(game, At<int>(kGS_SneakLevelBonus + 4), At<int>(kGS_SneakStartBonus + 4),
		At<int>(kGS_SneakStartBonusLevelPenalty + 4));
	float sound = game.soundOut ? *game.soundOut : 0.f, seen = game.sightOut ? *game.sightOut : 0.f,
		per = game.perceptionOut ? *game.perceptionOut : 0.f;
	int n = _snprintf_s(row, size, _TRUNCATE, "%.3f,%u,%08X,%08X,%08X,%d,%.1f,%.3f,%d,%d,%u,%u,%u,%u,%d,%d,%d,%u,%u,%u,%u,%u,"
		"%.3f,%.3f,%.3f,%d\n", Now(), g_frameNo, from, lookerRef, targetRef, who, LogNum(game.distance),
		why == sight::kApplied ? k : 1.f, why, game.light, game.seen, game.los, game.outdoors, game.invisible,
		game.perception, game.sneak, sval, game.sneaking, game.moving, game.running, game.alert, game.combat, LogNum(sound),
		LogNum(seen), LogNum(per), v);
	return n > 0 ? n : 0;
}

// Calls the next owner of the call (the formula, or another plugin's hook) with a copy of the arguments and EBP set to
// the caller's frame, as the game's call has it. stdcall, two arguments; returns what the formula returns.
static __declspec(naked) int __stdcall CallNextSight(const sight::Args* args, char* frame) {
	__asm {
		push ebp
		push esi
		push edi
		mov esi, dword ptr [esp + 16]        // args
		mov eax, dword ptr [esp + 20]        // frame
		sub esp, 0x64
		mov edi, esp
		mov ecx, 25
		cld
		rep movsd
		mov ebp, eax
		call dword ptr [g_nextSight]
		add esp, 0x64
		pop edi
		pop esi
		pop ebp
		ret 8
	}
}

// `game` is the caller's argument block on its stack; the caller does not read it after the call.
static int __stdcall OnSight(sight::Args* game, char* frame) {
	InterlockedIncrement(&g_sightCalls);
	const sight::Cfg c = g_set.sight;   // a copy: the camera frame may read the INI meanwhile
	const bool logging = c.log && g_sightCsv && !g_sightOff;
	const bool noting = SightNotesWanted() && !g_sightOff && !g_squadOff;   // version 43
	SightPairRead pr;
	if ((c.on && !c.playerLooks) || logging || noting) {
		__try { SightFrameRead(frame, pr); }
		__except (EXCEPTION_EXECUTE_HANDLER) { SightFault("the caller's frame", GetExceptionCode()); pr = SightPairRead(); }
	}
	if (noting) {
		__try { SightNotePair(pr, game->los != 0); }
		__except (EXCEPTION_EXECUTE_HANDLER) { SightFault("the pair's note", GetExceptionCode()); }
	}
	sight::Args sent = *game;
	float k = sight::K(c, sent.light);
	int why = sight::Applies(c, sent, k, pr.who);
	if (why == sight::kApplied) {
		sent.distance = sight::Scaled(sent.distance, k);
		InterlockedIncrement(&g_sightScaled);
	}
	int v = CallNextSight(&sent, frame);
	if (!logging || g_sightOff) return v;
	char row[384];
	int n = 0;
	__try { n = SightRow(row, sizeof(row), *game, pr, k, why, v); }
	__except (EXCEPTION_EXECUTE_HANDLER) { SightFault("the sight log", GetExceptionCode()); n = 0; }
	if (n > 0) fwrite(row, 1, size_t(n), g_sightCsv);
	return v;
}

// Hook A. At the call 0x8A152D: [esp] the return address 0x8A1532, [esp+4] the 25 arguments, EBP 0x8A0D10's frame.
static __declspec(naked) void SightHook() {
	__asm {
		cmp dword ptr [g_sightActive], 0
		jne work
		jmp dword ptr [g_nextSight]          // everything off: the formula sees the game's call
	work:
		push ebp                             // the caller's frame
		lea eax, [esp + 8]                   // the arguments
		push eax
		call OnSight
		ret
	}
}

// ---- version 31: [Rumble] (docs/feature-plan.md, F6, "Rumble, read and designed"; engine.h, "Rumble"; rumble_math.h)
static volatile LONG g_rumbleActive = 0;      // 1: the hook calls OnRumble (bOn or bLog, and the entry is the plugin's)
static bool g_rumblePlaceOk[rumble::kCalls];  // each of the 13 call places was as read at the patch
static UInt32 g_rumbleResume = kRumbleResume;
static UInt32 g_rumbleOriginal = 0;           // RumbleOriginal
static volatile LONG g_rumbleCounts[rumble::kKinds][3];   // calls by kind and verdict (passed, scaled, dropped)
static volatile LONG g_rumbleLines = 0;       // calls logged or due to be (bLog)

// The game's first six bytes, then on in the game's function.
static __declspec(naked) void RumbleOriginal() {
	__asm {
		push ebp
		mov ebp, esp
		sub esp, 0x74
		jmp dword ptr [g_rumbleResume]
	}
}

// `stack` is the caller's: [0] the return address, [1] left, [2] right (floats), [3] the time in ms, [4] to [6] the
// game's three other arguments, [7] force (its low byte). Returns 0 for a drop; for a scale it writes the two new
// strengths into [1] and [2].
static int __stdcall OnRumble(UInt32* stack) {
	const rumble::Cfg c = g_set.rumble;   // a copy: the camera frame may read the INI meanwhile
	const UInt32 from = stack[0];
	const int place = rumble::PlaceOf(from);
	const int kind = place >= 0 && g_rumblePlaceOk[place] ? rumble::kCallKinds[place] : rumble::kOther;
	float left, right;
	memcpy(&left, &stack[1], 4);
	memcpy(&right, &stack[2], 4);
	const rumble::Result r = rumble::Apply(c, kind, left, right);
	if (r.verdict == rumble::kScaled) {
		memcpy(&stack[1], &r.left, 4);
		memcpy(&stack[2], &r.right, 4);
	}
	InterlockedIncrement(&g_rumbleCounts[kind][r.verdict]);
	if (c.log) {
		LONG n = InterlockedIncrement(&g_rumbleLines);
		if (rumble::LineDue(n)) {
			char what[48];
			if (r.verdict == rumble::kPassed) _snprintf_s(what, sizeof(what), _TRUNCATE, "passed");
			else if (r.verdict == rumble::kScaled)
				_snprintf_s(what, sizeof(what), _TRUNCATE, "scaled to %.3f %.3f", r.left, r.right);
			else _snprintf_s(what, sizeof(what), _TRUNCATE, "dropped");
			Log("rumble: %s from 0x%08X, left %.3f, right %.3f, %d ms, forced %u: %s", rumble::NameOf(kind), from, left, right,
				int(stack[3]), stack[7] & 0xFF, what);
		}
		if (n == rumble::kLogLines)
			Log("rumble: %d lines written; from here on the calls are only counted (the counts at the game's exit)",
				rumble::kLogLines);
	}
	return r.verdict == rumble::kDropped ? 0 : 1;
}

// At the entry of 0xA255B0: ECX the input object, [esp] the caller's return address, [esp+4] the seven arguments.
// ECX and the stack reach the game's function as they came; a dropped call returns to the caller as the function's
// own `ret 0x1C` would.
static __declspec(naked) void RumbleHook() {
	__asm {
		cmp dword ptr [g_rumbleActive], 0
		je pass
		push ecx
		lea eax, [esp + 4]
		push eax
		call OnRumble
		pop ecx
		test eax, eax
		jz drop
	pass:
		jmp dword ptr [g_rumbleOriginal]
	drop:
		ret 0x1C
	}
}

// ---- version 32: the death rumble (docs/feature-plan.md, F6, "The death rumble, read and designed"; rumble_math.h)
// The engine asks for no rumble when the player dies, so the plugin calls the game's rumble function itself, once, forced
// (a rumble the killing hit started would block an unforced one), as the script command SetRumble does (0x5DB174 to
// 0x5DB19C). The call goes through RumbleOriginal, past the plugin's own hook, so it is not sorted as `other` and dropped.
// The arguments are pushed as 32-bit values, as the game pushes them: left, right, ms, 0, 0, 0, force 1.
typedef void(__thiscall* RumbleCall_t)(void* input, float left, float right, UInt32 ms, UInt32 a4, UInt32 a5, UInt32 a6,
	UInt32 force);
static rumble::DeathWatch g_deathWatch;          // the camera frame's (main thread)
static volatile LONG g_deathSent = 0, g_deathNotSent = 0;

// Once per camera frame, on the main thread, which runs the rumble timers too (0xA257C0 from the main loop). `valid`:
// a player whose life state was read this frame.
static void DeathFrame(bool valid, UInt32 life) {
	if (!g_deathWatch.Step(valid, life)) return;
	const rumble::Cfg& c = g_set.rumble;
	if (!c.on && !c.log) return;   // [Rumble] off: nothing, not even a count, as in version 31
	const float strength = rumble::DeathStrength(c.death);
	const int ms = rumble::DeathMs(c.deathTime);
	const char* why = nullptr;
	void* input = nullptr;
	if (!c.on) why = "bOn is 0";
	else if (!(strength > 0.f)) why = "fDeath is 0";
	else if (g_disabled) why = "the plugin is disabled after five faults";
	else if (!g_rumbleHookOk) why = "the rumble function's entry is not the plugin's";
	else if (!(input = At<void*>(kInputObjectPtr))) why = "no input object (the pointer at 0x011F35CC is null)";
	if (!why) {
		reinterpret_cast<RumbleCall_t>(&RumbleOriginal)(input, strength, strength, UInt32(ms), 0, 0, 0, 1);
		InterlockedIncrement(&g_deathSent);
	}
	else InterlockedIncrement(&g_deathNotSent);
	if (!c.log) return;
	if (!why) Log("rumble: death, left %.3f, right %.3f, %d ms: sent", strength, strength, ms);
	else Log("rumble: death (life state %u): not sent, %s", life, why);
}

// ---- installing the hooks
static UInt32 CallTarget(UInt32 site) { return site + 5 + At<int>(site + 1); }
static bool InGameCode(UInt32 addr) { return addr >= kTextStart && addr < kTextEnd; }

// Patches the call at `site` to `hook` and keeps the previous target in `next`. Refuses when the site is
// not a call, or when it calls a game function other than the expected one (then the fact is wrong for
// this exe). A target outside the game's code is another plugin's hook and is chained.
static bool Chain(const char* name, UInt32 site, UInt32 expect, void* hook, UInt32& next) {
	char mod[MAX_PATH];
	UInt8* code = reinterpret_cast<UInt8*>(site);
	if (code[0] != 0xE8) {
		Log("site 0x%08X (%s): byte 0x%02X is not a call; NOT patched", site, name, code[0]);
		return false;
	}
	UInt32 target = CallTarget(site);
	if (target != expect && InGameCode(target)) {
		Log("site 0x%08X (%s): calls 0x%08X in the game, expected 0x%08X; NOT patched", site, name, target, expect);
		return false;
	}
	DWORD old;
	if (!VirtualProtect(code, 5, PAGE_EXECUTE_READWRITE, &old)) {
		Log("site 0x%08X (%s): cannot change the page protection; NOT patched", site, name);
		return false;
	}
	next = target;
	At<int>(site + 1) = int(reinterpret_cast<UInt32>(hook) - (site + 5));
	VirtualProtect(code, 5, old, &old);
	FlushInstructionCache(GetCurrentProcess(), code, 5);
	if (target == expect) Log("site 0x%08X (%s): owned by the game (0x%08X); patched", site, name, target);
	else Log("site 0x%08X (%s): owned by %s (0x%08X); patched, chained to it", site, name,
		ModuleOf(target, mod, sizeof(mod)), target);
	return true;
}

static void LogBytes(const char* name, UInt32 addr) {
	if (!InGameCode(addr)) { Log("code %s: 0x%08X is outside the game's code", name, addr); return; }
	const UInt8* b = reinterpret_cast<const UInt8*>(addr);
	Log("code %s at 0x%08X: %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X %02X", name, addr,
		b[0], b[1], b[2], b[3], b[4], b[5], b[6], b[7], b[8], b[9], b[10], b[11], b[12], b[13], b[14], b[15]);
	// a function that starts with a jump out of the game's code was replaced by another plugin
	if (b[0] == 0xE9 && !InGameCode(CallTarget(addr))) {
		char mod[MAX_PATH];
		Log("code %s: starts with a jump to 0x%08X (%s)", name, CallTarget(addr), ModuleOf(CallTarget(addr), mod, sizeof(mod)));
	}
}

static void LogSiteOwner(const char* name, UInt32 site, void* ours) {
	char mod[MAX_PATH];
	UInt8 op = At<UInt8>(site);
	if (op != 0xE8 && op != 0xE9) {
		const UInt8* b = reinterpret_cast<const UInt8*>(site);
		Log("site 0x%08X (%s): not a call (%02X %02X %02X %02X %02X)", site, name, b[0], b[1], b[2], b[3], b[4]);
		return;
	}
	UInt32 target = CallTarget(site);
	Log("site 0x%08X (%s): now %s 0x%08X (%s)", site, name, op == 0xE8 ? "calls" : "jumps to", target,
		ours && target == reinterpret_cast<UInt32>(ours) ? "NVCombat" : InGameCode(target) ? "the game"
		: ModuleOf(target, mod, sizeof(mod)));
}

static void LogVtableOwner(const char* name, UInt32 vtbl, UInt32 offset, UInt32 expect, void* ours) {
	char mod[MAX_PATH];
	UInt32 target = At<UInt32>(vtbl + offset);
	Log("vtable 0x%08X + 0x%X (%s): 0x%08X (%s)", vtbl, offset, name, target,
		ours && target == reinterpret_cast<UInt32>(ours) ? "NVCombat"
		: !InGameCode(target) ? ModuleOf(target, mod, sizeof(mod))
		: expect && target != expect ? "the game, but not the function the design names" : "the game");
}

static bool IsCode(UInt32 addr) {
	MEMORY_BASIC_INFORMATION info;
	if (!VirtualQuery(reinterpret_cast<void*>(addr), &info, sizeof(info))) return false;
	const DWORD exec = PAGE_EXECUTE | PAGE_EXECUTE_READ | PAGE_EXECUTE_READWRITE | PAGE_EXECUTE_WRITECOPY;
	return info.State == MEM_COMMIT && (info.Protect & exec) != 0;
}

static void LogMoverOwner(const char* when) {
	char name[64];
	_snprintf_s(name, sizeof(name), _TRUNCATE, "PlayerMover::SetMovementFlags, %s", when);
	LogVtableOwner(name, kVtblPlayerMover, kVirtSetMovementFlags, 0, reinterpret_cast<void*>(&MoverHook));
}

// Replaces the vtable entry of PlayerMover::SetMovementFlags and keeps what was there. Done after all
// plugins have loaded (kNVSE owns the entry in `lab`), once; when that message does not come, at the
// first camera frame.
static void HookMover(const char* when) {
	if (g_moverHooked) return;
	g_moverHooked = true;
	char mod[MAX_PATH];
	UInt32* entry = &At<UInt32>(kVtblPlayerMover + kVirtSetMovementFlags);
	UInt32 target = *entry;
	if (!IsCode(target)) {
		Log("PlayerMover::SetMovementFlags (vtable 0x%08X + 0x%X) %s: holds 0x%08X, which is not code; NOT replaced",
			kVtblPlayerMover, kVirtSetMovementFlags, when, target);
		return;
	}
	DWORD old;
	if (!VirtualProtect(entry, 4, PAGE_READWRITE, &old)) {
		Log("PlayerMover::SetMovementFlags %s: cannot change the page protection; NOT replaced", when);
		return;
	}
	g_nextMover = target;
	*entry = reinterpret_cast<UInt32>(&MoverHook);
	VirtualProtect(entry, 4, old, &old);
	Log("PlayerMover::SetMovementFlags (vtable 0x%08X + 0x%X) %s: owned by %s (0x%08X); replaced, chained to it",
		kVtblPlayerMover, kVirtSetMovementFlags, when, InGameCode(target) ? "the game" : ModuleOf(target, mod, sizeof(mod)),
		target);
}

// The engine's settings the speed formula reads. At plugin load they hold the exe's own values; the game's
// data files set them later, so they are written again after each load of a save.
static void LogSpeedSettings(const char* when) {
	Log("engine speed settings %s: fMoveBaseSpeed %.3f, fMoveRunMult %.3f, fMoveSneakMult %.3f, fMoveNoWeaponMult %.3f, "
		"fMove2HRPenalty %.3f, fMove2HBigPenalty %.3f", when, Setting(kGS_MoveBaseSpeed), Setting(kGS_MoveRunMult),
		Setting(kGS_MoveSneakMult), Setting(kGS_MoveNoWeaponMult), Setting(kGS_Move2HRPenalty), Setting(kGS_Move2HBigPenalty));
}

// Sites and entries the movement design names but the plugin does not touch: who owns them (probe P5).
static void LogMoveWatchSites() {
	LogSiteOwner("Actor::GetMovementSpeed in the control function, not patched", kSiteMovementSpeed, nullptr);
	LogSiteOwner("animation pace A in PickAnimations, not patched", kSitePaceA, nullptr);
	LogSiteOwner("animation pace B in PickAnimations, not patched", kSitePaceB, nullptr);
	LogSiteOwner("controller velocity (JIP's hook), not patched", 0x00C6D4E4, nullptr);
	static const UInt32 kPhysicsSites[] = { 0xCD414D, 0xCD45D0, 0xCD4A2A, 0xCD47AB, 0xCD4AA2, 0xCD400B, 0x94215F };
	for (UInt32 site : kPhysicsSites) LogSiteOwner("a site Player Physics patches, not patched", site, nullptr);
	LogVtableOwner("player CalculateWalkSpeed", kVtblPlayer, kVirtCalcWalkSpeed, 0x00885A50, nullptr);
	LogVtableOwner("player CalculateRunSpeed", kVtblPlayer, kVirtCalcRunSpeed, 0x00885BF0, nullptr);
	LogVtableOwner("person CalculateWalkSpeed", kVtblCharacter, kVirtCalcWalkSpeed, 0x00885A50, nullptr);
	LogVtableOwner("person CalculateRunSpeed", kVtblCharacter, kVirtCalcRunSpeed, 0x00885BF0, nullptr);
	LogVtableOwner("player Move", kVtblPlayer, kVirtMove, kActorMove, nullptr);
	LogVtableOwner("person Move", kVtblCharacter, kVirtMove, kActorMove, nullptr);
	LogVtableOwner("ActorMover::SetMovementFlags", kVtblActorMover, kVirtSetMovementFlags, 0x009DE060, nullptr);
}

// Version 8: the function [Agility] calls must start as read from the game (push ebp; mov ebp, esp) or
// with another plugin's jump. Anything else and the layer stays off. Done before the settings are read.
static void CheckAgilityFunction() {
	const UInt8* b = reinterpret_cast<const UInt8*>(kGetActorValueCut);
	g_agilityOk = (b[0] == 0x55 && b[1] == 0x8B && b[2] == 0xEC) || b[0] == 0xE9;
	Log("Agility read: the function at 0x%08X %s (%02X %02X %02X)", kGetActorValueCut,
		g_agilityOk ? "starts as expected" : "does NOT start as expected; [Agility] stays off", b[0], b[1], b[2]);
}

// Version 13: the call of the look heading inside the engine's turn by an angle (engine.h, kSiteTurnByLook)
// becomes a call of TurnByLookHook. Not a call site like the others: the game calls a virtual there, so the
// eight bytes have to be exactly the ones read from the game, and the function has to start as the game's
// (a jump at its start is another plugin's replacement, and its body would not run). Anything else and
// nothing is written and [Turn] stays off. Done before the settings are read.
static bool TurnByIsOurs() {
	return At<UInt8>(kSiteTurnByLook) == 0xE8 && CallTarget(kSiteTurnByLook) == reinterpret_cast<UInt32>(&TurnByLookHook) &&
		At<UInt8>(kTurnByAngle) == 0x55;
}

static void PatchTurnBy() {
	UInt8* code = reinterpret_cast<UInt8*>(kSiteTurnByLook);
	LogBytes("turn by an angle (0x931D30)", kTurnByAngle);
	if (At<UInt8>(kTurnByAngle) != 0x55 || memcmp(code, kTurnByLookBytes, sizeof(kTurnByLookBytes)) != 0) {
		Log("site 0x%08X (the look heading in the turn by an angle): %02X %02X %02X %02X %02X %02X %02X %02X, and the "
			"function starts with %02X; not as read from the game; NOT patched, [Turn] stays off", kSiteTurnByLook, code[0],
			code[1], code[2], code[3], code[4], code[5], code[6], code[7], At<UInt8>(kTurnByAngle));
		return;
	}
	DWORD old;
	if (!VirtualProtect(code, sizeof(kTurnByLookBytes), PAGE_EXECUTE_READWRITE, &old)) {
		Log("site 0x%08X (the look heading in the turn by an angle): cannot change the page protection; NOT patched, "
			"[Turn] stays off", kSiteTurnByLook);
		return;
	}
	code[0] = 0xE8;
	At<int>(kSiteTurnByLook + 1) = int(reinterpret_cast<UInt32>(&TurnByLookHook) - (kSiteTurnByLook + 5));
	code[5] = code[6] = code[7] = 0x90;
	VirtualProtect(code, sizeof(kTurnByLookBytes), old, &old);
	FlushInstructionCache(GetCurrentProcess(), code, sizeof(kTurnByLookBytes));
	g_turnByOk = true;
	Log("site 0x%08X (the look heading in the turn by an angle): as read from the game; patched", kSiteTurnByLook);
}

// After all plugins have loaded: a patch another plugin wrote over, or a function replaced since, switches
// [Turn] off (the mouse turn would add the seated rotation to the heading again, as in version 11).
static void CheckTurnByAgain() {
	if (!g_turnByOk) return;
	if (TurnByIsOurs()) {
		Log("after all plugins loaded: the look heading in the turn by an angle still points at NVCombat");
		return;
	}
	g_turnByOk = false;
	LogBytes("turn by an angle (0x931D30)", kTurnByAngle);
	LogBytes("the look heading in it", kSiteTurnByLook);
	Log("after all plugins loaded: the turn by an angle is NOT as NVCombat left it; [Turn] stays off");
}

// Version 14: the call of the actor's part inside the player's talk function (engine.h, kSiteTalkActor)
// becomes a call of TalkHook, which calls what was there. A call site like the camera's and the formula's
// (Chain). The function has to start as the game's: behind another plugin's jump its body would not run,
// and the engine's copy of the seated rotation over a talk would go on unseen. Without the patch a talk
// started with the body turned ends with the view turned away from the speaker, so [Turn] stays off.
// Done before the settings are read.
static bool TalkIsOurs() {
	return At<UInt8>(kSiteTalkActor) == 0xE8 && CallTarget(kSiteTalkActor) == reinterpret_cast<UInt32>(&TalkHook) &&
		At<UInt8>(kPlayerTalk) == 0x55;
}

static void PatchTalk() {
	LogBytes("the player's part of a talk's start and end (0x961D90)", kPlayerTalk);
	if (At<UInt8>(kPlayerTalk) != 0x55) {
		Log("site 0x%08X (the actor's part of a talk in the player's): the function starts with %02X, not as read from "
			"the game; NOT patched, [Turn] stays off", kSiteTalkActor, At<UInt8>(kPlayerTalk));
		return;
	}
	g_talkOk = Chain("the actor's part of a talk in the player's", kSiteTalkActor, kActorTalk,
		reinterpret_cast<void*>(&TalkHook), g_nextTalk);
	if (!g_talkOk) Log("the player's talk call is not patched; [Turn] stays off");
}

// After all plugins have loaded: a site another plugin wrote over, or a function replaced since, switches
// [Turn] off. Whether that plugin calls on to NVCombat is not known from here.
static void CheckTalkAgain() {
	if (!g_talkOk) return;
	if (TalkIsOurs()) {
		Log("after all plugins loaded: the player's talk call still points at NVCombat");
		return;
	}
	g_talkOk = false;
	LogBytes("the player's part of a talk's start and end (0x961D90)", kPlayerTalk);
	LogSiteOwner("the actor's part of a talk in the player's", kSiteTalkActor, reinterpret_cast<void*>(&TalkHook));
	Log("after all plugins loaded: the player's talk call is NOT as NVCombat left it; [Turn] stays off");
}

// Version 15: the call that clears the seated rotation when the player takes a seat (engine.h,
// kSiteSeatZero) becomes a call of SeatHook, which calls what was there. A call site like the talk's (Chain).
// [Turn] does not need it: without it the control frame's part keeps the view one frame later, and that one
// frame shows the view along the body, as in version 14. Done before the settings are read.
static bool SeatIsOurs() {
	return At<UInt8>(kSiteSeatZero) == 0xE8 && CallTarget(kSiteSeatZero) == reinterpret_cast<UInt32>(&SeatHook);
}

static void PatchSeat() {
	LogBytes("the seated rotation's clearing (0x5098C0)", kSeatZero);
	g_seatOk = Chain("the seated rotation cleared when the player takes a seat", kSiteSeatZero, kSeatZero,
		reinterpret_cast<void*>(&SeatHook), g_nextSeat);
	if (!g_seatOk) Log("the seat's call is not patched; [Turn] works without it");
}

static void CheckSeatAgain() {
	if (!g_seatOk) return;
	if (SeatIsOurs()) {
		Log("after all plugins loaded: the seat's call still points at NVCombat");
		return;
	}
	g_seatOk = false;
	LogSiteOwner("the seated rotation cleared when the player takes a seat", kSiteSeatZero, reinterpret_cast<void*>(&SeatHook));
	Log("after all plugins loaded: the seat's call is NOT as NVCombat left it; [Turn] works without it");
}

// Version 20: the pad state's addresses come from the engine's own stick read (engine.h, kPadReadX). The
// plugin reads them only while that function starts as the game's and the three instructions that name them
// stand there as read from the game. A function that starts with a jump is another plugin's: the values the
// control function gets may then not be the ones at those addresses. Nothing is patched. [Turn] does not need
// the read: without it a pad word gives its one direction bit. Done before the settings are read, and again
// after all plugins have loaded.
static bool PadReadAsRead() {
	return At<UInt8>(kPadRead) == 0x55 &&
		memcmp(reinterpret_cast<void*>(kPadReadPresent), kPadReadPresentBytes, sizeof(kPadReadPresentBytes)) == 0 &&
		memcmp(reinterpret_cast<void*>(kPadReadX), kPadReadXBytes, sizeof(kPadReadXBytes)) == 0 &&
		memcmp(reinterpret_cast<void*>(kPadReadY), kPadReadYBytes, sizeof(kPadReadYBytes)) == 0;
}

static void CheckPadRead() {
	LogBytes("the pad's stick read (0xA23390)", kPadRead);
	g_padOk = PadReadAsRead();
	if (g_padOk) Log("the pad's stick read is as read from the game: the left stick is read at 0x%08X and 0x%08X",
		kPadLeftX, kPadLeftY);
	else {
		LogBytes("the pad's stick read, x", kPadReadX);
		LogBytes("the pad's stick read, y", kPadReadY);
		Log("the pad's stick read is NOT as read from the game; the stick is not read, and on the pad [Turn] takes the "
			"word's own direction");
	}
}

static void CheckPadAgain() {
	if (!g_padOk) return;
	if (PadReadAsRead()) {
		Log("after all plugins loaded: the pad's stick read is still as read from the game");
		return;
	}
	g_padOk = false;
	LogBytes("the pad's stick read (0xA23390)", kPadRead);
	Log("after all plugins loaded: the pad's stick read is NOT as read from the game; the stick is not read, and on the "
		"pad [Turn] takes the word's own direction");
}

// Replaces a vtable entry that holds `expect` (the game's function) or another plugin's code, and keeps what
// was there in `next`. Refuses when the entry holds another function of the game or no code at all.
static bool ChainVtable(const char* name, UInt32 vtbl, UInt32 offset, UInt32 expect, void* hook, UInt32& next) {
	char mod[MAX_PATH];
	UInt32* entry = &At<UInt32>(vtbl + offset);
	UInt32 target = *entry;
	if (target != expect && (InGameCode(target) || !IsCode(target))) {
		Log("vtable 0x%08X + 0x%X (%s): holds 0x%08X, expected 0x%08X; NOT replaced", vtbl, offset, name, target, expect);
		return false;
	}
	DWORD old;
	if (!VirtualProtect(entry, 4, PAGE_READWRITE, &old)) {
		Log("vtable 0x%08X + 0x%X (%s): cannot change the page protection; NOT replaced", vtbl, offset, name);
		return false;
	}
	next = target;
	*entry = reinterpret_cast<UInt32>(hook);
	VirtualProtect(entry, 4, old, &old);
	if (target == expect) Log("vtable 0x%08X + 0x%X (%s): owned by the game (0x%08X); replaced", vtbl, offset, name, target);
	else Log("vtable 0x%08X + 0x%X (%s): owned by %s (0x%08X); replaced, chained to it", vtbl, offset, name,
		ModuleOf(target, mod, sizeof(mod)), target);
	return true;
}

// Version 26: `size` bytes at `from` compare equal to `bytes`, but for the four target bytes of a call at `site`
// (0: no call to skip), where another plugin may stand.
static bool BytesAsRead(UInt32 from, const UInt8* bytes, UInt32 size, UInt32 site) {
	for (UInt32 k = 0; k < size; k++) {
		UInt32 at = from + k;
		if (site && at > site && at < site + 5) continue;
		if (At<UInt8>(at) != bytes[k]) return false;
	}
	return true;
}

// Version 21: the three call sites of [Squad] (engine.h, "the engine's group strategies"). The two start
// tests are patched only while the comparison that leaves the value at INT_MIN stands as read from the game:
// with other bytes there, another plugin or another exe has changed that function and the plugin's reading
// of it does not hold. Done at load; the setting itself is written later (SquadApply).
static void InstallSquadHooks() {
	InitializeCriticalSection(&g_squadLock);
	LogBytes("the group's strategy update (0x98D1A0)", kGroupUpdateStrategy);
	LogBytes("the group's highest detection level (0x990570)", kGroupInfoMaxDetection);
	LogBytes("the comparison that should fill it (0x990626)", kGroupInfoMaxCompare);
	g_squadUpdateOk = Chain("the group's strategy update", kSiteGroupUpdateStrategy, kGroupUpdateStrategy,
		reinterpret_cast<void*>(&GroupUpdateHook), g_nextGroupUpdate);
	if (memcmp(reinterpret_cast<void*>(kGroupInfoMaxCompare), kGroupInfoMaxCompareBytes,
		sizeof(kGroupInfoMaxCompareBytes)) != 0) {
		Log("squad: the comparison at 0x%08X is NOT as read from the game; the two start tests are not patched, "
			"[Squad] bFlank and bAmbush do nothing", kGroupInfoMaxCompare);
	} else {
		g_squadFlankOk = Chain("the highest detection level in Flank's start test", kSiteFlankMaxDetection,
			kGroupInfoMaxDetection, reinterpret_cast<void*>(&FlankMaxHook), g_nextFlankMax);
		g_squadAmbushOk = Chain("the highest detection level in Ambush's start test", kSiteAmbushMaxDetection,
			kGroupInfoMaxDetection, reinterpret_cast<void*>(&AmbushMaxHook), g_nextAmbushMax);
	}
	Log("squad hooks: strategy update %s, Flank's start test %s, Ambush's start test %s",
		g_squadUpdateOk ? "installed" : "FAILED", g_squadFlankOk ? "installed" : "FAILED",
		g_squadAmbushOk ? "installed" : "FAILED");
	// version 22: Advance's start test, for [Squad] bFlankFirst. Flank's own test is only called, through
	// Flank's vtable; its entry is logged so that a change of it shows.
	LogBytes("Advance's start test (0x990D60)", kStrategyAdvanceCanStart);
	LogVtableOwner("Flank's start test", kVtblStrategyFlank, 0, kStrategyFlankCanStart, nullptr);
	g_squadOrderOk = ChainVtable("Advance's start test", kVtblStrategyAdvance, 0, kStrategyAdvanceCanStart,
		reinterpret_cast<void*>(&AdvanceCanStartHook), g_nextAdvanceCanStart);
	Log("squad order: Advance's start test %s", g_squadOrderOk ? "installed" : "FAILED ([Squad] bFlankFirst does nothing)");
	// version 23: Advance's go-on test, the third entry of the same vtable
	LogBytes("Advance's go-on test (0x990EC0)", kStrategyAdvanceGoesOn);
	g_squadGoesOnOk = ChainVtable("Advance's go-on test", kVtblStrategyAdvance, kVirtStrategyGoesOn, kStrategyAdvanceGoesOn,
		reinterpret_cast<void*>(&AdvanceGoesOnHook), g_nextAdvanceGoesOn);
	Log("squad order: Advance's go-on test %s", g_squadGoesOnOk ? "installed" :
		"FAILED (an advance that started with two members is not ended for a flank)");
	LogBytes("the two sides stand among each other (0x9899A0)", kGroupSidesMixed);
	g_squadMixedOk = memcmp(reinterpret_cast<void*>(kGroupSidesMixed), kGroupSidesMixedBytes,
		sizeof(kGroupSidesMixedBytes)) == 0;
	if (!g_squadMixedOk) Log("squad order: the function at 0x%08X does NOT start as read from the game; the plugin does not "
		"call it, and an advance that started with two members is not ended for a flank", kGroupSidesMixed);
	g_squadHooksDone = true;
	if (g_set.squadFlankFirst && !g_squadOrderOk)
		Log("note: [Squad] bFlankFirst is set, but Advance's start test is not the plugin's; the engine's order stays");
	// version 24: the flank notice calls the HUD's message function; it must start as read from the game (or with
	// another plugin's jump)
	LogBytes("the HUD's message (0x7052F0)", kQueueUIMessage);
	const UInt8* q = reinterpret_cast<const UInt8*>(kQueueUIMessage);
	g_noticeFnOk = (q[0] == 0x55 && q[1] == 0x8B && q[2] == 0xEC) || q[0] == 0xE9;
	Log("squad notice: the HUD's message function %s", g_noticeFnOk ? "starts as expected" :
		"does NOT start as expected; [Squad] bFlankNotice shows nothing");
	// version 25: the ratio gate's call, patched only while the code round it and the 120 s are as read
	LogBytes("the ratio gate (0x9A1099)", kRatioGateFrom);
	bool gateAsRead = At<double>(kGateSecondsAt) == 120.0;
	for (UInt32 k = 0; k < sizeof(kRatioGateBytes) && gateAsRead; k++) {
		UInt32 at = kRatioGateFrom + k;
		if (at > kSiteRatioGate && at < kSiteRatioGate + 5) continue;    // the call's target
		if (At<UInt8>(at) != kRatioGateBytes[k]) gateAsRead = false;
	}
	if (!gateAsRead)
		Log("squad weigh: the code at 0x%08X or the 120 s at 0x%08X is NOT as read from the game; the gate is not patched",
			kRatioGateFrom, kGateSecondsAt);
	else g_weighOk = Chain("the ratio gate", kSiteRatioGate, kTimeSinceStamp, reinterpret_cast<void*>(&RatioGateHook),
		g_nextRatioGate);
	Log("squad weigh: the ratio gate's call %s", g_weighOk ? "installed" :
		"FAILED ([Squad] bWeighOnSight, bFledRemember and bRally do nothing)");
	// version 26: the two calls of the flight place, each patched only while the code round it and the function's way
	// out with no place are as read; the actor's start fields are read only while their reader is as read
	LogBytes("the flight place (0x99EBE0)", kFleePlace);
	LogBytes("its way out with no place (0x99F455)", kFleeEmptyFrom);
	bool emptyAsRead = BytesAsRead(kFleeEmptyFrom, kFleeEmptyBytes, sizeof(kFleeEmptyBytes), 0);
	if (!emptyAsRead)
		Log("squad flight: the flight place's way out with no place (0x%08X) is NOT as read from the game; neither of its "
			"calls is patched", kFleeEmptyFrom);
	else {
		if (BytesAsRead(kFleeFindFrom, kFleeFindBytes, sizeof(kFleeFindBytes), kSiteFleePlaceFind))
			g_fleeFindOk = Chain("the flight place in FindCombatLocation", kSiteFleePlaceFind, kFleePlace,
				reinterpret_cast<void*>(&FleeFindHook), g_nextFleeFind);
		else Log("squad flight: the code round 0x%08X is NOT as read from the game; that call is not patched",
			kSiteFleePlaceFind);
		if (BytesAsRead(kFleeDirectFrom, kFleeDirectBytes, sizeof(kFleeDirectBytes), kSiteFleePlaceDirect))
			g_fleeDirectOk = Chain("the flight place in the direct flee", kSiteFleePlaceDirect, kFleePlace,
				reinterpret_cast<void*>(&FleeDirectHook), g_nextFleeDirect);
		else Log("squad flight: the code round 0x%08X is NOT as read from the game; that call is not patched",
			kSiteFleePlaceDirect);
	}
	Log("squad flight: the flight place in FindCombatLocation %s, in the direct flee %s", g_fleeFindOk ? "installed" :
		"FAILED", g_fleeDirectOk ? "installed" : "FAILED");
	LogBytes("the actor's start (0x87F920)", kActorStartGetter);
	g_homeOk = BytesAsRead(kActorStartGetter, kActorStartGetterBytes, sizeof(kActorStartGetterBytes), 0);
	Log("squad flight: the actor's start reader %s", g_homeOk ? "is as read: his home is read at +0x160 and +0x170" :
		"is NOT as read from the game; [Squad] bFleeHome and fHelpless find no home");
	// version 30: the ratio test's three calls, each patched only while the test's own start and the code round the call
	// are as read (engine.h, "F10")
	for (f10::Man& m : g_men) f10::ManReset(m, 0);
	tac::StampClear(g_rushStamps, _countof(g_rushStamps));   // version 42
	tac::GangClear(g_gangs, _countof(g_gangs));              // version 44
	LogBytes("the ratio test (0x9A1380)", kRatioTest);
	static const UInt8* const kTestBytes[kRatioTestSites] = { kRatioTestBytes0, kRatioTestBytes1, kRatioTestBytes2 };
	static const UInt32 kTestSizes[kRatioTestSites] = { sizeof(kRatioTestBytes0), sizeof(kRatioTestBytes1),
		sizeof(kRatioTestBytes2) };
	if (!BytesAsRead(kRatioTest, kRatioTestStart, sizeof(kRatioTestStart), 0))
		Log("f10: the ratio test (0x%08X) does NOT start as read from the game; none of its calls is patched", kRatioTest);
	else for (int i = 0; i < kRatioTestSites; i++) {
		LogBytes(kRatioTestNames[i], kRatioTestFrom[i]);
		if (BytesAsRead(kRatioTestFrom[i], kTestBytes[i], kTestSizes[i], kRatioTestSite[i]))
			g_ratioTestOk[i] = Chain(kRatioTestNames[i], kRatioTestSite[i], kRatioTest, kRatioTestHooks[i], g_nextRatioTest[i]);
		else Log("f10: the code round 0x%08X is NOT as read from the game; that call is not patched", kRatioTestSite[i]);
	}
	Log("f10: the ratio test's call in the planner's world state %s, in the combat of men not in high process %s, at the "
		"end of the state's update %s", g_ratioTestOk[0] ? "installed" : "FAILED", g_ratioTestOk[1] ? "installed" : "FAILED",
		g_ratioTestOk[2] ? "installed" : "FAILED");
	g_f10HooksDone = true;
	FireHoldApply(true);   // version 33: with bFireHold in the settings read at load
	TacticsApply();        // version 42: likewise, and the settings line, which waits for the hooks
}

// Version 33: the fire hold's two cost calls, each patched only while the code round it is as read (engine.h, "The fire
// hold"). Tried once, at the first read of the settings with [F10] bFireHold after the squad hooks were installed. A
// call whose bytes differ is left alone and logged; F10 runs without it.
static void FireHoldInstall() {
	g_fireHoldTried = true;
	static const UInt8* const kBytes[kCostSites] = { kCostBytes0, kCostBytes1 };
	static const UInt32 kSizes[kCostSites] = { sizeof(kCostBytes0), sizeof(kCostBytes1) };
	for (int i = 0; i < kCostSites; i++) {
		LogBytes(kCostNames[i], kCostFrom[i]);
		if (BytesAsRead(kCostFrom[i], kBytes[i], kSizes[i], kCostSite[i]))
			g_costOk[i] = Chain(kCostNames[i], kCostSite[i], kActionBaseCost, kCostHooks[i], g_nextCost[i]);
		else Log("f10 fire hold: the code round 0x%08X is NOT as read from the game; that call is left alone", kCostSite[i]);
	}
	Log("f10 fire hold: the plain ranged attack's cost call %s, the move with fire's cost call %s", g_costOk[0] ?
		"installed" : "FAILED (left alone)", g_costOk[1] ? "installed" : "FAILED (left alone)");
}
static void FireHoldApply(bool mayInstall) {
	if (mayInstall && g_set.f10.fireHold && !g_fireHoldTried && g_f10HooksDone && !g_disabled) FireHoldInstall();
}

// Version 42: the four calls of [Tactics], and version 43's three, each patched only while the code round it is as read
// (engine.h, "The melee hold and the far shot", "The grenade attacks"); a set is tried once, at the first read of the settings with its key on. Then the settings line,
// after every read: it names each call's state, so it waits for the hooks.
static const char* const kCoverFindName = "the cover search in FindCombatLocation";   // version 45
static const char* const kRoleSiteName = "the role in the planner's world state";
static const char* const kHopSlotName = "the Hide action's execute function";          // version 48
static const char* CallState(bool tried, bool ok) {
	return !tried ? "not patched (its key is 0)" : ok ? "installed" : "FAILED (left alone)";
}
static void TacticsApply() {
	if (!g_f10HooksDone) return;
	const tac::Cfg& c = g_set.tactics;
	if (c.hold && !g_meleeCostTried && !g_disabled) {
		g_meleeCostTried = true;
		static const UInt8* const kBytes[kMeleeCostSites] = { kMeleeCostBytes0, kMeleeCostBytes1 };
		static const UInt32 kSizes[kMeleeCostSites] = { sizeof(kMeleeCostBytes0), sizeof(kMeleeCostBytes1) };
		for (int i = 0; i < kMeleeCostSites; i++) {
			LogBytes(kMeleeCostNames[i], kMeleeCostFrom[i]);
			if (BytesAsRead(kMeleeCostFrom[i], kBytes[i], kSizes[i], kMeleeCostSite[i]))
				g_meleeCostOk[i] = Chain(kMeleeCostNames[i], kMeleeCostSite[i], kActionBaseCost, kMeleeCostHooks[i], g_nextMeleeCost[i]);
			else Log("tactics: the code round 0x%08X is NOT as read from the game; that call is left alone", kMeleeCostSite[i]);
		}
	}
	if (c.hold && c.thrown && !g_thrownCostTried && !g_disabled) {   // version 43
		g_thrownCostTried = true;
		static const UInt8* const kBytes[kThrownCostSites] = { kThrownCostBytes0, kThrownCostBytes1, kThrownCostBytes2 };
		static const UInt32 kSizes[kThrownCostSites] = { sizeof(kThrownCostBytes0), sizeof(kThrownCostBytes1),
			sizeof(kThrownCostBytes2) };
		for (int i = 0; i < kThrownCostSites; i++) {
			LogBytes(kThrownCostNames[i], kThrownCostFrom[i]);
			if (BytesAsRead(kThrownCostFrom[i], kBytes[i], kSizes[i], kThrownCostSite[i]))
				g_thrownCostOk[i] = Chain(kThrownCostNames[i], kThrownCostSite[i], kActionBaseCost, kThrownCostHooks[i],
					g_nextThrownCost[i]);
			else Log("tactics: the code round 0x%08X is NOT as read from the game; that call is left alone", kThrownCostSite[i]);
		}
	}
	if (c.range && !g_rangeTried && !g_disabled) {
		g_rangeTried = true;
		static const UInt8* const kBytes[kRangeSites] = { kRangeBytes0, kRangeBytes1 };
		static const UInt32 kSizes[kRangeSites] = { sizeof(kRangeBytes0), sizeof(kRangeBytes1) };
		LogBytes("the weapon's range (0x9A9180)", kWeaponRange);
		for (int i = 0; i < kRangeSites; i++) {
			LogBytes(kRangeNames[i], kRangeFrom[i]);
			if (BytesAsRead(kRangeFrom[i], kBytes[i], kSizes[i], kRangeSite[i]))
				g_rangeOk[i] = Chain(kRangeNames[i], kRangeSite[i], kWeaponRange, kRangeHooks[i], g_nextRange[i]);
			else Log("tactics: the code round 0x%08X is NOT as read from the game; that call is left alone", kRangeSite[i]);
		}
	}
	const bool shooter = c.flankPlace || c.highGround;   // version 45
	// version 44: the ground's three engine functions, looked at once, at the first read of the settings with bGround on;
	// version 45: or with bFlankPlace or bHighGround, which use the first two
	if (((c.hold && c.ground) || shooter) && !g_groundTried && !g_disabled) {
		g_groundTried = true;
		LogBytes("the view test", kViewTest);
		LogBytes("the terrain's height", kTerrainHeight);
		LogBytes("the cover search", kCoverSearch);
		g_viewOk = BytesAsRead(kViewTest, kViewTestBytes, sizeof(kViewTestBytes), 0);
		g_heightOk = BytesAsRead(kTerrainHeight, kTerrainHeightBytes, sizeof(kTerrainHeightBytes), 0);
		g_coverOk = BytesAsRead(kCoverSearch, kCoverSearchBytes, sizeof(kCoverSearchBytes), 0);
	}
	if (shooter && !g_shootTried && !g_disabled) {   // version 45
		g_shootTried = true;
		LogBytes(kCoverFindName, kCoverFindFrom);
		LogBytes(kRoleSiteName, kRoleFrom);
		LogBytes("the world state's setter", kWorldSet);
		if (BytesAsRead(kCoverFindFrom, kCoverFindBytes, sizeof(kCoverFindBytes), kSiteCoverFind))
			g_coverFindOk = Chain(kCoverFindName, kSiteCoverFind, kCoverSearch, reinterpret_cast<void*>(&CoverFindHook),
				g_nextCoverFind);
		else Log("tactics: the code round 0x%08X is NOT as read from the game; that call is left alone", kSiteCoverFind);
		g_worldSetOk = BytesAsRead(kWorldSet, kWorldSetBytes, sizeof(kWorldSetBytes), 0);
		if (g_worldSetOk && BytesAsRead(kRoleFrom, kRoleBytes, sizeof(kRoleBytes), kSiteRole))
			g_roleOk = Chain(kRoleSiteName, kSiteRole, kStateItem90, reinterpret_cast<void*>(&RoleHook), g_nextRole);
		else Log("tactics: the code round 0x%08X or the setter is NOT as read from the game; that call is left alone", kSiteRole);
	}
	// version 48: the slot is written only while it holds the engine's function and that function's first bytes are as read
	const bool hops = c.hold && c.ground && c.patterns && c.hops;
	// (tried again at the next read when it was not: the slot is looked at each time)
	if (hops && !g_hopSlotOk && !g_disabled) {
		g_hopTried = true;
		LogBytes(kHopSlotName, kHideExecute);
		g_hideFnOk = BytesAsRead(kHideExecute, kHideExecuteBytes, sizeof(kHideExecuteBytes), 0);
		if (At<UInt32>(kSlotHideExecute) != kHideExecute)
			LogVtableOwner(kHopSlotName, kSlotHideExecute, 0, kHideExecute, reinterpret_cast<void*>(&HideExecuteHook));
		else if (g_hideFnOk)
			g_hopSlotOk = ChainVtable(kHopSlotName, kSlotHideExecute, 0, kHideExecute, reinterpret_cast<void*>(&HideExecuteHook),
				g_nextHideExecute);
	}
	Log("settings: tactics (version 50): bMeleeHold %d (fMeleeRush %.0f units, a hold from %.0f; fMeleeView %.0f degrees, "
		"fMeleeLookAway %.1f s, fMeleeHoldTime %.0f s times 0.5 + J, fMeleeJoin %.0f, fMeleeFireCover %.0f, fMeleeCoverMax %.0f), "
		"bRange %d (fRangeClose %.2f, fRangeFire %.2f times the weapon's range), bLog %d; the calls: the melee attack's cost %s, "
		"the hand to hand attack's cost %s, the range at firing %s, the range at closing in %s", c.hold, c.rush,
		c.rush * tac::kStartFactor, c.view, c.lookAway, c.holdTime, c.join, c.fireCover, c.coverMax, c.range, c.rangeClose,
		c.rangeFire, c.log, CallState(g_meleeCostTried, g_meleeCostOk[0]), CallState(g_meleeCostTried, g_meleeCostOk[1]),
		CallState(g_rangeTried, g_rangeOk[0]), CallState(g_rangeTried, g_rangeOk[1]));
	// version 43: a line of its own, because a log line holds 1,023 characters
	Log("settings: tactics, the hold closed (version 43): bHoldSight %d (fHoldSightTime %.1f s), bHoldThrown %d; the calls: the "
		"grenade attack's cost %s, the grenade attack that flushes a target's cost %s, the move with a grenade attack's cost %s",
		c.holdSight, c.sightTime, c.thrown, CallState(g_thrownCostTried, g_thrownCostOk[0]),
		CallState(g_thrownCostTried, g_thrownCostOk[1]), CallState(g_thrownCostTried, g_thrownCostOk[2]));
	auto fn = [](bool ok) { return !g_groundTried ? "not looked at (bGround is 0)" : ok ? "as read" : "NOT as read (not called)"; };
	Log("settings: tactics, the ground (version 44): bGround %d (fGroundMax %.0f, iGroundSources %d, iGroundRays %d, fGroundHead "
		"%.0f), bPatterns %d (fHopRest %.1f s, fHopMax %.0f, fHopGain %.0f, fSideGain %.0f degrees, fWaitNear %.0f, iDebugPattern "
		"%d); the engine's functions: the view test %s, the terrain's height %s, the cover search %s; a ring point's height: %s",
		c.ground, c.groundMax, c.sources, c.rays, c.head, c.patterns, c.hopRest, c.hopMax, c.hopGain, c.sideGain, c.waitNear,
		c.debugPattern, fn(g_viewOk), fn(g_heightOk), fn(g_coverOk), g_heightOk ? "the terrain function, for a loaded cell with "
		"its land" : "none, the ring is not asked");
	Log("settings: tactics, the shooter's place (version 45): bFlankPlace %d, bFlankShort %d (fShortGun %.0f), bHighGround %d "
		"(fLongGun %.0f, fHighMin %.0f, fHighWalk %.0f), fRoleTime %.0f s, bDebugRoles %d; the calls: %s %s, %s %s; the world "
		"state's setter %s", c.flankPlace, c.flankShort, c.shortGun, c.highGround, c.longGun, c.highMin, c.highWalk, c.roleTime,
		c.debugRoles, kCoverFindName, CallState(g_shootTried, g_coverFindOk), kRoleSiteName, CallState(g_shootTried, g_roleOk),
		!g_shootTried ? "not looked at (its keys are 0)" : g_worldSetOk ? "as read" : "NOT as read (not called)");
	char byKind[64];   // version 46
	if (g_f10TableOk) _snprintf_s(byKind, sizeof(byKind), _TRUNCATE, "has them for %d of %d kinds", f10::DoctrineKinds(g_f10Table),
		g_f10Table.kindCount);
	else strcpy_s(byKind, "is not read yet");
	Log("settings: tactics, by kind (version 46): bByKind %d (the patterns' weights, the roles' chances and the patience from "
		"NVCombat_F10.txt); the table %s", c.byKind, byKind);
	Log("settings: tactics, the hops (version 48): bHops %d (the Hide of a man who hops lasts fHopRest %.1f s and gives its place up; "
		"a Round man hops as Creep beyond %.0f units); the slot of %s %s, the function %s", c.hops, c.hopRest, c.roundReach,
		kHopSlotName, !g_hopTried ? "not written (its key is 0)" : g_hopSlotOk ? "installed" : "NOT written (left alone)",
		!g_hopTried ? "not looked at" : g_hideFnOk ? "as read" : "NOT as read");
	Log("settings: tactics, the hold by sight (version 50): bHoldSeen %d (a man whose gang creeps, goes round or waits is held once "
		"his target, gun drawn, has had a line of sight on him in fHoldSightTime %.1f s), fFlankFar %.0f units", c.holdSeen,
		c.sightTime, c.flankFar);
	if (c.holdSeen && !(c.hold && c.ground && c.patterns))
		Log("note: [Tactics] bHoldSeen needs bPatterns, bGround and bMeleeHold; without them it is off");
	if (c.hops && !hops)
		Log("note: [Tactics] bHops needs bPatterns, bGround and bMeleeHold; without them it is off");
	if (c.flankShort && !c.flankPlace)
		Log("note: [Tactics] bFlankShort needs bFlankPlace; without it the key does nothing");
	if (g_shootTried && shooter && !(g_coverFindOk && g_roleOk && g_worldSetOk && g_viewOk))
		Log("note: [Tactics] bFlankShort and bHighGround give no role: a call or a function of theirs is not as read");
	if (g_shootTried && c.highGround && !g_heightOk)
		Log("note: [Tactics] bHighGround does nothing: the terrain's height function is not as read");
	if ((c.ground && !c.hold) || (c.patterns && !(c.ground && c.hold)))
		Log("note: [Tactics] bGround needs bMeleeHold, and bPatterns needs bGround; without it the key does nothing");
	if (c.hold && c.ground && g_sightHooksDone && !SightCanNote())
		Log("note: [Tactics] bGround: the sight formula's call does not give the plugin its pairs; no unseen places, and a place "
			"he has reached does not end when it is seen%s", c.holdSeen ? "; bHoldSeen holds nobody" : "");
	if ((c.holdSight || c.thrown) && !c.hold)
		Log("note: [Tactics] bHoldSight or bHoldThrown is set, but bMeleeHold is not; they do nothing without it");
	if (c.hold && c.holdSight && g_sightHooksDone && !SightCanNote())
		Log("note: [Tactics] bHoldSight: the sight formula's call does not give the plugin its pairs; the gun's direction alone "
			"decides");
	if ((c.hold || c.range || shooter) && !g_set.f10.on)
		Log("note: [Tactics] is set, but [F10] bOn is not; its rules read F10's record and do nothing");
	if (c.hold && !g_fleeFindOk)
		Log("note: [Tactics] bMeleeHold: the hide place's call in FindCombatLocation is not the plugin's; a held man hides where "
			"the engine sends him");
}

// Version 28: the sight formula's call (A) and the radius of NPC targets (B), each patched only while the code round it
// is as read from the game (engine.h, "NPC sight"); B only with A. Done at load; the radius object's value follows the
// game's setting from the camera frames on (SightApply).
static void InstallSightHooks() {
	LogBytes("the pair's detection (0x8A0D10)", kSightPair);
	LogBytes("the sight formula (0x642ED0)", kSightFormula);
	LogBytes("the formula's call (0x8A1529)", kSightCallFrom);
	LogBytes("the radius of NPC targets (0x8E4770)", kSightRadiusAt);
	LogBytes("a float setting's value address (0x403E20)", kSettingValuePtr);
	g_sightFrameOk = BytesAsRead(kSightPair, kSightPairBytes, sizeof(kSightPairBytes), 0);
	if (!BytesAsRead(kSightCallFrom, kSightCallBytes, sizeof(kSightCallBytes), kSiteSightFormula))
		Log("sight: the code round 0x%08X is NOT as read from the game; the formula's call is not patched", kSiteSightFormula);
	else g_sightHookOk = Chain("the sight formula's call", kSiteSightFormula, kSightFormula,
		reinterpret_cast<void*>(&SightHook), g_nextSight);
	Log("sight: the formula's call %s; the looker and the target %s", g_sightHookOk ? "installed" :
		"FAILED ([Sight] does nothing)", g_sightFrameOk ? "are read from its caller's frame" :
		"are NOT read (0x8A0D10 does not start as read): the log names nobody and keeps one row in iLogEvery, and with "
		"bPlayerLooks 0 nothing is scaled");
	if (g_sightHookOk) {
		bool asRead = BytesAsRead(kSightRadiusAt, kSightRadiusBytes, sizeof(kSightRadiusBytes), kSiteSightRadiusGet) &&
			CallTarget(kSiteSightRadiusGet) == kSettingValuePtr;
		UInt8* imm = reinterpret_cast<UInt8*>(kSightRadiusAt + 1);
		DWORD old;
		if (!asRead)
			Log("sight: the code at 0x%08X is NOT as read from the game; the radius of NPC targets stays the game's",
				kSightRadiusAt);
		else if (!VirtualProtect(imm, 4, PAGE_EXECUTE_READWRITE, &old))
			Log("sight: cannot change the page protection at 0x%08X; the radius of NPC targets stays the game's", kSightRadiusAt);
		else {
			g_sightRadius.vtbl = At<UInt32>(kGS_SneakMaxDistance);
			g_sightRadius.value = Setting(kGS_SneakMaxDistance);
			g_sightRadius.name = At<UInt32>(kGS_SneakMaxDistance + kIniName);
			At<UInt32>(kSightRadiusAt + 1) = reinterpret_cast<UInt32>(&g_sightRadius);
			VirtualProtect(imm, 4, old, &old);
			FlushInstructionCache(GetCurrentProcess(), imm, 4);
			g_sightRadiusOk = true;
		}
	}
	Log("sight: the radius of NPC targets %s", g_sightRadiusOk ? "reads the plugin's setting object (the game's value until "
		"[Sight] bOn)" : "is NOT patched");
	g_sightHooksDone = true;
	SightApply();
	if (SightNotesWanted() && !SightCanNote())   // version 43: the settings' lines came before these hooks
		Log("note: [Tactics] bHoldSight: the sight formula's call does not give the plugin its pairs; the gun's direction alone "
			"decides");
}

static bool SiteIsOurs(UInt32 site, void* hook) {
	return At<UInt8>(site) == 0xE8 && CallTarget(site) == reinterpret_cast<UInt32>(hook);
}

// After all plugins have loaded and the game's start is over: who owns the three sites, and the setting.
static void CheckSquadAgain() {
	struct { const char* name; UInt32 site; void* hook; bool* ok; } sites[] = {
		{ "the group's strategy update", kSiteGroupUpdateStrategy, reinterpret_cast<void*>(&GroupUpdateHook), &g_squadUpdateOk },
		{ "the highest detection level in Flank's start test", kSiteFlankMaxDetection,
			reinterpret_cast<void*>(&FlankMaxHook), &g_squadFlankOk },
		{ "the highest detection level in Ambush's start test", kSiteAmbushMaxDetection,
			reinterpret_cast<void*>(&AmbushMaxHook), &g_squadAmbushOk },
		{ "the ratio gate", kSiteRatioGate, reinterpret_cast<void*>(&RatioGateHook), &g_weighOk },   // version 25
		{ "the flight place in FindCombatLocation", kSiteFleePlaceFind, reinterpret_cast<void*>(&FleeFindHook),
			&g_fleeFindOk },                                                                        // version 26
		{ "the flight place in the direct flee", kSiteFleePlaceDirect, reinterpret_cast<void*>(&FleeDirectHook),
			&g_fleeDirectOk },
		{ kRatioTestNames[0], kRatioTestSite[0], kRatioTestHooks[0], &g_ratioTestOk[0] },             // version 30
		{ kRatioTestNames[1], kRatioTestSite[1], kRatioTestHooks[1], &g_ratioTestOk[1] },
		{ kRatioTestNames[2], kRatioTestSite[2], kRatioTestHooks[2], &g_ratioTestOk[2] },
		{ kCostNames[0], kCostSite[0], kCostHooks[0], &g_costOk[0] },                                 // version 33
		{ kCostNames[1], kCostSite[1], kCostHooks[1], &g_costOk[1] },
		{ kMeleeCostNames[0], kMeleeCostSite[0], kMeleeCostHooks[0], &g_meleeCostOk[0] },             // version 42
		{ kMeleeCostNames[1], kMeleeCostSite[1], kMeleeCostHooks[1], &g_meleeCostOk[1] },
		{ kThrownCostNames[0], kThrownCostSite[0], kThrownCostHooks[0], &g_thrownCostOk[0] },         // version 43
		{ kThrownCostNames[1], kThrownCostSite[1], kThrownCostHooks[1], &g_thrownCostOk[1] },
		{ kThrownCostNames[2], kThrownCostSite[2], kThrownCostHooks[2], &g_thrownCostOk[2] },
		{ kRangeNames[0], kRangeSite[0], kRangeHooks[0], &g_rangeOk[0] },
		{ kRangeNames[1], kRangeSite[1], kRangeHooks[1], &g_rangeOk[1] },
		{ kCoverFindName, kSiteCoverFind, reinterpret_cast<void*>(&CoverFindHook), &g_coverFindOk },  // version 45
		{ kRoleSiteName, kSiteRole, reinterpret_cast<void*>(&RoleHook), &g_roleOk },
	};
	int ours = 0, wanted = 0;
	for (auto& s : sites) {
		if (!*s.ok) continue;
		wanted++;
		if (SiteIsOurs(s.site, s.hook)) { ours++; continue; }
		*s.ok = false;
		LogSiteOwner(s.name, s.site, s.hook);
	}
	Log("after all plugins loaded: %d of %d squad calls still point at NVCombat", ours, wanted);
	if (g_squadOrderOk) {
		if (At<UInt32>(kVtblStrategyAdvance) == reinterpret_cast<UInt32>(&AdvanceCanStartHook))
			Log("after all plugins loaded: Advance's start test still points at NVCombat");
		else {
			// another plugin stands in front now; if it chains, the plugin's test still runs behind it
			LogVtableOwner("Advance's start test", kVtblStrategyAdvance, 0, kStrategyAdvanceCanStart,
				reinterpret_cast<void*>(&AdvanceCanStartHook));
			Log("after all plugins loaded: Advance's start test is NOT as NVCombat left it");
		}
	}
	if (g_squadGoesOnOk) {
		if (At<UInt32>(kVtblStrategyAdvance + kVirtStrategyGoesOn) == reinterpret_cast<UInt32>(&AdvanceGoesOnHook))
			Log("after all plugins loaded: Advance's go-on test still points at NVCombat");
		else {
			LogVtableOwner("Advance's go-on test", kVtblStrategyAdvance, kVirtStrategyGoesOn, kStrategyAdvanceGoesOn,
				reinterpret_cast<void*>(&AdvanceGoesOnHook));
			Log("after all plugins loaded: Advance's go-on test is NOT as NVCombat left it");
		}
	}
	if (g_hopSlotOk) {   // version 48
		if (At<UInt32>(kSlotHideExecute) == reinterpret_cast<UInt32>(&HideExecuteHook))
			Log("after all plugins loaded: the Hide action's execute function still points at NVCombat");
		else {
			// another plugin stands in front now; if it chains, the plugin's handler still runs behind it
			LogVtableOwner(kHopSlotName, kSlotHideExecute, 0, kHideExecute, reinterpret_cast<void*>(&HideExecuteHook));
			Log("after all plugins loaded: the Hide action's execute function is NOT as NVCombat left it");
		}
	}
	g_squadIniOk = SquadIniIsThere();
	if (g_squadIniOk) {
		g_squadIniFound = At<UInt8>(kIniNoGroupStrategies + kIniValue);
		Log("squad: the engine's setting bDisableCombatGroupStrategies is %d after the game's start (0: the engine "
			"picks group strategies)", g_squadIniFound);
	} else Log("squad: no setting named bDisableCombatGroupStrategies:Combat at 0x%08X; [Squad] bEnable does nothing",
		kIniNoGroupStrategies);
	// version 24: the thresholds the engine's ratio test reads (engine.h, "The strength ratio and the planner's
	// goal"), beside the five settings they are filled from
	{
		float table[kConfidenceLevels], set[kConfidenceLevels];
		for (int k = 0; k < kConfidenceLevels; k++) {
			table[k] = At<float>(kConfidenceTable + 4 * k);
			set[k] = Setting(kGS_Confidence[k]);
		}
		Log("squad: the ratio test's thresholds (0x011C52A8; cowardly, cautious, average, brave, foolhardy): %g %g %g %g "
			"%g; the settings fConfidence*: %g %g %g %g %g%s", table[0], table[1], table[2], table[3], table[4], set[0],
			set[1], set[2], set[3], set[4], memcmp(table, set, sizeof(table)) ? " (they differ: the test reads the table)" : "");
	}
	g_squadReady = true;
	SquadApply("after the game's start");
}

// Version 28: after all plugins have loaded and the game's start is over: who owns the formula's call and the radius's
// address bytes, and whether the setting the radius copies is fSneakMaxDistance. Until this check the radius object
// holds the game's value.
static void CheckSightAgain() {
	if (g_sightHookOk && !SiteIsOurs(kSiteSightFormula, reinterpret_cast<void*>(&SightHook))) {
		g_sightHookOk = false;
		LogSiteOwner("the sight formula's call", kSiteSightFormula, reinterpret_cast<void*>(&SightHook));
	}
	if (g_sightRadiusOk && At<UInt32>(kSightRadiusAt + 1) != reinterpret_cast<UInt32>(&g_sightRadius)) {
		g_sightRadiusOk = false;
		Log("sight: the radius's address bytes at 0x%08X now name 0x%08X, not the plugin's object", kSightRadiusAt + 1,
			At<UInt32>(kSightRadiusAt + 1));
	}
	const char* name = At<const char*>(kGS_SneakMaxDistance + kIniName);
	g_sightNameOk = name && !IsBadReadPtr(name, sizeof(kGS_SneakMaxDistanceName)) && strcmp(name, kGS_SneakMaxDistanceName) == 0;
	Log("after all plugins loaded: the sight formula's call %s; the radius %s; the setting at 0x%08X %s (%g)",
		g_sightHookOk ? "still points at NVCombat" : "is NOT the plugin's ([Sight] does nothing)",
		g_sightRadiusOk ? "reads the plugin's object" : "is the game's", kGS_SneakMaxDistance,
		g_sightNameOk ? "is fSneakMaxDistance" : "is NOT named fSneakMaxDistance: the radius stays the game's",
		Setting(kGS_SneakMaxDistance));
	SightApply();
}

// Version 31: the entry of the rumble function becomes a jump to RumbleHook, only while its nine bytes are as read from
// the game (engine.h, "Rumble"). The 13 call places are checked first: one that is not a call of 0xA255B0 is a note, and
// its calls count as other. Main thread (the settings' read).
static void RumbleInstall() {
	g_rumbleTried = true;
	LogBytes("the rumble function (0xA255B0)", kRumbleFn);
	int places = 0;
	for (int i = 0; i < rumble::kCalls; i++) {
		const UInt32 site = rumble::kCallSites[i];
		g_rumblePlaceOk[i] = At<UInt8>(site) == 0xE8 && CallTarget(site) == kRumbleFn;
		if (g_rumblePlaceOk[i]) { places++; continue; }
		const UInt8* b = reinterpret_cast<const UInt8*>(site);
		Log("rumble: the call place 0x%08X (%s) is NOT a call of 0x%08X (%02X %02X %02X %02X %02X); its calls count as other",
			site, rumble::NameOf(rumble::kCallKinds[i]), kRumbleFn, b[0], b[1], b[2], b[3], b[4]);
	}
	UInt8* code = reinterpret_cast<UInt8*>(kRumbleFn);
	if (!BytesAsRead(kRumbleFn, kRumbleEntryBytes, sizeof(kRumbleEntryBytes), 0)) {
		Log("[Rumble] does nothing: the rumble function at 0x%08X does not start as read from the game (%02X %02X %02X %02X "
			"%02X %02X %02X %02X %02X); NOT patched", kRumbleFn, code[0], code[1], code[2], code[3], code[4], code[5], code[6],
			code[7], code[8]);
		return;
	}
	DWORD old;
	if (!VirtualProtect(code, kRumblePatchSize, PAGE_EXECUTE_READWRITE, &old)) {
		Log("[Rumble] does nothing: cannot change the page protection at 0x%08X; NOT patched", kRumbleFn);
		return;
	}
	g_rumbleOriginal = reinterpret_cast<UInt32>(&RumbleOriginal);
	code[0] = 0xE9;
	At<int>(kRumbleFn + 1) = int(reinterpret_cast<UInt32>(&RumbleHook) - (kRumbleFn + 5));
	code[5] = 0x90;
	VirtualProtect(code, kRumblePatchSize, old, &old);
	FlushInstructionCache(GetCurrentProcess(), code, kRumblePatchSize);
	g_rumbleHookOk = true;
	Log("[Rumble] installed: the entry of 0x%08X jumps to NVCombat; %d of the %d call places as read", kRumbleFn, places,
		rumble::kCalls);
}

static bool RumbleEntryIsOurs() {
	return At<UInt8>(kRumbleFn) == 0xE9 && CallTarget(kRumbleFn) == reinterpret_cast<UInt32>(&RumbleHook);
}

// Whether the hook does more than pass on. `mayInstall`: the settings were read, and with bOn or bLog the entry is
// patched now if it is not yet (a failed try is tried again at the next read of a changed file). Main thread.
static void RumbleApply(bool mayInstall) {
	const rumble::Cfg& c = g_set.rumble;
	const bool wanted = c.on || c.log;
	if (mayInstall && wanted && !g_rumbleHookOk && !g_disabled) RumbleInstall();
	else if (wanted && g_rumbleTried && !g_rumbleHookOk)
		Log("note: [Rumble] is set, but the rumble function's entry is not the plugin's; [Rumble] does nothing");
	InterlockedExchange(&g_rumbleActive, g_rumbleHookOk && !g_disabled && wanted ? 1 : 0);
}

// After all plugins have loaded: whether the entry still jumps to the plugin. Nothing to check while it was not patched.
static void CheckRumbleAgain() {
	if (!g_rumbleHookOk) return;
	if (RumbleEntryIsOurs()) Log("after all plugins loaded: the rumble function's entry still jumps to NVCombat");
	else {
		g_rumbleHookOk = false;
		LogBytes("the rumble function (0xA255B0)", kRumbleFn);
		Log("after all plugins loaded: the rumble function's entry is NOT the plugin's; [Rumble] does nothing");
	}
	RumbleApply(false);
}

// The exit line: the calls by kind, each as passed, scaled and dropped.
static void LogRumbleCounts() {
	char text[640];
	size_t used = 0;
	text[0] = 0;
	LONG total = 0;
	for (int k = 0; k < rumble::kKinds; k++) {
		LONG p = g_rumbleCounts[k][rumble::kPassed], s = g_rumbleCounts[k][rumble::kScaled],
			d = g_rumbleCounts[k][rumble::kDropped];
		total += p + s + d;
		int n = _snprintf_s(text + used, sizeof(text) - used, _TRUNCATE, "%s%s %ld %ld %ld", k ? ", " : "", rumble::NameOf(k), p,
			s, d);
		if (n > 0) used += size_t(n);
	}
	// version 32: the deaths, whose own calls do not pass the hook and are not in the counts by kind
	const LONG sent = g_deathSent, notSent = g_deathNotSent;
	if (!total && !sent && !notSent) return;
	LONG lines = g_rumbleLines;
	Log("rumble: %ld calls (by kind: passed, scaled, dropped): %s; %ld of them without a line (bLog's cap %d); death: %ld "
		"sent, %ld not sent", total, text, lines > rumble::kLogLines ? lines - rumble::kLogLines : 0, rumble::kLogLines, sent,
		notSent);
}

static void InstallMoveHooks() {
	LogBytes("walk speed formula", kWalkFormula);
	LogBytes("run speed formula", kRunFormula);
	LogBytes("Actor::CalculateWalkSpeed", 0x00885A50);
	LogBytes("Actor::CalculateRunSpeed", 0x00885BF0);
	LogBytes("Actor::GetWalkSpeed", kGetWalkSpeed);
	LogBytes("Actor::GetRunSpeed", kGetRunSpeed);
	LogBytes("Actor::PickAnimations", kPickAnimations);
	LogBytes("AnimData::SetMovementSpeedMult", kSetMovementSpeedMult);
	LogBytes("Actor::Move", kActorMove);
	LogBytes("actor value read, cut to its range (0x66EF50)", kGetActorValueCut);

	bool okWalk = Chain("walk formula in CalculateWalkSpeed", kSiteWalkFormula, kWalkFormula,
		reinterpret_cast<void*>(&WalkFormulaHook), g_nextWalkFormula);
	bool okRun = Chain("run formula in CalculateRunSpeed", kSiteRunFormula, kRunFormula,
		reinterpret_cast<void*>(&RunFormulaHook), g_nextRunFormula);
	int picks = 0, reads = 0;
	for (int i = 0; i < kPickCount; i++) {
		char name[48];
		_snprintf_s(name, sizeof(name), _TRUNCATE, "PickAnimations call, bit %d", i);
		if (Chain(name, kPickSites[i], kPickAnimations, reinterpret_cast<void*>(kPickHooks[i]), g_nextPick[i])) picks++;
	}
	for (int i = 0; i < kSpeedReadCount; i++) {
		char name[48];
		_snprintf_s(name, sizeof(name), _TRUNCATE, "%s speed read %d in PickAnimations", kSpeedReadIsRun[i] ? "run" : "walk", i);
		if (Chain(name, kSpeedReadSites[i], kSpeedReadIsRun[i] ? kGetRunSpeed : kGetWalkSpeed,
			reinterpret_cast<void*>(kSpeedHooks[i]), g_nextSpeed[i])) reads++;
	}
	Log("movement hooks: walk formula %s, run formula %s, %d of %d PickAnimations calls, %d of %d speed reads",
		okWalk ? "installed" : "FAILED", okRun ? "installed" : "FAILED", picks, kPickCount, reads, kSpeedReadCount);
	LogMoverOwner("at load");
	LogMoveWatchSites();
	LogSpeedSettings("at load, the exe's own values");
}

// Version 37: the guard at Set3D (set3d_guard.h). The site is patched whatever bSet3DGuard is, so that the key can be
// changed while the game runs; with 0 the hook passes every call on.
static void InstallSet3DGuard() {
	guard::g_guard.log = GuardLine;
	g_set3dGuardTried = true;
	UInt32 next = 0;
	g_set3dGuardPatched = Chain("Set3D's store of the reference in its root node", guard::kSite, guard::kSetFadeRef,
		reinterpret_cast<void*>(&Set3DGuardHook), next);
	guard::g_guard.next = next;   // set before the site's bytes could run: Chain writes them, nothing runs Set3D yet
	Log("set3d guard: %s; bSet3DGuard %d, iSet3DGuardLog %d", g_set3dGuardPatched ? (guard::g_guard.on ?
		"installed, a plain node is skipped" : "installed, every call goes on to the old target (bSet3DGuard 0)") :
		"NOT installed, Set3D stores into any node as in version 36", guard::g_guard.on, guard::g_guard.logMax);
}
// At kMessage_PostLoadGame and at the exit messages: the count, when it has changed
static void Set3DGuardCount() {
	char line[128];
	if (guard::CountLine(line, sizeof(line))) Log("%s", line);
}

static void InstallHooks() {
	// what the functions used by address look like in this process (the exe's code is encrypted on disk)
	LogBytes("BSSceneGraph::SetCameraFOV", kSetCameraFOV);
	LogBytes("NiAVObject::SetLocalRotate", kSetLocalRotate);
	LogBytes("Actor::IsWeaponDrawn", kIsWeaponDrawn);
	LogBytes("player vtable +0x214 GetSitSleepState", At<UInt32>(kVtblPlayer + kVirtSitSleepState));
	LogBytes("process vtable +0x148 GetWeaponInfo", At<UInt32>(kVtblHighProcess + kVirtGetWeaponInfo));
	LogBytes("process vtable +0x404 GetIsAiming", At<UInt32>(kVtblHighProcess + kVirtGetIsAiming));
	LogBytes("process vtable +0x454 IsWeaponOut", At<UInt32>(kVtblHighProcess + kVirtIsWeaponOut));
	LogSiteOwner("camera position, not patched", kSiteTranslate, nullptr);
	LogSiteOwner("viewmodel FOV, not patched", kSiteViewmodelFov, nullptr);

	bool okFov = Chain("world FOV in UpdateCamera", kSiteWorldFov, kSetCameraFOV, reinterpret_cast<void*>(&FovHookA),
		g_nextFovA);
	bool okRot = Chain("camera rotation in UpdateCamera", kSiteRotate, kSetLocalRotate,
		reinterpret_cast<void*>(&RotateHook), g_nextRotate);
	int other = 0;
	for (int i = 0; i < kOtherFovCount; i++) {
		char name[48];
		_snprintf_s(name, sizeof(name), _TRUNCATE, "SetCameraFOV call, bit %d", i);
		if (Chain(name, kOtherFovSites[i], kSetCameraFOV, reinterpret_cast<void*>(kOtherFovHooks[i]), g_nextOther[i]))
			other++;
	}
	Log("hooks: world FOV %s, camera rotation %s, %d of %d other SetCameraFOV calls", okFov ? "installed" : "FAILED",
		okRot ? "installed" : "FAILED", other, kOtherFovCount);
	InstallMoveHooks();
	InstallSquadHooks();
	InstallSightHooks();
	InstallSet3DGuard();   // version 37
}

static void LogOwnersAgain() {
	LogSiteOwner("world FOV in UpdateCamera", kSiteWorldFov, reinterpret_cast<void*>(&FovHookA));
	LogSiteOwner("camera rotation in UpdateCamera", kSiteRotate, reinterpret_cast<void*>(&RotateHook));
	LogSiteOwner("camera position", kSiteTranslate, nullptr);
	int ours = 0;
	for (int i = 0; i < kOtherFovCount; i++)
		if (At<UInt8>(kOtherFovSites[i]) == 0xE8 && CallTarget(kOtherFovSites[i]) == reinterpret_cast<UInt32>(kOtherFovHooks[i]))
			ours++;
		else LogSiteOwner("SetCameraFOV call", kOtherFovSites[i], reinterpret_cast<void*>(kOtherFovHooks[i]));
	Log("after all plugins loaded: %d of %d other SetCameraFOV calls still point at NVCombat", ours, kOtherFovCount);

	LogSiteOwner("walk formula in CalculateWalkSpeed", kSiteWalkFormula, reinterpret_cast<void*>(&WalkFormulaHook));
	LogSiteOwner("run formula in CalculateRunSpeed", kSiteRunFormula, reinterpret_cast<void*>(&RunFormulaHook));
	int picks = 0, reads = 0;
	for (int i = 0; i < kPickCount; i++)
		if (At<UInt8>(kPickSites[i]) == 0xE8 && CallTarget(kPickSites[i]) == reinterpret_cast<UInt32>(kPickHooks[i])) picks++;
		else LogSiteOwner("PickAnimations call", kPickSites[i], reinterpret_cast<void*>(kPickHooks[i]));
	for (int i = 0; i < kSpeedReadCount; i++)
		if (At<UInt8>(kSpeedReadSites[i]) == 0xE8 && CallTarget(kSpeedReadSites[i]) == reinterpret_cast<UInt32>(kSpeedHooks[i]))
			reads++;
		else LogSiteOwner("speed read in PickAnimations", kSpeedReadSites[i], reinterpret_cast<void*>(kSpeedHooks[i]));
	Log("after all plugins loaded: %d of %d PickAnimations calls and %d of %d speed reads still point at NVCombat", picks,
		kPickCount, reads, kSpeedReadCount);
	LogMoveWatchSites();
}

// ---- version 30: F10's table and StartCombat's execute, after all plugins have loaded (engine.h, "F10")
// A plugin's load index by its file name, from the DataHandler's list of loaded plugins; -1 when it is not loaded.
static int ModIndexOf(const char* name, void*) {
	char* dh = At<char*>(kDataHandlerPtr);
	if (!dh) return -1;
	UInt32 count = At<UInt32>(dh, kDhModCount);
	for (UInt32 i = 0; i < count && i < 255; i++) {
		char* mod = At<char*>(dh, kDhMods + 4 * i);
		if (mod && !_stricmp(mod + kModName, name)) return At<UInt8>(mod, kModIndex);
	}
	return -1;
}
static UInt32 LoadedMods() {
	__try {
		char* dh = At<char*>(kDataHandlerPtr);
		return dh ? At<UInt32>(dh, kDhModCount) : 0;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { return 0; }
}
static bool ParseF10(char* text, size_t len) {
	__try { return f10::ParseTable(text, len, ModIndexOf, nullptr, g_f10Table); }
	__except (EXCEPTION_EXECUTE_HANDLER) {
		Log("f10: FAULT 0x%08X while the table was read", GetExceptionCode());
		return false;
	}
}
// Reads Data\NVSE\Plugins\NVCombat_F10.txt (written by tools/f10_table.py) once the DataHandler lists the loaded
// plugins: at DeferredInit, else after the next load. The table is filled before g_f10TableOk is set and never changed
// after it, so the AI's threads read it without the lock.
static void LoadF10Table(const char* when) {
	if (g_f10TableOk || g_f10TableTried) return;
	UInt32 mods = LoadedMods();
	if (!mods || mods > 255) {
		Log("f10 (%s): the DataHandler lists %u loaded plugins; the table is read after the next load", when, mods);
		return;
	}
	g_f10TableTried = true;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sData\\NVSE\\Plugins\\NVCombat_F10.txt", g_dir);
	FILE* file = _fsopen(path, "rb", _SH_DENYNO);
	if (!file) {
		Log("f10 (%s): no table at %s; F10 judges no one", when, path);
		return;
	}
	fseek(file, 0, SEEK_END);
	long size = ftell(file);
	fseek(file, 0, SEEK_SET);
	char* text = size > 0 && size < (16 << 20) ? static_cast<char*>(malloc(size_t(size) + 1)) : nullptr;
	size_t len = text ? fread(text, 1, size_t(size), file) : 0;
	fclose(file);
	bool ok = len > 0 && ParseF10(text, len);
	free(text);
	const f10::Table& t = g_f10Table;
	int types = 0;
	for (int k : t.creatureType) types += k >= 0 ? 1 : 0;
	Log("f10 (%s): the table %s (%ld bytes) %s: %d kinds, %d bases, %d classes, %d creature types for %u loaded plugins; %d "
		"lines, %d not understood, %d of plugins that are not loaded, %d with a kind the table does not have; the "
		"fallbacks %s and %s", when, path, size, ok ? "is read" : "holds no kind; F10 judges no one", t.kindCount,
		t.baseCount, t.classCount, types, mods, t.lines, t.badLines, t.unknownPlugin, t.unknownKind,
		t.npcDefault >= 0 ? t.kinds[t.npcDefault].name : "none", t.creatureDefault >= 0 ? t.kinds[t.creatureDefault].name : "none");
	Log("f10: %d of the %d kinds have the seven values of by kind (version 46)", f10::DoctrineKinds(t), t.kindCount);
	if (t.badLines) Log("f10: the first line not understood: %s", t.firstBad);
	if (t.unknownPlugin) Log("f10: the first plugin that is not loaded: %s", t.firstUnknownPlugin);
	g_f10TableOk = ok;
	GiveWayResolve("the table was read");   // version 39
}

// Version 39: [F10] sGiveWayKinds as kind indexes of the table. A name the table does not have is logged at each read of the
// settings or the table; with bNoGiveWay on, the kinds found are logged too.
static void GiveWayResolve(const char* when) {
	bool kinds[f10::kMaxKinds];
	memset(kinds, 0, sizeof(kinds));
	if (!g_f10TableOk) { memcpy(g_giveWay, kinds, sizeof(kinds)); return; }
	char list[cfg::kGiveWayText], found[256] = "", missing[256] = "";
	strcpy_s(list, g_set.f10.giveWayKinds);
	int names = 0, known = 0, unknown = 0, extra = 0;
	char* next = nullptr;
	for (char* name = strtok_s(list, ",", &next); name; name = strtok_s(nullptr, ",", &next)) {
		while (*name == ' ' || *name == '\t') name++;
		char* end = name + strlen(name);
		while (end > name && (end[-1] == ' ' || end[-1] == '\t')) *--end = 0;
		if (!*name) continue;
		if (++names > cfg::kGiveWayKindsMax) { extra++; continue; }
		int k = f10::KindIndex(g_f10Table, name);
		char* to = k >= 0 ? found : missing;
		size_t used = strlen(to);
		_snprintf_s(to + used, 256 - used, _TRUNCATE, "%s%s", used ? ", " : "", name);
		if (k >= 0) { kinds[k] = true; known++; }
		else unknown++;
	}
	memcpy(g_giveWay, kinds, sizeof(kinds));
	if (unknown || extra || g_set.f10.noGiveWay)
		Log("f10 (%s): sGiveWayKinds: %d kinds still give way on the odds (%s)%s%s%s", when, known, known ? found : "none",
			unknown ? "; not kinds of the table: " : "", missing, extra ? "; more than 16 names: the rest is not read" : "");
}

// StartCombat's execute in xNVSE's command table (the game runs script commands through xNVSE's copy): replaced by the
// plugin's, chained to what was there. Only while the entry is the command the design names and holds code.
static void ChainStartCombat() {
	g_startCombatTried = true;
	const char* failed = nullptr;
	char* info = g_cmdTable && g_cmdTable->GetByOpcode ? static_cast<char*>(g_cmdTable->GetByOpcode(kOpStartCombat)) : nullptr;
	const char* name = info && !IsBadReadPtr(info, kCmdExecute + 4) ? At<const char*>(info, 0) : nullptr;
	UInt32 target = 0;
	if (!g_cmdTable) failed = "xNVSE's command table is not available";
	else if (!name) failed = "xNVSE's table has no command with opcode 0x1016";
	else if (IsBadReadPtr(name, 12) || _stricmp(name, "StartCombat") != 0) failed = "the command with opcode 0x1016 is not named StartCombat";
	else if (!IsCode(target = At<UInt32>(info, kCmdExecute))) failed = "its execute is not code";
	DWORD old = 0;
	UInt32* entry = info ? &At<UInt32>(info, kCmdExecute) : nullptr;
	if (!failed && !VirtualProtect(entry, 4, PAGE_READWRITE, &old)) failed = "the page protection cannot be changed";
	if (failed) {
		Log("script fight: StartCombat's execute is NOT replaced (%s); [Squad] bScriptFight does nothing", failed);
		return;
	}
	g_nextStartCombat = reinterpret_cast<CmdExecute_t>(target);
	*entry = reinterpret_cast<UInt32>(&StartCombatHook);
	VirtualProtect(entry, 4, old, &old);
	g_startCombatEntry = entry;
	g_startCombatOk = true;
	char mod[MAX_PATH];
	Log("script fight: StartCombat's execute in xNVSE's table (entry 0x%08X) was 0x%08X (%s); replaced, chained to it",
		reinterpret_cast<UInt32>(entry), target, target == kStartCombatExecute ? "the game's" : InGameCode(target) ?
		"the game, but not the function the design names" : ModuleOf(target, mod, sizeof(mod)));
}
// After a load: the entry may have moved (xNVSE's table grew) or another plugin may stand there now.
static void CheckStartCombatAgain() {
	if (!g_startCombatOk) return;
	char* info = g_cmdTable ? static_cast<char*>(g_cmdTable->GetByOpcode(kOpStartCombat)) : nullptr;
	UInt32* entry = info ? &At<UInt32>(info, kCmdExecute) : nullptr;
	if (entry && entry == g_startCombatEntry && *entry == reinterpret_cast<UInt32>(&StartCombatHook)) return;
	g_startCombatOk = false;
	Log("script fight: StartCombat's execute is NOT as NVCombat left it (the entry was 0x%08X, is 0x%08X and holds 0x%08X); "
		"[Squad] bScriptFight may do nothing", reinterpret_cast<UInt32>(g_startCombatEntry), reinterpret_cast<UInt32>(entry),
		entry ? *entry : 0);
}

// ---- version 34: F7, rivals (docs/feature-plan.md, F7, "The design"; rival_math.h; engine.h, "Rivals")
// Reads are native. Changes go as console lines (RunScriptLine2 with the calling reference) and through two functions
// compiled at DeferredInit (the spawn and the count). Everything here runs on the main thread, from message 20 and from
// xNVSE's save, load and new-game callbacks; the squad lock is taken only to copy the candidates in and the last-stand
// list out, and no line or function is run while it is held. References are looked up by ID at every tick.
static NVSEConsoleInterface* g_console = nullptr;
static NVSEScriptInterface* g_script = nullptr;
static NVSESerializationInterface* g_ser = nullptr;
static UInt32 g_pluginHandle = 0;
static void* g_spawnFn = nullptr;            // the spawn function (a base, three whole-number offsets from the player)
static void* g_countFn = nullptr;            // the count function (a radius)
static bool g_lookupPlayerOk = false, g_rivalSetupDone = false;
static rival::Store g_rivals;                // saved in the co-save (record NVRV)
static rival::Trail g_trail;                 // not saved
static rival::PartyRun g_runs[rival::kSlots];
// What is checked a tick after an action, per slot; and where his name was last set (a new address sets it again)
struct RivalChecks {
	bool spawn;
	float want[rival::kPartyMax][3];
	bool engage[rival::kPartyMax];
	bool weapon;
	UInt32 weaponId;
	char* nameAt;
	double waitLogAt;
	bool targetLogged;   // version 39: his combat target at the first tick with a controller is logged
};
static RivalChecks g_checks[rival::kSlots];
// Disable does not set the disabled bit at once: Cmd_Disable (0x5C45E0) puts the reference on the engine's disable
// list (0x11CAC98, through 0x5AA500), and the main update (0x86E650, the call at 0x86EE6A) empties that list each
// frame (0x5AA720 -> 0x574400). So the bit is read at the ticks after the line. A reference sent Disable is kept here
// until then; not saved (the engine saves its own list).
struct RivalSent { UInt32 id; unsigned tick; float dist; bool list; };   // list: version 49, by the engine's list
static RivalSent g_putSent[rival::kSlots + rival::kLeftovers];
static unsigned g_rivalTickNo = 0;           // RivalSecond's count
const unsigned kPutTicks = 3;                // the bit still not set this many ticks after Disable: the put-away failed
static double g_rivalTickAt = -1e9;
// version 49: the holds of the originals with an enable parent and the parents of the rivals' worldspaces, per slot, not saved
static rival::Hold g_hold[rival::kSlots];
static rival::Parents g_parents[rival::kSlots];
static volatile LONG g_listPuts = 0, g_listBacks = 0, g_listFaults = 0;
static void RivalHoldClear() {
	memset(g_hold, 0, sizeof(g_hold));
	memset(g_parents, 0, sizeof(g_parents));
}
static bool g_rivalLoaded = false;           // a save or a new game runs (from PostLoadGame or NewGame to the next load or exit)
static int g_lastDebugMake = 0;
static bool g_debugSeen = false;
static int g_trailLines = 0;
static volatile LONG g_rivalEscapes = 0, g_rivalReturns = 0, g_rivalDeaths = 0, g_rivalAgain = 0, g_rivalLost = 0;
static volatile LONG g_rivalFailed = 0, g_rivalLinesRun = 0;

const char* const kRivalSpawnText =
	"ref rBase\r\nint iX\r\nint iY\r\nint iZ\r\nref rNew\r\n"
	"Begin Function {rBase, iX, iY, iZ}\r\n"
	"set rNew to player.PlaceAtMe rBase 1\r\n"
	"rNew.MoveTo player iX iY iZ\r\n"
	"SetFunctionValue rNew\r\n"
	"End\r\n";
const char* const kRivalCountText =
	"int iRad\r\nint iN\r\nref rA\r\n"
	"Begin Function {iRad}\r\n"
	"set iN to 0\r\n"
	"set rA to GetFirstRef 200 1\r\n"
	"while rA\r\n"
	"  if rA != PlayerRef\r\n"
	"    if rA.GetDead == 0 && rA.GetDisabled == 0 && rA.GetPlayerTeammate == 0\r\n"
	"      if rA.GetDistance PlayerRef < iRad\r\n"
	"        set iN to iN + 1\r\n"
	"      endif\r\n"
	"    endif\r\n"
	"  endif\r\n"
	"  set rA to GetNextRef\r\n"
	"loop\r\n"
	"SetFunctionValue iN\r\n"
	"End\r\n";

static bool RivalLog() { return g_set.rival.log && g_rivalLines < 2000; }

// The game's form map, walked as xNVSE and JIP walk it; null when the ID is not there.
static char* LookupForm(UInt32 id) {
	char* map = At<char*>(kFormMapPtr);
	if (!map || !id) return nullptr;
	UInt32 n = At<UInt32>(map, kFormMapBuckets);
	char** buckets = At<char**>(map, kFormMapArray);
	if (!n || !buckets) return nullptr;
	for (char* e = buckets[id % n]; e; e = At<char*>(e, 0))
		if (At<UInt32>(e, 4) == id) return At<char*>(e, 8);
	return nullptr;
}
// An NPC's reference in memory and not disabled; null otherwise
static char* LookupNpc(UInt32 id) {
	char* a = LookupForm(id);
	if (!a || At<UInt32>(a, 0) != kVtblCharacter) return nullptr;
	return (At<UInt32>(a, kFormFlags) & kFormFlagDisabled) ? nullptr : a;
}
static bool IsDisabled(const char* ref) { return (At<UInt32>(ref, kFormFlags) & kFormFlagDisabled) != 0; }
static bool IsDead(const char* actor) { return At<UInt32>(actor, kActorLifeState) != 0; }
static double GameDays() {
	char* g = LookupForm(kGameDaysPassedId);
	return g ? double(At<float>(g, kGlobalValue)) : -1.0;
}

// One console line with a calling reference. Never while the squad lock is held by this thread (a line can reach
// StartCombat's hook, which takes the lock; the design keeps the two apart).
static bool RivalLine(const char* text, char* ref) {
	if (g_squadLock.OwningThread == reinterpret_cast<HANDLE>(static_cast<ULONG_PTR>(GetCurrentThreadId()))) {
		InterlockedIncrement(&g_rivalFailed);
		Log("rival FAILED: the line \"%s\" was asked for while the squad lock is held; not sent", text);
		return false;
	}
	bool ok = g_console->RunScriptLine2(text, ref, true);
	InterlockedIncrement(&g_rivalLinesRun);
	if (RivalLog()) {
		g_rivalLines++;
		Log("rival line: %08X: %s%s", ref ? At<UInt32>(ref, kFormRefId) : 0, text, ok ? "" : " (the console says it failed)");
	}
	return ok;
}
static void RivalMessage(const char* text) {
	if (g_noticeFnOk)
		reinterpret_cast<QueueUIMessage_t>(kQueueUIMessage)(text, 0, nullptr, nullptr, g_set.rival.messageSeconds, false);
	if (RivalLog()) {
		g_rivalLines++;
		Log("rival message: \"%s\"%s", text, g_noticeFnOk ? "" : " (not shown: the HUD's message function is not as read)");
	}
}
static void RivalText(int key, const rival::Slot& s, double day) {
	if (!g_rivalTable.haveText[key]) return;
	int band = rival::BandIndex(g_rivalTable, s.band);
	char when[32], text[rival::kTextLen + rival::kNameLen * 2];
	rival::WhenText(when, sizeof(when), day - s.awayDay);
	rival::FormatText(text, sizeof(text), g_rivalTable.texts[key], s.name, band >= 0 ? g_rivalTable.bands[band].word : "",
		when);
	RivalMessage(text);
}
static void RivalFail(const char* fmt, ...) {
	InterlockedIncrement(&g_rivalFailed);
	char line[512];
	va_list args;
	va_start(args, fmt);
	_vsnprintf_s(line, sizeof(line), _TRUNCATE, fmt, args);
	va_end(args);
	Log("rival FAILED: %s", line);
}

// The put-aways sent Disable whose bit is not read yet (g_putSent).
static RivalSent* PutSentFind(UInt32 id) {
	for (RivalSent& e : g_putSent)
		if (e.id == id) return &e;
	return nullptr;
}
// Version 49: the engine's disable list may be used: its function starts as read.
static bool DisableListAsRead() { return BytesAsRead(kDisableListAdd, kDisableListAddBytes, sizeof(kDisableListAddBytes), 0); }
// Version 49: originals with an enable parent are put away and held away now.
static bool ListAway() {
	const rival::Cfg& c = g_set.rival;
	return c.parentedAway && c.parented && !g_listOff && DisableListAsRead();
}
// Version 49: puts a reference on the engine's disable list, as Disable does after its check for an enable parent, without a
// fade. False when the call faulted; the third fault turns bParentedAway off for the session.
static bool RivalListAdd(char* ref) {
	const UInt32 id = At<UInt32>(ref, kFormRefId);
	__try { reinterpret_cast<void (__cdecl*)(void*, int)>(kDisableListAdd)(ref, 0); }
	__except (EXCEPTION_EXECUTE_HANDLER) {
		const LONG n = InterlockedIncrement(&g_listFaults);
		Log("RIVAL LIST FAULT %ld in the engine's disable list for %08X: exception 0x%08X", n, id, GetExceptionCode());
		if (n >= 3 && !g_listOff) {
			g_listOff = true;
			Log("[Rival] bParentedAway is OFF after three faults: the original of a man with an enable parent stays in the world, as "
				"in version 48");
		}
		return false;
	}
	InterlockedIncrement(&g_listPuts);
	return true;
}
// Sends Disable to a reference, or puts it on the engine's list (`list`, version 49); its bit is read at a later tick
// (RivalSecond).
static void RivalPutAwaySend(char* ref, float dist, bool list = false) {
	UInt32 id = At<UInt32>(ref, kFormRefId);
	if (!list) RivalLine("Disable", ref);
	else if (!RivalListAdd(ref)) return;
	RivalSent* e = PutSentFind(id);
	if (!e) e = PutSentFind(0);
	if (!e) {                                  // full: the oldest gives way
		e = &g_putSent[0];
		for (RivalSent& x : g_putSent)
			if (x.tick < e->tick) e = &x;
	}
	e->id = id;
	e->tick = g_rivalTickNo;
	e->dist = dist;
	e->list = list;
}
// The disabled bit of a reference being put away is set: one made in the game (ID from 0xFF000000) is marked for delete.
static void RivalPutAwayEnd(char* ref) {
	if ((At<UInt32>(ref, kFormRefId) >> 24) == 0xFF) RivalLine("MarkForDelete", ref);
}

// Version 39 (F7, "Open after 0.38.0", item 2, step 1): "ref (base, "name")" for an actor the engine points at, "none"
// for none; a pointer that is no actor (any more) is told as such, without a fault.
static void ActorText(char* out, size_t size, const char* actor) {
	if (!actor) { _snprintf_s(out, size, _TRUNCATE, "none"); return; }
	__try {
		UInt32 vtbl = At<UInt32>(actor, 0);
		if (vtbl != kVtblCharacter && vtbl != kVtblCreature && vtbl != kVtblPlayer) {
			_snprintf_s(out, size, _TRUNCATE, "not an actor (%p)", static_cast<const void*>(actor));
			return;
		}
		char* base = At<char*>(actor, kRefBaseForm);
		const char* name = base ? At<const char*>(base, kBaseFullName) : nullptr;
		char text[48] = "";
		if (name) strncpy_s(text, name, _TRUNCATE);
		_snprintf_s(out, size, _TRUNCATE, "%08X (base %08X, \"%s\")%s", At<UInt32>(actor, kFormRefId), FormIdOf(base), text,
			actor == Player() ? ", the player" : At<UInt8>(actor, kActorTeammate) ? ", a teammate of the player" : "");
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { _snprintf_s(out, size, _TRUNCATE, "not read (%p)", static_cast<const void*>(actor)); }
}
// Version 39: the player's health share for a log line; -1 when it cannot be read.
static float PlayerHealthShare(char* player) {
	__try { return player ? HealthShare(player) : -1.f; }
	__except (EXCEPTION_EXECUTE_HANDLER) { return -1.f; }
}

// A new reference of a base, made at the player and moved to a point, through the spawn function. Null when it failed.
// Version 39 (F7, "Open after 0.38.0", item 1, step 3): a reference the check rejects is disabled and, when it was made in
// the game, marked for delete in the same tick.
static char* RivalSpawn(UInt32 baseId, const float* point, const float* playerPos, const char* who) {
	char* base = LookupForm(baseId);
	if (!base || At<UInt8>(base, kFormType) != kFormTypeNpc) {
		RivalFail("the spawn of %s: the base %08X is not a loaded NPC base", who, baseId);
		return nullptr;
	}
	int dx = int(point[0] - playerPos[0]), dy = int(point[1] - playerPos[1]), dz = int(point[2] - playerPos[2]);
	ScriptElement res;
	memset(&res, 0, sizeof(res));
	bool ok = g_script->CallFunction(g_spawnFn, nullptr, nullptr, &res, 4, base, reinterpret_cast<void*>(INT_PTR(dx)),
		reinterpret_cast<void*>(INT_PTR(dy)), reinterpret_cast<void*>(INT_PTR(dz)));
	char* ref = ok && res.type == 2 ? static_cast<char*>(res.form) : nullptr;
	if (!ref || At<UInt32>(ref, 0) != kVtblCharacter || At<char*>(ref, kRefBaseForm) != base) {
		char removed[128] = "";
		if (ref) {
			// a reference (an actor's vtable, or a form type of a placed reference: 0x3A to 0x3C) is removed; anything else
			// is left alone
			UInt32 vtbl = At<UInt32>(ref, 0);
			UInt8 type = At<UInt8>(ref, kFormType);
			UInt32 id = At<UInt32>(ref, kFormRefId);
			bool isRef = vtbl == kVtblCharacter || vtbl == kVtblCreature || (type >= 0x3A && type <= 0x3C);
			if (isRef) {
				bool made = (id >> 24) == 0xFF;
				RivalLine("Disable", ref);
				if (made) RivalLine("MarkForDelete", ref);
				_snprintf_s(removed, sizeof(removed), _TRUNCATE, "; %08X (its base %08X) is disabled%s", id,
					FormIdOf(At<char*>(ref, kRefBaseForm)), made ? " and marked for delete" : " (a placed reference: not deleted)");
			} else _snprintf_s(removed, sizeof(removed), _TRUNCATE, "; the form (type 0x%02X) is not a reference: left alone", type);
		}
		RivalFail("the spawn of %s (base %08X): the function %s%s", who, baseId, !ok ? "did not run" : res.type != 2 ?
			"gave no form" : !ref ? "gave a null form" : "gave a reference that is not an NPC of that base", removed);
		return nullptr;
	}
	return ref;
}
// The living actors other than the player and his teammates within the radius; -1 when the count did not run.
static int RivalCount(float radius) {
	ScriptElement res;
	memset(&res, 0, sizeof(res));
	bool ok = g_script->CallFunction(g_countFn, nullptr, nullptr, &res, 1, reinterpret_cast<void*>(INT_PTR(int(radius))));
	return ok && res.type == 1 ? int(res.num) : -1;
}

struct PlayerNow {
	char* actor;
	float pos[3], look;
	void* space;
	UInt32 spaceId, world;
	bool exterior, quiet, menu, controls, dialog;
	double t, day;
};
static float DistTo(const PlayerNow& p, char* actor, bool& sameSpace) {
	sameSpace = SpaceOf(actor) == p.space;
	return sameSpace ? Dist3(p.pos, &At<float>(actor, kRefPos)) : 1e9f;
}

// Version 39: also the copy of the slots a rival's escape needs: how many are free, and the out rivals (members 0) under
// iRankMax, who have their own. Version 41: and the originals that stay in the world while their record is away.
static void RivalSetLastStand() {
	UInt32 refs[rival::kSlots], own[rival::kSlots];
	StayCopy stay[rival::kSlots];
	int n = g_set.rival.on ? rival::LastStandRefs(g_rivals, g_set.rival.rankMax, refs, rival::kSlots) : 0;
	int nOwn = 0, free = 0, nStay = 0;
	if (g_set.rival.on) {
		for (const rival::Slot& s : g_rivals.slots) {
			if (s.state == rival::kOut && s.partyCount > 0 && s.returns < g_set.rival.rankMax) own[nOwn++] = s.party[0];
			if (s.state == rival::kAway && rival::Stays(s.put) && s.original) {   // version 41; 49: held, but switched on again
				stay[nStay].ref = s.original;
				strcpy_s(stay[nStay].name, s.name);
				nStay++;
			}
		}
		int lim = g_set.rival.max < rival::kSlots ? g_set.rival.max : rival::kSlots;
		free = lim - rival::ActiveRivals(g_rivals);
		if (free < 0) free = 0;
	}
	EnterCriticalSection(&g_squadLock);
	memcpy(g_lastStand, refs, sizeof(UInt32) * size_t(n));
	g_lastStandCount = n;
	memcpy(g_ownSlot, own, sizeof(UInt32) * size_t(nOwn));
	g_ownSlotCount = nOwn;
	memcpy(g_stay, stay, sizeof(StayCopy) * size_t(nStay));
	g_stayCount = nStay;
	g_freeSlots = free;
	LeaveCriticalSection(&g_squadLock);
}

// A candidate got away (item 4): he becomes a rival, or a rival who got away again.
static void RivalEscaped(const rival::Candidate& c, int why, const PlayerNow& p) {
	const rival::Cfg& cfg = g_set.rival;
	int member = -1;
	int slot = rival::SlotOfMember(g_rivals, c.ref, member);
	if (slot >= 0 && member == 0) {
		rival::Slot& s = g_rivals.slots[slot];
		int dropped = rival::AwayAgain(s, g_rivals, p.day, p.t, cfg);
		s.putNow = c.debugAway;
		g_checks[slot] = RivalChecks();
		InterlockedIncrement(&g_rivalAgain);
		RivalText(rival::kTxtAgain, s, p.day);
		Log("rival: %s (slot %d, rank %d) got away again (%s); due on day %.2f (now %.2f); his escorts are left over%s", s.name,
			slot, s.returns, rival::AwayName(why), s.dueDay, p.day, dropped ? " (older leftovers dropped)" : "");
		return;
	}
	if (slot >= 0) {   // an escort of a party that is out: he leaves that party
		rival::Slot& s = g_rivals.slots[slot];
		for (int k = member; k + 1 < s.partyCount; k++) s.party[k] = s.party[k + 1];
		s.party[--s.partyCount] = 0;
	}
	// version 35: the original of a living record who stayed in the world is that rival already
	int stays = rival::StaysOriginal(g_rivals, c.ref);
	if (stays >= 0) {
		Log("rival: %08X got away (%s), but he is %s's original, which %s; no new record", c.ref, rival::AwayName(why),
			g_rivals.slots[stays].name, g_rivals.slots[stays].put == rival::kPutHeld ? "was switched on again" :
			"stays in the world");
		return;
	}
	int free = rival::FreeSlot(g_rivals, cfg.max);
	if (free < 0) {
		Log("rival: %08X got away (%s), but %d rivals live (iMax %d); he is not remembered", c.ref, rival::AwayName(why),
			rival::ActiveRivals(g_rivals), cfg.max);
		return;
	}
	const rival::Band& band = g_rivalTable.bands[c.band];
	int name = rival::PickName(g_rivalTable, c.band, c.sex, rival::SeedOf(c.ref, p.day), g_rivals, -1);
	rival::Slot& s = g_rivals.slots[free];
	rival::Escape(s, c, band.id, name >= 0 ? g_rivalTable.names[name].text : band.word, p.day, p.t, c.interior ? 0 : c.space,
		cfg, ListAway());
	s.putNow = c.debugAway;
	g_checks[free] = RivalChecks();
	rival::LeftRemove(g_rivals, c.ref);
	InterlockedIncrement(&g_rivalEscapes);
	if (cfg.noteEscape) RivalText(rival::kTxtEscape, s, p.day);
	Log("rival: %08X got away (%s): slot %d, %s (band %s, %s, %s%s), due on day %.2f (now %.2f%s); his worldspace %08X%s",
		c.ref, rival::AwayName(why), free, s.name, s.band, s.sex ? "female" : "male", s.melee ? "melee" : "guns",
		s.hurt ? ", hurt" : "", s.dueDay, p.day, s.dueReal > 0.0 ? ", fDebugReturnSeconds" : "", s.world,
		s.world ? "" : " (an interior: the first exterior the player stands in)");
	if (c.parent && RivalLog()) {   // version 35
		g_rivalLines++;
		Log("rival: %s's original %08X has the enable parent %08X; it %s", s.name, c.ref, c.parent,
			s.put == rival::kPutStays ? "is not put away and stays in the world" : "is put away by the engine's list");
	}
}

// Version 49: the parents of a rival's worldspace; null with bParentWorld 0.
static const rival::Parents* ParentsOf(int slot) { return g_set.rival.parentWorld ? &g_parents[slot] : nullptr; }

// Item 7: the party, in one tick. `age`: the rival's trail point.
static void RivalReturn(int slot, int age, const PlayerNow& p) {
	const rival::Cfg& cfg = g_set.rival;
	rival::Slot& s = g_rivals.slots[slot];
	RivalChecks& ck = g_checks[slot];
	const float* point = rival::TrailAt(g_trail, age);
	char* rv = RivalSpawn(s.base, point, p.pos, s.name);
	if (!rv) {
		rival::Retry(s, p.day, p.t, cfg);
		Log("rival: %s's return failed; due again on day %.2f", s.name, s.dueDay);
		return;
	}
	ck = RivalChecks();
	s.returns++;
	s.party[0] = At<UInt32>(rv, kFormRefId);
	s.partyCount = 1;
	memcpy(ck.want[0], point, sizeof(ck.want[0]));
	char line[96];
	int wi = rival::PickWeapon(g_rivalTable, s.melee, s.returns, s.seed);
	char weaponText[64] = "none in the table";
	if (wi >= 0) {
		const rival::Weapon& w = g_rivalTable.weapons[wi];
		_snprintf_s(line, sizeof(line), _TRUNCATE, "AddItem %08X 1", w.melee ? w.weapon : w.list);
		RivalLine(line, rv);
		_snprintf_s(line, sizeof(line), _TRUNCATE, "EquipItem %08X 0 1", w.weapon);
		RivalLine(line, rv);
		ck.weapon = true;
		ck.weaponId = w.weapon;
		_snprintf_s(weaponText, sizeof(weaponText), _TRUNCATE, "%08X (rank %d%s)", w.weapon, w.rank, w.melee ? ", melee" :
			", with its list");
	}
	_snprintf_s(line, sizeof(line), _TRUNCATE, "SetRefName \"%s\"", s.name);
	RivalLine(line, rv);
	ck.nameAt = rv;
	int band = rival::BandIndex(g_rivalTable, s.band);
	int escorts = rival::EscortsFor(s.returns, band >= 0 && g_rivalTable.bands[band].faction, cfg);   // version 47: by class
	for (int i = 0; i < escorts && band >= 0; i++) {
		UInt32 key = rival::PickEscortBase(g_rivalTable, band, s.base, s.seed, s.returns, i);
		if (!key) break;
		float ep[3];
		rival::EscortPlace(g_trail, age, i, p.pos, cfg.spawnMin, cfg.spawnMax, ep);   // version 47
		char* e = RivalSpawn(key, ep, p.pos, "an escort");
		if (!e) continue;
		memcpy(ck.want[s.partyCount], ep, sizeof(ck.want[0]));
		s.party[s.partyCount++] = At<UInt32>(e, kFormRefId);
	}
	ck.spawn = true;
	s.state = rival::kOut;
	s.messageShown = s.lineShown = false;
	g_rivals.lastReturnDay = p.day;
	rival::RunReset(g_runs[slot], p.t);
	// item 7: each member's StartCombat order waits fPartyOrder (F10 then answers "fight" until his first damaging hit)
	float clock = At<float>(kGameClock);
	EnterCriticalSection(&g_squadLock);
	for (int k = 0; k < s.partyCount; k++)
		f10::OrderNote(g_orders, _countof(g_orders), s.party[k], p.t, clock, nullptr, nullptr, double(cfg.partyOrder));
	LeaveCriticalSection(&g_squadLock);
	InterlockedIncrement(&g_rivalReturns);
	char refs[64] = "";
	for (int k = 1; k < s.partyCount; k++) {
		size_t used = strlen(refs);
		_snprintf_s(refs + used, sizeof(refs) - used, _TRUNCATE, "%s%08X", k > 1 ? " " : "", s.party[k]);
	}
	Log("rival: %s returns (slot %d, rank %d) at the trail point %d (%.0f, %.0f, %.0f), %.0f units from the player: %08X; "
		"escorts %d of %d: %s; weapon %s; the player's health %.2f, his fight %s", s.name, slot, s.returns, age, point[0],
		point[1], point[2], Dist3(point, p.pos), s.party[0], s.partyCount - 1, escorts, s.partyCount > 1 ? refs : "none",
		weaponText, PlayerHealthShare(p.actor), p.quiet ? "quiet" : "not quiet");   // version 39: the last two
	if (p.world != s.world)   // version 49
		Log("rival: %s got away in the worldspace %08X and returns in its parent %08X", s.name, s.world, p.world);
}

// Item 8 and 9 for one out party, once a second.
static void RivalHunt(int slot, const PlayerNow& p) {
	const rival::Cfg& cfg = g_set.rival;
	rival::Slot& s = g_rivals.slots[slot];
	RivalChecks& ck = g_checks[slot];
	rival::Member m[rival::kPartyMax];
	char* refs[rival::kPartyMax];
	memset(m, 0, sizeof(m));
	for (int k = 0; k < s.partyCount; k++) {
		char* a = LookupNpc(s.party[k]);
		refs[k] = a;
		if (!a) continue;
		m[k].inMemory = true;
		m[k].alive = !IsDead(a);
		char* controller = nullptr;
		MemberState(a, &controller);
		m[k].controller = controller != nullptr;
		bool same;
		m[k].dist = DistTo(p, a, same);
	}
	// a tick after the spawn: each member where he was asked to stand; after StartCombat: his controller; the weapon
	if (ck.spawn) {
		ck.spawn = false;
		for (int k = 0; k < s.partyCount; k++) {
			if (!refs[k]) { RivalFail("%s's party: %08X is not in memory a tick after the spawn", s.name, s.party[k]); continue; }
			float d = Dist3(&At<float>(refs[k], kRefPos), ck.want[k]);
			if (d >= 300.f) RivalFail("%s's party: %08X stands %.0f units from the point asked", s.name, s.party[k], d);
			// F7 take 1 run 7 (2026-12-06): Rags read dead one tick after this; the state at the first tick, for the next run
			if (RivalLog()) {
				g_rivalLines++;
				Log("rival: %s's party a tick after the spawn: %08X at %p, life state %u, %s, %.0f units from the point asked",
					s.name, s.party[k], static_cast<void*>(refs[k]), At<UInt32>(refs[k], kActorLifeState), m[k].controller ?
					"a combat controller" : "no combat controller", d);
			}
		}
	}
	for (int k = 0; k < s.partyCount; k++) {
		if (!ck.engage[k]) continue;
		ck.engage[k] = false;
		if (m[k].inMemory && !m[k].controller)
			RivalFail("%s's party: %08X has no combat controller a tick after StartCombat", s.name, s.party[k]);
	}
	if (ck.weapon && refs[0]) {
		ck.weapon = false;
		char* proc = At<char*>(refs[0], kActorProcess);
		char* info = proc && At<UInt32>(proc, kProcLevel) <= 1 ? At<char*>(proc, kProcWeaponInfo) : nullptr;
		UInt32 held = info ? FormIdOf(At<char*>(info, 8)) : 0;
		Log("rival: %s holds %08X a tick after EquipItem %08X%s", s.name, held, ck.weaponId, held == ck.weaponId ? "" :
			" (another weapon or none; logged, not a failure)");
	}
	// version 39 (F7, "Open after 0.38.0", item 2, step 1): his combat target at the first tick with a combat controller
	if (!ck.targetLogged && refs[0] && m[0].alive && m[0].controller) {
		ck.targetLogged = true;
		char* controller = nullptr;
		MemberState(refs[0], &controller);
		char text[128];
		ActorText(text, sizeof(text), controller ? At<char*>(controller, kControllerTarget) : nullptr);
		if (RivalLog()) {
			g_rivalLines++;
			Log("rival: %s's combat target at his first tick with a combat controller (%.0f units from the player): %s", s.name,
				m[0].dist, text);
		}
	}
	// he died
	if (refs[0] && !m[0].alive) {
		// what "dead" read (F7 take 1 run 7): the life state (0 alive, 1 dying, 2 dead; other values are not death), where
		// he is. Not his health: HealthShare's AV call has no table in the stub test's spawned actors
		UInt32 life = At<UInt32>(refs[0], kActorLifeState);
		bool havePoint = ck.want[0][0] != 0.f || ck.want[0][1] != 0.f;   // g_checks is not saved: none after a load
		float fromPoint = havePoint ? Dist3(&At<float>(refs[0], kRefPos), ck.want[0]) : -1.f;
		UInt32 dead0 = s.party[0];
		char killer[128];   // version 39: the killer the engine recorded
		ActorText(killer, sizeof(killer), At<char*>(refs[0], kActorKiller));
		RivalText(rival::kTxtDead, s, p.day);
		char name[rival::kNameLen];
		strcpy_s(name, s.name);
		int dropped = rival::RivalDied(s, g_rivals);
		InterlockedIncrement(&g_rivalDeaths);
		ck = RivalChecks();
		Log("rival: %s (slot %d) is dead; the record ends, his escorts are left over%s", name, slot,
			dropped ? " (older leftovers dropped)" : "");
		char pointText[48] = "the spawn point not known (a load since)";
		if (havePoint) _snprintf_s(pointText, sizeof(pointText), _TRUNCATE, "%.0f from the spawn point", fromPoint);
		Log("rival: %s's death as read: %08X at %p, life state %u, %s, %.0f units from the player, %s", name, dead0,
			static_cast<void*>(refs[0]), life, m[0].controller ? "a combat controller" : "no combat controller", m[0].dist,
			pointText);
		Log("rival: %s's killer as the engine recorded it: %s", name, killer);
		return;
	}
	if (refs[0] && ck.nameAt != refs[0]) {   // his reference at a new address (a load): the name again
		char line[64];
		_snprintf_s(line, sizeof(line), _TRUNCATE, "SetRefName \"%s\"", s.name);
		RivalLine(line, refs[0]);
		ck.nameAt = refs[0];
	}
	// version 49: a party that came in a parent of his worldspace is not lost there
	bool lostNow = !p.exterior || !rival::WorldFits(s.world, p.world, ParentsOf(slot)) || !m[0].inMemory || m[0].dist > cfg.lostDistance;
	if (rival::LostTick(g_runs[slot], lostNow, p.t, cfg.lostTime)) {
		int dropped = rival::Withdraw(s, g_rivals, p.day, p.t, cfg);
		InterlockedIncrement(&g_rivalLost);
		ck = RivalChecks();
		Log("rival: %s's party is called off (lost for %.0f s); rank back to %d, due again on day %.2f; every member left over%s",
			s.name, cfg.lostTime, s.returns, s.dueDay, dropped ? " (older leftovers dropped)" : "");
		return;
	}
	rival::HuntOut o = rival::HuntTick(g_runs[slot], s, m, s.partyCount, p.t, cfg);
	for (int k = 0; k < s.partyCount; k++) {
		if (!refs[k]) continue;
		if (o.travel[k]) RivalLine("TravelToRef player 1", refs[k]);
		if (o.engage[k]) { RivalLine("StartCombat player", refs[k]); ck.engage[k] = true; }
	}
	if (o.message) RivalText(rival::ReturnTextKey(s.returns, s.partyCount - 1), s, p.day);
	if (o.line) {
		int li = rival::PickLine(g_rivalTable, s.returns, s.hurt, s.seed);
		if (li >= 0) {
			char text[rival::kTextLen + rival::kNameLen + 8];
			_snprintf_s(text, sizeof(text), _TRUNCATE, "%s: \"%s\"", s.name, g_rivalTable.lines[li].text);
			RivalMessage(text);
		}
	}
	if (o.logLine && RivalLog()) {
		g_rivalLines++;
		int here = 0;
		for (int k = 1; k < s.partyCount; k++) here += m[k].inMemory && m[k].alive ? 1 : 0;
		Log("rival hunt: %s (slot %d, rank %d): %s, %.0f units from the player, %s; %d escorts, %d of them in memory and alive",
			s.name, slot, s.returns, !m[0].inMemory ? "not in memory" : "in memory", m[0].dist, m[0].controller ? "fights" :
			"does not fight yet", s.partyCount - 1, here);
	}
}

// Version 39: ends the running escape when it is this man's (`ref`), or any running one when `ref` is 0 and its time is
// over. True when it ended. Version 40: `dist`, his distance from the player now (-1 not known); a man who got away is
// marked "stays out": he keeps the escape's verdict for the rest of that fight.
static bool EscapeEndFor(UInt32 ref, int end, double t, const char* detail, float dist) {
	UInt32 who = 0;
	double ran = 0.0;
	float startDist = -1.f, nearest = -1.f;
	EnterCriticalSection(&g_squadLock);
	bool due = g_escape.ref && (ref ? g_escape.ref == ref : f10::EscapeTimeOver(g_escape.start, t, g_set.f10.esc.time));
	if (due) {
		who = g_escape.ref;
		ran = t - g_escape.start;
		EscapeNearest(dist);
		startDist = g_escape.startDist;
		nearest = g_escape.nearest;
		g_escape.ref = 0;
		if (f10::Man* m = f10::ManFind(g_men, _countof(g_men), who)) {
			m->escEnd = end;
			if (end == f10::kEscEndAway && m->state == g_escape.state) m->escStaysOut = true;
		}
	}
	LeaveCriticalSection(&g_squadLock);
	if (due) EscapeEndLine(who, end, ran, startDist, nearest, dist, detail);
	return due;
}

// ---- version 47: the on-sight test (step 2; reference/wildcard/f7/onsight/reads.md)
// Native reads on the main thread, as the engine's 0x8B87A0 makes them. The factions of an actor: his base's list, then the
// changes made in the game (a rank of -1 takes one out). Returns how many `out` holds.
static int FactionsOf(char* actor, char** out, int max) {
	int n = 0;
	char* base = At<char*>(actor, kRefBaseForm);
	int guard = 0;
	for (char* e = base ? base + kBaseFactions : nullptr; e && guard < 256; e = At<char*>(e, kNodeNext), guard++) {
		char* d = At<char*>(e, kNodeData);
		if (d && At<signed char>(d, kRankRank) > -1 && n < max) out[n++] = At<char*>(d, kRankFaction);
	}
	char* extra = static_cast<char*>(reinterpret_cast<ExtraByType_t>(kGetExtraByType)(actor + kRefExtraList, kExtraFactionChanges));
	guard = 0;
	for (char* e = extra ? At<char*>(extra, kExtraFcList) : nullptr; e && guard < 256; e = At<char*>(e, kNodeNext), guard++) {
		char* d = At<char*>(e, kNodeData);
		if (!d) continue;
		char* f = At<char*>(d, kRankFaction);
		const bool member = At<signed char>(d, kRankRank) > -1;
		int at = -1;
		for (int i = 0; i < n; i++) if (out[i] == f) at = i;
		if (at < 0) { if (member && n < max) out[n++] = f; }
		else if (!member) out[at] = nullptr;
	}
	return n;
}
static int FactionEntry(char* faction, char* other) {   // 0x48C1B0
	int guard = 0;
	for (char* e = faction + kFactionEntries; e && guard < 1024; e = At<char*>(e, kNodeNext), guard++) {
		char* d = At<char*>(e, kNodeData);
		if (!d) break;
		if (At<char*>(d, kEntryFaction) == other) return At<int>(d, kEntryRelation);
	}
	return rival::kNeutral;
}
// What the man's factions say about the player's. `crimes`: with the factions' flag a crime sets, as GetFactionRelation.
static int RelationToPlayer(char** his, int n, char** players, int np, bool crimes) {
	int r = rival::kNeutral;
	for (int i = 0; i < n; i++) {
		if (!his[i]) continue;
		if (crimes && (At<UInt32>(his[i], kFactionFlags) & kFactionPcEnemy)) { r = rival::kEnemy; continue; }
		for (int j = 0; j < np; j++) {
			if (!players[j]) continue;
			r = rival::RelationAdd(r, FactionEntry(his[i], players[j]));
			if (r == rival::kAlly) return r;
		}
	}
	return r;
}
struct SightRead { int aggression, relation, game; };
static bool ReadSight(char* actor, char* player, SightRead& s) {
	__try {
		static char* his[128];       // the main thread only
		static char* players[128];
		int n = FactionsOf(actor, his, 128), np = FactionsOf(player, players, 128);
		s.aggression = AvIntOf(actor + kActorAvOwner, kVirtAvInt, kAV_Aggression);
		s.relation = RelationToPlayer(his, n, players, np, false);
		s.game = RelationToPlayer(his, n, players, np, true);
		return true;
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		if (!InterlockedExchange(&g_onSightOff, 1))
			Log("rival: OFF for the bands beyond the six gangs' (the on-sight read faulted, 0x%08X); bOnSight does nothing from "
				"now on, the six gangs' bands go on without it", GetExceptionCode());
		return false;
	}
}
// Answers for the men of g_judged whose record waits: once per man and fight.
static void RivalSight(char* player) {
	if (!InterlockedExchange(&g_sightAsk, 0) || !SightTest()) return;
	struct Ask { UInt32 ref; const void* state; int kind, band; } ask[_countof(g_judged)];
	int n = 0;
	EnterCriticalSection(&g_squadLock);
	for (const rival::Candidate& c : g_judged) {
		const f10::Man* m = c.ref ? f10::ManFind(g_men, _countof(g_men), c.ref) : nullptr;
		if (!m || m->sight != rival::kSightNone || !m->state) continue;
		Ask& a = ask[n++];
		a.ref = c.ref; a.state = m->state; a.kind = m->kind; a.band = c.band;
	}
	LeaveCriticalSection(&g_squadLock);
	for (int i = 0; i < n; i++) {
		char* a = LookupNpc(ask[i].ref);
		SightRead s;
		if (!a) continue;            // asked again at his next verdict
		if (!ReadSight(a, player, s)) return;
		const bool yes = rival::AttacksOnSight(s.aggression, s.relation);
		bool kept = false;
		EnterCriticalSection(&g_squadLock);
		f10::Man* m = f10::ManFind(g_men, _countof(g_men), ask[i].ref);
		if (m && m->state == ask[i].state && m->sight == rival::kSightNone) {
			m->sight = yes ? rival::kSightYes : rival::kSightNo;
			kept = true;
		}
		LeaveCriticalSection(&g_squadLock);
		if (kept && RivalLog()) {
			g_rivalLines++;
			Log("rival on sight: %08X (%s, band %s) at frame %u: %s (aggression %d, relation %s); with the player's crimes, as "
				"GetFactionRelation: %s", ask[i].ref, ask[i].kind >= 0 && ask[i].kind < g_f10Table.kindCount ?
				g_f10Table.kinds[ask[i].kind].name : "-", g_rivalTable.bands[ask[i].band].id, g_frameNo, yes ? "yes" : "no",
				s.aggression, rival::RelationName(s.relation), rival::RelationName(s.game));
		}
	}
}

// Version 49: one more put-away of slot i's original by the engine's list at `t`. False when that is one too many: the hold is
// given up and he stays in the world.
static bool RivalHoldPut(int i, double t) {
	rival::Slot& s = g_rivals.slots[i];
	if (rival::HoldPut(g_hold[i], s.original, t)) return true;
	s.put = rival::kPutStays;
	Log("rival: %s's original %08X was put away %d times within %.0f s and is switched on again; it stays in the world from now on",
		s.name, s.original, rival::kHoldPuts, rival::kHoldTime);
	return false;
}
// Version 49: the parents of slot i's worldspace, read from the game.
static void ParentsRead(int i) {
	const rival::Slot& s = g_rivals.slots[i];
	rival::Parents& pr = g_parents[i];
	memset(&pr, 0, sizeof(pr));
	pr.world = s.world;
	char text[64] = "";
	char* w = LookupForm(s.world);
	while (w && pr.n < rival::kParentSteps && At<UInt8>(w, kFormType) == kFormTypeWorldspace) {
		w = At<char*>(w, kWorldParent);
		if (!w || At<UInt8>(w, kFormType) != kFormTypeWorldspace) break;
		pr.up[pr.n++] = At<UInt32>(w, kFormRefId);
		const size_t used = strlen(text);
		_snprintf_s(text + used, sizeof(text) - used, _TRUNCATE, " %08X", pr.up[pr.n - 1]);
	}
	if (RivalLog()) {
		g_rivalLines++;
		Log("rival: %s's worldspace %08X has %s%s", s.name, s.world, pr.n ? "the parents, the nearest first:" : "no parent", text);
	}
}
// Version 49: an original held away (kPutHeld), once a second while the record lives. Found switched on (a load, his parent's
// switch), he is put away again when the conditions hold; until then the rules for one that stays hold for him. Found dead,
// the next loop of RivalSecond ends the record.
static void RivalHold(int i, const PlayerNow& p) {
	rival::Slot& s = g_rivals.slots[i];
	if (s.state == rival::kFree || s.put != rival::kPutHeld || !s.original || !ListAway()) return;
	rival::Hold& h = g_hold[i];
	rival::HoldFor(h, s.original);
	RivalSent* sent = PutSentFind(s.original);
	char* a = LookupForm(s.original);
	if (!a || At<UInt32>(a, 0) != kVtblCharacter || IsDead(a)) {
		if (sent) sent->id = 0;
		return;
	}
	if (IsDisabled(a)) {
		if (RivalLog() && (sent || !h.read)) {
			g_rivalLines++;
			if (sent)
				Log("rival: %s's original %08X is put away again by the engine's list (%.0f units from the player; the bit read %u "
					"tick(s) after the call)", s.name, s.original, sent->dist, g_rivalTickNo - sent->tick);
			else Log("rival: %s's original %08X is still switched off after the load", s.name, s.original);
		}
		if (sent) sent->id = 0;
		h.read = true;
		h.back = false;
		return;
	}
	if (sent) {
		if (g_rivalTickNo - sent->tick < kPutTicks) return;
		sent->id = 0;
		RivalFail("%s's original %08X could not be put away again (its disabled bit is not set %u ticks after the engine's list)",
			s.name, s.original, kPutTicks);
		s.put = rival::kPutStays;
		return;
	}
	bool same;
	float d = DistTo(p, a, same);
	if (!h.back) {
		h.back = true;
		InterlockedIncrement(&g_listBacks);
		if (RivalLog()) {
			g_rivalLines++;
			Log("rival: %s's original %08X is switched on again (%s), %.0f units from the player; he is put away again when nobody "
				"sees it", s.name, s.original, h.read ? "his parent or another part of the game" : "found so after the load",
				same ? d : -1.f);
		}
	}
	h.read = true;
	bool out = rival::OutOfView(p.pos, p.look, &At<float>(a, kRefPos), g_set.rival.viewAngle);
	if (!rival::PutAwayNow(same, d, out, p.dialog, g_set.rival.awayFar)) return;
	if (!RivalHoldPut(i, p.t)) return;
	RivalPutAwaySend(a, d, true);
}

// The second's work: candidates, the put-aways, the leftovers, the worldspaces, the forgetting, the parties, a return.
static void RivalSecond(PlayerNow& p) {
	const rival::Cfg& cfg = g_set.rival;
	g_rivalTickNo++;
	LONG ms = g_playerTargetMs;
	p.quiet = !ms || p.t - double(ms - 1) / 1000.0 >= double(cfg.awayQuiet);
	p.day = GameDays();
	if (p.day < 0.0) return;
	// iDebugMake: a change to 1 or 2 notes the nearest man F10 judged in the last 5 s within 4000 units. Version 40: a change
	// to 3 starts an escape at the next verdict of the nearest such man who may leave (F11, "The weak man's escape, decided",
	// item 3's list), whatever his group, the gap and the draw; a slot must be free (F11, "Version 40, to build", step 6).
	if (g_debugSeen && cfg.debugMake != g_lastDebugMake && cfg.debugMake == 3) {
		rival::Candidate judged[_countof(g_judged)];
		bool may[_countof(g_judged)];
		EnterCriticalSection(&g_squadLock);
		memcpy(judged, g_judged, sizeof(judged));
		for (int i = 0; i < int(_countof(g_judged)); i++) {
			const f10::Man* m = judged[i].ref ? f10::ManFind(g_men, _countof(g_men), judged[i].ref) : nullptr;
			may[i] = m && m->escMay;
		}
		LeaveCriticalSection(&g_squadLock);
		int best = -1;
		float bestDist = 4000.f;
		for (int i = 0; i < int(_countof(g_judged)); i++) {
			const rival::Candidate& c = judged[i];
			if (!c.ref || !may[i] || p.t - c.t > 5.0) continue;
			char* a = LookupNpc(c.ref);
			bool same;
			float d = a && !IsDead(a) ? DistTo(p, a, same) : 1e9f;
			if (d <= bestDist) { bestDist = d; best = i; }
		}
		if (best >= 0) {
			EnterCriticalSection(&g_squadLock);
			g_escForce = judged[best].ref;
			g_escForceAt = p.t;
			LeaveCriticalSection(&g_squadLock);
			Log("rival debug: iDebugMake 3: %08X, %.0f units away, may leave: his escape starts at his next verdict", judged[best].ref,
				bestDist);
		} else Log("rival debug: iDebugMake 3: no man F10 judged in the last 5 s who may leave stands within 4000 units");
	} else if (g_debugSeen && cfg.debugMake != g_lastDebugMake && cfg.debugMake != 0) {
		rival::Candidate judged[_countof(g_judged)];
		EnterCriticalSection(&g_squadLock);
		memcpy(judged, g_judged, sizeof(judged));
		if (SightTest())             // version 47: only a man who would attack the player on sight
			for (rival::Candidate& c : judged) {
				const f10::Man* m = c.ref ? f10::ManFind(g_men, _countof(g_men), c.ref) : nullptr;
				if (!m || m->sight != rival::kSightYes) c.ref = 0;
			}
		LeaveCriticalSection(&g_squadLock);
		const rival::Candidate* best = nullptr;
		float bestDist = 4000.f;
		for (const rival::Candidate& c : judged) {
			if (!c.ref || p.t - c.t > 5.0) continue;
			char* a = LookupNpc(c.ref);
			bool same;
			float d = a && !IsDead(a) ? DistTo(p, a, same) : 1e9f;
			if (d <= bestDist) { bestDist = d; best = &c; }
		}
		if (best) {
			rival::Candidate c = *best;
			c.t = p.t;
			c.debugAway = cfg.debugMake == 2;
			EnterCriticalSection(&g_squadLock);
			rival::CandidateNote(g_cands, rival::kCandidates, c);
			LeaveCriticalSection(&g_squadLock);
		}
		Log("rival debug: iDebugMake %d: %s", cfg.debugMake, best ? "the nearest man judged in the last 5 s is a candidate" :
			"no man F10 judged in the last 5 s stands within 4000 units");
		if (best) Log("rival debug: candidate %08X, %.0f units away%s", best->ref, bestDist, cfg.debugMake == 2 ?
			", gets away now" : "");
	}
	g_lastDebugMake = cfg.debugMake;
	g_debugSeen = true;
	// version 39: an escape whose man is no longer judged still ends when fEscapeTime is over
	{
		EnterCriticalSection(&g_squadLock);
		UInt32 running = g_escape.ref;
		LeaveCriticalSection(&g_squadLock);
		char* ra = running ? LookupNpc(running) : nullptr;
		bool same = false;
		float d = ra ? DistTo(p, ra, same) : -1.f;
		EscapeEndFor(0, f10::kEscEndTime, p.t, "he is judged as a fighter for the rest of this fight", same ? d : -1.f);
	}
	// the candidates; version 40: the running escape's man may also get away by the fourth way (EscapeGotAway)
	rival::Candidate cands[rival::kCandidates];
	EnterCriticalSection(&g_squadLock);
	memcpy(cands, g_cands, sizeof(cands));
	const UInt32 escaping = g_escape.ref;
	LeaveCriticalSection(&g_squadLock);
	for (rival::Candidate& c : cands) {
		if (!c.ref) continue;
		int away = rival::kStay;
		bool end = false;
		char* a = LookupNpc(c.ref);
		if (p.t - c.t > double(cfg.candidateTime) && !c.debugAway) {
			end = true;
			if (RivalLog()) { g_rivalLines++; Log("rival: candidate %08X: fCandidateTime is over; no longer a candidate", c.ref); }
		} else {
			rival::AwayIn ai;
			ai.inMemory = a != nullptr;
			ai.dead = a && IsDead(a);
			ai.dist = a ? DistTo(p, a, ai.sameSpace) : 0.f;
			if (!a) ai.sameSpace = false;
			ai.quiet = p.quiet;
			ai.outOfView = a && rival::OutOfView(p.pos, p.look, &At<float>(a, kRefPos), cfg.viewAngle);
			away = rival::AwayCheck(ai, cfg.awayNear, cfg.awayFar);
			if (c.debugAway && away == rival::kStay) away = rival::kAwayDebug;
			if (away == rival::kStay && c.ref == escaping && f10::EscapeGotAway(ai.sameSpace, ai.dist, ai.outOfView,
				g_set.f10.esc.away))
				away = rival::kAwayEscape;   // version 40
			const float escDist = a && ai.sameSpace ? ai.dist : -1.f;
			if (away == rival::kAwayDead) {
				end = true;
				if (RivalLog()) { g_rivalLines++; Log("rival: candidate %08X is dead", c.ref); }
				EscapeEndFor(c.ref, f10::kEscEndDead, p.t, nullptr, escDist);   // version 39
			} else if (away != rival::kStay) {
				if (a) c.health = HealthShare(a);
				EscapeEndFor(c.ref, f10::kEscEndAway, p.t, rival::AwayName(away), escDist);   // version 39
				RivalEscaped(c, away, p);
				end = true;
			} else if (a) {
				float h = HealthShare(a);
				EnterCriticalSection(&g_squadLock);
				if (rival::Candidate* live = rival::CandidateFind(g_cands, rival::kCandidates, c.ref)) live->health = h;
				LeaveCriticalSection(&g_squadLock);
			}
		}
		if (end) {
			EnterCriticalSection(&g_squadLock);
			rival::Candidate* live = rival::CandidateFind(g_cands, rival::kCandidates, c.ref);
			if (live && live->t <= c.t) live->ref = 0;
			LeaveCriticalSection(&g_squadLock);
		}
	}
	// the originals to put away; the bit of a Disable is read at the ticks after it (g_putSent)
	for (int i = 0; i < rival::kSlots; i++) {
		rival::Slot& s = g_rivals.slots[i];
		if (s.state == rival::kFree || s.put != rival::kPutPending) continue;
		RivalSent* sent = PutSentFind(s.original);
		char* a = LookupForm(s.original);
		if (!a || At<UInt32>(a, 0) != kVtblCharacter) {   // not in memory: waits; after a Disable, counts as put away
			if (sent) {
				sent->id = 0;
				s.put = sent->list ? rival::kPutHeld : rival::kPutDone;
				g_hold[i].read = sent->list;   // version 49
				if (RivalLog()) {
					g_rivalLines++;
					Log("rival: %s's original %08X left memory after Disable; counted as put away", s.name, s.original);
				}
			}
			continue;
		}
		// version 49: with an enable parent he is pending only while bParentedAway works
		const bool child = EnableParentOf(a) != 0;
		if (child && !sent && !ListAway()) {
			s.put = rival::kPutStays;
			Log("rival: %s's original %08X has an enable parent and bParentedAway does not work now; it stays in the world", s.name,
				s.original);
			continue;
		}
		if (IsDisabled(a)) {
			RivalPutAwayEnd(a);
			s.put = child ? rival::kPutHeld : rival::kPutDone;
			if (child) {
				rival::HoldFor(g_hold[i], s.original);
				g_hold[i].read = true;
			}
			if (RivalLog()) {
				g_rivalLines++;
				if (sent && sent->list)
					Log("rival: %s's original %08X is put away by the engine's list (%.0f units from the player%s; the bit read %u "
						"tick(s) after the call; at %p); it is held away while the record lives", s.name, s.original, sent->dist,
						s.putNow ? ", iDebugMake 2" : "", g_rivalTickNo - sent->tick, static_cast<void*>(a));
				else if (sent)
					Log("rival: %s's original %08X is put away (%.0f units from the player%s; the bit read %u tick(s) after "
						"Disable; at %p)", s.name, s.original, sent->dist, s.putNow ? ", iDebugMake 2" : "",
						g_rivalTickNo - sent->tick, static_cast<void*>(a));
				else
					Log("rival: %s's original %08X was found disabled; counted as put away", s.name, s.original);
			}
			if (sent) sent->id = 0;
			continue;
		}
		if (sent) {
			if (g_rivalTickNo - sent->tick < kPutTicks) continue;
			sent->id = 0;
			RivalFail("%s's original %08X could not be put away (its disabled bit is not set %u ticks after %s)",
				s.name, s.original, kPutTicks, sent->list ? "the engine's list" : "Disable");
			s.put = rival::kPutStays;   // version 35: it stays in the world, with the same two rules as a parented one
			continue;
		}
		if (IsDead(a)) {
			Log("rival: %s's original %08X was found dead before it was put away; the record ends", s.name, s.original);
			RivalText(rival::kTxtGone, s, p.day);   // version 41, on Arca's word (2026-12-21): told here too
			rival::SlotClear(s);
			continue;
		}
		bool same;
		float d = DistTo(p, a, same);
		bool out = rival::OutOfView(p.pos, p.look, &At<float>(a, kRefPos), cfg.viewAngle);
		if (!rival::PutAwayNow(same, d, out || s.putNow, p.dialog, cfg.awayFar)) continue;
		if (child && !RivalHoldPut(i, p.t)) continue;   // version 49
		RivalPutAwaySend(a, d, child);   // stays pending until the bit is read
	}
	for (int i = 0; i < rival::kSlots; i++) RivalHold(i, p);   // version 49
	// version 35: an original that stays in the world and is found dying or dead before the return ends the record
	for (int i = 0; i < rival::kSlots; i++) {
		rival::Slot& s = g_rivals.slots[i];
		if (s.state != rival::kAway || !rival::Stays(s.put) || !s.original) continue;
		char* a = LookupForm(s.original);
		bool in = a && At<UInt32>(a, 0) == kVtblCharacter;
		UInt32 life = in ? At<UInt32>(a, kActorLifeState) : 0;
		if (!rival::StayEnds(s, in, life)) continue;
		Log("rival: %s's original %08X, which stayed in the world, was found dead before his return (life state %u); the "
			"record ends", s.name, s.original, life);
		RivalText(rival::kTxtGone, s, p.day);   // version 41: whoever killed him; nothing without the table's line
		rival::SlotClear(s);
	}
	// the leftovers; one sent Disable stays a leftover until its bit is read
	unsigned left[rival::kLeftovers];
	int nl = g_rivals.leftCount;
	memcpy(left, g_rivals.left, sizeof(left));
	for (int k = 0; k < nl; k++) {
		char* a = LookupForm(left[k]);
		bool in = a && At<UInt32>(a, 0) == kVtblCharacter;
		RivalSent* sent = PutSentFind(left[k]);
		if (in && IsDisabled(a)) {
			RivalPutAwayEnd(a);
			rival::LeftRemove(g_rivals, left[k]);
			if (sent) {
				sent->id = 0;
				if (RivalLog()) { g_rivalLines++; Log("rival: the leftover %08X is put away", left[k]); }
			}
			continue;
		}
		if (sent) {
			if (in && g_rivalTickNo - sent->tick < kPutTicks) continue;
			sent->id = 0;
			rival::LeftRemove(g_rivals, left[k]);
			if (in)
				RivalFail("the leftover %08X could not be put away (its disabled bit is not set %u ticks after Disable)",
					left[k], kPutTicks);
			else if (RivalLog()) {
				g_rivalLines++;
				Log("rival: the leftover %08X left memory after Disable; dropped", left[k]);
			}
			continue;
		}
		bool same = false;
		float d = in ? DistTo(p, a, same) : 0.f;
		bool out = in && rival::OutOfView(p.pos, p.look, &At<float>(a, kRefPos), cfg.viewAngle);
		int act = rival::LeftCheck(in, in && IsDead(a), p.quiet, same, d, out, cfg.awayFar);
		if (act == rival::kLeftWait) continue;
		if (act == rival::kLeftDrop) {
			rival::LeftRemove(g_rivals, left[k]);
			if (RivalLog()) { g_rivalLines++; Log("rival: the leftover %08X is dead; dropped", left[k]); }
			continue;
		}
		RivalPutAwaySend(a, d);
	}
	// the worldspace of a rival who gave way in an interior; the forgetting
	for (int i = 0; i < rival::kSlots; i++) {
		rival::Slot& s = g_rivals.slots[i];
		if (p.exterior && rival::NoteWorld(s, p.world, p.pos))
			Log("rival: %s gave way in an interior; his worldspace is %08X, his ground (%.0f, %.0f)", s.name, s.world,
				s.ground[0], s.ground[1]);
		// version 49: his worldspace's parents, once when it is set (also by a load)
		if (cfg.parentWorld && s.state != rival::kFree && s.world && g_parents[i].world != s.world) ParentsRead(i);
		if (rival::Forgotten(s, p.day, cfg.forgetDays)) {
			Log("rival: %s is forgotten (due on day %.2f, now %.2f, fForgetDays %.0f); the record ends", s.name, s.dueDay, p.day,
				cfg.forgetDays);
			rival::SlotClear(s);
		}
	}
	// the parties that are out
	for (int i = 0; i < rival::kSlots; i++)
		if (g_rivals.slots[i].state == rival::kOut) RivalHunt(i, p);
	// a return: one per tick, none while a party is out
	if (!rival::PartyOut(g_rivals)) {
		for (int i = 0; i < rival::kSlots; i++) {
			rival::Slot& s = g_rivals.slots[i];
			if (!rival::IsDue(s, p.day, p.t, cfg)) continue;
			rival::ReturnIn in;
			memset(&in, 0, sizeof(in));
			in.day = p.day;
			in.lastReturnDay = g_rivals.lastReturnDay;
			in.exterior = p.exterior;
			in.playerWorld = p.world;
			memcpy(in.playerPos, p.pos, sizeof(in.playerPos));
			in.quiet = p.quiet;
			in.menu = p.menu;
			in.controls = p.controls;
			in.parents = ParentsOf(i);   // version 49
			int w = rival::ReturnWait(s, in, cfg);
			int age = -1;
			if (w == rival::kGo) {
				age = rival::PickPoint(g_trail, p.pos, p.look, cfg.spawnMin, cfg.spawnMax, cfg.viewAngle);
				if (age < 0) w = rival::kWaitTrail;
			}
			int n = 0;
			if (w == rival::kGo && g_countFn && cfg.clearRadius > 0.f) {
				n = RivalCount(cfg.clearRadius);
				if (n < 0) RivalFail("the count function did not run; the place counts as clear");
				else if (n > 0) w = rival::kWaitClear;
			}
			if (w != rival::kGo) {
				RivalChecks& ck = g_checks[i];
				if (p.t - ck.waitLogAt >= 10.0 && RivalLog()) {
					ck.waitLogAt = p.t;
					g_rivalLines++;
					char extra[48] = "";
					if (w == rival::kWaitClear)
						_snprintf_s(extra, sizeof(extra), _TRUNCATE, " (%d within %.0f units)", n, cfg.clearRadius);
					Log("rival: %s is due (day %.2f, now %.2f) and waits for %s%s", s.name, s.dueDay, p.day, rival::WaitName(w),
						extra);
				}
				continue;
			}
			RivalReturn(i, age, p);
			break;
		}
	}
	RivalSetLastStand();
}

static void RivalFrame() {
	const rival::Cfg& cfg = g_set.rival;
	char* player = Player();
	if (!player) return;
	char* cell = At<char*>(player, kRefParentCell);
	if (!cell) return;
	char* im = At<char*>(kInterfaceManagerPtr);
	if (!im || At<UInt32>(im, kImMode) != 1) return;   // a menu is open
	PlayerNow p;
	memset(&p, 0, sizeof(p));
	p.actor = player;
	p.t = Now();
	memcpy(p.pos, &At<float>(player, kRefPos), sizeof(p.pos));
	p.look = At<float>(kLookHeading);
	p.space = SpaceOf(player);
	p.spaceId = FormIdOf(p.space);
	p.exterior = !(At<UInt8>(cell, kCellFlags) & kCellInterior);
	p.world = p.exterior ? p.spaceId : 0;
	p.dialog = At<UInt8>(kMenuVisible + kMenuDialog) != 0;
	UInt32 pip = At<UInt32>(im, kPipBoyMode);
	p.menu = p.dialog || At<UInt32>(kVatsMode) != 0 || (pip != 0 && pip <= 10);
	char* proc = At<char*>(player, kActorProcess);
	p.controls = (At<UInt8>(player, kPcControls) & (kControlsMovement | kControlsLooking)) != 0 ||
		(proc && At<UInt8>(proc, kProcSitSleep) != 0);
	// the trail, every frame
	char* ctrl = proc ? At<char*>(proc, kProcCharCtrl) : nullptr;
	bool onGround = ctrl && At<UInt32>(ctrl, kCtrlState) == 0;
	if (rival::TrailFrame(g_trail, p.pos, p.spaceId, p.exterior, onGround) == rival::kTrailEmptied && RivalLog() &&
		g_trailLines < 200) {
		g_trailLines++;
		g_rivalLines++;
		Log("rival trail: emptied at frame %u (a jump, another space or an interior)", g_frameNo);
	}
	RivalSight(player);   // version 47: every frame in which a man waits for his answer
	if (p.t - g_rivalTickAt < 1.0) return;
	g_rivalTickAt = p.t;
	(void)cfg;
	RivalSecond(p);
}

// Message 20, every pass of the main loop: only with [Rival] bOn, every part there, a save loaded.
static void RivalTick() {
	if (!g_rivalReady || !g_rivalLoaded || g_disabled || g_squadOff) return;
	if (!g_set.rival.on) {
		if (g_lastStandCount || g_ownSlotCount || g_freeSlots || g_stayCount) RivalSetLastStand();
		return;
	}
	__try { RivalFrame(); }
	__except (EXCEPTION_EXECUTE_HANDLER) { SquadFault("the rivals' tick", GetExceptionCode()); }
}

// ---- the co-save (item 12)
static bool ResolveForRival(unsigned id, unsigned* out, void*) { return g_ser->ResolveRefID(id, out); }
static void RivalSave(void*) {
	__try {
		if (!rival::ActiveRivals(g_rivals) && !g_rivals.leftCount) return;
		static unsigned char buf[rival::kRecordBytes];
		size_t n = rival::Pack(g_rivals, buf, sizeof(buf));
		bool ok = n && g_ser->WriteRecord(rival::kRecordType, rival::kRecordVersion, buf, UInt32(n));
		if (!ok) RivalFail("the co-save record was not written (%u bytes)", unsigned(n));
		else if (g_set.rival.log)
			Log("rival save: %d rivals, %d leftovers (%u bytes)", rival::ActiveRivals(g_rivals), g_rivals.leftCount,
				unsigned(n));
	}
	__except (EXCEPTION_EXECUTE_HANDLER) { Log("rival save: FAULT 0x%08X; nothing written", GetExceptionCode()); }
}
static void RivalLoad(void*) {
	__try {
		rival::StoreClear(g_rivals);
		for (RivalChecks& c : g_checks) c = RivalChecks();
		memset(g_putSent, 0, sizeof(g_putSent));
		RivalHoldClear();   // version 49
		UInt32 type = 0, version = 0, length = 0;
		int records = 0;
		while (g_ser->GetNextRecordInfo(&type, &version, &length)) {
			if (type != rival::kRecordType) continue;
			records++;
			static unsigned char buf[rival::kRecordBytes];
			if (length > sizeof(buf)) { Log("rival load: the record holds %u bytes, more than %u; not read", length,
				unsigned(sizeof(buf))); continue; }
			UInt32 got = g_ser->ReadRecordData(buf, length);
			rival::UnpackOut o = rival::Unpack(g_rivals, buf, got, version, ResolveForRival, nullptr);
			if (!o.ok) Log("rival load: the record (version %u, %u bytes) is not understood; no rival is read", version, got);
			else {
				if (o.dropped) Log("rival load: %d rivals dropped: their base no longer resolves", o.dropped);
				if (g_set.rival.log || o.dropped)
					Log("rival load: %d rivals, %d leftovers; %d references did not resolve; %d originals stay in the world%s",
						o.rivals, o.leftovers, o.lostRefs, rival::StayingCount(g_rivals), rival::HeldCount(g_rivals) ?
						" or are held away" : "");
			}
		}
		if (!records && g_set.rival.log) Log("rival load: no record in this save");
	}
	__except (EXCEPTION_EXECUTE_HANDLER) {
		rival::StoreClear(g_rivals);
		Log("rival load: FAULT 0x%08X; no rival is read", GetExceptionCode());
	}
}
static void RivalNewGame(void*) {
	rival::StoreClear(g_rivals);
	for (RivalChecks& c : g_checks) c = RivalChecks();
	memset(g_putSent, 0, sizeof(g_putSent));
	RivalHoldClear();   // version 49
	if (g_set.rival.log) Log("rival: a new game; no rival");
}

// A load starts: the candidates, the trail and the runtime of the parties belong to the game before.
static void RivalClearRuntime() {
	int cands = 0;
	EnterCriticalSection(&g_squadLock);
	for (rival::Candidate& c : g_cands) { if (c.ref) cands++; c.ref = 0; }
	for (rival::Candidate& c : g_judged) c.ref = 0;
	g_lastStandCount = 0;
	g_ownSlotCount = 0;   // version 39: the slots' copy and the running escape belong to the game before
	g_stayCount = 0;      // version 41
	g_freeSlots = 0;
	UInt32 escRef = g_escape.ref;
	double escStart = g_escape.start;
	float escStartDist = g_escape.startDist, escNearest = g_escape.nearest;
	g_escape.ref = 0;
	g_escape.lastStart = -1e9;
	int groups = 0;   // version 40: the groups' records and a forced escape belong to the game before
	for (f10::Group& g : g_groups) { if (g.ptr) groups++; g = f10::Group(); }
	g_escForce = 0;
	LeaveCriticalSection(&g_squadLock);
	if (escRef) EscapeEndLine(escRef, f10::kEscEndLoad, Now() - escStart, escStartDist, escNearest, -1.f, "the load clears it");
	if (groups && (g_set.f10.log || g_set.rival.log)) Log("f10 escape: the groups' records are cleared (%d)", groups);
	rival::TrailClear(g_trail);
	for (RivalChecks& c : g_checks) c = RivalChecks();
	for (rival::PartyRun& r : g_runs) rival::RunReset(r, 0.0);
	InterlockedExchange(&g_playerTargetMs, 0);
	g_rivalLoaded = false;
	g_rivalTickAt = -1e9;
	if (cands) Log("rival: %d candidates and the trail are cleared", cands);
}

static bool ParseRivals(char* text, size_t len) {
	__try { return rival::ParseTable(text, len, ModIndexOf, nullptr, g_rivalTable); }
	__except (EXCEPTION_EXECUTE_HANDLER) {
		Log("rival: FAULT 0x%08X while the table was read", GetExceptionCode());
		return false;
	}
}
// Reads Data\NVSE\Plugins\NVCombat_Rivals.txt (tools/f7_table.py) when the DataHandler lists the loaded plugins, as F10's.
static void LoadRivalTable(const char* when) {
	if (g_rivalTableOk || g_rivalTableTried) return;
	UInt32 mods = LoadedMods();
	if (!mods || mods > 255) return;   // F10's line says it
	g_rivalTableTried = true;
	char path[MAX_PATH];
	_snprintf_s(path, MAX_PATH, _TRUNCATE, "%sData\\NVSE\\Plugins\\NVCombat_Rivals.txt", g_dir);
	FILE* file = _fsopen(path, "rb", _SH_DENYNO);
	if (!file) { Log("rival (%s): no table at %s", when, path); return; }
	fseek(file, 0, SEEK_END);
	long size = ftell(file);
	fseek(file, 0, SEEK_SET);
	char* text = size > 0 && size < (16 << 20) ? static_cast<char*>(malloc(size_t(size) + 1)) : nullptr;
	size_t len = text ? fread(text, 1, size_t(size), file) : 0;
	fclose(file);
	bool ok = len > 0 && ParseRivals(text, len);
	free(text);
	const rival::Table& t = g_rivalTable;
	int texts = 0;
	for (bool h : t.haveText) texts += h ? 1 : 0;
	Log("rival (%s): the table %s (%ld bytes) %s: version %d, %d bands, %d bases, %d names, %d weapons, %d texts, %d lines "
		"of speech; %d lines, %d not understood, %d of plugins that are not loaded", when, path, size, ok ? "is read" :
		"holds no base", t.version, t.bandCount, t.baseCount, t.nameCount, t.weaponCount, texts, t.lineCount, t.total,
		t.badLines, t.unknownPlugin);
	if (t.badLines) Log("rival: the first line not understood: %s", t.firstBad);
	if (t.unknownPlugin) Log("rival: the first plugin that is not loaded: %s", t.firstUnknownPlugin);
	g_rivalTableOk = ok;
}

// Item 10's checks: everything the part needs. The ready line is written once, when the table was tried.
static void RivalReadyCheck() {
	if (g_rivalReadyLogged || !g_rivalSetupDone || !g_rivalTableTried) return;
	g_rivalReadyLogged = true;
	rival::ReadyIn in = { g_console != nullptr, g_console ? g_console->version : 0u, g_script != nullptr, g_ser != nullptr,
		g_spawnFn != nullptr, g_rivalTableOk, g_lookupPlayerOk };
	const char* why = rival::ReadyWhy(in);
	g_rivalReady = why == nullptr;
	if (why) Log("rival: OFF (%s)", why);
	else Log("rival: ready: the console, script and serialization interfaces, both functions%s, the table, the form map",
		g_countFn ? "" : " but the count (fClearRadius does nothing)");
	if (g_rivalReady && !g_countFn) Log("rival: the count function did not compile; the clear rule (fClearRadius) is off");
}
// At DeferredInit: the form lookup's bytes (logged; version 38: no condition), the player by the map, the two functions.
static void RivalSetup() {
	g_rivalSetupDone = true;
	LogBytes("the game's form lookup (0x4839C0)", kLookupFormById);
	const char* lookupKind = rival::LookupKind(reinterpret_cast<const unsigned char*>(kLookupFormById), kLookupFormByIdBytes,
		kLookupFormByIdEngine);
	__try { g_lookupPlayerOk = LookupForm(kPlayerRefId) == Player() && Player() != nullptr; }
	__except (EXCEPTION_EXECUTE_HANDLER) { g_lookupPlayerOk = false; }
	if (g_script && g_script->CompileScript) {
		__try {
			g_spawnFn = g_script->CompileScript(kRivalSpawnText);
			g_countFn = g_script->CompileScript(kRivalCountText);
		}
		__except (EXCEPTION_EXECUTE_HANDLER) { Log("rival: FAULT 0x%08X while the functions were compiled", GetExceptionCode()); }
	}
	Log("rival: the form lookup's bytes are %s (not called, not a condition); form 0x14 %s; the spawn function %s, the count "
		"function %s", lookupKind, g_lookupPlayerOk ? "is the player" : "is NOT the player",
		g_spawnFn ? "compiled" : "NOT compiled", g_countFn ? "compiled" : "NOT compiled");
	RivalReadyCheck();
}

// ---- version 36: the load watch (probe.h; docs/feature-plan.md, F7, "The load crash, the watch inside NVCombat")
// The first thing at kMessage_PreLoadGame. Slot 0 is sForm's object in the form map (LookupForm, the lookup Rival uses),
// slots 1 and 2 are sAddr1 and sAddr2. Nothing here runs with [Probe] bLoadWatch 0.
static void ProbeArm() {
	const cfg::Settings::ProbeSet& p = g_set.probe;
	if (!p.loadWatch) return;
	probe::ArmIn in;
	memset(&in, 0, sizeof(in));
	in.on = true;
	in.dir = g_dir;
	in.why = "PreLoadGame";
	unsigned id = 0;
	if (!p.form[0]) _snprintf_s(in.note[0], sizeof(in.note[0]), _TRUNCATE, "sForm is empty");
	else if (!cfg::ParseHex(p.form, id)) _snprintf_s(in.note[0], sizeof(in.note[0]), _TRUNCATE, "sForm \"%s\" is not a form ID", p.form);
	if (id) {
		_snprintf_s(in.what[0], sizeof(in.what[0]), _TRUNCATE, "form %08X", id);
		char* form = nullptr;
		__try { form = LookupForm(id); }
		__except (EXCEPTION_EXECUTE_HANDLER) { form = nullptr; }
		if (form) in.addr[0] = DWORD(reinterpret_cast<ULONG_PTR>(form));
		else _snprintf_s(in.note[0], sizeof(in.note[0]), _TRUNCATE, "%08X is not in the form map", id);
	} else _snprintf_s(in.what[0], sizeof(in.what[0]), _TRUNCATE, "sForm");
	const char* texts[2] = { p.addr1, p.addr2 };
	for (int k = 0; k < 2; k++) {
		_snprintf_s(in.what[k + 1], sizeof(in.what[k + 1]), _TRUNCATE, "sAddr%d", k + 1);
		unsigned a = 0;
		if (!texts[k][0]) _snprintf_s(in.note[k + 1], sizeof(in.note[k + 1]), _TRUNCATE, "sAddr%d is empty", k + 1);
		else if (!cfg::ParseHex(texts[k], a))
			_snprintf_s(in.note[k + 1], sizeof(in.note[k + 1]), _TRUNCATE, "sAddr%d \"%s\" is not an address", k + 1, texts[k]);
		else in.addr[k + 1] = a;
	}
	probe::ArmOut out;
	probe::Arm(in, out);
	Log("%s", out.line);
}
static void ProbeDisarm(const char* why) {
	if (!probe::Active()) return;
	char line[512];
	probe::Disarm(why, line, sizeof(line));
	Log("%s", line);
}

static void MessageHandler(NVSEMessage* msg) {
	switch (msg->type) {
	case kMessage_MainGameLoop:   // version 34
		RivalTick();
		break;
	case kMessage_PreLoadGame:
		ProbeArm();   // version 36: the first thing at a load's start

		// Version 15: from here on the player's heading and seated rotation are the save's, and camera frames
		// come before the load's reset (version 14's run: two of them, 2.4 and 4.0 s apart). The turn's state
		// belongs to the game before; with it, such a frame took the save's heading for a door's.
		g_loadRunning = true;
		g_turn = mv::Turn();
		g_turnHave = false;
		g_turnKept = false;
		Log("a load starts at frame %u: the turn's state of the game before is dropped", g_frameNo);
		{
			// version 25: ref ids of the game before (temporary ones above all) may name other men after the load
			int men = 0;
			EnterCriticalSection(&g_squadLock);
			for (sq::Fled& f : g_fled) { if (f.ref) men++; f = sq::Fled(); }
			// version 26: the flight places and rallies likewise
			int flights = 0;
			for (sq::Flight& f : g_flights) { if (f.ref) flights++; f = sq::Flight(); }
			// version 30: F10's records of men and the scripts' orders likewise
			int judged = 0, orders = 0;
			for (f10::Man& m : g_men) { if (m.ref) judged++; f10::ManReset(m, 0); }
			tac::StampClear(g_rushStamps, _countof(g_rushStamps));   // version 42
			tac::GangClear(g_gangs, _countof(g_gangs));              // version 44
			for (SightPairWatch& w : g_sightPairs) w.man = w.target = 0;   // version 43
			for (RoleWatch& w : g_roleWatch) w.man = 0;                    // version 45
			for (f10::Order& o : g_orders) { if (o.ref) orders++; o = f10::Order(); }
			LeaveCriticalSection(&g_squadLock);
			if (men) Log("squad weigh: the memory of men who fled is cleared (%d entries)", men);
			if (flights) Log("squad flight: the flight places and rallies are cleared (%d entries)", flights);
			if (judged || orders) Log("f10: the men's records and the scripts' orders are cleared (%d and %d entries)", judged, orders);
		}
		RivalClearRuntime();   // version 34
		break;
	case kMessage_PostLoadGame:
	case kMessage_NewGame:
		if (msg->type == kMessage_PostLoadGame) ProbeDisarm("PostLoadGame");   // version 36
		if (msg->type == kMessage_PostLoadGame) Set3DGuardCount();             // version 37
		g_resetPending = true;
		LoadF10Table("after a load");      // version 30: only when DeferredInit found no loaded plugins yet
		CheckStartCombatAgain();
		// version 34: the rivals' table like F10's; the tick runs from here on
		if (msg->type == kMessage_NewGame) RivalClearRuntime();
		LoadRivalTable("after a load");
		RivalReadyCheck();
		g_rivalLoaded = true;
		break;
	case kMessage_DeferredInit:
		LogOwnersAgain();
		CheckTurnByAgain();
		CheckTalkAgain();
		CheckSeatAgain();
		CheckPadAgain();
		CheckSquadAgain();
		CheckSightAgain();
		CheckRumbleAgain();   // version 31
		HookMover("after all plugins loaded");
		LoadF10Table("after all plugins loaded");   // version 30
		ChainStartCombat();
		LoadRivalTable("after all plugins loaded");   // version 34
		RivalSetup();
		SeedMenu();   // version 51
		break;
	case kMessage_ExitGame:
	case kMessage_ExitGame_Console:
	case kMessage_ExitToMainMenu:
		ProbeDisarm(msg->type == kMessage_ExitToMainMenu ? "ExitToMainMenu" : "ExitGame");   // version 36
		Set3DGuardCount();   // version 37
		EndFrame();
		if (g_csv) fflush(g_csv);
		if (g_squadCsv) fflush(g_squadCsv);
		if (g_sightCsv) fflush(g_sightCsv);
		Log("exit message %u: %u camera frames, %d faults, player FOV field left to a downstream value %d times",
			msg->type, g_frameNo, g_faults, g_fieldKept);
		if (g_weighOpened || g_weighDue)
			Log("squad weigh: %ld gates opened, %ld first weighs made due", g_weighOpened, g_weighDue);
		if (g_flightAnswers)
			Log("squad flight: %ld flight places answered, %ld of them his home, %ld no place (bNoPlaceFight); %ld rallies, "
				"%ld of them made due after the start", g_flightAnswers, g_flightHomes, g_flightNoPlace, g_ralliesStarted,
				g_rallyDueLater);
		if (g_f10Verdicts || g_scriptOrders || g_testAnswers[0] || g_testAnswers[1] || g_testAnswers[2])
			Log("f10: %ld verdicts made, %ld of them a change to give way; the ratio test answered %ld %ld %ld times at its "
				"calls (the planner, men not in high process, the state's update), with F10's verdict %ld %ld %ld, unlike the "
				"engine's %ld %ld %ld; %ld repositions started, %ld refused; %ld StartCombat orders kept; fire hold: moves "
				"with fire dropped %ld, plain attacks raised %ld", g_f10Verdicts, g_f10GiveWay, g_testAnswers[0],
				g_testAnswers[1], g_testAnswers[2], g_testF10[0], g_testF10[1], g_testF10[2], g_testDiffer[0], g_testDiffer[1],
				g_testDiffer[2], g_repoStarts, g_repoRefusals, g_scriptOrders, g_holdDropped, g_holdRaised);
		if (g_meleeCostTried || g_rangeTried)   // version 42
			Log("tactics: %ld blows refused, %ld hide places given, %ld ranges cut, %ld grenade attacks refused; %d squad faults",
				g_blowsRefused, g_hidePlaces, g_rangesCut, g_grenadesRefused, g_squadFaults);
		if (g_groundTried)   // version 44
			Log("tactics ground: %ld searches, %ld view tests; places: %ld his unseen, %ld a comrade's, %ld of the ring, %ld the "
				"engine's cover; %ld taken, %ld arrived, %ld failed, %ld seen, %ld men given up; %ld hops; patterns: %ld Run, %ld Creep, "
				"%ld Round, %ld Wait, %ld goes; %ld ground faults", g_groundSearches, g_groundRays, g_groundPlaces[tac::kSrcOwn],
				g_groundPlaces[tac::kSrcComrade], g_groundPlaces[tac::kSrcRing], g_groundPlaces[tac::kSrcCover], g_groundTaken,
				g_groundArrived, g_groundFailed, g_groundSeen, g_groundGaveUp, g_groundHops, g_patternsDrawn[0], g_patternsDrawn[1],
				g_patternsDrawn[2], g_patternsDrawn[3], g_gangGoes, g_groundFaults);
		if (g_hopTried)     // version 48
			Log("tactics hops: %ld Hides set to fHopRest; %ld hop faults", g_restsSet, g_hopFaults);
		if (g_shootTried)   // version 45
			Log("tactics roles: %ld for a short gun, %ld for high ground, %ld taken; set at %ld plannings; ended: %ld at the place, %ld "
				"an enemy near, %ld by time, %ld another weapon, %ld no Flank plan, %ld no high ground, %ld a strategy, %ld out of the "
				"rule; places: %ld on the side, %ld high ground, %ld the engine's, %ld asks without one; %ld view tests; %ld shooter "
				"faults", g_rolesGiven[tac::kRoleFlank], g_rolesGiven[tac::kRoleHigh], g_rolesTaken, g_rolesSet, g_roleEnds[0],
				g_roleEnds[1], g_roleEnds[2], g_roleEnds[3], g_roleEnds[4], g_roleEnds[5], g_roleEnds[6], g_roleEnds[7],
				g_shotPlaces[tac::kShotSide], g_shotPlaces[tac::kShotHigh], g_shotPlaces[tac::kShotEngine], g_shotNothing, g_shotRays,
				g_shootFaults);
		LogRumbleCounts();   // version 31
		g_rivalLoaded = false;   // version 34
		if (g_candNotes || g_rivalEscapes || g_rivalReturns || g_rivalFailed)
			Log("rival: %ld candidates, %ld escapes, %ld returns, %ld deaths, %ld got away again, %ld called off; %ld lines "
				"sent, %ld FAILED", g_candNotes, g_rivalEscapes, g_rivalReturns, g_rivalDeaths, g_rivalAgain, g_rivalLost,
				g_rivalLinesRun, g_rivalFailed);
		if (g_listPuts || g_listBacks || g_listFaults)   // version 49
			Log("rival list: %ld put-aways by the engine's list, %ld times found switched on again; %ld faults", g_listPuts,
				g_listBacks, g_listFaults);
		break;
	}
}

BOOL WINAPI DllMain(HINSTANCE inst, DWORD reason, LPVOID) {
	if (reason == DLL_PROCESS_ATTACH) DisableThreadLibraryCalls(inst);
	return TRUE;
}

extern "C" {

__declspec(dllexport) bool NVSEPlugin_Query(const NVSEInterface* nvse, PluginInfo* info) {
	info->infoVersion = 1;
	info->name = "NVCombat";
	info->version = kVersion;
	if (nvse->isEditor) return false;
	return nvse->runtimeVersion == kRuntime_1_4_0_525;
}

__declspec(dllexport) bool NVSEPlugin_Load(const NVSEInterface* nvse) {
	if (nvse->isEditor) return false;
	QueryPerformanceFrequency(&g_freq);
	QueryPerformanceCounter(&g_start);
	GetModuleFileNameA(nullptr, g_dir, MAX_PATH);
	char* slash = strrchr(g_dir, '\\');
	if (slash) slash[1] = 0;
	_snprintf_s(g_iniPath, MAX_PATH, _TRUNCATE, "%sData\\NVSE\\Plugins\\NVCombat.ini", g_dir);
	_snprintf_s(g_menuPath, MAX_PATH, _TRUNCATE, "%sData\\NVSE\\Plugins\\nvse_stewie_tweaks.ini", g_dir);
	char logPath[MAX_PATH];
	_snprintf_s(logPath, MAX_PATH, _TRUNCATE, "%sNVCombat.log", g_dir);
	g_log = _fsopen(logPath, "w", _SH_DENYNO);
	Log("NVCombat %u, built %s %s; xNVSE 0x%08X, runtime 0x%08X", kVersion, __DATE__, __TIME__, nvse->nvseVersion,
		nvse->runtimeVersion);
	CheckAgilityFunction();
	PatchTurnBy();
	PatchTalk();
	PatchSeat();
	CheckPadRead();
	CheckSettings();
	InstallHooks();

	NVSEMessagingInterface* messaging =
		static_cast<NVSEMessagingInterface*>(nvse->QueryInterface(kInterface_Messaging));
	bool listening = messaging && messaging->RegisterListener(nvse->GetPluginHandle(), "NVSE", MessageHandler);
	Log("xNVSE messages: %s", listening ? "listening" : "NOT available (no reset on load, no log at exit)");
	// version 30: xNVSE's command table, for StartCombat's execute (replaced after all plugins have loaded)
	g_cmdTable = static_cast<NVSECommandTableInterface*>(nvse->QueryInterface(kInterface_CommandTable));
	Log("xNVSE command table: %s", g_cmdTable ? "available" : "NOT available ([Squad] bScriptFight does nothing)");
	// version 34 (F7): the opcode base tags the co-save; the console, script and serialization interfaces
	g_pluginHandle = nvse->GetPluginHandle();
	if (nvse->SetOpcodeBase) reinterpret_cast<void (*)(UInt32)>(nvse->SetOpcodeBase)(kOpcodeBase);
	g_console = static_cast<NVSEConsoleInterface*>(nvse->QueryInterface(kInterface_Console));
	g_script = static_cast<NVSEScriptInterface*>(nvse->QueryInterface(kInterface_Script));
	g_ser = static_cast<NVSESerializationInterface*>(nvse->QueryInterface(kInterface_Serialization));
	if (g_ser) {
		g_ser->SetSaveCallback(g_pluginHandle, RivalSave);
		g_ser->SetLoadCallback(g_pluginHandle, RivalLoad);
		g_ser->SetNewGameCallback(g_pluginHandle, RivalNewGame);
	}
	Log("rival: opcode base 0x%04X %s (only the co-save's tag; no command); the console interface %s (version %u), the "
		"script interface %s, the serialization interface %s", kOpcodeBase, nvse->SetOpcodeBase ? "set" : "NOT set",
		g_console ? "available" : "NOT available", g_console ? g_console->version : 0, g_script ? "available" : "NOT available",
		g_ser ? "available, callbacks set" : "NOT available");
	return true;
}

}
