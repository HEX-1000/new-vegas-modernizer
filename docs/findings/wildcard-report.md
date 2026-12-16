# The report to the makers of FNV Wild Card

Where: the list's Discord (`discordURL` in the list's `modlists.json`; the Nexus page 85177 sends support there,
its Posts and Bugs tabs were empty on 2026-11-26). The list is still 5.8 (`dateUpdated` 2025-05-30, read
2026-12-17). Posted by the user. The link works only after the note is pushed (publish-order A 3).

## Text (under Discord's 2000 characters)

```
Bug report for FNV Wild Card 5.8, with the cause and a fix.

5.8 ships lStewieAl's Tweaks 9.70 with [Inlines] bMisc = 1 in every profile. In 9.70 that inline replaces the engine's "list is empty" test at 0x8256D0 with an SSE compare (xorps; comisd xmm0,[ecx]; sete al). It reads a list head's item and next pointers as one double. When the next pointer lies from 0x7FF00000 to 0x7FFFFFFF, the double is a NaN, comisd reports it as equal, and the list is called empty. If the heap gives out blocks in that range while the data loads, lists are cut there.

What we saw: the player's list of animation files came out short (297 to 1151 of 1317) in 6 of 6 test starts, so the player sometimes could not draw a weapon. With bMisc = 0: whole in 6 of 6. With only that one test put back right: whole in 15 of 15.

Stewie's Tweaks 10.05 (current on Nexus) holds the right integer test and not 9.70's code, so updating Stewie's Tweaks in the list should fix it. Until then, [Inlines] bMisc = 0 works around it, but it also turns off the other bMisc inlines.

Our profile is Hardcore Performance with a few interface mods added; an unchanged profile was not tested. The fault depends on where the heap's blocks land, so it may come less often there. The same test is used by 939 call sites in the game, so other lists may be cut too; only the animation lists were measured.

Full note (the byte runs, the measurements, how to check your own game):
https://github.com/HEX-1000/new-vegas-modernizer/blob/main/docs/findings/list-empty-test.md
```
