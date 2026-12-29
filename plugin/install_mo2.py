"""Install the built NVCombat mod (plugin/dist/NVCombat) into an MO2 instance and enable it in one profile.

    python plugin/install_mo2.py --mo2 <instance dir> --profile <profile> [--mod <name>] [--ini] [--no-tweaks]
    python plugin/install_mo2.py --mo2 <instance dir> --profile <profile> [--mod <name>] --status

The DLL comes from plugin/dist/NVCombat. The INI comes from plugin/NVCombat.ini (not the copy in dist,
which is the one of the last build). The INI in the MO2 mod folder is the one the game reads and the
light lane tunes, so it is only written when it is missing or when --ini is given. --no-tweaks leaves
out the Stewie's Tweaks fragment (tweaks/inis/NVCombat_Tweaks.ini), which changes the mouse wheel; with
it given, a fragment already in the mod folder is not removed (say so in the output). The camera sliders' page
(tweaks/MenuConfig/NVCombat.json, version 51) is always installed; it changes nothing while its switch is off.

The mod is put at the top of the profile's modlist.txt (highest priority; MO2 lists the highest
priority first). A copy of modlist.txt from before goes to <instance dir>/../_backup/. Refuses to run
while MO2 or the game runs. Run plugin\\build.cmd first.

Example (FNV Wild Card, 2026-11-26):
    python plugin/install_mo2.py --mo2 "C:\\Modlists\\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance"
"""
import argparse
import hashlib
import shutil
import subprocess
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DIST = HERE / "dist" / "NVCombat"
SOURCE_INI = HERE / "NVCombat.ini"
INI = Path("NVSE") / "Plugins" / "NVCombat.ini"
TWEAKS = Path("NVSE") / "Plugins" / "tweaks" / "inis" / "NVCombat_Tweaks.ini"
META = "[General]\ngameName=FalloutNV\nmodid=0\nversion=0.1\nnewestVersion=\ncategory=\"0,\"\nnexusFileStatus=1\ninstallationFile=\nrepository=\n\n[installedFiles]\nsize=0\n"


def running():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return [p for p in ("modorganizer.exe", "falloutnv.exe", "falloutnvlauncher.exe") if f'"{p}"' in out]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16].upper()


def files(a):
    """(source, path inside the mod) for everything the install writes."""
    out = []
    for f in sorted(DIST.rglob("*")):
        if not f.is_file():
            continue
        rel = f.relative_to(DIST)
        if rel == INI:
            continue
        if rel == TWEAKS and a.no_tweaks:
            continue
        out.append((f, rel))
    out.append((SOURCE_INI, INI))
    return out


def status(a, mod: Path, modlist: Path):
    line = [l for l in modlist.read_text(encoding="utf-8").splitlines() if l[1:] == a.mod]
    print("modlist:", line[0] if line else f"{a.mod} not listed", f"({modlist})")
    for f, rel in files(a):
        there = mod / rel
        state = "missing in MO2" if not there.exists() else "same" if sha(there) == sha(f) else "differs"
        print(f"  {rel}  {f.stat().st_size} bytes  {sha(f)}  {state}")
    if a.no_tweaks and (mod / TWEAKS).exists():
        print(f"  {TWEAKS} is in the mod folder although --no-tweaks is given")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", required=True, type=Path, help="the MO2 instance folder (holds ModOrganizer.ini)")
    p.add_argument("--profile", required=True, help="the profile to enable the mod in")
    p.add_argument("--mod", default="[NoDelete] MU NVCombat", help="the mod's name in MO2")
    p.add_argument("--ini", action="store_true", help="replace the INI in MO2 with plugin/NVCombat.ini")
    p.add_argument("--no-tweaks", action="store_true", help="leave out the Stewie's Tweaks fragment")
    p.add_argument("--status", action="store_true", help="show what is installed, change nothing")
    a = p.parse_args()
    mod = a.mo2 / "mods" / a.mod
    modlist = a.mo2 / "profiles" / a.profile / "modlist.txt"
    if not modlist.exists():
        raise SystemExit(f"no modlist.txt at {modlist}")
    if a.status:
        status(a, mod, modlist)
        return
    if not (DIST / "NVSE" / "Plugins" / "NVCombat.dll").exists():
        raise SystemExit("plugin/dist/NVCombat is not built; run plugin\\build.cmd")
    if running():
        raise SystemExit(f"close these first: {running()}")
    for f, rel in files(a):
        target = mod / rel
        if rel == INI and target.exists() and not a.ini:
            print(f"kept   {rel} (the copy in MO2 is the tuned one; --ini replaces it)")
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, target)
        print(f"copied {rel} from {f}")
    if not (mod / "meta.ini").exists():
        (mod / "meta.ini").write_text(META, encoding="utf-8")
    raw = modlist.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"   # MO2 writes CRLF; keep what the file has
    lines = raw.splitlines()
    hits = [i for i, l in enumerate(lines) if l[:1] in "+-" and l[1:] == a.mod]
    if hits and lines[hits[0]] == f"+{a.mod}":
        print(f"modlist: +{a.mod} already")
    else:
        backup = a.mo2.parent / "_backup" / f"{a.profile}.modlist.{time.strftime('%Y%m%d-%H%M%S')}.txt"
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(modlist, backup)
        if hits:
            lines[hits[0]] = f"+{a.mod}"
        else:
            lines.insert(1 if lines and lines[0].startswith("#") else 0, f"+{a.mod}")
        modlist.write_bytes((eol.join(lines) + eol).encode("utf-8"))
        print(f"modlist: +{a.mod} (copy from before: {backup})")
    status(a, mod, modlist)


if __name__ == "__main__":
    main()
