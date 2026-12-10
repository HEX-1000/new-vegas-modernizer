r"""P4, version 17's take, item 3: the sheet of the four rest poses and the character's place in the rest stills.

    python tools/p4_sheet.py <poses dir> [--out sheet.png]
    python tools/p4_sheet.py <poses dir> --measure

<poses dir> holds h_<pose>_rest.png, p_<pose>_aim.png and r_<pose>_aim.png (tools/wc_p4_v17.py poses) for the
poses now, A, B and C. The sheet has a row per pose (rest, 9mm Pistol at aim, Varmint Rifle at aim) at 640x360,
with a red line at the suit's middle in the rest picture and a white line at the picture's centre.

--measure: the Vault 21 suit in a rest picture is blue (blue over red by 15 and over green), the ground and the
rocks are not; rows above 430 are left out (the sky). Prints the suit's left and right (2nd and 98th percentile
of its pixels' x) and their middle, how far that middle is left of the centre (960), the suit's width against
the pose `now`, and its top and bottom rows (rows with 12 or more suit pixels; in C the legs leave the picture
at the bottom, so the height is cut there). The pixels' median x lies left of the middle: the shaded right
side of the suit is too dark to pass.
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

POSES = ["now", "A", "B", "C"]
LABEL = {"now": "now 38 / -15 / 179", "A": "A 45 / -18 / 150", "B": "B 50 / -20 / 130", "C": "C 55 / -22 / 110"}


def suit(path: Path) -> dict | None:
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.int32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    m = (b > r + 15) & (b >= g) & (b < 235)
    m[:430] = False
    m[880:, :460] = False   # the HUD's corners
    m[880:, 1460:] = False
    ys, xs = np.nonzero(m)
    if len(xs) < 500:
        return None
    rows = np.nonzero(m.sum(axis=1) >= 12)[0]
    left, right = float(np.percentile(xs, 2)), float(np.percentile(xs, 98))
    return {"mid": (left + right) / 2, "median": float(np.median(xs)), "left": left, "right": right,
            "top": int(rows.min()), "bottom": int(rows.max()), "n": int(len(xs))}


def font(size: int):
    for name in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dir", type=Path)
    p.add_argument("--out", type=Path)
    p.add_argument("--measure", action="store_true")
    a = p.parse_args()
    found = {k: suit(a.dir / f"h_{k}_rest.png") for k in POSES}
    if a.measure:
        base = found["now"]
        for k in POSES:
            s = found[k]
            if not s:
                print(f"{k}: no suit found")
                continue
            h = s["bottom"] - s["top"]
            ratio = h / (base["bottom"] - base["top"]) if base else float("nan")
            wr = (s["right"] - s["left"]) / (base["right"] - base["left"]) if base else float("nan")
            print(f"{k}: middle x {s['mid']:.0f} ({960 - s['mid']:.0f} px left of the centre; pixel median "
                  f"{s['median']:.0f}), suit x {s['left']:.0f} to {s['right']:.0f} (width x {wr:.2f} against now), "
                  f"rows {s['top']} to {s['bottom']} ({h} px, x {ratio:.2f})")
        return
    W, H, top, lab = 640, 360, 44, 30
    sheet = Image.new("RGB", (lab * 0 + 3 * W + 4 * 8, top + 4 * (H + lab) + 8), (24, 24, 24))
    d = ImageDraw.Draw(sheet)
    f = font(22)
    for c, t in enumerate(["rest (holstered)", "9mm Pistol, full aim", "Varmint Rifle, full aim"]):
        d.text((8 + c * (W + 8), 10), t, fill=(235, 235, 235), font=f)
    for i, k in enumerate(POSES):
        y = top + i * (H + lab)
        d.text((8, y), LABEL[k], fill=(235, 235, 235), font=f)
        for c, name in enumerate([f"h_{k}_rest.png", f"p_{k}_aim.png", f"r_{k}_aim.png"]):
            src = a.dir / name
            if not src.exists():
                continue
            im = Image.open(src).convert("RGB")
            if c == 0:
                dd = ImageDraw.Draw(im)
                dd.line([(960, 0), (960, 1079)], fill=(255, 255, 255), width=3)
                if found[k]:
                    mx = found[k]["mid"]
                    dd.line([(mx, 0), (mx, 1079)], fill=(255, 40, 40), width=4)
            sheet.paste(im.resize((W, H), Image.LANCZOS), (8 + c * (W + 8), y + lab))
    out = a.out or a.dir / "sheet_poses.png"
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
