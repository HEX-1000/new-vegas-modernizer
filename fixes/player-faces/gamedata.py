"""Winning records and files of an MO2 profile, for the head catalogue (catalogue.py).

Data(mo2, profile) holds the last loaded version of every record of the wanted types, keyed by the form ID with the
plugin's place in the load order as its top byte, and finds meshes and textures (loose files first, then archives).
Reads files only.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import esp_records as er  # noqa: E402
import nif_skin  # noqa: E402

MO2 = Path("C:/Modlists/FNV Wild Card")
PROFILE = "[NoDelete] MU Hardcore Performance Needs On"
TYPES = (b"RACE", b"NPC_", b"ARMO", b"ARMA", b"HAIR", b"EYES", b"HDPT", b"LVLI", b"FLST", b"TXST", b"LVLN")


class Rec:
    """One winning record: type, form ID in the load order, plugin that wins, plugins that hold it, fields."""

    def __init__(self, rtype, fid, body, masters, plugin, holders):
        self.type, self.fid, self.body, self.masters, self.plugin, self.holders = rtype, fid, body, masters, plugin, holders
        self.fields = list(er.subrecords(body))

    def get(self, tag, default=None):
        return next((v for t, v in self.fields if t == tag), default)

    def all(self, tag):
        return [v for t, v in self.fields if t == tag]

    def text(self, tag):
        v = self.get(tag)
        return er.text(v) if v is not None else ""

    @property
    def edid(self):
        return self.text(b"EDID")

    def ref(self, raw):
        """a form ID as stored in this record's plugin -> form ID in the load order"""
        x = struct.unpack_from("<I", raw)[0]
        top = min(x >> 24, len(self.masters) - 1)
        base = self.masters[top]
        return 0 if x == 0 or base is None else (base << 24) | (x & 0xFFFFFF)


class Data:
    def __init__(self, mo2=MO2, profile=PROFILE):
        self.mo2, self.profile = Path(mo2), profile
        self.plugins = er.active_plugins(mo2, profile)
        mods = er.mod_order(mo2, profile)
        low = {p.lower(): i for i, p in enumerate(self.plugins)}
        raw, self.missing = {}, []
        for i, p in enumerate(self.plugins):
            f = er.find_plugin(mo2, mods, p)
            if f is None:
                f = nif_skin.game_data(self.mo2) / p
                if not f.is_file():
                    self.missing.append(p)
                    continue
            data = Path(f).read_bytes()
            mp = [low.get(m.lower()) for m in er.header(data)] + [i]
            for want in TYPES:
                for t, _fl, fid, body in er.records(data, want=want):
                    if t != want:
                        continue
                    base = mp[min(fid >> 24, len(mp) - 1)]
                    if base is None:
                        continue
                    k = (base << 24) | (fid & 0xFFFFFF)
                    raw[k] = (t, body, mp, p, raw[k][4] + [p] if k in raw else [p])
        self.raw, self._rec = raw, {}
        self.files = Files(mo2, profile)

    def rec(self, fid):
        if fid not in self.raw:
            return None
        if fid not in self._rec:
            t, body, mp, p, holders = self.raw[fid]
            self._rec[fid] = Rec(t, fid, body, mp, p, holders)
        return self._rec[fid]

    def of(self, rtype):
        return [self.rec(k) for k, v in self.raw.items() if v[0] == rtype]


class Files:
    """file lookup; pickles without the open archive tables being read twice in one process"""

    def __init__(self, mo2=MO2, profile=PROFILE):
        self.p = nif_skin.Profile(Path(mo2), profile)

    def find(self, rel, root):
        """(bytes or None, mod folder or archive) of a path under meshes or textures"""
        rel = rel.replace("/", "\\").strip().lower()
        if rel.startswith(root + "\\"):
            rel = rel[len(root) + 1:]
        for m in self.p.mods:
            f = self.p.mo2 / "mods" / m / root / rel.replace("\\", "/")
            if f.is_file():
                return f.read_bytes(), m
        f = self.p.data / root / rel.replace("\\", "/")
        if f.is_file():
            return f.read_bytes(), "game Data"
        k = root + "\\" + rel
        for b in reversed(self.p.bsas()):
            if k in b.files:
                return b.read(k), b.path.name
        return None, None
