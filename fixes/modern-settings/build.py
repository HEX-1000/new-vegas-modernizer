r"""The settings of Modern's mods in needs-on: the mod "[NoDelete] MU Modern Settings" (docs/modern-into-needs-on.md,
decision D4, Part 1 item 2).

The mod stands directly above "[NoDelete] MU Settings" and is on only where M.U.X. is (step t1 of
tools/trial_profile.py). "[NoDelete] MU Settings" is not changed. Each file below is built from the file that wins
it in needs-on (read 2026-12-13; its size and SHA-256 are fixed here, and another file stops the build) or written
new, and only the named keys change; line ends and every other byte are kept.

  step t1  Config\OX Toolkit\Mod Configuration\MUX.ini   the winning file's bytes (FNV Wild Card Hardcore INI Tweaks),
                                                         so that M.U.X.'s settings menu writes here, not into the
                                                         list's mod
           NVSE\Plugins\Tweaks\INIs\MU_MUX.ini           new: [Tweaks] bArmorConditionLabel = 0 (Modern's value)
           Config\ccc_prefs.ini                          the winning file with AntiOverlap=1 (Modern's value); the
                                                         result must be the bytes of Modern Mode Hardcore INI Tweaks'
                                                         file
  step t2  Config\JustMods.ini                           "[NoDelete] MU Settings"' file with [JDC] JDCLengthMin,
                                                         JDCLengthMax, JDCWidth from --jdc (D5's ranges: width 4 to 8,
                                                         minimum 8 to 16, maximum 24 to 72)
  step t3  Config\Scope Aim Tweaks.ini                   the winning file (Wild Card Base INI Tweaks) with
                                                         bRadialBlur=0, bFadeInFromBlack=0
  step t5  Config\EFOV_Config.ini                        the winning file (Wild Card Base INI Tweaks) with
                                                         Viewmodel=80, Pipboy=47, ISAdjust=0 ([FOV]) and
                                                         Notifications=1 ([ScopeSwitching])
  (step t4 has no file)
  step probe NVSE\plugins\scripts\gr_MUProbe.txt and     the probe of D17 (docs/modern-into-needs-on.md, Part 1b):
             gl_MUProbe.txt, NVSE\user_defined_          two keys that read and lift a lock of the player. The
             functions\MUProbe\*.txt                     files are this folder's probe\ tree (PROBE_FILES), with
                                                         CRLF line ends. probe goes with t1 (start A3) or alone
                                                         (start R, step x of tools/trial_profile.py)

Usage:
  python build.py --steps t1[,t2,t3,t5][,probe] [--jdc <min> <max> <width>]   build and install
  python build.py --steps probe                                               the probe alone (start R)
  python build.py --steps ... [--jdc ...] --check                             build and print; write nothing
  python build.py --steps ... [--jdc ...] --status                            compare the installed mod with a build
Install writes the build's files into the mod folder and deletes every other file there but meta.ini at its top
(MO2's own), with the folders left empty. It writes nothing while MO2 or the game runs.
Exit code: 0 done (status: equal), 1 status: differs, 2 stopped, nothing written.
"""
import argparse
import hashlib
import os
import re
import subprocess
import sys

ROOT = r"C:\Modlists\FNV Wild Card"
MOD = "[NoDelete] MU Modern Settings"
DST = os.path.join(ROOT, "mods", MOD)
PROBE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "probe")
# the probe's files, inside the mod and inside PROBE_DIR; check them with check_probe.py after a change
PROBE_FILES = (r"NVSE\plugins\scripts\gr_MUProbe.txt",
               r"NVSE\plugins\scripts\gl_MUProbe.txt",
               r"NVSE\user_defined_functions\MUProbe\key_read.txt",
               r"NVSE\user_defined_functions\MUProbe\key_lift.txt",
               r"NVSE\user_defined_functions\MUProbe\part_ctl.txt",
               r"NVSE\user_defined_functions\MUProbe\part_input.txt",
               r"NVSE\user_defined_functions\MUProbe\part_actor.txt",
               r"NVSE\user_defined_functions\MUProbe\part_aux.txt",
               r"NVSE\user_defined_functions\MUProbe\part_ui.txt")

# the winning file of each path in "[NoDelete] MU Hardcore Performance Needs On", read 2026-12-13
SOURCES = {
    "mux": (r"mods\FNV Wild Card Hardcore INI Tweaks\Config\OX Toolkit\Mod Configuration\MUX.ini", 20623,
            "61877F914A99CDA8F7B0847D36909CB78C20D53EEAA9C29B62CEE957DA44A359"),
    "ccc": (r"mods\FNV Wild Card Hardcore INI Tweaks\Config\ccc_prefs.ini", 485,
            "07ED8123E191811A12A9FF8D207EA364BAB4451E2D875BA75DCF8F972B8A1516"),
    "jm": (r"mods\[NoDelete] MU Settings\Config\JustMods.ini", 3646,
           "8F488171F6CE60460AB1027E9154AA79A8754EEA1E3C38DA29DF9FED2DDECB05"),
    "sat": (r"mods\Wild Card Base INI Tweaks\Config\Scope Aim Tweaks.ini", 122,
            "B125BCBAD91D8A6635CDA76DA38E19AC8B684F1D91D63F8DE8BA5D061190E89A"),
    "efov": (r"mods\Wild Card Base INI Tweaks\Config\EFOV_Config.ini", 2460,
             "BB4A8848C5ECC4797ADB8AA659FC4D0BAB59D2E2662649BE886057362AAFA363"),
}
# Modern Mode Hardcore INI Tweaks\Config\ccc_prefs.ini: the t1 build of ccc_prefs.ini must be these bytes
CCC_MODERN_SHA256 = "FC8244827F91DC7EE369A0F938B5F53C7C2731673E36218613A8B60EC18397A4"

P_MUX = r"Config\OX Toolkit\Mod Configuration\MUX.ini"
P_STEWIE = r"NVSE\Plugins\Tweaks\INIs\MU_MUX.ini"
P_CCC = r"Config\ccc_prefs.ini"
P_JM = r"Config\JustMods.ini"
P_SAT = r"Config\Scope Aim Tweaks.ini"
P_EFOV = r"Config\EFOV_Config.ini"

STEWIE_TEXT = (
    "; MU (2026-12-13, docs/modern-into-needs-on.md, decision D4): M.U.X. holds the HUD and draws the weapon block\r\n"
    "; itself, so Stewie's armor condition label is off, as Modern Mode has it (Modern Mode Hardcore INI Tweaks,\r\n"
    "; nvse_stewie_tweaks.ini: bArmorConditionLabel = 0; the list's Wild Card file has 1).\r\n"
    "; Built by fixes/modern-settings/build.py; not edited by hand.\r\n"
    "\r\n"
    "\r\n"
    "[Tweaks]\r\n"
    "bArmorConditionLabel = 0\r\n")

STEPS = ("t1", "t2", "t3", "t4", "t5", "probe")
JDC_RANGE = {"min": (8, 16), "max": (24, 72), "width": (4, 8)}       # D5
PROCESSES = ("ModOrganizer.exe", "FalloutNV.exe", "nvse_loader.exe")


class Fail(Exception):
    pass


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest().upper()


# ---- key edits

def set_key(raw: bytes, section: str, key: str, value: str) -> bytes:
    """raw with the one line `key=...` of [section] set to value. The spacing around '=', the line end and every other
    byte are kept. Raises Fail when the section or the key is not there exactly once."""
    lines = raw.split(b"\n")
    secs = [i for i, ln in enumerate(lines) if ln.strip().lower() == f"[{section}]".lower().encode()]
    if len(secs) != 1:
        raise Fail(f"[{section}] stands {len(secs)} times, expected once")
    end = next((i for i in range(secs[0] + 1, len(lines)) if lines[i].strip().startswith(b"[")), len(lines))
    pat = re.compile(rb"^(\s*" + re.escape(key.encode()) + rb"\s*=\s*)([^\r]*?)(\s*)(\r?)$", re.IGNORECASE)
    hits = [i for i in range(secs[0] + 1, end) if pat.match(lines[i])]
    if len(hits) != 1:
        raise Fail(f"[{section}] {key} stands {len(hits)} times, expected once")
    m = pat.match(lines[hits[0]])
    assert m is not None
    lines[hits[0]] = m.group(1) + value.encode() + m.group(3) + m.group(4)
    return b"\n".join(lines)


def edit(raw: bytes, changes: list[tuple[str, str, str]]) -> bytes:
    for sec, key, val in changes:
        raw = set_key(raw, sec, key, val)
    return raw


# ---- the build

def parse_steps(arg: str, jdc: list[int] | None) -> list[str]:
    steps = [s.strip() for s in arg.split(",") if s.strip()]
    bad = [s for s in steps if s not in STEPS]
    if bad:
        raise Fail(f"no step {bad}; the steps are {', '.join(STEPS)}")
    if "t1" not in steps and steps != ["probe"]:
        raise Fail("t1 must be named: the mod is on only where M.U.X. is (or the probe alone, for start R)")
    if ("t2" in steps) != (jdc is not None):
        raise Fail("--jdc goes with step t2, and t2 needs --jdc")
    if jdc is not None:
        lo, hi, wd = jdc
        for name, v in (("min", lo), ("max", hi), ("width", wd)):
            a, b = JDC_RANGE[name]
            if not a <= v <= b:
                raise Fail(f"--jdc {name} {v} is outside D5's range {a} to {b} (Hand up)")
        if lo >= hi:
            raise Fail(f"--jdc min {lo} is not below max {hi}")
    return steps


def read_sources(root: str, keys: list[str]) -> dict[str, bytes]:
    out = {}
    for k in keys:
        rel, size, h = SOURCES[k]
        p = os.path.join(root, rel)
        if not os.path.isfile(p):
            raise Fail(f"no source file {p}")
        b = open(p, "rb").read()
        if len(b) != size or sha(b) != h.upper():
            raise Fail(f"{p} is not the file read on 2026-12-13: {len(b)} bytes, SHA-256 {sha(b)}")
        out[k] = b
    return out


def read_probe(folder: str) -> dict[str, bytes]:
    """{path inside the mod: bytes} of the probe's files, with CRLF line ends. Raises Fail when a file of PROBE_FILES
    is missing or the folder holds another file."""
    if not os.path.isdir(folder):
        raise Fail(f"no probe folder {folder}")
    have = {os.path.relpath(os.path.join(r, n), folder).lower() for r, _, ns in os.walk(folder) for n in ns}
    extra = sorted(have - {f.lower() for f in PROBE_FILES})
    if extra:
        raise Fail(f"the probe folder holds files not in PROBE_FILES: {extra}")
    out = {}
    for rel in PROBE_FILES:
        p = os.path.join(folder, rel)
        if not os.path.isfile(p):
            raise Fail(f"no probe file {p}")
        out[rel] = open(p, "rb").read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
    return out


def build(src: dict[str, bytes], steps: list[str], jdc: list[int] | None,
          probe: dict[str, bytes] | None = None) -> dict[str, bytes]:
    """{path inside the mod: bytes} for the named steps."""
    out = {}
    if "t1" in steps:
        out[P_MUX] = src["mux"]
        out[P_STEWIE] = STEWIE_TEXT.encode("ascii")
        out[P_CCC] = edit(src["ccc"], [("Optional", "AntiOverlap", "1")])
    if "t2" in steps:
        assert jdc is not None
        lo, hi, wd = jdc
        out[P_JM] = edit(src["jm"], [("JDC", "JDCLengthMin", str(lo)), ("JDC", "JDCLengthMax", str(hi)),
                                     ("JDC", "JDCWidth", str(wd))])
    if "t3" in steps:
        out[P_SAT] = edit(src["sat"], [("SETTINGS", "bRadialBlur", "0"), ("SETTINGS", "bFadeInFromBlack", "0")])
    if "t5" in steps:
        out[P_EFOV] = edit(src["efov"], [("FOV", "Viewmodel", "80"), ("FOV", "Pipboy", "47"), ("FOV", "ISAdjust", "0"),
                                         ("ScopeSwitching", "Notifications", "1")])
    if "probe" in steps:
        assert probe is not None
        out.update(probe)
    return out


def needed(steps: list[str]) -> list[str]:
    k = ["mux", "ccc"] if "t1" in steps else []
    k += ["jm"] if "t2" in steps else []
    k += ["sat"] if "t3" in steps else []
    k += ["efov"] if "t5" in steps else []
    return k


def changed_lines(a: bytes, b: bytes) -> list[str]:
    la, lb = a.split(b"\n"), b.split(b"\n")
    if len(la) != len(lb):
        return [f"line count {len(la)} -> {len(lb)}"]
    return [f"line {i + 1}: {x.rstrip().decode('latin1')!r} -> {y.rstrip().decode('latin1')!r}"
            for i, (x, y) in enumerate(zip(la, lb)) if x != y]


def build_real(root: str, steps: list[str], jdc: list[int] | None,
               probe_dir: str = PROBE_DIR) -> tuple[dict[str, bytes], dict[str, bytes]]:
    src = read_sources(root, needed(steps))
    out = build(src, steps, jdc, read_probe(probe_dir) if "probe" in steps else None)
    if "t1" in steps and sha(out[P_CCC]) != CCC_MODERN_SHA256:
        raise Fail(f"the built ccc_prefs.ini is not Modern's file: SHA-256 {sha(out[P_CCC])}")
    return src, out


def say(src: dict[str, bytes], out: dict[str, bytes]) -> None:
    base = {P_MUX: "mux", P_CCC: "ccc", P_JM: "jm", P_SAT: "sat", P_EFOV: "efov"}
    for rel in sorted(out):
        b = out[rel]
        k = base.get(rel)
        if k is None:
            how = "the probe's file" if rel in PROBE_FILES else "new"
        elif src[k] == b:
            how = f"the bytes of {SOURCES[k][0]}"
        else:
            how = f"{SOURCES[k][0]} with " + "; ".join(changed_lines(src[k], b))
        print(f"{rel}: {len(b)} bytes, SHA-256 {sha(b)[:16]}: {how}")


# ---- the mod folder

def installed(dst: str) -> dict[str, bytes]:
    out = {}
    for r, _, names in os.walk(dst):
        for n in names:
            rel = os.path.relpath(os.path.join(r, n), dst)
            if rel.lower() == "meta.ini":
                continue
            out[rel] = open(os.path.join(r, n), "rb").read()
    return out


def status(dst: str, out: dict[str, bytes]) -> int:
    if not os.path.isdir(dst):
        print(f"not installed: {dst}")
        return 1
    have = installed(dst)
    have_l = {k.lower(): k for k in have}
    diffs = []
    for rel, b in sorted(out.items()):
        k = have_l.get(rel.lower())
        if k is None:
            diffs.append(f"missing: {rel}")
        elif have[k] != b:
            diffs.append(f"differs: {rel} (installed {sha(have[k])[:16]}, build {sha(b)[:16]})")
    want = {r.lower() for r in out}
    diffs += [f"not of the build: {r}" for r in sorted(have) if r.lower() not in want]
    for x in diffs:
        print(x)
    print("the installed mod is the build" if not diffs else f"the installed mod DIFFERS from the build: {len(diffs)}")
    return 0 if not diffs else 1


def install(dst: str, out: dict[str, bytes]) -> None:
    os.makedirs(dst, exist_ok=True)
    have = installed(dst)
    want = {r.lower() for r in out}
    for rel in sorted(have):
        if rel.lower() not in want:
            os.remove(os.path.join(dst, rel))
            print(f"deleted {rel}")
    for rel, b in sorted(out.items()):
        p = os.path.join(dst, rel)
        if os.path.isfile(p) and open(p, "rb").read() == b:
            print(f"unchanged {rel}")
            continue
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "wb") as f:
            f.write(b)
        print(f"wrote {rel}")
    for r in sorted((x[0] for x in os.walk(dst)), key=len, reverse=True):     # the deepest first
        if r != dst and not os.listdir(r):
            os.rmdir(r)
            print(f"removed the empty folder {os.path.relpath(r, dst)}")


def running() -> list[str]:
    try:
        txt = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    names = {ln.split('","')[0].strip('"').lower() for ln in txt.splitlines() if ln.strip()}
    return [p for p in PROCESSES if p.lower() in names]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--steps", required=True)
    ap.add_argument("--jdc", type=int, nargs=3, metavar=("MIN", "MAX", "WIDTH"))
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true")
    g.add_argument("--status", action="store_true")
    ap.add_argument("--root", default=ROOT, help=argparse.SUPPRESS)
    ap.add_argument("--probe-dir", default=PROBE_DIR, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    dst = os.path.join(a.root, "mods", MOD)
    try:
        steps = parse_steps(a.steps, a.jdc)
        src, out = build_real(a.root, steps, a.jdc, a.probe_dir)
        if a.status:
            return status(dst, out)
        say(src, out)
        if a.check:
            print("--check: nothing written")
            return 0
        r = running()
        if r:
            raise Fail(f"running now: {', '.join(r)}")
        install(dst, out)
        print(f"installed the build of {', '.join(steps)} into {dst}")
        return 0
    except Fail as e:
        print(f"STOP: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())
