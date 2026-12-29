r"""Draw the two player characters from the built files (build.py's stage folder), to look at before the install.

    python fixes/player-faces/draw.py bare [--face <FaceM.dds>] [--out <png>]   both, bare-headed, at 0, 35, 90 and 180 degrees
    python fixes/player-faces/draw.py hats --who M|F [--out <png>]              under eight hats, as mags-player-face/preview-hats.png

With any headgear on, only the head parts are drawn: the game hides the hair (MODLOG.md, 2026-12-28).
"""
import argparse
import struct
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as bd  # noqa: E402
import catalogue as cat  # noqa: E402
import gamedata as gd  # noqa: E402
import headrender as hr  # noqa: E402

HATS = ("Rattan Cowboy Hat", "Pre-War Hat", "Motorcycle Helmet", "Powder Gang Helmet", "NCR Helmet, Explorer", "MalcolmHat", "Combat Helmet", "Pre-War Baseball Cap")
VIEWS = (0, 35, 90, 180)


class Staged(gd.Files):
    stage = bd.STAGE

    def find(self, rel, root):
        r = rel.replace("/", "\\").strip().lower()
        r = r[len(root) + 1:] if r.startswith(root + "\\") else r
        f = self.stage / root / r.replace("\\", "/")
        return (f.read_bytes(), "stage") if f.is_file() else super().find(rel, root)


def character(who, face=None):
    """(always on the head, hidden by headgear) as shapes with textures"""
    dr = cat.Drawer(gd.MO2, gd.PROFILE)
    dr.files = Staged()
    if face:
        dr.tex["mu\\courier\\face%s.dds" % who.lower()] = np.asarray(Image.open(face).convert("RGBA")).astype(np.float32) / 255
    own = {k: v for r in bd.groups((bd.STAGE / bd.ESP).read_bytes()).values() for k, v in bd.split(r).items()}
    race = gd.Rec(b"RACE", 0, own[bd.RACE][24:], [0], "", [])
    parts = {i: p for (sec, fem, i), p in cat.race_parts(race).items() if sec == "head" and fem == (who == "F")}
    eye = bd.DIR + ("EyeBrightGreen.dds" if who == "F" else "EyeDarkBlue.dds")
    keep = []
    for i, p in parts.items():
        if not p.get("MODL"):
            continue
        for s in dr.shapes(p["MODL"]):
            if s["share"] is None:
                s["V"], s["N"] = s["raw"], None
            dr.dress(s, eye if i > 5 else p.get("ICON", ""))
            s["gloss"] = 0.35 if i > 5 else 0
            keep.append(s)
    tint = np.array(bd.WOMAN_HAIR if who == "F" else bd.MAN_HAIR) / 255

    def models(ids):
        out = []
        for i in ids:
            for s in dr.shapes(gd.Rec(b"HAIR", 0, own[i][24:], [0], "", []).text(b"MODL")):
                if not s["name"].lower().startswith("hat"):
                    out.append(dr.dress(s, tint=tint))
        return out
    return keep + models((bd.LOW_F,) if who == "F" else (bd.LOW, bd.BEARD)), models((bd.HAIR_F,) if who == "F" else (bd.HAIR,)), dr


def view(job):
    shapes, yaw, centre, radius, size = job
    return hr.render(shapes, yaw, centre, radius, size)


def sheet(rows, views, size, out, centre=(0, 0.4, 5.4), radius=12.6):
    jobs = [(s, y, centre, radius, size) for _, s in rows for y in views]
    with ProcessPoolExecutor(8) as ex:
        ims = list(ex.map(view, jobs))
    W = Image.new("RGB", (size * len(views), size * len(rows)))
    t = ImageDraw.Draw(W)
    for k, im in enumerate(ims):
        W.paste(im, (k % len(views) * size, k // len(views) * size))
    for j, (name, _) in enumerate(rows):
        t.text((8, j * size + 5), name, fill="white", font=cat.font(17))
    W.save(out)
    print(out)


def hats(dr, who):
    d = gd.Data()
    by = {}
    for r in d.of(b"ARMO"):
        for n in (r.text(b"FULL"), r.edid):
            by.setdefault(n, r)
    out = []
    for h in HATS:
        a = by.get(h)
        if a is None:
            print("no such item:", h)
            continue
        path, _ = cat.armo_model(a, who == "F")
        sh = [x for x in map(cat.on_head, dr.shapes(path)) if x is not None]
        out.append(("%s  (slots %X)" % (h, struct.unpack_from("<I", a.get(b"BMDT"))[0]), [dr.dress(s) for s in sh]))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("bare", "hats"))
    ap.add_argument("--who", choices="MF")
    ap.add_argument("--face", help="another picture for the face texture")
    ap.add_argument("--size", type=int, default=440)
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    if a.what == "bare":
        rows = []
        for w in a.who or "MF":
            keep, top, _ = character(w, a.face)
            rows.append(({"M": "Wyatt", "F": "Dakota"}[w], keep + top))
        sheet(rows, VIEWS, a.size, a.out or bd.STAGE.parent / "courier-bare.png")
    else:
        keep, _, dr = character(a.who, a.face)
        sheet([(n, keep + s) for n, s in hats(dr, a.who)], (0, 35, -35, 180), min(a.size, 360), a.out or bd.STAGE.parent / ("courier-hats-%s.png" % a.who))
