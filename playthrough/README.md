# Playthrough (started 2026-12-08)

Profile: `[NoDelete] MU Hardcore Performance Needs On` (the user's choice on 2026-12-08; replaces decision 21's
needs-off copy for this character). No tests: the user plays and reports crashes and notes.

Traits: the user picks them in game at Doc Mitchell's own trait screen, not by console.

Start, inside Doc Mitchell's house, after the last character edit screen has closed and before the front door:
1. Console `bat mu_lvl`: level 50 (cap: lStewieAl `iMaxCharacterLevel = 0`, so 30 + 5 per DLC), all SPECIAL 10,
   all 13 skills 100 (base values; trait modifiers still apply on top).
   The file is `mu_lvl.txt` in the game root, `C:\Modlists\FNV Wild Card\[NoDelete] Stock New Vegas`.
2. Perks (not traits): chosen by the user from `perks.md`, written into `mu_perks.txt` in the same root, console `bat mu_perks`.
3. Loadout: chosen by the user, IDs from `items.tsv`, written into `mu_items.txt`, console `bat mu_items`.

`perks.md` and `items.tsv` carry this profile's load order on 2026-12-08 (S6S Perks = 81, PerkOut = 7F).
Re-read them if a plugin is added, removed or moved.

Perks 2026-12-08: the user's two lists were the perks WANTED (the first said "istemediğim" by mistake). The first
batch `mu_perks.txt` added the 11 perks outside the lists; `mu_perks2.txt` removes those 11 and adds the 191 listed
perks with all ranks (209 addperk lines). Never: Bloody Mess (both). Not taken: karma perks other than Overt
Coercion and Thought You Died, Intense Training, Here and Now, Tag!.

Loadout 2026-12-08 (`mu_items.txt`): Chance's Knife; Ranger Sequoia (.45-70); A Light Shining in Darkness (.45 Auto);
Paciencia (bolt-action, .308); Assault Carbine (5mm; no AK-47 in the load order) with the three GRA mods; Desert
Ranger Combat Armor and Helmet, Ulysses' Duster, Sunglasses; meds, disease cures (SimpleDiseases), water, pre-war food.

Red "!" on the Desert Ranger helmet (2026-12-08): ArmorMerge.esp gives the ranger and riot helmets a biped model list
(BIPL) of eye glow add-ons, `armor\headgear\combatrangerhelmet\EyeLightGreen.nif` / `EyeLightRed.nif`. Those meshes
live only in the mod `[PH] Ranger Helmet Lumen Lights`, which Wild Card disables in every Performance profile, ours
included. Helmets hit: NCR Ranger Combat Helmet (00145EC5), Riot Gear helmets (04008856, 04008859, 0400885A),
Desert Ranger Combat Helmet (0201124D). The glow meshes hold an NiPointLight each.
Decision (user, 2026-12-08): enable `[PH] Ranger Helmet Lumen Lights` in the Needs On profile (meshes only; its
plugin is .mohidden, so the load order and every form ID here stay the same).
