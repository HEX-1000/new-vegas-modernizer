"""Print the local transform of named blocks in a Gamebryo NIF (20.2.0.7, FO3/FNV).

Usage: python tools/nif_nodes.py <file.nif> [name-prefix]

For every block whose name starts with the prefix (default: all named
NiAVObject blocks) it prints the block type, translation, the 3x3 rotation as
stored, and the Euler angles JIP LN's GetNifBlockRotation returns for it in
mode 0 (ToEulerPRY) and mode 2 (ToEulerPRYInv), in degrees.

The Euler formulas are transcribed from JIP-LN-NVSE internal/Ni_types.cpp
(NiMatrix33::ToEulerPRY, ToEulerPRYInv), with m[] the nine floats in file
order, which is also the order in memory.
"""
import math
import struct
import sys


def read_header(buf):
    pos = buf.index(b"\n") + 1
    version, endian, user_version, num_blocks = struct.unpack_from("<IBII", buf, pos)
    pos += 13
    if version != 0x14020007:
        raise SystemExit(f"unsupported NIF version {version:#x}")
    (bs_version,) = struct.unpack_from("<I", buf, pos)
    pos += 4
    for _ in range(3):  # creator, export info 1, export info 2
        n = buf[pos]
        pos += 1 + n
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
    strings = []
    for _ in range(num_strings):
        (n,) = struct.unpack_from("<I", buf, pos)
        pos += 4
        strings.append(buf[pos:pos + n].decode("latin-1"))
        pos += n
    (num_groups,) = struct.unpack_from("<I", buf, pos)
    pos += 4 + 4 * num_groups
    return {
        "user_version": user_version, "bs_version": bs_version, "types": types,
        "type_index": type_index, "sizes": sizes, "strings": strings, "data": pos,
    }


AV_TYPES = {
    "NiNode", "BSFadeNode", "NiTriStrips", "NiTriShape", "NiBillboardNode",
    "BSOrderedNode", "BSMultiBoundNode", "NiSwitchNode", "BSValueNode",
    "BSBlastNode", "BSDamageStage", "BSMasterParticleSystem", "NiBSBoneLODController",
}


def to_euler_pry(m):
    return (math.atan2(m[5], m[8]), math.asin(max(-1.0, min(1.0, -m[2]))), math.atan2(m[1], m[0]))


def to_euler_pry_inv(m):
    return (math.atan2(m[7], m[8]), math.asin(max(-1.0, min(1.0, -m[6]))), math.atan2(m[3], m[0]))


def av_objects(buf):
    h = read_header(buf)
    pos = h["data"]
    out = []
    for i, size in enumerate(h["sizes"]):
        tname = h["types"][h["type_index"][i] & 0x7FFF]
        if tname in AV_TYPES:
            p = pos
            name_idx, num_extra = struct.unpack_from("<iI", buf, p)
            p += 8 + 4 * num_extra + 4  # extra data refs, controller
            p += 4  # flags (u16) and an unknown u16, BS version > 26
            t = struct.unpack_from("<3f", buf, p)
            m = struct.unpack_from("<9f", buf, p + 12)
            (scale,) = struct.unpack_from("<f", buf, p + 48)
            name = h["strings"][name_idx] if 0 <= name_idx < len(h["strings"]) else ""
            out.append({"index": i, "type": tname, "name": name, "t": t, "m": m, "scale": scale})
        pos += size
    return out


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    prefix = sys.argv[2] if len(sys.argv) > 2 else ""
    with open(sys.argv[1], "rb") as f:
        buf = f.read()
    deg = 180.0 / math.pi
    for o in av_objects(buf):
        if not o["name"] or not o["name"].startswith(prefix):
            continue
        m = o["m"]
        e = [a * deg for a in to_euler_pry(m)]
        ei = [a * deg for a in to_euler_pry_inv(m)]
        det = (m[0] * (m[4] * m[8] - m[5] * m[7]) - m[1] * (m[3] * m[8] - m[5] * m[6])
               + m[2] * (m[3] * m[7] - m[4] * m[6]))
        print(f"[{o['index']}] {o['type']} {o['name']}")
        print("    translation %.4f %.4f %.4f  scale %.4f  det %.5f" % (*o["t"], o["scale"], det))
        print("    rotation    %.5f %.5f %.5f | %.5f %.5f %.5f | %.5f %.5f %.5f" % m)
        print("    euler PRY   %.3f %.3f %.3f   euler PRYInv %.3f %.3f %.3f" % (*e, *ei))


if __name__ == "__main__":
    main()
