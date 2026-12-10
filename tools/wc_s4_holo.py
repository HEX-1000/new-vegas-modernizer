"""S4 item 6 (docs/wildcard-port.md): the Pipboy Holo Panel with HandHeldSupport=1 next to the handheld set, in
the FNV Wild Card profile copy. MO2 and the game must be closed.

    python tools/wc_s4_holo.py --mo2 <instance dir> on <backup dir>
    python tools/wc_s4_holo.py --mo2 <instance dir> off <backup dir>

on: copies modlist.txt, plugins.txt and loadorder.txt into <backup dir> (refuses if one is there), creates the
mod `[NoDelete] MU Holo Panel handheld ini` (if missing) holding config/PipBoyHoloPanel.ini, a byte copy of the
list's config mod's file with HandHeldSupport=0 changed to 1, puts it in modlist.txt right below the set (so it
wins over the config mod), and ticks the two Holo Panel mods. No plugin changes: both Holo Panel mods are
ESP-less. off: copies the three lists back from <backup dir> and checks them byte for byte (the MU mod folder
stays on disk, unticked by the restored list).
"""
import argparse
import shutil
import sys
from pathlib import Path

PROFILE = "[NoDelete] MU Hardcore Performance"
LISTS = ("modlist.txt", "plugins.txt", "loadorder.txt")
MU_MOD = "[NoDelete] MU Holo Panel handheld ini"
CONFIG_MOD = "[VO] [INI] Pipboy Holo Panel ESPless config"
HOLO_MODS = [CONFIG_MOD, "[VO] [2K] [INI] Pipboy Holo Panel ESPless"]
AFTER = b"+[NoDelete] MU A Familiar Friend - Pip-Boy 2500\r\n"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("action", choices=["on", "off"])
    p.add_argument("backup", type=Path)
    a = p.parse_args()
    prof = a.mo2 / "profiles" / PROFILE
    if a.action == "off":
        for n in LISTS:
            shutil.copy2(a.backup / n, prof / n)
            if (prof / n).read_bytes() != (a.backup / n).read_bytes():
                sys.exit(f"{n} differs after the copy")
        print("restored and checked:", ", ".join(LISTS))
        return
    if any((a.backup / n).exists() for n in LISTS):
        sys.exit(f"a backup is already in {a.backup}")
    ml = (prof / "modlist.txt").read_bytes()
    if ml.count(AFTER) != 1:
        sys.exit("modlist.txt: the set's last line was not found once")
    if (b"\r\n" + MU_MOD.encode() + b"\r\n") in ml or (b"+" + MU_MOD.encode()) in ml:
        sys.exit("modlist.txt already names the MU mod")
    for m in HOLO_MODS:
        if ml.count(b"-" + m.encode() + b"\r\n") != 1:
            sys.exit(f"modlist.txt: '-{m}' not found once")
    a.backup.mkdir(parents=True, exist_ok=True)
    for n in LISTS:
        shutil.copy2(prof / n, a.backup / n)
    src = a.mo2 / "mods" / CONFIG_MOD / "config" / "PipBoyHoloPanel.ini"
    ini = src.read_bytes()
    if ini.count(b"\r\nHandHeldSupport=0\r\n") != 1:
        sys.exit("PipBoyHoloPanel.ini: 'HandHeldSupport=0' not found once")
    mod = a.mo2 / "mods" / MU_MOD
    (mod / "config").mkdir(parents=True, exist_ok=True)
    dest = mod / "config" / "PipBoyHoloPanel.ini"
    if not dest.exists():
        dest.write_bytes(ini.replace(b"\r\nHandHeldSupport=0\r\n", b"\r\nHandHeldSupport=1\r\n"))
    if not (mod / "meta.ini").exists():
        shutil.copy2(a.mo2 / "mods" / "[NoDelete] MU Settings" / "meta.ini", mod / "meta.ini")
    ml = ml.replace(AFTER, AFTER + b"+" + MU_MOD.encode() + b"\r\n")
    for m in HOLO_MODS:
        ml = ml.replace(b"-" + m.encode() + b"\r\n", b"+" + m.encode() + b"\r\n")
    (prof / "modlist.txt").write_bytes(ml)
    print("on; backup in", a.backup, "; INI", dest)


if __name__ == "__main__":
    main()
