"""Count the pops of one sweep clip and cut a before/after picture pair at the strongest ones.

    python tools/lodpop_pairs.py <clip> <pop.csv> <out_dir> [--min 23] [--top 6]

<pop.csv> is the output of reference/wildcard/lod-pop/20261201/cam_pop.py for the same clip (columns t, dx,
worst_block, block_x). A pop event is a run of rows with worst_block >= --min that are less than 0.2 s apart;
its time is the row with the largest value. Prints one line with the clip's median and the number of events,
then one line per event. Writes <out_dir>/<clip name>_pairs.png: the top half of the frame 0.05 s before
(above) and 0.02 s after (below) each of the --top strongest events, in time order.

Frames are cut by time stamp, not by frame number: a capture that missed frames keeps its clock, and
cam_pop.py's t is that clock (checked on the record of 2026-12-01 at 14.367 s).
"""
import argparse
import csv
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path


def events(rows, floor):
    out, run = [], []
    for t, v in rows:
        if v < floor:
            continue
        if run and t - run[-1][0] >= 0.2:
            out.append(max(run, key=lambda r: r[1]))
            run = []
        run.append((t, v))
    if run:
        out.append(max(run, key=lambda r: r[1]))
    return out


def frame(clip, t, dest):
    vf = "crop=iw:ih/2:0:0,scale=1280:-2"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", str(clip),
                    "-frames:v", "1", "-vf", vf, str(dest)], check=True)
    return dest.exists()        # a time past the clip's end writes no file


def main():
    p = argparse.ArgumentParser()
    p.add_argument("clip", type=Path)
    p.add_argument("csv", type=Path)
    p.add_argument("out_dir", type=Path)
    p.add_argument("--min", type=float, default=23.0)
    p.add_argument("--top", type=int, default=6)
    a = p.parse_args()
    with open(a.csv, newline="") as fh:
        rows = [(float(r["t"]), float(r["worst_block"])) for r in csv.DictReader(fh)]
    if not rows:
        sys.exit("empty csv")
    ev = events(rows, a.min)
    med = statistics.median(v for _, v in rows)
    print(f"{a.clip.name}: {len(rows)} rows, median {med:.2f}, events >= {a.min:g}: {len(ev)}")
    for t, v in ev:
        print(f"  t {t:7.3f}  residual {v:6.2f}")
    top = sorted(sorted(ev, key=lambda r: -r[1])[:a.top])
    if not top:
        return
    a.out_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        cols = []
        for i, (t, _) in enumerate(top):
            before, after, col = (Path(tmp) / f"{i}{s}.png" for s in "abc")
            if not (frame(a.clip, t - 0.05, before) and frame(a.clip, t + 0.02, after)):
                print(f"  t {t:7.3f}: no frame (the clip ends there), left out of the pairs")
                continue
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(before), "-i", str(after),
                            "-filter_complex", "vstack", str(col)], check=True)
            cols.append(col)
        if not cols:
            return
        out = a.out_dir / f"{a.clip.stem}_pairs.png"
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        for c in cols:
            cmd += ["-i", str(c)]
        if len(cols) > 1:
            cmd += ["-filter_complex", f"vstack=inputs={len(cols)}"]
        subprocess.run(cmd + [str(out)], check=True)
    print(f"  pairs: {out}")


if __name__ == "__main__":
    main()
