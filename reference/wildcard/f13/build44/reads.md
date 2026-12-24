# F13, version 44, step 1: the four reads (2026-12-22, middle lane)

Image of 2026-11-25, `study/st.py`. Nothing tried in the game. `sites.txt` compares the first bytes with `engine.h`.

**a. The view test 0x9A7940** (`view_dis.txt`, `view_callees_dis.txt`, `collector_dis.txt`, `collector_vt_dis.txt`). As the
second study has it: cdecl, (looker, target actor or 0, from, to, unused, layer or -1 for 37), plain `ret`, a bool in al.
- `from` gets 0.75 x the looker's height (0x9A7FA0), `to` 0.75 x the target's with a target actor (0x9A8460 with 2, 1; a
  tenth of his height when he is down).
- New: the hits go to a SpecificItemCollector (0x62A320). It leaves out a hit whose layer and collision group are those it was
  made with: the target actor's with one, else the looker's. So with a target actor the ray passes that actor's own body,
  and without one it stops at it.
- Consequence: a point behind a man, seen from the target, reads "hidden" on open ground when he himself is in the way. The
  plugin then gives him as the target actor and lowers `to` by about what the engine adds (`tac::OwnBodyInWay`, `kChest`).
- The call at 0x483710 on either side does nothing (`ret`).

**b. The terrain's height 0x4572E0** (`height_dis.txt`, `height_callees_dis.txt`, `height_callees2_dis.txt`,
`height_callees3_dis.txt`, `helpers_dis.txt`). thiscall on the TES object, (xy, height), ret 8, a bool in al.
- It writes -2048 into the result first. The cell comes from the grid (0x451900), else from the worldspace's map without a
  load (0x461C20 with 0). 0x4511E0 wants the cell's state (+0x26) in 2 to 6. Otherwise 0.
- 0x546FB0 gives the cell's land, 0 for an interior or the form flag 0x400. **When the cell has none it makes one (0x2C bytes)
  and writes it to the cell's +0x4C.** That is the only write and the only allocation. No lock was seen.
- 0x53F180 reads the height out of the land's data (+0x28); without data the cell's water height and 0.
- The plan wanted a function that only reads. Arca decided (2026-12-22): used, with a look first. The plugin reads the grid
  itself and calls only for a point whose cell is in it, outdoors, in state 2 to 6, without the flag 0x400, with a land that
  has its data. On that way nothing is written but the result. Any other point is left out.

**c. The cover search 0x99B8E0** (`../study/cover_search_dis.txt`, `../study2/fleeplace_dis.txt`). The call at 0x99F338 pushes
type, place, path object, state + 0xEC and 0 for the weapon, `this` is the state; ret 0x14.
- On success, path object: +4 the type, +8 the target's point, +0x14 the cover's location (0x54 bytes), +2 its byte +0x4C,
  +0x68 the cover edge, +0x6C the edge's stamp, +0x70 six bytes, +0 set to 0. State + 0x1FC gets a time. On failure +4 and +8
  are written too.
- The path object is new at each FindCombatLocation (0x99AD35), so nothing of it stays to the next ask.

**d. The plan during an ask** (`controller_update_dis.txt`, `plan_steps_dis.txt`). The controller's update empties +0xA0, plans
(0x97DFA0), writes the new plan to +0xA0 (0x97DFAB) and then runs its steps (0x994050, called at 0x97DEC8 and 0x97E05E only).
FindCombatLocation runs inside such a step.
- So during an ask +0xA0 holds the plan that asks, and its goal is always one of the two that hide (15, or 9 Ambush). It says
  nothing about whether an earlier place was taken. The self-check therefore reads the goal at the verdict only, the
  plan's second branch.
