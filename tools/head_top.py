r"""The top of the player's hair in a full-size third-person picture (P3, version 16's take).

    python tools/head_top.py <picture.png> [...] [--x0 120 --x1 620] [--crop out_dir]

The hair of the copy's character is olive yellow, dark brown in shadow: red over green over blue with blue
under 0.52 of red. The sky
is blue and the rocks are tan (blue about 0.65 to 0.75 of red), so neither passes. A row counts as hair when at
least --min-run pixels in a row between --x0 and --x1 pass. Prints the first such row from the top (the head
top's y; the picture's top edge is 0) and the hair's left and right x on that row. --crop writes the region
around it, twice enlarged with a line every 20 px and a red line at the found row, for a check by eye.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw


def hair_mask(a: np.ndarray) -> np.ndarray:
    r, g, b = (a[..., i].astype(np.int32) for i in range(3))
    return (r >= 18) & (r <= 235) & (g <= r + 5) & (g >= r * 0.75) & (b * 100 < r * 52)


def longest_run(row: np.ndarray) -> tuple[int, int, int]:
    best, start, cur_s, n = (0, -1, -1), -1, -1, 0
    for i, v in enumerate(row):
        if v:
            if n == 0:
                cur_s = i
            n += 1
            if n > best[0]:
                best = (n, cur_s, i)
        else:
            n = 0
    return best


def head_top(path: Path, x0: int, x1: int, min_run: int, y_max: int):
    a = np.asarray(Image.open(path).convert("RGB"))
    m = hair_mask(a[:y_max, x0:x1])
    for y in range(m.shape[0]):
        n, s, e = longest_run(m[y])
        if n >= min_run:
            return y, x0 + s, x0 + e
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pictures", nargs="+", type=Path)
    p.add_argument("--x0", type=int, default=120)
    p.add_argument("--x1", type=int, default=620)
    p.add_argument("--min-run", type=int, default=12)
    p.add_argument("--y-max", type=int, default=700)
    p.add_argument("--crop", type=Path)
    a = p.parse_args()
    for pic in a.pictures:
        res = head_top(pic, a.x0, a.x1, a.min_run, a.y_max)
        if res is None:
            print(f"{pic.name}: no hair row above y {a.y_max}")
            continue
        y, xl, xr = res
        print(f"{pic.name}: head top y {y} (hair x {xl} to {xr})")
        if a.crop:
            a.crop.mkdir(parents=True, exist_ok=True)
            im = Image.open(pic).convert("RGB")
            top = max(0, y - 80)
            box = (a.x0, top, a.x1, min(im.height, top + 260))
            c = im.crop(box).resize(((box[2] - box[0]) * 2, (box[3] - box[1]) * 2), Image.NEAREST)
            d = ImageDraw.Draw(c)
            for gy in range((20 - top % 20) % 20, box[3] - box[1], 20):
                d.line([(0, gy * 2), (c.width, gy * 2)], fill=(255, 255, 255), width=1)
                d.text((2, gy * 2 + 1), str(top + gy), fill=(255, 255, 255))
            d.line([(0, (y - top) * 2), (c.width, (y - top) * 2)], fill=(255, 0, 0), width=1)
            c.save(a.crop / f"{pic.stem}_head.png")


if __name__ == "__main__":
    main()
