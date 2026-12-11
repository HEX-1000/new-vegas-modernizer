# SPEC: the wanted game

Source: the user's answers on 2026-11-22; the aim and the use of references
were corrected by the user on 2026-11-25. Lines marked (Claude) are Claude's
choices or proposals and are open to change. Replace this file when the spec
changes; do not append.

## One line

The best Fallout: New Vegas that can be built: immersive, modern and
realistic, in third person and in first person. Other games are references
for single mechanics; none is copied. (Until 2026-11-25 this line said
"fights play like Mafia: Definitive Edition". The user: that was never the
aim.)

## How references are used (the user, 2026-11-25)

The aim is the best New Vegas that can be built, as modern as this engine
allows. It is not a copy of another game. The user: "we are not making a
Mafia clone; Mafia and the other games are references."

- A reference shows how a modern game solves a mechanic and gives starting
  values (a speed, a time, a camera position).
- A value stays only if New Vegas plays better with it. The user's play
  test decides, not the distance to the reference.
- Measurement checks that the code does what was set. It does not have to
  equal the reference.
- A mechanic may take parts from several references.
- Tables named "What FNV has to match" in older files are read as starting
  values.

## Facts the spec has to live with

- The engine does not change. FalloutNV.exe (Gamebryo, with Havok physics
  inside it) stays. No mod can swap it. What changes is what is built on top:
  movement, animation, AI, combat rules. The user assumed an engine change on
  2026-11-22 and was told this.
- Fallout 4's physics engine (the user's wish, 2026-11-24): not possible, for
  the same reason. Both games use Havok for bodies and ragdolls; what differs
  is the animation system and the tuning. What comes close is movement weight
  (feature 3) and ragdolls and hit reactions (feature 8). `MODLOG.md`,
  "Feature 14: interface", last paragraph.
- Bethesda confirmed remasters of Fallout 3 and New Vegas on 2026-07-17, with
  no release date or details. xNVSE plugins hook addresses in the 1.4.0.525
  exe, so they are unlikely to carry over to a new executable.
- Fallout 4: New Vegas (the fan port to Fallout 4's engine): no playable
  release found; the newest status found is from November 2024.
- The user's wish, stated again on 2026-11-25: New Vegas on the most modern
  and realistic physics engine available, with parts taken from other
  games; they ask whether to try it in Unreal or Unity and name RTX Remix
  for the graphics. Facts, what each route can give and Claude's
  recommendation: `MODLOG.md`, "Route question". Answered by the user the
  same day: stay in FNV; a project in another engine stays a note for later.
- The play base (the user, 2026-11-26): the Wabbajack list FNV Wild Card 5.8 (Nexus 85177), profile Modern
  Mode, installed first; all other work is stopped until then (`docs/wildcard-install.md`). The list is New
  Vegas only. Tale of Two Wastelands (Fallout 3 inside New Vegas; the user on 2026-11-25: "what I wanted from
  the start") is not in it: the author's TTW list is from May 2024 and was not chosen. TTW stays a wish for
  later. Also wanted: a mod that gives NPCs faces of Fallout 4's quality (seen in a video; name not known).
  The project's own work goes on top "if needed" (the user). The list runs on the same FalloutNV.exe, so the
  plugin's hooks are expected to apply; that is not tested. Which of the list's gameplay mods stay is decided
  per feature, after the user has played the list. In Modern Mode the list already replaces VATS by bullet
  time. The pillars and systems below stand as written until the user changes them.
- Changed and decided on 2026-11-26 after the user played the list: the profile is Hardcore - Performance
  Mode, not Modern Mode. The user wants our camera with the aim camera, our movement weight and speeds, and
  the handheld Pip-Boy 2500 in the list, and no hunger, thirst or sleep; the rest of Hardcore (damage,
  accuracy, radiation, loot rarity) stays. The list's stability comes first: "if it is going to crash the
  modlist, we may leave the list alone". Everything is tried in a copy of the profile
  (`docs/wildcard-port.md`).
- Private use for now. Nothing from a reference game is distributed.

## Pillars, in the user's order of weight

1. Every actor moves believably, player and NPC: weight, acceleration, no
   sliding. "We never want that Bethesda physics feel."
2. NPC AI. "We do not want to see stupid NPCs." Called a very important item.
3. Bullets are lethal. Damage depends on where the hit lands and what armor
   covers that spot. No bullet sponges. The same rules apply to the player.
4. The player's own aim decides hits. Character stats do not.
5. Real time everywhere: healing is an animation, the Pip-Boy does not pause.
6. Gameplay polish matters more than graphics.

## Systems

| System | Wanted | Reference |
|---|---|---|
| Third-person camera and aim | a modern over-the-shoulder camera and aim; built from Mafia DE's numbers | Mafia DE |
| First person | stays, same rules as third person | none: Mafia DE has no first person; first person reuses the third-person numbers (speeds, timings) |
| Cover | a modern cover system | Mafia DE |
| Movement weight | weight, acceleration, no sliding, for player and NPCs; starting values from Mafia DE | Mafia DE |
| Gun feel, hit reactions | modern gun feel and hit reactions | Mafia DE |
| Melee | modern melee (Claude: the user did not answer; Mafia DE's strike, dodge, counter, finisher set fits one-clip animation and first person) | Mafia DE |
| VATS | removed | |
| Slow motion | replaces VATS, Max Payne style | no owned reference; set by parameters (Claude): time scale, a meter that drains and refills. Action Points become the meter (Claude) |
| Accuracy | weapon skill no longer changes spread or sway | |
| Damage | locational, armor by location, lethal, same for player and NPCs | |
| Healing | real-time animation, no instant menu healing | Mafia DE |
| Pip-Boy and menus | do not pause the game | a mod does this per menu (Real Time Menus - NVSE, Nexus 94910); comments report crashes on closing the Pip-Boy; untested here, evaluated in feature 9 |
| Pip-Boy device | handheld Pip-Boy 2500 in place of the wrist Pip-Boy and glove (the user's choice, 2026-11-22) | none; mod set and checks in `MODLOG.md`, "Handheld Pip-Boy 2500 set" |
| Looting | at least as Fallout 4 (the user, 2026-11-24): the contents show in a small list while the game runs; take one, take all, or open the full menu | Fallout 4, as a list of behaviours (`MODLOG.md`, "Feature 14: interface") |
| Interaction | at least as Fallout 4: prompts that name the action, the object and the key; (Claude) animations for picking up, opening and using; a dialogue that starts without the hard zoom, with FNV's full list of answers kept | Fallout 4 |
| HUD and menus | modern, at least as Fallout 4; (Claude) laid out for the aim camera, which puts the character in the lower left | Fallout 4 |
| NPC AI | enhanced; behaviour list below | Mafia DE for cover fights |
| Vehicles | reopened on 2026-12-10 in a narrow form: riding and driving come from New Vegas Drivables, another author's mod; this project builds no vehicles, makes NVCombat work beside that mod and sets the ride camera's values; rules in "Vehicles" below. Until 2026-12-10: parked | Forza Horizon 6 and Grand Theft Auto IV for the chase camera's values |
| Rivals (Nemesis-like) | (Claude, 2026-11-23, decided at the user's question) yes, in a reduced form, after the core works; rules in "Rivals" below | Middle-earth: Shadow of Mordor, as a behaviour checklist |
| Graphics | no change of theme or mood; low priority; cheap wins only. The user named RTX Remix on 2026-11-25; the reported "New Vegas RTX" mod is a candidate to look at, not planned yet | |
| Input | both wanted. (Claude) keyboard and mouse first; gamepad with aim assist after the core works, because aim assist is extra code and lethal bullets make the user switch to mouse anyway | |

## AI behaviour list (Claude; shown to the user 2026-11-22, no objection)

Checked by scripted encounters in the lab save, each behaviour seen or not:

1. Takes cover when shot at and fires from cover.
2. Only some of a group attack at once; the others move or hold.
3. Flanks a player who stays in one place.
4. Uses grenades to push the player out of cover.
5. Falls back and heals when hurt; flees when the fight is lost.
6. Searches the last known position after losing sight; does not forget in
   seconds.
7. Reacts to sounds, bodies and allies being hit.

## Stats that stood in for player skill (decided by the user, 2026-11-22)

1. Weapon skill no longer changes damage. Damage comes from weapon, ammo, hit
   location and armor.
2. Strength requirement and sway: kept, but weak. The user: "it is like this
   in real life too; it can stay, only with a small effect, not an absurd
   one", and left the choice to Claude. (Claude) A weapon too heavy for the
   character sways a little more; start at a quarter of the vanilla effect
   and tune in feature 4.
3. Skills and Strength move to handling: reload time, weapon swap time,
   recoil recovery. They never decide where the bullet goes.
4. No random critical chance from Luck. A critical hit is a hit on a vital
   location.
5. Detection is decided by light, noise, line of sight and movement speed.
   The Sneak skill only lowers noise a little.
6. Health does not grow with level, for player and NPCs. Endurance affects
   stamina and bleeding instead of the health pool.
7. Perks that only work in VATS get a slow-motion equivalent or are removed.
   The list is still to be made.
8. Lockpicking and hacking stay as they are: they are already player-skill
   minigames. Speech, Barter, Science and Repair are untouched.

## Rivals (Claude, 2026-11-23; open to change)

A reduced Nemesis-like system: a few unnamed enemies become named rivals who
remember the last fight, come back stronger and say so. Nothing here is tested
in the game; the feature's own survey and design come when it is reached.
Designed on 2026-12-05: `docs/feature-plan.md`, F7, "The design". It keeps the
rules below except these: hit squad leaders are left out (their bases carry
quest scripts), scars and taunts in a voice are not in the first version, and
a lost fight stays a reload unless the user decides otherwise.

- Reference: Shadow of Mordor, not Shadow of War. Mordor has the whole core
  (named enemies, memory of the fight, promotion, scars, rivalry). War's
  additions (fortress sieges, an army of followers, betrayal, online
  vendettas) rest on dominating enemies and leading an army, which New Vegas
  has no place for. Mordor is also the optional slow-motion reference below,
  so one download serves both. War is the larger download (not checked here).
- Where a rival comes from. Mordor's system runs on the player dying and
  returning; in New Vegas death is a reload. So a rival is an enemy who
  survived: one who fled (AI behaviour 5), or the leader of a Legion or NCR
  hit squad, which the game already sends after the player by reputation.
  Whether a lost fight can end in defeat instead of a reload is a separate
  decision for the user, made when this feature is designed.
- Who can be a rival: only members of hostile groups without names of their
  own (Fiends, Powder Gangers, Vipers, Jackals, Scorpions, hit squads). Never
  a quest character or a named character.
- Limits, so the game stays New Vegas: a small fixed number of rivals alive at
  once; no hierarchy screen; rivals never block or change quests.
- Expected to work in FNV: generated names, memory of fights (the plugin's
  own save data), stronger gear and escorts on return. Limited: scars (added
  items such as bandages or an eye patch, not changed faces). Hard: taunts.
  The game has no voiced lines for a new rival; text lines with the existing
  combat voices are the fallback.
- Tension with pillar 3: lethal bullets leave few survivors, so rivals will
  be rare. That is accepted.
- Legal: Warner Bros. holds a US patent on the Nemesis system (granted 2021;
  from memory, not checked). It does not matter for private use. Check it
  before any public release.

## Vehicles (decided 2026-12-10, heavy lane; nothing installed, nothing tested)

What reopened it: a request on the Nexus page (markoridisanta123, 2026-12-10) for a camera when riding a horse
or driving a car with New Vegas Drivables, and the answer from the user's account: riding and driving are on
the list, the driving camera will be measured against driving games installed here (Assetto Corsa, Forza
Horizon 6, GTA IV) as the aim camera was against Mafia: DE, no date.

Facts about New Vegas Drivables (Nexus 100007; source https://github.com/Into-The-Rough/NewVegasDrivables;
its README, file list and guide read on 2026-12-10; the Nexus page refused the fetch, so its version, date
and permissions are not read):

- An xNVSE plugin with a generated ESM (`New Vegas Drivables.esm`): horses, cars, bikes, aircraft, boats.
  About 1 GB. Needs xNVSE, UIO (the Wild Card list has a UIO mod folder), the Visual C++ 2015-2022 x86 runtime
  and the DirectX June 2010 runtimes. Its guide says it was developed with Viva New Vegas in mind.
- It has a ride camera of its own: a `camera` folder of about 35 source files, a camera page in its settings,
  chase distance, height and pullback per vehicle, trims saved per vehicle (`NewVegasDrivables_user.ini`,
  `NewVegasDrivables_views.ini`). Every ride starts in third person and gives the player's view back on
  getting off.
- The DLL exports only the two xNVSE entry points (`exports.def`), and its pages name no command or message
  by which another plugin could ask "is the player riding"; whether its script commands can tell is V1's
  question. Its pages say nothing about other third-person camera mods.
- Its code is GPL-3.0; the README says "Don't reupload the mod".

Decided:

1. No vehicles of our own. Vehicle physics, car combat and horses stay out of this project's code; riding
   and driving are New Vegas Drivables's.
2. NVCombat gets no second ride camera. NVCombat writes the game's camera settings on every camera frame and
   hooks the FOV and rotation calls, so a ride camera in NVCombat would fight the one Drivables has, and it
   would have to follow each of that mod's many vehicles and updates. NVCombat's work is to stand down while
   the player rides (camera, aim, dynamic camera, turn, weight) and to take over again on getting off.
3. The measured values of the Nexus answer are set in Drivables's own camera settings: chase cameras of Forza
   Horizon 6 and GTA IV measured with the tools used for Mafia (`tools/measure_clip.py`,
   `tools/move_clip.py`). (Claude) Assetto Corsa is a simulator built round the cockpit view, a weak reference
   for a chase camera; it is measured only if the other two disagree. None of the three has a horse; the
   horse starts from Drivables's values. As everywhere in this spec, a value stays only if the user's play
   test finds New Vegas better with it; if Drivables's values play well, nothing is tuned.
4. Private use first. A preset for another author's mod is published only with that author's yes. No
   Drivables code goes into NVCombat (GPL-3.0 against NVCombat's MIT); it is read for facts, as xNVSE and
   JIP LN were.
5. The list's stability comes first, as decided on 2026-11-26. Drivables is tried only in a new copy of the
   play profile, never in the profile that holds the character's saves.

Steps, none started, each a chat of its own:

- V1 (middle lane, offline; can start any time). Read Drivables's source: the game addresses and settings its
  camera and movement code touch, against NVCombat's patched places (`plugin/release/NVCombat_README.md`,
  "Other camera mods"); a way to know that the player is riding (a form or global of its ESM, a state in
  memory); the keys of its two camera INIs. Written to `reference/drivables/survey.md`. Check: every camera
  and movement place of NVCombat is marked shared or not shared, with Drivables's file and line.
- V2 (light lane with the user; after the episode's takes, `docs/video-plan.md`). Install Drivables in a new
  copy of the profile. One start without it, then with it: ride a horse and drive a car, each with
  `[Camera] bEnable` 1 and 0, recorded, with `NVCombat.log`'s owners of the patched places. A crash, a freeze
  or a broken load order in the copy stops the step.
- V3 (heavy lane). From V1 and V2: how NVCombat knows a ride and which sections stand down, and whether any
  value needs tuning. Code only after this (NVCombat 0.38).

If V2 stops on the list's stability, vehicles go back to parked and the Nexus answer gets a follow-up from
the user's account that says so.

## References from the user's Steam library (Claude's recommendation)

Mafia DE covers the first slices. Shadow of Mordor, Grand Theft Auto IV: The
Complete Edition and Black Mesa are fully installed (Steam app manifests, read
2026-11-23). They are needed from features 5, 6 and 8 on, not before.

- Mafia: Definitive Edition (installed): camera, aim, cover, movement, gun
  feel, melee, healing, the cover-fight baseline for AI.
- Slow motion: Max Payne is not in the library. Parameters are enough.
  Middle-earth: Shadow of Mordor's bow focus is an owned alternative if a
  measured reference is wanted later.
- Rivals: Middle-earth: Shadow of Mordor (decided 2026-11-23). Not needed
  before feature 5 at the earliest; Shadow of War is not needed.
- Squad tactics: Black Mesa's soldiers (installed) as a behaviour checklist
  only. Optional.
- Hit reactions: Grand Theft Auto IV (owned). Its procedural system cannot be
  reproduced in FNV; it could only be a visual target for stagger animations.
  Optional.
- Mad Max: not needed. Its melee depends on third person and many paired
  animations, which fits FNV badly.
- Interface (looting, interaction, HUD): Fallout 4, which the user owns with
  all DLC (decided 2026-11-25). Not installed; needed when feature 14 starts.
  Its mods are not collected: none of their files runs in FNV. Reasons in
  `MODLOG.md`, "Feature 14: interface".

## Existing mods to evaluate before writing code

Found by web search on 2026-11-22. None installed or tested.

- Slow motion: Just Bullet Time (part of JAM); it disables VATS when both are
  on the same key.
- AI: Dynamic combat styles (Nexus 73590), Enemy AI tactics, Improved AI
  (Navmesh Overhaul), Full Enemy AI Revamp (Nexus 39058, from 2011).
- Healing: animated ingestible mods, one with a hotkey wheel.
- Melee and stealth: Nexus 69441 (takedowns, parries, sneak-dodge).
- Camera: Modern Camera (xNVSE) (Nexus 100077), Advanced 3rd Person Camera
  ESPless (92310), 3rd Person Camera Overhaul (79883). Pages read on
  2026-11-23; none describes Mafia DE's aim camera (forward to the shoulder,
  narrower field of view, 0.15 s in and 0.275 s out). Surveyed in the first
  slice, `MODLOG.md` "Step 1, the survey". Outcome 2026-11-23: none is used;
  the mod's own plugin owns the third-person camera (`docs/camera-design.md`).
- Movement: Wombat's Enhanced Animations - 3rd Person Movement (Nexus 95967;
  loads after 3rd Person Animation Fixpack, which is in the baseline),
  Enhanced Movement (85459), Modern AAA Turn In Place (xNVSE) (99587; free
  look without the feet turning, turn-in-place animations; found 2026-11-23),
  a cover mod. Found by search on 2026-11-24, pages not read yet: 360
  Movement (71940), Momentum - Movement Inertia (number not found), True
  Movement (88804), Dramatic Inertia - 3rd Person Movement Overhaul (82035),
  JAM's sprint. The survey is planned in `MODLOG.md`, "Feature 3: movement
  weight". Outcome 2026-11-25: acceleration, the stop and the turn toward
  the direction of travel are the mod's own plugin code, for player and
  NPCs; sprint is Enhanced Movement's sprint part; no other movement mod is
  used. Starting values (walk 1.70, run 3.8, sprint 6.2 m/s; start and stop
  0.45 s): `reference/mafia-de-movement.md`. Decided by the user on
  2026-11-25: the speeds are taken as measured, and sprint lasts only while
  Shift is held. Designed the same day (`docs/movement-design.md`): the
  plugin changes the speed where the engine reads it for the animation, so
  the feet keep pace; the body turns by the player's real heading while
  the engine's orbit angle keeps the view; (Claude) people get the new
  speeds and creatures keep the engine's. Built the same day: plugin
  version 5 sets the walk and run speed of people (step M1). It is measured
  on the player (walk 122 to 124, run 276 to 278 units/s); the user has not
  played it yet.
- First-person body: New Vegas - Enhanced Camera (Nexus 55334), an xNVSE
  plugin; found by search on 2026-11-22. Outcome 2026-11-23: version 1.4c is
  used and is a dependency. It draws the body from about 70 degrees down. It
  can also show sitting, knockout and death in first person when the player
  was in first person. Those three are switched off (Claude, 2026-11-23,
  after their checks failed by picture; open to the user), so the engine
  shows them in third person as in the unmodded game. Checks with the mod's
  own camera plugin: `MODLOG.md`, "Step 4, Enhanced Camera with NVCombat".
- Unpaused menus: Real Time Menus - NVSE (Nexus 94910); found by search on
  2026-11-22.
- Interface, found by search on 2026-11-25, pages not read: Loot Menu for FNV
  (Nexus 61723), JAM's Loot Menu, B42 Interact (83119) with its animation
  packs, OF4UI (66175), zUI (ModDB), Vanilla UI Plus, The HUD Editor (67470).
  What each is said to do: `MODLOG.md`, "Feature 14: interface".
- Ragdolls and hit reactions, found by search on 2026-11-25, page not read:
  Ragdolls (Nexus 59147). For feature 8.
- Movement inertia: Momentum (93957) and Player Physics (99081) were found on
  2026-11-24 and measured in the feature 3 survey.
- Not found by the search of 2026-11-22: a locational lethal-damage mod.
  Claude remembers the names B42 Inject and BLEED from the FNV mod scene, but
  the search did not confirm them. Check Nexus directly.
- Deus Ex Spread goes the opposite way (more skill-based spread). Not wanted.

## Hard parts, named

- AI is the largest item. FNV's combat AI lives in the exe; mods steer it
  through combat-style records, game settings and scripted orders. A plugin
  can add squad logic on top, but it cannot rewrite the combat controller.
  Read in the exe on 2026-12-01: the game holds a squad layer of its own
  (a group can fall back, advance, flank or set an ambush, and members get
  roles), switched off by an INI setting the exe builds as "off", with a
  fault that keeps flank and ambush from starting. Searching a lost target
  and grenades against cover are in each NPC's own planning and are live.
  So behaviours 2 to 6 of the list above need no logic of ours; the plugin
  lets the engine's layer run (`docs/feature-plan.md`, F3, "The engine's
  squad layer"). Run in three fights on 2026-12-01: a flank started by
  itself once and the user called that fight the most immersive. The
  engine tries advance before flank, so the plugin gets a key that turns
  that order (version 22). Found in step 4 the same day: the engine's
  layer cannot read a group with the player in it and crashed a fight
  with two teammates, so the plugin leaves the player's group out
  (version 23, not run in the game yet): companions get no orders from
  the layer. The layer is off in the copy until it has been seen with
  companions, a creature pack and two squads (F3, "After step 4").
- Movement and physics can be retuned (acceleration, turn rate, ragdoll
  mass and death impulse, hit staggers). Procedural animation and foot
  placement like a modern engine's are out of reach.
- An unpaused Pip-Boy exists as a mod (Real Time Menus - NVSE), with crash
  reports. Whether it is stable in this setup, and with slow motion running,
  is unknown until tested.
- Frame rate (the user, 2026-11-23): the finished mod plays without a frame
  limit; development runs at a 60 fps limit. Without a limit the game ran at
  about 163 fps here, and NVTF's INI advises staying below 120 ("some rare
  crashes"). Every feature counts time in seconds and is checked once
  without the limit (`MODLOG.md`, "Frame rate").
