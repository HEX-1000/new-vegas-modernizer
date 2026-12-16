Fixed: the rival part was off in a game without Stewie's Tweaks' inline at 0x4839C0. Version 37 (0.37.0) started the rivals only when the first 16 bytes of the game's function at 0x4839C0 were the code that Stewie's Tweaks writes there with `[Inlines] bMisc = 1`; in any other game `NVCombat.log` said "rival: OFF (the game's form lookup (0x4839C0) does not start as read)". NVCombat never calls that function, so version 38 only logs which code it found there. The rivals now need no other mod; JIP LN NVSE still gives them their names and their walk toward you.

Nothing else changed: the INI, both tables and the Stewie's Tweaks fragment are the files of 0.37.0. The DLL is version 38, the one played in the author's copy of FNV Wild Card since 2026-12-15 (sha256 `afc898d8b2ed84518581170ca912cdd8e91745fe01a30869e5cd4148f84760e5`).

**Players of FNV Wild Card 5.8.** The list ships Stewie's Tweaks 9.70 with `[Inlines] bMisc = 1`, which puts a faulty "is this list empty" test into the game; in the author's copy the player then, in some starts, could not draw a weapon. This is not NVCombat's fault and NVCombat does not change it. The note: https://github.com/HEX-1000/new-vegas-modernizer/blob/main/docs/findings/list-empty-test.md

**Known, not fixed in this version.** One player reported broken camera and movement in a save after removing NVCombat in the middle of a game. The cause is not known yet; keep a save from before you install NVCombat.

**Install.** With MO2, install the zip as a mod. By hand, unpack it into `Data`. `NVCombat_README.md` in the zip has every section, other camera mods, uninstalling and the log.

Written by Claude (Anthropic) in Claude Code under the author's direction; the author made the decisions and played every in-game test. MIT licence.
