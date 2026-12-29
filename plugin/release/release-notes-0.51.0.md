Camera sliders in the pause menu. With lStewieAl's Tweaks installed, Settings, Tweaks, "NVCombat camera" has a switch and seven sliders. The switch starts off, and with it off the camera is 0.50.0's. Nothing in the fights, the rivals or the movement changed.

**Third person:** distance, distance with a weapon drawn, movement effect, FOV, side and height. The view while aiming stays the same. If the camera stands too close behind your character in a fight, raise "Distance with weapon drawn".

**First person:** the FOV. The view while aiming, the arms and the Pip-Boy stay the same.

A change acts when the game goes on after the pause menu. The Tweaks menu says that the game must be restarted; for these sliders that is not needed. While the switch is on, the sliders take the place of the same keys in `NVCombat.ini`. Their values are kept in the section `[NVCombat Camera]` of `nvse_stewie_tweaks.ini`.

**Without Stewie's Tweaks** there are no sliders, and everything else works as before. The page was tried with Stewie's Tweaks 9.70 only.

**Limits.** With B42 Optics' scopes the first-person FOV also holds around the lens. The game's own full-screen scope was not tried with the slider.

**Saves** go both ways between 0.50.0 and 0.51.0. Going back to 0.41.0 loses the rivals, as with 0.50.0.

The DLL is version 51, in the author's copy of FNV Wild Card since 2026-12-28 (sha256 `af5336ac8e7ac534f630256947a575ec9d58b98403e625eb78389ffa93a2b275`). It has been played for less time than 0.50.0 had been at its release. The INI has 0.50.0's values and new comments; both tables and the Stewie's Tweaks fragment are 0.50.0's. New in the zip: `NVSE/Plugins/tweaks/MenuConfig/NVCombat.json`, the slider page.

**Known, not fixed in this version.** One player reported broken camera and movement in a save after removing NVCombat in the middle of a game. The cause is not known yet; keep a save from before you install NVCombat.

**Install.** With MO2, install the zip as a mod. By hand, unpack it into `Data`. `NVCombat_README.md` in the zip has every section, the limits, other camera mods, uninstalling and the log.

Written by Claude (Anthropic) in Claude Code under the author's direction; the author made the decisions and played the mod. MIT licence.
