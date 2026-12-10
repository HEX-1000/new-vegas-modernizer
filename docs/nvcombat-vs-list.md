# NVCombat's planned features against what FNV Wild Card already has

Written 2026-11-27 (light lane) at the user's question: what was still planned when NVCombat stopped for the list,
and does the list already give it. Plan: `MODLOG.md`, "Feature order"; wants: `SPEC.md`. List: the enabled mods
of the copy `[NoDelete] MU Hardcore Performance` (1,041), matched by mod name only. Changed the same day (heavy
lane): rows 4, 6, 7, 9, 11 and 13 after the list's files were read on disk and mods were searched on the web;
what is added and in what order is in `docs/feature-plan.md`. What a mod really does was not played unless a line
says so. Replace this file when it changes; do not append.

## Where NVCombat stood when it stopped (2026-11-26)

Done: 1 baseline, 2 camera and aim camera, 3 movement weight (speeds, start and stop; the turn toward travel, M3,
not built). Now in the list through the port (S2 to S3b), with the handheld Pip-Boy 2500 (S4) and needs off (S5).
Feature 14 had a plan and no game run. Features 4 to 13 had not started. Decided 2026-11-27: M3 is built as
plugin version 11, after versions 9 and 10 (the aim camera in power armor and the shot limit). Built
2026-11-28, for every third-person state, with 360 Movement's plugins off in the copy; not run in the game
(`docs/feature-plan.md`, "P2").

## Features 4 to 14

| # | Planned (SPEC.md) | In the list | Covered |
|---|---|---|---|
| 4 | Locational, lethal damage; armor by body part; skill no longer changes damage or spread | Caliber Based Damage, Better Damage Multipliers, JIP Localized Damage Fix, Lethal Crippled Limbs, Dismemberment Tweaks; the Hardcore profile's damage. Read on disk: the winning `jip_nvse.ini` has `bLocalizedDTDR=1` and `bIgnoreDTDRFix=1` (head hits use head armor only, body hits body armor only) | mostly: lethality by caliber yes; armor by head and body yes, which is as fine as the game's two armor pieces go; skill and spread not checked |
| 5 | Slow motion in place of VATS | Bullet Time Improved (JAM addon) and its perk patch; VATS Lag Fix and Melee VATS Animation Restoration are on too | mostly; whether VATS is still reachable was not checked |
| 6 | NPC AI: cover, group roles, flanking, grenades, fall back, search, react (user's pillar 2) | The AI Merge Lite (game settings and combat styles), Sweet Dynamic Detection System, NPCs Sprint, companion command mods. Improved AI (Navmesh Overhaul) is in the list and off in all 20 profiles | no combat AI overhaul; what the enemies do now is not measured |
| 7 | Player cover | B42 True Leaning (contextual lean at corners, first person only) is in the list, on in its Modern Mode profiles and off in this one; Enhanced Movement's own lean is off | no; a lean can be switched on |
| 8 | Gun feel and hit reactions | B42 Recoil, B42 Weapon Inertia, Modern Stagger animations, Simple Attack Reactions (limb-specific) with SAR settings, JSRS 2.0, MW2019 impact sounds, Subtle Camera Shake, Reload Reloaded, casings | mostly; no ragdoll mod (Nexus 59147) |
| 9 | Healing as an animation; the Pip-Boy does not pause | B42 Inject (stimpaks, food, water and more), Quick Select wheel; Real Time Menus not in the list | half: animated healing yes, the Pip-Boy still pauses |
| 10 | Melee: strike, dodge, counter, finisher | SMAC (attack cancel and parry), B42 Melee Bash, melee and unarmed animation overhauls | partly: no takedowns or finishers by name |
| 11 | Gamepad with aim assist | a controller set is in the list and off in all 20 profiles (Controller Support NVSE, Fallout 4 Controller Scheme, Dynamic Controller Mod, Item Assistant); no aim assist | no; the controller part can be switched on |
| 12 | Graphics, cheap wins only | far more than planned: physically based textures, 2K and 4K packs, the NVR profiles | yes |
| 13 | Rivals (Nemesis-like, reduced) | none | no |
| 14 | Interface at Fallout 4 level: loot list, prompts, interaction animations, HUD | JAM Loot Menu, Dynamic Interaction Prompts, B42 Interact, The HUD Editor, Vanilla UI Plus, MAPMO, Pip-Boy UI Tweaks | mostly; not compared with Fallout 4 |

Also from `SPEC.md`, "Stats that stood in for player skill": skill out of spread and damage, no Luck crits,
health not growing with level, detection by light and noise. Only detection has a mod by name (Sweet Dynamic
Detection System); the rest was not checked. First-person body: Enhanced Camera 1.4c is in the list but unticked in
this profile (NVCombat's lab used it).

## Still missing

NPC combat AI (6), player cover (7), rivals (13), gamepad aim assist (11), an unpaused Pip-Boy (9). Armor by body
part (4) was on this list until the INI was read; it is on in the copy.

The user's decision (2026-11-27): add the ones we need to our system, if they do not break the list or the game.
Each one is built and tested in the copy with the stop rule of `docs/wildcard-port.md`, as the port steps were.
The user, after S6 (2026-11-27): add every one of them that can be added without breaking the list. Which mod
or build serves each, the order and the risk: `docs/feature-plan.md`.
