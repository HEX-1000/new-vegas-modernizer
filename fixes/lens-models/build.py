r"""Copies of ten gun models for the B42 Optics lens (docs/b42-lens-plan.md, sitting 9).

- Marksman Carbine, All-American, Bozar, Duel, Stalker's Field Rifle, Shitting Thunder: the reticle painted in the model
  (and the ACOG's glass disc) gets the hidden bit, so that only the lens is seen in the scope.
- Bullpup Light Machinegun without its scope mod: the shoulder strap at the end of the stock stands in front of the eye
  while aiming (two stripes, left and right). Its vertices are drawn together to one point inside the stock.

Every edit keeps the file size. The list's files are read, never written.

Usage:
  python build.py            build, check and install into the MU mod folder, and tick the mod in the needs-on profile
  python build.py --check    build and check; write nothing
  python build.py --status   compare the installed files with a fresh build (exit 0 equal, 1 not)
"""
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from fp_pose import geom_data  # noqa: E402
from nif_skin import Nif  # noqa: E402

MO2 = Path(r"C:\Modlists\FNV Wild Card")
NAME = "[NoDelete] MU Lens Model Fixes"
DST = MO2 / "mods" / NAME
MODLIST = MO2 / "profiles" / "[NoDelete] MU Hardcore Performance Needs On" / "modlist.txt"
WAP, C1, C6 = "[2K] CLEAN - HIT - WAP Animation Patch", "[Classic] Update 2.1e", "[Classic] Update 2.6d"
AM = "meshes/weapons/AnotherMil/"
HIDE = [
    (WAP, "meshes/tigerx87/weapons/marksman/MA.nif", ("sight_acog_Reticle:0",)),
    (WAP, "meshes/tigerx87/weapons/Marksman/aa/aa.nif", ("sight_acog_Reticle:0",)),
    ("[2K] WAP Bozar and LMG", "meshes/tigerx87/weapons/bozar/bozarmachinegun.nif", ("Plane001",)),
    (C6, AM + "FAMAS/FAMASUnique2.nif", ("Reticle", "Lense")),
    (C6, AM + "AKS74u/AKs74uUnique3.nif", ("Reticle",)),
    (C1, AM + "M14Classic/M14Unique2.nif", ("Reticle", "Lense")),
]
STRAP = [(C6, AM + f"L85LSW/L86LSW{v}.nif") for v in ("", "+Drum", "+LZ", "+Drum+LZ")]
STRAP_VERTS, INSIDE = 402, (-22.0, 4.0, 0.0)
SHAPES = ("NiTriShape", "NiTriStrips")


def need(ok, what):
    if not ok:
        raise SystemExit(f"FAILED: {what}; nothing written")


def shape(n, name):
    hit = [i for i, t in enumerate(n.types) if t in SHAPES and n.av(i)[0] == name]
    need(len(hit) == 1, f"{len(hit)} shapes named {name}")
    return hit[0]


def hide(src, names):
    out, n = bytearray(src), Nif(src)
    for name in names:
        o = n.offsets[shape(n, name)]
        o += 8 + 4 * struct.unpack_from("<I", src, o + 4)[0] + 4
        need(struct.unpack_from("<I", src, o)[0] == 0x8000E, f"flags of {name}")
        out[o] |= 1
    return bytes(out), len(names)


def strap(src):
    out, n = bytearray(src), Nif(src)
    d, = struct.unpack_from("<i", src, n.av(shape(n, "Grip:0"))[4])
    v, _, tris = geom_data(n, d)
    key = np.unique(np.round(v, 3), axis=0, return_inverse=True)[1].ravel()
    up = list(range(key.max() + 1))

    def root(a):
        while up[a] != a:
            up[a] = up[up[a]]
            a = up[a]
        return a
    for a, b, c in tris:
        up[root(key[a])] = root(key[b])
        up[root(key[b])] = root(key[c])
    part = np.array([root(k) for k in key])
    pick = {int(part[i]) for i in np.nonzero((v[:, 0] < -20) & (v[:, 1] > 9))[0]}
    need(len(pick) == 1, f"{len(pick)} parts at the end of the stock")
    ids = np.nonzero(part == pick.pop())[0]
    need(len(ids) == STRAP_VERTS and v[ids, 0].max() < -23, f"strap has {len(ids)} vertices")
    for i in ids:
        struct.pack_into("<3f", out, n.offsets[d] + 9 + 12 * int(i), *INSIDE)
    w = geom_data(Nif(bytes(out)), d)[0]
    rest = np.setdiff1d(np.arange(len(v)), ids)
    need((w[rest] == v[rest]).all() and (w[ids] == INSIDE).all(), "vertices read back")
    return bytes(out), 12 * len(ids)



def build():
    made = {}
    for mod, rel, names in HIDE + [(m, r, None) for m, r in STRAP]:
        src = (MO2 / "mods" / mod / rel).read_bytes()
        out, most = hide(src, names) if names else strap(src)
        diff = int((np.frombuffer(src, "u1") != np.frombuffer(out, "u1")).sum())
        need(len(out) == len(src) and 0 < diff <= most, f"{rel}: {diff} bytes differ, at most {most} expected")
        made[rel] = out
        print(f"{rel}: {diff} bytes changed of {len(src)}")
    return made


def tick():
    raw = MODLIST.read_bytes()
    if b"+" + NAME.encode() + b"\r\n" in raw:
        return
    need(NAME.encode() not in raw, "the mod is in the list without its tick")
    head, rest = raw.split(b"\r\n", 1)
    need(head.startswith(b"#"), "first line of modlist.txt")
    MODLIST.write_bytes(head + b"\r\n+" + NAME.encode() + b"\r\n" + rest)


def main():
    made = build()
    same = all((DST / r).is_file() and (DST / r).read_bytes() == b for r, b in made.items())
    if "--status" in sys.argv:
        print("installed files", "equal" if same else "DIFFER")
        raise SystemExit(0 if same else 1)
    if "--check" in sys.argv:
        return
    for r, b in made.items():
        (DST / r).parent.mkdir(parents=True, exist_ok=True)
        (DST / r).write_bytes(b)
    tick()
    print("installed", len(made), "files into", DST)


if __name__ == "__main__":
    main()
