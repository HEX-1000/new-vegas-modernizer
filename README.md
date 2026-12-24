# New Vegas Modernizer

![Third-person fight with three geckos: run, aim over the shoulder, shoot](docs/media/hero-gecko-fight.webp)

Mods and tools built for one copy of the FNV Wild Card modlist for
Fallout: New Vegas 1.4.0.525 (Steam, x86). The aim is in `SPEC.md`: the best New Vegas the engine allows, in
third and first person. Other games (Mafia: Definitive Edition among them) were measured as references for
single mechanics; none is copied.

Everything here was made for and tested in that one modlist copy. NVCombat, the xNVSE plugin in `plugin/`, is
packaged: [NVCombat 0.50.0](https://github.com/HEX-1000/new-vegas-modernizer/releases/tag/v0.50.0), also on
[Nexus Mods](https://www.nexusmods.com/newvegas/mods/100983) (the DLL, its
INI and tables; install notes in the zip's `NVCombat_README.md`). The other parts are source only: several patch
other authors' mods that you need to own and install yourself.

The played profile is the copy's Hardcore Performance profile with the hardcore needs on (`[NoDelete] MU Hardcore
Performance Needs On`), this repository's mods, and from the list's Modern Mode profile the interface (M.U.X.),
the sights (B42 Optics in place of PSRO), Real Time Reflections and Feminine Sound Variants. It was confirmed in a
play session on 2026-12-16 and is frozen; the plan and every check are in `docs/modern-into-needs-on.md`.

## A fault found in the list

FNV Wild Card 5.8 ships Stewie's Tweaks 9.70 with `[Inlines] bMisc = 1`. In 9.70 that setting puts a faulty
"is this list empty" test into the game, and lists can come out short while the data loads. In this copy the
player then, in some starts, could not draw a weapon. The note
[`docs/findings/list-empty-test.md`](docs/findings/list-empty-test.md) has the two byte runs, the measurements,
how to check your own game and the remedies; the DLL of Stewie's Tweaks 10.05 holds the right test. The played
profile carries the project's own remedy, `zMUAnimList.dll` (`plugin/README.md`, last section).

## In the game

All clips are from test and play sessions in the modlist copy, cut without sound. `tools/make_readme_media.sh` makes them
from the original captures, which are not in the repository.

**Over-the-shoulder aim (NVCombat).** Walk, draw the pistol, aim, swap the shoulder.

![Over-the-shoulder aim with a pistol](docs/media/aim-camera.webp)

**NPC squads (NVCombat, F10).** Four Powder Gangers against two NCR troopers. The gang weighs its side's strength
against the other side's; when the ratio drops under the threshold, the group falls back.

![Powder Gangers fall back from two NCR troopers](docs/media/squad-fallback.webp)

**Night fight (NVCombat).** A trailer park at night, an assault rifle against fire geckos and other creatures,
played on a pad. The two lines at the top left are NVCombat's: a Fiend who got away will come back as a rival
("A Fiend got away from you. This is not over."), and a group has started to move round the player's flank
("They are moving to flank you.").

![Night fight in a trailer park with the rival and flank notices](docs/media/night-fight.webp)

**From cover (NVCombat).** Crouched behind a boxcar with a rifle, aiming over the shoulder at Fiends across the
tracks; the stealth indicator goes from HIDDEN to CAUTION to DANGER as they spot the player.

![Rifle aim from behind a boxcar](docs/media/cover-aim.webp)

**Power armor camera (NVCombat).** T-45d on the left, the jumpsuit on the right. In power armor the aim camera
moves farther out to the side and back, so the shoulder plate no longer covers the picture.

![Power armor camera next to the jumpsuit camera](docs/media/power-armor-camera.webp)

**MU Flashlight.** The reach light added to Pointlight Pip-Light, at night in first person.

![Reach light at night](docs/media/flashlight-reach.webp)

**Left glove in first person.** With the handheld Pip-Boy raised, the armor's own glove filled the left of the
picture. Now the left hand wears the armor's glove with a weapon out and is the bare hand while the device is up.
Before and after, the device raised:

![Left glove before and after for four outfits](docs/media/glove-before-after.jpg)

## What is here

| Folder | What it is |
|---|---|
| `plugin/` | NVCombat, an xNVSE plugin (C++): third-person camera, aim and action camera, power armor camera, movement weight and turning, squad and flight behaviour of NPCs (F10), knife men who hide from a drawn gun (F13), rumble filter, rivals, a load-crash guard. Settings in `NVCombat.ini`. Build and install notes in `plugin/README.md`. Also the separate plugin `zMUAnimList.dll`, the remedy for the fault above. |
| `aim-assist/` | MU Aim Assist: pad aim that takes the hostile nearest the crosshair and follows it while aim is held. |
| `pad-tap/` | MU Pad Tap: on the pad, a tap of RB gives JAM's bullet time, a hold gives B42 Bash's melee hit. |
| `flashlight/` | MU Flashlight: a reach light added to Pointlight Pip-Light, so the light reaches far walls and open ground. |
| `glove-first-person/` | MU First Person Left Glove: builds first-person left-glove meshes that hold both the armor's glove and the bare hand, and a script that shows the hand while the handheld Pip-Boy is up and the glove otherwise. It also guards a Dragbody outfit that crashed the first-person body. |
| `pipboy-clock-fix/` | Generator for a fixed clock script of Pip-Boy 2500 - High Poly Remake (the date drums turned from wherever they stood). |
| `fixes/` | Another Millenia balance (no AM gun above 1.15x the DPS of its vanilla peer); a map-menu crash fix for Fast Travel Expenses; a repair of the Another Millenia shop vendor's face data, which crashed the game (`millenia-shop-vendor`); the settings of the Modern Mode mods in the played profile, among them the thicker crosshair, which also installs `zMUAnimList.dll` (`modern-settings`); and the Ranger helmet's eye meshes without their point light (`ranger-eye-light`, not in the played profile). |
| `tools/` | Python and PowerShell tools used during development: ESP/NIF/BSA readers, measurement and video review scripts, game drivers, table generators. Many are one-off and tied to a step of the work. |
| `playthrough/` | Item, perk and conflict lists for the current character. |
| `docs/`, `reference/` | Designs, decisions, measurements and results. `MODLOG.md` is the full work log; `NOTES.md` holds engine and modlist facts. The captures and logs they name are not in the repository (`reference/DELETED.md`). |

## What is not here

Files of the game and of other authors' mods are left out on purpose: the original and edited
`RoniPiplight.esp` and `pointlight.nif`, the Pip-Boy 2500 script, the edited Fast Travel Expenses script, the
edited Another Millenia and controller configs, and every capture, log and save used in testing, apart from the short clips in `docs/media`. Where a part
changes another mod, its generator (`make_esp.py`, `make_nif.py`, `build.py`, `make_ini.py`,
`make_balance.py`) reads your own installed copy and writes the changed file.

Built DLLs are not in the repository either.

## Requirements

- Fallout: New Vegas 1.4.0.525 and xNVSE; most script parts also need JIP LN NVSE.
- The FNV Wild Card modlist installed with Mod Organizer 2. Paths in the tools and docs point to the author's
  folders (`C:\Modlists\FNV Wild Card`, `D:\Projects\New Vegas Mods\mash-ups`); change them for your machine.
- To build the plugin: Visual Studio Build Tools 2019 (x86). `plugin\build.cmd` runs the host tests first and
  builds the DLL only when they pass.
- Python 3 for the generators and tools.

## How it was made

The code, the tools and the documents were written by Claude (Anthropic) in Claude Code, models Fable 5.2,
Opus 5.5 and 5.6, and Sonnet 5.5 and 5.6, working under the author's direction. The author set the goals, made the decisions,
and played every in-game test; the measurements and verdicts are recorded in `MODLOG.md` and `reference/`.

## Credits

- Modern Camera (xNVSE) 2.1, MIT: engine facts and two techniques used in NVCombat; details and its licence
  notice in `plugin/THIRD_PARTY.md`.
- The authors of xNVSE, JIP LN NVSE and the mods of the FNV Wild Card list, whose work these parts build on.
  Each sub-folder's README names the mods it changes.

## License

MIT for the code and documents in this repository (`LICENSE`). The mods it patches keep their own authors'
terms.
