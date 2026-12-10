r"""Sheets of D1's sweep (docs/feature-plan.md, D1, "Part 4", items 6, 7 and 11).

    python tools/d1_sheets.py <on dir> [<off dir>] <out dir> [--prefix ncr ...] [--list sweep.tsv] [--on-over <dir>]

One sheet per group (the tag's text before the first "_": ncr, leg, nov, gk, boom, bos, pg, fie, misc, wgs,
raul, bm, all, on). A row per NPC: Dragbody on (the full figure, the face), then, when <off dir> is given,
Dragbody off (the same two). The full figure is cut around the copy's place in the middle of the picture, the
face around the middle of the narrowed view. A missing picture is a grey tile. Sheets are JPEG, 2 columns of
NPCs, the tag written over each row.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FULL_BOX = (700, 300, 1220, 960)     # x0, y0, x1, y1 of a 1920x1080 still: the copy at 200 units
FACE_BOX = (560, 240, 1360, 1040)    # the narrowed view: head and shoulders
TILE_H = 330
NAMES = {"ncr": "NCR", "leg": "Legion", "nov": "Novac", "gk": "Great Khans", "boom": "Boomers",
         "bos": "Brotherhood", "pg": "Powder Gangers", "fie": "Fiends", "misc": "Misc NPCs",
         "wgs": "White Glove Society", "raul": "Raul", "bm": "The Burned Man", "all": "Files replaced for everyone",
         "on": "Dragbody on only"}


def tile(path: Path, box):
    w = round((box[2] - box[0]) * TILE_H / (box[3] - box[1]))
    if not path.exists() and path.with_suffix(".jpg").exists():
        path = path.with_suffix(".jpg")
    if not path.exists():
        return Image.new("RGB", (w, TILE_H), (90, 90, 90))
    return Image.open(path).convert("RGB").crop(box).resize((w, TILE_H), Image.LANCZOS)


def pick(tag: str, on: Path, over: Path | None) -> Path:
    """The still from `over` when it holds the tag (a retake), else from `on`."""
    if over is not None and any((over / f"{tag}{x}").exists() for x in (".png", ".jpg")):
        return over
    return on


def row(tag: str, on: Path, off: Path | None, over: Path | None = None):
    on = pick(tag, on, over)
    parts = [tile(on / f"{tag}.png", FULL_BOX), tile(on / f"{tag}_face.png", FACE_BOX)]
    if off is not None:
        parts += [tile(off / f"{tag}.png", FULL_BOX), tile(off / f"{tag}_face.png", FACE_BOX)]
    gap = 6
    w = sum(p.width for p in parts) + gap * (len(parts) - 1) + (14 if off is not None else 0)
    im = Image.new("RGB", (w, TILE_H + 26), (20, 20, 20))
    x = 0
    for i, p in enumerate(parts):
        if off is not None and i == 2:
            x += 14
        im.paste(p, (x, 26))
        x += p.width + gap
    d = ImageDraw.Draw(im)
    font = ImageFont.truetype("arial.ttf", 18)
    label = tag.split("_", 1)[1] if "_" in tag else tag
    d.text((6, 3), label + ("     |  left: Dragbody on   right: Dragbody off" if off is not None else ""),
           fill=(255, 255, 255), font=font)
    return im


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("dirs", type=Path, nargs="+", help="<on dir> [<off dir>] <out dir>")
    p.add_argument("--prefix", nargs="*")
    p.add_argument("--list", type=Path, help="the sweep's list (tags in its order); other pictures are left out")
    p.add_argument("--on-over", type=Path, help="a second <on dir> whose stills win over <on dir>'s (a later "
                   "session's retakes and the rest of a sweep)")
    a = p.parse_args()
    on = a.dirs[0]
    off = a.dirs[1] if len(a.dirs) == 3 else None
    out = a.dirs[-1]
    out.mkdir(parents=True, exist_ok=True)
    srcs = [on] + ([a.on_over] if a.on_over else [])
    tags = sorted({f.stem for d in srcs for f in [*d.glob("*.png"), *d.glob("*.jpg")]
                   if not f.stem.endswith("_face") and "_" in f.stem and f.stem.split("_")[0] in NAMES},
                  key=lambda t: t)
    if a.list:
        listed = [ln.split("\t")[0] for ln in a.list.read_text(encoding="utf-8").splitlines()
                  if ln.strip() and not ln.startswith("#")]
        tags = sorted((t for t in tags if t in listed), key=listed.index)
    order = list(NAMES)
    groups = {}
    for t in tags:
        groups.setdefault(t.split("_")[0], []).append(t)
    for g in sorted(groups, key=order.index):
        if a.prefix and g not in a.prefix:
            continue
        rows = [row(t, on, off, a.on_over) for t in groups[g]]
        cols = 1 if off is not None else 2
        per = (len(rows) + cols - 1) // cols
        cw = max(r.width for r in rows)
        rh = rows[0].height
        sheet = Image.new("RGB", (cw * cols + 10 * (cols - 1), rh * per + 50), (35, 35, 35))
        d = ImageDraw.Draw(sheet)
        d.text((8, 10), f"D1 - {NAMES[g]}", fill=(255, 220, 120), font=ImageFont.truetype("arial.ttf", 26))
        for i, r in enumerate(rows):
            c, k = divmod(i, per)
            sheet.paste(r, (c * (cw + 10), 50 + k * rh))
        name = out / f"sheet_{order.index(g):02d}_{g}.jpg"
        sheet.save(name, quality=88)
        print(name, sheet.size, len(rows))


if __name__ == "__main__":
    main()
