r"""Models and textures of the two player characters (build.py calls these).

Hair and beard keep their own shape: one scale per axis and an offset bring them from the head they were made for to
the new one (HAIR_FIT, BEARD_FIT; `python fixes/player-faces/parts.py` works them out again by keeping every vertex as
far from the skin as it was). Arcade's hair is cut out of his head model, and its edge is laid on the new skin (shell). Everything else of the hair is fixes/mags-player-face/hair.py's method.
"""
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "mags-player-face"), str(HERE.parents[1] / "tools")]
import hair  # noqa: E402
from nif_skin import GEOM_TYPES, Nif  # noqa: E402

B = hair.B
LUCIUS = B + "WeAreLegion\\Races\\Lucius\\Head.nif"
ARCADE = B + "Misc\\Arcade\\Head.nif"  # his hair is part of the head model, painted on its texture
MOTOR = "dragbody_nv\\FiendOverhaul\\Races\\MR\\RaceMotorRunnerHead.nif"
MAGS = B + "NCR_Overhaul\\RACES\\Mags\\Head.nif"
HAIR_FIT = ((1.025, 0.992, 0.982), (0, 0.283, 0.312))  # Arcade -> Lucius
BEARD_FIT = ((1.020, 1.091, 0.881), (0, -0.665, 0.119))  # Motor-Runner -> Lucius
EYES_M, EYES_F = (0, 0, 0.53), (0, 0, -0.20)  # Caucasian's eye models into these sockets, the pupil in the middle of the opening
MAGS_COPY = ("Characters\\Head\\HeadFemale.NIF", 4.6, 0.45)
LUCIUS_COPY = ("Characters\\Head\\HeadHuman.NIF", 4.6)  # head_copy's arguments
LEVEL = 0.36  # median brightness of the opaque texels of hair and beard
RIM = 8.8  # the man's hair above this height goes with the part that hats hide


# ---------------------------------------------------------------- meshes

def move(V, fit):
    return V * np.array(fit[0]) + np.array(fit[1])


def components(V, F):
    """label of the connected part of every triangle; vertices at the same place count as one"""
    at = np.unique(V.round(3), axis=0, return_inverse=True)[1].ravel()
    G, lab = at[F], np.arange(at.max() + 1)
    while True:
        new, m = lab.copy(), lab[G].min(1)
        for k in range(3):
            np.minimum.at(new, G[:, k], m)
        new = new[new]
        if (new == lab).all():
            return lab[G[:, 0]]
        lab = new


def beard_mesh(load):
    """(mesh of Motor-Runner's beard and moustache, diffuse, normal map): the loose cards of his head model, without his
    eyes and the ring in his nose. The dirt and the war paint are on his skin, not on the cards"""
    _, V, N, Ta, Bi, UV, F, tx, tn = hair.geom(load(MOTOR, "meshes"), "", 0.0)[0]
    t = components(V, F)
    ids, n = np.unique(t, return_counts=True)
    small = set(ids[n <= 32])
    return hair.clip([V, N, Ta, Bi, UV, F], np.array([i in small for i in t])), tx, tn


def visible(m, alpha, thr):
    """points of the mesh where its texture passes the alpha test"""
    s, t = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 7)))
    ok = s + t <= 1.001
    s, t = s[ok][None, :, None], t[ok][None, :, None]
    P, U = (m[k][m[5][:, 0]][:, None] * (1 - s - t) + m[k][m[5][:, 1]][:, None] * s + m[k][m[5][:, 2]][:, None] * t for k in (0, 4))
    q = np.clip((U * alpha.shape[::-1]).astype(int), 0, np.array(alpha.shape[::-1]) - 1)
    return P[alpha[q[..., 1], q[..., 0]] > thr][::2]


def blur(a, s):
    """Gauss with sigma s, edges repeated"""
    p = int(3 * s) + 1
    a = np.pad(a, p, mode="edge")
    f = [np.exp(-2 * (np.pi * s * w(n)) ** 2) for w, n in zip((np.fft.fftfreq, np.fft.rfftfreq), a.shape)]
    return np.fft.irfft2(np.fft.rfft2(a) * f[0][:, None] * f[1][None], a.shape)[p:-p, p:-p]


def hair_alpha(im):
    """1 where Arcade's texture shows hair: skin is redder. The face (brows, nostrils) is left out by hand"""
    d = blur((im[..., 0] - im[..., 1]) - (im[..., 1] - im[..., 2]), 5)
    n = im.shape[0]
    no = Image.new("L", (n, n))
    ImageDraw.Draw(no).polygon([(x * n / 1024, y * n / 1024) for x, y in ((372, 236), (430, 228), (570, 228), (622, 236), (620, 520), (1024, 505), (1024, 1024), (0, 1024), (0, 505), (370, 520))], fill=255)
    a = 1 - step(np.where(np.asarray(no) > 0, 1, d), 0.030, 0.062)
    body = blur(a, 14)  # no specks beyond the hair's edge, no holes behind it
    return np.where(body < 0.3, 0, np.where(body > 0.8, 1, a))


def on_surface(P, V, F):
    """(closest point of the mesh, its unit normal) for every point"""
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    ab, ac = b - a, c - a
    nn = np.cross(ab, ac)
    area = np.linalg.norm(nn, axis=1)
    ok = area > 1e-9
    a, ab, ac, nn = a[ok], ab[ok], ac[ok], nn[ok] / area[ok][:, None]
    d00, d01, d11 = (ab * ab).sum(1), (ab * ac).sum(1), (ac * ac).sum(1)
    den = d00 * d11 - d01 * d01
    Q, N = np.empty_like(P), np.empty_like(P)
    for i, p in enumerate(P):
        w = p - a
        d20, d21 = (w * ab).sum(1), (w * ac).sum(1)
        v, u = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
        cand = [a + np.where(((v >= 0) & (u >= 0) & (u + v <= 1))[:, None], v[:, None] * ab + u[:, None] * ac, np.nan)]
        for o, e in ((a, ab), (a, ac), (a + ab, ac - ab)):
            t = np.clip(((p - o) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1)
            cand.append(o + t[:, None] * e)
        d = np.stack([np.nan_to_num(((p - q) ** 2).sum(1), nan=1e9) for q in cand])
        k, j = np.unravel_index(d.argmin(), d.shape)
        Q[i], N[i] = cand[k][j], nn[j]
    return Q, N


def shell(load, alpha):
    """Arcade's hair as a mesh of its own: the triangles of his head with hair on them, brought to Lucius' head (HAIR_FIT);
    (mesh, which vertices are on its edge)"""
    _, V, N, Ta, Bi, UV, F, _, _ = hair.geom(load(ARCADE, "meshes"), "", 0.0)[0]
    n = alpha.shape[0]
    s, t = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9)))
    ok = s + t <= 1.001
    s, t = s[ok][:, None], t[ok][:, None]
    q = UV[F[:, 0]][:, None] * (1 - s - t) + UV[F[:, 1]][:, None] * s + UV[F[:, 2]][:, None] * t
    q = np.clip((q * n).astype(int), 0, n - 1)
    share = (alpha[q[..., 1], q[..., 0]] > 0.5).mean(1)
    keep = share > 0
    m = hair.clip([V, N, Ta, Bi, UV, F], keep)
    m[0] = move(m[0], HAIR_FIT)
    edge = np.zeros(len(m[0]), bool)
    edge[m[5][share[keep] < 1].ravel()] = True
    return m, edge


def lay(m, edge, head):
    """the edge of the hair m laid on the skin of the head (V, F); the change fades out over the hair"""
    P = m[0]
    E = P[edge]
    on, nn = on_surface(E, *head)
    D = on + 0.07 * nn - E
    print("hair's edge", len(E), "vertices, moved to the skin by 50 95 100 %:", np.percentile(np.linalg.norm(D, axis=1), [50, 95, 100]).round(2))
    d2 = ((P[:, None] - E[None]) ** 2).sum(-1)
    k = np.exp(-d2 / (2 * 0.35 ** 2)) + 1e-12
    by = k @ D / k.sum(1)[:, None]
    by[edge] = 0.3 * by[edge] + 0.7 * D
    m[0] = P + by * (1 - step(np.sqrt(d2.min(1)), 0.2, 2.2))[:, None]


def shifted(data, by):
    """a model without bones with every shape's vertices and bounds moved"""
    n, b = Nif(data), bytearray(data)
    for i, t in enumerate(n.types):
        if t in GEOM_TYPES:
            o = n.offsets[struct.unpack_from("<i", n.buf, n.av(i)[4])[0]]
            nv, o = struct.unpack_from("<H", b, o + 4)[0], o + 9
            V = np.frombuffer(bytes(b[o:o + 12 * nv]), "<f4").reshape(-1, 3) + np.array(by, "<f4")
            b[o:o + 12 * nv] = V.astype("<f4").tobytes()
            o += 12 * nv
            fl, hn = struct.unpack_from("<HB", b, o)
            o += 3 + (12 * nv * (3 if fl & 0xF000 else 1) if hn else 0)
            struct.pack_into("<3f", b, o, *(np.array(struct.unpack_from("<3f", b, o)) + by))
    return bytes(b)


def shifted_tri(data, by):
    """the expression file of such a model: base vertices and the absolute vertices after them"""
    assert data[:8] == b"FRTRI003"
    h = struct.unpack_from("<14I", data, 8)
    n = h[0] + h[9]
    V = np.frombuffer(data, "<f4", 3 * n, 64).reshape(-1, 3) + np.array(by, "<f4")
    return data[:64] + V.astype("<f4").tobytes() + data[64 + 12 * n:]


def head_copy(load, path, vanilla, front, ears=1.0, cover=None):
    """(nif, tri, egm, head space vertices, triangles) of a head whose skull does not come through hats: where hair covers it, no vertex is farther from
    the middle of the skull than on the game's own head, which the hats are made for. The face stays as it is; the
    change starts behind the plane y = front (at the hairline's height) and above the ears. ears < 1 lays the ears closer
    to the head: what stands out more than 4.9 to the side keeps that share of the distance. cover: shell()'s
    result, hair the skull has to stay 0.25 under, away from its edge."""
    data = load(path, "meshes")
    n, b = Nif(data), bytearray(data)
    g = hair.geom(data, "", 0.0)
    assert len(g) == 1
    V, C = g[0][1], np.array([0, -0.5, 8.0])
    vv = max((s for s in hair.geom(load(vanilla, "meshes"), "", 0.0)), key=lambda s: len(s[1]))
    d = V - C
    r = np.linalg.norm(d, axis=1)
    over = np.maximum(np.nan_to_num(clearance(radial(vv[1], vv[6], C), V, C)) + 0.12, 0)
    w = step(V[:, 2] + 0.55 * (front - V[:, 1]), 11.0, 12.2) * step(V[:, 2], 6.8, 8.6)
    w = np.maximum(w, step(-V[:, 1], 2.4, 3.6) * step(V[:, 2], 3.0, 5.0))  # the back of the head, lower down
    w *= 1 - box(V[:, None], (5.0, 9), (-1.9, 1.9), (4.6, 9.3), 0.25)[:, 0]  # not the ears
    by = over * w
    if cover:
        m, edge = cover
        deep = np.nan_to_num(r - hair.reach(d / r[:, None], C, m[0], m[5], True) + 0.25)
        far = np.sqrt(((V[:, None] - m[0][edge][None]) ** 2).sum(-1).min(1))
        ear = box(V[:, None], (4.7, 9), (-2.6, 2.4), (3.5, 9.6), 0.15)[:, 0]
        by = np.maximum(by, deep * step(far, 0.2, 1.0) * (1 - ear))
    new = V - d / r[:, None] * by[:, None]
    by_out = by
    x = np.abs(new[:, 0])
    new[:, 0] = np.sign(new[:, 0]) * np.where((x > 4.9) & (V[:, 2] < 9.5), 4.9 + (x - 4.9) * ears, x)
    i = next(k for k, t in enumerate(n.types) if t in GEOM_TYPES)
    dr, sk = struct.unpack_from("<ii", n.buf, n.av(i)[4])
    o = n.offsets[sk]
    sd, _, _, nb = struct.unpack_from("<iiiI", n.buf, o)
    bones, o = struct.unpack_from("<%di" % nb, n.buf, o + 16), n.offsets[sd] + 52
    cnt, hw = struct.unpack_from("<IB", n.buf, o)
    o += 5
    for k in range(cnt):
        if n.av(bones[k])[0] == "Bip01 Head":
            m = np.array(struct.unpack_from("<13f", n.buf, o))
        o += 70 + (6 * struct.unpack_from("<H", n.buf, o + 68)[0] if hw else 0)
    by = new - V
    by = np.stack([by[:, 2], by[:, 1], -by[:, 0]], 1) @ m[:9].reshape(3, 3) / m[12]  # back into the model's own axes
    at = n.offsets[dr] + 9
    raw = np.frombuffer(data, "<f4", 3 * len(V), at).reshape(-1, 3)
    b[at:at + 12 * len(V)] = (raw + by).astype("<f4").tobytes()
    end = at + 12 * len(V) + 3
    end += 36 * len(V) if struct.unpack_from("<H", b, end - 3)[0] & 0xF000 else 12 * len(V)
    c = ((raw + by).min(0) + (raw + by).max(0)) / 2
    struct.pack_into("<4f", b, end, *c, np.linalg.norm(raw + by - c, axis=1).max())
    got = hair.geom(bytes(b), "", 0.0)[0][1]
    assert np.abs(got - new).max() < 1e-3
    tri = bytearray(load(path[:-4] + ".tri", "meshes"))
    assert struct.unpack_from("<I", tri, 8)[0] == len(V)
    base = np.frombuffer(bytes(tri), "<f4", 3 * len(V), 64).reshape(-1, 3)
    assert np.median(np.abs(base - V)) < 0.1  # same space; Dragbody's file differs from his model by up to 1.3 at single vertices
    tri[64:64 + 12 * len(V)] = (base + (new - V)).astype("<f4").tobytes()
    print("skull of", path.split("\\")[-2], "vertices moved", int((by_out > 0.01).sum()), "by up to %.2f" % by_out.max())
    return bytes(b), bytes(tri), load(path[:-4] + ".egm", "meshes"), new, g[0][6]


# ---------------------------------------------------------------- textures

def grey(im, thr, level=LEVEL):
    """hair texture as grey with the wanted brightness; the alpha test moves from thr to 128"""
    a = np.clip(im[..., 3] * 128 / thr, 0, 1)
    lum = im[..., :3].mean(-1)
    lum = lum * level / np.median(lum[a > 0.5])
    return np.dstack([np.clip(lum, 0, 1)] * 3 + [a])


def tile(im, size, pad):
    """hair.tile with colour and alpha resized apart: Pillow weighs the colour of an RGBA picture by its alpha, which breaks
    a normal map whose alpha (gloss) is near zero into black and blocky texels"""
    one = np.ones(im.shape[:2])
    c = hair.tile(np.dstack([im[..., :3], one]), size, pad)
    a = hair.tile(np.dstack([im[..., 3]] * 3 + [one]), size, pad)
    return np.dstack([c[..., :3], a[..., 0]])


def places(V, UV, F, size):
    """picture of the head space position of every texel; nan outside the mesh"""
    P = np.full((size, size, 3), np.nan)
    for f in F:
        u = UV[f] * size - 0.5
        lo, hi = np.maximum(np.floor(u.min(0)), 0).astype(int), np.minimum(np.ceil(u.max(0)), size - 1).astype(int)
        if (hi < lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        (a, b), (c, d) = u[1] - u[0], u[2] - u[0]
        det = a * d - b * c
        if abs(det) < 1e-9:
            continue
        s, t = ((x - u[0, 0]) * d - (y - u[0, 1]) * c) / det, ((y - u[0, 1]) * a - (x - u[0, 0]) * b) / det
        ok = (s > -0.05) & (t > -0.05) & (s + t < 1.05)
        P[y[ok], x[ok]] = V[f[0]] + s[ok][:, None] * (V[f[1]] - V[f[0]]) + t[ok][:, None] * (V[f[2]] - V[f[0]])
    return P


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def box(P, x, y, z, soft=0.4):
    """1 inside the box (|x| for x), soft edges"""
    m = np.ones(P.shape[:2])
    for v, (lo, hi) in ((np.abs(P[..., 0]), x), (P[..., 1], y), (P[..., 2], z)):
        m = m * step(v, lo - soft, lo + soft) * (1 - step(v, hi - soft, hi + soft))
    return np.nan_to_num(m)


def enlarge(m, n, w=None):
    return np.asarray(Image.fromarray(m.astype(np.float32)).resize((w or n, n), Image.BICUBIC))


BLACK = np.array([0.118, 0.104, 0.098])
# the middle line of Lucius' brows on his texture (2048 texels wide), from the nose outward, and half of their height there
BROWS = (((946, 611), (900, 601), (850, 590), (800, 591), (752, 601)), ((1108, 612), (1150, 603), (1200, 594), (1250, 598), (1304, 607)))
BROW_HALF = (21, 21, 17, 11, 2.5)


def thin_brows(im, strokes=750):
    """Lucius' brows black and thinner than painted: the old ones are lifted to the skin around them, then single hairs are
    drawn along their middle line, upright at the nose and lying outward at the tail"""
    x0, y0, x1, y1 = 640, 500, 1420, 680
    k, rng = 4, np.random.default_rng(7)
    c = im[y0:y1, x0:x1, :3]
    y, x = np.mgrid[y0:y1, x0:x1]
    old, ink, soft = np.zeros(c.shape[:2]), Image.new("L", ((x1 - x0) * k, (y1 - y0) * k)), np.zeros(c.shape[:2])
    pen = ImageDraw.Draw(ink)
    for line in np.array(BROWS, float):
        t = np.linspace(0, 1, 200)
        u = np.linspace(0, 1, len(line))
        cx, cy, half = (np.interp(t, u, v) for v in (line[:, 0], line[:, 1], BROW_HALF))
        cx, cy, half = (np.convolve(np.pad(v, 15, mode="reflect", reflect_type="odd"), np.ones(31) / 31, "valid") for v in (cx, cy, half))
        d = np.hypot(x[..., None] - cx, (y[..., None] - cy))
        old = np.maximum(old, 1 - step(d.min(-1), 24, 36))
        soft = np.maximum(soft, 1 - step((d / half).min(-1), 0.3, 1.3))
        out = np.sign(line[-1, 0] - line[0, 0])
        for q in rng.random(strokes):
            i = min(int(q * 200), 199)
            side = rng.uniform(-1, 1)
            px, py = cx[i], cy[i] + side * half[i] * 0.9
            slope = np.arctan2(cy[min(i + 8, 199)] - cy[max(i - 8, 0)], abs(cx[min(i + 8, 199)] - cx[max(i - 8, 0)]))
            lift = np.interp(q, (0, 0.15, 0.5, 1), (1.15, 0.75, 0.35, 0.1)) - 0.25 * side * (side < 0) * -1
            a, n = slope - lift + rng.normal(0, 0.17), rng.uniform(9, 17) * np.interp(q, (0, 0.2, 1), (0.8, 1, 0.75))
            s = np.linspace(-0.5, 0.5, 6)
            bend = 0.35 * s  # hairs curve toward the tail
            pts = [((px + out * n * v * np.cos(a + b) - x0) * k, (py + n * v * np.sin(a + b) - y0) * k) for v, b in zip(s, bend)]
            pen.line(pts, fill=int(rng.uniform(130, 255)), width=int(rng.integers(3, 6)))
    ink = np.asarray(ink.resize((x1 - x0, y1 - y0), Image.BOX)).astype(float) / 255
    w = np.clip(1 - old, 1e-3, 1) * (y < 632)
    a = np.maximum(blur(w, 16), 1e-4)
    around = np.stack([blur(c[..., i] * w, 16) / a for i in range(3)], -1)
    fine = c.mean(-1) - blur(c.mean(-1), 4)
    old = (old * (1 - step(y, 622, 640)))[..., None]
    new = c * (1 - 0.55 * old) + np.clip(around + 0.5 * fine[..., None], 0, 1) * 0.55 * old
    m = np.clip(0.5 * soft + 0.7 * ink * (0.35 + 0.65 * soft), 0, 0.9)[..., None]
    out = im.copy()
    out[y0:y1, x0:x1, :3] = new * (1 - m) + BLACK * 0.9 * m
    return out


def lucius_masks(P, beard):
    """(scalp, brows, stubble, under the beard) in texels of P; beard: points of the visible beard and of the hair's edge on his head"""
    ear = box(P, (4.55, 9), (-1.9, 2.3), (4.6, 9.3), 0.2)
    scalp = np.maximum(box(P, (-9, 9), (-9, 9), (11.2, 20), 0.7), box(P, (-9, 9), (-9, 4.6), (2.8, 20), 0.5)) * (1 - ear)
    lips = box(P, (-9, 1.75), (6.4, 9), (1.75, 3.45), 0.2)
    nose = box(P, (-9, 1.4), (7.2, 12), (3.9, 7), 0.2)
    stubble = box(P, (-9, 9), (1.0, 12), (-1.9, 7.2), 0.5) * (1 - ear) * (1 - lips) * (1 - nose)
    brows = box(P, (0.4, 4.7), (4.6, 12), (8.1, 8.95), 0.15)
    under = np.zeros(P.shape[:2])
    ok = ~np.isnan(P[..., 0])
    q = P[ok]
    d = np.full(len(q), 9.0)
    beard = np.unique((beard / 0.15).round(), axis=0) * 0.15
    near = np.flatnonzero(((q > beard.min(0) - 0.7) & (q < beard.max(0) + 0.7)).all(1))
    for i in range(0, len(near), 1000):
        d[near[i:i + 1000]] = np.sqrt(((q[near[i:i + 1000], None] - beard[None]) ** 2).sum(-1).min(1))
    under[ok] = (1 - step(d, 0.15, 0.6)) * step(q[:, 2], -2.2, -0.6)  # the throat behind a hanging beard is skin
    ear = box(P, (4.55, 9), (-1.9, 1.7), (4.6, 9.3), 0.2)  # the skin between the ear and the beard goes with the beard
    nape = box(P - np.array([0, 0, 1.0]) * step(np.abs(P[..., :1]), 1.8, 3.4), (-9, 9), (-9, -1.0), (2.95, 20), 0.28)  # higher at the sides
    return scalp, brows, stubble, np.maximum(under * (1 - lips) * (1 - nose), nape) * (1 - ear)


def clean_skin(im, P, masks):
    """Lucius' stained skin evened out: the wide colour around each texel goes half of the way to the forehead's, on the
    cheeks nearly all of it, with the dark stubble above the beard"""
    n, w = im.shape[:2]
    big = lambda m: np.clip(enlarge(np.nan_to_num(m), n, w), 0, 1)
    scalp, brows, stubble, under = masks
    c = im[..., :3]
    eyes = big(box(P, (0.6, 3.9), (4, 12), (6.9, 8.7), 0.3))
    lips = big(box(P, (-9, 1.9), (6, 12), (1.6, 3.6), 0.2))
    nose = big(box(P, (-9, 1.6), (7, 12), (3.6, 5.2), 0.3))
    skin = np.clip((1 - scalp) * (1 - brows) * (1 - under) * (1 - eyes) * (1 - lips) * (1 - nose), 1e-4, 1) * big(1.0 * ~np.isnan(P[..., 0]))
    a = np.maximum(blur(skin, 26), 1e-5)
    wide = np.stack([blur(c[..., i] * skin, 26) / a for i in range(3)], -1)
    goal = np.median(c[big(box(P, (-9, 2.2), (6, 12), (10.4, 11.6), 0.1)) > 0.5], 0)
    front = big(box(P, (-9, 9), (3.2, 12), (3.0, 12.0), 0.8))
    cheek = big(box(P, (1.9, 9), (3.0, 12), (3.0, 7.0), 0.6))
    k = (np.maximum(0.5 * front, 0.9 * cheek) * np.minimum(skin * 1.0, 1))[..., None]
    even = c * np.clip(goal / np.maximum(wide, 0.05), 0.6, 2.2)
    grain = np.clip(even.mean(-1) / goal.mean(), 0, 1)[..., None]  # single dark hairs on the cheek are lifted too
    lifted = even * (1 + (np.maximum(grain, 0.86) / np.maximum(grain, 0.2) - 1) * cheek[..., None] * 0.85)
    out = im.copy()
    out[..., :3] = c * (1 - k) + np.clip(lifted, 0, 1) * k
    return out


def black_paint(im, masks):
    """the hair painted on Lucius' face brought to black, and the skin under the beard with it; the brows are thin_brows' work"""
    lum = im[..., :3].mean(-1)
    soft = blur(lum, 5)
    out = im.copy()
    for m, (dark, light, most, by) in zip((masks[0], *masks[2:]), ((0.30, 0.42, 1, soft), (0.24, 0.42, 0.75, (lum + soft) / 2), (9, 10, 0.8, lum))):
        w = (most * m * (1 - step(by, dark, light)))[..., None]
        new = BLACK * (0.95 + 1.1 * (lum - soft) / np.maximum(soft, 0.05))[..., None]
        out[..., :3] = out[..., :3] * (1 - w) + np.clip(new, 0, 1) * w
    return out


def mags_face(im, P, skin_tone, hair_colour):
    """Mags' face in another skin tone and for light hair. Her texture has dark shadows painted on the forehead, the ears
    and the sides of the neck: there the tone is set from the blurred colour around each texel, in the middle of the face
    mostly by one gain, so that its shape stays. Her painted hair and brows follow the hair's colour."""
    n, w = im.shape[:2]
    big = lambda m: np.clip(enlarge(np.nan_to_num(m), n, w), 0, 1)
    c = im[..., :3]
    lum = c.mean(-1)
    red = blur(c[..., 0] - c[..., 2], 3)
    dark = 1 - step(red, 0.045, 0.10)
    region = big(np.maximum(box(P, (-9, 9), (-9, 9), (10.6, 20), 0.5), box(P, (-9, 9), (-9, 5.6), (-0.5, 20), 0.5)))
    ear = big(box(P, (4.75, 9), (-1.2, 2.6), (3.2, 7.7), 0.2))
    scalp = dark * region * (1 - ear)
    feature = big(np.maximum(np.maximum(box(P, (0.6, 4.6), (4, 12), (6.2, 9.9), 0.3), box(P, (-9, 2.1), (6, 12), (1.4, 3.4), 0.3)), box(P, (-9, 1.3), (7, 12), (3.6, 4.6), 0.2)))
    skin = np.clip((1 - scalp) * (1 - feature) * step(red, 0.03, 0.06), 1e-4, 1) * big(1.0 * ~np.isnan(P[..., 0]))
    k = 4  # the wide blur on a smaller picture
    s = np.stack([np.asarray(Image.fromarray((c[..., i] * skin).astype(np.float32)).resize((w // k, n // k), Image.BOX)) for i in range(3)], -1)
    a = np.asarray(Image.fromarray(skin.astype(np.float32)).resize((w // k, n // k), Image.BOX))
    a = np.maximum(blur(a, 9), 1e-5)
    s = np.stack([enlarge(blur(s[..., i], 9) / a, n, w) for i in range(3)], -1)
    tone = np.asarray(skin_tone)
    mid = np.median(im[big(box(P, (-9, 3.6), (5, 12), (-0.8, 6.0), 0.1)) > 0.5][:, :3], 0)
    face = big(box(P, (-9, 3.9), (4.6, 12), (-1.0, 9.6), 1.1))[..., None]
    local = np.where((a.max() > 0) & (s > 0.02), tone / np.maximum(s, 0.02), tone / mid)
    local = np.minimum(local, 2.0 * local.min(-1, keepdims=True))  # no colour of its own from nearly black texels
    gain = np.exp(np.log(tone / mid) * 0.6 * face + np.log(np.clip(local, 0.3, 6)) * (1 - 0.6 * face))
    out = im.copy()
    out[..., :3] = np.clip(c * gain, 0, 1)
    brow = (big(box(P, (0.3, 5.0), (4, 12), (8.0, 10.2), 0.25)) * (1 - step(lum / np.maximum(s.mean(-1), 0.05), 0.45, 0.85)))[..., None]
    hc = np.asarray(hair_colour)
    out[..., :3] = out[..., :3] * (1 - 0.8 * brow) + hc * 0.62 * 0.8 * brow
    soft = blur(lum, 6)
    paint = np.clip(hc * (0.72 + 0.9 * (lum - soft) / np.maximum(soft, 0.04))[..., None], 0, 1)
    out[..., :3] = out[..., :3] * (1 - scalp[..., None]) + paint * scalp[..., None]
    return out


# ---------------------------------------------------------------- the fits

NT, NP_ = 60, 120


def radial(V, F, C):
    th, ph = (np.arange(NT) + 0.5) / NT * np.pi, np.arange(NP_) / NP_ * 2 * np.pi
    D = np.stack([np.outer(np.sin(th), np.cos(ph)), np.outer(np.sin(th), np.sin(ph)), np.outer(np.cos(th), np.ones(NP_))], -1)
    return hair.reach(D.reshape(-1, 3), C, V, F, True).reshape(NT, NP_)


def clearance(R, P, C):
    """distance of the points above the skin whose radii from C are R"""
    d = P - C
    r = np.linalg.norm(d, axis=1)
    a = np.clip(np.arccos(np.clip(d[:, 2] / r, -1, 1)) / np.pi * NT - 0.5, 0, NT - 1)
    b = np.arctan2(d[:, 1], d[:, 0]) % (2 * np.pi) / (2 * np.pi) * NP_
    Q = np.concatenate([R, R[:, :1]], 1)
    i, j = np.clip(a.astype(int), 0, NT - 2), np.clip(b.astype(int), 0, NP_ - 1)
    u, v = a - i, b - j
    return r - ((Q[i, j] * (1 - v) + Q[i, j + 1] * v) * (1 - u) + (Q[i + 1, j] * (1 - v) + Q[i + 1, j + 1] * v) * u)


def fit(P, own, new, C, w, start):
    """(scale, offset) that keeps the clearance of P; soft L1, damped Gauss-Newton. own, new: radial() of the skins"""
    base = clearance(own, P, C)

    def f(q):
        e = clearance(new, P * q[:3] + np.array([0, q[3], q[4]]), C) - base
        return np.nan_to_num(np.where(e < 0, 2 * e, e) * w)

    def cost(r):
        return (np.sqrt(1 + (r / 0.3) ** 2) - 1).sum()
    x, lam = np.array(start, float), 1e-3
    r = f(x)
    for _ in range(60):
        J = np.stack([(f(x + k) - r) / 1e-3 for k in np.eye(5) * 1e-3], 1)
        k = 1 / np.sqrt(1 + (r / 0.3) ** 2)
        A = J.T @ (J * k[:, None])
        s = np.linalg.solve(A + lam * np.diag(np.diag(A)), -J.T @ (r * k))
        n = f(x + s)
        if cost(n) < cost(r):
            done = cost(r) - cost(n) < 1e-6 * cost(r)
            x, r, lam = x + s, n, lam / 3
            if done:
                break
        else:
            lam *= 5
    e = clearance(new, P * x[:3] + np.array([0, x[3], x[4]]), C) - base
    return x, np.nanpercentile(e, [1, 5, 50, 95, 99])


def skin(load, path):
    m = hair.geom(load(path, "meshes"), "", 0.0)[0]
    t = components(m[1], m[6])
    ids, n = np.unique(t, return_counts=True)
    return m[1], m[6][t == ids[n.argmax()]]


def register(P, V, F, turns=25):
    """(scale, offset) that brings the points P onto the mesh: closest points, scale per axis, no movement to the side"""
    s, o = np.ones(3), np.zeros(3)
    for _ in range(turns):
        Q, _ = on_surface(P * s + o, V, F)
        d = np.linalg.norm(Q - (P * s + o), axis=1)
        w = 1 / (1 + (d / 0.25) ** 2)
        s[0], o[0] = (w * P[:, 0] * Q[:, 0]).sum() / (w * P[:, 0] ** 2).sum(), 0
        for k in (1, 2):
            A = np.stack([P[:, k], np.ones(len(P))], 1)
            s[k], o[k] = np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (Q[:, k] * w))
    return s, o, np.percentile(d, [50, 95])


def main():
    from concurrent.futures import ThreadPoolExecutor
    import gamedata as gd
    files = gd.Files()

    def load(rel, root):
        return files.find(rel, root)[0]
    bp = beard_mesh(load)[0][0]
    cb = np.array([0, 2.5, 3.0])
    S = {p: skin(load, p) for p in (LUCIUS, ARCADE, MOTOR)}
    pulled = head_copy(load, LUCIUS, *LUCIUS_COPY)[3:]
    A = S[ARCADE][0]
    near = A[(A[:, 2] > 2.5) & (A[:, 2] < 12) & ((np.abs(A[:, 0]) > 3) | (A[:, 2] > 8.5) | (A[:, 1] < -3))]  # ears, temples, forehead, nape
    with ThreadPoolExecutor(4) as ex:
        reg = [ex.submit(register, near[::2], *h) for h in (S[LUCIUS], pulled)]
        r = list(ex.map(lambda a: radial(*a, cb), (S[MOTOR], S[LUCIUS])))
    for name, g in zip(("his own", "the pulled in"), reg):
        s, o, e = g.result()
        print("Arcade's hair on", name, "skull: scale", s.round(3), "offset", o.round(3), "distance of the skins after it, 50 and 95 %:", e.round(2))
    x, e = fit(bp, r[0], r[1], cb, np.ones(len(bp)), (1, 1, 1, 0, 0))
    print("beard scale", x[:3].round(3), "offset y, z", x[3:].round(3), "change of the distance to the skin, percentiles 1 5 50 95 99:", e.round(2))


if __name__ == "__main__":
    main()
