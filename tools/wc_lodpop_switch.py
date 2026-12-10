"""Switch three engine-hook plugins of the list off or back on in the FNV Wild Card profile copy, for the far
objects take (docs/feature-plan.md, L1, "The take"). MO2 and the game must be closed.

    python tools/wc_lodpop_switch.py --mo2 <instance dir> off <backup dir> [--only "<mod name>" ...]
    python tools/wc_lodpop_switch.py --mo2 <instance dir> restore <backup dir>

off: copies the profile's modlist.txt, plugins.txt and loadorder.txt into <backup dir> (refuses if a backup is
already there), then unticks the three mods below, or with --only just the named ones (each must be one of
the three; the option may be given more than once; L1, "Take 2"). None of them has a plugin file, so
plugins.txt stays as it is. Bytes are edited as they are (the lists are CRLF). restore: copies the three lists
back from <backup dir> and checks them byte for byte.
"""
import argparse
import shutil
import sys
from pathlib import Path

PROFILE = "[NoDelete] MU Hardcore Performance"
LISTS = ("modlist.txt", "plugins.txt", "loadorder.txt")
MODS = [
    "[INI] LOD Fixes and Improvements - NVSE",     # LOD Fixes.dll
    "Fog-based Object Culling",                    # FogCulling.dll
    "lStewieAl's Engine Optimizations",            # EngineOptimizations.dll
]


def flip(data: bytes, name: str, frm: bytes, to: bytes) -> bytes:
    old = frm + name.encode("utf-8") + b"\r\n"
    if data.count(old) != 1:
        sys.exit(f"modlist.txt: expected one line {old!r}, found {data.count(old)}")
    return data.replace(old, to + name.encode("utf-8") + b"\r\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--profile", default=PROFILE)
    p.add_argument("action", choices=["off", "restore"])
    p.add_argument("backup", type=Path)
    p.add_argument("--only", action="append", metavar="MOD", help="untick only this mod of the three")
    a = p.parse_args()
    prof = a.mo2 / "profiles" / a.profile
    if a.only and a.action != "off":
        sys.exit("--only goes with off")
    mods = MODS
    if a.only:
        bad = [m for m in a.only if m not in MODS]
        if bad:
            sys.exit(f"not one of the three: {bad}")
        mods = [m for m in MODS if m in a.only]
    if a.action == "off":
        if any((a.backup / n).exists() for n in LISTS):
            sys.exit(f"a backup is already in {a.backup}")
        ml = (prof / "modlist.txt").read_bytes()
        for m in mods:
            ml = flip(ml, m, b"+", b"-")
        a.backup.mkdir(parents=True, exist_ok=True)
        for n in LISTS:
            shutil.copy2(prof / n, a.backup / n)
        (prof / "modlist.txt").write_bytes(ml)
        print("off:", "; ".join(mods))
        print("backup in", a.backup)
    else:
        for n in LISTS:
            shutil.copy2(a.backup / n, prof / n)
            if (prof / n).read_bytes() != (a.backup / n).read_bytes():
                sys.exit(f"{n} differs after the copy")
        print("restored and checked:", ", ".join(LISTS))


if __name__ == "__main__":
    main()
