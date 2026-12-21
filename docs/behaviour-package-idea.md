# Idea: weapon- and role-based enemy behaviour (Arca, 2026-12-21; for the heavy lane, not decided)

Said by Arca after version 41's play check (`docs/v41-play-check-report.md`). Arca's words are paraphrased; nothing here is decided.

## What Arca wants
- Enemies behave by the weapon in their hands and by their role in the group, with conditionals for each scenario.
- Example: a four-man Fiend gang attacks the player in open ground. One has a flamer-type short/mid range weapon. Today that man fires from far away and misses, while the melee men run straight at the player across open ground, "like partridges", and die as fodder.
  - Wanted: the melee men switch to a sneaking mode, wait until the player comes close or creep closer through cover (bushes), and try to overwhelm the player; the flamer man flanks at mid range and helps surround.
- Fiends must stay dangerous and not be fodder; a fight should feel like an ambush.
- The reverse case: Fiends with knives should not run 80 m across open ground at NCR soldiers and be shot like ducks. They should take cover behind an object, move to another position, set up an ambush and wait.
- Legion and NCR should be more tactical than Fiends.
- Possible later step, Arca's earlier idea: a small distilled model run in game (for example through Ollama) that decides. Arca is open to trying it if it is the only way to get this; the heavy lane should say whether it is workable (latency, the game's main thread, install burden for players).

## Constraint named by Arca
- Do not break the game's mechanics (also said about the compass, F12).

## For the heavy lane to decide
- What the plugin can read and set today (weapon kind, cover, package/goal control; see F10 and the squad code), and what needs new hooks.
- A rule-based design first, or the model first; scope of a first release; the tests that show it works.
- Its place beside version 41's release (0.41.0, the middle lane's next step) and the planned version 42.
