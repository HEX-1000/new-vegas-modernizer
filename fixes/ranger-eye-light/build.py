"""Remove the point light from the Ranger Helmet Lumen Lights eye meshes, keep the glow.

Wild Card's ArmorMerge.esp gives the Ranger Helmet (00145EC5) a biped model list with two eye-glow
addons, armor\\headgear\\combatrangerhelmet\\EyeLightRed.nif and EyeLightGreen.nif. Each mesh carries an
NiPointLight on Bip01 Head (its colour comes from the LIGH record named in its LIGH_EDID string), so the
player wearing the helmet has a light at the camera. Without the meshes the helmet shows the red
missing-model mark, on the player and on every Ranger NPC.

This script copies the two meshes into an MO2 mod of their own. In each copy every reference from an NiNode
to the NiPointLight (children and effects lists) is set to -1, so the light is no longer in the scene graph,
and the light's Dimmer is set to 0. File size and every other block stay the same. The source mod is read,
never written.

Usage:
  python build.py            write the patched meshes into the MU mod folder
  python build.py --check    parse and print what would change, write nothing
"""
import argparse
import os
import struct
import sys

ROOT = r"C:\Modlists\FNV Wild Card"
SRC = os.path.join(ROOT, "mods", "[PH] Ranger Helmet Lumen Lights")
DST = os.path.join(ROOT, "mods", "[NoDelete] MU Ranger Helmet No Eye Light")
REL = os.path.join("meshes", "armor", "headgear", "combatrangerhelmet")
NAMES = ["EyeLightRed.nif", "EyeLightGreen.nif"]


class Reader:
    def __init__(self, buf: bytes | bytearray, pos: int = 0):
        self.buf, self.pos = buf, pos

    def u8(self) -> int:
        self.pos += 1
        return self.buf[self.pos - 1]

    def u16(self) -> int:
        self.pos += 2
        return struct.unpack_from("<H", self.buf, self.pos - 2)[0]

    def u32(self) -> int:
        self.pos += 4
        return struct.unpack_from("<I", self.buf, self.pos - 4)[0]

    def skip(self, n: int) -> None:
        self.pos += n

    def sized(self) -> bytes:
        n = self.u32()
        self.pos += n
        return self.buf[self.pos - n:self.pos]

    def ref_list(self) -> list[int]:
        """A uint count followed by that many 4-byte refs; returns the offsets of the refs."""
        n = self.u32()
        offs = [self.pos + 4 * i for i in range(n)]
        self.pos += 4 * n
        return offs


def blocks(buf: bytes | bytearray) -> tuple[int, list[tuple[str, int, int]]]:
    """Return (BS version, [(block type, start, size)]) for a 20.2.0.7 Bethesda nif."""
    r = Reader(buf, buf.index(b"\n") + 1)
    version, _endian, user_version, nblocks = r.u32(), r.u8(), r.u32(), r.u32()
    if version != 0x14020007 or user_version < 3:
        raise ValueError(f"unexpected nif version {version:08X}/{user_version}")
    bsver = r.u32()
    for _ in range(3):  # author, process script, export script
        r.skip(r.u8())
    types = [r.sized().decode("latin1") for _ in range(r.u16())]
    tindex = [r.u16() for _ in range(nblocks)]
    sizes = [r.u32() for _ in range(nblocks)]
    nstrings = r.u32()
    r.u32()  # max string length
    for _ in range(nstrings):
        r.sized()
    r.skip(4 * r.u32())  # groups
    out, pos = [], r.pos
    for i in range(nblocks):
        out.append((types[tindex[i] & 0x7FFF], pos, sizes[i]))
        pos += sizes[i]
    if pos > len(buf):
        raise ValueError("block sizes run past the end of the file")
    return bsver, out


def av_object(r: Reader, bsver: int) -> None:
    """Skip NiObjectNET and NiAVObject fields."""
    r.u32()  # name
    r.ref_list()  # extra data
    r.u32()  # controller
    r.skip(4 if bsver > 26 else 2)  # flags
    r.skip(12 + 36 + 4)  # translation, rotation, scale
    r.ref_list()  # properties
    r.u32()  # collision object


def light_dimmer(buf: bytes | bytearray, start: int, size: int, bsver: int) -> int:
    """Offset of the Dimmer of an NiPointLight block, checked against the block size."""
    r = Reader(buf, start)
    av_object(r, bsver)
    r.u8()  # switch state
    r.ref_list()  # affected nodes
    off = r.pos
    r.skip(4 + 36 + 12)  # dimmer, ambient, diffuse, specular, three attenuations
    if r.pos != start + size:
        raise ValueError(f"NiPointLight layout does not match its size ({r.pos - start} vs {size})")
    return off


def node_refs(buf: bytes | bytearray, start: int, size: int, bsver: int) -> list[int]:
    """Offsets of the child and effect refs of an NiNode block, checked against the block size."""
    r = Reader(buf, start)
    av_object(r, bsver)
    offs = r.ref_list() + r.ref_list()  # children, effects
    if r.pos != start + size:
        raise ValueError(f"NiNode layout does not match its size ({r.pos - start} vs {size})")
    return offs


def patch(buf: bytearray, name: str) -> None:
    bsver, bl = blocks(buf)
    lights = {i for i, (t, _, _) in enumerate(bl) if t == "NiPointLight"}
    if not lights:
        sys.exit(f"{name}: no NiPointLight found")
    cut = 0
    for i, (t, start, size) in enumerate(bl):
        if t == "NiPointLight":
            off = light_dimmer(buf, start, size, bsver)
            print(f"{name}: NiPointLight block {i}, dimmer {struct.unpack_from('<f', buf, off)[0]:g} -> 0")
            struct.pack_into("<f", buf, off, 0.0)
        elif t == "NiNode":
            for off in node_refs(buf, start, size, bsver):
                ref = struct.unpack_from("<i", buf, off)[0]
                if ref in lights:
                    print(f"{name}: NiNode block {i} ref to light {ref} -> -1")
                    struct.pack_into("<i", buf, off, -1)
                    cut += 1
    if not cut:
        sys.exit(f"{name}: no node references the light; nothing detached")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    for name in NAMES:
        src = os.path.join(SRC, REL, name)
        buf = bytearray(open(src, "rb").read())
        size = len(buf)
        patch(buf, name)
        assert len(buf) == size
        if args.check:
            continue
        dst_dir = os.path.join(DST, REL)
        os.makedirs(dst_dir, exist_ok=True)
        with open(os.path.join(dst_dir, name), "wb") as f:
            f.write(buf)
        print(f"  wrote {os.path.join(dst_dir, name)}")
    if not args.check:
        meta = os.path.join(DST, "meta.ini")
        if not os.path.exists(meta):
            with open(meta, "w", encoding="utf-8", newline="\r\n") as f:
                f.write("[General]\nmodid=0\nversion=1.0\ncomments=Eye meshes of Ranger Helmet Lumen Lights "
                        "without the point light. Built by mash-ups/fixes/ranger-eye-light/build.py\n")


if __name__ == "__main__":
    main()
