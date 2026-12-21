Fighters fight to the end. In 0.38.0 many enemies broke off and fled before they had been hit, because the plugin's flight decision weighed the odds for every man. With `[F10] bNoGiveWay = 1` a fighting man no longer runs on the odds; badly hurt, he moves to cover or to an ally and fights on. Civilians, brahmin, critters and Cowardly men still run.

**The weak man's escape.** When a gang that had at least three men has lost a third of them and still has two or more, its weakest man may break off: through a door, to his home if it is far from you, or to a point 3000 units beyond him. Out of your view and 3500 units away, he got away ("A {kind} got away from you. This is not over.") and later comes back as a rival. One escape at a time, at least 300 seconds apart.

**The man who got away keeps away.** A placed man whom the game will not remove alone stays in the world after his escape. Until his rival returns he goes to his place in every fight with you and waits there; within 1000 units, with nowhere to run, he fights. If he dies first, a message says so: "The {kind} who got away from you is dead."

**Rivals return sooner:** a quarter of a game day to three game days after the escape (two to four before), half a game day between two returns.

**Fixed:** an escort of a returning rival whose placement the plugin refused stayed in the world with no orders; it is now disabled and removed.

The DLL is version 41, the one played in the author's copy of FNV Wild Card since 2026-12-21 (sha256 `95a3ee5a6c6904f90a2edc51c83fc48cfa36360c9fbb1a372f8bf796bcbdfa48`); versions 39 and 40 were not released on their own. The INI has the new `[F10]` keys and the new `[Rival]` days; the F10 table and the Stewie's Tweaks fragment are 0.38.0's; the rivals table has one new text line. The save's rival record is unchanged, so saves made with 0.38.0 load as before.

**Known, not fixed in this version.** One player reported broken camera and movement in a save after removing NVCombat in the middle of a game. The cause is not known yet; keep a save from before you install NVCombat.

**Install.** With MO2, install the zip as a mod. By hand, unpack it into `Data`. `NVCombat_README.md` in the zip has every section, other camera mods, uninstalling and the log.

Written by Claude (Anthropic) in Claude Code under the author's direction; the author made the decisions and played every in-game test. MIT licence.
