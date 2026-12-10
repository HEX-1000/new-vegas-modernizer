# F9 flashlight trial, steps 1 and 2 (light lane, 2026-12-04)

Step 1, the page (Nexus 77787, read in the user's Brave with tools/nexus_page_text.js):
- Pointlight Flashlight (and Piplight), Roni8501, version 3.1.0, last update 2023-02-13.
- Needs xNVSE 6.2.8+, JIP LN 56.05+, JohnnyGuitar (no version named). Pins 6.3.10 / 57.30 / 5.16: all fit.
- Improved Lighting Shaders strongly recommended (in the copy).
- Two main files, one only: Pointlight Flashlight 3.1.0 (47 KB, an armor worn, key B held) and Pointlight
  Pip-Light 2.1.0 (2 KB, replaces the Pip-Boy light, uses the Pip-Boy key). Chosen: Pip-Light (F9 decision:
  hold of the Pip-Boy key, no new button). Optional Longer Light not taken (author does not recommend it;
  a showracemenu crash is reported for it).
- Light is a line of small point lights turned with camera and reticle each frame (no cone, no shadows).
- Page says: put the ESP below other plugins that change the Pip-Boy light. Reported faults: crash when
  changing hair/face with the flashlight armor on; Pip-Light not working with Holo Pip-Boy (one comment);
  one commenter moved to Better Flashlight NVSE (Nexus 98905) after a crash leaving Vault 101.

Step 2, install:
- Archive `D:\Downloads\Pointlight Pip-Light-77787-2-1-0-1676260026.7z` (2100 bytes, downloaded by the user).
- Contents: `RoniPiplight.esp` (5464 bytes; one master, FalloutNV.esm; records LIGH, QUST, SCPT; script uses
  JIP LN GetCameraTranslation / GetReticlePosAlt / SetNifBlockRotation) and
  `meshes\RoniFlashlight\pointlight.nif`.
- Installed in the copy only: `C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Flashlight`; first mod line of
  `profiles\[NoDelete] MU Hardcore Performance\modlist.txt`; `RoniPiplight.esp` appended to the end of
  `plugins.txt` (236 active) and `loadorder.txt`, so it loads after `Configurable Pip-Boy Light Color.esm`.
- Backups beside the profile files: `*.bak-20261204-flashlight`. Undo: untick the mod, put the backups back.
- Not yet run in the game.
