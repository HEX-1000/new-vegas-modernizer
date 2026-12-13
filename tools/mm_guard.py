r"""Keep a Modern Mode session from changing what other profiles read (docs/modern-mode-repair.md, decision M8,
Part M-A item 2, "Around every start").

    python tools/mm_guard.py snap    --mo2 <instance dir> [--profile <name>] --out <folder>
    python tools/mm_guard.py check   --mo2 <instance dir> --snap <folder>
    python tools/mm_guard.py restore --mo2 <instance dir> --snap <folder> [--keep <folder>]

snap, with the game and MO2 closed, before a start: every file of overwrite\ (size, write time, SHA-256, and its
bytes); for every mod on in the profile (default "[NoDelete] Modern Hardcore Performance") but "[NoDelete] Modern
Repair" and "[NoDelete] Modern Output", each file's size and write time, the SHA-256 of every plugin (esp, esm) and
of every file under 2 MiB that is not an asset (nif, dds, kf, wav, ogg, mp3, bsa, bik, egm, egt, tri, lip, dll, exe),
and the bytes of the hashed files under 2 MiB. meta.ini at a mod's top (MO2's own) is left out. Written into
<folder>: snap.json and bytes\ (the kept files, at their path under the instance).

check, after the session: every file of those folders whose bytes changed, that is new or that is gone. A hashed
file with equal bytes and another write time is a note and is left as it is (MO2 may set the plugin files' times for
a load order). A file with no hash and another size or time is a change whose bytes cannot be told. Prints "as
before" when nothing changed. Exit 0 as before (notes allowed), 1 otherwise.

restore: for each changed or new file, the session's bytes go to mods\[NoDelete] Modern Output\<path under its mod
or under overwrite> (a file under overwrite\Root\ goes to <snap folder>\root\ instead: logs); then the kept bytes and
write time are put back and new files are deleted, with the folders the session made in overwrite\ when empty. It
writes nothing, prints "Hand up" and exits 1 when any of these holds: a file with another size or time and no hash, a
changed file with no kept bytes, a change in a "[NoDelete] MU" folder, a file that is gone. Then it runs check.
With --keep <folder> (docs/modern-into-needs-on.md, Part 1 item 3) the session's bytes of every changed or new file
go to <folder>\<its path under the instance> instead (overwrite\..., mods\<mod>\...; logs under overwrite\Root
too), as evidence; nothing goes into a mod, and "[NoDelete] Modern Output" need not exist.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import stat
import sys
from pathlib import Path

PROFILE = "[NoDelete] Modern Hardcore Performance"
REPAIR = "[NoDelete] Modern Repair"
OUTPUT = "[NoDelete] Modern Output"
MU = "[NoDelete] MU"
ASSETS = {".nif", ".dds", ".kf", ".wav", ".ogg", ".mp3", ".bsa", ".bik", ".egm", ".egt", ".tri", ".lip", ".dll",
          ".exe"}
PLUGINS = {".esp", ".esm"}
SMALL = 2 * 1024 * 1024


class HandUp(Exception):
    pass


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def when(ns: int) -> str:
    return dt.datetime.fromtimestamp(ns / 1e9).strftime("%Y-%m-%d %H:%M:%S")


def enabled_mods(profile_dir: Path) -> list[str]:
    out = []
    for ln in (profile_dir / "modlist.txt").read_text(encoding="utf-8-sig").splitlines():
        if ln.startswith("+") and not ln.endswith("_separator"):
            out.append(ln[1:])
    return out


def walk(top: Path, skip_meta: bool) -> list[Path]:
    out = []
    for root, _, names in os.walk(top):
        for n in names:
            if skip_meta and Path(root) == top and n.lower() == "meta.ini":
                continue
            out.append(Path(root) / n)
    return out


def dirs_under(top: Path) -> list[str]:
    return sorted(str(Path(r).relative_to(top)) for r, _, _ in os.walk(top) if Path(r) != top)


def areas(mo2: Path, mods: list[str]) -> list[tuple[str, Path, bool]]:
    """(area name, folder, everything kept): overwrite whole, then the mods."""
    return [("overwrite", mo2 / "overwrite", True)] + [(f"mods\\{m}", mo2 / "mods" / m, False) for m in mods]


def entry(p: Path, whole: bool) -> dict:
    s = p.stat()
    e: dict = {"size": s.st_size, "mtime_ns": s.st_mtime_ns}
    ext = p.suffix.lower()
    if whole or ext in PLUGINS or (s.st_size < SMALL and ext not in ASSETS):
        e["sha256"] = sha256(p)
        e["kept"] = whole or s.st_size < SMALL
    return e


# ---- snap

def snap(mo2: Path, profile: str, out: Path) -> int:
    pdir = mo2 / "profiles" / profile
    if not (pdir / "modlist.txt").is_file():
        raise HandUp(f"no {pdir / 'modlist.txt'}")
    if out.exists() and any(out.iterdir()):
        raise HandUp(f"{out} exists and is not empty")
    mods = [m for m in enabled_mods(pdir) if m not in (REPAIR, OUTPUT)]
    missing = [m for m in mods if not (mo2 / "mods" / m).is_dir()]
    if missing:
        raise HandUp(f"enabled mods with no folder: {missing}")
    files: dict[str, dict] = {}
    kept_bytes = 0
    for name, top, whole in areas(mo2, mods):
        for p in walk(top, skip_meta=not whole):
            rel = str(p.relative_to(mo2))
            e = entry(p, whole)
            e["area"] = name
            files[rel] = e
            if e.get("kept"):
                dst = out / "bytes" / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(p, dst)
                if sha256(dst) != e["sha256"]:
                    raise HandUp(f"the kept copy of {rel} does not match its hash (written while read?)")
                kept_bytes += e["size"]
    st = {"made": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "mo2": str(mo2), "profile": profile,
          "mods": mods, "overwrite_dirs": dirs_under(mo2 / "overwrite"), "files": files}
    out.mkdir(parents=True, exist_ok=True)
    (out / "snap.json").write_text(json.dumps(st, indent=0), encoding="utf-8")
    n_hash = sum("sha256" in e for e in files.values())
    n_kept = sum(bool(e.get("kept")) for e in files.values())
    print(f"snap {out}: overwrite and {len(mods)} mods, {len(files)} files, {n_hash} hashed, {n_kept} kept "
          f"({kept_bytes / 1048576:.1f} MiB)")
    return 0


# ---- check

def compare(mo2: Path, st: dict) -> tuple[list[dict], list[str]]:
    """(changes, notes). A change: {kind: changed|new|gone, rel, why}."""
    old = st["files"]
    changes, notes = [], []
    seen = set()
    for _, top, whole in areas(mo2, st["mods"]):
        for p in walk(top, skip_meta=not whole):
            rel = str(p.relative_to(mo2))
            seen.add(rel)
            o = old.get(rel)
            s = p.stat()
            if o is None:
                changes.append({"kind": "new", "rel": rel, "why": f"new, {s.st_size} bytes, written {when(s.st_mtime_ns)}"})
                continue
            if s.st_size == o["size"] and s.st_mtime_ns == o["mtime_ns"]:
                continue
            if "sha256" not in o:
                changes.append({"kind": "changed", "rel": rel, "nohash": True,
                                "why": f"no hash; size {o['size']} -> {s.st_size}, written {when(s.st_mtime_ns)}"})
                continue
            h = sha256(p)
            if h == o["sha256"]:
                notes.append(f"same bytes, new write time {when(s.st_mtime_ns)}: {rel}")
                continue
            changes.append({"kind": "changed", "rel": rel,
                            "why": f"sha256 {o['sha256'][:16]} -> {h[:16]}, size {o['size']} -> {s.st_size}, "
                                   f"written {when(s.st_mtime_ns)}"})
    for rel in old:
        if rel not in seen:
            changes.append({"kind": "gone", "rel": rel, "why": "gone"})
    return changes, notes


def load(snap_dir: Path) -> dict:
    return json.loads((snap_dir / "snap.json").read_text(encoding="utf-8"))


def report(changes: list[dict], notes: list[str]) -> int:
    for n in notes:
        print(f"note: {n}")
    for c in changes:
        print(f"{c['kind'].upper()}: {c['rel']} ({c['why']})")
    if not changes:
        print("as before")
        return 0
    print(f"{len(changes)} change(s)")
    return 1


def check(mo2: Path, snap_dir: Path) -> int:
    changes, notes = compare(mo2, load(snap_dir))
    return report(changes, notes)


# ---- restore

def blockers(st: dict, changes: list[dict], snap_dir: Path) -> list[str]:
    out = []
    for c in changes:
        rel, o = c["rel"], st["files"].get(c["rel"])
        if c["kind"] == "gone":
            out.append(f"gone: {rel}")
            continue
        if rel.startswith("mods\\" + MU):
            out.append(f"{c['kind']} in a '{MU}' folder: {rel}")
            continue
        if c["kind"] == "changed":
            if c.get("nohash"):
                out.append(f"changed, no hash to tell its bytes: {rel}")
            elif not o.get("kept") or not (snap_dir / "bytes" / rel).is_file():
                out.append(f"changed, no kept bytes: {rel}")
            elif sha256(snap_dir / "bytes" / rel) != o["sha256"]:
                out.append(f"the kept bytes of {rel} do not match the snap's hash")
    return out


def target(mo2: Path, snap_dir: Path, st: dict, rel: str, keep: Path | None = None) -> Path:
    """Where the session's bytes of rel go."""
    if keep is not None:
        return keep / rel
    area = st["files"][rel]["area"] if rel in st["files"] else None
    parts = Path(rel).parts
    if area is None:
        area = "overwrite" if parts[0].lower() == "overwrite" else f"mods\\{parts[1]}"
    inner = Path(*parts[1:]) if area == "overwrite" else Path(*parts[2:])
    if area == "overwrite" and inner.parts and inner.parts[0].lower() == "root":
        return snap_dir / "root" / Path(*inner.parts[1:])
    return mo2 / "mods" / OUTPUT / inner


def writable(p: Path):
    if p.exists() and not os.access(p, os.W_OK):
        os.chmod(p, stat.S_IWRITE | stat.S_IREAD)


def restore(mo2: Path, snap_dir: Path, keep: Path | None = None) -> int:
    st = load(snap_dir)
    changes, notes = compare(mo2, st)
    if not changes:
        report(changes, notes)
        return 0
    bad = blockers(st, changes, snap_dir)
    if bad:
        for b in bad:
            print(f"BLOCKED: {b}")
        print("Hand up: nothing written")
        return 1
    if keep is None and not (mo2 / "mods" / OUTPUT).is_dir():
        print(f"BLOCKED: no folder {mo2 / 'mods' / OUTPUT}\nHand up: nothing written")
        return 1
    for c in changes:
        rel = c["rel"]
        p = mo2 / rel
        t = target(mo2, snap_dir, st, rel, keep)
        t.parent.mkdir(parents=True, exist_ok=True)
        writable(t)
        shutil.copy2(p, t)
        print(f"session's bytes: {rel} -> {t}")
        if c["kind"] == "new":
            writable(p)
            p.unlink()
            print(f"deleted the new file {rel}")
            continue
        o = st["files"][rel]
        ro = not os.access(p, os.W_OK)
        writable(p)
        shutil.copyfile(snap_dir / "bytes" / rel, p)
        os.utime(p, ns=(o["mtime_ns"], o["mtime_ns"]))
        if ro:
            os.chmod(p, stat.S_IREAD)
        print(f"put back {rel} ({o['size']} bytes, written {when(o['mtime_ns'])})")
    had = set(st["overwrite_dirs"])
    ow = mo2 / "overwrite"
    for d in sorted(dirs_under(ow), key=lambda x: -len(Path(x).parts)):
        if d not in had and not any((ow / d).iterdir()):
            (ow / d).rmdir()
            print(f"removed the new empty folder overwrite\\{d}")
    print("after restore:")
    return check(mo2, snap_dir)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("snap", "check", "restore"))
    ap.add_argument("--mo2", type=Path, required=True)
    ap.add_argument("--profile", default=PROFILE)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--snap", type=Path)
    ap.add_argument("--keep", type=Path)
    a = ap.parse_args(argv)
    try:
        if a.keep and a.cmd != "restore":
            raise HandUp("--keep goes with restore")
        if a.cmd == "snap":
            if not a.out:
                raise HandUp("snap needs --out")
            return snap(a.mo2, a.profile, a.out)
        if not a.snap:
            raise HandUp(f"{a.cmd} needs --snap")
        if a.cmd == "check":
            return check(a.mo2, a.snap)
        return restore(a.mo2, a.snap, a.keep)
    except HandUp as e:
        print(f"STOP: {e}; nothing written")
        return 2


if __name__ == "__main__":
    sys.exit(main())
