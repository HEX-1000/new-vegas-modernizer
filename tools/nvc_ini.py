"""Set values in the NVCombat.ini the game reads (the copy in the MO2 mod folder). The plugin reads the file
again within half a second, so this works while the game runs.

    python tools/nvc_ini.py --mo2 <instance dir> [--mod <name>] show [Section]
    python tools/nvc_ini.py --mo2 <instance dir> [--mod <name>] set Section.key=value [Section.key=value ...]

The file is <instance dir>/mods/<mod>/NVSE/Plugins/NVCombat.ini; the mod defaults to "[NoDelete] MU NVCombat"
(the FNV Wild Card copy profile, docs/wildcard-port.md). A key that is missing is added at the end of its
section; a missing section is added at the end of the file. Line endings and comments are kept.
"""
import argparse
from pathlib import Path


def ini_path(mo2: Path, mod: str) -> Path:
    return mo2 / "mods" / mod / "NVSE" / "Plugins" / "NVCombat.ini"


def set_values(pairs: dict[tuple[str, str], str], path: Path):
    raw = path.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"
    lines = raw.split(eol)
    todo = dict(pairs)
    section = ""
    last_of = {}   # section (lower) -> index of its last non-empty line
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("[") and "]" in s:
            section = s[1:s.index("]")].strip().lower()
            last_of[section] = i
            continue
        if s:
            last_of[section] = i
        if "=" in s and not s.startswith((";", "#")):
            key = s.split("=", 1)[0].strip().lower()
            for (sec, k), value in list(todo.items()):
                if sec.lower() == section and k.lower() == key:
                    lines[i] = f"{s.split('=', 1)[0].strip()} = {value}"
                    del todo[(sec, k)]
    for (sec, k), value in todo.items():
        if sec.lower() in last_of:
            at = last_of[sec.lower()] + 1
            lines.insert(at, f"{k} = {value}")
            last_of = {name: (i + 1 if i >= at else i) for name, i in last_of.items()}
            last_of[sec.lower()] = at
        else:
            while lines and not lines[-1].strip():
                lines.pop()
            lines += ["", f"[{sec}]", f"{k} = {value}", ""]
            last_of[sec.lower()] = len(lines) - 2
    path.write_bytes(eol.join(lines).encode("utf-8"))


def show(section: str | None, path: Path):
    current = ""
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("["):
            current = s[1:s.index("]")]
        if not s or s.startswith((";", "#")):
            continue
        if section is None or current.lower() == section.lower():
            print(s)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", required=True, type=Path, help="the MO2 instance folder")
    p.add_argument("--mod", default="[NoDelete] MU NVCombat", help="the NVCombat mod's name in MO2")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("show")
    s.add_argument("section", nargs="?")
    t = sub.add_parser("set")
    t.add_argument("pairs", nargs="+", metavar="Section.key=value")
    a = p.parse_args()
    path = ini_path(a.mo2, a.mod)
    if not path.exists():
        raise SystemExit(f"no INI at {path}")
    if a.cmd == "show":
        show(a.section, path)
        return
    pairs = {}
    for arg in a.pairs:
        left, value = arg.split("=", 1)
        sec, key = left.split(".", 1)
        pairs[(sec, key)] = value
    set_values(pairs, path)
    print(path)
    for (sec, key), value in pairs.items():
        print(f"[{sec}] {key} = {value}")


if __name__ == "__main__":
    main()
