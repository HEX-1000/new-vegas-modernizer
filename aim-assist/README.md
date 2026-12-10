# MU Aim Assist

An aim assist for the pad in the FNV Wild Card copy, in place of the list's Soft-Lock Aim-Assist. A press of
the aim takes the hostile actor nearest the crosshair; while the aim is held the view follows that actor. The
decision, the facts behind it and the take's steps are in `docs/feature-plan.md`, F6, "Step 2's repair".

## Files

- `mod/` is the mod as MO2 sees it: `NVSE/plugins/scripts/gr_MUAimAssist.txt` (run at game start: reads the
  INI, registers the frame function), `NVSE/user_defined_functions/MUAimAssist/frame.txt` (the frame
  function), `Config/MUAimAssist.ini` (the values). No plugin file. CRLF line ends.
- `model.py`: the frame function's arithmetic against a model camera. `python aim-assist/model.py` (`-v`
  prints the offset over time).
- `check_names.py`: every function name in the two scripts against the installed DLLs.
  `python aim-assist/check_names.py "C:\Modlists\FNV Wild Card\mods"`.
- `probe_compile.py`: which lines the game refuses. `make <frame.txt> <mod dir>` cuts the file into probe
  files (lines 1 to N for every N, each line alone, the whole file in four layouts) with two start scripts;
  `read <mod dir> <nvse.log> [<jip_ln_nvse.log>]` reads the result. The mod folder goes into the copy at the top
  of `modlist.txt` for one start to the main menu and is deleted after
  (`reference/wildcard/f6/aa2/probe_install.py`).

`model.py` and `check_names.py` do not compile the script. Only the game does, at its start: after a change to
`frame.txt`, run `probe_compile.py` before a take. Do not type `CompileScript` in the game's console: with
Improved Console that crashed the game (2026-11-30).

## Writing rules found in the game (xNVSE 6.3.10, JIP LN 57.30, JohnnyGuitar 5.16)

- A JIP LN command that fills script variables takes them in parentheses: `Player.GetAngleEx (fAX) (fBogus)
  (fAZ)`, `rT.GetPosEx (fPX) (fPY) (fPZ)`, `rT.GetNifBlockTranslationAlt "Bip01 Neck" (fPX) (fPY) (fPZ) 1`.
  Bare, the compile fails with no message in any log.
- JohnnyGuitar's `GetCameraTranslation fCamX fCamY fCamZ 0` takes the names bare (they are text to it) and
  fails in parentheses. `WorldToScreen` takes its three out-variables in parentheses.
- A variable may not be named like a console command, its short name (`rct`) or a form's editor ID.

## Install in the copy (MO2 closed)

1. Copy the content of `mod/` to `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Aim Assist\`.
2. Put the copy's `modlist.txt`, `plugins.txt` and `loadorder.txt` back from
   `reference/wildcard/f6/step2/lists-before/` (Soft-Lock Aim-Assist unticked, 232 active plugins), then add
   the line `+[NoDelete] MU Aim Assist` at the top of `modlist.txt`, above `+[NoDelete] MU NVCombat`.

## Values by console

The INI is read once at game start. During a session a value can be changed by console, for example
`Player.AuxVarSetFlt "*_MUAA_Track" 0.7`. The names are in `gr_MUAimAssist.txt`. The console splits a quoted
argument when it is pasted (`docs/wildcard-port.md`), so type the line.

With `bDebug=1` the console shows "MUAA took <name>: <degrees> off, <units>" when a target is taken and "MUAA
let go, reason <n>" when it is let go (a let go of LT prints nothing). "MUAA: registered" is printed before the
main menu, where nothing printed is kept; check `nvse.log` for "successfully precompiled ... MUAimAssist\frame.txt"
instead.

## State

On in the FNV Wild Card copy since 2026-11-30 (the list's Soft-Lock Aim-Assist off, 232 active plugins); the
user's verdict after about 20 minutes of fights: right, no value changed (`docs/feature-plan.md`, F6, "Step 2's
repair, the take with the user's fight").

## When a change is made

Change `frame.txt` and `model.py` together: the model repeats the script's formulas line by line, and its
checks mean nothing for a formula it does not hold.
