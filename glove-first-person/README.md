# First-person left glove

An MO2 mod, `[NoDelete] MU First Person Left Glove`, for the profile copy of FNV Wild Card. In first person the
player's left hand wears the armor's own glove with a weapon out and is the bare hand while the handheld Pip-Boy
is up. Without the mod the device's pose shows an armor's third-person glove close to the camera, where it
fills the picture's left side (`docs/media/glove-before-after.jpg`; "Why the gloves look that way"). Step G1 of
`docs/feature-plan.md`. Private use.

State on 2026-12-11: installed in the copy and tried in the game (`docs/feature-plan.md`, G1, "The swap, taken";
`MODLOG.md`, that day). The user played with it the same evening: works well. G1 is done.

## What the player sees

- An armor with a line in `TABLE`: with a weapon out or the device down, the armor's glove as the game drew it
  before; with the device up, the bare first-person hand of the body's sex. The switch follows the device's
  node, frame by frame, also inside the Pip-Boy menu.
- A record that draws its glove with a texture swap (Radiation Suit, Gecko-backed Leather Armor) keeps that
  texture in first person.
- Third person, other people, and armors without a line draw what they drew before.
- Raul's Mariachi Outfit (Dragbody): two bare hands and no arms in first person. The list as Dragbody ships it
  crashes there (see "Limits").

## The rule it uses

For the player's first-person body the game looks for `<model>1st.nif` beside each model it is about to draw,
and draws that file when it exists. Read in the exe image (`reference/fnv/probe/mem/`):

- 0x4ABAD0 puts an item's model into a body's slots. When the body is the player's first-person one (0x950B30:
  the body equals `player + 0x68C`), it calls 0x4AF950.
- 0x4AF950 cuts the model's path at its last dot, adds `1st.nif`, and asks the file finder for
  `Data\Meshes\<path>1st.nif` (0x456A20). On a hit, 0x4AFA20 makes the slot draw that path.
- An armor's add-ons take the same way: 0x6061B0 (the engine's own name in a message: `TESNPC::InitWornObject`)
  calls 0x480BD0 for the armor and then for each form of its add-on list, and 0x480BD0 calls 0x4ABAD0. The
  body's own hands do too (0x4AB250).

How the game attaches such a file (`docs/feature-plan.md`, G1, "The swap, the engine's two rules", and "The
sweep's three questions, decided"):

- 0x4AD4A0 makes a node for the slot, named `LeftHand <form ID>` after the add-on, only when the file's root has
  at least two children and the child at index 1 is a shape. Without it only the first skinned shape under the
  root is the slot's object; any other shape is attached under `Scene Root` and never removed.
- 0x4AF360 gives a shape with the skin flag (bit 10 of the shader's first flag word) the race's texture by the
  start of its name: `UpperBody`, `Arms`, `Pipboy`, `LeftHand`, `RightHand`. Another name is logged as "Bad
  skin name" and gets the body's texture.
- A shape whose name starts with `pipboyon` or `pipboyoff` is removed by the Pip-Boy test, and in the
  first-person body one that starts with `UpperBody`. When that leaves a skinned model with no shape and no slot
  node, the engine frees the model and then uses it (0x4AD290, 0x4AC1E0): the crash of Raul's outfit.
- A `1st` file gets none of its record's texture swaps (0x4ABAD0 replaces the slot's model object with a plain
  one that holds only the path). In the game's own files the swap goes by 3D index (0x48AFE0).

The game ships such files for the body's hands and the Pip-Boy glove (`lefthand1st.nif`, `righthand1st.nif`,
`femalelefthand1st.nif`, `femalerighthand1st.nif`, `lefthandpipboyglove1st.nif`,
`femalelefthandpipboyglove1st.nif`, all in `Fallout - Meshes.bsa`) and for no armor glove.

## What the mod holds

`build.py --install` writes 81 mesh files and two script files:

- 79 combined files (`combine.py`), one per line of `TABLE`: the glove's own shapes (names kept, the ending
  `:MUG1G<k>` added), and the bare first-person hand `LeftHand:MUG1` (hidden in the file) at index 1 of the
  root's children, so the engine makes the slot's node. The hand is the profile's winning
  `characters\_male\lefthand1st.nif` (`M`) or `femalelefthand1st.nif` (`F`); on 2026-12-11 both come from
  `[VO] [2K] Character Kit Remake - IVMB - T4`.
- Four of them hold a variant: a copy of the glove's shape with the record's swapped textures, named
  `<shape>:MUG1V<the record's six hex digits>` (Leather Armor's male and female glove for the Gecko-backed
  Leather Armor's add-on 00A59B, the Enclave Scientist's male and female glove for the Radiation Suit's 053367;
  `swaps.py`).
- One plain hand copy by the rule: a glove all of whose shapes are named `UpperBody...` has nothing the engine
  keeps, so its line gets the hand alone (Raul's left hand, `dragbody_nv/races/ghoulraul/f4ghoulhandl.nif`).
- One guard from `GUARDS`: Raul's right hand, `f4ghoulhandr.nif`, gets `f4ghoulhandr1st.nif`, a copy of the
  winning `characters\_male\righthand1st.nif`, so that the engine no longer frees and uses that model.
- `mod/NVSE/plugins/scripts/ln_MUGlove.txt` (run after every load by JIP LN's script runner) registers
  `mod/NVSE/user_defined_functions/MUGlove/frame.txt` with JIP's main loop callback. Every frame it finds the
  slot's node as the hand's first parent and sets bit 0 (hidden) of each child: the hand shown while the
  Pip-Boy's node is there and not hidden, else the glove; of a glove with a variant, the variant whose ending
  is the slot's record, else the base shape. It needs xNVSE and JIP LN, which the list has.

No plugin, nothing in a save. The meshes are made from the list's own mods, plugins and archives; none is kept
in this repository. `--status` compares the files with `mu_g1_manifest.json`, which the last build wrote into
the mod's folder.

### Which add-on models get a line

The rule since 2026-12-11 (`docs/feature-plan.md`, G1, "The gaps tool's 15 lines, decided", a): a left-hand
add-on model gets a line when a playable armor reaches it through its winning add-on list, the file is found,
it is not the body's own hand (a model under `characters/`), at least one of its skinned shapes names a
skeleton root, and no armor with the power armor flag reaches it. `M`, or `F` for a model only females draw.
`tools/g1_table_gaps.py` applies the rule to every active plugin of the profile and prints a `LINE` for a model
that should have one; on 2026-12-11 it prints none (`reference/wildcard/g1/swap/table_gaps.txt`).

Two models fail the last two tests and have no line:

- `armor/metalarmor/m/glovel.nif`, Metal Armor's male glove (the list's `[ESP] [FOMOD] [1k] skinned mesh
  improvement mod`; seven armors): its skin names no skeleton root. A man in Metal Armor and its relatives has a
  bare left hand in first person with a metal bracer on the forearm, with a weapon out and with the device up,
  as with the mod off.
- `armor/pave/t45pasalvagedncr/glovel.nif`, PAVE's salvaged NCR gauntlet: Scorched Sierra Power Armor reaches
  it. NCR Salvaged Power Armor and Van Graff's salvaged armors use the same gauntlet without the flag; they
  stay as power armor: the gauntlet curls around the device, as in all power armor.

The 23 playable armors that take a hand slot with their own model (no add-on list) are left as they are: the
hand is part of the outfit's mesh.

## Use

    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance Needs On" --status
    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance Needs On" --install
    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance Needs On" --plain
    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance Needs On" --off

`--install`, `--plain` and `--off` need MO2 and the game closed and keep a copy of `modlist.txt` in
`C:\Modlists\_backup\`. `--plain` is the step back: the plain hand copies of 2026-11-29 for every line (the bare
hand also with a weapon out), the guard, no script. `--off` switches the mod off; Raul's Mariachi Outfit then
crashes again.

After an update of the list, run `--status` and `tools/g1_table_gaps.py`. A file shown as "differs" was built
from another hand or glove than the profile has now; `--install` builds it again. A `LINE` from the gaps tool
is a model the rule gives a line to and `TABLE` lacks.

## Seen in the game

2026-11-29 (the plain copies, `reference/wildcard/g1/`): the game takes the files, male and female; the hand's
skin matches the forearm in Leather Armor, with a sharp seam at the wrist close up (`arm/on_leather_varmint.png`).

2026-12-11 (the swap, `reference/wildcard/g1/swap/`; bits read by console):

- The Radiation Suit's glove keeps its light texture with a weapon out (`t3_*`); no frame shows the glove and
  the device together in a 60 fps capture of an opening and a closing.
- The sweep of 52 armors (`t3s/`, `t3s_sheet_*.png`): each armor's own glove with a weapon out, the bare hand
  with the device up.
- The last session (`t4/`, `t4_bits.txt`, `t4f_bits.txt`, `t4g_bits.txt`): Raul's outfit worn twice, no crash;
  Armor of the 87th Tribe and Roving Trader Outfit, whose Dragbody gloves were missing from `TABLE`, now swap;
  Brotherhood Armor, Metal Armor, Reinforced, Tesla Armor (`ArmorMerge.esp`) and Composite Recon Armor (PAVE)
  show their glove with a weapon out and the bare hand with the device up.
- As a woman (`player.sexchange`, not saved), five armors: Radiation Suit, Gecko-backed Leather Armor and
  Leather Armor swap as for a man, from the female files (the variant in the first two); Vault 34 Security
  Armor swaps too; Metal Armor see "Limits". The other female files were not worn in the game; they pass the
  build's checks only.

## Limits

- Pieces beside the bare hand with the device up come from the outfit's own body mesh, not the glove: Lab
  Technician, Merc Charmer, Roving Trader, Raider Blastmaster, Merc Veteran, Revolutionary Road (a dark sleeve),
  Formal Wear (a white cuff), NCR Trooper Armor, Legion Explorer Armor (wraps), Composite Recon Armor (a dark
  cuff). In the four of 2026-12-11 the slot shows only `LeftHand:MUG1` with the device up.
- Metal Armor as a woman: `armor/metalarmor/f/glovel.nif` has a line, and the game does not load it: no slot
  node, `LeftHand:MUG1` not found, a bare hand with a bracer as for a man. Why is not known.
- PAVE's recon glove has no female model; what a woman draws there was not looked at.
- Vault 34 Security Armor's male and female files give their glove the same shape name, so the bits do not show
  which file a woman drew.
- Power armor: the gauntlet over the device, as before the mod.
- Raul's Mariachi Outfit: two bare hands and no arms in first person, since every shape of the outfit's body is
  removed there. With `--off` the outfit crashes the game when the player wears it in first person.

## Why the gloves look that way (found 2026-11-29)

Nothing deforms. The game draws each glove as its file says: a drawing made outside the game with the plain
skinning rule lies on the game's pictures (`tools/fp_pose.py`; `reference/wildcard/g1/offline/drawn_vs_game.png`).
The held pose puts the hand about 26 cm from the camera, and a third-person glove is larger than the bare hand
there and has far fewer vertices. The unmodded game never shows an armor's left glove on the player, because
`PipBoyGlove` takes the slot. So this mod does not repair a fault; it chooses what the first-person body draws.
`docs/feature-plan.md`, G1, "The cause" has the numbers.

## Decisions

- 2026-11-29, the user: the bare hand in the pose (`docs/feature-plan.md`, G1, "The verdict").
- 2026-12-11, heavy lane: the swap, so that a weapon shows the armor's glove again (G1, "The swap, decided"),
  and its three builds; Raul's guard and the two Dragbody lines ("The sweep's three questions, decided"); the
  rule for a line and 13 more lines ("The gaps tool's 15 lines, decided").

## Not known

- The seam at the wrist in the pose.
- Why the engine draws the body's hand for a glove whose skin names no skeleton root (one file, seen in three
  sessions, not read in the exe), and why a woman in Metal Armor does not get the female file's `1st` file.
- What the 23 armors with their own hand model show in the pose.
