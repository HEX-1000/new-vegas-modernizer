r"""Which mod wins each loose file of a set of mods in an MO2 profile (docs/final-pass-needs-on.md, N-A item 3).

    python tools/vfs_winners.py --mo2 <instance dir> --profile <name> [--against-profile <name>]
                                [--only-against <name>] [--out <file>] [<mod> ...]

The set: the mods named, plus with --only-against the mods enabled in --profile and not in that profile (the
separators left out). For every loose file of the set's folders, the mod that wins it in --profile: the overwrite
folder first, then the enabled mods by modlist.txt priority (the file's first line is the highest). Left out:
meta.ini at a mod's top (MO2's own) and every path with a part ending in .mohidden (MO2's hidden files); the
contents of BSA archives are not read, an archive is a file like any other. Paths compare without case.

--against-profile adds the winner in a second profile and marks the files whose winner differs.

Each row: the file, the set's mods that hold it, the winner in --profile, the winner in --against-profile, and
flags: LOSES (the winner in --profile is not a mod of the set), DIFFERS (the two winners differ). The last line
counts files, LOSES and DIFFERS. Exit code 0; 2 for a profile or mod that is not there.
"""
import argparse
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from final_freeze import enabled, modlist  # noqa: E402

OVERWRITE = "(overwrite)"


def hidden(rel: str) -> bool:
    return any(part.lower().endswith(".mohidden") for part in rel.replace("\\", "/").split("/"))


def files_of(folder: Path) -> dict[str, str]:
    """rel path lower-cased -> rel path as on disk, for the loose files the game can see."""
    out = {}
    for root, _, names in os.walk(folder):
        for n in names:
            rel = os.path.relpath(os.path.join(root, n), folder)
            if (rel.lower() == "meta.ini") or hidden(rel):
                continue
            out[rel.lower()] = rel
    return out


def winners(mo2: Path, order: list[str], wanted: set[str], cache: dict) -> dict[str, str]:
    """For each rel (lower) in wanted, the first holder in [overwrite] + order; absent ones are left out."""
    got: dict[str, str] = {}
    for name in [OVERWRITE] + order:
        if len(got) == len(wanted):
            break
        if name not in cache:
            folder = mo2 / "overwrite" if name == OVERWRITE else mo2 / "mods" / name
            cache[name] = set(files_of(folder)) if folder.is_dir() else set()
        for rel in cache[name] & wanted:
            got.setdefault(rel, name)
    return got


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--profile", required=True)
    p.add_argument("--against-profile", dest="against")
    p.add_argument("--only-against", dest="only_against",
                   help="add to the set the mods enabled in --profile and not in this profile")
    p.add_argument("--out", type=Path)
    p.add_argument("mods", nargs="*")
    a = p.parse_args(argv)
    profs = {}
    for name in [a.profile] + [x for x in (a.against, a.only_against) if x]:
        d = a.mo2 / "profiles" / name
        if not (d / "modlist.txt").is_file():
            print(f"no modlist.txt in {d}", file=sys.stderr)
            return 2
        profs[name] = enabled(modlist(d))
    order = profs[a.profile]
    sset = list(a.mods)
    if a.only_against:
        other = set(profs[a.only_against])
        sset += [n for n in order if n not in other and n not in sset]
    if not sset:
        print("no mod in the set: name mods or give --only-against", file=sys.stderr)
        return 2
    for n in sset:
        if not (a.mo2 / "mods" / n).is_dir():
            print(f"no mod folder {a.mo2 / 'mods' / n}", file=sys.stderr)
            return 2
    holders: dict[str, list[str]] = {}
    shown: dict[str, str] = {}
    cache: dict[str, set] = {}
    for n in sset:
        fs = files_of(a.mo2 / "mods" / n)
        cache[n] = set(fs)
        for low, rel in fs.items():
            holders.setdefault(low, []).append(n)
            shown.setdefault(low, rel)
    wanted = set(holders)
    win_p = winners(a.mo2, order, wanted, cache)
    win_q = winners(a.mo2, profs[a.against], wanted, cache) if a.against else {}
    lines = [f"set ({len(sset)} mods): " + " | ".join(sset),
             f"profile: {a.profile}" + (f"; against: {a.against}" if a.against else ""),
             "file\tset mods holding it\twinner in profile\t" + ("winner in against\t" if a.against else "") + "flags"]
    n_lose = n_diff = 0
    for low in sorted(wanted, key=lambda r: shown[r].lower()):
        wp = win_p.get(low, "(none: the set's mod is not enabled)")
        flags = []
        if wp not in holders[low]:
            flags.append("LOSES")
            n_lose += 1
        row = [shown[low], " | ".join(holders[low]), wp]
        if a.against:
            wq = win_q.get(low, "(none)")
            row.append(wq)
            if wq != wp:
                flags.append("DIFFERS")
                n_diff += 1
        row.append(",".join(flags))
        lines.append("\t".join(row))
    lines.append(f"{len(wanted)} files, {n_lose} LOSES, {n_diff} DIFFERS")
    text = "\n".join(lines) + "\n"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text(text, encoding="utf-8")
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
