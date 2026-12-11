"""The texture swaps of the records that draw a glove model, and which of them get a copy of the shape.

    read_swaps(mo2, profile, models) -> {model: [record]}
    root_shapes(glove bytes) -> [(name, skin flag)] by the engine's 3D index
    variant_verdict(swap, shapes) -> '' when the build can copy the shape for the entry, else why not

An ARMA or ARMO record can give its model other textures (fields MODS, MO2S, MO3S, MO4S after MODL, MOD2,
MOD3, MOD4): a list of (3D name, texture set, 3D index). Read in the exe image (docs/feature-plan.md, G1, "The
swap, the texture swap a 1st file loses"):
- the engine applies an entry by its 3D index, not by its name (0x48AFE0, 0x48B130): the index counts the
  shapes of the loaded model depth first in child order, from 0;
- for a first-person file (<model>1st.nif) it applies none: the slot's model object is then a plain one that
  holds only the path (0x4ABAD0, 0x4AFA20, 0x4AC83B).
So build.py gives combine.py, per glove, the entries that get a second copy of the shape with the set's
textures (a "variant"), and the script shows that copy for the record in the slot. Used by build.py and
tools/g1_alt_textures.py. Reads the winning version of every ARMA, ARMO and TXST of the profile's active
plugins; files only.
"""
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "tools"))
import combine  # noqa: E402
from esp_records import active_plugins, edid, find_plugin, header, mod_order, records, subrecords, text  # noqa: E402

PAIRS = [(b"MODL", b"MODS"), (b"MOD2", b"MO2S"), (b"MOD3", b"MO3S"), (b"MOD4", b"MO4S")]
TEX_FIELDS = (b"TX00", b"TX01", b"TX02", b"TX03", b"TX04", b"TX05")


def entries(raw):
    """[(3D name, texture set's raw form ID, 3D index)] of a MODS-like field."""
    out, pos = [], 4
    for _ in range(struct.unpack_from("<I", raw, 0)[0]):
        n = struct.unpack_from("<I", raw, pos)[0]
        name = raw[pos + 4:pos + 4 + n].decode("cp1252", "replace")
        txst, index = struct.unpack_from("<Ii", raw, pos + 4 + n)
        out.append((name, txst, index))
        pos += 12 + n
    return out


def read_swaps(mo2: Path, profile: str, models):
    """{model: [record]} for the models given (lower case, forward slashes). A record: object (the low 24 bits
    of its form ID), type, edid, field, plugin (the one whose version wins) and swaps, a list of dicts with
    name, index, txst (editor ID), txst_id, tex ({field: path}) and flags (the set's DNAM as an int, None
    when the set is not found)."""
    mods = mod_order(mo2, profile)
    forms = {}                      # (origin plugin, object id) -> (type, editor id, fields, owners, plugin)
    for name in active_plugins(mo2, profile):
        path = find_plugin(mo2, mods, name)
        if path is None:
            continue
        data = path.read_bytes()
        owners = [m.lower() for m in header(data)] + [name.lower()]
        for want in (b"ARMA", b"ARMO", b"TXST"):
            for rtype, _flags, form_id, body in records(data, want=want):
                key = (owners[min(form_id >> 24, len(owners) - 1)], form_id & 0xFFFFFF)
                forms[key] = (rtype, edid(body), list(subrecords(body)), owners, name)

    out = {}
    for (_origin, obj), (rtype, eid, fields, owners, plugin) in forms.items():
        if rtype == b"TXST":
            continue
        f = dict(fields)
        for mod, alt in PAIRS:
            model = text(f.get(mod, b"")).lower().replace("\\", "/")
            if model not in models:
                continue
            swaps = []
            for sname, txst, index in entries(f[alt]) if alt in f else []:
                t = forms.get((owners[min(txst >> 24, len(owners) - 1)], txst & 0xFFFFFF))
                tf = dict(t[2]) if t else {}
                swaps.append({"name": sname, "index": index, "txst": t[1] if t else None, "txst_id": txst,
                              "tex": {k.decode(): text(tf[k]) for k in TEX_FIELDS if k in tf},
                              "flags": int.from_bytes(tf.get(b"DNAM", b"\0"), "little") if t else None})
            out.setdefault(model, []).append({"object": obj, "type": rtype.decode(), "edid": eid,
                                              "field": mod.decode(), "plugin": plugin, "swaps": swaps})
    return out


def root_shapes(buf: bytes):
    """[(name, skin flag)] of the root's shapes in child order: entry n is the engine's 3D index n, as long as
    every shape of the file is a child of the root (combine.py refuses a glove where one is not)."""
    f = combine.File(buf)
    kids, _ = combine.node_children(f.blocks[0])
    return [(f.name(k), combine.skin_flag(f, k)) for k in kids if k >= 0 and f.tname(k) in combine.GEOM]


def variant_verdict(swap, shapes):
    """'' when the build can copy the shape for this entry, else why not."""
    if swap["txst"] is None:
        return "texture set not found (the engine skips the entry)"
    if not 0 <= swap["index"] < len(shapes):
        return "no shape at that index (the engine swaps nothing)"
    if sorted(swap["tex"]) != ["TX00", "TX01"]:
        return "the set's fields are not TX00 and TX01 alone but " + ", ".join(sorted(swap["tex"])) + \
            " (how the engine fills a set from them was not read)"
    if swap["flags"]:
        return "the set has flags (%04X)" % swap["flags"]
    return ""


def variants_for(records_of_model, glove: bytes):
    """([(six hex digits, 3D index, TX00, TX01)], [line saying why an entry gets no variant]) for one glove.

    The six digits are the record's object ID (the low 24 bits of its form ID) in upper case: the slot's node
    is named `LeftHand <form ID>`, so they are the last six characters of that name whatever the load order."""
    shapes = root_shapes(glove)
    made, skipped = {}, []
    for u in records_of_model:
        for s in u["swaps"]:
            who = f"{u['type']} {u['object']:06X} {u['edid']} ({u['plugin']}), index {s['index']}"
            why = variant_verdict(s, shapes)
            if why:
                skipped.append(f"{who}: no variant, {why}")
                continue
            key = f"{u['object']:06X}"
            v = (key, s["index"], s["tex"]["TX00"], s["tex"]["TX01"])
            if key in made and made[key] != v:
                skipped.append(f"{who}: no variant, the record has two entries; only one shape is shown per record")
                continue
            made[key] = v
    return sorted(made.values()), skipped
