"""Build docs/am-guns.html: a pick list of the Another Millenia guns.

Joins reference/weapons/am_dps.csv (forms, ammo, clip, value, weight), am_compare.csv (class, unique, peer)
and fixes/another-millenia-balance/BALANCE.md (what the balance fix did), and writes the data into
tools/am_picklist_template.html.

Load indices are those of the needs-on profile on 2026-12-09 (CrashLogger mod list): mil.esp 51,
mil_Add-On.esp 52, mil-Shop.esp 53. If the load order changes, change LOAD_INDEX and rebuild.

    python tools/am_picklist.py
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEAP = ROOT / "reference" / "weapons"
BAL = ROOT / "fixes" / "another-millenia-balance" / "BALANCE.md"
TEMPLATE = ROOT / "tools" / "am_picklist_template.html"
OUT = ROOT / "docs" / "am-guns.html"

# AM's own INIs name the real model of each switch (MU Settings holds copies of the list's files).
AM_CONFIG = Path(r"C:\Modlists\FNV Wild Card\mods\[NoDelete] MU Settings\Config")

LOAD_INDEX = {"mil.esp": "51", "mil_add-on.esp": "52", "mil-shop.esp": "53"}

AMMO = {
    "AmmoList9mm": "9mm", "AmmoList556mm": "5.56mm", "AmmoList12Ga": "12 ga", "AmmoList308": ".308",
    "NVDLC02AmmoList45Auto": ".45 Auto", "AmmoList5mm": "5mm", "AmmoList44Magnum": ".44 Magnum",
    "AmmoList20Ga": "20 ga", "AmmoList10mm": "10mm", "AmmoList357Magnum": ".357 Magnum",
    "AmmoList22LR": ".22 LR", "AmmoList127mm": "12.7mm", "AmmoListSmallEnergyCell": "Energy cell",
    "AmmoListMicroFusionCell": "MF cell", "AmmoList50MG": ".50 MG", "AmmoList40mmGrenade": "40mm grenade",
    "NVDLC04AmmoListRocket": "Rocket", "AmmoListMissile": "Missile", "AmmoList4570": ".45-70",
    "ArcAmmoRPG7Shovel": "RPG-7 rocket", "AmmoListFlamerFuel": "Flamer fuel",
    "AmmoListElectronChargePack": "Electron charge pack", "AmmoList25mmGrenade": "25mm grenade",
    "Ammo38Special": ".38 Special", "Ammo12GaCoinShot": "12 ga coin shot",
}


def kind(cls, ammo, auto):
    if cls == "heavy":
        return "heavy"
    if "Ga" in ammo:
        return "shotgun"
    if cls == "pistol":
        return "smg" if auto else "pistol"
    return "auto-rifle" if auto else "rifle"


def norm(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def stem(edid):
    return re.sub(r"(Dual)?(U\d+|Unique\d*)?(Dual)?$", "", edid)


def read_models(rows):
    """Real model names from AM's INIs: switch comments (main file) and name choice 2 (add-on file)."""
    models = {}
    lines = (AM_CONFIG / "Another Millenia Config.ini").read_text(encoding="utf-8", errors="replace").splitlines()
    by_name = {norm(r["n"]): r["id"] for r in rows}
    for a, b in zip(lines, lines[1:]):
        m = re.match(r"b(\w+)=", a)
        if m and b.startswith(";") and norm(m.group(1)) in by_name:
            models[by_name[norm(m.group(1))]] = b[1:].strip()
    lines = (AM_CONFIG / "Add-on Config.ini").read_text(encoding="utf-8", errors="replace").splitlines()
    choice = {}
    for a, b in zip(lines, lines[1:]):
        m = re.match(r"i(\w+)=", a)
        c = re.search(r"2 is ([^,]+)", b)
        if m and c:
            choice[m.group(1).lower()] = c.group(1).strip()
    for a in lines:
        m = re.match(r"b(\w+)=", a)
        if not m:
            continue
        key = m.group(1).lower()
        hits = [r["id"] for r in rows if r["id"].startswith("Lol") and stem(r["id"]).lower().endswith(key)]
        for h in hits:
            models.setdefault(h, choice.get(key, m.group(1)))
    for r in rows:
        base = stem(r["id"])
        if r["id"] not in models and base in models:
            models[r["id"]] = models[base]
    return models


def balance_actions():
    acts = {}
    for line in BAL.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) != 8 or not cells[1].startswith(("arc", "Lol")):
            continue
        acts[cells[1]] = cells[7]
    return acts


def main():
    forms = {}
    with open(WEAP / "am_dps.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["origin"] in LOAD_INDEX:
                forms[r["edid"]] = r
    acts = balance_actions()
    rows = []
    with open(WEAP / "am_compare.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d = forms[r["edid"]]
            auto = r["auto"] == "True"
            dps = float(r["dps"])
            peer = float(r["peer_dps"]) if r["peer_dps"] else 0.0
            act = acts.get(r["edid"], "")
            status, after, note = "ok", dps, ""
            m = re.match(r"(fire rate|damage) ([\d.]+) to ([\d.]+)", act)
            if act.startswith("taken out"):
                status = "out"
            elif m:
                status = "cut"
                a, b = float(m.group(2)), float(m.group(3))
                after = dps * b / a
                note = ("rate" if m.group(1) == "fire rate" else "dmg", m.group(2), m.group(3))
            elif act:
                raise SystemExit("unknown action for %s: %s" % (r["edid"], act))
            rows.append({
                "id": r["edid"],
                "n": r["name"],
                "u": r["unique"] == "1",
                "k": kind(r["class"], r["ammo"], auto),
                "a": AMMO.get(r["ammo"], r["ammo"]),
                "c": int(d["clip"]),
                "dps": round(after, 1),
                "p": r["peer"].strip(),
                "pd": round(peer, 1),
                "s": status,
                "x": note,
                "v": int(float(d["value"] or 0)),
                "w": round(float(d["weight"] or 0), 1),
                "f": LOAD_INDEX[d["origin"]] + d["form"].split(":")[1],
            })
    missing = set(acts) - {r["id"] for r in rows}
    if missing:
        raise SystemExit("BALANCE.md names guns not in the data: " + ", ".join(sorted(missing)))
    models = read_models(rows)
    for r in rows:
        r["m"] = models.get(r["id"], "")
    rows.sort(key=lambda r: r["n"].lower())
    data = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8").replace("/*DATA*/[]", data)
    OUT.write_text(html, encoding="utf-8", newline="\n")
    counts = {s: sum(r["s"] == s for r in rows) for s in ("ok", "cut", "out")}
    print(len(rows), "guns", counts, "models known:", sum(bool(r["m"]) for r in rows), "->", OUT)


if __name__ == "__main__":
    main()
