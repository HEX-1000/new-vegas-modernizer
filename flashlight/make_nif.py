"""MU Flashlight: add the reach light's blocks to Pointlight Pip-Light's model.

    python flashlight/make_nif.py

Reads `orig/pointlight.nif` (the installed file, 1,876 bytes, 17 blocks) and writes
`mod/meshes/RoniFlashlight/pointlight.nif` with four more blocks under `RoniMasterLightNode`:

- 17 `MUReach`, a node at (0, 650, 15) with the point light below as its child and its effect (as `Light4` has
  its light): a copy of block 11 with a new name and new references;
- 18 `MUReach:1`, the point light: a copy of block 12 (`Light4:1`) with a new name and its own text block;
- 19 the light's `LIGH_EDID` text `MUFlashlightReach`: a copy of block 13 with a new string;
- 20 `MUReachAim`, an empty node at (0, 2600, 0): the far end of the line the frame function casts its ray along.

The header's block count, type index list, size list and strings and the master node's child list are updated;
the 17 old blocks keep their bytes except that child list, which the script checks.

Design: docs/feature-plan.md, F9, "The reach, decided" and "The reach, to build", step 3.
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tools"))
from nif_nodes import read_header  # noqa: E402

SRC = HERE / "orig" / "pointlight.nif"
DST = HERE / "mod" / "meshes" / "RoniFlashlight" / "pointlight.nif"

REACH_POS = (0.0, 650.0, 15.0)
AIM_POS = (0.0, 2600.0, 0.0)
NEW_STRINGS = ["MUReach", "MUReach:1", "MUFlashlightReach", "MUReachAim"]


def split(buf):
    """The file as header fields, a list of block bytes and the footer bytes."""
    h = read_header(buf)
    blocks = []
    pos = h["data"]
    for size in h["sizes"]:
        blocks.append(bytearray(buf[pos:pos + size]))
        pos += size
    head_line = buf[:buf.index(b"\n") + 1]
    p = len(head_line)
    fixed = buf[p:p + 13 + 4]  # version, endian, user version, block count, BS version
    p += 17
    short = bytearray()
    for _ in range(3):
        n = buf[p]
        short += buf[p:p + 1 + n]
        p += 1 + n
    return h, head_line, fixed, bytes(short), blocks, buf[pos:]


def join(h, head_line, fixed, short, types, type_index, blocks, strings, footer):
    out = bytearray(head_line)
    out += fixed[:9] + struct.pack("<I", len(blocks)) + fixed[13:17]
    out += short
    out += struct.pack("<H", len(types))
    for t in types:
        out += struct.pack("<I", len(t)) + t.encode("latin-1")
    out += struct.pack(f"<{len(blocks)}H", *type_index)
    out += struct.pack(f"<{len(blocks)}I", *[len(b) for b in blocks])
    out += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        out += struct.pack("<I", len(s)) + s.encode("latin-1")
    out += struct.pack("<I", 0)  # no groups
    for b in blocks:
        out += b
    out += footer
    return bytes(out)


# Offsets inside the blocks, for this file (NIF 20.2.0.7, user version 11, BS version 34). NiAVObject: name 0,
# extra count 4, extra refs 8.., then controller, flags (u16 + u16), translation (3 floats), rotation (9), scale,
# property count, collision. NiNode then: child count, children, effect count, effects.
def node_layout(b):
    num_extra = struct.unpack_from("<I", b, 4)[0]
    p = 8 + 4 * num_extra
    trans = p + 4 + 4
    p = trans + 12 + 36 + 4
    num_props = struct.unpack_from("<I", b, p)[0]
    p += 4 + 4 * num_props + 4
    return {"extra": 8, "num_extra": num_extra, "trans": trans, "children": p}


def node_lists(b):
    lay = node_layout(b)
    p = lay["children"]
    n = struct.unpack_from("<I", b, p)[0]
    kids = list(struct.unpack_from(f"<{n}i", b, p + 4))
    q = p + 4 + 4 * n
    m = struct.unpack_from("<I", b, q)[0]
    effects = list(struct.unpack_from(f"<{m}i", b, q + 4))
    assert q + 4 + 4 * m == len(b), (q, m, len(b))
    return kids, effects


def set_node_lists(b, kids, effects):
    lay = node_layout(b)
    head = bytes(b[:lay["children"]])
    tail = struct.pack(f"<I{len(kids)}i", len(kids), *kids) + struct.pack(f"<I{len(effects)}i", len(effects), *effects)
    return bytearray(head + tail)


def build(buf):
    h, head_line, fixed, short, blocks, footer = split(buf)
    types = list(h["types"])
    type_index = list(h["type_index"])
    strings = list(h["strings"])
    tname = lambda i: types[type_index[i] & 0x7FFF]  # noqa: E731
    name = lambda i: strings[struct.unpack_from("<i", blocks[i], 0)[0]]  # noqa: E731

    assert len(blocks) == 17, len(blocks)
    for s in NEW_STRINGS:
        assert s not in strings, "already has " + s
    by_name = {name(i): i for i in range(len(blocks)) if tname(i) != "NiStringExtraData"}
    master = by_name["RoniMasterLightNode"]
    l4 = by_name["Light4"]
    l4_light = by_name["Light4:1"]
    kids, effects = node_lists(blocks[l4])
    assert kids == [l4_light] and effects == [l4_light], (kids, effects)
    assert struct.unpack_from("<I", blocks[l4_light], 4)[0] == 1
    l4_text = struct.unpack_from("<i", blocks[l4_light], 8)[0]
    assert tname(l4_text) == "NiStringExtraData"
    assert strings[struct.unpack_from("<i", blocks[l4_text], 4)[0]] == "RoniFlashlightLightFar"

    sid = {}
    for s in NEW_STRINGS:
        sid[s] = len(strings)
        strings.append(s)
    reach, reach_light, reach_text, aim = 17, 18, 19, 20

    b = bytearray(blocks[l4])
    struct.pack_into("<i", b, 0, sid["MUReach"])
    struct.pack_into("<3f", b, node_layout(b)["trans"], *REACH_POS)
    b = set_node_lists(b, [reach_light], [reach_light])
    new = [b]

    b = bytearray(blocks[l4_light])
    struct.pack_into("<i", b, 0, sid["MUReach:1"])
    struct.pack_into("<i", b, 8, reach_text)
    new.append(b)

    b = bytearray(blocks[l4_text])
    struct.pack_into("<i", b, 4, sid["MUFlashlightReach"])
    new.append(b)

    b = bytearray(blocks[l4])
    struct.pack_into("<i", b, 0, sid["MUReachAim"])
    struct.pack_into("<3f", b, node_layout(b)["trans"], *AIM_POS)
    b = set_node_lists(b, [], [])
    new.append(b)

    old_blocks = [bytes(x) for x in blocks]
    mkids, meffects = node_lists(blocks[master])
    assert len(mkids) == 5 and meffects == []
    blocks[master] = set_node_lists(blocks[master], mkids + [reach, aim], meffects)
    blocks += new
    type_index += [type_index[l4], type_index[l4_light], type_index[l4_text], type_index[l4]]
    out = join(h, head_line, fixed, short, types, type_index, blocks, strings, footer)
    return out, old_blocks, master


def check(old_buf, new_buf, old_blocks, master):
    h, _, _, _, blocks, footer = split(new_buf)
    assert len(blocks) == 21
    assert h["strings"][:15] == read_header(old_buf)["strings"]
    for i, ob in enumerate(old_blocks):
        if i == master:
            assert bytes(blocks[i][:node_layout(ob)["children"]]) == ob[:node_layout(ob)["children"]]
            continue
        assert bytes(blocks[i]) == ob, "block %d changed" % i
    assert footer == split(old_buf)[5]


def main():
    buf = SRC.read_bytes()
    if len(buf) != 1876:
        sys.exit("orig/pointlight.nif is %d bytes, not 1,876: not the installed 2.1.0 file" % len(buf))
    out, old_blocks, master = build(buf)
    check(buf, out, old_blocks, master)
    DST.parent.mkdir(parents=True, exist_ok=True)
    DST.write_bytes(out)
    print("wrote %s, %d bytes (was %d); 17 old blocks kept, only the master node's child list grew"
          % (DST, len(out), len(buf)))


if __name__ == "__main__":
    main()
