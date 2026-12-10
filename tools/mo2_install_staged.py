"""Install staged mod archives into a portable MO2 instance without MO2's GUI.

Each archive was already extracted into its own folder under STAGING (by
tools/stage_downloads.ps1). This script copies each one into
MO2/mods/<name>, picks the data root the way MO2 would, writes meta.ini from
the download's .meta file, creates separators, and writes the profile's
modlist.txt in the order of PLAN (first entry = lowest priority).

Usage:
    python -I mo2_install_staged.py install     # copy staged mods that are not installed yet
    python -I mo2_install_staged.py modlist     # rewrite profiles/<PROFILE>/modlist.txt from PLAN
    python -I mo2_install_staged.py status      # show what is missing
    python -I mo2_install_staged.py set +Name -Name ...   # enable / disable installed mods, nothing else

Refuses to run while ModOrganizer.exe or FalloutNV.exe is running.
"""
import configparser
import re
import shutil
import subprocess
import sys
from pathlib import Path

MO2 = Path(r"D:\Modding\FNV\MO2")
STAGING = Path(r"D:\Modding\FNV\_staging")
DOWNLOAD_DIRS = [MO2 / "downloads", Path(r"D:\Modding\FNV\_downloads\manual"), Path(r"D:\Modding\FNV\_downloads\github")]
PROFILE = "lab"

# (kind, mod name, staging-folder prefix or None, extra)
# kind: "sep" separator, "mod" scripted install, "empty" folder filled by a tool,
#       "gui" installed by the user through MO2 (matched by Nexus mod id), "off" installed but disabled.
PLAN = [
    ("empty", "Patched BSAs", None, None),
    ("empty", "Fixed ESMs", None, None),
    ("sep", "Utilities", None, None),
    ("mod", "JIP LN NVSE Plugin", "JIP LN NVSE Plugin|58277", None),
    ("mod", "JIP LN Settings INI", "JIP LN Settings INI|58277", None),
    ("mod", "JohnnyGuitar NVSE", "JohnnyGuitar NVSE|66927", None),
    ("mod", "JohnnyGuitar NVSE - All Tweaks Preset", "JohnnyGuitar NVSE - All Tweaks Preset|86200", None),
    ("mod", "ShowOff NVSE", "ShowOff xNVSE|72541", None),
    ("mod", "ShowOff INI", "ShowOff INI|72541", None),
    ("mod", "NVTF", "NVTF|66537", None),
    ("mod", "NVTF - INI", "NVTF - INI|66537", None),
    ("mod", "kNVSE", "kNVSE|71336", None),
    ("mod", "UIO - User Interface Organizer", "UIO - User Interface Organizer|57174", None),
    ("mod", "hNVSE", "hNVSE|85748", None),
    ("mod", "itr nvse", "itr nvse|96922", None),
    ("mod", "itr nvse config", "itr nvse config|96922", None),
    ("mod", "MLF", "MLF|68714", None),
    ("mod", "Crash Logger", "Crash Logger|82540", None),
    ("mod", "Improved Console", "Improved Console|70801", None),
    ("mod", "Console Paste", "Console Paste|65906", None),
    ("mod", "Shader Loader - NVSE", "Shader Loader - NVSE|87814", None),
    ("mod", "ISControl", "ISControl|75417", None),
    ("mod", "No Exit to Main Menu", "No Exit to Main Menu|86136", None),
    ("off", "ML Utilities Checker", "ML Utilities Checker|79358", None),  # guide: disable after the first check (step 6)
    ("sep", "Bug Fixes", None, None),
    ("mod", "YUP - Base Game and All DLC", "YUP - Base Game and All DLC|51664", None),
    ("mod", "Unofficial Patch NVSE Plus", "Unofficial Patch NVSE Plus|71239", None),
    ("mod", "Supplementary Fixes and Tweaks", "Supplementary Fixes And Tweaks|98514", None),
    ("mod", "Stewie Tweaks", "Stewie Tweaks|66347", None),
    ("mod", "Stewie Tweaks - VNV INI", "Stewie_Tweaks-VNV_INI|", None),
    ("mod", "Engine Optimizations", "Engine Optimizations|80993", None),
    ("mod", "Fast Weapon Lag Fix", "Fast Weapon Lag Fix|71973", None),
    ("mod", "VATS Lag Fix", "VATS Lag Fix|84823", None),
    ("mod", "ActorCause Save Bloat Fix", "ActorCause Save Bloat Fix|80666", None),
    ("mod", "Viewmodel Shake Fix - NVSE", "Viewmodel Shake Fix - NVSE|84443", None),
    ("gui", "Iron Sights Aligned", None, 81933),
    ("mod", "New Vegas Mesh Improvement Mod", "New Vegas Mesh Improvement Mod|74295", None),
    ("mod", "NVMIM - YUP Patch", "NVMIM - YUP Patch|79358", None),
    ("gui", "skinned mesh improvement mod", None, 82042),
    ("mod", "PipBoyOn Node Fixes SMIM", "PipBoyOn Node Fixes SMIM|81775", None),
    ("mod", "MAC-10", "MAC-10|83815", None),
    ("mod", "ITEM", "ITEM|85622", None),
    ("mod", "Climate Control NVSE", "Climate Control NVSE|77205", None),
    ("mod", "Assorted Voice Popping Fixes", "Assorted Voice Popping Fixes|77073", None),
    ("mod", "Elijah Missing Distortion Fix", "Elijah Missing Distortion Fix|77073", None),
    ("mod", "Fallout Alpha Rendering Tweaks", "Fallout Alpha Rendering Tweaks|80316", None),
    ("mod", "External Emittance Fix", "External Emittance Fix|80443", None),
    ("mod", "LOD Fixes and Improvements", "LOD Fixes and Improvements - NVSE|84171", None),
    ("mod", "LOD Fixes and Improvements - INI", "LOD Fixes and Improvements - INI|84171", None),
    ("mod", "LOD Flicker Fix - NVSE", "LOD Flicker Fix - NVSE|91705", None),
    ("mod", "Vanilla Plus Terrain", "Vanilla Plus Terrain|92519", None),
    ("mod", "Vanilla Plus Terrain - Textures", "Vanilla Plus Terrain - Textures|92519", None),
    ("mod", "Strip Lights Region Fix", "Strip Lights Region Fix|73596", None),
    # Baseline step 6b: nine of the guide's ten optional Minor Fixes, in the guide's order.
    ("sep", "Minor Fixes", None, None),
    ("mod", "3rd Person Animation Fixpack", "3rd Person Animation Fixpack|85198", None),
    ("mod", "Third Person Aim Fix", "Third Person Aim Fix|96007", None),
    ("mod", "Muzzle Flash Light Fix", "Muzzle Flash Light Fix|81201", None),
    ("mod", "Viewmodel Shading Fix - NVSE", "Viewmodel Shading Fix - NVSE|84781", None),
    ("mod", "Blood Decal Flashing Fix", "Blood Decal Flashing Fix|87830", None),
    ("mod", "Depth of Field Fix", "Depth of Field Fix|81200", None),
    ("mod", "Landscape Disposition Fix", "Landscape Disposition Fix|73937", None),
    ("mod", "Placement Fixes", "Placement Fixes|90593", None),
    ("mod", "FaceGen Tint Fixes for NV", "FaceGen Tint Fixes for NV|71577", None),
    # Baseline step 7b: handheld Pip-Boy 2500 set. Installed disabled, enabled after the lab save (2026-11-22).
    # Later entries win file conflicts. Handheld Fixes' INI must win over YAPR's own.
    ("sep", "Extras", None, None),
    ("mod", "A Familiar Friend - Pip-Boy 2500", "Version 12|38844", None),
    ("mod", "YAPR", "YAPR|70342", None),
    ("mod", "Handheld Fixes - Animation Fixes", "Animation Fixes (Pipboy 2500A)|76009", None),
    # The thumb in "Newer Thumb Animation" covers the High Poly Remake clock; the user chose thumbless (2026-11-22).
    ("off", "Handheld Fixes - Newer Thumb Animation", "Newer Thumb Animation|76009", None),
    ("mod", "Handheld Fixes - Thumbless Anims", "Handheld Anims 2500 (thumbless)|76009", None),
    ("mod", "Handheld Fixes - PipBoy 2500 ESP", "PipBoy 2500 ESP|76009", None),
    ("mod", "Handheld Fixes - YAPR handheld ini", "YAPR handheld ini|76009", None),
    ("mod", "Pip-Boy 2500 - High Poly Remake - 2K", "Pip-Boy 2500 - High Poly Remake - 2K|99764", None),
    # Feature 3 step 2, the movement survey (2026-11-24). All disabled; order as feature3-downloads.md "Where each
    # goes in MO2". FOMOD choices (decision 5: the options MO2 preselects) are the list in the last field: 360
    # Movement = Core - Main File + 360 Sneak Options - Full; NVCS = 01 Default, no support files.
    ("sep", "Movement survey", None, None),
    ("off", "Diagonal Movement", "Diagonal Movement 0.6b|64333", None),
    ("off", "360 Movement", "360 Movement|71940", ["Core - Main File", "360 Sneak Options - Full"]),
    ("off", "Dramatic Inertia", "Dramatic Inertia - 3rd Person Movement Overhaul|82035", None),
    ("off", "Enhanced Animations - 3rd Person Movement", "Enhanced Animations - 3rd Person Movement|95967", None),
    ("off", "Enhanced Animations - Patch - 360 Movement", "Patch - 360 Movement|95967", None),
    ("off", "True Movement", "True Movement|88804", None),
    ("off", "Enhanced Movement", "Enhanced Movement|85459", None),
    ("off", "Enhanced Movement INI", "Enhanced Movement INI|85459", None),
    ("off", "Just Assorted Mods", "Just Assorted Mods|66666", None),
    ("off", "Momentum", "Momentum (ESPless)|93957", None),
    ("off", "Modern AAA Turn In Place", "Main 1.2|99587", None),
    ("off", "DiaMoveNVSE Patched", "DiaMoveNVSE Patched|78534", None),
    ("off", "Player Physics", "Player Physics|99081", None),
    ("off", "PlayerPhysics INI", "PlayerPhysics INI|99081", None),
    ("off", "NV Compatibility Skeleton", "NVCS Installer|68776", ["01 Default"]),
    # First slice step 1, the camera survey (2026-11-23). Installed disabled; one configuration at a time is
    # switched on with `set`. A3PC's INI file must win over its main file.
    ("sep", "Camera survey", None, None),
    ("off", "Advanced 3rd Person Camera", "Advanced 3rd Person Camera|92310", None),
    ("off", "Advanced 3rd Person Camera INI", "Advanced 3rd Person Camera INI|92310", None),
    ("off", "Modern Camera (xNVSE)", "Modern Camera|100077", None),
    ("off", "New Vegas - Enhanced Camera", "Enhanced Camera 1.4c|55334", None),
]

DATA_DIRS = {
    "meshes", "textures", "sound", "music", "menus", "nvse", "shaders", "config", "uio", "mcm",
    "scripts", "video", "fonts", "strings", "lodsettings", "distantlod", "lsdata", "trees",
    "facegen", "materials", "interface",
}
DATA_EXT = {".esp", ".esm", ".bsa", ".ini"}


def running():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return [p for p in ("modorganizer.exe", "falloutnv.exe", "falloutnvlauncher.exe") if f'"{p}"' in out]


def find_stage(key):
    name, _, modid = key.partition("|")
    if modid:
        pat = re.compile(rf"^{re.escape(name)}[- ]{modid}[- ]", re.I)
    else:
        pat = re.compile(rf"^{re.escape(name)}$", re.I)
    hits = [d for d in STAGING.iterdir() if d.is_dir() and pat.match(d.name)]
    if len(hits) > 1:
        raise SystemExit(f"more than one staging folder for {key!r}: {[h.name for h in hits]}")
    return hits[0] if hits else None


def data_root(d: Path) -> Path:
    for _ in range(4):
        entries = list(d.iterdir())
        names = {e.name.lower() for e in entries}
        if names & DATA_DIRS or any(e.is_file() and e.suffix.lower() in DATA_EXT for e in entries):
            return d
        if "data" in names:
            return next(e for e in entries if e.name.lower() == "data")
        dirs = [e for e in entries if e.is_dir()]
        if len(dirs) == 1:
            d = dirs[0]
            continue
        break
    raise SystemExit(f"cannot find the data root in {d}: {sorted(names)}")


def download_meta(stage_name):
    for dd in DOWNLOAD_DIRS:
        for f in dd.glob(stage_name + ".*"):
            if f.suffix.lower() in (".7z", ".zip", ".rar"):
                meta = f.with_name(f.name + ".meta")
                cp = configparser.RawConfigParser(strict=False)
                cp.optionxform = str
                if meta.exists():
                    cp.read(meta, encoding="utf-8")
                    return f, meta, dict(cp["General"]) if cp.has_section("General") else {}
                return f, None, {}
    return None, None, {}


def from_filename(name):
    # "Stewie Tweaks 66347 10.05 2026-10-19T19-03Z ohyF293b" -> modid, version
    m = re.search(r" (\d{3,6}) (\S+) \d{4}-\d\d-\d\dT", name)
    return (m.group(1), m.group(2)) if m else ("0", "")


def write_meta(mod_dir, archive, info, stage_name):
    modid = info.get("modID") or from_filename(stage_name)[0]
    version = info.get("version") or from_filename(stage_name)[1]
    lines = [
        "[General]",
        "gameName=FalloutNV",
        f"modid={modid}",
        f"version={version}",
        "newestVersion=",
        f"category=\"{info.get('category', '0')},\"",
        "nexusFileStatus=1",
        f"installationFile={archive.name if archive else ''}",
        f"repository={'Nexus' if modid != '0' else ''}",
        "",
        "[installedFiles]",
    ]
    if info.get("fileID"):
        lines += [f"1\\modid={modid}", f"1\\fileid={info['fileID']}", "size=1"]
    else:
        lines += ["size=0"]
    (mod_dir / "meta.ini").write_text("\n".join(lines) + "\n", encoding="utf-8")


def mark_installed(meta):
    if meta and meta.exists():
        t = meta.read_text(encoding="utf-8")
        meta.write_text(re.sub(r"(?m)^installed=false$", "installed=true", t), encoding="utf-8")


def mod_by_id(modid):
    for d in (MO2 / "mods").iterdir():
        mi = d / "meta.ini"
        if mi.exists() and re.search(rf"(?m)^modid={modid}$", mi.read_text(encoding="utf-8", errors="replace")):
            return d.name
    return None


def install():
    mods = MO2 / "mods"
    for kind, name, prefix, extra in PLAN:
        target = mods / (name + "_separator" if kind == "sep" else name)
        if kind == "sep":
            if not target.exists():
                target.mkdir()
                (target / "meta.ini").write_text("[General]\nmodid=0\nversion=\nnewestVersion=\ncategory=\nnexusFileStatus=1\ninstallationFile=\nrepository=\n", encoding="utf-8")
                print(f"SEP   {name}")
            continue
        if kind == "empty":
            if not target.exists():
                target.mkdir()
                (target / "meta.ini").write_text("[General]\nmodid=0\nversion=\nnewestVersion=\ncategory=\nnexusFileStatus=1\ninstallationFile=\nrepository=\n", encoding="utf-8")
                print(f"EMPTY {name}")
            continue
        if kind == "gui":
            continue
        if target.exists():
            print(f"HAVE  {name}")
            continue
        stage = find_stage(prefix)
        if stage is None:
            print(f"MISS  {name}  (no staging folder {prefix!r})")
            continue
        if isinstance(extra, list):  # FOMOD: merge the chosen folders in order
            root = stage
            target.mkdir()
            for sub in extra:
                shutil.copytree(stage / sub, target, dirs_exist_ok=True)
        else:
            root = data_root(stage)
            shutil.copytree(root, target)
        archive, meta, info = download_meta(stage.name)
        write_meta(target, archive, info, stage.name)
        mark_installed(meta)
        n = sum(1 for _ in target.rglob("*") if _.is_file()) - 1
        print(f"OK    {name}  <- {root.relative_to(STAGING)}  ({n} files)")


def modlist():
    lines = []
    missing = []
    for kind, name, prefix, extra in PLAN:
        if kind == "sep":
            lines.append(f"-{name}_separator")
            continue
        folder = mod_by_id(extra) if kind == "gui" else name
        if folder is None or not (MO2 / "mods" / folder).exists():
            missing.append(name)
            continue
        lines.append(f"{'-' if kind == 'off' else '+'}{folder}")
    prof = MO2 / "profiles" / PROFILE / "modlist.txt"
    old = prof.read_text(encoding="utf-8").splitlines()
    unmanaged = [l for l in old if l.startswith("*")]
    known = {l[1:] for l in lines}
    extra_mods = [l for l in old if l[:1] in "+-" and l[1:] not in known]
    body = list(reversed(lines))  # MO2 lists highest priority first
    out = ["# This file was automatically generated by Mod Organizer."] + extra_mods + body + unmanaged
    shutil.copy2(prof, prof.with_suffix(".txt.bak"))
    prof.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {prof} ({len(body)} entries, {len(extra_mods)} unknown kept at top, {len(unmanaged)} unmanaged)")
    if extra_mods:
        print("not in PLAN (kept, highest priority):", extra_mods)
    if missing:
        print("not installed yet:", missing)


def set_mods(changes):
    """Enable (+name) or disable (-name) installed mods in the profile's modlist.txt, nothing else."""
    prof = MO2 / "profiles" / PROFILE / "modlist.txt"
    lines = prof.read_text(encoding="utf-8").splitlines()
    for ch in changes:
        sign, name = ch[0], ch[1:]
        if sign not in "+-":
            raise SystemExit(f"use +name or -name: {ch!r}")
        hits = [i for i, l in enumerate(lines) if l[:1] in "+-" and l[1:] == name]
        if len(hits) != 1:
            raise SystemExit(f"{name!r} is not in modlist.txt exactly once")
        lines[hits[0]] = sign + name
    prof.write_text("\n".join(lines) + "\n", encoding="utf-8")
    for ch in changes:
        print("set", ch)


def status():
    for kind, name, prefix, extra in PLAN:
        if kind in ("sep",):
            continue
        folder = mod_by_id(extra) if kind == "gui" else name
        here = folder is not None and (MO2 / "mods" / folder).exists()
        staged = find_stage(prefix) is not None if prefix else None
        if not here:
            print(f"{'staged' if staged else 'NOT STAGED' if prefix else kind:11} {name}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "set":
        if running():
            raise SystemExit(f"close these first: {running()}")
        set_mods(sys.argv[2:])
        raise SystemExit(0)
    if len(sys.argv) != 2 or sys.argv[1] not in ("install", "modlist", "status"):
        raise SystemExit(__doc__)
    if sys.argv[1] != "status" and running():
        raise SystemExit(f"close these first: {running()}")
    {"install": install, "modlist": modlist, "status": status}[sys.argv[1]]()
