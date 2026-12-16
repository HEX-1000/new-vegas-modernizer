r"""Where a list as found stops (docs/modern-into-needs-on.md, D27, Part 2 "The series of D27"): the `path` lines
of MUAnimList.log laid against auto\kf_sources.csv (fact 72 e).

    python -I tools/l1_lists.py <start folder> [<start folder> ...]

For the player's folder (Characters\_Male\IdleAnims) the paths as found are split into the folder itself and its
Locomotion; for each source of each folder (a loose mod, an archive) it prints how many of its files the list holds,
and for an archive whether they are the first records of the archive's own order (a prefix) or the last ones
(a suffix), and the run held (its first and last record and the records lacking inside it). A loose source is
tested against the alphabetical order of its names. A file held both loose and in an archive counts for the loose
source (the archive's row is shadowed). A name in two archives counts for both: the path does not tell them apart.
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "reference" / "wildcard" / "modern-into-needs-on" / "auto" / "kf_sources.csv"
KEY3 = "characters\\_male\\idleanims"
FOLDERS = {"meshes\\characters\\_male": "", "meshes\\characters\\_male\\locomotion": "locomotion\\"}


def found_paths(log: Path) -> dict[str, set[str]]:
    """{folder of kf_sources: the file names (lower case) as found} for the player's folder."""
    out: dict[str, set[str]] = {f: set() for f in FOLDERS}
    for ln in log.read_text("utf-8", "replace").splitlines():
        tok = ln.split(" ", 3)
        if len(tok) < 4 or tok[0] != "path" or tok[1].lower() != KEY3:
            continue
        p = tok[3].strip().lower()
        if not p.startswith("characters\\_male\\"):
            continue
        rest = p[len("characters\\_male\\"):]
        folder = "meshes\\characters\\_male\\locomotion" if rest.startswith("locomotion\\") else \
            "meshes\\characters\\_male"
        out[folder].add(rest.split("\\")[-1])
    return out


def sources() -> dict[str, dict[str, list[tuple[str, int]]]]:
    """{folder: {source: [(file, order)]}} with the archives' rows shadowed by a loose file left out."""
    out: dict[str, dict[str, list[tuple[str, int]]]] = {f: {} for f in FOLDERS}
    for r in csv.DictReader(open(SOURCES, newline="", encoding="utf-8")):
        if r["folder"] not in out or r.get("note") == "shadowed_by_loose":
            continue
        key = ("loose: " if r["source_kind"] == "loose" else "archive: ") + r["source"]
        order = int(r["archive_index"]) if r["archive_index"] not in ("", None) else 0
        out[r["folder"]].setdefault(key, []).append((r["file"].lower(), order))
    for f in out:
        for key, rows in out[f].items():
            rows.sort(key=lambda x: (x[1], x[0]) if key.startswith("archive") else (x[0],))
    return out


def report(folder: Path, src) -> None:
    log = folder / "MUAnimList.log"
    if not log.exists():
        print(f"{folder.name}: no MUAnimList.log")
        return
    got = found_paths(log)
    print(f"{folder.name}: {sum(len(v) for v in got.values())} paths as found in the player's folder")
    for f in FOLDERS:
        known = {n for rows in src[f].values() for n, _ in rows}
        print(f"  {f}: {len(got[f])} as found, {len(got[f] - known)} not in the table")
        for key, rows in sorted(src[f].items()):
            names = [n for n, _ in rows]
            held = [n in got[f] for n in names]
            k = sum(held)
            prefix = all(held[:k]) and not any(held[k:])
            suffix = all(held[len(held) - k:]) and not any(held[:len(held) - k])
            if k == 0:
                where = "none"
            elif k == len(names):
                where = "all"
            else:
                first = held.index(True)
                last = max(i for i, h in enumerate(held) if h)
                gaps = sum(1 for h in held[first:last + 1] if not h)
                shape = "a prefix" if prefix else "a suffix" if suffix else "neither prefix nor suffix"
                where = (f"{shape}; held from #{first} {names[first]} (order {rows[first][1]}) to #{last} "
                         f"{names[last]} (order {rows[last][1]}), {gaps} lacking between")
            print(f"    {key}: {k} of {len(names)}: {where}")


def main(argv=None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if not args:
        print(__doc__)
        return 2
    src = sources()
    for a in args:
        report(Path(a), src)
    return 0


if __name__ == "__main__":
    sys.exit(main())
