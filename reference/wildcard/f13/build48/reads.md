# F13, version 48, step 1: the three reads (2026-12-22, middle lane)

Image of 2026-11-25, `study2/st.py`. Nothing tried in the game. `sites.py` compares the words and bytes with `engine.h`
(`sites.txt`). All three are as item 2 of "After the short start, decided" has them.

**a. The slot and the function** (`../hop/hide_execute_dis.txt`, `../hop/hide_helpers_dis.txt`).
- 0x108CDD8 (`CombatActionHide`'s vtable, +4) holds 0x97D2D0 and is the only word or call that names it.
- 0x97D2D0: thiscall, the controller at [ebp+8], the plan step's value as an int at [ebp+0xC] (`fild`), `ret 8`. It takes
  0x40 bytes, calls 0x9D6030 with the path object, the time, 0, 0, and gives the new procedure to 0x9801B0 as its last call.
- 0x9801B0 frees the old procedure at the controller's +0x88, stores the new one there (0x980216) and calls its virtual +8,
  for a Hide 0x6ECD40, which only writes the controller to +4. So the state (+0x10) is still 0 when 0x97D2D0 returns.
- New: in this image 0x9801B0 starts with a jump into itr-nvse.dll (+0x8BDF). The image is `lab`'s; no file of that name is in
  Wild Card's folder. The plugin does not depend on it: it writes only a procedure whose vtable and state are a new Hide's.
- The page is .rdata, read only. `ChainVtable` makes it writable for the one word and sets the old protection back, as for
  Advance's start test.

**b. The procedure's fields** (`../hop/hide_action_dis.txt`, `../study2/hide_proc_dis.txt`).
- The constructor writes 0 to +0x10 (0x9D6071), the time to +0x14 (0x9D607E), its third argument to +0x3C (0x9D60B1) and its
  fourth to +0x3D (0x9D60BA).
- Between 0x9D6030 and 0x9D6820 +0x3D is named twice: that write, and the update's read at 0x9D6516.
- The timer (+0x18) is started from +0x14 when the hiding starts (0x9D63F3 on the spot, 0x9D64B1 after a way), so a time
  written before the first update counts whole from the arrival.

**c. The Move's arrival for a Hide plan** (`../hop/move_proc_dis.txt`, `../hop/place_kept_dis.txt`).
- The states: 0 new, 1 on the way to the place, 2 on the way to a cover beside it, 3 in that cover.
- The way with a cover between (state 2) is open to type 10: the third byte of its row in the place types' table (0x11A5652 +
  8 x type, read at 0x9D74A6) is 1.
- An arrival in state 2 does not end the Move: it goes to 3 (0x9D798B), and 3 ends in 0 (0x9D7B66), from which it goes to the
  place again as 1. The Move ends well at one point only, 0x9D7A0F, after the call at 0x9D7A04, and is then in state 1.
- That call, 0x99AA10, clears the kept place when its type (+0x14) is the Move's (+0x3C) (0x99AA60 to 0x99AA68): type 10 for
  both. So after every arrival at a hide place the kept place is gone, and the next ask reaches 0x99B1C9.
