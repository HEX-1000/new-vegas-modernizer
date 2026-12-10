"""G1's test sheets (docs/feature-plan.md, G1, "Test" items 7 and 9), all under reference/wildcard/g1/:

    python tools/wc_g1_sheets.py

sweep_sheet_open.png and sweep_sheet_open_left.png: the sweep's open pictures (tag `sweep`), labelled;
sweep_before_after.png: left crops of `sweep` and `fixed` for every armor that has a `fixed` picture;
user_sheet.png: the user's sheet (Leather Armor before and after with the device up and with the Varmint Rifle,
third person, the female body).
"""
import re
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

root = Path(r"D:\Projects\New Vegas Mods\mash-ups\reference\wildcard\g1")
arm = root / "arm"
sw = root / "sweep"
try:
    font = ImageFont.truetype("arial.ttf", 15)
    big = ImageFont.truetype("arialbd.ttf", 20)
except OSError:
    font = big = ImageFont.load_default()

names = {}
for line in (root / "left-addons.txt").read_text(encoding="utf-8").splitlines():
    if line.startswith("#") or "no playable armor" in line:
        continue
    f = [x.strip() for x in line.split(" | ")]
    m = re.match(r"(\S+) \S+ \((.*)\)", f[4])
    if m:
        names[m.group(1)] = m.group(2)
ids = (root / "sweep-ids.txt").read_text().split()
fixed = [i for i in ids if (sw / f"fixed_{i}_open.png").exists()]

def sweep_sheet(crop: bool):
    cols, w, h = 6, 320, 180
    if crop:
        w, h = 240, 300
    rows = (len(ids) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * w, rows * (h + 18)), (20, 20, 20))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype("arial.ttf", 13)
    for i, fid in enumerate(ids):
        im = Image.open(sw / f"sweep_{fid}_open.png")
        if crop:
            im = im.crop((0, 40, 800, 1040))
        im = im.resize((w, h))
        x, y = (i % cols) * w, (i // cols) * (h + 18)
        sheet.paste(im, (x, y + 18))
        d.text((x + 3, y + 2), f"{i + 1}. {names.get(fid, fid)}", fill=(255, 220, 120), font=f)
    out = root / f"sweep_sheet_open{'_left' if crop else ''}.png"
    sheet.save(out)
    print(out)


sweep_sheet(False)
sweep_sheet(True)

# 1. Sweep before/after: pairs of left crops, 4 pairs a row.
w, h, lab = 200, 250, 20
cols = 4
rows = (len(fixed) + cols - 1) // cols
sheet = Image.new("RGB", (cols * (2 * w + 12), rows * (h + lab)), (18, 18, 18))
d = ImageDraw.Draw(sheet)
for k, fid in enumerate(fixed):
    x, y = (k % cols) * (2 * w + 12), (k // cols) * (h + lab)
    for j, tag in enumerate(("sweep", "fixed")):
        im = Image.open(sw / f"{tag}_{fid}_open.png").crop((0, 40, 800, 1040)).resize((w, h))
        sheet.paste(im, (x + j * w, y + lab))
    d.text((x + 3, y + 2), f"{ids.index(fid) + 1}. {names.get(fid, fid)}  (before | after)", fill=(255, 220, 120),
           font=font)
sheet.save(root / "sweep_before_after.png")
print(root / "sweep_before_after.png")

# 2. The user's sheet: device up before/after, rifle before/after, third person, female.
cells = [
    (arm / "before_leather_open.png", "Leather Armor, Pip-Boy up: BEFORE", None),
    (arm / "on_leather_open.png", "Leather Armor, Pip-Boy up: AFTER", None),
    (arm / "before_leather_varmint.png", "Varmint Rifle out: BEFORE", (560, 380, 1600, 1080)),
    (arm / "on_leather_varmint.png", "Varmint Rifle out: AFTER", (560, 380, 1600, 1080)),
    (arm / "on_leather_third.png", "Third person, after (unchanged)", (600, 380, 1040, 860)),
    (arm / "f_leather_open.png", "Female body, Pip-Boy up: AFTER", None),
]
cw, ch = 640, 400
us = Image.new("RGB", (2 * cw, 3 * (ch + 28)), (18, 18, 18))
d = ImageDraw.Draw(us)
for k, (p, label, box) in enumerate(cells):
    im = Image.open(p)
    if box:
        im = im.crop(box)
    im.thumbnail((cw, ch))
    x, y = (k % 2) * cw, (k // 2) * (ch + 28)
    us.paste(im, (x + (cw - im.width) // 2, y + 28))
    d.text((x + 6, y + 4), label, fill=(255, 220, 120), font=big)
us.save(root / "user_sheet.png")
print(root / "user_sheet.png")
