"""Print every block of the flashlight's pointlight.nif: type, name, translation, children and effects of a node,
the extra data and light fields of a point light, the text of a string extra data.

    python flashlight/nif_dump.py [file.nif]

Default file: mod/meshes/RoniFlashlight/pointlight.nif. Reads NIF 20.2.0.7 with BS version 34 (FNV) and only the
four block types this file has (BSFadeNode, NiNode, NiPointLight, NiStringExtraData).
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "tools"))
from nif_nodes import read_header  # noqa: E402


def av_part(buf, p, strings):
    """NiAVObject fields from p; returns (dict, position after them)."""
    name_idx, num_extra = struct.unpack_from("<iI", buf, p)
    extra = list(struct.unpack_from(f"<{num_extra}i", buf, p + 8))
    p += 8 + 4 * num_extra
    controller, flags = struct.unpack_from("<iH", buf, p)
    p += 8
    t = struct.unpack_from("<3f", buf, p)
    scale = struct.unpack_from("<f", buf, p + 48)[0]
    p += 52
    num_props = struct.unpack_from("<I", buf, p)[0]
    p += 4 + 4 * num_props + 4
    name = strings[name_idx] if 0 <= name_idx < len(strings) else ""
    return {"name": name, "extra": extra, "flags": flags, "t": t, "scale": scale}, p


def dump(buf):
    h = read_header(buf)
    strings = h["strings"]
    print("%d blocks, %d strings, types %s" % (len(h["sizes"]), len(strings), ", ".join(h["types"])))
    pos = h["data"]
    for i, size in enumerate(h["sizes"]):
        tname = h["types"][h["type_index"][i] & 0x7FFF]
        end = pos + size
        if tname in ("BSFadeNode", "NiNode"):
            av, p = av_part(buf, pos, strings)
            n = struct.unpack_from("<I", buf, p)[0]
            kids = list(struct.unpack_from(f"<{n}i", buf, p + 4))
            p += 4 + 4 * n
            m = struct.unpack_from("<I", buf, p)[0]
            effects = list(struct.unpack_from(f"<{m}i", buf, p + 4))
            p += 4 + 4 * m
            print("[%d] %s %s  at (%g, %g, %g)  children %s  effects %s"
                  % (i, tname, av["name"], *av["t"], kids, effects))
        elif tname == "NiPointLight":
            av, p = av_part(buf, pos, strings)
            switch, num_aff = struct.unpack_from("<BI", buf, p)
            p += 5 + 4 * num_aff
            dimmer = struct.unpack_from("<f", buf, p)[0]
            amb = struct.unpack_from("<3f", buf, p + 4)
            dif = struct.unpack_from("<3f", buf, p + 16)
            spec = struct.unpack_from("<3f", buf, p + 28)
            att = struct.unpack_from("<3f", buf, p + 40)
            p += 52
            print("[%d] %s %s  at (%g, %g, %g)  extra %s  switch %d  dimmer %g  diffuse %s  attenuation %s"
                  % (i, tname, av["name"], *av["t"], av["extra"], switch, dimmer, dif, att))
        elif tname == "NiStringExtraData":
            name_idx, str_idx = struct.unpack_from("<ii", buf, pos)
            p = pos + 8
            print("[%d] %s %s = %s" % (i, tname, strings[name_idx], strings[str_idx]))
        else:
            p = end
            print("[%d] %s (not read)" % (i, tname))
        if p != end:
            print("    read %d of %d bytes" % (p - pos, size))
        pos = end
    roots = struct.unpack_from("<I", buf, pos)[0]
    print("roots: %s; file end at %d of %d" % (list(struct.unpack_from(f"<{roots}i", buf, pos + 4)),
                                             pos + 4 + 4 * roots, len(buf)))


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "mod" / "meshes" / "RoniFlashlight" / "pointlight.nif"
    dump(path.read_bytes())


if __name__ == "__main__":
    main()
