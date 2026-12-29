"""Write the NVCombat release zip (docs/release-plan.md, decisions 4 and 5, step 2).

    python tools/make_release.py [--copy-ini <the copy's NVCombat.ini>]

Reads plugin/build/NVCombat.dll, plugin/release/NVCombat.ini, the two tables, the Stewie's Tweaks fragment, the slider page, LICENSE,
plugin/THIRD_PARTY.md and plugin/release/NVCombat_README.md, and writes plugin/dist/NVCombat-<version>.zip laid out as
it installs into Data. The tables ship whole (decision 4, answered on 2026-12-10 in docs/handoff-publish.md).

Before the zip it:
- checks the DLL's sha256 against the one the plan names (the DLL that was played);
- builds plugin/test/release_tables.cpp with Visual Studio Build Tools 2019 and runs it: the plugin's own parsers
  read both tables, every plugin counted as loaded; any line not understood stops the tool;
- with --copy-ini, runs tools/release_ini_check.py against the copy's INI; a failure stops the tool;
- prints the table rows per plugin outside the game's ten ESMs.
Then it prints the zip's file list with sizes, and the sha256 of the DLL and of the zip.
"""
import argparse
import hashlib
import subprocess
import sys
import zipfile
from collections import Counter
from pathlib import Path

VERSION = "0.51.0"
# version 51, the one played: in needs-on since 2026-12-28 (docs/player-presets-camera-health.md, Part 2). 0.50.0 shipped
# version 50, bb628a84bc5777a6705a191c2e4b7dc8e1d39ba30198178f6af486f2d029e1dc; 0.41.0 shipped version 41 (its fourth build),
# 95a3ee5a6c6904f90a2edc51c83fc48cfa36360c9fbb1a372f8bf796bcbdfa48; 0.38.0 shipped version 38, afc898d8b2ed84518581170ca912cdd8e91745fe01a30869e5cd4148f84760e5;
# 0.37.0 shipped version 37, 6a05d62293321923fbdf2f1c8c83f9d23a98a7ff8516d21034bff5e12824b144.
DLL_SHA256 = "af5336ac8e7ac534f630256947a575ec9d58b98403e625eb78389ffa93a2b275"
ROOT = Path(__file__).resolve().parent.parent
PLUGIN = ROOT / "plugin"
VCVARS = r"C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvarsall.bat"
GAME_ESMS = {name.lower() for name in (
    "FalloutNV.esm", "DeadMoney.esm", "HonestHearts.esm", "OldWorldBlues.esm", "LonesomeRoad.esm",
    "GunRunnersArsenal.esm", "ClassicPack.esm", "MercenaryPack.esm", "TribalPack.esm", "CaravanPack.esm")}

# (source, path in the zip); decision 5
FILES = [
    (PLUGIN / "build" / "NVCombat.dll", "NVSE/Plugins/NVCombat.dll"),
    (PLUGIN / "release" / "NVCombat.ini", "NVSE/Plugins/NVCombat.ini"),
    (PLUGIN / "NVCombat_F10.txt", "NVSE/Plugins/NVCombat_F10.txt"),
    (PLUGIN / "NVCombat_Rivals.txt", "NVSE/Plugins/NVCombat_Rivals.txt"),
    (PLUGIN / "NVCombat_Tweaks.ini", "NVSE/Plugins/tweaks/inis/NVCombat_Tweaks.ini"),
    (PLUGIN / "NVCombat.json", "NVSE/Plugins/tweaks/MenuConfig/NVCombat.json"),   # version 51: the slider page
    (PLUGIN / "release" / "NVCombat_README.md", "NVCombat_README.md"),
    (ROOT / "LICENSE", "NVCombat_LICENSE.txt"),
    (PLUGIN / "THIRD_PARTY.md", "NVCombat_THIRD_PARTY.md"),
]


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_table_check() -> bool:
    out = PLUGIN / "build" / "release"
    out.mkdir(parents=True, exist_ok=True)
    script = out / "release_tables.cmd"
    script.write_text(
        "@echo off\r\n"
        f'call "{VCVARS}" x86 >nul\r\n'
        f'cd /d "{PLUGIN}"\r\n'
        'cl /nologo /O2 /MT /EHsc /W4 /Fo"build\\release\\\\" /Fe"build\\release\\release_tables.exe" '
        "test\\release_tables.cpp >build\\release\\release_tables_build.log\r\n"
        "if errorlevel 1 exit /b 1\r\n"
        "build\\release\\release_tables.exe NVCombat_F10.txt NVCombat_Rivals.txt\r\n", encoding="ascii")
    result = subprocess.run(["cmd", "/c", str(script)], capture_output=True, text=True)
    print(result.stdout.strip())
    if result.returncode:
        print(result.stderr.strip())
        print(f"table check failed (exit {result.returncode}); build log: {out / 'release_tables_build.log'}")
    return result.returncode == 0


def rows_per_plugin():
    """Rows that name a plugin outside the game's ten ESMs, per table and plugin."""
    counts = {"F10": Counter(), "Rivals": Counter()}
    for line in (PLUGIN / "NVCombat_F10.txt").read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] in ("B", "C") and len(f) > 2:
            counts["F10"][f[1]] += 1
    for line in (PLUGIN / "NVCombat_Rivals.txt").read_text(encoding="utf-8").splitlines():
        f = line.split("\t")
        if f[0] == "E" and len(f) > 2:
            counts["Rivals"][f[1]] += 1
        elif f[0] == "W" and len(f) > 6:
            for name in {f[3], f[5]} - {"-"}:   # "-": the weapon has no leveled list
                counts["Rivals"][name] += 1
    return {table: {p: n for p, n in c.items() if p.lower() not in GAME_ESMS} for table, c in counts.items()}


def main():
    ap = argparse.ArgumentParser(description="Write the NVCombat release zip.")
    ap.add_argument("--copy-ini", type=Path, help="the copy's NVCombat.ini, for tools/release_ini_check.py")
    a = ap.parse_args()

    missing = [str(src) for src, _ in FILES if not src.is_file()]
    if missing:
        sys.exit("missing: " + ", ".join(missing))
    dll_sha = sha256(FILES[0][0])
    if dll_sha != DLL_SHA256:
        sys.exit(f"NVCombat.dll sha256 {dll_sha} is not the played DLL's {DLL_SHA256}")
    if not run_table_check():
        sys.exit(1)
    if a.copy_ini:
        check = subprocess.run([sys.executable, str(ROOT / "tools" / "release_ini_check.py"), str(a.copy_ini)],
                               capture_output=True, text=True)
        print(check.stdout.strip().splitlines()[-1])
        if check.returncode:
            print(check.stdout)
            sys.exit("release INI check failed")

    others = rows_per_plugin()
    plugins = sorted({p for c in others.values() for p in c}, key=str.lower)
    print(f"rows naming plugins outside the game's ten ESMs: F10 {sum(others['F10'].values())}, "
          f"rivals {sum(others['Rivals'].values())}, {len(plugins)} plugins")
    for p in plugins:
        print(f"  {p}: F10 {others['F10'].get(p, 0)}, rivals {others['Rivals'].get(p, 0)}")

    zip_path = PLUGIN / "dist" / f"NVCombat-{VERSION}.zip"
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, name in FILES:
            z.write(src, name)
    print(f"{zip_path.relative_to(ROOT)}:")
    with zipfile.ZipFile(zip_path) as z:
        for info in z.infolist():
            print(f"  {info.file_size:>8}  {info.filename}")
    print(f"NVCombat.dll sha256 {dll_sha}")
    print(f"zip {zip_path.stat().st_size} bytes, sha256 {sha256(zip_path)}")


if __name__ == "__main__":
    main()
