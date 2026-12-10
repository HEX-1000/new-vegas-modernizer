# Final pass: the heavy lane's answers before Part B (2026-12-07, Fable 5.2)

The game and MO2 were closed. Nothing in the copy, the original profile or the list was changed.
The decisions are in `docs/final-pass.md` (decisions 13 to 18, Part A2 and Part A3). This file holds what was read.
Sections 1 to 3 are the three answers before Part A2; section 4 came after it, the same day.
Readers and their outputs: `heavy/` (`lock_read`, `lock_check`, `food_read`, `food_cond`, `pip_read`; each `.py`
with its `.txt`; `food_read`'s output is `food_copy.txt`, `pip_read`'s is `pip_copy.txt`).

## 1. The six shared plugins that stand elsewhere in the copy

What was read (`heavy/lock_read.txt`, `heavy/lock_check.txt`):

- Both profiles hold the same `lockedorder.txt` (77 lines, 2,487 bytes, SHA-256 begins 68BB42075F605003). It gives
  77 plugins a fixed index in the active load order. 59 of them are active in both profiles.
- Before index 95 the original has `Walking_Inertia.esm` and the copy does not (S3 took it out). Nothing else
  differs there. So every plugin after it stands one place earlier in the copy, unless MO2 put it back.
- 55 of the 59 locked plugins stand on their lock's index in both profiles. Four stand one place earlier in the
  copy than in the original: `ExRB.esp` (lock 105, copy 104), `OWB Remove player gear.esp` (106, 105), `RAD.esp`
  (lock 122; copy 106, original 107) and `New Blood.esp` (lock 124; copy 86, original 87). So MO2 does not hold
  every lock, and what it does cannot be told from the file alone. MO2's code was not read.
- The plugins without a lock that stand between locked ones each moved one free place earlier, and six of them
  crossed locked plugins. 39 pairs of shared plugins differ in order, all of this kind:
  `More Rads In The Ass.esp` before `TFRP - L38 Control Room Overhaul.esp`; `Supplemental Ammo Crafting.esp` before
  seven (Zion landscape enhanced to AfterglowNeonIllumination); `DynamicWeaponSpread.esp` before `B42Descriptions.esp`
  and `The Mod Configuration Menu.esp`; `Faster Terminals.esp` before eight (JustAssortedMods to Mrhouseassasins);
  `Food Effect Tweaks.esp` before `RAD-JustAssortedModsPatch.esp`; `Campfire_Cookin'_NoAddiction.esp` before twenty
  (Reload Reloaded to DAVE_SFX_Patch, with `PerkOut.esp` among them).
- Part A's six in-place readings (`overlap/moved/`) cover all 39 pairs. Only Campfire Cookin' has other winners.
- This move was seen before: `MODLOG.md`, S4 way A (2026-11-27), names Campfire Cookin' at 126 "again" and that
  a restored order did not hold. The heavy lane's reading of 2026-11-28 closed the sorting by looking at
  `pipboy2500_newfeat.esp` only. Nobody read Campfire Cookin's records until Part A.

The records (`heavy/food_copy.txt`, every holder's effects decoded): 17 ALCH records are held by both plugins; for
16 the winner differs between the profiles (Lakelurk Meat is won by `Mirelurks of the Mojave.esp` in both).

| Records | PerkOut's record (wins in the copy) | Campfire Cookin's record (wins in the original) |
|---|---|---|
| Mole Rat, Ant, Bloatfly, Radroach, Rat, Giant Rat, Fire Ant meat (7) | the base game's effects | rads given 1 a second over 3 to 10 s instead of at once (the same sum on five; 5 instead of 3 on Rat and Giant Rat); 5 to 15 less Hunger restored (Mole Rat: the same) |
| Salisbury Steak, Mac & Cheese, InstaMash, Pork N' Beans and their four irradiated kinds (8) | the base game's effects, a condition on the heal, and a second heal of 1 a second for 10 s under conditions (PerkOut's own) | no second heal; the same sum of rads over 3 or 10 s; less Hunger restored on five, less Dehydration added on the two Pork N' Beans |
| Yao Guai Meat (1) | no heal; 10 rads at once; -1 Strength for 120 s under a condition | heal 2 a second for 5 s; 10 rads a second for 3 s; half the Hunger restored; -1 Intelligence for 120 s |

A rad effect with a duration is read here as its magnitude each second; that reading is from the record format,
not from a test. Also lost in the original and kept in the copy: PerkOut's message icon (MICO) on eight of these
meats. With the needs off the Hunger and Dehydration numbers do nothing. No record refers to a form that is
missing. Campfire Cookin's 87 new records (43 foods, 40 recipes, 4 lists) are not touched by the order.

Does food give health in the copy (the user's requirement of 2026-12-07; every effect's conditions:
`heavy/food_cond.txt`): the seven meats heal 1 a second for 5 s with no condition. The eight packaged foods heal
1 a second for 5 s when the player lacks the perk `NVDLC01OldWorldGourmet`, and for 10 s when the player has it
(its second condition is function 136 with the player as argument, read as "the eater is the player"; the
function's name is from memory). Yao Guai Meat has no heal in PerkOut's record; the base game's and Campfire
Cookin's have 2 a second for 5 s. Function 586 is read as IsHardcore: the base game's Hunger effects carry it.

## 2. `pipboy2500_newfeat.esp` on `PipBoy` and `PimpBoy`

Every holder's fields, byte by byte: `heavy/pip_copy.txt`.

- BNAM and DNAM, both records. `FalloutNV.esm` has DNAM as 4 zero bytes and no BNAM. YUP's record has DNAM as 12
  zero bytes and BNAM 0 (the form a later editor writes). `newfeat` has the base game's form. The values are the
  same in all of them: armor rating 0, no flag, DT 0, animation sounds not overridden. Nothing is lost.
- ETYP of `PimpBoy`. `fixy crap ue.esp` sets 7 (body wear); `newfeat` has the base game's 0, which `PipBoy` has in
  every plugin. Both records are non-playable (BMDT's general flags 0x40), so the inventory does not list them. I
  know no use of ETYP on such an item; this is from memory of the record format, not a test.
- MOD3 of `PimpBoy`. YUP names `PimpBoy3Billion\pipboyarmfemale_fixed.nif`, fixy crap ue names
  `pimpboy3billion\pimpboyarmfemale.nif`; `newfeat` names its own meshes on all four model fields of both records
  (`Pipboy2500\pipboyarm.nif`, `Pipboy2500\pipboyarmfemale.nif`). That is the mod's purpose: the Pimp-Boy becomes
  "Pip-Boy 2500 But Mick's". Both mesh files exist in `[NoDelete] MU A Familiar Friend - Pip-Boy 2500` and in
  `[NoDelete] MU Pip-Boy 2500 - High Poly Remake - 2K`.
- `newfeat` also carries no YNAM (the pick-up sound); Part A lists it as the plugin's own change.
- Not seen in the game: the female mesh on a character. S4's takes ran with Spike.

## 3. The needs shown with the needs off

Where they are drawn:

- In play the HUD shows no needs: `rehearsal/r2/p00_bisonsteve.png` has HP, AP, ammo and the compass only. The INI
  that wins for Main And Pause Menus Overhaul (`Wild Card Base INI Tweaks`, line 136 of the copy's `modlist.txt`)
  has `bShowHardcoreNeeds=0`; the copy of that INI in `[H] [MI] Hardcore Needs Rearranged` (line 1251) has 1 and
  loses. Whether MAPMO reads the INI at each start was not read; the picture is the evidence.
- In the wait and sleep menu `[H] Sleep Wait Hardcore Needs` (line 1312, Nexus 85148, version 2.5) adds three
  rows under the hours: MAPMO's icon for water, food and sleep (`bMAPMOIconsSupport=1`) and a number each.
  The number is the need now plus the hours chosen times a rate (`SleepWaitMenu\_Root.xml`): the rate is
  120 divided by the game setting, the setting taken as at least 1, rounded down. With the list's settings (12.5,
  5 and 18) that is 9, 24 and 6 per hour, what the game adds (S5 measured 9.05, 23.86 and 6.01). With our settings
  at 0 the mod divides by 1 and shows 120 per hour for each need: 960 at 8 hours. The number's colour goes from
  green to red by the need's stages (`SWM_Template.xml`), a skull is drawn at the fifth stage, and with
  `bPreventDeath=1` the Wait button is off once a number reaches 1000 (`SWM_WaitButton.xml`): the 8-hour limit of
  S5 and S6.
- The game adds nothing: all three needs read 0 after 25.5 game hours of waiting (S5) and 0 after the load on
  2026-12-07 (the rehearsal).
- In the pause menu, top left, beside the clock (`rehearsal/r2/menu_menu.png`): a small Vault Boy head with X
  eyes and the number 55. The user named it on 2026-12-07 as one of the icons. It is MAPMO's death counter
  (`bShowDeathCounter=1`, `iDeathCounterXPos=90`, `iDeathCounterYPos=1` in the winning INI), not a need.
  `[NoDelete] MU Settings\Config\Main And Pause Menus Overhaul\Death Counter.ini` holds `[CHARACTERS]`,
  `Spike=55` (24 bytes, written 2026-12-06 22:19:49); no other mod folder and not `overwrite` holds the file.
  The count is kept by the character's name. The user's choice: it stays as it is.

The mod's files: one INI, five menu prefabs, one start script, one function file, one texture, one UIO file. No
plugin. No other mod folder of the list holds a file of it or a folder with its name.

Is the list built around the needs: S5 read every mod that uses the three settings and none breaks at 0. Hardcore
stays on (`Hardcore Forever`), with ammo weight, healing over time and companion death. Without the needs the list
loses the survival loop itself (food and water as a must, `Famine`'s scarcity having a cost), which decision 7 of
`docs/wildcard-port.md` dropped on purpose. Not read today: `SleepToLevelUp.esp`; from memory of the mod it holds
a level-up until the player sleeps and does not use the sleep need.

## 4. The Pip-Boy's needs rows and the two profiles (2026-12-07, evening, after Part A2)

The user's wish after A2: the copy as "needs off" without H2O, FOD and SLP on the Pip-Boy's Stats page, and a new
profile "needs on". Decisions 15 to 18 and Part A3 of `docs/final-pass.md`. The game and MO2 were closed; nothing
was changed. Readers: `heavy/stats_vt.py` (a class's vtable by its RTTI name, from the exe file), `stats_scan.py`
(uses of a tile slot in a code range of the memory image), `stats_absref.py` (code that names an address),
`stats_ctx.py` (code around an address); outputs beside them (`stats_*.txt`).

The menu file:

- Two mods hold a loose `Menus\Main\stats_menu.xml`: `[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)` (108,486
  bytes, line 1323 of the copy's `modlist.txt`, on) and `[M] [O] Vanilla UI Extension` (line 1321, off). So VUI+'s
  file is the one the game loads in both profiles.
- In it the six buttons of the Status page are children of `stats_status_container` (id 5): `stats_CND_button`
  (id 28), `stats_RAD_button` (29), `stats_EFF_button` (30), `stats_H20_button` (53), `stats_FOD_button` (55),
  `stats_SLP_button` (57). None has a `visible` line. Each is selected when the container's `user0` equals 0 to 5.
  The pages: `stats_player_head` (the paperdoll, `user0` 0), `stats_radiation_container` (1),
  `stats_effects_container` (2), `stats_dehydration_container` (3), `stats_hunger_container` (4),
  `stats_sleep_container` (5); each is also shown while the mouse is over its button (VUI+'s hovering). The three
  needs pages hold tiles the engine fills by id (54 and others, "templated items are added here in code").
- `[FOMOD] [1k-] [ESP] [INI] Pip-Boy UI Tweaks` (a list mod) colours the labels: its start script
  `ln_PipBoyUITweaks.txt` injects a text into `stats_status_container\stats_H20_button\stb_text_box` (and FOD, SLP,
  RAD) once, at the game's start, and hides the button's own text. That it does this outside the Pip-Boy shows
  that the Stats menu's tiles exist from the game's start and are not built at each opening.

The engine (memory image `reference/fnv/probe/mem/`, the lab's game; the exe's code is encrypted on disk, its
`.rdata` and `.data` are not). `StatsMenu`'s vtable is 0x0106FFD4. Trait numbers are read from the code; their
names are xNVSE's, from memory: 0xFA3 `visible`, 0xFAF `target`, 0xFC4 `string`, 0xFCB `clicksound`, 0x1004
`user0`.

- The menu keeps a tile for each id below 60 at `this + 0x90 + 4 * id` (0x0071FA50). The three buttons are the
  slots +0x164 (53), +0x16C (55) and +0x174 (57). Only four functions use them (`stats_scan.txt`).
- 0x007DC4F0, the menu's update: a byte at 0x011A0AE1 holds the Hardcore state of the last update. When the
  player is not in Hardcore and the byte is 1, the engine writes `target` 0 and `visible` 0 on the three buttons;
  when the player is in Hardcore and the byte is 0, it writes 1 and 1. Otherwise it writes nothing. The byte is 1
  in the exe file and no other code names it. So in a Hardcore game the buttons are visible because the menu file
  does not hide them, and the engine writes `visible` 1 over anything the file says whenever Hardcore goes from
  off to on.
- 0x007E0060 sets the Status subpage: it takes an index from 0 to 5 when the player is in Hardcore and 0 to 2
  otherwise, and writes it into `user0` of tile 5. The update also puts an index above that limit back to 0.
- 0x007DB680, the keys: on the Status tab the codes 1 and 2 (Up and Down, keyboard and pad) add -1 or +1 to the
  index, call 0x007E0060 and play the click sound of the button with that index. So Up and Down count six
  subpages in Hardcore whatever the menu file draws.
- 0x007DCC80 writes the label text of the three buttons from game settings; 0x007DF620 writes `_enabled` on them
  when a pad is connected.
- The player's Hardcore test is 0x004D1360. `StatsMenu`'s code calls it at thirteen places
  (`stats_ctx.txt`; its first entry, 0x007D13DA, is another menu's). Five are about the needs rows: 0x007DC615 and
  0x007E0073 (the index limit), 0x007DC648, 0x007DC714 and 0x007DC7C7 (the update's show and hide). 0x007DC558
  updates the three needs pages. The other seven are about healing: 0x007DB5E7 and 0x007DC263 take the doctor's
  bag instead of the stimpak for a click or a hover on a limb, 0x007DF390, 0x007DF459 and 0x007DF477 switch the
  healing buttons, 0x007E05FD and 0x007E06FD test the limbs' condition (read from their first lines only).

What follows for a changed menu file: the three button tiles and every id in the three needs pages have to stay
(the engine writes to them without a check seen in the code read); their `visible` cannot be used to hide them;
Up and Down will reach the indexes 3, 4 and 5, so the file has to show something for them.

The needs-off parts on disk (all in `[NoDelete] MU Settings`, line 11 of the copy's `modlist.txt`):

- `NVSE\Plugins\Tweaks\GameSettings\MU_NoNeeds.ini` (86 bytes): the three rates at 0. No other `.ini` or `.txt`
  under `mods\` names the three settings.
- `Config\HealingSystems.ini`: differs from the list's winner (`FNV Wild Card Hardcore INI Tweaks`, line 134) in
  two lines, `bDoctorHealingAdvancesNeeds` and `bDoctorRadRemovalAdvancesNeeds`, 0 instead of 1.
- `Config\EnhancedMovement.ini`: differs from the same mod's file in three lines: `bDrainH2O=0` (S5),
  `iSprintSpeedBonus=62` and `bAgilityAffectsSpeed=0` (S3, S3b). Only the first is about the needs.
- Nothing of ours reads the needs: no file under `plugin`, `aim-assist`, `flashlight`, `pad-tap`,
  `pipboy-clock-fix` or `glove-first-person` names a need, the three settings or the Hardcore test (grep).

The profile folder: `settings.ini` has `LocalSaves=true` and `LocalSettings=true`; `savepath.ini`, `initweaks.ini`
and the three game INIs name no profile. So a copy of the folder on disk is a second profile with the same lists
and its own saves. The list also ships Casual profiles (Hardcore off); they are not used here.

Not read: whether the item cards of food and water still list H2O and FOD lines with the needs off (the base
game lists an aid item's effects in Hardcore, so likely yes); whether JIP's `InjectUIXML` fails quietly when its
path is missing (the chosen change keeps the path).
