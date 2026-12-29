# Nexus page draft: New Vegas Modernizer - NVCombat

Draft of 2026-12-10 for step 3 of `docs/release-plan.md`; the page went live from it the same day
(https://www.nexusmods.com/newvegas/mods/100983) and the description below matches the live one as changed by hand
on 2026-12-10 evening (`docs/handoff-publish.md`). Changed on 2026-12-17 for release 0.38.0 (`docs/publish-order.md`,
C 3), published the same day (`MODLOG.md`). Changed on 2026-12-21 for release 0.41.0, published the same day.
Changed on 2026-12-24 for release 0.50.0: the section on the update said what to do on the form, and the
description below was the new text. 0.50.0 was uploaded on 2026-12-24
(`MODLOG.md`). Changed on 2026-12-29 for release 0.51.0 in the same way ("Update to 0.51.0"),
and uploaded the same day.

## Update to 0.51.0 (on the live page's edit form)

As 0.50.0's update was done (`MODLOG.md`, 2026-12-24, "NVCombat 0.50.0 published on GitHub and Nexus").

1. Files tab: the zip `NVCombat-0.51.0.zip` downloaded from the GitHub release `v0.51.0` (its sha256 the one
   `tools/make_release.py` printed) as an update of "NVCombat 0.50.0" with "Archive existing file" (the old file goes
   to the file archive, not deleted). Name "NVCombat 0.51.0", version 0.51.0, category Main Files, description "The
   DLL (version 51), the INI, the two tables, the Stewie's Tweaks fragment and the slider page." File requirement: New
   Vegas Script Extender (xNVSE), minimum 6.3.10b, as on 0.50.0's file.
2. The mod's version: 0.51.0 ("Update mod version" ticked).
3. Changelog, version 0.51.0, the lines of "Changelog" below under 0.51.0.
4. Description: the text of "Description" below. What changed against the live text: 240 plugins; the last bullet under
   Camera is new; "What changed in 0.51.0" is new and 0.50.0's paragraph is now "Limits"; Stewie's Tweaks under
   "Requirements". The summary is not changed. In the editor, switch to the BBCode source first, set the text, switch
   back, save: text set while the formatted view is shown is not saved.
5. Check on the public page (not logged in): version 0.51.0, the new file "Safe to use" after the virus scan, the
   requirement card, the changelog tab.

## Changelog

0.51.0:
- New: camera sliders in the pause menu (Settings, Tweaks, "NVCombat camera"). They need lStewieAl's Tweaks. The switch starts off; with it off the camera is 0.50.0's.
- Third person: distance, distance with a weapon drawn, movement effect, FOV, side and height. First person: FOV. The view while aiming stays the same.
- A change acts when the game goes on after the pause menu; no restart is needed, although the Tweaks menu says so.
- Nothing in the fights, the rivals or the movement changed. Saves go both ways between 0.50.0 and 0.51.0.

0.50.0:
- Knife men hide from a drawn gun and come from hidden place to hidden place; they rush when they are near, hit or out of patience. New INI section [Tactics].
- Each gang fights in one of four ways; who they are sets how often each one comes up.
- Men with a pistol, a shotgun or a flamer come nearer before they fire. A man sent round your flank gets a place to shoot from.
- A man who got away now leaves the map also when the game ties him to a switch ([Rival] bParentedAway). He used to stay crouched at his place.
- A rival who got away in a walled yard with a small world of its own returns in the Mojave.
- Rivals come with 2 or 3 men (a gang) or 4 or 5 (a faction), from 20 groups instead of six. Only a man who would attack you on sight becomes a rival.
- Your character notices far enemies outdoors at the same longer range at which they see you.
- Saves of the earlier releases load as before. Going back to 0.41.0 loses the rivals of saves made with 0.50.0, and nothing else of NVCombat's.

0.41.0:
- Fighters no longer flee because the odds are against them; badly hurt they move to cover or an ally and fight on. Civilians, brahmin, critters and Cowardly men still run.
- The weak man's escape: when a gang has lost a third of its men, its weakest man may break off; if he gets away he comes back later as a rival.
- A man who got away but stays in the world keeps away from you until his return; cornered within 1000 units he fights. If he dies first, a message says so.
- Rivals return after a quarter of a game day to three game days (two to four before).
- Fixed: a returning rival's escort whose placement failed stayed in the world; it is now removed.
- Saves made with 0.38.0 load as before (the rival record is unchanged).

0.38.0:
- Fixed: the rival part was off in a game without Stewie's Tweaks' inline at 0x4839C0 ([Inlines] bMisc = 1); NVCombat.log said "rival: OFF". NVCombat never calls that function, so 0.38.0 only logs which code it finds there. The rivals need no other mod now.
- Nothing else changed: the INI, both tables and the Stewie's Tweaks fragment are the files of 0.37.0.

0.37.0: first release.

## Form fields

| Field | Value |
|---|---|
| Game | Fallout New Vegas |
| Name | New Vegas Modernizer - NVCombat |
| Version | 0.51.0 |
| Author | HEX 1000 (set on the live page 2026-12-10 evening; the account is HEX1OOO) |
| Category | Gameplay Effects and Changes (or the closest camera/gameplay category the form offers) |
| Main file | `NVCombat-0.51.0.zip` from the GitHub release `v0.51.0`, name "NVCombat 0.51.0" ("Update to 0.51.0", step 1). |
| Requirements | xNVSE (Nexus mod 67883). Optional, in the description: JIP LN NVSE (rivals' names and approach), Stewie's Tweaks (the camera sliders, the wheel fragment), a sprint mod (the sprint camera) |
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
tactics, enemies who fight to the end, knife men who hide from your gun, sight by light, rivals who come back. Played
only inside the FNV Wild Card modlist.

## Description

NVCombat is one xNVSE plugin (a DLL) for Fallout: New Vegas 1.4.0.525. Every part has its own switch in
`NVCombat.ini`, and the game reads the file again when it changes, so values can be tuned while you play.

**Where it was played.** NVCombat was built for and played only inside the author's copy of the FNV Wild Card
modlist (version 5.8 from Wabbajack, the New Vegas list, not the TTW one; 240 plugins). The list is not a
requirement, but NVCombat has not been run without it. By its source it needs only the game at 1.4.0.525
and xNVSE. If you run it in another setup, `NVCombat.log` in the game folder shows what it found and what it
patched; please attach it to a bug report.

**Camera**
- Third-person camera over the right shoulder, FOV 81.
- Aim camera: aiming in third person brings the camera close behind the shoulder and zooms, with heights by
  weapon class and stance. Shots land on the crosshair at close range.
- Power armor: the aim camera moves out and back, so the shoulder plate does not cover the picture.
- Dynamic camera: small changes by state (weapon out, sneaking, sprint) and by travel.
- Camera sliders in the pause menu (Settings, Tweaks, "NVCombat camera"), with Stewie's Tweaks installed: distance, FOV,
  side and height in third person, and the FOV in first person.

**Movement**
- Walk and run speeds of people; your character speeds up and slows down instead of starting and stopping at
  once; speed and start by Agility.
- In third person the body turns toward the direction of travel while the view stays where you point it; on aim
  or attack the body comes back to the view. On a pad, the stick's angle sets the direction.

**NPCs**
- The game has group tactics (fall back, advance, flank) that it never runs; NVCombat lets them run. Groups
  flank before they advance, and a perceptive character gets a message when a flank starts.
- Fighters fight to the end: they do not flee because the odds are against them; badly hurt, they move to cover
  or to an ally and fight on. Civilians, brahmin, critters and Cowardly men still weigh the odds and flee home.
  Robots and turrets always fight.
- Knife men hide from a drawn gun: they go to ground you cannot see, come on when the gun turns away, and rush when they
  are near, hit or out of patience. Each gang fights in one of four ways: hide and come, creep nearer from hidden place to
  hidden place, go round to your side, or lie in wait and rush together.
- Men with a pistol, a shotgun or a flamer come nearer before they fire.
- NPCs outdoors who have you in their line of sight see you from further away, more by day than at night, and your
  character notices them at the same range.
- Rivals: when a gang has lost a third of its men, its weakest man may break off and run. If he gets away, he leaves the
  map and comes back hours or days later along your trail, with a name, a better weapon and two to five men. Only a man
  who would attack you on sight becomes a rival. If he dies before his return, a message tells you. JIP LN NVSE
  gives rivals their names and their walk toward you; nothing else is needed.

**What changed in 0.51.0.** The camera sliders are new. The switch on their page starts off, and with it off the camera is
0.50.0's. If the camera stands too close behind your character in a fight, turn the switch on and raise "Distance with
weapon drawn". A change acts when you leave the pause menu; the Tweaks menu asks for a restart, but these sliders do not
need one. Nothing in the fights, the rivals or the movement changed. See the changelog.

**Limits.** On ground without a hidden place a knife man crouches where he stands while your gun points at him; under two
of the game's own goals a man can still walk toward you while he counts as hiding; the rule that sends riflemen to high
ground is off, because it found no place in the author's plays. Taking a man off the map whom the game ties to a switch
was seen to work in one test start only; [Rival] bParentedAway = 0 turns it off. With B42 Optics' scopes the first-person
FOV slider also holds around the lens. Going back to 0.41.0 loses the rivals of saves made with 0.50.0 or later.

**Other**
- Pad rumble by kind (stronger hits, no rumble on every shot, a rumble at your death).
- A guard against a crash at a save's load that the author's list met.

**Requirements**
- Fallout: New Vegas 1.4.0.525, xNVSE 6.3.10 or later.
- Optional: JIP LN NVSE (rivals' names and their walk toward you), Stewie's Tweaks (shows the camera sliders and
  keeps the mouse wheel from changing the camera; nothing else of NVCombat needs it), a sprint mod (the sprint camera; Enhanced
  Movement in the author's list), a gamepad (rumble, the stick's turn).

**Players of FNV Wild Card 5.8.** The list ships Stewie's Tweaks 9.70 with `[Inlines] bMisc = 1`, which puts a
faulty "is this list empty" test into the game; in the author's copy the player then, in some starts, could not
draw a weapon. This is not NVCombat's fault and NVCombat does not change it. Cause, measurements and how to check
your own game: https://github.com/HEX-1000/new-vegas-modernizer/blob/main/docs/findings/list-empty-test.md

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
reads it. A man put away after his escape stays disabled in older saves (one whom the game ties to a switch can come
back at a load), and a rival in the world loses his name. Details in `NVCombat_README.md`.

One player reported broken camera and movement in a save after removing NVCombat in the middle of a game, while a
save from before the install was fine. The cause is not known yet; keep a save from before you install NVCombat.

**How it was made.** The code, the tools and the documents were written by Claude (Anthropic) in Claude Code,
models Fable 5.2, Opus 5.5 and 5.6, and Sonnet 5.5 and 5.6, working under the author's direction. The author set the goals, made
the decisions and played every in-game test. This page text was written by Claude too.

**Source.** https://github.com/HEX-1000/new-vegas-modernizer (MIT). The designs, measurements and the full work
log are there.

**Support.** If you want to support the work: https://buymeacoffee.com/hex.1000 (added to the live page on
2026-12-10, after the first publish).

**Credits.** Modern Camera (xNVSE) 2.1 (MIT) for engine facts and two techniques; xNVSE and JIP LN NVSE, read for
engine facts; the authors of the FNV Wild Card list and its mods.
