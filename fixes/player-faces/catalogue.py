r"""Picture catalogue of every head Dragbody's NPC overhaul brings into the profile, to pick player faces from.

    python fixes/player-faces/catalogue.py [--mo2 <instance dir>] [--profile <name>] [--out <dir>]
                                           [--only F01,M07] [--workers 8] [--size 480] [--no-pictures]

Reads the instance only. Writes to --out (default reference/wildcard/player-faces, git-ignored but for faces.md):
    F01.png ...   one picture per head: front, 35 degrees, side; upper row as worn, lower row bare
    index.html    gallery
    women_01.png, men_01.png, other_01.png ...  contact sheets, 12 heads each
    faces.md      table with form IDs, paths and worn pieces, and the physique finding
Dragbody's work is in the pictures: personal use, not to be uploaded or committed.

One head is one (sex, head model, face texture). The IDs follow the alphabet of the NPC names inside each group:
F women, M men, X the rest (children, ghouls, heads that are a part of an outfit, race heads no NPC uses). They stay the same as
long as the plugins do; a run with --only keeps them.

"Bare": the head model as it is in the file, with eyes, lashes and teeth. A few NPC records also hold face values (FaceGen) that
bend the model; these are in the upper row only, since a player race would not have them.

"As worn": the NPC's own ARMO records and those its leveled lists give for certain. Where two pieces want the same
body slot, the one nobody can pick up (Dragbody's NPC version) goes first, then the one with something on the head. Hair of
the record (HNAM) is left out under a piece in the hair slot, drawn as its Hat shape under one in the hat slot, and left out
when the race's hair list does not hold it: Dragbody left the game's old hair on many records and gave the races a list
with an empty hair only, and their head models have their own hair.
"""
import argparse
import html
import io
import struct
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gamedata as gd  # noqa: E402
import headrender as hr  # noqa: E402

REPO = Path(__file__).resolve().parents[2]
VIEWS = (0, 35, 90)
# the same for the gallery, in the user's language
SEEN_CARD = {"000Atticus": "Gözler ve kafanın arkası bu profilde düz ten rengi: iki Dragbody modu aynı doku dosyasını taşıyor, yanlış olanı kazanıyor.",
             "000VulpesNipton": "Gözlüğün altında göz modeli yok."}
# findings from looking at the pictures, by the end of the head model's path and the race
SEEN = {
    (r"atticus\atticusface.nif", "000Atticus"): "eyes, ears and the back of the head are in the outfit model, on upperbodymalecobb.dds; the Powder Gangers mod replaces the "
        "Legion mod's version of that file, which holds the eye and the hair, with one that lacks them, so both come out skin-coloured in this profile",
    (r"vulpes\head.nif", "000VulpesNipton"): "no eyes in any of the files he uses: hidden behind the goggles",
    (r"trudy", ""): "the head model is open at the top, under the hair and headscarf",
}
HEAD_SLOTS = 0x1 | 0x2 | 0x200 | 0x400 | 0x800 | 0x1000 | 0x2000 | 0x4000  # head, hair, band, hat, glasses, nose, ear, mask
MODEL = {False: (b"MODL", b"MODS"), True: (b"MOD3", b"MO3S")}
CHILD_RACES = {"000Kids", "000Kid1", "000Kid2"}


# ---------------------------------------------------------------- records

def u32(v, at=0):
    return struct.unpack_from("<I", v, at)[0]


def female(npc):
    return bool(u32(npc.get(b"ACBS")) & 1)


def template_flags(npc):
    return struct.unpack_from("<H", npc.get(b"ACBS"), 22)[0]


def race_parts(race):
    """{(section, female, index): {"MODL": path, "ICON": path}} with section "head" or "body\""""
    out, sec, fem, idx = {}, None, None, None
    for t, v in race.fields:
        if t == b"NAM0":
            sec = "head"
        elif t == b"NAM1":
            sec = "body"
        elif t in (b"HNAM", b"ENAM"):
            sec = None
        elif t == b"MNAM":
            fem = False
        elif t == b"FNAM":
            fem = True
        elif t == b"INDX":
            idx = u32(v)
        elif sec and t in (b"MODL", b"ICON"):
            out.setdefault((sec, fem, idx), {})[t.decode()] = gd.er.text(v)
    return out


def traits_of(d, npc):
    """the NPC whose look this one shows, or None when a leveled list of NPCs decides it"""
    for _ in range(10):
        if npc is None or npc.type != b"NPC_":
            return None
        if not template_flags(npc) & 1 or not npc.get(b"TPLT"):
            return npc
        npc = d.rec(npc.ref(npc.get(b"TPLT")))
    return None


def inventory(d, npc):
    """[(ARMO record, True if from a leveled list)] of the NPC"""
    out = []
    while template_flags(npc) & 0x100 and npc.get(b"TPLT"):
        t = d.rec(npc.ref(npc.get(b"TPLT")))
        if t is None or t.type != b"NPC_":
            break
        npc = t

    def walk(rec, lev, depth=0):
        if rec is None or depth > 8:
            return
        if rec.type == b"ARMO":
            out.append((rec, lev))
        elif rec.type == b"LVLI":
            if rec.get(b"LVLD", b"\0")[0]:  # a chance of nothing: not worn by default
                return
            for v in rec.all(b"LVLO"):
                walk(d.rec(rec.ref(v[4:8])), True, depth + 1)
    for v in npc.all(b"CNTO"):
        walk(d.rec(npc.ref(v)), False)
    return out


def armo_model(armo, fem):
    """(path, alternate textures {shape: TXST form ID}) worn by the sex; a woman without an own model gets the man's"""
    m, s = MODEL[fem]
    if fem and not armo.text(m):
        m, s = MODEL[False]
    alt, v = {}, armo.get(s)
    if v:
        o = 4
        for _ in range(u32(v)):
            n = u32(v, o)
            alt[v[o + 4:o + 4 + n].decode("latin-1").lower()] = armo.ref(v[o + 4 + n:])
            o += 12 + n
    return armo.text(m), alt


# ---------------------------------------------------------------- shapes

def on_head(s):
    """the shape without what does not hang on the head, or None"""
    if s["hidden"] or s["cap"]:
        return None
    if s["share"] is None:  # rigid piece: on the head bone, or an attachment elsewhere on the body
        return s if -12 < s["V"][:, 2].mean() < 25 and np.abs(s["V"]).max() < 40 else None
    if is_head(s):
        return s
    hairy = s["test"] is not None and "hair" in " ".join([s["name"]] + s["textures"][:1]).lower()
    F = s["F"][(s["hw"][s["F"]] > (0.02 if hairy else 0.5)).all(1)]
    if len(F) < 2:
        return None
    s = dict(s, F=F)
    V = s["V"][np.unique(F)]
    if s["share"] < 0.6 and V[:, 2].max() < 3:  # collars, necklaces
        return None
    return s


def is_head(s):
    """a shape of an outfit that is a whole head with its neck"""
    if s is None or s["test"] is not None or (s["share"] or 0) < 0.85:
        return False
    z = s["V"][:, 2]
    return bool(z.min() < -5 and 14 < z.max() < 18)


def split_eyes(s):
    """(shape without eyes, eyes) of a hair or headgear model that holds the eyes in the same mesh, else (shape, None)"""
    V, F = s["V"], s["F"]
    at = np.unique(V.round(3), axis=0, return_inverse=True)[1].ravel()
    G = at[F]
    lab = np.arange(at.max() + 1)
    while True:  # connected parts: every triangle takes the smallest label of its corners
        m = lab[G].min(1)
        new = lab.copy()
        for k in range(3):
            np.minimum.at(new, G[:, k], m)
        if (new == lab).all():
            break
        lab = new
    lab = lab[G[:, 0]]
    take = np.zeros(len(F), bool)
    sides = set()
    for x in np.unique(lab):
        P = V[np.unique(F[lab == x])]
        lo, hi = P.min(0), P.max(0)
        if lo[1] > 4.5 and hi[1] < 8 and lo[2] > 5.6 and hi[2] < 9.2 and max(-lo[0], hi[0]) < 4 and (hi[0] < 0 or lo[0] > 0) and hi[2] - lo[2] > 0.7:
            take |= lab == x
            sides.add(hi[0] < 0)
    if len(sides) < 2 or take.all():
        return s, None
    return dict(s, F=F[~take]), dict(s, F=F[take])


def kind(s):
    """eyes, lashes, hair, beard, glasses or headgear, by place, alpha and names"""
    V = s["V"][np.unique(s["F"])]
    lo, hi = V.min(0), V.max(0)
    tex = (s["textures"] or [""])[0].lower().replace("/", "\\").split("\\")[-1]
    word = s["name"].lower().replace("nohat", "") + " " + tex
    glass = any(w in word for w in ("glass", "lens", "visor", "goggle", "aviat", "frame"))
    alpha = s["test"] is not None or s["blend"]
    box = max(-lo[0], hi[0]) < 4.3 and lo[1] > 4 and hi[2] - lo[2] < 3.4 and lo[2] > 5.4 and hi[2] < 11
    if box and not glass:
        if "brow" in word.replace("brown", ""):
            return "brows"
        return "lashes" if alpha and "hair" in word and "eye" not in word else "eyes"
    if glass and lo[1] < 9 and hi[2] < 16:
        return "glasses"
    if "beard" in word or "stache" in word:
        return "beard"
    cloth = any(w in tex for w in ("hat", "cap", "band", "helm", "gear", "outfit", "scrotus", "mask")) or any(w in word for w in ("plume", "fur", "acc.")) or word.startswith("hat")
    if not cloth and (s["test"] is not None or any(w in word for w in ("hair", "mohawk", "dread", "scalp"))):
        if hi[2] < 7.5 and hi[1] > 6 and lo[2] < 2 and lo[1] > -3:
            return "beard"
        return "hair"
    return "headgear"


class Drawer:
    """loads and prepares what one worker draws"""

    def __init__(self, mo2, profile):
        self.files = gd.Files(mo2, profile)
        self.skel = hr.read_skeleton(self.files.find("characters\\_male\\skeleton.nif", "meshes")[0])
        self.tex, self.bad = {}, set()

    def image(self, rel, quiet=False):
        rel = rel.strip().lower()
        if not rel:
            return None
        if rel not in self.tex:
            data, _ = self.files.find(rel, "textures")
            im = None
            if data:
                try:
                    im = np.asarray(Image.open(io.BytesIO(data)).convert("RGBA")).astype(np.float32) / 255
                except Exception as e:  # noqa: BLE001
                    self.bad.add(rel + " (" + repr(e)[:80] + ")")
            elif not quiet:
                self.bad.add(rel + " (no such file)")
            self.tex[rel] = im
        return self.tex[rel]

    def shapes(self, rel):
        data, _ = self.files.find(rel, "meshes")
        return hr.read_shapes(data, self.skel) if data else None

    def dress(self, s, icon="", tint=None, alt=None, d=None, skin=False):
        """texture, normal map and gloss of a shape"""
        t = icon or (s["textures"] or [""])[0]
        nm = (s["textures"] + ["", ""])[1]
        if alt and s["name"].lower() in alt:
            t, nm = alt[s["name"].lower()]
        if icon:
            nm = icon[:-4] + "_n.dds"
        im = self.image(t)
        if im is not None and tint is not None:
            im = im.copy()
            im[..., :3] = np.clip(im[..., :3] * 2 * tint, 0, 1)
        s["tex"], s["ntex"] = im, self.image(nm, quiet=True) if nm else None
        return s


def coef(npc, tag):
    v = npc.get(tag)
    return np.frombuffer(v, "<f4") if v else np.zeros(50)


# ---------------------------------------------------------------- the list of heads

def find_heads(d, dr):
    """list of dicts, one per distinct head, and counters"""
    drag = {r.fid: r for r in d.of(b"RACE") if "dragbody" in r.holders[0].lower()}
    groups, info = defaultdict(lambda: {"npcs": [], "copies": []}), {"races": len(drag), "leveled": [], "npcs": 0, "used": set()}
    outfit_heads = []
    for n in d.of(b"NPC_"):
        if not n.get(b"RNAM"):
            continue
        t = traits_of(d, n)
        own = n.ref(n.get(b"RNAM")) in drag
        if t is None:
            if own:
                info["leveled"].append(n)
            continue
        race = drag.get(t.ref(t.get(b"RNAM"))) if t.get(b"RNAM") else None
        if race is None:
            if any("dragbody" in h.lower() for h in n.holders):
                for a, _ in inventory(d, n):
                    if u32(a.get(b"BMDT")) & 1 and "dragbody" in armo_model(a, female(n))[0].lower():
                        if any(map(is_head, map(on_head, dr.shapes(armo_model(a, female(n))[0]) or []))):
                            outfit_heads.append((n, a))
                        break
            continue
        part = race_parts(race).get(("head", female(t), 0), {})
        key = (female(t), part.get("MODL", "").lower(), part.get("ICON", "").lower())
        g = groups[key]
        g.update(female=female(t), model=part.get("MODL", ""), icon=part.get("ICON", ""))
        g.setdefault("races", {})[race.fid] = race
        if t is n:
            g["npcs"].append(n)
            info["npcs"] += 1
            info["used"].add(race.fid)
        else:
            g["copies"].append(n)
    have = {k[1] for k in groups}
    for r in drag.values():  # heads of the races no NPC shows
        for fem in (False, True):
            part = race_parts(r).get(("head", fem, 0), {})
            m, i = part.get("MODL", ""), part.get("ICON", "")
            if "dragbody" in m.lower() and m.lower() not in have:
                g = groups[(fem, m.lower(), i.lower())]
                g.update(female=fem, model=m, icon=i, unused=True)
                g.setdefault("races", {})[r.fid] = r
    heads = list(groups.values())
    for n, a in outfit_heads:
        heads.append({"female": female(n), "npcs": [n], "copies": [], "model": armo_model(a, female(n))[0], "icon": "", "outfit": a,
                      "races": {0: d.rec(n.ref(n.get(b"RNAM")))}})
    for g in heads:
        g["npcs"].sort(key=lambda n: ("preset" in n.edid.lower(), n.fid))
        rn = [r.edid for r in g["races"].values()]
        text = (g["model"] + g["icon"] + " ".join(rn)).lower()
        g["why"] = ("head inside the outfit model" if "outfit" in g else "race head that no NPC shows" if g.get("unused") else
                    "child" if set(rn) & CHILD_RACES else "ghoul" if "ghoul" in text else "")
        g["group"] = "X" if g["why"] else "F" if g["female"] else "M"
        names = list(dict.fromkeys((n.text(b"FULL") or n.edid) for n in g["npcs"]))
        g["names"] = names or ["(no NPC) " + rn[0].lstrip("0")]
    cnt = Counter()
    heads.sort(key=lambda g: ("FMX".index(g["group"]), g["why"], g["names"][0].lower(), g["model"].lower(), g["icon"].lower()))
    for g in heads:
        cnt[g["group"]] += 1
        g["id"] = "%s%02d" % (g["group"], cnt[g["group"]])
    info["drag"] = drag
    return heads, info


def worn(d, dr, npc, fem):
    """[(ARMO, model path, slots, from a list, [shapes on the head])] the NPC wears, and the models that are missing"""
    cand, lost = [], []
    for i, (a, lev) in enumerate(inventory(d, npc)):
        path, alt = armo_model(a, fem)
        b = a.get(b"BMDT")
        slots = u32(b)
        if not path:
            continue
        sh = dr.shapes(path)
        if sh is None:
            lost.append((a.edid, path))
            sh = []
        fl = d.rec(a.ref(a.get(b"BIPL"))) if a.get(b"BIPL") else None
        for v in fl.all(b"LNAM") if fl else []:  # add-ons worn with it
            m = d.rec(fl.ref(v))
            if m is not None and m.type == b"ARMA":
                more = armo_model(m, fem)[0]
                got = [x for x in dr.shapes(more) or [] if on_head(x)] if more else []
                if got:
                    sh, path = sh + got, path + " + " + more
                    slots |= u32(m.get(b"BMDT"))
        sh = [x for x in map(on_head, sh) if x is not None]
        names = {}
        for k, f in alt.items():
            tx = d.rec(f)
            if tx is not None:
                names[k] = (tx.text(b"TX00"), tx.text(b"TX01"))
        cand.append((not (sh or slots & HEAD_SLOTS), lev, not b[4] & 0x40, not sh, i, a, path, slots, lev, sh, names))
    cand.sort(key=lambda c: c[:5])
    out, used = [], 0
    for *_, a, path, slots, lev, sh, names in cand:
        if slots & used:
            continue
        used |= slots
        out.append((a, path, slots, lev, sh, names))
    return out, used, lost


def build(d, dr, g):
    """(shapes as worn, shapes bare, notes, table rows of the worn pieces)"""
    fem, notes, rows = g["female"], [], []
    npc = g["npcs"][0] if g["npcs"] else None
    race = d.rec(npc.ref(npc.get(b"RNAM"))) if npc else next(iter(g["races"].values()))
    parts = race_parts(race)
    pieces, used, lost = worn(d, dr, npc, fem) if npc else ([], 0, [])
    for e, p in lost:
        notes.append("model of %s missing: %s" % (e, p))
    head, eyes, rest, plain = [], [], [], None
    if "outfit" not in g:
        sh = dr.shapes(g["model"])
        if sh is None:
            raise FileNotFoundError("head model not in the profile: " + g["model"])
        sh = [s for s in sh if not s["cap"] and not s["hidden"]]
        big = max(range(len(sh)), key=lambda i: len(sh[i]["V"]))
        for i, s in enumerate(sh):
            if npc is not None and i == big:
                sym, asym = coef(npc, b"FGGS"), coef(npc, b"FGGA")
                # the race's own values are not added: with them Poindexter's head no longer fits his eyes
                egm, _ = dr.files.find(g["model"][:-4] + ".egm", "meshes")
                if egm and np.abs(sym).sum() + np.abs(asym).sum() > 0 and u32(egm, 8) == len(s["V"]):
                    off = hr.egm_offsets(egm, sym, asym)
                    plain = dict(s)
                    s["V"] = s["V"] + hr.up(off)
                    s["N"] = None
                    if np.abs(off).max() > 0.05:
                        notes.append("face values in the record move the head by up to %.2f units" % np.linalg.norm(off, axis=1).max())
            dr.dress(s, g["icon"] if i == big else "")
            if i == big and s["tex"] is None:
                raise FileNotFoundError("face texture not in the profile: " + g["icon"])
            if i == big and npc is not None:
                egt, _ = dr.files.find(g["model"][:-4] + ".egt", "meshes")
                ts = coef(npc, b"FGTS")
                if egt and np.abs(ts).sum() > 0:
                    dl = hr.egt_offsets(egt, ts)
                    im = s["tex"].copy()
                    yy, xx = np.arange(im.shape[0]) * dl.shape[0] // im.shape[0], np.arange(im.shape[1]) * dl.shape[1] // im.shape[1]
                    im[..., :3] = np.clip(im[..., :3] + dl[yy][:, xx], 0, 1)
                    s["tex"] = im
                    if np.abs(dl).max() > 2 / 255:
                        notes.append("face tint values in the record (up to %d of 255)" % (np.abs(dl).max() * 255))
            head.append(s)
        icon = ""
        if npc is not None and npc.get(b"ENAM"):
            e = d.rec(npc.ref(npc.get(b"ENAM")))
            icon = e.text(b"ICON") if e else ""
        for i in (2, 3, 4, 5, 6, 7):
            p = parts.get(("head", fem, i), {})
            if not p.get("MODL"):
                continue
            for s in dr.shapes(p["MODL"]) or []:
                if s["share"] is None:
                    s["V"], s["N"] = s["raw"], None
                elif i > 5 and kind(s) not in ("eyes", "lashes"):  # a hair file named as an eye part
                    rest.append(dr.dress(s))
                    continue
                dr.dress(s, icon if i > 5 and (icon and s["share"] is None) else p.get("ICON", "") if i <= 5 else "")
                if i > 5:
                    s["gloss"] = 0.35
                    eyes.append(s)
                else:
                    head.append(s)
    for a, path, slots, lev, sh, alt in pieces:
        kinds = defaultdict(list)
        if "outfit" not in g and not eyes and not any(kind(s) == "eyes" for p in pieces for s in p[4]):
            sh = [x for s in sh for x in split_eyes(s) if x is not None]
        for s in sh:
            k = kind(s)
            if "outfit" in g and a.fid == g["outfit"].fid and is_head(s):
                k = "head"
            dr.dress(s, alt=alt)
            kinds[k].append(s["name"] + " (" + (s["textures"] or ["?"])[0].replace("/", "\\").split("\\")[-1] + ")")
            if k == "eyes":
                s["gloss"] = 0.35
            (eyes if k in ("eyes", "lashes") else head if k == "head" else rest).append(s)
        if sh or slots & HEAD_SLOTS:
            rows.append((a.edid, path, "leveled list" if lev else "", {k: v for k, v in kinds.items()}))
    if npc is not None:
        col = npc.get(b"HCLR")
        col = np.array(list(col[:3])) / 255 if col else np.array([0.5, 0.5, 0.5])
        allowed = {race.ref(v[k:k + 4]) for t, v in race.fields if t == b"HNAM" for k in range(0, len(v), 4)}
        recs = [d.rec(npc.ref(v)) for v in npc.all(b"HNAM")[:1] + npc.all(b"PNAM")]
        for r in recs:
            if r is None or not r.text(b"MODL"):
                continue
            if r.type == b"HAIR" and used & 0x2 or used & 0x1 and "outfit" in g:
                continue
            if r.type == b"HAIR" and r.fid not in allowed:
                notes.append("the record's hair %s is not in the race's hair list: not drawn" % r.edid)
                continue
            drawn = []
            for s in dr.shapes(r.text(b"MODL")) or []:
                hat = s["name"].lower().startswith("hat")
                if r.type == b"HAIR" and (s["name"].lower() in ("hat", "nohat") or hat) and hat != bool(used & 0x400):
                    continue
                if s["hidden"] and r.type != b"HAIR":
                    continue
                dr.dress(s, r.text(b"ICON"), tint=col)
                if s["tex"] is not None and len(s["F"]):
                    rest.append(s)
                    drawn.append(s["name"])
            if drawn:
                rows.append((r.edid, r.text(b"MODL"), "hair record" if r.type == b"HAIR" else "head part",
                             {"hair" if r.type == b"HAIR" else "beard" if "beard" in r.edid.lower() else "brows" if "brow" in r.edid.lower() else "other": drawn}))
    if "outfit" in g and not head:
        raise ValueError("no head shape recognised in the outfit model")
    if not eyes:
        notes.append("no separate eye model: eyes are a part of the head mesh or missing")
    notes += [t for (m, r), t in SEEN.items() if m in g["model"].lower() and r in ("", race.edid if race else "")]
    if plain is not None:  # bare: the model itself, without the face values of the NPC's record
        big = max(head, key=lambda s: len(s["V"]))
        plain.update(tex=dr.image(g["icon"]), ntex=big["ntex"])
    return head + eyes + rest, [plain if plain is not None and s is big else s for s in head] + eyes, notes, rows


# ---------------------------------------------------------------- pictures

def font(px):
    for f in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(f).is_file():
            return ImageFont.truetype(f, px)
    return ImageFont.load_default()


_STATE = {}


def _init(mo2, profile):
    _STATE["d"] = gd.Data(mo2, profile)
    _STATE["dr"] = Drawer(mo2, profile)
    _STATE["heads"] = {g["id"]: g for g in find_heads(_STATE["d"], _STATE["dr"])[0]}


def draw(job):
    ident, out, size, pictures = job
    d, dr, g = _STATE["d"], _STATE["dr"], _STATE["heads"][ident]
    dr.bad.clear()
    dr.tex.clear()
    try:
        full, bare, notes, rows = build(d, dr, g)
    except Exception as e:  # noqa: BLE001
        return ident, None, "%s: %s" % (type(e).__name__, e), [], sorted(dr.bad)
    if pictures:
        kid = "child" == g["why"]
        P = np.concatenate([s["V"][np.unique(s["F"])] for s in full if len(s["F"])])
        P = P[P[:, 2] > -8]
        r = float(np.clip(max(np.abs(P[:, 0]).max(), (P[:, 2].max() + 7) / 2) + 0.4, 12.2, 15.0))
        top = min(P[:, 2].max(), 24)
        cz = float(np.clip(top + 0.6 - r, 4.5, 8.5)) if top + 0.6 > 4.5 + r else 4.5
        w = Image.new("RGB", (size * 3, size * 2 + 34), (18, 18, 20))
        for j, y in enumerate(VIEWS):
            w.paste(hr.render(full, y, (0, 0.4, cz), r, size), (j * size, 34))
            w.paste(hr.render(bare, y, (0, 0.4, 6.0 if kid else 5.2), 11.8 if kid else 11.0, size), (j * size, 34 + size))
        t = ImageDraw.Draw(w)
        t.text((8, 3), "%s   %s" % (ident, ", ".join(g["names"])), fill="white", font=font(20))
        t.text((8, 38), "as worn", fill=(235, 235, 235), font=font(15))
        t.text((8, 38 + size), "bare", fill=(235, 235, 235), font=font(15))
        w.save(Path(out) / (ident + ".png"))
    return ident, notes, None, rows, sorted(dr.bad)


def sheets(out, heads, size):
    for old in out.glob("*_[0-9][0-9].png"):
        old.unlink()
    for group, name in (("F", "women"), ("M", "men"), ("X", "other")):
        g = [h for h in heads if h["group"] == group and (out / (h["id"] + ".png")).is_file()]
        for p in range(0, len(g), 12):
            part = g[p:p + 12]
            c = 250
            sheet = Image.new("RGB", (4 * (c * 2 + 6), 3 * (c * 2 + 30)), (18, 18, 20))
            t = ImageDraw.Draw(sheet)
            for i, h in enumerate(part):  # front and 35 degrees, as worn and bare
                x, y = i % 4 * (c * 2 + 6), i // 4 * (c * 2 + 30)
                im = Image.open(out / (h["id"] + ".png")).crop((0, 34, size * 2, 34 + size * 2)).resize((c * 2, c * 2), Image.LANCZOS)
                sheet.paste(im, (x, y + 24))
                t.text((x + 4, y), ("%s  %s" % (h["id"], ", ".join(h["names"])))[:52], fill="white", font=font(17))
            sheet.save(out / ("%s_%02d.png" % (name, p // 12 + 1)))


# ---------------------------------------------------------------- text output

def mod_of(files, path, root):
    return files.find(path, root)[1] or "not found"


CSS = """body{background:#15161a;color:#dcdce0;font:15px/1.45 "Segoe UI",Arial,sans-serif;margin:0 auto;max-width:1900px;padding:18px}
h1{font-size:24px}h2{font-size:20px;margin:34px 0 10px;border-bottom:1px solid #3a3c44;padding-bottom:6px}a{color:#9ec5ff}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(430px,1fr));gap:14px}
.c{background:#1f2127;border:1px solid #32343c;border-radius:6px;overflow:hidden}.c img{width:100%;display:block}
.t{padding:8px 12px 11px}.t b{font-size:19px;color:#fff}.t .n{font-size:17px;color:#fff;margin-left:8px}
.t small{display:block;color:#a3a5ae;overflow-wrap:anywhere}.x{color:#ffb38a}nav a{margin-right:18px}"""


def write_html(out, heads, res, files):
    o = ["<!DOCTYPE html><html lang='tr'><head><meta charset='utf-8'><title>Dragbody yüzleri</title><style>%s</style></head><body>" % CSS,
         "<h1>Dragbody yüzleri</h1><p>Her resimde üst sıra karakterin oyunda taktığı saç, şapka ve gözlükle, alt sıra yüzün çıplak hali. "
         "Seçim için numarayı söyle (örnek: F07, M31). Resme tıklayınca büyük hali açılır. Işık oyunun ışığı değil.</p>",
         "<nav><a href='#F'>Kadınlar</a><a href='#M'>Erkekler</a><a href='#X'>Diğerleri</a></nav>"]
    for k, title in (("F", "Kadınlar"), ("M", "Erkekler"), ("X", "Diğerleri: çocuklar, ghoul'lar, kıyafetin parçası olan ya da hiçbir NPC'nin kullanmadığı yüzler")):
        g = [h for h in heads if h["group"] == k]
        o.append("<h2 id='%s'>%s (%d)</h2><div class='g'>" % (k, title, len(g)))
        for h in g:
            err = res[h["id"]][2]
            img = "<a href='{0}.png' target='_blank'><img loading='lazy' src='{0}.png' alt='{0}'></a>".format(h["id"]) if not err else ""
            races = ", ".join(r.edid for r in h["races"].values())
            extra = "<small>%s</small>" % html.escape(h["why"]) if h["why"] else ""
            extra += "".join("<small class='x'>%s</small>" % html.escape(SEEN_CARD[r.edid]) for r in h["races"].values() if r.edid in SEEN_CARD)
            if err:
                extra += "<small class='x'>not drawn: %s</small>" % html.escape(err)
            o.append("<div class='c' id='%s'>%s<div class='t'><b>%s</b><span class='n'>%s</span><small>Race: %s</small><small>Mod: %s</small>%s</div></div>" % (
                h["id"], img, h["id"], html.escape(", ".join(h["names"])), html.escape(races), html.escape(mod_of(files, h["model"], "meshes")), extra))
        o.append("</div>")
    (out / "index.html").write_text("\n".join(o) + "</body></html>", encoding="utf-8")


def body_finding(d, dr, info):
    """markdown lines: body models and textures of the races, and the skin shapes inside the NPCs' outfits"""
    base = next(r for r in d.of(b"RACE") if r.edid == "Caucasian")
    names = {0: "upper body", 1: "left hand", 2: "right hand"}
    L = ["", "## Physique", "", "Body entries of the %d Dragbody races, against the winning `Caucasian` record (`%s`)." % (info["races"], base.plugin), "",
         "| sex | part | model | texture | races (used by NPCs of that sex) | same as Caucasian |", "|---|---|---|---|---|---|"]
    used = Counter()
    for n in d.of(b"NPC_"):
        if n.get(b"RNAM") and n.ref(n.get(b"RNAM")) in info["drag"] and traits_of(d, n) is n:
            used[(n.ref(n.get(b"RNAM")), female(n))] += 1
    cp = race_parts(base)
    for fem in (True, False):
        for i in names:
            c, u = Counter(), Counter()
            for r in info["drag"].values():
                p = race_parts(r).get(("body", fem, i), {})
                k = (p.get("MODL", "").lower(), p.get("ICON", "").lower())
                c[k] += 1
                u[k] += (r.fid, fem) in used
            b = cp.get(("body", fem, i), {})
            for (m, t), n in c.most_common():
                same = (m == b.get("MODL", "").lower(), t == b.get("ICON", "").lower())
                L.append("| %s | %s | `%s` | `%s` | %d (%d) | %s |" % ("women" if fem else "men", names[i], m or "(none)", t or "(none)", n, u[(m, t)],
                         ("yes" if all(same) else "model only" if same[0] else "texture only" if same[1] else "no")
                         + ("" if not m or d.files.find(m, "meshes")[0] else "; **model not in the profile**")))
    L += ["", "\"Same\" compares the paths. The Caucasian body models come from `%s` (men) and `%s` (women)." % tuple(
        d.files.find(cp[("body", f, 0)]["MODL"], "meshes")[1] for f in (False, True))]
    return L


def skin_in_outfits(d, dr, heads):
    """per head: does the worn body outfit cover the race's body and hands, and does its model hold skin of its own"""
    rows, c = [], Counter()
    words = ("upperbodymale", "upperbodyfemale", "handmale", "handfemale", "skin", "arms", "nude")
    for g in heads:
        if not g["npcs"] or g["group"] == "X":
            continue
        n = g["npcs"][0]
        race = d.rec(n.ref(n.get(b"RNAM")))
        own = {v.lower().split("\\")[-1] for k, p in race_parts(race).items() if k[1] == g["female"] and (k[0] == "body" or k[2] == 0) for t, v in p.items() if t == "ICON"}
        pieces = worn(d, dr, n, g["female"])[0]
        c["heads"] += 1
        body = next((x for x in pieces if x[2] & 4), None)
        if body is None:
            c["nobody"] += 1
            continue
        a, path, slots = body[0], armo_model(body[0], g["female"])[0], 0
        for x in pieces:
            slots |= x[2]
        sk = []
        for s in dr.shapes(path) or []:
            if s["cap"] or s["hidden"] or (s["share"] or 0) > 0.5:
                continue
            t, nm = [x.lower().replace("/", "\\").split("\\")[-1] for x in (s["textures"] + ["", ""])[:2]]
            if t in own or any(w in t or w in nm for w in words):
                sk.append((s["name"], t, len(s["F"])))
        c["covers"] += 1
        c["hands"] += slots & 0x18 == 0x18
        c["dragbody"] += "dragbody" in path.lower()
        c["skin"] += bool(sk)
        rows.append((g["id"], a.edid, path, sk))
    return c, rows


def write_md(out, heads, res, files, info, tail):
    q = lambda s: "`" + s.replace("|", "\\|") + "`" if s else ""
    L = ["# Dragbody heads", "", "Made by `fixes/player-faces/catalogue.py` from the profile's files; do not edit. Pictures: `<ID>.png`, gallery: `index.html`.", "",
         "| ID | sex | NPC (form ID in this load order) | race | head model | face texture | worn on the head | notes |", "|---|---|---|---|---|---|---|---|"]
    for h in heads:
        _, notes, err, rows, bad = res[h["id"]]
        npc = "<br>".join("%s, %s (%08X)" % (n.text(b"FULL") or "no name", n.edid, n.fid) for n in h["npcs"]) or "none"
        if h["copies"]:
            npc += "<br>copies by template: " + ", ".join("%s (%08X)" % (n.edid, n.fid) for n in h["copies"])
        w = "<br>".join("%s%s: %s %s" % (e, " (" + note + ")" if note else "", q(p), "; ".join("**%s** %s" % (k, ", ".join(v)) for k, v in ks.items())) for e, p, note, ks in rows)
        nt = ([h["why"]] if h["why"] else []) + (["NOT DRAWN: " + err] if err else []) + list(notes or []) + (["texture not read: " + "; ".join(bad)] if bad else [])
        L.append("| %s | %s | %s | %s | %s<br>%s | %s | %s | %s |" % (h["id"], "female" if h["female"] else "male", npc, ", ".join(r.edid for r in h["races"].values()),
                 q(h["model"]), mod_of(files, h["model"], "meshes"), q(h["icon"]), w.replace("\n", " ").replace("|", "\\|"), "<br>".join(nt)))
    (out / "faces.md").write_text("\n".join(L + tail) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", type=Path, default=gd.MO2)
    ap.add_argument("--profile", default=gd.PROFILE)
    ap.add_argument("--out", type=Path, default=REPO / "reference/wildcard/player-faces")
    ap.add_argument("--only", default="", help="draw only these IDs; the text files and sheets are still made for all")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--size", type=int, default=480)
    ap.add_argument("--no-pictures", action="store_true")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    d = gd.Data(a.mo2, a.profile)
    dr = Drawer(a.mo2, a.profile)
    heads, info = find_heads(d, dr)
    only = set(a.only.upper().split(",")) - {""}
    jobs = [(h["id"], str(a.out), a.size, not a.no_pictures and (not only or h["id"] in only)) for h in heads]
    with ProcessPoolExecutor(a.workers, initializer=_init, initargs=(a.mo2, a.profile)) as ex:
        res = {}
        for r in ex.map(draw, jobs):
            res[r[0]] = r
            if r[2] or r[4]:
                print(r[0], r[2] or "", r[4])
    own, rows = skin_in_outfits(d, dr, heads)
    tail = body_finding(d, dr, info)
    n = {f: sum(1 for g in heads if g["group"] == "FM"[not f]) for f in (True, False)}
    std = {f: 0 for f in n}
    for g in heads:
        if g["group"] in "FM":
            r = race_parts(d.rec(g["npcs"][0].ref(g["npcs"][0].get(b"RNAM"))))
            base = race_parts(next(x for x in d.of(b"RACE") if x.edid == "Caucasian"))
            std[g["female"]] += r[("body", g["female"], 0)].get("MODL", "").lower() == base[("body", g["female"], 0)]["MODL"].lower()
    tail += ["", "Finding: %d of the %d women and %d of the %d men above have a race that uses the same upper body model as Caucasian, so their build without clothes is the "
             "standard one; only the skin texture differs for some. The other body models of men (Jager Bomb, Jack, Ted Gunderson, Karl) are clothed bodies, the first one shared by several races, not a bare build. "
             "What an NPC looks like in the game comes from the outfit: every one of them wears a piece in the upper body slot, which hides the race's body, and "
             "many of these models have their own arms and skin inside." % (std[True], n[True], std[False], n[False])]
    tail += ["", "Outfits of the first NPC of each of the %d women and men:" % own["heads"], "",
             "- wears a piece in the upper body slot, so the race's body model is not drawn while it is worn: %d" % own["covers"],
             "- the worn pieces also take both hand slots: %d" % own["hands"], "- that outfit is Dragbody's own model: %d" % own["dragbody"],
             "- skin shapes recognised inside the outfit model (by the race's own body or face texture, or by texture and normal map names): %d" % own["skin"], "",
             "| ID | outfit | model | skin shapes (name, texture, triangles) |", "|---|---|---|---|"]
    tail += ["| %s | %s | `%s` | %s |" % (i, e, p, "; ".join("%s, %s, %d" % x for x in sk) or "none recognised") for i, e, p, sk in rows]
    write_html(a.out, heads, res, d.files)
    write_md(a.out, heads, res, d.files, info, tail)
    sheets(a.out, heads, a.size)
    c = Counter(h["group"] for h in heads)
    print("Dragbody races %d, NPCs that show one %d (races used %d), look taken from a leveled list %d, copies by template %d" % (
        info["races"], info["npcs"], len(info["used"]), len(info["leveled"]), sum(len(h["copies"]) for h in heads)))
    print("heads", dict(c), "why", dict(Counter(h["why"] for h in heads if h["why"])))
    print("drawn", sum(r[2] is None for r in res.values()), "not drawn", [(k, r[2]) for k, r in res.items() if r[2]])
    print("textures not read", sorted({x for r in res.values() for x in r[4]}))
    print("outfits", dict(own))


if __name__ == "__main__":
    main()
