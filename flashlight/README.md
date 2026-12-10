# MU Flashlight: the reach light

A sixth light for Pointlight Pip-Light (Nexus 77787, 2.1.0, in the copy as `[NoDelete] MU Flashlight`). Each frame
while the flashlight is on it is moved along the chain's own line to a little in front of the first surface that
line meets, so the flashlight reaches open ground and far walls. Its radius grows with its distance, and it is
dark while the first surface is nearer than 700 units, so rooms keep the mod's own look. The decision, the facts
behind it and the take's steps are in `docs/feature-plan.md`, F9, "The reach, decided", "The reach, to build" and
"The reach's take".

## Files

- `orig/`: the two installed files of the mod as they were before this build (`RoniPiplight.esp` 5,464 bytes,
  `pointlight.nif` 1,876 bytes). The generators' input and the undo.
- `make_esp.py`: writes `mod/RoniPiplight.esp`, the original with one LIGH record more at the end of the LIGH
  group: `MUFlashlightReach`, form `010032FE` (`GetFormFromMod "RoniPiplight.esp" "0032FE"`), a copy of
  `RoniFlashlightLightFar` with radius 16 and fade 0. The eight old records keep their bytes (the script checks).
- `make_nif.py`: writes `mod/meshes/RoniFlashlight/pointlight.nif`, the original with four blocks more under
  `RoniMasterLightNode`: the node `MUReach` at (0, 650, 15) with the point light `MUReach:1`, its `LIGH_EDID` text
  `MUFlashlightReach`, and the empty node `MUReachAim` at (0, 2600, 0). The 17 old blocks keep their bytes except
  the master node's child list (the script checks).
- `nif_dump.py`: every block of a `pointlight.nif`, read to its last byte.
- `mod/` is the mod's new content as MO2 sees it: the two files above,
  `NVSE/plugins/scripts/gr_MUFlashlight.txt` (run at game start: reads the INI, holds the values to safe ranges,
  finds the record, registers the frame function), `NVSE/user_defined_functions/MUFlashlight/frame.txt` (the
  frame function), `Config/MUFlashlight.ini` (the values). CRLF line ends.
- `model.py`: the frame function's rule with its checks for both value sets, and a table of h.
  `python flashlight/model.py` (`-v` follows a jump of the surface frame by frame; `--h 1350` gives one row).
- `check_names.py`: every function name in the two scripts against the installed DLLs, and no variable named like
  a command. `python flashlight/check_names.py "C:\Modlists\FNV Wild Card\mods"`.

`model.py` and `check_names.py` do not compile the script; only the game does, at its start. The writing rules
of `aim-assist/README.md` hold here. If the compile fails, `aim-assist/probe_compile.py make` cuts `frame.txt`
into probe files (it takes any `frame.txt`).

## Install in the copy (MO2 and the game closed)

Copy the content of `mod/` into `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Flashlight\`: the plugin and the
NIF replace the mod's two files, `NVSE/` and `Config/` are new. Keep the plugin's file date (2000-08-19 03:00).
No line of `modlist.txt`, `plugins.txt` or `loadorder.txt` changes.

Undo: the two files of `orig/` back (`RoniPiplight.esp` to the mod folder, `pointlight.nif` to
`meshes\RoniFlashlight\`), `NVSE\` and `Config\` deleted from the mod folder.

## Values by console

The INI is read once at game start. During a session a value can be changed by console, for example
`Player.AuxVarSetFlt "*_MUFL_On" 0` (the reach light dark and off; 1 turns it on again) or
`Player.AuxVarSetFlt "*_MUFL_SMax" 1700`. The names are in `gr_MUFlashlight.txt`; the console does not hold
them to the safe ranges. The console splits a quoted argument when it is pasted (`docs/wildcard-port.md`), so
type the line.

With `bDebug=1` (or `Player.AuxVarSetFlt "*_MUFL_Debug" 1`) the console shows once a second
`MUFL h <h> s <place> R <radius> fade <fade> w <weight>`; while the weight is 0 it shows R 16 and fade 0, the dark
values written. The same values are in `*_MUFL_dH`, `*_MUFL_dS`, `*_MUFL_dR`, `*_MUFL_dF` and `*_MUFL_dW`.
"MUFL: registered" is printed before the main menu, where nothing printed is kept; check `nvse.log` for
"successfully precompiled ... MUFlashlight\frame.txt" instead.

## State

Built and installed in the copy on 2026-12-06 (medium lane); not run in the game yet. The take:
`docs/feature-plan.md`, F9, "The reach's take".

## When a change is made

Change `frame.txt` and `model.py` together, and the ranges of `gr_MUFlashlight.txt` and `model.py`'s `safe`
together: the model repeats the script's formulas line by line, and its checks mean nothing for a formula it does
not hold. A new value in the plugin or the NIF goes through `make_esp.py` or `make_nif.py` from `orig/`, never by
hand on the installed file.
