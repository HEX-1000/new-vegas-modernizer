r"""The final pass's freeze (docs/final-pass.md, Part A item 1, Part B): what the frozen set is, on disk, and whether it
is still that set.

    python tools/final_freeze.py make   --mo2 <instance dir> --out <folder>
    python tools/final_freeze.py verify --mo2 <instance dir> --against <folder>

Options for both: --copy <profile> (default "[NoDelete] MU Hardcore Performance"), --original <profile> (default
"FNV Wild Card - Hardcore - Performance Mode"), --needs-on <profile> (default "[NoDelete] MU Hardcore Performance
Needs On", decision 16 of docs/final-pass.md), --backup <folder> (the original profile's backup of 2026-11-26,
default C:\Modlists\_backup\20261126-original), --reshade <file> (default C:\ProgramData\ReShade\ReShade32.dll),
--since "YYYY-MM-DD HH:MM:SS" (the end of the list's install, default 2026-11-26 14:53:17: the last save of the first
play after the install, MODLOG.md "2026-11-26 (afternoon, light lane)"; the backup of the original was made after it).

make writes into <folder>:
  summary.txt          the counts and every line below that is not as expected, one line each
  mods_only.txt        enabled mods only in the copy and only in the original (separators left out)
  plugins_only.txt     plugins.txt names only in each profile (an active plugin starts with '*'; both are counted)
  order.txt            whether the enabled mods and the plugins both profiles share stand in the same order
  manifest.csv         path, size, SHA-256, write time of: every file of the copy's and the needs-on profile's
                       folders except saves\, every file of each mod folder enabled only in the copy, of
                       "[H] Sleep Wait Hardcore Needs" and of "[NoDelete] MU Modern Settings", the four Another
                       Millenia plugin files that win in the needs-on profile, overwrite\Root\FalloutNV.exe and the
                       ReShade DLL
  needs_on_vs_copy.txt the modlist.txt lines that differ between the needs-on profile and the copy, and whether every
                       other file outside saves\ is equal (*.bak-* files of either profile are not counted;
                       archives.txt is MO2's own, written at each profile selection, and is not compared;
                       lockedorder.txt is MO2's own priority lock, hashed in the manifest and not compared;
                       plugins.txt and loadorder.txt must be the copy's once the four Another Millenia lines are
                       taken out and step t1's two plugins are read as the two they replace, on the same indices).
                       Anything beyond the 15 modlist.txt lines of docs/final-pass-needs-on.md ("What was read",
                       and Part N-C2's new line 2, a mod the copy's file does not name) and the lines of steps t1,
                       t3 and t4 of tools/trial_profile.py (docs/modern-into-needs-on.md, Part 3: 21 mods the other
                       way round and the line of "[NoDelete] MU Modern Settings", which the copy's file does not
                       name) is a line "needs-on differs: ..." and make exits 1
  ini_keys.txt         the keys of docs/final-pass.md "The set as it stands" (and Part A item 8), their values in the
                       file that wins in each profile, the expected value, ok or DIFFERS
  list_touched.txt     every file under mods\ outside the "[NoDelete] MU" folders and the two Modern mods
                       ("[NoDelete] Modern Repair", "[NoDelete] Modern Output") written after --since
  original_vs_backup.txt  the original profile's files against the backup: equal, or how they differ. modlist.txt
                       lines that MO2 adds for new mods (disabled, "-[NoDelete] MU ..." and the two Modern mods)
                       are named and do not count as a difference of the enabled list. In needs_on_vs_copy the two
                       Modern mods' disabled lines, and "-[NoDelete] MU Modern Settings" (docs/modern-into-needs-on.md),
                       are taken out of both files before they are compared and named
  freeze.json          all of it, for verify
verify computes the same again and prints "frozen set unchanged" or each difference. A file whose bytes are equal
and only its write time changed is printed as a note, not a difference (MO2 rewrites its list files with the same
bytes at each start). meta.ini (MO2's own data about a mod, not read by the game) is noted, not counted.
Exit code: make 0 (1 when a count or a key is not as expected), verify 0 unchanged, 1 changed.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

COPY = "[NoDelete] MU Hardcore Performance"
ORIGINAL = "FNV Wild Card - Hardcore - Performance Mode"
NEEDS_ON = "[NoDelete] MU Hardcore Performance Needs On"
NEEDS_OFF_MOD = "[NoDelete] MU Needs Off"
SWHC = "[H] Sleep Wait Hardcore Needs"
RANGER_LIGHTS = "[PH] Ranger Helmet Lumen Lights"
# the 11 Another Millenia mods on in the needs-on profile only (docs/final-pass-needs-on.md, "What was read")
AM_MODS = ["[DUST] Another Mil Consistent Icons", "[Classic] [INI] [DUST] Hit - Millenia Animations - Part 2",
           "[Classic] [DUST] Hit - Millenia Anim Pack 1",
           "[Classic] [O] [DUST] Another Millenia - Weapon Hotkey Icons Patch",
           "[2K] [Classic] [O] [DUST] Another Millenia - Lore Friendly Branding", "[Classic] Update 2.1e",
           "[Classic] Update 2.6d", "[Classic] [DUST] [O] Another Millenia Addon Renamed",
           "[Classic] [O] [DUST] Another Millenia Shop Add-on NV", "[DUST] [Classic] [O] 4k] Another Millenia Gun Add-on",
           "[4k] [DUST] [Classic] [O] [INI] Another Millenia"]
AM_PLUGINS = ["mil.esp", "mil_Add-On.esp", "mil-Shop.esp", "Another Millenia+Addon Compat.esp"]
# the needs-on profile's modlist.txt is the copy's with these 14 lines the other way round: decision 16's two
# (docs/final-pass.md), the Ranger helmet lights (on at the user's wish, 2026-12-12) and the 11 Another Millenia mods
NEEDS_ON_LINES = ([("+" + NEEDS_OFF_MOD, "-" + NEEDS_OFF_MOD), ("-" + RANGER_LIGHTS, "+" + RANGER_LIGHTS)]
                  + [("-" + m, "+" + m) for m in AM_MODS] + [("-" + SWHC, "+" + SWHC)])
# Part N-C2 (decision N12): the shop vendor's repaired mil-Shop.esp, a line of the needs-on modlist.txt only (its
# line 2). Lines whose mod the copy's modlist.txt does not name at all are taken out before the two files are
# compared line by line, and each is a row of its own with no copy line.
SHOP_FIX = "[NoDelete] MU Millenia Shop Fix"
NEEDS_ON_LINES += [(None, "+" + SHOP_FIX)]
NOT_COMPARED = ("MO2's own file, not compared", "hashed, not compared")
BACKUP = Path(r"C:\Modlists\_backup\20261126-original")
RESHADE = Path(r"C:\ProgramData\ReShade\ReShade32.dll")
SINCE = "2026-11-26 14:53:17"
MU = "[NoDelete] MU"
# docs/modern-mode-repair.md, Part M-A item 3: the Modern copy's two mods, on only in "[NoDelete] Modern Hardcore
# Performance". They are left out of list_touched; MO2 writes their disabled lines into a profile's modlist.txt when it
# loads that profile, and those lines are named and not counted, as the disabled MU lines are.
MODERN_MODS = ("[NoDelete] Modern Repair", "[NoDelete] Modern Output")
MODERN_OFF = tuple("-" + m for m in MODERN_MODS)
# docs/modern-into-needs-on.md, Part 1 item 3: the mod of D4, on only in the trial profile "[NoDelete] MU Needs On
# Trial" until Part 3. MO2 may write its disabled line into a profile's modlist.txt; in needs_on_vs_copy that line is
# taken out of both files and named, as the Modern mods' lines are (original_vs_backup counts it as a disabled MU
# line, and list_touched leaves out every MU folder).
MODERN_SETTINGS = "[NoDelete] MU Modern Settings"
# The shop fix's disabled line: MO2 wrote it into the copy's modlist.txt when the copy was opened on 2026-12-20
# (MODLOG.md, version 40's first run). Taken out and named the same way; the needs-on file's enabled line stays a row
# with no copy line.
MO2_ADDED_OFF = MODERN_OFF + ("-" + MODERN_SETTINGS, "-" + SHOP_FIX)
# docs/modern-into-needs-on.md, Part 3 item 3: the steps that passed in the trial (t1, t3 and t4, the user's choice of
# 2026-12-15) stand in the needs-on profile, applied by tools/trial_profile.py, whose STEPS name their lines. Each
# "on" mod is '-' in the copy and '+' in needs-on, each "off" mod the other way round; t1's line of MU Modern Settings
# names a mod the copy's file does not name (its row has no copy line); t1's two plugins stand in needs-on's
# plugins.txt and loadorder.txt on the indices of the copy's plugins they replace.
from trial_profile import STEPS as TRIAL_STEPS  # noqa: E402
PART3_STEPS = ("t1", "t3", "t4")
for _s in PART3_STEPS:
    NEEDS_ON_LINES += [("-" + m, "+" + m) for m in TRIAL_STEPS[_s].get("on", [])]
    NEEDS_ON_LINES += [("+" + m, "-" + m) for m in TRIAL_STEPS[_s].get("off", [])]
NEEDS_ON_LINES += [(None, "+" + MODERN_SETTINGS)]
# (the copy's plugin, needs-on's plugin in its place)
STEP_PLUGINS = [pp for _s in PART3_STEPS for pp in TRIAL_STEPS[_s].get("plugins", [])]
PLUS_AM = (f"equal but the {len(AM_PLUGINS)} Another Millenia plugins and {len(STEP_PLUGINS)} plugins of step t1 "
           f"in place of the copy's")
# mods_only_original is 10 since Part A2 (decision 15: [H] Sleep Wait Hardcore Needs off in the copy);
# mods_only_copy is 39 since Part A3 (decision 16: [NoDelete] MU Needs Off on in the copy).
EXPECT_COUNTS = {"mods_only_copy": 39, "mods_only_original": 10, "plugins_only_copy": 5, "plugins_only_original": 5}
# (profile, path inside the winning mod or overwrite, section, key, expected value); "" means the key is empty.
# docs/final-pass.md, "The set as it stands" (2026-12-07); Probe.sForm is emptied at the freeze (Part B step 2).
NVC = r"NVSE\Plugins\NVCombat.ini"
CFG = r"NVSE\nvse_config.ini"
KEYS = [("copy", NVC, s, k, v) for s, k, v in (
    ("Debug", "bLog", "0"), ("Debug", "bLogMove", "0"), ("Squad", "bLog", "0"), ("Sight", "bLog", "0"),
    ("F10", "bLog", "0"), ("Rumble", "bLog", "0"), ("Rival", "bLog", "0"),
    ("Debug", "bProbeFov", "0"), ("Debug", "iProbeWrite", "0"), ("Debug", "iProbeTurn", "0"),
    ("Debug", "iProbeSwap", "0"), ("Rival", "iDebugMake", "0"), ("Rival", "fDebugReturnSeconds", "0"),
    ("Probe", "bLoadWatch", "0"), ("Probe", "sForm", ""),
    ("Fix", "bSet3DGuard", "1"), ("Fix", "iSet3DGuardLog", "32"))] + [
    ("copy", CFG, "Memory", "DefaultHeapInitialAllocMB", "800"),
    ("original", CFG, "Memory", "DefaultHeapInitialAllocMB", "400")]
# Part A item 8: the debug switches of the three script mods (filled from reference/wildcard/final/offline/reads-item8.md)
KEYS += [("copy", rf"Config\{f}", "Main", k, v) for f in ("MUAimAssist.ini", "MUPadTap.ini", "MUFlashlight.ini")
         for k, v in (("bEnable", "1"), ("bDebug", "0"))]
KEYS += [("copy", r"Config\Dynamic_Controller_Mod.ini", "Options", "Debug_Mode", "0")]
# decision 16: the sprint's water drain is off in the copy (MU Needs Off wins) and the list's value in the needs-on profile
KEYS += [("copy", r"Config\EnhancedMovement.ini", "Sprint", "bDrainH2O", "0"),
         ("needs_on", r"Config\EnhancedMovement.ini", "Sprint", "bDrainH2O", "1")]
# docs/final-pass-needs-on.md, N-A item 1: the needs-on profile reads the copy's rows too (the same files win),
# the heap 800 among them; the sprint's drain is its own row above
KEYS += [("needs_on",) + k[1:] for k in KEYS if k[0] == "copy" and k[1] != r"Config\EnhancedMovement.ini"]


# ---- reading MO2's files

def read_lines(p: Path) -> list[str]:
    return p.read_text(encoding="utf-8-sig", errors="replace").splitlines()


def modlist(profile_dir: Path) -> list[tuple[str, str]]:
    """(state, name) in the file's order: the first line is the highest priority. State '+', '-' or '*'."""
    out = []
    for ln in read_lines(profile_dir / "modlist.txt"):
        if not ln or ln.startswith("#"):
            continue
        out.append((ln[0], ln[1:]))
    return out


def enabled(ml: list[tuple[str, str]]) -> list[str]:
    return [n for s, n in ml if s == "+" and not n.endswith("_separator")]


def plugins(profile_dir: Path) -> list[tuple[str, bool]]:
    """(name, active) in plugins.txt's order."""
    out = []
    for ln in read_lines(profile_dir / "plugins.txt"):
        if not ln.strip() or ln.startswith("#"):
            continue
        out.append((ln.lstrip("*").strip(), ln.startswith("*")))
    return out


def ini_value(path: Path, section: str, key: str) -> str | None:
    """The key's value in the file (the last one if it repeats), comments after ';' cut; None when absent."""
    cur, val = None, None
    for ln in read_lines(path):
        s = ln.strip()
        if not s or s.startswith(";") or s.startswith("#"):
            continue
        if s.startswith("[") and "]" in s:
            cur = s[1:s.index("]")].strip()
            continue
        if cur is not None and cur.lower() == section.lower() and "=" in s:
            k, v = s.split("=", 1)
            if k.strip().lower() == key.lower():
                v = v.split(";", 1)[0].strip().strip('"')
                val = v
    return val


def winning(mo2: Path, profile_dir: Path, rel: str) -> Path | None:
    """The file the game sees at rel: overwrite first, then the enabled mods from the highest priority down."""
    for d in [mo2 / "overwrite"] + [mo2 / "mods" / n for n in enabled(modlist(profile_dir))]:
        p = d / rel
        if p.is_file():
            return p
    return None


# ---- hashing

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def mtime(p: Path) -> str:
    return dt.datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")


def files_under(d: Path, skip_top: frozenset[str] | set[str] = frozenset()) -> list[Path]:
    out = []
    for root, dirs, names in os.walk(d):
        if Path(root) == d:
            dirs[:] = [x for x in dirs if x.lower() not in skip_top]
        out += [Path(root) / n for n in names]
    return sorted(out, key=lambda p: str(p).lower())


# ---- the state

def state(a) -> dict:
    mo2 = a.mo2
    cp, op = mo2 / "profiles" / a.copy, mo2 / "profiles" / a.original
    qp = mo2 / "profiles" / a.needs_on
    for p in (cp, op, qp):
        if not (p / "modlist.txt").is_file():
            raise SystemExit(f"no modlist.txt in {p}")
    ce, oe = enabled(modlist(cp)), enabled(modlist(op))
    cs, os_ = set(ce), set(oe)
    only_c, only_o = [n for n in ce if n not in os_], [n for n in oe if n not in cs]
    shared_c, shared_o = [n for n in ce if n in os_], [n for n in oe if n in cs]
    cpl, opl = plugins(cp), plugins(op)
    cn, on = {n.lower() for n, _ in cpl}, {n.lower() for n, _ in opl}
    pl_only_c = [n for n, act in cpl if n.lower() not in on]
    pl_only_o = [n for n, act in opl if n.lower() not in cn]
    ps_c = [n.lower() for n, _ in cpl if n.lower() in on]
    ps_o = [n.lower() for n, _ in opl if n.lower() in cn]
    st = {"mo2": str(mo2), "copy": a.copy, "original": a.original, "needs_on": a.needs_on,
          "counts": {"mods_enabled_copy": len(ce), "mods_enabled_original": len(oe),
                     "mods_only_copy": len(only_c), "mods_only_original": len(only_o),
                     "separators_copy": sum(s == "+" and n.endswith("_separator") for s, n in modlist(cp)),
                     "separators_original": sum(s == "+" and n.endswith("_separator") for s, n in modlist(op)),
                     "plugins_lines_copy": len(cpl), "plugins_lines_original": len(opl),
                     "plugins_only_copy": len(pl_only_c), "plugins_only_original": len(pl_only_o)},
          "mods_only_copy": only_c, "mods_only_original": only_o,
          "plugins_only_copy": [f"{n} ({'active' if act else 'inactive'})" for n, act in cpl if n in pl_only_c],
          "plugins_only_original": [f"{n} ({'active' if act else 'inactive'})" for n, act in opl if n in pl_only_o],
          "order": {"mods_shared": len(shared_c), "mods_same_order": shared_c == shared_o,
                    "mods_first_difference": first_diff(shared_c, shared_o),
                    "plugins_shared": len(ps_c), "plugins_same_order": ps_c == ps_o,
                    "plugins_first_difference": first_diff(ps_c, ps_o)}}
    st["needs_on_vs_copy"] = compare_needs_on(cp, qp)
    # manifest
    paths = files_under(cp, {"saves"}) + files_under(qp, {"saves"})
    for n in only_c + [SWHC, MODERN_SETTINGS]:   # MU Modern Settings: Part 3 item 3, as the MU folders
        paths += files_under(mo2 / "mods" / n)
    missing_am = []
    for n in AM_PLUGINS:
        w_ = winning(mo2, qp, n)
        if w_ is None:
            missing_am.append(str(mo2 / "mods" / f"(no enabled mod holds {n} in {a.needs_on})"))
        else:
            paths.append(w_)
    paths += [mo2 / "overwrite" / "Root" / "FalloutNV.exe", a.reshade] + [Path(x) for x in missing_am]
    man = {}
    for p in dict.fromkeys(paths):
        if p.is_file():
            man[str(p)] = {"size": p.stat().st_size, "sha256": sha256(p), "mtime": mtime(p)}
        else:
            man[str(p)] = {"size": None, "sha256": "MISSING", "mtime": ""}
    st["manifest"] = man
    # keys
    rows = []
    for prof, rel, sec, key, want in KEYS:
        pdir = {"copy": cp, "original": op, "needs_on": qp}[prof]
        f = winning(mo2, pdir, rel)
        v = ini_value(f, sec, key) if f else None
        rows.append({"profile": prof, "rel": rel, "file": str(f) if f else f"(no {rel})", "key": f"{sec}.{key}",
                     "value": v, "expected": want, "ok": v == want})
    st["ini_keys"] = rows
    # list files touched after the install
    since = dt.datetime.strptime(a.since, "%Y-%m-%d %H:%M:%S").timestamp()
    touched, future = [], 0
    now = dt.datetime.now().timestamp() + 86400.0
    with os.scandir(mo2 / "mods") as it:
        mods = sorted((e.name for e in it if e.is_dir()), key=str.lower)
    for n in mods:
        if n.startswith(MU) or n in MODERN_MODS:
            continue
        for root, _, names in os.walk(mo2 / "mods" / n):
            for fn in names:
                p = Path(root) / fn
                try:
                    t = p.stat().st_mtime
                except OSError:
                    continue
                if t > now:   # a date from the archive (2037-12-31 in TYPE4 and More Modest T4), not a write
                    future += 1
                elif t > since:
                    r = {"path": str(p), "mtime": mtime(p), "size": p.stat().st_size, "sha256": sha256(p)}
                    if p.suffix.lower() in (".ini", ".txt", ".json") and r["size"] < 262144:
                        r["text"] = p.read_text(encoding="utf-8", errors="replace")
                    touched.append(r)
    st["list_touched"] = touched
    st["counts"]["list_files_dated_in_the_future"] = future
    st["original_vs_backup"] = compare_backup(op, a.backup / "profiles" / a.original)
    return st


def first_diff(x: list, y: list):
    for i, (p, q) in enumerate(zip(x, y)):
        if p != q:
            return {"index": i, "copy": p, "original": q}
    return None if len(x) == len(y) else {"index": min(len(x), len(y)), "lengths": [len(x), len(y)]}


def compare_backup(prof: Path, back: Path) -> list[dict]:
    """Each file of the original profile (saves\\ by name only) against the backup."""
    rows = []
    names = sorted({p.relative_to(prof).as_posix() for p in files_under(prof)}
                   | {p.relative_to(back).as_posix() for p in files_under(back)} if back.is_dir() else
                   {p.relative_to(prof).as_posix() for p in files_under(prof)}, key=str.lower)
    if not back.is_dir():
        rows.append({"file": str(back), "result": "the backup folder is missing"})
    for rel in names:
        p, q = prof / rel, back / rel
        if rel.lower().startswith("saves/"):
            where = ("in both" if p.is_file() and q.is_file() else
                     ("only in the profile" if p.is_file() else "only in the backup"))
            rows.append({"file": rel, "result": where, "sha256": sha256(p) if p.is_file() else None})
            continue
        if not p.is_file() or not q.is_file():
            rows.append({"file": rel, "result": "only in the profile" if p.is_file() else "only in the backup"})
            continue
        hp, hq = sha256(p), sha256(q)
        if hp == hq:
            rows.append({"file": rel, "result": "equal", "sha256": hp})
            continue
        res: dict = {"file": rel, "result": "differs", "sha256": hp}
        if rel.lower() == "modlist.txt":
            a_, b_ = read_lines(p), read_lines(q)
            added = [ln for ln in a_ if ln not in b_]
            gone = [ln for ln in b_ if ln not in a_]
            if not gone and all(ln.startswith("-" + MU) or ln in MODERN_OFF for ln in added) \
                    and [x for x in a_ if x in b_] == b_:
                n_mu = sum(ln.startswith("-" + MU) for ln in added)
                res["result"] = f"equal but {n_mu} disabled MU lines MO2 added" + "".join(
                    f", and {ln!r}" for ln in added if ln in MODERN_OFF)
            res["added"], res["removed"] = added, gone
        rows.append(res)
    return rows


def compare_needs_on(cp: Path, qp: Path) -> dict:
    """The needs-on profile against the copy, outside saves\\ (decision 16, docs/final-pass-needs-on.md N-A item 1):
    the modlist.txt lines that differ, and every other file equal or not. *.bak-* files of either profile are
    skipped (MO2's or our backups of the lists, not read by MO2 or the game)."""
    a_, b_ = read_lines(cp / "modlist.txt"), read_lines(qp / "modlist.txt")
    # the Modern mods' disabled lines MO2 wrote into either file: taken out, then named (the key is there only when a
    # line is, so that a freeze made before Part M-A reads the same)
    modern = ([{"profile": "copy", "line": i + 1, "text": x} for i, x in enumerate(a_) if x in MO2_ADDED_OFF]
              + [{"profile": "needs_on", "line": i + 1, "text": y} for i, y in enumerate(b_) if y in MO2_ADDED_OFF])
    a_, b_ = [x for x in a_ if x not in MO2_ADDED_OFF], [y for y in b_ if y not in MO2_ADDED_OFF]
    # a line of the needs-on file whose mod the copy's file does not name: a row with its needs-on line number;
    # the other lines are compared by position and their rows carry the copy's line number
    named = {ln[1:] for ln in a_ if ln and not ln.startswith("#")}
    only_q = [(i + 1, y) for i, y in enumerate(b_) if y and not y.startswith("#") and y[1:] not in named]
    rest = [y for y in b_ if not (y and not y.startswith("#") and y[1:] not in named)]
    if len(a_) != len(rest):
        lines = [{"line": None, "copy": f"{len(a_)} lines", "needs_on": f"{len(rest)} lines"}]
    else:
        lines = [{"line": i + 1, "copy": x, "needs_on": y} for i, (x, y) in enumerate(zip(a_, rest)) if x != y]
    lines += [{"line": i, "copy": None, "needs_on": y} for i, y in only_q]
    rels = sorted({p.relative_to(cp).as_posix() for p in files_under(cp, {"saves"})}
                  | {p.relative_to(qp).as_posix() for p in files_under(qp, {"saves"})}, key=str.lower)
    files = []
    for rel in rels:
        if rel.lower() == "modlist.txt":
            continue
        if rel.lower() == "archives.txt":
            # MO2 writes it when a profile is selected (2026-12-07: 0 bytes in the copy at 18:52, 57 lines in the
            # needs-on profile at 19:00, before the game ran). The game does not read it: the copy runs with it empty.
            files.append({"file": rel, "result": NOT_COMPARED[0]})
            continue
        if ".bak-" in Path(rel).name:
            continue
        p, q = cp / rel, qp / rel
        if not q.is_file():
            files.append({"file": rel, "result": "only in the copy"})
            continue
        if not p.is_file():
            files.append({"file": rel, "result": "only in the needs-on profile"})
            continue
        if rel.lower() == "lockedorder.txt":
            # MO2's lock of plugin priorities: its numbers move with the four extra plugins. Hashed in the manifest.
            files.append({"file": rel, "result": NOT_COMPARED[1]})
            continue
        if rel.lower() in ("plugins.txt", "loadorder.txt"):
            files.append({"file": rel, "result": compare_plus_am(p, q)})
            continue
        files.append({"file": rel, "result": "equal" if sha256(p) == sha256(q) else "differs"})
    out = {"modlist_lines": lines, "files": files}
    if modern:
        out["modern_lines"] = modern
    return out


def compare_plus_am(p: Path, q: Path) -> str:
    """q (the needs-on profile's plugins.txt or loadorder.txt) against p (the copy's): PLUS_AM when q is p's lines in
    p's order plus the four Another Millenia lines, with each plugin of STEP_PLUGINS on the index of the copy's plugin
    it replaces, else "differs: ..." with what differs. In this game's plugins.txt a listed plugin is an active one
    (MO2 writes no '*'), so a line present is the plugin on."""
    am = {n.lower() for n in AM_PLUGINS}
    back_to = {new.lower(): old for old, new in STEP_PLUGINS}

    def name(ln: str) -> str:
        return ln.lstrip("*").strip()

    def as_copy(ln: str) -> str:   # a step plugin's line read as the line of the plugin it replaces
        old = back_to.get(name(ln).lower())
        return ln if old is None else ln[:len(ln) - len(ln.lstrip("*"))] + old
    a_, b_ = read_lines(p), read_lines(q)
    rest = [as_copy(ln) for ln in b_ if name(ln).lower() not in am]
    extra = [ln for ln in b_ if name(ln).lower() in am]
    why = []
    if rest != a_:
        why.append(f"beyond the Another Millenia lines: {first_diff(a_, rest)}")
    step_got = [name(ln).lower() for ln in b_ if name(ln).lower() in back_to]
    step_gone = [new for _, new in STEP_PLUGINS if new.lower() not in step_got]
    if step_gone:
        why.append("plugin lines of step t1 missing: " + ", ".join(step_gone))
    if len(step_got) != len(set(step_got)):
        why.append("a plugin line of step t1 repeats")
    got = {name(ln).lower() for ln in extra}
    gone = [n for n in AM_PLUGINS if n.lower() not in got]
    if gone:
        why.append("Another Millenia lines missing: " + ", ".join(gone))
    if len(extra) != len(got):
        why.append("an Another Millenia line repeats")
    return PLUS_AM if not why else "differs: " + "; ".join(why)


def needs_on_faults(nq: dict) -> list[str]:
    got = [(r["copy"], r["needs_on"]) for r in nq["modlist_lines"]]
    out = [f"needs-on differs: modlist.txt line {r['line']}: {r['copy']!r} in the copy, {r['needs_on']!r}"
           for r in nq["modlist_lines"] if (r["copy"], r["needs_on"]) not in NEEDS_ON_LINES]
    out += [f"needs-on differs: modlist.txt has no line {c!r} -> {n!r}" for c, n in NEEDS_ON_LINES if (c, n) not in got]
    out += [f"needs-on differs: {r['file']}: {r['result']}" for r in nq["files"]
            if r["result"] not in ("equal", PLUS_AM) + NOT_COMPARED]
    return out


# ---- writing

def write(out: Path, st: dict) -> list[str]:
    out.mkdir(parents=True, exist_ok=True)
    bad = []
    c = st["counts"]
    for k, want in EXPECT_COUNTS.items():
        if c[k] != want:
            bad.append(f"{k}: {c[k]}, expected {want}")
    o = st["order"]
    if not o["mods_same_order"]:
        bad.append(f"shared mods not in the same order: {o['mods_first_difference']}")
    if not o["plugins_same_order"]:
        bad.append(f"shared plugins not in the same order: {o['plugins_first_difference']}")
    for r in st["ini_keys"]:
        if not r["ok"]:
            bad.append(f"{r['profile']} {r['key']} = {r['value']!r}, expected {r['expected']!r} ({r['file']})")
    for p, m in st["manifest"].items():
        if m["sha256"] == "MISSING":
            bad.append(f"manifest file missing: {p}")
    nq = st["needs_on_vs_copy"]
    bad += needs_on_faults(nq)
    n_eq = sum(r["result"] == "equal" for r in nq["files"])
    n_am = sum(r["result"] == PLUS_AM for r in nq["files"])
    n_nc = sum(r["result"] in NOT_COMPARED for r in nq["files"])
    n_ne = len(nq["files"]) - n_eq - n_am - n_nc
    others = f"other files {n_eq} equal, {n_am} the copy's with the Another Millenia and t1 plugins, {n_ne} not, " \
             f"{n_nc} not compared"
    (out / "needs_on_vs_copy.txt").write_text(
        f"{st['needs_on']} against {st['copy']}, outside saves\\\n"
        f"modlist.txt, lines that differ ({len(nq['modlist_lines'])}):\n"
        + "".join(f"  {r['line']}: {r['copy'] or '(no line in the copy)'} -> {r['needs_on']}\n"
                  for r in nq["modlist_lines"])
        + "".join(f"  not counted: {r['profile']} line {r['line']}: {r['text']}\n" for r in nq.get("modern_lines", []))
        + f"{others}\n"
        + "".join(f"  {r['file']}: {r['result']}\n" for r in nq["files"]), encoding="utf-8")
    for r in st["original_vs_backup"]:
        if r["file"].lower() in ("modlist.txt", "plugins.txt", "loadorder.txt") and not (
                r["result"] == "equal" or r["result"].startswith("equal but")):
            bad.append(f"original {r['file']}: {r['result']}")
    (out / "mods_only.txt").write_text(
        f"Enabled only in the copy ({len(st['mods_only_copy'])}):\n" + "".join(f"  {n}\n" for n in st["mods_only_copy"])
        + f"\nEnabled only in the original ({len(st['mods_only_original'])}):\n"
        + "".join(f"  {n}\n" for n in st["mods_only_original"]), encoding="utf-8")
    (out / "plugins_only.txt").write_text(
        f"Only in the copy's plugins.txt ({len(st['plugins_only_copy'])}):\n"
        + "".join(f"  {n}\n" for n in st["plugins_only_copy"])
        + f"\nOnly in the original's plugins.txt ({len(st['plugins_only_original'])}):\n"
        + "".join(f"  {n}\n" for n in st["plugins_only_original"]), encoding="utf-8")
    (out / "order.txt").write_text(
        f"enabled mods in both profiles: {o['mods_shared']}, same order: {o['mods_same_order']}"
        f"{'' if o['mods_same_order'] else ', first difference ' + json.dumps(o['mods_first_difference'])}\n"
        f"plugins in both profiles: {o['plugins_shared']}, same order: {o['plugins_same_order']}"
        f"{'' if o['plugins_same_order'] else ', first difference ' + json.dumps(o['plugins_first_difference'])}\n",
        encoding="utf-8")
    with open(out / "manifest.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["path", "size", "sha256", "mtime"])
        for p, m in st["manifest"].items():
            w.writerow([p, m["size"], m["sha256"], m["mtime"]])
    (out / "ini_keys.txt").write_text("".join(
        f"{r['profile']:8} {r['key']:34} {r['value']!r:8} expected {r['expected']!r:6} "
        f"{'ok' if r['ok'] else 'DIFFERS'}   {r['file']}\n" for r in st["ini_keys"]), encoding="utf-8")
    (out / "list_touched.txt").write_text(
        f"Files under mods\\ outside the '{MU}' folders written after {st.get('since', SINCE)}: "
        f"{len(st['list_touched'])}\n" + "".join(f"  {r['mtime']}  {r['size']:>10}  {r['path']}\n"
                                                    for r in st["list_touched"]), encoding="utf-8")
    (out / "original_vs_backup.txt").write_text("".join(
        f"{r['file']}: {r['result']}\n" + "".join(f"    + {x}\n" for x in r.get("added", []))
        + "".join(f"    - {x}\n" for x in r.get("removed", [])) for r in st["original_vs_backup"]), encoding="utf-8")
    summary = [f"final_freeze make, {dt.datetime.now():%Y-%m-%d %H:%M:%S}, {st['mo2']}",
               "counts: " + ", ".join(f"{k} {v}" for k, v in c.items()),
               f"manifest: {len(st['manifest'])} files; list files touched after the install: {len(st['list_touched'])}",
               f"shared order: mods {o['mods_same_order']}, plugins {o['plugins_same_order']}",
               f"needs-on vs copy: modlist.txt {len(nq['modlist_lines'])} lines differ: "
               + ", ".join(f"{r['line']} {r['copy'] or '(no line in the copy)'} -> {r['needs_on']}"
                           for r in nq["modlist_lines"])
               + "".join(f"; not counted: {r['profile']} line {r['line']} {r['text']}" for r in nq.get("modern_lines", []))
               + f"; plugins: the copy's plus {len(AM_PLUGINS)} ({', '.join(AM_PLUGINS)}) in "
               + (", ".join(r["file"] for r in nq["files"] if r["result"] == PLUS_AM) or "no file")
               + f"; {others}",
               "not as expected:" if bad else "everything as expected"] + [f"  {b}" for b in bad]
    (out / "summary.txt").write_text("\n".join(summary) + "\n", encoding="utf-8")
    (out / "freeze.json").write_text(json.dumps(st, indent=1), encoding="utf-8")
    print("\n".join(summary))
    return bad


def diff(old: dict, new: dict) -> tuple[list[str], list[str]]:
    """(differences, notes)."""
    d, notes = [], []
    for k in ("counts", "mods_only_copy", "mods_only_original", "plugins_only_copy", "plugins_only_original", "order"):
        if old[k] != new[k]:
            d.append(f"{k}: was {json.dumps(old[k])}, now {json.dumps(new[k])}")
    if old.get("needs_on_vs_copy") != new["needs_on_vs_copy"]:
        d.append(f"needs_on_vs_copy: was {json.dumps(old.get('needs_on_vs_copy'))}, "
                 f"now {json.dumps(new['needs_on_vs_copy'])}")
    om, nm = old["manifest"], new["manifest"]
    for p in sorted(set(om) | set(nm), key=str.lower):
        meta = Path(p).name.lower() == "meta.ini"
        if p not in nm or p not in om:
            (notes if meta else d).append(f"{'gone' if p not in nm else 'new'}: {p}")
        elif om[p]["sha256"] != nm[p]["sha256"] or om[p]["size"] != nm[p]["size"]:
            (notes if meta else d).append(f"changed: {p} (sha256 {om[p]['sha256'][:16]} -> {nm[p]['sha256'][:16]}, "
                                          f"size {om[p]['size']} -> {nm[p]['size']}, written {nm[p]['mtime']})")
        elif om[p]["mtime"] != nm[p]["mtime"]:
            notes.append(f"same bytes, new write time {nm[p]['mtime']}: {p}")
    # rows are matched by profile, file and key: the three script mods' INIs share the key names Main.bEnable and
    # Main.bDebug (a match by profile and key alone compared each with the last one, MUFlashlight.ini)
    ok_ = {(r["profile"], r.get("rel"), r["key"]): r for r in old["ini_keys"]}
    for r in new["ini_keys"]:
        o = ok_.get((r["profile"], r["rel"], r["key"]))
        if o is None or o["value"] != r["value"] or o["file"] != r["file"]:
            d.append(f"key {r['profile']} {r['key']}: was {o and o['value']!r} in {o and o['file']}, "
                     f"now {r['value']!r} in {r['file']}")
    # The game rewrites some of the list's INIs at each start (Stewie's Tweaks, the HUD Editor, ...: 25 files
    # written at 15:28 to 15:31 on 2026-12-07, a start of the copy). A file already written after the install at the
    # freeze that changes again is the game's own write: a note with its changed lines. A list file written for the
    # first time since the freeze is a difference.
    ot = {r["path"]: r for r in old["list_touched"]}
    for r in new["list_touched"]:
        o = ot.get(r["path"])
        meta = Path(r["path"]).name.lower() == "meta.ini"
        if o is None:
            (notes if meta else d).append(f"list file written since the freeze: {r['path']} ({r['mtime']})")
        elif o["sha256"] != r["sha256"]:
            lines = ""
            if "text" in o and "text" in r:
                ol, nl = o["text"].splitlines(), r["text"].splitlines()
                lines = "; lines gone: " + " | ".join(x for x in ol if x not in nl)[:600] + \
                        "; lines new: " + " | ".join(x for x in nl if x not in ol)[:600]
            notes.append(f"list file the game rewrites, new bytes: {r['path']} ({r['mtime']}){lines}")
        elif o["mtime"] != r["mtime"]:
            notes.append(f"list file the game rewrites, same bytes: {r['path']} ({r['mtime']})")
    # A file written after the install at the freeze that now has an older write time (put back from the list's
    # archive, 2026-12-13) or is gone left the list without a line before: a difference.
    nt = {r["path"] for r in new["list_touched"]}
    for p, o in ot.items():
        if p not in nt:
            gone = not Path(p).exists()
            d.append(f"list file {'gone' if gone else 'no longer written since the install'}: {p} "
                     f"(was {o['mtime']}, sha256 {o['sha256'][:16]})")
    ob = {r["file"]: r for r in old["original_vs_backup"]}
    for r in new["original_vs_backup"]:
        o = ob.get(r["file"])
        if o is None or o["result"] != r["result"] or o.get("sha256") != r.get("sha256"):
            d.append(f"original profile {r['file']}: was {o and o['result']}, now {r['result']}")
    for f in set(ob) - {r["file"] for r in new["original_vs_backup"]}:
        d.append(f"original profile {f}: gone")
    return d, notes


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("cmd", choices=("make", "verify"))
    p.add_argument("--mo2", type=Path, required=True)
    p.add_argument("--out", type=Path)
    p.add_argument("--against", type=Path)
    p.add_argument("--copy", default=COPY)
    p.add_argument("--original", default=ORIGINAL)
    p.add_argument("--needs-on", dest="needs_on", default=NEEDS_ON)
    p.add_argument("--backup", type=Path, default=BACKUP)
    p.add_argument("--reshade", type=Path, default=RESHADE)
    p.add_argument("--since", default=SINCE)
    a = p.parse_args()
    st = state(a)
    st["since"] = a.since
    if a.cmd == "make":
        if not a.out:
            raise SystemExit("make needs --out")
        return 1 if write(a.out, st) else 0
    if not a.against:
        raise SystemExit("verify needs --against")
    old = json.loads((a.against / "freeze.json").read_text(encoding="utf-8"))
    d, notes = diff(old, st)
    for n in notes:
        print(f"note: {n}")
    if not d:
        print("frozen set unchanged")
        return 0
    for x in d:
        print(f"DIFFERENCE: {x}")
    print(f"{len(d)} difference(s) from the freeze in {a.against}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
