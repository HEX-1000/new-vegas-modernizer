r"""The trial profile of Modern's mods in needs-on (docs/modern-into-needs-on.md, decisions D10 to D12, Part 1 item 1).

    python tools/trial_profile.py make  [--mo2 <instance dir>]
    python tools/trial_profile.py step  <name> --profile <P> [--mo2 <instance dir>]
    python tools/trial_profile.py undo  <name> --profile <P> [--mo2 <instance dir>]
    python tools/trial_profile.py check --profile <P> --base <B> --steps <n1,n2,...> [--mo2 <instance dir>]

<P> and <B> are a profile name under <instance dir>\profiles or a folder (a profile's backup). --mo2 defaults to
C:\Modlists\FNV Wild Card.

make copies the files of "[NoDelete] MU Hardcore Performance Needs On" but saves\ and *.bak-* into "[NoDelete] MU
Needs On Trial", with their write times and the read-only flag, and makes an empty saves\. It stops when the trial's
folder exists or needs-on holds a folder other than saves\.

step applies one step of STEPS to the profile's modlist.txt, plugins.txt and loadorder.txt; undo takes it back. A
mod line "+name" or "-name" is switched in place. Step t1 also puts the line "+[NoDelete] MU Modern Settings" directly
above "+[NoDelete] MU Settings" (a disabled line of that mod MO2 wrote elsewhere is moved there and switched; undo
removes the line), and replaces two plugin lines in place in plugins.txt and loadorder.txt (D10). Step x (start R,
Part 1b) puts only that line above "+[NoDelete] MU Settings" the same way; x and t1 are never on together: x stops
while a mod t1 switches on is on, and check stops when both are named. Step o (leg O of D18, Part 1c item 2):
OX Toolkit on, The HUD Editor and Hardcore Needs Rearranged off, the same new line, and "TheHUDEditor.esm" replaced in
place by "OX Toolkit.esm" in plugins.txt and loadorder.txt; it is never applied to needs-on's profile. t1, x and o
are never on together: each stops while another is on, and check stops when two are named. Step c (leg C of D21,
Part 1f item 1): Controller Support NVSE, Fallout 4 Controller Scheme and MU Pad Tap off, no plugin line; it goes on
top of t1 only (it stops when t1 is not fully on), undo t1 stops while c is on, and it is never applied to
needs-on's profile. Steps p and d (legs P1 to P3 of D23, Part 1g item 1): p switches MU Pad Tap off and goes on
top of t1 only; d switches Controller Support NVSE off and goes on top of p only (undo t1 stops while p is on, undo
p while d is on); neither goes with c and c goes with neither; both may be applied to needs-on's profile (Part 3).
No plugin line. Line ends and the encoding are kept and no other line moves. Every changed line is printed with its number. Nothing is written when a
line the step expects is missing, stands more than once or is already in the other state, when a mod it switches on
has no folder under mods\, or when MO2 or the game is running.

check applies the named steps (comma-separated, in the order given; "" for none) to the base's three list files in
memory and passes when:
  modlist.txt   the profile's lines are those lines; disabled lines of mods the expected file does not name (MO2
                adds them for new mod folders) are named and not counted. A line whose state differs is named.
  plugins.txt   the same lines in the same order; a plugin at another place is named
  loadorder.txt the same
  other files   the base's bytes; archives.txt, lockedorder.txt and initweaks.ini are hashed and not compared (MO2's
                and Stewie's Tweaks' state, as tools/mm_copy.py does); falloutprefs.ini is compared key by key: the
                nine keys of decision N9 of docs/final-pass-needs-on.md may hold the base's value or the base's
                falloutcustom.ini value (the game writes them back at its exit), every other key must be the base's
  saves\        left out; another folder in the profile is a fault. *.bak-* files of the base are left out.
Exit code: 0 done or passed, 1 failed, 2 stopped before writing.
"""
import argparse
import difflib
import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

MO2 = Path(r"C:\Modlists\FNV Wild Card")
NEEDS_ON = "[NoDelete] MU Hardcore Performance Needs On"
TRIAL = "[NoDelete] MU Needs On Trial"
MODERN_SETTINGS = "[NoDelete] MU Modern Settings"
MU_SETTINGS = "[NoDelete] MU Settings"
LISTS = ("modlist.txt", "plugins.txt", "loadorder.txt")
HASHED_ONLY = ("archives.txt", "lockedorder.txt", "initweaks.ini")
# decision N9 of docs/final-pass-needs-on.md ("What was read"): the keys the game writes back from falloutcustom.ini
N9_KEYS = ("bFull Screen", "bDrawShadows", "iActorShadowCountInt", "iActorShadowCountExt", "fSpecularLODStartFade",
           "fLightLODStartFade", "iMaxDecalsPerFrame", "bForceHighDetailReflections", "fBlockLoadDistanceLow")
PROCESSES = ("ModOrganizer.exe", "FalloutNV.exe", "nvse_loader.exe")

# The steps of Part 1 item 1 (D1, D2, D6, D7, D10). "on" lines go from '-' to '+', "off" lines from '+' to '-'.
STEPS: dict[str, dict] = {
    "t1": {"needs_off": ["[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit"],
           "on": ["[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit",
                  "[FOMOD] [1k-] [O] [M] [INI] M.U.X. Series - Interface Overhaul",
                  "[1k-] [O] [M] [FOMOD] M.U.X. Series - Weapon Icons",
                  "[M] [O] Vanilla UI Extension",
                  "[1k] [M] [O] Transparent Power Armor Interface"],
           "off": ["[MI] The HUD Editor (v2.7.2)",
                   "[H] [MI] Hardcore Needs Rearranged",
                   "[MI] Condition Meter Icons",
                   "[MI] [O] Two-Way Compass Fade",
                   "[MI] Vanilla UI Plus - Max Carry Weight Patch"],
           "new_above": (MODERN_SETTINGS, MU_SETTINGS),
           "plugins": [("TheHUDEditor.esm", "OX Toolkit.esm"),
                       ("Vanilla UI Plus - Max Carry Weight Patch.esp", "M.U.X. Series - Interface Overhaul.esp")]},
    "t3": {"on": ["[M] [1k] [INI] [O] B42 Optics",
                  "[M] [1k-] [O] INI] [FOMOD] B42 Optics NV Patches",
                  "[M] [1k] [INI] [O] B42 Optics - Laser Rifle Rebirth Patch",
                  "[M] Iron Sights Aligned - Mod Support"],
           "off": ["PSRO - Gesundheit Edition",
                   "[1k] [O] PSRO - Mod Compatibility Compendium",
                   "[O] [1k] [FOMOD] PSRO - Peripheral Scope Reticle Overhaul",
                   "[O] WAP Bozar and LMG - Bozar overlay scope",
                   "DKS and Friends Christine's Sniper"]},
    "t4": {"on": ["Real Time Reflections - NVSE", "[O] Feminine Sound Variants"]},
    # start R (Part 1b): the needs-on lists with the probe's mod alone; t1's mods must be off
    "x": {"new_above": (MODERN_SETTINGS, MU_SETTINGS),
          "needs_off": ["[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit",
                        "[FOMOD] [1k-] [O] [M] [INI] M.U.X. Series - Interface Overhaul"]},
    "t5": {"on": ["Enhanced FOV - ESPless"]},
    # leg O of D18 (Part 1c item 2): OX Toolkit alone on needs-on's lists, with the probe's mod
    "o": {"on": ["[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit"],
          "off": ["[MI] The HUD Editor (v2.7.2)",
                  "[H] [MI] Hardcore Needs Rearranged"],
          "new_above": (MODERN_SETTINGS, MU_SETTINGS),
          "needs_off": ["[DM] [MI] [1k-] [O] [M] [FOMOD] M.U.X. Series - OX Toolkit"],
          "plugins": [("TheHUDEditor.esm", "OX Toolkit.esm")]},
    # leg C of D21 (Part 1f item 1): the controller set off on top of t1; Dynamic Controller.esp stays (D10, fact 18)
    "c": {"off": ["[O] [INI] Controller Support NVSE",
                  "[O] [INI] Fallout 4 Controller Scheme",
                  "[NoDelete] MU Pad Tap"],
          "on_top_of": "t1", "never_with": ["p", "d"]},
    # legs P1 to P3 of D23 (Part 1g item 1): MU Pad Tap off on top of t1 (its files come from "[NoDelete] MU Modern
    # Settings", build step pad), then the DLL's mod off on top of p; not refused on needs-on (Part 3 applies them
    # when D23's table made a cure)
    "p": {"off": ["[NoDelete] MU Pad Tap"],
          "on_top_of": "t1", "never_with": ["c"]},
    "d": {"off": ["[O] [INI] Controller Support NVSE"],
          "on_top_of": "p", "never_with": ["c"]},
}
# no two of these are on together; each one adds the line of MODERN_SETTINGS
EXCLUSIVE = ("t1", "x", "o")
# steps for the trial's legs only, refused on needs-on's profile
TRIAL_ONLY = ("o", "c")


class Stop(Exception):
    pass


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def running() -> list[str]:
    """The names of PROCESSES that run now (tasklist; an empty list when tasklist is not there)."""
    try:
        out = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=30).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    names = {ln.split('","')[0].strip('"').lower() for ln in out.splitlines() if ln.strip()}
    return [p for p in PROCESSES if p.lower() in names]


def guard_closed():
    r = running()
    if r:
        raise Stop(f"running now: {', '.join(r)}; close MO2 and the game first")


def profile_dir(mo2: Path, p: str) -> Path:
    q = Path(p)
    return q if q.is_absolute() else mo2 / "profiles" / p


# ---- lines

def decode(raw: bytes) -> tuple[str, str]:
    """(text, encoding) of an MO2 list file: utf-8 with or without a BOM."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "utf-8-sig"
    return raw.decode("utf-8"), "utf-8"


def encode(lines: list[str], enc: str) -> bytes:
    return "".join(lines).encode(enc)


def body(ln: str) -> str:
    return ln.rstrip("\r\n")


def eol(ln: str) -> str:
    return ln[len(body(ln)):]


def read(p: Path) -> tuple[list[str], str]:
    text, enc = decode(p.read_bytes())
    return text.splitlines(keepends=True), enc


def bodies(p: Path) -> list[str]:
    return [body(x) for x in read(p)[0]]


def is_mod(b: str) -> bool:
    return bool(b) and not b.startswith("#") and b[0] in "+-*"


def mod_hits(lines: list[str], name: str) -> list[int]:
    return [i for i, ln in enumerate(lines) if is_mod(body(ln)) and body(ln)[1:] == name]


def pkey(b: str) -> str:
    return b.lstrip("*").strip().lower()


# ---- the edits (in memory)

def not_on(lines: list[str], st: dict) -> str | None:
    """None when every mod line of the step stands once in its applied state; else the first one that does not."""
    na = [st["new_above"][0]] if st.get("new_above") else []
    for name in st.get("on", []) + na:
        if [body(lines[i])[0] for i in mod_hits(lines, name)] != ["+"]:
            return f"{name!r} is not on once"
    for name in st.get("off", []):
        if [body(lines[i])[0] for i in mod_hits(lines, name)] != ["-"]:
            return f"{name!r} is not off once"
    return None


def mod_names(st: dict) -> set[str]:
    return set(st.get("on", [])) | set(st.get("off", []))


def edit_modlist(lines: list[str], step: dict, undo: bool, mods_dir: Path | None) -> tuple[list[str], list[str]]:
    """(new lines, printed changes, with their line numbers in the new file). Raises Stop on any line not as the step
    expects. With mods_dir, a mod switched on must have its folder there."""
    out = list(lines)
    said = []                                    # (name, old line, new line)
    me = next(n for n, st in STEPS.items() if st is step)
    for o in step.get("never_with", []):
        # a step whose lines are all this step's own reads as on whenever this one is: not asked on undo, nor when
        # this step is on already (the switch below then says "already")
        if mod_names(STEPS[o]) <= mod_names(step) and (undo or not_on(out, step) is None):
            continue
        if not_on(out, STEPS[o]) is None:
            raise Stop(f"step {o} is on: {me} and {o} are never on together")
    base = step.get("on_top_of")
    b = base
    while b and not undo:                       # the whole chain under this step: d on p on t1
        why = not_on(out, STEPS[b])
        if why:
            raise Stop(f"modlist.txt: {why}: this step goes on top of {base} only")
        b = STEPS[b].get("on_top_of")
    if undo:
        for n, st in STEPS.items():
            if st.get("on_top_of") and st is not step and step is STEPS.get(st["on_top_of"]):
                if not_on(out, st) is None:
                    raise Stop(f"step {n} is on, and it stands on top of this step: undo {n} first")
    if not undo:
        for name in step.get("needs_off", []):
            on = [i for i in mod_hits(out, name) if body(out[i])[0] == "+"]
            if on:
                raise Stop(f"modlist.txt line {on[0] + 1}: {name!r} is on: t1, x or o is on already, and they are "
                           f"never on together")
    switch = [(n, "-", "+") for n in step.get("on", [])] + [(n, "+", "-") for n in step.get("off", [])]
    if undo:
        switch = [(n, b, a) for n, a, b in switch]
    for name, frm, to in switch:
        hits = mod_hits(out, name)
        if len(hits) != 1:
            raise Stop(f"modlist.txt: {name!r} stands {len(hits)} times, expected once")
        i = hits[0]
        if body(out[i])[0] != frm:
            raise Stop(f"modlist.txt line {i + 1}: {body(out[i])!r} is already '{to}' (expected '{frm}{name}')")
        if to == "+" and mods_dir is not None and not (mods_dir / name).is_dir():
            raise Stop(f"no mod folder {mods_dir / name}")
        out[i] = to + name + eol(out[i])
        said.append((name, f"{frm}{name}", f"{to}{name}"))
    tail = []
    na = step.get("new_above")
    if na:
        new, anchor = na
        hits = mod_hits(out, new)
        states = [body(out[i])[0] for i in hits]
        if not undo:
            if states == ["+"]:
                raise Stop(f"modlist.txt line {hits[0] + 1}: '+{new}' stands already: t1, x or o is on, and they "
                           f"are never on together")
            if len(hits) > 1 or states not in ([], ["-"]):
                raise Stop(f"modlist.txt: {new!r} stands as {[body(out[i]) for i in hits]}, expected no line or "
                           f"one '-' line")
            if mods_dir is not None and not (mods_dir / new).is_dir():
                raise Stop(f"no mod folder {mods_dir / new}")
            if hits:
                del out[hits[0]]
                tail.append(f"modlist.txt line {hits[0] + 1} (old file): '-{new}' taken out (MO2's line, moved)")
            at = [i for i, ln in enumerate(out) if body(ln) == "+" + anchor]
            if len(at) != 1:
                raise Stop(f"modlist.txt: '+{anchor}' stands {len(at)} times, expected once")
            out.insert(at[0], "+" + new + eol(out[at[0]]))
            tail.append(f"modlist.txt line {at[0] + 1}: new '+{new}', above '+{anchor}'")
        else:
            at = [i for i, ln in enumerate(out) if body(ln) == "+" + anchor]
            if states != ["+"] or len(at) != 1 or hits[0] != at[0] - 1:
                raise Stop(f"modlist.txt: '+{new}' must stand once directly above '+{anchor}'; found "
                           f"{[(i + 1, body(out[i])) for i in hits]}, '+{anchor}' at {[i + 1 for i in at]}")
            del out[hits[0]]
            tail.append(f"modlist.txt line {hits[0] + 1} (old file): '+{new}' taken out")
    shown = [f"modlist.txt line {mod_hits(out, n)[0] + 1}: {a!r} -> {b!r}" for n, a, b in said]
    return out, shown + tail


def edit_plugins(f: str, lines: list[str], step: dict, undo: bool) -> tuple[list[str], list[str]]:
    out = list(lines)
    said = []
    for old, new in step.get("plugins", []):
        if undo:
            old, new = new, old
        hits = [i for i, ln in enumerate(out) if pkey(body(ln)) == old.lower()]
        there = [i for i, ln in enumerate(out) if pkey(body(ln)) == new.lower()]
        if len(hits) != 1:
            raise Stop(f"{f}: {old!r} stands {len(hits)} times, expected once")
        if there:
            raise Stop(f"{f}: {new!r} already stands at line {there[0] + 1}")
        i = hits[0]
        b = body(out[i])
        star = b[:len(b) - len(b.lstrip("*"))]
        out[i] = star + new + eol(out[i])
        said.append(f"{f} line {i + 1}: {b!r} -> {body(out[i])!r}")
    return out, said


def apply_all(files: dict[str, tuple[list[str], str]], names: list[str], undo: bool,
              mods_dir: Path | None) -> tuple[dict[str, list[str]], list[str]]:
    """The three files' lines after the named steps (or their undo, in reverse order), and what changed."""
    cur = {f: list(files[f][0]) for f in LISTS}
    said = []
    both = [n for n in EXCLUSIVE if n in names]
    if len(both) > 1:
        raise Stop(f"{' and '.join(both)}: t1, x and o are never on together")
    for n in names:
        for o in STEPS.get(n, {}).get("never_with", []):
            if o in names:
                raise Stop(f"{n} and {o}: they are never on together")
    for n in (reversed(names) if undo else names):
        if n not in STEPS:
            raise Stop(f"no step {n!r}; the steps are {', '.join(STEPS)}")
        st = STEPS[n]
        cur["modlist.txt"], s = edit_modlist(cur["modlist.txt"], st, undo, mods_dir)
        said += [f"{n}: {x}" for x in s]
        for f in ("plugins.txt", "loadorder.txt"):
            cur[f], s = edit_plugins(f, cur[f], st, undo)
            said += [f"{n}: {x}" for x in s]
    return cur, said


# ---- commands

def make(mo2: Path) -> int:
    guard_closed()
    src, dst = mo2 / "profiles" / NEEDS_ON, mo2 / "profiles" / TRIAL
    if dst.exists():
        raise Stop(f"{dst} exists")
    if not (src / "modlist.txt").is_file():
        raise Stop(f"no {src / 'modlist.txt'}")
    others = [p.name for p in src.iterdir() if p.is_dir() and p.name.lower() != "saves"]
    if others:
        raise Stop(f"{src} holds folders other than saves\\: {others}")
    files = sorted((p for p in src.iterdir() if p.is_file() and ".bak-" not in p.name), key=lambda p: p.name.lower())
    left = sorted(p.name for p in src.iterdir() if p.is_file() and ".bak-" in p.name)
    dst.mkdir(parents=True)
    for p in files:
        shutil.copy2(p, dst / p.name)              # bytes, write time, and the read-only flag
        if sha256(dst / p.name) != sha256(p):
            raise Stop(f"the copy of {p.name} differs from its source")
    (dst / "saves").mkdir()
    print(f"made {dst}: {len(files)} files, an empty saves\\")
    for p in files:
        ro = " (read-only)" if not os.access(dst / p.name, os.W_OK) else ""
        print(f"  {p.name}{ro}")
    if left:
        print(f"left out: {', '.join(left)}")
    return 0


def step(mo2: Path, prof: str, name: str, undo: bool) -> int:
    guard_closed()
    pd = profile_dir(mo2, prof)
    if name in TRIAL_ONLY and (pd.name.lower() == NEEDS_ON.lower()
                               or pd.resolve() == (mo2 / "profiles" / NEEDS_ON).resolve()):
        raise Stop(f"step {name} is for the trial's legs, never for needs-on's profile ({pd})")
    files = {}
    for f in LISTS:
        if not (pd / f).is_file():
            raise Stop(f"no {pd / f}")
        files[f] = read(pd / f)
    new, said = apply_all(files, [name], undo, None if undo else mo2 / "mods")
    for f in LISTS:
        if new[f] != files[f][0]:
            (pd / f).write_bytes(encode(new[f], files[f][1]))
    for s in said:
        print(s)
    print(f"{'undid' if undo else 'applied'} {name} in {pd}: {len(said)} line(s)")
    return 0


def ini_keys(p: Path) -> dict[tuple[str, str], tuple[str, str]]:
    """(section, key) lower-cased -> ("[Section] Key" as written, value), of an INI file; the first value of a key
    that repeats."""
    out: dict[tuple[str, str], tuple[str, str]] = {}
    sec = ""
    for ln in decode(p.read_bytes())[0].splitlines():
        s = ln.strip()
        if not s or s[0] in ";#":
            continue
        if s.startswith("[") and s.endswith("]"):
            sec = s[1:-1].strip()
            continue
        if "=" in s:
            k, v = s.split("=", 1)
            out.setdefault((sec.lower(), k.strip().lower()), (f"[{sec}] {k.strip()}", v.strip()))
    return out


def check_prefs(base: Path, prof: Path) -> list[str]:
    b, p = ini_keys(base / "falloutprefs.ini"), ini_keys(prof / "falloutprefs.ini")
    c = ini_keys(base / "falloutcustom.ini") if (base / "falloutcustom.ini").is_file() else {}
    n9 = {k.lower() for k in N9_KEYS}
    faults = []
    for k in sorted(set(b) | set(p)):
        if k not in p or k not in b:
            faults.append(f"falloutprefs.ini: {(b.get(k) or p[k])[0]} only in the {'base' if k in b else 'profile'}")
            continue
        (name, pv), bv = p[k], b[k][1]
        if pv == bv:
            continue
        cv = [v for (_, kk), (_, v) in c.items() if kk == k[1]]
        if k[1] in n9 and pv in cv:
            print(f"falloutprefs.ini: {name} = {pv} (falloutcustom.ini's value; the base has {bv})")
            continue
        faults.append(f"falloutprefs.ini: {name} = {pv!r}, the base has {bv!r}")
    return faults


def first_diff(got: list[str], want: list[str]) -> str:
    d = next((i for i, (x, y) in enumerate(zip(got, want)) if x != y), min(len(got), len(want)))
    return (f"line {d + 1}: {got[d] if d < len(got) else '(end)'!r}, expected {want[d] if d < len(want) else '(end)'!r}"
            f" ({len(got)} lines against {len(want)})")


def check_modlist(got: list[str], want: list[str]) -> list[str]:
    faults = []
    named = {b[1:] for b in want if is_mod(b)}
    added = [b for b in got if is_mod(b) and b[1:] not in named and b[0] == "-"]
    rest = [b for b in got if b not in added]
    if added:
        print(f"modlist.txt: {len(added)} disabled line(s) MO2 added, not counted: {', '.join(added)}")
    key = lambda xs: [x[1:] if is_mod(x) else x for x in xs]  # noqa: E731
    if key(rest) == key(want):
        for i, (x, y) in enumerate(zip(rest, want)):
            if x != y:
                faults.append(f"modlist.txt: {y[1:]!r} is {x[0]!r}, expected {y[0]!r} (compared line {i + 1})")
        return faults
    extra = [x for x in rest if is_mod(x) and x[1:] not in named]
    for x in extra:
        faults.append(f"modlist.txt: {x!r} is not a line of the expected file")
    have = {x[1:] for x in rest if is_mod(x)}
    for y in want:
        if is_mod(y) and y[1:] not in have:
            faults.append(f"modlist.txt: {y!r} is missing")
    faults.append(f"modlist.txt: the order differs at compared {first_diff(rest, want)}")
    return faults


def check_plugins(f: str, got: list[str], want: list[str]) -> list[str]:
    if got == want:
        return []
    faults = []
    g, w = [pkey(x) for x in got], [pkey(x) for x in want]
    for x in sorted(set(g) - set(w)):
        faults.append(f"{f}: {x!r} is not a line of the expected file")
    for x in sorted(set(w) - set(g)):
        faults.append(f"{f}: {x!r} is missing")
    if sorted(g) == sorted(w):
        # the lines outside the longest run the two files share in order are the moved ones
        sm = difflib.SequenceMatcher(None, w, g, autojunk=False)
        kept = {j + n for _, j, size in sm.get_matching_blocks() for n in range(size)}
        for j, x in enumerate(g):
            if j not in kept:
                faults.append(f"{f}: {got[j]!r} moved: at line {j + 1}, expected at line {w.index(x) + 1}")
    faults.append(f"{f}: differs at {first_diff(got, want)}")
    return faults


def check(mo2: Path, prof: str, base: str, steps_arg: str) -> int:
    pd, bd = profile_dir(mo2, prof), profile_dir(mo2, base)
    for d in (pd, bd):
        if not (d / "modlist.txt").is_file():
            raise Stop(f"no {d / 'modlist.txt'}")
    names = [s.strip() for s in steps_arg.split(",") if s.strip()]
    want, _ = apply_all({f: read(bd / f) for f in LISTS}, names, False, None)
    faults = check_modlist(bodies(pd / "modlist.txt"), [body(x) for x in want["modlist.txt"]])
    for f in ("plugins.txt", "loadorder.txt"):
        faults += check_plugins(f, bodies(pd / f), [body(x) for x in want[f]])
    rels = sorted({p.name for p in bd.iterdir() if p.is_file() and ".bak-" not in p.name}
                  | {p.name for p in pd.iterdir() if p.is_file()}, key=str.lower)
    for n in rels:
        lo = n.lower()
        if lo in LISTS:
            continue
        p, q = pd / n, bd / n
        if not p.is_file() or not q.is_file():
            faults.append(f"{n}: only in the {'profile' if p.is_file() else 'base'}")
            continue
        if lo in HASHED_ONLY:
            print(f"{n}: hashed, not compared: {sha256(p)}")
            continue
        if lo == "falloutprefs.ini":
            faults += check_prefs(bd, pd)
            continue
        if sha256(p) != sha256(q):
            faults.append(f"{n}: differs from the base's")
    for x in sorted(p.name for p in pd.iterdir() if p.is_dir()):
        if x.lower() != "saves":
            faults.append(f"{x}\\: a folder of the profile other than saves\\")
    for x in faults:
        print(f"FAULT: {x}")
    print(f"steps {', '.join(names) or '(none)'} against {bd}")
    print("check passed" if not faults else f"check FAILED: {len(faults)} fault(s)")
    return 1 if faults else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("make", "step", "undo", "check"))
    ap.add_argument("name", nargs="?")
    ap.add_argument("--mo2", type=Path, default=MO2)
    ap.add_argument("--profile")
    ap.add_argument("--base")
    ap.add_argument("--steps")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "make":
            return make(a.mo2)
        if not a.profile:
            raise Stop(f"{a.cmd} needs --profile")
        if a.cmd in ("step", "undo"):
            if not a.name:
                raise Stop(f"{a.cmd} needs a step name ({', '.join(STEPS)})")
            return step(a.mo2, a.profile, a.name, a.cmd == "undo")
        if not a.base or a.steps is None:
            raise Stop("check needs --base and --steps")
        return check(a.mo2, a.profile, a.base, a.steps)
    except Stop as e:
        print(f"STOP: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())
