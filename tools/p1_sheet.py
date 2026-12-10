"""The review sheet of P1 (plugin version 9, the aim camera in power armor; docs/feature-plan.md, P1 item 5).

    python tools/p1_sheet.py

Reads reference/wildcard/p1/*.png (this take) and reference/wildcard/s6/pa/*.png (candidate B and the old
camera, 2026-11-27) and writes reference/wildcard/p1/p1_review.jpg. Rows: pistol aim, rifle aim, rest, and the
shot test (the middle 640x360 of each picture after the shots, at full size, with the hole ringed in red).
"""
from pathlib import Path

from PIL import Image, ImageDraw

from s2b_sheets import sheet

ROOT = Path(__file__).resolve().parent.parent / "reference" / "wildcard"
P1, S6 = ROOT / "p1", ROOT / "s6" / "pa"
CELL = (640, 360)
# hole centres found by tools/wc_p1_holes.py (full-size pixels)
HOLES = {"pa_rifle_5_after": (797, 530), "pa_off_rifle_3_after": (973, 544),
         "pa_s38_d110_rifle_3_after": (955, 540), "pa_s70_d45_rifle_3_after": (722, 546),
         "suit_rifle_3_after": (958, 533)}


def load(item):
    path, mode = item
    im = Image.open(path).convert("RGB")
    if mode == "whole":
        return im.resize(CELL, Image.LANCZOS)
    w, h = im.size
    box = (w // 2 - CELL[0] // 2, h // 2 - CELL[1] // 2, w // 2 + CELL[0] // 2, h // 2 + CELL[1] // 2)
    crop = im.crop(box)
    hole = HOLES.get(path.stem)
    if hole:
        d = ImageDraw.Draw(crop)
        x, y = hole[0] - box[0], hole[1] - box[1]
        d.ellipse((x - 16, y - 16, x + 16, y + 16), outline=(255, 50, 50), width=3)
    return crop


def main():
    w = lambda p: (p, "whole")
    m = lambda p: (p, "middle")
    rows = [
        ("Pistol aim", [(w(P1 / "pa_pistol_aim.png"), "T-45d, version 9 (side 70, distance 110)"),
                        (w(S6 / "pa_pistol_d110_s70_hm15.png"), "T-45d, candidate B (S6, by INI)"),
                        (w(P1 / "pa2_pistol_aim.png"), "T-45d, version 9, open ground"),
                        (w(P1 / "suit_pistol_aim.png"), "Jumpsuit, open ground (38, 45)")]),
        ("Rifle aim", [(w(P1 / "pa_rifle_aim.png"), "T-45d, version 9 (side 70, distance 110)"),
                       (w(S6 / "pa_rifle_d110_s70.png"), "T-45d, candidate B (S6, by INI)"),
                       (w(P1 / "pa2_rifle_aim.png"), "T-45d, version 9, open ground"),
                       (w(P1 / "suit_rifle_aim.png"), "Jumpsuit, open ground (38, 45)")]),
        ("Rest", [(w(P1 / "pa2_pistol_rest.png"), "T-45d, pistol"),
                  (w(P1 / "suit_pistol_rest.png"), "Jumpsuit, pistol"),
                  (w(P1 / "pa2_rifle_rest.png"), "T-45d, rifle"),
                  (w(P1 / "suit_rifle_rest.png"), "Jumpsuit, rifle")]),
        ("Shots\n(about 4 m,\nrifle)", [(m(P1 / "pa_rifle_5_after.png"), "T-45d, side 70, distance 110: 5 shots, 3.6 deg left"),
                   (m(P1 / "pa_s70_d45_rifle_3_after.png"), "T-45d, side 70, distance 45: 3 shots, 5.2 deg left"),
                   (m(P1 / "pa_s38_d110_rifle_3_after.png"), "T-45d, side 38, distance 110: 3 shots, on"),
                   (m(P1 / "suit_rifle_3_after.png"), "Jumpsuit, side 38, distance 45: 3 shots, on")]),
    ]
    sheet(rows, CELL, P1 / "p1_review.png",
          "P1: plugin version 9 in power armor (2026-11-27). Red ring: the new bullet hole; the crosshair is the "
          "picture's centre.", load)
    im = Image.open(P1 / "p1_review.png")
    im.save(P1 / "p1_review.jpg", quality=88)
    (P1 / "p1_review.png").unlink()
    print(P1 / "p1_review.jpg", im.size)


if __name__ == "__main__":
    main()
