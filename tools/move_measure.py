"""Movement numbers from the plugin's frame log (NVCombat_frames.csv).

    python tools/move_measure.py runs <frames.csv> [--from T] [--to T] [--min-speed U] [--min-len S]
        Every stretch in which the player moves: start time, length, steady speed, how long the
        speed takes to rise and to fall, how far the player travels after the fall begins, and how
        the body's heading and the direction of travel behave.
    python tools/move_measure.py profile <frames.csv> --at T [--span S]
        Speed, direction of travel and heading per frame around time T, for reading one start, stop
        or turn by eye.

The log has one row per camera frame with the player's position (`pos_x/y/z`, game units), the
body's `heading` (radians) and `t` (seconds since the load). Speeds are horizontal, in game units
per second and in m/s (1 unit = 1.4288 cm: 64 units are 3 feet). These are the game's own values,
not measurements of the picture.

Rise is the time from 10 % to 90 % of the stretch's steady speed, fall from 90 % to 10 %, the same
rule the oracle uses for camera transitions. With a 60 fps limit one frame is 0.0167 s, so a change
that takes one frame reads as 0.013 s or less.
"""
import argparse
import csv
import math
import statistics

UNIT_M = 0.9144 / 64.0


def load(path, t0=None, t1=None):
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                t = float(r["t"])
                row = (t, float(r["pos_x"]), float(r["pos_y"]), float(r["pos_z"]), float(r["heading"]),
                       int(float(r["frame"])), int(float(r.get("third", 0) or 0)),
                       int(float(r.get("weapon_out", 0) or 0)), int(float(r.get("aim_on", 0) or 0)))
            except (ValueError, KeyError):
                continue
            if (t0 is None or t >= t0) and (t1 is None or t <= t1):
                rows.append(row)
    return rows


def speeds(rows):
    """Per row: horizontal speed (units/s) and direction of travel (radians, the game's heading
    convention: 0 is +y, positive toward +x), from the step since the row before."""
    out = [(0.0, None)]
    for a, b in zip(rows, rows[1:]):
        dt = b[0] - a[0]
        dx, dy = b[1] - a[1], b[2] - a[2]
        if dt <= 0 or dt > 0.25:           # a load, a pause or a gap in the log
            out.append((0.0, None))
            continue
        v = math.hypot(dx, dy) / dt
        out.append((v, math.atan2(dx, dy) if v > 1.0 else None))
    return out


def wrap(a):
    return (a + math.pi) % (2 * math.pi) - math.pi


def crossing(ts, vs, level, rising):
    """Time at which the speed first passes `level`, interpolated between frames."""
    for i in range(1, len(vs)):
        a, b = vs[i - 1], vs[i]
        if (rising and a < level <= b) or (not rising and a > level >= b):
            if b == a:
                return ts[i]
            return ts[i - 1] + (ts[i] - ts[i - 1]) * (level - a) / (b - a)
    return None


def find_runs(rows, sp, min_speed, min_len):
    runs, start = [], None
    for i, (v, _d) in enumerate(sp):
        moving = v >= min_speed
        if moving and start is None:
            start = i
        elif not moving and start is not None:
            if rows[i - 1][0] - rows[start][0] >= min_len:
                runs.append((start, i - 1))
            start = None
    if start is not None and rows[-1][0] - rows[start][0] >= min_len:
        runs.append((start, len(rows) - 1))
    return runs


def cmd_runs(a):
    rows = load(a.csv, a.t_from, a.t_to)
    if len(rows) < 3:
        raise SystemExit("no rows in that range")
    sp = speeds(rows)
    dts = [b[0] - a_[0] for a_, b in zip(rows, rows[1:]) if 0 < b[0] - a_[0] < 0.25]
    print(f"{len(rows)} rows, t {rows[0][0]:.2f} to {rows[-1][0]:.2f} s, median frame time "
          f"{statistics.median(dts) * 1000:.2f} ms")
    print("start_t  len_s  view  wpn aim  steady_u/s  m/s   rise_s  fall_s  stop_units  stop_m  "
          "travel-heading_deg(median,max)  heading_turn_deg")
    for i0, i1 in find_runs(rows, sp, a.min_speed, a.min_len):
        lo, hi = max(0, i0 - 30), min(len(rows) - 1, i1 + 30)
        ts = [r[0] for r in rows[lo:hi + 1]]
        vs = [s[0] for s in sp[lo:hi + 1]]
        mid = [s[0] for s in sp[i0 + (i1 - i0) // 4: i1 - (i1 - i0) // 4 + 1]] or [s[0] for s in sp[i0:i1 + 1]]
        steady = statistics.median(mid)
        k0, k1 = i0 - lo, i1 - lo
        r10 = crossing(ts[:k0 + 40], vs[:k0 + 40], 0.1 * steady, True)
        r90 = crossing(ts[:k1 + 1], vs[:k1 + 1], 0.9 * steady, True)
        # the fall: search backwards from the end for the last time the speed was at 90 %
        f90 = f10 = None
        f90_i = 0
        for j in range(len(vs) - 1, 0, -1):
            if vs[j - 1] >= 0.9 * steady > vs[j] and f90 is None:
                f90 = ts[j - 1] + (ts[j] - ts[j - 1]) * (vs[j - 1] - 0.9 * steady) / (vs[j - 1] - vs[j])
                f90_i = j - 1
                break
        if f90 is not None:
            f10 = crossing(ts[f90_i:], vs[f90_i:], 0.1 * steady, False)
        stop_units = None
        if f90 is not None:
            x0, y0 = rows[lo + f90_i][1], rows[lo + f90_i][2]
            x1, y1 = rows[hi][1], rows[hi][2]
            stop_units = math.hypot(x1 - x0, y1 - y0)
        offs = [abs(math.degrees(wrap(sp[i][1] - rows[i][4]))) for i in range(i0, i1 + 1) if sp[i][1] is not None]
        turn = math.degrees(sum(wrap(rows[i + 1][4] - rows[i][4]) for i in range(i0, i1)))
        r = rows[i0 + (i1 - i0) // 2]
        fmt = lambda v, p="%.3f": (p % v) if v is not None else "  -  "
        print("%7.2f  %5.2f  %s  %d   %d   %9.1f  %5.2f  %s  %s  %s  %s  %6.1f %6.1f  %8.1f" % (
            rows[i0][0], rows[i1][0] - rows[i0][0], "3rd " if r[6] else "1st ", r[7], r[8], steady,
            steady * UNIT_M,
            fmt(r90 - r10 if r10 is not None and r90 is not None else None),
            fmt(f10 - f90 if f10 is not None and f90 is not None else None),
            fmt(stop_units, "%8.1f"), fmt(stop_units * UNIT_M if stop_units is not None else None, "%5.2f"),
            statistics.median(offs) if offs else float("nan"), max(offs) if offs else float("nan"), turn))


def cmd_profile(a):
    rows = load(a.csv, a.at - a.span, a.at + a.span)
    sp = speeds(rows)
    print("t        frame   speed_u/s  m/s    travel_deg  heading_deg  3rd wpn aim")
    for r, (v, d) in zip(rows, sp):
        print("%8.3f %6d  %8.1f  %5.2f  %s  %10.1f   %d   %d   %d" % (
            r[0], r[5], v, v * UNIT_M, ("%9.1f" % math.degrees(d)) if d is not None else "     -   ",
            math.degrees(r[4]), r[6], r[7], r[8]))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("runs")
    s.add_argument("csv")
    s.add_argument("--from", dest="t_from", type=float)
    s.add_argument("--to", dest="t_to", type=float)
    s.add_argument("--min-speed", type=float, default=20.0, help="units per second that count as moving")
    s.add_argument("--min-len", type=float, default=0.5, help="shortest stretch listed, seconds")
    s.set_defaults(fn=cmd_runs)
    s = sub.add_parser("profile")
    s.add_argument("csv")
    s.add_argument("--at", type=float, required=True)
    s.add_argument("--span", type=float, default=0.5)
    s.set_defaults(fn=cmd_profile)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
