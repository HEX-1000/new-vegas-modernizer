# Handoff: publish, state on 2026-12-10

Project is finished (verdict in `reference/wildcard/final/RESULT.md`).

Done on 2026-12-10:
- GitHub repo `HEX-1000/new-vegas-modernizer`, branch `main`; made public on 2026-12-10 at the user's request. Commits use the GitHub noreply
  address (set in this repo's local git config only). Content is chosen by the allowlist in `.gitignore`;
  `README.md` and an MIT `LICENSE` are in the repo. `um publish check` passed (0 failures).
- Left out on purpose: other authors' files (RoniPiplight.esp, pointlight.nif, the Pip-Boy 2500 script, the
  edited Fast Travel Expenses script, the edited Another Millenia and controller configs), build output and DLLs.
- Old path `D:\Projects\mash-ups` replaced in tools, plugin txt files and docs.
- Media cleanup: 22 showcase files (1.5 GB) moved to `D:\Projects\New Vegas Mods\showcase`, same relative paths.
  Every other mp4, mkv, png, jpg, raw, csv, log, gz and npy under `reference` and `docs` was deleted (12,432 files,
  69.4 GB); list in `showcase\deleted-files.txt`. Kept csv: `reference/weapons`, `reference/consumables`.
  mash-ups is now 158 MB. Docs that name deleted clips or pngs now point at missing files.
- `NVCombat-archive` stays next to mash-ups, outside the repo.

Not done:
1. Done: the repo is public (2026-12-10).
2. GitHub Release with the built `NVCombat.dll` (`plugin\build.cmd`), if the user wants one.
3. Nexus page: read the site's current AI-content rule first. The user allows uploading to their Nexus account,
   with approval of the page before it goes up. No YouTube: the user's YouTube (HEX) account stays out of this
   project (decided 2026-12-10); a long showcase video only if the project grows a lot, under other terms.
   Media for the page: `docs/media` (README clips, made by `tools/make_readme_media.sh` from `showcase`).
4. From earlier: Part F steps 3 and 4 of `docs/final-pass.md`; the Another Millenia balance UDF precompile
   problem (`.claude/handoffs/20261209-medium-am-balance-compile.md`).

Publish nothing without the user's approval.
