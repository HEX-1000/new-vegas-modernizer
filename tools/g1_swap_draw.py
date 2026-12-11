"""G1's swap, item 2's drawing (docs/feature-plan.md, G1, "To build"): the combined first-person files drawn
outside the game in the Pip-Boy pose, beside the files they come from.

    python tools/g1_swap_draw.py --out reference/wildcard/g1/swap [--work <scratch dir>]

For each glove below: the combined file is made in memory as glove-first-person/build.py makes it. Four
drawings by tools/fp_pose.py (same pose, same camera, flat colours so that a texture cannot hide a shift):
  1. the source glove, every shape;
  2. the combined file, only the glove's shapes (names with the ending :MUG1G<k>);
  3. the plain hand file;
  4. the combined file, only LeftHand:MUG1 (a copy with the hand's bit 0 cleared and the glove's shapes' bit 0
     set, since fp_pose skips hidden shapes; a name filter cannot do it, `LeftHand:MUG1G0` holds the hand's name).
1 and 2 should be the same picture, 3 and 4 too. For the Radiation Suit's male glove a fifth: the combined
file, only the variant `LeftGlove:MUG1G0:MUG1V053367` (G1, "the third build"), against 1. The script prints
the count of pixels that differ and writes one sheet, swap_drawn.png.
"""
import argparse
import struct
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "glove-first-person"))
import build  # noqa: E402
import combine  # noqa: E402
import swaps  # noqa: E402

MO2 = Path(r"C:\Modlists\FNV Wild Card")
PROFILE = "[NoDelete] MU Hardcore Performance Needs On"
GLOVES = [  # (label, glove model as TABLE names it)
    ("Leather Armor", "armor/leatherarmor/m/glovel.nif"),
    ("Radiation Suit, male", "armor/enclavescientist/leftglove.nif"),   # and its variant
    ("Radiation Suit, female", "armor/enclavescientist/leftglovef.nif"),
    ("Space Suit", "armor/spacesuit/ltspacehand.nif"),
    ("NCR Ranger", "armor/rangerarmor/m/nv_rangm_lh.nif"),
]


VARIANT_OF = {"armor/enclavescientist/leftglove.nif": "LeftGlove:MUG1G0:MUG1V053367"}


def show_only(buf: bytes, name: str) -> bytes:
    """A copy with the shape `name` shown and every other shape hidden."""
    f = combine.File(buf)
    shapes = [k for k in range(len(f.blocks)) if f.tname(k) in combine.GEOM]
    assert [f.name(k) for k in shapes].count(name) == 1
    for i in shapes:
        off = combine.av_layout(f.blocks[i])["flags"]
        v = struct.unpack_from("<I", f.blocks[i], off)[0]
        struct.pack_into("<I", f.blocks[i], off, v & ~1 if f.name(i) == name else v | 1)
    return f.join()


def pose(out: Path, mesh: str, label: str):
    r = subprocess.run([sys.executable, str(HERE / "fp_pose.py"), "--mo2", str(MO2), "--profile", PROFILE,
                        "--flat", "--size", "640x360", "--label", label, "--out", str(out), mesh],
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"fp_pose failed for {mesh}: {r.stderr[-600:]}")
    return Image.open(out).convert("RGB")


def differing(a: Image.Image, b: Image.Image) -> int:
    """Pixels that differ, the label strip at the top left left out."""
    d = ImageChops.difference(a, b).convert("L")
    d.paste(0, (0, 0, 320, 20))
    return sum(1 for v in d.get_flattened_data() if v > 8)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--work", type=Path, default=Path.cwd() / "_g1_swap_work")
    a = ap.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    a.out.mkdir(parents=True, exist_ok=True)
    src = build.Sources(MO2, PROFILE, build.MOD)
    by_model = swaps.read_swaps(MO2, PROFILE, {m for _, m in GLOVES})
    hand_of = dict(build.TABLE)
    rows = []
    for label, model in GLOVES:
        hand_rel = hand_of[model]
        hand, _ = src.hand(hand_rel)
        glove, where = src.glove(model)
        if glove is None:
            sys.exit(f"{model}: {where}")
        wanted, _skipped = swaps.variants_for(by_model.get(model, []), glove)
        out, rep = combine.combine(glove, hand, wanted)
        combine.check(out, glove, hand, rep["variants"])
        stem = Path(model).stem + ("_f" if hand_rel == build.F else "")
        files = {"glove": glove, "hand": hand, "comb": out, "comb_hand": show_only(out, combine.HAND_NAME)}
        if model in VARIANT_OF:
            files["comb_variant"] = show_only(out, VARIANT_OF[model])
        for k, v in files.items():
            (a.work / f"{stem}_{k}.nif").write_bytes(v)
        only = combine.GLOVE_ENDING
        pics = [pose(a.work / f"{stem}_1.png", str(a.work / f"{stem}_glove.nif"), f"{label}: source glove"),
                pose(a.work / f"{stem}_2.png", f"{a.work / f'{stem}_comb.nif'}::{only}", f"{label}: combined, *{only}<k>"),
                pose(a.work / f"{stem}_3.png", str(a.work / f"{stem}_hand.nif"), f"{label}: plain hand"),
                pose(a.work / f"{stem}_4.png", str(a.work / f"{stem}_comb_hand.nif"), f"{label}: combined, {combine.HAND_NAME}")]
        d12, d34 = differing(pics[0], pics[1]), differing(pics[2], pics[3])
        d15 = None
        if model in VARIANT_OF:
            pics.append(pose(a.work / f"{stem}_5.png", str(a.work / f"{stem}_comb_variant.nif"),
                             f"{label}: combined, {VARIANT_OF[model]}"))
            d15 = differing(pics[0], pics[4])
        print(f"{label} ({model}, from {where}): glove {d12} pixels differ, hand {d34} pixels differ"
              + ("" if d15 is None else f", variant {d15} pixels differ from the source glove")
              + f"; shapes {rep['glove_shapes']} bones added {rep['bones_added']} variants {rep['variant_names']}")
        rows.append((pics, d12, d34, d15))
    w, h = rows[0][0][0].size
    sheet = Image.new("RGB", (5 * w, len(rows) * h), "black")
    for r, (pics, d12, d34, d15) in enumerate(rows):
        for c, p in enumerate(pics):
            sheet.paste(p, (c * w, r * h))
        ImageDraw.Draw(sheet).text((w + 8, r * h + h - 18), f"differs from the left: {d12} px", fill=(255, 255, 0))
        ImageDraw.Draw(sheet).text((3 * w + 8, r * h + h - 18), f"differs from the left: {d34} px", fill=(255, 255, 0))
        if d15 is not None:
            ImageDraw.Draw(sheet).text((4 * w + 8, r * h + h - 18), f"differs from the source glove: {d15} px",
                                       fill=(255, 255, 0))
    sheet.save(a.out / "swap_drawn.png")
    print(f"wrote {a.out / 'swap_drawn.png'}")


if __name__ == "__main__":
    main()
