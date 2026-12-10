"""Count placed references (ACHR) that can lead to a rival base and carry an enable parent (XESP) in the profile's
winning record.

A rival base: an E line of NVCombat_Rivals.txt. An ACHR counts when its base (NAME) leads to a rival base: it is one,
or a leveled NPC list (LVLN) that holds one, or an NPC whose template (TPLT) leads to one, at any depth. Form IDs are
mapped to load order indexes through each plugin's masters.

The count is an upper bound for "can become a rival": which entry a template's list picks is decided in the game.

Until 2026-12-06 this tool did not follow templates and counted 176 references (136 with a parent). Most placed gang
men have a templated NPC as base (Gage's 001629A7 has 001689C3), so that count left 596 references out.

    python tools/f7_enable_parents.py <mo2> <profile> <NVCombat_Rivals.txt> [--near N] [reference ID ...]

Each reference ID given (hex) is printed with its winning plugin, base, parent and bands, and (since 2026-12-06, for
F7 version 35's take) its cell, worldspace and position. With --near N each given reference is followed by every
placed reference that leads to a rival base within N units of it (the same worldspace for an exterior, the same cell
for an interior), and by every placed reference that has the same enable parent, each with its parent.

The cell and worldspace come from the winning plugin's groups: a cell's children group (types 6, 8, 9, 10) names
the cell, a world's children group (type 1) the worldspace. An exterior reference stored in the world's persistent
cell has that cell; its position says where it stands.
"""
import math
import struct
import sys
import zlib
from collections import Counter
sys.path.insert(0, r"D:\Projects\New Vegas Mods\mash-ups\tools")
import esp_records as er

mo2, profile, table = sys.argv[1], sys.argv[2], sys.argv[3]
rest = sys.argv[4:]
near = None
if "--near" in rest:
    i = rest.index("--near")
    near = float(rest[i + 1])
    rest = rest[:i] + rest[i + 2:]
show = [int(x, 16) for x in rest]
WANT = {b"ACHR", b"LVLN", b"NPC_", b"CELL", b"WRLD"}


def walk(data, start, end, ctx=(None, None)):
    """Yields (type, flags, local form ID, body, (local cell ID, local world ID)) of the wanted records."""
    pos = start
    while pos + 24 <= end:
        rtype = data[pos:pos + 4]
        size, flags, fid = struct.unpack_from("<III", data, pos + 4)
        if rtype == b"GRUP":
            label, gtype = struct.unpack_from("<II", data, pos + 8)
            sub = ctx
            if gtype == 1:
                sub = (None, label)
            elif gtype in (6, 8, 9, 10):
                sub = (label, ctx[1])
            yield from walk(data, pos + 24, pos + size, sub)
            pos += size
            continue
        if rtype in WANT:
            body = data[pos + 24:pos + 24 + size]
            if flags & 0x00040000:
                try:
                    body = zlib.decompress(body[4:])
                except zlib.error:
                    body = b""
            yield rtype, flags, fid, body, ctx
        pos += 24 + size


mods = er.mod_order(mo2, profile)
order = er.active_plugins(mo2, profile)
index_of = {n.lower(): i for i, n in enumerate(order)}

rival = set()
band_of = {}
for ln in open(table, encoding="utf-8"):
    p = ln.rstrip("\n").split("\t")
    if p[0] == "E" and p[1].lower() in index_of:
        fid = (index_of[p[1].lower()] << 24) | int(p[2], 16)
        rival.add(fid)
        band_of[fid] = p[3]

achr = {}     # global id -> (plugin index, base, xesp parent or None, flags of xesp, deleted)
lvln = {}     # global id -> set of entries
tplt = {}     # NPC global id -> its template (0 none), from the winning record
kind = {}     # global id -> record type of a base
where = {}    # ACHR global id -> (cell, world, (x, y, z)) from the winning record
cells = {}    # CELL global id -> (editor ID, interior, grid (x, y) or None)
worlds = {}   # WRLD global id -> editor ID
for li, name in enumerate(order):
    path = er.find_plugin(mo2, mods, name)
    if path is None:
        continue
    data = path.read_bytes()
    masters = er.header(data)
    remap = [index_of.get(m.lower(), 0xFE) for m in masters] + [li]

    def g(fid):
        hi = fid >> 24
        return (remap[hi] << 24 | (fid & 0xFFFFFF)) if hi < len(remap) else fid

    for rtype, flags, fid, body, ctx in walk(data, 0, len(data)):
        gid = g(fid)
        if rtype == b"CELL":
            ed, interior, grid = er.edid(body), False, None
            for t, v in er.subrecords(body):
                if t == b"DATA" and len(v) >= 1:
                    interior = bool(v[0] & 1)
                elif t == b"XCLC" and len(v) >= 8:
                    grid = struct.unpack_from("<ii", v)
            cells[gid] = (ed, interior, grid)
            continue
        if rtype == b"WRLD":
            worlds[gid] = er.edid(body)
            continue
        if rtype == b"LVLN":
            ents = set()
            for t, v in er.subrecords(body):
                if t == b"LVLO" and len(v) >= 8:
                    ents.add(g(struct.unpack_from("<I", v, 4)[0]))
            lvln[gid] = ents
            kind[gid] = "LVLN"
            continue
        if rtype == b"NPC_":
            tp = 0
            for t, v in er.subrecords(body):
                if t == b"TPLT" and len(v) >= 4:
                    tp = g(struct.unpack_from("<I", v)[0])
            tplt[gid] = tp
            kind[gid] = "NPC_"
            continue
        base = parent = pflags = pos = None
        for t, v in er.subrecords(body):
            if t == b"NAME":
                base = g(struct.unpack_from("<I", v)[0])
            elif t == b"XESP":
                parent = g(struct.unpack_from("<I", v)[0])
                pflags = struct.unpack_from("<I", v, 4)[0]
            elif t == b"DATA" and len(v) >= 12:
                pos = struct.unpack_from("<fff", v)
        achr[gid] = (li, base, parent, pflags, bool(flags & 0x20))
        where[gid] = (g(ctx[0]) if ctx[0] is not None else None, g(ctx[1]) if ctx[1] is not None else None, pos)


def leaves(fid, seen=None, depth=0):
    """The rival bases a base can lead to."""
    seen = seen if seen is not None else set()
    if fid in seen or depth > 10:
        return set()
    seen.add(fid)
    out = {fid} if fid in rival else set()
    for e in lvln.get(fid, ()):
        out |= leaves(e, seen, depth + 1)
    if tplt.get(fid):
        out |= leaves(tplt[fid], seen, depth + 1)
    return out


rows = []     # (id, plugin index, base, parent, parent flags, how the base leads there, bands)
for gid, (li, base, parent, pflags, deleted) in achr.items():
    if deleted or base is None:
        continue
    lv = leaves(base)
    if not lv:
        continue
    how = "E base" if base in rival else ("list" if base in lvln else "template")
    rows.append((gid, li, base, parent, pflags, how, sorted({band_of[x] for x in lv})))

par = [r for r in rows if r[3] is not None]
print("rival bases (E lines): %d; leveled lists: %d; NPC records: %d (with a template: %d)" % (
    len(rival), len(lvln), len(tplt), sum(1 for v in tplt.values() if v)))
print("placed references that lead to a rival base (winning ACHR, not deleted): %d; with an enable parent: %d; "
      "without: %d" % (len(rows), len(par), len(rows) - len(par)))
print("by the way the base leads there, all / with a parent:",
      {h: (sum(1 for r in rows if r[5] == h), sum(1 for r in par if r[5] == h)) for h in ("E base", "list", "template")})
print("winning plugin of those with a parent:", dict(Counter(order[r[1]] for r in par).most_common()))
print("plugin of the parent:",
      dict(Counter(order[r[3] >> 24] if (r[3] >> 24) < len(order) else "?" for r in par).most_common()))
print("winning plugin of those without a parent:", dict(Counter(order[r[1]] for r in rows if r[3] is None).most_common()))
bands_all, bands_par, bases_of = Counter(), Counter(), Counter(band_of.values())
for r in rows:
    for b in r[6]:
        bands_all[b] += 1
        bands_par[b] += r[3] is not None
print("by band, references / with a parent / rival bases of the band (a reference whose base can give two bands "
      "counts in both):", {b: (bands_all[b], bands_par[b], bases_of[b]) for b in sorted(bands_all)})
print("opposite flag among those with a parent: %d" % sum(1 for r in par if r[4] & 1))
bases = Counter(r[2] for r in rows)
print("distinct bases: %d; references whose base another placed reference also has: %d" % (
    len(bases), sum(n for n in bases.values() if n > 1)))
def place(gid):
    """The cell, worldspace and position of a placed reference, as text."""
    cell, world, pos = where.get(gid, (None, None, None))
    c = cells.get(cell)
    ctext = "cell %08X %s%s" % (cell, c[0] or "(no editor ID)", " (interior)" if c[1] else
                                " grid %s" % (c[2],) if c[2] is not None else "") if cell is not None and c else \
        "cell %s" % ("%08X (not read)" % cell if cell is not None else "?")
    wtext = " world %08X %s" % (world, worlds.get(world) or "?") if world is not None else ""
    ptext = " at (%.0f, %.0f, %.0f)" % pos if pos else " position not read"
    return ctext + wtext + ptext


def dist(a, b):
    """Units between two placed references in the same worldspace (exterior) or the same cell; None otherwise."""
    ca, wa, pa = where.get(a, (None, None, None))
    cb, wb, pb = where.get(b, (None, None, None))
    if not pa or not pb:
        return None
    if wa is not None or wb is not None:
        if wa != wb:
            return None
    elif ca != cb:
        return None
    return math.dist(pa, pb)


def row_text(r):
    return "%08X base %08X (%s, %s) parent %s%s bands %s (winner %s)" % (
        r[0], r[2], kind.get(r[2], "?"), r[5], "%08X" % r[3] if r[3] is not None else "none",
        " opposite" if r[3] is not None and r[4] & 1 else "", ",".join(r[6]), order[r[1]])


for want in show:
    hit = [r for r in rows if r[0] == want]
    if not hit:
        a = achr.get(want)
        print("  %08X: %s" % (want, "not a placed reference of the profile" if a is None else
                              "base %08X (%s) leads to no rival base; %s" % (a[1], kind.get(a[1], "?"), place(want))))
    for r in hit:
        print("  " + row_text(r))
        print("    " + place(r[0]))
    if near is None or want not in where:
        continue
    close = sorted((d, r) for r in rows for d in [dist(want, r[0])] if d is not None and d <= near and r[0] != want)
    print("  placed references that lead to a rival base within %.0f units of %08X: %d, %d of them without an enable "
          "parent" % (near, want, len(close), sum(1 for d, r in close if r[3] is None)))
    for d, r in close:
        print("    %5.0f units: %s; %s" % (d, row_text(r), place(r[0])))
    a = achr.get(want)
    if a and a[2] is not None:
        kids = sorted(gid for gid, v in achr.items() if v[2] == a[2] and not v[4])
        print("  placed references with the enable parent %08X (%s): %d" % (a[2], place(a[2]) if a[2] in where else
                                                                            "not an ACHR", len(kids)))
        for gid in kids:
            d = dist(want, gid)
            lead = "leads to a rival base" if any(r[0] == gid for r in rows) else "leads to no rival base"
            print("    %08X base %08X (%s) %s; %s; %s" % (gid, achr[gid][1], kind.get(achr[gid][1], "?"), lead, place(gid),
                                                    "%.0f units away" % d if d is not None else "elsewhere"))
