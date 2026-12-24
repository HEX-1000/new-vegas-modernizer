# Idea: weapon- and role-based enemy behaviour (Arca, 2026-12-21; for the heavy lane, not decided)

Said by Arca after version 41's play check (`docs/v41-play-check-report.md`). Arca's words are paraphrased; nothing here is decided.

Decided on 2026-12-21 (heavy lane): `docs/feature-plan.md`, F13, "Decided". Rules through the engine's planner, no model in the game; a study of the logs and the exe first; the wider rivals wait for F13's first build. This file stays as the record of the ask.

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

## Arca after version 42's first run (2026-12-22)
- Liked it: the men did not fire until Arca turned away and came closer without showing themselves.
- Wants more: variations of the behaviour pattern; men who weigh the terrain, high and low ground, and the advantage of a position.
- What the log says about it: `docs/feature-plan.md`, F13, "Version 42's first run, done".
- Decided the same day (heavy lane): F13, "After the first run, decided". Three builds in this order: version 43 (the aim test asks the line of sight, men with dynamite or a thrown weapon are held too), the ground (hidden ground and four patterns: wait, creep, round, run), the shooter's place (the side for short guns, high ground for rifles).
- Arca's order after version 43's first run (2026-12-22): no staged fights; everything still to be added is built first, then one long play in needs-on. Designed the same day (heavy lane): F13, "What goes in before the play, decided". Four builds, each rule behind its own key: the ground (version 44), the shooter's place (45), by kind (46: the NCR and the Legion creep and go round more than Fiends, who wait in ambush more), the wider rivals (47).
