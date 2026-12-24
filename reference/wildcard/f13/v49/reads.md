# F13, version 49, step 1: the reads (2026-12-23, middle lane)

The exe's image of 2026-11-25; xNVSE's source at the tag 6.3.10 (9c44421); JIP LN's source at 5a30ac4 (2024-05-25); the profile's
plugins. Nothing tried in the game. `sites.py` compares the words and bytes with `engine.h` (`sites.txt`). Every read is as items 4
and 5 of "After the long play, decided" have it.

**a. The command** (`cmd_disable_dis.txt`). `Cmd_Disable` (0x5C45E0), after its arguments are read:
- It does nothing more for no reference, one with the flag 0x800 (disabled, 0x440DA0) or one with the flag 0x4000 (0x4077C0).
- With an enable parent (0x56A9F0) it only prints its message and returns (0x5C4663 to 0x5C4739).
- Without one (0x5C4740): with a fade argument above 0 it prepares the fade. Then, in both cases, the call at 0x5C47B6 with the
  reference and the flag "fade above 0". Behind the call it sets bit 0 of the script's event list (+4) and returns.
- So for a line without a fade the call is all that puts a reference away. The plugin gives the flag as 0.
- A direct call skips the check of the flag 0x4000. It is not made in the plugin: xNVSE's header names the flag "temporary", and
  originals with an enable parent are placed references.

**b. 0x5AA500** (`disable_list_add_dis.txt`). cdecl, two arguments (the reference, the fade flag), the caller cleans the stack.
- Under the lists' lock 0x11CACF8: the reference leaves the enable list 0x11CACA8 and goes on the disable list 0x11CAC98 (with the
  flag on 0x11CACE8), once. It looks at no parent.
- First bytes: 55 8B EC 6A 00 B9 F8 AC 1C 01. The plugin compares these ten; behind them comes a call.
- Two other callers in the exe: 0x475E94 and 0x5C489D (`disable_list_add_xref.txt`). The first was not read further, the second
  lies in the commands' code.
- 0x5AA720 empties the list with 0x574400 for each reference (`disable_list_empty_dis.txt`).

**c. xNVSE and JIP LN.**
- xNVSE's hook at 0x5C47B6 (`Hooks_Other.cpp`, `DisEnable::OnDisable`) sends its event "ondisable" and then calls 0x5AA500 with the
  same two arguments. A direct call skips that event: a script that listens for `OnDisable` is not told. xNVSE itself needs nothing
  there.
- JIP LN's `TESObjectREFR::Disable` calls 0x5AA500 directly with the flag 0. It too refuses a reference with an enable parent (the
  test of +0x52).

**d. The worldspace's parent.** JIP LN: `TESWorldSpace`, `parent` at +0x70, the form type 0x41. xNVSE has the same offset, marked
"confirmed". In the exe the worldspace's save reads +0x70 and writes it as `WNAM` (0x5841C4 to 0x5841E1; `wnam.txt`).

**e. The worldspaces with a parent** (`world_parents.py`, `world_parents.txt`; the copy's profile and needs-on, the same in both).
- 17 of 33 have one. 00148C05 "WastelandNVmini" has 000DA726, the Mojave.
- The longest chain is one step. Freeside (three parts), the Strip, the Fort, Boulder City, Gomorrah's yard, the Lucky 38 and the
  greenhouse have the Mojave too; the Divide's worlds have 04004D5D, Higgs Village has Big MT.

**f. Put state 4 in version 48** (`rival_math.h`, `Unpack`). The check `s.put > kPutStays` makes the whole record "not understood":
versions 47 and 48 read no rival and no leftover from a save that holds a 4 (older ones do not read a version 2 record at all).
Nothing else of the save is lost.
The record's version stays 2. A save of version 49 without a 4 is read by versions 47 and 48 as before.
