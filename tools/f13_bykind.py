"""Write the by kind values onto the K lines of the doctrine table (docs/feature-plan.md, F13, "Version 46, to build").

    python tools/f13_bykind.py [--fields FILE] [--table FILE] [--out FILE] [--check]

The fields file has one line per kind, split by tabs (a line starting with ';' is a comment):
    kind  run  creep  round  wait  flank  high  patience
run to wait are the weights of the four patterns (0 or more, their sum above 0), flank and high the chances of the two
roles (0 to 1), patience a factor (0.25 to 4). The table's K line of each kind named keeps its first six fields and gets
these seven after them, in place of the seven it may have. Every other line stays as it is, byte for byte, line ends
too. Run twice, it gives the same file. --check writes nothing; its exit code is 1 when the table would change.

The roster's sources are not on the disk any more, so tools/f10_table.py cannot make the table again. If it ever does,
its K lines have six fields and this tool runs after it.
"""
import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIELDS = ROOT / "reference" / "wildcard" / "f13" / "bykind" / "doctrine_fields.txt"
TABLE = ROOT / "plugin" / "NVCombat_F10.txt"
NAMES = ("run", "creep", "round", "wait", "flank", "high", "patience")
LIMITS = ((0.0, 1e9),) * 4 + ((0.0, 1.0),) * 2 + ((0.25, 4.0),)   # as ReadDoctrine in plugin/src/f10_math.h


def read_fields(data):
    """kind -> its seven values, as they are written in the file"""
    out = {}
    for n, line in enumerate(data.decode("ascii").splitlines(), 1):
        if not line.strip() or line.startswith(";"):
            continue
        f = line.split("\t")
        if len(f) != 8:
            raise ValueError(f"fields, line {n}: {len(f)} fields, 8 expected")
        if f[0] in out:
            raise ValueError(f"fields, line {n}: {f[0]} is named twice")
        for name, text, (lo, hi) in zip(NAMES, f[1:], LIMITS):
            try:
                v = float(text)
            except ValueError:
                v = math.nan
            if text != text.strip() or not lo <= v <= hi:
                raise ValueError(f"fields, line {n}: {f[0]}'s {name} is {text!r}, not a number from {lo:g} to {hi:g}")
        if not sum(map(float, f[1:5])) > 0:
            raise ValueError(f"fields, line {n}: {f[0]}'s four weights are 0")
        out[f[0]] = f[1:]
    return out


def merge(table, fields):
    """The table's bytes with the values on the K lines of the kinds named."""
    lines, met = table.split(b"\n"), set()
    for i, line in enumerate(lines):
        if not line.startswith(b"K\t"):
            continue
        end = b"\r" if line.endswith(b"\r") else b""
        f = line[:len(line) - len(end)].split(b"\t")
        kind = f[1].decode("ascii")
        if kind not in fields:
            continue
        if len(f) not in (6, 13):
            raise ValueError(f"table, line {i + 1}: the K line of {kind} has {len(f)} fields, 6 or 13 expected")
        if kind in met:
            raise ValueError(f"table, line {i + 1}: a second K line of {kind}")
        met.add(kind)
        lines[i] = b"\t".join(f[:6] + [v.encode("ascii") for v in fields[kind]]) + end
    lacking = [k for k in fields if k not in met]
    if lacking:
        raise ValueError("kinds the table does not have: " + ", ".join(lacking))
    return b"\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fields", type=Path, default=FIELDS)
    ap.add_argument("--table", type=Path, default=TABLE)
    ap.add_argument("--out", type=Path, help="default: the table itself")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    try:
        fields = read_fields(a.fields.read_bytes())
        before = a.table.read_bytes()
        after = merge(before, fields)
    except (OSError, ValueError) as e:
        print(f"f13_bykind: {e}; nothing written")
        return 1
    changed = sum(x != y for x, y in zip(before.split(b"\n"), after.split(b"\n")))
    print(f"f13_bykind: {len(fields)} kinds, {changed} lines of {a.table.name} " + ("differ" if a.check else "changed"))
    if a.check:
        return 1 if changed else 0
    out = a.out or a.table
    if out != a.table or changed:
        out.write_bytes(after)
    return 0


if __name__ == "__main__":
    sys.exit(main())
