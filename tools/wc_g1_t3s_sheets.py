"""G1's sweep after the third build (docs/feature-plan.md, G1, "To build, the third time", item 5): two sheets
of the pictures that tools/wc_g1_swap.py took with the tag t3s, and the Radiation Suit's glove tone.

    python tools/wc_g1_t3s_sheets.py

Reads reference/wildcard/g1/swap/t3s_ids.txt, t3s_console.txt and t3s/t3s_<id>_{weapon,open,down}.png; writes
reference/wildcard/g1/swap/t3s_sheet_weapon.png (the left hand with the weapon out, cropped) and
t3s_sheet_open.png (the Pip-Boy up, the left part of the picture). For each armor the picture is chosen by
LeftHand:MUG1's bit 0 read by console after it (1: glove, 0: hand), since faction boxes reversed the device's
state for some armors; a label in brackets names the picture used when it is not the one the sheet is named for.

The tone: mean grey of three boxes on the Radiation Suit's left glove over the mean grey of two boxes on the
ground beside it, each glove box by each ground box (six ratios, min and max printed). The third trial did not
record its boxes, so these are new and give another scale: on the third trial's pictures they give 1.05 to
1.25 (t3_, mod on; 0.97 to 0.99 by that trial's boxes), 1.14 to 1.28 (t3_off_) and 0.80 to 0.93 on the second
trial's dark glove (t2_a_).
"""
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat

SWAP = Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "g1" / "swap"
PICS = SWAP / "t3s"
RAD = "00033078"
# full-size pictures (1920x1080); the glove lies on the handguard left of the rifle
GLOVE = [(940, 670, 980, 700), (900, 720, 940, 750), (975, 640, 1000, 668)]
GROUND = [(760, 585, 810, 615), (790, 610, 830, 640)]   # a plain patch of ground above-left of the glove
WEAPON_CROP = (560, 400, 1360, 1080)
OPEN_CROP = (0, 40, 800, 1040)


def grey(im, box):
    return ImageStat.Stat(im.convert("L").crop(box)).mean[0]


def ratios(path: Path):
    im = Image.open(path)
    r = [grey(im, g) / grey(im, z) for g in GLOVE for z in GROUND]
    return min(r), max(r)


def bits():
    """{armor id: {picture: LeftHand:MUG1's bit 0}} from t3s_console.txt (the sweep's lines only)."""
    out, cur, on = {}, None, False
    for line in (SWAP / "t3s_console.txt").read_text(encoding="utf-8", errors="replace").splitlines():
        if "] == t3s " in line:
            on = True
        if not on:
            continue
        m = re.search(r"\] -- (\w+) (weapon|open|down)$", line)
        if m:
            cur = m.groups()
            continue
        m = re.search(r"\] LeftHand:MUG1 bit0 (\d)$", line)
        if m and cur:
            out.setdefault(cur[0], {})[cur[1]] = m.group(1)
    return out


def pick(fid, b, want):
    """The picture whose console read says the glove (want "1") or the hand ("0") was shown. The device's state
    was reversed for some armors after a faction box took a Tab, so the file's name is not enough. Order: for
    the glove down, open, weapon; for the hand open, down, weapon (a box sits in some weapon pictures)."""
    order = ("down", "open", "weapon") if want == "1" else ("open", "down", "weapon")
    for kind in order:
        if b.get(fid, {}).get(kind) == want:
            return kind
    return None


def sheet(rows, kind, want, crop, cell, cols, out):
    b = bits()
    try:
        font = ImageFont.truetype("arial.ttf", 13)
    except OSError:
        font = ImageFont.load_default()
    w, h = cell
    lab = 18
    n = (len(rows) + cols - 1) // cols
    sh = Image.new("RGB", (cols * w, n * (h + lab)), (20, 20, 20))
    d = ImageDraw.Draw(sh)
    for i, (fid, name) in enumerate(rows):
        x, y = (i % cols) * w, (i // cols) * (h + lab)
        k = pick(fid, b, want) or kind   # an armor without LeftHand:MUG1 (no line, bit 0 read as 0): by name
        p = PICS / f"t3s_{fid}_{k}.png"
        if p.exists():
            sh.paste(Image.open(p).crop(crop).resize((w, h)), (x, y + lab))
        else:
            d.text((x + 6, y + lab + 6), "no picture", fill=(255, 80, 80), font=font)
        d.text((x + 3, y + 2), f"{i + 1}. {name}"[:34] + ("" if k == kind else f" ({k})"), fill=(255, 220, 120), font=font)
    sh.save(out)
    print(out)


def main():
    rows = []
    for line in (SWAP / "t3s_ids.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        fid, name = [x.strip() for x in line.split(" | ")[:2]]
        rows.append((fid, name))
    sheet(rows, "weapon", "1", WEAPON_CROP, (320, 272), 7, SWAP / "t3s_sheet_weapon.png")
    sheet(rows, "open", "0", OPEN_CROP, (200, 250), 9, SWAP / "t3s_sheet_open.png")
    for label, p in (("third trial, mod on (t3_)", SWAP / f"t3_{RAD}_weapon.png"),
                     ("third trial, mod off (t3_off_)", SWAP / f"t3_off_{RAD}_weapon.png"),
                     ("sweep (t3s_)", PICS / f"t3s_{RAD}_weapon.png")):
        if p.exists():
            lo, hi = ratios(p)
            print(f"Radiation Suit glove over ground, {label}: {lo:.2f} to {hi:.2f}")
        else:
            print(f"Radiation Suit glove over ground, {label}: no picture {p.name}")


if __name__ == "__main__":
    main()
