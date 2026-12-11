"""Build the MO2 mod "[NoDelete] MU First Person Left Glove" and switch it on or off in one profile.

    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --status
    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --install
    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --plain
    python glove-first-person/build.py --mo2 <instance dir> --profile <profile> --off

What it does (README.md has the reasons): for the player's first-person body the game draws
<model>1st.nif in place of <model>.nif when that file exists. The mod gives each left glove in
TABLE such a file. Since the swap (docs/feature-plan.md, G1, "The swap, decided"), that file holds the
glove's own shapes and the bare first-person hand (combine.py), and the mod's script shows the hand while
the Pip-Boy is up and the glove otherwise (mod/NVSE/...). A record that draws the glove with a texture swap
gets a copy of the swapped shape with the set's textures, since the engine gives a 1st file no swap (G1, "The
swap, the texture swap a 1st file loses"; swaps.py); the script shows that copy for that record. The files are
made here from the list's own mods, plugins and archives; no mesh is kept in this repository.

--install writes the combined files and copies the script files, writes meta.ini when it is missing and
puts the mod at the top of the profile's modlist.txt (a copy of modlist.txt from before goes to
<instance dir>/../_backup/). The glove comes from the first enabled mod that has it loose, else from the
archive that holds it; among several archives, from the one with a .override file of its own name beside it
(JIP LN's rule, G1, "The swap, the engine's two rules"). A line whose glove is found in no mod and no archive,
or in several archives and none or more than one of them with a .override file, gets the plain hand (the tool
says so; it does not guess which archive wins).
A glove all of whose shapes are named UpperBody... gets the plain hand too: the engine removes such shapes from
the first-person body, so the swap has no glove to show (G1, "The sweep's three questions, decided", a).
--plain writes the plain hand copies of 2026-11-29 for every line and removes the script files: the step
back between the swap and --off.
Both --install and --plain also write the files of GUARDS: a copy of the body's own hand as the <model>1st.nif
of a model that crashes the first-person body as it is (same section, a).
--off sets the mod's line to "-" (same backup). --install, --plain and --off refuse to run while MO2 or the
game runs. --status changes nothing; it compares the files with the manifest the last build wrote.

Example (FNV Wild Card):
    python glove-first-person/build.py --mo2 "C:\\Modlists\\FNV Wild Card" --profile "[NoDelete] MU Hardcore Performance Needs On" --status
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import combine  # noqa: E402
import swaps  # noqa: E402
from nif_skin import Profile  # noqa: E402

MOD = "[NoDelete] MU First Person Left Glove"
META = "[General]\ngameName=FalloutNV\nmodid=0\nversion=0.1\nnewestVersion=\ncategory=\"0,\"\nnexusFileStatus=1\ninstallationFile=\nrepository=\n\n[installedFiles]\nsize=0\n"

# (the add-on's model as its record names it, under meshes; the mesh the first-person body draws instead)
# The rule for a line (G1, "The gaps tool's 15 lines, decided", a; tools/g1_table_gaps.py applies it): a
# left-hand add-on model gets one when a playable armor reaches it through its winning add-on list, the file is
# found, it is not the body's own hand (a model under characters/), at least one of its skinned shapes names a
# skeleton root, and no armor with the power armor flag reaches it. M, or F for a model only females draw.
M ="characters/_male/lefthand1st.nif"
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
    # G1, "The sweep's three questions, decided", b (2026-12-11): the male models DragbodyMerge.esp gives the
    # game's WastelandMerchant01GloveL and LegateArmorLefth; D1 counted only armors inside that plugin.
    ("dragbody_nv/gamingundergroundnetwork/misc/malcolm/rovingtraderglovel.nif", M),
    ("dragbody_nv/gamingundergroundnetwork/wearelegion/armor/wallegateglovel.nif", M),
    # G1, "The gaps tool's 15 lines, decided", b (2026-12-11): ArmorMerge.esp's gloves, Metal Armor's female
    # glove, PAVE_NV.esp's recon glove, and the female models whose male model has a line. No line for Metal
    # Armor's male glove (no skeleton root) and PAVE's salvaged NCR gauntlet (a power armor reaches it).
    ("armor/mccombatarmor/lhanddark_bos.nif", M),
    ("armor/mccombatarmor/lhanddark_bos_f.nif", F),
    ("armor/mcmetalarmor/classicmk2/glovel.nif", M),
    ("armor/mcmetalarmor/classicmk2/glovel_f.nif", F),
    ("armor/mcmetalarmor/classictesla/mcmetal_tesla_glovel.nif", M),
    ("armor/mcmetalarmor/classictesla/mcmetal_tesla_glovel_f.nif", F),
    ("armor/metalarmor/f/glovel.nif", F),
    ("armor/pave/reconarmor/m/glovel.nif", M),
    ("armor/spacesuit/ltspacehandf.nif", F),
    ("armor/vaultsecurity/f/glovel.nif", F),
    ("armor/wastelandclothing03/glovefl.nif", F),
    ("dlcanch/armor/chinesestealtharmor/f/glovel.nif", F),
    ("nvdlc04/armor/markedmen/markedmen_rangerglovelf.nif", F),
]

# (a model, the first-person file to copy for it) for models that are not left gloves but crash the player's
# first-person body as they are (G1, "The sweep's three questions, decided", a): a skinned model whose root
# gives the engine no slot node and all of whose shapes are named UpperBody... is freed and then used (0x4AD4A0,
# 0x4AD290, 0x4AC1E0). Its <model>1st.nif, a copy of the body's own hand, is drawn instead.
R = "characters/_male/righthand1st.nif"
GUARDS = [
    ("dragbody_nv/races/ghoulraul/f4ghoulhandr.nif", R),     # Raul's Mariachi Outfit, the right hand
]
GUARD_START = "righthand"


SCRIPTS = HERE / "mod"                       # copied as they are into the mod's folder by --install
MANIFEST = "mu_g1_manifest.json"            # in the mod's folder: what the last build made from what


def first_person_name(model: str) -> str:
    """The name the game looks for: the text up to the last dot, then "1st.nif"."""
    return model[:model.rindex(".")] + "1st.nif"


def running():
    out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True).stdout.lower()
    return [p for p in ("modorganizer.exe", "falloutnv.exe", "falloutnvlauncher.exe") if f'"{p}"' in out]


def sha_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()[:16].upper()


def sha(p: Path) -> str:
    return sha_bytes(p.read_bytes())


def script_files():
    return sorted(p for p in SCRIPTS.rglob("*") if p.is_file())


class Sources:
    """The hands and the gloves as the profile has them; our own mod is never a source."""

    def __init__(self, mo2: Path, profile: str, mod: str):
        self.prof = Profile(mo2, profile)
        self.profile = profile
        self.mod = mod
        self.mo2 = mo2

    def loose(self, rel: str):
        return [(m, p) for m, p in self.prof.loose(rel) if m != self.mod]

    def hand(self, rel: str):
        have = self.loose(rel)
        if not have or have[0][0] == "game Data":
            raise SystemExit(f"no enabled mod carries meshes/{rel} as a loose file")
        return have[0][1].read_bytes(), f"{have[0][0]}: meshes/{rel}"

    def glove(self, rel: str):
        """(bytes, where) or (None, why not)."""
        have = self.loose(rel)
        if have:
            return have[0][1].read_bytes(), f"{have[0][0]}: meshes/{rel}"
        arch = self.prof.archived(rel)
        if not arch:
            return None, "found in no enabled mod and no archive"
        why = ""
        if len(arch) > 1:
            # G1, "The swap, the engine's two rules": JIP LN loads an archive with a .override file of its own
            # name beside it so that it takes the file from every archive loaded before it
            over = [(b, k) for b, k in arch if b.path.with_suffix(".override").is_file()]
            if len(over) != 1:
                return None, f"in {len(arch)} archives ({len(over)} with a .override file) and in no mod: " + \
                    ", ".join(self.where(b) for b, _ in arch)
            why = f" (its .override file wins over {', '.join(self.where(b) for b, _ in arch if b is not over[0][0])})"
            arch = over
        b, key = arch[0]
        return b.read(key), f"archive {self.where(b)}{why}"

    def where(self, b):
        return str(b.path.relative_to(self.mo2) if self.mo2 in b.path.parents else b.path)


def make(src: Sources, plain: bool):
    """[(target path inside the mod, bytes, manifest entry)] for every line of TABLE."""
    hands = {}
    out = []
    by_model = {} if plain else swaps.read_swaps(src.mo2, src.profile, {m for m, _ in TABLE})
    for model, hand_rel in TABLE:
        if hand_rel not in hands:
            hands[hand_rel] = src.hand(hand_rel)
        hand, hand_where = hands[hand_rel]
        entry = {"model": model, "hand": hand_where, "hand_sha": sha_bytes(hand)}
        if plain:
            data, entry["kind"] = hand, "plain"
        else:
            glove, glove_where = src.glove(model)
            if glove is None:
                data, entry["kind"], entry["why_plain"] = hand, "plain", glove_where
            elif combine.all_removed_in_first_person(glove):
                data, entry["kind"] = hand, "plain"
                entry.update(why_plain=f"{glove_where}: every shape is named UpperBody..., which the engine "
                             "removes from the first-person body; no glove to show",
                             glove=glove_where, glove_sha=sha_bytes(glove))
                print(f"{model}: plain hand, {entry['why_plain']}")
            else:
                try:
                    wanted, skipped = swaps.variants_for(by_model.get(model, []), glove)
                    data, rep = combine.combine(glove, hand, wanted)
                    combine.check(data, glove, hand, rep["variants"])
                except combine.CheckFailed as e:
                    raise SystemExit(f"{model}: {e}; nothing written")
                skipped += [f"variant {x}" for x in rep["variants_skipped"]]
                for line in skipped:
                    print(f"{model}: {line}; that record draws the file's own texture in first person")
                entry.update(kind="combined", glove=glove_where, glove_sha=sha_bytes(glove),
                             glove_shapes=rep["glove_shapes"], bones_added=rep["bones_added"],
                             variants=rep["variant_names"], no_variant=skipped)
        entry["out_sha"] = sha_bytes(data)
        out.append((Path("meshes") / first_person_name(model), data, entry))
    for model, hand_rel in GUARDS:
        if hand_rel not in hands:
            hands[hand_rel] = src.hand(hand_rel)
        hand, hand_where = hands[hand_rel]
        check_guard(model, hand)
        out.append((Path("meshes") / first_person_name(model), hand,
                    {"model": model, "hand": hand_where, "hand_sha": sha_bytes(hand), "kind": "guard",
                     "out_sha": sha_bytes(hand)}))
    return out


def check_guard(model: str, data: bytes):
    """A guard's file: one shape, whose name starts with RightHand (so no "bad skin name" either)."""
    f = combine.File(data)
    shapes = [i for i in range(len(f.blocks)) if f.tname(i) in combine.GEOM]
    names = [f.name(i) for i in shapes]
    if len(shapes) != 1 or not names[0].lower().startswith(GUARD_START):
        raise SystemExit(f"{model}: the guard's file has the shapes {names}, not one named {GUARD_START}...; "
                         "nothing written")


def status(src: Sources, modlist: Path, mod: str):
    lines = [ln for ln in modlist.read_text(encoding="utf-8").splitlines() if ln[1:] == mod]
    print("modlist:", lines[0] if lines else f"{mod} not listed", f"({modlist})")
    folder = src.mo2 / "mods" / mod
    man_path = folder / MANIFEST
    manifest = {e["target"]: e for e in json.loads(man_path.read_text(encoding="utf-8"))["files"]} \
        if man_path.exists() else {}
    if not manifest:
        print(f"  no {MANIFEST} in the mod's folder: built before the swap; --install or --plain writes one")
    counts = {}
    hands = {}
    for model, hand_rel in TABLE + GUARDS:
        target = (Path("meshes") / first_person_name(model)).as_posix()
        there = folder / target
        e = manifest.get(target)
        if hand_rel not in hands:
            hands[hand_rel] = src.hand(hand_rel)
        why = []
        if not there.exists():
            state = "missing in MO2"
        elif e is None:
            state = "not in the manifest"
        else:
            if sha(there) != e["out_sha"]:
                why.append("the file is not the one built")
            if sha_bytes(hands[hand_rel][0]) != e["hand_sha"]:
                why.append("the hand changed")
            if "glove_sha" in e:            # combined, or plain because no shape of the glove is kept
                glove, _where = src.glove(model)
                if glove is None or sha_bytes(glove) != e["glove_sha"]:
                    why.append("the glove changed")
            state = "same" if not why else "differs (" + "; ".join(why) + ")"
        kind = e["kind"] if e else "?"
        counts[(kind, state.split(" ")[0])] = counts.get((kind, state.split(" ")[0]), 0) + 1
        print(f"  {target}  {kind}  {state}")
        if e and e.get("why_plain"):
            print(f"      plain because the glove is {e['why_plain']}")
        others = [m for m, _ in src.loose(first_person_name(model))]
        if others:
            print(f"      ALSO carried by: {others} (the mod nearest the top of modlist.txt wins)")
    scripts = [p.relative_to(SCRIPTS) for p in script_files()]
    have = [s for s in scripts if (folder / s).exists() and sha(folder / s) == sha(SCRIPTS / s)]
    print(f"  script files: {len(have)} of {len(scripts)} as in the repository")
    print("  " + ", ".join(f"{k} {s}: {n}" for (k, s), n in sorted(counts.items())))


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


def write(src: Sources, mod: str, plain: bool):
    """Everything is made and checked in memory first; nothing is written when one line fails."""
    built = make(src, plain)
    folder = src.mo2 / "mods" / mod
    for rel, data, entry in built:
        target = folder / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        entry["target"] = rel.as_posix()
        note = f" ({entry['why_plain']})" if entry.get("why_plain") else ""
        print(f"wrote {rel.as_posix()}: {entry['kind']}{note}")
    for p in script_files():
        target = folder / p.relative_to(SCRIPTS)
        if plain:
            if target.exists():
                target.unlink()
                print(f"removed {p.relative_to(SCRIPTS).as_posix()}")
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, target)
            print(f"copied {p.relative_to(SCRIPTS).as_posix()}")
    (folder / MANIFEST).write_text(json.dumps({"built": time.strftime("%Y-%m-%d %H:%M:%S"),
                                               "mode": "plain" if plain else "combined",
                                               "files": [e for _, _, e in built]}, indent=1), encoding="utf-8")
    meta = folder / "meta.ini"
    if not meta.exists():
        meta.write_text(META, encoding="utf-8")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mo2", required=True, type=Path, help="the MO2 instance folder (holds ModOrganizer.ini)")
    p.add_argument("--profile", required=True, help="the MO2 profile")
    p.add_argument("--mod", default=MOD, help="the mod's name in MO2")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--status", action="store_true", help="show what is installed, change nothing")
    g.add_argument("--install", action="store_true", help="write the combined files and the script, enable the mod")
    g.add_argument("--plain", action="store_true", help="write the plain hand copies, remove the script, enable the mod")
    g.add_argument("--off", action="store_true", help="disable the mod in the profile; its files stay")
    a = p.parse_args()
    modlist = a.mo2 / "profiles" / a.profile / "modlist.txt"
    if not modlist.exists():
        raise SystemExit(f"no modlist.txt at {modlist}")
    src = Sources(a.mo2, a.profile, a.mod)
    if a.status:
        status(src, modlist, a.mod)
        return
    if running():
        raise SystemExit(f"close these first: {running()}")
    if a.off:
        set_line(modlist, a.mo2, a.profile, a.mod, "-")
        return
    write(src, a.mod, plain=a.plain)
    set_line(modlist, a.mo2, a.profile, a.mod, "+")
    status(src, modlist, a.mod)


if __name__ == "__main__":
    main()
