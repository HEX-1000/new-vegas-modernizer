"""One picture that compares the same moment of the same take across configurations.

    python tools/cmp_strip.py <take> <clip_time_s> <out.png> [--configs vanilla,wea,diamove,wea-diamove]
        [--step 6] [--n 8] [--crop X:Y:W:H] [--width 250]

One row per configuration, in the order given: <n> frames of
reference/fnv/probe/move/<configuration>/<take>.mp4 from <clip_time_s>, every <step> frames (the clips are
60 fps), cropped and scaled. Times are clip times; in a take of `fnv_drive.py move` the script starts about
0.7 s after the recording, so a step at script time T is at clip time T + 0.7.
Needs only ffmpeg.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "reference" / "fnv" / "probe" / "move"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("take")
    p.add_argument("time", type=float)
    p.add_argument("out")
    p.add_argument("--configs", default="vanilla,wea,diamove,wea-diamove")
    p.add_argument("--step", type=int, default=6)
    p.add_argument("--n", type=int, default=8)
    p.add_argument("--crop", default="450:150:700:750", help="X:Y:W:H in clip pixels")
    p.add_argument("--width", type=int, default=250)
    a = p.parse_args()
    x, y, w, h = (int(v) for v in a.crop.split(":"))
    configs = a.configs.split(",")
    with tempfile.TemporaryDirectory() as td:
        rows = []
        for k, c in enumerate(configs):
            clip = ROOT / c / f"{a.take}.mp4"
            row = str(Path(td) / f"row{k}.png")
            vf = (f"select=not(mod(n\\,{a.step})),crop={w}:{h}:{x}:{y},scale={a.width}:-2,"
                  f"tile={a.n}x1")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{a.time:.3f}",
                            "-i", str(clip), "-vf", vf, "-fps_mode", "vfr", "-frames:v", "1", row], check=True)
            rows.append(row)
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
        for r in rows:
            cmd += ["-i", r]
        if len(rows) > 1:
            cmd += ["-filter_complex", f"vstack=inputs={len(rows)}"]
        cmd += ["-frames:v", "1", a.out]
        subprocess.run(cmd, check=True)
    print(a.out, "rows:", ", ".join(configs), f"from {a.time:.2f} s, every {a.step / 60:.3f} s")


if __name__ == "__main__":
    main()
