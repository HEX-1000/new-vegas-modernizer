"""Stops and starts of step M2 from frame logs with the [Weight] columns (mv_v, mv_w, mv_state).

    python tools/m2_table.py <take-frames.csv> [...]

Stop: from the first row with mv_state 5 (the kept direction) to the first row after it with another state.
Reports the speed at its start, the time and units from that row to the end, and the time and units for
mv_v from 90 to 10 % of the start speed. Start: from the first row with mv_w > 0 after a row with
mv_w = 0, mv_v from 10 to 90 % of the largest mv_w of the next 3 s (a sprint start is read to its first
plateau of 90 % of mv_w).
"""
import csv
import math
import sys


def load(path):
    with open(path, newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [r for r in rows if r.get("frame", "").isdigit() and r.get("mv_v") not in (None, "")]


def f(r, k):
    return float(r[k])


def dist(a, b):
    return math.hypot(f(b, "pos_x") - f(a, "pos_x"), f(b, "pos_y") - f(a, "pos_y"))


def cross(rows, i0, i1, lo, hi, falling):
    """First rows between i0 and i1 where mv_v passes hi then lo (falling) or lo then hi (rising)."""
    a = b = None
    for i in range(i0, i1 + 1):
        v = f(rows[i], "mv_v")
        if falling:
            if a is None and v <= hi:
                a = i
            if a is not None and v <= lo:
                b = i
                break
        else:
            if a is None and v >= lo:
                a = i
            if a is not None and v >= hi:
                b = i
                break
    return a, b


def stops(rows):
    out = []
    i = 0
    while i < len(rows):
        if rows[i]["mv_state"] == "5" and (i == 0 or rows[i - 1]["mv_state"] != "5"):
            j = i
            while j < len(rows) and rows[j]["mv_state"] == "5":
                j += 1
            v0 = f(rows[max(i - 1, 0)], "mv_v")
            if v0 > 30:
                a, b = cross(rows, i, min(j, len(rows) - 1), 0.1 * v0, 0.9 * v0, True)
                t90 = (f(rows[b], "t") - f(rows[a], "t"), dist(rows[a], rows[b])) if a is not None and b is not None else (float("nan"),) * 2
                out.append((v0, f(rows[min(j, len(rows) - 1)], "t") - f(rows[i], "t"), dist(rows[i], rows[min(j, len(rows) - 1)]), *t90))
            i = j
        else:
            i += 1
    return out


def starts(rows):
    out = []
    i = 1
    while i < len(rows):
        if f(rows[i], "mv_w") > 0 and f(rows[i - 1], "mv_w") == 0 and f(rows[i], "mv_v") < 30:
            t0 = f(rows[i], "t")
            end = i
            while end < len(rows) and f(rows[end], "t") - t0 < 3.0 and f(rows[end], "mv_w") > 0:
                end += 1
            w = max(f(r, "mv_w") for r in rows[i:end])
            run = [r for r in rows[i:end] if f(r, "mv_w") >= 0.9 * w]
            target = w if w < 300 else 266.0
            a, b = cross(rows, i, end - 1, 0.1 * target, 0.9 * target, False)
            if a is not None and b is not None:
                out.append((w, f(rows[b], "t") - f(rows[a], "t"), dist(rows[a], rows[b])))
            i = end
        else:
            i += 1
    return out


for p in sys.argv[1:]:
    rows = load(p)
    print(p)
    for v0, t, d, t90, d90 in stops(rows):
        print(f"  stop from {v0:6.1f} u/s: {t:.3f} s, {d:6.1f} units to the end; 90 to 10 %: {t90:.3f} s, {d90:5.1f} units")
    for w, t, d in starts(rows):
        print(f"  start, want {w:6.1f} u/s: 10 to 90 % of {min(w, 266) if w > 300 else w:.0f} in {t:.3f} s, {d:5.1f} units")
