# F5 trial facts: Take Cover (Nexus 89951), read 2026-12-05

Sources: the Nexus page through the user's browser (description, files, posts page 1, bugs), the archive
unpacked at `D:\Downloads\TakeCover-89951\` (zip `D:\Downloads\TakeCoverMod-89951-1-0-1-1733218550.zip`,
4,485,611 bytes), the plugin's script dumped to `trial/scripts/1CoverQuestScript.txt` (1895 lines), record list
`trial/records.txt`, script grep `trial/script-grep.txt`, overlap `trial/overlap.txt`.

## Step 1: the page

- Author Moonspoter. Version 1.0.1, updated 2024-12-03, first upload 2024-11-20. Animation category.
- Main files: `TakeCoverMod` 1.0.1 (4.3 MB, "added option for using laser pistols and laser rifles") and
  `TakeCoverMod (EasyClip)` 1.0.1 (4.3 MB, for clipping trouble, "mod would be easier for triggering"). Three old
  1.0.0 files. No optional files. The plain `TakeCoverMod` was downloaded (a choice of this sitting; the plan said
  "the newest main file" and there are two).
- Requirements: JIP LN NVSE (58277) and kNVSE (71336), no versions named. In the copy: JIP LN 57.30.0.0 and kNVSE
  37.0.0.0, both ticked in `[NoDelete] MU Hardcore Performance` `modlist.txt`. Equal to the pins. No gate.
- Entering: weapon out, walk into an obstacle, hold forward and Q; the cover starts if the position does not change
  much within 0.7 s. This is account (a) with the key Q added (account (b) in the plan). Moving: A and D. Aim: hold
  the aim button (peek out). Blind fire: the fire button. C switches standing and crouched. Crouched, the aim
  button peeks; aim plus forward fires from standing. Leaving: not stated on the page (a post asks; no answer on
  page 1 of the comments).
- Limits stated: pistols and shotguns, not automatic rifles (an automatic one of those kinds works); player only;
  no limit on movement (the player can leave the wall); no manual reload, weapon change, grenade or Pip-Boy.
- Keys: no INI, no MCM. The author said "probably not" to a key option (2024-12-02).
- Controllers: the page names none. A post (2025-01-23) says the pad is not recognised when leaving cover, S on the
  keyboard is needed. A post says Dynamic Controller works for binding.
- Faults in posts: incompatible with 3rd person Movement Animations Overhaul (80699) (wrong aim direction, aim
  does not allow a clear aim or VATS); a weapon that breaks in cover leaves the player stuck; several reports of not
  working with female players or custom races (others report it works); one "can't take cover" bug. Author's
  statement (2024-12-08): animation mods that change the palm position make the aim wrong.
- Bug list: 2 entries ("broken mods", "Can't take cover", 4 replies, 1.0.0 EasyClip). Not read in detail.
- Which account: the newest file is account (a) plus Q (forward and Q held).

## Step 2: the archive

- Files: `TakeCoverMod/TakeCoverMod.esp` (126,401 bytes) and 82 `.kf` in
  `TakeCoverMod/meshes/characters/_male/Idleanims/CoverMod/`. No DLL, no INI, no loose script text, no kNVSE JSON.
- Plugin: master `FalloutNV.esm`; records: 1 SCPT (`1CoverQuestScript`), 1 QUST (`1CoverQuest`), 82 IDLE (the
  `.kf` idles). 0 overridden records (`esp_overlap`: new records 84, overridden 0). All masters are active.
- The idles are female-less (`_male` path only), which fits the page's female-player reports.
- Files at a path of a ticked mod: none found for `Idleanims/CoverMod` or `TakeCoverMod*`.

### Script lines, by role (file `1CoverQuestScript.txt`, line numbers)

- Start: `151 if (IsControlPressed 0) == 1` (the forward control) together with `152 if (IsKeyPressed 16) &&
  Player.IsWeaponOut == 1` (Q, held, no flag 2). Then a wait (0.7 s as on the page), `207 Player.PlayIdleEX
  1BRifleEnter` / `215 1BPistolEnter`, `208 Player.SetRestrained 1`. If in first person: `191 IsPC1stPerson`,
  `193 ToggleFirstPerson 0`, flag `bWasInFirstPerson` (back to first person at the end, `1858 to 1861`).
- Weapon types read: 3 and 4 (pistols), 5 and 7 (rifle, shotgun), also 10 (lines 125, 206, 214, 490).
- End: S. `239 if Player.IsIdlePlaying == 1 && IsKeyPressed 31 == 1`, then `ScriptWait 10`, the exit idles
  `252 PlayIdleEX 10Exit` or `266 21ExitRight` and `SetRestrained 0` (crouched: line 351, the exit idles 358 and
  381 with `SetSneaking 1`, so the player sneaks after leaving from crouch). Corrected 2026-12-05 by the medium
  lane: this line first said "Q again" from line 279, which is the sneaking entry (forward and Q held while
  sneaking, line 318). The page's post that S is needed to leave agrees.
- Pistols enter without `SetRestrained 1` (lines 214 to 219; rifles at 208 have it); line 117 sets
  `SetRestrained 0` in every frame in which none of the listed idles plays.
- Camera on leaving (lines 1854 to 1857): the target of fOverShoulderPosX is `SavedCameraPosX + 40` and
  fOverShoulderPosZ is set to `SavedCameraPosZ`; both are saved only at the sneaking rifle entry (line 1847), so
  otherwise the mod leaves fOverShoulderPosX at 40 and sets fOverShoulderPosZ to 0. Step 6 reads it.
- Peek: `413`, `469`, `508`, `1161`, `1248`, `1293`, `1328`: `IsControlPressed 6` (the aim control, the pad's LT
  in this copy, not the right mouse button; see F6). Switch standing and crouched: `968 IsKeyPressed 46` (C).
  `130`, `787`: `IsKeyPressed 256` (the left mouse button, the shot). `650 IsKeyPressed 32` (D), `718 IsKeyPressed 30`
  (A), `1170 IsKeyPressed 17` (W). `239 IsKeyPressed 31` (S, in cover).
- Keys taken from the game: `DisableKey 30, 32, 257, 33` (A, D, right mouse button, F) at line 200 to 203 and
  again at 426, 452, 556, 1193, 1332; given back by `EnableKey 30, 32, 257, 33` at 243 to 246, 249, 357, 362,
  367, 372, 411, 486, 487, 619. Not read: whether every exit path gives them back.
- Body: `SetRestrained 1` (208, 482 and others), `SetRestrained 0` (117, 359), `478 player.SetAngleEx`,
  `479 player.SetPosEx savedX savedY savedZ` (the player is held at a saved place and angle in cover),
  `SetSneaking 0` (328) and `SetSneaking 1` (361, 395). No collision command found.
- Camera (lines 1825 to 1885, in `GameMode`, runs each frame): `SetNumericGameSetting fOverShoulderPosX`
  (stepped 4 per frame toward 40, -40 or 80), `fOverShoulderPosY` (stepped 1 per frame toward 10 or 5),
  `fOverShoulderPosZ` read at 1850 and written back at 1857 (saved, restored). A shoulder swap flag
  `bSwapShoulder`. This writes the same game settings the copy's dynamic camera and F6's work use: the check for
  step 6 item 4. The page says it borrows from "One More Dynamic Camera".
- Reload: `553 GetPlayerCurrentAmmoRounds`, the reload idles `12ReloadLeft`, `20ReloadRight`: the mod reloads
  itself in cover when the magazine is empty (the idle plays, the script restores). Not read: whether the ammo
  count is changed by the script or by the engine.
- Automatic weapons: `132 playerweapon.GetWeaponIsAutomatic`, `133 player.FireWeapon` (the mod fires an
  automatic weapon itself, shot by shot, with `firedelay`).
- Timers: everything runs in `Begin GameMode` (line 104), one block, per frame. No `SetFunctionValue`, no
  callbacks.
- Not read: how often every `IsIdlePlayingEx` list (lines 108 to 114) is evaluated per frame (the cost).

## Decision 2 of the plan, applied

Cover key: Q (DIK 16), held with the weapon out and read by `IsKeyPressed 16` without flag 2. By the plan's second
row the held LB is given Q: the pad INI copy with `hLBk=16`. Q is also Auto Move and the lean (B42) in this copy:
both together are recorded and shown to the user at step 6 (decision 1). The forward test is `IsControlPressed 0`;
whether the stick is seen as that control is not read, step 7a answers it.

Read later the same day (heavy lane): with a pad connected JIP LN's `IsControlPressed` reads only the pad, so
control 0 is the stick and never W, and control 6 is LT and never the mouse. See `docs/feature-plan.md`, F5,
"Step 6's stop, read and decided". On the "female-less" note above (Claude, from the game's folder layout, not
checked against the page's reports): the game keeps the animations of both sexes under `_male`, so that path does
not explain those reports.
