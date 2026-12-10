"""Write F10's table for the plugin (version 30): plugin/NVCombat_F10.txt.

    python tools/f10_table.py [--mo2 DIR] [--profile NAME] [--roster DIR] [--out FILE]

Reads the roster of step 2 (reference/wildcard/f10/roster: doctrines.csv, assign.csv, roster.csv) and the profile's
plugins (plugins.txt order, found through modlist.txt as tools/esp_records.py finds them). Reads files only.

The table (one line per entry, fields split by tabs; a line starting with ';' is a comment):
    K  kind  mode  judgement  nerve  recover        a doctrine (mode: full, reposition, none, entry)
    D  npc_default  creature_default                the two fallback kinds
    B  plugin  form ID  kind  flags                 a base: the plugin that defines it and its own form ID
                                                    (6 hex digits); flags: n a named line, 3 its game confidence 4
                                                    is read as 3 (conf_f10), g guarded (its own script, or a quest,
                                                    dialogue line, package, terminal or script names it or one of
                                                    its placed references); - none
    C  plugin  form ID  kind                        a class's kind, for an NPC base the table does not list
    T  creature type (0 to 7)  kind                 a creature type's kind, for a creature base it does not list
The plugin turns each plugin name into its load index when the game has loaded the plugins; a plugin that is not
loaded leaves its lines out.

A class or creature type gets a line only where the bases in use of that class or type (named lines and the two
fallbacks left out) mostly share one kind: at least MIN_COUNT bases and MIN_SHARE of them. Elsewhere the fallback
kind applies.
"""
import argparse
import collections
import csv
import datetime
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import esp_records as er  # noqa: E402

# the game's creature types, by their code (TESCreature +0x12C; tools/f10_roster.py's list)
CREATURE_TYPES = ["Animal", "Mutated Animal", "Mutated Insect", "Abomination", "Super Mutant", "Feral Ghoul",
                  "Robot", "Giant"]
MIN_COUNT = 5
MIN_SHARE = 0.6
MODES = ("full", "reposition", "none", "entry")


def num(v):
    v = (v or "").strip()
    return float(v) if v else 0.0


def class_ids(mo2, mods, plugins):
    """Class editor ID -> (defining plugin, its own form ID). The last plugin to hold a record wins its editor ID."""
    index_of = {n.lower(): i for i, n in enumerate(plugins)}
    out = {}
    for pi, name in enumerate(plugins):
        path = er.find_plugin(mo2, mods, name)
        if path is None:
            continue
        data = path.read_bytes()
        masters = er.header(data)
        for rtype, flags, fid, body in er.records(data, want=b"CLAS"):
            top = fid >> 24
            owner = masters[top] if top < len(masters) else name
            if owner.lower() not in index_of:
                continue
            ed = er.edid(body)
            if ed:
                out[ed] = (plugins[index_of[owner.lower()]], fid & 0xFFFFFF)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", default=r"C:\Modlists\FNV Wild Card")
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--roster", default=str(HERE.parent / "reference" / "wildcard" / "f10" / "roster"))
    ap.add_argument("--out", default=str(HERE.parent / "plugin" / "NVCombat_F10.txt"))
    a = ap.parse_args()
    roster = Path(a.roster)

    plugins = er.active_plugins(a.mo2, a.profile)
    mods = er.mod_order(a.mo2, a.profile)

    kinds = []
    for r in csv.DictReader(open(roster / "doctrines.csv", encoding="utf-8")):
        if r["mode"] not in MODES:
            raise SystemExit(f"doctrines.csv: kind {r['kind']} has mode {r['mode']!r}")
        kinds.append((r["kind"], r["mode"], num(r["judgement"]), num(r["nerve"]), num(r["recover"])))
    names = {k[0] for k in kinds}
    for need in ("npc_default", "creature_default"):
        if need not in names:
            raise SystemExit(f"doctrines.csv has no kind {need}")

    guard_by_quest = {}
    for r in csv.DictReader(open(roster / "roster.csv", encoding="utf-8")):
        guard_by_quest[r["form_id"]] = bool(r["named_by_quest"].strip())

    bases = []
    flags_count = collections.Counter()
    by_class = collections.defaultdict(collections.Counter)
    by_type = collections.defaultdict(collections.Counter)
    roster_rows = {r["form_id"]: r for r in csv.DictReader(open(roster / "roster.csv", encoding="utf-8"))}
    skipped = 0
    for r in csv.DictReader(open(roster / "assign.csv", encoding="utf-8")):
        if r["form_id"] == "00000007":          # the player
            continue
        kind = r["kind"]
        if kind not in names:
            raise SystemExit(f"assign.csv: {r['form_id']} has kind {kind!r}, not in doctrines.csv")
        gid = int(r["form_id"], 16)
        top = gid >> 24
        if top >= len(plugins):
            skipped += 1
            continue
        plugin = plugins[top]
        script = r["script"].strip()
        own_script = bool(script) and not script.startswith("LVL:")
        flags = ""
        if kind.startswith("n_"):
            flags += "n"
        if r["confidence"] == "4" and r["conf_f10"] == "3":
            flags += "3"
        if own_script or guard_by_quest.get(r["form_id"], False):
            flags += "g"
        for f in flags:
            flags_count[f] += 1
        bases.append((plugin, gid & 0xFFFFFF, kind, flags or "-"))
        # the fallbacks' votes: bases in use, not named lines, not the fallbacks
        if r["in_use"] != "yes" or kind.startswith("n_") or kind in ("npc_default", "creature_default", "by_entry"):
            continue
        rr = roster_rows.get(r["form_id"])
        if rr is None:
            continue
        if rr["kind"] == "NPC" and rr["class"]:
            by_class[rr["class"]][kind] += 1
        elif rr["kind"] == "CREA" and rr["creature_type"] in CREATURE_TYPES:
            by_type[rr["creature_type"]][kind] += 1

    def pick(counter):
        total = sum(counter.values())
        kind, n = counter.most_common(1)[0]
        return (kind, n, total) if total >= MIN_COUNT and n >= MIN_SHARE * total else (None, n, total)

    cids = class_ids(a.mo2, mods, plugins)
    classes, class_left = [], []
    for edid, counter in sorted(by_class.items()):
        kind, n, total = pick(counter)
        if kind is None:
            class_left.append(f"{edid} ({counter.most_common(1)[0][0]} {n} of {total})")
            continue
        if edid not in cids:
            class_left.append(f"{edid} (no CLAS record found)")
            continue
        plugin, local = cids[edid]
        classes.append((plugin, local, kind, edid, n, total))
    types = []
    for name, counter in sorted(by_type.items(), key=lambda x: CREATURE_TYPES.index(x[0])):
        kind, n, total = pick(counter)
        if kind is not None:
            types.append((CREATURE_TYPES.index(name), kind, name, n, total))

    out = Path(a.out)
    lines = [
        "; NVCombat F10 table (docs/feature-plan.md, F10, \"Version 30, built\"). Written by tools/f10_table.py on %s"
        % datetime.date.today().isoformat(),
        "; from %s and the profile %s. Do not edit: change the roster and run the tool again." % (
            roster.as_posix(), a.profile),
        "; K kind mode judgement nerve recover | D npc_default creature_default | B plugin formid kind flags |"
        " C plugin formid kind | T creaturetype kind",
    ]
    for k in kinds:
        lines.append("K\t%s\t%s\t%g\t%g\t%g" % k)
    lines.append("D\tnpc_default\tcreature_default")
    for c in classes:
        lines.append("; class %s: %s in %d of %d bases in use" % (c[3], c[2], c[4], c[5]))
        lines.append("C\t%s\t%06X\t%s" % (c[0], c[1], c[2]))
    for t in types:
        lines.append("; creature type %s: %s in %d of %d bases in use" % (t[2], t[1], t[3], t[4]))
        lines.append("T\t%d\t%s" % (t[0], t[1]))
    for b in sorted(bases, key=lambda x: (x[0].lower(), x[1])):
        lines.append("B\t%s\t%06X\t%s\t%s" % b)
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(kinds)} kinds, {len(bases)} bases (flags: named {flags_count['n']}, as3 {flags_count['3']}, "
          f"guarded {flags_count['g']}), {len(classes)} classes, {len(types)} creature types; "
          f"{skipped} bases of plugins beyond the profile's list left out")
    print(f"classes left to npc_default ({len(class_left)}): " + "; ".join(class_left[:40]) +
          (" ..." if len(class_left) > 40 else ""))


if __name__ == "__main__":
    main()
