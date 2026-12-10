"""List the left-hand add-ons of the game's armors, with one armor to wear for each add-on model.

    python glove-first-person/addons.py --mo2 <instance dir> --profile <profile> [out.txt]

Reads the game's own files (FalloutNV.esm and the official add-ons that are active in the profile, each from
the mod that wins it in the profile, else from the game's Data folder), not the list's other plugins. An armor names a list of add-ons (BIPL -> FLST); an add-on (ARMA) that takes the left-hand slot is
the armor's left glove. Output, one line per distinct male model: the model, the add-on, how many armors draw
it, and one playable armor with the form ID the console takes in this profile's load order.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from esp_records import active_plugins, edid, find_plugin, header, mod_order, records, subrecords, text  # noqa: E402

OFFICIAL = ["FalloutNV.esm", "DeadMoney.esm", "HonestHearts.esm", "OldWorldBlues.esm", "LonesomeRoad.esm",
            "GunRunnersArsenal.esm", "ClassicPack.esm", "MercenaryPack.esm", "TribalPack.esm", "CaravanPack.esm"]
LEFT_HAND = 0x08
NON_PLAYABLE = 0x40


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", required=True, type=Path)
    ap.add_argument("--profile", required=True)
    ap.add_argument("out", nargs="?")
    a = ap.parse_args()
    mods = mod_order(a.mo2, a.profile)
    order = [n.lower() for n in active_plugins(a.mo2, a.profile)]
    forms = {}      # (origin plugin, object id) -> (type, fields, editor id, file that holds this version)
    for name in OFFICIAL:
        if name.lower() not in order:
            continue
        data = find_plugin(a.mo2, mods, name).read_bytes()
        owners = [m.lower() for m in header(data)] + [name.lower()]
        for want in (b"FLST", b"ARMA", b"ARMO"):
            for rtype, flags, form_id, body in records(data, want=want):
                idx = min(form_id >> 24, len(owners) - 1)
                fields = list(subrecords(body))
                local = {}
                for t, v in fields:
                    if t in (b"BIPL", b"LNAM") and len(v) == 4:
                        ref = struct.unpack("<I", v)[0]
                        local.setdefault(t, []).append((owners[min(ref >> 24, len(owners) - 1)], ref & 0xFFFFFF))
                forms[(owners[idx], form_id & 0xFFFFFF)] = (rtype, dict((t, v) for t, v in reversed(fields)),
                                                            edid(body), local)

    def console_id(key):
        plugin, obj = key
        return "%02X%06X" % (order.index(plugin), obj)

    by_model = {}
    for key, (rtype, f, eid, local) in forms.items():
        if rtype != b"ARMO" or b"BIPL" not in local:
            continue
        bmdt = f.get(b"BMDT", b"\0" * 8)
        playable = not bmdt[4] & NON_PLAYABLE and b"FULL" in f
        lst = forms.get(local[b"BIPL"][0])
        if not lst:
            continue
        for ref in lst[3].get(b"LNAM", []):
            addon = forms.get(ref)
            if not addon or addon[0] != b"ARMA":
                continue
            ab = addon[1].get(b"BMDT", b"\0" * 8)
            if not struct.unpack_from("<I", ab, 0)[0] & LEFT_HAND:
                continue
            model = text(addon[1].get(b"MODL", b"")).lower()
            female = text(addon[1].get(b"MOD3", b"")).lower()
            e = by_model.setdefault(model, {"female": female, "addon": addon[2], "addon_id": console_id(ref),
                                            "armors": [], "playable": []})
            e["armors"].append(key)
            if playable:
                e["playable"].append((console_id(key), eid, text(f[b"FULL"])))

    lines = ["# left-hand add-ons of the game's armors (official files active in %s)" % a.profile,
             "# male model | female model | add-on | armors that draw it | one playable armor: console id, editor id, name"]
    for model in sorted(by_model):
        e = by_model[model]
        one = "%s %s (%s)" % e["playable"][0] if e["playable"] else "(no playable armor)"
        lines.append("%s | %s | %s %s | %d | %s" % (model or "(none)", e["female"] or "(none)", e["addon_id"],
                                                     e["addon"], len(e["armors"]), one))
    out = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(out, encoding="utf-8")
        print("%d models -> %s" % (len(by_model), a.out))
    else:
        sys.stdout.write(out)


if __name__ == "__main__":
    main()
