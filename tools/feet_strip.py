"""Close-up strips of the character around given moments of a clip, for judging the feet by eye.

    python tools/feet_strip.py <clip.mp4> <out.png> <label>:<time_s> [<label>:<time_s> ...]
        [--before 0.15] [--after 0.45] [--step 3] [--crop X:Y:W:H] [--width 300]

One row per moment: frames from <time - before> to <time + after>, every <step> frames (the clips are
60 fps), cropped to the character (default: the third-person rest camera of NVCombat at 1600x900) and
labelled with the time in the clip. Times are clip times; in a take of `fnv_drive.py move` the script starts
about 0.7 s after the recording.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("clip")
    p.add_argument("out")
    p.add_argument("moments", nargs="+")
    p.add_argument("--before", type=float, default=0.15)
    p.add_argument("--after", type=float, default=0.45)
    p.add_argument("--step", type=int, default=3)
    p.add_argument("--crop", default="400:330:480:570", help="X:Y:W:H in clip pixels")
    p.add_argument("--width", type=int, default=300)
    a = p.parse_args()
    x, y, w, h = (int(v) for v in a.crop.split(":"))
    rows = []
    with tempfile.TemporaryDirectory() as td:
        for k, spec in enumerate(a.moments):
            label, t = spec.rsplit(":", 1)
            t0 = max(0.0, float(t) - a.before)
            n = int(round((a.before + a.after) * 60 / a.step)) + 1
            pat = str(Path(td) / f"m{k}_%03d.png")
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", a.clip,
                            "-vf", f"select=not(mod(n\\,{a.step})),crop={w}:{h}:{x}:{y},scale={a.width}:-2",
                            "-fps_mode", "vfr", "-frames:v", str(n), pat], check=True)
            ims = [Image.open(f).convert("RGB") for f in sorted(Path(td).glob(f"m{k}_*.png"))]
            rows.append((label, t0, ims))
        cw, ch = rows[0][2][0].size
        cols = max(len(r[2]) for r in rows)
        sheet = Image.new("RGB", (cols * cw, len(rows) * (ch + 16)), "white")
        d = ImageDraw.Draw(sheet)
        for r, (label, t0, ims) in enumerate(rows):
            for c, im in enumerate(ims):
                px, py = c * cw, r * (ch + 16)
                d.text((px + 3, py + 2), f"{label} {t0 + c * a.step / 60:.2f} s" if c == 0 else f"{t0 + c * a.step / 60:.2f} s",
                       fill="black")
                sheet.paste(im, (px, py + 16))
        sheet.save(a.out)
        print(a.out, sheet.size)


if __name__ == "__main__":
    main()
