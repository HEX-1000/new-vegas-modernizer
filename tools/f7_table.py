"""Write F7's table for the plugin (version 34): plugin/NVCombat_Rivals.txt.

    python tools/f7_table.py [--mo2 DIR] [--profile NAME] [--roster DIR] [--src FILE] [--out FILE]

Reads the hand-written source (reference/wildcard/f7/rivals_src.txt), the F10 roster (reference/wildcard/f10/roster:
roster.csv, assign.csv) and the profile's plugins (plugins.txt order, found through modlist.txt as tools/esp_records.py
finds them). Reads files only. Stops (exit code 1) when a weapon or list is missing, when a list holds anything but its
weapon and ammunition, or when a check of docs/feature-plan.md, F7, "Version 34, to build", step 2 fails.

The table (one line per entry, fields split by tabs; a line starting with ';' is a comment), in this order:
    V  1                                               the format's version
    B  band  word                                      a band and the word that stands for {kind} in the messages
    E  plugin  form ID  band                           a base that can become a rival (6 hex digits, the plugin's own)
    N  band  sex  name                                 a name for a rival (sex m or f)
    W  class  rank  plugin  form ID  plugin  form ID   a weapon (class g or m, rank 1 to 3) and the leveled list that
                                                       adds it with its ammunition; "-" twice for melee
    T  key  text                                       a HUD message
    Q  rank  condition  text                           a line a rival says (condition any or hurt)
The plugin turns each plugin name into its load index when the game has loaded the plugins; a line of a plugin that is
not loaded is left out and counted.

Who can become a rival (the design's item 2): an NPC base whose F10 kind and full name are on a G line of the source,
that is not a named line (n) or guarded (g) as tools/f10_table.py flags them, that is in use, and that is not essential.
"""
import argparse
import collections
import csv
import datetime
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import esp_records as er  # noqa: E402

# the probe's counts (reference/wildcard/f7/design/rival_probe.txt); the tool's count must be within a tenth of each
PROBE = {"pg": 28, "fiend": 110, "jackal": 58, "viper": 47, "raider": 105, "scorpion": 7}
# the hotel's convicts and Primm's quest men: none of them may get an E line
HOTEL_NAMES = {"joe cobb", "eddie", "cook-cook", "violet", "driver nephi", "motor-runner", "escaped convict"}
MIN_NAMES = 4
TEXT_KEYS = ("escape", "return", "return_party", "return_again", "return_again_party", "again", "dead", "gone")


def fail(msg):
    print("STOP: " + msg)
    raise SystemExit(1)


def read_src(path):
    """The source's G, N, W, T and Q lines, split at " | "."""
    g, n, w, t, q = [], [], [], [], []
    for no, raw in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(";"):
            continue
        f = [x.strip() for x in line.split(" | ")]
        kind = f[0]
        if kind == "G" and len(f) == 5:
            g.append(f[1:])
        elif kind == "N" and len(f) == 4 and f[2] in ("m", "f"):
            n.append(f[1:])
        elif kind == "W" and len(f) == 5 and f[1] in ("g", "m") and f[2] in ("1", "2", "3"):
            w.append(f[1:])
        elif kind == "T" and len(f) == 3 and f[1] in TEXT_KEYS:
            t.append(f[1:])
        elif kind == "Q" and len(f) == 4 and f[2] in ("any", "hurt") and f[1].isdigit():
            q.append(f[1:])
        else:
            fail(f"{path}, line {no}: not understood: {raw}")
    return g, n, w, t, q


def load_order_records(mo2, mods, plugins, types):
    """For each record type in `types`: editor ID -> (global form ID, owning plugin, local ID, winning body, winning
    plugin's masters). Every plugin of the load order is read; the last one to hold a form ID wins it."""
    index_of = {p.lower(): i for i, p in enumerate(plugins)}
    by_id = {}          # global ID -> (type, edid, body, masters of the plugin that holds this version)
    for pi, name in enumerate(plugins):
        path = er.find_plugin(mo2, mods, name)
        if path is None:
            continue
        data = path.read_bytes()
        masters = er.header(data)
        for want in types:
            for rtype, flags, fid, body in er.records(data, want=want):
                top = fid >> 24
                owner = masters[top] if top < len(masters) else name
                oi = index_of.get(owner.lower())
                if oi is None:
                    continue
                gid = (oi << 24) | (fid & 0xFFFFFF)
                prev = by_id.get(gid)
                ed = er.edid(body) or (prev[1] if prev else "")
                by_id[gid] = (rtype, ed, body, masters, name)
    out = {t: {} for t in types}
    for gid, (rtype, ed, body, masters, holder) in by_id.items():
        if ed:
            out[rtype][ed] = (gid, body, masters, holder)
    return out, by_id


def leaves(gid, by_id, plugins, seen=None):
    """The forms a leveled list can give, through its nested lists: (leaf global IDs, nested list editor IDs)."""
    seen = set() if seen is None else seen
    if gid in seen:
        return [], []
    seen.add(gid)
    rtype, ed, body, masters, holder = by_id[gid]
    out, nested = [], []
    for e in list_entries(body, masters, holder, plugins):
        if e is not None and e in by_id and by_id[e][0] == b"LVLI":
            nested.append(by_id[e][1])
            sub, subn = leaves(e, by_id, plugins, seen)
            out += sub
            nested += subn
        else:
            out.append(e)
    return out, nested


def list_entries(body, masters, holder, plugins):
    """A leveled list's entries as global form IDs."""
    index_of = {p.lower(): i for i, p in enumerate(plugins)}
    out = []
    for t, v in er.subrecords(body):
        if t == b"LVLO" and len(v) >= 8:
            fid = struct.unpack_from("<I", v, 4)[0]
            top = fid >> 24
            owner = masters[top] if top < len(masters) else holder
            oi = index_of.get(owner.lower())
            out.append(None if oi is None else (oi << 24) | (fid & 0xFFFFFF))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", default=r"C:\Modlists\FNV Wild Card")
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance")
    ap.add_argument("--roster", default=str(HERE.parent / "reference" / "wildcard" / "f10" / "roster"))
    ap.add_argument("--src", default=str(HERE.parent / "reference" / "wildcard" / "f7" / "rivals_src.txt"))
    ap.add_argument("--out", default=str(HERE.parent / "plugin" / "NVCombat_Rivals.txt"))
    a = ap.parse_args()
    roster_dir = Path(a.roster)
    csv.field_size_limit(10 ** 9)

    g_lines, n_lines, w_lines, t_lines, q_lines = read_src(a.src)
    plugins = er.active_plugins(a.mo2, a.profile)
    mods = er.mod_order(a.mo2, a.profile)

    # the bands, in the source's order
    bands, words = [], {}
    for kind, full, band, word in g_lines:
        if band not in words:
            bands.append(band)
            words[band] = word
        elif words[band] != word:
            fail(f"band {band} has two words: {words[band]!r} and {word!r}")
    rule = {(kind, full): band for kind, full, band, word in g_lines}

    # ---- E lines
    roster = {r["form_id"]: r for r in csv.DictReader(open(roster_dir / "roster.csv", encoding="utf-8"))}
    e_lines = []
    refused = collections.Counter()
    hotel_hits = []
    for r in csv.DictReader(open(roster_dir / "assign.csv", encoding="utf-8")):
        if r["type"] != "NPC" or r["form_id"] == "00000007":
            continue
        rr = roster.get(r["form_id"])
        if rr is None:
            continue
        band = rule.get((r["kind"], rr["name"]))
        if band is None:
            continue
        gid = int(r["form_id"], 16)
        top = gid >> 24
        if top >= len(plugins):
            refused["plugin beyond the profile's list"] += 1
            continue
        script = r["script"].strip()
        own_script = bool(script) and not script.startswith("LVL:")
        named = r["kind"].startswith("n_")
        guarded = own_script or bool(rr["named_by_quest"].strip())
        why = []
        if named:
            why.append("named line")
        if guarded:
            why.append("guarded")
        if r["in_use"] != "yes":
            why.append("not in use")
        if rr["essential"] not in ("", "0"):
            why.append("essential")
        if why:
            for x in why:
                refused[x] += 1
            continue
        if rr["name"].lower() in HOTEL_NAMES:
            hotel_hits.append(f"{r['form_id']} {rr['name']}")
        e_lines.append((plugins[top], gid & 0xFFFFFF, band, rr["name"], rr["editor_id"]))
    counts = collections.Counter(e[2] for e in e_lines)
    print("E lines by band: " + ", ".join(f"{b} {counts[b]}" for b in bands) + f"; {len(e_lines)} in all")
    print("refused (a base can be refused for more than one reason): " +
          ", ".join(f"{k} {v}" for k, v in refused.most_common()))
    bad = []
    for b, want in PROBE.items():
        got = counts.get(b, 0)
        ok = abs(got - want) <= max(1, round(want / 10))
        print(f"  check {b}: {got} against the probe's {want}: {'ok' if ok else 'OUT OF RANGE'}")
        if not ok:
            bad.append(b)
    if bad:
        fail("E counts out of range for " + ", ".join(bad))
    # the hotel: Primm's convicts carry PrimmPowderGangerScript or are named by a quest script; none may be here
    if hotel_hits:
        fail("E lines for the hotel's men: " + "; ".join(hotel_hits))
    print("check the hotel: no E line for Joe Cobb, Eddie, Cook-Cook, Violet, Driver Nephi, Motor-Runner or an Escaped "
          "Convict: ok")

    # ---- names: a name that is any roster NPC's or creature's full name is dropped
    roster_names = {r["name"].strip().lower() for r in roster.values() if r["name"] and not r["name"].startswith("LVL:")}
    names, dropped = [], []
    for band, sex, name in n_lines:
        if band not in words:
            fail(f"N line for band {band}, which no G line has")
        if name.lower() in roster_names:
            dropped.append(f"{name} ({band})")
            continue
        names.append((band, sex, name))
    print("names dropped for a clash with a roster name: " + (", ".join(dropped) if dropped else "none"))
    per = collections.Counter((b, s) for b, s, _ in names)
    short = [f"{b} {s} {per[(b, s)]}" for b in bands for s in ("m", "f") if per[(b, s)] < MIN_NAMES]
    print("names by band and sex: " + ", ".join(f"{b} {per[(b, 'm')]}m {per[(b, 'f')]}f" for b in bands))
    if short:
        fail("fewer than %d names: %s" % (MIN_NAMES, ", ".join(short)))

    # ---- weapons and lists, in the load order's winning records
    recs, by_id = load_order_records(a.mo2, mods, plugins, (b"WEAP", b"LVLI", b"AMMO", b"MISC"))
    ammo_ids = {gid for gid, v in by_id.items() if v[0] == b"AMMO"}
    # Every list of the source also gives its ammunition's spent case or hull (Case10mm, Hull12Ga; junk the game's own
    # loot gives with that ammunition). Taken as part of the ammunition by the user's word of 2026-12-05.
    case_ids = {gid for gid, v in by_id.items() if v[0] == b"MISC" and v[1].startswith(("Case", "Hull"))}
    w_out = []
    for cls, rank, wed, led in w_lines:
        if wed not in recs[b"WEAP"]:
            fail(f"weapon {wed} is not in the load order")
        wgid = recs[b"WEAP"][wed][0]
        if led == "-":
            if cls != "m":
                fail(f"gun {wed} has no list")
            w_out.append((cls, rank, plugins[wgid >> 24], wgid & 0xFFFFFF, "-", None, wed, led))
            print(f"  weapon {cls} {rank} {wed} {wgid:08X} ({plugins[wgid >> 24]}), alone")
            continue
        if led not in recs[b"LVLI"]:
            fail(f"list {led} is not in the load order")
        lgid, body, masters, holder = recs[b"LVLI"][led]
        # the list and the lists inside it: what AddItem can give is their leaves
        got, nested = leaves(lgid, by_id, plugins)
        others = [e for e in got if e != wgid and e not in ammo_ids and e not in case_ids]
        if wgid not in got:
            fail(f"list {led} ({holder}) does not give {wed}, also not through its nested lists")
        if others:
            fail(f"list {led} ({holder}) gives more than {wed}, ammunition and its case: " +
                 ", ".join("%08X %s" % (e, by_id[e][1]) if e in by_id else "%s" % e for e in others))
        ammo_names = sorted({by_id[e][1] for e in got if e in ammo_ids or e in case_ids})
        w_out.append((cls, rank, plugins[wgid >> 24], wgid & 0xFFFFFF, plugins[lgid >> 24], lgid & 0xFFFFFF, wed, led))
        print(f"  weapon {cls} {rank} {wed} {wgid:08X} with {led} {lgid:08X} ({holder} wins it; nested lists: "
              f"{', '.join(nested) if nested else 'none'}; gives the weapon and {', '.join(ammo_names) or 'no ammunition'})")
    print(f"check the weapons: {len(w_out)} resolved, every list (with its nested lists) gives only its weapon, "
          f"ammunition and the ammunition's case or hull: ok")

    texts = {k: v for k, v in t_lines}
    missing = [k for k in TEXT_KEYS if k not in texts]
    if missing:
        fail("texts missing: " + ", ".join(missing))

    out = Path(a.out)
    lines = [
        "; NVCombat F7 rivals table (docs/feature-plan.md, F7, \"The design\", item 11). Written by tools/f7_table.py on %s"
        % datetime.date.today().isoformat(),
        "; from %s, %s and the profile %s. Do not edit: change the source and run the tool again." % (
            Path(a.src).as_posix(), roster_dir.as_posix(), a.profile),
        "; V version | B band word | E plugin formid band | N band sex name | W class rank plugin formid listplugin "
        "listformid | T key text | Q rank condition text",
        "V\t1",
    ]
    for b in bands:
        lines.append("B\t%s\t%s" % (b, words[b]))
    for plugin, local, band, name, edid in sorted(e_lines, key=lambda x: (x[2], x[0].lower(), x[1])):
        lines.append("; %s %s" % (edid, name))
        lines.append("E\t%s\t%06X\t%s" % (plugin, local, band))
    for band, sex, name in names:
        lines.append("N\t%s\t%s\t%s" % (band, sex, name))
    for cls, rank, wp, wl, lp, ll, wed, led in w_out:
        lines.append("; %s, %s" % (wed, led))
        if lp == "-":
            lines.append("W\t%s\t%s\t%s\t%06X\t-\t-" % (cls, rank, wp, wl))
        else:
            lines.append("W\t%s\t%s\t%s\t%06X\t%s\t%06X" % (cls, rank, wp, wl, lp, ll))
    for k in TEXT_KEYS:
        lines.append("T\t%s\t%s" % (k, texts[k]))
    for rank, cond, text in q_lines:
        lines.append("Q\t%s\t%s\t%s" % (rank, cond, text))
    out.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print(f"{out}: {len(bands)} bands, {len(e_lines)} bases, {len(names)} names, {len(w_out)} weapons, {len(texts)} "
          f"texts, {len(q_lines)} lines")


if __name__ == "__main__":
    main()
