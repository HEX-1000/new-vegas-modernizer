"""Skin and animation dumps of FO3/FNV NIF and KF files, with a file finder for an MO2 profile.

    python tools/nif_skin.py --mo2 <instance> --profile <profile> where <meshes-relative path>...
    python tools/nif_skin.py --mo2 <instance> --profile <profile> skin  <path or meshes-relative path>...
    python tools/nif_skin.py --mo2 <instance> --profile <profile> kf    <path or meshes-relative path>...
    python tools/nif_skin.py --mo2 <instance> --profile <profile> nodes <path or meshes-relative path> [prefix]
    python tools/nif_skin.py --mo2 <instance> --profile <profile> blocks <path or meshes-relative path>...

where:  the loose file that wins in the profile (the mod nearest the top of modlist.txt), every other
        enabled mod that carries it, and the archives that hold it.
skin:   for every skinned shape: its name, vertex count, the bounds of its vertices, the skin's own
        transform, and per bone the name, the bind transform's translation and scale and the count
        and weight sum of its vertices.
kf:     for every controlled block of every sequence: the node, the interpolator's fixed
        translation, rotation and scale, and the range of its translation and scale keys.
nodes:  every named node with its parent, local translation and local scale.
blocks: every block with its type and size; flags of shapes, shader properties, geometry data and
        skin partitions.

A meshes-relative path that is no file on disk is looked up in the profile: loose files first, then
the archives of the game's Data folder and of the enabled mods (the first archive that holds it is
read; `where` lists them all). NIF version 20.2.0.7 only.
"""
import argparse
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from nif_nodes import read_header, AV_TYPES  # noqa: E402

FLT_UNSET = -3.0e38  # NiTransformInterpolator writes -FLT_MAX for "no fixed value"
GEOM_TYPES = {"NiTriStrips", "NiTriShape"}
NODE_TYPES = AV_TYPES - GEOM_TYPES - {"NiBSBoneLODController"}


# ---------------------------------------------------------------- the profile's files

def enabled_mods(mo2: Path, profile: str):
    lines = (mo2 / "profiles" / profile / "modlist.txt").read_text(encoding="utf-8").splitlines()
    return [ln[1:] for ln in lines if ln.startswith("+")]


def game_data(mo2: Path) -> Path:
    for ln in (mo2 / "ModOrganizer.ini").read_text(encoding="utf-8", errors="replace").splitlines():
        if ln.startswith("gamePath="):
            v = ln.split("=", 1)[1]
            if v.startswith("@ByteArray(") and v.endswith(")"):
                v = v[len("@ByteArray("):-1]
            return Path(v.replace("\\\\", "\\")) / "Data"
    raise SystemExit("no gamePath in ModOrganizer.ini")


class Bsa:
    """Name table of a version 104 archive; data read on demand."""

    def __init__(self, path: Path):
        self.path = path
        self.files = {}
        with open(path, "rb") as f:
            head = f.read(36)
            if head[:4] != b"BSA\0":
                return
            _ver, _off, self.flags, n_folders, n_files, len_folders, len_names, _ff = struct.unpack_from("<8I", head, 4)
            folders = [struct.unpack("<QII", f.read(16)) for _ in range(n_folders)]
            recs = []
            for _hash, count, _offset in folders:
                n = f.read(1)[0]
                name = f.read(n)[:-1].decode("latin-1").lower()
                for _ in range(count):
                    _h, size, offset = struct.unpack("<QII", f.read(16))
                    recs.append((name, size, offset))
            names = f.read(len_names).split(b"\0")
            for (folder, size, offset), nm in zip(recs, names):
                self.files[folder + "\\" + nm.decode("latin-1").lower()] = (size, offset)

    def read(self, key: str) -> bytes:
        size, offset = self.files[key]
        packed = bool(self.flags & 4) != bool(size & 0x40000000)
        size &= 0x3FFFFFFF
        with open(self.path, "rb") as f:
            f.seek(offset)
            raw = f.read(size)
        if self.flags & 0x100:  # the file's own name first
            raw = raw[1 + raw[0]:]
        return zlib.decompress(raw[4:]) if packed else raw


class Profile:
    def __init__(self, mo2: Path, profile: str):
        self.mo2 = mo2
        self.mods = enabled_mods(mo2, profile)
        self.data = game_data(mo2)
        self._bsas = None

    def loose(self, rel: str):
        """[(mod name or 'game Data', path)] highest priority first."""
        out = [(m, self.mo2 / "mods" / m / "meshes" / rel) for m in self.mods]
        out.append(("game Data", self.data / "meshes" / rel))
        return [(m, p) for m, p in out if p.is_file()]

    def bsas(self):
        if self._bsas is None:
            paths = sorted(self.data.glob("*.bsa"))
            for m in self.mods:
                paths += sorted((self.mo2 / "mods" / m).glob("*.bsa"))
            self._bsas = [Bsa(p) for p in paths]
        return self._bsas

    def archived(self, rel: str):
        key = "meshes\\" + rel.replace("/", "\\").lower()
        return [(b, key) for b in self.bsas() if key in b.files]

    def load(self, arg: str):
        """(bytes, where it came from) for a path on disk or a meshes-relative path."""
        p = Path(arg)
        if p.is_file():
            return p.read_bytes(), str(p)
        rel = arg.replace("\\", "/")
        if rel.lower().startswith("meshes/"):
            rel = rel[7:]
        have = self.loose(rel)
        if have:
            return have[0][1].read_bytes(), f"loose, {have[0][0]}"
        arch = self.archived(rel)
        if arch:
            b, key = arch[0]
            return b.read(key), f"archive {b.path.name}"
        raise SystemExit(f"not found loose or in an archive: {arg}")


# ---------------------------------------------------------------- NIF blocks

class Nif:
    def __init__(self, buf: bytes):
        self.buf = buf
        self.h = read_header(buf)
        self.offsets, pos = [], self.h["data"]
        for size in self.h["sizes"]:
            self.offsets.append(pos)
            pos += size
        self.types = [self.h["types"][i & 0x7FFF] for i in self.h["type_index"]]

    def string(self, idx: int) -> str:
        s = self.h["strings"]
        return s[idx] if 0 <= idx < len(s) else ""

    def av(self, i: int):
        """name, translation, rotation, scale, offset after the NiAVObject part."""
        p = self.offsets[i]
        name_idx, num_extra = struct.unpack_from("<iI", self.buf, p)
        p += 8 + 4 * num_extra + 4 + 4
        t = struct.unpack_from("<3f", self.buf, p)
        r = struct.unpack_from("<9f", self.buf, p + 12)
        (s,) = struct.unpack_from("<f", self.buf, p + 48)
        p += 52
        (num_props,) = struct.unpack_from("<I", self.buf, p)
        p += 4 + 4 * num_props + 4
        return self.string(name_idx), t, r, s, p

    def children(self, i: int):
        *_, p = self.av(i)
        (n,) = struct.unpack_from("<I", self.buf, p)
        return [c for c in struct.unpack_from(f"<{n}i", self.buf, p + 4) if c >= 0]


def fmt3(v):
    return "(" + ", ".join(f"{x:8.3f}" for x in v) + ")"


def skin_dump(nif: Nif):
    buf = nif.buf
    for i, t in enumerate(nif.types):
        if t not in GEOM_TYPES:
            continue
        name, _t, _r, _s, p = nif.av(i)
        data_ref, skin_ref = struct.unpack_from("<ii", buf, p)
        line = f"shape {i} {t} '{name}'"
        if data_ref >= 0:
            d = nif.offsets[data_ref]
            (num_v,) = struct.unpack_from("<H", buf, d + 4)
            has_v = buf[d + 8]
            if has_v and num_v:
                vs = struct.unpack_from(f"<{3 * num_v}f", buf, d + 9)
                lo = [min(vs[k::3]) for k in range(3)]
                hi = [max(vs[k::3]) for k in range(3)]
                line += f"  {num_v} vertices, bounds {fmt3(lo)} to {fmt3(hi)}"
        print(line)
        if skin_ref < 0:
            print("    not skinned")
            continue
        s = nif.offsets[skin_ref]
        sd_ref, part_ref, root, num_bones = struct.unpack_from("<iiiI", buf, s)
        bones = struct.unpack_from(f"<{num_bones}i", buf, s + 16)
        root_name = nif.av(root)[0] if root >= 0 else "?"
        print(f"    {nif.types[skin_ref]} root '{root_name}', {num_bones} bones, partition block {part_ref}")
        if nif.types[skin_ref] == "BSDismemberSkinInstance":
            q = s + 16 + 4 * num_bones
            (n_parts,) = struct.unpack_from("<i", buf, q)
            parts = [struct.unpack_from("<HH", buf, q + 4 + 4 * k) for k in range(n_parts)]
            print("    body parts (flags, part): " + ", ".join(f"({a:#x}, {b})" for a, b in parts))
        d = nif.offsets[sd_ref]
        rot = struct.unpack_from("<9f", buf, d)
        tr = struct.unpack_from("<3f", buf, d + 36)
        (sc,) = struct.unpack_from("<f", buf, d + 48)
        (n2,) = struct.unpack_from("<I", buf, d + 52)
        has_w = buf[d + 56]
        ident = all(abs(a - b) < 1e-4 for a, b in zip(rot, (1, 0, 0, 0, 1, 0, 0, 0, 1)))
        print(f"    skin transform: translation {fmt3(tr)} scale {sc:.4f} rotation {'identity' if ident else fmt3(rot)}")
        q = d + 57
        for k in range(n2):
            btr = struct.unpack_from("<3f", buf, q + 36)
            (bsc,) = struct.unpack_from("<f", buf, q + 48)
            (nv,) = struct.unpack_from("<H", buf, q + 68)
            q += 70
            wsum = 0.0
            if has_w:
                for j in range(nv):
                    wsum += struct.unpack_from("<f", buf, q + 6 * j + 2)[0]
                q += 6 * nv
            bname = nif.av(bones[k])[0] if bones[k] >= 0 else "?"
            flag = "" if abs(bsc - 1.0) < 1e-3 else "   <-- bind scale"
            print(f"      {bname:28s} bind t {fmt3(btr)} s {bsc:.4f}  {nv:5d} verts, weight {wsum:8.2f}{flag}")


def nodes_dump(nif: Nif, prefix: str):
    parent = {}
    for i, t in enumerate(nif.types):
        if t in NODE_TYPES:
            for c in nif.children(i):
                parent[c] = i
    for i, t in enumerate(nif.types):
        if t not in AV_TYPES or t == "NiBSBoneLODController":
            continue
        name, tr, _r, sc, _p = nif.av(i)
        if prefix and not name.lower().startswith(prefix.lower()):
            continue
        pname = nif.av(parent[i])[0] if i in parent else "-"
        flag = "" if abs(sc - 1.0) < 1e-3 else "   <-- scale"
        print(f"{i:4d} {t:12s} {name:30s} parent {pname:26s} t {fmt3(tr)} s {sc:.4f}{flag}")


SHADER_TYPES = {"BSShaderPPLightingProperty", "BSShaderNoLightingProperty", "Lighting30ShaderProperty",
                "BSShaderLightingProperty", "SkyShaderProperty", "TileShaderProperty", "WaterShaderProperty",
                "TallGrassShaderProperty", "HairShaderProperty", "VolumetricFogShaderProperty"}


def blocks_dump(nif: Nif):
    """Every block with its type and size; flags of shapes, shader properties and skin partitions."""
    buf = nif.buf
    for i, t in enumerate(nif.types):
        o = nif.offsets[i]
        line = f"{i:4d} {t:30s} {nif.h['sizes'][i]:7d}"
        if t in AV_TYPES and t != "NiBSBoneLODController":
            name_idx, num_extra = struct.unpack_from("<iI", buf, o)
            extras = struct.unpack_from(f"<{num_extra}i", buf, o + 8)
            p = o + 8 + 4 * num_extra
            ctl, flags = struct.unpack_from("<iI", buf, p)
            (num_props,) = struct.unpack_from("<I", buf, p + 8 + 52)
            props = struct.unpack_from(f"<{num_props}i", buf, p + 8 + 52 + 4)
            line += f" '{nif.string(name_idx)}' flags {flags:#x} extra {list(extras)} ctl {ctl} props {list(props)}"
        elif t in SHADER_TYPES:
            name_idx, num_extra = struct.unpack_from("<iI", buf, o)
            p = o + 8 + 4 * num_extra + 4
            nflags, stype, f1, f2, env = struct.unpack_from("<HIIIf", buf, p)
            line += f" shader type {stype} flags1 {f1:#010x} flags2 {f2:#010x} env {env:.2f} ni flags {nflags:#x}"
        elif t == "NiSkinPartition":
            (n,) = struct.unpack_from("<I", buf, o)
            p = o + 4
            parts = []
            for _ in range(n):
                nv, ntri, nb, nstrips, nw = struct.unpack_from("<5H", buf, p)
                p += 10
                bones = struct.unpack_from(f"<{nb}H", buf, p)
                p += 2 * nb
                has_map = buf[p]
                p += 1 + (2 * nv if has_map else 0)
                has_w = buf[p]
                p += 1 + (4 * nv * nw if has_w else 0)
                lens = struct.unpack_from(f"<{nstrips}H", buf, p)
                p += 2 * nstrips
                has_faces = buf[p]
                p += 1
                if has_faces:
                    p += 2 * sum(lens) if nstrips else 6 * ntri
                has_idx = buf[p]
                p += 1 + (nv * nw if has_idx else 0)
                parts.append(f"[{nv} verts, {ntri} tris, {nb} bones {list(bones)}, {nstrips} strips, {nw} weights/vert,"
                             f" map {has_map} weights {has_w} faces {has_faces} indices {has_idx}]")
            line += f" {n} partitions: " + " ".join(parts) + f" (read {p - o} of {nif.h['sizes'][i]})"
        elif t in ("NiTriShapeData", "NiTriStripsData"):
            (nv,) = struct.unpack_from("<H", buf, o + 4)
            keep, comp, has_v = buf[o + 6], buf[o + 7], buf[o + 8]
            p = o + 9 + (12 * nv if has_v else 0)
            (vflags,) = struct.unpack_from("<H", buf, p)
            has_n = buf[p + 2]
            p += 3
            if has_n:
                p += 12 * nv * (3 if vflags & 0xF000 else 1)
            cx, cy, cz, rad = struct.unpack_from("<4f", buf, p)
            has_c = buf[p + 16]
            line += (f" {nv} verts, keep {keep} compress {comp}, vector flags {vflags:#x}, normals {has_n}, colors {has_c},"
                     f" centre {fmt3((cx, cy, cz))} radius {rad:.2f}")
        elif t in ("NiStringExtraData", "BSXFlags", "NiIntegerExtraData"):
            (name_idx,) = struct.unpack_from("<i", buf, o)
            (val,) = struct.unpack_from("<i", buf, o + 4)
            line += f" '{nif.string(name_idx)}' = {nif.string(val) if t == 'NiStringExtraData' else val}"
        elif t == "BSShaderTextureSet":
            (n,) = struct.unpack_from("<I", buf, o)
            p, names = o + 4, []
            for _ in range(n):
                (ln,) = struct.unpack_from("<I", buf, p)
                names.append(buf[p + 4:p + 4 + ln].decode("latin-1"))
                p += 4 + ln
            line += " " + " | ".join(x for x in names if x)
        elif t in ("NiSkinInstance", "BSDismemberSkinInstance"):
            sd_ref, part_ref, root, num_bones = struct.unpack_from("<iiiI", buf, o)
            line += f" data {sd_ref} partition {part_ref} root {root} bones {num_bones}"
        print(line)


# ---------------------------------------------------------------- KF

def key_group(buf, p, width):
    """A KeyGroup of floats (width 1) or vectors (width 3): (values, offset after it)."""
    (n,) = struct.unpack_from("<I", buf, p)
    p += 4
    vals = []
    if n:
        (kind,) = struct.unpack_from("<I", buf, p)
        p += 4
        step = 4 + 4 * width * (3 if kind == 2 else 1) + (12 if kind == 3 else 0)
        for k in range(n):
            vals.append(struct.unpack_from(f"<f{width}f", buf, p + step * k))
        p += step * n
    return vals, p


def transform_data(nif: Nif, i: int):
    """(rotation key count, translation keys, scale keys) of a NiTransformData block."""
    buf, p = nif.buf, nif.offsets[i]
    (n_rot,) = struct.unpack_from("<I", buf, p)
    p += 4
    if n_rot:
        (kind,) = struct.unpack_from("<I", buf, p)
        p += 4
        if kind == 4:
            for _ in range(3):
                _v, p = key_group(buf, p, 1)
        else:
            p += n_rot * (20 + (12 if kind == 3 else 0))
    trans, p = key_group(buf, p, 3)
    scales, p = key_group(buf, p, 1)
    return n_rot, trans, scales


def kf_dump(nif: Nif, only: str):
    buf = nif.buf
    for i, t in enumerate(nif.types):
        if t != "NiControllerSequence":
            continue
        p = nif.offsets[i]
        name_idx, n_blocks, _grow = struct.unpack_from("<iII", buf, p)
        p += 12
        q = p + 29 * n_blocks
        weight, _tk, cycle, freq, start, stop = struct.unpack_from("<fiIfff", buf, q)
        print(f"sequence '{nif.string(name_idx)}': {n_blocks} blocks, {start:.3f} to {stop:.3f} s, cycle {cycle}, weight {weight}")
        for k in range(n_blocks):
            interp, _ctl, prio, node, _prop, ctype, _v1, _v2 = struct.unpack_from("<iiBiiiii", buf, p + 29 * k)
            nname = nif.string(node)
            if only and only.lower() not in nname.lower():
                continue
            if interp < 0:
                print(f"  {nname:28s} prio {prio:3d} (no interpolator)")
                continue
            it = nif.types[interp]
            line = f"  {nname:28s} prio {prio:3d} {nif.string(ctype)[:22]:22s} {it}"
            o = nif.offsets[interp]
            if it == "NiTransformInterpolator":
                tr = struct.unpack_from("<3f", buf, o)
                (sc,) = struct.unpack_from("<f", buf, o + 28)
                (dref,) = struct.unpack_from("<i", buf, o + 32)
                scales = []
                line += f"\n      fixed t {fmt3(tr) if tr[0] > FLT_UNSET else '(unset)'} s {f'{sc:.4f}' if sc > FLT_UNSET else 'unset'}"
                if dref >= 0:
                    n_rot, trans, scales = transform_data(nif, dref)
                    line += f"; keys: {n_rot} rot, {len(trans)} trans, {len(scales)} scale"
                    if trans:
                        lo = [min(v[1 + a] for v in trans) for a in range(3)]
                        hi = [max(v[1 + a] for v in trans) for a in range(3)]
                        line += f"\n      trans keys {fmt3(lo)} to {fmt3(hi)}"
                    if scales:
                        line += f"\n      scale keys {min(v[1] for v in scales):.4f} to {max(v[1] for v in scales):.4f}"
                if (sc > FLT_UNSET and abs(sc - 1.0) > 1e-3) or any(abs(v[1] - 1.0) > 1e-3 for v in scales):
                    line += "   <-- scale"
            elif it == "NiBSplineCompTransformInterpolator":
                tr = struct.unpack_from("<3f", buf, o + 16)
                (sc,) = struct.unpack_from("<f", buf, o + 44)
                t_off, r_off, s_off = struct.unpack_from("<III", buf, o + 48)
                line += (f"\n      fixed t {fmt3(tr) if tr[0] > FLT_UNSET else '(unset)'} s {f'{sc:.4f}' if sc > FLT_UNSET else 'unset'}"
                         f"; splines: trans {t_off != 0xFFFF and t_off != 0xFFFFFFFF}, rot {r_off != 0xFFFF and r_off != 0xFFFFFFFF},"
                         f" scale {s_off != 0xFFFF and s_off != 0xFFFFFFFF}")
                if sc > FLT_UNSET and abs(sc - 1.0) > 1e-3:
                    line += "   <-- scale"
            print(line)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", type=Path, default=Path(r"C:\Modlists\FNV Wild Card"))
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--only", default="", help="kf: only nodes whose name holds this text")
    ap.add_argument("cmd", choices=["where", "skin", "kf", "nodes", "blocks"])
    ap.add_argument("paths", nargs="+")
    a = ap.parse_args()
    prof = Profile(a.mo2, a.profile)
    if a.cmd == "where":
        for rel in a.paths:
            rel = rel.replace("\\", "/")
            print(rel)
            for m, p in prof.loose(rel):
                print(f"    loose: {m}  ({p.stat().st_size} bytes)")
            for b, key in prof.archived(rel):
                print(f"    archive: {b.path}")
        return
    if a.cmd == "nodes":
        buf, src = prof.load(a.paths[0])
        print(f"== {a.paths[0]}  [{src}]")
        nodes_dump(Nif(buf), a.paths[1] if len(a.paths) > 1 else "")
        return
    for arg in a.paths:
        buf, src = prof.load(arg)
        print(f"== {arg}  [{src}, {len(buf)} bytes]")
        {"skin": skin_dump, "blocks": blocks_dump, "kf": lambda n: kf_dump(n, a.only)}[a.cmd](Nif(buf))


if __name__ == "__main__":
    main()
