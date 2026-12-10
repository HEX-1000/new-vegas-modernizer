"""Build the patch plugin that goes with Over My Dragbody's merged plugin in an MO2 profile.

Usage:
    python tools/dragbody_patch.py --mo2 <instance dir> --profile <name> --plugin <DragbodyMerge.esp>
        [--after <plugin name>] --out <patch.esp> [--report <file>] [--restore-npc <EditorID> ...]
        [--restore-armor <EditorID> ...] [--max-missing-models 5] [--worn-piece-health 1000] [--no-own-fixes]

The merged plugin overrides records that other plugins of the profile have changed since. Where it carries an
older value than the profile's winner, that change would be lost. This tool writes a second plugin, loaded right
after the merged one, that holds the merged plugin's records with those values put back. It reads files only and
writes the patch and its report; nothing in the instance changes.

The place of the merged plugin is its line in the profile's plugins.txt when it is active there, else the line
after --after. "Earlier holders" are the active plugins before that place that hold the record, the "winner" is
the last of them.

Rules (docs/feature-plan.md, D1, "Part 3, decided"):

    A value of the merged plugin that equals an earlier holder's value is not its own change: the winner's value
    is taken. A value no earlier holder has is the merged plugin's own change and stays. This is applied to a
    whole field, to each member of a fixed-layout field (ACBS, AIDT, DATA, DNAM), to each bit of a flags member,
    and to each item of an inventory or faction list.

    NPC_   The look stays the merged plugin's: FGGS, FGGA, FGTS, HNAM, LNAM, ENAM, HCLR, PNAM, RNAM, the mood in
           AIDT, the ACBS flags "female", "chargen face" and "can be all races", and the template flags "use
           traits" and "use model/animation" (they say whose face and body the NPC shows).
           Inventory: when the whole list equals an earlier holder's, the winner's list is taken. Otherwise item
           by item, but the winner's change of something worn (an armor, or a leveled list that can give one)
           is left out: the merged plugin dresses that NPC.
           Packages: an older list is replaced by the winner's; where both changed it, the winner's is taken and
           reported.
    ARMO   A model group (worn male, ground male, worn female, ground female, each with its texture and flag
           fields) and an icon pair are taken or kept as one. Biped flags and the add-on list follow the rule
           for a whole field. DATA and DNAM go member by member.
           A missing file comes before that rule (D1, "Part 4, the crash decided" and "The repair"): when the
           merged plugin gave a model group another model and that file is in no enabled mod and no loaded
           archive of the profile, the winner's group is taken, if the winner's file is found. The game draws
           nothing for a missing worn model. The biped flags stay under their own rule. Icons are not looked
           up. The files are looked up only while the merged plugin is active in the profile (with --after its
           mods may be off, and then every file of it would count as missing). More than
           --max-missing-models such groups stop the tool: that many mean a mod of the plugin is unticked.
    CREA   Only BNAM (the scale).
    ACHR, REFR   The enable parent (XESP) and the place (DATA).
    Other record types are reported and left as the merged plugin has them.

--restore-npc writes the winner's whole record for an NPC: the merged plugin's look of that NPC is dropped.
--restore-armor does the same for an armor, for an outfit the merged plugin rebuilt for such an NPC.

The merged plugin's own records (D1, "The web search and the three repairs"; --no-own-fixes leaves them out):

    RACE   The playable flag (DATA, bit 0 of the flags at offset 32) is taken off. Version 3 of the merge took
           it off its races and left it on twelve; a click on one of them in the race menu crashes the game.
    ARMO   A piece nobody can pick up (BMDT general flag 0x40) with health 0 gets --worn-piece-health. They are
           the hair and eye pieces the plugin's NPCs wear; version 3 set their health to 0, the game counts an
           armor with health 0 as broken, and an NPC does not always put a broken piece on.
    The record is the merged plugin's with that one member changed; its form IDs need no rewriting, because
    the patch's master list starts with the merged plugin's masters and the merged plugin.
    Hands for a man in Janet's Boomer Outfit (D1, "Hands for a man in Janet's Boomer Outfit, designed"): the
           outfit VMS15BoomerOutfitWearable (ARMO 00107AF2) takes both hand slots and its male model has no
           hands. The patch adds two hand add-ons, copies of the profile's winners of BaseFemaleGloveR and
           BaseFemaleGloveL (ARMA 0011AFD9, 0011AFDA) with EDID, FULL and the female model changed: a man gets
           the game's bare hand, a woman the plugin's empty model characters\\head\\Vacuus.nif, so Janet keeps the
           hands of her body file. A list of the two (FLST) goes into the outfit's BIPL, between REPL and ETYP.
           The three records are the patch's own, with fixed object IDs 0x800, 0x801, 0x802. Their model files
           must be in the profile, or the tool stops before it writes.

Master files of the patch: the merged plugin's own masters in their order, the merged plugin, then every plugin
a value was taken from that names a form of its own. The first part keeps the merged plugin's form IDs valid
without a change. The list is not in load order; twelve plugins of FNV Wild Card are built the same way.
"""
import argparse
import struct
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402
import esp_overlap as eo  # noqa: E402
import d1_paths  # noqa: E402

NPC, ARMO, CREA, ACHR, REFR, LVLI = b"NPC_", b"ARMO", b"CREA", b"ACHR", b"REFR", b"LVLI"
RACE, ARMA, FLST = b"RACE", b"ARMA", b"FLST"
# the hands for a man in Janet's Boomer Outfit: (new editor ID, object ID in the patch, the game's add-on)
HANDS_OUTFIT = ("falloutnv.esm", 0x107AF2)              # VMS15BoomerOutfitWearable
HANDS_ADDONS = [("MUJanetOutfitHandR", 0x800, ("falloutnv.esm", 0x11AFD9)),     # BaseFemaleGloveR
                ("MUJanetOutfitHandL", 0x801, ("falloutnv.esm", 0x11AFDA))]     # BaseFemaleGloveL
HANDS_LIST = ("MUJanetOutfitHands", 0x802)
HANDS_FEMALE_MODEL = b"characters\\head\\Vacuus.nif"    # Dragbody's empty model: one node, no shape
HANDS_ARMA_FIELDS = {b"EDID", b"OBND", b"FULL", b"BMDT", b"MODL", b"MODT", b"MOD2", b"MO2T", b"MOD3", b"MOD4",
                     b"MO4T", b"ICON", b"MICO", b"ICO2", b"MIC2", b"ETYP", b"DATA", b"DNAM"}
NEXT_OBJECT_ID = 0x800
RACE_FLAGS_AT = 32         # RACE DATA: 14 bytes of skill boosts, 2 unused, four floats, then the flags
RACE_PLAYABLE = 0x1
ARMO_NOT_PLAYABLE = 0x40    # BMDT general flags, the byte at offset 4

# How a subrecord's bytes hold form IDs: "raw" none, "fid" one at offset 0, "alt" an alternate texture list,
# "coed" an owner and a global.
LAYOUT = {
    NPC: {
        "raw": "EDID OBND FULL MODL MODB MODT MODD ACBS AIDT DATA DNAM EAMT FGGA FGGS FGTS HCLR LNAM NAM4 NAM5 "
               "NAM6 NAM7",
        "fid": "SNAM INAM VTCK TPLT RNAM SPLO EITM SCRI CNTO PKID CNAM PNAM HNAM ENAM ZNAM",
        "coed": "COED",
        "alt": "MODS",
    },
    ARMO: {
        "raw": "EDID OBND FULL BMDT MODL MODT MODD MOD2 MO2T MOD3 MO3T MOSD MOD4 MO4T ICON MICO ICO2 MIC2 ETYP "
               "DATA DNAM BNAM",
        "fid": "SCRI EITM BIPL REPL YNAM ZNAM TNAM",
        "alt": "MODS MO2S MO3S MO4S",
    },
    CREA: {"raw": "BNAM"},
    ACHR: {"raw": "DATA XSCL", "fid": "XESP"},
    REFR: {"raw": "DATA XSCL", "fid": "XESP"},
}
KIND = {rt: {s.encode(): k for k, subs in kinds.items() for s in subs.split()} for rt, kinds in LAYOUT.items()}

# Fixed-layout fields: (offset, size, mode, mask). mode "val" a number, "bits" flags, "mine" always the merged
# plugin's. For "bits", mask names the bits that always stay the merged plugin's.
STRUCTS = {
    (NPC, b"ACBS"): [(0, 4, "bits", 0x00400005), (4, 2, "val", 0), (6, 2, "val", 0), (8, 2, "val", 0),
                     (10, 2, "val", 0), (12, 2, "val", 0), (14, 2, "val", 0), (16, 4, "val", 0),
                     (20, 2, "val", 0), (22, 2, "bits", 0x0041)],
    (NPC, b"AIDT"): [(0, 1, "val", 0), (1, 1, "val", 0), (2, 1, "val", 0), (3, 1, "val", 0), (4, 1, "mine", 0),
                     (8, 4, "bits", 0), (12, 1, "val", 0), (13, 1, "val", 0), (14, 1, "val", 0),
                     (15, 1, "val", 0), (16, 4, "val", 0)],
    (NPC, b"DATA"): [(0, 4, "val", 0)] + [(4 + i, 1, "val", 0) for i in range(7)],
    (NPC, b"DNAM"): [(i, 1, "val", 0) for i in range(28)],
    (ARMO, b"DATA"): [(0, 4, "val", 0), (4, 4, "val", 0), (8, 4, "val", 0)],
    (ARMO, b"DNAM"): [(0, 2, "val", 0), (4, 4, "val", 0), (8, 2, "bits", 0)],
    (ARMO, b"BMDT"): [(0, 4, "val", 0), (4, 1, "val", 0)],
}
STRUCT_LEN = {(NPC, b"ACBS"): 24, (NPC, b"AIDT"): 20, (NPC, b"DATA"): 11, (NPC, b"DNAM"): 28,
              (ARMO, b"DATA"): 12, (ARMO, b"DNAM"): 10, (ARMO, b"BMDT"): 5}
MEMBERWISE = {(NPC, b"ACBS"), (NPC, b"AIDT"), (NPC, b"DATA"), (NPC, b"DNAM"), (ARMO, b"DATA"), (ARMO, b"DNAM")}
MEMBER_NAMES = {
    (NPC, b"ACBS"): ["flags", "fatigue", "barter gold", "level", "calc min", "calc max", "speed", "karma",
                     "disposition", "template flags"],
    (NPC, b"AIDT"): ["aggression", "confidence", "energy", "responsibility", "mood", "services", "teaches",
                     "max training", "assistance", "aggro flag", "aggro radius"],
    (NPC, b"DATA"): ["health", "S", "P", "E", "C", "I", "A", "L"],
    (NPC, b"DNAM"): ["Barter", "Big Guns", "Energy", "Explosives", "Lockpick", "Medicine", "Melee", "Repair",
                     "Science", "Guns", "Sneak", "Speech", "Survival", "Unarmed"] * 2,
    (ARMO, b"DATA"): ["value", "health", "weight"],
    (ARMO, b"DNAM"): ["AR", "DT", "flags"],
}

FLOAT_MEMBERS = {(NPC, b"ACBS", 7), (ARMO, b"DATA", 2), (ARMO, b"DNAM", 1)}

LOOK_NPC = {b"FGGS", b"FGGA", b"FGTS", b"HNAM", b"LNAM", b"ENAM", b"HCLR", b"PNAM", b"RNAM"}
PATHS = {b"MODL", b"MOD2", b"MOD3", b"MOD4", b"ICON", b"MICO", b"ICO2", b"MIC2"}
MODEL_SUBS = {b"MODL", b"MOD2", b"MOD3", b"MOD4"}
ARMO_GROUPS = [
    ("the worn male model", (b"MODL", b"MODT", b"MODS", b"MODD")),
    ("the ground male model", (b"MOD2", b"MO2T", b"MO2S")),
    ("the worn female model", (b"MOD3", b"MO3T", b"MO3S", b"MOSD")),
    ("the ground female model", (b"MOD4", b"MO4T", b"MO4S")),
    ("the male icons", (b"ICON", b"MICO")),
    ("the female icons", (b"ICO2", b"MIC2")),
]
WORN_TYPES = {b"ARMO"}
NOT_WORN_TYPES = {b"WEAP", b"AMMO", b"MISC", b"ALCH", b"NOTE", b"KEYM", b"BOOK", b"IMOD", b"CHIP", b"CMNY",
                  b"CCRD", b"CDCK"}
SKIP_TOPS = {b"DIAL", b"NAVI", b"LAND", b"INFO"}


class Stop(Exception):
    pass


class World:
    """The plugins of the profile, the merged plugin, and form IDs as (defining file, object ID)."""

    def __init__(self, mo2, profile, plugin, after):
        self.new_path = Path(plugin)
        self.new_name = self.new_path.name.lower()
        self.new_data = self.new_path.read_bytes()
        self.masters = {self.new_name: [m.lower() for m in er.header(self.new_data)]}
        self.new_masters_shown = er.header(self.new_data)
        plugins = er.active_plugins(mo2, profile)
        active = [p.lower() for p in plugins]
        self.active_here = self.new_name in active
        if self.active_here:
            self.place = active.index(self.new_name)
            self.place_text = "its own line in plugins.txt, after %s" % plugins[self.place - 1]
        elif after:
            if after.lower() not in active:
                raise Stop("--after: %s is not an active plugin of the profile" % after)
            self.place = active.index(after.lower()) + 1
            self.place_text = "after %s (not in the profile yet)" % plugins[self.place - 1]
        else:
            raise Stop("the plugin is not active in the profile; give --after")
        self.before = plugins[:self.place]
        missing = [m for m in self.masters[self.new_name] if m not in [p.lower() for p in self.before]]
        if missing:
            raise Stop("masters of the plugin that are not active before its place: %s" % ", ".join(missing))
        self.mods = er.mod_order(mo2, profile)
        self.mo2 = mo2
        self.profile = profile
        self.loose = self.bsa = None    # the profile's files, read by read_files()
        self.bsa_count = 0
        self.missing_taken = []         # (editor ID, group label, the plugin's path, the winner's path)
        self.shown = {p.lower(): p for p in plugins}
        self.shown[self.new_name] = self.new_path.name
        self.types = {}             # key -> record type
        self.edids = {}             # key -> editor ID
        self.lvli = {}              # key -> [entry keys]

    def read_files(self):
        """Index the loose files of the enabled mods and the archives the game loads (tools/d1_paths.py)."""
        self.loose = d1_paths.loose_index(self.mo2, self.profile)
        self.bsa, names = d1_paths.loaded_bsas(self.mo2, self.profile, self.loose)
        self.bsa_count = len(names)

    def model_file(self, value):
        """A model field's bytes as (path under meshes, found in the profile); (None, None) when empty."""
        shown = value.split(b"\0")[0].decode("cp1252", "replace")
        if not shown.strip():
            return None, None
        path = d1_paths.norm(shown, "meshes")
        return path, path in self.loose or path in self.bsa

    def key(self, form_id, owner):
        pm = self.masters[owner.lower()]
        mi = form_id >> 24
        return (pm[mi] if mi < len(pm) else owner.lower(), form_id & 0xFFFFFF)

    def name(self, key):
        if key is None:
            return "(none)"
        if key[1] == 0:
            return "0"
        edid = self.edids.get(key) or "%06X" % key[1]
        return edid if key[0] == "falloutnv.esm" else "%s [%s]" % (edid, self.shown.get(key[0], key[0]))

    def gives_worn(self, key, seen=None):
        """True for an armor and for a leveled list that can give one; None when the form is not known."""
        t = self.types.get(key)
        if t in WORN_TYPES:
            return True
        if t in NOT_WORN_TYPES:
            return False
        if t == LVLI:
            seen = seen or set()
            if key in seen:
                return False
            seen.add(key)
            answers = [self.gives_worn(k, seen) for k in self.lvli.get(key, [])]
            if any(a is True for a in answers):
                return True
            return None if any(a is None for a in answers) else False
        return None


def ordered(body):
    return [(t, bytes(v)) for t, v in er.subrecords(body)]


def as_fields(subs):
    out = defaultdict(list)
    for t, v in subs:
        out[t].append(v)
    return {t: tuple(v) for t, v in out.items()}


def members(rt, sub, value):
    """The members of a fixed-layout field as numbers, None when the bytes are too short."""
    if value is None or len(value) < STRUCT_LEN[(rt, sub)]:
        return None
    return tuple(int.from_bytes(value[o:o + n], "little") for o, n, _, _ in STRUCTS[(rt, sub)])


def alt_entries(value):
    count = struct.unpack_from("<I", value)[0]
    pos = 4
    out = []
    for _ in range(count):
        n = struct.unpack_from("<I", value, pos)[0]
        name = value[pos + 4:pos + 4 + n]
        fid, index = struct.unpack_from("<Ii", value, pos + 4 + n)
        out.append((name, fid, index))
        pos += 12 + n
    if pos != len(value):
        raise Stop("an alternate texture list did not parse")
    return out


def sem(w, rt, sub, values, owner):
    """A field as something that compares equal when the game would see the same thing."""
    if values is None:
        return None
    kind = KIND.get(rt, {}).get(sub)
    out = []
    for v in values:
        if (rt, sub) in STRUCTS and members(rt, sub, v) is not None:
            out.append(members(rt, sub, v))
        elif kind == "fid" and len(v) >= 4:
            rest = v[4:5] if rt == NPC and sub == b"SNAM" else v[4:]      # a faction's rank; three bytes unused
            out.append((w.key(struct.unpack_from("<I", v)[0], owner), rest))
        elif kind == "alt":
            out.append(tuple((n.lower(), w.key(f, owner), i) for n, f, i in alt_entries(v)))
        elif kind == "coed" and len(v) >= 12:
            o, g, c = struct.unpack_from("<IIf", v)
            out.append((w.key(o, owner) if o else None, g, c))
        elif sub in PATHS:
            out.append(v.split(b"\0")[0].lower())
        elif rt in (ACHR, REFR) and sub == b"DATA" and len(v) == 24:
            out.append(struct.unpack("<6f", v))
        else:
            out.append(v)
    if rt == NPC and sub in (b"SNAM", b"SPLO", b"PNAM"):
        out.sort(key=repr)
    return tuple(out)


def units(w, subs, owner):
    """The inventory of an NPC: [(item key, count, condition data, raw CNTO, raw COED or None)]."""
    out = []
    for i, (t, v) in enumerate(subs):
        if t != b"CNTO":
            continue
        f, c = struct.unpack_from("<Ii", v)
        coed = subs[i + 1][1] if i + 1 < len(subs) and subs[i + 1][0] == b"COED" else None
        out.append((w.key(f, owner), c, sem(w, NPC, b"COED", (coed,), owner) if coed else None, v, coed))
    return out


def unit_sem(us):
    return tuple(sorted(((k, c, cs) for k, c, cs, _, _ in us), key=repr))


class Patch:
    def __init__(self, w, out_name):
        self.w = w
        self.name = out_name.lower()
        self.masters = list(w.masters[w.new_name]) + [w.new_name]
        w.masters[self.name] = self.masters          # grows as masters are added

    def fid(self, key):
        if key[1] == 0 and key[0] == "falloutnv.esm":
            return 0
        if key[0] not in self.masters:
            self.masters.append(key[0])
        return (self.masters.index(key[0]) << 24) | key[1]

    def carry(self, rt, sub, value, owner):
        """A subrecord's bytes of another plugin with its form IDs written for the patch."""
        if owner.lower() == self.w.new_name:
            return value
        kind = KIND.get(rt, {}).get(sub)
        if kind is None:
            raise Stop("no layout for %s %s: its bytes cannot be taken from %s" % (rt.decode(), sub.decode(), owner))
        if kind == "raw":
            return value
        if kind == "fid":
            f = struct.unpack_from("<I", value)[0]
            return struct.pack("<I", self.fid(self.w.key(f, owner))) + value[4:]
        if kind == "coed":
            o, g, c = struct.unpack_from("<IIf", value)
            if o:
                ok = self.w.key(o, owner)
                if g and self.w.types.get(ok) == NPC:
                    g = self.fid(self.w.key(g, owner))
                o = self.fid(ok)
            return struct.pack("<IIf", o, g, c) + value[12:]
        if kind == "alt":
            out = struct.pack("<I", len(alt_entries(value)))
            for n, f, i in alt_entries(value):
                out += struct.pack("<I", len(n)) + n + struct.pack("<Ii", self.fid(self.w.key(f, owner)), i)
            return out
        raise Stop("unknown layout kind")


def place(mine, new, winner_subs, subs_of):
    """`mine` (ordered) without the subrecords `subs_of`, with `new` at the place the record had them.

    A record that had none gets them after the subrecord that comes before them in the winner's record.
    """
    first = next((i for i, (t, _) in enumerate(mine) if t in subs_of), None)
    rest = [(t, v) for t, v in mine if t not in subs_of]
    if first is not None:
        at = len([1 for t, _ in mine[:first] if t not in subs_of])
    else:
        at = None
        wi = next((i for i, (t, _) in enumerate(winner_subs) if t in subs_of), None)
        if wi is not None:
            have = {t for t, _ in rest}
            for t, _ in reversed(winner_subs[:wi]):
                if t in have:
                    at = max(i for i, (tt, _) in enumerate(rest) if tt == t) + 1
                    break
        if at is None:
            at = 1 if rest and rest[0][0] == b"EDID" else 0
    return rest[:at] + new + rest[at:]


def take_field(patch, rt, mine, winner_subs, winner_name, subs_of):
    """Replace the subrecords `subs_of` in `mine` by the winner's."""
    new = [(t, patch.carry(rt, t, v, winner_name)) for t, v in winner_subs if t in subs_of]
    return place(mine, new, winner_subs, subs_of)


def merge_struct(rt, sub, m, wv, earlier):
    """Member by member: the winner's member where the merged plugin's equals an earlier holder's."""
    out = bytearray(m)
    notes = []
    mm, ww = members(rt, sub, m), members(rt, sub, wv)
    em = [members(rt, sub, e) for e in earlier if e is not None]
    em = [e for e in em if e is not None]
    names = MEMBER_NAMES.get((rt, sub))
    for i, (o, n, mode, mask) in enumerate(STRUCTS[(rt, sub)]):
        if mode == "mine" or mm[i] == ww[i]:
            continue
        if mode == "bits":
            own = (1 << (8 * n)) - 1
            for e in em:
                own &= mm[i] ^ e[i]
            own |= mask
            value = (ww[i] & ~own) | (mm[i] & own)
        else:
            value = ww[i] if any(e[i] == mm[i] for e in em) else mm[i]
        if value != mm[i]:
            out[o:o + n] = value.to_bytes(n, "little")
            label = names[i] if names else "member %d" % i
            if rt == NPC and sub == b"DNAM" and i >= 14:
                label += " offset"
            if (rt, sub, i) in FLOAT_MEMBERS:
                notes.append("%s %g -> %g" % (label, struct.unpack("<f", mm[i].to_bytes(4, "little"))[0],
                                              struct.unpack("<f", value.to_bytes(4, "little"))[0]))
            elif mode == "bits":
                notes.append(("%s %08X -> %08X" if n == 4 else "%s %04X -> %04X") % (label, mm[i], value))
            else:
                notes.append("%s %d -> %d" % (label, mm[i], value))
    return bytes(out), notes


def build_record(w, patch, rt, key, mine_subs, chain, report):
    """The patched subrecords of one record, or None when nothing changes. `chain`: [(plugin, ordered subs)]."""
    m = as_fields(mine_subs)
    winner_name, winner_subs = chain[-1]
    wf = as_fields(winner_subs)
    earlier = [(n, as_fields(s)) for n, s in chain[:-1]]
    result = list(mine_subs)
    notes, kept, unhandled = [], [], []

    def S(sub, f, owner):
        return sem(w, rt, sub, f.get(sub), owner)

    def is_old(sub):
        mv = S(sub, m, w.new_name)
        return any(S(sub, f, n) == mv for n, f in earlier)

    done = set()
    if rt == NPC:
        # the inventory, with the condition data of each item
        mu, wu = units(w, mine_subs, w.new_name), units(w, winner_subs, winner_name)
        eu = [units(w, s, n) for n, s in chain[:-1]]
        done |= {b"CNTO", b"COED"}
        if unit_sem(mu) != unit_sem(wu):
            if any(unit_sem(e) == unit_sem(mu) for e in eu):
                result = take_field(patch, rt, result, winner_subs, winner_name, {b"CNTO", b"COED"})
                notes.append("CNTO: the winner's whole inventory (%s)" % winner_name)
            else:
                mc, wc = Counter(), Counter()
                for k, c, _, _, _ in mu:
                    mc[k] += c
                for k, c, _, _, _ in wu:
                    wc[k] += c
                ecs = []
                for e in eu:
                    ec = Counter()
                    for k, c, _, _, _ in e:
                        ec[k] += c
                    ecs.append(ec)
                change = {}
                for k in sorted(set(mc) | set(wc), key=repr):
                    if mc[k] == wc[k] or not any(ec[k] == mc[k] for ec in ecs):
                        continue
                    worn = w.gives_worn(k)
                    if worn is False:
                        change[k] = wc[k]
                    else:
                        kept.append("CNTO: %s stays x%d (the winner %s has x%d; %s)" % (
                            w.name(k), mc[k], winner_name, wc[k],
                            "worn" if worn else "its type is not known"))
                if change:
                    new = []
                    for k, c, _, raw, coed in mu:
                        if k in change:
                            continue
                        new.append((b"CNTO", raw))
                        if coed is not None:
                            new.append((b"COED", coed))
                    for k, c, _, raw, coed in wu:
                        if k in change and change[k] != 0:
                            new.append((b"CNTO", patch.carry(rt, b"CNTO", raw, winner_name)))
                            if coed is not None:
                                new.append((b"COED", patch.carry(rt, b"COED", coed, winner_name)))
                    result = place(result, new, winner_subs, {b"CNTO", b"COED"})
                    notes.append("CNTO: " + ", ".join("%s x%d -> x%d" % (w.name(k), mc[k], v)
                                                      for k, v in change.items()) + " (%s)" % winner_name)
        # the other fields
        for sub in sorted(set(m) | set(wf)):
            if sub in done or sub == b"EDID":
                continue
            mv, wv = S(sub, m, w.new_name), S(sub, wf, winner_name)
            if mv == wv:
                continue
            if sub in LOOK_NPC:
                continue
            if (rt, sub) in MEMBERWISE and mv is not None and wv is not None and len(m[sub]) == 1 \
                    and members(rt, sub, m[sub][0]) is not None and members(rt, sub, wf[sub][0]) is not None:
                new, ns = merge_struct(rt, sub, m[sub][0], wf[sub][0],
                                       [f.get(sub, (None,))[0] for _, f in earlier])
                if ns:
                    result = [(t, new if t == sub else v) for t, v in result]
                    notes.append("%s: %s (%s)" % (sub.decode(), ", ".join(ns), winner_name))
                continue
            if is_old(sub):
                result = take_field(patch, rt, result, winner_subs, winner_name, {sub})
                notes.append("%s: the winner's (%s)" % (sub.decode(), winner_name))
            elif sub == b"PKID" and earlier and S(sub, earlier[0][1], earlier[0][0]) != wv:
                own = [k for k, _ in mv if k[0] == w.new_name] if mv else []
                if own:
                    raise Stop("%s: both changed the packages and the plugin adds its own" % w.name(key))
                result = take_field(patch, rt, result, winner_subs, winner_name, {sub})
                notes.append("PKID: both changed the list; the winner's taken (%s)" % winner_name)
            elif earlier and S(sub, earlier[0][1], earlier[0][0]) != wv:
                kept.append("%s: the plugin's own change stays; %s changed it too" % (sub.decode(), winner_name))
    elif rt == ARMO:
        for label, group in ARMO_GROUPS:
            done |= set(group)
            gm = tuple(S(s, m, w.new_name) for s in group)
            gw = tuple(S(s, wf, winner_name) for s in group)
            if gm == gw:
                continue
            if w.loose is not None and group[0] in MODEL_SUBS and m.get(group[0]):
                mp, m_found = w.model_file(m[group[0]][0])
                if mp and not m_found:
                    wp, w_found = w.model_file(wf[group[0]][0]) if wf.get(group[0]) else (None, None)
                    if w_found:
                        result = take_field(patch, rt, result, winner_subs, winner_name, set(group))
                        notes.append("%s: the winner's (%s), %s; the plugin's file %s is in no enabled mod and "
                                     "no loaded archive" % (label, winner_name, wp, mp))
                        w.missing_taken.append((w.edids.get(key) or "%06X" % key[1], label, mp, wp))
                        continue
                    unhandled.append("%s: the plugin's file %s is in no enabled mod and no loaded archive, and "
                                     "the winner %s has %s" % (label, mp, winner_name,
                                                               "no model there" if wp is None else
                                                               "a missing file too, " + wp))
            if any(tuple(S(s, f, n) for s in group) == gm for n, f in earlier):
                result = take_field(patch, rt, result, winner_subs, winner_name, set(group))
                notes.append("%s: the winner's (%s)" % (label, winner_name))
            elif earlier and tuple(S(s, earlier[0][1], earlier[0][0]) for s in group) != gw:
                kept.append("%s: the plugin's own stays; %s changed it too" % (label, winner_name))
        for sub in sorted(set(m) | set(wf)):
            if sub in done or sub == b"EDID":
                continue
            mv, wv = S(sub, m, w.new_name), S(sub, wf, winner_name)
            if mv == wv:
                continue
            if (rt, sub) in MEMBERWISE and mv is not None and wv is not None and len(m[sub]) == 1 \
                    and members(rt, sub, m[sub][0]) is not None and members(rt, sub, wf[sub][0]) is not None:
                new, ns = merge_struct(rt, sub, m[sub][0], wf[sub][0],
                                       [f.get(sub, (None,))[0] for _, f in earlier])
                if ns:
                    result = [(t, new if t == sub else v) for t, v in result]
                    notes.append("%s: %s (%s)" % (sub.decode(), ", ".join(ns), winner_name))
                continue
            if is_old(sub):
                result = take_field(patch, rt, result, winner_subs, winner_name, {sub})
                notes.append("%s: the winner's (%s)" % (sub.decode(), winner_name))
            elif earlier and S(sub, earlier[0][1], earlier[0][0]) != wv:
                kept.append("%s: the plugin's own change stays; %s changed it too" % (sub.decode(), winner_name))
    else:
        allowed = {CREA: {b"BNAM"}, ACHR: {b"XESP", b"DATA"}, REFR: {b"XESP", b"DATA"}}.get(rt, set())
        for sub in sorted(set(m) | set(wf)):
            if sub == b"EDID":
                continue
            mv, wv = S(sub, m, w.new_name), S(sub, wf, winner_name)
            if mv == wv:
                continue
            if not is_old(sub):
                if earlier and S(sub, earlier[0][1], earlier[0][0]) != wv:
                    unhandled.append("%s: both changed it; the plugin's stays" % sub.decode())
                continue
            if sub in allowed:
                result = take_field(patch, rt, result, winner_subs, winner_name, {sub})
                notes.append("%s: the winner's (%s)" % (sub.decode(), winner_name))
            else:
                unhandled.append("%s: the winner's change (%s) is not carried; no rule for this field" % (
                    sub.decode(), winner_name))
    head = "%s %s:%06X %s" % (rt.decode(), w.shown.get(key[0], key[0]), key[1], w.edids.get(key, ""))
    if notes or kept or unhandled:
        report.append((head, notes, kept, unhandled))
    return result if notes else None


def own_fixes(w, own, health, report):
    """The merged plugin's own records the patch repairs: [(key, type, header, subs, offset)], in file order."""
    out = []
    for key, (rtype, header, subs, offset) in sorted(own.items(), key=lambda kv: kv[1][3]):
        headline = "%s %s:%06X %s" % (rtype.decode(), w.shown.get(key[0], key[0]), key[1], w.edids.get(key, ""))
        result = list(subs)
        if rtype == RACE:
            at = next((i for i, (t, v) in enumerate(subs) if t == b"DATA" and len(v) >= RACE_FLAGS_AT + 4), None)
            if at is None:
                continue
            data = subs[at][1]
            flags = struct.unpack_from("<I", data, RACE_FLAGS_AT)[0]
            if not flags & RACE_PLAYABLE:
                continue
            result[at] = (b"DATA", data[:RACE_FLAGS_AT] + struct.pack("<I", flags & ~RACE_PLAYABLE)
                          + data[RACE_FLAGS_AT + 4:])
            note = "DATA flags %08X -> %08X: not playable (a race made for one NPC, listed in the race menu)" % (
                flags, flags & ~RACE_PLAYABLE)
        else:
            at = next((i for i, (t, v) in enumerate(subs) if t == b"DATA" and len(v) >= 12), None)
            bmdt = next((v for t, v in subs if t == b"BMDT" and len(v) >= 5), None)
            if at is None or bmdt is None or not bmdt[4] & ARMO_NOT_PLAYABLE:
                continue
            data = subs[at][1]
            if struct.unpack_from("<i", data, 4)[0] != 0:
                continue
            result[at] = (b"DATA", data[:4] + struct.pack("<i", health) + data[8:])
            note = "DATA health 0 -> %d: a worn piece nobody can pick up, broken at health 0" % health
        out.append((key, rtype, header, result, offset))
        report.append((headline, [note], [], []))
    return out


def hands_for_outfit(w, patch, patched, wanted, sources, report):
    """Two hand add-ons and their list for the outfit, put into `patched`; the outfit's record gets BIPL.

    Called after every other record is built, so the patch's master list is final: the new records' master
    index is its length.
    """
    own = len(patch.masters)
    form = lambda oid: (own << 24) | oid      # noqa: E731
    if HANDS_OUTFIT in patched:
        entry = patched[HANDS_OUTFIT]
        if len(entry) != 4:
            raise Stop("hands: the outfit's record is restored whole; the hands are not built for that")
        rtype, _, subs, offset = entry
        header = wanted[HANDS_OUTFIT][1]
    elif HANDS_OUTFIT in wanted:
        rtype, header, subs, offset = wanted[HANDS_OUTFIT]
    else:
        raise Stop("hands: the merged plugin does not override the outfit 00107AF2")
    types = [t for t, _ in subs]
    if rtype != ARMO or b"BIPL" in types or types.count(b"REPL") != 1 or b"ETYP" not in types \
            or types.index(b"ETYP") != types.index(b"REPL") + 1:
        raise Stop("hands: the outfit's record is not as designed (an ARMO with REPL then ETYP and no BIPL)")
    at = types.index(b"REPL") + 1
    outfit = subs[:at] + [(b"BIPL", struct.pack("<I", form(HANDS_LIST[1])))] + subs[at:]
    patched[HANDS_OUTFIT] = (ARMO, pack_record(header, outfit), outfit, offset)

    found = []
    for edid, oid, src in HANDS_ADDONS:
        if src not in sources:
            raise Stop("hands: no active plugin before the place holds ARMA %06X" % src[1])
        holder, subs, header = sources[src]
        types = [t for t, _ in subs]
        extra = [t.decode() for t in types if t not in HANDS_ARMA_FIELDS]
        if extra or any(types.count(t) != 1 for t in (b"EDID", b"FULL", b"MODL", b"MOD3")):
            raise Stop("hands: ARMA %06X of %s has other fields than designed (%s)" % (
                src[1], holder, ", ".join(extra) or "a field twice or missing"))
        new = {b"EDID": edid.encode() + b"\0", b"FULL": edid.encode() + b"\0", b"MOD3": HANDS_FEMALE_MODEL + b"\0"}
        result = [(t, new.get(t, v)) for t, v in subs]
        for t in (b"MODL", b"MOD3"):
            v = next(v for tt, v in result if tt == t)
            if w.loose is None:         # the plugin is not active in the profile: its mods may be off
                found.append((d1_paths.norm(v.split(b"\0")[0].decode("cp1252"), "meshes"), None))
                continue
            path, ok = w.model_file(v)
            if not ok:
                raise Stop("hands: %s %s %s is in no enabled mod and no loaded archive" % (edid, t.decode(), path))
            found.append((path, ok))
        key = (patch.name, oid)
        w.edids[key] = edid
        patched[key] = (ARMA, pack_record(header, result, form(oid)), result)
        report.append(("ARMA %s:%06X %s (new)" % (patch.name, oid, edid),
                       ["a copy of %s %s, female model %s" % (holder, w.name(src), HANDS_FEMALE_MODEL.decode())],
                       [], []))
    key = (patch.name, HANDS_LIST[1])
    w.edids[key] = HANDS_LIST[0]
    lst = [(b"EDID", HANDS_LIST[0].encode() + b"\0")] + [(b"LNAM", struct.pack("<I", form(oid)))
                                                         for _, oid, _ in HANDS_ADDONS]
    # the header's version fields as the game's add-on has them
    patched[key] = (FLST, pack_record(FLST + sources[HANDS_ADDONS[0][2]][2][4:24], lst, form(HANDS_LIST[1])), lst)
    report.append(("FLST %s:%06X %s (new)" % (patch.name, HANDS_LIST[1], HANDS_LIST[0]),
                   ["the two hand add-ons, right then left"], [], []))
    note = "BIPL: %s, hands for a man (the plugin's own fix)" % HANDS_LIST[0]
    head = "ARMO %s:%06X " % (w.shown.get(HANDS_OUTFIT[0], HANDS_OUTFIT[0]), HANDS_OUTFIT[1])
    entry = next((e for e in report if e[0].startswith(head)), None)
    if entry is not None:
        entry[1].append(note)
    else:
        report.append((head + w.edids.get(HANDS_OUTFIT, ""), [note], [], []))
    return found


def pack_subs(subs):
    out = bytearray()
    for t, v in subs:
        if len(v) > 0xFFFF:
            out += b"XXXX" + struct.pack("<HI", 4, len(v)) + t + struct.pack("<H", 0) + v
        else:
            out += t + struct.pack("<H", len(v)) + v
    return bytes(out)


def pack_record(header, subs, form_id=None):
    body = pack_subs(subs)
    rtype = header[:4]
    flags = struct.unpack_from("<I", header, 8)[0] & ~0x00040000
    fid = struct.unpack_from("<I", header, 12)[0] if form_id is None else form_id
    return rtype + struct.pack("<III", len(body), flags, fid) + header[16:24] + body


def tree(data, start, end):
    """Records and groups of a plugin: ("R", offset, total size) and ("G", header, children)."""
    out = []
    pos = start
    while pos + 24 <= end:
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if data[pos:pos + 4] == b"GRUP":
            out.append(("G", data[pos:pos + 24], tree(data, pos + 24, pos + size)))
            pos += max(size, 24)
        else:
            out.append(("R", pos, 24 + size))
            pos += 24 + size
    return out


def render(data, nodes, replace, counter):
    """The groups that hold a replaced record, with the CELL or WRLD record each cell or world group hangs on."""
    out = bytearray()
    for i, node in enumerate(nodes):
        if node[0] == "R":
            if node[1] in replace:
                out += replace[node[1]]
                counter[0] += 1
            continue
        inner = render(data, node[2], replace, counter)
        if not inner:
            continue
        gtype = struct.unpack_from("<I", node[1], 12)[0]
        if gtype in (1, 6) and i > 0 and nodes[i - 1][0] == "R" and nodes[i - 1][1] not in replace \
                and data[nodes[i - 1][1]:nodes[i - 1][1] + 4] in (b"CELL", b"WRLD"):
            out += data[nodes[i - 1][1]:nodes[i - 1][1] + nodes[i - 1][2]]
            counter[0] += 1
        out += b"GRUP" + struct.pack("<I", 24 + len(inner)) + node[1][8:24] + inner
        counter[0] += 1
    return bytes(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True)
    ap.add_argument("--profile", required=True)
    ap.add_argument("--plugin", required=True, help="the merged plugin's file")
    ap.add_argument("--after", help="the active plugin the merged one will load right after, when it is not "
                                    "in the profile yet")
    ap.add_argument("--out", required=True, help="the patch plugin to write")
    ap.add_argument("--report")
    ap.add_argument("--restore-npc", nargs="*", default=[], metavar="EditorID",
                    help="NPCs that get the winner's whole record back")
    ap.add_argument("--restore-armor", nargs="*", default=[], metavar="EditorID",
                    help="armors that get the winner's whole record back")
    ap.add_argument("--worn-piece-health", type=int, default=1000, metavar="N",
                    help="health for the plugin's own worn pieces that have 0 (default 1000)")
    ap.add_argument("--no-own-fixes", action="store_true",
                    help="leave the merged plugin's own races and worn pieces as they are")
    ap.add_argument("--max-missing-models", type=int, default=5, metavar="N",
                    help="stop when more than N model groups of the plugin's game records name a file that is "
                         "not in the profile (default 5)")
    a = ap.parse_args()
    try:
        run(a)
    except Stop as e:
        sys.exit("stopped: %s" % e)


def run(a):
    w = World(a.mo2, a.profile, a.plugin, a.after)
    out_path = Path(a.out)
    patch = Patch(w, out_path.name)
    new = w.new_data

    # the merged plugin's records that override a master's
    wanted = {}          # key -> (type, header, ordered subs, offset)
    own = {}             # the same for the merged plugin's own races and armors
    tops_order = []
    for top, rtype, flags, form_id, offset, size in eo.walk(new):
        if rtype == b"TES4":
            continue
        if top not in tops_order:
            tops_order.append(top)
        key = w.key(form_id, w.new_name)
        body = eo.body_of(new, flags, offset, size)
        if key[0] == w.new_name:
            w.types[key] = rtype
            w.edids[key] = er.edid(body)
            if rtype == LVLI:
                w.lvli[key] = [w.key(struct.unpack_from("<I", v, 4)[0], w.new_name)
                               for t, v in er.subrecords(body) if t == b"LVLO" and len(v) >= 8]
            if rtype in (RACE, ARMO):
                own[key] = (rtype, new[offset - 24:offset], ordered(body), offset - 24)
            continue
        wanted[key] = (rtype, new[offset - 24:offset], ordered(body), offset - 24)

    # the holders before the place, and the type and editor ID of every form outside cells
    chains = defaultdict(list)
    hand_sources = {}    # the game's hand add-ons: key -> (holder, ordered subs, header) of the last holder
    for name in w.before:
        path = er.find_plugin(w.mo2, w.mods, name)
        if path is None:
            raise Stop("the file of the active plugin %s was not found" % name)
        data = path.read_bytes()
        w.masters[name.lower()] = [m.lower() for m in er.header(data)]
        for top, rtype, flags, form_id, offset, size in eo.walk(data):
            if rtype == b"TES4" or top in SKIP_TOPS:
                continue
            in_cells = top in (b"CELL", b"WRLD")
            key = w.key(form_id, name)
            if in_cells and key not in wanted:
                continue
            body = eo.body_of(data, flags, offset, size)
            if not in_cells:
                w.types[key] = rtype
                w.edids[key] = er.edid(body)
                if rtype == LVLI:
                    w.lvli[key] = [w.key(struct.unpack_from("<I", v, 4)[0], name)
                                   for t, v in er.subrecords(body) if t == b"LVLO" and len(v) >= 8]
            if key in wanted:
                chains[key].append((name, ordered(body), data[offset - 24:offset]))
            if rtype == ARMA and any(key == src for _, _, src in HANDS_ADDONS):
                hand_sources[key] = (name, ordered(body), data[offset - 24:offset])     # the last holder wins

    if w.active_here:
        w.read_files()
    restore = {NPC: {e.lower() for e in a.restore_npc}, ARMO: {e.lower() for e in a.restore_armor}}
    found_restore = set()
    report = []
    patched = {}         # key -> (type, record bytes, expected ordered subs)
    not_patched_types = Counter()
    for key, (rtype, header, mine, offset) in sorted(wanted.items(), key=lambda kv: (kv[1][0], kv[0])):
        chain = chains.get(key)
        if not chain:
            continue
        if rtype in (ACHR, REFR):
            w.edids.setdefault(key, er.edid(pack_subs(mine)))
        edid = w.edids.get(key, "")
        if edid.lower() in restore.get(rtype, ()):
            found_restore.add((rtype, edid.lower()))
            name, subs, whead = chain[-1]
            for t, _ in subs:
                if t not in KIND[rtype]:
                    raise Stop("%s: no layout for %s %s; the record cannot be restored" % (
                        edid, rtype.decode(), t.decode()))
            result = [(t, patch.carry(rtype, t, v, name)) for t, v in subs]
            patched[key] = (rtype, pack_record(whead, result, patch.fid(key)), result)
            report.append(("%s %s:%06X %s" % (rtype.decode(), w.shown.get(key[0], key[0]), key[1], edid),
                           ["the whole record of the winner %s (asked for with --restore-%s)" % (
                               name, "npc" if rtype == NPC else "armor")], [], []))
            continue
        if rtype not in (NPC, ARMO, CREA, ACHR, REFR):
            mf, wf = as_fields(mine), as_fields(chain[-1][1])
            lost = [s.decode() for s in sorted(set(mf) | set(wf))
                    if mf.get(s) != wf.get(s) and any(as_fields(c[1]).get(s) == mf.get(s) for c in chain[:-1])]
            both = [s.decode() for s in sorted(set(mf) | set(wf))
                    if mf.get(s) != wf.get(s) and s.decode() not in lost
                    and as_fields(chain[0][1]).get(s) != wf.get(s)]
            if lost or both:
                not_patched_types[rtype.decode()] += 1
                report.append(("%s %s:%06X %s" % (rtype.decode(), w.shown.get(key[0], key[0]), key[1], edid), [], [],
                               ["no rule for this record type; by bytes, older than the winner %s: %s; changed by "
                                "both: %s" % (chain[-1][0], ", ".join(lost) or "none", ", ".join(both) or "none")]))
            continue
        result = build_record(w, patch, rtype, key, mine, [(n, s) for n, s, _ in chain], report)
        if result is not None:
            patched[key] = (rtype, pack_record(header, result), result, offset)
    missing = sorted("%s %s" % (rt.decode(), e) for rt, names in restore.items() for e in names
                     if (rt, e) not in found_restore)
    if missing:
        raise Stop("--restore-npc, --restore-armor: not a record of that type the plugin overrides: %s" % (
            ", ".join(missing)))

    # the merged plugin's own races and worn pieces
    own_count = Counter()
    if not a.no_own_fixes:
        own_index = len(w.masters[w.new_name])
        if patch.masters.index(w.new_name) != own_index:
            raise Stop("the merged plugin is not at its own index in the patch's master list")
        for key, rtype, header, result, offset in own_fixes(w, own, a.worn_piece_health, report):
            if struct.unpack_from("<I", header, 12)[0] >> 24 != own_index:
                raise Stop("%s: an own record with another master index" % w.name(key))
            patched[key] = (rtype, pack_record(header, result), result, offset)
            own_count[rtype.decode()] += 1
        # last: the new records take the patch's own master index, the length of its final master list
        hand_files = hands_for_outfit(w, patch, patched, wanted, hand_sources, report)
    else:
        hand_files = None
    if len(w.missing_taken) > a.max_missing_models:
        raise Stop("%d model groups of the plugin name a file that is in no enabled mod and no loaded archive "
                   "(--max-missing-models %d); is a mod of the plugin unticked? The first: %s" % (
                       len(w.missing_taken), a.max_missing_models,
                       "; ".join("%s %s" % (e, p) for e, _, p, _ in w.missing_taken[:5])))

    # the file
    counter = [0]
    groups = bytearray()
    nodes = tree(new, 0, len(new))
    by_offset = {v[3]: v[1] for v in patched.values() if len(v) == 4}
    restored = [v for v in patched.values() if len(v) == 3]     # and the new records: at the end of their group
    for node in nodes:
        if node[0] != "G":
            continue
        label = node[1][8:12]
        if label in (b"CELL", b"WRLD"):
            inner = render(new, node[2], by_offset, counter)
        else:
            inner = bytearray()
            for child in node[2]:
                if child[0] == "R" and child[1] in by_offset:
                    inner += by_offset[child[1]]
                    counter[0] += 1
            for rtype, rec, _ in restored:
                if rtype == label:
                    inner += rec
                    counter[0] += 1
        if inner:
            groups += b"GRUP" + struct.pack("<I", 24 + len(inner)) + node[1][8:24] + bytes(inner)
            counter[0] += 1
    for rtype in sorted({v[0] for v in restored}):
        if not any(n[0] == "G" and n[1][8:12] == rtype for n in nodes):
            raise Stop("the plugin has no %s group" % rtype.decode())
    if counter[0] == 0:
        raise Stop("nothing to patch")

    old_size = struct.unpack_from("<I", new, 4)[0]
    hedr = next(v for t, v in er.subrecords(new[24:24 + old_size]) if t == b"HEDR")
    next_id = NEXT_OBJECT_ID if hand_files is None else HANDS_LIST[1] + 1
    tes4 = [(b"HEDR", hedr[:4] + struct.pack("<II", counter[0], next_id)),
            (b"CNAM", b"mash-ups, tools/dragbody_patch.py\0"),
            (b"SNAM", b"Puts back the values other plugins of this profile changed in records that "
                      b"DragbodyMerge.esp overrides. Generated; do not edit.\0")]
    for mname in patch.masters:
        tes4.append((b"MAST", w.shown.get(mname, mname).encode("cp1252") + b"\0"))
        tes4.append((b"DATA", b"\0" * 8))
    body = pack_subs(tes4)
    head = b"TES4" + struct.pack("<III", len(body), 0, 0) + new[16:24]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(head + body + bytes(groups))

    # read the file back
    data = out_path.read_bytes()
    back_masters = [m.lower() for m in er.header(data)]
    if back_masters != patch.masters:
        raise Stop("check: the masters read back differ")
    for mname in back_masters:
        if mname not in [p.lower() for p in w.before] and mname != w.new_name:
            raise Stop("check: master %s is not active before the place" % mname)

    def spans(start, end):
        pos = start
        while pos < end:
            if pos + 24 > end:
                raise Stop("check: a record header runs past its group at %d" % pos)
            size = struct.unpack_from("<I", data, pos + 4)[0]
            if data[pos:pos + 4] == b"GRUP":
                if size < 24 or pos + size > end:
                    raise Stop("check: a group's size is wrong at %d" % pos)
                spans(pos + 24, pos + size)
                pos += size
            else:
                if pos + 24 + size > end:
                    raise Stop("check: a record runs past its group at %d" % pos)
                pos += 24 + size
    spans(0, len(data))
    seen = 0
    w.masters[patch.name] = back_masters
    for top, rtype, flags, form_id, offset, size in eo.walk(data):
        if rtype == b"TES4":
            continue
        key = w.key(form_id, patch.name)
        if key not in patched:
            if rtype in (b"CELL", b"WRLD"):
                continue
            raise Stop("check: an unexpected record %s %08X" % (rtype.decode(), form_id))
        expected = patched[key][2]
        got = ordered(eo.body_of(data, flags, offset, size))
        if got != expected:
            raise Stop("check: %s reads back differently" % w.name(key))
        # every form ID the record names must be a form of a master before the place, or of the merged plugin
        for t, v in got:
            kind = KIND.get(rtype, {}).get(t)
            ids = []
            if kind == "fid" and len(v) >= 4:
                ids = [struct.unpack_from("<I", v)[0]]
            elif kind == "alt":
                ids = [f for _, f, _ in alt_entries(v)]
            elif kind == "coed" and len(v) >= 4:
                ids = [struct.unpack_from("<I", v)[0]]
            for f in ids:
                if f and (f >> 24) >= len(back_masters) and (
                        (f >> 24) != len(back_masters) or (patch.name, f & 0xFFFFFF) not in patched):
                    raise Stop("check: %s %s names a form of the patch that it does not hold" % (
                        w.name(key), t.decode()))
        if rtype == FLST:
            for t, v in got:
                if t == b"LNAM" and (struct.unpack_from("<I", v)[0] >> 24 != len(back_masters) or
                                     (patch.name, struct.unpack_from("<I", v)[0] & 0xFFFFFF) not in patched):
                    raise Stop("check: %s names a form that is not the patch's own" % w.name(key))
        seen += 1
    if seen != len(patched):
        raise Stop("check: %d records read back, %d written" % (seen, len(patched)))

    by_type = Counter(v[0].decode() for v in patched.values())
    lines = ["patch: %s (%d bytes)" % (out_path.name, len(data)),
             "for: %s, placed %s" % (w.new_path.name, w.place_text),
             "masters: %s" % ", ".join(w.shown.get(mn, mn) for mn in patch.masters),
             "records: %s" % ", ".join("%s %d" % kv for kv in sorted(by_type.items())),
             "record types with a difference and no rule: %s" % (
                 ", ".join("%s %d" % kv for kv in sorted(not_patched_types.items())) or "none"),
             "model files: %s" % (
                 "not looked up (the plugin is not active in the profile)" if w.loose is None else
                 "%d model group(s) of the plugin's game records name a file that is in no enabled mod and no "
                 "loaded archive, the winner's taken (%d loose paths and %d archives read)" % (
                     len(w.missing_taken), len(w.loose), w.bsa_count)),
             "the plugin's own records: %s" % (
                 "left as they are (--no-own-fixes)" if a.no_own_fixes else
                 "%d race(s) no longer playable, %d worn piece(s) with health 0 set to %d" % (
                     own_count["RACE"], own_count["ARMO"], a.worn_piece_health)),
             "hands for a man in the outfit 00107AF2: %s" % (
                 "left out (--no-own-fixes)" if hand_files is None else
                 "two add-ons and their list, own form IDs %08X-%08X; model files %s" % (
                     (len(back_masters) << 24) | HANDS_ADDONS[0][1], (len(back_masters) << 24) | HANDS_LIST[1],
                     ", ".join("%s %s" % (p, {True: "found", None: "not looked up"}[ok]) for p, ok in hand_files))),
             "read back: every record equals what was built, group sizes add up, %s" % (
                 "no form of the patch itself" if hand_files is None else
                 "the only forms of the patch itself are its three new records"),
             ""]
    n_kept = sum(1 for _, _, kept, _ in report if kept)
    for headline, notes, kept, unhandled in report:
        lines.append(headline + ("" if notes else "   (not in the patch)"))
        lines += ["  + " + n for n in notes]
        lines += ["  = " + n for n in kept]
        lines += ["  ! " + n for n in unhandled]
    lines.append("")
    lines.append("+ taken from the winner   = kept as the merged plugin has it   ! not handled")
    text = "\n".join(lines) + "\n"
    if a.report:
        Path(a.report).write_text(text, "utf-8")
    print("\n".join(lines[:10]))
    print("%d records in the patch, %d report entries, %d with a value kept on purpose" % (
        len(patched), len(report), n_kept))


if __name__ == "__main__":
    main()
