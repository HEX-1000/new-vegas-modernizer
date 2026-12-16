# Modern's mods into needs-on: the result (Part 3, 2026-12-15 night)

In needs-on (list steps of `tools/trial_profile.py`): t1, t3, t4. `[NoDelete] MU Modern Settings` is the build of
`fixes/modern-settings/build.py --steps t1,t2,t3,cure --mode 1 --fix 1 --jdc 8 24 6` (no probe).
`[NoDelete] MU NVCombat` holds NVCombat 38.

Failed steps: none. Not run: T5 (the scope switch of Enhanced FOV), left to the user's wish.

Part 3's pass rule, all four met:
1. Every step in needs-on passed in Part 2 (T1 and T2 start A and A3's rest, T3 start B, T4 start C).
2. Item 4 gave its expected output; xEdit: 1509 records, 0 errors (`offline/xedit.txt`).
3. The short start (`part3/`): no crash; the HUD as in the trial (`hud_third.png`, `aim_hold.png`);
   `NVCombat.log` "rival: ready" and "0 faults"; `MUAnimList.log` "fix written postpostload", "fix end written",
   1317 and 512 at the main menu and after the load.
4. The last `verify` against `freeze/`: "frozen set unchanged".

nvse.log error text: MAPMO's `MAPMOCallbackMenuModeSCRIPT` (3) and `Error on line 1` at
`Hook_DirectInput8Create_Execute` (1), both known from starts B and C.
