# Nexus page draft: New Vegas Modernizer - NVCombat

Draft of 2026-12-10 for step 3 of `docs/release-plan.md`. The form is filled from this file in step 7, after the
user's yes. Nothing here is uploaded yet.

## Form fields

| Field | Value |
|---|---|
| Game | Fallout New Vegas |
| Name | New Vegas Modernizer - NVCombat |
| Version | 0.37.0 |
| Author | HEX 1000 (set on the live page 2026-12-10 evening; the account is HEX1OOO) |
| Category | Gameplay Effects and Changes (or the closest camera/gameplay category the form offers) |
| Main file | `NVCombat-0.37.0.zip` from the GitHub release `v0.37.0` (step 6), name "NVCombat 0.37.0", description "The DLL, the INI, the two tables and the Stewie's Tweaks fragment." |
| Requirements | xNVSE (Nexus mod 67883). Optional, in the description: JIP LN NVSE (rivals' names and approach), Stewie's Tweaks (the wheel fragment), a sprint mod (the sprint camera) |
| AI content tag | AI-Generated Content (AI wrote most of the code); AI Media (AI wrote the page text and the README) |
| AI training / tool use permission | Allowed (decision 9) |
| Forks and parallel versions | Allowed, with credit (decision 9) |
| Other permissions | MIT licence: upload, modify and convert allowed with credit; asset use allowed with credit |
| Media | `docs/media/hero-gecko-fight.webp` (main image), `aim-camera.webp`, `squad-fallback.webp`, `power-armor-camera.webp`. Live gallery since 2026-12-10 afternoon: full-resolution stills of those captures and of the play session (`docs/handoff-publish.md`, "Media") |

The requirement entry for xNVSE uses the Nexus mod ID 67883; check it on the form, which offers a search.
`flashlight-reach.webp` and `glove-before-after.jpg` show other parts of the repository, not NVCombat, so they
stay off this page.

## Summary (one line)

An xNVSE plugin: an over-the-shoulder camera with an aim camera, movement with weight and turning, NPC group
tactics and a flight decision, sight by light, rivals who come back. Played only inside the FNV Wild Card modlist.

## Description

NVCombat is one xNVSE plugin (a DLL) for Fallout: New Vegas 1.4.0.525. Every part has its own switch in
`NVCombat.ini`, and the game reads the file again when it changes, so values can be tuned while you play.

**Where it was played.** NVCombat was built for and played only inside the author's copy of the FNV Wild Card
modlist (version 5.8 from Wabbajack, the New Vegas list, not the TTW one; 239 plugins). The list is not a
requirement, but NVCombat has not been run without it. By its source it needs only the game at 1.4.0.525
and xNVSE. If you run it in another setup, `NVCombat.log` in the game folder shows what it found and what it
patched; please attach it to a bug report.

**Camera**
- Third-person camera over the right shoulder, FOV 81.
- Aim camera: aiming in third person brings the camera close behind the shoulder and zooms, with heights by
  weapon class and stance. Shots land on the crosshair at close range.
- Power armor: the aim camera moves out and back, so the shoulder plate does not cover the picture.
- Dynamic camera: small changes by state (weapon out, sneaking, sprint) and by travel.

**Movement**
- Walk and run speeds of people; your character speeds up and slows down instead of starting and stopping at
  once; speed and start by Agility.
- In third person the body turns toward the direction of travel while the view stays where you point it; on aim
  or attack the body comes back to the view. On a pad, the stick's angle sets the direction.

**NPCs**
- The game has group tactics (fall back, advance, flank) that it never runs; NVCombat lets them run. Groups
  flank before they advance, and a perceptive character gets a message when a flank starts.
- The flight decision: each NPC weighs his side against the enemies he knows, with an error set by his
  Perception, Intelligence and level, and a nerve set by his kind and confidence. Outnumbered men flee home,
  remember a lost fight, and take it up again from where they fled. Robots and turrets always fight.
- NPCs outdoors who have you in their line of sight see you from further away, more by day than at night.
- Rivals: a nameless gang man who gave way to you and got away comes back days later along your trail, with a
  name, a better weapon and his men.

**Other**
- Pad rumble by kind (stronger hits, no rumble on every shot, a rumble at your death).
- A guard against a crash at a save's load that the author's list met.

**Requirements**
- Fallout: New Vegas 1.4.0.525, xNVSE 6.3.10 or later.
- Optional: JIP LN NVSE (rivals' names and their walk toward you), Stewie's Tweaks (keeps the mouse wheel from
  changing the camera), a sprint mod (the sprint camera; Enhanced Movement in the author's list), a gamepad (rumble, the stick's turn).

**Compatibility**
- Use one third-person camera mod. NVCombat writes the game's camera settings every frame; another mod that
  writes them (Advanced 3rd Person Camera, for example) fights it. Or set `[Camera] bEnable = 0`.
- Where another plugin already hooked a call NVCombat patches, NVCombat calls that hook after its own work; the
  log names each place and its owner.
- The tables name NPC bases of the game, the DLCs and 21 plugins of the author's list by file name and form ID.
  None of those plugins is needed: rows of plugins that are not loaded are skipped, and their NPCs get the default
  kind for the flight decision. The 21 plugins: TLD_Travelers.esm, Functional Post Game Ending.esm, Faction
  Wasteland Presence.esm, Mojave Wildlife (Vanilla-Style + No Chanced).esp, Mrhouseassasins.esp,
  VanGraffOverhaul.esp, VanGraffOverhaul.esm, Lone Star.esm, FreePostMojave.esm, BR_MeatPrepAnimations.esm,
  UncannyValleyResearch.esp, Better Brotherhood.esm, TGMIO.esm, DragbodyMerge.esp, DMs HiddenValleyRedux.esm,
  Vanilla Enhancements.esm, The Town of Vice - A Gomorrah Overhaul.esp, The Sink Redesigned.esm, New Blood.esp,
  JIP Companions Command & Control.esp, Goodies.esp.

**Install.** With MO2, install the archive as a mod. By hand, unpack it into `Data`.

**Uninstall.** Remove the files. Rivals live in NVCombat's record in the save's co-save; without the DLL nothing
reads it. A gang man put away after his escape stays disabled in older saves, and a rival in the world loses his
name. Details in `NVCombat_README.md`.

**How it was made.** The code, the tools and the documents were written by Claude (Anthropic) in Claude Code,
models Fable 5.2, Opus 5.5 and Sonnet 5.5, working under the author's direction. The author set the goals, made
the decisions and played every in-game test. This page text was written by Claude too.

**Source.** https://github.com/HEX-1000/new-vegas-modernizer (MIT). The designs, measurements and the full work
log are there.

**Support.** If you want to support the work: https://buymeacoffee.com/hex.1000 (added to the live page on
2026-12-10, after the first publish).

**Credits.** Modern Camera (xNVSE) 2.1 (MIT) for engine facts and two techniques; xNVSE and JIP LN NVSE, read for
engine facts; the authors of the FNV Wild Card list and its mods.
