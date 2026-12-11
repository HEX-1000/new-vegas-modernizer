"""G1: every line of the glove TABLE against the engine's two rules for a slot's skinned model.

    python tools/g1_attach_rule.py --mo2 "C:\\Modlists\\FNV Wild Card" --profile "<profile>" [--combined] [part of a model path]...

The rules, read in the exe image (docs/feature-plan.md, G1, "The swap, the engine's two rules"):
- node rule (0x4AD4A0): the engine makes a node for the slot only when the model's root has at least two
  children and the child at index 1 is a shape. Without it only the first skinned shape is the slot's object.
- skin name rule (0x4AF360): a shape whose shader has bit 10 of its first flag word takes the race's texture by
  the start of its name (UpperBody, Arms, LeftHand, RightHand, Pipboy); another name is logged as "Bad skin name".

Per file one line: the root's first two children (S a shape, n a node) and the child count, node=1 when the
engine would make the slot's node, then the shapes: a name with * has the skin flag, [type] is a skin instance
that is not a BSDismemberSkinInstance. With --combined the line is for the file combine.py makes, with the
variants build.py gives it (glove-first-person/swaps.py); a glove that build.py replaces with the plain hand (every
shape UpperBody...) is printed as the hand's file, and a "bad skin name" is tested against the source file's own
shape names (G1, "The sweep's three questions, decided", c: only one that is not the source's own counts).
The files of build.GUARDS follow, one line each.
"""
import argparse
import collections
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "glove-first-person"))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import combine  # noqa: E402
import swaps  # noqa: E402
from combine import File, node_children, geom_layout, GEOM, skin_flag  # noqa: E402

SKIN_NAMES = ["upperbody", "arms", "lefthand", "righthand", "pipboy"]   # the table at 0x1188C38


OWN_ENDING = re.compile(r"(:MUG1G\d+)(:MUG1V[0-9A-F]{6})?$")


def source_name(name: str):
    """A combined file's shape name without its :MUG1G<k> or :MUG1G<k>:MUG1V<id> ending, else None."""
    m = OWN_ENDING.search(name)
    return name[:m.start()] if m else None


def line(buf: bytes, stats, source_names=None):
    """source_names: the shape names of the glove's source file, for a combined file. A "bad skin name" whose
    name without the build's ending is one of them is the source's own and does not count (G1, "The sweep's
    three questions, decided", c); any other one with MUG1 counts."""
    f = File(buf)
    kids, _ = node_children(f.blocks[0])
    order = "".join("S" if (k >= 0 and f.tname(k) in GEOM) else "n" for k in kids)
    node = len(kids) >= 2 and kids[1] >= 0 and f.tname(kids[1]) in GEOM
    shapes = [i for i in range(len(f.blocks)) if f.tname(i) in GEOM]
    notes, names = [], []
    if len(shapes) != order.count("S"):
        notes.append(f"{len(shapes) - order.count('S')} SHAPES NOT UNDER THE ROOT")
    for i in shapes:
        name = f.name(i)
        flag = skin_flag(f, i)
        skin = struct.unpack_from("<ii", f.blocks[i], geom_layout(f.blocks[i])["data"])[1]
        kind = f.tname(skin) if skin >= 0 else "no skin"
        if flag and not any(name.lower().startswith(p) for p in SKIN_NAMES):
            if source_names is None:
                notes.append(f"BAD SKIN NAME {name}")
            elif source_name(name) in source_names:
                notes.append(f"BAD SKIN NAME {name} (the source's own {source_name(name)!r}: does not count)")
                stats["bad skin names, the source's own"] += 1
            else:
                notes.append(f"BAD SKIN NAME {name} COUNTS")
                stats["bad skin names that count"] += 1
        stats["skin-flagged shapes"] += flag
        names.append(name + ("*" if flag else "") + ("" if kind == "BSDismemberSkinInstance" else f"[{kind}]"))
    stats["node" if node else "no node"] += 1
    return f"{order[:2]}({len(order)}) node={int(node)} {' | '.join(names)} {'; '.join(notes)}".rstrip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mo2", required=True, type=Path)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--combined", action="store_true")
    ap.add_argument("only", nargs="*")
    a = ap.parse_args()
    src = build.Sources(a.mo2, a.profile, build.MOD)
    stats = collections.Counter()
    hands = {}
    by_model = swaps.read_swaps(a.mo2, a.profile, {m for m, _ in build.TABLE}) if a.combined else {}
    for model, hand_rel in build.TABLE:
        if a.only and not any(o in model for o in a.only):
            continue
        glove, where = src.glove(model)
        if glove is None:
            print(f"{model}: no source ({where})")
            stats["no source"] += 1
            continue
        if a.combined:
            if hand_rel not in hands:
                hands[hand_rel] = src.hand(hand_rel)[0]
            if combine.all_removed_in_first_person(glove):
                # build.py writes the plain hand for it: the line is the hand's file
                print(f"{model}: PLAIN BY THE RULE (every shape UpperBody...): {line(hands[hand_rel], stats)}")
                stats["plain by the rule"] += 1
                continue
            g = File(glove)
            own = {g.name(i) for i in range(len(g.blocks)) if g.tname(i) in GEOM}
            wanted, _skipped = swaps.variants_for(by_model.get(model, []), glove)
            glove, _ = combine.combine(glove, hands[hand_rel], wanted)
            print(f"{model}: {line(glove, stats, own)}")
        else:
            print(f"{model}: {line(glove, stats)}")
    for model, hand_rel in build.GUARDS:
        if a.only and not any(o in model for o in a.only):
            continue
        hand = src.hand(hand_rel)[0]
        print(f"GUARD {model} <- {hand_rel}: {line(hand, stats)}")
        stats["guards"] += 1
    print(dict(stats))


if __name__ == "__main__":
    main()
