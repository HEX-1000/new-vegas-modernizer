# Version 47, step 1: who attacks the player on sight (2026-12-22, middle lane)

Image of 2026-11-25, `reference/wildcard/f13/study/st.py`; faction records from the copy's profile (`factions.py`, `factions.txt`).
Read in code and records only. Nothing was tried in the game.

**Result.** Neither command is the test, and the fallback as step 1 words it ("the command without the second") does not exist
either: a grudge after a hit enters both commands, and `GetFactionRelation` also says no for a Fiend the player has not hit.

| Case | wanted | `GetShouldAttack` | `GetFactionRelation` = 1 (enemy) |
|---|---|---|---|
| a Fiend, not hit | yes | yes | **no** (0, neutral) |
| a man whose faction reputation made hostile | yes | yes | yes |
| a man of a friendly faction with crime tracking, hit by the player | no | **yes** | **yes** |

**The commands.** `GetShouldAttack` (opcode 0x1042, execute 0x5C74D0, evaluate 0x59ED30) calls 0x8B06D0 on the man with the player.
`GetFactionRelation` (0x11C2, 0x5D9270, 0x5A46D0) calls 0x8B87A0. 0x8B06D0 calls 0x8B87A0 too.

**0x8B87A0, the relation** (`reaction_dis.txt`, `callees_dis.txt`): 0 neutral, 1 enemy, 2 ally, 3 friend.
- It walks the man's factions (his base's list, and the extra data 0x5E, the faction changes) against the target's, and takes each
  pair's entry in the list at the man's faction +0x24 (0x8B8740).
- For the player it looks first at the faction's flag 0x10 at +0x34 (0x5A2270, the read behind `GetPCEnemyofFaction`). Set: enemy.
- Neither the combat target nor a combat group is read.

**Where reputation enters.** `AddReputation` (0x615C90) changes the numbers and the message, no relation was seen there. Scripts
compare `GetReputationThreshold` and call `SetEnemy`, which writes the pair's entry on both sides (0x5C81F0, 0x5FD430 twice).
So reputation is in the pair's entries.

**Where a hit enters.** A man hit by the player: 0x8987F0 -> 0x8C0460. It makes a crime, adds it to the man's extra data 0x35 (the
player's crimes, 0x41CE50), and for each witness calls 0x8B8360, which sets the flag 0x10 on every faction of the witness that
tracks crime (0x8B7D00, flag 0x100) and that the victim is in (0x8B8E90). The flag goes when the crime ends (0x971FD0, 0x9EB660).
- Every fighting faction with a reputation tracks crime (`factions.txt`): the NCR, the Legion, the Brotherhood, the Great Khans,
  the Kings, the Boomers, the Powder Gangers, the Followers. Omertas, Chairmen, Van Graffs, Gun Runners, Dead Horses and Sorrows
  have no reputation and track crime as well.
- The other writers of the flag: `SetPCEnemyofFaction` (few quest scripts) and 0x8BCBD0 / 0x8BCB40, both for crimes.

**0x8B06D0, should attack** (`shouldattack_dis.txt`), man against the player:
- yes at aggression 3;
- yes when the man's crime list is not empty (0x8BFFC0): the grudge;
- when the player's combat targets hold the man (0x8BC700): yes unless the relation is ally or friend: the present fight;
- else aggression 2: yes for enemy and neutral; aggression 1: yes for enemy; aggression 0: no.

**Why `GetFactionRelation` fails for a Fiend.** The Fiends', Vipers', raiders' and Scorpions' factions have no entry for the player's.
They attack because their aggression is 2. The relation alone would switch these bands off until a man is hit, and the
raiders always (their faction does not track crime).

**What would pass the three cases** (a design choice, not made here): the last line of 0x8B06D0's rule alone, that is the man's
aggression and the pairs' entries, without the flag 0x10, the crime list and the player's combat targets. Both are plain
memory reads. Its known miss: the few factions a quest makes hostile through `SetPCEnemyofFaction` only would read no.

**Decided** (Arca, 2026-12-22): the plugin reads that rule itself, with this miss accepted. Version 47 builds it (`RelationToPlayer`
and `ReadSight` in `plugin/src/main.cpp`).
