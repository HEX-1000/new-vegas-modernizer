"""Numbers for P2's takes (M3, docs/feature-plan.md, "P2", "Test") from a slice of the frame log that
tools/wc_p2.py writes as <take>-frames.csv.

    python tools/p2_check.py <take>-frames.csv [--from FRAME] [--to FRAME] [--jump DEG]
    python tools/p2_check.py <take>-frames.csv --rows FROM TO [--cols col,col,...]

Summary: rows and frames; `turn_look` and `turn_moved` (counts, and the runs of frames in which either is set,
with the view's turn and the sum of `turn_moved` in each); `view_yaw`'s total turn and its largest step a frame,
and every step larger than --jump degrees; `seat_rot` and `body_yaw` ranges; `turn_mode` and `turn_act` values;
the legs (runs of frames with a movement key in `mv_in`): keys, frames, the body 1 s in, the ground speed from
0.6 s to the leg's end, and the `mv_out` values.

Angles are printed in degrees, headings in 0..360. The plugin's columns are radians.
"""
import argparse
import csv
import math
from pathlib import Path

KEYS = {0x1: "W", 0x2: "S", 0x4: "A", 0x8: "D"}
COLS = "frame,t,third,weapon_out,aim_flag,heading,view_yaw,body_yaw,seat_rot,mv_in,mv_out,mv_v," \
       "turn_mode,turn_act,turn_look,turn_moved"


def deg(r: float) -> float:
    return math.degrees(r) % 360


def step(a: float, b: float) -> float:
    """b - a in radians, wrapped to -pi..pi."""
    return (b - a + math.pi) % (2 * math.pi) - math.pi


def load(path: Path, lo=None, hi=None):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            fr = int(r["frame"])
            if (lo is None or fr >= lo) and (hi is None or fr <= hi):
                rows.append(r)
    return rows


def f(r, k) -> float:
    try:
        return float(r[k])
    except (KeyError, ValueError, TypeError):    # TypeError: a short row (seen in a dialogue's frames)
        return float("nan")


def keys_of(word: str) -> str:
    v = int(word, 16) if word else 0
    return "+".join(n for b, n in KEYS.items() if v & b)


def runs(rows, pred):
    out, start = [], None
    for i, r in enumerate(rows):
        if pred(r):
            if start is None:
                start = i
        elif start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(rows) - 1))
    return out


def summary(rows, jump: float):
    print(f"rows {len(rows)}, frames {rows[0]['frame']}..{rows[-1]['frame']}, "
          f"t {f(rows[0], 't'):.3f}..{f(rows[-1], 't'):.3f}")
    look = [r for r in rows if r.get("turn_look") == "1"]
    moved = [r for r in rows if abs(f(r, "turn_moved")) > 0]
    print(f"turn_look 1 in {len(look)} rows; turn_moved not 0 in {len(moved)} rows; "
          f"turn_moved not 0 with turn_look 0 in {sum(1 for r in moved if r.get('turn_look') != '1')} rows")
    for a, b in runs(rows, lambda r: r.get("turn_look") == "1" or abs(f(r, "turn_moved")) > 0):
        vs = sum(step(f(rows[i - 1], "view_yaw"), f(rows[i], "view_yaw")) for i in range(max(a, 1), b + 1))
        tm = sum(f(rows[i], "turn_moved") for i in range(a, b + 1))
        nl = sum(1 for i in range(a, b + 1) if rows[i].get("turn_look") == "1")
        print(f"  run frames {rows[a]['frame']}..{rows[b]['frame']} ({b - a + 1}): turn_look 1 in {nl}, "
              f"sum turn_moved {math.degrees(tm):+.3f} deg, view turned {math.degrees(vs):+.3f} deg")
    total, big, where = 0.0, 0.0, None
    for i in range(1, len(rows)):
        d = step(f(rows[i - 1], "view_yaw"), f(rows[i], "view_yaw"))
        total += d
        if abs(d) > abs(big):
            big, where = d, rows[i]["frame"]
        if abs(math.degrees(d)) > jump:
            r = rows[i]
            print(f"  view step {math.degrees(d):+.3f} deg at frame {r['frame']} (turn_look {r.get('turn_look')}, "
                  f"turn_mode {r.get('turn_mode')}, turn_act {r.get('turn_act')}, seat_rot {f(r, 'seat_rot'):+.4f})")
    print(f"view_yaw: {deg(f(rows[0], 'view_yaw')):.2f} to {deg(f(rows[-1], 'view_yaw')):.2f}, "
          f"turned {math.degrees(total):+.2f} deg in all, largest step {math.degrees(big):+.3f} deg at frame {where}")
    sr = [f(r, "seat_rot") for r in rows]
    print(f"seat_rot: {min(sr):+.4f} .. {max(sr):+.4f} rad")
    bad = [r for r in rows if abs(step(f(r, "heading") + f(r, "seat_rot"), f(r, "view_yaw"))) > 0.002]
    print(f"rows where heading + seat_rot differs from view_yaw by more than 0.002 rad: {len(bad)}"
          + (f" (first at frame {bad[0]['frame']})" if bad else ""))
    for k in ("turn_mode", "turn_act", "turn_back", "mv_out"):
        seen = []
        for r in rows:
            if r.get(k) not in seen:
                seen.append(r.get(k))
        print(f"{k} values in order of first appearance: {' '.join(str(s) for s in seen)}")
    legs = runs(rows, lambda r: keys_of(r.get("mv_in", "")) != "")
    for a, b in legs:
        ra, rb = rows[a], rows[b]
        t0 = f(ra, "t")
        at1 = next((r for r in rows[a:b + 1] if f(r, "t") - t0 >= 1.0), rb)
        at06 = next((r for r in rows[a:b + 1] if f(r, "t") - t0 >= 0.6), None)
        sp = ""
        if at06 is not None and f(rb, "t") > f(at06, "t"):
            dist = math.hypot(f(rb, "pos_x") - f(at06, "pos_x"), f(rb, "pos_y") - f(at06, "pos_y"))
            sp = f", ground {dist / (f(rb, 't') - f(at06, 't')):.1f} units/s from 0.6 s"
        outs = sorted({r.get("mv_out") for r in rows[a:b + 1]})
        print(f"leg {keys_of(ra['mv_in'])}: frames {ra['frame']}..{rb['frame']} ({f(rb, 't') - t0:.2f} s), "
              f"body 1 s in {deg(f(at1, 'heading')):.1f}, view {deg(f(at1, 'view_yaw')):.1f}{sp}; mv_out {' '.join(outs)}")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", type=Path)
    p.add_argument("--from", dest="lo", type=int)
    p.add_argument("--to", dest="hi", type=int)
    p.add_argument("--jump", type=float, default=2.0, help="print view steps larger than this (degrees)")
    p.add_argument("--rows", nargs=2, type=int, metavar=("FROM", "TO"), help="print rows of these frames")
    p.add_argument("--cols", default=COLS)
    a = p.parse_args()
    if a.rows:
        cols = a.cols.split(",")
        print(" ".join(cols))
        for r in load(a.csv, *a.rows):
            out = []
            for c in cols:
                v = r.get(c, "")
                if c in ("heading", "view_yaw", "body_yaw") and v:
                    v = f"{deg(float(v)):.2f}"
                out.append(v)
            print(" ".join(out))
        return
    rows = load(a.csv, a.lo, a.hi)
    if not rows:
        raise SystemExit("no rows")
    summary(rows, a.jump)


if __name__ == "__main__":
    main()
