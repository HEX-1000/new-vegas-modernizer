"""Software renderer for FO3/FNV head models: NIF shapes in, a picture out. Needs numpy and PIL.

read_shapes(data, skeleton)  every triangle shape of a NIF as a dict: vertices and normals in head space (x to the
    character's right, y out of the face, z up, zero at the Bip01 Head bone), uv, triangles, texture paths, how it is
    drawn (alpha test, alpha blend, two sided) and how much of it hangs on the head bone.
render(shapes, yaw, ...)     one view. A shape needs "tex" (float RGBA array or None); "ntex" (normal map) is optional.

Skinned shapes are posed on the skeleton's rest pose and then put into the head bone's space, so the pieces of
different files meet as in the game. "raw" of a rigid shape is for a race's face parts (eyes, mouth, teeth): the vertices
as stored, moved by the shape's own translation read in head bone axes. Dragbody's eye files are fitted that way: their
translations are mirror images between left and right only in those axes. Alpha: texels under the shape's test value are cut out; what is left over is
drawn as coverage of the sub-pixels, so hair and lashes get soft edges without sorting. Light is fixed: neutral grey
surroundings, one key light from the upper left of the picture, one fill light. It is not the game's light.
"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from nif_skin import GEOM_TYPES, NODE_TYPES, Nif  # noqa: E402

HEAD = "Bip01 Head"
SS = 3  # sub-pixels per picture pixel and axis
BAYER = np.array([[1, 8, 3], [6, 4, 0], [2, 7, 5]]) / 9 + 1 / 18


# ---------------------------------------------------------------- NIF

def _mat(rot, tr, sc):
    m = np.eye(4)
    m[:3, :3] = np.array(rot).reshape(3, 3) * sc
    m[:3, 3] = tr
    return m


def _parents(n):
    par = {}
    for i, t in enumerate(n.types):
        if t in NODE_TYPES:
            for c in n.children(i):
                par[c] = i
    return par


def _world(n, i, par):
    m = np.eye(4)
    while True:
        _, tr, ro, sc, _ = n.av(i)
        m = _mat(ro, tr, sc) @ m
        if i not in par:
            return m
        i = par[i]


def read_skeleton(data):
    """bone name -> 4x4 rest pose"""
    n = Nif(data)
    par = _parents(n)
    return {n.av(i)[0]: _world(n, i, par) for i, t in enumerate(n.types) if t in NODE_TYPES}


def _string(b, o):
    l = struct.unpack_from("<I", b, o)[0]
    return b[o + 4:o + 4 + l].decode("latin-1"), o + 4 + l


def _props(n, props):
    """texture paths and drawing flags of a shape's property list"""
    b = n.buf
    r = {"textures": [], "test": None, "blend": False, "two": False, "malpha": 1.0, "vcol": False, "valpha": False, "shader": ""}
    for p in props:
        if p < 0:
            continue
        t, o = n.types[p], n.offsets[p]
        ne = struct.unpack_from("<I", b, o + 4)[0]
        q = o + 12 + 4 * ne
        if t in ("BSShaderPPLightingProperty", "Lighting30ShaderProperty"):
            r["shader"] = t
            _nf, r["stype"], f1, f2 = struct.unpack_from("<HIII", b, q)
            r["valpha"], r["vcol"] = bool(f1 & 8), bool(f2 & 0x20)
            r["env"] = struct.unpack_from("<f", b, q + 14)[0] if f1 & 0x80 else 0.0
            s = struct.unpack_from("<i", b, q + 22)[0]
            if 0 <= s < len(n.types) and n.types[s] == "BSShaderTextureSet":
                o2 = n.offsets[s]
                cnt, o2 = struct.unpack_from("<I", b, o2)[0], o2 + 4
                for _ in range(cnt):
                    x, o2 = _string(b, o2)
                    r["textures"].append(x)
        elif t == "BSShaderNoLightingProperty":
            r["shader"] = t
            r["textures"] = [_string(b, q + 22)[0]]
        elif t == "NiAlphaProperty":
            fl, thr = struct.unpack_from("<HB", b, q)
            r["blend"] = bool(fl & 1)
            r["test"] = thr / 255 if fl & 0x200 else None
        elif t == "NiStencilProperty":
            r["two"] = (struct.unpack_from("<H", b, q)[0] >> 10 & 3) in (0, 3)
        elif t == "NiMaterialProperty":
            r["malpha"] = struct.unpack_from("<f", b, q + 28)[0]
    return r


def up(v):
    """head bone axes (x up the head, y out of the face) -> z up"""
    return np.stack([-v[:, 2], v[:, 1], v[:, 0]], 1)


def read_shapes(data, skeleton):
    n = Nif(data)
    b = n.buf
    par = _parents(n)
    inv_head = np.linalg.inv(skeleton[HEAD])
    out = []
    for i, t in enumerate(n.types):
        if t not in GEOM_TYPES:
            continue
        name, _, _, _, p = n.av(i)
        o = n.offsets[i]
        o += 8 + 4 * struct.unpack_from("<I", b, o + 4)[0]
        hidden = bool(struct.unpack_from("<I", b, o + 4)[0] & 1)
        o += 60
        props = struct.unpack_from("<%di" % struct.unpack_from("<I", b, o)[0], b, o + 4)
        dr, sk = struct.unpack_from("<ii", b, p)
        if dr < 0:
            continue
        o = n.offsets[dr]
        nv, has = struct.unpack_from("<H", b, o + 4)[0], b[o + 8]
        o += 9
        if not has or not nv:
            continue

        def vec(k, at):
            return np.frombuffer(b, "<f4", nv * k, at).reshape(-1, k).astype(np.float64)
        V = vec(3, o)
        o += 12 * nv
        fl, hn = struct.unpack_from("<HB", b, o)
        o += 3
        N = None
        if hn:
            N = vec(3, o)
            o += 12 * nv * (3 if fl & 0xF000 else 1)
        o += 16
        hc = b[o]
        o += 1
        C = vec(4, o) if hc else None
        o += 16 * nv if hc else 0
        UV = np.zeros((nv, 2))
        if fl & 1:
            UV = vec(2, o)
            o += 8 * nv
        o += 6
        nt = struct.unpack_from("<H", b, o)[0]
        o += 2
        if n.types[dr] == "NiTriShapeData":
            F = np.frombuffer(b, "<u2", nt * 3, o + 5).reshape(-1, 3).astype(int) if b[o + 4] else np.zeros((0, 3), int)
        else:
            ns = struct.unpack_from("<H", b, o)[0]
            L = struct.unpack_from("<%dH" % ns, b, o + 2)
            o += 3 + 2 * ns
            F = []
            for l in L:
                s = struct.unpack_from("<%dH" % l, b, o)
                o += 2 * l
                F += [(s[k], s[k + 1], s[k + 2]) if k % 2 == 0 else (s[k + 1], s[k], s[k + 2]) for k in range(l - 2)]
            F = np.array(F, int).reshape(-1, 3)
        F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]
        share, cap, hw_ = None, False, None
        raw = V + up(np.array([n.av(i)[1]]))
        if sk >= 0:
            o = n.offsets[sk]
            sd, _, _, nb = struct.unpack_from("<iiiI", b, o)
            bones = struct.unpack_from("<%di" % nb, b, o + 16)
            if n.types[sk] == "BSDismemberSkinInstance":
                q = o + 16 + 4 * nb
                k = struct.unpack_from("<I", b, q)[0]
                parts = [struct.unpack_from("<HH", b, q + 4 + 4 * j)[1] for j in range(k)]
                cap = bool(parts) and all(100 <= x < 1000 for x in parts)
            o = n.offsets[sd] + 52
            cnt, hw = struct.unpack_from("<IB", b, o)
            o += 5
            acc, nac, tot, share, hw_ = np.zeros((nv, 3)), np.zeros((nv, 3)), np.zeros(nv), 0.0, np.zeros(nv)
            for k in range(cnt):
                m = _mat(struct.unpack_from("<9f", b, o), struct.unpack_from("<3f", b, o + 36), struct.unpack_from("<f", b, o + 48)[0])
                nw = struct.unpack_from("<H", b, o + 68)[0]
                o += 70
                if not hw:
                    continue
                w = np.frombuffer(b, np.dtype([("i", "<u2"), ("w", "<f4")]), nw, o)
                o += 6 * nw
                bone = n.av(bones[k])[0] if bones[k] >= 0 else ""
                if bone == HEAD:
                    share = float(w["w"].sum() / nv)
                    np.add.at(hw_, w["i"], w["w"])
                if bone in skeleton:
                    m = inv_head @ skeleton[bone] @ m
                    np.add.at(acc, w["i"], (V[w["i"]] @ m[:3, :3].T + m[:3, 3]) * w["w"][:, None])
                    if N is not None:
                        np.add.at(nac, w["i"], N[w["i"]] @ m[:3, :3].T * w["w"][:, None])
                    np.add.at(tot, w["i"], w["w"])
            ok = tot > 1e-4
            if not ok.any():
                continue
            F = F[ok[F].all(1)]
            V = up(acc / np.where(ok, tot, 1)[:, None])
            N = up(nac) if N is not None else None
        else:
            m = _world(n, i, par)
            V = V @ m[:3, :3].T + m[:3, 3]
            N = N @ m[:3, :3].T if N is not None else None
        s = {"name": name, "V": V, "N": N, "C": C, "UV": UV, "F": F, "share": share, "hw": hw_, "raw": raw, "cap": cap, "hidden": hidden}
        s.update(_props(n, props))
        out.append(s)
    return out


def smooth_normals(V, F):
    fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
    N = np.zeros_like(V)
    for k in range(3):
        np.add.at(N, F[:, k], fn)
    return N


# ---------------------------------------------------------------- FaceGen

def egm_offsets(egm, sym, asym):
    """vertex offsets of a FREGM file for the shape coefficients (FGGS, FGGA)"""
    n, s, a = struct.unpack_from("<3I", egm, 8)
    o, out = 64, np.zeros((n, 3))
    for i in range(s + a):
        c = sym[i] if i < s and i < len(sym) else asym[i - s] if 0 <= i - s < len(asym) else 0
        if c:
            out += np.frombuffer(egm, "<i2", n * 3, o + 4).reshape(-1, 3) * (struct.unpack_from("<f", egm, o)[0] * c)
        o += 4 + 6 * n
    return out


def egt_offsets(egt, co):
    """colour offsets (rows, columns, 3) of a FREGT file for the texture coefficients (FGTS), first row on top"""
    r, c, s = struct.unpack_from("<3I", egt, 8)
    o, out = 64, np.zeros((r, c, 3))
    for i in range(min(s, len(co))):
        if co[i]:
            out += np.frombuffer(egt, "i1", r * c * 3, o + 4).reshape(3, r, c).transpose(1, 2, 0) * (struct.unpack_from("<f", egt, o)[0] * co[i])
        o += 4 + 3 * r * c
    return out[::-1] / 255


# ---------------------------------------------------------------- drawing

def _shrink(im, k):
    for _ in range(k):
        h, w = im.shape[0] // 2 * 2, im.shape[1] // 2 * 2
        if min(h, w) < 16:
            break
        im = (im[0:h:2, 0:w:2] + im[1:h:2, 0:w:2] + im[0:h:2, 1:w:2] + im[1:h:2, 1:w:2]) / 4
    return im


def _sample(im, uv):
    """bilinear, wrapped"""
    h, w = im.shape[:2]
    x, y = uv[:, 0] % 1 * w - 0.5, uv[:, 1] % 1 * h - 0.5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None].astype(np.float32), (y - y0)[:, None].astype(np.float32)
    x1, y1 = (x0 + 1) % w, (y0 + 1) % h
    x0, y0 = x0 % w, y0 % h
    return (im[y0, x0] * (1 - fx) + im[y0, x1] * fx) * (1 - fy) + (im[y1, x0] * (1 - fx) + im[y1, x1] * fx) * fy


def _unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def render(shapes, yaw, centre=(0, 0, 3.5), radius=12.5, size=400, dist=95.0, back=0.30):
    """RGB picture, size x size. yaw 0 looks into the face; 90 shows the side"""
    S = size * SS
    a = np.radians(yaw)
    M = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    zb = np.full(S * S, -1e9)
    sid, tid = np.full(S * S, -1, np.int32), np.zeros(S * S, np.int32)
    bu, bv = np.zeros(S * S, np.float32), np.zeros(S * S, np.float32)
    drawn = []
    bay = np.tile(BAYER, (size, size)).ravel()
    for s in shapes:
        F = s["F"]
        if not len(F):
            continue
        P = (s["V"] - np.asarray(centre)) @ M.T
        N = s["N"] if s["N"] is not None else None
        fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        if N is None or not np.abs(N).sum():
            N = smooth_normals(s["V"], F)
        N = _unit(N @ M.T)
        turn = np.sign((fn * N[F].sum(1)).sum(1).sum()) or 1.0
        k = S / (2 * radius) * dist / (dist - P[:, 1])
        X, Y = S / 2 - P[:, 0] * k, S / 2 - P[:, 2] * k
        view = _unit(np.array([0, dist, 0]) - P[F].mean(1))
        area = (X[F[:, 1]] - X[F[:, 0]]) * (Y[F[:, 2]] - Y[F[:, 0]]) - (X[F[:, 2]] - X[F[:, 0]]) * (Y[F[:, 1]] - Y[F[:, 0]])
        keep = np.abs(area) > 1e-9
        if not s["two"]:
            keep &= (fn * view).sum(1) * turn > 0
        x0 = np.clip(np.ceil(X[F].min(1)), 0, S - 1).astype(int)
        x1 = np.clip(np.floor(X[F].max(1)), 0, S - 1).astype(int)
        y0 = np.clip(np.ceil(Y[F].min(1)), 0, S - 1).astype(int)
        y1 = np.clip(np.floor(Y[F].max(1)), 0, S - 1).astype(int)
        keep &= (x1 >= x0) & (y1 >= y0) & (X[F].max(1) >= 0) & (X[F].min(1) < S) & (Y[F].max(1) >= 0) & (Y[F].min(1) < S)
        T = np.flatnonzero(keep)
        if not len(T):
            continue
        tex, ntex = s.get("tex"), s.get("ntex")
        if tex is not None:  # texture level that fits the picture
            uv = s["UV"][F[T]]
            ta = np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
            r = np.sqrt(np.median(ta * tex.shape[0] * tex.shape[1] / np.maximum(np.abs(area[T]), 1e-6)))
            lv = int(np.clip(np.floor(np.log2(max(r, 1e-6)) + 0.35), 0, 5))
            tex = _shrink(tex, lv)
            if ntex is not None:
                ntex = _shrink(ntex, max(0, lv + int(round(np.log2(ntex.shape[0] / s["tex"].shape[0])))))
        ident = len(drawn)
        drawn.append({"s": s, "P": P, "N": N, "F": F, "tex": tex, "ntex": ntex, "turn": turn})
        w, h = x1[T] - x0[T] + 1, y1[T] - y0[T] + 1
        cost = np.cumsum(w * h)
        cuts = np.searchsorted(cost, np.arange(3_000_000, cost[-1] + 3_000_000, 3_000_000), side="left") + 1
        a0 = 0
        cut_at = s["test"]
        solid = not (s["blend"] or cut_at is not None)
        for a1 in np.minimum(cuts, len(T)):
            if a1 <= a0:
                continue
            tt, ww, hh = T[a0:a1], w[a0:a1], h[a0:a1]
            a0 = a1
            cnt = ww * hh
            r = np.repeat(np.arange(len(tt)), cnt)
            j = np.arange(cnt.sum()) - np.repeat(np.cumsum(cnt) - cnt, cnt)
            gx, gy = x0[tt][r] + j % ww[r], y0[tt][r] + j // ww[r]
            f = F[tt]
            xa, xb, xc, ya, yb, yc = X[f[:, 0]], X[f[:, 1]], X[f[:, 2]], Y[f[:, 0]], Y[f[:, 1]], Y[f[:, 2]]
            den = (yb - yc) * (xa - xc) + (xc - xb) * (ya - yc)
            u = ((yb - yc)[r] * (gx - xc[r]) + (xc - xb)[r] * (gy - yc[r])) / den[r]
            v = ((yc - ya)[r] * (gx - xc[r]) + (xa - xc)[r] * (gy - yc[r])) / den[r]
            q = 1 - u - v
            ok = (u >= -1e-6) & (v >= -1e-6) & (q >= -1e-6)
            r, u, v, q, at = r[ok], u[ok], v[ok], q[ok], gy[ok] * S + gx[ok]
            z = u * P[f[:, 0], 1][r] + v * P[f[:, 1], 1][r] + q * P[f[:, 2], 1][r] + (0.0 if solid else 0.012)
            ok = z > zb[at]
            r, u, v, q, at, z = r[ok], u[ok], v[ok], q[ok], at[ok], z[ok]
            if not solid and len(r):
                al = np.full(len(r), s["malpha"])
                if tex is not None:
                    uv = u[:, None] * s["UV"][f[r, 0]] + v[:, None] * s["UV"][f[r, 1]] + q[:, None] * s["UV"][f[r, 2]]
                    al = al * _sample(tex[..., 3:4], uv)[:, 0]
                if s["C"] is not None and s["valpha"]:
                    al = al * (u * s["C"][f[r, 0], 3] + v * s["C"][f[r, 1], 3] + q * s["C"][f[r, 2], 3])
                ok = al > (cut_at if cut_at is not None else 0.004)
                if s["blend"]:  # another pattern per triangle, so layers add up
                    ok &= al > (bay[at] + (tt[r] * 0.381966) % 1) % 1
                r, u, v, at, z = r[ok], u[ok], v[ok], at[ok], z[ok]
            if not len(r):
                continue
            np.maximum.at(zb, at, z)
            ok = z == zb[at]
            at = at[ok]
            sid[at], tid[at], bu[at], bv[at] = ident, tt[r[ok]], u[ok], v[ok]
    img = np.empty((S * S, 3), np.float32)
    img[:] = np.repeat(np.linspace(back + 0.06, back - 0.06, S), S)[:, None]
    key, fill = _unit(np.array([0.45, 0.75, 0.50])), _unit(np.array([-0.70, 0.60, 0.05]))
    for ident, d in enumerate(drawn):
        at = np.flatnonzero(sid == ident)
        if not len(at):
            continue
        s, f = d["s"], d["F"][tid[at]]
        u, v = bu[at][:, None], bv[at][:, None]
        q = 1 - u - v
        n = _unit(u * d["N"][f[:, 0]] + v * d["N"][f[:, 1]] + q * d["N"][f[:, 2]])
        c = np.full((len(at), 3), 0.55)
        if d["tex"] is not None:
            U = s["UV"]
            uv = u * U[f[:, 0]] + v * U[f[:, 1]] + q * U[f[:, 2]]
            c = _sample(d["tex"], uv)[:, :3]
            if d["ntex"] is not None:
                P = d["P"]
                e1, e2 = P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]
                d1, d2 = U[f[:, 1]] - U[f[:, 0]], U[f[:, 2]] - U[f[:, 0]]
                det = d1[:, :1] * d2[:, 1:] - d2[:, :1] * d1[:, 1:]
                sg = np.sign(det)
                tx = _unit((e1 * d2[:, 1:] - e2 * d1[:, 1:]) * sg)
                ty = _unit((e2 * d1[:, :1] - e1 * d2[:, :1]) * sg)
                m = _sample(d["ntex"], uv)[:, :3] * 2 - 1
                tx, ty = _unit(tx - n * (tx * n).sum(1, keepdims=True)), _unit(ty - n * (ty * n).sum(1, keepdims=True))
                n = _unit(tx * m[:, :1] + ty * m[:, 1:2] + n * np.maximum(m[:, 2:3], 0.2))
        if s["C"] is not None and s["vcol"]:
            c = c * (u * s["C"][f[:, 0], :3] + v * s["C"][f[:, 1], :3] + q * s["C"][f[:, 2], :3])
        if s["two"]:
            n = np.where(n[:, 1:2] < 0, -n, n)
        kd, fd = (n @ key)[:, None], (n @ fill)[:, None]
        lit = 0.50 + 0.72 * np.clip(kd * 0.85 + 0.15, 0, 1) + 0.18 * np.clip(fd, 0, 1)
        gl = s.get("gloss", 0.0)
        hv = _unit(key + np.array([0, 1, 0]))
        img[at] = np.clip(c * lit + gl * np.clip(n @ hv, 0, 1)[:, None] ** 60, 0, 1)
    im = img.reshape(S, S, 3).reshape(size, SS, size, SS, 3).mean((1, 3))
    return Image.fromarray((im * 255 + 0.5).astype(np.uint8))
