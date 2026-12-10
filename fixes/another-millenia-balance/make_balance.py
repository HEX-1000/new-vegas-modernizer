"""Build MU's Another Millenia balance files from the DPS comparison.

Usage:
    python -I tools/am_dps.py --csv reference/weapons/am_dps.csv
    python -I tools/am_compare.py
    python -I fixes/another-millenia-balance/make_balance.py

Rule (the user's, 2026-12-09): no AM gun may have more than 1.15 times the DPS of its vanilla peer
(see tools/am_compare.py). A gun above it is cut: an automatic gun's fire rate (at most 45 % lower, the
damage stays the caliber's), another gun's damage (at most 30 % lower). A gun that needs more is taken out of the
world with Another Millenia's own config switch. The cheat chest on Doc Mitchell's roof is switched off too, and
the shop's leveled lists lose the guns taken out (JIP LN LeveledListRemoveForm).

Writes out/ in the layout of the MO2 mod `[NoDelete] MU Settings`:
    Config/Another Millenia Config.ini, Config/Add-on Config.ini   (copies of the list's files, switches set to 0)
    NVSE/Plugins/scripts/ln_MU_AMBalance.txt                       (starts the function after CBD has run)
    NVSE/user_defined_functions/MU/AMBalance.txt                   (the cuts)
and BALANCE.md (the table).
"""
import csv
import math
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent.parent / "reference" / "weapons"
OUT = HERE / "out"
MODS = Path("C:/Modlists/FNV Wild Card/mods")
MAIN_INI = MODS / "[4k] [DUST] [Classic] [O] [INI] Another Millenia" / "Config" / "Another Millenia Config.ini"
ADDON_INI = MODS / "[DUST] [Classic] [O] 4k] Another Millenia Gun Add-on" / "Config" / "Add-on Config.ini"

LIMIT, AUTO_CUT, SEMI_CUT = 1.15, 0.45, 0.30
CBD_DELAY, OUR_DELAY = 6, 9  # CBD compiles its function 6 s after the load; ours runs after it
PLUGIN = {"mil.esp": "mil.esp", "mil_add-on.esp": "mil_Add-On.esp", "mil-shop.esp": "mil-Shop.esp",
          "another millenia+addon compat.esp": "Another Millenia+Addon Compat.esp"}
# Gun taken out -> (config file, switch). A switch can cover more than one gun (noted in BALANCE.md).
SWITCH = {
    "arcWeapDupletU1": ("main", "bForceONature"),
    "arcWeapFranken50": ("main", "bAntiArmorRifle"),
    "arcWeapFranken50U1": ("main", "bStantonsRage"),
    "arcWeapMakeshiftAMR": ("main", "bMakeShiftAMR"),
    "arcWeapSR25": ("main", "bSR25"),
    "arcWeapSR25U1": ("main", "bRedEye"),
    "arcWeapM14": ("main", "bEnhancedBattleRifle"),
    "arcWeap1911U2": ("main", "bAmericanAmbition"),
    "arcWeapPKMU2": ("main", "bPKnyan"),
    "arcWeapPoliceShotgunU3": ("main", "bKissofdeath"),
    "arcWeapM14Classic": ("addon", "bClassicM14"),
    "LolWeapC1849": ("addon", "bColtPocket"),
    "LolWeapMKP31": ("addon", "bKP31"),
}
EXTRA_OFF = [("main", "bAMCheatChest")]



def plan():
    dps = {r["edid"]: r for r in csv.DictReader(open(REF / "am_dps.csv", encoding="utf-8"))}
    rows = []
    for r in csv.DictReader(open(REF / "am_compare.csv", encoding="utf-8")):
        if not r["flag"]:
            continue
        d = dps[r["edid"]]
        cap = LIMIT * float(r["peer_dps"])
        auto = r["auto"] == "True"
        if auto:
            old = float(d["fire_rate"])
            new = math.floor(cap / int(r["dmg"]) * 100) / 100
            cut = 1 - new / old
            out = cut > AUTO_CUT
        else:
            old = int(r["dmg"])
            new = math.floor(cap / float(r["sps"]))
            cut = 1 - new / old
            out = cut > SEMI_CUT
        plugin, form = d["form"].split(":")
        rows.append(dict(edid=r["edid"], name=r["name"], unique=r["unique"] == "1", ratio=float(r["ratio"]),
                         peer=r["peer"], peer_dps=float(r["peer_dps"]), dps=float(r["dps"]), auto=auto, old=old,
                         new=new, cut=cut, out=out, plugin=PLUGIN[plugin], form=form))
    missing = [x["edid"] for x in rows if x["out"] and x["edid"] not in SWITCH]
    if missing:
        raise SystemExit("no config switch known for: " + ", ".join(missing))
    return rows


def set_switches(src, dst, keys):
    text = src.read_text("utf-8-sig")
    for key in keys:
        text, n = re.subn(r"(?m)^(%s\s*=\s*)1\b" % re.escape(key), r"\g<1>0", text)
        if n != 1:
            raise SystemExit("%s: %s found %d times" % (src.name, key, n))
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(text, "utf-8")


def main():
    rows = plan()
    gone = [x for x in rows if x["out"]]
    keys = {"main": [], "addon": []}
    for x in gone:
        f, k = SWITCH[x["edid"]]
        if k not in keys[f]:
            keys[f].append(k)
    for f, k in EXTRA_OFF:
        keys[f].append(k)
    set_switches(MAIN_INI, OUT / "Config" / "Another Millenia Config.ini", keys["main"])
    set_switches(ADDON_INI, OUT / "Config" / "Add-on Config.ini", keys["addon"])

    head, cuts, shop, tail = udf_parts(rows, gone, shop_form_ids())
    out = head + [ln for block in cuts for ln in block] + shop["open"] + \
        [ln for block in shop["blocks"] for ln in block] + shop["close"] + tail
    dst = OUT / "NVSE" / "user_defined_functions" / "MU" / "AMBalance.txt"
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text("\n".join(out) + "\n", "utf-8")

    ln = OUT / "NVSE" / "Plugins" / "scripts" / "ln_MU_AMBalance.txt"
    ln.parent.mkdir(parents=True, exist_ok=True)
    ln.write_text("; MU Another Millenia balance once per session after Caliber Based Damage at %d s\n"
                  'if eval (IsModLoaded "mil.esp") && (player.AuxVarGetFlt "*MUAMBal") == 0\n'
                  '\tplayer.AuxVarSetFlt "*MUAMBal" 1\n'
                  '\tCallAfterSeconds %d (CompileScript "MU\\AMBalance.txt")\n'
                  "endif\n" % (CBD_DELAY, OUR_DELAY), "utf-8")

    md = ["# Another Millenia balance (generated by make_balance.py)", "",
          "Limit: DPS at most %.2f times the vanilla peer's. Cut at most %d %% (fire rate, automatic) or %d %% "
          "(damage, others); beyond that the gun is taken out of the world." % (LIMIT, AUTO_CUT * 100, SEMI_CUT * 100),
          "", "| Gun | Editor ID | Unique | DPS | Peer | Peer DPS | Ratio | Action |", "|---|---|---|---|---|---|---|---|"]
    for x in sorted(rows, key=lambda x: (not x["out"], -x["ratio"])):
        if x["out"]:
            act = "taken out (`%s = 0`)" % SWITCH[x["edid"]][1]
        elif x["auto"]:
            act = "fire rate %.2f to %.2f (-%d %%)" % (x["old"], x["new"], round(x["cut"] * 100))
        else:
            act = "damage %d to %d (-%d %%)" % (x["old"], x["new"], round(x["cut"] * 100))
        md.append("| %s | %s | %s | %.1f | %s | %.1f | %.2f | %s |" % (
            x["name"], x["edid"], "yes" if x["unique"] else "", x["dps"], x["peer"], x["peer_dps"], x["ratio"], act))
    md.append("")
    md.append("Also off: `bAMCheatChest` (the chest with every AM gun on Doc Mitchell's roof).")
    (HERE / "BALANCE.md").write_text("\n".join(md) + "\n", "utf-8")
    print(len(rows), "flagged:", len(gone), "taken out,", len(rows) - len(gone), "cut; switches off:", keys)


def udf_parts(rows, gone, shop_ids):
    """The UDF in pieces, so tests can build smaller UDFs from the same lines.

    Returns (head, cuts, shop, tail): head and tail are line lists, cuts is one line list per cut gun,
    shop is {"open": lines, "blocks": one line list per gun taken out, "close": lines}.
    """
    # The file starts with "begin"; comments stay on their own lines, letters and digits only.
    # Variables carry the MU AM prefix: with the short names rW, rL, iDone, iGone xNVSE 6.3.10 failed to
    # precompile the file with no error message (bisected 2026-12-09, make_tests.py and MODLOG.md).
    def note(s):
        return re.sub(r"[^A-Za-z0-9 ]", " ", s)

    head = ["begin function {}", "\t; MU Another Millenia balance generated by make balance py",
            "\t; runs after Caliber Based Damage has set every gun damage from its caliber",
            "", "\tref rMUAMW", "\tref rMUAML", "\tint iMUAMDone = 0", "\tint iMUAMGone = 0", ""]
    cuts = []
    for x in rows:
        if x["out"]:
            continue
        b = ["\t; %s %s" % (x["edid"], note(x["name"])),
             '\tlet rMUAMW := GetFormFromMod "%s" "%s"' % (x["plugin"], x["form"]),
             "\tif eval (IsFormValid rMUAMW)"]
        if x["auto"]:
            b.append("\t\tSetWeaponFireRate %.2f rMUAMW" % x["new"])
        else:
            b.append("\t\tSetDamage %d rMUAMW" % x["new"])
        b += ["\t\tlet iMUAMDone += 1", "\tendif"]
        cuts.append(b)
    shop = {"open": ["", "\t; the shop leveled lists keep selling guns taken out of the world so remove them",
                     "\t; LeveledListRemoveForm is JIP LN with list then form and returns the entries removed",
                     '\tif eval (IsModLoaded "mil-Shop.esp")'],
            "blocks": [], "close": ["\tendif"]}
    for x in gone:  # shop lists by form ID: editor IDs are not loaded in game
        b = ["\t\t; %s" % x["edid"],
             '\t\tlet rMUAMW := GetFormFromMod "%s" "%s"' % (x["plugin"], x["form"]),
             "\t\tif eval (IsFormValid rMUAMW)"]
        for fid in shop_ids:
            b.append('\t\t\tlet rMUAML := GetFormFromMod "mil-Shop.esp" "%s"' % fid)
            b.append("\t\t\tlet iMUAMGone += (LeveledListRemoveForm rMUAML rMUAMW)")
        b.append("\t\tendif")
        shop["blocks"].append(b)
    tail = ['\tprint "MU AM balance: " + ($iMUAMDone) + " guns cut, " + ($iMUAMGone) + " shop entries removed"', "end"]
    return head, cuts, shop, tail


def shop_form_ids():
    import sys
    sys.path.insert(0, str(HERE.parent.parent / "tools"))
    import esp_records as er
    data = (MODS / "[Classic] [O] [DUST] Another Millenia Shop Add-on NV" / "mil-Shop.esp").read_bytes()
    masters = er.header(data)
    want = {"arcMilShopTier%d" % i for i in range(1, 6)}
    ids = []
    for _rtype, _flags, fid, body in er.records(data, want=b"LVLI"):
        if er.edid(body) in want and fid >> 24 == len(masters):
            ids.append("%06X" % (fid & 0xFFFFFF))
    if len(ids) != len(want):
        raise SystemExit("shop lists found: %d of %d" % (len(ids), len(want)))
    return ids


if __name__ == "__main__":
    main()
