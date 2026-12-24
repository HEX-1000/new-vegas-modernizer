# F13, version 45, step 1: the three reads (2026-12-22, middle lane)

Image of 2026-11-25, `study/st.py`, `study2/lin.py`. Nothing tried in the game. `sites.txt` compares the bytes with
`engine.h`.

**a. The cover search's call 0x99AF40 in FindCombatLocation** (`../study/find_location_dis.txt`, `path_test_dis.txt`).
- `this` is the state ([ebp-0xA0]); pushed, last argument first: type [ebp+8], place [ebp-0x14], path object [ebp-0x20],
  state + 0xEC, the weapon (0x7031C0 on the controller: its +0xF0); ret 0x14. The jump table at 0x99B4DC (index bytes at 0x99B508)
  sends types 2, 4 and 5 there and no other.
- The answer goes to [ebp-0x25]. 0: the location fails (0x99B459: place and path object freed, the type's cost FLT_MAX). 1: a
  place without a space gets the man's (0x99B520); a place that is not (0, 0, 0) must pass 0x9A02A0.
- 0x9A02A0 refuses a point outside the combat area, or guard area, of a man who has one, and a point within 128 units of a
  place that failed in the last 10 s (0x9A0F40, state + 0x174).
- After it, 0x99B400 looks at the path object's +0x68 (the cover edge): 0 frees the object and keeps the place alone.
- New: for types 0 to 2 and 4 to 6 (the byte at 0x11A5650 + 8 x type is 1) an earlier location of the same type is copied
  into the new place and its cover into the new path object (0x99AE04 to 0x99AE20) before the search. So `place` can come in
  filled and +0x68 can hold an old edge when the search answers 0. The plugin gives no point then: the old cover would be tied
  to it. The search is asked at every FindCombatLocation of type 4.

**b. The role at 0x9AAC5B in the world state's build 0x9AA4E0** (`role_place_dis.txt`, `../study/worldstate_dis.txt`).
- 0x9AAC30 asks the group for its strategy, [ebp-0x48]; 0 jumps to 0x9AAC58, `mov ecx, [ebp-0x2C]; call 0x516BF0` (returns
  the state's +0x90; no argument, `ret`). There [ebp-4] is the actor and [ebp-0x9C] the world state.
- The setter 0x9AAD00 is thiscall on the world state, (property, value), ret 8. It writes the value at + 4 x property.
- Without a strategy the property is not written, and it is 0: the build starts with 0x9AA4B0, which clears the 0x5C bytes.
- 0x9AA4E0 has one caller, the planner (0x994C3B). Goal Flank is the only one that asks for 0x13 = 1 (0x984F1C).
- So the property can be set at 0x9AAC5B with what the handler has there: the caller's frame.

**c. The CSV's `role`** is the word +4 of the man's entry in the group's member array (engine.h, kMemberRole), the engine's. The
plugin's role is not written there. The engine's role counts for the planner only while the group runs a strategy (group +0x28).
The controller's group is its +0x80 (0x4FB070).
