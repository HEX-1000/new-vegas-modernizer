"""Switch the plugins of 360 Movement and Diagonal movement off or back on in the FNV Wild Card profile copy,
for P2 (plugin version 11, M3; docs/feature-plan.md, "P2", "In the copy"). MO2 and the game must be closed.

    python tools/wc_p2_switch.py --mo2 <instance dir> off <backup dir>
    python tools/wc_p2_switch.py --mo2 <instance dir> restore <backup dir>
    python tools/wc_p2_switch.py --mo2 <instance dir> on <copy dir>
    python tools/wc_p2_switch.py --mo2 <instance dir> status

off: copies the profile's modlist.txt, plugins.txt and loadorder.txt into <backup dir> (refuses if a backup is
already there), then drops the three plugins' lines from plugins.txt. modlist.txt and loadorder.txt are not
changed: the four mods stay ticked. Bytes are edited as they are (the lists are CRLF). restore: copies the
three lists back from <backup dir> and checks them byte for byte. status: whether each of the three is active
(a line in plugins.txt) and its line number; MO2 moves lines by itself (the list's lockedorder.txt), so compare
what is active, not line numbers.

on (2026-11-28, for M3 as the copy's everyday setting): the way back when the lists have changed since `off`
(another step switched a plugin, MO2 moved lines), where `restore` would undo those changes. It copies
plugins.txt as it is into <copy dir> (plugins.before_on.txt; refuses if one is there) and puts each of the three
that is not active back into plugins.txt, before the first active plugin that follows it in loadorder.txt.
loadorder.txt and modlist.txt are not changed.
"""
import argparse
import shutil
import sys
from pathlib import Path

PROFILE = "[NoDelete] MU Hardcore Performance"
LISTS = ("modlist.txt", "plugins.txt", "loadorder.txt")
PLUGINS = [
    "Diagonal movement.esp",
    "360Movement.esp",
    "360Movement - Diagonal movement Patch.esp",
]


def lines(data: bytes) -> list:
    return data.decode("utf-8").split("\r\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("action", choices=["off", "restore", "on", "status"])
    p.add_argument("backup", type=Path, nargs="?")
    a = p.parse_args()
    prof = a.mo2 / "profiles" / PROFILE
    if a.action == "status":
        pl = lines((prof / "plugins.txt").read_bytes())
        for name in PLUGINS:
            at = [i + 1 for i, s in enumerate(pl) if s == name]
            print(f"{name}: " + (f"active, line {at[0]}" if at else "not active"))
        return
    if a.backup is None:
        sys.exit("a backup dir is needed")
    if a.action == "on":
        before = a.backup / "plugins.before_on.txt"
        if before.exists():
            sys.exit(f"{before} is already there")
        raw = (prof / "plugins.txt").read_bytes()
        pl = lines(raw)
        lo = lines((prof / "loadorder.txt").read_bytes())
        missing = [n for n in PLUGINS if n not in lo]
        if missing:
            sys.exit("loadorder.txt does not list: " + ", ".join(missing))
        if not pl or pl[-1] != "":
            sys.exit("plugins.txt does not end with a line end")
        added = []
        for name in sorted(PLUGINS, key=lo.index):
            if name in pl:
                print(f"{name}: already active")
                continue
            active = set(pl)
            after = next((n for n in lo[lo.index(name) + 1:] if n in active), None)
            at = pl.index(after) if after is not None else len(pl) - 1
            pl.insert(at, name)
            added.append(f"{name} before {after if after is not None else 'the end'}")
        if not added:
            return
        a.backup.mkdir(parents=True, exist_ok=True)
        before.write_bytes(raw)
        (prof / "plugins.txt").write_bytes("\r\n".join(pl).encode("utf-8"))
        print("active again: " + "; ".join(added))
        print("plugins.txt as it was:", before)
        return
    if a.action == "off":
        if any((a.backup / n).exists() for n in LISTS):
            sys.exit(f"a backup is already in {a.backup}")
        pl = (prof / "plugins.txt").read_bytes()
        for name in PLUGINS:
            line = name.encode("utf-8") + b"\r\n"
            if pl.count(line) != 1 or not (pl.startswith(line) or pl.count(b"\n" + line) == 1):
                sys.exit(f"plugins.txt: {name} not found once as a whole line")
        a.backup.mkdir(parents=True, exist_ok=True)
        for n in LISTS:
            shutil.copy2(prof / n, a.backup / n)
        for name in PLUGINS:
            line = name.encode("utf-8") + b"\r\n"
            pl = pl[len(line):] if pl.startswith(line) else pl.replace(b"\n" + line, b"\n")
        (prof / "plugins.txt").write_bytes(pl)
        print("three plugins off; backup in", a.backup)
    else:
        for n in LISTS:
            shutil.copy2(a.backup / n, prof / n)
            if (prof / n).read_bytes() != (a.backup / n).read_bytes():
                sys.exit(f"{n} differs after the copy")
        print("restored and checked:", ", ".join(LISTS))


if __name__ == "__main__":
    main()
