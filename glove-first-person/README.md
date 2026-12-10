# First-person left glove

An MO2 mod of mesh files, `[NoDelete] MU First Person Left Glove`, for the profile copy of FNV Wild Card. It
replaces the left gloves that fill the picture's left side in first person when the handheld Pip-Boy is raised:
Leather Armor's first (`reference/wildcard/s4/arm/on_leather_compare.png`, deleted), and since the sweep of
2026-11-29 every armor glove of the game's own files that does so, power armor left out
(`reference/wildcard/g1/sweep_before_after.png`, moved; see `reference/DELETED.md`). The README's
glove picture is `docs/media/glove-before-after.jpg`. The test called them "blown up"; they are not (see "Why the
gloves look that way"). Step G1 of `docs/feature-plan.md`. Private use.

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

The game ships such files for the body's hands and the Pip-Boy glove (`lefthand1st.nif`, `righthand1st.nif`,
`femalelefthand1st.nif`, `femalerighthand1st.nif`, `lefthandpipboyglove1st.nif`,
`femalelefthandpipboyglove1st.nif`, all in `Fallout - Meshes.bsa`) and for no armor glove.

## What the mod holds

46 files, one per line of `TABLE` in `build.py` (about 20 MB). Each is named `<glove model>1st.nif` and is a
copy of one of two hands:

| For | A copy of |
|---|---|
| a male glove model, or a model both sexes share | the profile's winning `meshes\characters\_male\lefthand1st.nif` |
| a female glove model | the profile's winning `meshes\characters\_male\femalelefthand1st.nif` |

The gloves: Leather Armor (`LeatherArmorGloveL`, ARMA 00029387, drawn by 37 armor records), and from the sweep
the left gloves of the Enclave Officer Uniform, Enclave Scientist Outfit, Armor of the 87th Tribe, Sheriff's
Duster, Field Hand Outfit, Lab Technician Outfit, the three raider armors 02 to 04, NCR Ranger Patrol Armor,
Radiation Suit, Vault Lab Uniform, Vault 34 Security Armor, Ragamuffin Outfit, the three merc outfits, Raider
Painspike Armor, Roving Trader Outfit, the three wasteland settler outfits, Chinese Stealth Armor, Assassin
Suit, Stealth Suit Mk II and Marked Patrol Armor. Each add-on model counts for every armor that draws it
(`reference/wildcard/g1/left-addons.txt`). No line: Metal Armor and the body's own hand (they hold), power armor
(not decided), a female model that is the body's own hand.

So in first person the player's left hand in those armors is the bare hand, the mesh the Vault 21 jumpsuit
shows there. Third person, other people and the other armors draw what they drew before: only the first-person
body reads the new names. No plugin, no script, nothing in a save.

`build.py` makes the copies from the list's own mod folder (on 2026-11-28 both come from `[VO] [2K] Character
Kit Remake - IVMB - T4`); no mesh is kept in this repository. `TABLE` in `build.py` has one line per add-on
model; another glove that deforms gets a line there.

## Use

    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --status
    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --install
    python glove-first-person/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --off

`--install` and `--off` need MO2 and the game closed and keep a copy of `modlist.txt` in
`C:\Modlists\_backup\`. `--off` is the way back: the game then draws `glovel.nif` again.

After an update of the list, run `--status`. A file shown as "differs" is older than the hand it copies (the
update brought another body hand); `--install` copies it again.

`addons.py` lists the left-hand add-ons of the game's own armors with one armor to wear for each
(`reference/wildcard/g1/left-addons.txt`), for a sweep of the other gloves in the first-person Pip-Boy pose.

## Seen in the game (2026-11-29, `reference/wildcard/g1/`)

- The game takes the files: the bare hand holds the device in every armor with a line, male and female.
- With a weapon out the leather glove was right before the mod; with the mod the left hand is bare there too.
- The hand's skin matches the forearm's tone in Leather Armor; a sharp seam shows at the wrist close up
  (`arm/on_leather_varmint.png`).
- Five outfits still show a blown-up piece in the pose after the repair, from the outfit's own body mesh, not
  the glove: Lab Technician Outfit, Merc Charmer Outfit, Roving Trader Outfit, Raider Blastmaster Armor, Merc
  Veteran Outfit. A line in `TABLE` does not reach them.

## Why the gloves look that way (found 2026-11-29)

Nothing deforms. The game draws each glove as its file says: a drawing made outside the game with the plain
skinning rule lies on the game's pictures (`tools/fp_pose.py`; `reference/wildcard/g1/offline/drawn_vs_game.png`).
The held pose puts the hand about 26 cm from the camera, and a third-person glove is larger than the bare hand
there and has far fewer vertices. The unmodded game never shows an armor's left glove on the player, because
`PipBoyGlove` takes the slot. So this mod does not repair a fault; it chooses what the first-person body draws.
`docs/feature-plan.md`, G1, "The cause" has the numbers and the three candidates (the bare hand, the armor's own
glove, the list's remade Pip-Boy glove: `M` and `F` in `build.py`).

- Metal Armor has no line because the game shows the body's hand there already. Its glove's skin names no
  skeleton root, the only one of the 60 left glove models; the engine likely does not draw such a skin (one
  case, not read in the engine).
- The five outfits show their own `pipboyoff` shape (sleeve end, spike, straps, cuff), not a glove.

## The user's verdict (2026-11-29)

The bare hand stays, the mod as it is, and the five outfits stay as they are (`docs/feature-plan.md`, G1, "The
verdict", with what to do after a list update or a new armor).

## Not known

- The seam at the wrist; Metal Armor's hands in third person. Neither is needed for the verdict.
