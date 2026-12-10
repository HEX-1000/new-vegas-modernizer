"""F10 roster, step 1: dump every NPC_ and CREA base of a profile's load order to a CSV and a summary.

usage:
    python tools/f10_roster.py [--mo2 <instance dir>] [--profile <name>] [--out <dir>]

Defaults: the copy `C:\\Modlists\\FNV Wild Card`, profile `[NoDelete] MU Hardcore Performance`,
output `reference/wildcard/f10/roster/`.

Reads files only (no game, no packages). Plugins come from `plugins.txt` in its order and are found through
`modlist.txt` (see esp_records.find_plugin). Form IDs are made global: load index of the plugin that defines the
record in the top byte (a plugin's own master numbers are remapped through its master list).

Template flags (ACBS offset 22) are mapped to field groups as the exe applies a template (read 2026-12-03 in the
image of 2026-11-25: TESNPC 0x604BA0, TESCreature 0x5FB450, each block gated by 0x47CD40(bit index)):
        0x01 traits     -> race, class (NPC +0x130 through 0x502430/0x601C70), creature type (CREA +0x12C),
                           combat style (likely: the vtable pair +0x188/+0x18C in the same block; not named)
        0x02 stats      -> level, calc range, SPECIAL, health, skills, creature combat skill (+0x12D) and damage
        0x04 factions   -> SNAM
        0x10 AI data    -> AIDT (aggression, confidence, assistance): TESAIForm only
        0x80 base data  -> name (FULL, +0xD0), ACBS flags under the mask 0x1060A20A (essential among them)
        0x100 inventory -> CNTO
The PC level mult flag (0x80) is not under the base data mask; it is read here with the stats group.
Choices made here that the heavy lane should confirm (nothing else is decided in this step):
  * A template that is a leveled list (LVLN, LVLC) gives the field "LVL:<editor id>" instead of a value.
  * "first faction" is the first SNAM of the effective faction source.
"""
import argparse
import collections
import csv
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402

CREATURE_TYPES = ["Animal", "Mutated Animal", "Mutated Insect", "Abomination", "Super Mutant", "Feral Ghoul",
                  "Robot", "Giant"]
SKILLS = ["Barter", "Big Guns", "Energy Weapons", "Explosives", "Lockpick", "Medicine", "Melee Weapons", "Repair",
          "Science", "Guns", "Sneak", "Speech", "Survival", "Unarmed"]
FLAG_NAMES = [(0x1, "traits"), (0x2, "stats"), (0x4, "factions"), (0x8, "spells"), (0x10, "aidata"),
              (0x20, "packages"), (0x40, "model"), (0x80, "basedata"), (0x100, "inventory"), (0x200, "script")]
SIMPLE = {b"NPC_", b"CREA", b"LVLN", b"LVLC", b"LVLI", b"CLAS", b"CSTY", b"FACT", b"RACE", b"WEAP", b"ARMO", b"SCPT"}
KEEP = SIMPLE | {b"CELL", b"WRLD"}
# Records read only for the form IDs they name (a quest, a dialogue line, a package or a script that names an actor).
SCAN = {b"QUST", b"DIAL", b"PACK", b"TERM"}
SCAN_TYPES = {b"QUST", b"INFO", b"PACK", b"TERM", b"SCPT"}
DELETED = 0x20


def u32(v, off=0):
    return struct.unpack_from("<I", v, off)[0] if len(v) >= off + 4 else 0


def walk_cells(data, start, end):
    """Yield (type, flags, formid, body) for CELL, WRLD, ACHR, ACRE in a CELL or WRLD top-level group."""
    pos = start
    while pos + 24 <= end:
        rtype = data[pos:pos + 4]
        size, flags, fid = struct.unpack_from("<III", data, pos + 4)
        if rtype == b"GRUP":
            yield from walk_cells(data, pos + 24, pos + size)
            pos += size
            continue
        if rtype in (b"CELL", b"WRLD", b"ACHR", b"ACRE"):
            body = data[pos + 24:pos + 24 + size]
            if flags & 0x00040000 and len(body) >= 4:
                import zlib
                try:
                    body = zlib.decompress(body[4:])
                except zlib.error:
                    body = b""
            yield rtype, flags, fid, body
        pos += 24 + size


def top_records(data):
    """Yield (type, flags, formid, body) of the wanted record types of a plugin file."""
    pos = 0
    while pos + 24 <= len(data):
        rtype = data[pos:pos + 4]
        size = struct.unpack_from("<I", data, pos + 4)[0]
        if rtype == b"GRUP":
            label = data[pos + 8:pos + 12]
            if label in SIMPLE:
                yield from er.records(data, pos + 24, pos + size)
            elif label in (b"CELL", b"WRLD"):
                yield from walk_cells(data, pos + 24, pos + size)
            elif label in SCAN:
                yield from er.records(data, pos + 24, pos + size)
        pos += size if rtype == b"GRUP" else 24 + size


def scan_refs(body, remap):
    """Form IDs a quest, dialogue line, package, terminal or script names: script references (SCRO), quest
    targets (QSTA), condition parameters and run-on references (CTDA; an integer parameter can come out as a form
    ID here, which only adds names), package locations and targets. Also the script lines that name confidence."""
    eid = ""
    targets = set()
    conf = []
    for t, v in er.subrecords(body):
        if t == b"EDID":
            eid = er.text(v)
        elif t in (b"SCRO", b"QSTA") and len(v) >= 4:
            targets.add(remap(u32(v)))
        elif t == b"CTDA" and len(v) >= 20:
            for off in (12, 16, 24):
                x = u32(v, off)
                if x:
                    targets.add(remap(x))
        elif t in (b"PLDT", b"PLD2", b"PTDT", b"PTD2") and len(v) >= 8:
            targets.add(remap(u32(v, 4)))
        elif t == b"SCTX" and b"confidence" in v.lower():
            for ln in v.decode("cp1252", "replace").splitlines():
                if "confidence" in ln.lower():
                    conf.append(ln.strip())
    targets.discard(0)
    return eid, targets, conf


class Rec:
    """One winning record, reduced to what the dump needs. Form IDs inside are global."""
    __slots__ = ("type", "flags", "edid", "full", "sub", "facs", "items", "lvlo", "plugin", "holders")


def parse(rtype, flags, body, remap):
    r = Rec()
    r.type = rtype.decode()
    r.flags = flags
    r.edid = r.full = ""
    r.sub = {}
    r.facs = []
    r.items = []
    r.lvlo = []
    for t, v in er.subrecords(body):
        if t == b"EDID":
            r.edid = er.text(v)
        elif t == b"FULL":
            r.full = er.text(v)
        elif t == b"SNAM" and rtype in (b"NPC_", b"CREA") and len(v) >= 5:
            r.facs.append((remap(u32(v)), v[4]))
        elif t == b"CNTO" and len(v) >= 8:
            r.items.append((remap(u32(v)), struct.unpack_from("<i", v, 4)[0]))
        elif t == b"LVLO" and len(v) >= 8:
            lvl = struct.unpack_from("<H", v, 0)[0]
            ref = remap(u32(v, 4))
            cnt = struct.unpack_from("<H", v, 8)[0] if len(v) >= 10 else 1
            r.lvlo.append((lvl, ref, cnt))
        else:
            r.sub.setdefault(t, v)
    for t in (b"CNAM", b"RNAM", b"ZNAM", b"TPLT", b"NAME", b"SCRI"):
        if t in r.sub and len(r.sub[t]) >= 4:
            r.sub[t] = struct.pack("<I", remap(u32(r.sub[t])))
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", default=r"C:\Modlists\FNV Wild Card")
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "reference" / "wildcard" / "f10" /
                                         "roster"))
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    plugins = er.active_plugins(a.mo2, a.profile)
    mods = er.mod_order(a.mo2, a.profile)
    index_of = {n.lower(): i for i, n in enumerate(plugins)}

    win = {}            # global form ID -> Rec (last plugin that holds it)
    holders = collections.defaultdict(list)   # global form ID -> plugin indexes, in load order
    refs = {}           # ref global ID -> (base, cell global ID, plugin index, seq)
    cells = {}          # cell global ID -> name
    scanned = {}        # quest / dialogue / package / terminal / script global ID -> (type, edid, targets, lines)
    seq = 0
    missing = []
    for pi, name in enumerate(plugins):
        path = er.find_plugin(a.mo2, mods, name)
        if path is None:
            missing.append(name)
            continue
        data = path.read_bytes()
        masters = er.header(data)
        mmap = [index_of.get(m.lower(), 0xFF) for m in masters]

        def remap(fid, mmap=mmap, pi=pi):
            top = fid >> 24
            return ((mmap[top] if top < len(mmap) else pi) << 24) | (fid & 0x00FFFFFF)

        cur_cell = 0
        cur_wrld = 0
        for rtype, flags, fid, body in top_records(data):
            if rtype == b"TES4":
                continue
            gid = remap(fid)
            if rtype == b"WRLD":
                cur_wrld = gid
                r = parse(rtype, flags, body, remap)
                win[gid] = r
                continue
            if rtype == b"CELL":
                cur_cell = gid
                r = parse(rtype, flags, body, remap)
                xclc = r.sub.get(b"XCLC")
                if r.edid or r.full:
                    nm = r.edid or r.full
                elif xclc and len(xclc) >= 8:
                    x, y = struct.unpack_from("<ii", xclc)
                    nm = "(%d,%d)" % (x, y)
                else:
                    nm = "(persistent)"
                w = win.get(cur_wrld)
                if w is not None and (xclc or not (r.edid or r.full)):
                    nm = "%s %s" % (w.edid or "WRLD", nm)
                cells[gid] = nm
                continue
            if rtype in (b"ACHR", b"ACRE"):
                seq += 1
                if flags & DELETED:
                    refs.pop(gid, None)
                    continue
                nm = None
                for t, v in er.subrecords(body):
                    if t == b"NAME":
                        nm = remap(u32(v))
                        break
                if nm is not None:
                    old = refs.get(gid)
                    refs[gid] = (nm, cur_cell, pi, old[3] if old else seq)
                continue
            if rtype in SCAN_TYPES:
                scanned[gid] = (rtype.decode(),) + scan_refs(body, remap)
                if rtype != b"SCPT":
                    continue
            elif rtype == b"DIAL":
                continue
            r = parse(rtype, flags, body, remap)
            r.plugin = pi
            win[gid] = r
            holders[gid].append(pi)
        print("%3d %s" % (pi, name), file=sys.stderr)

    def edid(g):
        r = win.get(g)
        if r is None:
            return "" if g == 0 else "%08X" % g
        return r.edid

    # Leveled lists: parents of every entry.
    parents = collections.defaultdict(list)    # child global ID -> [(list ID, min level)]
    for g, r in win.items():
        if r.type in ("LVLN", "LVLC") and not (r.flags & DELETED):
            for lvl, ref, _ in r.lvlo:
                parents[ref].append((g, lvl))

    # Who names what: a base (GetIsID, PlaceAtMe) or a placed reference (a quest's target, a script's reference).
    named_by = collections.defaultdict(set)    # global ID -> {"TYPE:edid"}
    for g, (rt, eid, targets, _) in scanned.items():
        for x in targets:
            named_by[x].add("%s:%s" % (rt, eid or "%08X" % g))
    ref_named = collections.defaultdict(set)   # base -> names of the scripts and quests that name its placed refs
    ref_count = collections.Counter()
    for ref, (base, _, _, _) in refs.items():
        if ref in named_by:
            ref_count[base] += 1
            ref_named[base] |= named_by[ref]
    with open(out / "confidence_scripts.txt", "w", encoding="utf-8") as f:
        f.write("Script lines that name confidence (type:edid <TAB> line), from QUST, INFO, PACK, TERM and SCPT\n")
        for g, (rt, eid, _, conf) in sorted(scanned.items(), key=lambda kv: kv[1][1]):
            for ln in conf:
                f.write("%s:%s\t%s\n" % (rt, eid or "%08X" % g, ln))

    placed = collections.defaultdict(list)     # base -> [(seq, cell)]
    for ref, (base, cell, pi, sq) in refs.items():
        placed[base].append((sq, cell))

    def reach(base):
        """Lists that can spawn base: direct {list: level} and indirect {list: level} (level = highest entry level
        on the best path)."""
        direct, indirect = {}, {}
        frontier = [(base, 0, True)]
        seen = {}
        while frontier:
            node, lvl, first = frontier.pop()
            for lid, elvl in parents.get(node, ()):
                need = max(lvl, elvl)
                if lid in seen and seen[lid] <= need:
                    continue
                seen[lid] = need
                (direct if first else indirect)[lid] = min(need, (direct if first else indirect).get(lid, need))
                frontier.append((lid, need, False))
        for k in direct:
            indirect.pop(k, None)
        return direct, indirect

    def src(rec, group, flagbit):
        """The record the game takes `group` from: follow templates while the flag says to use them.
        Returns (record, marker); marker is "LVL:<id>" when the chain ends in a leveled list."""
        seen = set()
        while True:
            acbs = rec.sub.get(b"ACBS")
            tflags = struct.unpack_from("<H", acbs, 22)[0] if acbs and len(acbs) >= 24 else 0
            tp = rec.sub.get(b"TPLT")
            if not (tflags & flagbit) or not tp:
                return rec, None
            tid = u32(tp)
            t = win.get(tid)
            if t is None:
                return rec, "MISSING:%08X" % tid
            if t.type in ("LVLN", "LVLC"):
                return None, "LVL:" + t.edid
            if tid in seen:
                return rec, "LOOP"
            seen.add(tid)
            rec = t

    header = ["plugin", "form_id", "editor_id", "name", "kind", "creature_type", "race", "class", "factions",
              "combat_style", "level", "pc_level_mult", "level_mult", "calc_min", "calc_max", "health",
              "special", "guns", "energy_weapons", "big_guns", "explosives", "melee_weapons", "unarmed",
              "creature_combat_skill", "creature_damage", "confidence", "aggression", "assistance", "essential",
              "weapons_armour", "placed", "first_cells", "lists_direct", "lists_indirect", "placed_via_lists",
              "named_single", "template", "template_flags", "changed_by", "script", "named_by_quest", "named_by"]
    rows = []
    deleted = 0
    for g in sorted(win):
        r = win[g]
        if r.type not in ("NPC_", "CREA"):
            continue
        if r.flags & DELETED:
            deleted += 1
            continue
        is_npc = r.type == "NPC_"
        acbs = r.sub.get(b"ACBS", b"")
        tflags = struct.unpack_from("<H", acbs, 22)[0] if len(acbs) >= 24 else 0
        tp = r.sub.get(b"TPLT")
        tname = ""
        if tp:
            t = win.get(u32(tp))
            tname = (t.type + ":" + t.edid) if t else "MISSING:%08X" % u32(tp)
        tflag_s = "+".join(n for b, n in FLAG_NAMES if tflags & b)

        def val(group, bit, fn):
            rec, mark = src(r, group, bit)
            return mark if mark else fn(rec)

        name = val("basedata", 0x80, lambda x: x.full)
        race = val("traits", 0x1, lambda x: edid(u32(x.sub[b"RNAM"])) if b"RNAM" in x.sub else "")
        cls = val("traits", 0x1, lambda x: edid(u32(x.sub[b"CNAM"])) if b"CNAM" in x.sub else "")

        def lvlinfo(x):
            ac = x.sub.get(b"ACBS", b"")
            if len(ac) < 20:
                return ("", "", "", "", "")
            fl = u32(ac)
            lv = struct.unpack_from("<h", ac, 8)[0]
            cmin, cmax = struct.unpack_from("<HH", ac, 10)
            if fl & 0x80:
                return (lv, "yes", "%.3g" % (lv / 1000.0), cmin, cmax)
            return (lv, "", "", cmin, cmax)

        lv = val("stats", 0x2, lvlinfo)
        if isinstance(lv, str):
            lv = (lv, lv, lv, lv, lv)
        auto = False

        def health(x):
            nonlocal auto
            ac = x.sub.get(b"ACBS", b"")
            dat = x.sub.get(b"DATA", b"")
            if x.type == "NPC_":
                if len(ac) >= 4 and u32(ac) & 0x10:
                    auto = True
                    return "auto"
                return struct.unpack_from("<i", dat, 0)[0] if len(dat) >= 4 else ""
            return struct.unpack_from("<H", dat, 4)[0] if len(dat) >= 6 else ""

        hp = val("stats", 0x2, health)

        def special(x):
            dat = x.sub.get(b"DATA", b"")
            if x.type == "NPC_":
                s = dat[4:11] if len(dat) >= 11 else b""
            else:
                s = dat[10:17] if len(dat) >= 17 else b""
            return "/".join(str(c) for c in s)

        sp = val("stats", 0x2, special)

        def skills(x):
            d = x.sub.get(b"DNAM", b"")
            if x.type != "NPC_" or len(d) < 14:
                return [""] * 6
            m = dict(zip(SKILLS, d[:14]))
            return [m["Guns"], m["Energy Weapons"], m["Big Guns"], m["Explosives"], m["Melee Weapons"],
                    m["Unarmed"]]

        sk = val("stats", 0x2, skills)
        if isinstance(sk, str):
            sk = [sk] * 6

        def crea(x):
            d = x.sub.get(b"DATA", b"")
            if x.type != "CREA" or len(d) < 10:
                return ("", "", "")
            t = CREATURE_TYPES[d[0]] if d[0] < len(CREATURE_TYPES) else "type %d" % d[0]
            return (t, d[1], struct.unpack_from("<h", d, 8)[0])

        cr = val("stats", 0x2, crea)
        if isinstance(cr, str):
            cr = (cr, cr, cr)
        ctype = val("traits", 0x1, lambda x: crea(x)[0])
        cr = (ctype, cr[1], cr[2])

        def facs(x):
            return ";".join("%s:%d" % (edid(f), rk) for f, rk in x.facs)

        def facs_first(x):
            return edid(x.facs[0][0]) if x.facs else ""

        fa = val("factions", 0x4, facs)
        fa_first = val("factions", 0x4, facs_first)
        csty = val("traits", 0x1, lambda x: edid(u32(x.sub[b"ZNAM"])) if b"ZNAM" in x.sub else "")

        def aidt(x):
            d = x.sub.get(b"AIDT", b"")
            if len(d) < 15:
                return ("", "", "")
            return (d[1], d[0], d[14])

        ai = val("aidata", 0x10, aidt)
        if isinstance(ai, str):
            ai = (ai, ai, ai)

        def essential(x):
            ac = x.sub.get(b"ACBS", b"")
            return "yes" if len(ac) >= 4 and u32(ac) & 0x2 else ""

        ess = val("basedata", 0x80, essential)

        def inv(x):
            seen = []
            for it, _ in x.items:
                w = win.get(it)
                if w is not None and w.type in ("WEAP", "ARMO", "LVLI") and w.edid not in seen:
                    seen.append(w.type[0] + ":" + w.edid if w.type == "LVLI" else w.edid)
            return ";".join(seen)

        invs = val("inventory", 0x100, inv)
        scr = val("script", 0x200, lambda x: edid(u32(x.sub[b"SCRI"])) if b"SCRI" in x.sub else "")

        pl = sorted(placed.get(g, ()))
        direct, indirect = reach(g)
        via = sum(len(placed.get(lid, ())) for lid in list(direct) + list(indirect))
        named = "yes" if len(pl) == 1 and not direct and not indirect else ""
        holders_g = holders[g]
        origin = g >> 24
        changed = [plugins[p] for p in holders_g if p != origin]
        rows.append([
            plugins[r.plugin], "%08X" % g, r.edid, name, "NPC" if is_npc else "CREA", cr[0], race, cls, fa, csty,
            lv[0], lv[1], lv[2], lv[3], lv[4], hp, sp, sk[0], sk[1], sk[2], sk[3], sk[4], sk[5], cr[1], cr[2],
            ai[0], ai[1], ai[2], ess, invs, len(pl), ";".join(cells.get(c, "%08X" % c) for _, c in pl[:3]),
            ";".join("%s@%s" % (edid(k), v) for k, v in sorted(direct.items(), key=lambda kv: edid(kv[0]))),
            ";".join("%s@%s" % (edid(k), v) for k, v in sorted(indirect.items(), key=lambda kv: edid(kv[0]))),
            via, named, tname, tflag_s, ";".join(changed), scr,
            "+".join(x for x in ("base" if g in named_by else "",
                                 "refs %d" % ref_count[g] if ref_count[g] else "") if x),
            ";".join(sorted(named_by.get(g, set()) | ref_named.get(g, set()))[:4])])
        rows[-1].append(fa_first)
    header.append("first_faction")

    with open(out / "roster.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)

    # Summary.
    col = {h: i for i, h in enumerate(header)}
    lines = []
    lines.append("F10 roster, step 1: summary (profile %s, %d plugins listed, %d not found)" %
                 (a.profile, len(plugins), len(missing)))
    if missing:
        lines.append("plugins not found: " + ", ".join(missing))
    lines.append("")
    n_npc = sum(1 for x in rows if x[col["kind"]] == "NPC")
    n_crea = len(rows) - n_npc
    named = [x for x in rows if x[col["named_single"]] == "yes"]
    lines.append("bases: %d (NPC_ %d, CREA %d); winners marked deleted and left out: %d" %
                 (len(rows), n_npc, n_crea, deleted))
    lines.append("likely named single characters (one placed reference, no leveled list reaches the base): %d "
                 "(NPC_ %d, CREA %d)" % (len(named), sum(1 for x in named if x[col["kind"]] == "NPC"),
                                          sum(1 for x in named if x[col["kind"]] == "CREA")))
    lines.append("bases with no placed reference and no leveled list: %d" %
                 sum(1 for x in rows if x[col["placed"]] == 0 and not x[col["lists_direct"]]
                     and not x[col["lists_indirect"]]))
    lines.append("bases with a leveled-list template: %d" %
                 sum(1 for x in rows if x[col["template"]].startswith(("LVLN", "LVLC"))))
    lines.append("bases that use a template of any kind: %d" % sum(1 for x in rows if x[col["template"]]))
    lines.append("")
    lines.append("Draft key: kind | creature type or class | first faction -> count (named singles)")
    groups = collections.Counter()
    gnamed = collections.Counter()
    for x in rows:
        k = (x[col["kind"]], x[col["creature_type"]] if x[col["kind"]] == "CREA" else x[col["class"]],
             x[col["first_faction"]])
        groups[k] += 1
        if x[col["named_single"]] == "yes":
            gnamed[k] += 1
    for k, n in sorted(groups.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append("%5d (%3d)  %s | %s | %s" % (n, gnamed[k], k[0], k[1] or "-", k[2] or "-"))
    lines.append("")
    lines.append("By kind and creature type or class only:")
    g2 = collections.Counter()
    for x in rows:
        g2[(x[col["kind"]], x[col["creature_type"]] if x[col["kind"]] == "CREA" else x[col["class"]])] += 1
    for k, n in sorted(g2.items(), key=lambda kv: (-kv[1], kv[0])):
        lines.append("%5d  %s | %s" % (n, k[0], k[1] or "-"))
    (out / "summary.txt").write_text("\n".join(lines) + "\n", "utf-8")
    print("\n".join(lines[:12]))


if __name__ == "__main__":
    main()
