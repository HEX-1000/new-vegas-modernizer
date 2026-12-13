r"""The copy of the list's Modern Mode profile (docs/modern-mode-repair.md, decision M1, Part M-A item 1).

    python tools/mm_copy.py make  --mo2 <instance dir>
    python tools/mm_copy.py check --mo2 <instance dir> [--also <line> ...] [--d4 <folder>]

make copies the 13 files of "Modern Mode - Hardcore - Performance Mode" into "[NoDelete] Modern Hardcore
Performance". In the copy's modlist.txt each mod of reference/wildcard/modern-mode/read/nm15.txt must stand once as
"+name" and becomes "-name" in place; then "+[NoDelete] Modern Repair" and "+[NoDelete] Modern Output" become lines 2
and 3 (right after MO2's header line). Line ends and the encoding of the file are kept. The two mod folders are
created, empty. make stops and writes nothing when the copy's folder exists, a mod folder of the two exists, or one
of the source's three list files has another SHA-256 than the reading of 2026-12-13 ("What was read", item 2).

check compares the copy with the source and passes when:
  modlist.txt   is the source's with the 15 lines switched off, plus the two new lines standing once each above every
                line of the source's, plus the --also lines, plus disabled lines MO2 added for mods the source's file
                does not name; nothing else, in the source's order
  plugins.txt   the source's lines in the source's order, or as the --also lines for "plugins.txt:" say
  loadorder.txt the same, with "loadorder.txt:"
  other files   equal bytes; archives.txt, lockedorder.txt and initweaks.ini are hashed and not compared (MO2's own and
                Stewie's Tweaks' state); with --d4 <folder>, fallout.ini and falloutprefs.ini are compared with the
                files of that name in <folder> (what the list's "Configuring Game Settings" left, Part M-C item 1)
  saves\        is left out
An --also line is "+name" or "-name". Without a prefix it is a modlist.txt line: for a mod the source's file names,
the line stands in the source's place with this state; for another mod, the line stands once anywhere. With the
prefix "plugins.txt:" or "loadorder.txt:", "-name" means the plugin's line is gone from that file and "+name" that it
stands there once in addition (plugins.txt of this game has no '*': a listed plugin is an active one).
Exit code: 0 done or passed, 1 failed, 2 stopped before writing.
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path

SOURCE = "Modern Mode - Hardcore - Performance Mode"
COPY = "[NoDelete] Modern Hardcore Performance"
REPAIR = "[NoDelete] Modern Repair"
OUTPUT = "[NoDelete] Modern Output"
NEW_LINES = ["+" + REPAIR, "+" + OUTPUT]
NM15 = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "modern-mode" / "read" / "nm15.txt"
# SHA-256 of the source's list files, read 2026-12-13 (docs/modern-mode-repair.md, "What was read", item 2)
EXPECT = {"modlist.txt": "22B28CD6003FA1710013112C3E21257797F97212BE5EAD09BF54C6F6620A7D7E",
          "plugins.txt": "9690B40E859C19A4F0492533FBD4D9AA61739F4AC00BE3D816EA255FC4683AB2",
          "loadorder.txt": "87DC587E1E99D774ED0C8869BA9054E341C12965EDD28C19EB6271DAFD96ABD5"}
N_FILES = 13
HASHED_ONLY = ("archives.txt", "lockedorder.txt", "initweaks.ini")
D4_FILES = ("fallout.ini", "falloutprefs.ini")


class Stop(Exception):
    pass


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper()


def nm15(path: Path) -> list[str]:
    names = [ln.strip() for ln in path.read_text(encoding="utf-8-sig").splitlines() if ln.strip()]
    if len(names) != 15 or len(set(names)) != 15:
        raise Stop(f"{path}: {len(names)} names ({len(set(names))} different), expected 15")
    return names


def split_keep(text: str) -> list[str]:
    """Lines with their own line ends, so that the file is written back with the same ends."""
    return text.splitlines(keepends=True)


def body(ln: str) -> str:
    return ln.rstrip("\r\n")


def decode(raw: bytes) -> tuple[str, str]:
    """(text, encoding) of an MO2 list file: utf-8 with or without a BOM."""
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "utf-8-sig"
    return raw.decode("utf-8"), "utf-8"


def lines_of(p: Path) -> list[str]:
    return [body(x) for x in split_keep(decode(p.read_bytes())[0])]


# ---- make

def new_modlist(raw: bytes, names: list[str]) -> bytes:
    text, enc = decode(raw)
    lines = split_keep(text)
    if not lines or not body(lines[0]).startswith("#"):
        raise Stop("modlist.txt does not begin with MO2's header line")
    eol = lines[0][len(body(lines[0])):] or "\r\n"
    for n in names:
        hits = [i for i, ln in enumerate(lines) if body(ln)[1:] == n]
        if len(hits) != 1 or body(lines[hits[0]]) != "+" + n:
            raise Stop(f"modlist.txt: {n!r} must stand once as '+{n}', found {[body(lines[i]) for i in hits]}")
        i = hits[0]
        lines[i] = "-" + n + lines[i][len(body(lines[i])):]
    named = {body(ln)[1:] for ln in lines if body(ln) and not body(ln).startswith("#")}
    for x in NEW_LINES:
        if x[1:] in named:
            raise Stop(f"modlist.txt already names {x[1:]!r}")
    lines[1:1] = [x + eol for x in NEW_LINES]
    out = "".join(lines)
    return out.encode("utf-8-sig" if enc == "utf-8-sig" else "utf-8")


def make(mo2: Path, nm_path: Path, expect: dict) -> int:
    src, dst = mo2 / "profiles" / SOURCE, mo2 / "profiles" / COPY
    mods = [mo2 / "mods" / REPAIR, mo2 / "mods" / OUTPUT]
    if dst.exists():
        raise Stop(f"{dst} exists")
    for m in mods:
        if m.exists():
            raise Stop(f"{m} exists")
    files = sorted((p for p in src.iterdir() if p.is_file()), key=lambda p: p.name.lower())
    if len(files) != N_FILES or any(p.is_dir() for p in src.iterdir()):
        raise Stop(f"{src}: {len(files)} files and "
                   f"{sum(p.is_dir() for p in src.iterdir())} folders, expected {N_FILES} files and no folder")
    for f, h in expect.items():
        got = sha256(src / f)
        if got != h.upper():
            raise Stop(f"{src / f}: SHA-256 {got}, expected {h}")
    ml = new_modlist((src / "modlist.txt").read_bytes(), nm15(nm_path))
    dst.mkdir(parents=True)
    for p in files:
        if p.name.lower() == "modlist.txt":
            (dst / p.name).write_bytes(ml)
        else:
            shutil.copy2(p, dst / p.name)
    for m in mods:
        m.mkdir(parents=True)
    print(f"made {dst}: {len(files)} files, modlist.txt with 15 lines switched off and lines 2 and 3 "
          f"{NEW_LINES[0]!r}, {NEW_LINES[1]!r}")
    for m in mods:
        print(f"made {m} (empty)")
    return 0


# ---- check

def parse_also(also: list[str]) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {"modlist.txt": [], "plugins.txt": [], "loadorder.txt": []}
    for a in also:
        f, line = "modlist.txt", a
        for k in ("plugins.txt:", "loadorder.txt:"):
            if a.lower().startswith(k):
                f, line = k[:-1], a[len(k):]
        if len(line) < 2 or line[0] not in "+-":
            raise Stop(f"--also {a!r}: a line is '+name' or '-name'")
        out[f].append(line)
    return out


def check_modlist(src: list[str], cpy: list[str], names: list[str], also: list[str]) -> list[str]:
    faults = []
    want = list(src)
    nm = set(names)
    src_named = {ln[1:] for ln in src if ln and not ln.startswith("#")}
    for i, ln in enumerate(want):
        if ln and ln[1:] in nm:
            want[i] = "-" + ln[1:]
    extra = []                               # lines of mods the source's file does not name, each once
    for a in also:
        if a[1:] in src_named:
            hits = [i for i, ln in enumerate(want) if ln and not ln.startswith("#") and ln[1:] == a[1:]]
            for i in hits:
                want[i] = a
        else:
            extra.append(a)
    first_src = next((i for i, ln in enumerate(cpy) if ln and not ln.startswith("#") and ln[1:] in src_named),
                     len(cpy))
    for x in NEW_LINES:
        at = [i for i, ln in enumerate(cpy) if ln == x]
        if len(at) != 1:
            faults.append(f"modlist.txt: {x!r} stands {len(at)} times, expected once")
        elif at[0] > first_src:
            faults.append(f"modlist.txt: {x!r} is line {at[0] + 1}, below the source's first line {first_src + 1}")
    for x in extra:
        n = sum(ln == x for ln in cpy)
        if n != 1:
            faults.append(f"modlist.txt: --also {x!r} stands {n} times, expected once")
    keep, mo2_added = [], []
    drop = set(NEW_LINES) | set(extra)
    for ln in cpy:
        if ln in drop:
            continue
        if ln and not ln.startswith("#") and ln[1:] not in src_named:
            if ln.startswith("-"):
                mo2_added.append(ln)
                continue
            faults.append(f"modlist.txt: {ln!r} is not the source's, not new, not an --also line")
            continue
        keep.append(ln)
    if keep != want:
        d = next((i for i, (p, q) in enumerate(zip(keep, want)) if p != q), min(len(keep), len(want)))
        faults.append(f"modlist.txt: beyond the expected lines the copy differs at its {d + 1}th compared line: "
                      f"{keep[d] if d < len(keep) else '(end)'!r}, expected {want[d] if d < len(want) else '(end)'!r}"
                      f" ({len(keep)} lines against {len(want)})")
    if mo2_added:
        print(f"modlist.txt: {len(mo2_added)} disabled lines MO2 added: " + ", ".join(mo2_added))
    return faults


def check_plugins(f: str, src: list[str], cpy: list[str], also: list[str]) -> list[str]:
    def key(ln: str) -> str:
        return ln.lstrip("*").strip().lower()
    gone = {a[1:].strip().lower() for a in also if a[0] == "-"}
    add = [a[1:].strip() for a in also if a[0] == "+"]
    faults = []
    for n in sorted(gone):
        if not any(key(ln) == n for ln in src):
            faults.append(f"{f}: --also '-{n}' is not a line of the source's file")
    want = [ln for ln in src if key(ln) not in gone]
    for n in add:
        c = sum(key(ln) == n.lower() for ln in cpy)
        if c != 1:
            faults.append(f"{f}: --also '+{n}' stands {c} times, expected once")
    addk = {n.lower() for n in add}
    got = [ln for ln in cpy if key(ln) not in addk]
    if got != want:
        d = next((i for i, (p, q) in enumerate(zip(got, want)) if p != q), min(len(got), len(want)))
        faults.append(f"{f}: differs at its {d + 1}th compared line: {got[d] if d < len(got) else '(end)'!r}, "
                      f"expected {want[d] if d < len(want) else '(end)'!r} ({len(got)} lines against {len(want)})")
    return faults


def check(mo2: Path, nm_path: Path, also_args: list[str], d4: Path | None) -> int:
    src, dst = mo2 / "profiles" / SOURCE, mo2 / "profiles" / COPY
    if not dst.is_dir():
        raise Stop(f"no {dst}")
    also = parse_also(also_args)
    faults = check_modlist(lines_of(src / "modlist.txt"), lines_of(dst / "modlist.txt"), nm15(nm_path),
                           also["modlist.txt"])
    for f in ("plugins.txt", "loadorder.txt"):
        faults += check_plugins(f, lines_of(src / f), lines_of(dst / f), also[f])
    names = sorted({p.name for p in src.iterdir() if p.is_file()} | {p.name for p in dst.iterdir() if p.is_file()},
                   key=str.lower)
    for n in names:
        lo = n.lower()
        if lo in ("modlist.txt", "plugins.txt", "loadorder.txt"):
            continue
        p, q = src / n, dst / n
        if not q.is_file():
            faults.append(f"{n}: only in the source")
            continue
        if lo in HASHED_ONLY:
            print(f"{n}: hashed, not compared: {sha256(q)}")
            continue
        base = p
        if d4 is not None and lo in D4_FILES:
            base = d4 / n
        if not base.is_file():
            faults.append(f"{n}: only in the copy" if base == p else f"{n}: no {base}")
            continue
        if sha256(base) != sha256(q):
            faults.append(f"{n}: differs from {base}")
    for x in sorted(p.name for p in dst.iterdir() if p.is_dir()):
        if x.lower() != "saves":
            faults.append(f"{x}\\: a folder only in the copy")
    for m in (REPAIR, OUTPUT):
        if not (mo2 / "mods" / m).is_dir():
            faults.append(f"no mod folder {mo2 / 'mods' / m}")
    for x in faults:
        print(f"FAULT: {x}")
    print("check passed" if not faults else f"check FAILED: {len(faults)} fault(s)")
    return 1 if faults else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("make", "check"))
    ap.add_argument("--mo2", type=Path, required=True)
    ap.add_argument("--also", action="append", default=[])
    ap.add_argument("--d4", type=Path)
    ap.add_argument("--nm", type=Path, default=NM15, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "make":
            return make(a.mo2, a.nm, EXPECT)
        return check(a.mo2, a.nm, a.also, a.d4)
    except Stop as e:
        print(f"STOP: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())
