r"""Add the race "Courier" with the two picked characters to the mod "[NoDelete] MU Mags Player Face".

    python fixes/player-faces/build.py [--stage <dir>]      build into the stage folder
    python fixes/player-faces/build.py --install            copy the stage into the mod, after a backup

Plan and picks: docs/player-presets-camera-health.md, Part 1. The records 0x800 to 0x806 of the plugin (the Mags race and
its hairs, fixes/mags-player-face) are copied byte for byte. New: 0x810 race, 0x811 the man's hair (the part a hat hides),
0x812 its low part and 0x813 the beard as head parts, 0x814 dark blue and 0x817 green eyes, 0x815 and 0x816 the woman's hair
(Mags' hair, two parts likewise). The man is Lucius with Arcade's hair and Motor-Runner's beard. The woman is Mags in Jeannie May
Crawford's skin tone: her face, and copies of the body's and the hands' textures that the race's female side uses. The race is
a copy of 0x800 with other head models, textures, eye models and lashes, zero face values on both sides and the man's height 1.05.
Personal use only: models and textures are derived from Dragbody's files, do not publish or commit the stage.
"""
import argparse
import datetime
import hashlib
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gamedata as gd  # noqa: E402
import parts as pt  # noqa: E402
import hair  # noqa: E402
from gamedata import er  # noqa: E402

MOD, ESP = "[NoDelete] MU Mags Player Face", "MU Mags Player Face.esp"
STAGE = Path(__file__).resolve().parents[2] / "reference/wildcard/player-faces/stage"
RACE, HAIR, LOW, BEARD, EYES, HAIR_F, LOW_F, EYES_F = 0x810, 0x811, 0x812, 0x813, 0x814, 0x815, 0x816, 0x817
DIR = "MU\\Courier\\"
SKIN_F = (206.0, 160.0, 136.0)  # Jeannie May's neck and cheeks, medians
ARCADE_TEX = "dragbody_fnv\\MinorFactionOverhaul\\FoA\\Races\\Arcade\\Arcade"
MAN_HAIR, WOMAN_HAIR = (34, 30, 29), (186, 147, 100)  # preset hair colours
FACES = {"M": "dragbody_fnv\\LWR2\\Races\\Lucius\\Final\\LuciusRace.dds", "F": "dragbody_fnv\\races\\NCR\\Mags\\Face.dds"}
BODY = {0: "UpperBodyFemale", 1: "HandFemale", 2: "HandFemale"}  # the race's female body parts and their textures in Characters\\Female
NECK = {"M": (155.0, 120.5, 97.0), "F": (148.0, 113.0, 90.0)}  # the body texture at the neck, medians, 2026-12-28


def sub(t, v):
    return t + struct.pack("<H", len(v)) + v


def z(s):
    return s.encode("cp1252") + b"\0"


def record(t, fid, body):
    return t + struct.pack("<IIIIHH", len(body), 0, fid, 0, 15, 0) + body


def groups(data):
    """{type: bytes of the records} of a plugin, in order"""
    out, o = {}, 24 + struct.unpack_from("<I", data, 4)[0]
    while o < len(data):
        n = struct.unpack_from("<I", data, o + 4)[0]
        assert data[o:o + 4] == b"GRUP"
        out[data[o + 8:o + 12]] = data[o + 24:o + n]
        o += n
    return out


def split(raw):
    """{local id: whole record} of a group's bytes"""
    out, o = {}, 0
    while o < len(raw):
        n = 24 + struct.unpack_from("<I", raw, o + 4)[0]
        out[struct.unpack_from("<I", raw, o + 12)[0] & 0xFFFFFF] = raw[o:o + n]
        o += n
    return out


def plugin(old):
    """the plugin with the new records after the old ones"""
    g = groups(old)
    own = len(er.header(old)) << 24
    had = {k: v for t in (b"HAIR", b"HDPT", b"RACE") for k, v in split(g[t]).items() if k < 0x810}
    assert sorted(had) == list(range(0x800, 0x807)), had.keys()
    body, sec, fem, idx = b"", None, False, None
    swapped = 0
    head = {(False, 0): (DIR + "HeadM.nif", DIR + "FaceM.dds"), (True, 0): (DIR + "HeadF.nif", DIR + "FaceF.dds"),
            (False, 6): (DIR + "EyeLeftM.nif", None), (False, 7): (DIR + "EyeRightM.nif", None), (False, 4): (DIR + "LashM.nif", None),
            (True, 6): (DIR + "EyeLeftF.nif", None), (True, 7): (DIR + "EyeRightF.nif", None), (True, 4): (DIR + "LashF.nif", None)}
    for t, v in er.subrecords(had[0x800][24:]):
        if t in (b"NAM0", b"NAM1"):
            sec = t
        elif t in (b"HNAM", b"ENAM"):
            sec = "tail"
            v += struct.pack("<2I", own | HAIR, own | HAIR_F) if t == b"HNAM" else struct.pack("<2I", own | EYES, own | EYES_F)
        elif t in (b"MNAM", b"FNAM"):
            fem = t == b"FNAM"
        elif t == b"INDX":
            idx = struct.unpack("<I", v)[0]
        elif t == b"DATA":
            v = v[:16] + struct.pack("<2f", 1.05, 1.0) + v[24:]
        new = head.get((fem, idx)) if sec == b"NAM0" else None
        if sec == b"NAM1" and fem and t == b"ICON" and idx in BODY:
            assert v.lower().endswith(z(BODY[idx].lower() + ".dds")), v
            v, swapped = z(DIR + BODY[idx] + ".dds"), swapped + 1
        if t == b"EDID":
            v = b"MUCourierRace\0"
        elif t == b"FULL":
            v = b"Courier\0"
        elif new and t == b"MODL":
            v = z(new[0])
        elif new and t == b"ICON" and new[1]:
            v = z(new[1])
        elif new and t in (b"MODT", b"MODB", b"MODD", b"MODS"):
            continue
        elif sec == "tail" and t in (b"FGGS", b"FGGA", b"FGTS"):
            v = bytes(len(v))
        body += sub(t, v)
    assert swapped == 3
    new = {
        b"HAIR": record(b"HAIR", own | HAIR, sub(b"EDID", z("MUArcadeHairTop")) + sub(b"FULL", z("Dragbody Arcade, for hats")) + sub(b"MODL", z(DIR + "HairArcadeTop.nif"))
                        + sub(b"ICON", z(DIR + "HairArcade_d.dds")) + sub(b"DATA", b"\5"))  # playable, not for women
                 + record(b"HAIR", own | HAIR_F, sub(b"EDID", z("MUDakotaHairTop")) + sub(b"FULL", z("Dragbody Mags, light, for hats")) + sub(b"MODL", z(DIR + "HairDakotaTop.nif"))
                          + sub(b"ICON", z(DIR + "HairDakota_d.dds")) + sub(b"DATA", b"\3")),  # playable, not for men
        b"HDPT": b"".join(record(b"HDPT", own | i, sub(b"EDID", z(e)) + sub(b"FULL", z(n)) + sub(b"MODL", z(DIR + m)) + sub(b"DATA", b"\1"))
                          for i, e, n, m in ((LOW, "MUArcadeHairLow", "Dragbody Arcade hair", "HairArcadeLow.nif"), (BEARD, "MUMotorRunnerBeard", "Dragbody Motor-Runner beard", "Beard.nif"),
                                               (LOW_F, "MUDakotaHairLow", "Dragbody Mags hair, light", "HairDakotaLow.nif"))),
        b"EYES": b"".join(record(b"EYES", own | i, sub(b"EDID", z("MUEye" + n.replace(" ", ""))) + sub(b"FULL", z(n)) + sub(b"ICON", z(DIR + "Eye%s.dds" % n.replace(" ", ""))) + sub(b"DATA", b"\1"))
                          for i, n in ((EYES, "Dark Blue"), (EYES_F, "Bright Green"))),
        b"RACE": record(b"RACE", own | RACE, body)}
    out, n = b"", 0
    for t in (b"HAIR", b"EYES", b"HDPT", b"RACE"):
        r = b"".join(v for k, v in had.items() if v[:4] == t) + new[t]
        n += 1 + len(split(r))
        out += b"GRUP" + struct.pack("<I4sIII", 24 + len(r), t, 0, 0, 0) + r
    h = b"".join(sub(t, struct.pack("<fII", 1.34, n, EYES_F + 1) if t == b"HEDR" else v) for t, v in er.subrecords(old[24:24 + struct.unpack_from("<I", old, 4)[0]]))
    esp = b"TES4" + struct.pack("<I", len(h)) + old[8:24] + h + out
    now = {k: v for r in groups(esp).values() for k, v in split(r).items()}
    assert all(now[k] == v for k, v in had.items())
    print("records 0x800 to 0x806 unchanged, sha1", hashlib.sha1(b"".join(had[k] for k in sorted(had))).hexdigest()[:12], "| new", ["%03X" % k for k in now if k >= 0x810])
    return esp


def preset(woman, colour, race, hair_id, eyes, heads):
    """as Character Preset Menu writes them: 130 zero face values, sex, hair length, colour, race, hair, eyes, head parts"""
    def ref(i, p=ESP):
        return struct.pack("<I", i) + z(p)
    b = bytes(520) + struct.pack("<If", woman, 0.23) + bytes((*colour, 0)) + ref(race) + ref(hair_id) + eyes(ref) + bytes((len(heads),)) + b"".join(map(ref, heads))
    return struct.pack("<2I", 1, len(b)) + b


def face(load, sex, beard):
    """the face texture: the neck in the body's colour, painted hair in the colour of the hair"""
    im = hair.image(load(FACES[sex], "textures")).copy()
    m = hair.geom(load(pt.LUCIUS if sex == "M" else pt.MAGS, "meshes"), "", 0.0)[0]
    V, UV, F = m[1], m[5], m[6]
    n, w = im.shape[:2]
    at = np.floor(UV[V[:, 2] < -2.4] % 1 * [w, n]).astype(int)
    P = pt.places(V, UV, F, 512)
    want = NECK["M"] if sex == "M" else SKIN_F
    if sex == "M":
        # his face has the body's tone already (forehead 156/117/93), only the neck is darker: the gain fades out under the beard
        gain = np.array(want) / 255 / np.median(im[at[:, 1], at[:, 0], :3], 0)
        down = np.where(np.isnan(P[..., 2]), (np.arange(512) > 300)[:, None], 1 - pt.step(np.nan_to_num(P[..., 2]), -2.4, 3.0))
        im[..., :3] *= 1 + (gain - 1) * np.clip(pt.enlarge(down, n, w), 0, 1)[..., None]
        masks = [np.clip(pt.enlarge(m, n, w), 0, 1) for m in pt.lucius_masks(P, beard)]
        im = pt.thin_brows(pt.black_paint(pt.clean_skin(im, P, masks), masks))
    else:
        im = pt.mags_face(im, P, np.array(SKIN_F) / 255, np.array(WOMAN_HAIR) / 255 * 2 * pt.LEVEL)
        down = np.where(np.isnan(P[..., 2]), 0, 1 - pt.step(np.nan_to_num(P[..., 2]), -2.6, 0.5))
        gain = np.array(want) / 255 / np.median(im[at[:, 1], at[:, 0], :3], 0)
        im[..., :3] *= 1 + (gain - 1) * np.clip(pt.enlarge(down, n, w), 0, 1)[..., None]
    im = np.clip(im, 0, 1)
    got = np.median(im[at[:, 1], at[:, 0], :3], 0) * 255
    print("face", sex, "gain at the neck", gain.round(3), "neck", got.round(1), "goal", want)
    assert np.abs(got - want).max() < 3
    return hair.dds(im, 1, False)


def body_skin(load, tex):
    """the body's and the hands' textures in the woman's tone: a power per channel takes the body's neck to it and clips nothing"""
    power = np.log(np.array(SKIN_F) / 255) / np.log(np.array(NECK["F"]) / 255)
    print("body power", power.round(3))
    for name in sorted(set(BODY.values())):
        src = "Characters\\Female\\" + name
        im = hair.image(load(src + ".dds", "textures")).copy()
        im[..., :3] = im[..., :3] ** power
        (tex / (name + ".dds")).write_bytes(hair.dds(im, 1, False))
        for s in ("_n", "_sk"):
            (tex / (name + s + ".dds")).write_bytes(load(src + s + ".dds", "textures"))


def two_parts(mesh, name, low, top, texs, tmpl, beard):
    """the low part as a head part, the top as hair whose Hat shape is a dot"""
    dot = [A[top[5][0]] for A in top[:5]] + [np.array([[0, 1, 2]])]
    dot[0] = hair.MID + dot[0] * 0.001
    (mesh / (name + "Low.nif")).write_bytes(hair.part(beard, tmpl, low, texs))
    (mesh / (name + "Low.egm")).write_bytes(hair.egm(len(low[0])))
    (mesh / (name + "Low.tri")).write_bytes(hair.tri(low))
    (mesh / (name + "Top.nif")).write_bytes(hair.model(tmpl, top, dot, texs))
    (mesh / (name + "TopNoHat.egm")).write_bytes(hair.egm(len(top[0])))
    (mesh / (name + "TopHat.egm")).write_bytes(hair.egm(3))
    print(name, "low", len(low[0]), len(low[5]), "top", len(top[0]), len(top[5]))


def write_textures(tex, name, dif, nor):
    k = len(dif)
    for s, im in (("_d", np.concatenate(dif, 1)), ("_n", np.concatenate(nor, 1)), ("_d_hl", np.concatenate([x[::2, ::2] for x in dif], 1))):
        (tex / (name + s + ".dds")).write_bytes(hair.dds(im, k, s != "_n"))
    return ["textures\\" + DIR + name + s + ".dds" for s in ("_d", "_n", "_d_hl")]


def dakota_hair(load, mesh, tex, tmpl, beard):
    """hair.py's "Mags" (her own hair, Watkins' hair as the top, the lock roots under it) with brighter textures"""
    ms, dif, nor = [], [], []
    for j, (path, sc, thr) in enumerate((hair.MAGS, hair.WAT)):
        (g,) = hair.geom(load(path, "meshes"))
        ms.append([(g[1] - hair.MID) * sc + hair.MID, *g[2:5], g[5], g[6]])
        im = hair.image(load(g[7].lower().replace("textures\\", "", 1), "textures"))
        dif.append(pt.tile(pt.grey(im, thr), 1024, hair.PAD))
        nor.append(pt.tile(hair.image(load(g[8].lower().replace("textures\\", "", 1), "textures")), 1024, hair.PAD))
    h = hair.geom(load(pt.MAGS, "meshes"), "", 0.0)[0]
    ms[0][0] = hair.tuck(ms[0][0], (ms[1][0], ms[1][4], ms[1][5]), (h[1], h[6]), im[..., 3])
    for j, m in enumerate(ms):
        uv = (m[4] + hair.PAD) / (1 + 2 * hair.PAD)
        m[4] = np.stack([(uv[:, 0] + j) / 2, uv[:, 1]], 1)
    low, roots = hair.cut(ms[0], hair.RIM)
    two_parts(mesh, "HairDakota", low, hair.merge([roots, ms[1]]), write_textures(tex, "HairDakota", dif, nor), tmpl, beard)


def arcade_shell(load):
    """the hair is the painted top of Arcade's head: cut out by the texture's colour; (texture, (mesh, its edge))"""
    im = hair.image(load(ARCADE_TEX + ".dds", "textures")).copy()
    im[..., 3] = pt.hair_alpha(im)
    return im, pt.shell(load, im[..., 3])


def arcade_hair(load, mesh, tex, tmpl, beard, im, m):
    low, top = hair.cut(m, pt.RIM)
    nor = hair.image(load(ARCADE_TEX + "_n.dds", "textures"))
    two_parts(mesh, "HairArcade", low, top, write_textures(tex, "HairArcade", [pt.grey(im, 128)], [nor]), tmpl, beard)


def motor_beard(load, mesh, tex, tmpl, beard):
    m, tx, tn = pt.beard_mesh(load)
    m[0] = pt.move(m[0], pt.BEARD_FIT)
    assert m[4][:, 0].min() >= 0.5 and m[4][:, 0].max() <= 1 and 0 <= m[4][:, 1].min() and m[4][:, 1].max() <= 1, (m[4].min(0), m[4].max(0))
    pics = [hair.image(load(p.lower().replace("textures\\", "", 1), "textures")) for p in (tx, tn)]
    pics = [im[:, im.shape[1] // 2:] for im in pics]  # the cards' half of the head's texture
    m[4] = np.stack([m[4][:, 0] * 2 - 1, m[4][:, 1]], 1)
    texs = write_textures(tex, "Beard", [pt.grey(pics[0], 67)], [pics[1]])
    (mesh / "Beard.nif").write_bytes(hair.part(beard, tmpl, m, texs))
    (mesh / "Beard.egm").write_bytes(hair.egm(len(m[0])))
    (mesh / "Beard.tri").write_bytes(hair.tri(m))
    print("beard", len(m[0]), len(m[5]), pics[0].shape, m[0].min(0).round(2), m[0].max(0).round(2))


def eyes(load, mesh, tex):
    for sex, sfx, by, lash in (("M", "Human", pt.EYES_M, "Bale\\hair\\Male\\Adult\\Eyelashes\\eyelashesm"), ("F", "HumanFemale", pt.EYES_F, "Bale\\hair\\Female\\Adult\\eyelashes\\eyelashesf")):
        for src, dst in (("Characters\\Head\\EyeLeft" + sfx, "EyeLeft"), ("Characters\\Head\\EyeRight" + sfx, "EyeRight"), (lash, "Lash")):
            (mesh / (dst + sex + ".nif")).write_bytes(pt.shifted(load(src + ".nif", "meshes"), by))
            if (d := load(src + ".egm", "meshes")):
                (mesh / (dst + sex + ".egm")).write_bytes(d)
            if (d := load(src + ".tri", "meshes")):
                (mesh / (dst + sex + ".tri")).write_bytes(pt.shifted_tri(d, by))
    src = hair.image(load("Characters\\Eyes\\EyeBlue.dds", "textures"))
    n = src.shape[0]
    y, x = np.mgrid[:n, :n] / n
    w = (1 - pt.step(np.hypot(x - 0.503, y - 0.418), 0.17, 0.21))[..., None]  # the iris
    lum = src[..., :3].mean(-1, keepdims=True)
    for name, c in (("DarkBlue", (0.40, 0.64, 1.12)), ("BrightGreen", (0.86, 1.34, 0.66))):
        im = src.copy()
        im[..., :3] = src[..., :3] * (1 - w) + np.clip(lum * np.array(c), 0, 1) * w
        (tex / ("Eye%s.dds" % name)).write_bytes(hair.dds(im, 1, False))


def build(a):
    mod = a.mo2 / "mods" / MOD
    files = gd.Files(a.mo2, a.profile)

    def load(rel, root):
        return files.find(rel, root)[0]
    mesh, tex = a.stage / "meshes/MU/Courier", a.stage / "textures/MU/Courier"
    for p in (mesh, tex, a.stage / "RaceMenuPresets"):
        p.mkdir(parents=True, exist_ok=True)
    (a.stage / ESP).write_bytes(plugin((mod / ESP).read_bytes()))
    tmpl, beard = load(hair.TEMPLATE, "meshes"), load(hair.BEARD, "meshes")
    bp, tx, _ = pt.beard_mesh(load)
    bp[0] = pt.move(bp[0], pt.BEARD_FIT)
    bp = pt.visible(bp, hair.image(load(tx.lower().replace("textures\\", "", 1), "textures"))[..., 3], 67 / 255)
    top, (m, edge) = arcade_shell(load)
    man = pt.head_copy(load, pt.LUCIUS, *pt.LUCIUS_COPY, cover=(m, edge))
    pt.lay(m, edge, man[3:])
    v = pt.visible(m, top[..., 3], 0.5)  # what is near the edge gets dark skin under it
    E = m[0][edge]
    v = v[np.array([((E - q) ** 2).sum(1).min() for q in v]) < 0.8 ** 2]
    bp = np.concatenate([bp, v])
    if not a.only_faces:
        for x, data in (("M", man), ("F", pt.head_copy(load, pt.MAGS, *pt.MAGS_COPY))):
            for e, d in zip((".nif", ".tri", ".egm"), data):
                (mesh / ("Head%s%s" % (x, e))).write_bytes(d)
        motor_beard(load, mesh, tex, tmpl, beard)
        arcade_hair(load, mesh, tex, tmpl, beard, top, m)
        dakota_hair(load, mesh, tex, tmpl, beard)
        body_skin(load, tex)
    eyes(load, mesh, tex)
    for s in "MF":
        (tex / ("Face%s.dds" % s)).write_bytes(face(load, s, bp))
        (tex / ("Face%s_n.dds" % s)).write_bytes(load(FACES[s][:-4] + "_n.dds", "textures"))
    (a.stage / "RaceMenuPresets/Wyatt.preset").write_bytes(preset(0, MAN_HAIR, RACE, HAIR, lambda r: r(EYES), (LOW, BEARD)))
    (a.stage / "RaceMenuPresets/Dakota.preset").write_bytes(preset(1, WOMAN_HAIR, RACE, HAIR_F, lambda r: r(EYES_F), (LOW_F,)))
    print("stage", a.stage, sum(f.stat().st_size for f in a.stage.rglob("*") if f.is_file()) // 1024, "KB")


def install(a):
    mod = a.mo2 / "mods" / MOD
    bk = a.mo2.parent / "_backup" / ("%s-before-courier-race" % datetime.datetime.now().strftime("%Y%m%d-%H%M%S"))
    shutil.copytree(mod, bk / MOD)
    for f in sorted(p for p in a.stage.rglob("*") if p.is_file()):
        t = mod / f.relative_to(a.stage)
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, t)
        assert t.read_bytes() == f.read_bytes()
        print("installed", t.relative_to(mod))
    print("backup", bk)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", type=Path, default=gd.MO2)
    ap.add_argument("--profile", default=gd.PROFILE)
    ap.add_argument("--stage", type=Path, default=STAGE)
    ap.add_argument("--only-faces", action="store_true", help="plugin, face textures and presets only")
    ap.add_argument("--install", action="store_true", help="copy the stage as it is, build nothing")
    a = ap.parse_args()
    install(a) if a.install else build(a)
