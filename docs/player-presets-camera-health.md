# Two player presets, camera tuning, health pass (plan)

Decided 2026-12-28, heavy lane (Fable 5.2). Replace this file when the plan changes; do not append.
Asked by Arca the same day: (1) pictures of every Dragbody face, to pick one woman and one man as the two
player presets, then every other preset removed; (2) the third-person camera and FOV set again, by hand,
because nothing can be seen in a fight; (3) after both, a health pass over the whole needs-on setup.
Everything here is for the profile `[NoDelete] MU Hardcore Performance Needs On`.
Changed the same day after Arca's second message: Part 2's tuning keys are replaced by sliders in the pause
menu, a first-person FOV slider is added, and the characters start without a build preset (Part 1,
decision 7).

## Part 1. Two player presets

### Facts

- Dragbody's faces are whole head models on races that are not playable (152 RACE, 193 NPC_ and 331 ARMO
  records in `DragbodyMerge.esp`). Hair, eyes, brows, beards and headgear are mostly shapes of the NPC's
  outfit or helmet model. A race menu preset alone cannot give such a face.
- The way that works is in the game since 2026-12-27: `[NoDelete] MU Mags Player Face` (`MODLOG.md`,
  2026-12-27 and 2026-12-28), a playable race with the Dragbody head, the hair made into game hair by
  `fixes/mags-player-face/hair.py`, a second hair shape and a head part so the hair stays under hats.
- 240 plugins are active; index 0xFE is the last usable one, so 15 are free.
- Presets in the profile today. Looks (`RaceMenuPresets`, read by Character Preset Menu): `mags`, `kate`
  (the Mags mod), `eve`, `kiri`, `maria`, `shani` (`[VO] Female presets`), `alexander`, `carter`, `takemura`,
  `zoltan` (`[VO] Male presets`), `ericsen`, `kudlow`, `lineholm` (`overwrite`). Builds
  (`overwrite\CharacterBuildPresets`, read by Character Build Presets): `Arca.ini`, `Kate Kennedy.ini`, both
  all SPECIAL 10 with the same tags and traits. Batch files in the game's root: `mu_stats.txt` (SPECIAL 10,
  skills 100), `mu_perks5.txt` (Arca's perks), `mu_perks_f.txt` (the same for a woman), `mu_arca.txt` and
  `mu_kate.txt` (items).
- What the engine lets a preset choose. Hair colour: free, the made hair is tinted by the preset's colour.
  Eye colour: free, the race keeps Caucasian's eye models, so every eye of the race menu's list fits. Beard:
  free once it is a head part. Brows: painted on Dragbody's face texture, so their colour changes only by
  editing that texture in the build. Build of the body: not a choice in this engine. A worn armor's model
  carries its own body; the bare body is the race's (Character Kit Remake: IVMB for men, Type 4 for women).
  What a race can change is its height and its body texture (tattoos, scars). See "Physique" below.

### Decisions

1. One plugin, no new one: `MU Mags Player Face.esp` keeps its name, its place (last) and the records
   0x800 to 0x806 byte for byte, so the saves made with the Mags race load as today. New records start at
   0x810.
2. One new playable race, shown as "Courier", holds both picks: the man's head on the male side, the
   woman's on the female side. If the woman picked is Mags, the female side is race 0x800's.
3. Each pick gets its own hair as worn in the catalogue, made by `hair.py`'s method with the hat shape and
   the low part from the start (the bald head under hats of 2026-12-28 must not come back). Other hairs
   Arca names by catalogue ID are added the same way. A beard becomes a head part.
4. The presets are written by a script, not saved by hand in the game: `Wyatt.preset` (man) and
   `Dakota.preset` (woman); both names are Claude's picks, Arca did not want the man to be called Arca (2026-12-29).
5. Nothing of Dragbody's or derived from it is committed or uploaded. Pictures stay under
   `reference/wildcard/player-faces/` (ignored by git).
6. Saves are not deleted. After Arca's yes, race 0x800 loses only its playable flag.
7. The characters start standard (Arca, second message): no build preset. Before leaving the doctor's house
   one batch file per character does what was done for Kate, with a man's and a woman's perk list:
   `bat wyatt`, `bat dakota`.

### Steps

| Step | Lane | What | Check |
|---|---|---|---|
| P1 | middle (subagent of this session), done 2026-12-28 | The catalogue: `reference/wildcard/player-faces/index.html`, one card per head, as worn and bare, three views; `faces.md`; code in `fixes/player-faces/` (`catalogue.py`, about 10 minutes a run) | 170 heads drawn, none missing: 34 women (F01 to F34), 117 men (M01 to M117), 19 others (X01 to X19: children, ghouls, heads inside an outfit, heads no NPC shows). Three sheets and one card looked at in the heavy lane |
| P2 | Arca, done 2026-12-28 | The picks | under "Picks" |
| P3 | done 2026-12-29: built with the third picks, accepted by Arca from the drawings, installed | `fixes/player-faces/build.py` (from `fixes/mags-player-face/build.py`): the race, the hairs, head parts, textures with the neck brought to the body's colour, the two presets; install into the mod folder after a backup under `C:\Modlists\_backup` | records 0x800 to 0x806 equal before and after (hash); neck against body within 3 of 255 per channel; drawings of both characters bare-headed at 0, 35, 90 and 180 degrees and under eight hats, as `preview-hats.png`; the drawings shown to Arca |
| P4 | Arca, in the game, done 2026-12-29: both accepted | A throwaway save or a new game: load each preset, look bare-headed, with a hat, a helmet, in first person (hands) | Arca's word |
| P5 | done 2026-12-29 (middle lane) | After Arca's yes, the clean-up and the batch files below | the preset menu lists two names |
| P6 | light | `MODLOG.md` entry | |

Clean-up of P5, done 2026-12-29 (moved, not deleted, into `C:\Modlists\_backup\20261229-002647-presets-removed`, with the old `modlist.txt`): the mod's `mags.preset`
and `kate.preset`; `overwrite\RaceMenuPresets\ericsen.preset`, `kudlow.preset`, `lineholm.preset`;
`[VO] Female presets` and `[VO] Male presets` unticked in the needs-on `modlist.txt` only (the list's mods
are not edited and stay ticked in every other profile); the builds `overwrite\CharacterBuildPresets\Arca.ini`
and `Kate Kennedy.ini`.

Batch files of P5, done 2026-12-29: `wyatt.txt` and `dakota.txt` in the game's root (`[NoDelete] Stock New Vegas`), typed as `bat wyatt` and
`bat dakota` after the last character screen, before leaving the doctor's house. Each is, in this order, `mu_stats.txt`,
`player.setlevel 100`, the perks (`mu_perks5.txt` for Wyatt, `mu_perks_f.txt` for Dakota) and the items (`mu_arca.txt`, `mu_kate.txt`). The
console history no longer held the lines; the order is from the instructions of 2026-12-26 for Kate. All perk and item IDs exist in the
load order of 2026-12-29. The `mu_*` files are unchanged. Not run in the game yet.

### Physique

No body slider exists in Fallout: New Vegas, and picking a face does not pick a build. P1's finding, from the
records and files (`faces.md`, at its end): 33 of the 34 women and 108 of the 117 men have a race with the same
upper body model as the Caucasian race that wins in the profile (Improved Vanilla Male Body for men, More
Modest T4 for women); only the skin texture differs for some. The other 9 men (M03, M56, M57, M59, M60, M64,
M84, M98, M111) have a clothed body as the race's body, with no hand model, not a larger bare build. Every
NPC checked wears an upper body piece that hides the race's body, and most of those are Dragbody's own outfit
models. So a big man or an athletic woman comes from the body mod and the outfits, not from the head.
What the build can do for the two sides of the race:

- Height: the race's male and female height (1.0 for every human race). Start value for the man 1.05,
  for the woman 1.00. Not checked: whether the race's weight value does anything in this engine, and how
  paired animations (kill moves, chairs) look at 1.05. P4 looks at both.
- Body texture (tattoos, scars): a later, separate step, only if Arca names a texture from the catalogue.
- The body itself stays the list's: the player's race keeps Caucasian's body models, as the Mags race does.

Notes for the picks, from P1's report (not compared with the running game):

- Hair, beard and eyes are mostly shapes of the NPC's outfit or hat model; `faces.md` lists them per head.
  The bare row of a picture shows what the head model alone gives.
- F06 (Cass): her race names a body model that is not in the profile. As a player face she gets
  Caucasian's body like every pick, so this does not matter for the build.
- M113 (Atticus): eyes and the back of the head are plain skin colour, because the Powder Gangers mod's
  `upperbodymalecobb.dds` wins over the Legion mod's. M115 (Vulpes at Nipton) has no eyes under the goggles;
  M114 is the same man with eyes. F32 (Trudy): the head is open at the top under her hair.
- Seventeen heads name an old game hair that their race's hair list does not hold; the catalogue leaves it
  out. That the game leaves it out too is read from the records, not tried.

### Picks (Arca, 2026-12-28, third round, the man's hair and brows changed 2026-12-29; IDs and files from `reference/wildcard/player-faces/faces.md`)

Two earlier pairs were built, shown and refused by Arca the same day (Lucius with Ramos' hair and Elijah's beard, Watkins with Mags' hair;
Jack with Arcade's hair and Velasco's beard, Moore with Mags' hair). Their builds and drawings are deleted; neither was installed.
Of the third pair Arca accepted the woman; the man lost Silus' hair (M109) for Arcade's, and his brows had to be thinner and smaller.

| Part | The man, preset `Wyatt`, male side | The woman, preset `Dakota`, female side |
|---|---|---|
| Face | Lucius, M70 | Mags, F19 |
| Hair | Arcade Gannon, M05 | Mags, F19 |
| Beard and moustache | Motor-Runner, M80, clean, without the raider's dirt | |
| Hair colour | black (beard too) | blond |
| Eyes | dark blue | green |
| Skin | the body's | Jeannie May Crawford's (F15) if it can be done, else Mags' own |
| Body, height | Caucasian's body model, 1.05 | the list's Type 4 body, 1.00 |

Rules kept from the first round: the hair and the beard are fitted with one scale per axis and an offset; hair is split so hats hide only
the top; the beard is a head part and stays under hats; hair and beard have no morph data, so they do not follow the jaw or the sliders;
the eye models are Caucasian's, so the race menu's eye list works; pictures are shown to Arca before the install.

### P3 as built (2026-12-28, the man again 2026-12-29, middle lane; stage folder `reference/wildcard/player-faces/stage`)

- Code: `fixes/player-faces/build.py`, `parts.py`, `draw.py`. Installed 2026-12-29 with `build.py --install`: 62 new files and the plugin in
  "[NoDelete] MU Mags Player Face". Backup: `C:\Modlists\_backup\20261229-001548-before-courier-race`. Read back: every file equals the stage, no
  other mod overrides one, the 35 other files of the mod are unchanged.
- Records: 0x810 race, 0x811 hair top and 0x812 low part (Arcade), 0x813 beard, 0x814 dark blue eyes, 0x815 hair top and 0x816 low part
  (Mags' hair with brighter textures), 0x817 green eyes (the list's green is nearly black). 0x800 to 0x806 and the masters are equal.
- The skin tone can be done: the race's female side names its own body and hand textures, copies of the list's Type 4 textures with one power
  per channel that takes the neck (148/113/90) to Jeannie May's tone (206/160/136, median of her neck and cheeks); no texel is clipped.
  Dragbody's own race for her names another body texture in the same way. Not tried: whether every outfit's bare arms take the race's texture.
- Mags' face: the dark shadows painted on her forehead, ears and neck are evened out toward that tone, her painted hair is blond, her brows
  dark blond. Her ears lie closer to the head, so they stay under the hair.
- Lucius: scalp and stubble black, the stains on his skin evened out, the neck brought to the body's tone, the skull under the hair
  pulled in to the game's own head and 0.25 under the hair (it came through at the back).
- Lucius' brows: darkening the painted ones also darkened the shadow under them and a stain, which made them wide. Now (`thin_brows`) the
  old ones are lifted toward the skin and single black hairs are drawn along their own middle line, narrower than the old ones.
- Arcade's hair is no model of its own: it is the painted top of his head model, cut out by the texture's colour. It is brought to Lucius'
  head by one scale per axis and an offset, and its edge is laid on the skin (half of the edge moved by 0.1 or less, at most 0.62). The
  skin near the edge is dark, so the hairline is soft.
- The beard is the 240 loose cards of Motor-Runner's head model; the dirt and the war paint are on his skin and stay there, his eyes
  and nose ring are left out.
- Eye models: moved up 0.53 for Lucius, down 0.20 for Mags. The installed Mags race (0x800) uses them unmoved, so her pupils sit a little
  high there; not changed.
- `hair.tile` broke normal maps whose alpha is near zero (dark dots on the hair): `parts.tile` resizes colour and alpha apart. The installed
  Mags hair (0x801, 0x805, 0x806) was made with the old one and is not changed.
- Checked: all 49 model and texture paths of the new records found; vertex counts of the models and their .egm and .tri files agree; neck
  medians equal the goal; head and body drawn together, no step in tone at the neck; drawings bare at 0, 35, 90 and 180 degrees and under
  eight hats, looked at. Change of the beard's distance to the skin by the fit, 90 % of the vertices: -0.13 to 0.29.
- Drawings: `courier-bare.png`, `courier-hats-M.png`, `courier-hats-F.png` in `reference/wildcard/player-faces/`.
- For P4: whether the eyes look and blink right, whether hair, low part and beard get the same tint, and the woman's hands and bare arms
  in outfits and in first person.

## Part 2. Third-person camera and FOV

### What was found

`NVCombat.ini` in the game had rest pose 55 / -22 / 100 (side / height / distance) at FOV 81 with
`[Dynamic] fStrength = 2`. The drawn-weapon row is built in as +6 / -3 / -15 and the sneak row as +4 / 0 / -15,
both doubled by the strength. So with a weapon out the camera sat 70 units behind the character at side 67,
and 40 units while sneaking. Against the first design's pose (179 at FOV 90) the character was 3.0 times as
large on the screen in a fight. That is why nothing could be seen.

### Done on 2026-12-28 (start values, Claude's; the file is read again by the running game)

`[Dynamic] fDrawnDistance = 15, fDrawnSide = 0, fDrawnHeight = 0, fSneakDistance = -5, fSneakSide = 2`.
With strength 2 the camera now backs off to 130 with a weapon out (120 sneaking) and stays at 100 holstered.
The character is 0.54 of its former size in a fight. Backup of the file:
`C:\Modlists\_backup\20261228-before-camera-start-values`. The release INI (`plugin/NVCombat.ini`) is not
changed. Not tried in the game.

### Decision: sliders on the pause menu's Tweaks page (plugin version 51)

Arca's word (second message): no keys. A simple page where the list's mods are set up, a few sliders, each
one value, set while looking and judged after unpausing. The feel of The Last of Us Part II as far as it
goes. First person is fine; a slider for it is welcome if it conflicts with nothing.

Two such menus are in the list:

- The Mod Configuration Menu (pause menu, "Mod Configuration"). A page needs a plugin file of its own with
  compiled menu scripts. The repo has no script compiler outside the GECK, so this costs a plugin index and
  hand work in the editor.
- lStewieAl's Tweaks (pause menu, "Tweaks"). Read from its files on 2026-12-28: every file in
  `NVSE\Plugins\Tweaks\MenuConfig\*.json` adds entries. The types are switch, slider (`minValue`, `maxValue`;
  its own file has negative minimums), number input, dropdown and hotkey. A key `external` marks an entry
  whose setting belongs to another plugin: `lStewieAl's Engine Optimizations` uses it, and that DLL's
  settings sit in `[Inlines]` of `nvse_stewie_tweaks.ini`. No plugin file and no script are needed.

Decided: the Tweaks page. NVCombat ships `NVSE\Plugins\Tweaks\MenuConfig\NVCombat.json` with one entry
"NVCombat camera" (a switch) and seven sliders under it. The values live in a section `[NVCombat Camera]` of
`nvse_stewie_tweaks.ini`. The plugin reads that section when the file's write time changes, as it does for
its own INI, and while the switch is on it uses each value in place of the same key of `NVCombat.ini`.
`NVCombat.ini` stays the source for every other key and for players without the menu.

| Slider | Key in `[NVCombat Camera]` | Replaces | Range | Start |
|---|---|---|---|---|
| Camera distance | `fDistance` | `[Camera] fRestDistance` | 60 to 215 | 100 |
| Distance with weapon drawn | `fDrawnDistance` | `[Dynamic] fDrawnDistance` (times the movement effect) | -30 to 60 | 15 |
| Movement effect | `fStrength` | `[Dynamic] fStrength`: how far the camera moves with jog, sprint, drawn weapon and sneak | 0 to 3 | 2 |
| Third-person FOV | `fFOV` | `[Camera] fRestFOV`; `fZoomPistol` and `fZoomRifle` are worked out again so the aim FOVs stay 50.2 and 40.4 (zoom = tan(rest / 2) / tan(aim / 2)) | 65 to 100 | 81 |
| First-person FOV | `fFirstFOV` | new: the world FOV in first person | 60 to 110 | 90, the profile's `fDefaultWorldFOV` |
| Side | `fSide` | `[Camera] fRestSide` | 20 to 80 | 55 |
| Height | `fHeight` | `[Camera] fRestHeight` | -35 to 0 | -22 |

The probe comes first (step C0): one test JSON with an `external` entry and one float slider, one game
start. What it settles, and what follows:

1. Does the entry show, and does the slider take a float setting with a negative minimum? If the menu cannot
   show it, the work goes back to the heavy lane (the other way is the Mod Configuration Menu with a plugin
   of its own).
2. Where and when is the value written: the main INI or a file in `Tweaks\INIs`, at each move of the slider
   or when the menu closes? The plugin reads the file it is. If it is written at each move and the engine
   redraws the camera behind the open menu, the rest pose follows the slider while the menu is open. If
   not, the values apply at unpause, which is what Arca asked for.
3. Is a key that only the JSON names created in the INI, or must it exist first? If it must exist, the
   plugin writes the section with its current values at game start when the section is missing.
4. Under MO2 the main INI is the list's file (`FNV Wild Card Hardcore INI Tweaks\NVSE\Plugins\
   nvse_stewie_tweaks.ini`), which the game changes in place. Before the probe that file is copied, unchanged,
   into `[NoDelete] MU Settings\NVSE\Plugins\` so that the writes land in the MU mod. Check: the copy wins in
   the needs-on profile, and both files are equal before the first game start.

First-person FOV, the conflict check of C1: the engine works out the aim zoom and the scopes from the world
FOV, so both are looked at in the frame log at 80 and 100. The viewmodel FOV (`fDefault1stPersonFOV = 80`,
how the arms and the gun are drawn) and the Pip-Boy FOV are not touched. If the slider cannot be had without
a side effect, it is left out and that is written here.

The Last of Us Part II: no source gives that camera's distances or FOVs (`docs/camera-design.md`, "Dynamic
camera"). What is known of it: one rest pose close behind the shoulder, no pull-in or back-off when a weapon
is drawn, a small pull-back with a wider FOV at a sprint, a soft follow. In these sliders: "Distance with
weapon drawn" near 0 and "Movement effect" 1 to 2. Today's 15 for the drawn distance is there because
Arca could not see in a fight; once the camera distance is right the slider takes it toward 0.

- Files: `plugin/src/config.h`, `plugin/src/main.cpp`, `plugin/NVCombat.json` (new; `plugin/install_mo2.py`
  puts it into `NVSE\Plugins\Tweaks\MenuConfig\`), `plugin/test/test_stub.cpp` (switch off: nothing changes;
  switch on: each value replaces its key; the zooms keep the aim FOVs; a missing section), `plugin/README.md`,
  `kVersion` 51.
- The names and descriptions on the page are English (the mod is published).

| Step | Lane | What | Check |
|---|---|---|---|
| C0 | middle | The copy of the list's INI into `[NoDelete] MU Settings`, then the probe | the four answers written here |
| C1 | middle | Version 51 built and installed, the JSON in place | the stub tests; the version line in `NVCombat.log`; the page shows seven sliders |
| C2 | Arca, in ordinary play | Sets the sliders, looks after unpausing, in a fight, at a jog and a sprint | Arca's word |
| C3 | light | Arca's final values also into `NVCombat.ini` (`tools/nvc_ini.py`), `MODLOG.md` entry | |

### State of C0 and C1 (2026-12-28, middle lane; done, tried in the game the same evening)

Done:

- C0, the copy: the list's `nvse_stewie_tweaks.ini` is in `[NoDelete] MU Settings\NVSE\Plugins\`, equal to the
  source (SHA-256 starts 6DD741A4), and wins in the needs-on profile. The profile `[NoDelete] MU Hardcore
  Performance` uses the same mod, so later slider values are shared with it.
- C1: version 51 built, host test and the stub test's three parts passed. The DLL (SHA-256 starts AF5336AC) and
  `NVCombat.json` (A75AAF8E, the final page with its seven sliders, used as the probe too) are in
  `[NoDelete] MU NVCombat`. The switch starts off, so by the design the camera is the one of `NVCombat.ini`.
- Backup from before the install: `C:\Modlists\_backup\20261228-before-v51` (the mod, the profile with its saves,
  the INI, `overwrite`, the game folder's logs). To go back, copy its `MU NVCombat` over the mod.

The four answers, read from the code of `nvse_stewie_tweaks.dll` with its symbols; what the game showed is under "In the game":

1. A slider is a float when its `internalName` starts with `f`; the limits are read as floats, negative ones too.
   A top-level `internalCategory` names the switch's section. The JSON files are read at each opening of the
   menu. What `external` does was not traced.
2. Only changed values are written, and only when the menu closes, with six decimals. They go to the first file
   of `Tweaks\INIs` that already holds the key, else to `nvse_stewie_tweaks.ini`. The menu then says that the game
   must be restarted; for these sliders that is not needed. The values act at unpause.
3. A missing key shows as 0 and is created when it is changed. So the plugin writes the missing keys at game
   start, with the values of now and `bEnable` 0.
4. The copy in `[NoDelete] MU Settings` wins, so the writes should land there.

The list that was left, done on 2026-12-28 (results under "In the game"):

1. Start the game in the needs-on profile (`tools/fnv_drive.py`; a scripted start moves logs and can lose
   `loadorder.txt`, a copy is in the backup). Check: the version 51 line and "menu sliders: N missing keys
   written" in `NVCombat.log`; the page shows seven sliders; a slider move changes the INI only when the menu
   closes, in the MU Settings copy; the list's own INI keeps the hash above.
2. First-person FOV at 80 and 100: aim zoom and a scope in the frame log (`[Debug] bLog` = 1, afterwards 0). A
   side effect takes the slider out, and that is written here.
3. `bEnable` = 1 in the MU Settings copy, so that the sliders act at once for C2.
4. `tools/final_freeze.py verify` against `freeze-20261224`; the in-game result here and in `plugin/README.md`; a
   `MODLOG.md` entry. No commit. Then C2.

In the game (two starts, 22:59 and 23:09, needs-on, Kate's Autosave 5, god mode, nothing saved):

- Start: `NVCombat 51` in the log, "menu sliders: 8 missing keys written" (the switch and seven values). The page shows the switch and the
  seven sliders with the right values; Height and the drawn distance take negative values.
- Writing: nothing while the page is open. When it closes, only the changed keys, into the copy in `[NoDelete] MU Settings`. The list's own
  INI kept 6DD741A4. The list's autosave counter (`_iAutoSaveIndex`) is in the same file, so its write time also changes with autosaves.
- The switch turned on in the pause menu acted when the game went on, without a restart. Values are kept over a new start.
- With a pad connected the menu has no mouse cursor. Keyboard: Ctrl+F, type `nvcomb`, Enter; Shift+Right goes to the sliders, Up and Down
  choose one, Left and Right move it by 5 % of its range, Page Up and Page Down by 20 %; Tab goes back. The pad's own buttons for
  this were not tried.
- First-person FOV at 90, 80 and 100, frame log. 10mm SMG, Sniper Rifle (00004353), scoped Hunting Revolver (0008F214; at 100 only), aimed
  with the mouse: at rest the slider's value, at the sights the engine's (70, 25, 35) each time, no jump between, the arms' FOV the same.
- Aimed with the pad (Arca), the Sniper Rifle and a Civilian Sniper Rifle get B42 Optics' lens. B42 sets the weapon's sight FOV to 90, so the
  engine does not zoom and the slider's value holds around the lens. The lens has a camera of its own whose FOV comes from
  `fDefaultWorldFOV`, which NVCombat does not write (`ln_B42Optics.txt`, "PROJECTION PRECALC"): by its code the slider does not change
  the magnification. NOT measured: the three pictures have different views, and the one at 100 is of another gun. The slider stays. Its
  description now names the edge round the lens (`NVCombat.json` 04CA1174; this text has not been seen in the game).
- The engine's own scope picture (scope flag 1) never came up, so that branch is not tried in the game.
- One crash, 23:07:12, first start: access violation in the game's heap (0x00AA9BF6), in the same second as `player.equipitem 0008F21C`
  (Anti-Materiel Rifle, added by console 3 s before). NVCombat is not on the stack. Cause not known; not repeated with other guns.
- Now: `bEnable` = 1 with the start values, `[Debug] bLog` = 0, `NVCombat.ini` as before the start (92EE38BC). Saves and profile lists equal to
  the backup. `final_freeze.py verify`: 10 differences, all expected (Mags' face and the two repairs in the lists, the DLL, the INI, the
  JSON, the Tweaks INI copy, Death Counter, `archives.txt`, which was empty before the start). Logs, pictures and frame logs:
  `C:\Modlists\_backup\20261228-v51-game-runs`.

Next: C2. To look at there: whether the magnification in a lens changes with the first-person slider.

C2 and C3 done 2026-12-29 (`MODLOG.md`, "Camera set by Arca"): Arca's values and the aim framing are in the installed `NVCombat.ini`.
H1 to H3 of Part 3 are done too (below). Next: H4.

## Part 3. Health pass (after Parts 1 and 2 are judged)

| Step | Lane | What | Pass |
|---|---|---|---|
| H1 | middle | Records: every form reference of the plugins made or changed since `freeze-20261224` resolves (`MU Mags Player Face.esp`, the changed `Mod Delivery.esp` and `Quick Select Throwables.esp`), and no later plugin overrides their records (`tools/esp_records.py`, `tools/esp_overlap.py`). xEdit's "Check for Errors" over the whole load order, started through MO2, if it can be run without hand work; its findings in the list's own plugins are written down, not repaired | no unresolved reference in the three plugins |
| H2 | middle | Load order: nothing is sorted. `MU Mags Player Face.esp` last, the two repaired plugins in the places of the ones they replace; `plugins.txt` and `loadorder.txt` agree; the plugin count | as stated |
| H3 | middle | `tools/final_freeze.py verify` against `freeze-20261224`: every difference is one of the expected ones (the three mods of 2026-12-27 and 28, `NVCombat.ini`, version 51's DLL and JSON, `nvse_stewie_tweaks.ini` in `[NoDelete] MU Settings`, the presets and builds moved, the two unticked preset mods, Death Counter) | no other difference |
| H4 | Arca's ordinary play, then light | Crashes: the grab key's and the equip queue's repairs are not tried in the game yet. Every new crash log is read (middle). Known and not repaired: Dynamic Interaction Prompts with SUP's HUD bar (2026-12-23), ShowOff's `GetCompassTargets` under M.U.X. (2026-12-24). The word of `docs/feature-plan.md` (F13) stands: a second crash of one kind before anything is done | play hours without a crash of the two repaired kinds, written in `MODLOG.md` |
| H5 | light | A new freeze, `final_freeze.py make`, once H1 to H4 pass, and a backup of the profile folder | `summary.txt` |
| H6 | light | The commit at the publish step: `MODLOG.md`, `fixes/mags-player-face`, `fixes/mod-delivery-grab`, `fixes/quick-select-throwables`, `fixes/player-faces`, this file. Pictures are ignored by git; look at `git status` before the commit so that no Dragbody file is in it | |

### H1 to H3, done 2026-12-29 (middle lane): passed

Evidence and scripts: `reference/wildcard/modern-into-needs-on/health-20261229/` (ignored by git).

- H1, the three plugins: 154 distinct form references (281 uses). All resolve but one, 000014 (PlayerRef), which the engine makes itself.
  None of their own records is held by another plugin and none is a master of another plugin. The masters of all 240 plugins are active and
  load before them. `Mod Delivery.esp` also carries 7 records of the game (4 CELL, 2 REFR, 1 WRLD); later plugins win 2 of the cells and the
  world record. The repair moved only a block inside one script, so this is the same with the list's file.
- H1, xEdit: run without hand work, but not through MO2: FNVEdit 4.1.5f read copies of the 240 winning plugins in a scratch folder, so
  MO2 did not rewrite the profile. A script calls xEdit's own `Check` on every element. All 240 are loaded, 230 checked (153,990 records); the ten
  official masters are not checked. A copy with one reference broken on purpose was reported. The three plugins: no error.
- xEdit's findings in the list's plugins, 55 lines in 29 records, not repaired:

| Plugin | Lines | What |
|---|---|---|
| `UncannyValleyResearch.esp` | 10 | navigation mesh info names 5 meshes that do not exist |
| `S6S Perks.esp`, `New Blood.esp` | 12 | a perk condition with an empty item |
| `Better Brotherhood.esm` | 9 | packages aim at a reference that is not persistent |
| `vegasglow.esp`, `Lucky 38 Light Pollution Clip fix.esp`, `Freeside and Strip Wall Replacers.esp`, `Classic Music Re-Integrated.esp` | 14 | unknown flag bits |
| `DragbodyMerge.esp` | 3 | an NPC's faction does not exist (0010596B); two NPCs without a class (0011B15A, 0011B15C) |
| `MeshReplacerBilliards.esp` | 3 | statics as items of a container |
| `More Rads In The Ass.esp` | 2 | a perk condition names a script variable that is not found |
| `NVMIM - YUP Patch.esp` | 1 | a placed object (00166267) whose base does not exist |
| `Titans of The New West.esp` | 1 | an enchantment with an empty effect |

- H2: 240 active plugins; `plugins.txt` and `loadorder.txt` agree. Against the frozen files the only change in each is one added line,
  `MU Mags Player Face.esp`, last. `Mod Delivery.esp` (index 204) and `Quick Select Throwables.esp` (174) are at their old places, and the
  repaired files win.
- H3: 12 differences, all explained. Two were not in the table above: `gr_zzz_MU_LensScopes.txt` and `ln_0_MU_LensFlags.txt`, from the lens
  work of the same day (`docs/b42-lens-plan.md`, sitting 9). The other ten are the DLL, the INI, the JSON, the Tweaks INI copy, Death Counter,
  `archives.txt` (0 bytes), the three list files and the comparison line made from them. `modlist.txt`: four mods added (the three and
  `MU Lens Model Fixes`), the two preset mods unticked. `verify` does not look at the presets; read apart: only Wyatt and Dakota are left.

Next: H4, Arca's ordinary play. H5 has to name the lens mod and its two scripts among the expected changes.

## Not to be touched

- The list's own mods: no file of theirs is edited or deleted; ticks change only in the needs-on profile.
- Saves, in every profile.
- `DragbodyMerge.esp`, `MU Dragbody Patch.esp`, and records 0x800 to 0x806 of `MU Mags Player Face.esp`.
- The release INI's camera values (`plugin/NVCombat.ini`: 90 / 38 / -15 / 179).
- The other profiles.

## Open questions for Arca

1. The picks of P2, after the gallery.
