"""Estimate the DPS of Another Millenia's guns against vanilla guns of the same caliber and class.

Usage:
    python -I tools/am_dps.py [--profile NAME] [--csv OUT.csv]

Reads every active plugin of the MO2 profile (load order from plugins.txt, files found through modlist.txt),
keeps the winning WEAP record of each form, and applies Caliber Based Damage's start-of-game rewrite
(Config/CBD/*.ini of the enabled mods, formula from CBDMainFunction.txt):
    damage = floor(ammoUse * (0.5 + base * mult * ammoUse)), base from the ammo list's editor ID,
    mult = (1 + 0.1 single action) * (1 - 0.1 automatic) * (1 - 0.05 pistol).
Single action is taken as ammoUse >= clip size only (CBD's attack-animation test is not reproduced).

Shots per second: automatic guns use the fire rate (DNAM offset 64); the others the record's
"Attack Shots/Sec" (offset 88, the rate the GECK computes from the animation), else the fire rate.
SetWeaponFireRate and SetWeaponAnimShotsPerSec lines in the enabled mods' NVSE scripts replace the record's value.
Scripts that change the attack multiplier (SetWeaponAnimAttackMult) and kNVSE animations change the real rate
of non-automatic guns in game; that is not modelled. The numbers are an estimate.
"""
import argparse
import configparser
import csv
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import esp_records as er  # noqa: E402

MO2 = Path("C:/Modlists/FNV Wild Card")
CBD_MOD = "[INI] [H] Caliber Based Damage - espless"
CBD = dict(pistol=0.05, auto=0.1, single=0.1)

ANIM = {3: "Pistol", 4: "PistolE", 5: "Rifle", 6: "RifleAuto", 7: "RifleE", 8: "Handle", 9: "Launcher"}
VANILLA = {"falloutnv.esm", "deadmoney.esm", "honesthearts.esm", "oldworldblues.esm", "lonesomeroad.esm",
           "gunrunnersarsenal.esm"}
AM = {"mil.esp", "mil_add-on.esp", "mil-shop.esp", "another millenia+addon compat.esp"}


def load(profile):
    mods = er.mod_order(MO2, profile)
    plugins = er.active_plugins(MO2, profile)
    weap, names = {}, {}
    for name in plugins:
        path = er.find_plugin(MO2, mods, name)
        if path is None:
            print("missing", name, file=sys.stderr)
            continue
        data = path.read_bytes()
        masters = [m.lower() for m in er.header(data)]
        own = name.lower()

        def key(fid, masters=masters, own=own):  # bind now: the loop rebinds both names
            i = fid >> 24
            return (masters[i] if i < len(masters) else own, fid & 0xFFFFFF)

        for want in (b"WEAP", b"AMMO", b"FLST"):
            for rtype, flags, fid, body in er.records(data, want=want):
                if rtype != want:
                    continue
                k = key(fid)
                if want == b"WEAP":
                    weap[k] = (name, body, key)
                else:
                    names[k] = er.edid(body)
    return weap, names


def cbd_table(profile):
    mods = er.mod_order(MO2, profile)
    dam = {}
    if CBD_MOD not in mods:
        return dam
    for mod in reversed(mods):  # lowest priority first, so the winner is read last
        folder = MO2 / "mods" / mod / "Config" / "CBD"
        if not folder.is_dir():
            continue
        for ini in sorted(folder.glob("*.ini")):
            cp = configparser.ConfigParser(inline_comment_prefixes=(";",), strict=False)
            cp.optionxform = str  # type: ignore[assignment]
            cp.read_string(ini.read_text("utf-8", "replace"))
            if cp.has_section("Damage"):
                for k, v in cp.items("Damage"):
                    dam[k] = float(v)
    return dam


def runtime_rates(profile):
    """SetWeaponFireRate / SetWeaponAnimShotsPerSec lines (number, editor ID) in the enabled mods' NVSE scripts.

    The file nearest the top of modlist.txt wins for each path; files run in name order, so the last wins."""
    import re
    pat = re.compile(r"^\s*(SetWeaponFireRate|SetWeaponAnimShotsPerSec)\s+([0-9.]+)\s+([A-Za-z_][A-Za-z0-9_]*)\s*(;.*)?$",
                     re.I)
    files = {}
    for mod in reversed(er.mod_order(MO2, profile)):
        root = MO2 / "mods" / mod
        for sub in ("nvse", "NVSE"):
            if (root / sub).is_dir():
                for f in (root / sub).rglob("*.txt"):
                    files[str(f.relative_to(root)).lower()] = f
    out = {}
    for rel in sorted(files, key=lambda r: Path(r).name):
        for line in files[rel].read_text("utf-8", "replace").splitlines():
            m = pat.match(line)
            if m:
                field = "fire_rate" if m.group(1).lower() == "setweaponfirerate" else "anim_sps"
                out[(m.group(3).lower(), field)] = (float(m.group(2)), Path(rel).name)
    return out


def parse(weap_entry, names):
    plugin, body, key = weap_entry
    f = {t: v for t, v in er.subrecords(body)}
    if b"DATA" not in f or b"DNAM" not in f:
        return None
    value, health, weight, dmg, clip = struct.unpack_from("<iifhB", f[b"DATA"])
    d = f[b"DNAM"]
    anim = d[0]
    attack_mult = struct.unpack_from("<f", d, 60)[0]
    flags1, ammo_use = d[12], d[14]
    proj = d[42] or 1
    fire_rate = struct.unpack_from("<f", d, 64)[0]
    anim_sps = struct.unpack_from("<f", d, 88)[0] if len(d) >= 92 else 0.0
    reload = struct.unpack_from("<f", d, 92)[0] if len(d) >= 96 else 0.0
    spread, min_spread = struct.unpack_from("<f", d, 20)[0], struct.unpack_from("<f", d, 16)[0]
    ammo = names.get(key(struct.unpack_from("<I", f[b"NAM0"])[0]), "") if b"NAM0" in f else ""
    crit = struct.unpack_from("<h", f[b"CRDT"])[0] if b"CRDT" in f else 0
    return dict(plugin=plugin, edid=er.edid(body), name=er.text(f.get(b"FULL", b"")), anim=anim,
                auto=bool(flags1 & 2), nonplay=bool(flags1 & 0x80), dmg=dmg, clip=clip, ammo_use=ammo_use or 1,
                proj=proj, fire_rate=fire_rate, anim_sps=anim_sps, attack_mult=attack_mult, reload=reload,
                spread=spread, min_spread=min_spread, ammo=ammo, crit=crit, value=value, weight=weight)


def finish(w, cbd):
    use = w["ammo_use"]
    if w["ammo"] in cbd and not w["nonplay"]:
        mult = (1 + CBD["single"] * (use >= w["clip"])) * (1 - CBD["auto"] * w["auto"]) \
            * (1 - CBD["pistol"] * (w["anim"] < 5))
        w["cbd_dmg"] = int(use * (0.5 + cbd[w["ammo"]] * mult * use))
        w["cbd"] = True
    else:
        w["cbd_dmg"], w["cbd"] = w["dmg"], False
    if w["auto"]:
        sps = w["fire_rate"]  # the engine's rate for automatic guns
    else:
        sps = w["anim_sps"] if w["anim_sps"] > 0 else w["fire_rate"]
    w["sps"] = sps
    w["dps"] = w["cbd_dmg"] * sps  # FNV splits a shot's damage over its projectiles
    shots = max(1, w["clip"] // use)
    w["sustained"] = w["cbd_dmg"] * shots / (shots / sps + w["reload"]) if sps > 0 else 0.0
    return w


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--profile", default="[NoDelete] MU Hardcore Performance Needs On")
    ap.add_argument("--csv")
    a = ap.parse_args()
    weap, names = load(a.profile)
    cbd = cbd_table(a.profile)
    rt = runtime_rates(a.profile)
    rows = []
    for k, entry in weap.items():
        w = parse(entry, names)
        if w is None or w["anim"] not in ANIM or w["nonplay"] or not w["name"]:
            continue
        w["script"] = ""
        for field in ("fire_rate", "anim_sps"):
            hit = rt.get((w["edid"].lower(), field))
            if hit:
                w[field] = hit[0]
                w["script"] += "%s=%g (%s) " % (field, hit[0], hit[1])
        w["origin"] = k[0]
        w["form"] = "%s:%06X" % k
        rows.append(finish(w, cbd))
    rows.sort(key=lambda r: (r["ammo"], r["anim"], -r["dps"]))
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as fh:
            cols = ["origin", "form", "plugin", "edid", "name", "ammo", "anim", "auto", "clip", "ammo_use", "proj",
                    "dmg", "cbd_dmg", "cbd", "fire_rate", "anim_sps", "attack_mult", "sps", "reload", "dps",
                    "sustained", "spread", "min_spread", "crit", "value", "weight", "script"]
            wr = csv.DictWriter(fh, cols, extrasaction="ignore")
            wr.writeheader()
            wr.writerows(rows)
    print(len(rows), "guns;", sum(r["origin"] in AM for r in rows), "from Another Millenia;",
          sum(r["origin"] in VANILLA for r in rows), "vanilla")


if __name__ == "__main__":
    main()
