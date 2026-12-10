"""Build the MO2 mod "[NoDelete] MU First Person Left Glove" and switch it on or off in one profile.

    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --status
    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --install
    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --off

What it does (README.md has the reasons): for the player's first-person body the game draws
<model>1st.nif in place of <model>.nif when that file exists. The mod gives each left glove in
TABLE such a file (Leather Armor's first; since G1's sweep of 2026-11-29 every armor glove that is
blown up in the first-person Pip-Boy pose): a copy of the first-person left hand that wins in the
profile. The copies are made here from the list's own mod folder; no mesh is kept in this repository.

--install copies the files, writes meta.ini when it is missing and puts the mod at the top of the
profile's modlist.txt (a copy of modlist.txt from before goes to <instance dir>/../_backup/).
--off sets the mod's line to "-" (same backup). Both refuse to run while MO2 or the game runs.
--status changes nothing.

Example (FNV Wild Card):
    python glove-first-person/build.py --mo2 "C:\\Modlists\\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance" --status
"""
import argparse
import hashlib
import shutil
import subprocess
import time
from pathlib import Path

MOD = "[NoDelete] MU First Person Left Glove"
META = "[General]\ngameName=FalloutNV\nmodid=0\nversion=0.1\nnewestVersion=\ncategory=\"0,\"\nnexusFileStatus=1\ninstallationFile=\nrepository=\n\n[installedFiles]\nsize=0\n"

# (the add-on's model as its record names it, under meshes; the mesh the first-person body draws instead)
# One line per add-on model that does not hold in the first-person Pip-Boy pose.
M = "characters/_male/lefthand1st.nif"
F = "characters/_male/femalelefthand1st.nif"
TABLE = [
    ("armor/leatherarmor/m/glovel.nif", M),
    ("armor/leatherarmor/f/glovel.nif", F),
    # Added from G1's sweep (2026-11-29, reference/wildcard/g1/sweep_sheet_open.png): every glove below is
    # blown up in the first-person Pip-Boy pose. A model that both sexes share gets the male hand; a female
    # model that is the body's own hand, and power armor, get no line.
    ("armor/enclaveofficer/gloveml.nif", M),
    ("armor/enclaveofficer/glovel.nif", F),
    ("armor/enclavescientist/leftglove.nif", M),
    ("armor/enclavescientist/leftglovef.nif", F),            # also the Radiation Suit's female glove
    ("armor/legatearmor/legatearmorlh.nif", M),              # both sexes
    ("armor/lucassimms/m/glovel.nif", M),
    ("armor/lucassimms/f/glovefl.nif", F),
    ("armor/mechanist/gloveml.nif", M),
    ("armor/mechanist/glovefl.nif", F),
    ("armor/projectpuritydoctor/glovelm.nif", M),
    ("armor/doctorli/f/glovel.nif", F),
    ("armor/raiderarmor02/gloveml.nif", M),
    ("armor/raiderarmor02/glovefl.nif", F),
    ("armor/raiderarmor03/glovel.nif", M),
    ("armor/raiderarmor03/glovefl.nif", F),
    ("armor/raiderarmor04/gloveml.nif", M),
    ("armor/raiderarmor04/glovefl.nif", F),
    ("armor/rangerarmor/m/nv_rangm_lh.nif", M),
    ("armor/rangerarmor/f/nv_rangf_lh.nif", F),
    ("armor/spacesuit/ltspacehand.nif", M),
    ("armor/vaultscientist/m/glovel.nif", M),
    ("armor/vaultscientist/f/glovel.nif", F),
    ("armor/vaultsecurity/m/glovel.nif", M),
    ("armor/wastelandchild01/gloveml.nif", M),               # both sexes
    ("armor/wastelandclothing01/gloveml.nif", M),
    ("armor/wastelandclothing01/glovefl.nif", F),
    ("armor/wastelandclothing02/gloveml.nif", M),
    ("armor/wastelandclothing02/glovefl.nif", F),
    ("armor/wastelandclothing03/gloveml.nif", M),
    ("armor/raiderarmor01/f/glovel.nif", F),
    ("armor/wastelandclothing04/gloveml.nif", M),
    ("armor/wastelandclothing04/glovefl.nif", F),
    ("armor/wastelandmerchant01/gloveml.nif", M),
    ("armor/wastelandmerchant01/glovefl.nif", F),
    ("armor/wastelandsettler01/m/glovel.nif", M),
    ("armor/wastelandsettler02/m/glovel.nif", M),
    ("armor/wastelandsettler02/f/leftglove.nif", F),
    ("armor/wastelandsettler03/m/glovel.nif", M),
    ("dlcanch/armor/chinesestealtharmor/m/glovel.nif", M),
    ("nvdlc01/armor/stealthsuit/nvdlc01stealthlh_m.nif", M),
    ("nvdlc01/armor/stealthsuit/nvdlc01stealthlh_f.nif", F),
    ("nvdlc03/armor/nvdlc03stealthsuit/nvdlc03stealthsuitlh_m.nif", M),
    ("nvdlc03/armor/nvdlc03stealthsuit/nvdlc03stealthsuitlh_f.nif", F),
    ("nvdlc04/armor/markedmen/markedmen_rangerglovel.nif", M),  # both sexes
    # D1 (2026-11-30, docs/feature-plan.md, D1, "Part 4", item 9): the 16 left-hand models of Over My
    # Dragbody's add-ons that playable armors reach (reference/wildcard/d1/left-addons-dragbody.txt), and the
    # three female models that are gloves of Dragbody's. No line for a female model that is the body's own hand.
    # Without DragbodyMerge.esp the game does not ask for these files.
    ("dragbody_nv/fo4overhaul/armor/bosunderarmor/m/reconglovel.nif", M),
    ("dragbody_nv/fo4overhaul/armor/bosunderarmor/f/glovel.nif", F),
    ("dragbody_nv/fo4overhaul/armor/engineerscribeglovel.nif", M),
    ("dragbody_nv/fo4overhaul/armor/sciencescribe/gloveofficerl.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/boomers_overhaul/armor1glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/boomers_overhaul/armor1glovelf.nif", F),
    ("dragbody_nv/gamingundergroundnetwork/boomers_overhaul/armor2glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/khans_overhaul/gloves_v1l.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/khans_overhaul/gloves_v2l.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/khans_overhaul/nomadglovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/minorfactionsoverhaul/powdergangers/glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/minorfactionsoverhaul/powdergangers/races/lem/glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/minorfactionsoverhaul/wgs/whiteglovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/ncr_overhaul/glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/ncr_overhaul/glovefemalel.nif", F),
    ("dragbody_nv/gamingundergroundnetwork/ncr_overhaul/glovewrapl.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/wearelegion/armor/legion1glovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/wearelegion/races/curtis/ncrtrooperglovel.nif", M),
    ("dragbody_nv/races/ghoulraul/f4ghoulhandl.nif", M),
]


def first_person_name(model: str) -> str:
    """The name the game looks for: the text up to the last dot, then "1st.nif"."""
    return model[:model.rindex(".")] + "1st.nif"


def running():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return [p for p in ("modorganizer.exe", "falloutnv.exe", "falloutnvlauncher.exe") if f'"{p}"' in out]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()[:16].upper()


def enabled_mods(modlist: Path):
    """Enabled mods, highest priority first (MO2 lists the highest priority first)."""
    return [ln[1:] for ln in modlist.read_text(encoding="utf-8").splitlines() if ln.startswith("+")]


def providers(mo2: Path, mods, rel: str, skip: str):
    return [m for m in mods if m != skip and (mo2 / "mods" / m / "meshes" / rel).is_file()]


def plan(mo2: Path, mods, mod: str):
    """(source file, source mod, target path inside the mod, other mods that carry the target name)."""
    out = []
    for model, hand in TABLE:
        target = first_person_name(model)
        have = providers(mo2, mods, hand, mod)
        if not have:
            raise SystemExit(f"no enabled mod carries meshes/{hand} as a loose file; reading it from the "
                             f"game's archive is not built")
        out.append((mo2 / "mods" / have[0] / "meshes" / hand, have[0], Path("meshes") / target,
                    providers(mo2, mods, target, mod)))
    return out


def status(mo2: Path, modlist: Path, mod: str):
    lines = [ln for ln in modlist.read_text(encoding="utf-8").splitlines() if ln[1:] == mod]
    print("modlist:", lines[0] if lines else f"{mod} not listed", f"({modlist})")
    for src, src_mod, rel, others in plan(mo2, enabled_mods(modlist), mod):
        there = mo2 / "mods" / mod / rel
        state = "missing in MO2" if not there.exists() else "same" if sha(there) == sha(src) else "differs"
        print(f"  {rel.as_posix()}  {src.stat().st_size} bytes  {sha(src)}  {state}")
        print(f"      from {src_mod}: meshes/{src.relative_to(mo2 / 'mods' / src_mod / 'meshes').as_posix()}")
        if others:
            print(f"      ALSO carried by: {others} (the mod nearest the top of modlist.txt wins)")


def set_line(modlist: Path, mo2: Path, profile: str, mod: str, sign: str):
    raw = modlist.read_bytes().decode("utf-8")
    eol = "\r\n" if "\r\n" in raw else "\n"   # MO2 writes CRLF; keep what the file has
    lines = raw.splitlines()
    hits = [i for i, ln in enumerate(lines) if ln[:1] in "+-" and ln[1:] == mod]
    if hits and lines[hits[0]] == sign + mod:
        print(f"modlist: {sign}{mod} already")
        return
    if not hits and sign == "-":
        print(f"modlist: {mod} is not listed; nothing to switch off")
        return
    backup = mo2.parent / "_backup" / f"{profile}.modlist.{time.strftime('%Y%m%d-%H%M%S')}.txt"
    backup.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(modlist, backup)
    if hits:
        lines[hits[0]] = sign + mod
    else:
        lines.insert(1 if lines and lines[0].startswith("#") else 0, sign + mod)
    modlist.write_bytes((eol.join(lines) + eol).encode("utf-8"))
    print(f"modlist: {sign}{mod} (copy from before: {backup})")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", required=True, type=Path, help="the MO2 instance folder (holds ModOrganizer.ini)")
    p.add_argument("--profile", required=True, help="the MO2 profile")
    p.add_argument("--mod", default=MOD, help="the mod's name in MO2")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--status", action="store_true", help="show what is installed, change nothing")
    g.add_argument("--install", action="store_true", help="copy the files and enable the mod in the profile")
    g.add_argument("--off", action="store_true", help="disable the mod in the profile; its files stay")
    a = p.parse_args()
    modlist = a.mo2 / "profiles" / a.profile / "modlist.txt"
    if not modlist.exists():
        raise SystemExit(f"no modlist.txt at {modlist}")
    if a.status:
        status(a.mo2, modlist, a.mod)
        return
    if running():
        raise SystemExit(f"close these first: {running()}")
    if a.off:
        set_line(modlist, a.mo2, a.profile, a.mod, "-")
        return
    for src, src_mod, rel, others in plan(a.mo2, enabled_mods(modlist), a.mod):
        target = a.mo2 / "mods" / a.mod / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, target)
        print(f"copied {rel.as_posix()} from {src_mod}")
        if others:
            print(f"  note: {others} carry the same name; the mod nearest the top of modlist.txt wins")
    meta = a.mo2 / "mods" / a.mod / "meta.ini"
    if not meta.exists():
        meta.write_text(META, encoding="utf-8")
    set_line(modlist, a.mo2, a.profile, a.mod, "+")
    status(a.mo2, modlist, a.mod)


if __name__ == "__main__":
    main()
