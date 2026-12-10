"""Sprint numbers from a frame log with the [Weight] columns: the engine's run speed (spd_run) by time, and
mv_v's times from the first frame with a wanted speed to 266 u/s, to 90 % of the sprint and to the full sprint.

    python tools/s3_sprint.py <take-frames.csv> [...]
"""
import csv
import sys


def main():
    for path in sys.argv[1:]:
        with open(path, newline="") as fh:
            rows = [r for r in csv.DictReader(fh) if r.get("frame", "").isdigit() and r.get("mv_v")]
        print(path)
        prev = None
        for r in rows:
            v = round(float(r["spd_run"]), 2)
            if v != prev:
                print(f"  t {float(r['t']):8.3f}  spd_run {v:7.2f}  mv_w {float(r['mv_w']):7.2f}  mv_v {float(r['mv_v']):7.2f}")
                prev = v
        i0 = next((i for i, r in enumerate(rows) if float(r["mv_w"]) > 0), None)
        if i0 is None:
            continue
        t0 = float(rows[i0]["t"])
        ws = [round(float(r["mv_w"]), 2) for r in rows if float(r["mv_w"]) > 300]
        top = max(set(ws), key=ws.count) if ws else max(float(r["mv_w"]) for r in rows)   # the sprint's usual value
        for label, level in (("266", 266.0), ("90 % of the sprint", 0.9 * top), ("the full sprint", top - 0.5)):
            hit = next((r for r in rows[i0:] if float(r["mv_v"]) >= level), None)
            print(f"  mv_v reaches {label} ({level:.1f}) after "
                  + (f"{float(hit['t']) - t0:.3f} s" if hit else "never"))


if __name__ == "__main__":
    main()
