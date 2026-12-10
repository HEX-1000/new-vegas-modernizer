"""The holes sheet of P1's second test (plugin version 10, the shot limit; docs/feature-plan.md, P1, "Second
test", item 6).

    python tools/p1b_sheet.py

Reads reference/wildcard/p1b/<case>_before.png, <case>_after.png and rows.csv, and writes
reference/wildcard/p1b/p1b_holes.jpg and p1b_holes.txt. One tile per case: the middle 640x400 of the picture
after the shots, full size, the crosshair in green, the new hole ringed in red, and a line with the outfit,
the limit, the wall's distance from the eye (from rows.csv: out to d30 minus aim_dist) and the hole's offset.
Holes are found as in tools/wc_p1_holes.py (darker by more than 35 grey levels, at least 6 pixels).
"""
import csv
import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont

from wc_p1_holes import blobs

P1B = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "p1b"
TILE = (640, 400)
LABEL = 64
# (case, file stem, search box): the box for F with limit 10 leaves out a spent casing in the air at (1124, 496)
CASES = [
    ("A", "A_pa_rifle_3m_60", (560, 120, 1500, 760)),
    ("B", "B_pa_rifle_3m_10", (560, 120, 1500, 760)),
    ("C", "C_pa_rifle_1p5m_60", (560, 120, 1500, 760)),
    ("D", "D_pa_rifle_6m_60", (560, 120, 1500, 760)),
    ("E", "E_pa_pistol_1p5m_60", (560, 120, 1500, 760)),
    ("F 10", "F_suit_rifle_1p2m_10", (560, 120, 1060, 760)),
    ("F 60", "F_suit_rifle_1p2m_60", (560, 120, 1500, 760)),
]


def rows():
    out = {}
    with open(P1B / "rows.csv", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out[r["picture"]] = r   # a later row of the same name wins (case B was taken twice)
    return out


def holes(before, after, box, fov):
    gb = before.convert("L").crop(box)
    ga = after.convert("L").crop(box)
    w, h = gb.size
    mask = [v > 35 for v in ImageChops.subtract(gb, ga).tobytes()]
    W, H = after.size
    focal = (H / 2) / (0.75 * math.tan(math.radians(fov / 2)))
    found = []
    for pts in blobs(mask, w, h):
        if len(pts) < 6:
            continue
        hx = sum(p[0] for p in pts) / len(pts) + box[0]
        hy = sum(p[1] for p in pts) / len(pts) + box[1]
        found.append((hx, hy, len(pts),
                      math.degrees(math.atan((hx - W / 2) / focal)), math.degrees(math.atan((hy - H / 2) / focal))))
    return found


def main():
    rr = rows()
    font = ImageFont.truetype("arial.ttf", 20)
    cols = 4
    n = len(CASES)
    sheet = Image.new("RGB", (cols * TILE[0], math.ceil(n / cols) * (TILE[1] + LABEL)), (24, 24, 24))
    lines = []
    for i, (case, stem, box) in enumerate(CASES):
        before = Image.open(P1B / f"{stem}_before.png").convert("RGB")
        after = Image.open(P1B / f"{stem}_after.png").convert("RGB")
        r = rr[f"{stem}_before"]
        fov = float(r["fov_out"])
        out = [float(r[k]) for k in ("out_x", "out_y", "out_z")]
        d30 = [float(r[k]) for k in ("d30_x", "d30_y", "d30_z")]
        eye = math.dist(out, d30) - float(r["aim_dist"])
        found = holes(before, after, box, fov)
        W, H = after.size
        crop_box = (W // 2 - TILE[0] // 2, H // 2 - TILE[1] // 2, W // 2 + TILE[0] // 2, H // 2 + TILE[1] // 2)
        tile = after.crop(crop_box)
        d = ImageDraw.Draw(tile)
        cx, cy = TILE[0] / 2, TILE[1] / 2
        d.line((cx - 24, cy, cx + 24, cy), fill=(40, 255, 40), width=2)
        d.line((cx, cy - 24, cx, cy + 24), fill=(40, 255, 40), width=2)
        for hx, hy, _, _, _ in found:
            x, y = hx - crop_box[0], hy - crop_box[1]
            d.ellipse((x - 18, y - 18, x + 18, y + 18), outline=(255, 50, 50), width=3)
        outfit = "T-45d" if r["pa_on"] == "1" else "jumpsuit"
        weapon = "9mm Pistol" if "pistol" in stem else "Varmint Rifle"
        if found:
            ax = sum(f[3] for f in found) / len(found)
            ay = sum(f[4] for f in found) / len(found)
            where = f"{ax:+.2f} deg across, {ay:+.2f} down"
        else:
            where = "no hole found"
        text1 = f"{case}: {outfit}, {weapon}, limit {float(r['gs_shot_max']):.0f}"
        text2 = f"wall {eye * 0.01428:.2f} m from the eye; hole {where}"
        x0, y0 = (i % cols) * TILE[0], (i // cols) * (TILE[1] + LABEL)
        sheet.paste(tile, (x0, y0))
        dl = ImageDraw.Draw(sheet)
        dl.text((x0 + 8, y0 + TILE[1] + 6), text1, fill=(235, 235, 235), font=font)
        dl.text((x0 + 8, y0 + TILE[1] + 32), text2, fill=(235, 235, 235), font=font)
        lines.append(f"{text1}; {text2}; holes {len(found)}; side_seen {r['side_seen']}; aim_dist {r['aim_dist']}; "
                     f"view z {r['r7']}")
    sheet.save(P1B / "p1b_holes.jpg", quality=90)
    (P1B / "p1b_holes.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(P1B / "p1b_holes.jpg")


if __name__ == "__main__":
    main()
