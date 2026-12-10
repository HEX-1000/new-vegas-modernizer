"""Motion onset of a take clip by frame difference: the first frame after --from whose mean absolute difference
to the frame before (grey, 160x90) is over --level times the median of the still frames before it.

    python tools/clip_onset.py <clip.mp4> [...] [--from S] [--to S] [--level 4]

Used to line up takes side by side (review videos): the camera follows the player, so the picture starts to
change in the frame in which the player starts to move.
"""
import argparse
import subprocess

import numpy as np

W, H = 160, 90


def frames(path: str, t0: float, t1: float) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", str(t0), "-t", str(t1 - t0),
                          "-i", path, "-vf", f"scale={W}:{H},format=gray", "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clips", nargs="+")
    p.add_argument("--from", dest="t0", type=float, default=0.0)
    p.add_argument("--to", dest="t1", type=float, default=4.0)
    p.add_argument("--level", type=float, default=4.0)
    p.add_argument("--fps", type=float, default=60.0)
    a = p.parse_args()
    for c in a.clips:
        f = frames(c, a.t0, a.t1)
        d = np.abs(np.diff(f, axis=0)).mean(axis=(1, 2))
        base = np.median(d[:20]) + 0.05
        hit = next((i for i in range(20, len(d)) if d[i] > a.level * base), None)
        t = a.t0 + (hit + 1) / a.fps if hit is not None else float("nan")
        print(f"{c}: onset {t:.3f} s (still level {base:.2f}, at onset {d[hit] if hit is not None else 0:.2f})")


if __name__ == "__main__":
    main()
