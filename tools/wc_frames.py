"""Readings of an NVCombat frame log for the FNV Wild Card port steps (docs/wildcard-port.md, S1 item 3).

    python tools/wc_frames.py <NVCombat_frames.csv> [--from T] [--to T]

Prints, over the rows in the world (not the main menu): fov_base and fov_engine by view (third / first
person, Pip-Boy, dialogue), gs_pos_x, gs_pos_z and chase in third person, the aim episodes (rises of
aim_flag) with the time from the rise of each of the three signal candidates (sig_flag, sig_node,
sig_fov) and of the engine's FOV change, mv_calls per row, and dt_raw (median, p99, largest with its t).
T is the frame log's own t (seconds since the game's start of logging).
"""
import argparse
import statistics
from collections import Counter


def num(s: str) -> float:
    try:
        return float(s)
    except ValueError:
        return float("nan")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv")
    p.add_argument("--from", dest="t0", type=float)
    p.add_argument("--to", dest="t1", type=float)
    a = p.parse_args()
    with open(a.csv, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        ix = {n: i for i, n in enumerate(head)}
        rows = []
        for line in fh:
            c = line.rstrip("\n").split(",")
            if len(c) != len(head):
                continue
            t = num(c[ix["t"]])
            if (a.t0 is not None and t < a.t0) or (a.t1 is not None and t > a.t1):
                continue
            rows.append(c)
    g = lambda r, k: r[ix[k]]
    world = [r for r in rows if g(r, "have_cam") == "1"]
    print(f"rows {len(rows)}, with a camera {len(world)}, t {g(rows[0], 't')} .. {g(rows[-1], 't')}")

    def view(r):
        if g(r, "pip") not in ("0", ""):
            return "Pip-Boy"
        if g(r, "dialog") not in ("0", ""):
            return "dialogue"
        return "third" if g(r, "third") == "1" else "first"

    def top(values, n=4):
        return ", ".join(f"{v} x{c}" for v, c in Counter(values).most_common(n))

    for k in ("fov_base", "fov_engine"):
        for v in ("third", "first", "Pip-Boy", "dialogue"):
            vals = [g(r, k) for r in world if view(r) == v]
            if vals:
                print(f"{k:11s} {v:9s} rows {len(vals):6d}: {top(vals)}")
    third = [r for r in world if view(r) == "third"]
    for k in ("gs_pos_x", "gs_pos_z", "chase"):
        print(f"{k:11s} third     : {top([g(r, k) for r in third])}")
    print(f"dialogue rows {sum(view(r) == 'dialogue' for r in world)}, Pip-Boy rows {sum(view(r) == 'Pip-Boy' for r in world)}")

    # aim episodes: rises of aim_flag; for each, when each candidate and the engine's FOV first change
    print("aim episodes (t of the aim_flag rise; seconds to the rise of sig_flag, sig_node, sig_fov; "
          "fov_engine before -> lowest within 1 s, seconds to the first change; view; wpn_class):")
    prev = "0"
    for i, r in enumerate(world):
        cur = g(r, "aim_flag")
        if cur == "1" and prev != "1":
            t = num(g(r, "t"))
            win = [x for x in world[max(0, i - 30):i + 90] if abs(num(g(x, "t")) - t) <= 1.0]
            out = []
            for s in ("sig_flag", "sig_node", "sig_fov"):
                rise = next((num(g(x, "t")) - t for x in win if g(x, s) == "1"), None)
                out.append("-" if rise is None else f"{rise:+.3f}")
            f0 = num(g(world[i - 1], "fov_engine")) if i else float("nan")
            after = [x for x in win if num(g(x, "t")) >= t]
            low = min((num(g(x, "fov_engine")) for x in after), default=float("nan"))
            ch = next((num(g(x, "t")) - t for x in after if num(g(x, "fov_engine")) != f0), None)
            print(f"  t {t:8.3f}: {' '.join(out)}; fov {f0:.2f} -> {low:.2f}, "
                  f"{'-' if ch is None else f'{ch:+.3f}'}; {view(r)}; class {g(r, 'wpn_class')}")
        prev = cur

    print(f"mv_calls per row (in the world): {top([g(r, 'mv_calls') for r in world], 6)}")
    dts = [(num(g(r, "dt_raw")), num(g(r, "t"))) for r in world]
    ms = sorted(d * 1000 for d, _ in dts)
    big = max(dts)
    q = statistics.quantiles(ms, n=100)
    print(f"dt_raw: median {statistics.median(ms):.2f} ms, p99 {q[98]:.2f}, largest {big[0] * 1000:.2f} at t {big[1]:.3f}, "
          f"over 25 ms {sum(m > 25 for m in ms)}, over 33.4 ms {sum(m > 33.4 for m in ms)}")


if __name__ == "__main__":
    main()
