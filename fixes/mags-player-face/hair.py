r"""Hair for "[NoDelete] MU Mags Player Face": Dragbody's hair pieces as game hair (model, morph files, textures).

build.py calls build(). The model file is CharacterKitRemake's Mullet.nif with other geometry and texture names, so shader,
alpha, stencil and the NoHat/Hat shape names are the ones the game already takes. All pieces of one hair share one texture
(the game puts the HAIR record's ICON on every shape): one tile per piece, side by side.
"Mags" is her own helmet hair with Watkins' hair as the top; the roots of her front locks are moved under that top.
With a hat on, the game shows this one's Hat shape or nothing (Arca saw a bald head, 2026-12-28), so "Mags, for hats" is the same
hair in two parts: her own hair as a head part (HairMagsLow; the game hides hair and ears under headgear, never head parts
unless the whole head is hidden) and the top with the lock roots above RIM as the hair that a hat hides.
"""
import io, struct
import numpy as np
from PIL import Image
from nif_skin import Nif, GEOM_TYPES

B = "dragbody_nv\\GamingUndergroundNetwork\\"
MAGS = (B + "NCR_Overhaul\\RACES\\Mags\\Helmet.nif", 1.0, 60)
WAT = (B + "BoS_Overhaul\\Races\\Watkins\\HairAndEyes.nif", 1.03, 120)
HAIRS = {  # id: (name, [(model, scale about the head's middle, alpha threshold of the source)])
    "Mags": ("Mags", [MAGS, WAT]),
    "Marjorie": ("Marjorie", [(B + "MinorFactionsOverhaul\\WGS\\Race\\Marjorie\\MarjDress.nif", 1.0, 100)]),
    "Veronica": ("Veronica", [(B + "Misc\\Vero\\HairAndEyes.nif", 1.02, 100)]),
    "Schuler": ("Schuler", [(B + "BoS_Overhaul\\Races\\Schuler\\HairAndEyes.nif", 1.02, 100)]),
}
BEARD = "Characters\\Hair\\BeardFull.NIF"
TEMPLATE = "Bale\\hair\\Female\\Adult\\Mullet\\Mullet.nif"
MID = np.array([0, 0, 4.5])
PAD = 1 / 32  # margin of each tile, filled with the wrapped texture
RIM = 8.8  # the front locks above this height come through hats, so they go with the top
LEVEL = 0.25  # median brightness of the opaque texels; the hair colour tints it


def geom(data, word="hair", least=0.99):
    """[(name, V, N, T, B, UV, F, diffuse, normal map)] in the space of the game's hair models (head bone, z up)."""
    n = Nif(data); b = n.buf; out = []
    for i, t in enumerate(n.types):
        if t not in GEOM_TYPES:
            continue
        name, _, _, _, p = n.av(i)
        q = n.offsets[i]; q += 8 + 4 * struct.unpack_from("<I", b, q + 4)[0] + 60
        props = struct.unpack_from("<%di" % struct.unpack_from("<I", b, q)[0], b, q + 4)
        dr, sk = struct.unpack_from("<ii", b, p)
        tx = []
        for pr in props:
            if pr >= 0 and n.types[pr] == "BSShaderPPLightingProperty":
                o = n.offsets[pr]; r = struct.unpack_from("<i", b, o + 34 + 4 * struct.unpack_from("<I", b, o + 4)[0])[0]
                o = n.offsets[r] + 4
                for _ in range(2):
                    l = struct.unpack_from("<I", b, o)[0]; tx.append(b[o + 4:o + 4 + l].decode("latin1")); o += 4 + l
        if not tx or word not in tx[0].lower() or sk < 0:
            continue
        o = n.offsets[dr]; nv = struct.unpack_from("<H", b, o + 4)[0]; o += 9
        vec = lambda k, o: np.frombuffer(b, "<f4", nv * k, o).reshape(-1, k).astype(float)
        V = vec(3, o); o += 12 * nv
        fl, hn = struct.unpack_from("<HB", b, o); o += 3
        assert hn and fl & 0xF000, (name, "no normals or tangents")
        N, Ta, Bi = (vec(3, o + 12 * nv * k) for k in range(3)); o += 36 * nv + 16
        o += 1 + (16 * nv if b[o] else 0)
        UV = vec(2, o); o += 8 * nv + 6
        nt = struct.unpack_from("<H", b, o)[0]; o += 2
        if n.types[dr] == "NiTriShapeData":
            F = np.frombuffer(b, "<u2", nt * 3, o + 5).reshape(-1, 3).astype(int)
        else:
            ns = struct.unpack_from("<H", b, o)[0]; L = struct.unpack_from("<%dH" % ns, b, o + 2); o += 3 + 2 * ns; F = []
            for l in L:
                s = struct.unpack_from("<%dH" % l, b, o); o += 2 * l
                F += [(s[k], s[k + 1], s[k + 2]) if k % 2 == 0 else (s[k + 1], s[k], s[k + 2]) for k in range(l - 2)]
            F = np.array([f for f in F if len(set(f)) == 3])
        o = n.offsets[sk]; sd, _, _, nb = struct.unpack_from("<iiiI", b, o); bones = struct.unpack_from("<%di" % nb, b, o + 16)
        o = n.offsets[sd] + 52; cnt, hw = struct.unpack_from("<IB", b, o); o += 5; hb = None
        for k in range(cnt):
            nw = struct.unpack_from("<H", b, o + 68)[0]
            if n.av(bones[k])[0] == "Bip01 Head":
                hb = np.array(struct.unpack_from("<13f", b, o)); share = nw / nv
            o += 70 + (6 * nw if hw else 0)
        if hb is None or share < least:
            continue
        R = hb[:9].reshape(3, 3); up = lambda A: np.stack([-A[:, 2], A[:, 1], A[:, 0]], 1)
        out.append((name, up((V @ R.T) * hb[12] + hb[9:12]), *(up(A @ R.T) for A in (N, Ta, Bi)), UV, F, tx[0], tx[1]))
    return out


def reach(D, C, V, F, far, ok=None):
    """distance from C along each unit direction D to the farthest (or nearest) triangle; nan where there is none"""
    a, e1, e2 = V[F[:, 0]] - C, V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]
    out = np.full(len(D), np.nan); s = -a; Q = np.cross(s, e1); num = (e2 * Q).sum(1)
    for i, d in enumerate(D):
        p = np.cross(d, e2); det = (e1 * p).sum(1); det = np.where(abs(det) < 1e-9, np.nan, det)
        u = (s * p).sum(1) / det; v = (Q @ d) / det; t = num / det
        k = np.flatnonzero((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0))
        if ok is not None and len(k):
            k = k[ok(k, u[k], v[k])]
        if len(k):
            out[i] = t[k].max() if far else t[k].min()
    return out


def tuck(V, top, head, topalpha):
    """move the upper ends of the front locks sideways and up, then under the top layer and above the scalp"""
    V = V.copy(); w = np.clip((V[:, 2] - 4.6) / 3.4, 0, 1) ** 1.3 * np.clip((V[:, 1] - 1) / 3, 0, 1)
    left = V[:, 0] < 0  # the side of the parting
    V[:, 0] -= np.where(left, 1.9, 0) * w; V[:, 1] -= np.where(left, 0.9, 0.5) * w; V[:, 2] += np.where(left, 1.6, 1.5) * w
    C = np.array([0, 0.5, 6.5]); k = np.flatnonzero(V[:, 2] > 5.2); D = V[k] - C; r = np.linalg.norm(D, axis=1); D /= r[:, None]
    tv, tuv, tf = top
    def solid(f, u, v):
        q = tuv[tf[f, 0]] * (1 - u - v)[:, None] + tuv[tf[f, 1]] * u[:, None] + tuv[tf[f, 2]] * v[:, None]
        h, x = topalpha.shape; return topalpha[(q[:, 1] % 1 * h).astype(int) % h, (q[:, 0] % 1 * x).astype(int) % x] > 0.47
    cap = reach(D, C, tv, tf, True, solid); sk = reach(D, C, *head, True)
    g = np.clip((V[k, 2] - 5.2) / 1.6, 0, 1); new = np.where(np.isnan(cap), r, np.minimum(r, cap - 0.12))
    new = np.where(np.isnan(sk), new, np.maximum(new, sk + 0.07))
    P = V[k]; move = D * ((new - r) * g)[:, None]
    for _ in range(2):  # neighbours move together, so the locks keep their shape
        q = np.exp(-((P[:, None] - P[None]) ** 2).sum(-1) / (2 * 0.7 ** 2)); move = q @ move / q.sum(1)[:, None]
    V[k] = P + move
    return V


def image(data):
    return np.asarray(Image.open(io.BytesIO(data)).convert("RGBA")).astype(np.float32) / 255


def tile(im, S, PAD):
    """S x S picture of uv -PAD..1+PAD, wrapped"""
    big = np.tile(im, (3, 3, 1)); h, w = im.shape[:2]
    px = Image.fromarray((np.clip(big, 0, 1) * 255 + 0.5).astype(np.uint8))
    return np.asarray(px.resize((S, S), Image.BICUBIC, box=(w * (1 - PAD), h * (1 - PAD), w * (2 + PAD), h * (2 + PAD)))).astype(np.float32) / 255


def dds(im, tiles, cover):
    """DXT5 with mipmaps; cover keeps each tile's share of texels over the alpha test in the small levels"""
    h, w = im.shape[:2]; lv = []; cur = im
    want = [(t[..., 3] > 0.5).mean() for t in np.split(im, tiles, 1)] if cover else None
    while True:
        x = cur.copy(); H, W_ = x.shape[:2]
        if cover and W_ >= tiles * 4:
            for t, c in zip(np.split(x, tiles, 1), want):
                q = np.quantile(t[..., 3], 1 - c); t[..., 3] = np.clip(t[..., 3] * 0.5 / max(q, 0.1), 0, 1)
        f = io.BytesIO(); Image.fromarray((np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)).save(f, "DDS", pixel_format="DXT5"); lv.append(f.getvalue())
        assert len(lv[-1]) == 128 + max(1, (W_ + 3) // 4) * max(1, (H + 3) // 4) * 16
        if H == W_ == 1:
            break
        cur = np.asarray([cur[0::2], cur[1::2]]).mean(0) if H > 1 else cur
        cur = np.asarray([cur[:, 0::2], cur[:, 1::2]]).mean(0) if W_ > 1 else cur
    head = struct.pack("<4s7I44x", b"DDS ", 124, 0xA1007, h, w, max(1, w // 4) * max(1, h // 4) * 16, 0, len(lv))
    head += struct.pack("<2I4s5I5I", 32, 4, b"DXT5", 0, 0, 0, 0, 0, 0x401008, 0, 0, 0, 0)
    assert len(head) == 128
    return head + b"".join(x[128:] for x in lv)


def tridata(V, N, Ta, Bi, UV, F):
    n = len(V); f = lambda A: A.astype("<f4").tobytes(); c = (V.min(0) + V.max(0)) / 2
    return (struct.pack("<iHBBB", 0, n, 0, 0, 1) + f(V) + struct.pack("<HB", 0x1001, 1) + f(N) + f(Ta) + f(Bi)
            + struct.pack("<4f", *c, np.linalg.norm(V - c, axis=1).max()) + b"\1" + f(np.ones((n, 4))) + f(UV)
            + struct.pack("<HiHIB", 0x4000, -1, len(F), 3 * len(F), 1) + F.astype("<u2").tobytes() + b"\0\0")


def clip(m, keep):
    """the same mesh with only the triangles in keep"""
    F = m[5][keep]; u, inv = np.unique(F, return_inverse=True)
    return [A[u] for A in m[:5]] + [inv.reshape(-1, 3)]


def cut(m, z):
    """(below, above): the mesh cut by the plane at height z, the triangles on the plane split"""
    A = np.concatenate(m[:5], 1); w = (3, 3, 3, 3, 2); new, seen, out = [], {}, ([], [])

    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in seen:
            t = (z - A[k[0], 2]) / (A[k[1], 2] - A[k[0], 2]); seen[k] = len(A) + len(new); new.append(A[k[0]] + (A[k[1]] - A[k[0]]) * t)
        return seen[k]
    for f in m[5]:
        hi = A[f, 2] > z
        if hi.all() or not hi.any():
            out[int(hi[0])].append(tuple(f)); continue
        i = int(np.flatnonzero(hi == (hi.sum() == 1))[0]); a, b, c = f[i], f[(i + 1) % 3], f[(i + 2) % 3]; p, q = mid(a, b), mid(a, c)
        one = int(hi[i]); out[one].append((a, p, q)); out[1 - one].extend([(p, b, c), (p, c, q)])
    A = np.concatenate([A, new]) if new else A; e = np.cumsum((0,) + w); parts = [A[:, e[k]:e[k + 1]] for k in range(5)]
    return [clip(parts + [np.array(o)], slice(None)) for o in out]


def under(T, long):
    """triangles that stay under a hat: below its rim, and nothing cut off in front of the face
    (only long hair keeps its ends there)"""
    return ((T[:, :, 2] < 7) & ((T[:, :, 1] < 3) | long & (T[:, :, 2] < 3))).all(1)


def merge(ms):
    off = np.cumsum([0] + [len(m[0]) for m in ms]); return [np.concatenate([m[k] for m in ms]) for k in range(5)] + [np.concatenate([m[5] + o for m, o in zip(ms, off)])]


def model(tmpl, nohat, hat, texs):
    n = Nif(tmpl); sizes = list(n.h["sizes"]); blk = [n.buf[o:o + s] for o, s in zip(n.offsets, sizes)]
    old = struct.pack("<%dI" % len(sizes), *sizes); at = tmpl.index(old); assert at < n.offsets[0] and tmpl.count(old, 0, n.offsets[0]) == 1
    ts = struct.pack("<I", 6) + b"".join(struct.pack("<I", len(t)) + t.encode() for t in texs) + bytes(12)
    for i, t in enumerate(n.types):
        if t == "BSShaderTextureSet":
            blk[i] = ts
    d = [i for i, t in enumerate(n.types) if t == "NiTriShapeData"]; assert len(d) == 2
    blk[d[0]], blk[d[1]] = tridata(*nohat), tridata(*hat)
    end = n.offsets[-1] + sizes[-1]
    return tmpl[:at] + struct.pack("<%dI" % len(blk), *map(len, blk)) + tmpl[at + len(old):n.offsets[0]] + b"".join(blk) + tmpl[end:]


def egm(nv):
    return b"FREGM002" + struct.pack("<4I", nv, 50, 30, 2001060901) + bytes(40) + (struct.pack("<f", 1.0) + bytes(6 * nv)) * 80


def part(beard, tmpl, m, texs):
    """a head part (as beards are): one shape, always on the head. No stencil block, so each triangle is there twice"""
    n = Nif(beard); t0 = Nif(tmpl); sizes = list(n.h["sizes"]); blk = [n.buf[o:o + s] for o, s in zip(n.offsets, sizes)]
    old = struct.pack("<%dI" % len(sizes), *sizes); at = beard.index(old); assert at < n.offsets[0] and beard.count(old, 0, n.offsets[0]) == 1
    src = lambda t: t0.buf[(o := t0.offsets[t0.types.index(t)]):o + t0.h["sizes"][t0.types.index(t)]]
    for i, t in enumerate(n.types):
        if t in ("NiAlphaProperty", "NiMaterialProperty"):  # the hair's values behind this block's own name
            blk[i] = blk[i][:12] + src(t)[12:]
        elif t == "BSShaderTextureSet":
            blk[i] = struct.pack("<I", 6) + b"".join(struct.pack("<I", len(x)) + x.encode() for x in texs) + bytes(12)
        elif t == "NiTriShapeData":
            blk[i] = tridata(*m[:5], np.concatenate([m[5], m[5][:, ::-1]]))
    return beard[:at] + struct.pack("<%dI" % len(blk), *map(len, blk)) + beard[at + len(old):n.offsets[0]] + b"".join(blk) + beard[n.offsets[-1] + sizes[-1]:]


def tri(m):
    """expression file without movement"""
    V, UV, F = m[0], m[4], m[5]; F = np.concatenate([F, F[:, ::-1]]); f = F.astype("<i4").tobytes()
    return (b"FRTRI003" + struct.pack("<14I", len(V), len(F), 0, 0, 0, len(V), 1, 1, 0, 0, 0, 0, 0, 0) + V.astype("<f4").tobytes() + f
            + UV.astype("<f4").tobytes() + f + struct.pack("<I", 12) + b"MoodNeutral\0" + bytes(4 + 6 * len(V)))


def build(load, out, headnif):
    """load(path under meshes or textures, root) -> bytes. Returns [(id, name, MODL, ICON)]"""
    tmpl = load(TEMPLATE, "meshes"); res = []
    g = geom(load(headnif, "meshes"), "", 0.0)[0]; h = (g[1], g[6])
    for key, (name, parts) in HAIRS.items():
        ms, dif, nor = [], [], []; pieces = []
        for path, sc, thr in parts:
            for g in geom(load(path, "meshes")):
                pieces.append((g, sc, thr))
        names = list(dict.fromkeys(g[7].lower() for g, _, _ in pieces)); k = len(names); assert k in (1, 2, 4), (key, k)
        S = 1024; pad = PAD if k > 1 else 0  # one texture: no margin, the uv may repeat
        for g, sc, thr in pieces:
            _, V, N, Ta, Bi, UV, F, tx, tn = g
            ms.append([(V - MID) * sc + MID, N, Ta, Bi, UV, F])
            if names.index(tx.lower()) < len(dif):
                continue
            im = image(load(tx.lower().replace("textures\\", "", 1), "textures")); a = np.clip(im[..., 3] * 128 / thr, 0, 1)
            lum = im[..., :3].mean(-1); lum = lum * LEVEL / np.median(lum[a > 0.5])
            dif.append(tile(np.dstack([np.clip(lum, 0, 1)] * 3 + [a]), S, pad))
            nor.append(tile(image(load(tn.lower().replace("textures\\", "", 1), "textures")), S, pad))
        if key == "Mags":
            al = image(load(pieces[1][0][7].lower().replace("textures\\", "", 1), "textures"))[..., 3]
            own = [x.copy() for x in ms[0]]
            ms[0][0] = tuck(ms[0][0], (ms[1][0], ms[1][4], ms[1][5]), h, al)
        for j, m in enumerate(ms + ([own] if key == "Mags" else [])):
            j = names.index(pieces[j % len(pieces)][0][7].lower()); uv = (m[4] + pad) / (1 + 2 * pad); assert k == 1 or uv.min() >= 0 and uv.max() <= 1, (key, uv.min(), uv.max())
            m[4] = np.stack([(uv[:, 0] + j) / k, uv[:, 1]], 1)
        full = merge(ms); hat = own if key == "Mags" else clip(full, under(full[0][full[5]], key == "Marjorie"))
        rel = "MU\\MagsPlayer\\Hair%s" % key; p = out / "meshes/MU/MagsPlayer"; t = out / "textures/MU/MagsPlayer"
        p.mkdir(parents=True, exist_ok=True); t.mkdir(parents=True, exist_ok=True)
        texs = ["textures\\%s%s.dds" % (rel, s) for s in ("_d", "_n", "_d_hl")]
        (p / ("Hair%s.nif" % key)).write_bytes(model(tmpl, full, hat, texs))
        (p / ("Hair%sNoHat.egm" % key)).write_bytes(egm(len(full[0]))); (p / ("Hair%sHat.egm" % key)).write_bytes(egm(len(hat[0])))
        D = np.concatenate(dif, 1); (t / ("Hair%s_d.dds" % key)).write_bytes(dds(D, k, True))
        (t / ("Hair%s_n.dds" % key)).write_bytes(dds(np.concatenate(nor, 1), k, False))
        (t / ("Hair%s_d_hl.dds" % key)).write_bytes(dds(np.concatenate([x[::2, ::2] for x in dif], 1), k, True))
        if key == "Mags":  # the same hair in two: her own as a head part that headgear does not hide, the top as the hair
            (low, roots), top = cut(ms[0], RIM), ms[1]; dot = [A[top[5][0]] for A in top[:5]] + [np.array([[0, 1, 2]])]; dot[0] = MID + dot[0] * 0.001
            (p / "HairMagsLow.nif").write_bytes(part(load(BEARD, "meshes"), tmpl, low, texs))
            (p / "HairMagsLow.egm").write_bytes(egm(len(low[0]))); (p / "HairMagsLow.tri").write_bytes(tri(low))
            (p / "HairMagsTop.nif").write_bytes(model(tmpl, whole := merge([roots, top]), dot, texs))
            (p / "HairMagsTopNoHat.egm").write_bytes(egm(len(whole[0]))); (p / "HairMagsTopHat.egm").write_bytes(egm(3))
        print("hair", key, "NoHat", len(full[0]), len(full[5]), "Hat", len(hat[0]), len(hat[5]), D.shape); res.append((key, name, rel + ".nif", rel + "_d.dds"))
    res.append(("MagsTop", "Mags, for hats", "MU\\MagsPlayer\\HairMagsTop.nif", "MU\\MagsPlayer\\HairMags_d.dds"))  # last: the ids before it are in saves
    return res

