"""Sprint from standing for port step S3b (docs/wildcard-port.md, S3b item 3): mv_v's times from the first
frame with a wanted speed to the player's run speed at this Agility (not a fixed 266 as in s3_sprint.py), to
90 % of the sprint and to the full sprint, and the set of spd_run, mv_agi and mv_agi_acc in the take.

    python tools/s3b_sprint.py <take-frames.csv> [...]

The run speed is the take's smaller non-zero spd_run (the engine's run speed while not sprinting), the
sprint its larger one. "Full" is the first frame with mv_v within 0.5 u/s of the sprint, as s3_sprint.py
reads it.
"""
import csv
import sys


def read(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    for path in sys.argv[1:]:
        rows = read(path)
        runs = sorted({round(float(r["spd_run"]), 2) for r in rows if float(r["spd_run"]) > 0})
        run, sprint = runs[0], runs[-1]
        i0 = next(i for i, r in enumerate(rows) if float(r["mv_w"]) > 0)
        t0 = float(rows[i0]["t"])

        def first(cond):
            for r in rows[i0:]:
                if cond(float(r["mv_v"])):
                    return float(r["t"]) - t0
            return float("nan")

        print(path)
        print(f"  spd_run values {runs}; mv_agi {sorted({r.get('mv_agi', '-') for r in rows})}; "
              f"mv_agi_acc {sorted({r.get('mv_agi_acc', '-') for r in rows})}")
        print(f"  mv_v reaches the run speed {run:.1f} after {first(lambda v: v >= run - 0.05):.3f} s")
        print(f"  mv_v reaches 90 % of the sprint ({0.9 * sprint:.1f}) after {first(lambda v: v >= 0.9 * sprint):.3f} s")
        print(f"  mv_v reaches the full sprint ({sprint:.1f}) after {first(lambda v: v >= sprint - 0.5):.3f} s")


if __name__ == "__main__":
    main()
