# Start 1 and D4 (2026-12-13, 13:31 to 13:39)

Start 1: program "FNV Wild Card", profile box on the copy. The game (NVSE loaded, nvse.log 13:31:57, DynamicReflections.dll
loaded) opened Fallout's own launcher with "Detecting Video Hardware" instead of the main menu: the shipped
falloutprefs.ini names "NVIDIA GeForce RTX 4060 Ti", this PC has an RTX 3050. No crash, no crash log, no dump.
docs/wildcard-install.md D13 names this case: "If the game's launcher shows instead, repeat D4."
So start 1 ended before the main menu, at the launcher; the shipped INI files do not reach the menu on this PC.

D4 was done in that same launcher (user, screenshot D:\Pictures\Screenshots\Screenshot 2026-12-13 133505.png):
OK to the detection, Options: Ultra, Windowed off, 1920 x 1080, OK, EXIT (no Play).

What D4 left (diffs against the list's Modern profile in d4\*.diff.txt, the files in d4\):
- fallout.ini is now byte for byte the game folder's Fallout_default.ini (19,959 bytes, write time 2026-11-26 02:15:25):
  STestFile2= empty, but also SLocalSavePath=Saves\ (was __MO_Saves\), no bUseMyGamesDirectory, no [Launcher]
  bEnableFileSelection, no "Fallout - Invalidation.bsa" in SArchiveList, SInvalidationFile=ArchiveInvalidation.txt.
  Dev Mode's fallout.ini (D4 at 2026-11-26 13:22) is in the same state. The stock hardcore performance profile's
  (14:35) has __MO_Saves\ and the invalidation BSA again: MO2 is expected to write those back at the next Run. Checked
  after start 2.
- falloutprefs.ini: RTX 3050, bFull Screen=1; equal to the stock hardcore performance profile's but b30GrassVS=0.
- falloutcustom.ini unchanged (A7B071DA).

After: profile box back on needs-on; guard: 1 change (Modern Mode Hardcore INI Tweaks\...\nvse_stewie_tweaks.ini, Stewie
added its missing keys) restored, the session's file in [NoDelete] Modern Output; check "as before".
verify: the needs-on modlist.txt got -[NoDelete] Modern Repair and -[NoDelete] Modern Output (54 bytes, nothing else),
and B42Optics.ini (Modern only) a new write time with equal bytes. Old freeze kept as
final-needs-on\freeze-20261213-before-modern, make written again, verify "frozen set unchanged".
mm_copy check --d4 d4: passed.
