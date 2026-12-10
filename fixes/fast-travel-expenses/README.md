# Fast Travel Expenses, the map crash fix

`[H] Fast Travel Expenses` (a mod of the list) sets an event handler on A and the left mouse button while the
map menu is open. It calls JIP's `GetMenuTargetRef 1023` on every press, on every tab. JIP 57.30 reads
`MapMenu->mapMarker` without a check; on the Quests tab, after a quest is picked, that pointer can be stale, and
`Tile::GetValue` reads freed memory. Two crashes: `CrashLogger.2026-12-08-15-12-05.log` and
`CrashLogger.2026-12-08-22-18-18.log` (both: MapMenu open, `Cmd_GetMenuTargetRef_Execute`, `Tile::GetValue`,
called from `LN_ProcessEvents`). The user: both times right after picking another quest on the map.

The fix: `gr_Fast Travel Expenses.txt` is the mod's file with one check before line 51: the handler returns
unless `MapMenu/GLOW_BRANCH/MM_Tabline/_CurrentTab` is 1, the World Map tab (Vanilla UI Plus's `map_menu.xml`
shows `MM_WorldMap_ClipWindow` at that value). If the path were wrong, `GetUIFloat` gives 0 and the handler never
runs: fast travel is free, and nothing crashes.

Installed in `[NoDelete] MU Settings\NVSE\Plugins\scripts\`, which stands above the mod in both MU profiles. To
undo: delete that file.

Not tried in the game yet. The test: on the Quests tab pick another quest (the crash's path), then on the World
Map tab click a far marker: the prompt must name a price.
