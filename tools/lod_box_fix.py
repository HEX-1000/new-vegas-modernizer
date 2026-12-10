"""Widen the BSMultiBoundAABB of object LOD block NIFs so it holds every shape.

Cause (docs/feature-plan.md, L1, "The cause and the repair"): xLODGen writes the
box of a block's first shape only; LOD Fixes draws every shape, so the other
shapes vanish whenever the first shape's box leaves the view.

Usage:
  python lod_box_fix.py scan   <LOD root>
  python lod_box_fix.py build  <LOD root> <mod folder>
  python lod_box_fix.py verify <LOD root> <mod folder>

<LOD root> is the folder that holds <worldspace>\\Blocks\\*.nif (read only).
build writes <mod folder>\\meshes\\landscape\\lod\\<worldspace>\\Blocks\\<name>
for every file whose vertices leave the stored box by more than 1 unit: the
source's bytes with the 24 bytes of the box (centre, half extents) replaced.
Built from reference/wildcard/lod-pop/cause/lod_scan.py and lod_types.py.
"""
import os
import struct
import sys

VERSION = 0x14020007
VERSION_LINE = b"Gamebryo File Format, Version 20.2.0.7"
ALLOWED_TYPES = {
    "BSMultiBound", "BSMultiBoundAABB", "BSMultiBoundNode", "BSSegmentedTriShape",
    "BSShaderPPLightingProperty", "BSShaderTextureSet", "NiTriShapeData",
}
IDENT = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0)
NEED = 1.0     # a file is patched when a vertex leaves the box by more than this
MARGIN = 1.0   # the new box is this much larger than the vertices on every side


class Refused(Exception):
    pass


def read_header(buf):
    nl = buf.find(b"\n")
    if nl < 0 or buf[:nl] != VERSION_LINE:
        raise Refused(f"header line {buf[:max(nl, 0)][:60]!r}")
    pos = nl + 1
    version, _endian, _user_version, num_blocks = struct.unpack_from("<IBII", buf, pos)
    if version != VERSION:
        raise Refused(f"version {version:#x}")
    pos += 13 + 4  # bs version
    for _ in range(3):  # creator, export info 1, export info 2
        pos += 1 + buf[pos]
    (num_types,) = struct.unpack_from("<H", buf, pos)
    pos += 2
    types = []
    for _ in range(num_types):
        (n,) = struct.unpack_from("<I", buf, pos)
        pos += 4
        types.append(buf[pos:pos + n].decode("latin-1"))
        pos += n
    type_index = struct.unpack_from(f"<{num_blocks}H", buf, pos)
    pos += 2 * num_blocks
    sizes = struct.unpack_from(f"<{num_blocks}I", buf, pos)
    pos += 4 * num_blocks
    num_strings, _max_len = struct.unpack_from("<II", buf, pos)
    pos += 8
    for _ in range(num_strings):
        (n,) = struct.unpack_from("<I", buf, pos)
        pos += 4 + n
    (num_groups,) = struct.unpack_from("<I", buf, pos)
    pos += 4 + 4 * num_groups
    names = [types[k & 0x7FFF] for k in type_index]
    starts = []
    for s in sizes:
        starts.append(pos)
        pos += s
    # footer: number of roots, then the root refs; the only root must be block 0
    if pos + 4 > len(buf):
        raise Refused(f"blocks end at {pos}, file has {len(buf)} bytes")
    (num_roots,) = struct.unpack_from("<I", buf, pos)
    roots = struct.unpack_from(f"<{num_roots}i", buf, pos + 4) if pos + 4 + 4 * num_roots <= len(buf) else None
    if pos + 4 + 4 * num_roots != len(buf) or roots != (0,):
        raise Refused(f"footer at {pos}: roots {num_roots} {roots}, file has {len(buf)} bytes")
    return names, starts, sizes


def av_transform(buf, p):
    """NiAVObject fields of FNV (bs version 34): returns translation, rotation, scale, offset after them."""
    _name, num_extra = struct.unpack_from("<iI", buf, p)
    p += 8 + 4 * num_extra + 4 + 4  # extra refs, controller, flags (uint)
    tr = struct.unpack_from("<3f", buf, p)
    rot = struct.unpack_from("<9f", buf, p + 12)
    (scale,) = struct.unpack_from("<f", buf, p + 48)
    return tr, rot, scale, p + 52


def parse(buf):
    """Check that the file is like the 1,088 read on 2026-12-04 and return
    (box offset, stored box (min, max), vertex box (min, max), shape count).
    Raises Refused otherwise."""
    names, starts, sizes = read_header(buf)
    odd = sorted(set(names) - ALLOWED_TYPES)
    if odd:
        raise Refused(f"block types {odd}")
    for t in ("BSMultiBoundNode", "BSMultiBound", "BSMultiBoundAABB"):
        if names.count(t) != 1:
            raise Refused(f"{names.count(t)} blocks of {t}")
    if names[0] != "BSMultiBoundNode":
        raise Refused(f"block 0 is {names[0]}")
    ia = names.index("BSMultiBoundAABB")
    if sizes[ia] != 24:
        raise Refused(f"BSMultiBoundAABB has {sizes[ia]} bytes")
    box_off = starts[ia]
    c = struct.unpack_from("<3f", buf, box_off)
    e = struct.unpack_from("<3f", buf, box_off + 12)
    box = ([c[k] - e[k] for k in range(3)], [c[k] + e[k] for k in range(3)])

    data_box = {}
    for i, t in enumerate(names):
        if t != "NiTriShapeData":
            continue
        p = starts[i]
        _g, nv, _k, _c, hasv = struct.unpack_from("<iHBBB", buf, p)
        if hasv and nv:
            v = struct.unpack_from(f"<{3 * nv}f", buf, p + 9)
            data_box[i] = ([min(v[k::3]) for k in range(3)], [max(v[k::3]) for k in range(3)])

    mn, mx = [1e30] * 3, [-1e30] * 3
    shapes = 0
    for i, t in enumerate(names):
        if t not in ("BSMultiBoundNode", "BSSegmentedTriShape"):
            continue
        tr, rot, scale, p = av_transform(buf, starts[i])
        if any(abs(a - b) > 1e-6 for a, b in zip(rot, IDENT)) or abs(scale - 1.0) > 1e-6:
            raise Refused(f"block {i} ({t}) has a rotation or a scale {scale}")
        if t == "BSMultiBoundNode":
            if any(abs(v) > 1e-6 for v in tr):
                raise Refused(f"node translation {tr}")
            continue
        (num_props,) = struct.unpack_from("<I", buf, p)
        p += 4 + 4 * num_props + 4  # properties, collision
        (data,) = struct.unpack_from("<i", buf, p)
        if data not in data_box:
            raise Refused(f"shape block {i} has no data block with vertices (ref {data})")
        a, b = data_box[data]
        shapes += 1
        for k in range(3):
            mn[k] = min(mn[k], tr[k] + a[k])
            mx[k] = max(mx[k], tr[k] + b[k])
    if not shapes:
        raise Refused("no shape")
    return box_off, box, (mn, mx), shapes


def out_of_box(box, verts):
    return max(max(box[0][k] - verts[0][k], verts[1][k] - box[1][k]) for k in range(3))


def block_files(root):
    for ws in sorted(os.listdir(root)):
        folder = os.path.join(root, ws, "Blocks")
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if name.lower().endswith(".nif"):
                yield ws, name, os.path.join(folder, name)


def target(mod, ws, name):
    return os.path.join(mod, "meshes", "landscape", "lod", ws, "Blocks", name)


def read(path):
    with open(path, "rb") as f:
        return f.read()


def cmd_scan(root):
    stats = {}
    for ws, name, path in block_files(root):
        s = stats.setdefault(ws, {"files": 0, "multi": 0, "refused": 0, "out>1": 0, "out>64": 0,
                                  "out>1024": 0, "out>4096": 0})
        s["files"] += 1
        try:
            _off, box, verts, shapes = parse(read(path))
        except Refused as e:
            s["refused"] += 1
            print(f"REFUSED {ws}\\{name}: {e}")
            continue
        if shapes > 1:
            s["multi"] += 1
        out = out_of_box(box, verts)
        for lim in (1, 64, 1024, 4096):
            if out > lim:
                s[f"out>{lim}"] += 1
    total = {}
    for ws, s in stats.items():
        print(f"{ws}: " + ", ".join(f"{k} {v}" for k, v in s.items()))
        for k, v in s.items():
            total[k] = total.get(k, 0) + v
    print("all: " + ", ".join(f"{k} {v}" for k, v in total.items()))
    return 1 if total.get("refused") else 0


def new_box_bytes(box, verts):
    lo = [min(box[0][k], verts[0][k]) - MARGIN for k in range(3)]
    hi = [max(box[1][k], verts[1][k]) + MARGIN for k in range(3)]
    c = [(lo[k] + hi[k]) / 2 for k in range(3)]
    e = [(hi[k] - lo[k]) / 2 for k in range(3)]
    return struct.pack("<6f", *c, *e)


def cmd_build(root, mod):
    plans, refused = [], []
    for ws, name, path in block_files(root):
        buf = read(path)
        try:
            off, box, verts, _shapes = parse(buf)
        except Refused as e:
            refused.append(f"{ws}\\{name}: {e}")
            continue
        if out_of_box(box, verts) > NEED:
            plans.append((ws, name, buf, off, new_box_bytes(box, verts)))
    written = 0
    for ws, name, buf, off, box_bytes in plans:
        dst = target(mod, ws, name)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        with open(dst, "wb") as f:
            f.write(buf[:off] + box_bytes + buf[off + 24:])
        written += 1
    for r in refused:
        print("REFUSED", r)
    print(f"files written {written}, refused {len(refused)}")
    return 1 if refused else 0


def cmd_verify(root, mod):
    fails = []
    checked = patched = 0
    worst_patched = worst_other = -1e30
    for ws, name, path in block_files(root):
        src = read(path)
        dst_path = target(mod, ws, name)
        if os.path.exists(dst_path):
            dst = read(dst_path)
            patched += 1
            if len(dst) != len(src):
                fails.append(f"{ws}\\{name}: size {len(dst)}, source {len(src)}")
                continue
            off = parse(src)[0]
            if src[:off] != dst[:off] or src[off + 24:] != dst[off + 24:]:
                fails.append(f"{ws}\\{name}: bytes differ outside the box")
                continue
            if src == dst:
                fails.append(f"{ws}\\{name}: same as the source")
                continue
            buf = dst
        else:
            buf = src
        try:
            _off, box, verts, _shapes = parse(buf)
        except Refused as e:
            fails.append(f"{ws}\\{name}: {e}")
            continue
        checked += 1
        out = out_of_box(box, verts)
        if buf is src:
            worst_other = max(worst_other, out)
            if out > NEED:
                fails.append(f"{ws}\\{name}: not patched, vertices out of box by {out:.2f}")
        else:
            worst_patched = max(worst_patched, out)
            if out > 0.0:
                fails.append(f"{ws}\\{name}: patched, vertices still out of box by {out:.2f}")
    # every file the mod holds must have a source
    srcs = {(ws.lower(), name.lower()) for ws, name, _p in block_files(root)}
    lod_dir = os.path.join(mod, "meshes", "landscape", "lod")
    extra = 0
    for dirpath, _dirs, files in os.walk(mod):
        for f in files:
            rel = os.path.relpath(os.path.join(dirpath, f), lod_dir).split(os.sep)
            if len(rel) != 3 or rel[1].lower() != "blocks" or (rel[0].lower(), rel[2].lower()) not in srcs:
                extra += 1
                fails.append(f"extra file {os.path.join(dirpath, f)}")
    print(f"files checked {checked}, patched {patched}, extra {extra}")
    print(f"largest out of box: patched {worst_patched:.3f}, not patched {worst_other:.3f}")
    for f in fails:
        print("FAIL", f)
    print("verify", "FAILED" if fails else "passed")
    return 1 if fails else 0


def main(argv):
    if len(argv) == 2 and argv[0] == "scan":
        return cmd_scan(argv[1])
    if len(argv) == 3 and argv[0] == "build":
        return cmd_build(argv[1], argv[2])
    if len(argv) == 3 and argv[0] == "verify":
        return cmd_verify(argv[1], argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
