# Handoff: publish prep (GitHub repo and Nexus page), state on 2026-12-07

Project is finished (verdict in `reference/wildcard/final/RESULT.md`). The user will do publishing later, in a new
middle lane chat (Opus 5.5, high), using the `publish-mod` skill.

Done: raw capture masters (`raw\` mkv and audio .raw) and all .dmp crash dumps deleted, list in the old session's
scratchpad (`deleted.txt`, may be gone). mash-ups is 71 GB, D: has 187 GB free.
The NVCombat archive (source 7z, lab-backup, 0.08 GB) lives in `D:\Projects\New Vegas Mods\NVCombat-archive`, next to `mash-ups` (which moves to `D:\Projects\New Vegas Mods\mash-ups`). Keep it out of the repo. After the move, 98 files in `tools` and `plugin` still hold the old path `D:\Projects\New Vegas Mods\mash-ups` and need a text replace (skip .pyc and .obj).

Not done, in order:
1. Pick showcase clips: keep chosen .mp4 and .png, delete the rest of `reference` and `docs` media. Also decide the
   44 mkv outside `raw\` (14.7 GB, mostly `reference\wildcard\lod-pop`); check each has an mp4 first.
2. Repo content: `plugin`, `tools`, feature folders (`aim-assist`, `flashlight`, `pad-tap`, `pipboy-clock-fix`,
   `glove-first-person`), SPEC.md, NOTES.md, MODLOG.md, `docs\*.md`, `*-measurements.md`, `*-movement.md`.
3. Before publishing: scan for game files (esm, bsa, anything from `reference\fnv\probe` or `raw`), the user's name,
   email and `C:\Users\Nika` paths; add a license; README states that code and docs were written with Claude.
4. Nexus: read the current AI-content rule on the site first. Clips go to YouTube or GitHub Releases (file under
   100 MB, repo under about 1 GB).

Open: Part F steps 3 and 4 of `docs/final-pass.md` (the user's new-character sitting, then the log check) may still
be pending; see `docs/handoff-final-pass.md`. Publish nothing without the user's approval.
