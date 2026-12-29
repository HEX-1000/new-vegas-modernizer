# NVCombat 0.51.0

An xNVSE plugin (one DLL) for Fallout: New Vegas 1.4.0.525. It adds an over-the-shoulder third-person camera with
an aim camera, movement with weight and turning, NPC group tactics, fighters who fight to the end, knife men who
hide from your gun, NPC sight by light, rivals who come back, a rumble filter for the pad, and a guard against one
load crash. Every part has its own switch in `NVCombat.ini`.

Source, designs and the full work log: https://github.com/HEX-1000/new-vegas-modernizer (the `plugin` folder).

## Where it was played

NVCombat was built for and played only inside the author's copy of the FNV Wild Card modlist (240 plugins). It
has not been run without that list. By its source it needs only the game at 1.4.0.525 and xNVSE; the parts below
that also use another mod say so. If you run it in another setup, `NVCombat.log` (below) shows what it found and
what it patched; a report with that log helps.

## Changes in 0.51.0

The DLL is version 51. Nothing in the fights, the rivals or the movement changed, and with the new switch off the
camera is 0.50.0's.

- Camera sliders in the pause menu: Settings, Tweaks, "NVCombat camera". They need lStewieAl's Tweaks, whose menu
  shows them (tried with 9.70 only). The switch starts off. Turn it on, and seven sliders set the third-person distance,
  the distance with a weapon drawn, the movement effect, the third-person FOV, the first-person FOV, the side and the
  height. A change acts when the game goes on after the pause menu. The Tweaks menu says that the game must be restarted;
  for these sliders that is not needed.
- If the camera stands too close behind your character in a fight, raise "Distance with weapon drawn". The value of
  `NVCombat.ini`, -15 times a movement effect of 2, brings the camera 30 units closer when a weapon is out.
- The first-person FOV is new and has no key in `NVCombat.ini`. The view while aiming, the arms and the Pip-Boy stay as
  they are.
- While the switch is on, the sliders take the place of `[Camera] fRestDistance`, `fRestFOV`, `fRestSide`, `fRestHeight`
  and `[Dynamic] fStrength`, `fDrawnDistance` in `NVCombat.ini`. `[Camera]` and `[Dynamic]` must be on for them. The view
  while aiming stays the one of `NVCombat.ini`: its FOV, side and height are not on the page.
- The slider values are in the section `[NVCombat Camera]` of `nvse_stewie_tweaks.ini`. NVCombat adds that section at the
  first start with the values of `NVCombat.ini`, and writes nothing else into that file.

With B42 Optics' scopes the first-person FOV also holds around the lens. The game's own full-screen scope was not tried
with the slider.

Saves: 0.51.0 reads and writes the same rival record as 0.50.0, so you can change between the two in both directions.
To go back to an older release, see "Saves, and going back to 0.41.0" below.

## Changes in 0.50.0

The DLL is version 50 (versions 42 to 49 were not released on their own). New is the section `[Tactics]`; `[Rival]`
and one key of `[Sight]` changed. The other sections are as in 0.41.0.

- Knife men hide from a drawn gun. In 0.41.0 a man with a knife ran at you across open ground. Now he goes to ground
  you cannot see while your gun points at him, and comes on when it turns away. He rushes when you are within 1200
  units (about 17 m), when he is hit, when another knife man of his gang is already at you, or when his patience is
  over. Men with grenades or throwing weapons in hand do the same. It holds against NPCs who aim at him too.
- Each gang fights in one of four ways, drawn when it first meets you: Run (hide, and come when the gun turns away),
  Creep (come nearer from hidden place to hidden place), Round (the same, but round to your side) and Wait (lie low
  near you and rush together). In the last three ways a knife man hides as soon as you, gun drawn, can see him, wherever
  the gun points. Who they are sets how often each way comes up: Fiends lie in wait more often than NCR troopers do.
- A short gun closes in before it fires. A man with a pistol, a shotgun or a flamer comes nearer until twice his
  weapon's own range and does not fire beyond four times that range (`bRange`). Rifles are as before in practice.
- A man whom the game sends round your flank and who finds no cover there gets a place on your side to shoot from.
  Before, he dropped the flank. Some men with a short gun go round on their own.
- A man who got away leaves the map also when the game ties him to a switch. Many placed men are switched on and off
  together with another object of the world, and the game refuses to take such a man out alone. In 0.41.0 he stayed at
  his place, often crouched there, until his rival returned (`[Rival] bParentedAway`, see "Limits").
- A rival who got away in a walled yard that the game keeps as a small world of its own (the yard outside Vault 3)
  returns in the Mojave. In 0.41.0 he waited for that yard.
- Rivals come with more men: 2, 3 and 3 for a gang, 4, 5 and 5 for a faction, at the first, second and third return
  (1, 2 and 3 before).
- Rivals can come from 20 groups instead of six gangs: the NCR, the Brotherhood, Great Khans, Kings, mercenaries and
  others. Only a man who would attack you on sight becomes one. A man of a faction that is friendly or neutral to you
  does not, also when you shot him first.
- Your character notices far enemies outdoors at the same longer range at which they see you
  (`[Sight] bPlayerLooks = 1`). In the author's plays enemies then showed on the compass from farther away.

### Limits

- On ground without a hidden place within 1500 units a knife man has nowhere to go. He crouches where he stands while
  your gun points at him, and otherwise comes at you as before.
- Hiding works by refusing his blows, so that the game picks another action. Under two of the game's own goals (guard
  a place, use an item) a man can still walk toward you while he counts as hiding.
- High ground is off (`bHighGround = 0`). The rule sends riflemen up to a higher place that has a view of you. In the
  author's two long plays 64 searches found no such place, so it did nothing.
- `bParentedAway` was tried in one test start: the man was put away, a load switched him on again, and the plugin put
  him away again a second later. The author's long play with it met no such man. What another mod's switch does to a
  man who is held away was not tried. If something switches the same man on again more than five times within ten
  minutes, the plugin leaves him in the world. `bParentedAway = 0` gives 0.41.0's rule back.

### Saves, and going back to 0.41.0

Saves made with the earlier releases load in 0.50.0 with their rivals.

The other way the rivals are lost. 0.50.0 writes its rival record in a new version (a party can have six men), and
0.41.0 does not read it: a save made with 0.50.0 has no rivals in 0.41.0, and `NVCombat.log` says "rival load: the
record (version 2, ...) is not understood; no rival is read". This is so for every save made with 0.50.0, whether or not
a man is held away. NVCombat keeps nothing else in the save. A man who had been put away stays away unless the game
switches him on again. To go back, install the whole 0.41.0 zip, not the DLL alone, because 0.41.0 cannot read all of
the new INI and the new rivals table. Keep a save from before the update if your rivals matter to you.

## Changes in 0.41.0

- Fighters no longer run from a fight because the odds are against them (`[F10] bNoGiveWay = 1`). A fighting man fights
  to the end; badly hurt, he moves to cover or to an ally near him and fights on from there. Civilians, brahmin and
  critters (`sGiveWayKinds`) and Cowardly men still run, as does a man whose script tells him to.
- The weak man's escape. When a gang that had at least three men has lost a third of them and still has two or
  more, its weakest man (the poorest weapon, armour and health) may break off. He runs through a door, to his home
  if it is far from you, or to a point 3000 units beyond him. Once he is out of your view and 3500 units away he
  got away: "A {kind} got away from you. This is not over." and he becomes a rival who comes back. One escape at a
  time, at least 300 seconds apart (`fEscapeChance`, `fEscapeGap` and the keys after them).
- A man who got away but is still in the world keeps away from you until his rival returns. If you come within 1000
  units of him and he has nowhere to run, he fights (`iEscapeStay`, `fCornerNear`). If he dies before his return, a
  message says so: "The {kind} who got away from you is dead."
- Rivals return a quarter of a game day to three game days after the escape, with half a game day between two returns.

0.38.0 made the rivals independent of Stewie's Tweaks: version 37 started them only when the game's function at
0x4839C0 held the code Stewie's Tweaks writes there with `[Inlines] bMisc = 1`.

## Players of FNV Wild Card 5.8

FNV Wild Card 5.8 ships Stewie's Tweaks 9.70 with `[Inlines] bMisc = 1`. In 9.70 that setting replaces one of the
engine's list tests with code that can call a list empty when it is not, so some lists can come out short while
the game loads its data. In the author's copy the player then, in some starts, could not draw a weapon. This is not
NVCombat's fault, and NVCombat does not change it. The DLL of Stewie's Tweaks 10.05 holds the right test (read in
the file; 10.05 was not run in the author's copy). The cause, the
measurements and how to check your own game:
https://github.com/HEX-1000/new-vegas-modernizer/blob/main/docs/findings/list-empty-test.md

## Requirements

- Fallout: New Vegas 1.4.0.525 (the plugin checks the runtime version and does not load on another).
- xNVSE 6.3.10 or later.
- Optional:
  - JIP LN NVSE: rivals get their names and their order to walk toward you through two JIP commands
    (`SetRefName`, `TravelToRef`). Without JIP the rivals still come back, without a name and without that order.
  - Stewie's Tweaks: reads `NVSE/Plugins/tweaks/inis/NVCombat_Tweaks.ini`, which stops the mouse wheel from
    changing the camera distance or the view. It also shows the camera sliders in the pause menu
    (`NVSE/Plugins/tweaks/MenuConfig/NVCombat.json`). Without it both files do nothing and there are no sliders. No other
    part of NVCombat depends on Stewie's Tweaks.
  - A sprint mod (Enhanced Movement in the author's list): the dynamic camera's sprint pose reads speeds above
    the run speed, which the game alone does not reach.
  - A gamepad, for the rumble filter and the turn by the stick's angle.

## What it does

All values are in `NVSE/Plugins/NVCombat.ini`, with comments. The game reads the file again when it changes, so
most values can be tuned while the game runs. Set a section's `bEnable` (or `bOn`) to 0 to turn that part off.

- `[Camera]`: the third-person camera over the right shoulder (FOV 81, side 55, height -22, distance 100).
  `fShotMaxDegrees` 60 lets the game turn a shot from the weapon to the point under the crosshair, so shots land
  on the crosshair at close range. These four values, and two of `[Dynamic]`, can also be set by the sliders ("Changes in
  0.51.0").
- `[Aim]`: the aim camera. Aiming in third person brings the camera close behind the shoulder and zooms, with
  heights by weapon class (pistol or rifle) and stance (standing, sneaking, sneak walk). Needs `[Camera]`.
- `[PowerArmor]`: in power armor the aim camera moves further out and back, so the shoulder plate does not cover
  the picture.
- `[Dynamic]`: small changes of the camera by state (weapon out, sneaking, sprint) and by travel (the camera
  trails your movement). Fades out when you aim.
- `[Move]`: the walk and run speed of people (walk 119, run 266 units per second at SpeedMult 100).
- `[Weight]`: your character speeds up and slows down instead of starting and stopping at once.
- `[Agility]`: speed, start and stop change with Agility.
- `[Turn]`: in third person the body turns toward the direction of travel while the view stays where you point
  it; on aim or attack the body comes back to the view. On a pad the stick's angle sets the direction. After a
  knockdown the view stays where it was.
- `[Squad]`: the game has group tactics (fall back, advance, flank) that it never runs; this lets them run. A
  group flanks before it advances; you may get a message when a flank starts (Perception 7, Survival 50 or
  Intelligence 8). Men who flee go home, remember a lost fight, and take up the fight again from where they
  fled. A fight a quest script starts is left to the game until the first hit.
- `[F10]`: the flight decision. Each NPC weighs his side against the enemies he knows, with an error set by his
  Perception, Intelligence and level, and a nerve set by his kind and confidence. With `bNoGiveWay` 1 only
  civilians, brahmin, critters and Cowardly men give way when the odds are too poor; fighters fight on, and badly
  hurt they move to cover or an ally. The weak man's escape (see "Changes in 0.41.0") is the one way a fighter
  breaks off. Robots and turrets always fight. The kinds come from `NVCombat_F10.txt`.
- `[Tactics]`: how men with knives and men with short guns come at you (see "Changes in 0.50.0"). Every rule has its
  own switch: `bMeleeHold` for the hiding (`bHoldSight`, `bHoldThrown`, `bGround`, `bPatterns`, `bHops` and `bHoldSeen`
  build on it), `bRange` for the short guns, `bFlankPlace` and `bFlankShort` for the flank, `bByKind` for the
  differences between groups. People only, not your companions. Needs `[F10]`.
- `[Sight]`: an NPC outdoors who has you in his line of sight sees you from further away: 5 times the game's
  range in full daylight, 2 times in the dark, a straight line between. Your character notices NPCs at the same
  longer range (`bPlayerLooks`). Hearing and interiors stay as the game has them.
- `[Rumble]`: pad rumble by kind. Hits, blocks, explosions, melee and lock picking rumble at 1.5 times the
  game's strength; the rumble of each shot, of scripts and of other plugins is dropped; your death rumbles. The
  game's own Rumble setting must be on.
- `[Rival]`: a nameless man who got away from you in his escape comes back a quarter of a game day to three
  game days later along your trail, with a name, a better weapon and two to five men; at his third return he
  does not run. Names, weapons and texts come from `NVCombat_Rivals.txt`. Needs `[Squad]` and `[F10]`.
- `[Fix] bSet3DGuard`: a guard against a crash at a save's load that the author's list met (the game wrote a
  reference's address past the end of a plain node).

The `[Debug]` and `[Probe]` sections and every `bLog` key are for measurement; they are off.

## The tables and other mods

`NVCombat_F10.txt` gives NPC and creature bases a kind for the flight decision and the kinds their ways of fighting,
and `NVCombat_Rivals.txt` lists the groups, names and weapons of rivals. Both name bases by plugin file name and form ID. A row whose plugin is not
loaded is skipped and counted in `NVCombat.log`; an NPC without a row gets the default kind.

Of the F10 table's 7135 base rows, 6454 are in `FalloutNV.esm` and the four story DLCs. 726 rows of the two tables name records of
21 plugins of other authors from the author's list (file name and form ID only; no content of those plugins is
in this mod): `TLD_Travelers.esm`, `Functional Post Game Ending.esm`, `Faction Wasteland Presence.esm`,
`Mojave Wildlife (Vanilla-Style + No Chanced).esp`, `Mrhouseassasins.esp`, `VanGraffOverhaul.esp`,
`VanGraffOverhaul.esm`, `Lone Star.esm`, `FreePostMojave.esm`, `BR_MeatPrepAnimations.esm`,
`UncannyValleyResearch.esp`, `Better Brotherhood.esm`, `TGMIO.esm`, `DragbodyMerge.esp`,
`DMs HiddenValleyRedux.esm`, `Vanilla Enhancements.esm`, `The Town of Vice - A Gomorrah Overhaul.esp`,
`The Sink Redesigned.esm`, `New Blood.esp`, `JIP Companions Command & Control.esp`, `Goodies.esp`. None of them is
needed.

## Other camera mods

Use one third-person camera mod. NVCombat writes the game's camera settings every frame while `[Camera]` is on;
another mod that writes the same settings (Advanced 3rd Person Camera, for example) fights it. Turn the other mod
off, or set `[Camera] bEnable = 0` (that also turns off `[Aim]`, `[PowerArmor]` and `[Dynamic]`).

NVCombat patches these places of the game's code: the camera rotation and world FOV calls in the camera update,
16 calls of the game's FOV function, the walk and run speed formulas and the animation's speed reads, the
player's turn and its mover, the sight formula, the group strategy update and the flank and ambush start tests, the flight
tests and the flight place, the attack costs, the firing ranges, the cover search and the flank role, the hide action,
the rumble function, and one call in the load. Where another
plugin already hooked one of these calls, NVCombat calls that hook after its own work instead of replacing it;
`NVCombat.log` names each place and its owner ("patched, chained to it"). If a place is not what the plugin
expects, it is not patched and the log says so.

## Install

With Mod Organizer 2: install the zip as a mod and enable it.

By hand: unpack the zip into the game's `Data` folder, so that `Data\NVSE\Plugins\NVCombat.dll` exists.

The game writes `NVCombat.log` in the game's folder (beside `FalloutNV.exe`) at every start: the version, the
settings, each patched place and any fault.

## Uninstall

Remove the mod (MO2) or the files of the zip. The section `[NVCombat Camera]` stays in `nvse_stewie_tweaks.ini`; without
NVCombat nothing reads it, and you can delete it.

Rivals: NVCombat keeps its rivals in its own record in the save's co-save (the `.nvse` file); with the DLL gone
nothing reads that record. A man who had been put away after his escape stays disabled in saves made before
the removal (one whom the game ties to a switch can come back at a load), and a rival who is in the world keeps his gear but loses his name when the game is loaded.

Camera and movement: one player reported that after removing NVCombat in the middle of a game, the save they went
on with had broken camera and movement (first person showed the character's own shoulder and hat; in third person
the character did not face the camera's way, the keys walked the wrong way and the mouse look was fast and
erratic), while a save from before the install was fine. The cause is not known yet. Until it is, keep a save from
before you install NVCombat.

## Credits

- Modern Camera (xNVSE) 2.1, MIT: engine facts and two techniques; details and its licence notice in
  `NVCombat_THIRD_PARTY.md`.
- xNVSE and JIP LN NVSE: read for engine facts; no code of either is in NVCombat.
- The authors of the FNV Wild Card list and its mods, the setting NVCombat was made in.

## How it was made

The code, the tools and the documents were written by Claude (Anthropic) in Claude Code, models Fable 5.2,
Opus 5.5 and 5.6, and Sonnet 5.5 and 5.6, working under the author's direction. The author set the goals, made the decisions,
and played every in-game test; the measurements and verdicts are in the source repository (`MODLOG.md`,
`docs/feature-plan.md`).

## Licence

MIT (`NVCombat_LICENSE.txt`).
