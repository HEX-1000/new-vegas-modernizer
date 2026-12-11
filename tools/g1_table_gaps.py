"""G1: the hand add-ons of every active plugin against build.py's TABLE and GUARDS (docs/feature-plan.md, G1,
"The sweep's three questions, decided", "To build", item 2 d).

    python tools/g1_table_gaps.py --mo2 <instance dir> --profile <profile> [out.txt]

Reads the winning version of every ARMA, ARMO and FLST of the profile's active plugins (files only). For each
add-on (ARMA) that takes the left-hand (0x08) or right-hand (0x10) slot, each distinct male (MODL) and female
(MOD3) model, one line: the slot, the model, which sex draws it, its add-ons (console id, editor id, the plugin
whose version wins), how many armors reach it through their winning add-on lists (ARMO BIPL -> FLST LNAM), how
many of them are playable and how many playable ones are not power armor, whether TABLE (left hand) or GUARDS
(right hand) has it, where the file comes from, and the file the first-person body loads (<model>1st.nif when
another mod or an archive has one, else the model; the glove mod's own files are not looked at).

REMOVED marks a file the engine would free and then use in the player's first-person body: skinned, no slot
node (the root has fewer than two children, or its child at index 1 is not a shape; 0x4AD4A0) and every
skinned shape named UpperBody... (any case), so no skinned shape is kept.

The verdict follows the plan's rules, with no other decision (the left-hand rule since G1, "The gaps tool's 15
lines, decided", a):
- left hand, not in TABLE, reached by a playable armor that is not power armor, found as a file, not the body's
  own hand (a model under characters/), at least one skinned shape of the model's own file naming a skeleton
  root, and no armor with the power armor flag reaching it: LINE M (LINE F for a model only females draw); a
  model that passes the first four and fails one of the last two: "- (no skeleton root)" or "- (a power armor
  reaches it)";
- REMOVED and reached by a playable armor: left hand, LINE (the plain rule then applies) or "in TABLE"; right
  hand, GUARD R (characters/_male/righthand1st.nif) or GUARD FR (femalerighthand1st.nif for a model only females
  draw), or "in GUARDS";
- everything else: "-", listed and left.
"""
import argparse
import collections
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "glove-first-person"))
sys.path.insert(0, str(ROOT / "tools"))
import build  # noqa: E402
import combine  # noqa: E402
from esp_records import active_plugins, edid, find_plugin, header, mod_order, records, subrecords, text  # noqa: E402

LEFT, RIGHT = 0x08, 0x10
POWER_ARMOR, NON_PLAYABLE = 0x20, 0x40
DELETED = 0x20                     # record header flag


def read_forms(mo2: Path, profile: str):
    """{(origin plugin, object id): record} of FLST, ARMA and ARMO, the last active plugin's version winning."""
    mods = mod_order(mo2, profile)
    forms = {}
    missing = []
    for name in active_plugins(mo2, profile):
        path = find_plugin(mo2, mods, name)
        if path is None:
            missing.append(name)
            continue
        data = path.read_bytes()
        owners = [m.lower() for m in header(data)] + [name.lower()]

        def key(ref):
            return owners[min(ref >> 24, len(owners) - 1)], ref & 0xFFFFFF

        for want in (b"FLST", b"ARMA", b"ARMO"):
            for rtype, flags, form_id, body in records(data, want=want):
                k = key(form_id)
                if flags & DELETED:
                    forms.pop(k, None)
                    continue
                fields = list(subrecords(body))
                refs = collections.defaultdict(list)
                for t, v in fields:
                    if t in (b"BIPL", b"LNAM") and len(v) == 4:
                        refs[t].append(key(struct.unpack("<I", v)[0]))
                forms[k] = {"type": rtype, "f": dict((t, v) for t, v in reversed(fields)), "edid": edid(body),
                            "refs": refs, "plugin": name}
    return forms, missing


def analyse(buf: bytes):
    """(summary text, REMOVED) of the file the first-person body loads."""
    f = combine.File(buf)
    kids, _ = combine.node_children(f.blocks[0])
    order = "".join("S" if (k >= 0 and f.tname(k) in combine.GEOM) else "n" for k in kids)
    node = len(kids) >= 2 and kids[1] >= 0 and f.tname(kids[1]) in combine.GEOM
    shapes = [i for i in range(len(f.blocks)) if f.tname(i) in combine.GEOM]
    skinned = []
    for i in shapes:
        skin = struct.unpack_from("<i", f.blocks[i], combine.geom_layout(f.blocks[i])["skin"])[0]
        if skin >= 0 and f.tname(skin) in combine.SKIN_INST:
            skinned.append(f.name(i))
    removed = (not node) and bool(skinned) and all(n.lower().startswith(combine.REMOVED_START) for n in skinned)
    return f"{order[:2]}({len(order)}) node={int(node)} skinned={skinned}", removed


def names_skeleton_root(buf: bytes) -> bool:
    """True when at least one skinned shape's skin instance names a skeleton root (its third ref is not -1)."""
    f = combine.File(buf)
    for i in range(len(f.blocks)):
        if f.tname(i) not in combine.GEOM:
            continue
        skin = struct.unpack_from("<i", f.blocks[i], combine.geom_layout(f.blocks[i])["skin"])[0]
        if skin >= 0 and f.tname(skin) in combine.SKIN_INST and struct.unpack_from("<i", f.blocks[skin], 8)[0] >= 0:
            return True
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True, type=Path)
    ap.add_argument("--profile", required=True)
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    order = [n.lower() for n in active_plugins(a.mo2, a.profile)]
    forms, missing = read_forms(a.mo2, a.profile)
    src = build.Sources(a.mo2, a.profile, build.MOD)
    table = {m for m, _ in build.TABLE}
    guards = {m for m, _ in build.GUARDS}

    def console_id(k):
        return "%02X%06X" % (order.index(k[0]), k[1]) if k[0] in order else "??%06X" % k[1]

    def slots(rec):
        return struct.unpack_from("<I", rec["f"].get(b"BMDT", b"\0" * 8), 0)[0]

    models = {}                      # (slot, model) -> entry

    def entry(slot, model):
        return models.setdefault((slot, model), {"male": False, "female": False, "addons": set(), "armors": set(),
                                                 "playable": set(), "playable_npa": set(), "power": set(),
                                                 "one": None})

    def addon_models(rec):
        for field, sex in ((b"MODL", "male"), (b"MOD3", "female")):
            m = text(rec["f"].get(field, b"")).lower().replace("\\", "/")
            if m:
                yield m, sex

    for k, rec in forms.items():
        if rec["type"] != b"ARMA":
            continue
        for slot, bit in (("L", LEFT), ("R", RIGHT)):
            if slots(rec) & bit:
                for m, sex in addon_models(rec):
                    e = entry(slot, m)
                    e[sex] = True
                    e["addons"].add((console_id(k), rec["edid"], rec["plugin"]))

    no_list = collections.Counter()
    for k, rec in forms.items():
        if rec["type"] != b"ARMO":
            continue
        bmdt = rec["f"].get(b"BMDT", b"\0" * 8)
        playable = not bmdt[4] & NON_PLAYABLE and b"FULL" in rec["f"]
        power = bool(bmdt[4] & POWER_ARMOR)
        if b"BIPL" not in rec["refs"]:
            if playable and struct.unpack_from("<I", bmdt, 0)[0] & (LEFT | RIGHT):
                no_list["playable armors with a hand slot and no add-on list"] += 1
            continue
        lst = forms.get(rec["refs"][b"BIPL"][0])
        if not lst or lst["type"] != b"FLST":
            continue
        for ref in lst["refs"].get(b"LNAM", []):
            addon = forms.get(ref)
            if not addon or addon["type"] != b"ARMA":
                continue
            for slot, bit in (("L", LEFT), ("R", RIGHT)):
                if not slots(addon) & bit:
                    continue
                for m, _sex in addon_models(addon):
                    e = models[(slot, m)]
                    e["armors"].add(k)
                    if power:
                        e["power"].add(k)
                    if playable:
                        e["playable"].add(k)
                        if not power:
                            e["playable_npa"].add(k)
                        if e["one"] is None:
                            e["one"] = f"{console_id(k)} {rec['edid']} ({text(rec['f'][b'FULL'])})"

    lines, verdicts = [], collections.Counter()
    new, left_out = [], []
    for (slot, model) in sorted(models):
        e = models[(slot, model)]
        sex = "F" if e["female"] and not e["male"] else "M"
        drawn = "+".join(s for s in ("male", "female") if e[s])
        data, where = src.glove(model)
        found = data is not None
        first = build.first_person_name(model)
        fdata, fwhere = src.glove(first)
        read_buf, read_what = (fdata, f"1st ({fwhere})") if fdata is not None else (data, "the model")
        if read_buf is None:
            summary, removed = "not found", False
        else:
            try:
                summary, removed = analyse(read_buf)
            except (combine.CheckFailed, struct.error, IndexError, ValueError) as ex:
                summary, removed = f"unreadable: {ex}", False
        body = model.startswith("characters/")
        if slot == "L":
            if removed and e["playable"]:
                v = "in TABLE (plain rule)" if model in table else f"LINE {sex} (plain rule)"
            elif model not in table and e["playable_npa"] and found and not body:
                try:
                    rooted = names_skeleton_root(data)
                except (combine.CheckFailed, struct.error, IndexError, ValueError) as ex:
                    raise SystemExit(f"{model}: the file cannot be read for its skeleton root: {ex}")
                if not rooted:
                    v = "- (no skeleton root)"
                elif e["power"]:
                    v = "- (a power armor reaches it)"
                else:
                    v = f"LINE {sex}"
            elif model in table:
                v = "in TABLE"
            else:
                v = "-"
        else:
            if removed and e["playable"]:
                v = "in GUARDS" if model in guards else ("GUARD FR" if sex == "F" else "GUARD R")
            else:
                v = "-"
        verdicts[v] += 1
        if v.startswith(("LINE", "GUARD")):
            new.append(f"{v}: {model}")
        elif v.startswith("- ("):
            left_out.append(f"{v[2:]}: {model}")
        addons = sorted(e["addons"])
        ad = "; ".join(f"{c} {n} ({p})" for c, n, p in addons[:3]) + (f"; and {len(addons) - 3} more" if len(addons) > 3 else "")
        lines.append(f"{slot} | {model} | {drawn} | {ad} | armors {len(e['armors'])}, playable {len(e['playable'])}, "
                     f"not power armor {len(e['playable_npa'])}, power armor flag {len(e['power'])} | one: {e['one'] or '-'} | file: "
                     f"{where if found else 'NOT FOUND'} | read: {read_what}: {summary}"
                     f"{' REMOVED' if removed else ''}{' | body hand' if body else ''} | {v}")
    head = [f"# G1 table gaps, profile {a.profile}: {len(models)} (slot, model) pairs from {len(order)} active plugins",
            f"# plugins not found: {missing or 'none'}",
            f"# verdicts: {dict(verdicts)}",
            f"# {dict(no_list) or 'no playable armor with a hand slot and no add-on list'} (not read further)",
            "# new lines by the rules:"] + [f"#   {x}" for x in new] + [
            "# left out by the rule's last two tests:"] + [f"#   {x}" for x in left_out] + [
            "# slot | model | drawn by | add-ons (console id, editor id, winning plugin) | armors | one playable armor"
            " | file | the file the first-person body loads | verdict"]
    out = "\n".join(head + lines) + "\n"
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(out, encoding="utf-8")
        print("\n".join(head[:-1]))
        print(f"-> {a.out}")
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
