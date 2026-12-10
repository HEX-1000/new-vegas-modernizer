"""Switch the handheld Pip-Boy set of S4 off or back on in the FNV Wild Card profile copy, for a comparison
test (MODLOG 2026-11-27, the leather arm). MO2 and the game must be closed.

    python tools/wc_s4_setswitch.py --mo2 <instance dir> off <backup dir>
    python tools/wc_s4_setswitch.py --mo2 <instance dir> restore <backup dir>

off: copies the profile's modlist.txt, plugins.txt and loadorder.txt into <backup dir> (refuses if a backup is
already there), then unticks the eight `[NoDelete] MU` mods of the set, ticks the four Pip-Boy mods of the list
that S4 item 3 unticked, and drops `pipboy2500_newfeat.esp` from plugins.txt. Bytes are edited as they are
(the lists are CRLF). restore: copies the three lists back from <backup dir> and checks them byte for byte.
"""
import argparse
import shutil
import sys
from pathlib import Path

PROFILE = "[NoDelete] MU Hardcore Performance"
LISTS = ("modlist.txt", "plugins.txt", "loadorder.txt")
SET_MODS = [
    "[NoDelete] MU Pip-Boy 2500 Clock Fix",
    "[NoDelete] MU Pip-Boy 2500 - High Poly Remake - 2K",
    "[NoDelete] MU Handheld Fixes - YAPR handheld ini",
    "[NoDelete] MU Handheld Fixes - PipBoy 2500 ESP",
    "[NoDelete] MU Handheld Fixes - Thumbless Anims",
    "[NoDelete] MU Handheld Fixes - Animation Fixes",
    "[NoDelete] MU YAPR",
    "[NoDelete] MU A Familiar Friend - Pip-Boy 2500",
]
LIST_MODS = [
    "[1k-] [O] [INI] Pip-Boy Screen Always On (No Plugin)",
    "B42 Dynamic Pip-Boy - Bouncy Natural Buttons - Espless",
    "[VO] [INI] Pipboy Holo Panel ESPless config",
    "[VO] [2K] [INI] Pipboy Holo Panel ESPless",
]


def flip(data: bytes, name: str, frm: bytes, to: bytes) -> bytes:
    old = frm + name.encode("utf-8") + b"\r\n"
    if data.count(old) != 1:
        sys.exit(f"modlist.txt: expected one line {old!r}, found {data.count(old)}")
    return data.replace(old, to + name.encode("utf-8") + b"\r\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("action", choices=["off", "restore"])
    p.add_argument("backup", type=Path)
    a = p.parse_args()
    prof = a.mo2 / "profiles" / PROFILE
    if a.action == "off":
        if any((a.backup / n).exists() for n in LISTS):
            sys.exit(f"a backup is already in {a.backup}")
        a.backup.mkdir(parents=True, exist_ok=True)
        for n in LISTS:
            shutil.copy2(prof / n, a.backup / n)
        ml = (prof / "modlist.txt").read_bytes()
        for m in SET_MODS:
            ml = flip(ml, m, b"+", b"-")
        for m in LIST_MODS:
            ml = flip(ml, m, b"-", b"+")
        pl = (prof / "plugins.txt").read_bytes()
        line = b"pipboy2500_newfeat.esp\r\n"
        if pl.count(line) != 1:
            sys.exit("plugins.txt: pipboy2500_newfeat.esp not found once")
        (prof / "modlist.txt").write_bytes(ml)
        (prof / "plugins.txt").write_bytes(pl.replace(line, b""))
        print("set off; backup in", a.backup)
    else:
        for n in LISTS:
            shutil.copy2(a.backup / n, prof / n)
            if (prof / n).read_bytes() != (a.backup / n).read_bytes():
                sys.exit(f"{n} differs after the copy")
        print("restored and checked:", ", ".join(LISTS))


if __name__ == "__main__":
    main()
