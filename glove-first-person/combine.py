"""One first-person file that holds an armor's left glove and the bare hand (G1, "The swap, decided").

    combine(glove_bytes, hand_bytes, variants) -> (file bytes, report)
    check(out_bytes, glove_bytes, hand_bytes, report["variants"]) raises CheckFailed when the result is not what
    combine promises

The glove's file is the base. Its blocks keep their bytes except the root's child list and the names of its
shapes; the header's block count, type list, type index, size list and strings grow. Added after its blocks:
the hand's shape with every block it needs (material, shader, texture set, geometry data, skin instance, skin
data, skin partition), and a node for every bone of the hand that the glove's file lacks. The hand's skin then
points at the glove file's nodes of the same names, and its skeleton root is the glove file's root.

Variants (G1, "The swap, the texture swap a 1st file loses, and the third build"): the engine gives a `1st`
file none of its record's texture swaps, so for each (six hex digits of the record, 3D index, TX00, TX01) that
build.py passes, the shape at that index among the root's shapes is copied with its properties, geometry data
and skin blocks, and the copy's shader points at a new texture set: `textures\\` + TX00, `textures\\` + TX01, the
other paths empty. The copy is named `<the shape's new name>:MUG1V<digits>`, hidden in the file, and goes to
the end of the root's child list; its bones are the shape's.

The engine's two rules for a slot's skinned model (docs/feature-plan.md, G1, "The swap, the engine's two rules,
and the build changed"):
- the node rule (0x4AD4A0): the slot gets a node of its own, which holds every skinned shape of the root, only
  when the root's child at index 1 is a shape. So the hand's shape goes in at index 1, after the root's first
  child; the bone nodes this tool adds go at the end. Every shape of the glove's file has to be a child of the
  root (the engine drops a shape below another node of the file); a file where one is not is refused.
- the skin name rule (0x4AF360): a shape with the skin flag takes the race's texture by the start of its name
  (`LeftHand` the left hand's), any case. The engine also reads the start of a name for `pipboyon` and
  `pipboyoff`, and nothing else of it.
Names, so that each keeps its start and is the only one of its kind in the first-person tree (JIP's commands
take the first block of a name):
- the hand's shape is `LeftHand:MUG1`, with bit 0 of its flags set (app culled), so the file alone draws the
  glove;
- every shape of the glove keeps its name with the ending `:MUG1G<k>`, k from 0 in block order: `LeftGlove`
  becomes `LeftGlove:MUG1G0`, `Pipboyon:GloveL` becomes `Pipboyon:GloveL:MUG1G0`;
- a variant is `LeftGlove:MUG1G0:MUG1V053367`, hidden in the file.

NIF 20.2.0.7, user version 11, BS version 34 (FO3/FNV) only. Every assumption about a block the code copies
from the hand's file is asserted; a file outside them is refused, not guessed at.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from nif_nodes import read_header  # noqa: E402

HAND_NAME = "LeftHand:MUG1"
GLOVE_ENDING = ":MUG1G"       # + k
VARIANT_ENDING = ":MUG1V"     # + the record's six hex digits
TAG = ":MUG1"                 # in no name of a source file
HAND_INDEX = 1                # the hand's place in the root's child list
SHADER = "BSShaderPPLightingProperty"   # the type the game's swap is seen to work on

GEOM = {"NiTriShape", "NiTriStrips"}
GEOM_DATA = {"NiTriShapeData", "NiTriStripsData"}
SKIN_INST = {"NiSkinInstance", "BSDismemberSkinInstance"}
NODE = {"NiNode"}


class CheckFailed(Exception):
    pass


def need(cond, msg):
    if not cond:
        raise CheckFailed(msg)


# ---------------------------------------------------------------- the file as parts

class File:
    """Header parts, block bytes and footer of one NIF."""

    def __init__(self, buf: bytes):
        self.h = h = read_header(buf)
        need(h["user_version"] == 11 and h["bs_version"] == 34,
             f"user version {h['user_version']}, BS version {h['bs_version']}: not FO3/FNV")
        self.head_line = buf[:buf.index(b"\n") + 1]
        p = len(self.head_line)
        self.fixed = buf[p:p + 17]          # version, endian, user version, block count, BS version
        p += 17
        short = bytearray()
        for _ in range(3):                  # creator, export info 1 and 2
            n = buf[p]
            short += buf[p:p + 1 + n]
            p += 1 + n
        self.short = bytes(short)
        self.types = list(h["types"])
        self.type_index = list(h["type_index"])
        self.strings = list(h["strings"])
        self.blocks = []
        pos = h["data"]
        for size in h["sizes"]:
            self.blocks.append(bytearray(buf[pos:pos + size]))
            pos += size
        self.footer = bytes(buf[pos:])
        need(self.footer == struct.pack("<Ii", 1, 0), f"footer {self.footer.hex()}: the root is not block 0 alone")

    def tname(self, i):
        return self.types[self.type_index[i] & 0x7FFF]

    def name(self, i):
        idx = struct.unpack_from("<i", self.blocks[i], 0)[0]
        return self.strings[idx] if 0 <= idx < len(self.strings) else ""

    def type_id(self, t):
        if t not in self.types:
            self.types.append(t)
        return self.types.index(t)

    def string_id(self, s):
        if s not in self.strings:
            self.strings.append(s)
        return self.strings.index(s)

    def join(self) -> bytes:
        out = bytearray(self.head_line)
        out += self.fixed[:9] + struct.pack("<I", len(self.blocks)) + self.fixed[13:17]
        out += self.short
        out += struct.pack("<H", len(self.types))
        for t in self.types:
            out += struct.pack("<I", len(t)) + t.encode("latin-1")
        out += struct.pack(f"<{len(self.blocks)}H", *self.type_index)
        out += struct.pack(f"<{len(self.blocks)}I", *[len(b) for b in self.blocks])
        out += struct.pack("<II", len(self.strings), max((len(s) for s in self.strings), default=0))
        for s in self.strings:
            out += struct.pack("<I", len(s)) + s.encode("latin-1")
        out += struct.pack("<I", 0)        # no groups
        for b in self.blocks:
            out += b
        out += self.footer
        return bytes(out)


# ---------------------------------------------------------------- where the references sit

def av_layout(b):
    """NiAVObject (BS version 34): name 0, extra list 4, controller, flags u32, transform, properties, collision."""
    n_extra = struct.unpack_from("<I", b, 4)[0]
    ctl = 8 + 4 * n_extra
    flags = ctl + 4
    props = flags + 4 + 12 + 36 + 4
    n_props = struct.unpack_from("<I", b, props)[0]
    coll = props + 4 + 4 * n_props
    return {"n_extra": n_extra, "ctl": ctl, "flags": flags, "props": props, "n_props": n_props,
            "coll": coll, "end": coll + 4}


def node_children(b):
    lay = av_layout(b)
    p = lay["end"]
    n = struct.unpack_from("<I", b, p)[0]
    kids = list(struct.unpack_from(f"<{n}i", b, p + 4))
    q = p + 4 + 4 * n
    m = struct.unpack_from("<I", b, q)[0]
    effects = list(struct.unpack_from(f"<{m}i", b, q + 4))
    need(q + 4 + 4 * m == len(b), "a node's size does not fit its child and effect lists")
    return kids, effects


def set_node_children(b, kids, effects):
    p = av_layout(b)["end"]
    return bytearray(bytes(b[:p]) + struct.pack(f"<I{len(kids)}i", len(kids), *kids)
                     + struct.pack(f"<I{len(effects)}i", len(effects), *effects))


def geom_layout(b):
    """NiGeometry after the NiAVObject part: data, skin instance, material data (20.2.0.7)."""
    p = av_layout(b)["end"]
    data, skin = struct.unpack_from("<ii", b, p)
    n_mat = struct.unpack_from("<I", b, p + 8)[0]
    need(len(b) == p + 12 + 8 * n_mat + 4 + 1, "a shape's size does not fit its material data")
    return {"data": p, "skin": p + 4, "n_mat": n_mat}


def property_refs(f: File, i):
    """(offsets of block references, offsets of string references) in a property block."""
    b, t = f.blocks[i], f.tname(i)
    n_extra = struct.unpack_from("<I", b, 4)[0]
    need(n_extra == 0, f"{t} {i} has extra data")
    ctl = 8
    need(struct.unpack_from("<i", b, ctl)[0] == -1, f"{t} {i} has a controller")
    if t == "BSShaderPPLightingProperty":
        # flags u16, shader type, flags1, flags2, environment map scale, texture clamp mode, then the texture set
        tex = ctl + 4 + 2 + 4 * 5
        need(len(b) == tex + 4 + 16, f"{t} {i} is {len(b)} bytes, not the 54 of this layout")
        return [tex], [0]
    if t == "NiMaterialProperty":
        need(len(b) == 48, f"{t} {i} is {len(b)} bytes")
        return [], [0]
    if t == "NiAlphaProperty":
        need(len(b) == 15, f"{t} {i} is {len(b)} bytes")
        return [], [0]
    raise CheckFailed(f"a property {t}, which this tool does not copy")


def shader_texset_offset(b):
    """Offset of a BSShaderPPLightingProperty's texture set reference (no extra data, as property_refs asks)."""
    return 8 + 4 + 2 + 4 * 5


def texset_paths(b):
    n = struct.unpack_from("<i", b, 0)[0]
    out, p = [], 4
    for _ in range(n):
        k = struct.unpack_from("<I", b, p)[0]
        out.append(bytes(b[p + 4:p + 4 + k]).decode("latin-1"))
        p += 4 + k
    need(p == len(b), "a texture set's size does not fit its paths")
    return out


def texset_block(paths):
    out = bytearray(struct.pack("<i", len(paths)))
    for x in paths:
        out += struct.pack("<I", len(x)) + x.encode("latin-1")
    return out


def skin_flag(f, i):
    """Bit 10 of the first flag word of the shape's shader: the engine gives the shape the race's skin texture."""
    b = f.blocks[i]
    lay = av_layout(b)
    for pr in struct.unpack_from(f"<{lay['n_props']}i", b, lay["props"] + 4):
        if "Shader" in f.tname(pr):
            pb = f.blocks[pr]
            n_extra = struct.unpack_from("<I", pb, 4)[0]
            _flags16, _stype, f1, _f2 = struct.unpack_from("<HIII", pb, 8 + 4 * n_extra + 4)
            return bool(f1 & 0x400)
    return False


def geom_data_extra_ref(b):
    """Offset of NiGeometryData's 'additional data' reference (20.2.0.7, BS version 34)."""
    nv = struct.unpack_from("<H", b, 4)[0]
    p = 8
    has_v = b[p]
    p += 1 + (12 * nv if has_v else 0)
    vflags = struct.unpack_from("<H", b, p)[0]
    has_n = b[p + 2]
    p += 3
    if has_n:
        p += 12 * nv * (3 if vflags & 0xF000 else 1)
    p += 16                                 # centre, radius
    has_c = b[p]
    p += 1 + (16 * nv if has_c else 0)
    n_uv = vflags & 0x3F
    p += 8 * nv * n_uv
    p += 2                                  # consistency flags
    return p


# ---------------------------------------------------------------- combine

def glove_shape_names(f: File):
    """{block: new name} for every shape of the glove's file, in block order."""
    shapes = [i for i in range(len(f.blocks)) if f.tname(i) in GEOM]
    return {i: f"{f.name(i)}{GLOVE_ENDING}{k}" for k, i in enumerate(shapes)}


REMOVED_START = "upperbody"   # 0x4AD4A0 removes these shapes from the player's first-person body (any case)


def all_removed_in_first_person(buf: bytes) -> bool:
    """True when every shape of the file has a name that starts with UpperBody (G1, "The sweep's three
    questions, decided", a): the swap then has no glove to show, and build.py writes the plain hand."""
    f = File(buf)
    shapes = [i for i in range(len(f.blocks)) if f.tname(i) in GEOM]
    return bool(shapes) and all(f.name(i).lower().startswith(REMOVED_START) for i in shapes)


def node_by_name(f: File):
    """{name: block} of the file's NiNodes; a name held by two nodes maps to the one a skin uses as a bone."""
    bones = set()
    for i in range(len(f.blocks)):
        if f.tname(i) in SKIN_INST:
            b = f.blocks[i]
            nb = struct.unpack_from("<I", b, 12)[0]
            bones.update(struct.unpack_from(f"<{nb}i", b, 16))
    found = {}
    for i in range(len(f.blocks)):
        if f.tname(i) in NODE:
            found.setdefault(f.name(i), []).append(i)
    out = {}
    for name, hits in found.items():
        if len(hits) > 1:
            used = [i for i in hits if i in bones]
            need(len(used) <= 1, f"two nodes named {name!r} are both bones")
            hits = used or hits[:1]
        out[name] = hits[0]
    return out


def root_shape_blocks(f: File):
    """The root's shapes in child order: entry n is the engine's 3D index n (every shape is a child of the root)."""
    return [k for k in node_children(f.blocks[0])[0] if k >= 0 and f.tname(k) in GEOM]


def variant_name(base_name, key):
    return f"{base_name}{VARIANT_ENDING}{key}"


def variant_plan(f: File, vs, key):
    """(the blocks to copy for a variant of shape vs, in order, with the shader's index) or raise CheckFailed."""
    b = f.blocks[vs]
    lay = av_layout(b)
    need(lay["n_extra"] == 0 and struct.unpack_from("<i", b, lay["ctl"])[0] == -1, "the shape has extra data or a controller")
    need(struct.unpack_from("<i", b, lay["coll"])[0] == -1, "the shape has a collision object")
    gl = geom_layout(b)
    props = list(struct.unpack_from(f"<{lay['n_props']}i", b, lay["props"] + 4))
    shaders = [p for p in props if "Shader" in f.tname(p)]
    need(len(shaders) == 1 and f.tname(shaders[0]) == SHADER,
         f"the shape's shader is {[f.tname(p) for p in shaders]}, not one {SHADER}")
    for pr in props:
        property_refs(f, pr)                 # every property of a layout this tool knows
    ts = struct.unpack_from("<i", f.blocks[shaders[0]], shader_texset_offset(f.blocks[shaders[0]]))[0]
    need(ts >= 0 and f.tname(ts) == "BSShaderTextureSet", "the shader has no texture set")
    need(len(texset_paths(f.blocks[ts])) >= 2, "the shape's texture set has fewer than two paths")
    data_ref, skin_ref = struct.unpack_from("<ii", b, gl["data"])
    need(data_ref >= 0 and f.tname(data_ref) in GEOM_DATA, "the shape has no geometry data")
    db = f.blocks[data_ref]
    need(struct.unpack_from("<i", db, geom_data_extra_ref(db))[0] == -1, "the shape's geometry data has additional data")
    need(skin_ref >= 0 and f.tname(skin_ref) in SKIN_INST, "the shape is not skinned")
    sd_ref, part_ref = struct.unpack_from("<ii", f.blocks[skin_ref], 0)
    need(f.tname(sd_ref) == "NiSkinData" and f.tname(part_ref) == "NiSkinPartition", "the shape's skin lacks data or partition")
    return {"shape": vs, "props": props, "shader": shaders[0], "texset": ts, "data": data_ref, "skin": skin_ref,
            "skin_data": sd_ref, "partition": part_ref, "lay": lay, "gl": gl}


def combine(glove: bytes, hand: bytes, variants=()):
    """variants: [(six hex digits, 3D index, TX00, TX01)] (swaps.variants_for). One the file cannot take is left
    out and named in the report's variants_skipped."""
    g, h = File(glove), File(hand)
    need(g.tname(0) in NODE and h.tname(0) in NODE, "a file's root is not an NiNode")
    for s in g.strings:
        need(TAG.lower() not in s.lower(), f"the glove's file already holds {s!r}: is it a combined file?")

    renames = glove_shape_names(g)
    need(renames, "the glove's file has no shape to keep as the glove")
    root_kids, _ = node_children(g.blocks[0])
    for i in renames:
        need(i in root_kids, f"the glove's shape {g.name(i)!r} is not a child of the root; the engine would drop it")
    by_index = root_shape_blocks(g)
    vplans, skipped = [], []
    for v in variants:
        key, index, tx0, tx1 = v
        need(len(key) == 6 and key == key.upper() and all(c in "0123456789ABCDEF" for c in key), f"variant key {key!r}")
        if not 0 <= index < len(by_index):
            skipped.append(f"{key}: no shape at index {index}")
            continue
        try:
            vp = variant_plan(g, by_index[index], key)
        except CheckFailed as e:
            skipped.append(f"{key}: {e}")
            continue
        vp["v"] = v
        vplans.append(vp)
    need(len(root_kids) >= HAND_INDEX, "the glove's root has no child")

    hand_shapes = [i for i in range(len(h.blocks)) if h.tname(i) in GEOM]
    need(len(hand_shapes) == 1, f"the hand's file has {len(hand_shapes)} shapes, not 1")
    hs = hand_shapes[0]
    need(hs in node_children(h.blocks[0])[0], "the hand's shape is not a child of its root")
    hb = h.blocks[hs]
    lay = av_layout(hb)
    need(lay["n_extra"] == 0 and struct.unpack_from("<i", hb, lay["ctl"])[0] == -1, "the hand's shape has extra data or a controller")
    need(struct.unpack_from("<i", hb, lay["coll"])[0] == -1, "the hand's shape has a collision object")
    gl = geom_layout(hb)
    need(gl["n_mat"] == 0, "the hand's shape has material names")
    props = list(struct.unpack_from(f"<{lay['n_props']}i", hb, lay["props"] + 4))
    data_ref = struct.unpack_from("<i", hb, gl["data"])[0]
    skin_ref = struct.unpack_from("<i", hb, gl["skin"])[0]
    need(h.tname(data_ref) in GEOM_DATA, "the hand's shape has no geometry data")
    need(h.tname(skin_ref) in SKIN_INST, "the hand's shape is not skinned")
    sk = h.blocks[skin_ref]
    sd_ref, part_ref, root_ref, nb = struct.unpack_from("<iiiI", sk, 0)
    bones = list(struct.unpack_from(f"<{nb}i", sk, 16))
    need(root_ref == 0, "the hand's skeleton root is not its file's root")
    need(h.tname(sd_ref) == "NiSkinData" and h.tname(part_ref) == "NiSkinPartition", "the hand's skin lacks data or partition")
    db = h.blocks[data_ref]
    need(struct.unpack_from("<i", db, geom_data_extra_ref(db))[0] == -1, "the hand's geometry data has additional data")

    # the hand's blocks to copy, in this order; texture sets follow their shader
    copy = [hs]
    tex_sets = []
    for pr in props:
        refs, _ = property_refs(h, pr)
        copy.append(pr)
        for off in refs:
            t = struct.unpack_from("<i", h.blocks[pr], off)[0]
            if t >= 0:
                need(h.tname(t) == "BSShaderTextureSet", f"a shader points at {h.tname(t)}")
                tex_sets.append(t)
    copy += tex_sets + [data_ref, skin_ref, sd_ref, part_ref]
    need(len(set(copy)) == len(copy), "the hand's blocks are shared in a way this tool does not copy")

    gnodes = node_by_name(g)
    missing = []
    for bi in bones:
        need(h.tname(bi) in NODE, "a bone of the hand is not an NiNode")
        if h.name(bi) not in gnodes:
            bb = h.blocks[bi]
            bl = av_layout(bb)
            need(bl["n_extra"] == 0 and bl["n_props"] == 0 and struct.unpack_from("<i", bb, bl["ctl"])[0] == -1
                 and struct.unpack_from("<i", bb, bl["coll"])[0] == -1, f"the hand's bone {h.name(bi)!r} has more than a transform")
            missing.append(bi)

    base = len(g.blocks)
    new_index = {old: base + k for k, old in enumerate(copy)}
    for k, bi in enumerate(missing):
        new_index[bi] = base + len(copy) + k
    bone_target = {bi: new_index[bi] if bi in new_index else gnodes[h.name(bi)] for bi in bones}

    out = g
    for i, name in renames.items():
        struct.pack_into("<i", out.blocks[i], 0, out.string_id(name))

    def remap_string(b, off):
        idx = struct.unpack_from("<i", b, off)[0]
        if idx >= 0:
            struct.pack_into("<i", b, off, out.string_id(h.strings[idx]))

    added = []
    for old in copy:
        b = bytearray(h.blocks[old])
        t = h.tname(old)
        if old == hs:
            struct.pack_into("<i", b, 0, out.string_id(HAND_NAME))
            fl = av_layout(b)["flags"]
            struct.pack_into("<I", b, fl, struct.unpack_from("<I", b, fl)[0] | 1)
            for k, pr in enumerate(props):
                struct.pack_into("<i", b, lay["props"] + 4 + 4 * k, new_index[pr])
            struct.pack_into("<ii", b, gl["data"], new_index[data_ref], new_index[skin_ref])
        elif old in props:
            refs, strs = property_refs(h, old)
            for off in strs:
                remap_string(b, off)
            for off in refs:
                r = struct.unpack_from("<i", b, off)[0]
                if r >= 0:
                    struct.pack_into("<i", b, off, new_index[r])
        elif old == skin_ref:
            struct.pack_into("<iii", b, 0, new_index[sd_ref], new_index[part_ref], 0)
            struct.pack_into(f"<{nb}i", b, 16, *[bone_target[bi] for bi in bones])
        # texture sets, geometry data, skin data and partition hold no references and no strings
        added.append((t, b))
    for bi in missing:
        b = bytearray(h.blocks[bi])
        remap_string(b, 0)
        kids, effects = node_children(b)
        b = set_node_children(b, [], [])     # its children in the hand's file are other bones, all mapped by name
        added.append((h.tname(bi), b))

    for t, b in added:
        out.blocks.append(b)
        out.type_index.append(out.type_id(t))

    # the variants: copies of the glove's own blocks in the same file, so the bones and the skeleton root stay
    variant_shapes, made = [], []
    for vp in vplans:
        key, _index, tx0, tx1 = vp["v"]
        start = len(out.blocks)
        order = [vp["shape"]] + vp["props"] + ["texset", vp["data"], vp["skin"], vp["skin_data"], vp["partition"]]
        at = {old: start + k for k, old in enumerate(order)}
        blocks = []
        for old in order:
            if old == "texset":
                n = len(texset_paths(out.blocks[vp["texset"]]))
                paths = ["textures\\" + tx0, "textures\\" + tx1] + [""] * (n - 2)
                blocks.append(("BSShaderTextureSet", texset_block(paths)))
                continue
            b = bytearray(out.blocks[old])
            if old == vp["shape"]:
                struct.pack_into("<i", b, 0, out.string_id(variant_name(renames[old], key)))
                fl = vp["lay"]["flags"]
                struct.pack_into("<I", b, fl, struct.unpack_from("<I", b, fl)[0] | 1)
                for k, pr in enumerate(vp["props"]):
                    struct.pack_into("<i", b, vp["lay"]["props"] + 4 + 4 * k, at[pr])
                struct.pack_into("<ii", b, vp["gl"]["data"], at[vp["data"]], at[vp["skin"]])
            elif old == vp["shader"]:
                struct.pack_into("<i", b, shader_texset_offset(b), at["texset"])
            elif old == vp["skin"]:
                struct.pack_into("<ii", b, 0, at[vp["skin_data"]], at[vp["partition"]])
            blocks.append((out.tname(old), b))
        for t, b in blocks:
            out.blocks.append(b)
            out.type_index.append(out.type_id(t))
        variant_shapes.append(start)
        made.append(vp["v"])

    kids, effects = node_children(out.blocks[0])
    kids = kids[:HAND_INDEX] + [new_index[hs]] + kids[HAND_INDEX:] + [new_index[bi] for bi in missing] + variant_shapes
    out.blocks[0] = set_node_children(out.blocks[0], kids, effects)

    report = {
        "glove_shapes": [renames[i] for i in sorted(renames)],
        "bones_added": [h.name(bi) for bi in missing],
        "hand_blocks": len(copy),
        "variants": made,
        "variant_names": [out.name(i) for i in variant_shapes],
        "variants_skipped": skipped,
    }
    return out.join(), report


# ---------------------------------------------------------------- the tool's own checks

def ref_offsets(f: File, i):
    """Block reference offsets of the block types these files hold, as far as the checks need them."""
    b, t = f.blocks[i], f.tname(i)
    if t in NODE or t in GEOM:
        lay = av_layout(b)
        offs = [4 + 4 + 4 * k for k in range(lay["n_extra"])] + [lay["ctl"]]
        offs += [lay["props"] + 4 + 4 * k for k in range(lay["n_props"])] + [lay["coll"]]
        p = lay["end"]
        if t in NODE:
            n = struct.unpack_from("<I", b, p)[0]
            offs += [p + 4 + 4 * k for k in range(n)]
            q = p + 4 + 4 * n
            m = struct.unpack_from("<I", b, q)[0]
            offs += [q + 4 + 4 * k for k in range(m)]
        else:
            offs += [p, p + 4]
        return offs
    if t in SKIN_INST:
        nb = struct.unpack_from("<I", b, 12)[0]
        return [0, 4, 8] + [16 + 4 * k for k in range(nb)]
    if t == "BSShaderPPLightingProperty":
        n_extra = struct.unpack_from("<I", b, 4)[0]
        return [8 + 4 * k for k in range(n_extra)] + [8 + 4 * n_extra, 8 + 4 * n_extra + 4 + 2 + 20]
    return []


def check(out: bytes, glove: bytes, hand: bytes, variants=()):
    """variants: the report's "variants", the ones combine made."""
    o, g, h = File(out), File(glove), File(hand)
    n = len(o.blocks)
    need(o.h["data"] + sum(len(b) for b in o.blocks) + len(o.footer) == len(out), "sizes do not add up")
    for i in range(n):
        need(0 <= (o.type_index[i] & 0x7FFF) < len(o.types), f"block {i}: type index out of range")
        for off in ref_offsets(o, i):
            r = struct.unpack_from("<i", o.blocks[i], off)[0]
            need(-1 <= r < n, f"block {i} ({o.tname(i)}): reference {r} out of range")
        if o.tname(i) in NODE or o.tname(i) in GEOM or o.tname(i).endswith("Property"):
            idx = struct.unpack_from("<i", o.blocks[i], 0)[0]
            need(-1 <= idx < len(o.strings), f"block {i}: string {idx} out of range")
    # the glove's blocks: same bytes, but for names and the root's child list
    renames = glove_shape_names(g)
    gshapes = sorted(renames)
    for i in range(len(g.blocks)):
        a, b = bytes(g.blocks[i]), bytes(o.blocks[i])
        need(g.tname(i) == o.tname(i), f"glove block {i} changed its type")
        if i == 0:
            p = av_layout(a)["end"]
            need(a[:p] == b[:p], "the root changed before its child list")
            ka, ea = node_children(a)
            kb, eb = node_children(b)
            need(eb == ea, "the root's effect list changed")
            need(kb[:HAND_INDEX] + kb[HAND_INDEX + 1:len(ka) + 1] == ka,
                 "the root's own children are not kept in their order around the hand")
            need(all(k >= len(g.blocks) for k in kb[len(ka) + 1:]), "the root gained a child from the glove's file")
            for s in gshapes:
                need(s in ka, f"the glove's shape {g.name(s)!r} is not a child of the root")
        elif i in renames:
            need(a[4:] == b[4:], f"glove shape {i} changed beyond its name")
            need(o.name(i) == f"{g.name(i)}{GLOVE_ENDING}{gshapes.index(i)}",
                 f"glove shape {i} is named {o.name(i)!r}, not its source name {g.name(i)!r} with its ending")
        else:
            need(a == b, f"glove block {i} ({g.tname(i)}) changed")
            if g.tname(i) in GEOM or g.tname(i) in NODE:
                need(o.name(i) == g.name(i), f"glove block {i} lost its name")
    # the hand: one shape LeftHand:MUG1, hidden in the file, at index 1 of the root's children; its data, skin
    # data and partition the hand's bytes
    shapes = [i for i in range(n) if o.tname(i) in GEOM]
    names = [o.name(i) for i in shapes]
    need(len(names) == len(set(names)), f"two shapes share a name: {names}")
    need(len(shapes) == len(gshapes) + 1 + len(variants), "the output has other shapes than the glove's, the hand and the variants")
    hands = [i for i in shapes if o.name(i) == HAND_NAME]
    need(len(hands) == 1, f"{len(hands)} shapes named {HAND_NAME}")
    hi = hands[0]
    need(hi >= len(g.blocks), f"{HAND_NAME} is a block of the glove's file")
    need(struct.unpack_from("<I", o.blocks[hi], av_layout(o.blocks[hi])["flags"])[0] & 1, f"{HAND_NAME} is not hidden in the file")
    okids = node_children(o.blocks[0])[0]
    need(okids.count(hi) == 1, f"{HAND_NAME} is not once under the root")
    need(len(okids) > HAND_INDEX and o.tname(okids[HAND_INDEX]) in GEOM,
         "the root's child at index 1 is not a shape: the engine would make no node for the slot")
    need(okids[HAND_INDEX] == hi, f"the root's child at index 1 is not {HAND_NAME}")
    hs = [i for i in range(len(h.blocks)) if h.tname(i) in GEOM][0]
    gl_o, gl_h = geom_layout(o.blocks[hi]), geom_layout(h.blocks[hs])
    od, osk = struct.unpack_from("<ii", o.blocks[hi], gl_o["data"])
    hd, hsk = struct.unpack_from("<ii", h.blocks[hs], gl_h["data"])
    need(bytes(o.blocks[od]) == bytes(h.blocks[hd]), "the hand's geometry data differs from the hand file's")
    osd, opart, oroot, onb = struct.unpack_from("<iiiI", o.blocks[osk], 0)
    hsd, hpart, _hroot, hnb = struct.unpack_from("<iiiI", h.blocks[hsk], 0)
    need(bytes(o.blocks[osd]) == bytes(h.blocks[hsd]), "the hand's skin data differs")
    need(bytes(o.blocks[opart]) == bytes(h.blocks[hpart]), "the hand's skin partition differs")
    need(oroot == 0, "the hand's skeleton root is not the file's root")
    need(onb == hnb, "the hand's bone count changed")
    need(bytes(o.blocks[osk][12 + 4 + 4 * onb:]) == bytes(h.blocks[hsk][12 + 4 + 4 * hnb:]), "the hand's body parts changed")
    ob = struct.unpack_from(f"<{onb}i", o.blocks[osk], 16)
    hb = struct.unpack_from(f"<{hnb}i", h.blocks[hsk], 16)
    need([o.name(x) for x in ob] == [h.name(x) for x in hb], "the hand's bones point at other names")
    need(all(o.tname(x) in NODE for x in ob), "a bone of the hand is not a node")
    need(o.footer == g.footer, "the footer changed")
    # the variants: a copy of the shape at the index, hidden, named for the record, at the end of the root's list
    by_index = root_shape_blocks(g)
    for k, (key, index, tx0, tx1) in enumerate(variants):
        base = by_index[index]
        want = variant_name(o.name(base), key)
        need(base in renames and o.name(base) == renames[base], f"variant {key}: its base shape is not a glove shape of the file")
        hits = [i for i in shapes if o.name(i) == want]
        need(len(hits) == 1, f"{len(hits)} shapes named {want}")
        vi = hits[0]
        need(vi >= len(g.blocks), f"{want} is a block of the glove's file")
        need(okids.count(vi) == 1 and vi in okids[len(okids) - len(variants):], f"{want} is not once at the end of the root's list")
        vb, bb = o.blocks[vi], o.blocks[base]
        vl, bl = av_layout(vb), av_layout(bb)
        need(struct.unpack_from("<I", vb, vl["flags"])[0] & 1, f"{want} is not hidden in the file")
        need(struct.unpack_from("<I", vb, vl["flags"])[0] & ~1 == struct.unpack_from("<I", bb, bl["flags"])[0] & ~1,
             f"{want}'s flags differ from its base beyond bit 0")
        need(len(vb) == len(bb) and vb[4:vl["flags"]] == bb[4:bl["flags"]] and vb[vl["flags"] + 4:vl["props"] + 4] == bb[bl["flags"] + 4:bl["props"] + 4],
             f"{want}'s transform or lists differ from its base")
        vg, bg = geom_layout(vb), geom_layout(bb)
        need(vb[vl["coll"]:vg["data"]] == bb[bl["coll"]:bg["data"]] and vb[vg["data"] + 8:] == bb[bg["data"] + 8:],
             f"{want} differs from its base after its references")
        vd, vsk = struct.unpack_from("<ii", vb, vg["data"])
        bd, bsk = struct.unpack_from("<ii", bb, bg["data"])
        need(vd != bd and vsk != bsk, f"{want} shares its data or skin with its base")
        need(bytes(o.blocks[vd]) == bytes(o.blocks[bd]), f"{want}'s geometry data differs from its base's")
        vsd, vpart = struct.unpack_from("<ii", o.blocks[vsk], 0)
        bsd, bpart = struct.unpack_from("<ii", o.blocks[bsk], 0)
        need(len({vsd, vpart} & {bsd, bpart}) == 0, f"{want} shares its skin data or partition with its base")
        need(bytes(o.blocks[vsd]) == bytes(o.blocks[bsd]), f"{want}'s skin data differs from its base's")
        need(bytes(o.blocks[vpart]) == bytes(o.blocks[bpart]), f"{want}'s skin partition differs from its base's")
        need(bytes(o.blocks[vsk][8:]) == bytes(o.blocks[bsk][8:]), f"{want}'s skeleton root, bones or parts differ from its base's")
        vprops = struct.unpack_from(f"<{vl['n_props']}i", vb, vl["props"] + 4)
        bprops = struct.unpack_from(f"<{bl['n_props']}i", bb, bl["props"] + 4)
        need(not set(vprops) & set(bprops), f"{want} shares a property with its base")
        for vp, bp in zip(vprops, bprops):
            need(o.tname(vp) == o.tname(bp), f"{want}: a property changed its type")
            if o.tname(vp) == SHADER:
                off = shader_texset_offset(o.blocks[vp])
                need(o.blocks[vp][:off] == o.blocks[bp][:off] and o.blocks[vp][off + 4:] == o.blocks[bp][off + 4:],
                     f"{want}'s shader differs from its base's beyond the texture set")
                vts = struct.unpack_from("<i", o.blocks[vp], off)[0]
                bts = struct.unpack_from("<i", o.blocks[bp], off)[0]
                need(vts != bts and o.tname(vts) == "BSShaderTextureSet", f"{want} has no texture set of its own")
                vpaths, bpaths = texset_paths(o.blocks[vts]), texset_paths(o.blocks[bts])
                need(vpaths == ["textures\\" + tx0, "textures\\" + tx1] + [""] * (len(bpaths) - 2),
                     f"{want}'s texture set is {vpaths}")
            else:
                need(bytes(o.blocks[vp]) == bytes(o.blocks[bp]), f"{want}: a {o.tname(vp)} differs from its base's")
