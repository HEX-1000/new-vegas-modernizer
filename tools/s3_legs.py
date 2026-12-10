"""Per-leg speeds by key direction from a frame log with the [Weight] columns (port step S3, item 4).

    python tools/s3_legs.py <take-frames.csv> [...] [--release]

A leg is a run of rows with the same direction bits in the word the keys give (mv_in & 0x0F: 1 forward,
2 back, 4 left, 8 right) and a wanted speed. For each leg: the direction, the plugin's wanted and current
speed (mv_w, mv_v; median of the steady part), the measured speed over the ground in that part (position over
time, rows from 0.6 s after the leg's start to its end) and that over mv_v, and the angle between the travel
and the heading. --release also prints the measured speed frame by frame from 0.2 s before to 0.6 s after
each leg's end, with mv_v and mv_state: does the speed jump when the keys are released?
"""
import csv
import math
import statistics
import sys

DIRS = {1: "W", 2: "S", 4: "A", 8: "D", 5: "W+A", 9: "W+D", 6: "S+A", 10: "S+D"}


def load(path):
    with open(path, newline="") as fh:
        return [r for r in csv.DictReader(fh) if r.get("frame", "").isdigit() and r.get("mv_in")]


def f(r, k):
    return float(r[k])


def bits(r):
    return int(r["mv_in"], 16) & 0x0F


def speed(a, b):
    dt = f(b, "t") - f(a, "t")
    return math.hypot(f(b, "pos_x") - f(a, "pos_x"), f(b, "pos_y") - f(a, "pos_y")) / dt if dt > 0 else float("nan")


def travel_angle(a, b):
    dx, dy = f(b, "pos_x") - f(a, "pos_x"), f(b, "pos_y") - f(a, "pos_y")
    trav = math.degrees(math.atan2(dx, dy)) % 360          # 0 north, 90 east, as the game's heading
    head = math.degrees(f(a, "heading")) % 360
    return (trav - head + 180) % 360 - 180


OFF = "--off" in sys.argv   # [Weight] off: mv_w and mv_v stay 0; use the engine's speed for the gait bit


def want(r):
    if not OFF:
        return f(r, "mv_w")
    return f(r, "spd_run") if int(r["mv_in"], 16) & 0x200 else f(r, "spd_walk")


def cur(r):
    return want(r) if OFF else f(r, "mv_v")


def legs(rows):
    out = []
    i = 0
    while i < len(rows):
        d = bits(rows[i])
        if d and want(rows[i]) > 0:
            j = i
            while j < len(rows) and bits(rows[j]) == d and want(rows[j]) > 0:
                j += 1
            out.append((d, i, j - 1))
            i = j
        else:
            i += 1
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    release = "--release" in sys.argv
    for path in args:
        rows = load(path)
        print(path)
        print("  start_t  keys  len_s  aim  mv_w    mv_v    ground  ground/mv_v  travel-heading")
        for d, i, j in legs(rows):
            t0 = f(rows[i], "t")
            if f(rows[j], "t") - t0 < 1.0:
                continue
            k = next(n for n in range(i, j + 1) if f(rows[n], "t") - t0 >= 0.6)
            part = rows[k:j + 1]
            w = statistics.median(want(r) for r in part)
            v = statistics.median(cur(r) for r in part)
            g = speed(part[0], part[-1])
            print(f"  {t0:8.2f}  {DIRS.get(d, hex(d)):4s}  {f(rows[j], 't') - t0:5.2f}  {rows[k]['aim_flag']:>3s}  "
                  f"{w:6.1f}  {v:6.1f}  {g:6.1f}  {g / v if v else float('nan'):6.3f}  {travel_angle(part[0], part[-1]):7.1f}")
            if release:
                tend = f(rows[j], "t")
                sel = [n for n in range(max(0, j - 30), min(len(rows) - 1, j + 60))
                       if -0.2 <= f(rows[n], "t") - tend <= 0.6]
                for n in sel[1:]:
                    print(f"      {f(rows[n], 't') - tend:+6.3f}  state {rows[n]['mv_state']}  in {rows[n]['mv_in']}  "
                          f"out {rows[n]['mv_out']}  mv_v {f(rows[n], 'mv_v'):6.1f}  ground {speed(rows[n - 1], rows[n]):6.1f}")


if __name__ == "__main__":
    main()
