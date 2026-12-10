r"""F2, leaning (docs/feature-plan.md, "F2. Leaning", "The design"): switch the aim-only lean on or off in the
FNV Wild Card copy.

    python tools/wc_f2_switch.py --mo2 <instance dir> --profile <profile> status
    python tools/wc_f2_switch.py --mo2 <instance dir> --profile <profile> on [--variant-b]
    python tools/wc_f2_switch.py --mo2 <instance dir> --profile <profile> off

on:   ticks `[M] [EX] B42 True Leaning - Contextual - ESPless` in the profile's modlist.txt (ESPless, so
      plugins.txt and loadorder.txt do not change); sets `bEnableLeaning=0` and `bLean3rdPersonOnly=0` (the list's
      values: Enhanced Movement's lean off) in `[NoDelete] MU Settings\Config\EnhancedMovement.ini`; writes
      `[NoDelete] MU Settings\Config\B42Leaning\Settings.ini`, B42's own file with the one line `ModKey=` made
      `ModKey=257` (the right mouse button). Without --variant-b, a script copy left by an earlier
      `on --variant-b` is moved to the backup folder.
--variant-b: also writes `[NoDelete] MU Settings\NVSE\Plugins\scripts\ln_B42Leaning.txt`, B42's script with
      line 118 (when Q and E go back to the game) replaced so that they go back only when the aim and both lean
      keys are up. Stops if the old line is not in the script exactly once, on line 118.
off:  unticks the mod, sets the two INI values to 0, moves both MU files (where present) to the backup folder.

The first test's state (`bEnableLeaning=1`, `bLean3rdPersonOnly=1`, no ModKey) is not offered any more; its record
is MODLOG.md, 2026-11-29, "F2's test". Every switch first copies modlist.txt and the INI into
C:\Modlists\_backup\ with a time stamp, edits as bytes (line ends kept) and checks that only the named lines
change. `[NoDelete] MU Settings` (line 5 of modlist.txt) wins over B42's mod (line 1076). MO2 and the game must
be closed; the game reads B42's INI once per game session, so start it again after a switch.
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

MOD = b"[M] [EX] B42 True Leaning - Contextual - ESPless"
MODS = Path("mods")
MU = MODS / "[NoDelete] MU Settings"
INI_REL = MU / "Config" / "EnhancedMovement.ini"
KEYS = (b"bEnableLeaning", b"bLean3rdPersonOnly")
NODE = b"bEnable3rdPersonSkeletonNode"
B42_INI_SRC = MODS / MOD.decode() / "config" / "B42Leaning" / "Settings.ini"
B42_INI_MU = MU / "Config" / "B42Leaning" / "Settings.ini"
B42_SCRIPT_SRC = MODS / MOD.decode() / "NVSE" / "plugins" / "scripts" / "ln_B42Leaning.txt"
B42_SCRIPT_MU = MU / "NVSE" / "Plugins" / "scripts" / "ln_B42Leaning.txt"
MODKEY_OLD, MODKEY_NEW = b"ModKey=", b"ModKey=257"
LINE_B = 118
OLD_B = b'end) ({} => !Goo1.AuxVarGetFlt "*B42L12") 4'
NEW_B = (b'end) ({} => !Goo1.AuxVarGetFlt "*B42L12" && !(IsKeyPressed (Goo1.AuxVarGetFlt "*B42L3") 2)'
         b' && !(IsKeyPressed (Goo1.AuxVarGetFlt "*B42L4") 2)) 4')
BACKUP = Path(r"C:\Modlists\_backup")


def busy() -> list[str]:
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return [p for p in ("modorganizer.exe", "falloutnv.exe") if f'"{p}"' in out]


def mod_state(data: bytes) -> str:
    for line in data.split(b"\r\n"):
        if line[1:] == MOD:
            return line[:1].decode()
    return "missing"


def ini_values(data: bytes) -> dict:
    vals = {}
    for line in data.split(b"\r\n"):
        for k in KEYS + (NODE,):
            if line.startswith(k + b"="):
                vals[k.decode()] = line.split(b"=", 1)[1].decode()
    return vals


def set_mod(data: bytes, on: bool) -> bytes:
    lines = data.split(b"\r\n")
    hits = [i for i, line in enumerate(lines) if line[1:] == MOD]
    if len(hits) != 1:
        sys.exit(f"modlist: {len(hits)} lines for the mod, expected 1")
    lines[hits[0]] = (b"+" if on else b"-") + MOD
    return b"\r\n".join(lines)


def set_ini(data: bytes) -> bytes:
    lines = data.split(b"\r\n")
    for k in KEYS:
        hits = [i for i, line in enumerate(lines) if line.startswith(k + b"=")]
        if len(hits) != 1:
            sys.exit(f"INI: {len(hits)} lines for {k.decode()}, expected 1")
        lines[hits[0]] = k + b"=0"
    return b"\r\n".join(lines)


def b42_ini(src: bytes) -> bytes:
    lines = src.split(b"\r\n")
    hits = [i for i, line in enumerate(lines) if line.startswith(b"ModKey=")]
    if len(hits) != 1 or lines[hits[0]] != MODKEY_OLD:
        sys.exit(f"B42 INI: expected one line exactly {MODKEY_OLD!r}, found {[lines[i] for i in hits]}")
    lines[hits[0]] = MODKEY_NEW
    return b"\r\n".join(lines)


def b42_script(src: bytes) -> bytes:
    if src.count(OLD_B) != 1:
        sys.exit(f"B42 script: the old line is there {src.count(OLD_B)} times, expected 1")
    lines = src.split(b"\n")
    if OLD_B not in lines[LINE_B - 1]:
        sys.exit(f"B42 script: the old line is not line {LINE_B}")
    return src.replace(OLD_B, NEW_B)


def mu_state(root: Path) -> str:
    out = []
    ini = root / B42_INI_MU
    if ini.exists():
        mk = [line for line in ini.read_bytes().split(b"\r\n") if line.startswith(b"ModKey=")]
        out.append(f"MU B42 INI: {[x.decode() for x in mk]}")
    else:
        out.append("MU B42 INI: none")
    sc = root / B42_SCRIPT_MU
    if sc.exists():
        d = sc.read_bytes()
        kind = "variant B" if d.count(NEW_B) == 1 else ("the mod's own line" if OLD_B in d else "unknown")
        out.append(f"MU B42 script: {kind}")
    else:
        out.append("MU B42 script: none")
    return "\n".join(out)


def changed_lines(old: bytes, new: bytes, name: str, sep: bytes = b"\r\n"):
    ol, nl = old.split(sep), new.split(sep)
    if len(ol) != len(nl):
        sys.exit(f"{name}: line count changed")
    changed = [n + 1 for n, (x, y) in enumerate(zip(ol, nl)) if x != y]
    print(f"{name}: lines changed {changed}")


def move_to_backup(path: Path, name: str, tag: str):
    if path.exists():
        dst = BACKUP / f"MU Settings.{name}.{tag}{path.suffix}"
        shutil.move(str(path), dst)
        print(f"moved {path} -> {dst}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--profile", required=True)
    p.add_argument("cmd", choices=["status", "on", "off"])
    p.add_argument("--variant-b", action="store_true")
    a = p.parse_args()
    if a.variant_b and a.cmd != "on":
        sys.exit("--variant-b goes with on")
    root = a.mo2
    modlist = root / "profiles" / a.profile / "modlist.txt"
    ini = root / INI_REL
    m, i = modlist.read_bytes(), ini.read_bytes()
    print(f"modlist: {mod_state(m)}{MOD.decode()}")
    print(f"INI: {ini_values(i)}")
    print(mu_state(root))
    if a.cmd == "status":
        return 0
    if busy():
        sys.exit(f"close these first: {busy()}")
    on = a.cmd == "on"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tag = f"{stamp}-f2-{a.cmd}{'-b' if a.variant_b else ''}"
    # Build everything before writing anything, so a check that fails leaves the copy as it was.
    m2, i2 = set_mod(m, on), set_ini(i)
    changed_lines(m, m2, "modlist")
    changed_lines(i, i2, "INI")
    ini_mu = script_mu = None
    if on:
        src = (root / B42_INI_SRC).read_bytes()
        ini_mu = b42_ini(src)
        changed_lines(src, ini_mu, "B42 INI")
        if a.variant_b:
            src = (root / B42_SCRIPT_SRC).read_bytes()
            script_mu = b42_script(src)
            changed_lines(src, script_mu, "B42 script", b"\n")
    BACKUP.mkdir(parents=True, exist_ok=True)
    b1 = BACKUP / f"{a.profile}.modlist.{tag}.txt"
    b2 = BACKUP / f"MU Settings.EnhancedMovement.{tag}.ini"
    shutil.copy2(modlist, b1)
    shutil.copy2(ini, b2)
    print(f"backups: {b1}\n         {b2}")
    modlist.write_bytes(m2)
    ini.write_bytes(i2)
    if on:
        move_to_backup(root / B42_INI_MU, "B42Leaning.Settings", tag)
        (root / B42_INI_MU).parent.mkdir(parents=True, exist_ok=True)
        (root / B42_INI_MU).write_bytes(ini_mu)
        move_to_backup(root / B42_SCRIPT_MU, "ln_B42Leaning", tag)
        if script_mu is not None:
            (root / B42_SCRIPT_MU).parent.mkdir(parents=True, exist_ok=True)
            (root / B42_SCRIPT_MU).write_bytes(script_mu)
    else:
        move_to_backup(root / B42_INI_MU, "B42Leaning.Settings", tag)
        move_to_backup(root / B42_SCRIPT_MU, "ln_B42Leaning", tag)
    print("now:")
    print(f"modlist: {mod_state(modlist.read_bytes())}{MOD.decode()}")
    print(f"INI: {ini_values(ini.read_bytes())}")
    print(mu_state(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
