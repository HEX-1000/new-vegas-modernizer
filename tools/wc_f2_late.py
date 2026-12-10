"""F2's second test, item 5 (docs/feature-plan.md, F2, "The design"): when did the game take the key given back?

    python tools/wc_f2_late.py <name>-frames.csv [<name>-actions.txt]

Prints the frame log's time line: the first row, every row where `dialog` or `third` changes, the rows where the
roll passes 1 degree on the way back, the largest roll and side, the travel (Auto Move) per second, and the
last row. With the actions file, the steps' clock times are printed first (the frame log has no clock; its
`t` column, if present, is used for the seconds).
"""
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wc_f2 import roll_side  # noqa: E402


def main():
    rows = [r for r in csv.DictReader(open(sys.argv[1], newline="")) if r.get("have_cam") == "1"]
    if len(sys.argv) > 2:
        print(Path(sys.argv[2]).read_text(encoding="utf-8").rstrip())
    tcol = next((c for c in ("t", "time", "t_ms", "ms") if c in rows[0]), None)
    t0 = float(rows[0][tcol]) if tcol else 0.0
    x0, y0 = float(rows[0]["pos_x"]), float(rows[0]["pos_y"])

    def line(i, why):
        r = rows[i]
        roll, side = roll_side(r)
        tr = math.hypot(float(r["pos_x"]) - x0, float(r["pos_y"]) - y0)
        ts = f"{(float(r[tcol]) - t0) / (1000.0 if tcol in ('t_ms', 'ms') else 1.0):7.2f} s " if tcol else ""
        print(f"{ts}row {i:4d} frame {r['frame']}: roll {roll:+6.2f} side {side:+6.1f} travel {tr:7.1f} "
              f"dialog {r['dialog']} third {r['third']} weapon_out {r['weapon_out']}  {why}")

    line(0, "first")
    leaned = False
    for i in range(1, len(rows)):
        a, b = rows[i - 1], rows[i]
        why = []
        for k in ("dialog", "third", "weapon_out"):
            if a[k] != b[k]:
                why.append(f"{k} {a[k]}->{b[k]}")
        ra, rb = abs(roll_side(a)[0]), abs(roll_side(b)[0])
        if ra < 1.0 <= rb and not leaned:
            why.append("lean starts")
            leaned = True
        if ra >= 1.0 > rb and leaned:
            why.append("lean ends")
            leaned = False
        if why:
            line(i, ", ".join(why))
    line(len(rows) - 1, "last")
    print(f"columns: {list(rows[0].keys())[:12]} ...")


if __name__ == "__main__":
    main()
