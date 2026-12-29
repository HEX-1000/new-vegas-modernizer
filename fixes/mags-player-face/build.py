r"""Build the mod "[NoDelete] MU Mags Player Face": Mags' Dragbody head as a playable race for the player.

    python fixes/mags-player-face/build.py --mo2 <instance dir> --profile <name> [--install]

One RACE record: the winning Caucasian record (CharacterKitRemake-Hair.esp), with the female head model and texture
of Dragbody's race 000CustomMags. Eyes, lashes, teeth, body and the male side stay Caucasian's. The hair list gets
Dragbody's hairs made by hair.py (Mags' own hair is a part of her helmet and has no top). FGGS/FGGA/FGTS of the female side are zeros, 200/120/200 bytes.
The face texture is Dragbody's with the colour endpoints multiplied so that the neck has the body texture's colour.
Personal use only: the texture is derived from Dragbody's file, do not publish.
--install puts the mod first in modlist.txt and the plugin last in plugins.txt and loadorder.txt (MO2 closed), after a
backup of the three files.
"""
import argparse, datetime, shutil, struct, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import esp_records as E  # noqa: E402
import nif_skin  # noqa: E402
import hair  # noqa: E402

MOD = "[NoDelete] MU Mags Player Face"
ESP = "MU Mags Player Face.esp"
SRC = "CharacterKitRemake-Hair.esp"
GAIN = (0.91, 1.08, 0.99)  # body chest / Mags' neck, medians, 2026-12-27
HEAD = rb"dragbody_nv\GamingUndergroundNetwork\NCR_Overhaul\RACES\Mags\Head.nif"
FACE = rb"MU\MagsPlayer\Face.dds"

ap = argparse.ArgumentParser()
ap.add_argument("--mo2", type=Path, required=True)
ap.add_argument("--profile", required=True)
ap.add_argument("--install", action="store_true")
a = ap.parse_args()
prof = a.mo2 / "profiles" / a.profile
out = a.mo2 / "mods" / MOD


def sub(t, v):
    return t + struct.pack("<H", len(v)) + v


mods = E.mod_order(a.mo2, a.profile)
src = Path(E.find_plugin(a.mo2, mods, SRC)).read_bytes()
masters = E.header(src)
race = next(b for t, fl, fid, b in E.records(src) if t == b"RACE" and E.edid(b) == "Caucasian")
P = nif_skin.Profile(a.mo2, a.profile)


def load(rel, root):
    # bytes of meshes/ or textures/ rel: the highest loose file, else the last archive
    for m in P.mods:
        if m != MOD and (f := a.mo2 / "mods" / m / root / rel.replace("\\", "/")).is_file():
            return f.read_bytes()
    key = root + "\\" + rel.lower()
    return next(x.read(key) for x in reversed(P.bsas()) if key in x.files)


allm = [m.encode("cp1252") for m in masters] + [SRC.encode()]
OWN = len(allm) << 24
hairs = hair.build(load, out, HEAD.decode())  # local ids 0x801, 0x802, ... in this order
body, sec, fem, idx = b"", None, False, None
seen = []
for t, v in E.subrecords(race):
    if t in (b"NAM0", b"NAM1"):
        sec = t
    elif t == b"HNAM":
        sec = "tail"
        v += b"".join(struct.pack("<I", OWN | 0x801 + i) for i in range(len(hairs)))
    elif t == b"MNAM":
        fem = False
    elif t == b"FNAM":
        fem = True
    elif t == b"INDX":
        idx = struct.unpack("<I", v)[0]
    head = sec == b"NAM0" and fem and idx == 0
    if t == b"EDID":
        v = b"MUMagsPlayerRace\0"
    elif t == b"FULL":
        v = b"Mags\0"
    elif head and t == b"MODL":
        v = HEAD + b"\0"
    elif head and t == b"ICON":
        v = FACE + b"\0"
    elif head and t in (b"MODT", b"MODB", b"MODD", b"MODS"):
        continue
    elif sec == "tail" and fem and t in (b"FGGS", b"FGGA", b"FGTS"):
        v = bytes(len(v))
        seen.append((t, len(v)))
    body += sub(t, v)
assert seen == [(b"FGGS", 200), (b"FGGA", 120), (b"FGTS", 200)], seen
fid = OWN | 0x800
rec = b"RACE" + struct.pack("<IIIIHH", len(body), 0, fid, 0, 15, 0) + body
hrec = b""
for i, (key, name, mdl, ico) in enumerate(hairs):  # DATA 3: playable, not for men, as in the source plugin
    x = sub(b"EDID", b"MUMagsHair%s\0" % key.encode()) + sub(b"FULL", b"Dragbody %s\0" % name.encode()) + sub(b"MODL", mdl.encode() + b"\0") + sub(b"ICON", ico.encode() + b"\0") + sub(b"DATA", b"\3")
    hrec += b"HAIR" + struct.pack("<IIIIHH", len(x), 0, OWN | 0x801 + i, 0, 15, 0) + x
hdpt = sub(b"EDID", b"MUMagsHairLow\0") + sub(b"FULL", b"Dragbody Mags hair\0") + sub(b"MODL", b"MU\\MagsPlayer\\HairMagsLow.nif\0") + sub(b"DATA", b"\1")
PART = 0x801 + len(hairs)
hdpt = b"HDPT" + struct.pack("<IIIIHH", len(hdpt), 0, OWN | PART, 0, 15, 0) + hdpt
grp = b"".join(b"GRUP" + struct.pack("<I4sIII", 24 + len(r), t, 0, 0, 0) + r for t, r in ((b"HAIR", hrec), (b"HDPT", hdpt), (b"RACE", rec)))
h = sub(b"HEDR", struct.pack("<fII", 1.34, 5 + len(hairs), PART + 1)) + sub(b"CNAM", b"Arca\0")
for m in allm:
    h += sub(b"MAST", m + b"\0") + sub(b"DATA", bytes(8))
esp = b"TES4" + struct.pack("<IIIIHH", len(h), 0, 0, 0, 15, 0) + h + grp

# texture: DXT5, the colour half of each 16-byte block starts at byte 8; the block is always in four-colour mode
tdir = a.mo2 / "mods" / "[NoDelete] MU Dragbody - NCR" / "textures/dragbody_fnv/races/ncr/mags"
d = (tdir / "Face.dds").read_bytes()
assert d[84:88] == b"DXT5"
b = np.frombuffer(d, np.uint8, offset=128).reshape(-1, 16).copy()
c = b[:, 8:12].copy().view("<u2").astype(np.int32)
r, g, bl = (c >> 11) & 31, (c >> 5) & 63, c & 31
r, g, bl = (np.clip(np.rint(x * k), 0, m).astype(np.int32) for x, k, m in ((r, GAIN[0], 31), (g, GAIN[1], 63), (bl, GAIN[2], 31)))
b[:, 8:12] = ((r << 11) | (g << 5) | bl).astype("<u2").view(np.uint8)
face = d[:128] + b.tobytes()

# preset for the race menu: version, size, 130 zero coefficients, female, hair length, colour, race, hair, eyes, no parts
ref = lambda i, p: struct.pack("<I", i) + p.encode() + b"\0"
pre = bytes(520) + struct.pack("<If", 1, 0.23) + bytes((56, 52, 50, 0)) + ref(0x800, ESP) + ref(PART - 1, ESP) + ref(0x4253, "FalloutNV.esm") + b"\1" + ref(PART, ESP)

(out / "textures/MU/MagsPlayer").mkdir(parents=True, exist_ok=True)
(out / "RaceMenuPresets").mkdir(exist_ok=True)
(out / ESP).write_bytes(esp)
(out / "textures/MU/MagsPlayer/Face.dds").write_bytes(face)
shutil.copy2(tdir / "Face_n.dds", out / "textures/MU/MagsPlayer/Face_n.dds")
(out / "RaceMenuPresets/mags.preset").write_bytes(struct.pack("<2I", 1, len(pre)) + pre)
(out / "meta.ini").write_text("[General]\nmodid=0\nversion=1.0\n", encoding="utf-8")
print("built", out, len(esp), "bytes; masters", masters + [SRC], f"race {fid:08X}")

if a.install:
    bk = a.mo2.parent / "_backup" / ("%s-before-mags-face" % datetime.date.today().strftime("%Y%m%d"))
    bk.mkdir(exist_ok=True)
    for n in ("modlist.txt", "plugins.txt", "loadorder.txt"):
        if not (bk / n).exists():
            shutil.copy2(prof / n, bk / n)
        raw = (prof / n).read_bytes()
        line = (("+" + MOD) if n == "modlist.txt" else ESP).encode()
        if line in raw.splitlines():
            continue
        if n == "modlist.txt":
            first, rest = raw.split(b"\n", 1)
            assert first.startswith(b"#")
            raw = first + b"\n" + line + b"\r\n" + rest
        else:
            raw = raw + (b"" if raw.endswith(b"\n") else b"\r\n") + line + b"\r\n"
        (prof / n).write_bytes(raw)
        print("installed in", n)
    print("backup", bk)
