"""B42 Optics lens list: every scoped weapon record that wins in a profile's load order, and whether it has a
`Config\\B42Optics\\Guns\\<EditorID>.ini` in an enabled mod or in MO2's overwrite folder.

usage:
    python tools/b42_lens_list.py [--mo2 <instance dir>] [--profile <name>] [--out <dir>]

Defaults: `C:\\Modlists\\FNV Wild Card`, profile `[NoDelete] MU Hardcore Performance Needs On`, output
`reference/wildcard/b42-lens/`.

Reads files only (no game). Plugins come from the profile's plugins.txt (MO2 writes the active ones only, base
masters included) and are found through modlist.txt (esp_records.find_plugin). A record's form ID is global: the
load index of the plugin that first defines it in the top byte.

WEAP DNAM, read here: Flags1 at offset 12 (0x04 Has Scope, 0x80 Non-Playable), Flags2 at offset 56 (0x2000 Scope
from Mod). B42 Optics reads the same two through JIP's WeaponHasFlag (bit index: Flags1 0..7, Flags2 8..; its
"scope from mod" test is flag 21). A weapon whose scope comes from a weapon mod gets a lens only while that mod is
attached, so those are listed apart, with the mod slot whose effect is 14 (Increase Zoom, DNAM offsets 140, 144,
148) and its item (WMI1..3); B42 Optics stops at once on a "from mod" weapon without such a slot. WNAM is the first-person object (a STAT): weapons that share it share the
model the lens sits on. A weapon without WNAM (most mod guns) is grouped by its world model (MODL), which the
engine then shows in first person.

Writes:
  scoped.csv   one row per winning scoped record: global form ID, defining plugin, winning plugin, editor ID,
               name, scope kind (scope | from mod), non-playable, first-person STAT (editor ID and model), the
               B42 file's holder (mod name, "overwrite" or empty)
  scope_mods.csv  every playable weapon with a mod slot of effect 14 and no gun file, with the scope mod item
               (IMOD) to attach before the editor can open
  script_scopes.csv  every line in the enabled mods' NVSE scripts that sets a weapon's scope flag (2), its "scope from
               mod" flag (21), its scope model or a mod slot's effect, with the B42 file's holder. The records do not
               show these guns: Annabelle and the Missile Launcher get their scope this way
  summary.txt  counts by defining plugin, with and without a B42 file; the first-person groups without one
"""
import argparse
import collections
import csv
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402

GUNS = Path("Config") / "B42Optics" / "Guns"
SCRIPT_DIRS = ("nvse/plugins/scripts", "nvse/user_defined_functions")
SCRIPT_CALL = re.compile(r"^\s*(?:SetWeapon(?:Has)?Flag\s+(?P<flag>2|21)\s+(?P<on>[01])\s+(?P<w1>\w+)"
                         r"|SetScopeModelPath\s+\"[^\"]*\"\s*,?\s*(?P<w2>\w+)"
                         r"|SetWeaponItemModEffect\s+(?P<w3>\w+)\s+\d\s+14\b)", re.I)


def u32(v, off=0):
    return struct.unpack_from("<I", v, off)[0] if len(v) >= off + 4 else 0


def b42_files(mo2: Path, mods: list[str]) -> dict[str, str]:
    """Lower-case editor ID -> holder of its gun file: 'overwrite' first, then the highest-priority mod."""
    out = {}
    for holder, d in [("overwrite", mo2 / "overwrite")] + [(m, mo2 / "mods" / m) for m in mods]:
        g = d / GUNS
        if not g.is_dir():
            continue
        for f in g.glob("*.ini"):
            out.setdefault(f.stem.lower(), holder)
    return out


def script_scopes(mo2: Path, mods: list[str], have: dict[str, str]) -> list[dict]:
    """The scope calls on a named weapon in the winning NVSE script files (highest-priority mod per path)."""
    rows, seen = [], set()
    for m, root in [("overwrite", mo2 / "overwrite")] + [(m, mo2 / "mods" / m) for m in mods]:
        for sub in SCRIPT_DIRS:
            d = root / sub
            if not d.is_dir():
                continue
            for f in sorted(d.rglob("*")):
                key = f"{sub}/{f.relative_to(d)}".lower()
                if f.suffix.lower() not in (".txt", ".gek") or key in seen:
                    continue
                seen.add(key)
                for i, line in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                    c = SCRIPT_CALL.match(line)
                    if c:
                        w = c["w1"] or c["w2"] or c["w3"]
                        rows.append({"edid": w, "b42": have.get(w.lower(), ""), "mod": m, "file": f.name, "line": i,
                                     "call": line.strip()})
    return sorted(rows, key=lambda r: (r["edid"].lower(), r["mod"], r["file"], r["line"]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mo2", default=r"C:\Modlists\FNV Wild Card")
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance Needs On")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "reference" / "wildcard" /
                                         "b42-lens"))
    a = ap.parse_args()
    mo2 = Path(a.mo2)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    plugins = er.active_plugins(a.mo2, a.profile)
    mods = er.mod_order(a.mo2, a.profile)
    index_of = {n.lower(): i for i, n in enumerate(plugins)}

    weap = {}    # gid -> dict, last plugin wins
    stat = {}    # gid -> (edid, model)
    imod = {}    # gid -> (edid, name): weapon mod items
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

        for want in (b"WEAP", b"STAT", b"IMOD"):
            for rtype, flags, fid, body in er.records(data, want=want):
                if rtype != want or flags & 0x20:   # deleted
                    continue
                gid = remap(fid)
                sub = {}
                for t, v in er.subrecords(body):
                    sub.setdefault(t, v)
                eid = er.text(sub.get(b"EDID", b""))
                if want == b"STAT":
                    stat[gid] = (eid, er.text(sub.get(b"MODL", b"")))
                    continue
                if want == b"IMOD":
                    imod[gid] = (eid, er.text(sub.get(b"FULL", b"")))
                    continue
                d = sub.get(b"DNAM", b"")
                f1 = d[12] if len(d) > 12 else 0
                f2 = u32(d, 56) if len(d) >= 60 else 0
                # the weapon-mod slot (1..3) whose effect is 14 (Increase Zoom: the scope mod), DNAM 140/144/148
                slot = next((i + 1 for i in range(3) if u32(d, 140 + 4 * i) == 14), 0)
                wmi = remap(u32(sub[b"WMI%d" % slot])) if slot and b"WMI%d" % slot in sub else 0
                prev = weap.get(gid)
                weap[gid] = {"gid": gid, "defined": prev["defined"] if prev else name, "winner": name,
                             "edid": eid or (prev["edid"] if prev else ""), "full": er.text(sub.get(b"FULL", b"")),
                             "scope": bool(f1 & 0x04), "from_mod": bool(f2 & 0x2000),
                             "nonplayable": bool(f1 & 0x80), "wnam": remap(u32(sub[b"WNAM"])) if b"WNAM" in sub
                             else 0, "modl": er.text(sub.get(b"MODL", b"")), "slot": slot, "wmi": wmi}

    have = b42_files(mo2, mods)
    rows = []
    for w in weap.values():
        if not (w["scope"] or w["from_mod"]):
            continue
        s_eid, s_mod = stat.get(w["wnam"], ("", ""))
        if not s_mod:   # no first-person object: the engine shows the world model (MODL) in first person
            s_eid, s_mod = "(MODL)", w["modl"]
        rows.append({"formid": "%08X" % w["gid"], "defined": w["defined"], "winner": w["winner"],
                     "edid": w["edid"], "name": w["full"], "kind": "scope" if w["scope"] else "from mod",
                     "nonplayable": int(w["nonplayable"]), "scope_mod_slot": w["slot"] or "",
                     "scope_mod_item": "%08X" % w["wmi"] if w["wmi"] else "", "fp_stat": s_eid, "fp_model": s_mod,
                     "b42": have.get(w["edid"].lower(), "")})
    rows.sort(key=lambda r: (index_of.get(r["defined"].lower(), 999), r["kind"], r["fp_model"].lower(), r["edid"]))

    with open(out / "scoped.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)

    lines = [f"profile: {a.profile}", f"plugins: {len(plugins)}, not found: {', '.join(missing) or 'none'}",
             f"scoped records (Has Scope or Scope from Mod), winning: {len(rows)}",
             f"  with a B42 file: {sum(1 for r in rows if r['b42'])}, without: {sum(1 for r in rows if not r['b42'])}",
             f"  without, playable, Has Scope: "
             f"{sum(1 for r in rows if not r['b42'] and not r['nonplayable'] and r['kind'] == 'scope')}",
             f"  without, playable, Scope from Mod: "
             f"{sum(1 for r in rows if not r['b42'] and not r['nonplayable'] and r['kind'] == 'from mod')}",
             f"  without, non-playable: {sum(1 for r in rows if not r['b42'] and r['nonplayable'])}", "",
             "by defining plugin (with / without a B42 file; without = playable only):"]
    by = collections.defaultdict(lambda: [0, 0])
    for r in rows:
        if r["b42"]:
            by[r["defined"]][0] += 1
        elif not r["nonplayable"]:
            by[r["defined"]][1] += 1
    for p in sorted(by, key=lambda p: index_of.get(p.lower(), 999)):
        lines.append(f"  {p}: {by[p][0]} / {by[p][1]}")
    lines += ["", "first-person models without a B42 file (playable), weapons per model:"]
    grp = collections.defaultdict(list)
    for r in rows:
        if not r["b42"] and not r["nonplayable"]:
            grp[r["fp_model"] or "(no WNAM)"].append(r["edid"])
    for m in sorted(grp, key=lambda m: (-len(grp[m]), m.lower())):
        lines.append(f"  {len(grp[m]):2d}  {m}: {', '.join(grp[m])}")
    # every playable weapon that takes a scope mod (a slot with effect 14), without a gun file: the scope-mod pass
    sm = []
    for w in weap.values():
        if not w["slot"] or w["nonplayable"] or have.get(w["edid"].lower()):
            continue
        m_eid, m_name = imod.get(w["wmi"], ("", ""))
        sm.append({"formid": "%08X" % w["gid"], "defined": w["defined"], "edid": w["edid"], "name": w["full"],
                   "flags": ("scope" if w["scope"] else "") + (" from mod" if w["from_mod"] else ""),
                   "scope_mod_slot": w["slot"], "scope_mod_item": "%08X" % w["wmi"] if w["wmi"] else "",
                   "scope_mod_edid": m_eid, "scope_mod_name": m_name})
    sm.sort(key=lambda r: (r["scope_mod_name"].lower(), index_of.get(r["defined"].lower(), 999), r["edid"]))
    with open(out / "scope_mods.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(sm[0].keys()) if sm else ["formid"])
        wr.writeheader()
        wr.writerows(sm)
    ss = script_scopes(mo2, mods, have)
    with open(out / "script_scopes.csv", "w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=["edid", "b42", "mod", "file", "line", "call"])
        wr.writeheader()
        wr.writerows(ss)
    lines += ["", "weapons whose scope a script changes (script_scopes.csv), with the B42 file's holder:"]
    lines += [f"  {e}: {have.get(e.lower(), 'no file')}" for e in sorted({r["edid"] for r in ss})]
    lines += ["", f"playable weapons with a scope-mod slot and no gun file (scope_mods.csv): {len(sm)}"]
    (out / "summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    main()
