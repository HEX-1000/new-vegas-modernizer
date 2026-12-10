# Dynamic third-person camera: what exists (search of 2026-11-29)

Scope: Fallout: New Vegas mods that change the third-person camera by state or motion, whether each would collide with a plugin that writes `fOverShoulderPosX`, `fOverShoulderPosZ`, the chase distance and the world FOV every frame, published reference behaviour from six games, and SmoothCam for Skyrim as a model.

How the Nexus data was read: Nexus HTML pages returned HTTP 403 to automated fetches. All Nexus facts below come from the public Nexus GraphQL endpoint (`api.nexusmods.com/v2/graphql`, no key), which returns name, author, version, dates, the full description text and the listed requirements. It does not return the Files, Posts, Bugs, Logs or Permissions tabs. "Last update" is the API field `updatedAt`. Mod URLs are `https://www.nexusmods.com/newvegas/mods/<ID>`.

Short answer: no existing mod gives a per-state, smoothed, motion-driven third-person camera without writing the same game settings our plugin already owns. Two shake mods are the only candidates that could sit on top as a separate layer, and both need a test.

## 1. FNV candidates

"Fits pinned list" compares the stated minimum versions with xNVSE 6.3.10, JIP LN 57.30, JohnnyGuitar 5.16, kNVSE 37, Stewie's Tweaks 9.70. "Not stated" means the page gives no version number.

### 1a. Mods that move the third-person camera by state

| Mod | ID | Author | Last update | Kind | Requirements as listed | Fits pinned list | Collides with our per-frame writes |
|---|---|---|---|---|---|---|---|
| 3rd Person Camera Overhaul 2.5 | 79883 | Quicksilver500 | 2025-01-04 | ESM with scripts, INI, UI files | xNVSE 6.2.9+, JIP LN 56.81+, JohnnyGuitar 4.85+, Stewie's Tweaks 8.55+, UIO 2.30+, FOV Slider 2.9+ | Yes | Yes: position per state and FOV |
| Advanced 3rd Person Camera ESPless 2.03 | 92310 | Wombat | 2026-01-07 | ESPless script | xNVSE, JIP LN, JohnnyGuitar, ShowOff, Stewie's Tweaks (no versions) | Not stated | Yes (already known) |
| Modern Camera (xNVSE) 2.1 | 100077 | zellion4444 | 2026-11-09 | NVSE DLL, MIT source in the Files tab | xNVSE (no version); MCM optional | Not stated on the page | Overlaps on the camera update and the FOV (see notes) |
| Definitive Camera Hotkeys 1.1 | 65521 | Guess (uploader EPDGaffney) | 2018-09-02 | ESP with scripts | NVSE 5.1b4 era, JIP LN 54.31 era, MCM optional | Yes | Yes: the page names the same five settings |
| One More Dynamic Camera 1.2d | 69089 | ToiTuCreuses | 2022-03-03 | Plugin with scripts, INI (file type not stated) | JIP LN, NVSE or xNVSE, MCM optional | Not stated | Yes (my reading) |
| Dynamic Third Person Camera 3.3 | 57588 | claustromaniac | 2015-02-27 | ESP with scripts | NVSE | Yes | Yes (my reading) |
| DynamiCamera "Release" | 37632 | roxahris | 2011-08-24 | Plugin with scripts, MCM (file type not stated) | NVSE | Yes | Yes (my reading) |
| Really OTS 1.3 | 38482 | woodbyte | 2010-12-19 | Plugin with scripts (file type not stated) | NVSE 1.0b6+ | Yes | Yes (my reading) |
| Fallout Camera Auto Switch Sides 1.6 | 54681 | A B Class Hero | 2014-01-20 | Plugin with scripts (file type not stated) | NVSE, MCM | Yes | Yes (my reading) |
| Action Camera 2 | 66006 | Psychor | 2022-04-16 | Plugin (file type not stated) | NVSE | Yes | Yes (my reading) |
| Advanced Camera Control 3.0.3 | 52705 | theimmersion | 2013-10-12 | ESP with scripts | Not listed | Not stated | Yes (my reading) |
| Centered Dynamic Third Person Cam 1.0 | 75929 | Erafox | 2022-03-29 | Not stated | None listed | Not stated | Yes (my reading) |
| Advanced 3rd Person Camera, Centered Melee Edition (patch) | 99613 | NakeyJakeyWasTakey | 2026-09-20 | Script override for A3PC | A3PC and its requirements | As A3PC | Yes, as A3PC |

### 1b. Shake, sway and other camera effects

| Mod | ID | Author | Last update | Kind | Requirements as listed | Fits pinned list | Collides with our per-frame writes |
|---|---|---|---|---|---|---|---|
| Dynamic Camera Shake 1 | 93854 | Into the Rough | 2025-10-06 | ESPless script (ScriptRunner), INI, MCM | JIP LN, ShowOff, JohnnyGuitar (no versions); MCM Extender optional | Not stated | Not on the settings; effect on the camera node unknown |
| Simple Subtle Camera Shake (NVSE) 0.3d | 86104 | carxt | 2024-04-27 | Plugin file (my reading, see notes) | JIP LN, JohnnyGuitar 5.04c+ | Yes | Not on the settings; effect on the camera node unknown |
| hkyss Head Sway 1.4.0 | 99267 | hkyss | 2026-10-22 | ESPless script | xNVSE 6.4.5+, JIP LN 57.00+, JohnnyGuitar, ShowOff; MCM optional | No (xNVSE) | First person only |
| Enhanced Camera Extended WIP 1 | 98629 | Mac | 2026-07-23 | NVSE DLL, source included | "Newest" xNVSE; MCM and New Vegas Reloaded recommended | Probably not (no number given) | First-person body mod |
| Sticky Ragdoll Camera 1.0 | 64437 | Xilandro | 2018-01-24 | Script mod | NVSE, JIP LN 53.40+ | Yes | Only while ragdolled (my reading) |
| Dialogue Camera (ESPless) 1.1.0, uses ITR NVSE 2.3.0 (96922) | 98270 | intotherough | 2026-07-03 | ESPless script on an NVSE DLL (ITR NVSE: MIT, `github.com/Into-The-Rough/itr-nvse`) | xNVSE (no version) | Not stated | Dialogue only |
| Camera recoil mods: Real Recoil (62153), Immersive Recoil 2.0 (61973), B42 Recoil ESPless (90536), Not Viewmodel Recoil (72069) | | | 2016 to 2025 | Scripts | Vary | Not checked | They turn the view on each shot; pages not read for the mechanism |

### 1c. Related mods that are not camera movers

| Mod | ID | Author | Last update | Why it is listed |
|---|---|---|---|---|
| Enhanced FOV ESPless 1.12 | 92406 | Wombat | 2025-12-15 | Separate first and third person FOV, corrected aim zoom. It sets the FOV, so it collides with our FOV writes. No sprint FOV. |
| Enhanced Movement 1.43 | 85459 | Wombat | 2026-01-27 | Needs xNVSE 6.4.2+ and JohnnyGuitar 5.20+, so it cannot run on the pinned list. Its leaning swaps A3PC cameras. |
| 360 Movement 1.2 | 71940 | g0kur | 2021-04-27 | Third-person control with a free ("auto vanity") camera and procedural leaning. A movement mod that takes over vanity mode. |
| 360 Procedural Movement 1.2 | 99496 | kgflmf | 2026-10-14 | Head and torso follow the camera with lag. It moves the character, not the camera. |
| Third Person Aim Fix NVSE 1.2.2 | 96007 | Into the Rough | 2026-11-17 | DLL that moves the projectile origin to the camera position. It reads the camera, it does not move it. xNVSE minimum not stated. |
| Static presets and shoulder swaps: Improved Third Person Camera (75513), Tactical Third Person Camera (40713), Shoulder Camera Presets (79620), Centered Third Person Camera NVSE (88778), Third Person Camera Shoulder Swapping (46177), Simple Camera Shoulder Swap (78016), Resident Evil Camera (39118) | | | 2010 to 2024 | Fixed values or a side swap. All write the same game settings. Not dynamic. |

### Notes on each state-driven mod

**3rd Person Camera Overhaul 2.5 (79883).** From the page: shoulder swap (F tap), scope toggle in third person, a small zoom on holster and unholster, one aim zoom FOV for all weapons, and "Camera Inertia", which the page defines as "a small amount of FOV zoom out when you are moving or shooting a weapon", with zoom back in when the player stops. A separate camera position exists for every combination of power armor on or off, weapon out or away, aiming or not, left or right shoulder, and each can be edited in an in-game menu (key P) with four profile presets. INI keys for the inertia: `iEnableCameraInertia`, `fCameraInertiaZoomOut`, `fCameraInertiaZoomOutTime`, `fCameraInertiaZoomOutDelay`, `fCameraInertiaZoomInTime`, `fCameraInertiaZoomInDelay`; transitions: `fSwapDuration`, `fAimDuration`, `fWeaponAwayOutDur`, `f3rdPerZoomFOV`. The page gives no default numbers for these and I could not read the INI. It disables mouse wheel zoom, middle-mouse POV switch and, by default, the vanity camera, and asks for `bReset3rdPersonCamera=1` in JohnnyGuitar.ini. Stated incompatibilities: any mod that moves the third-person camera (it names Dynamic Third Person Camera, Centered 3rd Person Camera, DynamiCamera), Aim View Switcher, Enhanced Camera; A3PC's page also calls the two incompatible. A third-party preset page (88529) says it disabled the inertia because it "caused the camera to jitter around sometimes". Source: scripts inside the ESM; licence not read (Permissions tab not reachable). Collision: it sets side, height and back/forth position per state and changes the FOV, so it would fight our plugin on every value (the per-state x, z, y layout is from the preset page; that these map to the over-shoulder settings is my reading).

**Modern Camera 2.1 (100077).** No version newer than 2.1 exists; the API shows 2.1, created 2026-10-16, last updated 2026-11-09. The only listed requirement is xNVSE without a version number; MCM is optional. Page text: inertia (camera trails on movement, settles on stop, breathes at idle, steady while aiming or sitting), optional own over-the-shoulder framing for holstered and drawn (off by default), optional own FOV for third person holstered, drawn and "wider at a sprint" plus first person (off by default), eased first/third switch and dialogue glide. The page says it "changes no game settings" and leaves VATS, kill cam and vanity to the game. Collision: it does not write the settings, but it is a second DLL acting on the camera update and it scales the FOV, so both plugins would act on the same camera node and FOV value in the same frame.

**Definitive Camera Hotkeys 1.1 (65521).** From the page, "How It Works": it changes `fOverShoulderPosX`, `fOverShoulderPosZ`, `fChaseCameraMax`, `fVanityModeWheelMax`, `fVanityModeWheelMin`. Features: camera pan with hotkeys, three saved configurations, shoulder switch (speed default 10, weapon-side offset default 7), zoom limits (max 250, min 30, chase and vanity set equal to remove the "rubber band" effect). One motion-driven part: an optional script that runs every 0.1 s and moves `fOverShoulderPosZ` smoothly when the player is sneaking and moving, default height change 20, to keep the camera at the same place relative to the head. It does not touch FOV. Permissions text in the description: reuse is allowed, credit is requested. Collision: exact, same settings.

**One More Dynamic Camera 1.2d (69089).** From the page: a camera position per weapon type, change either instant or over "a few seconds, with a smooth transition", option to change only when aiming, shoulder swap, option to remove the small aim zoom, option to switch to first person on aim. Settings in `config\zebumper\DynamicCamera.ini`. No default numbers on the page. The same author describes a later mod as the "esp-free" and less smooth alternative, so this one is a plugin file (my reading).

**Dynamic Third Person Camera 3.3 (57588).** From the page: positions switch by standing or sneaking, weapon drawn or holstered, melee or ranged; it recalculates offsets so the crosshair stays valid; since version 3 a "Shifting camera" makes the camera slide right or left as the character moves in those directions. This is the only FNV mod found with a lateral shift driven by strafing. Configured through an apparel item menu. No numbers on the page.

**DynamiCamera (37632).** From the page: position depends on the current weapon type and on holstered or drawn, and the camera is raised when sneaking. The DTPC author states that DynamiCamera does not recalculate offsets, so shots may not land at the crosshair.

**Really OTS 1.3 (38482).** From the page: player closer to screen centre; camera slightly raised while standing and aiming; camera raised when moving while crouched "so it matches with the raised body"; a very slight horizontal shift between standing and crouching "so the head stays in the same position on the screen"; extra offsets for bulky armor; vanity camera centred and less sensitive. No numbers.

**Fallout Camera Auto Switch Sides 1.6 (54681).** From the page: the camera side follows how the player moves, with a manual switch key (C); distance changes with weapon out, large weapon and stance; aiming or blocking stops the automatic side switch. No numbers.

**Action Camera 2 (66006).** From the page: a closer view "heavily inspired by RE4's camera", shoulder swap on Z, and a better view over waist-high cover while crouching. No numbers.

**Advanced Camera Control 3.0.3 (52705).** From the page: four positions by stance with weapon holstered or drawn, one position for melee and one for guns. It cites the vanilla default as X 40, Z -10 and its own default as X 20, Z 0.

**Dynamic Camera Shake 1 (93854).** From the page: shake while walking, running and sneaking, different patterns for melee and ranged attacks, a response to taking damage, less shake while aiming, separate intensity for third person, shake and a short slow motion (0.4 speed for 0.05 s, 1 s cooldown) when a projectile passes within 100 units. INI defaults: `fCamShakeBase` 1.5, `fCamShakeMult3rd` 1.43, `fCamShakeMultSneak` 0.8, `fCamShakeMultMoving` 3.0, `fCamShakeMultRunning` 2.75, `fCamShakeMultAttackMelee` 6.0, `fCamShakeMultAttackMeleePower` 6.0, `fCamShakeMultAimGun` 0.2, `fCamShakeAddHitMelee` 500, `fCamShakeAddHitGun` 500. It also turns off the vanilla hit radial blur by default. Based on Simple Subtle Camera Shake with the author's permission. The page does not say how the shake is applied (view angles, camera node or a JohnnyGuitar function), and gives no minimum versions.

**Simple Subtle Camera Shake 0.3d (86104).** The page has one sentence: a subtle camera tremble because a perfectly steady camera felt jarring. The Dynamic Camera Shake page says it was "converted to ESPless" from this mod, so this one ships a plugin file (my reading).

## 2. Verdicts

- **Dynamic Camera Shake: worth a test, as a shake layer only.** It is the only mod with shake scaled by walk, run, sneak, aim, attack and hit, and it has third-person values. Two unknowns must be tested: whether it runs on JohnnyGuitar 5.16 (no minimum stated; the mod is from October 2025), and whether its shake survives our plugin's camera node move at aim.
- **Simple Subtle Camera Shake: worth a test** for the idle tremble alone. Its JohnnyGuitar minimum (5.04c) is met. Do not run it together with Dynamic Camera Shake, which replaces it.
- **Modern Camera 2.1: nothing new.** No newer version. Already known to overlap.
- **3rd Person Camera Overhaul, A3PC, Definitive Camera Hotkeys, One More Dynamic Camera, Dynamic Third Person Camera, DynamiCamera, Really OTS, Auto Switch Sides, Action Camera, Advanced Camera Control, the centred and shoulder-swap mods, the static presets: not worth installing.** Each sets the same position values our plugin writes every frame, so either they have no visible effect or the camera flickers between two owners. They are useful only as behaviour references (below).
- **Enhanced FOV: no.** It owns the FOV. It has no sprint FOV.
- **hkyss Head Sway, Enhanced Movement, Enhanced Camera Extended: no.** The first two need newer xNVSE or JohnnyGuitar than the pinned list; Head Sway and Enhanced Camera Extended are first person.
- **360 Movement and 360 Procedural Movement: outside the question.** They change how the character moves and faces. 360 Movement uses vanity mode, so it would interact with our `fVanityModeWheelMin/Max` writes; not tested.
- **Sticky Ragdoll Camera: not needed** for an action camera. It only acts during ragdoll.

Behaviours in these mods that an own design could copy:

1. Lateral slide of the camera toward the strafe direction (Dynamic Third Person Camera).
2. Automatic shoulder side from movement direction, frozen while aiming (Auto Switch Sides).
3. Crouch handling that keeps the head at the same screen position: raise the camera only while crouch-walking, with a small sideways correction (Really OTS; Definitive Camera Hotkeys uses a 0.1 s tick and +20 units).
4. Small zoom on holster and unholster, and an FOV zoom-out while moving or shooting with separate delay and duration for out and in (3rd Person Camera Overhaul). One user report says this effect jittered.
5. Shake scaled by state, lower while aiming, with a separate third-person multiplier (Dynamic Camera Shake).

## 3. Reference behaviour in other games

Each statement is marked [source] when the cited page says it, or [my reading] when it is my inference. Pages were read through a fetch tool that summarises them, so short quotes are second-hand unless the text was read directly (the Mattson notes and the SmoothCam files were read directly).

No source found gives distance, FOV or damping numbers by state for any of the six games. The numbers that exist are option ranges and a few timing figures.

### The Last of Us Part II

- [source] Official accessibility options: Camera shake slider 1 to 10; Motion blur 1 to 10; "Dolly zoom effect" on or off, described as "moments where the camera moves backwards and zooms at the same time"; "Field of view" -5 to +5 for the third-person camera; "Camera distance" -5 to +5; "Camera assist" On, Off, Horizontal or Vertical, which "automatically reorients the camera in the direction of your movement"; "Persistent center dot". https://www.playstation.com/en-us/games/the-last-of-us-part-ii/accessibility/
- [source] Shoulder swap exists while aiming (Square by default); enabling "Melee While Aiming" disables it. Reported by search results for the Naughty Dog accessibility post (https://www.naughtydog.com/blog/THE_LAST_OF_US_PART_II_ACCESSIBILITY_FEATURES_DETAILED); I did not open that page.
- [source] Derek Mattson, "A Second Shot: Improving Ranged Combat in The Last of Us Part II", GDC 2024, speaker notes: the main third-person problem is "the decoupling of the camera from the player character". The shipped fix is two probes per shot: a camera probe through the reticle (a sphere cast that ignores the environment, plus a hidden ray that collides with everything) and a character probe whose path is back-calculated from the camera probe's predicted hit point and collides only with enemies. Rule stated: "Reticle is King". At 30 fps what the player sees can be up to 3 frames behind the input, 0.06 to 0.1 s; the game stores the reticle overlap of the last few frames and grants a near miss through a hit-chance curve. https://media.gdcvault.com/gdc2024/Slides/GDC+slide+presentations/Mattson_Derek_ASecondShot_Notes.pdf
- [source] Josh Scherr (Naughty Dog) on the first game, 2015: Uncharted uses "the wider camera" for exploration; in The Last of Us, "By restricting your view a little bit, we forced the player to constantly look over their shoulder". https://wccftech.com/naughty-dog-dont-person-uncharted-camera/ (repost of a games™ interview)
- [my reading] The options show one base distance and one base FOV with user offsets, shake and dolly zoom as separable layers, and an optional automatic yaw toward the movement direction. The talk notes contain nothing on camera position by walk, sprint, crouch or prone.

### GTA V

- [source] Community forum post: first person plus three third-person distances, cycled with one button. https://www.pushsquare.com/forums/help_and_troubleshooting/what_are_the_default_camera_distances_for_on_foot_and_driving_in_gta_5
- Not found: any developer description or number. The values are in `update.rpf\x64\data\metadata\cameras.ymt` (a mod page says this; export with CodeWalker), which I did not read.

### GTA VI

- [source] It is out: an Engadget how-to dated 2026-11-19 describes the settings as available and links a launch-day live blog. It says the Camera tab sets on-foot camera height and horizontal and vertical follow speed; first person is limited (hold left trigger and click the right stick on foot; phone view). https://www.engadget.com/2321960/gta-6-how-to-switch-camera-views/
- [source] A fan list of all options: On Foot: Height Low, Medium, High; Horizontal Follow Speed 1 to 10; Vertical Follow Speed 1 to 10. Comfort: Weapon Sway on or off; Camera Shake on or off; Camera Bob 1 to 10 (default 10). Cinematic: kill shot frequency 1 to 5 (default 3); Idle Camera on or off. https://playday.one/2026/11/18/all-in-game-options-in-gta-6/ Another guide, seen only as a search summary, gives the on-foot defaults as Medium height and follow speeds 10.
- [source, low reliability] A pre-release analysis site and news posts report automatic shoulder swap in tight interiors and three third-person distances including "Near". Seen only as search summaries.
- Not found: any description of what the camera does on sprint, crouch or aim, and no developer talk.
- [my reading] Rockstar exposes follow speed (how fast the camera turns to follow the character) per axis, and camera bob and shake as separate switches. That is a published split into layers, not numbers we can copy.

### Red Dead Redemption 2

- [source] A player guide: the third-person view distance is changed with one button; a cinematic mode adds letterbox bars; first person has its own options. https://tvsbook.com/threads/red-dead-redemption-2-walkthrough-how-to-find-the-camera-right-for-you.2602 (seen as a search summary)
- [source] A forum comment names a "Camera follow level" option that controls how fast the camera returns behind the character. Not an official text.
- Not found: developer statements or numbers. The Rockstar support article on the third-person camera timed out twice.

### Resident Evil 4 (2023)

- [source] Options: a Field of View slider in the Camera tab; Camera Wobble on or off; Motion Blur; Lens Distortion; camera speed and acceleration. The motion sickness preset turns off wobble and motion blur. https://seekingtech.com/how-to-change-the-field-of-view-in-resident-evil-4-remake/ and https://techradar.com/features/resident-evil-4-options-the-settings-available-on-ps5-and-xbox-series-x
- [source] Producer Yoshiaki Hirabayashi: keeping the over-the-shoulder viewpoint was the way to build on the original's feel (search summary of a gamepressure interview).
- Not found: distance, FOV or aim transition numbers. One guide says the default is close enough to the character that lower FOV values are not advised.

### God of War (2018)

- [source] Cory Barlog, 2017: the camera moved in close, "I realized it'd be interesting if we got closer", with no cuts and no pulled-back vista shots. https://gamedeveloper.com/business/how-i-god-of-war-i-uses-cameras-to-craft-a-more-intimate-experience
- [source] Dori Arazi, "Creating a Deeper Emotional Connection: The Cinematography of God of War", GDC 2019, as reported by CGWORLD: in combat the camera sits behind Kratos; after an event the camera returns behind Kratos without a cut; the order is input, character action, camera movement, narrative, so the camera never moves as if someone else operated it; zoom is used sparingly and blended in so the player does not notice; camera shake is treated as about as important as character animation, and too much causes motion sickness. Lens values are given only for an E3 2016 trailer shot: 24 mm for the wide shot, 120 mm from about 6 m for an over-the-shoulder shot. https://cgworld.jp/feature/201904-gdc2019-01.html
- [source, AI-generated summary, not checked against the video] Mihir Sheth, "Evolving Combat in God of War for a New Perspective", GDC 2019: a "strafe assist" keeps relevant targets in view while the player moves; the camera can reorient toward Kratos's attacks; hit enemies are steered to stay on screen ("strike assist") and juggled enemies have a height limit so they stay in frame; off-screen enemies get arrows (red for an incoming attack, white for idle); lock-on was added late; ranged aim uses friction and snap. https://videohighlight.com/v/hE5tWF-Ou2k (talk page: https://gdcvault.com/play/1026423/Evolving-Combat-in-God-of)
- Not found: distance or FOV values for normal play.

### Developer talks and articles on camera design in general

- [source] John Nesky, "50 Game Camera Mistakes", GDC 2014 (https://gdcvault.com/play/1020460/50-Camera), read through the two-part Habr translation (https://habr.com/en/post/272401 and https://habr.com/en/articles/272825), which contains no numbers. Items that apply here:
  - 3: describe the camera as distance from the character plus offsets on two axes plus pitch, yaw, roll.
  - 8: group constraints by the degree of freedom they affect and give them priorities; player input is highest.
  - 14 to 16: change distance with pitch (more when looking down), widen the FOV when looking up, and tie both to pitch; "other systems can apply relative modifiers rather than overriding the absolute values".
  - 23: turn the camera toward the movement direction using actual velocity, not stick input.
  - 27: for rule-of-thirds framing shift the camera sideways and recentre the character while the player steers.
  - 31 and 32: bring a near target into view by offsetting the camera, a far target by rotating it.
  - 40: cap how far the character may drift from screen centre and lead the camera in the direction of movement.
  - 42: no abrupt FOV changes for scopes or speed effects; they cause motion sickness.
  - 43 and 44: give a setting for shake intensity and an off switch for walking shake.
  - 45: do not tie the camera rigidly to jumps; leave it or smooth the vertical axis.
  - 46: if a camera move would be too fast, cut.
  - 47: slow rotation before a limit.
- [source] Squirrel Eiserloh, "Math for Game Programmers: Juicing Your Cameras With Math", GDC 2016 (https://gdcvault.com/play/1023146/Math-for-Game-Programmers-Juicing): shake is driven by a "trauma" value from 0 to 1 that decays over time. A recap (seen as a search summary) gives the rule: rotational and translational shake in 2D, rotational only in 3D. An engine example that states it follows the talk uses shake = trauma squared, decay 0.5 per second, maximum angle 10 degrees and a noise function for smooth motion (https://bevy.org/examples/camera/2d-screen-shake/). The 10 degrees and 0.5 are that example's values, not the talk's.
- [source] Naughty Dog GDC 2012 note on Uncharted 3: camera shake as "a separate layer of additive cameras keyed off of player animations" (search summary of https://www.naughtydog.com/blog/naughty_dog_at_gdc_2012).
- [source] Andreas Buehler, 2019: Gears of War 4's camera "wobbles during running and sprinting" and this can cause nausea; Batman: Arkham Asylum offsets the camera to the right in exploration and "zooms out and centers itself" for combat and while sprinting. https://www.gamedeveloper.com/design/third-person-camera-view-in-games---a-record-of-the-most-common-problems-in-modern-games-solutions-taken-from-new-and-retro-games

### What this gives a design [my reading]

1. Keep one rest pose (side, height, distance, FOV) and let each state add a relative offset, as Nesky item 16 says and as the TLOU2 sliders and SmoothCam's offset groups do. Our plugin already writes absolute values, so the state layer can be added before the write.
2. Ease every FOV and offset change. Nesky warns against abrupt FOV changes; SmoothCam's defaults are 1.0 s for offset and FOV transitions and 0.06 s for zoom.
3. Make shake a rotation with intensity = trauma squared, decaying over time, scaled down while aiming (Dynamic Camera Shake uses 0.2 while aiming), with a user setting.
4. Follow lag needs a clamp so the character cannot leave the frame (Nesky item 40; SmoothCam clamps X to -75..35, Y to -150..0, Z to -60..60 units).
5. No source supports a strong sprint FOV kick; the two published defaults differ in sign (Modern Camera: wider at sprint; SmoothCam: -5 FOV with +5 zoom).

## 4. SmoothCam (Skyrim Special Edition)

The repository is `mwilsnd/SkyrimSE-SmoothCam` (https://github.com/mwilsnd/SkyrimSE-SmoothCam). `mactso/SmoothCam` returns 404. Read directly: README.md, CHANGES.md (top), `SmoothCam/include/config.h`, `SmoothCam/source/config.cpp` (`GetDefaultConfig`), the MCM option descriptions, and the default bone lists. Latest entry in CHANGES.md: Beta 1.8.0; last push 2026-10-01. The repository has no LICENSE file and the GitHub API reports no licence, so the code is public but not licensed for reuse.

**Feature list (README).** Frame-interpolated third-person camera; raycast crosshair for archery and magic; 3D crosshairs; arrow trajectory prediction; per-state offset control (X, Y, Z, FOV) subdivided by combat stance; 22 interpolation methods for 6 smoothers (Primary, Local-Space, Separate Z, Offset, Zoom, FOV); per-state and per-stance interpolator overrides; distance clamping "to keep your character in frame while still being able to use lazy camera smoothing"; preset slots (README says 6; the code constant is 12). It states it conflicts with any other mod that positions the third-person camera.

**Offset groups (config.h, `OffsetGroupID`).** Standing, Walking, Running, Sprinting, Sneaking, Swimming, BowAim, Sitting, Horseback, Dragon, VampireLord, Werewolf, UserDefined, Vanity. Each group holds side, up, zoom and FOV offsets for five stances (base, ranged combat, magic combat, melee combat, horseback), a smoothing on/off switch per stance, and optional overrides of the smoothing parameters per stance. A key swaps the shoulder by inverting the side offset. A separate key toggles the UserDefined group over the current state.

**Default offsets (`GetDefaultConfig`), as side / up / zoom / FOV.**

| Group | Base | Ranged | Magic | Melee |
|---|---|---|---|---|
| Standing, Walking, Running | 25 / 0 / 0 / 0 | 40 / -10 / 5 / 0 | 40 / -10 / 0 / 0 | 30 / -5 / 0 / 0 |
| Sprinting | 40 / -10 / 5 / -5 | 40 / -10 / 5 / -5 | 40 / -10 / 5 / -5 | 30 / -5 / 5 / -5 |
| Sneaking | 40 / -10 / 5 / -5 | 40 / -10 / 5 / -5 | 40 / -10 / 5 / -5 | 35 / -10 / 5 / -5 |
| BowAim | 40 / -10 / 5 / -5 | | | 40 / -10 / 5 / -5 (horseback 50 / 20 / 5 / -5) |
| Swimming | 35 / 0 / 0 / 0 | | | |
| Sitting | 35 / -15 / 45 / 0 | | | |
| Horseback | 35 / 20 / 0 / 0 | 50 / 20 / 0 / 0 | 50 / 20 / 0 / 0 | 50 / 20 / 0 / 0 |

Units are Skyrim game units; the FOV offset is added to the base FOV and clamped to 10..170. The sign convention of the zoom offset is not stated in the files I read.

**Interpolation.** Methods: linear, and ease-in, ease-out, ease-in-out for quadratic, cubic, quartic, quintic, sine, circular and exponential (22 in total). The follow smoothers use a rate that depends on distance: "Min Follow Rate" applies when the camera is close to its goal, "Max Follow Rate" when it is far, and "Max Interpolation Distance" is the distance at which the max rate is reached, with a mix below it. The transition smoothers use a duration in seconds.

**Global defaults (config.h).**

| Smoother | Default |
|---|---|
| Primary (world position) | on; SINE_IN; min follow distance 80; min rate 0.25; max rate 0.66; zoom multiplier 500 per zoom level; max smoothing distance 650 |
| Local space (rotation around the player) | on; LINEAR; rates 1.0 and 1.0 (no lag); max distance 60 |
| Separate Z (height) | on; SINE_IN; min rate 0.4; max rate 1.0; max distance 55 |
| Offset transition between states | on; SINE_INOUT; 1.0 s |
| Zoom transition | on; LINEAR; 0.06 s |
| FOV transition | on; QUAD_INOUT; 1.0 s |
| Blend when smoothing is switched off or overridden by a state | 2.0 s (disable), 1.5 s (override), 2.0 s (local override), all LINEAR |
| Distance clamp from the target position | X -75..35; Y -150..0; Z -60..60; all on; X range swaps with the shoulder |
| Pitch zoom (zoom out when looking down) | off; max angle 90; max distance 100; SINE_OUT |

**Per-state smoothing overrides in the default config.** Standing: no override (stored rates 0.33 to 0.85). Walking: CUBIC_IN, 0.45 to 0.79. Running: SINE_IN, 0.27 to 0.73, and CUBIC_IN 0.40 to 0.75 in ranged and magic combat. Sprinting and Sneaking: SINE_IN, 0.70 to 0.98. BowAim: LINEAR, 1.0 to 1.0, which means no lag while aiming a bow. [my reading] The pattern is a loose camera when running out of combat, a tight one when sprinting or sneaking, and a rigid one when aiming.

**Follow bone.** The camera height starts from the first bone found in a priority list, a text file the user can extend: `Camera3rd [Cam3]`, then `NPC Head [Head]`, then creature heads and spines, and `NPC COM [COM]` as the last resort. A second list (`NPC Head [Head]`, `NPCEyeBone`, others) picks the focus point in dialogue.

**Other switches.** "Disable Delta Time Factoring" removes frame time from the smoothing math. The README's fix for jitter when orbiting at low frame rate is local-space method linear with both rates 1.0.

## 5. What I could not read or verify

- Nexus pages themselves (HTTP 403). The GraphQL API gave descriptions and requirements only. Not read for any mod: Files tab, optional files, changelogs, Posts, Bugs, Permissions. Licences of Nexus-only mods are therefore unknown, except where the description states them.
- Default numbers of 3rd Person Camera Overhaul's inertia and transition settings (they are in `Data/Config/QS3rdPerCamOverhaul.ini`, not on the page). Same for One More Dynamic Camera, Dynamic Third Person Camera, DynamiCamera, Really OTS, Action Camera.
- How Dynamic Camera Shake and Simple Subtle Camera Shake apply the shake, and which JohnnyGuitar and JIP LN versions Dynamic Camera Shake needs. This decides whether they can coexist with our camera node move; only a test or the script files can answer it.
- Whether Modern Camera files changed after 2.1 without a version change. The version field says 2.1.
- Minimum xNVSE versions of A3PC 2.03, Enhanced FOV 1.12, Third Person Aim Fix NVSE 1.2.2 and ITR NVSE 2.3.0 (not stated on the pages).
- File type of several old mods (marked "not stated" in the tables).
- The Nexus search was by mod name only, with about 95 search words (camera, third person, shake, sway, sprint, FOV, inertia, shoulder, zoom, lean, vanity, chase, and others). A mod whose name contains none of them was missed. The GUN network, Discord servers and ModDB were not searched: a web search returned nothing from them and they need a login or are not indexed. A GitHub repository search for NVSE camera plugins found only first-person and isometric projects.
- archive.org could not be fetched by the tool.
- GTA V: no primary source at all; `cameras.ymt` not read. GTA VI: only settings lists from guides written in the launch week; one site that describes shoulder swap and distances calls itself pre-release analysis.
- Red Dead Redemption 2: the Rockstar support article timed out; only fan guides and a forum comment were seen.
- Resident Evil 4 (2023): no developer source on camera values.
- God of War: the GameRevolution cinematography article returned 403 and a GameRant article 404; the Sheth talk was read only through an AI-generated summary; the Arazi talk only through the CGWORLD report; the GDC Vault videos were not watched.
- Nesky's talk was read through a Russian translation summarised in English; the wording of each item is second-hand and the talk's own numbers, if any, are not in the translation. Eiserloh's talk was not watched; the trauma model is confirmed by two third-party pages, the constants are from one engine example.
- The Naughty Dog accessibility blog post, the Uncharted 3 additive camera note, the RDR2 guide and the GTA VI default values were seen only as search summaries, not opened.
