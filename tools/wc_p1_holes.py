r"""Find new bullet holes between a before and an after picture (wc_p1_shot.py) and their offset from the
picture's centre (the crosshair).

    python tools/wc_p1_holes.py <before.png> <after.png> <out.png> [--box x0 y0 x1 y1] [--thr 35] [--min 6]

Only the box is searched (default: the middle of the picture, away from the character and the HUD). A hole
is a group of at least --min pixels that got darker by more than --thr grey levels. Writes a side-by-side
close-up with the holes ringed in red and the centre in green, and prints each hole's centre, size and offset
in pixels and in degrees (from the FOV in the frame log row, fov_out, given as --fov).

FNV's FOV number is the horizontal angle of a 4:3 picture (docs/camera-design.md, "Engine facts used"), so the
focal length in pixels comes from the picture's height: (H / 2) / (0.75 * tan(fov / 2)). Until 2026-11-27 this
tool took the number as the horizontal angle of the 16:9 picture; the degrees it printed for P1's first take
were 0.75 times the true ones (3.6 printed for 4.8, 5.2 for 6.9).
"""
import argparse
import math

from PIL import Image, ImageChops, ImageDraw


def blobs(mask, w, h):
    seen = set()
    out = []
    for y in range(h):
        for x in range(w):
            if not mask[y * w + x] or (x, y) in seen:
                continue
            stack, pts = [(x, y)], []
            seen.add((x, y))
            while stack:
                cx, cy = stack.pop()
                pts.append((cx, cy))
                for nx, ny in ((cx + 1, cy), (cx - 1, cy), (cx, cy + 1), (cx, cy - 1)):
                    if 0 <= nx < w and 0 <= ny < h and mask[ny * w + nx] and (nx, ny) not in seen:
                        seen.add((nx, ny))
                        stack.append((nx, ny))
            out.append(pts)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("out")
    p.add_argument("--box", type=int, nargs=4, default=[560, 120, 1500, 760])
    p.add_argument("--thr", type=int, default=35)
    p.add_argument("--min", type=int, default=6)
    p.add_argument("--fov", type=float, default=40.4263)
    a = p.parse_args()
    b = Image.open(a.before).convert("RGB")
    f = Image.open(a.after).convert("RGB")
    W, H = b.size
    x0, y0, x1, y1 = a.box
    gb = b.convert("L").crop(a.box)
    gf = f.convert("L").crop(a.box)
    darker = ImageChops.subtract(gb, gf)  # before minus after: positive where the after picture is darker
    w, h = darker.size
    mask = [v > a.thr for v in darker.tobytes()]
    focal = (H / 2) / (0.75 * math.tan(math.radians(a.fov / 2)))
    cx, cy = W / 2, H / 2
    holes = []
    for pts in blobs(mask, w, h):
        if len(pts) < a.min:
            continue
        hx = sum(p[0] for p in pts) / len(pts) + x0
        hy = sum(p[1] for p in pts) / len(pts) + y0
        holes.append((hx, hy, len(pts)))
    holes.sort()
    for hx, hy, n in holes:
        dx, dy = hx - cx, hy - cy
        print(f"hole at ({hx:.0f}, {hy:.0f}), {n} px: {dx:+.0f} px across ({math.degrees(math.atan(dx / focal)):+.2f} deg), "
              f"{dy:+.0f} px down ({math.degrees(math.atan(dy / focal)):+.2f} deg)")
    if holes:
        mx = sum(h[0] for h in holes) / len(holes) - cx
        my = sum(h[1] for h in holes) / len(holes) - cy
        print(f"mean of {len(holes)} holes: {mx:+.0f} px across ({math.degrees(math.atan(mx / focal)):+.2f} deg), "
              f"{my:+.0f} px down ({math.degrees(math.atan(my / focal)):+.2f} deg)")
    pair = Image.new("RGB", (2 * w, h))
    pair.paste(b.crop(a.box), (0, 0))
    after = f.crop(a.box)
    d = ImageDraw.Draw(after)
    for hx, hy, _ in holes:
        d.ellipse((hx - x0 - 14, hy - y0 - 14, hx - x0 + 14, hy - y0 + 14), outline=(255, 40, 40), width=3)
    d.line((cx - x0 - 20, cy - y0, cx - x0 + 20, cy - y0), fill=(40, 255, 40), width=2)
    d.line((cx - x0, cy - y0 - 20, cx - x0, cy - y0 + 20), fill=(40, 255, 40), width=2)
    pair.paste(after, (w, 0))
    pair.save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
