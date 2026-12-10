# MU Pad Tap

On the pad, a tap of RB gives JAM's bullet time, a held RB the melee hit of B42 Bash, and nothing opens VATS.
The decision, the facts behind it and the take's steps are in `docs/feature-plan.md`, F6, "R1 on the pad,
decided".

## How it works

Dynamic Controller Mod (a mod of the list, `Dynamic Controller.esp`) hides RB from the game and counts the
frames RB is down. Past `Button_Timer` frames it taps the hold's key in every frame (X, B42 Bash). At a release
before that it taps the tap's key for one frame. In the list's setup the tap was the VATS control; here it is
key 100 (F13). JAM does not hear a key tapped by a script, so `frame.txt` watches key 100 once a frame and
calls the function JAM calls for its own bullet time key.

## Files

- `mod/` is the mod as MO2 sees it, `[NoDelete] MU Pad Tap`. No plugin file.
  - `Config/Dynamic_Controller_Mod.ini`: the scheme's file with `Button_Timer` 13, `bRB` 2, `bRBk` 100, `dRB` 0.
  - `NVSE/plugins/Controller Support.ini`: the scheme's file with `SHIFT_RIGHT_SHOULDER` 0 (LB and RB together
    no longer press V) and `SHIFT_DPAD_UP` 44 (LB and D-pad up hold Z, Realtime Weapon Modding System's menu;
    added 2026-12-08), `SHIFT_DPAD_DOWN` 37 (LB and D-pad down press K, B42 FireMode's fire mode key; added the
    same night). This copy wins over the scheme's, so pad changes go here, through `make_ini.py`.
  - `Config/MUPadTap.ini`: `bEnable`, `bDebug`.
  - `NVSE/plugins/scripts/gr_MUPadTap.txt`: run at game start; checks the two mods and the key, registers the
    frame function. CRLF line ends.
  - `NVSE/user_defined_functions/MUPadTap/frame.txt`: the frame function. CRLF line ends.
  - `NVSE/plugins/scripts/gr_MUPadTapQS.txt` and `NVSE/user_defined_functions/MUPadTap/qs_frame.txt` (added
    2026-12-08): the Quick Select guard. LB with D-pad up holds Z for Realtime Weapon Modding System, but the game
    still gets D-pad up and Quick Select Throwables opens its throwables menu, which takes the controls. While LB
    (JIP mask 256) and D-pad up (1) are down and Quick Select's `*_QSOPN` (on Goo1, FalloutNV.esm 0CEE04) is set,
    the frame function calls `QuickSelectCloseMenu 0` (QuickSelect.esp 00C503), which closes it without an
    action. Switch: `bQuickSelectGuard` in `MUPadTap.ini`. State: `Player.AuxVarGetFlt "*_MUPT_QS"`, 1
    registered, -1 off, -2 QuickSelect.esp not loaded, -3 a form not found. Installed; not compiled in the game
    yet (a compile failure loses only the guard, the RB bridge is a separate file).
- `make_ini.py`: builds the two INI copies from the scheme's files (never edited) and stops if a source is not
  the file read for the design. `python pad-tap/make_ini.py "C:\Modlists\FNV Wild Card\mods"`.
- `model.py`: Dynamic Controller Mod's tap and hold rule and the frame function's rule, with the taps measured
  in the try (`reference/wildcard/f6/r1/rb_pad.csv`, deleted on 2026-12-10, see `reference/DELETED.md`;
  without it the script skips the measured taps and runs the model checks). `python pad-tap/model.py`.
- `check_names.py`: every function name of the four scripts against the installed DLLs.
  `python pad-tap/check_names.py "C:\Modlists\FNV Wild Card\mods"`.

Neither script compiles anything. Only the game does, at its start. The writing rules found for script text
are in `aim-assist/README.md`; a changed `frame.txt` goes through `aim-assist/probe_compile.py` before a take.
Do not type `CompileScript` in the game's console.

## Install in the copy (MO2 and the game closed; done 2026-11-30 by `reference/wildcard/f6/r1b/r1b_install.py`)

1. Copy the content of `mod/` to `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Pad Tap\`, with a `meta.ini`
   like the one in `[NoDelete] MU Aim Assist`.
2. Add the line `+[NoDelete] MU Pad Tap` at the top of the copy's `modlist.txt`. It has to stand above the
   Fallout 4 Controller Scheme, whose two INIs it replaces.

Switching off: untick the mod. The scheme's INIs apply again (a tap of RB is VATS).

## Reading the state by console

`Player.AuxVarGetFlt "*_MUPT_On"`: 1 registered; -1 off in `MUPadTap.ini`; -2 `JustAssortedMods.esp` not
loaded; -3 `Dynamic Controller.esp` not loaded; -4 `bRB` is not 2; -5 the key is out of range or is JAM's own
key; -6 JAM's function not found. With `bDebug=1` the console shows "MUPT: tap" each time a tap is passed on.
The console splits a quoted argument when it is pasted (`docs/wildcard-port.md`), so type the line.

## Values

- `Button_Timer` (frames at the game's frame rate; 13 is 0.22 to 0.25 s at 60 fps): higher if a tap gives a
  melee swing, lower if the held RB's hit feels late. Not below 11: the user's measured taps reach 10 frames.
  The value also counts for LB.
- `dRB`: 0 gives the same RB with the weapon holstered; 1 gives the scheme's grab there.

Dynamic Controller Mod's menu (MCM) writes its values into the same INI file.

## State

Written 2026-11-30, checked outside the game (1,742 checks of the model, the name check). Taken the same
evening (`docs/feature-plan.md`, F6, "R1 on the pad, the take"): both scripts compile, every tap of RB in the pad
logs was passed on to bullet time and no hold was, no RB press opened VATS; the user: right. On in the copy
with `bDebug=0`. The user's tries after the take: an RB tap with LB held gives bullet time, R3 held grabs, a
held RB with the weapon holstered does nothing (B42 Bash needs a drawn gun).
