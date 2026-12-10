# Pip-Boy 2500 clock fix

A changed copy of one script of Pip-Boy 2500 - High Poly Remake v1.0 (Nexus
99764): `NVSE\User_Defined_Functions\PB25K_Clock_Update.txt`, v0.19. It is
installed as the MO2 mod "Pip-Boy 2500 Clock Fix", one line above the remake
in `lab`, so it wins that one file. Private use. The mod's permissions allow
changes and bug-fix releases with credit; they do not allow uploading its
files to other sites.

## The fault

The drums of the clock are nodes in `meshes\pipboy2500\pipboyarm.nif`. The
original turns each drum by its full value from wherever it is
(`SetNifBlockRotation ... 0 0 1 2`, a relative turn), after a load and at
every raise after the first. That gives the right date only if the drums are
back at rest each time. In `lab` they are not, so each load and each raise
adds the date once more: "20 OCT 2281" reads "00 JUL 4462", then "20 APR
6643", then "00 JAN 8824" (`MODLOG.md`, Log, "Pip-Boy clock fault").

## The change

`build.py` makes the changed file from the original in the MO2 mod; the
original is not copied here. It stops if the original's SHA-256 is not the
one the change was written for.

1. Every place that sets the drums to a time (after a load, on the first
   raise when the model was rebuilt, at each raise, and after a jump of more
   than one minute with the menu open) writes an absolute rotation:
   `SetNifBlockRotation <drum> <rest X + digit * step> <rest Y> <rest Z> 2 2`.
   55 lines in five blocks.
2. Added: with the menu open and nothing rolling, the thousands drum of the
   year is compared with the time. If it is more than 1 degree off, all drums
   are set again. This covers a rebuild of the first-person model while the
   Pip-Boy is open. Whether that happens in the game is not known.
3. The one-minute roll is unchanged (11 relative lines).

Why the absolute form is the same rotation: in JIP LN's source
(`functions_jip/jip_fn_misc_ref.h`, `internal/Ni_types.cpp`) transform 1 is
`local = local * E(x, y, z)` and transform 2 is `local = E(x, y, z)`, with
`E(x, y, z) = Rz(z) * Ry(y) * Rx(x)`. A relative turn by `a` about X from
rest `E(x0, y0, z0)` is therefore `E(x0 + a, y0, z0)`.

The rest rotations are read from the remake's mesh at build time (`build.py`
prints them; about 98, 0.00, 1.97 degrees for every drum, 97.6 for the
month). The male and female meshes are the same file. A newer mesh needs a
new build.

## Build, test, install

    python pipboy-clock-fix/build.py --mo2 "C:\Modlists\FNV Wild Card"         build into dist/
    python pipboy-clock-fix/test_clock.py --mo2 "C:\Modlists\FNV Wild Card"    run the model checks
    python pipboy-clock-fix/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --install
    python pipboy-clock-fix/build.py --mo2 "C:\Modlists\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --status

The mod names default to the Wild Card copy's (`[NoDelete] MU Pip-Boy 2500 - High Poly Remake - 2K`,
`[NoDelete] MU Pip-Boy 2500 Clock Fix`); `--source-mod` and `--mod` change them. `--install` refuses
to run while MO2 or the game runs and makes no backup of `modlist.txt`: copy it first. To switch the
fix off: `-[NoDelete] MU Pip-Boy 2500 Clock Fix` in `modlist.txt`.

## What the test is

`nvse_sim.py` interprets the part of the NVSE script language these scripts
use and models the drums as rotation matrices after JIP LN's source.
`test_clock.py` runs the mod's three script files in it.

- Tied to a measurement: with the original script and drums that are never
  reset, the model gives the four readings of the take of 2026-11-24,
  including the wrong hours ("20 OCT 2281 1212", "00 JUL 4462 2421", "20 APR
  6643 0647", "00 JAN 8824 1802"). The opening times it uses (12:12, 12:19,
  12:26, 12:25) are the ones those readings imply; the pictures do not show
  them another way. So the minute digits prove less than the date and hour
  digits.
- The changed script gives the right date in the same take, at 60 and 163
  fps, with and without a rebuild at each raise, after the hour, day, month
  and year turned over, and with time running while the menu is open.
- With a rebuild at every raise the original is right too. That is the setup
  its author must have had; which mod causes the rebuild there is not known.

The model does not prove that xNVSE compiles the file. Only a game start
does: `nvse.log` must hold "script file successfully precompiled at
...PB25K_Clock_Update.txt" and no "Failed to precompile" line. The changed
file uses only commands and expression forms the original uses. Its source
is 55.9 KB against 52.7 KB.
