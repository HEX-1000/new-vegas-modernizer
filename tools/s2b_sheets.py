"""The two review sheets of port step S2b (docs/wildcard-port.md, S2b items 3 and 7).

    python tools/s2b_sheets.py <s2b dir>

Reads <s2b dir>/camera/*.png and <s2b dir>/crosshair/*.png (full size, from tools/wc_s2b.py) and writes
<s2b dir>/sheet1_camera.png and <s2b dir>/sheet2_crosshair.png. Sheet 1: whole pictures at 640x360, a row
per rest setting (rest, pistol aim, rifle aim) and two rows of zooms at R1. Sheet 2: the middle 480x270 of
each picture at full size (the crosshair is a few pixels wide), a row per setting (standing, aim, run),
then the holstered row.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BG = (24, 24, 24)
FG = (235, 235, 235)


def font(size: int):
    for name in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def sheet(rows, cell, out: Path, title: str, load):
    """rows: [(row label, [(picture or None, caption), ...]), ...]"""
    cols = max(len(r[1]) for r in rows)
    lw, cap, pad, th = 150, 30, 8, 48
    w = lw + cols * (cell[0] + pad) + pad
    h = th + len(rows) * (cell[1] + cap + pad) + pad
    im = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(im)
    d.text((pad, 10), title, fill=FG, font=font(26))
    f_lab, f_cap = font(24), font(19)
    y = th
    for label, cells in rows:
        d.text((pad, y + cell[1] // 2 - 12), label, fill=FG, font=f_lab)
        x = lw
        for pic, caption in cells:
            if pic is not None:
                im.paste(load(pic), (x, y))
            d.text((x + 4, y + cell[1] + 4), caption, fill=FG, font=f_cap)
            x += cell[0] + pad
        y += cell[1] + cap + pad
    im.save(out)
    print(out, im.size)


def main():
    base = Path(sys.argv[1])
    cam, cx = base / "camera", base / "crosshair"

    def whole(p: Path):
        return Image.open(p).convert("RGB").resize((640, 360), Image.LANCZOS)

    def middle(p: Path):
        im = Image.open(p).convert("RGB")
        w, h = im.size
        return im.crop((w // 2 - 240, h // 2 - 135, w // 2 + 240, h // 2 + 135))

    rest = {"R1": "38 / -15 / 179", "R2": "50 / -20 / 179", "R3": "63 / -21 / 179 (the list's)"}
    rows = []
    for r, vals in rest.items():
        rows.append((r, [(cam / f"rest_{r}.png", f"{r} rest, {vals}"),
                         (cam / f"aim_pistol_{r}_Zs.png", f"{r} pistol aim, FOV 50.2"),
                         (cam / f"aim_rifle_{r}_Zs.png", f"{r} rifle aim, FOV 40.4")]))
    rows.append(("R1 pistol", [(cam / "aim_pistol_R1_Zs.png", "start zoom 2.135: FOV 50.2"),
                               (cam / "aim_pistol_R1_Z2.png", "Z2 1.73: FOV 60.1"),
                               (cam / "aim_pistol_R1_Z1.png", "Z1 1.36: FOV 72.7")]))
    rows.append(("R1 rifle", [(cam / "aim_rifle_R1_Zs.png", "start zoom 2.716: FOV 40.4"),
                              (cam / "aim_rifle_R1_Z2.png", "Z2 2.41: FOV 45.1"),
                              (cam / "aim_rifle_R1_Z1.png", "Z1 1.73: FOV 60.1")]))
    sheet(rows, (640, 360), base / "sheet1_camera.png",
          "S2b sheet 1: third-person camera at FOV 90 (side / height / distance; aim zoom)", whole)

    def middle_inset(p: Path):
        """The middle 480 x 270 at full size, and to its right the middle 40 x 40 enlarged 4 times."""
        im = Image.open(p).convert("RGB")
        w, h = im.size
        cell = Image.new("RGB", (644, 270), BG)
        cell.paste(im.crop((w // 2 - 240, h // 2 - 135, w // 2 + 240, h // 2 + 135)), (0, 0))
        cell.paste(im.crop((w // 2 - 20, h // 2 - 20, w // 2 + 20, h // 2 + 20)).resize((160, 160), Image.NEAREST),
                   (484, 0))
        return cell

    old = base / "crosshair_sizes_not_applied"   # sizes still the list's 16-72 x 8 on the HUD
    rows = [("X0", [(cx / "X0_stand.png", "X0 the list's: lines 16-72 x 8"),
                    (cx / "X0_aim.png", "X0 full aim (dynamic lines)"),
                    (cx / "X0_run.png", "X0 running")]),
            ("X1", [(cx / "X1_stand.png", "X1 thin lines 8-24 x 3"),
                    (cx / "X1_aim.png", "X1 full aim (dynamic lines)"),
                    (cx / "X1_run.png", "X1 running")]),
            ("X2", [(cx / "X2_stand.png", "X2 thin lines 8-24 x 3"),
                    (cx / "X2_aim.png", "X2 full aim: dot (2), 1 pixel"),
                    (cx / "X2_run.png", "X2 running")]),
            ("X3", [(cx / "X3_stand.png", "X3 dot (2) at width 3: 1 pixel"),
                    (cx / "X3_aim.png", "X3 full aim"),
                    (cx / "X3_run.png", "X3 running")]),
            ("X3 w8", [(old / "X3_stand.png", "dot (2) at width 8: 5-pixel plus"),
                       (old / "X3_aim.png", "full aim"),
                       (old / "X3_run.png", "running")]),
            ("X6", [(cx / "X6_stand.png", "big dot (5) at width 8: 5 px round"),
                    (cx / "X6_aim.png", "X6 full aim"),
                    (None, "big dot at width 3 is 1 pixel too")]),
            ("no gun", [(cx / "holstered_mode7.png", "holstered, the list's (7)"),
                        (cx / "holstered_mode0.png", "holstered, none (0)"),
                        (cx / "fists_mode0.png", "fists, none (0)")]),
            ("no gun", [(cx / "grenade_mode0.png", "grenade, none (0)"),
                        (old / "fists_mode2.png", "fists, dot (2) at width 8"),
                        (cx / "fists_mode5_width8.png", "fists, big dot (5) at width 8")])]
    sheet(rows, (644, 270), base / "sheet2_crosshair.png",
          "S2b sheet 2: crosshair, middle of the screen at real size; beside it the centre x4", middle_inset)


if __name__ == "__main__":
    main()
