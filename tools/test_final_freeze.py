r"""Stub test of tools/final_freeze.py on a small made-up MO2 instance in a temporary folder (no real file touched).

    python tools/test_final_freeze.py [--keep]

Checks: make's counts (2 mods only in the copy, 1 only in the original, separators left out, 1 and 1 plugins), the
shared order, a key read from the winning file (overwrite above a mod), the MO2-added disabled MU line in the
original's modlist.txt counted as equal; verify right after make prints "frozen set unchanged"; one byte changed in a
manifest file is named; a list INI the game rewrote is a note; a new list file and a moved shared plugin are
differences. The needs-on profile (decision 16): the copy with two modlist.txt lines the other way round passes,
its bDrainH2O reads 1 where the copy's reads 0, its files are in the manifest, a third line or another file that
differs gives "needs-on differs:", and verify names a change of it. Since docs/final-pass-needs-on.md (N-A item 1):
the 14 lines (decision 16's two, the Ranger helmet lights, 11 Another Millenia mods) pass; plugins.txt and
loadorder.txt equal to the copy's plus the four Another Millenia lines pass, and a missing one of them is named; lockedorder.txt and *.bak-* files of the needs-on profile give no line; the four winning plugin files
are in the manifest; the needs-on profile reads the copy's keys, the heap 800 among them. Since Part N-C2: the
needs-on file's new line 2, "+[NoDelete] MU Millenia Shop Fix" (a mod the copy's file does not name), is the 15th
line and its row carries no copy line; the lines after it are still compared with the copy's; the winning
mil-Shop.esp in the manifest is the MU mod's file; without the line, "needs-on differs: ... has no line" is printed.
Since docs/modern-mode-repair.md (Part M-A item 3): files written now in "[NoDelete] Modern Repair" and "[NoDelete]
Modern Output" are not list files (verify stays unchanged); their disabled lines in the needs-on modlist.txt (as MO2
writes them) give no "needs-on differs:" line and are named "not counted"; in the original's modlist.txt they are
named beside the MU lines; an enabled Modern line in the needs-on file is still a fault.
Since docs/modern-into-needs-on.md (Part 1 item 3): MO2's disabled line of "[NoDelete] MU Modern Settings" is named
and not counted. Since its Part 3 item 3: the lines of steps t1, t3 and t4 (21 mods the other way round, and the
enabled line of MU Modern Settings, which the copy's file does not name) pass with the 15; without the MU Modern
Settings line, or with a step's line as in the copy, "has no line" is printed; t1's two plugins in place of the
copy's two pass, and the copy's plugin left in place or a t1 plugin on another index is named; MU Modern Settings'
files are in the manifest.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
TOOL = HERE / "final_freeze.py"
C, O = "[NoDelete] MU Hardcore Performance", "FNV Wild Card - Hardcore - Performance Mode"
Q = "[NoDelete] MU Hardcore Performance Needs On"
NO, SW = "[NoDelete] MU Needs Off", "[H] Sleep Wait Hardcore Needs"
sys.path.insert(0, str(HERE))
import final_freeze as ff  # noqa: E402
AM_FILES = {"mil.esp": "[Classic] Update 2.6d", "mil_Add-On.esp": "[Classic] Update 2.1e",
            "mil-Shop.esp": "[Classic] [O] [DUST] Another Millenia Shop Add-on NV",
            "Another Millenia+Addon Compat.esp": "[Classic] [DUST] [O] Another Millenia Addon Renamed"}
# Part 3 of docs/modern-into-needs-on.md: the mods steps t1, t3 and t4 switch, and t1's two plugins
STEP_ON = [m for s in ff.PART3_STEPS for m in ff.TRIAL_STEPS[s].get("on", [])]
STEP_OFF = [m for s in ff.PART3_STEPS for m in ff.TRIAL_STEPS[s].get("off", [])]
(HUD, OX), (VUIP, MUX) = ff.STEP_PLUGINS
MS = ff.MODERN_SETTINGS
NL = len(ff.NEEDS_ON_LINES)   # 15 + 21 + 1


def w(p: Path, text: str):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def build(d: Path):
    mo2 = d / "inst"
    w(mo2 / "ModOrganizer.ini", "[General]\n")
    for name in ("A", "B", "Shared_separator", "[NoDelete] MU One", "[NoDelete] MU Two", "OrigOnly", "List INI", NO, SW):
        w(mo2 / "mods" / name / "meta.ini", "[General]\n")
    w(mo2 / "mods" / "[NoDelete] MU One" / "one.esp", "one")
    w(mo2 / "mods" / NO / "Config" / "EnhancedMovement.ini", "[Sprint]\nbDrainH2O=0\n")
    w(mo2 / "mods" / "List INI" / "Config" / "EnhancedMovement.ini", "[Sprint]\nbDrainH2O=1\n")
    w(mo2 / "mods" / SW / "Menus" / "sw.xml", "<x/>")
    for n in ff.AM_MODS + [ff.RANGER_LIGHTS]:
        w(mo2 / "mods" / n / "meta.ini", "[General]\n")
    for f, m in AM_FILES.items():
        w(mo2 / "mods" / m / f, f)
    w(mo2 / "mods" / ff.SHOP_FIX / "mil-Shop.esp", "repaired")   # wins over the list's file in the needs-on profile
    w(mo2 / "mods" / "[NoDelete] MU Two" / "NVSE" / "nvse_config.ini", "[Memory]\nDefaultHeapInitialAllocMB = 800\n")
    w(mo2 / "mods" / "B" / "NVSE" / "nvse_config.ini", "[Memory]\nDefaultHeapInitialAllocMB = 400\n")
    w(mo2 / "mods" / "List INI" / "x.ini", "[A]\nk = 1\n")
    w(mo2 / "overwrite" / "Root" / "FalloutNV.exe", "exe")
    nvc = mo2 / "overwrite" / "NVSE" / "Plugins" / "NVCombat.ini"
    w(nvc, "[Debug]\nbLog = 0 ; comment\n[Probe]\nsForm =\n[Fix]\nbSet3DGuard = 1\niSet3DGuardLog = 32\n")
    cp, op = mo2 / "profiles" / C, mo2 / "profiles" / O
    hdr = "# This file was automatically generated by Mod Organizer.\n"
    w(mo2 / "mods" / MS / "Config" / "ms.ini", "[A]\nk = 1\n")
    off_on = "".join(f"+{m}\n" for m in STEP_OFF)   # on in the copy and the original, off in needs-on
    w(cp / "modlist.txt", hdr + f"+{NO}\n-{ff.RANGER_LIGHTS}\n+[NoDelete] MU One\n+[NoDelete] MU Two\n"
      f"+Shared_separator\n-{SW}\n+List INI\n" + "".join(f"-{m}\n" for m in ff.AM_MODS) + "+A\n+B\n-OrigOnly\n"
      + "".join(f"-{m}\n" for m in STEP_ON) + off_on)
    w(op / "modlist.txt", hdr + f"-{NO}\n-[NoDelete] MU One\n-[NoDelete] MU Two\n+OrigOnly\n+Shared_separator\n"
      f"+{SW}\n+List INI\n+A\n+B\n" + off_on)
    w(cp / "plugins.txt", hdr + f"FalloutNV.esm\nShared.esp\n{HUD}\nOther.esp\none.esp\n{VUIP}\n")
    w(op / "plugins.txt", hdr + f"FalloutNV.esm\nShared.esp\n{HUD}\nOther.esp\norig.esp\n{VUIP}\n")
    w(cp / "loadorder.txt", f"x\n{HUD}\n{VUIP}\n")
    w(cp / "lockedorder.txt", hdr + "one.esp|3\n")
    w(cp / "settings.ini", "[General]\n")
    w(cp / "saves" / "s.fos", "save")
    w(op / "loadorder.txt", "x\n")
    qp = mo2 / "profiles" / Q
    shutil.copytree(cp, qp, ignore=shutil.ignore_patterns("saves"))
    w(qp / "saves" / "q.fos", "save")
    w(cp / "modlist.txt.bak-20261204-x", "old")   # not copied into the new profile, not counted
    ml = (cp / "modlist.txt").read_text(encoding="utf-8").replace(f"+{NO}\n", f"-{NO}\n").replace(f"-{SW}\n", f"+{SW}\n")
    for n in ff.AM_MODS + [ff.RANGER_LIGHTS]:
        ml = ml.replace(f"-{n}\n", f"+{n}\n")
    flip = {f"-{m}": f"+{m}" for m in STEP_ON} | {f"+{m}": f"-{m}" for m in STEP_OFF}   # steps t1, t3, t4
    ml = "".join(flip.get(ln, ln) + "\n" for ln in ml.splitlines()) + f"+{MS}\n"
    w(qp / "modlist.txt", ml.replace(hdr, hdr + f"+{ff.SHOP_FIX}\n"))   # Part N-C2's new line 2
    w(qp / "plugins.txt", hdr + f"FalloutNV.esm\nShared.esp\nmil.esp\nmil_Add-On.esp\n{OX}\nmil-Shop.esp\nOther.esp\n"
      f"one.esp\n{MUX}\nAnother Millenia+Addon Compat.esp\n")    # this game's plugins.txt has no '*': listed is active
    w(qp / "loadorder.txt", f"x\n{OX}\nmil.esp\nmil_Add-On.esp\nmil-Shop.esp\n{MUX}\nAnother Millenia+Addon Compat.esp\n")
    w(qp / "lockedorder.txt", hdr + "one.esp|7\n")       # its numbers move with the four plugins: not compared
    w(qp / "modlist.txt.bak-20261212-x", "old")       # a backup in the needs-on profile: not counted
    back = d / "backup" / "profiles" / O
    w(back / "modlist.txt", hdr + f"+OrigOnly\n+Shared_separator\n+{SW}\n+List INI\n+A\n+B\n" + off_on)
    shutil.copy(op / "plugins.txt", back / "plugins.txt")
    shutil.copy(op / "loadorder.txt", back / "loadorder.txt")
    w(d / "ReShade32.dll", "dll")
    old = time.time() - 30 * 86400
    for root, _, names in os.walk(mo2 / "mods"):
        for n in names:
            os.utime(Path(root) / n, (old, old))
    return mo2


def run(args: list[str]) -> tuple[int, str]:
    r = subprocess.run([sys.executable, str(TOOL)] + args, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    d = Path(tempfile.mkdtemp(prefix="final_freeze_stub_"))
    fails = []

    def check(cond, text):
        print(("PASS " if cond else "FAIL ") + text, flush=True)
        if not cond:
            fails.append(text)

    try:
        mo2 = build(d)
        since = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time() - 86400))
        common = ["--mo2", str(mo2), "--backup", str(d / "backup"), "--reshade", str(d / "ReShade32.dll"),
                  "--since", since]
        w(mo2 / "mods" / "List INI" / "x.ini", "[A]\nk = 1\n")   # written now: a list file the game rewrote
        out = d / "freeze"
        rc, txt = run(["make", "--out", str(out)] + common)
        print(txt)
        check("mods_only_copy 3" in txt and "mods_only_original 2" in txt, "mods only in each (separator left out)")
        check(NL == 37 and f"needs-on vs copy: modlist.txt {NL} lines differ: 2 +{NO} -> -{NO}, 3 -{ff.RANGER_LIGHTS} -> "
              f"+{ff.RANGER_LIGHTS}," in txt and f"7 -{SW} -> +{SW}," in txt and "in loadorder.txt, plugins.txt;" in txt
              and f", 2 (no line in the copy) -> +{ff.SHOP_FIX}, " in txt and f"(no line in the copy) -> +{MS};" in txt
              and f"-{STEP_ON[0]} -> +{STEP_ON[0]}," in txt and f"+{STEP_OFF[-1]} -> -{STEP_OFF[-1]}," in txt
              and "other files 1 equal, 2 the copy's with the Another Millenia and t1 plugins, 0 not, 1 not compared"
              in txt and "needs-on differs" not in txt,
              "needs-on profile with the 15 lines, the steps' 22, the 4 plugins and t1's 2 passes (.bak- files and "
              "lockedorder.txt skipped)")
        nq = (out / "needs_on_vs_copy.txt").read_text(encoding="utf-8")
        check("bak-" not in nq and f"plugins.txt: {ff.PLUS_AM}" in nq and "lockedorder.txt: hashed, not compared" in nq,
              f"needs_on_vs_copy.txt: {nq!r}")
        check("plugins_only_copy 1" in txt and "plugins_only_original 1" in txt, "plugins only in each")
        check("shared order: mods True, plugins True" in txt, "shared order equal")
        keys = (out / "ini_keys.txt").read_text(encoding="utf-8")
        check("copy     Debug.bLog" in keys and "'0'" in keys and "Probe.sForm" in keys and
              "overwrite" in keys.split("Debug.bLog", 1)[1].splitlines()[0], "key read from overwrite, comment cut")
        heap = [ln for ln in keys.splitlines() if "DefaultHeap" in ln]
        check(len(heap) == 3 and all(" ok " in ln for ln in heap) and "MU Two" in heap[0]
              and "mods\\B\\" in heap[1] and heap[2].startswith("needs_on") and "MU Two" in heap[2],
              f"heap 800 in the copy and the needs-on profile, 400 in the original: {heap}")
        n_copy = sum(ln.startswith("copy ") for ln in keys.splitlines())
        n_q = sum(ln.startswith("needs_on ") for ln in keys.splitlines())
        check(n_q == n_copy, f"the needs-on profile reads the copy's keys ({n_q} rows, the copy {n_copy})")
        drain = [ln for ln in keys.splitlines() if "bDrainH2O" in ln]
        check(len(drain) == 2 and all(" ok " in ln for ln in drain) and NO in drain[0] and "List INI" in drain[1],
              f"bDrainH2O 0 from MU Needs Off in the copy, 1 from the list in the needs-on profile: {drain}")
        ob = (out / "original_vs_backup.txt").read_text(encoding="utf-8")
        check("modlist.txt: equal but 3 disabled MU lines MO2 added" in ob, "MO2's added MU lines count as equal")
        lt = (out / "list_touched.txt").read_text(encoding="utf-8")
        check("x.ini" in lt and "meta.ini" not in lt, "list file written after --since is listed")
        man = (out / "manifest.csv").read_text(encoding="utf-8")
        check("one.esp" in man and "s.fos" not in man and "FalloutNV.exe" in man and "ReShade32.dll" in man
              and "OrigOnly" not in man, "manifest: copy-only mods, profile without saves, exe, ReShade")
        check(str(mo2 / "profiles" / Q / "modlist.txt") in man and "q.fos" not in man and "sw.xml" in man
              and str(mo2 / "mods" / MS / "Config" / "ms.ini") in man,
              "manifest: the needs-on profile without saves, the wait menu mod, MU Modern Settings")
        won = {f: (ff.SHOP_FIX if f == "mil-Shop.esp" else m) for f, m in AM_FILES.items()}
        check(all(str(mo2 / "mods" / m / f) in man for f, m in won.items())
              and str(mo2 / "mods" / AM_FILES["mil-Shop.esp"] / "mil-Shop.esp") not in man,
              "manifest: the four winning Another Millenia plugin files, mil-Shop.esp the MU mod's")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 0 and "frozen set unchanged" in txt, f"verify right after make: {txt.strip()[-80:]}")
        # Part M-A item 3: the two Modern mods are not list files
        for mm in ff.MODERN_MODS:
            w(mo2 / "mods" / mm / "NVSE" / "Plugins" / "s.ini", "[S]\nk=1\n")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 0 and "frozen set unchanged" in txt and "Modern" not in txt,
              f"files in the Modern mods are not list files: {txt.strip()[-80:]}")
        # the game rewrites the list INI: a note
        w(mo2 / "mods" / "List INI" / "x.ini", "[A]\nk = 2\n")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 0 and "game rewrites, new bytes" in txt and "k = 2" in txt, "rewritten list INI is a note")
        # one byte of a manifest file
        f = mo2 / "mods" / "[NoDelete] MU One" / "one.esp"
        f.write_bytes(b"onf")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "changed: " + str(f) in txt, "one byte changed: the file is named")
        f.write_bytes(b"one")
        # a new list file
        w(mo2 / "mods" / "A" / "new.ini", "x")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "list file written since the freeze" in txt and "new.ini" in txt, "new list file named")
        (mo2 / "mods" / "A" / "new.ini").unlink()
        # a touched list file put back with an old write time (the list's archive): a difference
        xi = mo2 / "mods" / "List INI" / "x.ini"
        keep_x, st_x = xi.read_bytes(), xi.stat()
        w(xi, "[A]\nk = 0\n")
        old_t = time.time() - 30 * 86400
        os.utime(xi, (old_t, old_t))
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "list file no longer written since the install" in txt and "x.ini" in txt,
              "a touched list file put back with an old time is named")
        xi.unlink()
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "list file gone" in txt and "x.ini" in txt, "a touched list file deleted is named")
        xi.write_bytes(keep_x)
        os.utime(xi, (st_x.st_atime, st_x.st_mtime))
        # the needs-on profile: a third modlist line, then another file that differs
        qm = mo2 / "profiles" / Q / "modlist.txt"
        keep = qm.read_text(encoding="utf-8")
        w(qm, keep.replace("+A\n", "-A\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_q1")] + common)
        check(rc == 1 and "needs-on differs: modlist.txt line" in txt and "'+A'" in txt, "a third line is named")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "DIFFERENCE: needs_on_vs_copy" in txt and "DIFFERENCE: changed: " + str(qm) in txt,
              "verify names the needs-on profile's change")
        w(qm, keep.replace(f"+{ff.SHOP_FIX}\n", ""))
        rc, txt = run(["make", "--out", str(d / "freeze_q5")] + common)
        check(rc == 1 and f"needs-on differs: modlist.txt has no line None -> '+{ff.SHOP_FIX}'" in txt
              and "needs-on differs: modlist.txt line" not in txt, "without the shop fix's line: only that is named")
        w(qm, keep)
        qpl = mo2 / "profiles" / Q / "plugins.txt"
        keep_pl = qpl.read_text(encoding="utf-8")
        w(qpl, keep_pl + "extra.esp\n")
        rc, txt = run(["make", "--out", str(d / "freeze_q2")] + common)
        check(rc == 1 and "needs-on differs: plugins.txt: differs" in txt, "another file of the needs-on profile")
        w(qpl, keep_pl.replace("mil-Shop.esp\n", ""))
        rc, txt = run(["make", "--out", str(d / "freeze_q4")] + common)
        check(rc == 1 and "needs-on differs: plugins.txt: differs: Another Millenia lines missing: mil-Shop.esp" in txt,
              "a missing Another Millenia plugin is named")
        w(qpl, keep_pl.replace(f"{OX}\n", f"{HUD}\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_q7")] + common)
        check(rc == 1 and f"needs-on differs: plugins.txt: differs: plugin lines of step t1 missing: {OX}" in txt
              and "beyond the Another Millenia lines" not in txt, "the copy's plugin left in t1's place is named")
        w(qpl, keep_pl.replace(f"{MUX}\n", "").replace("Other.esp\n", f"Other.esp\n{MUX}\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_q8")] + common)
        check(rc == 1 and "needs-on differs: plugins.txt: differs: beyond the Another Millenia lines" in txt,
              "a t1 plugin on another index is named")
        w(qpl, keep_pl)
        ql = mo2 / "profiles" / Q / "loadorder.txt"
        keep_lo = ql.read_text(encoding="utf-8")
        w(ql, "y\n" + keep_lo)
        rc, txt = run(["make", "--out", str(d / "freeze_q6")] + common)
        check(rc == 1 and "needs-on differs: loadorder.txt: differs: beyond the Another Millenia lines" in txt,
              "another line in loadorder.txt is named")
        w(ql, keep_lo)
        w(mo2 / "profiles" / Q / "archives.txt", "Fallout - Misc.bsa\n")   # MO2 writes it at a profile selection
        rc, txt = run(["make", "--out", str(d / "freeze_q3")] + common)
        check("needs-on differs" not in txt, "put back, and archives.txt not compared: no needs-on line")
        # Part M-A item 3: MO2 writes the Modern mods' disabled lines into the needs-on and the original's modlist.txt
        hdr = "# This file was automatically generated by Mod Organizer.\n"
        keep_q = qm.read_text(encoding="utf-8")
        om = mo2 / "profiles" / O / "modlist.txt"
        keep_o = om.read_text(encoding="utf-8")
        off = "".join(x + "\n" for x in ff.MODERN_OFF)
        w(qm, keep_q.replace(hdr, hdr + off))
        w(om, keep_o.replace(hdr, hdr + off))
        rc, txt = run(["make", "--out", str(d / "freeze_m1")] + common)
        check("needs-on differs" not in txt and f"{NL} lines differ" in txt
              and "not counted: needs_on line 2 -[NoDelete] Modern Repair" in txt
              and "not counted: needs_on line 3 -[NoDelete] Modern Output" in txt,
              f"the disabled Modern lines are named, not counted: {txt.strip()[-400:]}")
        ob = (d / "freeze_m1" / "original_vs_backup.txt").read_text(encoding="utf-8")
        check("modlist.txt: equal but 3 disabled MU lines MO2 added, and '-[NoDelete] Modern Repair', and "
              "'-[NoDelete] Modern Output'" in ob, f"original: the Modern lines named beside the MU lines: {ob!r}")
        rc, txt = run(["verify", "--against", str(d / "freeze_m1")] + common)
        check(rc == 0 and "frozen set unchanged" in txt, "verify against the new freeze: unchanged")
        # docs/modern-into-needs-on.md, Part 1 item 3: MO2's disabled line of "[NoDelete] MU Modern Settings" (since
        # Part 3 it is enabled in needs-on, so MO2 may write the disabled one only into the copy's file)
        cm = mo2 / "profiles" / C / "modlist.txt"
        keep_c = cm.read_text(encoding="utf-8")
        w(cm, keep_c.replace(hdr, hdr + "-" + MS + "\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_m3")] + common)
        check("needs-on differs" not in txt and f"{NL} lines differ" in txt
              and f"not counted: copy line 2 -{MS}" in txt,
              f"the copy's disabled MU Modern Settings line is named, not counted: {txt.strip()[-300:]}")
        # 2026-12-20: MO2 wrote the shop fix's disabled line into the copy's file too
        w(cm, keep_c.replace(hdr, hdr + "-" + ff.SHOP_FIX + "\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_m6")] + common)
        check("needs-on differs" not in txt and f"{NL} lines differ" in txt
              and f"not counted: copy line 2 -{ff.SHOP_FIX}" in txt
              and f"(no line in the copy) -> +{ff.SHOP_FIX}" in txt,
              f"the copy's disabled shop fix line is named, not counted: {txt.strip()[-300:]}")
        w(cm, keep_c)
        # Part 3 item 3: without the enabled line, or with a step's line as in the copy
        w(qm, keep_q.replace(f"+{MS}\n", ""))
        rc, txt = run(["make", "--out", str(d / "freeze_m4")] + common)
        check(rc == 1 and f"needs-on differs: modlist.txt has no line None -> '+{MS}'" in txt
              and "needs-on differs: modlist.txt line" not in txt,
              "without the MU Modern Settings line: only that is named")
        w(qm, keep_q.replace(f"-{STEP_OFF[0]}\n", f"+{STEP_OFF[0]}\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_m5")] + common)
        check(rc == 1 and f"needs-on differs: modlist.txt has no line '+{STEP_OFF[0]}' -> '-{STEP_OFF[0]}'" in txt
              and "needs-on differs: modlist.txt line" not in txt, "a step's line as in the copy is named")
        w(qm, keep_q.replace(hdr, hdr + "+[NoDelete] Modern Repair\n"))
        rc, txt = run(["make", "--out", str(d / "freeze_m2")] + common)
        check(rc == 1 and "needs-on differs: modlist.txt line 2: None in the copy, '+[NoDelete] Modern Repair'" in txt,
              "an enabled Modern line in the needs-on file is a fault")
        w(qm, keep_q)
        w(om, keep_o)
        # a shared plugin moved
        w(mo2 / "profiles" / C / "plugins.txt", "FalloutNV.esm\nOther.esp\nShared.esp\none.esp\n")
        rc, txt = run(["verify", "--against", str(out)] + common)
        check(rc == 1 and "order" in txt, "moved shared plugin is a difference")
    finally:
        if a.keep:
            print(f"kept {d}")
        else:
            shutil.rmtree(d, ignore_errors=True)
    print(f"\n{'ALL PASSED' if not fails else f'{len(fails)} FAILED'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
