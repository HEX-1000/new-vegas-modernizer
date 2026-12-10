r"""Put a folder back as it was (L1's step 16, the final pass's Part D): a snapshot of its files' SHA-256 before a
game start, and after it every changed or missing file copied back from the backup and every new file deleted.

    python tools/profile_restore.py snap    <folder> <backup folder> <list.txt>
    python tools/profile_restore.py restore <folder> <backup folder> <list.txt> [--dry]

snap copies <folder> to <backup folder> (which must not exist yet) and writes <list.txt>: one line per file,
"<sha256>  <relative path>". restore compares <folder> with <list.txt>: a file whose bytes differ or that is missing
is copied back from <backup folder>, a file not in the list is deleted (an autosave of the start, for example); then
it compares again and prints "folder as before" or each file still different (exit 1). --dry prints what it would
do and changes nothing.
"""
import argparse
import hashlib
import shutil
import sys
from pathlib import Path


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def listing(folder: Path) -> dict[str, str]:
    return {p.relative_to(folder).as_posix(): sha(p) for p in sorted(folder.rglob("*")) if p.is_file()}


def read_list(p: Path) -> dict[str, str]:
    out = {}
    for ln in p.read_text(encoding="utf-8").splitlines():
        if ln.strip():
            h, rel = ln.split("  ", 1)
            out[rel] = h
    return out


def compare(folder: Path, want: dict[str, str]) -> list[str]:
    now = listing(folder)
    d = [f"changed: {r}" for r in want if r in now and now[r] != want[r]]
    d += [f"missing: {r}" for r in want if r not in now]
    d += [f"new: {r}" for r in now if r not in want]
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("snap", "restore"))
    ap.add_argument("folder", type=Path)
    ap.add_argument("backup", type=Path)
    ap.add_argument("list", type=Path)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    if a.cmd == "snap":
        if a.backup.exists():
            sys.exit(f"{a.backup} exists already; give a new folder")
        shutil.copytree(a.folder, a.backup)
        files = listing(a.folder)
        if files != listing(a.backup):
            sys.exit("the backup's files differ from the folder's right after the copy")
        a.list.parent.mkdir(parents=True, exist_ok=True)
        a.list.write_text("".join(f"{h}  {r}\n" for r, h in files.items()), encoding="utf-8")
        print(f"{len(files)} files hashed into {a.list}; backup {a.backup}")
        return 0
    want = read_list(a.list)
    diffs = compare(a.folder, want)
    for d in diffs:
        kind, rel = d.split(": ", 1)
        target = a.folder / rel
        if kind in ("changed", "missing"):
            src = a.backup / rel
            if sha(src) != want[rel]:
                print(f"CANNOT PUT BACK {rel}: the backup's file is not the listed one")
                continue
            print(f"{'would copy' if a.dry else 'copied'} back: {rel} ({kind})")
            if not a.dry:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, target)
        else:
            print(f"{'would delete' if a.dry else 'deleted'}: {rel} (new)")
            if not a.dry:
                target.unlink()
    if a.dry:
        return 0
    left = compare(a.folder, want)
    if left:
        for d in left:
            print(f"STILL DIFFERENT: {d}")
        return 1
    print(f"folder as before ({len(want)} files; {len(diffs)} put back or deleted)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
