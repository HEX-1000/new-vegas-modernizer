"""G1: which lines of the glove TABLE get a texture swap from a record, and on which shape.

    python tools/g1_alt_textures.py --mo2 "C:\\Modlists\\FNV Wild Card" --profile "<profile>"

An ARMA or ARMO record can give its model other textures (fields MODS, MO2S, MO3S, MO4S after MODL, MOD2,
MOD3, MOD4): a list of (3D name, texture set, 3D index). Read in the exe image (docs/feature-plan.md, G1, "The
swap, the texture swap a 1st file loses"):
- the engine applies an entry by its 3D index, not by its name (0x48AFE0, 0x48B130): the index counts the
  shapes of the loaded model depth first in child order, from 0;
- for a first-person file (<model>1st.nif) it applies none: the slot's model object is then a plain one that
  holds only the path (0x4ABAD0, 0x4AFA20, 0x4AC83B).
So a glove that a record draws with a swap loses that texture in a first-person file. This prints, for each
model of TABLE with such a record, the glove file's shapes in the engine's order (* the skin flag) and every
record that draws the model with its entries: the shape the index names and whether the build can give that
record a copy of the shape with the set's textures ("variant").

read_swaps, root_shapes and variant_verdict are in glove-first-person/swaps.py, which build.py uses too. Reads
the winning version of every ARMA, ARMO and TXST of the profile's active plugins; files only.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "glove-first-person"))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
from swaps import read_swaps, root_shapes, variant_verdict  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True, type=Path)
    ap.add_argument("--profile", required=True)
    a = ap.parse_args()
    table = {m for m, _ in build.TABLE}
    by_model = read_swaps(a.mo2, a.profile, table)
    src = build.Sources(a.mo2, a.profile, build.MOD)
    counts = {"models with a swap": 0, "variants": 0, "entries without a variant": 0}
    for model, _hand in build.TABLE:
        users = by_model.get(model, [])
        if not any(u["swaps"] for u in users):
            continue
        counts["models with a swap"] += 1
        glove, _where = src.glove(model)
        shapes = root_shapes(glove) if glove else []
        print(f"{model}: shapes by 3D index {[n + ('*' if s else '') for n, s in shapes]}")
        for u in users:
            head = f"  {u['type']} {u['object']:06X} {u['edid']} [{u['field']}, wins in {u['plugin']}]"
            print(head + ("" if u["swaps"] else ": no swap"))
            for s in u["swaps"]:
                why = variant_verdict(s, shapes)
                on = shapes[s["index"]][0] + ("*" if shapes[s["index"]][1] else "") \
                    if 0 <= s["index"] < len(shapes) else "?"
                tex = ", ".join(f"{k} {v}" for k, v in sorted(s["tex"].items()))
                print(f"    index {s['index']} -> shape {on} (the entry's name: '{s['name']}'); "
                      f"{s['txst']} {s['txst_id']:08X}: {tex}; " + ("variant" if not why else "NO VARIANT: " + why))
                counts["variants" if not why else "entries without a variant"] += 1
    print(counts, f"of {len(build.TABLE)} models; "
          f"{sum(1 for m in table if m not in by_model)} models are drawn by no ARMA or ARMO read")


if __name__ == "__main__":
    main()
