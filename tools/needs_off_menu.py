"""Build the Stats menu file of `[NoDelete] MU Needs Off` from Vanilla UI Plus's `stats_menu.xml`
(docs/final-pass.md, decision 17 and Part A3 step 3).

    python tools/needs_off_menu.py --mo2 <instance dir>            build and write the mod's file
    python tools/needs_off_menu.py --mo2 <instance dir> --check    build again, compare with the installed file

What the copy changes, and nothing else:
  - one comment line before `<menu name="StatsMenu">`;
  - one new trait in `stats_status_container`, `_MUPage` = user0 mod 3, so subpages 3, 4, 5 show 0, 1, 2;
  - the CND, RAD and EFF buttons' `_selected` and the CND, RAD and EFF pages' `visible` read `_MUPage`;
  - the H2O, FOD and SLP buttons get `<_x> -5000 </_x>` (they stay, with their ids, off the screen);
  - the H2O, FOD and SLP pages' `<visible>` block becomes `<visible> 0 </visible>`.
Every anchor must be found exactly where and as often as stated, or the script stops and writes nothing.
The source's bytes, encoding and line endings are kept. The source file is never written.

`--check` also lists the enabled mods of the profile above Vanilla UI Plus that hold a loose
`Menus\\Main\\stats_menu.xml`: expected `[NoDelete] MU Needs Off` alone when that mod is on, none when it is off.
"""
import argparse
import difflib
import hashlib
import sys
from pathlib import Path

VUI = "[XML] [1k] [ESP] Vanilla UI Plus (New Vegas)"
MOD = "[NoDelete] MU Needs Off"
REL = Path("Menus") / "Main" / "stats_menu.xml"
SRC_SHA = "1F92012FA1E387C2B7C5D974F07D3C6B16C5DD9313ABFE6AC0E1F7E867C8155E"  # VUI+ file read 2026-12-07
DEFAULT_PROFILE = "[NoDelete] MU Hardcore Performance"

COMMENT = (b"<!-- MU: copy of Vanilla UI Plus's stats_menu.xml for [NoDelete] MU Needs Off. The H2O, FOD and SLP "
           b"buttons stand off the screen (_x -5000), their pages are never visible, Status subpages 3 to 5 show "
           b"0 to 2 (_MUPage = user0 mod 3). mash-ups docs/final-pass.md, decision 17. -->")
USER0 = b'<user0> 0 </user0> <!--VUI+ 0=CND, 1=EFF, 2=RAD, 3=H20, 3=FOD, 4=SLP -->'
MUPAGE = b'<_MUPage> <copy src="me" trait="user0"/> <mod> 3 </mod> </_MUPage>'
# (element whose line holds the anchor, anchor line) for the six reads of user0 that become _MUPage
SIX = [
    (b'stats_CND_button', b'<_selected> <copy src="parent" trait="user0"/> <eq> 0 </eq> </_selected>'),
    (b'stats_RAD_button', b'<_selected> <copy src="parent" trait="user0"/> <eq> 1 </eq> </_selected>'),
    (b'stats_EFF_button', b'<_selected> <copy src="parent" trait="user0"/> <eq> 2 </eq> </_selected>'),
    (b'stats_player_head', b'<copy src="parent" trait="user0"/> <eq> 0 </eq>'),
    (b'stats_radiation_container', b'<copy src="parent" trait="user0"/> <eq> 1 </eq>'),
    (b'stats_effects_container', b'<copy src="parent" trait="user0"/> <eq> 2 </eq>'),
]
X_ANCHOR = b'<_x> <copy src="sibling" trait="_x"/> </_x>'
NEEDS_BUTTONS = [b'stats_H20_button', b'stats_FOD_button', b'stats_SLP_button']
NEEDS_PAGES = [(b'stats_dehydration_container', 3), (b'stats_hunger_container', 4), (b'stats_sleep_container', 5)]


class Stop(Exception):
    pass


def indent(line):
    return line[:len(line) - len(line.lstrip())]


def where(lines, text, lo=0, hi=None):
    hi = len(lines) if hi is None else hi
    return [i for i in range(lo, hi) if lines[i].strip() == text]


def one(lines, text, lo=0, hi=None):
    w = where(lines, text, lo, hi)
    if len(w) != 1:
        raise Stop(f"anchor found {len(w)} times (expected 1): {text.decode()}")
    return w[0]


def owner(lines, i):
    """The name of the nearest element opened above line i."""
    for j in range(i, -1, -1):
        s = lines[j]
        if b' name="' in s and s.lstrip().startswith(b'<'):
            return s.split(b' name="', 1)[1].split(b'"', 1)[0]
    return None


def build(src):
    eol = b"\r\n" if b"\r\n" in src else b"\n"
    lines = src.split(eol)
    lo = one(lines, b'<hotrect name="stats_status_container">')
    hi = one(lines, b'<hotrect name="stats_special_container">')
    edits = []  # (index, how, new lines); how: "before", "after", "replace" with a span length

    m = one(lines, b'<menu name="StatsMenu">')
    edits.append((m, "before", 0, [COMMENT]))

    u = one(lines, USER0, lo, hi)
    if owner(lines, u) != b'stats_status_container':
        raise Stop("user0 line is not the status container's own")
    edits.append((u, "after", 0, [indent(lines[u]) + MUPAGE]))

    for name, anchor in SIX:
        i = one(lines, anchor, lo, hi)
        if owner(lines, i) != name:
            raise Stop(f"anchor of {name.decode()} stands in {owner(lines, i)}")
        new = lines[i].replace(b'trait="user0"', b'trait="_MUPage"', 1)
        edits.append((i, "replace", 1, [new]))

    for name in NEEDS_BUTTONS:
        s = one(lines, b'<hotrect name="' + name + b'">', lo, hi)
        e = where(lines, b'</hotrect>', s, hi)[0]
        i = one(lines, X_ANCHOR, s, e)
        edits.append((i, "replace", 1, [indent(lines[i]) + b'<_x> -5000 </_x>']))

    for name, page in NEEDS_PAGES:
        s = one(lines, b'<rect name="' + name + b'">', lo, hi)
        if lines[s + 1].strip() != b'<visible>':
            raise Stop(f"{name.decode()}: no <visible> on the line after its name")
        e = where(lines, b'</visible>', s + 1, hi)[0]
        if e - (s + 1) + 1 != 11:
            raise Stop(f"{name.decode()}: visible block is {e - s} lines, expected 11")
        want = b'<copy src="parent" trait="user0"/> <eq> ' + str(page).encode() + b' </eq>'
        if lines[s + 2].strip() != want:
            raise Stop(f"{name.decode()}: visible block does not test subpage {page}")
        edits.append((s + 1, "replace", 11, [indent(lines[s + 1]) + b'<visible> 0 </visible>']))

    # apply from the bottom so earlier indices stay valid
    out = list(lines)
    for i, how, span, new in sorted(edits, key=lambda t: t[0], reverse=True):
        if how == "before":
            out[i:i] = new
        elif how == "after":
            out[i + 1:i + 1] = new
        else:
            out[i:i + span] = new
    check_shape(lines, out)
    return eol.join(out)


def check_shape(old, new):
    ops = [op for op in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes() if op[0] != "equal"]
    ins = [op for op in ops if op[0] == "insert"]
    rep = [op for op in ops if op[0] == "replace"]
    other = [op for op in ops if op[0] not in ("insert", "replace")]
    one_one = [op for op in rep if op[2] - op[1] == 1 and op[4] - op[3] == 1]
    blocks = [op for op in rep if op[2] - op[1] == 11 and op[4] - op[3] == 1]
    ok = (not other and len(ins) == 2 and all(op[4] - op[3] == 1 for op in ins)
          and len(one_one) == 9 and len(blocks) == 3 and len(rep) == 12)
    if not ok:
        raise Stop(f"line compare has another shape: {ops}")
    ids_old = [s.strip() for s in old if s.strip().startswith(b'<id>')]
    ids_new = [s.strip() for s in new if s.strip().startswith(b'<id>')]
    if ids_old != ids_new:
        raise Stop("the <id> lines differ")


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def menus_above_vui(mo2, profile):
    """Enabled mods above Vanilla UI Plus (higher priority) that hold a loose Menus\\Main\\stats_menu.xml."""
    text = (mo2 / "profiles" / profile / "modlist.txt").read_text(encoding="utf-8-sig")
    names = [s for s in text.splitlines() if s and not s.startswith("#")]
    try:
        top = names.index("+" + VUI)
    except ValueError:
        raise Stop(f"Vanilla UI Plus is not enabled in {profile}")
    above = [s[1:] for s in names[:top] if s.startswith("+")]
    hits = [n for n in above if (mo2 / "mods" / n / REL).is_file()]
    return hits, ("+" + MOD) in names


def main():
    ap = argparse.ArgumentParser(description="Build or check the Stats menu file of [NoDelete] MU Needs Off.")
    ap.add_argument("--mo2", required=True, type=Path)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--profile", default=DEFAULT_PROFILE)
    a = ap.parse_args()
    src_path = a.mo2 / "mods" / VUI / REL
    dst_path = a.mo2 / "mods" / MOD / REL
    try:
        src = src_path.read_bytes()
        if sha(src) != SRC_SHA:
            raise Stop(f"Vanilla UI Plus's file has another SHA-256 ({sha(src)[:16]}); the anchors were read for "
                       f"{SRC_SHA[:16]}")
        new = build(src)
        if a.check:
            if not dst_path.is_file():
                raise Stop(f"no installed file: {dst_path}")
            cur = dst_path.read_bytes()
            if cur != new:
                print(f"DIFFERENCE: installed stats_menu.xml ({sha(cur)[:16]}) is not the rebuild ({sha(new)[:16]})")
                return 1
            hits, on = menus_above_vui(a.mo2, a.profile)
            want = [MOD] if on else []
            if hits != want:
                print(f"DIFFERENCE: {a.profile}: mods above Vanilla UI Plus with stats_menu.xml {hits}, expected {want}")
                return 1
            print(f"installed stats_menu.xml equals a rebuild from Vanilla UI Plus's file, SHA-256 {sha(new)[:16]}; "
                  f"{a.profile}: above Vanilla UI Plus {hits if hits else 'none'}")
            return 0
        dst_path.parent.mkdir(parents=True, exist_ok=True)
        dst_path.write_bytes(new)
        print(f"wrote {dst_path} ({len(new)} bytes, SHA-256 {sha(new)[:16]}); source {SRC_SHA[:16]} unchanged")
        return 0
    except Stop as e:
        print(f"stop: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())
