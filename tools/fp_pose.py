"""Draw FO3/FNV meshes in a first-person animation pose, outside the game.

    python tools/fp_pose.py --out pose.png [--kf <kf>] [--time S] [--fov DEG] [--beside shot.png] <mesh>...

It poses the first-person skeleton with one KF (default: the profile's winning first-person Pip-Boy
animation, at its last key), skins every skinned shape of the given meshes with plain linear blend
skinning (vertex = sum of weight * bone world * skin-to-bone * vertex, the weights and bind transforms
of NiSkinData), hangs unskinned meshes on the node their "Prn" text names, and draws the result from
the skeleton's Camera1st node with a depth buffer and each shape's first texture.

What it is for: a picture of what plain skinning gives for a mesh in that pose, to set beside a
picture from the game (--beside puts the two side by side). If the two agree, the game draws the
mesh as its file says. It also shows a candidate first-person mesh before the game is started.

A mesh is a path on disk or a meshes-relative path of the MO2 profile (tools/nif_skin.py, `where`).
"<mesh>::arms,pipboyoff" draws only the shapes whose name holds one of the texts (the first-person
body shows an outfit's arm shapes, not its "UpperBody").
Not drawn: lighting beyond one lamp at the camera, the skin tint of the character, alpha.
"""
import argparse
import io
import math
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).parent))
from nif_skin import AV_TYPES, FLT_UNSET, GEOM_TYPES, NODE_TYPES, Nif, Profile  # noqa: E402

PIPBOY_KF = "characters/_1stperson/locomotion/male/pipboy.kf"
SKELETON = "characters/_1stperson/skeleton.nif"


def quat_matrix(q):
    """Rotation matrix of a quaternion (w, x, y, z), as NiQuaternion::ToRotation gives it."""
    w, x, y, z = q
    n = math.sqrt(w * w + x * x + y * y + z * z) or 1.0
    w, x, y, z = w / n, x / n, y / n, z / n
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
        [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
        [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)],
    ])


def lerp_keys(keys, time, quat=False):
    """keys: [(time, value array)], linear between neighbours, clamped at both ends."""
    if time <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if time <= t1:
            u = (time - t0) / (t1 - t0) if t1 > t0 else 0.0
            if quat and float(np.dot(v0, v1)) < 0:
                v1 = -v1
            return v0 + (v1 - v0) * u
    return keys[-1][1]


def read_key_group(buf, p, width):
    (n,) = struct.unpack_from("<I", buf, p)
    p += 4
    keys = []
    if n:
        (kind,) = struct.unpack_from("<I", buf, p)
        p += 4
        step = 4 + 4 * width * (3 if kind == 2 else 1) + (12 if kind == 3 else 0)
        for k in range(n):
            v = struct.unpack_from(f"<f{width}f", buf, p + step * k)
            keys.append((v[0], np.array(v[1:])))
        p += step * n
    return keys, p


def sample_kf(nif: Nif, time):
    """{node name: (translation or None, rotation matrix or None, scale or None)} of the first sequence."""
    buf, out, end = nif.buf, {}, 0.0
    seq = nif.types.index("NiControllerSequence")
    p = nif.offsets[seq]
    _name, n_blocks, _grow = struct.unpack_from("<iII", buf, p)
    p += 12
    _w, text_ref, _cycle, _freq, _start, end = struct.unpack_from("<fiIfff", buf, p + 29 * n_blocks)
    if time is None:  # the held pose: the text key "Hit" when the sequence has one, else its end
        time = end
        if text_ref >= 0:
            o = nif.offsets[text_ref]
            (n_keys,) = struct.unpack_from("<I", buf, o + 4)
            for k in range(n_keys):
                tm, sidx = struct.unpack_from("<fi", buf, o + 8 + 8 * k)
                if nif.string(sidx).strip().lower() == "hit":
                    time = tm
    for k in range(n_blocks):
        interp, _ctl, _prio, node = struct.unpack_from("<iiBi", buf, p + 29 * k)
        if interp < 0 or nif.types[interp] != "NiTransformInterpolator":
            if interp >= 0:
                print(f"note: {nif.string(node)} has a {nif.types[interp]}, not read", file=sys.stderr)
            continue
        o = nif.offsets[interp]
        tr = np.array(struct.unpack_from("<3f", buf, o))
        q = np.array(struct.unpack_from("<4f", buf, o + 12))
        (sc,) = struct.unpack_from("<f", buf, o + 28)
        (dref,) = struct.unpack_from("<i", buf, o + 32)
        t_out = tr if tr[0] > FLT_UNSET else None
        r_out = quat_matrix(q) if q[0] > FLT_UNSET else None
        s_out = sc if sc > FLT_UNSET else None
        if dref >= 0:
            d = nif.offsets[dref]
            (n_rot,) = struct.unpack_from("<I", buf, d)
            d += 4
            if n_rot:
                (kind,) = struct.unpack_from("<I", buf, d)
                d += 4
                if kind == 4:
                    raise SystemExit(f"{nif.string(node)}: rotation keys as three angles are not read")
                step = 20 + (12 if kind == 3 else 0)
                keys = []
                for j in range(n_rot):
                    v = struct.unpack_from("<5f", buf, d + step * j)
                    keys.append((v[0], np.array(v[1:])))
                d += step * n_rot
                r_out = quat_matrix(lerp_keys(keys, time, quat=True))
            tkeys, d = read_key_group(buf, d, 3)
            if tkeys:
                t_out = lerp_keys(tkeys, time)
            skeys, d = read_key_group(buf, d, 1)
            if skeys:
                s_out = float(lerp_keys(skeys, time)[0])
        out[nif.string(node)] = (t_out, r_out, s_out)
    return out, time


class Skeleton:
    def __init__(self, nif: Nif):
        self.local, self.kids, self.root = {}, {}, None
        index_name = {}
        for i, t in enumerate(nif.types):
            if t in NODE_TYPES:
                name, tr, rot, sc, _p = nif.av(i)
                index_name[i] = name
                self.local[name] = [np.array(tr), np.array(rot).reshape(3, 3), sc]
                if self.root is None:
                    self.root = name
        for i, name in index_name.items():
            self.kids[name] = [index_name[c] for c in nif.children(i) if c in index_name]
        self.world = {}

    def pose(self, kf):
        missing = [n for n in kf if n not in self.local]
        for name, (tr, rot, sc) in kf.items():
            if name in self.local:
                loc = self.local[name]
                if tr is not None:
                    loc[0] = tr
                if rot is not None:
                    loc[1] = rot
                if sc is not None:
                    loc[2] = sc
        return missing

    def solve(self):
        def walk(name, pt, pr, ps):
            tr, rot, sc = self.local[name]
            wt, wr, ws = pt + ps * (pr @ tr), pr @ rot, ps * sc
            self.world[name] = (wt, wr, ws)
            for c in self.kids[name]:
                walk(c, wt, wr, ws)
        walk(self.root, np.zeros(3), np.eye(3), 1.0)


def av_props(nif: Nif, i):
    o = nif.offsets[i]
    _name, num_extra = struct.unpack_from("<iI", nif.buf, o)
    extras = struct.unpack_from(f"<{num_extra}i", nif.buf, o + 8)
    p = o + 8 + 4 * num_extra + 8 + 52
    (n,) = struct.unpack_from("<I", nif.buf, p)
    return extras, struct.unpack_from(f"<{n}i", nif.buf, p + 4)


def geom_data(nif: Nif, d_ref):
    """(vertices n x 3, uv n x 2 or None, triangles m x 3)."""
    buf, o = nif.buf, nif.offsets[d_ref]
    (nv,) = struct.unpack_from("<H", buf, o + 4)
    has_v = buf[o + 8]
    p = o + 9
    verts = np.frombuffer(buf, "<f4", 3 * nv, p).reshape(nv, 3).astype(float) if has_v else np.zeros((0, 3))
    p += 12 * nv if has_v else 0
    (vflags,) = struct.unpack_from("<H", buf, p)
    has_n = buf[p + 2]
    p += 3
    if has_n:
        p += 12 * nv * (3 if vflags & 0xF000 else 1)
    p += 16
    has_c = buf[p]
    p += 1 + (16 * nv if has_c else 0)
    uv = None
    if vflags & 1:
        uv = np.frombuffer(buf, "<f4", 2 * nv, p).reshape(nv, 2).astype(float)
        p += 8 * nv * (vflags & 0x3F)
    p += 2 + 4
    (ntri,) = struct.unpack_from("<H", buf, p)
    p += 2
    if nif.types[d_ref] == "NiTriShapeData":
        p += 4
        has_t = buf[p]
        p += 1
        tris = np.frombuffer(buf, "<u2", 3 * ntri, p).reshape(ntri, 3).astype(int) if has_t else np.zeros((0, 3), int)
    else:
        (nstrips,) = struct.unpack_from("<H", buf, p)
        lens = struct.unpack_from(f"<{nstrips}H", buf, p + 2)
        p += 2 + 2 * nstrips
        has_p = buf[p]
        p += 1
        out = []
        if has_p:
            for ln in lens:
                s = struct.unpack_from(f"<{ln}H", buf, p)
                p += 2 * ln
                for k in range(ln - 2):
                    a, b, c = s[k], s[k + 1], s[k + 2]
                    if a != b and b != c and a != c:
                        out.append((a, b, c) if k % 2 == 0 else (a, c, b))
        tris = np.array(out, int).reshape(-1, 3)
    return verts, uv, tris


def shape_texture(nif: Nif, i):
    """(first texture path or None, shader type or None) of a shape."""
    _extras, props = av_props(nif, i)
    for pr in props:
        if pr >= 0 and nif.types[pr] == "BSShaderPPLightingProperty":
            o = nif.offsets[pr]
            (num_extra,) = struct.unpack_from("<I", nif.buf, o + 4)
            p = o + 8 + 4 * num_extra + 4
            (stype,) = struct.unpack_from("<I", nif.buf, p + 2)
            (ts,) = struct.unpack_from("<i", nif.buf, p + 22)
            if ts >= 0:
                q = nif.offsets[ts]
                (n,) = struct.unpack_from("<I", nif.buf, q)
                if n:
                    (ln,) = struct.unpack_from("<I", nif.buf, q + 4)
                    return nif.buf[q + 8:q + 8 + ln].decode("latin-1"), stype
            return None, stype
    return None, None


def load_texture(prof: Profile, path, cache):
    if not path:
        return None
    rel = path.replace("\\", "/").lower()
    if rel.startswith("textures/"):
        rel = rel[9:]
    if rel in cache:
        return cache[rel]
    data = None
    for m in prof.mods:
        f = prof.mo2 / "mods" / m / "textures" / rel
        if f.is_file():
            data = f.read_bytes()
            break
    if data is None:
        f = prof.data / "textures" / rel
        if f.is_file():
            data = f.read_bytes()
    if data is None:
        key = "textures\\" + rel.replace("/", "\\")
        hits = [b for b in prof.bsas() if key in b.files]
        if hits:
            data = hits[-1].read(key) if len(hits) > 1 and hits[0].path.parent == prof.data else hits[0].read(key)
    img = None
    if data:
        try:
            im = Image.open(io.BytesIO(data)).convert("RGB")
            im.thumbnail((512, 512))
            img = np.asarray(im, float)
        except Exception as e:  # an unknown DDS kind: draw the shape in one colour
            print(f"note: texture {rel} not read ({e})", file=sys.stderr)
    cache[rel] = img
    return img


def twist_about_x(rot, fraction):
    """The turn of a rotation about the x axis (a bone's long axis), scaled, as a matrix."""
    w = math.sqrt(max(0.0, 1 + rot[0, 0] + rot[1, 1] + rot[2, 2])) / 2
    x = (rot[2, 1] - rot[1, 2]) / (4 * w) if w > 1e-9 else 1.0
    a = 2 * math.atan2(x, w)
    a = (a + math.pi) % (2 * math.pi) - math.pi
    c, sn = math.cos(a * fraction), math.sin(a * fraction)
    return np.array([[1, 0, 0], [0, c, -sn], [0, sn, c]])


def posed_shapes(nif: Nif, skel: Skeleton, label, only=(), follow=None, twist=None):
    """[(name, world vertices, uv, triangles, texture path, shader type)] for one mesh file.
    only: draw just the shapes whose name holds one of these texts.
    follow: {bone: other bone}: the bone's vertices move as if rigidly fixed to the other bone since the
    bind pose (what re-pointing the weights with a corrected bind transform would give).
    twist: (twist bone, parent bone, end bone, fraction): the twist bone's vertices get the parent bone's
    motion plus that fraction of the end bone's turn about the parent's long axis since the bind pose."""
    buf, out = nif.buf, []
    parent = {}
    for i, t in enumerate(nif.types):
        if t in NODE_TYPES:
            for c in nif.children(i):
                parent[c] = i
    extras0, _ = av_props(nif, 0)
    prn = None
    for e in extras0:
        if e >= 0 and nif.types[e] == "NiStringExtraData":
            o = nif.offsets[e]
            if nif.string(struct.unpack_from("<i", buf, o)[0]) == "Prn":
                prn = nif.string(struct.unpack_from("<i", buf, o + 4)[0])
    for i, t in enumerate(nif.types):
        if t not in GEOM_TYPES:
            continue
        name, _tr, _rot, _sc, p = nif.av(i)
        d_ref, s_ref = struct.unpack_from("<ii", buf, p)
        if d_ref < 0 or (only and not any(o.lower() in name.lower() for o in only)):
            continue
        j, hidden = i, False
        while j is not None:  # flag bit 0: the shape or a node above it is not drawn
            o = nif.offsets[j]
            (num_extra,) = struct.unpack_from("<I", buf, o + 4)
            hidden |= bool(struct.unpack_from("<I", buf, o + 8 + 4 * num_extra + 4)[0] & 1)
            j = parent.get(j)
        if hidden:
            continue
        verts, uv, tris = geom_data(nif, d_ref)
        tex, stype = shape_texture(nif, i)
        if s_ref >= 0:
            s = nif.offsets[s_ref]
            sd_ref, _part, _root, nb = struct.unpack_from("<iiiI", buf, s)
            bones = struct.unpack_from(f"<{nb}i", buf, s + 16)
            q = nif.offsets[sd_ref] + 57
            acc = np.zeros_like(verts)
            wsum = np.zeros(len(verts))
            recs, bind = [], {}
            for k in range(nb):
                brot = np.array(struct.unpack_from("<9f", buf, q)).reshape(3, 3)
                btr = np.array(struct.unpack_from("<3f", buf, q + 36))
                (bsc,) = struct.unpack_from("<f", buf, q + 48)
                (nv,) = struct.unpack_from("<H", buf, q + 68)
                q += 70
                rec = np.frombuffer(buf, np.dtype([("i", "<u2"), ("w", "<f4")]), nv, q)
                q += 6 * nv
                bname = nif.av(bones[k])[0]
                recs.append((bname, brot, btr, bsc, rec))
                bind[bname] = (brot, btr)  # skin to bone; the bone's bind world is its inverse
            for bname, brot, btr, bsc, rec in recs:
                if bname not in skel.world:
                    print(f"note: {label} '{name}': bone {bname} is not in the skeleton; its vertices stay", file=sys.stderr)
                    continue
                wt, wr, ws = skel.world[bname]
                other = (follow or {}).get(bname)
                if other and other in bind and other in skel.world:
                    brot, btr = bind[other]
                    wt, wr, ws = skel.world[other]
                elif other:
                    print(f"note: {label} '{name}': {bname} cannot follow {other}, which is no bone of this skin", file=sys.stderr)
                if twist and bname == twist[0] and twist[1] in bind and twist[2] in bind:
                    par, end, frac = twist[1], twist[2], twist[3]
                    rel_bind = bind[par][0] @ bind[end][0].T  # the end bone in the parent's frame, bind pose
                    rel_now = skel.world[par][1].T @ skel.world[end][1]
                    brot, btr = bind[par]
                    wt, wr, ws = skel.world[par]
                    wr = wr @ twist_about_x(rel_now @ rel_bind.T, frac)
                elif twist and bname == twist[0]:
                    print(f"note: {label} '{name}': no trial twist, the skin lacks {twist[1]} or {twist[2]}", file=sys.stderr)
                idx, w = rec["i"].astype(int), rec["w"].astype(float)
                local = bsc * (verts[idx] @ brot.T) + btr
                acc[idx] += w[:, None] * (ws * (local @ wr.T) + wt)
                wsum[idx] += w
            world = acc / np.maximum(wsum, 1e-9)[:, None]
        else:
            # The file's root node is hung on the named node with no transform of its own: with the root's
            # translation kept, the handheld device lies 1.8 units off the game's picture.
            chain, j = [], i
            while j is not None and (parent.get(j) is not None or not prn):
                _n, tr, rot, sc, _p = nif.av(j)
                chain.append((np.array(tr), np.array(rot).reshape(3, 3), sc))
                j = parent.get(j)
            world = verts
            for tr, rot, sc in chain:
                world = sc * (world @ rot.T) + tr
            if prn and prn in skel.world:
                wt, wr, ws = skel.world[prn]
                world = ws * (world @ wr.T) + wt
            else:
                print(f"note: {label} '{name}' is not skinned and names no node; drawn at the skeleton's root", file=sys.stderr)
        out.append((f"{label}:{name}", world, uv, tris, tex, stype))
    return out


def draw(shapes, cam, fov_deg, size, centre, prof, flat):
    """Depth-buffered picture. cam = (position, right, up, forward); centre = the pixel the camera's axis meets."""
    w, h = size
    cx, cy = centre
    pos, right, up, fwd = cam
    focal = (w / 2) / math.tan(math.radians(fov_deg) / 2)
    img = np.zeros((h, w, 3))
    img[:] = (70, 90, 110)
    depth = np.full((h, w), np.inf)
    cache = {}
    palette = [(150, 110, 70), (120, 120, 130), (90, 130, 90), (150, 90, 90), (90, 110, 150)]
    for n, (name, world, uv, tris, tex, stype) in enumerate(shapes):
        rel = world - pos
        xc, yc, zc = rel @ right, rel @ up, rel @ fwd
        zs = np.where(zc > 0.2, zc, np.nan)
        sx, sy = cx + focal * xc / zs, cy - focal * yc / zs
        texture = None if flat else load_texture(prof, tex, cache)
        base = np.array((224, 172, 140) if stype == 14 else palette[n % len(palette)], float)
        drawn = 0
        for a, b, c in tris:
            if not (zc[a] > 0.2 and zc[b] > 0.2 and zc[c] > 0.2):
                continue
            x0, x1 = int(max(0, math.floor(min(sx[a], sx[b], sx[c])))), int(min(w - 1, math.ceil(max(sx[a], sx[b], sx[c]))))
            y0, y1 = int(max(0, math.floor(min(sy[a], sy[b], sy[c])))), int(min(h - 1, math.ceil(max(sy[a], sy[b], sy[c]))))
            if x0 > x1 or y0 > y1:
                continue
            area = (sx[b] - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (sy[b] - sy[a])
            if abs(area) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            wa = ((sx[b] - gx) * (sy[c] - gy) - (sx[c] - gx) * (sy[b] - gy)) / area
            wb = ((sx[c] - gx) * (sy[a] - gy) - (sx[a] - gx) * (sy[c] - gy)) / area
            wc = 1 - wa - wb
            inside = (wa >= 0) & (wb >= 0) & (wc >= 0)
            if not inside.any():
                continue
            inv = wa / zc[a] + wb / zc[b] + wc / zc[c]
            z = 1 / inv
            sub = depth[y0:y1 + 1, x0:x1 + 1]
            hit = inside & (z < sub)
            if not hit.any():
                continue
            nrm = np.cross(world[b] - world[a], world[c] - world[a])
            ln = np.linalg.norm(nrm)
            centre = (world[a] + world[b] + world[c]) / 3 - pos
            lamp = abs(float(nrm @ centre)) / (ln * np.linalg.norm(centre)) if ln > 0 else 0.0
            shade = 0.35 + 0.65 * lamp
            if texture is not None and uv is not None:
                u = (wa * uv[a, 0] / zc[a] + wb * uv[b, 0] / zc[b] + wc * uv[c, 0] / zc[c]) * z
                v = (wa * uv[a, 1] / zc[a] + wb * uv[b, 1] / zc[b] + wc * uv[c, 1] / zc[c]) * z
                th, tw = texture.shape[:2]
                colour = texture[(np.floor(v[hit] * th).astype(int)) % th, (np.floor(u[hit] * tw).astype(int)) % tw] * shade
            else:
                colour = base * shade
            sub[hit] = z[hit]
            img[y0:y1 + 1, x0:x1 + 1][hit] = colour
            drawn += 1
        print(f"  {name}: {len(world)} vertices, {drawn} of {len(tris)} triangles drawn"
              f"{'' if texture is not None or flat else ', no texture'}")
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", type=Path, default=Path(r"C:\Modlists\FNV Wild Card"))
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--kf", default=PIPBOY_KF)
    ap.add_argument("--skeleton", default=SKELETON)
    ap.add_argument("--time", type=float, default=None, help="seconds into the KF (default: its text key 'Hit', else its end)")
    ap.add_argument("--fov", type=float, default=60.2, help="horizontal field of view of the picture, degrees "
                    "(default 60.2: the game's 47 for 4:3, widened to 16:9)")
    ap.add_argument("--aim", action="store_true", help="turn the camera to the middle of the first mesh's first shape "
                    "(the game aims its own camera in the Pip-Boy menu; the KF's camera node alone does not give that view)")
    ap.add_argument("--centre", default="", help="with --aim: the pixel x,y where that middle lies in the game's picture")
    ap.add_argument("--dist", type=float, default=None, help="with --aim: put the camera this far from that middle, on the same "
                    "line, and widen or narrow the view so that the first shape keeps its size in the picture")
    ap.add_argument("--size", default="960x540")
    ap.add_argument("--axes", default="x,z,y", help="the camera node's right, up and forward axes, e.g. x,z,y or z,y,x; "
                    "a leading minus flips one")
    ap.add_argument("--flat", action="store_true", help="one colour per shape, no textures")
    ap.add_argument("--follow", action="append", default=[], metavar="BONE=OTHER",
                    help="try a repair: the vertices of BONE move as if fixed to OTHER since the bind pose")
    ap.add_argument("--twist", type=float, default=None, metavar="FRACTION",
                    help="try a repair: the vertices of Bip01 L ForeTwist get the forearm's motion plus this fraction "
                    "of the hand's turn about the forearm's axis")
    ap.add_argument("--label", default="", help="a text for the picture's top left corner")
    ap.add_argument("--beside", type=Path, help="a picture from the game to put on the right")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("meshes", nargs="+")
    a = ap.parse_args()
    prof = Profile(a.mo2, a.profile)
    skel = Skeleton(Nif(prof.load(a.skeleton)[0]))
    kf, time = sample_kf(Nif(prof.load(a.kf)[0]), a.time)
    missing = skel.pose(kf)
    if missing:
        print(f"note: the KF names nodes the skeleton does not have: {missing}", file=sys.stderr)
    skel.solve()
    print(f"pose: {a.kf} at {time:.3f} s, {len(kf)} nodes")
    shapes = []
    follow = dict(x.split("=", 1) for x in a.follow)
    twist = ("Bip01 L ForeTwist", "Bip01 L Forearm", "Bip01 L Hand", a.twist) if a.twist is not None else None
    for m in a.meshes:
        m, _, only = m.partition("::")
        buf, src = prof.load(m)
        print(f"mesh: {m} [{src}]")
        shapes += posed_shapes(Nif(buf), skel, Path(m).stem, tuple(x for x in only.split(",") if x), follow, twist)
    ct, cr, _cs = skel.world["Camera1st"]
    axis = {"x": cr[:, 0], "y": cr[:, 1], "z": cr[:, 2]}
    cam = [ct] + [(-axis[s[1:]] if s.startswith("-") else axis[s]) for s in a.axes.split(",")]
    w, h = (int(v) for v in a.size.split("x"))
    centre = (w / 2, h / 2)
    if a.aim:
        target = (shapes[0][1].max(axis=0) + shapes[0][1].min(axis=0)) / 2
        fwd = (target - ct) / np.linalg.norm(target - ct)
        right = np.cross(fwd, cam[2])
        right /= np.linalg.norm(right)
        if a.dist:
            focal = (w / 2) / math.tan(math.radians(a.fov) / 2) * a.dist / np.linalg.norm(target - ct)
            a.fov = 2 * math.degrees(math.atan((w / 2) / focal))
            ct = target - fwd * a.dist
            print(f"camera moved to {a.dist} units, field of view {a.fov:.1f} degrees")
        cam = [ct, right, np.cross(right, fwd), fwd]
        if a.centre:
            centre = tuple(float(v) for v in a.centre.split(","))
        print(f"camera at {np.round(ct, 2)}, aimed at {np.round(target, 2)}, {np.linalg.norm(target - ct):.1f} units away")
    pic = draw(shapes, cam, a.fov, (w, h), centre, prof, a.flat)
    if a.label:
        ImageDraw.Draw(pic).text((8, 6), a.label, fill=(255, 255, 0))
    if a.beside:
        shot = Image.open(a.beside).convert("RGB").resize((w, h))
        both = Image.new("RGB", (2 * w, h))
        both.paste(pic, (0, 0))
        both.paste(shot, (w, 0))
        pic = both
    a.out.parent.mkdir(parents=True, exist_ok=True)
    pic.save(a.out)
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
