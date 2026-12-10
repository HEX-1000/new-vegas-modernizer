"""G1's sheets drawn outside the game: the left hand in the held Pip-Boy pose (tools/fp_pose.py).

    python tools/wc_g1_offline.py [--out reference/wildcard/g1/offline]

It writes three sheets:
  drawn_vs_game.png  each row: the drawing, the game's picture of 2026-11-29, the two blended.
                     The rows agree, so the game draws these meshes as their files say.
  choices.png        Leather Armor's left hand three ways, and the five outfits with each of their two
                     forearm shapes ("pipboyoff", which the handheld set shows, and "pipboyon").
  twist_trials.png   three outfits with the forearm twist bone's vertices moved three other ways.

Reads the MO2 profile's files; changes nothing. About two minutes.
"""
import argparse
import contextlib
import io
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from nif_skin import Nif, Profile  # noqa: E402
from fp_pose import PIPBOY_KF, SKELETON, Skeleton, draw, posed_shapes, sample_kf  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
G1 = ROOT / "reference" / "wildcard" / "g1"
HAND = "characters/_male/lefthand1st.nif"
DEVICE = "pipboy2500/pipboyarm.nif"
CELL = (400, 300)           # a 667 x 500 cut of the 960 x 540 picture, from its left edge
CUT = (0, 40, 667, 540)
OUTFITS = [  # name, model, console id of the armor in G1's sweep
    ("Lab Technician Outfit", "armor/projectpuritydoctor/outfitm.nif", "000340D7"),
    ("Raider Blastmaster Armor", "armor/raiderarmor04/outfitm.nif", "0003307E"),
    ("Merc Veteran Outfit", "armor/wastelandclothing04/outfitm.nif", "0008C83C"),
    ("Merc Charmer Outfit", "armor/wastelandclothing01/outfitm.nif", "00034122"),
    ("Roving Trader Outfit", "armor/wastelandmerchant01/outfit.nif", "0002B385"),
]


class Scene:
    def __init__(self, mo2, profile):
        self.prof = Profile(mo2, profile)
        self.skel = Skeleton(Nif(self.prof.load(SKELETON)[0]))
        kf, self.time = sample_kf(Nif(self.prof.load(PIPBOY_KF)[0]), None)
        self.skel.pose(kf)
        self.skel.solve()
        self.device = posed_shapes(Nif(self.prof.load(DEVICE)[0]), self.skel, "device")
        ct, cr, _ = self.skel.world["Camera1st"]
        target = (self.device[0][1].max(axis=0) + self.device[0][1].min(axis=0)) / 2
        fwd = (target - ct) / np.linalg.norm(target - ct)
        right = np.cross(fwd, cr[:, 2])
        right /= np.linalg.norm(right)
        self.cam = [ct, right, np.cross(right, fwd), fwd]
        self.nifs = {}

    def picture(self, meshes, follow=None, twist=None):
        shapes = list(self.device)
        for m in meshes:
            m, _, only = m.partition("::")
            if m not in self.nifs:
                self.nifs[m] = Nif(self.prof.load(m)[0])
            with contextlib.redirect_stderr(io.StringIO()):  # the trials' notes on skins without the bones
                shapes += posed_shapes(self.nifs[m], self.skel, Path(m).stem, tuple(x for x in only.split(",") if x),
                                       follow, twist)
        with contextlib.redirect_stdout(io.StringIO()):
            pic = draw(shapes, self.cam, 60.2, (960, 540), (470, 315), self.prof, False)
        return pic.crop(CUT).resize(CELL)


def sheet(rows, path):
    """rows: [[(label, picture or None)]]"""
    cols = max(len(r) for r in rows)
    strip = 16
    out = Image.new("RGB", (CELL[0] * cols, (CELL[1] + strip) * len(rows)), (20, 20, 20))
    d = ImageDraw.Draw(out)
    for y, row in enumerate(rows):
        for x, (label, pic) in enumerate(row):
            d.text((CELL[0] * x + 4, (CELL[1] + strip) * y + 2), label, fill=(255, 220, 90))
            if pic is not None:
                out.paste(pic, (CELL[0] * x, (CELL[1] + strip) * y + strip))
    path.parent.mkdir(parents=True, exist_ok=True)
    out.save(path)
    print("wrote", path)


def game(rel):
    return Image.open(G1 / rel).convert("RGB").resize((960, 540)).crop(CUT).resize(CELL)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", type=Path, default=Path(r"C:\Modlists\FNV Wild Card"))
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--out", type=Path, default=G1 / "offline")
    a = ap.parse_args()
    sc = Scene(a.mo2, a.profile)
    print(f"pose: {PIPBOY_KF} at {sc.time:.3f} s")

    pairs = [
        ("bare hand (Leather Armor with the mod)", [HAND], "arm/on_leather_open_small.png"),
        ("Leather Armor's glove (before the mod)", ["armor/leatherarmor/m/glovel.nif"], "arm/before_leather_open_small.png"),
        ("Enclave Officer's glove (before the mod)", ["armor/enclaveofficer/gloveml.nif"], "sweep/sweep_000340DE_open_small.png"),
    ] + [(f"{name}, bare hand", [HAND, f"{model}::arms,pipboyoff"], f"sweep/fixed_{cid}_open_small.png")
         for name, model, cid in OUTFITS[:3]]
    rows = []
    for label, meshes, shot in pairs:
        drawn, taken = sc.picture(meshes), game(shot)
        rows.append([(f"drawn: {label}", drawn), ("the game, 2026-11-29", taken), ("both, blended", Image.blend(drawn, taken, 0.5))])
    sheet(rows, a.out / "drawn_vs_game.png")

    arms = "armor/leatherarmor/m/outfitm.nif::arms,pipboyoff"
    rows = [[
        ("1. bare hand (the mod, as now)", sc.picture([HAND, arms])),
        ("2. Leather Armor's own glove (the mod off)", sc.picture(["armor/leatherarmor/m/glovel.nif", arms])),
        ("3. the list's remade Pip-Boy glove", sc.picture(["characters/_male/lefthandpipboyglove1st.nif", arms])),
    ]]
    rows.append([(f"{name}: pipboyoff (as now)", sc.picture([HAND, f"{model}::arms,pipboyoff"])) for name, model, _ in OUTFITS])
    rows.append([(f"{name}: pipboyon", sc.picture([HAND, f"{model}::arms,pipboyon"])) for name, model, _ in OUTFITS])
    sheet(rows, a.out / "choices.png")

    rows = []
    for name, model, _ in OUTFITS[:3]:
        m = [HAND, f"{model}::arms,pipboyoff"]
        rows.append([
            (f"{name}: as the game draws it", sc.picture(m)),
            ("twist bone's vertices fixed to the forearm", sc.picture(m, follow={"Bip01 L ForeTwist": "Bip01 L Forearm"})),
            ("... given half of the hand's turn", sc.picture(m, twist=("Bip01 L ForeTwist", "Bip01 L Forearm", "Bip01 L Hand", 0.5))),
            ("... given all of the hand's turn", sc.picture(m, twist=("Bip01 L ForeTwist", "Bip01 L Forearm", "Bip01 L Hand", 1.0))),
        ])
    sheet(rows, a.out / "twist_trials.png")


if __name__ == "__main__":
    main()
