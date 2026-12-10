# Perk conflicts and prerequisites (read 2026-12-08 from the perks' CTDA conditions and the S6S/PerkOut scripts)

Removed by script: S6S `SCPTS6SOnAddPerk` removes Ideologue when Twisted is added and the other way round.
Exclusive by condition, karma-bound effects (GetIsAlignment): Lonesome Road's Just Lucky I'm Alive (neutral),
Thought You Died (good), Ain't Like That Now (evil). Sweet Six Shooter works only at good karma; Overt Coercion and
Notorious E.V.I.L. only at evil karma; Ideologue and Twisted change effects with karma.
Chains (the second asks for the first): Cannibal > Ghastly Scavenger > Them's Good Eatin'; Wild Wasteland > Miss
Fortune, Mysterious Stranger; (Miss Fortune or Mysterious Stranger) > Notorious E.V.I.L.; Alertness > Walker
Instinct; Solar Powered > Broad Daylight; Anodized Armor > Anodized Arsenal; Grunt > Full Metal Jacket; Indirect
Bartering > Overt Coercion; That's Not A Knife > This Is A Knife; (Cowboy or Sweet Six Shooter) > Desperado;
Basher > Basher Harder > Basher Rage > Basher Hurtmachine; Living Anatomy > Piercing Bash; Terrifying Presence >
Wild Swings.
Sex: Lady Killer, Confirmed Bachelor, Action Boy, Rocket Guy (male); Black Widow, Cherchez La Femme, Action Girl,
Rocket Girl (female). PerkOut's effects check the target's sex, not the player's.
Hardcore only (IsHardcore): Survivalist, Fight Hungry, Thirsty, Hardy, trait Dustbowl.
Level 1 only (traits): Logan's Loophole (also caps the level at 30), Sex Appeal.
Tag skill traits: Ascetic (Unarmed), Assassin's Step (Sneak), Scientific Method (Science + Energy Weapons),
Trader's Touch (Speech + Barter), Carpet Bomber (Explosives or Big Guns).

## Gore (the user wants none: no exploding bodies, no ash or goo piles), read 2026-12-08
- The explode-on-kill effect is the magic effect `BloodyMessEffect` (00079AE4). Perks that grant it: Bloody Mess
  (00094EBA, FalloutNV.esm, playable) and PerkOut's trait version POBloodyMess (7F007FAC). Never add either.
  The only other spell with that effect, `PerkMS03DreamCrusher`, is not used by any record in this load order.
- No other perk in the load order mentions exploding, ash, goo or dismemberment in its text.
- Ash and goo piles are the critical effect of energy weapons, not a perk: they happen on a critical kill with any
  laser or plasma weapon. Perks that raise crit chance make them more frequent (Laser Commander for lasers, Finesse,
  and the like). Meltdown makes energy kills burst in a damaging corona.

## Final gore check of the 191 perks taken (2026-12-08)
`mu_perks2` ran clean (ConsoleOut: 11 removed, 209 added, multi-rank perks at full rank). Read every taken perk's
entry points, its abilities (spell > magic effect > script) and the perk-related scripts of S6S, PerkOut, B42Bash and
the DLCs. No taken perk carries BloodyMessEffect, an explosion, or a script that kills with dismemberment or leaves
ash or goo. 30 taken perks raise critical chance or damage (Laser Commander, Set Lasers for Fun, Metacarpal Mayhem,
Desperado, Hidden Weapons, Sniper, Ninja and others): more critical kills, so energy weapons' ash/goo deaths come
more often. Dead Money's own scripts dismember Ghost People and blow up bomb collars: story, not perks.
